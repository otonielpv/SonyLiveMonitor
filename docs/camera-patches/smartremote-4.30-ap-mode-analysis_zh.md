> English version: [`smartremote-4.30-ap-mode-analysis.md`](smartremote-4.30-ap-mode-analysis.md) · [Español](smartremote-4.30-ap-mode-analysis_es.md)

# Smart Remote 4.30 AP/STA 模式分析报告（会话结论汇总）

> 范围：仅对本地已存在的固件解包产物、两个相机 APK、DEX/二进制解析输出和手机端源码做静态分析；未连接相机、未刷机、未修改源码、未提交 git。
> 目的：把本会话关于“4.30 能否保持在第三方 AP（STA/基础设施网络）”的结论、证据与未验证边界固化到一份中文总报告。

## 0. 证据等级与主要产物

### 0.1 证据等级

| 等级 | 含义 | 允许的表述 |
|---|---|---|
| **L1 直接静态实证** | 字节级/指令级/manifest/config.yaml/文件哈希/逐项 diff 可直接复算，不依赖运行时假设 | “已证明字节码中存在/不存在该调用”“文件值为 X” |
| **L2 静态派生结论** | L1 证据 + Android/Java 平台语义或明确的状态机推导；未做实机 logcat/抓包 | “按该调用链会触发/断开”“静态上不能保持” |
| **L3 跨版本/跨产物对照** | 来自 2.11 固件、4.30 APK、手机端源码等不同版本产物的对照证据 | “固件侧曾有该能力；4.30 APK 未见对应路径” |
| **L4 设计建议/待验证推断** | 改造方案、实机预期，尚无实现或实测 | “需要新增/建议/待验证” |

### 0.2 主要证据文件

| 类型 | 路径 |
|---|---|
| 固件解包说明 | `D:\Project\SonyCamera\SonyLiveMonitor-git\docs\evidence\firmware-a6000-3.21-ufu-analysis.txt` |
| 固件配置 | `D:\Project\SonyCamera\ufu_analysis\unpacked\config.yaml` |
| 4.30 UI/入口分析 | `D:\Project\SonyCamera\SonyLiveMonitor-git\docs\camera-patches\smartremote-4.30-ui-analysis.md`、`D:\Project\SonyCamera\analysis_430\ui\report_ui_430.md` |
| 4.30 调用图 | `D:\Project\SonyCamera\analysis_430\callgraph\detail.txt`、`comparison.txt`、`original_edges.txt`、`patched_edges.txt`、`original.dex`、`patched.dex` |
| 4.30 网络栈反汇编 | `D:\Project\SonyCamera\SonyLiveMonitor-git\docs\evidence\smartremote-4.30-netstack-inspect.txt`、`D:\Project\SonyCamera\analysis_430\netstack\inspect_dex.out` |
| APK | `D:\Project\SonyCamera\SonyLiveMonitor-git\camera-patches\SmartRemote-a6000-original-v4.30.apk`、`SonyLiveMonitor-a6000-avcontent.apk` |
| 手机端改写逻辑 | `D:\Project\SonyCamera\SonyLiveMonitor-git\android\app\src\main\java\com\otoniel\sonylivemonitor\CameraHostRewriter.kt`、`SonyCamera.kt`、`D:\Project\SonyCamera\SonyLiveMonitor-git\ios\SonyLiveMonitor\SonyCamera.swift` |

复核哈希（L1）：

| 产物 | SHA-256 |
|---|---|
| `FirmwareData_ILCE6000V321.dat` | `29aef21ab9b5c2e98388974ac9749c2cbfb1815273b444e62f2e41398aa8892f`（解包前后一致，见固件说明） |
| 原版 4.30 APK | `882542cb953404e823558578534b67364e1980b414002d1a0278d8223c23df4a` |
| 补丁 APK | `6bac7525942b71bc5bfa5eff1c66b8f0cb95df8f242d5eaf0b475fca7e48025f` |
| 原版 `classes.dex` | `c32ae436f0a7a12feea43ed8f189cc6188790ee1ce6e0a60294b2433013a71eb` |
| 补丁 `classes.dex` | `824b6f8044aabaf2a0ba96a6072ba3136131ee7ec439b57016ad2c3fdc0fed55` |

