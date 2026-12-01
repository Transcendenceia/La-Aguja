# Real Product Gallery & Walkthrough Videos · Imager 1.2.0 & Rescue 1.1.2

[Español](SCREENSHOTS.es.md) · [Getting started](GETTING-STARTED.md) · [IoT ESP32](IOT.md) · [Documentation](README.md)

Unaltered captures and screen recordings from the shipped **Flash Imager 1.2.0** (Linux Electron build in an isolated `HOME`) and the official SHA-256-verified **Rescue Disk 1.1.2** ISO booted live in a synthetic QEMU QA VM. All network names, Headscale URLs (`https://headscale.example`), hostnames and QEMU NAT addresses (`10.0.2.15`) are synthetic QA data—never personal credentials or connection instructions.

## Interactive walkthrough videos (watch on the web)

Both real walkthrough videos play directly in the browser on the official website (zero external trackers, served directly from `aguja.transcendenceia.net` in WebM VP9 & MP4 H.264):

- **[Watch Flash Imager 1.2.0 & Rescue Disk 1.1.2 demos on aguja.transcendenceia.net/en#demos](https://aguja.transcendenceia.net/en#demos)**
- Raw repository files:
  - [`demo-imager-120-walkthrough.mp4`](../server/public/docs-images/120/demo-imager-120-walkthrough.mp4) · [`.webm`](../server/public/docs-images/120/demo-imager-120-walkthrough.webm) — 8-step USB Rescue wizard + parallel 4-step `IoT · MCU` ESP32 mode.
  - [`demo-rescue-112-walkthrough.mp4`](../server/public/docs-images/120/demo-rescue-112-walkthrough.mp4) · [`.webm`](../server/public/docs-images/120/demo-rescue-112-walkthrough.webm) — GRUB -> TranscendenceIA pixel cockpit -> AI Agents -> Codex Safe/YOLO -> Updates -> Power/Persist -> Zsh/tmux console.

## Flash Imager 1.2.0 (USB Rescue + IoT · MCU)

![Flash Imager 1.2.0 USB Rescue wizard in English](../server/public/docs-images/120/imager-120-usb-en.png)

![Flash Imager 1.2.0 IoT MCU board catalog in English](../server/public/docs-images/120/imager-120-iot-boards-en.png)

![Flash Imager 1.2.0 IoT Flash Map and NVS v2 summary](../server/public/docs-images/120/imager-120-iot-flash-es.png)

| Capture | What it shows |
| --- | --- |
| [USB Step 01 · English](../server/public/docs-images/120/imager-120-usb-en.png) / [Spanish](../server/public/docs-images/120/imager-120-usb-es.png) | 8-step USB Rescue wizard & Ed25519-signed Rescue Disk `1.1.2` catalogue |
| [USB Step 02 · Connectivity](../server/public/docs-images/120/imager-120-network-es.png) | Independent live language, keyboard layout, Ethernet and prioritized Wi-Fi |
| [USB Step 04 · AI tools](../server/public/docs-images/120/imager-120-ai-cloud-es.png) | Optional Codex, Claude Code, Antigravity, OpenCode and env var preparation |
| [USB Step 05 · Private network](../server/public/docs-images/120/imager-120-tailnet-es.png) | Optional Tailscale / self-hosted Headscale enrollment (`https://headscale.example`) |
| [USB Step 06 · NAS & cloud](../server/public/docs-images/120/imager-120-nas-es.png) | Portable SMB/NAS, SFTP, WebDAV, S3, Drive, OneDrive, Dropbox & `rclone.conf` import |
| [USB Step 07 · Encrypted disks](../server/public/docs-images/120/imager-120-recovery-es.png) | BitLocker (48-digit) and LUKS1/LUKS2 recovery key vault for target machines |
| [USB Step 08 · Create disk](../server/public/docs-images/120/imager-120-create-es.png) | Unlock-at-boot encryption mode and complete profile summary |
| [IoT Step 01 · Boards EN](../server/public/docs-images/120/imager-120-iot-boards-en.png) / [ES](../server/public/docs-images/120/imager-120-iot-boards-es.png) | 11 ESP32-family profiles, bundled `v1.4.0` status badges and USB silicon auto-detect |
| [IoT Step 02 · Wi-Fi & SoftAP](../server/public/docs-images/120/imager-120-iot-wifi-es.png) | Prioritized multi-Wi-Fi (up to 8 networks) with SoftAP disabled by default |
| [IoT Step 03 · Tailnet & proxy](../server/public/docs-images/120/imager-120-iot-tailnet-es.png) | Tailscale / Headscale control plane, exit node, dynamic Wi-Fi subnet router & DNS relay |
| [IoT Step 04 · Flash & NVS map](../server/public/docs-images/120/imager-120-iot-flash-es.png) | Full node summary, expanded Flash/NVS v2 address table, serial boot check & 1-click flash erase |

## Rescue Disk 1.1.2 (Live QEMU QA VM)

![Rescue Disk 1.1.2 GRUB boot menu](../server/public/docs-images/120/rescue-112-grub.png)

![Rescue Disk 1.1.2 TranscendenceIA pixel cockpit](../server/public/docs-images/120/rescue-112-cockpit.png)

![Rescue Disk 1.1.2 Codex Safe vs YOLO execution mode dialog](../server/public/docs-images/120/rescue-112-agent-mode.png)

![Rescue Disk 1.1.2 local Zsh/tmux console running aguja status and aguja doctor](../server/public/docs-images/120/rescue-112-console.png)

| Capture | What it shows |
| --- | --- |
| [GRUB boot menu](../server/public/docs-images/120/rescue-112-grub.png) | TranscendenceIA GRUB screen with Agujita, diagnostic & `nomodeset` boot options |
| [Pixel cockpit (`1.1.2`)](../server/public/docs-images/120/rescue-112-cockpit.png) | Native framebuffer cockpit with 10 task tiles, live SSH info (`10.0.2.15` QEMU NAT) and Agujita |
| [AI Agents selector](../server/public/docs-images/120/rescue-112-agents.png) | Direct launcher for Codex, Claude Code, Antigravity, OpenCode and OAuth login flows |
| [Codex Safe / YOLO dialog](../server/public/docs-images/120/rescue-112-agent-mode.png) | Explicit per-launch permission dialog (`workspace-write` sandbox + human tool approval vs YOLO) |
| [Interactive Updates](../server/public/docs-images/120/rescue-112-updates.png) | `LA AGUJA · Actualizaciones` signed catalogue checker for RAM or persistent USB updates |
| [Power & Persist menu](../server/public/docs-images/120/rescue-112-power.png) | `Power off`, `Restart`, `Persist & power off`, and `Persist & restart` options |
| [Local Zsh/tmux console](../server/public/docs-images/120/rescue-112-console.png) | Live `aguja status` and `aguja doctor` diagnostics confirming all tools & services in `1.1.2` |

## Evidence limits & archival galleries

These captures do not claim third-party AI account authentication, physical USB writing/read-back, recovered customer data, or universal hardware/Secure Boot certification. Detailed release validation lives in [RELEASE-1.1.2.md](RELEASE-1.1.2.md), [RELEASE-IMAGER-1.2.0.md](RELEASE-IMAGER-1.2.0.md), and [provenance inventory](../server/public/docs-images/120/README.md). Historical captures remain preserved under [`docs-images/099/`](../server/public/docs-images/099/) and [`docs-images/101/`](../server/public/docs-images/101/) for earlier release notes ([0.9.9](RELEASE-0.9.9.md), [1.0.1](RELEASE-1.0.1.md)).

The [interactive web guide](https://aguja.transcendenceia.net/en/docs) includes image zoom with Escape/focus return, embedded walkthrough videos, chapter search, copyable prompts, a temporary checklist and print-to-PDF. Without JavaScript the guide, plans and media links remain accessible.
