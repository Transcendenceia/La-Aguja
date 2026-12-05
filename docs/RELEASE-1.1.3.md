# LA AGUJA Rescue Disk 1.1.3

Public factory release over 1.1.2. Public factory images contain no owner profile,
provider sessions, SSH host keys, tailnet node identity, or credentials, and do
not bundle proprietary Claude Code or Antigravity binaries in the public rootfs.

## What's new in 1.1.3

- **Clean public distribution (`optional-harnesses-v1`):**
  - Public factory images (`build-rootfs.sh --public`, `build-image.sh --public`)
    include **Codex CLI 0.174.0** and **OpenCode 1.19.6** on **Node.js 24.23.0**,
    plus **Tailscale 1.106.4** and **Helium 0.22.6.1**, while keeping **Claude Code
    2.1.336** and **Antigravity 1.5.24** as opt-in official installs pinned by
    SHA-512 in `config/harnesses.json`.
  - Users can either stage the official vendor packages into their own private USB
    copy during preparation with **Flash Imager 1.3.0** (verified offline at boot
    after profile unlock) or install them directly from official vendor URLs inside
    the live session (`aguja install-agent claude|antigravity`) and save via the
    encrypted global snapshot (`aguja persist save`).
  - `aguja doctor` reports Claude Code and Antigravity as `instalable` (optional)
    on public factory builds rather than a failure.
  - Public `AGUJA_CFG` partition expanded to 512 MiB to accommodate opt-in staged
    official packages cleanly.
- **Portable agent skills (`portable-skills-v1`):**
  - Encrypted profiles can carry user-selected `SKILL.md` files per harness (up to
    16 files, 64 KiB per file, 512 KiB total).
  - Runtime requires an encrypted capsule, restores selected skills into each
    harness's native user path with `0600` permissions, and never overwrites an
    existing skill.
  - Only explicitly selected `SKILL.md` files are carried—no host scripts, hooks,
    plugins, or binaries are imported.
- **Direct GitHub asset sizes (< 2 GiB):**
  - Removing proprietary harness binaries from the public rootfs brings both
    `aguja-1.1.3-amd64.iso` (1.95 GiB) and `aguja-1.1.3-amd64.img.zst` (1.90 GiB)
    below GitHub's 2 GiB asset limit, so ISO, IMG.ZST, and the three IMG parts are
    all hosted directly in this release.

**Paired release:** **Flash Imager 1.3.0** (`v1.3.0`) ships optional official
harness staging, portable `SKILL.md` selection, and the Windows save-dialog
fallback fix. **Agent Skill remains 1.3.0** (`flash-imager-skill-v1.3.0`).

Final artifact hashes, test coverage, and end-to-end Linux + Windows-native
UEFI/KVM boot validation accompany this release in `VALIDATION-1.1.3.md` and
`SHA256SUMS`. Virtual BIOS/UEFI tests do not certify Secure Boot, physical Wi-Fi,
GPU hardware, or real provider logins.

## Download and use

Use **Flash Imager 1.3.0** and the signed `catalog.json` to download, verify, and
prepare a USB. For manual import, decompress `aguja-1.1.3-amd64.img.zst` first;
alternatively concatenate `part01`, `part02`, and `part03` in order and verify the
complete IMG SHA-256 (`55bac29b332f60ea54f8619501cb002c0e33fd68dc9da94d57c1a26fed675453`).
Never flash a single part as a full image. The ISO is the standalone live/VM
format, not the configurable Imager IMG. Factory SSH is `aguja` / `aguja`;
provision personal access in Flash Imager. LUKS protects the profile vault, not
all `DATA`. AI clients require Internet and your own provider authorization.

## Novedades / Español

- **Distribución pública limpia (`optional-harnesses-v1`):** la raíz pública
  incluye **Codex CLI 0.174.0**, **OpenCode 1.19.6**, **Node.js 24.23.0**,
  **Tailscale 1.106.4** y **Helium 0.22.6.1**, sin redistribuir binarios de
  Claude Code ni Antigravity. Ambos pueden prepararse bajo demanda desde sus
  fuentes oficiales con SHA-512 fijado usando **Flash Imager 1.3.0** (solo en tu
  copia privada) o instalarse desde el propio live y guardarse en la instantánea
  cifrada. `AGUJA_CFG` pasa a 512 MiB en la fábrica pública.
- **Portabilidad de skills (`portable-skills-v1`):** los perfiles cifrados pueden
  transportar archivos `SKILL.md` elegidos por arnés (máximo 16 archivos, 64 KiB
  por archivo y 512 KiB en total). El runtime exige cápsula cifrada, restaura cada
  skill en su ruta nativa con permisos `0600` y no sobrescribe una existente. No
  se copian scripts, hooks, plugins ni ejecutables del equipo anfitrión.
- **ISO e IMG.ZST directas en GitHub (< 2 GiB):** al quedar la imagen pública por
  debajo de 2 GiB, tanto `aguja-1.1.3-amd64.iso` como `aguja-1.1.3-amd64.img.zst`
  y las tres partes `.part01`–`.part03` se alojan directamente en esta release.
- **Flash Imager 1.3.0** (`v1.3.0`) acompaña esta versión con la preparación de
  arneses opcionales, selección de `SKILL.md` y la corrección de rutas de guardado
  en Windows. **Agent Skill sigue en 1.3.0**.

La imagen pública es de fábrica: sin cuentas, sesiones, claves SSH, Wi-Fi ni
identidad tailnet del propietario. Descarga mediante el catálogo firmado o
verifica las sumas antes del uso manual. Las pruebas BIOS/UEFI son virtuales con
fixtures sintéticos; no certifican Secure Boot, hardware físico ni inicio de
sesión real con proveedores.
