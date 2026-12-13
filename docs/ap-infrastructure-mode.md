# Phone-side AP / infrastructure mode support (third-party router with DHCP)

Chinese version: [`ap-infrastructure-mode_zh.md`](ap-infrastructure-mode_zh.md) · [Español](ap-infrastructure-mode_es.md)

## Problem

In Wi-Fi Direct mode the camera uses `192.168.122.1`. When the camera joins a third-party router and receives a different address through DHCP, the SSDP response (UDP source IP) already contains the new address, but the camera-side description XML may still advertise `192.168.122.1` in `X_ScalarWebAPI_ActionList_URL`, and `startLiveview` may also return a stream URL built from the legacy IP. The phone then discovers the camera but keeps sending requests to the stale address, and liveview fails.

## Phone-side changes

- Android: `CameraHostRewriter.kt` is a pure JVM helper.
  - `hostOf(url)` extracts the URL host.
  - `preferredHost(sourceIp, endpoint)` prefers the SSDP UDP source IP and falls back to the host of the current `cameraEndpoint`.
  - `rewriteHost(url, actualHost)` replaces only the host when the URL host is `192.168.122.1` and `actualHost` is a different address. It preserves scheme, port, path, query and fragment, and bracketed IPv6 literals are handled. Every other URL is returned unchanged.
- Android `SonyCamera.kt`: `discover()` records the source IP of the SSDP response datagram; `parseDescription()` first rewrites the LOCATION URL, then the ActionList URL from the description XML, and stores `cameraEndpoint` / `avContentEndpoint` / `cameraHost`; `startLiveview()` rewrites the returned stream URL using `cameraHost` (or the current endpoint host); `locate()` resets the cached host on every discovery so a previous DHCP address cannot leak into a later P2P session. The diagnostic report now includes a `Camera host` line.
- Android `LiveviewStream.kt` / `MainActivity.kt`: pass `SonyCamera.cameraHost` when creating the stream as a defensive second correction.
- iOS: `SonyCamera.swift` adds the equivalent `CameraHostRewriter`, thread-safe endpoint/host/model state, SSDP M-SEARCH discovery using a BSD UDP socket, description XML parsing, and the same host rewrite. `call()` now defaults to the current endpoint instead of a compile-time constant, and `locate()` is added. `startLiveview()` rewrites the returned URL.
- iOS `MonitorViewModel.swift`: calls `locate()` before starting liveview, discovers before HDMI control, and passes `SonyCamera.cameraHost` into `LiveviewStream`. `LiveviewStream.swift` applies the same defensive correction in its initializer.
- The legacy P2P flow is unchanged: when the UDP source IP or URL host is still `192.168.122.1`, the rewrite condition is false and URLs remain untouched.

## Usage

1. On the camera, enter **Ctrl w/ Smartphone** and join the target router through WPS. The phone must be on the same network. On Android, use the **Connect** button to bind the process to the network if required; on iOS, join the same Wi-Fi in system settings and grant local network permission.
2. When the patched camera app starts, choose **Keep current Wi-Fi (STA)** in the `Network mode` dialog. The app will not restart Wi-Fi Direct; it keeps using the current AP.
3. Open the phone app. Android `locate()` pings the existing endpoint first and then performs a short SSDP discovery; iOS runs `locate()` at the start of each monitoring loop. After discovery succeeds, both the control API and liveview use the DHCP address.
4. **Diag** shows `Camera endpoint` / `Camera host` so you can confirm that the new IP is being used.

## Verification

- Android JVM tests:
  `cd android && ./gradlew testDebugUnitTest --tests '*CameraHostRewriterTest'`
  Coverage includes port/path/query preservation, unchanged URLs that already use the real address, unrelated hosts, source-IP priority, endpoint fallback, no rewrite from a legacy source IP, and IPv6 brackets.
- iOS: the Xcode project has no XCTest target. `CameraHostRewriter` is a pure Foundation enum and can be reviewed in Xcode or validated with a temporary XCTest/swift script using the same cases.
- Local toolchain used for the Android JVM tests: JDK 17, Android SDK 36, Gradle 8.14.3. Command:
  `gradle :app:testDebugUnitTest --tests "com.otoniel.sonylivemonitor.CameraHostRewriterTest" --tests "com.otoniel.sonylivemonitor.VolumeShutterControllerTest" --console=plain`
  Result: `BUILD SUCCESSFUL`.
- No iOS unit tests were run because no XCTest target or Xcode toolchain is available; iOS changes are source-reviewed only.

## Limitations

- SSDP must reach the phone: the router has to allow UDP multicast `239.255.255.250:1900` on the same subnet. AP/client isolation will block discovery.
- The LOCATION URL and description XML must be reachable over HTTP from the phone. This change rewrites hosts only; it does not bypass authentication or firewalls.
- Only `192.168.122.1` is replaced. If the camera advertises another incorrect host, this code will not guess or correct it.
- `cameraHost` comes from the UDP source IP. With multiple NICs or NAT, that address must be reachable from the phone.
- No normalization is added for response-format differences outside `startLiveviewWithSize`; if the camera returns an object instead of a plain URL string, the existing parsing path still applies.
