#!/usr/bin/python3
"""Boot an isolated USB image, prove DHCP/SSH/sudo/harnesses; no AI inference."""
import argparse
import configparser
import json
import os
import secrets
import shlex
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path


def run(*args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)


def ppm(path):
    header, size, depth, pixels = path.read_bytes().split(b'\n', 3)
    width, height = map(int, size.split())
    if header != b'P6' or depth != b'255' or len(pixels) != width * height * 3:
        raise ValueError('Formato PPM no válido para la referencia VGA')
    return width * 3, height, pixels


def visible_prompt(frame, reference):
    # A left-aligned text crop, excluding cursor and any dynamic lines.
    stride, height, pixels = ppm(frame)
    width, rows, template = reference
    if width > stride:
        return False
    first = template[:width]
    return any(
        pixels[y * stride:y * stride + width] == first
        and all(pixels[(y+i)*stride:(y+i)*stride+width] == template[i*width:(i+1)*width]
                for i in range(1, rows))
        for y in range(height - rows + 1)
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    p.add_argument("--firmware", choices=["bios", "uefi"], default="bios")
    p.add_argument("--accelerator", choices=["kvm", "tcg"], default="tcg")
    p.add_argument("--workdir", type=Path, required=True)
    p.add_argument("--timeout", type=int, default=360)
    p.add_argument("--memory", type=int, default=2048)
    p.add_argument("--config-mode", choices=["custom", "default", "key-only"], default="custom")
    p.add_argument("--screenshots", action="store_true", help="Capture real VGA frames over QMP during boot")
    p.add_argument("--activity", action="store_true", help="Verify live SSH activity, framebuffer, binary streams and file transfers")
    p.add_argument("--restart-check", action="store_true", help="Reboot the QA clone and verify all CLI remain available")
    p.add_argument("--optional-mode", choices=["factory", "prepared", "download"], help="Public image expectations; default is historical all-bundled")
    p.add_argument("--persist-installed", action="store_true", help="Save newly downloaded clients in a LUKS snapshot, then unlock and verify the restarted clone")
    p.add_argument("--snapshot-prompt-reference", type=Path,
                   help="Binary RGB PPM crop of the left-aligned VGA unlock prompt (without cursor)")
    p.add_argument("--prepared-profile-fixture", action="store_true",
                   help="Boot the Imager E2E synthetic capsule; observe VGA and signal unlock-first/next in the private workdir")
    p.add_argument('--prepared-skill-fixture', action='store_true', help='Verify selected SKILL.md from the encrypted fixture')
    a = p.parse_args()
    fixture_profile = a.prepared_profile_fixture
    if a.prepared_skill_fixture and not fixture_profile:
        p.error('--prepared-skill-fixture requiere --prepared-profile-fixture')
    if fixture_profile and (a.optional_mode != 'prepared' or not a.restart_check or a.config_mode != 'custom' or a.screenshots):
        p.error('--prepared-profile-fixture requiere --optional-mode prepared --restart-check')

    if a.optional_mode == 'download' and a.restart_check and not a.persist_installed:
        p.error('La instalación en RAM no es una prueba de persistencia')
    if a.persist_installed and (a.optional_mode != 'download' or not a.restart_check or a.screenshots):
        p.error('Usa --optional-mode download --restart-check sin --screenshots para probar el guardado')
    if a.persist_installed and a.snapshot_prompt_reference is None:
        p.error('--persist-installed requiere --snapshot-prompt-reference')
    reference = ppm(a.snapshot_prompt_reference) if a.snapshot_prompt_reference else None
    a.workdir.mkdir(parents=True, exist_ok=True, mode=0o700)
    key = a.workdir / "test-key"
    if fixture_profile and not key.is_file():
        p.error('Copia la clave SSH sintética del E2E como test-key al directorio privado')
    if not key.exists():
        run("ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key))
    image = a.workdir / "vm.img"
    if image.exists():
        p.error('El directorio ya contiene un clon de QA; usa otro para conservar la evidencia')
    run("cp", "--sparse=always", "--reflink=auto", str(a.image.resolve()), str(image))
    if a.persist_installed:
        # Keep the canonical image unchanged. The real live expands DATA on its
        # own removable USB bus, as it would on a larger pendrive.
        with image.open('r+b') as writable:
            writable.truncate(20 * 1024**3)
        run(shutil.which("sgdisk") or "/usr/sbin/sgdisk", "-e", str(image), capture_output=True)
    info = subprocess.check_output([shutil.which("sgdisk") or "/usr/sbin/sgdisk", "-i", "4", str(image)], text=True)
    offset = 512 * int(next(line.split(":", 1)[1].split()[0] for line in info.splitlines() if line.startswith("First sector:")))
    password = "b8ed45e0631e4fd7" if fixture_profile else secrets.token_urlsafe(24) + ":#%$;"
    conf = configparser.ConfigParser(interpolation=None)
    conf["aguja"] = {"ssh_public_key": Path(str(key) + ".pub").read_text().strip(),
                     "ssh_password": "" if a.config_mode == "key-only" else password,
                     "hostname": "aguja-test", "persistent_home": "yes"}
    config = a.workdir / "test.conf"
    with config.open("w") as f:
        conf.write(f)
    config.chmod(0o600)
    if a.config_mode != "default" and not fixture_profile:
        run("mcopy", "-o", "-i", str(image) + "@@" + str(offset), str(config), "::aguja.conf")
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    serial = a.workdir / "serial.log"
    err = a.workdir / "qemu.log"
    cmd = ["qemu-system-x86_64", "-machine", "q35", "-accel", a.accelerator,
           "-cpu", "host" if a.accelerator == "kvm" else "max", "-smp", "2", "-m", str(a.memory),
           "-display", "none", "-monitor", "none", "-serial", "file:" + str(serial),
           "-drive", f"if=none,id=stick,file={image},format=raw", "-device", "qemu-xhci",
           "-device", "usb-storage,drive=stick,removable=true", "-boot", "order=c",
           "-netdev", f"user,id=net0,hostfwd=tcp:127.0.0.1:{port}-:22" + (",restrict=on" if fixture_profile else ""), "-device", "e1000,netdev=net0"]
    if a.firmware == "uefi":
        code = next((x for x in (Path("/usr/share/OVMF/OVMF_CODE_4M.fd"), Path("/usr/share/edk2-ovmf/x64/OVMF_CODE.4m.fd")) if x.exists()), None)
        varsrc = next((x for x in (Path("/usr/share/OVMF/OVMF_VARS_4M.fd"), Path("/usr/share/edk2-ovmf/x64/OVMF_VARS.4m.fd")) if x.exists()), None)
        if not code or not varsrc:
            raise ValueError("OVMF requerido")
        varfile = a.workdir / "OVMF_VARS.fd"
        shutil.copyfile(varsrc, varfile)
        cmd += ["-drive", f"if=pflash,format=raw,readonly=on,file={code}", "-drive", f"if=pflash,format=raw,file={varfile}"]
    qmp_path = a.workdir / "qmp.sock"
    if a.persist_installed or fixture_profile:
        cmd += ["-vga", "std", "-qmp", f"unix:{qmp_path},server=on,wait=off"]
    if a.screenshots:
        (a.workdir / "screenshots").mkdir(exist_ok=True)
        cmd += ["-vga", "std", "-qmp", f"unix:{qmp_path},server=on,wait=off"]
    known = a.workdir / "known_hosts"
    ssh = ["ssh", "-o", "StrictHostKeyChecking=accept-new", "-o", "UserKnownHostsFile=" + str(known),
           "-o", "ConnectTimeout=3", "-o", "BatchMode=yes", "-i", str(key), "-p", str(port), "aguja@127.0.0.1"]
    remote = list(ssh)
    remote_env = dict(os.environ)
    if a.config_mode == "default":
        if not shutil.which("sshpass"):
            raise ValueError("sshpass requerido para comprobar la imagen de fábrica")
        remote[remote.index("BatchMode=yes")] = "BatchMode=no"
        host = remote.pop()
        remote += ["-o", "PubkeyAuthentication=no", "-o", "PreferredAuthentications=password", host]
        remote = ["sshpass", "-e"] + remote
        remote_env["SSHPASS"] = "aguja"
    with err.open("w") as log:
        proc = subprocess.Popen(cmd, stderr=log, stdout=log)
        start = time.monotonic()
        qmp = None
        qmp_file = None
        screenshot_count = 0
        def qmp_command(command, arguments=None):
            payload = {"execute": command}
            if arguments:
                payload["arguments"] = arguments
            qmp_file.write((json.dumps(payload) + "\n").encode())
            qmp_file.flush()
            while True:
                response = json.loads(qmp_file.readline())
                if "return" in response:
                    return response["return"]
                if "error" in response:
                    raise ValueError("QMP screenshot failed: " + response["error"]["desc"])

        def connect_qmp():
            nonlocal qmp, qmp_file
            qmp = socket.socket(socket.AF_UNIX)
            qmp.settimeout(5)
            qmp.connect(str(qmp_path))
            qmp_file = qmp.makefile('rwb')
            json.loads(qmp_file.readline())
            qmp_command('qmp_capabilities')

        def type_fixture(value):
            for char in value:
                qmp_command('send-key', {'keys':[{'type':'qcode','data':char}], 'hold-time':40})
                time.sleep(0.08)
            qmp_command('send-key', {'keys':[{'type':'qcode','data':'ret'}]})

        fixture_probe = """
import json, stat
from pathlib import Path
home = Path.home()
def private_json(name):
    p = home / name
    assert stat.S_IMODE(p.stat().st_mode) == 0o600
    assert p.stat().st_uid == home.stat().st_uid
    return json.loads(p.read_bytes())
assert private_json('.claude/.credentials.json')['claudeAiOauth']['accessToken'] == 'FIXTURE-CLAUDE'
assert private_json('.claude/settings.json') == {'model':'fixture-model'}
assert private_json('.gemini/antigravity-cli/antigravity-oauth-token')['token']['access_token'] == 'FIXTURE-AGY'
assert private_json('.gemini/antigravity-cli/settings.json')['model'] == 'fixture-agy-model'
gate = json.loads(Path('/run/aguja-profile-status.json').read_bytes())
assert gate['early_gate'] and gate['protection'] == 'legacy-aes' and gate['loaded'] and not gate['locked']
"""
        if a.prepared_skill_fixture:
            fixture_probe += """
skill = home / '.claude/skills/qa-fixture/SKILL.md'
assert stat.S_IMODE(skill.stat().st_mode) == 0o600
assert skill.stat().st_uid == home.stat().st_uid
assert skill.read_text().splitlines()[-1] == 'FIXTURE-SKILL'
"""
        def check_profile():
            result = subprocess.run(remote + ['python3 -'], env=remote_env, input=fixture_probe,
                                    capture_output=True, text=True, timeout=30)
            if result.returncode:
                raise ValueError('La cápsula sintética no se aplicó como se esperaba')
            return True

        def profile_gate(phase):
            qmp_command('screendump', {'filename': str((a.workdir / ('profile-'+phase+'.png')).resolve()), 'format':'png'})
            marker = a.workdir / ('unlock-'+phase)
            if not marker.is_file():
                return False
            marker.unlink()
            result = subprocess.run(remote + ['true'], env=remote_env, stdin=subprocess.DEVNULL, capture_output=True, timeout=10)
            if result.returncode != 255:
                raise ValueError('SSH respondió antes de desbloquear el perfil')
            type_fixture(password)
            return True

        def capture_screen():
            nonlocal qmp, qmp_file, screenshot_count
            if not a.screenshots:
                return
            if qmp is None:
                if not qmp_path.exists():
                    return
                qmp = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                qmp.settimeout(5)
                qmp.connect(str(qmp_path))
                qmp_file = qmp.makefile("rwb")
                json.loads(qmp_file.readline())
                qmp_command("qmp_capabilities")
            dest = (a.workdir / "screenshots" / f"{screenshot_count:03d}.png").resolve()
            qmp_command("screendump", {"filename": str(dest), "format": "png"})
            screenshot_count += 1
        try:
            fixture_unlocked = False
            while time.monotonic() - start < a.timeout:
                if fixture_profile and not fixture_unlocked and qmp_path.exists():
                    if qmp is None:
                        connect_qmp()
                    fixture_unlocked = profile_gate('first')
                capture_screen()
                if proc.poll() is not None:
                    raise ValueError("QEMU terminó antes de SSH")
                if serial.exists() and any(marker in serial.read_text(errors="replace") for marker in ("Kernel panic", "Aguja: fallo de inicio", "Rescue Disk: fallo de inicio")):
                    raise ValueError("Arranque falló; consulta serial.log")
                result = subprocess.run(remote + ["test -f /run/aguja-ready"], env=remote_env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
                if result.returncode == 0:
                    break
                time.sleep(3)
            else:
                raise ValueError("SSH no disponible dentro del plazo; consulta serial.log")
            check = "set -e; id; sudo -n id; systemctl is-active NetworkManager ssh aguja-boot; mountpoint -q /config; mountpoint -q /data; ip -brief address; codex --version; agy --version; claude --version; test ! -e /usr/lib/aguja/tunnel.py; test ! -e /etc/systemd/system/aguja-tunnel.service; opencode --version; test -f /data/workspace/AGENTS.md; test -f /run/aguja-hostkey.pub; sudo -n test -f /data/ssh/ssh_host_ed25519_key; test $(stat -c %a /home/aguja/.ssh/authorized_keys) = 600; aguja doctor; test $(/usr/sbin/plymouth-set-default-theme) = aguja; test -f /usr/share/plymouth/themes/aguja/frame-095.png; cat /usr/share/aguja/VERSION"
            if a.optional_mode in ('factory', 'download'):
                check = check.replace('agy --version; claude --version;', 'if command -v agy >/dev/null || command -v claude >/dev/null; then exit 1; fi;')
            if fixture_profile:
                isolated_doctor = (
                    "import json,sys; d=json.load(sys.stdin); "
                    "assert d['configuration_valid'] and d['usb_configuration_mounted'] "
                    "and d['network_connected'] and d['dns_ok'] is False "
                    "and all(d['tools'].values()) and all(d['services'].values()); print(json.dumps(d))"
                )
                check = check.replace('aguja doctor;', 'aguja doctor --json | python3 -c ' + shlex.quote(isolated_doctor) + ';')
            result = subprocess.run(remote + [check], env=remote_env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
            (a.workdir / "checks.txt").write_text(result.stdout)
            (a.workdir / "checks.err").write_text(result.stderr)
            if result.returncode:
                raise ValueError("Comprobaciones del guest fallaron; consulta checks.txt/checks.err")
            report = {"firmware": a.firmware, "accelerator": a.accelerator,
                      "boot_and_checks_seconds": round(time.monotonic() - start, 1),
                      "config_mode": a.config_mode,
                      "key_auth": a.config_mode != "default", "sudo_root": True, "harness_versions": True,
                      "dhcp": True, "configuration_partition": True, "data_partition": True}
            if fixture_profile:
                if not fixture_unlocked:
                    raise ValueError('SSH inició sin pasar por el desbloqueo visual')
                report['synthetic_profile_applied'] = check_profile()
                report['vm_provider_network_blocked'] = True
                if a.prepared_skill_fixture:
                    report['synthetic_skill_applied'] = True
            safe_probe = (Path(__file__).with_name('verify-codex-safe.py')).read_bytes()
            safe_result = subprocess.run(remote + ["python3 -"], env=remote_env,
                input=safe_probe, capture_output=True, timeout=60)
            (a.workdir / 'codex-safe.json').write_bytes(safe_result.stdout)
            (a.workdir / 'codex-safe.err').write_bytes(safe_result.stderr)
            if safe_result.returncode:
                raise ValueError('Installed Codex Safe policy/sandbox failed')
            report['codex_safe'] = json.loads(safe_result.stdout)
            # Browser dependencies/private RAM handoff only; no provider login.
            browser_code = "import sys,stat,shutil;sys.path.insert(0,'/usr/lib/aguja');import auth,browser;u='https://claude.com/cai/oauth/authorize?client_id=aguja-fixture&response_type=code&code=true&state=synthetic-fixture&redirect_uri=http%3A%2F%2F127.0.0.1%3A8123%2Fcallback';s=auth.Session();assert s.offer(u);assert auth.current()['url']==u;assert stat.S_IMODE(s.directory.stat().st_mode)==0o700;assert stat.S_IMODE((s.directory/'request.json').stat().st_mode)==0o600;assert all(shutil.which(x) for x in ('chromium','Xorg','xterm','openbox','xdotool','xauth','aguja-browser-launch'));assert __import__('pathlib').Path('/usr/lib/aguja/browser-session').is_file();assert 'QR' not in ' '.join(auth.terminal_lines(auth.current(),80,24));s.close();assert auth.current() is None"
            browser_check = subprocess.run(remote + ["python3 -c " + shlex.quote(browser_code)], env=remote_env, stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
            (a.workdir / "browser-check.err").write_bytes(browser_check.stderr)
            if browser_check.returncode:
                raise ValueError("Navegador local o handoff privado falló")
            report.update(local_browser_dependencies=True, owner_only_volatile_auth=True,
                          native_loopback_callback_unchanged=True, synthetic_auth_fixture_only=True,
                          provider_consent_and_inference_tested=False)
            toolbox_probe = (Path(__file__).with_name('verify-live-toolbox.py')).read_bytes()
            toolbox_result = subprocess.run(remote + ["python3 -"], env=remote_env,
                input=toolbox_probe, capture_output=True, timeout=60)
            (a.workdir / 'toolbox.json').write_bytes(toolbox_result.stdout)
            (a.workdir / 'toolbox.err').write_bytes(toolbox_result.stderr)
            if toolbox_result.returncode:
                raise ValueError('Native virtualization or agent orientation failed')
            report['toolbox'] = json.loads(toolbox_result.stdout)
            probe = subprocess.run(remote + ["printf AGUJA_STDOUT_PROBE"], env=remote_env,
                stdin=subprocess.DEVNULL, capture_output=True, timeout=15)
            assert probe.returncode == 0 and probe.stdout == b'AGUJA_STDOUT_PROBE'
            assert b'LA AGUJA Rescue Disk' in probe.stderr and b'TOOLBOX' in probe.stderr
            report['ssh_banner_preserves_stdout'] = True
            onboarding = "set -e; test $(getent passwd aguja | cut -d: -f7) = /bin/zsh; systemctl is-active avahi-daemon; aguja status --json; aguja tools; test -s /usr/share/aguja/QUICKSTART.md; test -s /usr/share/aguja/AGENT-CONTEXT.md; test -s /etc/avahi/services/aguja-ssh.service; zsh -ic '[[ ${_comps[aguja]} == _aguja ]] && whence _zsh_autosuggest_start && whence _zsh_highlight'; avahi-browse -kprt _ssh._tcp"
            result = subprocess.run(remote + [onboarding], env=remote_env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
            (a.workdir / "onboarding.txt").write_text(result.stdout)
            if result.returncode:
                raise ValueError("Onboarding falló; consulta onboarding.txt")
            report.update(zsh_login_shell=True, command_completion=True, shell_plugins=True,
                          mdns_daemon=True, agent_guide=True, quickstart=True)
            report["mdns_ssh_service_resolved"] = any(line.startswith("=;") and ";_ssh._tcp;" in line for line in result.stdout.splitlines())
            if not report["mdns_ssh_service_resolved"]:
                raise ValueError("No se resolvió el anuncio SSH mDNS dentro del guest")
            current = next(json.loads(line) for line in result.stdout.splitlines() if line.startswith('{"hostname"'))
            if not current["connected"] or not current["mdns"]:
                raise ValueError("El estado no refleja IP y nombre mDNS actuales")
            report["current_ip_and_mdns"] = True
            login = list(remote)
            login.insert(len(login) - 1, "-tt")
            greeted = subprocess.run(login, env=remote_env, input="exit\n", capture_output=True, text=True, timeout=30)
            if greeted.returncode or not any(label in greeted.stdout for label in ("Agente remoto: aguja context", "Remote agent: aguja context")):
                raise ValueError("La bienvenida SSH interactiva no muestra handover al agente")
            report["ssh_interactive_handover"] = True
            if a.activity:
                from verify_activity import verify
                def activity_screen(name):
                    qmp_command("screendump", {"filename": str((a.workdir / "screenshots" / name).resolve()), "format": "png"})
                report["activity"] = verify(remote, remote_env, a.workdir, activity_screen if a.screenshots else None)
            if a.screenshots:
                # Allow the local autologin to reach the live dashboard after SSH comes up.
                time.sleep(4)
                capture_screen()
                qmp_command("screendump", {"filename": str((a.workdir / "screenshots/dashboard.png").resolve()), "format": "png"})
                qmp_command("send-key", {"keys": [{"type": "qcode", "data": "1"}]})
                time.sleep(2)
                for char in "aguja sta":
                    qmp_command("send-key", {"keys": [{"type": "qcode", "data": "spc" if char == " " else char}], "hold-time": 40})
                    time.sleep(0.08)
                qmp_command("send-key", {"keys": [{"type": "qcode", "data": "tab"}]})
                time.sleep(1)
                qmp_command("send-key", {"keys": [{"type": "qcode", "data": "ret"}]})
                time.sleep(3)
                qmp_command("screendump", {"filename": str((a.workdir / "screenshots/zsh-status.png").resolve()), "format": "png"})
                completion_deadline = time.monotonic()+30
                trace_check = "import sys;sys.path.insert(0,'/usr/lib/aguja');import activity;assert any(c.get('transport')=='local' and c.get('command')=='aguja status' and c.get('exit')==0 for c in activity.snapshot()['commands'])"
                while time.monotonic()<completion_deadline:
                    trace = subprocess.run(remote+["python3 -c "+shlex.quote(trace_check)],env=remote_env,capture_output=True,timeout=15)
                    if trace.returncode==0:break
                    time.sleep(1)
                else:raise ValueError("Local status command did not complete")
                # Return from the newly instrumented local shell to the panel.
                # This must retain the real VT, not silently fall back to curses
                # because the shell was nested behind an SSH-style PTY relay.
                for char in "aguja":
                    qmp_command("send-key", {"keys": [{"type": "qcode", "data": char}], "hold-time": 40})
                    time.sleep(.08)
                qmp_command("send-key", {"keys": [{"type": "qcode", "data": "ret"}]})
                time.sleep(3)
                local_check = "import sys,os,fcntl,array;sys.path.insert(0,'/usr/lib/aguja');import activity;s=activity.snapshot();assert any(x.get('transport')=='local' for x in s['sessions']);assert any(c.get('transport')=='local' and c.get('command')=='aguja status' and c.get('exit')==0 for c in s['commands']);f=os.open('/dev/tty1',os.O_RDONLY);a=array.array('i',[0]);fcntl.ioctl(f,0x4B3B,a);os.close(f);assert a[0]==1"
                graphical_deadline=time.monotonic()+20
                while time.monotonic()<graphical_deadline:
                    local_result = subprocess.run(remote + ["sudo -n python3 -c " + shlex.quote(local_check)], env=remote_env, capture_output=True, timeout=15)
                    if local_result.returncode==0:break
                    time.sleep(1)
                (a.workdir / "local-panel-check.err").write_bytes(local_result.stderr)
                if local_result.returncode:
                    qmp_command('screendump',{'filename':str((a.workdir/'screenshots/local-panel-failed.png').resolve()),'format':'png'})
                    diagnostic="import sys,os,json,pathlib;sys.path.insert(0,'/usr/lib/aguja');import activity;p=activity.read_processes();rows=[];allowed={'AGUJA_LOCAL_CONSOLE','AGUJA_CONSOLE_TTY','AGUJA_SESSION_ID','TERM'};[(rows.append({'command':r['command'],'env':{x.split('=',1)[0]:x.split('=',1)[1] for x in pathlib.Path('/proc/'+str(pid)+'/environ').read_bytes().decode(errors='replace').split('\\0') if '=' in x and x.split('=',1)[0] in allowed}})) for pid,r in p.items() if r['command'] in ('/usr/bin/python3 /usr/local/bin/aguja','/bin/zsh -l','/usr/bin/python3 /usr/lib/aguja/console_session.py')];print(json.dumps(rows))"
                    detail=subprocess.run(remote+['sudo -n python3 -c '+shlex.quote(diagnostic)],env=remote_env,capture_output=True,timeout=20)
                    (a.workdir/'local-panel-diagnostic.json').write_bytes(detail.stdout)
                    raise ValueError("Local shell trace or graphical panel reopening failed")
                qmp_command("screendump", {"filename": str((a.workdir / "screenshots/local-panel-reopened.png").resolve()), "format": "png"})
                # Exercise the real framebuffer dialogs without signing into AI.
                qmp_command('send-key',{'keys':[{'type':'qcode','data':'d'}]});time.sleep(3)
                qmp_command('screendump',{'filename':str((a.workdir/'screenshots/donation.png').resolve()),'format':'png'})
                qmp_command('send-key',{'keys':[{'type':'qcode','data':'esc'}]});time.sleep(2)
                qmp_command('send-key',{'keys':[{'type':'qcode','data':'4'}]});time.sleep(3)
                qmp_command('screendump',{'filename':str((a.workdir/'screenshots/safe-mode-default.png').resolve()),'format':'png'})
                qmp_command('send-key',{'keys':[{'type':'qcode','data':'esc'}]});time.sleep(2)
                report.update(local_console_command_trace=True, local_panel_reopens_graphically=True, donation_dialog_rendered=True, harness_mode_dialog_rendered=True)
                report["screenshots_captured"] = screenshot_count
                report["plymouth_theme_installed"] = True
            if a.config_mode == "default":
                report["default_password_auth"] = True
            elif a.config_mode == "key-only":
                report["key_only_mode"] = True
                pwssh = list(ssh)
                pwssh[pwssh.index("BatchMode=yes")] = "BatchMode=no"
                host = pwssh.pop()
                pwssh += ["-o", "PubkeyAuthentication=no", "-o", "PreferredAuthentications=password", host, "true"]
                attempt = subprocess.run(["sshpass", "-e"] + pwssh, env=dict(os.environ, SSHPASS="aguja"), stdin=subprocess.DEVNULL, capture_output=True, timeout=15)
                if attempt.returncode == 0:
                    raise ValueError("Modo clave-only aceptó la contraseña de fábrica")
                report["default_password_rejected"] = True
            elif shutil.which("sshpass"):
                # No credentials on argv or in test output.
                pwssh = [v for v in ssh]
                pwssh[pwssh.index("BatchMode=yes")] = "BatchMode=no"
                pwssh += ["-o", "PubkeyAuthentication=no", "-o", "PreferredAuthentications=password"]
                # SSH options must precede the host.
                host = pwssh.pop(pwssh.index("aguja@127.0.0.1"))
                run("sshpass", "-e", *(pwssh + [host, "true"]), env=dict(os.environ, SSHPASS=password), stdin=subprocess.DEVNULL, capture_output=True)
                report["password_auth"] = True
            else:
                report["password_auth"] = "not tested (sshpass missing)"
            offline = "sudo -n unshare -n runuser -u aguja -- env -i HOME=/home/aguja PATH=/usr/local/bin:/usr/bin:/bin TERM=dumb sh -c 'set -e; codex --version; agy --version; claude --version; opencode --version'"
            if a.optional_mode == 'download':
                for provider in ('claude', 'antigravity'):
                    result = subprocess.run(remote + ['aguja install-agent '+provider], env=remote_env, stdin=subprocess.DEVNULL, capture_output=True, timeout=300)
                    (a.workdir / ('install-'+provider+'.log')).write_bytes(result.stdout+result.stderr)
                    if result.returncode:
                        raise ValueError('Falló la instalación oficial: '+provider)
            if a.optional_mode == 'factory':
                offline = offline.replace('agy --version; claude --version;', 'if command -v agy >/dev/null || command -v claude >/dev/null; then exit 1; fi;')
            result = subprocess.run(remote + [offline], env=remote_env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
            (a.workdir / "offline-cli-versions.txt").write_text(result.stdout)
            if result.returncode:
                raise ValueError("Un CLI no ejecuta su versión sin red")
            report['core_clis_without_network' if a.optional_mode == 'factory' else 'all_four_clis_without_network'] = True
            report['optional_mode'] = a.optional_mode
            if a.persist_installed:
                # A fixture password goes to the isolated worker's stdin only.
                # Hex digits are supported by the boot keyboard layout.
                password_fixture = secrets.token_hex(8)
                # The boot-time update inventory can briefly hold the shared
                # update lock. Retry only this pre-transaction failure.
                save_deadline = time.monotonic() + 180
                with (a.workdir / 'persist.log').open('w') as persist_log:
                    while True:
                        save = subprocess.run(remote + ['sudo -n unshare --mount --propagation private /usr/bin/python3 /usr/lib/aguja/persistence.py worker'],
                            env=remote_env, input=json.dumps({'password':password_fixture}), capture_output=True, text=True, timeout=1000)
                        persist_log.write(save.stdout + save.stderr)
                        persist_log.flush()
                        try:
                            events = [json.loads(line) for line in save.stdout.splitlines() if line.strip()]
                        except ValueError:
                            events = []
                        busy = events == [{'stage': 'failed', 'error': 'Ya hay una operación de actualización en curso; espera a que termine.'}]
                        if save.returncode != 1 or not busy or time.monotonic() >= save_deadline:
                            break
                        time.sleep(5)
                if save.returncode:
                    raise ValueError('Falló el guardado cifrado; consulta persist.log')
                report['encrypted_snapshot_saved'] = True
                connect_qmp()
            if a.restart_check:
                old_boot = subprocess.check_output(remote + ['cat /proc/sys/kernel/random/boot_id'], env=remote_env, stdin=subprocess.DEVNULL, text=True).strip()
                subprocess.run(remote + ['sudo -n systemctl reboot'], env=remote_env, stdin=subprocess.DEVNULL, capture_output=True, timeout=15)
                restart_deadline = time.monotonic() + a.timeout
                sent_password = False
                while time.monotonic() < restart_deadline:
                    if proc.poll() is not None:
                        raise ValueError('QEMU terminó antes de reiniciar el clon')
                    if a.persist_installed and not sent_password:
                        frame = (a.workdir / 'snapshot-prompt.ppm').resolve()
                        qmp_command('screendump', {'filename': str(frame)})
                        if visible_prompt(frame, reference):
                            type_fixture(password_fixture)
                            sent_password = True
                    elif fixture_profile and not sent_password:
                        sent_password = profile_gate('next')
                    result = subprocess.run(remote + ['test -f /run/aguja-ready && cat /proc/sys/kernel/random/boot_id'], env=remote_env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=10)
                    if result.returncode == 0 and result.stdout.strip() != old_boot:
                        break
                    time.sleep(3)
                else:
                    raise ValueError('El clon no volvió tras el reinicio' + (' tras enviar la frase a VGA' if sent_password else ' (no se reconoció el aviso VGA)' if a.persist_installed else ''))
                after_check = check
                if a.persist_installed:
                    if not sent_password:
                        raise ValueError('El reinicio no observó el desbloqueo cifrado')
                    after_check = 'set -e; sudo -n cryptsetup status aguja-snapshot-root; aguja doctor'
                result = subprocess.run(remote + [after_check + ' && ' + offline], env=remote_env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=180)
                (a.workdir / 'restart-checks.txt').write_text(result.stdout)
                (a.workdir / 'restart-checks.err').write_text(result.stderr)
                if result.returncode:
                    raise ValueError('Comprobaciones tras reiniciar fallaron')
                safe_restarted = subprocess.run(remote + ["python3 -"], env=remote_env,
                    input=safe_probe, capture_output=True, timeout=60)
                (a.workdir / 'codex-safe-restart.json').write_bytes(safe_restarted.stdout)
                (a.workdir / 'codex-safe-restart.err').write_bytes(safe_restarted.stderr)
                if safe_restarted.returncode:
                    raise ValueError('Codex Safe policy/sandbox did not survive reboot')
                report['codex_safe_after_restart'] = json.loads(safe_restarted.stdout)
                if fixture_profile:
                    if not sent_password:
                        raise ValueError('El reinicio se saltó el gate de la cápsula')
                    report['synthetic_profile_applied_after_restart'] = check_profile()
                    if a.prepared_skill_fixture:
                        report['synthetic_skill_applied_after_restart'] = True
                report['restart_and_cli_persistence'] = True
                if a.persist_installed:
                    report['both_downloaded_clients_survived_encrypted_reboot'] = True
            (a.workdir / "result.json").write_text(json.dumps(report, indent=2))
            print(json.dumps(report), flush=True)
            subprocess.run(remote + ["sudo -n poweroff"], env=remote_env, stdin=subprocess.DEVNULL, capture_output=True)
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                proc.terminate()
                proc.wait(timeout=10)
        finally:
            if qmp_file is not None:
                qmp_file.close()
            if qmp is not None:
                qmp.close()
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=10)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        # Errors expose only command/paths, never the configuration or password.
        print("VM smoke no completado: " + str(e), file=sys.stderr)
        sys.exit(1)
