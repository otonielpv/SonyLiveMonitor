# Sony a6000（ILCE-6000）固件 3.21 —— 逆向工程报告

English version: [firmware-a6000-3.21-analysis.md](firmware-a6000-3.21-analysis.md) · [Español](firmware-a6000-3.21-analysis_es.md)

> 范围：仅对官方固件更新文件做静态分析。源 `.dat` 已验证（前后 SHA-256 一致），未连接相机、未刷机、未修改任何固件文件。
> 证据文件：[`../evidence/firmware-a6000-3.21-ufu-analysis.txt`](../evidence/firmware-a6000-3.21-ufu-analysis.txt)
> （工作笔记）。方法论：[`firmware-analysis-methodology_zh.md`](firmware-analysis-methodology_zh.md)。

目标：`FirmwareData_ILCE6000V321.dat`，212,988,056 字节，
SHA-256 `29aef21ab9b5c2e98388974ac9749c2cbfb1815273b444e62f2e41398aa8892f`。

## 1. 更新容器（.dat / UFU）

更新文件是一个 UFU 容器，开头为 8 字节魔数
`\x89UFU\r\n\x1a\n`，其后是带大端序尺寸和 4 字节类型的分块：`DATV`、`PROV`、`UDID`、`FDAT`、`DEND`。

- `FDAT` 承载加密的固件镜像。
- `DEND` 持有载荷的 CRC-32，解析器会对其进行校验。

## 2. 解密

解包得到的 `ufu_analysis/unpacked/config.yaml`：

| 字段 | 值 | 含义 |
|---|---|---|
| `dat.crypterName` | `CXD90014` | 第二代加密器 = 双重 AES-ECB（`constants.key_aes` + `key_cxd90014`）|
| `dat.isLens` | `false` | 机身固件，不是镜头固件 |
| `fdat.model` | `0x41030035` | ILCE-6000（与 `fwtool` 的 `devices.yml` 一致）|
| `fdat.region` | `0` | |
| `fdat.version` | `3.21` | |

解密后，FDAT 头部偏移 0 处为 `UDTRFIRM` + 校验和 +
`0100` —— 这是预期的魔数/版本，证明密钥选择正确。

## 3. 解包后的布局

解包产生 `firmware.fdat`、`firmware.tar`、`updater.img`（cramfs）
和 `firmware.tar_unpacked/`（1.2 GB，1388 个文件）。感兴趣的分区镜像位于 `0700_part_image/dev/` 下：

| 镜像 | 内容 |
|---|---|
| `nflasha3` | 内核：`vmlinux.bin`、`av-cam.bin`、initrd |
| `nflasha5` | 原始分区，无容器 |
| `nflasha7` | Sony Linux 根文件系统 / initrd 工具：busybox、dnsmasq、iptables；空的 `mnt/sdcard` |
| `nflasha15` | 主 Linux/RTOS 根文件系统（cramfs + squashfs）：`wpa_supplicant`、`wpa_cli`、`orb-server`、`libNetService.so`、`libWlanAdjust.so`、`lib/netconf/*.conf` |
| `nflasha16` | Android 2.3.7 系统分区（"ScalarA"，电路板 `diadem`）|

## 4. Android 子系统（nflasha16）

来自 `build.prop` 和 `etc/permissions/platform.xml`：

- Android 2.3.7，`ro.build.version.sdk=10`，机型 `ScalarA`，设备 `dslr-diadem`。
- `dalvik.vm.heapsize=24m`；anr 跟踪位于 `/data/anr/traces.txt`。
- `init.rc` 设置 `EXTERNAL_STORAGE=/mnt/sdcard`，以 `0000 system system` 创建它，
  并软链接 `/sdcard`；固件树中**不包含** `vold.fstab` /
  `dev_mount`（存储不由 vold 挂载管理）。
- `platform.xml` 将 `WRITE_EXTERNAL_STORAGE` 映射到 gid `sdcard_rw`，在 API 10 上于安装时授予
  —— 这就是应用能直接写入 SD 卡的原因。

在 `app/` 中找到的相机内置应用：

