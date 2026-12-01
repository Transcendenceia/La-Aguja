# LA AGUJA Flash Imager · Windows y Linux 1.2.0

[English](README.md) · [Guía interactiva](https://aguja.transcendenceia.net/es/docs) · [Descargas](https://aguja.transcendenceia.net/es#application) · [Notas de versión 1.2.0](../docs/RELEASE-IMAGER-1.2.0.md)

Prepara tanto pendrives arrancables **Rescue Disk 1.1.2** (red, idioma/teclado, SSH, herramientas IA, NAS/nube, recuperación BitLocker/LUKS, Tailscale/Headscale) como microcontroladores **LA AGUJA IoT v1.4.0** (familia ESP32) desde una sola aplicación para Linux y Windows. Sin cuentas ni relay de LA AGUJA.

## Novedades en 1.2.0 · Modo paralelo IoT · MCU (familia ESP32)

- **Selector de modo (`USB · Rescue` / `IoT · MCU`):** mantiene intacto el asistente USB de 7 pasos e incorpora un flujo paralelo de 4 pasos para microcontroladores.
- **11 placas ESP32 y 6 firmwares `v1.4.0` precompilados integrados:** cubre `ESP32-C6`, `ESP32-S3` (Octal y Estándar), `ESP32-C3`, `ESP32` y `ESP32-S2` con detección real del chip por USB (`esptool`).
- **Multi-Wi-Fi y SoftAP desactivado por defecto:** hasta 8 redes Wi-Fi con prioridad, alta Tailscale/Headscale (exit node, subnet router dinámico, DNS relay, clave Noise y región DERP) y generación automática de token API.
- **Generador NVS v2 en JavaScript puro (`iot-nvs.cjs`):** partición determinista de 48 KiB en `0x9000` sin dependencias externas, también disponible en **Agent Skill 1.3.0** (`iot-boards`, `iot-nvs`).
- **Windows sin Python y mantenimiento:** incluye `esptool.exe` oficial (v5.7.0) y usa `.NET SerialPort` por PowerShell (`windows-iot-serial.ps1`) para detectar puertos COM, verificar el arranque por serie y borrar la flash en 1 clic.

## Perfiles, USB existente y actualizaciones 1.0

**Discos cifrados** tiene su propio apartado antes de Crear disco. Las claves detectadas y manuales comparten la misma cápsula protegida.

**Perfiles y USB** guarda y abre plantillas `.aguja` cifradas. Para un USB ya preparado: selecciona su identidad exacta, lee la configuración, desbloquéala si está cifrada, cambia los apartados y vuelve para guardar. Leer no guarda cambios. El guardado confirma identidad, rechaza una lectura obsoleta, conserva un respaldo con la protección original y verifica todos los archivos; no regraba ni altera DATA, generaciones o archivos ajenos. Las sesiones importadas no se copian indiscriminadamente a las plantillas.

**Actualizaciones del Imager** consulta un catálogo firmado y descarga opcionalmente la aplicación verificada para tu sistema; no se ejecuta ni sustituye sola. En el live, `aguja update menu` permite consultar e instalar paquetes, arneses o una versión firmada de Rescue como generaciones persistentes en DATA. Se aplican al siguiente arranque, también en otro PC; fábrica y anterior siguen disponibles. [Procedimiento completo](../runtime/UPDATES.md).

## Preparar un disco

1. Elige una imagen `.img` sin comprimir. Comprueba procedencia y SHA completo; el catálogo oficial se verifica con su firma Ed25519. Un SHA calculado no prueba procedencia.
2. Configura Ethernet/Wi-Fi, idioma y teclado. DHCP es el punto de partida si tu red no exige otra cosa.
3. Define nombre del equipo, contraseña SSH o clave pública y puerto. Nunca pegues la clave privada.
4. Elige herramientas IA: API, sesión portable importada o login pendiente en el disco. Instalar/iniciar sesión del CLI en este PC no autentica automáticamente todas las sesiones de rescate.
5. Opcionalmente activa **Red privada Tailscale / Headscale**. Pega la auth/pre-auth key; URL vacía selecciona Tailscale oficial, URL HTTPS propia selecciona Headscale. Nombre de nodo opcional.
6. Revisa el resumen. Cifra la cápsula del USB cuando incluya secretos. **Crear imagen privada** guarda un archivo nuevo; **Preparar y grabar USB** lo prepara automáticamente.
7. Comprueba modelo, capacidad, dispositivo y serie del USB en la ventana nativa. La grabación borra el contenido. Cancelar no prepara ni escribe. Espera verificación de lectura.

Imágenes con alta automática requieren `tailscale-profile-v1`. Una imagen antigua se rechaza antes de preparar el perfil, en Windows y Linux. No edites el marcador para fingir que el live contiene servicios que no tiene.

## Tailnet y SSH: diferencias importantes

- La opción está **apagada por defecto**. Desactivada, el perfil no incluye la auth key. Una selección legacy de túnel no crea, vincula ni copia credenciales a nuevas imágenes.
- **OpenSSH normal por tailnet es el valor predeterminado**: usa tu contraseña/clave pública y el puerto elegido. El técnico debe estar en la misma tailnet y su política debe permitir ese puerto.
- **Tailscale SSH** es avanzado y distinto: intercepta el puerto 22 de la IP de tailnet y requiere políticas SSH del control plane. No basta la clave de alta; no es necesario activarlo para transportar OpenSSH.
- **Aceptar rutas** está apagado. No anuncia rutas, ni convierte el disco en router o exit node.
- La app no inscribe tu PC personal. El live hace el alta al arrancar con red, opción habilitada y perfil disponible/desbloqueado.
- Estado/identidad de tailnet en RAM: cada reinicio reinscribe. Una clave de un uso solo permite el primer registro. Para repetir sin regrabar, usa una clave reutilizable válida y limitada; gestiona nodos antiguos en tu control plane. No se promete IP estable.
- El SSH no pasa por nuestro relay de consola. Tailscale/Headscale todavía necesita control plane y, según la red, DERP: no significa cero tráfico, coste ni responsabilidad para su operador.

La clave queda dentro de la cápsula. Cifrarla protege secretos en reposo mientras esté bloqueada, **no frente a root/agente completo una vez desbloqueada**, ni cifra todo AGUJA_DATA. Revocar una clave de alta no elimina automáticamente todos los nodos ya inscritos.

## Windows

Flash Imager **1.2.0** es la versión de la aplicación de preparación (USB Rescue + IoT ESP32); Rescue Disk sigue en **1.1.2** y se versiona por separado. Los campos USB ampliados requieren Rescue **1.1.1+** con `imager-profile-v2`.

Abre `aguja-flash-imager-1.2.0-win-x64.exe` como tu usuario. Es portátil y no necesita Node.js ni Python (empaqueta `esptool.exe` oficial para flashear placas ESP32). No se promete instalador firmado ni ausencia de avisos SmartScreen. La app no necesita ejecutarse como administrador: **UAC eleva únicamente el grabador de USB**, no toda la interfaz Electron.

Tras confirmar el borrado y autorizar UAC, el grabador vuelve a comprobar **serie, capacidad y modelo exactos** del USB y rechaza discos internos, de sistema o de arranque. Conserva abierto el archivo de imagen verificado durante la escritura. El éxito exige grabación completa, sincronización y **lectura SHA-256 de todos los bytes de la imagen desde el USB**; no basta con que el proceso termine sin errores. Cancelar UAC no graba; cerrar la app durante una grabación puede dejar el USB incompleto y obliga a repetirla.

**Capacidad de datos:** Windows conserva el tamaño de `AGUJA_DATA` y la geometría de particiones de la IMG. **No amplía DATA para ocupar un USB mayor ni reubica su GPT secundaria al final físico del USB**; el espacio sobrante queda sin asignar. Una imagen nueva 1.0 amplía DATA una sola vez al arrancar desde su propio USB extraíble, conservando el GUID. Editar la configuración de un USB existente no crea esa marca de inicialización. El grabador Linux tiene su propia fase de ampliación verificada.

**Respaldo previo integrado no disponible:** se oculta esa opción y el backend rechaza `backup:true` antes de confirmar, preparar o escribir. Respalda fuera de la app antes de grabar. BitLocker sigue independiente: consultar/exportar la recovery key exige que Windows la tenga disponible y permisos; no elude el cifrado ni crea claves inexistentes.

## Linux

- AppImage: `chmod +x aguja-flash-imager-1.2.0-x86_64.AppImage`, después ábrelo como tu usuario. Si falta FUSE, usa `--appimage-extract-and-run`; no desactiva el sandbox.
- DEB: instala el paquete local con tu gestor de paquetes.
- TAR: extrae la carpeta completa y ejecuta el binario de la aplicación.
- No necesitas sudo para abrir, configurar o preparar la imagen. Importar Wi-Fi/grabar solicita Polkit.
- Respaldo USB completo opcional y verificado, desmarcado por defecto. Un respaldo del USB no respalda el disco interno que vas a rescatar.

Helpers Arch/Cachy: `python`, `python-cryptography`, `mtools`, `polkit`, `zstd`, `gptfdisk`, `e2fsprogs`, `util-linux`; `networkmanager` para importar Wi-Fi. Debian/Ubuntu: `python3`, `python3-cryptography`, `mtools`, `pkexec`, `zstd`, `gdisk`, `e2fsprogs`, `util-linux`; `network-manager` para importar Wi-Fi.

## Autenticación IA y perfiles

El inicio de sesión de un CLI del PC abre el terminal oficial; tú autorizas. La importación permite archivos nativos validados del usuario y entradas específicas del Administrador de credenciales de Windows, no llavero completo, historial, hooks o MCP. Un formato válido no prueba vigencia. El producto no crea sesiones ni tokens de LA AGUJA.

Un perfil reutilizable `.aguja` va cifrado AES-256-GCM/scrypt; incluye red/SSH/API y tailnet habilitada, no credenciales desconocidas inyectadas por el renderer. Las sesiones OAuth se comprueban otra vez al preparar. Desactivar tailnet retira sus secretos del perfil preparado/exportado.

En el Rescue Disk, `aguja login codex|claude|antigravity` abre el mini navegador local para un flujo oficial compatible. Callback nativo y misma PTY; copiar cambia foco y tú pegas explícitamente con Ctrl+Shift+V. OpenCode utiliza `opencode auth login` nativo. No QR en el nuevo recorrido. SSH/serie/sin pantalla conserva la URL y su método nativo, no abre una GUI mágica.

## Desarrollo y verificación

```bash
npm ci
npm test
xvfb-run -a node tests/electron-e2e.cjs
xvfb-run -a node tests/i18n-ui-e2e.cjs
xvfb-run -a node tests/flash-ui-e2e.cjs
xvfb-run -a node tests/tailnet-ui-qa.cjs
npm run build:linux
npm run build:win
```

`tests/tailnet-ui-qa.cjs` acepta `AGUJA_QA_EXECUTABLE` para un binario empaquetado, `AGUJA_QA_ROOT` para capturas/informe y `AGUJA_QA_IMAGE` para una imagen sintética compatible. Con esta última prepara cápsulas tailnet en claro y cifradas mediante IPC real; **no inscribe una tailnet, no autoriza cuentas ni graba un USB físico**. Las capturas mantienen claves sintéticas ocultas.

`windows-profile.test.cjs` prepara GPT/FAT32 real con el escritor Windows JS; mtools lee el perfil y el lector Python real lo abre en ambos modos. También prueba el rechazo de imagen sin capacidad tailnet y la conservación de la fuente. Esta prueba corre en Linux con herramientas FAT, no certifica el sistema de E/S de cualquier Windows.

Las pruebas Electron pueden usar `--no-sandbox` solo en el contenedor de QA que no admite namespaces; esa opción no forma parte del producto entregado. El renderer mantiene `contextIsolation:true`, `sandbox:true`, `nodeIntegration:false`, navegación bloqueada y CSP local. CLI, USB físico, login/inferencia real y arranque de hardware se verifican por separado en el informe de entrega.

## Imager 0.9.4 · sesiones nativas de Windows

Antigravity importa su entrada nativa del Administrador de credenciales; Codex lee su archivo, llavero directo o perfil cifrado `codex_auth.age`, respetando el almacén configurado. Claude Code y OpenCode conservan sus archivos y rutas de configuración nativos. Se extrae solo la sesión del proveedor elegido, sin modificarla ni copiar otros secretos, historial, hooks o MCP.

Ejecuta el Imager con el mismo usuario de Windows que inició sesión en el CLI. No necesitas elevar la interfaz. Los tokens se mantienen en memoria del proceso principal y llegan al perfil privado por una tubería, sin archivos temporales de credenciales. Linux no cambia. El formato válido no certifica vigencia ni inferencia real de la cuenta.

## Imager 0.9.12 · ventanas al terminar

Actualización exclusiva de los imagers Windows y Linux; Rescue Disk continúa en 0.9.11. Al terminar la grabación y la verificación por lectura, una ventana nativa confirma «Tu pendrive está listo». Expulsa el USB desde el sistema antes de desconectarlo. Si falla la preparación, la autorización, la escritura o la verificación, una ventana de error muestra la causa disponible y deja claro que el USB no está listo. Cancelar la confirmación no genera un falso éxito ni un error. El estado en la interfaz sigue disponible al cerrar la ventana.

## Imager 1.1.0

Traducción de todos los apartados, mensajes dinámicos, confirmaciones y opciones de idioma/teclado; los valores y claves escritos no cambian de contenido.

Windows solicita cierre ordenado solo a aplicaciones que usan archivos del USB confirmado, cierra sus ventanas del Explorador y bloquea/desmonta los volúmenes antes de borrar. No mata servicios, procesos críticos, el grabador ni aplicaciones ajenas. Si Windows no permite liberar un bloqueo, no se borra el USB y se informa del fallo. PowerShell queda oculto; UAC sigue siendo la autorización normal de Windows.

«Claves de recuperación de discos» permite añadir BitLocker o LUKS1/LUKS2 de otro equipo desde cualquiera de los dos sistemas. Las claves usan la protección elegida para las credenciales y se conservan en los perfiles cifrados exportados. El modo sin cifrar sigue guardándolas sin cifrar de forma explícita.

Compatible con Rescue 0.9.11, sin reconstruir su imagen: al preparar, se incluye una cápsula adicional y una herramienta en /config. Usa `sudo python3 /config/aguja-recovery.py list` para listar sin mostrar secretos, `export` para guardarlos solo en RAM privada o `open 1 /dev/DEVICE` para abrir el dispositivo exacto en solo lectura. Claves cifradas: pide la contraseña de la imagen. No elige discos, monta sistemas de archivos ni cambia cifrado automáticamente.

## Flujo de preparación 1.0

Los ocho pasos del modo USB (`01 Imagen` hasta `08 Crear disco`, incluyendo `06 NAS y cloud` y `07 Discos cifrados`) conviven con el asistente paralelo **IoT · MCU** de 4 pasos. **Perfiles y USB** y **Actualizaciones** son herramientas independientes, sin numeración y fuera del asistente; no muestran Atrás/Continuar. Al volver se conserva el paso y la configuración. En Windows, **BitLocker de este PC** va antes de las claves de recuperación manuales.
