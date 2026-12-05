#!/usr/bin/python3
"""Full-screen local rescue cockpit and a concise SSH handover."""
import curses
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import time
import threading

import network
from i18n import result_text, t

MASCOT = (
    "       .-.       ",
    "      /   \\      ",
    "   (o)| O |(o)   ",
    "      \\~^~/      ",
    "       | |       ",
    "       | |       ",
    "       \\ /       ",
    "        V        ",
)

# One source of truth for labels, keyboard navigation and pointer hit targets.
MENU = (
    ('shell', '1', 'Consola Zsh', 'Terminal y sesiones tmux', 'TRABAJAR'),
    ('agents', 'A', 'Agentes IA', 'Codex · Claude · Antigravity · OpenCode', 'TRABAJAR'),
    ('web', 'V', 'Navegador web', 'Abrir directamente · navegación y OAuth', 'TRABAJAR'),
    ('files', 'E', 'Archivos · root', 'Thunar · montar, desmontar y gestionar archivos', 'TRABAJAR'),
    ('connections', '2', 'Conexiones', 'Internet · Tailscale / Headscale · Cloud y NAS', 'CONECTAR'),
    ('tools', '3', 'Herramientas y respaldo', 'Misiones · métodos · diagnóstico', 'TRABAJAR'),
    ('update', 'T', 'Actualizaciones', 'Instalar actualizaciones en esta sesión', 'SISTEMA'),
    ('persist', 'P', 'Persistir cambios', 'Guardar el live completo en el pendrive · progreso', 'SISTEMA'),
    ('power', 'X', 'Apagar equipo', 'Apagar · reiniciar · persistir antes de salir', 'SISTEMA'),
    ('settings', 'I', 'Ajustes', 'Idioma y teclado · contraseña SSH · proyecto', 'SISTEMA'),
)

MENU_ACTIONS = tuple(row[0] for row in MENU)


def menu_choices():
    return [key + '  ' + t(label) for _, key, label, _, _ in MENU]


