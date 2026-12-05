<p align="center"><img src="branding/brand-lockup.png" width="700" alt="LA AGUJA Rescue Disk with Agujita, our mascot"></p>

<p align="center"><strong>Your command post fits in a pocket.</strong><br>Bootable x86-64 Linux + AI agents on USB, plus pocket ESP32 tailnet nodes—on your own hardware and private network.</p>

<p align="center"><a href="https://aguja.transcendenceia.net/en">Download</a> · <a href="https://aguja.transcendenceia.net/en#demos">Watch demos</a> · <a href="docs/GETTING-STARTED.md">Get started</a> · <a href="docs/PLATFORM.md">Explore missions</a> · <a href="docs/README.md">Documentation</a> · <a href="README.es.md">Español</a></p>

**Flash Imager 1.3.0 · Rescue Disk 1.1.3 · IoT ESP32 v1.4.0 · Agent Skill 1.3.0 · x86-64 + ESP32**
English is the primary repository language; [Spanish](README.es.md) is secondary. The website and operational guides are available in **eight languages**.

**Your computer does not need an installed OS to start its next project.** LA AGUJA combines four open-source pieces under one roof: a bootable Debian 13 x86-64 live workbench (**Rescue Disk 1.1.3**) with **Codex CLI, OpenCode, Claude Code and Antigravity**, pocket **ESP32 IoT v1.4.0** tailnet proxy nodes, a cross-platform desktop flasher (**Flash Imager 1.3.0** for Linux & Windows), and a headless **Agent Skill 1.3.0** (Node.js 22+, zero Electron/Python). Recovery is one mission, not the whole product.

**Your workstation → Flash Imager 1.3.0 / Agent Skill 1.3.0 → Live USB (x86-64) + ESP32 IoT nodes → Your own Tailscale / Headscale.**

The live USB runs a **writable RAM overlay over a read-only image**; it does not copy the entire USB into RAM or run AI in firmware. No internal disk is mounted or changed automatically at startup. Save useful outputs to chosen storage: RAM is temporary, while deliberate writes or verified encrypted persistence snapshots (`Persist & power off`) survive reboots. Cloud AI requires Internet and your own provider account; conventional Linux tools work offline. [Explore twenty missions for Linux and Windows](docs/PLATFORM.md).

No LA AGUJA account, proprietary relay or hosted terminal. Third-party licences and terms remain separate: [NOTICE](NOTICE.md).