| APK | 包名 | 作用 |
|---|---|---|
| `SmartRemote.apk`（+`.odex`）| `com.sony.imaging.app.srctrl`，versionName **2.11** | 补丁线所替换的 Smart Remote 应用（本仓库捆绑并修补的是原厂 **4.30**；两者网络机制相同）|
| `ScalarAHotspot.apk` | `com.sony.scalar.app.hotspot` | 相机端热点状态界面（SSID/密码显示、WebView 状态）。仅显示 —— 群组组建与 DHCP 由 `wlan_tool`/`wpa_supplicant`/`dnsmasq` 创建 |
| `WifiSettings.apk` / `.odex` | | 原生 Wi-Fi 设置：`ApSearchListActivity$Scanner`、`ApManualSettingActivity`、`InputPasswordActivity`、`ConnectingActivity`，并含 `startScanActive`、`getScanResults`、`addNetwork`、`enableNetwork`、`reconnect` |
| `ScalarWebAPIDdService.apk` | | 系统 SSDP/UPnP 设备描述响应器（`urn:schemas-sony-com:service:ScalarWebAPI:1`、`X_ScalarWebAPI_ActionList_URL`）；AIDL `com.sony.scalar.lib.webapiddservice.IDdService` |

## 5. Wi-Fi 架构 —— 相机网络实际如何工作

`wlan_tool`（分析见 [`../evidence/wlan-tool-embedded-script.txt`](../evidence/wlan-tool-embedded-script.txt)）
驱动同一无线协议栈的两个接口：

- **`ath0`** —— STA/BSS（客户端）接口。
- **`ath1`** —— P2P 接口。

### A. Wi-Fi Direct / P2P 群组所有者（原厂 "DIRECT-xxxx" 模式）

- `wlan_tool loadp2p` 以 insmod 方式加载 `ar6000.ko targetconf=mobile` 并同时启动两个
  supplicant：`wpa_supplicant -Dnl80211 -i ath1 -c wpa_supplicant_p2p.conf`
  `-N -Dnl80211 -i ath0 -c wpa_supplicant.conf`。
- `lib/netconf/p2p.conf`：`p2p_go_intent=10`（始终为群组所有者）、
  `max_num_sta=1`、`p2p_ssid_postfix=-WCM`、动态信道。
- DHCP 由 **ath1 上的 dnsmasq** 提供：服务器 `192.168.122.1`，地址池
  `192.168.122.100-200`，租期 86400 秒 —— 熟知的
  `192.168.122.1` 相机地址即源于此。
- SSID/PSK 由原生代码生成：`libWlanAdjust.so` 导出
  `wlanGenerateFixedPsk32BHex` / `NsMiscGenerateFixedPsk32BHex`、`m_fixed_ssid`、
  `m_fixed_psk`、`WLAN_SET_FIXED_SSID/PSK`；SSID 前缀字面量为 `"DIRECT-"`，
  UUID 经 `makeUUID_MAC_48` 由 MAC 派生 → `DIRECT-<postfix>:ILCE-6000`，
  并使用固定的 32 位十六进制 PSK。
- SmartRemote odex 通过 `com.sony.wifi.direct.DirectManager` 驱动群组
  （`startGroupOwner`、`removeGroup`、`getMySsid/setSsidPostfix`、
  `getStationList`、`handleStationConnected`）。
- JSON-RPC/Web 协议栈：`orb-server`（`WebApiLauncher.sh`，端口 10000）加上
  Android orb HTTP 服务器，位于 `http://192.168.122.1:8080`，提供
  `/sony/camera` 和 `/sony/avContent`。

### B. 基础设施 / STA（相机作为已有 AP 的客户端）

- `wlan_tool load`（MODE_WLAN insmod，`devmode=sta`）+ `wpa_supplicant` 在 `ath0` 上启动 STA 侧，
  配置文件为 `/data/misc/wifi/wpa_supplicant.conf`。
- `wlan_tool dhcpcd` 运行 `/system/bin/dhcpcd -B ath0` —— 相机从路由器获得普通 DHCP 租约，
  而非 `192.168.122.1`。
