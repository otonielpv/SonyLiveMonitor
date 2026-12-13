# Smart Remote 4.30 UI / entry-point static analysis

Chinese version: [`smartremote-4.30-ui-analysis_zh.md`](smartremote-4.30-ui-analysis_zh.md) · [Español](smartremote-4.30-ui-analysis_es.md)

Target: `camera-patches/SmartRemote-a6000-original-v4.30.apk` (unmodified original). The unpacking scripts and pure-Python DEX parser used for this analysis are outside the repository under `analysis_430/ui/`. Manifest: `LAUNCHER=SRCtrl` (`singleInstance`); root state `APP_SRCTRL=SRCtrlRootState` (`Factory$RootStateFactory.init`).

Key evidence, all traced to bytecode:

1. `SRCtrlRootState.onResume()` registers `WIFI_STATE_CHANGED`, `DIRECT_STATE_CHANGED`, and `GROUP_CREATE_*`. When Wi-Fi is not `DISABLED`, it logs `Disable Wi-Fi for initialization` and calls `WifiManager.setWifiEnabled(false)`. When Wi-Fi is already `DISABLED`, it logs `Clean start Wi-Fi` and calls `setWifiEnabled(true)`. The `WIFI_STATE_DISABLED` branch logs `Restarting Wi-Fi` and posts `SRCtrlRootState$1`, whose `run()` calls `setWifiEnabled(true)` again. Startup therefore restarts Wi-Fi and necessarily tears down an existing STA connection.
2. `handleWifiStateChanged(I)`: state `3` (`ENABLED`) calls `IWifiP2pManager.setDirectEnabled(true)` (`WifiP2pManagerJb` → `WifiP2pExtManager.setDirectEnabled`).
3. `handleDirectStateChanged(I,I)`: the packed switch for state `3` (`ENABLED`) calls `startGroupOwner()`. That method calls `setSsidPostfix()` then `startGo(networkId)` → `WifiP2pManagerJb.startGo` → `WifiP2pExtManager.createGroup(channel, listener)`. The group-create failure retry path `handleGroupCreateFailure` also calls `startGroupOwner()`. Startup automatically creates a P2P Group Owner.
4. There is no entry point for **joining an existing Wi-Fi network / selecting a network / becoming an AP client**. The full DEX contains no calls to `WifiManager.addNetwork`, `startScan`, `getScanResults`, or `WifiConfiguration`. WPS PBC/PIN is entered only from `NwWaitingState.handleProvisioningRequest` (`Provisioning Request: WPS PUSH BUTTON/PIN`) and leads to `ID_WPS_PBC` / `ID_WPS_PIN`; this is the GO accepting a peer into the group. `startWpsPbc/Pin` calls `WifiP2pExtManager.connect`. There is no separate UI button for creating the GO; the lifecycle plus broadcast chain triggers it automatically.
5. String-only evidence: `DIRECT-`, `createGroup`, and `startGroupOwner` are present. `com.sony.wifi.*` are vendor system classes outside this APK, so their internal behavior cannot be determined from the APK alone.

Conclusion: the user's observation is correct. Version 4.30 force-restarts Wi-Fi on launch and automatically creates a P2P Group Owner; no UI path was found that makes the camera an STA client of an existing AP. It remains unknown whether the vendor-private `createGroup` reuses or preserves an existing connection; that requires firmware-side evidence.
