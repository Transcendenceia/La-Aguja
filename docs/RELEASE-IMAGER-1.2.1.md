# LA AGUJA Flash Imager 1.2.1 · Windows and Linux (English IoT UI & International QA)

Flash Imager 1.2.1 is a maintenance release on top of **1.2.0** that ships complete
English localization for the parallel **IoT · MCU** workflow in the packaged Linux and
Windows binaries. **Rescue Disk remains 1.1.2** and is not rebuilt or modified.

## What's new in 1.2.1

- **Complete English localization for `IoT · MCU` mode:**
  - Added 178 English UI translations in `runtime/locale-catalog.json` (including all
    4 `IoT · MCU` steps, USB auto-detection, Multi-Wi-Fi, SoftAP, Tailscale/Headscale
    proxy options, Flash memory map table, serial boot verification, 1-click flash erase,
    and all 11 ESP32 board descriptions) with clean fallback synced across all 6 catalog
    languages.
  - Wired live language switching in `desktop/ui/renderer.js` so switching `#app-language`
    re-renders ESP32 board cards, family filter chips, node summaries and serial port
    notices immediately without reopening the app.
- **Full 1.2.0 ESP32 IoT + Rescue 1.1.2 feature parity preserved:**
  - All 11 ESP32-family board profiles (`ESP32-C6`, `ESP32-S3` Octal/Std, `ESP32-C3`,
    `ESP32`, `ESP32-S2`), 6 bundled prebuilt `v1.4.0` firmwares, real USB chip
    auto-detection, SoftAP disabled by default, pure-JS 48 KiB NVS v2 generator,
    bundled standalone Windows `esptool.exe` (zero Python on Windows), and all 8 USB
    Rescue steps (`01 Image` through `08 Create disk`).

## Distribution and provenance

Windows portable `.exe`, Linux `AppImage`, `.deb` and portable `.tar.gz` are accompanied by
`SHA256SUMS-imager-1.2.1-windows`, `SHA256SUMS-imager-1.2.1-linux`, `SHA256SUMS-imager-1.2.1`,
`aguja-flash-imager-1.2.1-source.tar.gz`, signed `catalog.json` and `VALIDATION-IMAGER-1.2.1.md`.

The corresponding Imager source is tagged `flash-imager-v1.2.1`. Installers are hosted under
release tag `v1.2.1` to satisfy the Imager updater URL contract (`/releases/download/v<version>/`),
while `v1.1.2` remains the latest Rescue Disk release and carries the updated signed `catalog.json`
advertising both Rescue Disk 1.1.2 and Flash Imager 1.2.1.

## Español

**Flash Imager 1.2.1** es una versión de mantenimiento sobre **1.2.0** para **Linux y Windows**
que incorpora en los ejecutables publicados la traducción completa al inglés del modo
**IoT · MCU**:

- **178 nuevas cadenas en inglés** en `runtime/locale-catalog.json` (los 4 pasos de
  `IoT · MCU`, autodetección USB, Multi-Wi-Fi, SoftAP, opciones proxy Tailscale/Headscale,
  mapa Flash/NVS v2, verificación serie, borrado de flash y las 11 descripciones de placas
  ESP32), sincronizadas con los 6 idiomas del catálogo.
- **Cambio de idioma en caliente** en `desktop/ui/renderer.js` para tarjetas de placas,
  filtros por familia, resumen del nodo y avisos de puerto serie.
- **Rescue Disk sigue en 1.1.2** sin cambios; se mantienen intactos los 8 pasos USB, las 11
  placas ESP32, los 6 firmwares `v1.4.0` integrados y `esptool.exe` sin Python en Windows.