- 固件 `etc/wifi/wpa_supplicant.conf` 是一个 WPS 入网（enrollee）配置
  （`ap_scan=1`、`update_config=1`、`wps_cred_processing=2`、
  `config_methods=physical_display virtual_push_button`）。
- 固件 SmartRemote 状态机包含完整的 WPS 入网路径
  （`NwWpsPbcState`、`NwWpsPinInputState`、`NwWpsRegisteringState`、
  `startWpsPbc`、`startWpsPin`、`handleProvisioningRequest`、……）—— 相机
  可通过 WPS PBC/PIN 作为普通站点加入已有 AP。
- 加入后，地址即路由器分配的租约；发现基于 SSDP：
  `ScalarWebAPIDdService` 在其设备描述（`share/network/dlna/ScalarWebApiDesc.xml`）中发布
  `X_ScalarWebAPI_ActionList_URL` —— 正是 SonyLiveMonitor 的 SSDP 发现所消费的内容。

## 6. 补丁线采用的结论

1. **一套无线协议栈，两种角色。** STA 与 P2P 是同一
   `wpa_supplicant` + `wlan_tool` 系统的两种模式，并非独立的硬件路径。相机端
   应用无需重新实现扫描或入网 ——
   `WifiSettings.odex`（以及系统对已保存配置的自动重连）
   已经完成这些工作；应用只需 (a) 不在启动时拆除连接，且
   (b) 在 STA 接口上启动其 SSDP/WebAPI 服务。
2. **原厂 4.30 应用会强制重启 Wi-Fi**，并在启动时自动创建
   P2P GO（见 [`../camera-patches/smartremote-4.30-ui-analysis.md`](../camera-patches/smartremote-4.30-ui-analysis.md)），
   这正是双模式补丁要拦截 `onResume`、`handleWifiStateChanged`、
   `handleDirectStateChanged` 等方法的原因。
3. **加入后，DHCP 来自路由器**，因此描述 XML 中通告的旧
   `192.168.122.1` 主机地址必须在手机端改写（`CameraHostRewriter`，见
   [`../app/ap-infrastructure-mode.md`](../app/ap-infrastructure-mode.md)）。
4. **WPS 凭据会持久保存**（`update_config=1`），这就是实际用法的由来：
   先在相机 Wi-Fi 设置中加入路由器一次，再启动
   补丁版应用并选择 STA —— 系统会重连到已保存的配置。

## 7. 证据索引

| 产物 | 位置 |
|---|---|
| 解包工作笔记 | [`../evidence/firmware-a6000-3.21-ufu-analysis.txt`](../evidence/firmware-a6000-3.21-ufu-analysis.txt) |
| 固件配置（机型/加密器）| [`../evidence/firmware-config.yaml`](../evidence/firmware-config.yaml) |
| `wlan_tool` 内嵌脚本 | [`../evidence/wlan-tool-embedded-script.txt`](../evidence/wlan-tool-embedded-script.txt) |
| 固件 SmartRemote 2.11 清单 | [`../evidence/firmware-smartremote-2.11-AndroidManifest.xml`](../evidence/firmware-smartremote-2.11-AndroidManifest.xml) |
| ScalarAHotspot 清单 | [`../evidence/firmware-scalara-hotspot-AndroidManifest.xml`](../evidence/firmware-scalara-hotspot-AndroidManifest.xml) |
| Wi-Fi 设置复核（加入 AP 能力）| [`firmware-wifi-settings-review_zh.md`](firmware-wifi-settings-review_zh.md) |
| 固件 2.11 / APK 4.30 对照比较 | [`../camera-patches/smartremote-4.30-ap-mode-analysis.md`](../camera-patches/smartremote-4.30-ap-mode-analysis.md) |
| 系统 DD 服务参考反编译 | [`../reference-apps/`](../reference-apps/) |

213 MB 的固件载荷、解密后的镜像和 1.2 GB 的解包树保留在
仓库之外，可按所记录的命令重新生成（见方法论文档）。
