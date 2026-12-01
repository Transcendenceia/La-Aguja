# Galería real y vídeos guiados · Imager 1.2.0 y Rescue 1.1.2

[English](SCREENSHOTS.md) · [Primeros pasos](GETTING-STARTED.es.md) · [IoT ESP32](IOT.es.md) · [Documentación](README.es.md)

Capturas sin retoques y grabaciones reales de **Flash Imager 1.2.0** (aplicación Linux Electron en un `HOME` aislado) y la ISO oficial verificada por SHA-256 de **Rescue Disk 1.1.2** arrancada en vivo dentro de una VM QA QEMU. Todos los SSIDs, URLs de Headscale (`https://headscale.example`), hostnames y direcciones NAT de QEMU (`10.0.2.15`) son datos sintéticos de QA, nunca credenciales privadas ni direcciones a las que conectarte.

## Vídeos guiados interactivos (reproduce en la web)

Ambos vídeos se reproducen directamente en el navegador desde la web oficial (sin rastreadores externos, servidos en WebM VP9 y MP4 H.264):

- **[Ver demos de Flash Imager 1.2.0 y Rescue Disk 1.1.2 en aguja.transcendenceia.net/es#demos](https://aguja.transcendenceia.net/es#demos)**
- Archivos en el repositorio:
  - [`demo-imager-120-walkthrough.mp4`](../server/public/docs-images/120/demo-imager-120-walkthrough.mp4) · [`.webm`](../server/public/docs-images/120/demo-imager-120-walkthrough.webm) — Asistente USB Rescue de 8 pasos + modo paralelo `IoT · MCU` ESP32 de 4 pasos.
  - [`demo-rescue-112-walkthrough.mp4`](../server/public/docs-images/120/demo-rescue-112-walkthrough.mp4) · [`.webm`](../server/public/docs-images/120/demo-rescue-112-walkthrough.webm) — GRUB -> cockpit gráfico TranscendenceIA -> Agentes IA -> Codex Seguro/YOLO -> Actualizaciones -> Energía/Persistir -> consola Zsh/tmux.

## Flash Imager 1.2.0 (USB Rescue + IoT · MCU)

![Asistente USB Rescue de Flash Imager 1.2.0 en español](../server/public/docs-images/120/imager-120-usb-es.png)

![Catálogo IoT MCU de placas ESP32 en Flash Imager 1.2.0](../server/public/docs-images/120/imager-120-iot-boards-es.png)

![Resumen IoT y mapa Flash/NVS v2 en Flash Imager 1.2.0](../server/public/docs-images/120/imager-120-iot-flash-es.png)

| Captura | Qué muestra |
| --- | --- |
| [USB Paso 01 · Español](../server/public/docs-images/120/imager-120-usb-es.png) / [Inglés](../server/public/docs-images/120/imager-120-usb-en.png) | Asistente USB Rescue de 8 pasos y catálogo firmado Ed25519 con Rescue Disk `1.1.2` |
| [USB Paso 02 · Conectividad](../server/public/docs-images/120/imager-120-network-es.png) | Idioma y teclado independientes del live, Ethernet y multi-Wi-Fi priorizado |
| [USB Paso 04 · Herramientas IA](../server/public/docs-images/120/imager-120-ai-cloud-es.png) | Preparación opcional de Codex, Claude Code, Antigravity, OpenCode y variables de entorno |
| [USB Paso 05 · Red privada](../server/public/docs-images/120/imager-120-tailnet-es.png) | Alta opcional en Tailscale o Headscale propio (`https://headscale.example`) |
| [USB Paso 06 · NAS y cloud](../server/public/docs-images/120/imager-120-nas-es.png) | Destinos SMB/NAS, SFTP, WebDAV, S3, Drive, OneDrive, Dropbox e importación `rclone.conf` |
| [USB Paso 07 · Discos cifrados](../server/public/docs-images/120/imager-120-recovery-es.png) | Bóveda de claves BitLocker (48 dígitos) y LUKS1/LUKS2 para el equipo objetivo |
| [USB Paso 08 · Crear disco](../server/public/docs-images/120/imager-120-create-es.png) | Protección «Desbloquear al arrancar» y resumen completo antes de grabar |
| [IoT Paso 01 · Placas ES](../server/public/docs-images/120/imager-120-iot-boards-es.png) / [EN](../server/public/docs-images/120/imager-120-iot-boards-en.png) | 11 perfiles ESP32, firmwares `v1.4.0` integrados y autodetección USB del chip |
| [IoT Paso 02 · Wi-Fi y SoftAP](../server/public/docs-images/120/imager-120-iot-wifi-es.png) | Hasta 8 redes Wi-Fi con prioridad y SoftAP desactivado por defecto |
| [IoT Paso 03 · Tailnet y proxy](../server/public/docs-images/120/imager-120-iot-tailnet-es.png) | Tailscale o Headscale propio, exit node, subnet router Wi-Fi dinámico y DNS relay |
| [IoT Paso 04 · Grabar y mapa Flash](../server/public/docs-images/120/imager-120-iot-flash-es.png) | Resumen del nodo, tabla expandida Flash/NVS v2, verificación serie y borrado en 1 clic |

## Rescue Disk 1.1.2 (VM QA QEMU en vivo)

![Menú de arranque GRUB de Rescue Disk 1.1.2](../server/public/docs-images/120/rescue-112-grub.png)

![Cockpit gráfico TranscendenceIA de Rescue Disk 1.1.2](../server/public/docs-images/120/rescue-112-cockpit.png)

![Diálogo Codex Seguro vs YOLO en Rescue Disk 1.1.2](../server/public/docs-images/120/rescue-112-agent-mode.png)

![Consola local Zsh/tmux de Rescue Disk 1.1.2 con aguja status y aguja doctor](../server/public/docs-images/120/rescue-112-console.png)

| Captura | Qué muestra |
| --- | --- |
| [Menú GRUB](../server/public/docs-images/120/rescue-112-grub.png) | Pantalla GRUB TranscendenceIA con Agujita, diagnóstico y modo gráfico compatible (`nomodeset`) |
| [Cockpit gráfico (`1.1.2`)](../server/public/docs-images/120/rescue-112-cockpit.png) | Panel framebuffer con 10 mosaicos de tareas, estado SSH (`10.0.2.15` NAT QEMU) y Agujita |
| [Selector Agentes IA](../server/public/docs-images/120/rescue-112-agents.png) | Acceso directo a Codex, Claude Code, Antigravity, OpenCode e inicios de sesión OAuth |
| [Diálogo Codex Seguro / YOLO](../server/public/docs-images/120/rescue-112-agent-mode.png) | Confirmación explícita al lanzar (`sandbox workspace-write` + aprobación humana frente a YOLO) |
| [Actualizaciones interactivas](../server/public/docs-images/120/rescue-112-updates.png) | Pantalla `LA AGUJA · Actualizaciones` con catálogo firmado para RAM o persistencia USB |
| [Menú Energía y Persistir](../server/public/docs-images/120/rescue-112-power.png) | Opciones `Apagar`, `Reiniciar`, `Persistir y apagar` y `Persistir y reiniciar` |
| [Consola local Zsh/tmux](../server/public/docs-images/120/rescue-112-console.png) | Diagnóstico real `aguja status` y `aguja doctor` confirmando herramientas y servicios en `1.1.2` |

## Límites de evidencia y archivo histórico

Estas capturas no acreditan inicio de sesión real con proveedores IA, grabación/lectura de USB físico, datos recuperados ni compatibilidad universal de hardware o Secure Boot. La validación detallada de cada lanzamiento está en [RELEASE-1.1.2.md](RELEASE-1.1.2.md), [RELEASE-IMAGER-1.2.0.md](RELEASE-IMAGER-1.2.0.md) y el [inventario de procedencia](../server/public/docs-images/120/README.md). Las capturas históricas siguen archivadas en [`docs-images/099/`](../server/public/docs-images/099/) y [`docs-images/101/`](../server/public/docs-images/101/) para notas anteriores ([0.9.9](RELEASE-0.9.9.md), [1.0.1](RELEASE-1.0.1.md)).

La [guía interactiva web](https://aguja.transcendenceia.net/es/docs) incluye zoom con Escape/retorno de foco, vídeos integrados, búsqueda por capítulos, prompts copiables, checklist temporal e impresión PDF. Sin JavaScript conserva lectura, planes y enlaces a medios.
