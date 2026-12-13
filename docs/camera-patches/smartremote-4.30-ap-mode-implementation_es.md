# Implementación del modo AP de SmartRemote 4.30

[English](smartremote-4.30-ap-mode-implementation.md) · [中文](smartremote-4.30-ap-mode-implementation_zh.md)

## Alcance y resultado

Este parche parte del archivo existente `camera-patches/SonyLiveMonitor-a6000-avcontent.apk`; el APK original (stock) no se usó como entrada directa. El comportamiento de doble red solicitado se implementa como un diálogo de selección de modo al arranque en la app del lado de la cámara y **no** depende de ADB ni de los ajustes del sistema:

| Modo | Elección en el diálogo | Comportamiento |
|---|---|---|
| `P2P` | `Wi-Fi Direct (P2P)` | Mantiene el flujo original: reinicia Wi-Fi → `setDirectEnabled(true)` → creación del grupo GO → arranque de SSDP/WebAPI. |
| `STA_KEEP` | `Keep current Wi-Fi (STA)` | No reinicia Wi-Fi, no habilita P2P ni crea un grupo DIRECT; reutiliza la ruta existente `handleGroupCreateSuccess()` para iniciar SSDP/WebAPI. |

**No se realizó ninguna validación de hardware en el momento en que se escribió este documento** (todas las conclusiones provienen de descompilación estática y comprobaciones de bytecode). **Actualización 2026-12-13:** la línea de compilación evolucionó a través de variantes de diagnóstico (A–L7, véase [`apmodes-test-matrix.md`](apmodes-test-matrix.md)); el modo STA está verificado en dispositivo y funciona en `SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk`. STA requiere que la cámara esté unida al router en los propios ajustes Wi-Fi de la cámara **antes** de iniciar la app.

## Artefacto

- `camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk` (alineado con zipalign y firmado).
- `camera-patches/build_ap_modes.py` (script de compilación).
- `camera-patches/verify_ap_modes.py` (verificador estático en Python puro).
- `camera-patches/apmodes.keystore` (clave de firma de desarrollo local; la genera el script de compilación cuando no existe).
- `camera-patches/SignV1.java` (auxiliar que genera firmas v1/SHA1 compatibles con API-10).

Los valores SHA-256 de cada compilación se registran en [`apmodes-test-matrix.md`](apmodes-test-matrix.md).

## Selección de modo

Cada vez que se inicia la app del lado de la cámara, primero se muestra un diálogo de selección de modo no cancelable:

- **Keep current Wi-Fi (STA)**: usa el AP conectado actualmente a través de los ajustes Wi-Fi del sistema; no crea un grupo DIRECT.
- **Wi-Fi Direct (P2P)**: usa el flujo original de Smart Remote y crea un punto de acceso `DIRECT-xxxx`.

Una vez hecha la elección, la app vuelve a entrar en `onResume()` para continuar la inicialización. `networkMode` se almacena en la instancia `SRCtrlRootState`:

| Valor | Significado |
|---|---|
| `0` | no elegido |
| `1` | `STA_KEEP` |
| `2` | `P2P` |

El listener del diálogo convierte el índice de elemento basado en cero con `networkMode = index + 1`, de modo que el elemento 0 selecciona `STA_KEEP` y el elemento 1 selecciona `P2P`. El modo solo está en memoria durante la vida del proceso; un nuevo proceso vuelve a preguntar.

`STA_KEEP` requiere que la cámara ya esté asociada a la red objetivo a través de los ajustes Wi-Fi/AP del sistema, con el teléfono en la misma LAN. La app no escanea, no se une ni configura ningún AP.

## Cambios en el código

Solo se modifican dos archivos smali decodificados, además de dos nuevas clases de diálogo.

