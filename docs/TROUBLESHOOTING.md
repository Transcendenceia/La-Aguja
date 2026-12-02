# Troubleshooting · LA AGUJA (Rescue 1.1.2 · Imager 1.2.1 · IoT ESP32 v1.4.0)

[Español](TROUBLESHOOTING.es.md) · [Getting started](GETTING-STARTED.md) · [IoT ESP32](IOT.md) · [Gallery](SCREENSHOTS.md)

Locate the failing layer before changing anything. Record the exact version (`Rescue 1.1.2`, `Flash Imager 1.2.1`, `IoT v1.4.0`, or `Agent Skill 1.3.0`), operating system, action taken and redacted error. A healthy `aguja doctor` is not proof of disk health, successful recovery or third-party AI authentication.

## USB Rescue Disk & Flash Imager 1.2.1

| Symptom | Check first | Next action |
| --- | --- | --- |
| Catalogue or download fails | Connectivity, system clock, Ed25519 signature and exact filename | Retry from the official signed catalogue; never bypass a signature or SHA-256 failure |
| `ENOSPC` while preparing | Free space on the work volume for base + decompressed image + private copy + optional backup | Choose a larger work folder on Windows or another output filesystem; keep the original base |
| Local image is rejected | Is it still `.img.zst`, an `.iso`, or an incomplete download? | Verify `SHA256SUMS`, decompress `.img.zst` to `.img` and select the `.img` |
| USB absent or rejected | Model, serial, real usable capacity, USB port and internal/OS-disk protection | Stop if identity is uncertain; never disable internal/system-disk safeguards |
| UAC / Polkit cancelled | Was local writer elevation approved? | Reattempt only after confirming the exact target USB; cancelled elevation writes nothing |
| Interrupted flash | Write and full SHA-256 read-back did not finish | Diagnose first and reflash cleanly; never treat an unverified USB as ready |
| Firmware will not boot USB | x86-64 architecture, firmware boot menu, image integrity and Secure Boot policy | Check vendor firmware guidance; BIOS/UEFI VM tests do not certify Secure Boot on every PC |
| VM boots from fixed virtual disk | Rescue `1.1.2` defers automatic `DATA` expansion on non-removable/fixed disks | Expected safeguard: startup continues with existing `DATA` capacity without touching internal disks |
| LUKS / profile unlock phrase rejected | Keyboard layout/variant, Caps Lock and the profile unlock phrase (not SSH password) | Enter locally with the configured layout; encrypted vaults cannot be recovered without their phrase |
| No network on live boot | Link state, DHCP, prioritized Wi-Fi profiles and NetworkManager | Run `ip -br address` and `aguja doctor`; test Ethernet first to isolate Wi-Fi drivers |
| SSH unavailable | Live IP, configured port, early LUKS unlock completion, credentials and host fingerprint | Verify on LAN first; do not expose SSH directly to the public Internet |
| Tailnet connected vs. saved state | Rescue `1.1.2` separates live connection state from saved encrypted identity checkpoint | Verify `aguja tailscale --json` and control-plane ACLs; use a valid reusable/scoped key when re-enrolling |
| AI tool installed but login fails | Provider account, Internet access, quota and official auth flow | Run `aguja login codex|claude|antigravity` locally or native headless login over SSH; imported sessions are not guaranteed fresh |
| SSH OAuth callback fails | Callback targets the remote host's `localhost` | Use the provider's headless/device-code login or API key; local callback forwarding is not automatic |
| BitLocker / LUKS volume locked or Windows hibernated | Owner's recovery key and filesystem dirty/hibernated flag | Never bypass encryption or force read-write mount of a hibernated Windows partition |
| Disk read errors increase | Physical hardware instability and value of the data | Stop repeated scans immediately; image conservatively with `ddrescue` to a separate healthy destination or consult a specialist |
| Persistent update fails or stays partial | Writable `1.0+` USB, free `DATA` space and available RAM | Review `aguja update status --json`; factory and previous generations remain selectable via `aguja update rollback` |
| Console history looks missing | Local `tmux` 10,000-line RAM buffer vs. alternate-screen full-screen apps | Return to the shell prompt (`Esc` in copy mode); save important reports explicitly to external storage |

Encrypted profiles force `persistent_home=no` at boot. Legacy plaintext configurations may still retain unencrypted HOME.

## LA AGUJA IoT · ESP32 microcontrollers (v1.4.0)

| Symptom | Check first | Next action |
| --- | --- | --- |
| Board not detected on USB | Charge-only cable vs. data cable, USB-UART driver (CP210x / CH340 / native USB-JTAG), or Linux `dialout`/`uucp` group | Swap to a known data cable; click **Auto-detect** or hold `BOOT` while tapping `RESET` to enter ROM bootloader mode |
| Flash fails on Windows (`COM*`) | Another serial monitor (Arduino IDE, PuTTY, PlatformIO) holding the COM port open | Close serial monitors and retry; Flash Imager `1.2.0` bundles `esptool.exe` (no Python required) |
| Wrong ESP32 variant / boot loop after flash | Octal PSRAM (`esp32s3-oct`) vs. Standard (`esp32s3-std`) or wrong flash mode | Run **Auto-detect** in Step 01 so `esptool` probes real chip/PSRAM metadata, or click **Erase flash** before reflashing |
| Board does not join Headscale | HTTPS control URL, **64-hex Headscale Noise public key**, DERP region ID and valid pre-auth key | Double-check `ctrlHost`, `noisePubKey` and pre-auth key expiry/reusability; inspect live boot output over 115200 baud USB serial |
| Exit node or subnet routes do not route traffic | Routes must be approved on your Tailscale admin console or Headscale server | Approve advertised `0.0.0.0/0`, `::/0` and upstream Wi-Fi CIDR routes in your control plane |
| No local SoftAP Wi-Fi network visible | SoftAP (`aguja-iot-ap`) is **disabled by default** in Flash Imager `1.2.0` | Expected security default: enable SoftAP explicitly in Step 02 or via `aguja-iot` REST API if needed |
| Need to wipe a test ESP32 completely | Stored Wi-Fi credentials, tailnet keys or NVS config on flash | Use **Erase flash** in Flash Imager `1.2.0` Step 04 or `factory-reset` over the 115200 baud USB-serial CLI |

## Report a reproducible problem

Open an issue on the [GitHub issue tracker](https://github.com/Transcendenceia/La-Aguja/issues) with exact versions (`Rescue 1.1.2`, `Imager 1.2.1`, `IoT v1.4.0`, `Skill 1.3.0`), OS, expected vs. observed behaviour, minimal steps, and whether it occurred on physical hardware or a VM. Attach only redacted diagnostics — never upload private images, `.aguja` profiles, tokens, passwords, recovery keys, or personal data.

[USB reference](USB.md) · [Rescue 1.1.2 release](RELEASE-1.1.2.md) · [Imager 1.2.1 release](RELEASE-IMAGER-1.2.1.md) · [Workflow ideas](SHOWCASE.md)