---

## 1. 固件基线：3.21 已解包；Smart Remote 2.11 ≠ 项目 APK 4.30

| 结论 | 证据 | 等级 |
|---|---|---|
| ILCE-6000 固件 3.21 的 UFU/`.dat` 已用公开 `fwtool.py` 解包，未刷机、源文件哈希未变 | 固件说明第 1–16 行记录命令：`python ufu_analysis/fwtool.py/fwtool.py unpack -f firmware/FirmwareData_ILCE6000V321.dat -o ufu_analysis/unpacked`；FDAT 由 `fwtool.py` 解密，`CXD90014` 双 AES-ECB | L1 |
| `config.yaml` 显示 `version: '3.21'`、`model: 0x41030035`、`crypterName: CXD90014`、`region: 0`，解密后 FDAT 头为 `UDTRFIRM` | `D:\Project\SonyCamera\ufu_analysis\unpacked\config.yaml` 第 2、30、32 行及固件说明第 22–29 行 | L1 |
| 解包出的 `nflasha15` 中 `SmartRemote.apk/.odex` 为 `com.sony.imaging.app.srctrl`、versionName **2.11** | 固件说明第 39–46、94–96 行 | L1/L3 |
| 项目内 `SmartRemote-a6000-original-v4.30.apk` 与补丁 APK 均声明 versionName **4.30**；原版包名为 `com.sony.imaging.app.srctrl` | 两个 APK 的 `AndroidManifest.xml` 解析结果：`versionName=4.30` | L1 |
| 因此 3.21 固件内置 2.11，与项目 4.30 APK 是不同产物；不能把 2.11 的 STA/WPS 能力直接当成 4.30 的 UI 能力 | 版本元数据对照 | L3 |

补充说明：固件 2.11 侧确实存在基础设施 STA/WPS 路径（`wlan_tool load`、`dhcpcd -B ath0`、`wpa_supplicant.conf` 的 WPS enrollee 配置、`NwWps*` 状态机），但该证据只证明 **2.11 固件/app 组合**，不证明 4.30 APK 仍保留入口。固件说明第 70–92 行；等级 L3。

---

## 2. 4.30 原版启动链路：重启 Wi‑Fi 并自动建 P2P GO

调用链（原版 4.30，DEX 调用图/字节码，L1）：

1. `SRCtrlRootState.onResume()`
   - 注册 `WIFI_STATE_CHANGED`、`DIRECT_STATE_CHANGED`、`GROUP_CREATE_*` 等广播（detail.txt:371–454）。
   - `getWifiState()` 非 `DISABLED` 时打印 `Disable Wi-Fi for initialization` 并调用 `WifiManager.setWifiEnabled(false)`（detail.txt:455–465）；已 `DISABLED` 时打印 `Clean start Wi-Fi` 并 `setWifiEnabled(true)`（detail.txt:499–504）；`WIFI_STATE_DISABLED` 分支还会 `postDelayed(delayedWifiEnabler)` 再次置 true（UI 分析第 6 点）。
2. `handleWifiStateChanged(int)` 在 `WIFI_STATE_ENABLED` 分支调用 `IWifiP2pManager.setDirectEnabled(true)`（detail.txt:176–202；netstack-inspect.txt:1690）。
3. `handleDirectStateChanged(int,int)` 的 enabling 分支进入 `startGroupOwner()`（detail.txt:89–112、152），失败重试 `handleGroupCreateFailure()` 也调用 `startGroupOwner()`（detail.txt:154–173）。
4. `startGroupOwner()` 设置 SSID postfix，并按持久化配置或默认参数调用 `IWifiP2pManager.startGo(...)`（detail.txt:267–368）。
5. `WifiP2pManagerJb.startGo()` → `WifiP2pExtManager.createGroup(channel, listener)`（netstack-inspect.txt:753–762）；`WifiP2pManagerGb.startGo()` → `DirectManager.startGo(...)`（detail.txt:53–88、callgraph comparison）。

