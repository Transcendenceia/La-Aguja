# Solución de problemas · LA AGUJA (Rescue 1.1.3 · Imager 1.3.0 · IoT ESP32 v1.4.0)

[English](TROUBLESHOOTING.md) · [Primeros pasos](GETTING-STARTED.es.md) · [IoT ESP32](IOT.es.md) · [Galería](SCREENSHOTS.es.md)

Identifica la capa que falla antes de cambiar nada. Registra la versión exacta (`Rescue 1.1.3`, `Flash Imager 1.3.0`, `IoT v1.4.0` o `Agent Skill 1.3.0`), sistema operativo, acción realizada y error depurado. Un `aguja doctor` correcto no demuestra salud del disco, recuperación lograda ni autenticación con proveedores externos.

## Rescue Disk USB y Flash Imager 1.3.0

| Síntoma | Primera comprobación | Siguiente acción |
| --- | --- | --- |
| Catálogo o descarga falla | Conectividad, reloj del sistema, firma Ed25519 y nombre exacto | Reintenta con el catálogo firmado oficial; nunca omitas un fallo de firma o SHA-256 |
| `ENOSPC` al preparar | Espacio libre para imagen base + descompresión + copia privada + respaldo opcional | Elige una carpeta de trabajo mayor en Windows u otro volumen de salida; conserva la base |
| Imagen local rechazada | ¿Sigue en `.img.zst`, es `.iso` o descarga incompleta? | Verifica `SHA256SUMS`, descomprime `.img.zst` a `.img` y selecciona el `.img` |
| USB ausente o rechazado | Modelo, serie, capacidad útil real, puerto USB y protección de discos internos | Detente ante cualquier duda; no desactives la protección contra discos internos/sistema |
| UAC / Polkit cancelado | ¿Se aprobó la elevación local del grabador? | Reintenta solo tras confirmar el USB exacto; cancelar elevación no escribe nada |
| Grabación interrumpida | Escritura y verificación completa SHA-256 de lectura no concluyeron | Diagnostica primero y vuelve a grabar limpio; nunca des por listo un USB sin verificar |
| El firmware no arranca el USB | Arquitectura x86-64, menú de arranque, integridad de la imagen y política Secure Boot | Revisa el firmware del equipo; las pruebas VM BIOS/UEFI no certifican Secure Boot en todo PC |
| VM arranca desde disco virtual fijo | Rescue `1.1.2` pospone la expansión automática de `DATA` en discos no extraíbles/fijos | Comportamiento seguro esperado: arranca con la capacidad existente de `DATA` sin tocar discos internos |
| Frase LUKS / perfil rechazada | Distribución/variante de teclado, Bloq Mayús y frase del perfil (no contraseña SSH) | Introdúcela localmente con la distribución correcta; una bóveda cifrada no se recupera sin su frase |
| Sin red en el live | Estado del enlace, DHCP, redes Wi-Fi priorizadas y NetworkManager | Ejecuta `ip -br address` y `aguja doctor`; prueba Ethernet primero para aislar drivers Wi-Fi |
| SSH inaccesible | IP real del live, puerto configurado, desbloqueo LUKS temprano, credenciales y huella | Prueba en LAN primero; no expongas SSH directamente a Internet público |
| Tailnet conectada vs. identidad guardada | Rescue `1.1.2` distingue estado de conexión y punto de guardado cifrado de identidad | Verifica `aguja tailscale --json` y ACLs del servidor; usa clave válida reutilizable si re-enrolas |
| IA instalada pero login falla | Cuenta del proveedor, red, cuota y flujo oficial de autenticación | Ejecuta `aguja login codex|claude|antigravity` en local o login headless por SSH; una sesión importada no garantiza vigencia |
| Callback OAuth falla por SSH | El callback apunta al `localhost` del equipo remoto | Usa el método sin pantalla / device-code o clave API del proveedor; no hay reenvío automático |
| Volumen BitLocker/LUKS bloqueado o Windows hibernado | Clave de recuperación del propietario y estado de hibernación del filesystem | Nunca eludas cifrado ni fuerces montaje de escritura sobre Windows hibernado |
| Aumentan errores de lectura de disco | Inestabilidad física del medio y valor de los datos | Detén escaneos repetidos; crea una imagen conservadora con `ddrescue` en otro disco sano o acude a un especialista |
| Actualización persistente falla o queda parcial | USB escribible `1.0+`, espacio libre en `DATA` y RAM disponible | Revisa `aguja update status --json`; fábrica y generación previa siguen disponibles con `aguja update rollback` |
| Parece faltar historial de consola | Búfer `tmux` de 10.000 líneas en RAM frente a apps de pantalla alternativa | Vuelve al prompt (`Esc` en modo copia); guarda informes relevantes en almacenamiento externo |

