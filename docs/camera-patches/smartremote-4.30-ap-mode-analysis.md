# Smart Remote 4.30 AP/STA analysis report

Chinese version: [`smartremote-4.30-ap-mode-analysis_zh.md`](smartremote-4.30-ap-mode-analysis_zh.md) · [Español](smartremote-4.30-ap-mode-analysis_es.md)

> Scope: static analysis only, using local firmware unpack output, two camera APKs, DEX/binary inspection output, and phone-side source. No camera was connected, no firmware was flashed, and no source was modified during the original analysis.
> Purpose: preserve the conclusions, evidence, and unverified boundaries about whether version 4.30 can keep using a third-party AP (STA/infrastructure network).
> Current status: this is the pre-implementation investigation. See [`smartremote-4.30-ap-mode-implementation.md`](smartremote-4.30-ap-mode-implementation.md) for the implemented dual-mode patch.

## 0. Evidence levels and primary artifacts

### 0.1 Evidence levels

| Level | Meaning | Allowed wording |
|---|---|---|
| **L1 direct static evidence** | Byte/instruction level, manifest, `config.yaml`, file hash, or item-by-item diff can be independently recomputed without runtime assumptions | “Bytecode proves the call exists / does not exist”; “the file value is X” |
| **L2 static derived conclusion** | L1 evidence plus Android/Java platform semantics or explicit state-machine reasoning; no hardware logcat or packet capture | “This call chain will trigger / tear down”; “statically it cannot be preserved” |
| **L3 cross-version / cross-artifact comparison** | Comparison of different-version artifacts such as firmware 2.11, APK 4.30, and phone source | “The firmware side once had this capability; the 4.30 APK has no corresponding path” |
| **L4 design suggestion / unverified inference** | Proposed change or expected hardware behavior, not implemented or measured | “Needs to be added / suggested / to be verified” |

### 0.2 Primary evidence files

| Type | Path |
|---|---|
| Firmware unpack notes | `docs/evidence/firmware-a6000-3.21-ufu-analysis.txt` |
| Firmware config | `D:\Project\SonyCamera\ufu_analysis\unpacked\config.yaml` |
| 4.30 UI/entry analysis | `docs/camera-patches/smartremote-4.30-ui-analysis.md`, `D:\Project\SonyCamera\analysis_430\ui\report_ui_430.md` |
| 4.30 call graph | `D:\Project\SonyCamera\analysis_430\callgraph\detail.txt`, `comparison.txt`, `original_edges.txt`, `patched_edges.txt`, `original.dex`, `patched.dex` |
| 4.30 network-stack disassembly | `docs/evidence/smartremote-4.30-netstack-inspect.txt`, `D:\Project\SonyCamera\analysis_430\netstack\inspect_dex.out` |
| APKs | `camera-patches\SmartRemote-a6000-original-v4.30.apk`, `SonyLiveMonitor-a6000-avcontent.apk` |
| Phone-side rewrite logic | `android\app\src\main\java\com\otoniel\sonylivemonitor\CameraHostRewriter.kt`, `SonyCamera.kt`, `ios\SonyLiveMonitor\SonyCamera.swift` |
| Compact in-repo evidence copies | `docs/evidence/` (see `docs/evidence/README.md`) |

Rechecked hashes (L1):

| Artifact | SHA-256 |
|---|---|
| `FirmwareData_ILCE6000V321.dat` | `29aef21ab9b5c2e98388974ac9749c2cbfb1815273b444e62f2e41398aa8892f` (identical before and after unpack; see firmware notes) |
| Original 4.30 APK | `882542cb953404e823558578534b67364e1980b414002d1a0278d8223c23df4a` |
| Patched APK (avContent baseline) | `6bac7525942b71bc5bfa5eff1c66b8f0cb95df8f242d5eaf0b475fca7e48025f` |
| Original `classes.dex` | `c32ae436f0a7a12feea43ed8f189cc6188790ee1ce6e0a60294b2433013a71eb` |
| Patched `classes.dex` | `824b6f8044aabaf2a0ba96a6072ba3136131ee7ec439b57016ad2c3fdc0fed55` |

---

## 1. Firmware baseline: 3.21 unpacked; bundled Smart Remote 2.11 is not APK 4.30

