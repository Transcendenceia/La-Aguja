<p align="center"><img src="branding/brand-lockup.png" width="700" alt="LA AGUJA Rescue Disk con nuestra mascota Agujita"></p>

<p align="center"><strong>Tu puesto de mando cabe en un bolsillo.</strong><br>Linux arrancable x86-64 + agentes IA en USB y nodos ESP32 de bolsillo en tu propia tailnet, sin cuentas ajenas.</p>

<p align="center"><a href="https://aguja.transcendenceia.net/es">Descargar</a> · <a href="https://aguja.transcendenceia.net/es#demos">Ver demos</a> · <a href="docs/GETTING-STARTED.es.md">Primeros pasos</a> · <a href="docs/PLATFORM.es.md">Explorar misiones</a> · <a href="docs/README.es.md">Documentación</a> · <a href="README.md">English</a></p>

**Flash Imager 1.3.0 · Rescue Disk 1.1.3 · IoT ESP32 v1.4.0 · Agent Skill 1.3.0 · x86-64 + ESP32**
El inglés es el idioma principal del repositorio y el español, el secundario. La web y las guías operativas están disponibles en **ocho idiomas**.

**Tu equipo no necesita un sistema instalado para empezar su próximo proyecto.** LA AGUJA reúne cuatro piezas de código abierto bajo un mismo techo: un taller live Debian 13 x86-64 (**Rescue Disk 1.1.3**) con **Codex CLI, OpenCode, Claude Code y Antigravity**, nodos proxy de bolsillo **ESP32 IoT v1.4.0** para tu tailnet, un grabador multiplataforma (**Flash Imager 1.3.0** para Linux y Windows) y una **Agent Skill 1.3.0** sin interfaz gráfica (Node.js 22+, cero Electron/Python). Rescatar es una misión, no todo el producto.

**Tu equipo → Flash Imager 1.3.0 / Agent Skill 1.3.0 → USB live (x86-64) + nodos ESP32 IoT → Tu propio Tailscale / Headscale.**

El USB live usa una **capa de escritura en RAM sobre una imagen de solo lectura**; no copia todo el USB a RAM ni ejecuta IA en firmware. Ningún disco interno se monta ni se altera automáticamente al arrancar. Guarda resultados útiles en almacenamiento elegido: la RAM es temporal, mientras que las escrituras deliberadas o las instantáneas cifradas verificadas (`Persistir y apagar`) sobreviven a reinicios. La IA en nube requiere Internet y tu propia cuenta; las herramientas Linux tradicionales funcionan sin conexión. [Explora veinte misiones para Linux y Windows](docs/PLATFORM.es.md).

Sin cuenta de LA AGUJA, relay propietario ni terminal alojado. Las licencias y condiciones externas siguen siendo independientes: [NOTICE](NOTICE.es.md).