1. `smali/com/sony/imaging/app/srctrl/SRCtrlRootState.smali`
   - Añade el campo `networkMode` y `setNetworkMode(I)V` para almacenar el modo de arranque seleccionado.
   - Añade `maybeShowNetworkModeDialog()Z`: muestra el diálogo y devuelve `true` si no se ha elegido ningún modo; en caso contrario devuelve `false`.
   - Añade `isStaMode()Z`: verdadero cuando `networkMode == 1`.
   - Añade `startStaServices()V`: construye un pseudo-SSID de solo descripción (`DIRECT-00000` + `model.name`), limpia la bandera de filtro de creación de grupo y llama directamente al `handleGroupCreateSuccess()` original. Esto reutiliza la escritura de descripción SSDP original, `enqueueStartServer()` y la ruta `WsController.start()` en lugar de duplicar el código de inicio de servicios.
   - `onResume()`: llama primero a `maybeShowNetworkModeDialog()` y retorna mientras no exista una elección. Una vez hecha la elección, continúa el flujo original y se ramifica antes de la comprobación `getWifiState()`. `STA_KEEP` omite `setWifiEnabled(false/true)`, llama a `startStaServices()` y se reincorpora a la cola común.
   - `handleWifiStateChanged()`: omite `setDirectEnabled(true)` en `STA_KEEP`.
   - `handleDirectStateChanged()`: omite `startGroupOwner()` en `STA_KEEP`.
   - `handleGroupCreateFailure()`: ignora las difusiones obsoletas de fallo de creación de grupo P2P en `STA_KEEP`.
   - `invokeFinishProcess()`: omite `setDirectEnabled(false)` / `setWifiEnabled(false)` en `STA_KEEP` para que salir no desconecte el AP del usuario.
2. `smali/com/sony/imaging/app/srctrl/NetworkModeDialog.smali` y `NetworkModeDialog$1.smali`
   - Usan `AlertDialog` con dos opciones, escriben `index + 1` de vuelta a través de `SRCtrlRootState.setNetworkMode()` y llaman de nuevo a `onResume()`.
3. `smali/com/sony/imaging/app/srctrl/network/dd/SRCtrlDeviceDescription.smali`
   - `getFriendlyName()` recurre a `model.name` cuando el valor de `getMyDevice()` de P2P no está disponible, evitando una descripción vacía en `STA_KEEP`.

En el modo `P2P` todas las ramas nuevas recaen en el código original; el orden de llamadas P2P original no cambia.

## Comportamiento conservado

Los siguientes contenidos del APK de entrada siguen presentes en el APK de salida y se confirmaron de forma estática:

- Paquete del manifiesto `mod.sony.imaging.app.srctrl`, `versionName` `4.30`.
- Cadena de registro `/sony/avContent` y ambas plantillas de descripción SSDP.
- `PfBugAvailability.encodeAtPlay()` sigue devolviendo la constante `0`, por lo que `OrbAndroidServiceEx.onBind()` toma la ruta que registra `/sony/avContent` (función forzada a activada; la polaridad del campo es falsa).
- `ModelInfo$1` todavía contiene solo `ILCE-7R` e `ILCE-5000`; `ILCE-6000` e `ILCE-7` siguen ausentes de la lista negra de grabación de películas.
- Las llamadas originales del DEX como `startGroupOwner`, `setDirectEnabled` y `enqueueStartServer` siguen presentes.

## Compilación

Dependencias: Python 3, apktool 2.9.3, Java/JRE, `keytool`, el firmador personalizado no requiere `jarsigner`, y `zipalign`. Los valores por defecto del script apuntan a las herramientas locales y se pueden sobrescribir:

```bash
python camera-patches/build_ap_modes.py \
  --java "D:/Project/SonyCamera/_tools/jdk/jdk-17.0.16+8/bin/java.exe" \
  --javac "D:/Project/SonyCamera/_tools/jdk/jdk-17.0.16+8/bin/javac.exe" \
  --apktool "D:/Project/SonyCamera/_tools/apktool/apktool.jar" \
  --keytool "D:/Project/SonyCamera/_tools/jdk/jdk-17.0.16+8/bin/keytool.exe" \
  --zipalign "D:/Project/SonyCamera/_tools/android-sdk/build-tools/35.0.0/zipalign.exe"
```

La compilación usa `apktool d -r` (recursos y manifiesto sin procesar) y reconstruye solo `classes.dex`, evitando el error de recompilación de `styles.xml` en este APK. La salida se firma con una clave de desarrollo generada localmente. `SignV1.java` produce una firma v1 con digest SHA1, SHA1withRSA y sin atributos firmados para versiones antiguas de Android. `apksigner verify --min-sdk-version 10 --max-sdk-version 36` se ejecuta correctamente para v1.