| Conclusion | Evidence | Level |
|---|---|---|
| The ILCE-6000 3.21 UFU/`.dat` was unpacked with public `fwtool.py`; no flashing occurred and the source hash did not change. | Firmware notes lines 1–16 record `python ufu_analysis/fwtool.py/fwtool.py unpack -f firmware/FirmwareData_ILCE6000V321.dat -o ufu_analysis/unpacked`; FDAT was decrypted with `CXD90014` double AES-ECB. | L1 |
| `config.yaml` shows `version: '3.21'`, `model: 0x41030035`, `crypterName: CXD90014`, `region: 0`; the decrypted FDAT header is `UDTRFIRM`. | `D:\Project\SonyCamera\ufu_analysis\unpacked\config.yaml` lines 2, 30, 32 and firmware notes lines 22–29. | L1 |
| The unpacked `nflasha15` contains `SmartRemote.apk/.odex` with package `com.sony.imaging.app.srctrl`, `versionName` **2.11**. | Firmware notes lines 39–46, 94–96. | L1/L3 |
| Both `SmartRemote-a6000-original-v4.30.apk` and the patched APK in the project declare `versionName` **4.30**; the original package is `com.sony.imaging.app.srctrl`. | `AndroidManifest.xml` parsing of both APKs: `versionName=4.30`. | L1 |
| Firmware 3.21 therefore bundles 2.11, while the project APKs are 4.30. STA/WPS behavior in 2.11 cannot be assumed for 4.30. | Version metadata comparison. | L3 |

Additional note: firmware 2.11 does have infrastructure STA/WPS paths (`wlan_tool load`, `dhcpcd -B ath0`, WPS enrollee settings in `wpa_supplicant.conf`, `NwWps*` states), but that evidence applies only to the **2.11 firmware/app combination** and does not prove that the 4.30 APK still exposes an entry point. Firmware notes lines 70–92; level L3.

---

## 2. Original 4.30 startup chain: Wi-Fi restart and automatic P2P GO creation

Call chain for original 4.30 (DEX call graph / bytecode, L1):

1. `SRCtrlRootState.onResume()`
   - Registers `WIFI_STATE_CHANGED`, `DIRECT_STATE_CHANGED`, `GROUP_CREATE_*`, and related broadcasts (`detail.txt:371–454`).
   - When `getWifiState()` is not `DISABLED`, logs `Disable Wi-Fi for initialization` and calls `WifiManager.setWifiEnabled(false)` (`detail.txt:455–465`). When already `DISABLED`, logs `Clean start Wi-Fi` and calls `setWifiEnabled(true)` (`detail.txt:499–504`). The `WIFI_STATE_DISABLED` branch also posts a delayed Wi-Fi enabler that sets it to true again (UI analysis point 6).
2. `handleWifiStateChanged(int)` calls `IWifiP2pManager.setDirectEnabled(true)` in the `WIFI_STATE_ENABLED` branch (`detail.txt:176–202`; `netstack-inspect.txt:1690`).
3. `handleDirectStateChanged(int,int)` enters `startGroupOwner()` in the enabling branch (`detail.txt:89–112,152`). The failure retry `handleGroupCreateFailure()` also calls `startGroupOwner()` (`detail.txt:154–173`).
4. `startGroupOwner()` sets the SSID postfix and calls `IWifiP2pManager.startGo(...)` according to persisted/default parameters (`detail.txt:267–368`).
5. `WifiP2pManagerJb.startGo()` → `WifiP2pExtManager.createGroup(channel, listener)` (`netstack-inspect.txt:753–762`); `WifiP2pManagerGb.startGo()` → `DirectManager.startGo(...)` (`detail.txt:53–88`; callgraph comparison).

Conclusions:

| Conclusion | Level |
|---|---|
| Original 4.30 turns Wi-Fi off, turns it back on, and enters the P2P GO group-creation chain during `onResume()`; the static call edges are complete. | L1 |
| Android `WifiManager.setWifiEnabled(false)` tears down an existing STA association, so launching 4.30 interrupts an existing third-party AP connection. | L2 (platform semantics; no hardware logcat) |
| The nine key methods in the patched APK are identical to the original after normalization; the avContent patch did not change this startup chain. | L1 (`smartremote-4.30-callgraph-comparison.txt:1–9`) |

---

## 3. Version 4.30 has no “join existing AP / select SSID” path; WPS is not infrastructure provisioning

| Conclusion | Evidence | Level |
|---|---|---|
| The full DEX call graph contains no `WifiManager.addNetwork`, `startScan`, `getScanResults`, or `WifiConfiguration` STA scan/config/connect calls. | No matches in `analysis_430\callgraph\original_edges.txt`; UI analysis point 4. | L1 |
| No layout entry for “select SSID / join network / AP client” was found. Manifest launcher is `SRCtrl`; root state is `SRCtrlRootState`. | UI analysis points 3–4; manifest parsing. | L1 |
| WPS PBC/PIN is triggered by a peer provisioning request and enters `NwWpsPbc*` / `NwWpsPin*` states. The lower layer calls `WifiP2pManagerFactory.IWifiP2pManager.startWpsPbc/startWpsPin` → `WifiP2pExtManager.connect(..., WifiP2pConfig, ...)` (JB) or `DirectManager.startWpsPbc/startWpsPin` (GB). | `original_edges.txt:53707,53719,54242,54252,54272,54367,54593`; UI analysis point 4. | L1 |
| WPS in 4.30 is therefore **P2P GO accepting a peer through WPS**, not the camera becoming an STA client of a third-party infrastructure AP. | The calls are all on the `wifiWrapper` / `WifiP2pExtManager` / `DirectManager` side, not the `WifiManager` STA API. | L2 |

