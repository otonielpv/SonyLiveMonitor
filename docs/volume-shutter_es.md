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

## Manejo de teclas y supresión de repetición

- Solo se manejan `KEYCODE_VOLUME_UP` y `KEYCODE_VOLUME_DOWN`.
- `takePicture()` se ejecuta una sola vez, en el primer `ACTION_DOWN` sin repetición (`repeatCount > 0` se ignora).
- `ACTION_UP`, `onStart` y `onStop` limpian el estado de las teclas.

## Condiciones de interceptación

Se interceptan solo cuando: el ajuste está activo (ahora siempre), `MainActivity` está en liveview activo (`active && !openingGallery && !isFinishing`), el foco no es un `EditText`, y no hay un diálogo modal en curso.

## Persistencia

- El flag en tiempo de ejecución se fuerza a `true` en `MainActivity.onCreate()`; la clave antigua `volume_shutter` (`VolumeShutterSettings.PREF_KEY`) se conserva solo por compatibilidad de `enabledOrDefault()` y la UI ya no la lee ni la escribe.

## Evaluación de iOS (solo Android)

El proyecto iOS (`ios/SonyLiveMonitor/*.swift`) se inspeccionó: no hay interceptación de teclas de volumen (`MPVolumeView`, `AVAudioSession`, `AVSystemController` ausentes). Las APIs públicas de iOS no ofrecen una forma fiable y auditable de interceptar botones de volumen sin efectos secundarios. **iOS no implementa el disparador por volumen (solo Android).**

## Archivos modificados

- `android/app/src/main/java/com/otoniel/sonylivemonitor/MainActivity.kt`
  - Fuerza el ajuste activo, añade `dispatchKeyEvent()` y rastrea diálogos; se eliminó el interruptor `Vol key`.
- `android/app/src/main/java/com/otoniel/sonylivemonitor/VolumeShutterController.kt`
  - Define la clave/valor por defecto (`true`), el mapeo de teclas, las condiciones y la supresión de repetición.
- `android/app/src/test/java/com/otoniel/sonylivemonitor/VolumeShutterControllerTest.kt`
  - Pruebas unitarias JVM.
- `docs/volume-shutter.md` / `docs/volume-shutter_es.md` / `docs/volume-shutter_zh.md`
  - Esta documentación.

## Pruebas

Ejecutado con el toolchain local (JDK 17, Android SDK, Gradle 8.14.3): `BUILD SUCCESSFUL`, `testDebugUnitTest` en verde. Cobertura: valor por defecto activo, Value Up/Down disparan, otras teclas no, interceptación solo con liveview activo sin texto ni diálogo, y supresión de repetición.

## No verificado

- Comportamiento de pulsación física y pulsación larga en un dispositivo real (las secuencias de eventos varían entre ROMs).
- Autofoco/foto/vídeo y feedback tras disparar con una cámara real conectada.

## Riesgos y notas

- Se dispara en el primer `ACTION_DOWN` sin repetición para evitar capturas repetidas al mantener pulsado.
- No se añade interceptación global: solo en liveview activo, sin foco de texto y sin diálogo modal.
