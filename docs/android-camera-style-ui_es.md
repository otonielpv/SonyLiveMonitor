# Rama de interfaz de cámara para Android

[English](android-camera-style-ui_en.md) · [中文](android-camera-style-ui_zh.md)

Esta rama solo modifica la presentación de la app Android `SonyLiveMonitor`. Está basada en el commit limpio de `main` (`7444e93`) para poder proponerse como pull request independiente. Las llamadas a la API de la cámara, la captura, la conexión y el renderizado del liveview no cambian.

## Referencias visuales

Se aportaron tres referencias de cámaras de teléfono; hay copias en `docs/design-references/`:

- `vivo-camera-ui-reference.png`: fila superior de iconos, rejilla 3x3, caja de enfoque, tira de distancia focal, fila de modos, obturador central con anillo, entrada a galería abajo a la izquierda.
- `oppo-camera-ui-reference.png`: iconos superiores, selector de zoom, tira de modos, obturador naranja, galería a la izquierda, control de giro a la derecha.
- `iphone-camera-ui-reference.png`: fila superior mínima, tira de zoom, tira de modos, obturador central con anillo, galería a la izquierda, giro a la derecha.

Lo tomado es el patrón del **dock inferior** tipo cámara: galería a la izquierda, obturador grande centrado, control secundario a la derecha y una tira de modos compacta encima. Las imágenes solo son referencias; la app no incluye arte de terceros.

## Origen de los iconos

Ningún icono está dibujado a mano. Vienen de Font Awesome Free 6 y de dos SVG de iconfont aportados por el usuario:

- Fuente: `android/app/src/main/assets/fonts/fa-solid-900.ttf`
- Licencia: `android/app/src/main/assets/fonts/FONT_AWESOME_LICENSE.txt` (CC BY 4.0, https://fontawesome.com/license/free)
- SHA-256 de la fuente: `af19d135d3a935b3ebfbd80320716ffe1202052c5f68dc2c5f1abc57005ac605`
- SHA-256 de la licencia: `9b914eae88817d63b576eab5aafde7068c7a1abae125d7cdfb034f1da43a9afc`

`FontAwesomeIcons.kt` carga la fuente una sola vez y dibuja glifos en Canvas o como Drawables con tinte. Los iconos de apertura y velocidad de obturación vienen de `docs/icons/` y se convierten en `res/drawable/ic_camera_aperture.xml` e `ic_camera_shutter.xml`; no se inventó ningún path.

## Comportamiento final

- Solo el engranaje abre el panel de ajustes; los otros botones superiores abren su propia tira de valores. El panel empieza cerrado y se coloca físicamente debajo de la barra superior, así que no puede taparla.
- La barra superior contiene ISO (texto en negrita), apertura y obturación (iconos vectoriales), flash y el engranaje como botones de 34dp. Pinta un fondo negro opaco sin transformación; los cinco iconos giran con la orientación física del dispositivo (ver restricción de plataforma).
- Las pestañas Camera/View/App y los modos Photo/Video del dock muestran un icono en línea junto a la etiqueta. El icono se centra sobre la caja real de tinta de la etiqueta, medida con el mismo paint; no hacen falta constantes de ajuste por fuente o tamaño.
- Los botones del panel son de una línea a 12sp y 48dp de altura uniforme; la rejilla ajusta sus filas y reserva 28dp abajo para que la última fila no quede cortada por la esquina redondeada. Los botones con icono (HDMI, Link, Gallery, GPS, Diag) llevan la etiqueta a la izquierda y el icono a la derecha, con el mismo padding a ambos lados.
- El HUD se ancla a la esquina superior izquierda de la vista previa y no se mueve al abrir el panel; la vista previa sí empieza debajo de la barra/panel abierto.
- Los avisos de espera de WiFi y HDMI/UVC usan el mismo anclaje: el rectángulo ajustado de la vista previa si hay fotograma, o toda la superficie si no lo hay. El aviso WiFi dice `(Link button in the settings panel)`.
- El dock inferior lleva la tira Photo/Video, galería a la izquierda, obturador de 84dp centrado y giro de vista a la derecha. W/T sigue siendo una píldora pequeña y semitransparente sobre el dock.
- La actividad permanece bloqueada en vertical. Solo el lienzo del liveview y los botones de icono giran con el dispositivo; el diseño no pasa a un XML horizontal.
- La interfaz está en inglés, español y chino. El idioma del sistema selecciona `es` o `zh`; cualquier otro usa inglés. Las etiquetas se mantienen cortas para las celdas estrechas del panel. El nombre del lanzador también se localiza: "刀法遥控" en chino, "Sony Live Monitor" en el resto.

## Restricción de plataforma: vistas giradas sobre SurfaceView

SurfaceView hace visible su superficie abriendo una región transparente en la ventana. Esa región se calcula con las posiciones de **layout**; un hermano dibujado con transformaciones posteriores al layout (`View.rotation`, traslación, escala) puede no compositearse correctamente sobre ella. Al girar los iconos de la barra superior con sus contenedores transparentes, esa franja seguía agujereada: los iconos no se veían, pero seguían siendo pulsables, incluso al iniciar la app con el teléfono en horizontal.

La solución conserva la rotación solicitada: la propia barra superior pinta un fondo negro opaco en su posición de layout y los iconos giran dentro de esa zona. La vista previa nunca dibuja en esa franja, así que el cambio no altera la imagen. No se debe quitar ese fondo ni añadir vistas transformadas sobre la SurfaceView sin antes darles un respaldo opaco y sin transformación.

## Archivos

- `FontAwesomeIcons.kt`: carga de la fuente, dibujo en Canvas y Drawables con tinte.
- `CameraShutterButton.kt`: anillo ámbar, disco blanco en foto, disco rojo en vídeo; mantiene `takePicture()`.
- `MainActivity.kt`: interfaz imperativa (sin layouts XML), barra superior, panel, dock, anclaje del HUD y giro del dispositivo.
- `res/drawable/ic_camera_aperture.xml`, `ic_camera_shutter.xml`: iconos SVG aportados.
- `docs/`: este archivo y las versiones `_en` y `_zh`, referencias de diseño y fuentes de iconos.

## Verificación

Ejecutado con el toolchain portátil local:

```bash
export JAVA_HOME="D:/Project/SonyCamera/_tools/jdk/jdk-17.0.16+8"
export PATH="$JAVA_HOME/bin:$PATH"
cd android
"D:/Project/SonyCamera/_tools/gradle/gradle-8.14.3/bin/gradle.bat" \
  -PversionCode=2525 -PversionName=0.25-ui-20261212-25 \
  :app:compileDebugKotlin :app:assembleDebug --console=plain
```

- `compileDebugKotlin` y `assembleDebug`: correcto.
- Artefacto entregado para prueba en dispositivo: `artifacts/SonyLiveMonitor-0.25-ui-20261212-25-debug.apk`, SHA-256 `8aefb31128da297622669861960762ef1da70aebb345550e1b7a292719e6d92d`.
- Está firmado con el certificado de depuración; desinstale la versión release anterior antes de instalarlo.
- No hay emulador ni dispositivo adb en el entorno de desarrollo. El diseño en vertical, el giro del dispositivo, el arranque en horizontal y la apertura/cierre del panel se comprobaron en el teléfono del solicitante. Esta rama no incluye tests automáticos de interfaz.
