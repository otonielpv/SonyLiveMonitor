# Disparador con teclas de volumen (Android)

Versión en inglés: [`volume-shutter.md`](volume-shutter.md) · Versión en chino: [`volume-shutter_zh.md`](volume-shutter_zh.md)

## Comportamiento

- La captura con teclas de volumen está **siempre activa** en Android. Se eliminó el interruptor `Vol key` de la pestaña `App`: el zoom W/T son botones en pantalla, así que las teclas físicas de volumen no tienen otro uso en la app.
- Al pulsar **Volume Up** o **Volume Down** con el liveview activo se ejecuta el mismo flujo de captura que el botón de disparo en pantalla.
- Cualquier preferencia `volume_shutter` guardada antes se ignora (`volumeShutterEnabled = true` en `onCreate`), de modo que actualizar desde una versión antigua no deja el disparador apagado.

## Ruta de captura reutilizada

No se duplicó lógica de captura. La implementación reutiliza la ruta del disparador en pantalla:

1. `MainActivity.buildShutterButton()` registra `setOnClickListener { takePicture() }`.
2. `MainActivity.dispatchKeyEvent()` llama al mismo `takePicture()` cuando se cumplen las condiciones.
3. `MainActivity.takePicture()`: en modo `movie` llama a `startMovieRec`/`stopMovieRec`; en foto fija `capturing`, registra la geolocalización y llama a `actTakePicture` en `apiExecutor`.
   - Las llamadas se hacen con `SonyCamera.call(SonyCamera.cameraEndpoint, ...)`; en modo `movie` también se actualiza la etiqueta del botón.
   - En modo foto se registra el momento de captura iniciado por la app y se llama a `GeotagManager.recordCapture(applicationContext)`; si falla, se limpia el indicador pendiente y se muestra un toast de error.

Por tanto, las teclas de volumen y el disparador en pantalla comparten la lógica actual de `takePicture()` para el autofoco, la captura de fotos y la alternancia de grabación de vídeo.

## Manejo de teclas y supresión de repetición

- Solo se manejan `KEYCODE_VOLUME_UP` y `KEYCODE_VOLUME_DOWN`.
- `takePicture()` se ejecuta una sola vez, en el primer `ACTION_DOWN` sin repetición (`repeatCount > 0` se ignora).
- `ACTION_UP`, `onStart` y `onStop` limpian el estado de las teclas.
- Mantener pulsada una tecla de volumen no genera capturas repetidas por las repeticiones de teclas del sistema; el comportamiento de pulsación larga física no se verificó en un dispositivo real.

## Condiciones de interceptación

Se interceptan solo cuando: el ajuste está activo (ahora siempre), `MainActivity` está en liveview activo (`active && !openingGallery && !isFinishing`), el foco no es un `EditText`, y no hay un diálogo modal en curso.

Los diálogos de conexión y diagnóstico se rastrean mediante `showTrackedDialog()`.

En caso contrario, el evento se devuelve al sistema:

- Con entrada de texto o diálogos, las teclas de volumen no se capturan.
- Las teclas Back y las demás nunca se interceptan.

## Persistencia

- El flag en tiempo de ejecución se fuerza a `true` en `MainActivity.onCreate()`; la clave antigua `volume_shutter` (`VolumeShutterSettings.PREF_KEY`) se conserva solo por compatibilidad de `enabledOrDefault()` y la UI ya no la lee ni la escribe.

## Evaluación de iOS (solo Android)

El proyecto iOS (`ios/SonyLiveMonitor/*.swift`) se inspeccionó: no hay interceptación de teclas de volumen (`MPVolumeView`, `AVAudioSession`, `AVSystemController` ausentes). Las APIs públicas de iOS no ofrecen una forma fiable y auditable de interceptar botones de volumen sin efectos secundarios. **iOS no implementa el disparador por volumen (solo Android).**

- El proyecto solo usa `UserDefaults` para unos pocos ajustes de interfaz y ubicación; no hay ninguna ruta de disparo por tecla de volumen.

Los enfoques habituales de «observar cambios de volumen del sistema» modifican el volumen del sistema, tienen efectos secundarios visibles y varían entre versiones de iOS, por lo que no cumplen el requisito de una interceptación fiable sin alterar el comportamiento del sistema. No se introdujo ninguna API privada ni se afirma que exista una compatibilidad simulada con iOS.

## Archivos modificados

- `android/app/src/main/java/com/otoniel/sonylivemonitor/MainActivity.kt`
  - Fuerza el ajuste activo, añade `dispatchKeyEvent()` y rastrea diálogos; se eliminó el interruptor `Vol key`.
- `android/app/src/main/java/com/otoniel/sonylivemonitor/VolumeShutterController.kt`
  - Define la clave/valor por defecto (`true`), el mapeo de teclas, las condiciones y la supresión de repetición.
- `android/app/src/test/java/com/otoniel/sonylivemonitor/VolumeShutterControllerTest.kt`
  - Pruebas unitarias JVM.
- `docs/app/volume-shutter.md` / `docs/app/volume-shutter_es.md` / `docs/app/volume-shutter_zh.md`
  - Esta documentación.

## Pruebas

Ejecutado con el toolchain local (JDK 17, Android SDK, Gradle 8.14.3): `BUILD SUCCESSFUL`, `testDebugUnitTest` en verde. Cobertura: valor por defecto activo, Value Up/Down disparan, otras teclas no, interceptación solo con liveview activo sin texto ni diálogo, y supresión de repetición.

### Ejecución

- Comprobación estática: `git diff --check` pasó sin salida.
- Pruebas JVM de Android ejecutadas con el toolchain local (JDK 17, Android SDK 36, Gradle 8.14.3):

```bash
cd android
"D:/Project/SonyCamera/_tools/gradle/gradle-8.14.3/bin/gradle.bat" \
  :app:testDebugUnitTest \
  --tests "com.otoniel.sonylivemonitor.VolumeShutterControllerTest" \
  --tests "com.otoniel.sonylivemonitor.CameraHostRewriterTest" \
  --console=plain
```

Resultado: `BUILD SUCCESSFUL`; `compileDebugKotlin`, `compileDebugUnitTestKotlin` y `testDebugUnitTest` pasaron.

### Cobertura

- El valor por defecto está activo; una preferencia sin establecer usa el valor por defecto; un valor guardado anula el valor por defecto.
- Volume Up / Volume Down son teclas de disparo; otras teclas como Back y Enter no.
- La interceptación solo se permite con el ajuste activo + liveview activo + sin foco de entrada de texto + sin diálogo modal.
- Supresión de repetición: `repeatCount > 0` no dispara; mantener una tecla pulsada no vuelve a disparar; soltar la tecla vuelve a permitir el disparo; `clear()` reinicia el estado.

## No verificado

- Comportamiento de pulsación física y pulsación larga en un dispositivo real (las secuencias de eventos varían entre ROMs).
- Comportamiento del volumen del sistema con el interruptor apagado y comportamiento de la captura con él encendido, en hardware real.
- Autofoco/foto/vídeo y feedback tras disparar con una cámara real conectada.

## Riesgos y notas

- Se dispara en el primer `ACTION_DOWN` sin repetición para evitar capturas repetidas al mantener pulsado.
- Esto coincide con la semántica de un toque en pantalla, pero no cambia el comportamiento de `takePicture()` en la cámara; el autofoco y el momento de la captura siguen controlados por la API de la cámara.
- No se añade interceptación global: solo en liveview activo, sin foco de texto y sin diálogo modal.