Important distinction: firmware 2.11 has STA/WPS capability, but no corresponding UI/call path was found in the 4.30 APK. These must not be conflated (L3).

---

## 4. The avContent patch: substance and boundaries

### 4.1 Patch content

| Item | Conclusion | Evidence | Level |
|---|---|---|---|
| `PfBugAvailability.encodeAtPlay()` | Changed from a conditional test to a **constant return**. The patched bytecode is `12 00 0f 00`, i.e. `const/4 v0, #0; return v0`, **always false**, not always true. | Original/patched `encodeAtPlay()` raw insns comparison; original is 21 code units, patched is 2. | L1 |
| `OrbAndroidServiceEx.onBind()` | Unchanged. 180/180 instructions match after normalization; the branch remains `sget-boolean encodeAtPlay; if-nez → skip; add /sony/avContent`. | `netstack-inspect.txt:856–876`; normalized diff = 0. | L1 |
| Why “always false” enables avContent | When `if-nez` is true, execution jumps to absolute offset 48 and skips avContent registration. Constant `0` makes the code fall into `add("/sony/avContent", SRCtrlAvContentServlet)`. | `netstack-inspect.txt:870–876`. | L1/L2 |
| Model list | Original `ModelInfo$1.<init>()` adds `ILCE-7, ILCE-7R, ILCE-5000, ILCE-6000`; the patched version keeps only `ILCE-7R, ILCE-5000`, so `ILCE-6000` and `ILCE-7` are removed from `movieRecNotSupportedModelName`. | DEX instruction comparison; `ModelInfo.<clinit>()` assigns `ModelInfo$1` to `movieRecNotSupportedModelName`. | L1 |
| Package / version | Manifest `package` changed from `com.sony.imaging.app.srctrl` to `mod.sony.imaging.app.srctrl`; `versionName` remains `4.30`. DEX class names still use `Lcom/sony/...`; this is a manifest-level rename. | Original/patched manifest parsing; DEX class-prefix statistics. | L1 |
| Assets / templates / native libs | ZIP-entry hash comparison: all `assets/*` and `lib/*` entries are identical; `scalarwebapi_template_dd.xml` and `scalarwebapi_noAvContent_template_dd.xml` are unchanged. The limits of “unchanged” are these categories only: `resources.arsc`, some `res/drawable-*/*.png`, and signature files changed. | APK per-entry SHA-256 diff: 81 changed entries, with `assets changed=[]`, `lib changed=[]`. | L1 |
| Did the patch change network initialization? | No. For 360 related methods across `SRCtrlRootState`, `network/wifiWrapper`, `network/dd`, `webapi/service/OrbAndroidServiceEx`, `ssdpdevice`, `ServerBuilder`, and `HttpServerJni`, normalized semantic diff = 0. | DEX normalized comparison; nine key methods also match in callgraph comparison. | L1 |

### 4.2 Terminology correction

If this change is described as “`encodeAtPlay()` changed to always true”, two meanings must be separated:

- **Functional meaning**: avContent availability is forced on, so “always available” is acceptable.
- **Field / bytecode meaning**: `PfBugAvailability.encodeAtPlay:Z` is constant **0 / false**. Because `onBind()` uses the inverted “skip if non-zero” branch, constant false enables the avContent registration path.

Future changes and regression tests must use the field meaning to avoid reversing the boolean polarity.

---

## 5. Network services and discovery

| Conclusion | Evidence | Level |
|---|---|---|
| `OrbAndroidServiceEx.onBind()` registers `/sony/camera`, `/sony/avContent` (forced on by the patch), `/liveview/liveviewstream`, plus `/sony/index.html`, `/postview`, `/continuous`, `/sony/accessControl`, etc. | `netstack-inspect.txt:856–937`, especially lines 867, 874, 920. | L1 |
| `ServerBuilder.<init>(int)` sets the Java field `host` to the string `0.0.0.0`; `build()` passes it to `HttpServerJni`; `open()` calls `jniCreate(mPort, mHost, mBacklog)` and `jniOpen(...)`. | `netstack-inspect.txt:1430–1459,1494–1516`. | L1 |
| “Native actually binds all interfaces” is unverified: the APK contains only the JNI call edge, not the native implementation. This report does not extrapolate a runtime listen result from the Java default. | JNI boundary ends at `com.sony.mexi.server.jni.HttpServerJni`. | L3/L4 |
| The description XML template hardcodes `av:X_ScalarWebAPI_ActionList_URL` to `http://192.168.122.1:8080/sony`. | `_camera_patch_extract\assets\scalarwebapi_template_dd.xml` lines 35, 40, 45, 50; same value in the `noAvContent` template. | L1 |
| The SSDP process itself does not hardcode that IP: `SsdpDevice.getIpAddress()` enumerates NICs for IPv4 and excludes `127.0.0.1` / `0.0.0.0`. | `netstack-inspect.txt:20–68`. | L1 |
| Android/iOS phone apps rewrite URLs when they discover the legacy host and know the real camera IP; only the host changes, preserving scheme/port/path/query/fragment. | `CameraHostRewriter.kt:8–15,31–59`; `SonyCamera.kt:194–204`; `SonyCamera.swift:206–235`. | L1/L2 |
| Python desktop `sony_camera.py:_endpoint_from_description()` only extracts the declared URL and appends `/camera`; no equivalent rewrite was found. | `sony_camera.py:60–72`. | L1 |

