> English version: [`firmware-wifi-settings-review.md`](firmware-wifi-settings-review.md) · [Español](firmware-wifi-settings-review_es.md)

# a6000 3.21 固件 Wi‑Fi 复核

以下固件证据根目录：`D:/Project/SonyCamera/ufu_analysis/unpacked/firmware.tar_unpacked/0700_part_image/dev/nflasha16_unpacked_unpacked/`。

- **可加入普通 AP**：`app/WifiSettings.odex` 含 `ApSearchListActivity$Scanner`、`ApManualSettingActivity`、`InputPasswordActivity`、`ConnectingActivity`，以及 `startScanActive`、`getScanResults`、`addNetwork`、`enableNetwork`、`reconnect`；`app/WifiSettings.apk` 含 AP 搜索、手动设置和密码输入布局。静态证据支持由系统设置配置并连接 AP，无须相机 APK 重做扫描或 SSID 输入；未实机验证菜单入口及兼容性。
- **系统层依据**：`bin/wlan_tool:12-14,34,97-110,215-233` 默认 STA/BSS 为 `ath0`、P2P 为 `ath1`，同载两接口；`:366-400` 按接口运行 `/system/bin/dhcpcd -B`，并以同一 supplicant 分别读取 `/data/misc/wifi/wpa_supplicant.conf` 和 `wpa_supplicant_p2p.conf`。`etc/wifi/wpa_supplicant.conf:1-5` 是固件配置文件，含 `update_config=1`、`ap_scan=1`；不能据此断言其与运行时文件的复制关系。
- **边界**：双接口及共享系统无线栈为沿用现有连接提供依据，但不证明 Smart Remote 启动后连接仍在；`bin/wlan_tool:270-284` 卸载驱动会影响连接。是否断开须由主代理检查 APK 状态机并实机验证。
