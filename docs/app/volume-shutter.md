# Volume-key shutter (Android)

Chinese version: [`volume-shutter_zh.md`](volume-shutter_zh.md) · Spanish version: [`volume-shutter_es.md`](volume-shutter_es.md)

## Behavior

- Volume-key capture is **always on** on Android. The `Vol key` toggle was removed from the `App` tab: the W/T zoom controls are on-screen buttons, so the hardware volume keys have no other purpose in the app.
- Pressing **Volume Up** or **Volume Down** while liveview is active runs the same capture flow as the on-screen shutter button.
- Any previously saved `volume_shutter` preference is ignored (`volumeShutterEnabled = true` in `onCreate`), so installs upgrading from an old build cannot end up with the shutter disabled.

## Capture path reused

No capture logic was duplicated. The implementation reuses the existing on-screen shutter path:

1. `MainActivity.buildShutterButton()` registers `setOnClickListener { takePicture() }` (`MainActivity.kt`).
2. `MainActivity.dispatchKeyEvent()` calls the same `takePicture()` when the interception conditions are met (`MainActivity.kt`).
3. `MainActivity.takePicture()` (`MainActivity.kt`):
   - If `shootMode == "movie"`, it calls `SonyCamera.call(SonyCamera.cameraEndpoint, "startMovieRec"/"stopMovieRec")` and updates the button label.
   - In photo mode it sets `capturing`, records the app-triggered capture time, calls `GeotagManager.recordCapture(applicationContext)`, and calls `SonyCamera.call(SonyCamera.cameraEndpoint, "actTakePicture")` on `apiExecutor`; failures clear the pending flag and show an error toast.

Volume keys and the on-screen shutter therefore share the current `takePicture()` branch logic for autofocus, photo capture, and movie toggling.

## Key handling and repeat suppression

- Only `KEYCODE_VOLUME_UP` and `KEYCODE_VOLUME_DOWN` are handled.
- `takePicture()` runs once, on the first non-repeat `ACTION_DOWN` event:
  - Events with `event.repeatCount > 0` are ignored.
  - Repeated down events for the same key before key-up are ignored.
- `ACTION_UP` clears the key state. `onStart` / `onStop` also clear the state to avoid stale entries across lifecycle boundaries.
- Holding a volume key will not produce repeated captures from system key repeats. Physical long-press behavior was not verified on a real device.

## Interception conditions

Volume keys are intercepted only when all of the following are true:

- The setting is enabled (always true now).
- `MainActivity` is in an active liveview state (`active && !openingGallery && !isFinishing`).
- The current focus is not an `EditText`.
- No tracked modal dialog is showing. Connection and diagnostic dialogs are tracked through `showTrackedDialog()`.

Otherwise the event is returned to the system:

- Text input or dialogs: volume keys are not stolen.
- Back and other keys: never intercepted.

## Setting persistence

- The runtime flag is forced to `true` in `MainActivity.onCreate()`; the legacy preference key (`volume_shutter`) and `VolumeShutterSettings.PREF_KEY` remain only for `enabledOrDefault()` compatibility and are no longer read or written by the UI.

## iOS assessment (Android only)

The iOS project (`ios/SonyLiveMonitor/*.swift`) was inspected:

- No existing hardware volume-key interception was found (`MPVolumeView`, `AVAudioSession` output-volume observation, `AVSystemController`, and similar mechanisms are absent).
- The project only uses `UserDefaults` for a small number of UI/location settings; there is no volume-key shutter path.

Conclusion: **iOS does not implement volume-key shutter (Android only)**. Public iOS APIs do not offer a reliable reviewable way to intercept hardware volume-button presses. Common “observe system volume changes” approaches mutate system volume, have visible side effects, and vary across iOS versions, which does not meet the requirement for reliable interception without changing system behavior. No private API was introduced and no fake iOS support is claimed.

## Files changed

- `android/app/src/main/java/com/otoniel/sonylivemonitor/MainActivity.kt`
  - Forces the setting on, adds `dispatchKeyEvent()` interception, and tracks dialogs. The `Vol key` toggle was removed.
- `android/app/src/main/java/com/otoniel/sonylivemonitor/VolumeShutterController.kt`
  - Defines the setting key/default (`true`) and pure Kotlin key mapping, interception conditions, and repeat suppression.
- `android/app/src/test/java/com/otoniel/sonylivemonitor/VolumeShutterControllerTest.kt`
  - Adds JVM unit tests.
- `docs/app/volume-shutter.md` / `docs/app/volume-shutter_es.md` / `docs/app/volume-shutter_zh.md`
  - This documentation.

## Tests

### Run

- Static check: `git diff --check` passed with no output.
- Android JVM tests were run with the local toolchain (JDK 17, Android SDK 36, Gradle 8.14.3):

```bash
cd android
"D:/Project/SonyCamera/_tools/gradle/gradle-8.14.3/bin/gradle.bat" \
  :app:testDebugUnitTest \
  --tests "com.otoniel.sonylivemonitor.VolumeShutterControllerTest" \
  --tests "com.otoniel.sonylivemonitor.CameraHostRewriterTest" \
  --console=plain
```

Result: `BUILD SUCCESSFUL`; `compileDebugKotlin`, `compileDebugUnitTestKotlin`, and `testDebugUnitTest` all passed.

### Coverage

- Default is on; an unset preference uses the default; a saved value overrides the default.
- Volume Up / Volume Down are trigger keys; other keys such as Back and Enter are not.
- Interception is allowed only with setting enabled + active liveview + no text input focus + no modal dialog.
- Repeat suppression: `repeatCount > 0` does not trigger; holding one key does not retrigger; key-up re-enables triggering; `clear()` resets state.

## Not verified

- Physical volume-key press and long-press behavior on a real Android device; key-event sequences can differ between vendor ROMs.
- System volume behavior with the toggle off and capture behavior with it on, on real hardware.
- Autofocus / photo / movie behavior and toast feedback after a volume-key trigger with a real camera connection.

## Risks and notes

- The implementation triggers on the first non-repeat `ACTION_DOWN`, avoiding long-press repeats. This matches the semantics of a screen tap but does not change `takePicture()` behavior on the camera side; autofocus and capture timing remain controlled by the camera API.
- To avoid affecting text input, volume keys are intercepted only in active liveview with no text focus and no modal dialog. No global interception is added on other screens or states.