结论：

| 结论 | 等级 |
|---|---|
| 4.30 原版在 `onResume()` 阶段就先关 Wi‑Fi、再重新打开 Wi‑Fi，并走 P2P GO 建组链，静态调用边完整闭合 | L1 |
| Android `WifiManager.setWifiEnabled(false)` 会拆除既有 STA 关联；因此启动 4.30 会中断已有第三方 AP 连接 | L2（平台语义推导；未抓实机 logcat） |
| 补丁 APK 的上述 9 个关键方法归一化后与原版完全一致，补丁未改变这条启动链 | L1（`smartremote-4.30-callgraph-comparison.txt:1–9`） |

---

## 3. 4.30 没有“加入现有 AP/选择 SSID”路径；WPS 不是基础设施配网

| 结论 | 证据 | 等级 |
|---|---|---|
| 全 DEX 调用图未出现 `WifiManager.addNetwork`、`startScan`、`getScanResults`、`WifiConfiguration` 等 STA 扫网/配置/连接调用 | `analysis_430\callgraph\original_edges.txt` 检索无匹配；UI 分析第 4 点 | L1 |
| 未见“选择 SSID/加入网络/AP 客户端”布局入口；Manifest launcher 为 `SRCtrl`，根状态为 `SRCtrlRootState` | UI 分析第 3–4 点；Manifest 解析 | L1 |
| WPS PBC/PIN 由对端 provisioning request 触发，进入 `NwWpsPbc*`/`NwWpsPin*` 状态；底层调用 `WifiP2pManagerFactory.IWifiP2pManager.startWpsPbc/startWpsPin` → `WifiP2pExtManager.connect(..., WifiP2pConfig, ...)`（JB）或 `DirectManager.startWpsPbc/startWpsPin`（GB） | `original_edges.txt:53707、53719、54242、54252、54272、54367、54593`；UI 分析第 4 点 | L1 |
| 因而 4.30 中的 WPS 是 **P2P GO 接受对端 WPS 入组/连接**，不是相机作为 STA 加入第三方基础设施 AP 的配网入口 | 上述调用均落在 `wifiWrapper`/`WifiP2pExtManager`/`DirectManager` 侧，而非 `WifiManager` STA API | L2 |

重要区分：固件 2.11 侧存在 STA/WPS 能力，但项目 4.30 APK 侧未发现对应 UI/调用路径。两者不可混为一谈（L3）。

---

## 4. avContent 补丁的实质与边界

### 4.1 补丁内容

| 项目 | 结论 | 证据 | 等级 |
|---|---|---|---|
| `PfBugAvailability.encodeAtPlay()` | 从条件判断改为**常量返回**。补丁 APK 实际字节码为 `12 00 0f 00`，即 `const/4 v0, #0; return v0`，**恒假**，不是恒真 | 原版/补丁 `encodeAtPlay()` 原始 insns 对比；原版为 21 code units，补丁为 2 code units | L1 |
| `OrbAndroidServiceEx.onBind()` | 未改。归一化后 180/180 条指令一致；分支仍是 `sget-boolean encodeAtPlay; if-nez → skip; add /sony/avContent` | netstack-inspect.txt:856–876；本次归一化 diff = 0 | L1 |
| 为什么“恒假”反而启用 avContent | `if-nez` 为真时跳到 abs 48（跳过 avContent 注册）；常量 0 使其落入 `add("/sony/avContent", SRCtrlAvContentServlet)` 路径 | netstack-inspect.txt:870–876 | L1/L2 |
| 模型列表 | `ModelInfo$1.<init>()` 原版 add `ILCE-7, ILCE-7R, ILCE-5000, ILCE-6000`；补丁只剩 `ILCE-7R, ILCE-5000`，即 `ILCE-6000`、`ILCE-7` 从 `movieRecNotSupportedModelName` 删除 | DEX 指令逐项对比；`ModelInfo.<clinit>()` 将 `ModelInfo$1` 赋给 `movieRecNotSupportedModelName` | L1 |
| 包名/版本 | Manifest `package` 从 `com.sony.imaging.app.srctrl` 改为 `mod.sony.imaging.app.srctrl`；`versionName` 仍为 `4.30`。注意 DEX 内部类名仍为 `Lcom/sony/...`，这是 manifest 层重命名 | 原版/补丁 Manifest 解析；DEX class prefix 统计 | L1 |
| assets/模板/so | 逐 ZIP entry 哈希比较：`assets/*` 与 `lib/*` 全部一致；`scalarwebapi_template_dd.xml`、`scalarwebapi_noAvContent_template_dd.xml` 未变。**未改仅限这些类别**：`resources.arsc`、部分 `res/drawable-*/*.png`、签名文件发生变化 | APK 逐 entry SHA-256 diff：81 项变化，其中 `assets changed=[]`、`lib changed=[]` | L1 |
| Network 初始化是否被补丁改变 | 否。选取 `SRCtrlRootState`、`network/wifiWrapper`、`network/dd`、`webapi/service/OrbAndroidServiceEx`、`ssdpdevice`、`ServerBuilder`、`HttpServerJni` 等共 360 个相关方法，归一化后语义 diff = 0 | 本次 DEX 归一化比较；另见 callgraph comparison 9 个关键方法一致 | L1 |

