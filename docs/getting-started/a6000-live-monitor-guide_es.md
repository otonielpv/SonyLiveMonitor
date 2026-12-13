# Sony a6000 — monitor inalámbrico, galería de tarjeta y descarga RAW

[English](a6000-live-monitor-guide.md) · [中文](a6000-live-monitor-guide_zh.md)

**Convierte una Sony a6000 en un monitor inalámbrico de verdad**: liveview que sigue funcionando mientras grabas vídeo, más acceso desde la app a la tarjeta SD de la cámara para ver tus fotos y bajar JPEG o **RAW/ARW** directamente al teléfono.

Esto sustituye mi anterior solución para «mantener el liveview activo durante la grabación». Aquel truco solo volvía a habilitar el botón físico **MOVIE**. Esto es una app real: **SonyLiveMonitor** (Android + iOS) hablando con un Smart Remote Control parcheado en la cámara.

> ⚠️ **No es un método oficial de Sony.** Estás sustituyendo una app de la cámara con herramientas de ingeniería inversa (PMCA‑RE / OpenMemories). **Haz antes una copia de seguridad del APK original de Smart Remote Control.** Hazlo bajo tu propio riesgo.

---

## Qué obtienes

- **Monitor inalámbrico con liveview en el teléfono** (baja latencia; validado a ~25 fps en una a6000 real).
- **El liveview sigue activo mientras grabas vídeo**: pulsa MOVIE en la cámara (o inicia la grabación desde la app) y sigue monitorizando en el teléfono.
- **Herramientas en pantalla**: medidor de exposición (histograma + EV + recorte de altas/bajas luces), rejillas de encuadre, enfoque táctil, vista previa espejo, controles de ISO / obturación / apertura / EV / balance de blancos / modo de disparo y zoom motorizado. Los controles están agrupados en las pestañas Camera, View y App.
- **Galería de la tarjeta de la cámara** (la novedad): explora todo lo que hay en la tarjeta SD, incluidas las fotos hechas con el obturador físico, con un visor a pantalla completa.
- **Descarga de JPEG o RAW/ARW** al teléfono. Selección múltiple, diálogo de progreso y carpeta de destino elegible. La descarga siempre es una acción explícita.

Hay dos piezas implicadas:

| Pieza | Dónde se ejecuta | Qué es |
|---|---|---|
| **Smart Remote Control parcheado** | En la cámara | Smart Remote con `avContent` habilitado, para que funcionen la galería de tarjeta y la API RAW |
| **SonyLiveMonitor** | En tu teléfono | App nativa de Android / app SwiftUI de iOS que se conecta por el Wi‑Fi de la cámara |

---

## Requisitos

- Sony a6000 (ILCE‑6000) con **Smart Remote Control / Mando a dist. inteligente** instalado.
- Un ordenador (Windows / macOS / Linux) y un **cable USB de datos** (no solo de carga).
- **PMCA‑RE**: instala apps en cámaras Sony compatibles.
- **OpenMemories: Tweak**: sirve para habilitar ADB y hacer copia del APK original.
- **Android Platform Tools / ADB**.
- Los dos APK de la página de Releases (enlaces más abajo).

### Descargas

- **SonyLiveMonitor (app del teléfono, Android):** `SonyLiveMonitor-vX.Y.apk`
  → https://github.com/otonielpv/SonyLiveMonitor/releases/latest
- **Smart Remote parcheado (app de la cámara):** `SonyLiveMonitor-a6000-avcontent.apk`
  → https://github.com/otonielpv/SonyLiveMonitor/releases/latest
- **iOS:** compila desde el código fuente en Xcode o instala el IPA sin firmar de Releases con sideload. Consulta el README del repositorio.

### Enlaces de referencia

- PMCA‑RE: https://github.com/ma1co/Sony-PMCA-RE
- OpenMemories: Tweak: https://github.com/ma1co/OpenMemories-Tweak
- Android Platform Tools: https://developer.android.com/tools/releases/platform-tools

---

## Parte A — Parchear la cámara

> ### 🚀 Hay un método más fácil
>
> Con el **instalador de un clic** puedes saltarte toda la parte A: conecta la cámara, pulsa un botón y listo. No necesitas línea de comandos ni configurar PMCA‑RE, y puedes deshacerlo con **Restaurar original**.
>
> 👉 **[Guía de instalación rápida](installer-guide.md)**
>
> Los pasos manuales de abajo siguen siendo válidos y sirven de referencia si algo falla.

### 1. Instalar PMCA‑RE