Implication: even if the camera receives a DHCP address on a third-party AP, the description XML may still advertise `192.168.122.1`. The phone rewrite fixes the URL, but that is not the same as 4.30 having STA provisioning capability.

---

## 6. Overall conclusion and implementation direction

### 6.1 Current conclusion at analysis time

1. **The existing avContent patch could not preserve a third-party AP.** It did not touch `onResume()` Wi-Fi restart and did not bypass `setDirectEnabled(true)` → `startGroupOwner()` → `createGroup/startGo`; DEX normalization proved these paths matched the original. (L1 + L2)
2. Original and patched 4.30 provided no UI or call path for “join existing AP / select SSID / AP client”; WPS belongs to the P2P side. (L1/L2)
3. Firmware 3.21's bundled 2.11 app historically had STA/WPS infrastructure mode, but that is a different artifact and cannot be treated as an existing 4.30 capability. (L3)
4. The avContent patch only exposed avContent and removed movie-record limits on two models. Network initialization, P2P startup, and the description-template IP advertisement were untouched. (L1)

### 6.2 Required explicit mode selection (L4 at analysis time, now implemented)

The proposed startup split was:

- **P2P_GO mode (preserve current behavior)**: keep `setWifiEnabled(false/true)` initialization, P2P GO group creation, and the `192.168.122.1` default-address semantics.
- **INFRA_STA mode (new)**:
  1. Skip `setWifiEnabled(false)` and delayed `setWifiEnabled(true)` in `SRCtrlRootState.onResume()`;
  2. Skip `setDirectEnabled(true)` in `handleWifiStateChanged`, and do not enter `startGroupOwner()` from `handleDirectStateChanged` / `handleGroupCreateFailure`;
  3. Do not call `WifiP2pManagerJb.createGroup` / `DirectManager.startGo`, and do not enter GO-only `STA_CONNECTED` / `STA_DISCONNECTED` assumptions;
  4. Reuse an existing connection from system Wi-Fi settings (firmware-side `wpa_supplicant.conf`, `dhcpcd -B ath0`, and existing connection state), then start `OrbAndroidServiceEx` / SSDP after DHCP;
  5. Keep the phone-side `CameraHostRewriter` legacy-host rewrite; if the camera side must be self-consistent, also rewrite `192.168.122.1` in the description template;
  6. Verify on hardware: `HttpServerJni` native bind, SSDP interface selection, and liveview/avContent reachability after STA address changes.

The implemented approach is documented in `smartremote-4.30-ap-mode-implementation.md`.

### 6.3 Acceptance checks (L4)

- Camera first joins a third-party AP and receives an address outside `192.168.122.x`; launch the modified app; the AP association is not torn down.
- No `DIRECT-*` group is created; no `createGroup/startGo` call is logged.
- The SSDP-advertised ActionList URL points to the real DHCP address, or is rewritten by the phone to that address.
- `/sony/camera`, `/sony/avContent`, and `/liveview/liveviewstream` are reachable at the STA address; native bind and multi-NIC/firewall selection are unambiguous.
- Switching back to P2P_GO mode causes no regression in the original `192.168.122.1` flow.

---

## 7. Unverified items

| Item | Status |
|---|---|
| Hardware logcat / Wi-Fi event timing | Not done; this report is a static conclusion. |
| Whether `HttpServerJni` natively binds `0.0.0.0` | Not done; only the Java default is proven. |
| Firmware/system implementation of `com.sony.wifi.direct.DirectManager` and `WifiP2pExtManager` | Outside the APK; system classes were not decompiled. |
| Compatibility of INFRA_STA mode with firmware 3.21 + APK 4.30 | Not implemented or tested at analysis time; later implemented statically, still requires hardware validation. |
| Origin/upgrade relationship between APK 4.30 and bundled 2.11 | Not resolved; only confirmed that versions differ. |
