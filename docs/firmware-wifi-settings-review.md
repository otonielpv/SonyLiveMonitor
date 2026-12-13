# a6000 3.21 firmware Wi-Fi review

Chinese version: [`firmware-wifi-settings-review_zh.md`](firmware-wifi-settings-review_zh.md) · [Español](firmware-wifi-settings-review_es.md)

Firmware evidence root used for this review:

`D:/Project/SonyCamera/ufu_analysis/unpacked/firmware.tar_unpacked/0700_part_image/dev/nflasha16_unpacked_unpacked/`

- **The camera can join a normal AP.** `app/WifiSettings.odex` contains `ApSearchListActivity$Scanner`, `ApManualSettingActivity`, `InputPasswordActivity`, `ConnectingActivity`, and the methods `startScanActive`, `getScanResults`, `addNetwork`, `enableNetwork`, and `reconnect`. `app/WifiSettings.apk` contains layouts for AP search, manual setup, and password entry. This is static evidence that the system settings can configure and connect to an AP; the camera app does not need to reimplement scanning or SSID entry. Menu entry and compatibility were not verified on hardware.
- **System-level basis.** `bin/wlan_tool:12-14,34,97-110,215-233` uses `ath0` for STA/BSS and `ath1` for P2P, and loads both interfaces together. Lines `366-400` run `/system/bin/dhcpcd -B` per interface and read `/data/misc/wifi/wpa_supplicant.conf` and `wpa_supplicant_p2p.conf` through the same supplicant. `etc/wifi/wpa_supplicant.conf:1-5` is a firmware configuration file containing `update_config=1` and `ap_scan=1`; it does not by itself prove how the runtime file is produced.
- **Boundary.** Dual interfaces and a shared system wireless stack support the idea of reusing an existing connection, but they do not prove that the connection survives Smart Remote startup. `bin/wlan_tool:270-284` shows that unloading the driver affects connectivity. Whether the connection is dropped must be determined from APK state-machine analysis and hardware testing.
