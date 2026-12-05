# LA AGUJA Flash Imager 1.3.0 · Windows and Linux (Optional Official Harnesses & Portable Skills)

Flash Imager 1.3.0 ships alongside **Rescue Disk 1.1.3** (`v1.1.3`) with opt-in
staging of official AI agent packages, encrypted portable `SKILL.md` selection,
and a Windows save-dialog fallback fix verified natively on Windows 11.

## What's new in 1.3.0

- **Opt-in official AI harness staging (`optional-harnesses-v1`):**
  - On compatible public Rescue Disk images (`1.1.3+`), users can opt in to
    download **Claude Code** and/or **Antigravity** directly from their official
    vendor URLs during USB preparation.
  - Flash Imager validates `config/harnesses.json` against the image's
    `harness_lock_sha256`, verifies each archive's pinned **SHA-512**, and stages
    chunks only into the user's private prepared copy—never touching the factory
    source image and never copying host binaries.
- **Portable `SKILL.md` selection (`portable-skills-v1`):**
  - Select trusted `SKILL.md` files per harness during preparation (up to 16
    files, 64 KiB per file, 512 KiB total) without requiring a portable login.
  - Strictly requires an encrypted profile capsule; rejects incompatible target
    images lacking `portable-skills-v1`; preserves existing skills during USB CFG
    edits without exposing their contents to the renderer.
  - Only chosen `SKILL.md` files are included—no host scripts, hooks, plugins, or
    arbitrary folders.
- **Windows save-dialog resilience (`userDir()` fallback):**
  - Fixed an issue on Windows where a redirected or missing Known Folder
    (`Downloads` pointing to a non-existent path) caused `app.getPath('downloads')`
    to throw and abort image preparation.
  - All seven save dialogs now fall back gracefully across `downloads` →
    `documents` → `home` → OS temp directory.
- **Full 1.2.1 parity preserved:**
  - All 8 USB Rescue steps, 4-step **IoT · MCU** mode (11 ESP32-family boards, 6
    prebuilt `v1.4.0` firmwares, USB auto-detection, pure-JS NVS v2 generator,
    bundled standalone Windows `esptool.exe` with zero Python, complete English
    localization), reusable `.aguja` profiles, and signed catalogue verification.

## Distribution and provenance

Windows portable `.exe`, Linux `AppImage`, `.deb`, and portable `-linux-x64.tar.gz`
are accompanied by `SHA256SUMS-imager-1.3.0-windows`, `SHA256SUMS-imager-1.3.0-linux`,
`SHA256SUMS-imager-1.3.0`, `aguja-flash-imager-1.3.0-source.tar.gz`, signed
`catalog.json`, and `VALIDATION-IMAGER-1.3.0.md`.

The corresponding Imager source is tagged `flash-imager-v1.3.0`. Installers are
hosted under release tag `v1.3.0` to satisfy the Imager updater URL contract
(`/releases/download/v<version>/`), while `v1.1.3` is the latest Rescue Disk
release and carries the same signed `catalog.json` advertising both Rescue Disk
1.1.3 and Flash Imager 1.3.0.

## Español

**Flash Imager 1.3.0** acompaña a **Rescue Disk 1.1.3** (`v1.1.3`) en **Windows y
Linux** con tres novedades principales:

- **Preparación opcional de arneses oficiales (`optional-harnesses-v1`):** permite
  elegir **Claude Code** y/o **Antigravity** para descargarlos directamente desde
  sus proveedores oficiales con verificación **SHA-512** fijada por el lock de la
  imagen, escribiéndolos únicamente en tu copia privada sin alterar la IMG de
  fábrica ni copiar binarios del equipo anfitrión.
- **Selección de skills portables (`portable-skills-v1`):** permite añadir
  archivos `SKILL.md` de confianza por arnés dentro del perfil cifrado (hasta 16
  archivos, 64 KiB cada uno y 512 KiB en total), sin depender de un login portable
  ni arrastrar scripts, hooks o plugins. Al editar un USB existente se conservan
  las skills previas sin exponerlas al renderer.
- **Corrección en diálogos de guardado de Windows (`userDir()`):** evita que una
  carpeta *Descargas* redirigida o inexistente aborte la preparación; aplica
  respaldo automático Descargas → Documentos → carpeta personal → temporal en los
  7 diálogos de guardado.
- **Paridad completa con 1.2.1:** conserva los 8 pasos USB, el modo **IoT · MCU**
  (11 placas ESP32, 6 firmwares `v1.4.0`, localización inglesa completa y
  `esptool.exe` sin Python en Windows) y los perfiles `.aguja` cifrados.