> **Real control, real responsibility.** The `aguja` OS account has unrestricted sudo/root. In Rescue Disk `1.1.3`, **Codex Safe** enforces a `workspace-write` sandbox with networking disabled and fresh human confirmation for every tool or sandbox escape ([policy and scope](docs/HARNESSES.md#corrección-de-codex-seguro--2026-10-10)). Booting never automatically mounts, repairs, installs or writes to internal disks. Identify source and destination, preserve a backup and approve changes before making them.

## See the actual product

> **[Watch interactive video walkthroughs (Flash Imager 1.3.0 + Rescue Disk 1.1.3) on aguja.transcendenceia.net/en#demos →](https://aguja.transcendenceia.net/en#demos)**

![Flash Imager 1.3.0 USB Rescue wizard in English](server/public/docs-images/120/imager-120-usb.png)

*Real Linux Flash Imager 1.3.0 capture (English): 8-step USB Rescue wizard with Ed25519-signed Rescue Disk 1.1.3 catalogue and parallel `IoT · MCU` switcher.*

![Flash Imager 1.3.0 IoT MCU mode with 11 ESP32 boards](server/public/docs-images/120/imager-120-iot-boards.png)

*Real Flash Imager 1.3.0 `IoT · MCU` mode: 11 ESP32-family board profiles, bundled generic `v1.4.0` firmwares, USB silicon auto-detection, SoftAP disabled by default, pure-JS NVS v2 and 1-click flash erase.*

![Rescue Disk 1.1.2 TranscendenceIA pixel cockpit with Agujita](server/public/docs-images/120/rescue-112-cockpit.png)

*Real Rescue Disk 1.1.3 capture booted from the official ISO in a synthetic QA QEMU VM: native TranscendenceIA pixel cockpit with Agujita, 10 task tiles and live SSH status (`10.0.2.15` is QEMU NAT test data).*

[Full 18-capture gallery, video walkthroughs and evidence limits](docs/SCREENSHOTS.md).

## Current releases at a glance

- **Rescue Disk `1.1.3` ([release notes](docs/RELEASE-1.1.3.md)):** Clean public factory (`optional-harnesses-v1`: Codex 0.174.0 + OpenCode 1.19.6 built in, Claude Code 2.1.336 & Antigravity 1.5.24 opt-in from official sources with pinned SHA-512, 512 MiB CFG, ISO & IMG.ZST < 2 GiB directly on GitHub); encrypted portable `SKILL.md` support (`portable-skills-v1`, mode `0600`, no host scripts/hooks); Task-oriented TranscendenceIA pixel cockpit with Agujita; early masked LUKS profile unlock before SSH/cockpit; fixed-disk VM boot protection; distinct Tailscale/Headscale connection vs. saved encrypted identity states; direct Chromium/Thunar; encrypted global persistence with verified `Persist & power off` / `Persist & restart`; `aguja hardware --json`, `aguja plan --json`, `aguja storage status --json`; persistent OS/harness/Rescue generations (`aguja update menu` / `rollback`); and native QEMU/KVM + OVMF/SeaBIOS virtualization.
- **Flash Imager `1.3.0` ([release notes](docs/RELEASE-IMAGER-1.3.0.md)):** Opt-in official AI harness staging (`optional-harnesses-v1`), encrypted portable `SKILL.md` selection (`portable-skills-v1`), and Windows save-dialog fallback (`userDir()`), alongside the Cross-platform Linux & Windows preparer combining the **8-step USB Rescue wizard** (`01 Image` through `08 Create disk`, including `06 NAS and cloud`, `07 Encrypted disks`, reusable `.aguja` profiles, and in-place `CFG` editing without reflashing) with the parallel **4-step `IoT · MCU` wizard** for **11 ESP32-family boards** (`ESP32-C6`, `ESP32-S3`, `ESP32-C3`, `ESP32`, `ESP32-S2`), **6 bundled prebuilt `v1.4.0` firmwares**, USB chip auto-detection, pure-JS 48 KiB NVS v2 generation, serial boot verification, 1-click flash erase, and zero-Python Windows flashing via bundled Espressif `esptool.exe`.
- **LA AGUJA IoT `v1.4.0` ([architecture & API](docs/IOT.md) · [module](iot/README.md)):** Tailnet-native ESP32 firmware joining your Tailscale or self-hosted Headscale directly over WireGuard/DERP with exit node, dynamic upstream subnet routing, UDP DNS relay, prioritized multi-Wi-Fi (SoftAP off by default), REST JSON API, embedded dark Web UI, remote Python CLI (`iot/cli/aguja-iot.py`), hardware buses (RF switch, GPIO, PWM, ADC, I2C, UART, SPI), and dual-slot OTA with automatic rollback.
- **Flash Imager Agent Skill `1.3.0` ([release notes](docs/RELEASE-SKILL-1.3.0.md) · [harnesses](skills/flash-imager/references/harnesses.md)):** Portable Agent Skills bundle (`Node.js 22+`, zero Electron/Python) for Codex, Claude Code, OpenCode, Gemini CLI, Cursor and OpenClaw to prepare verified private `.img` files (`imager-profile-v2`) or 48 KiB ESP32 NVS v2 provisioning binaries (`iot-boards`, `iot-nvs`). Stops safely at local files and never flashes USB drives or serial ports automatically. ([ZIP](https://github.com/Transcendenceia/La-Aguja/releases/download/flash-imager-skill-v1.3.0/aguja-flash-imager-skill-1.3.0.zip) · [tar.gz](https://github.com/Transcendenceia/La-Aguja/releases/download/flash-imager-skill-v1.3.0/aguja-flash-imager-skill-1.3.0.tar.gz) · [SHA-256](https://github.com/Transcendenceia/La-Aguja/releases/download/flash-imager-skill-v1.3.0/SHA256SUMS-flash-imager-skill-1.3.0))

## Choose your first mission

| You want to… | Start with… | What you should finish with |
| --- | --- | --- |
| Install and configure Linux on a blank SSD | [System builder](docs/PLATFORM.md#1-from-blank-ssd-to-a-configured-linux) | A configured OS and verified first boot |
| Run guests without installing a host OS | [Pocket datacenter](docs/PLATFORM.md#2-a-pocket-datacenter-on-a-pc-with-no-host-installation) | A resource-budgeted lab using included QEMU and saved guest images |
| Deploy a pocket ESP32 tailnet proxy node | [LA AGUJA IoT](docs/IOT.md) | An enrolled ESP32 node reachable over your Tailscale/Headscale with approved routes |
| Use a spare PC for a LAN demo or workshop | [Pop-up services](docs/PLATFORM.md#3-a-pop-up-lan-workshop-or-demo-station) | A tested temporary service and clean shutdown |
| Build and package software outside the disk environment | [Software factory](docs/PLATFORM.md#4-a-software-factory-independent-of-the-disk) | Reproducible scripts, test results and exported artifacts |
| Prepare a NAS or application server | [Bare-metal bootstrap](docs/PLATFORM.md#5-bootstrap-a-nas-or-application-server-from-bare-metal) | Installed services verified from an authorised client |
| Migrate storage or test a bold configuration | [Migration and experiments](docs/PLATFORM.md#6-a-migration-workshop-outside-both-systems) | Verified data, rollback and repeatable recipes |
| Prepare and deploy Windows | [Windows deployment](docs/PLATFORM.md#16-prepare-and-deploy-an-official-windows-installation) | Official installation kit and verified native Windows boot |
| Diagnose or recover an existing system | [Recovery workflows](docs/SHOWCASE.md) | Observable results and retained backups |

These are **workflow ideas and prompt templates**, not customer testimonials or fabricated success stories. See all [twenty missions](docs/PLATFORM.md).

## Get started

1. **Prepare on a working Windows or Linux PC.** [Download Flash Imager 1.3.0](https://github.com/Transcendenceia/La-Aguja/releases/tag/v1.3.0) (prepares both USB Rescue Disk and ESP32 IoT nodes).
2. **Path A (USB Rescue Disk):** walk through the **8 USB steps** (`01 Image` -> `02 Connectivity` -> `03 Access` -> `04 AI tools` -> `05 Private network` -> `06 NAS and cloud` -> `07 Encrypted disks` -> `08 Create disk`), protect secrets with **Unlock at boot**, confirm the exact USB model/serial/capacity, and wait for full SHA-256 read-back verification.
3. **Path B (ESP32 IoT node):** switch the sidebar toggle to **`IoT · MCU`**, click **Auto-detect** with your ESP32 plugged in, add 1–8 Wi-Fi networks (SoftAP stays off by default), enter your Tailscale/Headscale settings, and flash with live serial verification.
4. **Boot and inspect your USB:**

```sh
aguja profile unlock   # only if the profile is encrypted
aguja status
aguja doctor
lsblk -o NAME,SIZE,MODEL,SERIAL,FSTYPE,LABEL,MOUNTPOINTS
```

[Detailed first-boot & IoT guide](docs/GETTING-STARTED.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)

## A workbench, not a one-click promise

| Area | Included capabilities |
| --- | --- |
| Live base | Debian 13 amd64, BIOS/UEFI paths, read-only squashfs + RAM overlay, native pixel cockpit + on-demand Chromium/Thunar |
| Recovery | GNU ddrescue, TestDisk/PhotoRec, rsync |
| Hardware | smartctl, nvme-cli, hdparm, lshw, PCI/USB inventory, `aguja hardware --json`, `aguja plan --json` |
| Storage & cloud | ext4, Btrfs, XFS, NTFS, exFAT, FAT; LUKS, LVM, RAID, BitLocker (Dislocker); rclone, restic, SMB/NFS/SFTP/WebDAV/S3 |
| Connectivity | NetworkManager, Ethernet/Wi-Fi, OpenSSH, Avahi/mDNS, persistent Tailscale/Headscale identity |
| Virtualization | QEMU x86-64 (`kvm` when supported, `tcg` fallback), `qemu-img`, `qemu-nbd`, OVMF/UEFI and SeaBIOS |
| AI clients | Codex CLI, OpenCode, Claude Code, Antigravity (local OAuth handoff + Codex Safe `workspace-write` sandbox) |
| Operations & building | Zsh, tmux (10,000-line RAM scrollback), Python, curl, git, jq, ripgrep, nano, debootstrap, arch-install-scripts, wimlib |
| IoT companion (`iot/`) | 11 ESP32-family boards, 6 prebuilt `v1.4.0` firmwares, WireGuard/DERP tailnet proxy, REST API & `aguja-iot.py` |

### Local console, SSH & AI sign-in

- Connect via `ssh aguja@IP` with the live address and verified host fingerprint, or over your optional Tailscale/Headscale tailnet. Since Rescue `1.0.2` / `1.1.2`, saved encrypted tailnet identity survives reboots cleanly rather than creating a new node on every boot.
- Locally, `aguja login codex`, `aguja login claude` or `aguja login antigravity` opens sandboxed Chromium on the official sign-in flow with the original PTY; OpenCode uses `opencode auth login`. Over SSH, use provider-native headless auth or API keys.
- `aguja update menu` checks signed updates and applies them in RAM or as verified persistent USB generations with `aguja update rollback`.

### Know what persists

| Location or option | Behaviour |
| --- | --- |
| `AGUJA_CFG` | FAT32 configuration partition (`aguja.conf`); plaintext fields are readable from the USB |
| `AGUJA_DATA` | ext4 workspace, USB SSH host key, and persistent update generations; capsule encryption protects the profile vault, not all of `DATA` |
| `aguja update menu` (persistent) | Saves verified clean boot generations on `DATA`; factory and previous generations stay selectable via `rollback` |
| Encrypted global persistence (`Persist & power off`) | Saves verified encrypted snapshot with real progress; any failure cancels the power action |
| Encrypted profile vault (LUKS) | Unlocks early before SSH/cockpit and forces `persistent_home=no`; never store cleartext tokens on `DATA` |

## Documentation and languages

| Read next | English | Español |
| --- | --- | --- |
| Prepare USB & ESP32 nodes | [Getting started](docs/GETTING-STARTED.md) | [Primeros pasos](docs/GETTING-STARTED.es.md) |
| Real captures & walkthrough videos | [Gallery](docs/SCREENSHOTS.md) | [Galería](docs/SCREENSHOTS.es.md) |
| Build, configure and experiment | [Platform missions](docs/PLATFORM.md) | [Misiones de la plataforma](docs/PLATFORM.es.md) |
| Prompts, tools and deliverables | [Showcase](docs/SHOWCASE.md) | [Ejemplos](docs/SHOWCASE.es.md) |
| Diagnose USB, Rescue & ESP32 issues | [Troubleshooting](docs/TROUBLESHOOTING.md) | [Solución de problemas](docs/TROUBLESHOOTING.es.md) |
| IoT microcontroller nodes (`v1.4.0`) | [LA AGUJA IoT](docs/IOT.md) | [LA AGUJA IoT (ES)](docs/IOT.es.md) |
| All references and release history | [Documentation index](docs/README.md) | [Índice](docs/README.es.md) |

Website & 26-chapter interactive guides: [English](https://aguja.transcendenceia.net/en/docs) · [Español](https://aguja.transcendenceia.net/es/docs) · [Français](https://aguja.transcendenceia.net/fr/docs) · [Deutsch](https://aguja.transcendenceia.net/de/docs) · [Português](https://aguja.transcendenceia.net/pt/docs) · [Italiano](https://aguja.transcendenceia.net/it/docs) · [Nederlands](https://aguja.transcendenceia.net/nl/docs) · [简体中文](https://aguja.transcendenceia.net/zh/docs).

## Develop and verify

[Build and test guide](docs/DEVELOPMENT.md) · [Imager implementation](desktop/README.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Publishing](docs/PUBLISHING.md)

Release validation reports are published per version ([Rescue 1.1.3](docs/RELEASE-1.1.3.md), [Imager 1.3.0](docs/RELEASE-IMAGER-1.3.0.md), [Skill 1.3.0](docs/RELEASE-SKILL-1.3.0.md)). No universal signed Secure Boot chain or Windows Authenticode certificate is claimed; Windows builds also do not perform integrated full-USB image backup before flashing.

## Open source, with a name and a face

Project-owned code, documentation and artwork are **GPL-3.0-or-later**. Earlier MIT grants remain valid; third-party components keep their own licences and terms ([LICENSE](LICENSE) · [NOTICE](NOTICE.md)).

**LA AGUJA** is the brand; **Agujita**, the chrome needle with amber eyes and a curled moustache, is the mascot. Names and technical identifiers are not translated. [Brand language](docs/BRAND-LANGUAGE.md) · [TranscendenceIA](https://www.transcendenceia.net/proyectos/la-aguja-rescue-disk).

## Support the project

Every machine can become the start of something new. If LA AGUJA helps you build, experiment or recover, a coffee helps keep the project moving. Donations are optional; the tools remain available.

<p align="center"><a href="https://ko-fi.com/transcendenceia"><img src="branding/donation/support-en.svg" width="360" alt="Buy us a coffee · Ko-fi"></a></p>