def menu_window(selected, capacity):
    capacity = max(1, capacity)
    start = max(0, min(selected - capacity // 2, len(MENU) - capacity))
    return range(start, min(len(MENU), start + capacity))


def version():
    try:
        return Path("/usr/share/aguja/VERSION").read_text().strip()
    except OSError:
        return t("desarrollo")


def ssh_command(address, port):
    option = "" if str(port) == "22" else " -p " + str(port)
    return "ssh" + option + " aguja@" + address


def auth_label(mode):
    return {"locked": t("SSH bloqueado · revisa el desbloqueo al arrancar"), "default": t("Usuario: aguja  |  Contraseña de fábrica: aguja"),
            "custom": t("Usuario: aguja  |  Contraseña personalizada (no se muestra)"),
            "key": t("Usuario: aguja  |  Acceso por tu clave pública SSH")}.get(mode, t("Usuario: aguja  |  Consulta aguja doctor"))


def update_notice():
    try:
        import json
        job=json.loads(Path('/run/aguja-update-job.json').read_text()) if Path('/run/aguja-update-job.json').exists() else {}
        if job.get('state') in ('queued','running'):
            return t('Buscando actualizaciones en segundo plano · T para ver') if job.get('operation')=='check' else t('Actualizando en segundo plano · T para ver progreso')
        if job.get('operation')=='apply' and job.get('state') in ('done','failed'):
            if not job.get('ok'):return t('Actualización no completada · T para ver causa y resultado')
            return t('Actualizaciones guardadas y verificadas · reinicio pendiente') if job.get('reboot_required') else t('Actualización terminada · T para ver')
        state=json.loads(Path('/run/aguja-update-status.json').read_text())
        return t('Actualizaciones disponibles: {count} · aguja update menu').format(count=state['available_count']) if state['available_count'] else t('Consulta de actualizaciones incompleta · aguja update menu') if state.get('partial') else ''
    except (OSError,ValueError,KeyError):return ''

def banner(current=None, compact=False):
    current = current or network.state()
    print("\n"+t("LA AGUJA RESCUE DISK")+" · " + version() + t("   /   Agujita lista para el rescate"))
    if not compact:
        for line in MASCOT:
            print(line)
    print(t("Una pequeña entrada. Grandes posibilidades.")+"\n")
    if update_notice():print(update_notice())
    addresses = current["addresses"]
    if addresses:
        print("IP: " + "  ".join(a["ip"] for a in addresses))
        print(t("ENTRA POR SSH: ") + ssh_command(addresses[0]["ip"], current["ssh_port"]))
    else:
        print(t("SIN IP DE RED · conectar Wi-Fi: aguja wifi · Ethernet: conecta el cable"))
    ts = current.get("tailscale")
    if ts and ts.get("connected") and ts.get("ipv4"):
        server_label = ts.get("login_server", "Tailscale")
        print(t("RED PRIVADA TAILSCALE: ") + f"{ts['ipv4']} ({server_label})")
        print(t("SSH POR TAILSCALE: ") + ssh_command(ts["ipv4"], current["ssh_port"]))
    if current["mdns"]:
        print(t("NOMBRE EN LA LAN: ") + ssh_command(current["mdns"], current["ssh_port"]))
    print("SSH: " + (t("listo") if current["ssh_active"] else t("iniciando / revisar aguja doctor")))
    print(auth_label(current["ssh_auth_mode"]))
    print(t("\nTerminal: Tab completa · flecha derecha acepta sugerencias · Ctrl-R busca historial"))
    print(t("Ayuda: aguja help  |  Red: aguja wifi  |  Estado: aguja status"))
    print(t("Agente remoto: aguja context  |  Herramientas: aguja tools  |  Root: sudo -n"))
    print(t("Trabajo: ") + current["workspace"] + "\n")


def activity_snapshot():
    try:
        import activity
        return activity.snapshot()
    except (ImportError, OSError, ValueError, RuntimeError):
        return {"sessions": [], "events": [], "processes": []}


def draw(screen, current, countdown=0, selected=0, activity=None,
         paused=False, scroll=0, view="help", stats=None, tick=0, control=None):
    """Full-width text alternative for serial, SSH and unsupported framebuffers."""
    import display
    screen.erase()
    height, width = screen.getmaxyx()
    activity = activity or {}
    if control:
        activity = control.data(activity)
    stats = stats or {}
    cyan = curses.color_pair(1) | curses.A_BOLD
    gold = curses.color_pair(2) | curses.A_BOLD
    def line(y, text, color=0, x=2, limit=None):
        if 0 <= y < height-1 and 0 <= x < width-1:
            try:
                screen.addnstr(y, x, display.clean(text).replace("\n", " "),
                               max(0,min(width-x-1, limit if limit is not None else width)),color)
            except curses.error:
                pass
    line(0, t("LA AGUJA RESCUE DISK")+"  /  " + version() + t("  /  Consola de rescate") + (" · "+update_notice() if update_notice() else ""), cyan)
    addresses = current.get("addresses", [])
    ts = current.get("tailscale")
    if ts and ts.get("connected") and ts.get("ipv4"):
        line(2, ssh_command(ts["ipv4"], current.get("ssh_port", 22)) + f"  (Tailscale)", gold)
    elif addresses:
        line(2, ssh_command(addresses[0]["ip"], current.get("ssh_port", 22)), gold)
    else:
        line(2, t('SIN RED · Wi-Fi en {countdown}s', countdown=countdown) if countdown else t("SIN RED · W: Wi-Fi / conecta Ethernet"), gold)
    line(3, "SSH " + (t("listo") if current.get("ssh_active") else t("iniciando")) + "  |  " + (current.get("mdns") or t("mDNS esperando")) +
         f"  |  CPU {stats.get('cpu',0)}%  RAM {stats.get('ram',0)}%",cyan)
    line(4,auth_label(current.get("ssh_auth_mode")),curses.A_DIM)
    line(6, (t("PAUSADA · P continúa") if paused else t("ACTIVIDAD REMOTA EN DIRECTO")) + t('  /  {count} sesión(es)', count=len(display.active_sessions(activity))),cyan)
    side = width >= 110 and view in ("activity", "commands")
    stream_width = width-40 if side else width-4
    capacity = max(0,height-13)
    if view == "commands":
        import panel_state
        commands = activity.get('commands', [])
        chosen = control.selected_command(activity) if control else commands[-1] if commands else None
        if chosen and control and control.detail:
            rows = [chosen.get('title',''), chosen.get('command',''),
                    result_text(chosen.get('result',t('En curso')))+' · '+panel_state.command_duration(chosen,time.time()),
                    'ID: '+chosen.get('id','')+' · '+chosen.get('transport','ssh'),
                     t('Ejecuta: ')+chosen.get('user','aguja')+' @ '+chosen.get('peer',''),
                    t('Salida del comando · credenciales ocultas:')]
            rows += [e.get('text','') for e in activity.get('events',[]) if e.get('kind')=='output' and e.get('command_id')==chosen.get('id')]
            rows=panel_state.wrap_lines(rows,max(1,stream_width-2))
            control.bound_scroll(len(rows),capacity)
            for i,row in enumerate(rows[control.scroll:control.scroll+capacity]):line(8+i,row,limit=stream_width)
        else:
            n=max(1,capacity//3)
            index=commands.index(chosen) if chosen else 0
            start=max(0,min(index-n//2,len(commands)-n))
            for i,c in enumerate(commands[start:start+n]):
                prefix='> ' if c==chosen else '  '
                line(8+3*i,prefix+c.get('title',''),gold if c==chosen else 0,limit=stream_width)
                line(9+3*i,'  '+result_text(c.get('result',t('En curso')))+' · '+panel_state.command_duration(c,time.time()),cyan,limit=stream_width)
                line(10+3*i,'  '+c.get('command','').replace('\n',' ↵ '),curses.A_DIM,limit=stream_width)
        if not commands:line(8,t('Esperando tareas · aguja run --label "Memoria" -- free -h'),cyan,limit=stream_width)
    elif view == "auth":
        import auth
        record=auth.current()
        if record:
            line(7,t('ACCESO: ')+record['provider'],gold)
            try:rows=auth.terminal_lines(record,stream_width,height-8)
            except (ImportError,ValueError):rows=[t('Navegador no disponible; conserva el enlace original.')]
            if rows and rows[0].startswith('\x1b') and curses.has_colors():
                curses.init_pair(3,curses.COLOR_BLACK,curses.COLOR_WHITE)
                for i,row in enumerate(rows):line(8+i,row,curses.color_pair(3))
            else:
                for i,row in enumerate(rows[:capacity]):line(8+i,row)
        else:line(8,t('Sin acceso pendiente. Inicia aguja login claude / antigravity.'),cyan)
        line(height-4,t('A / Esc: volver · navegador en el agente: Ctrl+] · pega el código allí'),gold)
    elif view == "help":
        options = menu_choices()
        for row, i in enumerate(menu_window(selected, capacity)):
            line(8+row,('> ' if selected==i else '  ')+options[i],gold if selected==i else 0)
    elif view == "processes":
        rows = display.process_rows(activity.get("processes",[]))
        for i,(text,state) in enumerate(rows[scroll:scroll+capacity]):
            line(8+i,text+"  ["+state+"]",limit=stream_width)
        if not rows:
            line(8,t("Sin procesos remotos activos."),curses.A_DIM)
    else:
        rows = display.event_rows(activity.get("events",[]))
        wrapped = []
        chars = max(12,stream_width-12)
        for stamp,text,kind in rows:
            wrapped.extend((stamp if i==0 else '',text[i:i+chars],kind) for i in range(0,max(1,len(text)),chars))
        end=max(0,len(wrapped)-scroll)
        for i,(stamp,text,kind) in enumerate(wrapped[max(0,end-capacity):end]):
            line(8+i,stamp+"  "+text,gold if kind=="command" else cyan if kind=="connect" else 0,limit=stream_width)
        if not wrapped:
            line(8,t("Esperando conexión SSH. Los comandos y resultados aparecerán aquí."),curses.A_DIM)
            line(10,t("H: ayuda y herramientas · W: conectar Wi-Fi · Q: consola local"),curses.A_DIM)
        if side:
            x=width-36
            line(7,t("PROCESOS"),cyan,x,34)
            for i,(text,state) in enumerate(display.process_rows(activity.get('processes',[]))[:max(0,capacity-7)]):
                line(9+i,text,0,x,34)
            for i,art in enumerate(MASCOT[-5:]):
                line(height-9+i,art,gold,x+8,24)
    line(height-3,t('↑↓ Elegir / desplazar · Enter / clic Desplegar · Esc Plegar · PgUp/PgDn · S Sesión · F Fallos · B Sondeos · L Directo · Tab Vistas · Q Consola'),curses.A_DIM)
    line(height-2,t("1 Consola · A Agentes · V Navegador · E Archivos · 2 Conexiones · 3 Herramientas · T Actualizaciones · I Ajustes"),curses.A_DIM)
    screen.refresh()


def choose(screen, auto_setup=False, delay=12, auth_view=False):
    import display
    from panel_state import PanelState
    control = PanelState()
    if auth_view:control.view="auth"
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    if curses.has_colors():
        curses.start_color()
        curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_WHITE, -1)
        curses.init_pair(2, curses.COLOR_MAGENTA, -1)
    # Fast input polling; expensive layout/font work is cached independently.
    screen.timeout(20)
    try:curses.mousemask(curses.ALL_MOUSE_EVENTS | curses.REPORT_MOUSE_POSITION)
    except curses.error:pass
    start = time.monotonic()
    selection, scroll = 0, 0
    paused = False
    current, snapshot = {}, {}
    next_network = next_activity = next_stats = 0
    network_worker=None;network_result=[]
    def refresh_network():
        try:network_result.append(network.state())
        except Exception:pass
    resources = display.ResourceStats()
    stats = {}
    fb = None
    pointer = None
    painter = display.PointerPainter()
    rendered = None
    previous_term = signal.getsignal(signal.SIGTERM)
    def stop(signum, frame):
        raise SystemExit(128+signum)
    signal.signal(signal.SIGTERM, stop)
    try:
        try:
            from PIL import Image  # optional: curses works without Pillow
            fb = display.Framebuffer()
            from pointer import Pointer
            pointer = Pointer(fb.width,fb.height)
        except (ImportError, OSError, ValueError, RuntimeError):
            pass
        while True:
            now = time.monotonic()
            if now >= next_network:
                if network_worker is None or not network_worker.is_alive():
                    network_worker=threading.Thread(target=refresh_network,daemon=True);network_worker.start()
                next_network = now+3
            if network_result:
                current=network_result.pop();network_result.clear()
            current['update_notice'] = update_notice()
            if now >= next_activity:
                live = activity_snapshot()
                if not paused:
                    snapshot = live
                else:
                    snapshot = dict(snapshot, sessions=live.get("sessions",[]), processes=live.get("processes",[]))
                next_activity = now+.4
            if now >= next_stats:
                stats = resources.sample()
                next_stats = now+1
            remaining = 0
            if fb:
                try:
                    if pointer:
                        for event in pointer.poll():
                            action = display.pointer_action(control,snapshot,event,fb.width,fb.height)
                            if action is not None:return action
                    signature=(int((now-start)/2),selection,paused,repr(control.__dict__),current.get('update_notice'))
                    if signature != rendered:
                        if control.view=='auth':
                            import auth
                            pixels=auth.render(fb.width,fb.height,auth.current())
                        else:
                            pixels=display.render(fb.width,fb.height,current,snapshot,tick=int(now-start),
                                   paused=paused,scroll=control.scroll,view=control.view,selected=selection,
                                   countdown=remaining,stats=stats,release=version(),control=control)
                        painter.base=pixels;rendered=signature;painter.reset=True
                    painter.present(fb,pointer.position if pointer else None)
                except (OSError, ValueError):
                    fb.close()
                    fb = None
                    if pointer:pointer.close();pointer=None
            if fb is None:
                draw(screen,current,remaining,selection,activity=snapshot,paused=paused,
                     scroll=control.scroll,view=control.view,stats=stats,tick=now-start,control=control)

            key = screen.getch()
            if key == curses.KEY_MOUSE:
                try:
                    _,mx,my,_,buttons=curses.getmouse()
                    if buttons & curses.BUTTON4_PRESSED:control.key('up',snapshot)
                    elif buttons & getattr(curses,'BUTTON5_PRESSED',0):control.key('down',snapshot)
                    elif buttons & curses.BUTTON3_PRESSED:control.key('back',snapshot)
                    elif buttons & (curses.BUTTON1_CLICKED|curses.BUTTON1_PRESSED) and control.view=='help':
                        height,width=screen.getmaxyx()
                        indices=list(menu_window(selection,max(0,height-13)))
                        row=my-8
                        if 0<=row<len(indices):return MENU_ACTIONS[indices[row]]
                    elif buttons & (curses.BUTTON1_CLICKED|curses.BUTTON1_PRESSED|curses.BUTTON1_DOUBLE_CLICKED) and control.view=='commands':
                        if control.detail:control.key('back',snapshot)
                        else:
                            import panel_state
                            height,width=screen.getmaxyx()
                            capacity=max(1,max(0,height-13)//3)
                            commands=panel_state.command_window(control.data(snapshot).get('commands',[]),control.selected,capacity)
                            index=(my-8)//3
                            if 8<=my<height-5 and 0<=index<len(commands):control.select(commands[index]['id'],expand=True)
                except curses.error:pass
            elif key in (curses.KEY_UP,curses.KEY_DOWN,curses.KEY_LEFT,curses.KEY_RIGHT):
                if control.view == 'help':
                    movement = {curses.KEY_UP:-1,curses.KEY_DOWN:1,curses.KEY_LEFT:-1,curses.KEY_RIGHT:1}[key]
                    selection = (selection+movement)%len(MENU_ACTIONS)
                else:
                    control.key({curses.KEY_UP:'up',curses.KEY_DOWN:'down',curses.KEY_LEFT:'previous',curses.KEY_RIGHT:'next'}[key],snapshot)
            elif key in (10,13):
                if control.view == "help":
                    return MENU_ACTIONS[selection]
                control.key('detail',snapshot)
            elif key in (ord('a'),ord('A')):
                if control.view=='help':return 'agents'
                control.view='commands' if control.view=='auth' else 'auth'
            elif key == 27 and control.view=='auth':
                if auth_view:return 'shell'
                control.view='commands'
            elif key == 27 and control.detail:
                control.key('back',snapshot)
            elif key in (ord("q"),ord("Q"),ord("1"),27):
                return "shell"
            elif key in (ord("w"),ord("W"),ord("2")):
                return "connections"
            elif key in (ord("h"),ord("H")):
                control.view = "help"
            elif key == ord("3"):
                return "tools"
            elif key in (ord("4"),ord("5"),ord("6"),ord("7")):
                return ("codex","antigravity","claude","opencode")[key-ord("4")]
            elif key == ord("8"):
                return "doctor"
            elif key in (ord("r"),ord("R")):
                return "remote"
            elif key in (ord('x'),ord('X')):
                return 'power'
            elif key in (ord('i'),ord('I')):
                return 'settings'
            elif key in (ord('e'),ord('E')):
                return 'files'
            elif key in (ord('g'),ord('G')):
                return 'agents'
            elif key in (ord('v'),ord('V')):
                return 'web'
            elif key in (ord('c'),ord('C')):
                return 'backup'
            elif key in (ord('n'),ord('N')):
                return 'storage'
            elif key in (ord('t'),ord('T')):
                return 'update'
            elif key in (ord('d'),ord('D')):
                return 'donate'
            elif key == ord("9"):
                return "password"
            elif key in (ord("p"),ord("P")):
                if control.view=='help':return 'persist'
                paused = not paused
                next_activity = 0
            elif key == curses.KEY_PPAGE:
                paused = True
                control.key('pageup',snapshot)
            elif key == curses.KEY_NPAGE:
                control.key('pagedown',snapshot)
            elif key == curses.KEY_HOME:
                control.key('home',snapshot)
            elif key == curses.KEY_END and control.detail:
                control.key('end',snapshot)
            elif key == 9:
                if control.view=='auth':control.view='commands'
                else:control.key('tab',snapshot)
            elif key in (ord('s'),ord('S')):
                control.key('sessions',snapshot)
            elif key in (ord('f'),ord('F')):
                control.key('failures',snapshot)
            elif key in (ord('b'),ord('B')):
                control.key('technical',snapshot)
            elif key in (ord('l'),ord('L'),curses.KEY_END):
                control.key('live',snapshot)
                paused = False
                next_activity = 0
    finally:
        signal.signal(signal.SIGTERM, previous_term)
        if pointer is not None:pointer.close()
        if fb is not None:
            fb.close()
        try:
            curses.curs_set(1)
        except curses.error:
            pass


def page(text):
    if sys.stdout.isatty() and shutil.which("less"):
        subprocess.run(["less", "-R", "-F", "-X"], input=text, text=True)
    else:
        print(text)


def guide():
    page(Path("/usr/share/aguja/QUICKSTART.md").read_text() + "\n\n" + Path("/usr/share/aguja/MISSIONS.md").read_text())


def menu(auto_setup=False):
    if not sys.stdin.isatty() or os.environ.get("TERM") in (None, "dumb"):
        banner()
        print(t("Consola disponible. Abre el panel con aguja o configura red con aguja wifi."))
        return "shell"
    automatic = auto_setup
    while True:
        try:
            delay = 25 if network.session().get("wifi_configured") else 12
            action = curses.wrapper(choose, automatic, delay)
        except curses.error:
            banner()
            value = input(t("1 Consola / W Wi-Fi / H Ayuda / 4 Codex [1]: ")).strip().lower()
            action = {"w": "wifi", "h": "guide", "4": "codex", "r": "remote"}.get(value, "shell")
        automatic = False
        groups={
            'agents':('Agentes IA', [('Codex','codex'),('Claude Code','claude'),('Antigravity','antigravity'),('OpenCode','opencode'),('Iniciar sesión · Codex','login-codex'),('Iniciar sesión · Claude Code','login-claude'),('Google OAuth · Antigravity','login-antigravity')]),
            'connections':('Conexiones', [('Internet y Wi-Fi','wifi'),('Tailscale / Headscale','remote'),('Cloud y NAS','storage')]),
            'tools':('Herramientas y respaldo', [('Misiones y herramientas','guide'),('Planificar respaldo','backup'),('Diagnóstico de Rescue','doctor')]),
            'settings':('Ajustes', [('Idioma y teclado','locale'),('Contraseña SSH','password'),('Apoyar LA AGUJA','donate')]),
        }
        if action == 'agents':
            from shutil import which
            for name, binary, label in [('claude','claude','Claude Code'),('antigravity','agy','Antigravity')]:
                if not which(binary):
                    title, items = groups['agents']
                    groups['agents'] = title, [(f'{label} · instalar e iniciar sesión' if value == name else text, value) for text, value in items if value != 'login-'+name]
        if action in groups:
            title,options=groups[action]
            action=option_dialog(t(title),[(t(label),value) for label,value in options])
            if action is None:continue
        if action == "shell":
            banner(compact=True)
            return "shell"
        if action in ("codex", "antigravity", "claude", "opencode"):
            code=subprocess.call(['/usr/local/bin/aguja','agent',action])
            if code not in (0,130):
                print(t('El agente terminó con un error. Revisa el mensaje nativo de arriba.'),flush=True)
                input(t('Enter: volver al panel…'))
            continue
        if action.startswith('login-'):
            print(t('Acceso nativo: usa las flechas y Enter para elegir el método. El navegador se abre dentro de LA AGUJA.'),flush=True)
            subprocess.call(['/usr/local/bin/aguja','login',action.removeprefix('login-')])
            continue
        import browser
        graphical={'web':'browser','files':'files','storage':'cloud','remote':'tailnet','wifi':'network','persist':'persist','power':'power'}
        if action in graphical and browser.local_console():
            import gui_session
            if gui_session.run(graphical[action]) == 0:
                continue
        if action == "guide":
            guide()
        elif action == "wifi":
            subprocess.call(["/usr/local/bin/aguja", "wifi"])
        elif action == "doctor":
            subprocess.call(["/usr/local/bin/aguja", "doctor"])
        elif action == "remote":
            subprocess.call(["/usr/local/bin/aguja", "tailscale"])
            print(t("Configura URL del servidor, nombre y clave de alta en Flash Imager → Red privada. SSH conserva la autenticación del perfil."))
        elif action == 'locale':
            subprocess.call(['/usr/local/bin/aguja', 'locale'])
        elif action in ('desk','web','files'):
            if browser.local_console():
                print(t('No se pudo abrir la herramienta. Ejecuta aguja doctor para revisar el entorno.'))
            else:
                print(t('Centro gráfico disponible en la consola local; por SSH usa aguja tools.'))
        elif action in ('hardware', 'backup', 'storage'):
            command = {'hardware':'hardware', 'backup':'plan', 'storage':'storage'}[action]
            output = subprocess.run(['/usr/local/bin/aguja', command], capture_output=True, text=True)
            page(output.stdout)
        elif action == 'update':
            subprocess.call(['/usr/local/bin/aguja','update','menu'])
            continue
        elif action == 'power':
            subprocess.call(['/usr/local/bin/aguja','power'])
        elif action == 'persist':
            subprocess.call(['/usr/local/bin/aguja','persist','save'])
        elif action == 'donate':
            donate()
            continue
        elif action == "password":
            subprocess.call(["/usr/local/bin/aguja", "password"])
        try:
            input(t("\nEnter: volver al panel… "))
        except EOFError:
            return "shell"


def menu_auth():
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print(t('El navegador se abre desde aguja login; esta vista requiere consola interactiva.'),file=sys.stderr)
        return 1
    curses.wrapper(choose,False,12,True)
    return 0


def option_dialog(title, options, detail=''):
    """Per-opening selection starts at index 0. EOF/Escape never approves YOLO."""
    if not sys.stdin.isatty():
        return None
    def picker(screen):
        import display
        fb=pointer=None; selected=0
        try:
            try:
                fb=display.Framebuffer()
                from pointer import Pointer
                pointer=Pointer(fb.width,fb.height)
            except (ImportError,OSError,ValueError,RuntimeError):
                pass
            screen.timeout(20)
            painter=display.PointerPainter();rendered=None
            while True:
                if fb:
                    if selected != rendered:
                        pixels,boxes=display.render_options(fb.width,fb.height,title,options,selected,detail)
                        painter.base=pixels;painter.reset=True;rendered=selected
                    painter.present(fb,pointer.position if pointer else None)
                    if pointer:
                        for event in pointer.poll():
                            if event.get('action')=='back':return None
                            if event.get('action')=='click':
                                for (x,y,r,b),index in boxes:
                                    if x<=event['x']<=r and y<=event['y']<=b:
                                        return options[index][1]
                else:
                    screen.erase(); h,w=screen.getmaxyx()
                    lines=[title,detail,'']+[('> ' if i==selected else '  ')+label for i,(label,_) in enumerate(options)]
                    for y,line in enumerate(lines[:h-2]):
                        try:screen.addnstr(y,1,line,w-2)
                        except curses.error:pass
                    screen.refresh()
                key=screen.getch()
                if key==27:return None
                if key in (10,13):return options[selected][1]
                if key in (curses.KEY_UP,curses.KEY_LEFT):selected=(selected-1)%len(options)
                if key in (curses.KEY_DOWN,curses.KEY_RIGHT,9):selected=(selected+1)%len(options)
        finally:
            if pointer:pointer.close()
            if fb:fb.close()
    try:return curses.wrapper(picker)
    except curses.error:
        print(title+'\n'+detail)
        for i,(label,_) in enumerate(options):print(str(i+1)+'. '+label)
        value=input('[1] · Esc: cancelar: ').strip()
        if value=='\x1b':return None
        return options[0 if not value else int(value)-1][1]


def donate():
    import donations
    if not sys.stdin.isatty():
        print(t(donations.MESSAGE)+'\n'+donations.URL)
        return 0
    def show(screen):
        import display
        fb=None
        try:
            try:fb=display.Framebuffer()
            except (ImportError,OSError,ValueError,RuntimeError):pass
            if fb:fb.present(display.render_donation(fb.width,fb.height))
            else:
                print(t(donations.MESSAGE)+'\n'+donations.URL)
                try:
                    import qrcode
                    qr=qrcode.QRCode(border=3);qr.add_data(donations.URL);qr.make();qr.print_ascii()
                except ImportError:pass
            screen.timeout(-1);screen.getch()
        finally:
            if fb:fb.close()
    curses.wrapper(show)
    return 0
