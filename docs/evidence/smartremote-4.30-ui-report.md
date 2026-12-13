# Smart Remote 4.30 UI report

Chinese version: [`smartremote-4.30-ui-report_zh.md`](smartremote-4.30-ui-report_zh.md)

This is the compact evidence copy of the original UI/entry-point investigation. The main English report is [`../camera-patches/smartremote-4.30-ui-analysis.md`](../camera-patches/smartremote-4.30-ui-analysis.md).

Target: `SmartRemote-a6000-original-v4.30.apk`, unmodified. Manifest: launcher `SRCtrl` (`singleInstance`); root state `APP_SRCTRL=SRCtrlRootState` created by `Factory$RootStateFactory.init`.

Findings:

1. `SRCtrlRootState.onResume()` registers Wi-Fi, P2P-direct, and group-create broadcasts. It restarts Wi-Fi through `WifiManager.setWifiEnabled(false/true)` and posts a delayed re-enable when the disabled state arrives.
2. `handleWifiStateChanged(3)` calls `IWifiP2pManager.setDirectEnabled(true)`.
3. `handleDirectStateChanged` reaches `startGroupOwner()`, which calls `setSsidPostfix()` and `startGo()`; the lower layer is `WifiP2pExtManager.createGroup(...)` or `DirectManager.startGo(...)`. Failure retry also calls `startGroupOwner()`.
4. No DEX calls to `WifiManager.addNetwork`, `startScan`, `getScanResults`, or `WifiConfiguration` were found. WPS PBC/PIN is reached from peer provisioning requests and belongs to the P2P GO side, not infrastructure AP provisioning.
5. Vendor classes under `com.sony.wifi.*` are outside the APK; their internal behavior is not established by this evidence.

Conclusion: version 4.30 force-restarts Wi-Fi on launch and automatically creates a P2P Group Owner. No camera-side UI entry point was found for joining an existing AP as an STA client.
