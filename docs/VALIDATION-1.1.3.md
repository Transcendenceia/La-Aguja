# LA AGUJA Rescue Disk 1.1.3 — final artifact validation

Source tag: `v1.1.3` (paired with Flash Imager `1.3.0` / `flash-imager-v1.3.0`).
Build date: 2026-12-04 / 2026-12-05.

## Exact files

- **IMG:** 4,775,215,104 bytes, SHA-256 `55bac29b332f60ea54f8619501cb002c0e33fd68dc9da94d57c1a26fed675453`.
- **ISO:** 2,089,424,896 bytes, SHA-256 `8d9d7a4c1514fd35fca48f3eead286a78b9f9bb86e3f63dfe19f3e0bf629542b`.
- **IMG.ZST:** 2,044,881,147 bytes, SHA-256 `10b8789b6d0fffa57948d8a559f59c383abba4201cdf1a13b9d2ca9174c0da61`.
- **Parts (1792 MiB ceiling):**
  - `aguja-1.1.3-amd64.img.part01`: 1,879,048,192 bytes, SHA-256 `89c8e3218ba2bb2e1e734b8a37d2245b8b84eddd4344bf342e2df5d952ec993e`
  - `aguja-1.1.3-amd64.img.part02`: 1,879,048,192 bytes, SHA-256 `666dec7d28d5e3c16697d14b5d597bd74a9c593de2463dbfaf5e1cc6ca408489`
  - `aguja-1.1.3-amd64.img.part03`: 1,017,118,720 bytes, SHA-256 `711dc6e22a29eaf799605e0a321bcdfa595a6f5dad0de7d647ecea8f276d5ca2`

Concatenating all three IMG parts in numerical order reproduces the exact whole
IMG SHA-256 (`55bac29b…`). Full `zstd -dc` stream decompression reproduces the
exact same whole IMG SHA-256. Do not flash a single part as a whole image.

## Factory and provenance

- Built from the clean isolated public Debian 13 factory (`build-rootfs.sh --public`
  and `build-image.sh --public` using separate `rootfs-public` and output directories).
- `release.json` declares `"distribution": "public"`, `"version": "1.1.3"`,
  `"required_clis": ["codex", "opencode"]`, `"harness_lock_sha256": "50e7d0920e3918c23cca08e7c56b6ef1bb01ef6fe986f90013331f373eabc337"`
  (matching `config/harnesses.json`), and includes `optional-harnesses-v1` and
  `portable-skills-v1`.
- Public SquashFS inventory verified free of Claude Code and Antigravity installation
  paths, owner profiles, provider sessions, SSH host keys, Wi-Fi credentials, and
  tailnet enrollment state.
- Bundled versions in public rootfs: Node.js `24.23.0`, Codex CLI `0.174.0`,
  OpenCode `1.19.6`, Tailscale `1.106.4`, Helium `0.22.6.1`, Yazi `v26.9.1`.
  Optional pinned official manifests in `harnesses.json`: Claude Code `2.1.336`,
  Antigravity `1.5.24`.
- Full Debian package and source references accompany this release in `packages.tsv`,
  `third-party-sources.tsv`, `harnesses.json`, `NOTICE.md`, and `LICENSE`.

## Checks on this final IMG

- **Unit & hygiene suites:**
  - `python3 scripts/audit-public.py`: `ok: true`, `findings: []`.
  - Python runtime tests (`tests/`): 320 tests — 319 passed, 1 skipped, 0 failed.
  - Flash Imager tests (`desktop/`): 166 tests — 155 passed, 11 skipped, 0 failed.
  - Public site tests (`server/`): 14 tests — 14 passed, 0 failed.
- **Linux Flash Imager → UEFI/KVM full boot & reboot persistence (PASS):**
  - Real Linux Flash Imager prepared the canonical 1.1.3 public IMG (`55bac29b…`)
    with both official vendor packages (SHA-512 verified), synthetic sessions,
    encrypted AES-GCM profile capsule, and a synthetic Claude Code `SKILL.md`.
  - Booted unmodified in UEFI/KVM with isolated network (`restrict=on`): visual
    unlock gate confirmed before SSH on both boots, all four CLIs executed
    offline, synthetic sessions and `SKILL.md` restored in native user path with
    live ownership and `0600` permissions, and `codex_safe` + persistence
    verified before and after an orderly reboot.
- **Windows-native Flash Imager → UEFI/KVM full boot & reboot persistence (PASS):**
  - Unprivileged Windows 11 Pro (`22631`) interactive session ran the packaged
    Windows Flash Imager against the canonical 1.1.3 public IMG (`55bac29b…`)
    with both official vendor packages (SHA-512 verified), synthetic SSH key,
    synthetic sessions, encrypted profile capsule, and synthetic `SKILL.md`
    (`originalUnchanged: true`, `physicalMedia: false`).
  - Transferred `prepared.img` (`sha256 f3531761d06a5d85006468b95bc626c9494b14bcd983a080bdfc3ae39a076149`)
    and booted unmodified in UEFI/KVM with isolated egress (`restrict=on`):
    visual unlock gate «LA AGUJA | DESBLOQUEAR PERFIL» verified before SSH on
    first boot and reboot, all four CLIs verified offline, synthetic sessions and
    `SKILL.md` restored with mode `0600`, and `codex_safe` + reboot persistence
    passed (`boot_and_checks_seconds: 85.6`).
- **Live download + LUKS2 snapshot persistence (verified on 1.1.3 candidate):**
  - UEFI/KVM clean clone downloaded both official CLIs from vendor endpoints,
    saved an encrypted LUKS2 global snapshot, verified the visual LUKS unlock
    prompt on reboot, and ran all four CLIs offline.
- **Signed catalog verification:**
  - `desktop/core.cjs::verifyManifest` and `desktop/imager-updates.cjs::releases`
    (`win32` and `linux`) passed against the pinned Ed25519 key (`aguja-public-2026-10-09`).

## Explicit scope limits

- The ISO (`aguja-1.1.3-amd64.iso`) was built and SHA-256 verified from the same
  public factory rootfs but was not separately booted in VM QA; boot validation
  covered the complete IMG.
- Virtual KVM/QEMU tests with synthetic profiles and isolated network do not
  certify Secure Boot, physical Wi-Fi/GPU compatibility, real third-party AI
  account sign-in, or live model inference using restored skills.
- Factory SSH defaults to `aguja` / `aguja` when left unconfigured; configure
  personal SSH keys/passwords and encrypted profiles in Flash Imager.