> **Control real, responsabilidad real.** La cuenta `aguja` tiene sudo/root ilimitado. En Rescue Disk `1.1.3`, **Codex Seguro** aplica un sandbox `workspace-write` sin red y confirmación humana nueva para cada herramienta o salida del sandbox ([política y alcance](docs/HARNESSES.md#corrección-de-codex-seguro--2026-10-10)). Arrancar nunca monta, repara, instala ni escribe automáticamente en discos internos. Identifica origen y destino, conserva respaldo y autoriza los cambios antes de hacerlos.

## Mira el producto real

> **[Ver vídeos guiados interactivos (Flash Imager 1.3.0 + Rescue Disk 1.1.3) en aguja.transcendenceia.net/es#demos →](https://aguja.transcendenceia.net/es#demos)**

![Asistente USB Rescue de Flash Imager 1.3.0 en español](server/public/docs-images/120/imager-120-usb.png)

*Captura real de Flash Imager 1.3.0 en Linux (interfaz internacional en inglés): asistente USB Rescue de 8 pasos con catálogo firmado Ed25519 (Rescue Disk 1.1.3) y selector paralelo `IoT · MCU`.*

![Modo IoT MCU de Flash Imager 1.3.0 con 11 placas ESP32](server/public/docs-images/120/imager-120-iot-boards.png)

*Modo `IoT · MCU` real de Flash Imager 1.3.0: 11 perfiles de la familia ESP32, 6 firmwares `v1.4.0` integrados, autodetección del chip por USB, SoftAP desactivado por defecto, NVS v2 en JS puro y borrado en 1 clic.*

![Cockpit gráfico TranscendenceIA de Rescue Disk 1.1.2 con Agujita](server/public/docs-images/120/rescue-112-cockpit.png)

*Captura real de Rescue Disk 1.1.2 arrancado desde la ISO oficial en una VM QA QEMU sintética: cockpit gráfico TranscendenceIA con Agujita, 10 mosaicos de tareas y estado SSH en vivo (`10.0.2.15` es dato de prueba NAT QEMU).*

[Galería completa de 18 capturas, vídeos guiados y límites de evidencia](docs/SCREENSHOTS.es.md).

## Versiones actuales de un vistazo

- **Rescue Disk `1.1.3` ([notas de versión](docs/RELEASE-1.1.3.md)):** Fábrica pública limpia (`optional-harnesses-v1`: Codex 0.174.0 y OpenCode 1.19.6 integrados; Claude Code 2.1.336 y Antigravity 1.5.24 bajo demanda desde fuentes oficiales con SHA-512 fijado, CFG de 512 MiB, ISO e IMG.ZST < 2 GiB directos en GitHub); soporte cifrado de `SKILL.md` portables (`portable-skills-v1`, permisos `0600`, sin scripts ni hooks del host); Cockpit gráfico TranscendenceIA orientado a tareas con Agujita; desbloqueo LUKS enmascarado antes de SSH y cockpit; arranque seguro en VM con disco fijo; estados separados de conexión e identidad cifrada guardada en Tailscale/Headscale; navegador Chromium y Thunar directos; persistencia global cifrada con `Persistir y apagar` / `Persistir y reiniciar`; `aguja hardware --json`, `aguja plan --json`, `aguja storage status --json`; generaciones persistentes de sistema/arneses/Rescue (`aguja update menu` / `rollback`); y virtualización nativa QEMU/KVM + OVMF/SeaBIOS.
- **Flash Imager `1.3.0` ([notas de versión](docs/RELEASE-IMAGER-1.3.0.md)):** Preparación opcional de arneses oficiales (`optional-harnesses-v1`), selección cifrada de `SKILL.md` portables (`portable-skills-v1`) y respaldo de rutas de guardado en Windows (`userDir()`), junto al Preparador Linux y Windows que combina el **asistente USB Rescue de 8 pasos** (`01 Imagen` a `08 Crear disco`, incluyendo `06 NAS y cloud`, `07 Discos cifrados`, perfiles `.aguja` reutilizables y edición de `CFG` sin regrabar) con el **asistente paralelo `IoT · MCU` de 4 pasos** para **11 placas de la familia ESP32** (`ESP32-C6`, `ESP32-S3`, `ESP32-C3`, `ESP32`, `ESP32-S2`), **6 firmwares `v1.4.0` precompilados**, autodetección del chip por USB, generador NVS v2 de 48 KiB en JS puro, verificación serie de arranque, borrado en 1 clic y flasheo sin Python en Windows mediante `esptool.exe` integrado.
- **LA AGUJA IoT `v1.4.0` ([arquitectura y API](docs/IOT.es.md) · [módulo](iot/README.es.md)):** Firmware ESP32 nativo de tailnet que se une a tu Tailscale o Headscale propio por WireGuard/DERP con exit node, subnet router dinámico, DNS relay UDP, multi-Wi-Fi priorizado (SoftAP apagado por defecto), API REST JSON, Web UI oscura, CLI remota (`iot/cli/aguja-iot.py`), control de hardware (antena RF, GPIO, PWM, ADC, I2C, UART, SPI) y OTA dual-slot con rollback automático.
- **Flash Imager Agent Skill `1.3.0` ([notas de versión](docs/RELEASE-SKILL-1.3.0.md) · [arneses](skills/flash-imager/references/harnesses.md)):** Paquete portátil Agent Skills (`Node.js 22+`, sin Electron ni Python) para Codex, Claude Code, OpenCode, Gemini CLI, Cursor y OpenClaw que prepara imágenes `.img` privadas (`imager-profile-v2`) o particiones NVS v2 de 48 KiB para ESP32 (`iot-boards`, `iot-nvs`). Se detiene en archivos verificados y nunca escribe USBs físicos ni puertos serie automáticamente. ([ZIP](https://github.com/Transcendenceia/La-Aguja/releases/download/flash-imager-skill-v1.3.0/aguja-flash-imager-skill-1.3.0.zip) · [tar.gz](https://github.com/Transcendenceia/La-Aguja/releases/download/flash-imager-skill-v1.3.0/aguja-flash-imager-skill-1.3.0.tar.gz) · [SHA-256](https://github.com/Transcendenceia/La-Aguja/releases/download/flash-imager-skill-v1.3.0/SHA256SUMS-flash-imager-skill-1.3.0))

## Elige tu primera misión

| Quieres… | Empieza por… | Con qué deberías terminar |
| --- | --- | --- |
| Instalar y configurar Linux en un SSD vacío | [Constructor de sistemas](docs/PLATFORM.es.md#1-de-ssd-vacío-a-linux-configurado) | Sistema configurado y primer arranque verificado |
| Ejecutar invitados sin instalar el anfitrión | [Datacenter de bolsillo](docs/PLATFORM.es.md#2-datacenter-de-bolsillo-sin-instalar-el-anfitrión) | Laboratorio con recursos acotados, QEMU incluido e imágenes guardadas |
| Desplegar un nodo proxy ESP32 de bolsillo | [LA AGUJA IoT](docs/IOT.es.md) | Placa ESP32 en tu Tailscale/Headscale con rutas aprobadas y control remoto |
| Usar un PC disponible para una demo LAN o taller | [Servicios pop-up](docs/PLATFORM.es.md#3-taller-lan-o-estación-de-demos-pop-up) | Servicio temporal probado y cierre limpio |
| Compilar fuera del entorno del disco | [Fábrica de software](docs/PLATFORM.es.md#4-fábrica-de-software-independiente-del-disco) | Scripts reproducibles, pruebas y artefactos exportados |
| Preparar un NAS o servidor de aplicaciones | [Inicio bare-metal](docs/PLATFORM.es.md#5-preparar-un-nas-o-servidor-de-aplicaciones-desde-bare-metal) | Servicios instalados comprobados desde cliente autorizado |
| Migrar almacenamiento o probar otra configuración | [Migraciones y experimentos](docs/PLATFORM.es.md#6-taller-de-migraciones-fuera-de-ambos-sistemas) | Datos verificados, reversión y recetas repetibles |
| Preparar y desplegar Windows | [Despliegue Windows](docs/PLATFORM.es.md#16-preparar-y-desplegar-una-instalación-oficial-windows) | Kit oficial y arranque Windows nativo verificado |
| Diagnosticar o recuperar el sistema existente | [Procedimientos de rescate](docs/SHOWCASE.es.md) | Resultados observables y respaldos conservados |

Son **ideas de trabajo y plantillas de prompts**, no testimonios ni casos de éxito inventados. Consulta las [veinte misiones](docs/PLATFORM.es.md).

## Primeros pasos

1. **Prepara desde un PC Windows o Linux operativo.** [Descarga Flash Imager 1.3.0](https://github.com/Transcendenceia/La-Aguja/releases/tag/v1.3.0) (prepara tanto USB Rescue Disk como nodos ESP32 IoT).
2. **Vía A (USB Rescue Disk):** recorre los **8 pasos USB** (`01 Imagen` -> `02 Conectividad` -> `03 Acceso` -> `04 Herramientas IA` -> `05 Red privada` -> `06 NAS y cloud` -> `07 Discos cifrados` -> `08 Crear disco`), protege secretos con **Desbloquear al arrancar**, confirma modelo/serie/capacidad exactos del USB y espera la verificación completa SHA-256 de lectura.
3. **Vía B (nodo ESP32 IoT):** cambia el selector lateral a **`IoT · MCU`**, pulsa **Detectar placa** con tu ESP32 conectada, añade 1–8 redes Wi-Fi (SoftAP sigue desactivado por defecto), introduce tus datos de Tailscale/Headscale y graba con verificación serie en vivo.
4. **Arranca e inspecciona tu USB:**

```sh
aguja profile unlock   # solo si el perfil está cifrado
aguja status
aguja doctor
lsblk -o NAME,SIZE,MODEL,SERIAL,FSTYPE,LABEL,MOUNTPOINTS
```

[Guía detallada del primer arranque e IoT](docs/GETTING-STARTED.es.md) · [Solución de problemas](docs/TROUBLESHOOTING.es.md)

## Un taller, no una promesa de un clic

| Área | Capacidades incluidas |
| --- | --- |
| Base live | Debian 13 amd64, recorridos BIOS/UEFI, squashfs de solo lectura + overlay RAM, cockpit gráfico nativo + Chromium/Thunar bajo demanda |
| Recuperación | GNU ddrescue, TestDisk/PhotoRec, rsync |
| Hardware | smartctl, nvme-cli, hdparm, lshw, inventario PCI/USB, `aguja hardware --json`, `aguja plan --json` |
| Almacenamiento y nube | ext4, Btrfs, XFS, NTFS, exFAT, FAT; LUKS, LVM, RAID, BitLocker (Dislocker); rclone, restic, SMB/NFS/SFTP/WebDAV/S3 |
| Conectividad | NetworkManager, Ethernet/Wi-Fi, OpenSSH, Avahi/mDNS, identidad Tailscale/Headscale persistente |
| Virtualización | QEMU x86-64 (`kvm` cuando está soportado, `tcg` como alternativa), `qemu-img`, `qemu-nbd`, OVMF/UEFI y SeaBIOS |
| Clientes IA | Codex CLI, OpenCode, Claude Code, Antigravity (flujo OAuth local + sandbox `workspace-write` en Codex Seguro) |
| Operación y construcción | Zsh, tmux (10.000 líneas de historial en RAM), Python, curl, git, jq, ripgrep, nano, debootstrap, arch-install-scripts, wimlib |
| Módulo IoT (`iot/`) | 11 placas ESP32, 6 firmwares `v1.4.0` precompilados, proxy WireGuard/DERP, API REST y `aguja-iot.py` |

### Consola local, SSH e inicio de sesión IA

- Conecta con `ssh aguja@IP` usando la dirección real y verificando la huella del host, o por tu Tailscale/Headscale opcional. Desde Rescue `1.0.2` / `1.1.2`, la identidad tailnet cifrada se conserva entre reinicios sin registrar un nodo duplicado cada vez.
- En local, `aguja login codex`, `aguja login claude` o `aguja login antigravity` abre Chromium con sandbox sobre el login oficial conservando la PTY original; OpenCode usa `opencode auth login`. Por SSH usa los métodos headless o claves API del proveedor.
- `aguja update menu` comprueba actualizaciones firmadas y las aplica en RAM o como generaciones persistentes verificadas con `aguja update rollback`.

### Qué se conserva

| Ubicación u opción | Comportamiento |
| --- | --- |
| `AGUJA_CFG` | Partición FAT32 de configuración (`aguja.conf`); los valores en texto plano son legibles desde el USB |
| `AGUJA_DATA` | Workspace ext4, host key SSH del USB y generaciones persistentes; el cifrado de cápsula protege la bóveda de perfil, no toda `DATA` |
| `aguja update menu` (persistente) | Guarda generaciones limpias verificadas en `DATA`; fábrica y generación anterior siguen disponibles con `rollback` |
| Persistencia global cifrada (`Persistir y apagar`) | Guarda instantánea cifrada verificada con progreso real; cualquier fallo cancela el apagado |
| Bóveda de perfil cifrada (LUKS) | Se desbloquea antes de SSH/cockpit y fuerza `persistent_home=no`; no guardes tokens en claro en `DATA` |

## Documentación e idiomas

| Siguiente lectura | English | Español |
| --- | --- | --- |
| Preparar USB y nodos ESP32 | [Getting started](docs/GETTING-STARTED.md) | [Primeros pasos](docs/GETTING-STARTED.es.md) |
| Capturas reales y vídeos guiados | [Gallery](docs/SCREENSHOTS.md) | [Galería](docs/SCREENSHOTS.es.md) |
| Construir, configurar y experimentar | [Platform missions](docs/PLATFORM.md) | [Misiones de la plataforma](docs/PLATFORM.es.md) |
| Prompts, herramientas y entregables | [Showcase](docs/SHOWCASE.md) | [Ejemplos](docs/SHOWCASE.es.md) |
| Diagnóstico USB, Rescue y ESP32 | [Troubleshooting](docs/TROUBLESHOOTING.md) | [Solución de problemas](docs/TROUBLESHOOTING.es.md) |
| Nodos microcontrolador IoT (`v1.4.0`) | [LA AGUJA IoT (EN)](docs/IOT.md) | [LA AGUJA IoT](docs/IOT.es.md) |
| Todas las referencias e historial | [Documentation index](docs/README.md) | [Índice](docs/README.es.md) |

Web y guías interactivas de 26 capítulos: [English](https://aguja.transcendenceia.net/en/docs) · [Español](https://aguja.transcendenceia.net/es/docs) · [Français](https://aguja.transcendenceia.net/fr/docs) · [Deutsch](https://aguja.transcendenceia.net/de/docs) · [Português](https://aguja.transcendenceia.net/pt/docs) · [Italiano](https://aguja.transcendenceia.net/it/docs) · [Nederlands](https://aguja.transcendenceia.net/nl/docs) · [简体中文](https://aguja.transcendenceia.net/zh/docs).

## Desarrollar y verificar

[Construcción y pruebas](docs/DEVELOPMENT.es.md) · [Implementación Imager](desktop/README.es.md) · [Contribuir](CONTRIBUTING.es.md) · [Seguridad](SECURITY.es.md) · [Publicación](docs/PUBLISHING.md)

Los informes de validación se publican por versión ([Rescue 1.1.3](docs/RELEASE-1.1.3.md), [Imager 1.3.0](docs/RELEASE-IMAGER-1.3.0.md), [Skill 1.3.0](docs/RELEASE-SKILL-1.3.0.md)). No se reclama cadena Secure Boot firmada universal ni certificado Windows Authenticode; la compilación Windows tampoco incluye respaldo automático completo del USB antes de grabar.

## Código abierto, con nombre y rostro

Código, documentación y arte propios: **GPL-3.0-or-later**. Las concesiones MIT anteriores siguen vigentes; los componentes externos conservan sus licencias y condiciones ([LICENSE](LICENSE) · [NOTICE](NOTICE.es.md)).

**LA AGUJA** es la marca; **Agujita**, la aguja cromada de ojos ámbar y bigote rizado, es la mascota. No se traducen nombres ni identificadores técnicos. [Lenguaje de marca](docs/BRAND-LANGUAGE.md) · [TranscendenceIA](https://www.transcendenceia.net/proyectos/la-aguja-rescue-disk).

## Apoya el proyecto

Cada máquina puede ser el comienzo de algo nuevo. Si LA AGUJA te ayuda a construir, experimentar o recuperar, un café ayuda a que el proyecto siga adelante. Donar es opcional; las herramientas siguen disponibles.

<p align="center"><a href="https://ko-fi.com/transcendenceia"><img src="branding/donation/support-es.svg" width="360" alt="Invítanos a un café · Ko-fi"></a></p>
