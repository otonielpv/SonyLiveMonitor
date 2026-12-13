# App Live Monitor — versión consolidada

[English](live-monitor-app.md) · [中文](live-monitor-app_zh.md)

Esta rama (`feature/live-monitor-app`) es la **única línea consolidada** de la app `SonyLiveMonitor` (Android/iOS) y del parche SmartRemote del lado de la cámara. Sustituye a las antiguas ramas de funcionalidades.

## Contenido

1. **App adaptada a STA + avContent** — la app funciona con una cámara unida a una red Wi-Fi existente (STA) sin exigir Wi-Fi Direct (P2P). `CameraHostRewriter` resuelve el host real de la cámara y `SonyCamera` expone los endpoints `camera` y `avContent` (`http://192.168.122.1:8080/sony/avContent`, reescrito al host real). El parche de cámara `camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk` parte de la base avContent (encodeAtPlay activo, sin lista negra de modelos de vídeo, paquete `mod.sony`, `/sony/avContent`) más el diálogo de modo de red STA/P2P dentro de la app.
2. **Disparador con teclas de volumen** — Volume Up/Down capturan igual que el disparador en pantalla. Siempre activo; ver [volume-shutter_es.md](volume-shutter_es.md).
3. **UI estilo cámara** — fila de iconos superior, hoja de ajustes con pestañas Camera/View/App, dock inferior (galería / disparador circular / rotar), barra de zoom W/T. Iconos de Font Awesome Free y SVG de iconfont aportados; ninguno dibujado a mano.

## Correcciones de UI y HUD en esta compilación

- La hoja de ajustes se superpone a la vista previa y ya no la empuja hacia abajo.
- La rotación en horizontal usa `(rotation - deviceRotation)`, así ambos lados coinciden con los iconos (sin giro de 180°).
- Sombra del HUD con `setShadowLayer` (sin bordes borrosos ni desajuste de tamaño en la línea de wifi).
- Tira de valores: sin barra de desplazamiento, listas cortas centradas, pegada bajo la barra superior.
- Los valores de enumeración de la cámara se traducen (flash/enfoque/ráfaga/balance de blancos/modo) mediante `Strings.tv()`.
- Nueva línea de exposición del HUD — **ISO, obturador, EV ±0.0, F** — blanca, negrita, semitransparente, centrada sobre los botones W/T.

## Compilación y pruebas

```bash
cd android
JAVA_HOME=D:/Project/SonyCamera/_tools/jdk/jdk-17.0.16+8 \
  ./gradlew assembleDebug testDebugUnitTest
```

APK debug: `android/app/build/outputs/apk/debug/app-debug.apk`. Reconstruir el parche de cámara: `python camera-patches/build_ap_modes.py` (ver `docs/camera-patches/apmodes-test-matrix.md`).

## Estado del parche de cámara

El parche de cámara `camera-patches/SonyLiveMonitor-a6000-apmodes-L7-ssidip.apk` está **verificado en la cámara** en ambos modos. Para STA hay que unir la cámara al router **antes** de arrancar la app parcheada (añade el punto de acceso en los ajustes Wi-Fi de la propia cámara); si no, la opción STA se queda en pantalla de conexión. Historial de revisiones y veredictos: [`../camera-patches/apmodes-test-matrix.md`](../camera-patches/apmodes-test-matrix.md). Instrumentación de diagnóstico: [`../camera-patches/slog-diagnostic-notes.md`](../camera-patches/slog-diagnostic-notes.md).

## Límites conocidos

- Sin verificación en dispositivo de la línea de exposición, la rotación y la superposición del panel.