Los perfiles cifrados fuerzan `persistent_home=no` al arrancar. Configuraciones heredadas en texto plano pueden conservar HOME sin cifrar.

## LA AGUJA IoT · Microcontroladores ESP32 (v1.4.0)

| Síntoma | Primera comprobación | Siguiente acción |
| --- | --- | --- |
| La placa no aparece en USB | Cable solo carga vs. cable de datos, driver USB-UART (CP210x / CH340 / USB-JTAG nativo) o grupo Linux `dialout`/`uucp` | Cambia a un cable de datos; pulsa **Detectar placa** o mantén `BOOT` + pulsa `RESET` para entrar en bootloader ROM |
| Error al grabar en Windows (`COM*`) | Otro monitor serie (Arduino IDE, PuTTY, PlatformIO) bloqueando el puerto COM | Cierra monitores serie y reintenta; Flash Imager `1.3.0` integra `esptool.exe` (sin Python) |
| Variante ESP32 incorrecta o reinicio en bucle | Octal PSRAM (`esp32s3-oct`) vs. estándar (`esp32s3-std`) o modo flash distinto | Usa **Detectar placa** en el Paso 01 para leer chip/PSRAM reales con `esptool`, o pulsa **Borrar flash** antes de regrabar |
| La placa no entra en Headscale | URL HTTPS de control, **clave pública Noise de 64 hex**, región DERP y clave pre-auth vigente | Revisa `ctrlHost`, `noisePubKey` y caducidad/reuso de la pre-auth key; inspecciona el arranque serie a 115200 baudios |
| Exit node o rutas de subred sin tráfico | Las rutas deben aprobarse en tu consola Tailscale o servidor Headscale | Aprueba las rutas anunciadas `0.0.0.0/0`, `::/0` y la subred Wi-Fi upstream en tu plano de control |
| No aparece ninguna red SoftAP local | El SoftAP (`aguja-iot-ap`) viene **desactivado por defecto** en Flash Imager `1.3.0` | Valor seguro por defecto: actívalo explícitamente en el Paso 02 o mediante la API REST `aguja-iot` si lo necesitas |
| Necesitas dejar limpia una placa ESP32 | Redes Wi-Fi, claves tailnet o NVS guardados en flash | Usa **Borrar memoria flash** en el Paso 04 de Flash Imager `1.3.0` o `factory-reset` por CLI USB-serie a 115200 baudios |

## Comunica un problema reproducible

Abre una incidencia en [GitHub Issues](https://github.com/Transcendenceia/La-Aguja/issues) indicando versiones exactas (`Rescue 1.1.3`, `Imager 1.3.0`, `IoT v1.4.0`, `Skill 1.3.0`), sistema operativo, resultado esperado y observado, pasos mínimos y si ocurrió en hardware físico o VM. Adjunta solo diagnóstico depurado; nunca subas imágenes privadas, perfiles `.aguja`, tokens, contraseñas, claves de recuperación ni datos personales.

[Referencia USB](USB.md) · [Notas Rescue 1.1.3](RELEASE-1.1.3.md) · [Notas Imager 1.3.0](RELEASE-IMAGER-1.3.0.md) · [Procedimientos](SHOWCASE.es.md)