Descarga desde https://github.com/ma1co/Sony-PMCA-RE/releases y descomprime, por ejemplo en `C:\sony-a6000\pmca`. En Windows obtendrás ejecutables listos para usar como `pmca-gui-v0.18-win.exe` y `pmca-console-v0.18-win.exe`.

En macOS/Linux, ejecuta desde el código fuente:

```
git clone https://github.com/ma1co/Sony-PMCA-RE.git
cd Sony-PMCA-RE
python3 -m pip install -r requirements.txt
python3 pmca-console.py info
```

### 2. Configurar el USB de la cámara

En la cámara ajusta **MENU → Setup → USB Connection → Mass Storage** y conéctala con un cable USB **de datos** de verdad. Cierra cualquier software de Sony / de fotos / de nube que pueda capturar la cámara (Imaging Edge, PlayMemories, Photos, Dropbox, Google Drive). Mantén la batería cargada y inserta la tarjeta SD. Si la cámara no se detecta, desconéctala, apágala y enciéndela de nuevo, y vuelve a conectarla.

### 3. Instalar OpenMemories: Tweak

En `pmca-gui`: **Get camera info** → confirma que es una `ILCE-6000` → pestaña **Install app** → selecciona **OpenMemories: Tweak** → **Install selected app**. No desconectes nada durante la instalación. También puedes usar la consola:

```
pmca-console-v0.18-win.exe install -i      # Windows; elige OpenMemories: Tweak
python3 pmca-console.py install -i         # macOS/Linux desde el código fuente
```

### 4. Habilitar ADB y hacer copia de la app original

En la cámara: **Applications → OpenMemories: Tweak → Developer**, habilita **Enable Wi‑Fi** y **Enable ADB**. Anota la IP de la cámara. Ajusta también **MENU → Setup → Power Save Start Time → 30 min** para que no se duerma a mitad del proceso.

```
adb connect CAMERA_IP:5555
adb devices                                    # esperado: 192.168.x.x:5555 device
adb shell pm path com.sony.imaging.app.srctrl  # p. ej. /data/app/com.sony.imaging.app.srctrl-1.apk
adb pull /data/app/com.sony.imaging.app.srctrl-1.apk "C:\sony-a6000-backup\SmartRemote_original_a6000.apk"
```

**Comprueba que la copia existe y no pesa 0 KB. Guarda una copia en un lugar seguro.** Es con lo que restaurarás la app de fábrica si algo sale mal.

### 5. Instalar el Smart Remote parcheado

Descarga `SonyLiveMonitor-a6000-avcontent.apk` de la página de Releases. Antes de instalar, desconecta ADB y vuelve a USB Mass Storage:

```
adb disconnect
adb kill-server
```

Después instala con PMCA‑RE:

```
pmca-console-v0.18-win.exe install -f "C:\sony-a6000\SonyLiveMonitor-a6000-avcontent.apk"     # Windows
python3 pmca-console.py install -f /path/to/SonyLiveMonitor-a6000-avcontent.apk               # macOS/Linux
```

Si PMCA‑RE se niega porque Smart Remote ya está instalado (**haz esto solo después de hacer la copia de seguridad**): en la cámara ve a **Applications → Application Management**, desinstala **Smart Remote Control** y vuelve a ejecutar la instalación. Cuando termine, reinicia la cámara: en la lista de Applications debería aparecer el icono de **SonyLiveMonitor**.

---

## Parte B — Conectar el teléfono

### Android

1. En la cámara abre **Applications → SonyLiveMonitor** (el Smart Remote parcheado). Crea un punto de acceso Wi‑Fi `DIRECT-xxxx:ILCE-6000`.
2. Instala `SonyLiveMonitor-vX.Y.apk` en el teléfono.
3. Abre la app y pulsa **Connect**: se une al Wi‑Fi de la cámara e inicia el liveview. Después se reconecta automáticamente.

### iOS

iOS no puede unirse a una red Wi‑Fi mediante código, así que es un paso manual que se hace una sola vez: abre la app de la cámara y, en el iPhone, ve a **Settings → Wi‑Fi** y únete a la red `DIRECT-xxxx:ILCE-6000` con la contraseña que aparece en la cámara. Vuelve a SonyLiveMonitor. La primera vez, concede el permiso de **Local Network**; si no, la cámara será inalcanzable.

---

## Uso

