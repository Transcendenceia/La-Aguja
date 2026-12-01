# Real Product Media · Flash Imager 1.2.0 & Rescue Disk 1.1.2

Unaltered captures and screen recordings produced from the actual shipped **Flash Imager 1.2.0** (Linux Electron build under an isolated `HOME`) and the official SHA-256-verified **Rescue Disk 1.1.2** ISO (`aguja-1.1.2-amd64.iso`, SHA-256 `30be68b2b9f4faaf0f454c8a1b999726e48dc250f38eec48b1c3bea6dc3ef9d8`) booted live in a synthetic QA QEMU VM.

## Provenance & synthetic QA boundaries

- All Wi-Fi SSIDs (`Laboratorio-5G`, `Oficina-Lab`, `Movil-Respaldo`), Headscale endpoints (`https://headscale.example`), hostnames (`aguja-campo`, `aguja-iot-lab`), pre-auth keys (`DEMO-SYNTHETIC-*`), and QEMU user-mode NAT addresses (`10.0.2.15`) are **synthetic test values**—never real private networks, credentials or connection instructions.
- No personal provider accounts, physical USB flashes, third-party AI inference, or universal hardware certification are claimed by these files.
- Historical `099/` and `101/` captures remain intact in sibling directories for archival release notes.

## File inventory

### Walkthrough videos (`H.264 MP4` + `VP9 WebM`)

| File | Description |
| --- | --- |
| `demo-imager-120-walkthrough.mp4` / `.webm` | Real `1280×840` X11 recording of Flash Imager `1.2.0`: 8-step USB Rescue wizard + parallel 4-step `IoT · MCU` mode with expanded Flash/NVS v2 map |
| `demo-rescue-112-walkthrough.mp4` / `.webm` | Live Rescue Disk `1.1.2` QEMU VM walkthrough: GRUB boot -> TranscendenceIA pixel cockpit -> AI Agents -> Codex Safe/YOLO -> Updates -> Power/Persist -> Zsh/tmux console |

### Flash Imager 1.2.0 captures (`1280×840`)

| File | View |
| --- | --- |
| `imager-120-usb-en.png` / `imager-120-usb-es.png` | USB Rescue Step 01 (`Image`) & signed catalogue with Rescue Disk `1.1.2` |
| `imager-120-network-es.png` | USB Rescue Step 02 (`Connectivity`: locale, keyboard, Ethernet & multi-Wi-Fi) |
| `imager-120-ai-cloud-es.png` | USB Rescue Step 04 (`AI tools` & env vars) |
| `imager-120-tailnet-es.png` | USB Rescue Step 05 (`Private network`: Tailscale / Headscale) |
| `imager-120-nas-es.png` | USB Rescue Step 06 (`NAS and cloud` / `rclone.conf`) |
| `imager-120-recovery-es.png` | USB Rescue Step 07 (`Encrypted disks`: BitLocker & LUKS) |
| `imager-120-create-es.png` | USB Rescue Step 08 (`Create disk`: Unlock at boot encryption & summary) |
| `imager-120-iot-boards-en.png` / `imager-120-iot-boards-es.png` | IoT · MCU Step 01 (`Board & firmware`: 11 ESP32 profiles + USB auto-detect) |
| `imager-120-iot-wifi-es.png` | IoT · MCU Step 02 (`Wi-Fi networks` + SoftAP disabled by default) |
| `imager-120-iot-tailnet-es.png` | IoT · MCU Step 03 (`Tailnet & proxy`: Headscale/Tailscale, exit node, subnet & DNS relay) |
| `imager-120-iot-flash-es.png` | IoT · MCU Step 04 (`Flash board`: node summary, expanded Flash/NVS v2 table, serial check & flash erase) |

### Rescue Disk 1.1.2 captures (QEMU live VM)

| File | View |
| --- | --- |
| `rescue-112-grub.png` | TranscendenceIA GRUB boot screen with Agujita |
| `rescue-112-cockpit.png` | Native pixel cockpit (`1.1.2`) with 10 task tiles, SSH status and Agujita |
| `rescue-112-agents.png` | AI Agents modal (`Codex`, `Claude Code`, `Antigravity`, `OpenCode` + OAuth login) |
| `rescue-112-agent-mode.png` | Codex execution mode dialog (`Safe · workspace-write` vs `YOLO`) |
| `rescue-112-updates.png` | Interactive `LA AGUJA · Actualizaciones` live update screen |
| `rescue-112-power.png` | Power & verified encrypted persistence modal (`Power off`, `Restart`, `Persist & power off`, `Persist & restart`) |
| `rescue-112-console.png` | Local Zsh/tmux console running `aguja status` and `aguja doctor` (`1.1.2`) |
