"""Install explicitly selected, pinned Linux clients without importing credentials."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile

import update_sources

APPS = {
    'claude': ('Claude Code', 'claude_native', 'claude', 'package/claude'),
    'antigravity': ('Antigravity', 'antigravity', 'agy', 'antigravity'),
}
LOCK = Path('/usr/share/aguja/harnesses.json')
CFG = Path('/config')
CLI = '/usr/local/bin/aguja'
CHUNK_SIZE = 8 * 1024**2
MAX_CHUNKS = 30
MAX_BINARY = 512 * 1024**2


def copy_prepared(name, target, expected, cfg=CFG):
    """Read only fixed regular files; trust the factory digest, never CFG metadata."""
    prefix = 'aguja-cli-' + name
    parts = sorted(cfg.glob(prefix + '-*.bin'))
    if not parts:
        return False
    if len(parts) > MAX_CHUNKS:
        raise ValueError('Demasiadas partes del arnés preparado')
    digest = hashlib.sha512()
    with target.open('xb') as output:
        for index, part in enumerate(parts):
            if part.name != f'{prefix}-{index:02}.bin':
                raise ValueError('Faltan partes del arnés preparado')
            with os.fdopen(os.open(part, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as source:
                info = os.fstat(source.fileno())
                if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= CHUNK_SIZE:
                    raise ValueError('Parte del arnés preparada no válida')
                data = source.read(CHUNK_SIZE + 1)
                if len(data) != info.st_size or (index < len(parts) - 1 and len(data) != CHUNK_SIZE):
                    raise ValueError('Parte incompleta del arnés')
                digest.update(data)
                output.write(data)
    if digest.hexdigest() != expected:
        raise ValueError('El arnés preparado no coincide con el hash oficial fijado')
    return True


def extract_binary(archive, member, destination):
    with tarfile.open(archive, 'r:gz') as package:
        entry = package.getmember(member)
        if not entry.isfile() or not 0 < entry.size <= MAX_BINARY:
            raise ValueError('Binario no válido en el paquete oficial')
        with package.extractfile(entry) as source, destination.open('xb') as output:
            shutil.copyfileobj(source, output, 1024**2)
            output.flush()
            os.fsync(output.fileno())
    destination.chmod(0o755)


def install(name, prepared_only=False):
    label, key, binary, member = APPS[name]
    if os.geteuid() != 0:
        args = ['sudo', '-n', CLI, 'install-agent', name]
        return subprocess.call(args + (['--prepared-only'] if prepared_only else []))
    descriptor = json.loads(LOCK.read_text())[key]
    expected = descriptor['sha512']
    if not re.fullmatch('[a-f0-9]{128}', expected):
        raise ValueError('Lock de cliente no válido')
    with open('/run/aguja-optional-harness.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        link = Path('/usr/local/bin') / binary
        if link.is_file():
            return 0
        if link.is_symlink() or link.exists():
            raise ValueError('Destino de instalación inesperado')
        parent = Path('/opt/aguja/agents')
        parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='.install-', dir=parent) as work:
            folder = Path(work)
            archive = folder / 'official.tgz'
            from_usb = os.path.ismount(CFG) and copy_prepared(name, archive, expected)
            if not from_usb:
                if prepared_only:
                    return 127
                print(f'Descargando {label} {descriptor["version"]} desde su proveedor…', flush=True)
                update_sources.fetch(descriptor['url'], archive, 'sha512', expected)
            staged = folder / binary
            extract_binary(archive, member, staged)
            # Verify without credentials, network access from a provider session,
            # or root execution. Only the version command is invoked.
            folder.chmod(0o711)
            result = subprocess.run(
                ['/usr/sbin/runuser', '-u', 'aguja', '--', '/usr/bin/env', '-i',
                 'HOME=/nonexistent', 'PATH=/usr/bin:/bin', str(staged), '--version'],
                capture_output=True, text=True, timeout=45, check=True)
            version = descriptor['version']
            if result.stdout.strip() != (version + ' (Claude Code)' if name == 'claude' else version):
                raise ValueError('La versión instalada no coincide con la fijada')
            destination = parent / name
            destination.mkdir(exist_ok=True)
            destination.chmod(0o755)
            with tarfile.open(archive, 'r:gz') as package:
                for entry_name in ('package/LICENSE.md', 'package/README.md', 'package/package.json'):
                    try:
                        entry = package.getmember(entry_name)
                    except KeyError:
                        continue
                    if not entry.isfile() or not 0 < entry.size <= 1024**2:
                        raise ValueError('Metadatos no válidos en el paquete oficial')
                    metadata = destination / Path(entry_name).name
                    metadata.write_bytes(package.extractfile(entry).read())
                    metadata.chmod(0o644)
            target = destination / binary
            os.replace(staged, target)
            link.symlink_to(target)
    print(f'{label} {version} instalado y verificado.', flush=True)
    return 0


def install_prepared_at_boot():
    if not os.path.ismount(CFG):
        return
    for name in APPS:
        if not any(CFG.glob('aguja-cli-' + name + '-*.bin')):
            continue
        try:
            install(name, prepared_only=True)
        except (OSError, ValueError, subprocess.SubprocessError, tarfile.TarError, KeyError):
            print(f'No se pudo verificar el arnés preparado: {name}. El arranque continúa.', flush=True)


def offer(name):
    """Interactive entry used only after the user picks a missing app."""
    if not sys.stdin.isatty():
        print(f'No está instalado. Ejecuta {CLI} install-agent {name}.', file=sys.stderr)
        return 127
    try:
        # The Imager stages an archive only after user opt-in. Prefer it offline.
        prepared = install(name, prepared_only=True)
        if prepared != 127:
            return prepared
        label = APPS[name][0]
        if input(f'Instalar {label} desde su proveedor e iniciar sesión [s/N]: ').strip().lower() not in ('s', 'sí', 'y', 'yes'):
            return 130
        result = install(name)
        if result:
            return result
        login = subprocess.call([CLI, 'login', name])
        status = subprocess.run([CLI, 'persist', 'status', '--json'], capture_output=True, text=True)
        if status.returncode == 0 and json.loads(status.stdout).get('available'):
            if input('¿Guardar en este USB cifrado para el próximo arranque? [s/N]: ').strip().lower() in ('s', 'sí', 'y', 'yes'):
                saved = subprocess.call([CLI, 'persist', 'save'])
                if saved:
                    print('No se guardó: la instalación sigue disponible en esta sesión.', file=sys.stderr)
                    return saved
                return login
        print('Instalación disponible solo en esta sesión. Las ISO no admiten guardado.')
        return login
    except (OSError, ValueError, subprocess.SubprocessError, tarfile.TarError, KeyError) as error:
        print(f'No se completó la instalación: {error}', file=sys.stderr)
        return 1