- **Monitorizar + grabar**: el liveview permanece activo mientras la cámara graba. Inicia/detiene la grabación con el obturador en pantalla (en modo vídeo) o con el botón físico MOVIE.
- **Vista previa espejo / modo selfie**: abre la pestaña **View** y activa **Mirror** para que los movimientos izquierda/derecha se comporten como en un espejo mientras te grabas. Esto afecta solo a la vista previa del teléfono; la grabación de la cámara nunca se invierte. El enfoque táctil se corrige automáticamente mientras el espejo está activo.
- **Pestañas de control**: los controles de exposición y disparo de la cámara están en **Camera**, las ayudas de monitorización en **View**, y la conexión, la galería y el diagnóstico en **App**. Se recuerda la última pestaña seleccionada.
- **Galería de la tarjeta de la cámara**: pulsa **Camera card**. Las miniaturas se cargan por páginas; pulsa una para abrir el visor a pantalla completa, pellizca para ampliar y desliza **hacia la izquierda o la derecha** para pasar de una foto a otra.
- **Descargar JPEG / RAW**: selecciona una o varias fotos, pulsa **Download** y elige JPEG, RAW o JPEG+RAW. Aparece un diálogo de progreso centrado que bloquea la pantalla hasta que termina.
- **Geolocalizar JPEG y RAW**: activa **Location: ON** antes de hacer fotos. Mientras se usa SonyLiveMonitor, el teléfono guarda un historial local de ubicación de 24 horas. Durante la conexión, la app escucha el evento `StillCapturing` de la cámara y congela la última posición del teléfono tanto para los disparos físicos como para los de la app. Al descargar, cada JPEG y ARW se empareja con su hora de captura y recibe metadatos GPS sin cambiar la resolución de la imagen ni recomprimirla. La copia de la tarjeta de la cámara nunca se modifica. Si no hay ninguna ubicación dentro de los cinco minutos, el archivo se guarda sin cambios y la app muestra un aviso.
- **Eliminar de la tarjeta de la cámara**: selecciona una o varias fotos y pulsa **Delete**. Android e iOS piden una segunda confirmación porque la operación no se puede deshacer. El botón aparece solo cuando la cámara informa de que la API lo admite.
  - Si eliges **RAW** y algunas de las fotos seleccionadas no tienen RAW, se omiten: se descargan las que sí lo tienen. Solo recibirás un aviso si *ninguna* de la selección tiene RAW.
  - **Android** guarda en `Download/SonyLiveMonitor` (o en la carpeta que elijas). **iOS** guarda en la app **Files**, dentro de *Sony Live Monitor* (o en la carpeta que elijas).

---

## Restaurar la app original

**La forma fácil**: abre el instalador de un clic, conecta la cámara y pulsa **Restaurar original**. Incluye el Smart Remote Control v4.30 de fábrica de Sony, así que funciona sin conexión y no necesitas tu propia copia.

Como la app parcheada usa un nombre de paquete distinto (`mod.sony.imaging.app.srctrl` frente a `com.sony.imaging.app.srctrl`), ambas apps pueden coexistir: restaurar no exige desinstalar nada antes.

**Manualmente**, reinstala la copia que extrajiste de tu propia cámara:

```
pmca-console-v0.18-win.exe install -f "C:\sony-a6000-backup\SmartRemote_original_a6000.apk"   # Windows
python3 pmca-console.py install -f /path/to/SmartRemote_original_a6000.apk                     # macOS/Linux
```

Si PMCA‑RE no puede instalar sobre la app parcheada, desinstálala antes desde **Applications → Application Management** en la cámara y luego instala la copia.

---

## Solución de problemas

**`adb devices` aparece vacío**: ejecuta `adb kill-server && adb start-server && adb connect CAMERA_IP:5555`. Comprueba que **Enable ADB** esté activo en OpenMemories, que la cámara no se haya dormido y que un firewall no esté bloqueando ADB.

**PMCA‑RE no detecta la cámara**: usa un cable USB **de datos** de verdad, prueba otro puerto, ajusta USB Connection a Mass Storage y cierra cualquier app que pueda capturar la cámara.

**La instalación falla en la cámara (`Communication error`)**: el Android antiguo de la cámara solo acepta APK firmados con **v1 / SHA1**. El APK de la página de Releases ya está firmado así; si lo recompilas tú, firma con `apksigner` usando `--v1-signing-enabled true --v2-signing-enabled false`.

**La app no muestra icono o muestra el incorrecto**: reinstala el APK actual de Releases; las compilaciones antiguas tenían el icono en el bucket de recursos equivocado para la pantalla 4:3 de la cámara.

**Nada funciona / quieres volver a la app de fábrica**: restaura tu copia del APK original (más arriba). Para eso existe la copia.

---

*SonyLiveMonitor es un proyecto independiente y no está afiliado ni respaldado por Sony. «Sony» y «a6000» son marcas de sus respectivos propietarios.*