### 4.2 术语校准

会话中若把该改动记作“`encodeAtPlay()` 改为恒真”，应区分两种口径：

- **功能口径**：avContent 可用性被强制打开，可称“恒可用”。
- **字段/字节码口径**：`PfBugAvailability.encodeAtPlay:Z` 的实际值是常量 **0/假**；由于 `onBind()` 使用“非零则跳过”的反向分支，恒假才使 avContent 注册分支生效。

后续修改或回归测试必须以字段口径为准，避免把布尔极性写反。

---

## 5. 网络服务与发现

| 结论 | 证据 | 等级 |
|---|---|---|
| `OrbAndroidServiceEx.onBind()` 注册 `/sony/camera`、`/sony/avContent`（补丁恒生效）、`/liveview/liveviewstream`，另有 `/sony/index.html`、`/postview`、`/continuous`、`/sony/accessControl` 等 | netstack-inspect.txt:856–937，尤其 867、874、920 行 | L1 |
| `ServerBuilder.<init>(int)` 把 Java 字段 `host` 默认设为字符串 `0.0.0.0`；`build()` 传入 `HttpServerJni`，`open()` 调 `jniCreate(mPort, mHost, mBacklog)` 与 `jniOpen(...)` | netstack-inspect.txt:1430–1459、1494–1516 | L1 |
| “native 实际 bind 到所有接口”未验证：APK 内只有 JNI 调用边，未见 native 实现本体；本报告不把 Java 默认值外推为运行时监听结果 | JNI 方法边界止于 `com.sony.mexi.server.jni.HttpServerJni` | L3/L4 |
| 描述 XML 模板把 `av:X_ScalarWebAPI_ActionList_URL` 写死为 `http://192.168.122.1:8080/sony` | `_camera_patch_extract\assets\scalarwebapi_template_dd.xml` 第 35、40、45、50 行；`noAvContent` 模板同值 | L1 |
| SSDP 进程侧并非硬编码该 IP：`SsdpDevice.getIpAddress()` 枚举网卡取 IPv4，排除 `127.0.0.1`/`0.0.0.0` | netstack-inspect.txt:20–68 | L1 |
| Android/iOS 手机端会在发现到 legacy host 且拿到真实 camera IP 时改写 URL（仅替换 host，保留 scheme/port/path/query/fragment） | `CameraHostRewriter.kt:8–15、31–59`；`SonyCamera.kt:194–204`；`SonyCamera.swift:206–235` | L1/L2 |
| Python 桌面端 `sony_camera.py:_endpoint_from_description()` 仅提取声明 URL 并追加 `/camera`，未见同类 rewrite | `sony_camera.py:60–72` | L1 |