## Comandos de verificación

Python puro, no requiere Java:

```bash
python camera-patches/verify_ap_modes.py camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk
```

Revisión profunda opcional del smali:

```bash
java -jar _tools/apktool/apktool.jar d -r -f -o /tmp/apmodes-check camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk
grep -n "STA_KEEP\|startStaServices\|isStaMode" /tmp/apmodes-check/smali/com/sony/imaging/app/srctrl/SRCtrlRootState.smali
grep -n -A12 "method public onClick" /tmp/apmodes-check/smali/com/sony/imaging/app/srctrl/NetworkModeDialog\$1.smali
```

Verificación estática completada:

- El APK se puede descompilar y su DEX reconstruir con apktool.
- El APK de salida pasa `apksigner verify` (v1/SHA1) y el paquete sigue siendo `mod.sony.imaging.app.srctrl`.
- `NetworkModeDialog`, `NetworkModeDialog$1`, `maybeShowNetworkModeDialog()`, `networkMode` y todas las cadenas de bifurcación STA_KEEP están presentes en el DEX.
- El listener del diálogo contiene `const/4 v0, 0x1` / `add-int v0, p2, v0`, lo que confirma la conversión de índice a modo `1` / `2`.
- Todas las cadenas de bifurcación de modo y las cadenas de llamadas de red originales están presentes en el DEX.
- `encodeAtPlay()` sigue devolviendo la constante `0`, y la lista negra de modelos sigue excluyendo la a6000.

## No verificado / riesgos

- **No ejecutado en una a6000 real**: no se probaron el multicast SSDP, el enlace WebAPI, el descubrimiento SSDP ni la conexión del teléfono.
- **Diálogo/ciclo de vida no probados en hardware**: el diálogo de modo y la reentrada en `onResume()` tras la selección no se verificaron en la cámara.
- **Interfaz de red STA no probada**: `SsdpDeviceJni.startServer()` selecciona IP/MAC a partir de la enumeración genérica de interfaces de red; no se confirma la selección correcta en la interfaz STA del firmware.
- **Rama PfAPI no probada**: `UtilPFWorkaround.isDeviceNameModifyNeeded()` depende de la versión de PfAPI del firmware. Ambas ramas están contempladas en el código, pero el resultado del nombre amigable no está verificado en hardware.
- La interfaz del lado de la cámara se limita al diálogo de arranque; no hay una página de ajustes separada.
- El APK de salida usa una nueva firma. Si ya hay instalado un paquete `mod.sony.imaging.app.srctrl` anterior, puede ser necesario desinstalarlo antes de la instalación.
- El instalador sigue incluyendo por defecto el `SonyLiveMonitor-a6000-avcontent.apk` más antiguo. Usar este artefacto requiere instalación manual o un cambio separado en el instalador.

## Instalación y reversión

Instalar mediante PMCA-RE con la cámara en modo de almacenamiento masivo USB:

```bash
pmca-console-v0.18-win.exe install -f "C:\sony-a6000\SonyLiveMonitor-a6000-avcontent-apmodes.apk"
# or use Install app in the PMCA-RE GUI and select the APK
```

Si PMCA-RE se niega a sobrescribir debido a la firma diferente, desinstala primero `SonyLiveMonitor` desde **Applications → Application Management** en la cámara. Se recomienda hacer una copia de seguridad del paquete actual mediante ADB antes de la instalación cuando ADB esté disponible:

```bash
adb shell pm path mod.sony.imaging.app.srctrl
adb pull <output-from-command> C:\sony-a6000-backup\current-mod-srctrl.apk
```

Reversión al parche avContent anterior: instala `camera-patches/SonyLiveMonitor-a6000-avcontent.apk` (puede requerir desinstalar primero).

Reversión a Sony original (stock): usa la acción **Restore original** del instalador, o instala `camera-patches/SmartRemote-a6000-original-v4.30.apk` (paquete `com.sony.imaging.app.srctrl`, que puede coexistir con el paquete mod).