含义：即便相机在第三方 AP 上拿到 DHCP 地址，描述 XML 仍可能宣告 `192.168.122.1`；手机端靠 rewrite 修正，但这不是 4.30 自身具备 STA 配网能力。

---

## 6. 总结论与改造方向

### 6.1 当前结论

1. **现有 avContent 补丁不能保持第三方 AP。** 它没有触碰 `onResume()` 的 Wi‑Fi 重启，也没有绕过 `setDirectEnabled(true)` → `startGroupOwner()` → `createGroup/startGo` 的 P2P GO 启动链；DEX 归一化比较证明这些逻辑与原版一致。（L1 + L2）
2. 4.30 原版/补丁均未提供“加入现有 AP / 选择 SSID / AP 客户端”UI 或调用路径；WPS 属于 P2P 侧能力。（L1/L2）
3. 固件 3.21 的 2.11 应用历史上具备 STA/WPS 基础设施模式，但那是不同版本产物，不能视为 4.30 现有能力。（L3）
4. 补丁只解决 avContent 暴露与两个机型 movie-rec 限制；网络初始化、P2P 启动、描述模板 IP 宣告均未改造。（L1）

### 6.2 需要新增的模式选择（L4，待实机验证）

建议把启动行为拆成两种显式模式：

- **P2P_GO 模式（维持现状）**：保留 `setWifiEnabled(false/true)` 初始化、P2P GO 建组、`192.168.122.1` 默认地址语义。
- **INFRA_STA 模式（新增）**：
  1. 跳过 `SRCtrlRootState.onResume()` 中的 `setWifiEnabled(false)` 与延时 `setWifiEnabled(true)`，不要重启 Wi‑Fi；
  2. 跳过 `handleWifiStateChanged` 的 `setDirectEnabled(true)`，并在 `handleDirectStateChanged`/`handleGroupCreateFailure` 中不进入 `startGroupOwner()`；
  3. 不调用 `WifiP2pManagerJb.createGroup` / `DirectManager.startGo`，也不进入 GO-only 的 `STA_CONNECTED/STA_DISCONNECTED` 处理假设；
  4. 复用系统 Wi‑Fi 设置已保存的连接（固件侧 `wpa_supplicant.conf`、`dhcpcd -B ath0` 与既有连接状态），由系统 DHCP 获取地址后再启动 `OrbAndroidServiceEx`/SSDP；
  5. 保留手机端 `CameraHostRewriter` 的 legacy-host 改写；如需相机端自洽，应同步改写描述模板中的 `192.168.122.1`；
  6. 必须实机验证 `HttpServerJni` native bind、SSDP 选接口、STA 地址变更后的 liveview/avContent 可达性。

### 6.3 验收检查点（L4）

- 相机先连接第三方 AP 并拿到非 `192.168.122.x` 地址，再启动改造版 App；AP 关联未断开。
- 无 `DIRECT-*` 组建立；`createGroup/startGo` 无调用日志。
- SSDP 宣告的 ActionList URL 指向真实 DHCP 地址，或手机端 rewrite 后指向该地址。
- `/sony/camera`、`/sony/avContent`、`/liveview/liveviewstream` 在 STA 地址上可达；native bind 与防火墙/多网卡选择无歧义。
- 切回 P2P_GO 模式后，原有 `192.168.122.1` 流程无回归。

---

## 7. 未验证事项清单

| 项目 | 状态 |
|---|---|
| 真机 logcat / Wi‑Fi 事件时序 | 未做；本报告为静态结论 |
| `HttpServerJni` native bind 是否真的监听 `0.0.0.0` | 未做；仅 Java 默认值已证 |
| 固件/系统侧 `com.sony.wifi.direct.DirectManager`、`WifiP2pExtManager` 内部实现 | APK 外，未反编译系统类 |
| INFRA_STA 模式在 3.21 固件 + 4.30 APK 组合上的兼容性 | 未实现、未实测，属 L4 建议 |
| 4.30 APK 与固件内置 2.11 的来源/升级关系 | 未在本会话中查清；仅确认二者版本不同 |
