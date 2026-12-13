> English version: [`smartremote-4.30-ui-analysis.md`](smartremote-4.30-ui-analysis.md) · [Español](smartremote-4.30-ui-analysis_es.md)

# Smart Remote 4.30 UI/入口静态分析

目标：D:\Project\SonyCamera\SonyLiveMonitor\camera-patches\SmartRemote-a6000-original-v4.30.apk（未修改原文件）。解包与纯 Python DEX 解析脚本在 D:\Project\SonyCamera\analysis_430\ui\。Manifest：LAUNCHER=SRCtrl（singleInstance）；根状态 APP_SRCTRL=SRCtrlRootState（Factory$RootStateFactory.init）。

关键证据（均已证明调用，字节码定位）：
1. SRCtrlRootState.onResume()：注册 WIFI_STATE_CHANGED/DIRECT_STATE_CHANGED/GROUP_CREATE_*；Wi-Fi 非 DISABLED 时打印 "Disable Wi-Fi for initialization" 并 WifiManager.setWifiEnabled(false)；DISABLED 时 "Clean start Wi-Fi" setWifiEnabled(true)；WIFI_STATE_DISABLED 分支 "Restarting Wi-Fi"→postDelayed(SRCtrlRootState$1)，$1.run() 再调 setWifiEnabled(true)。启动即重启 Wi-Fi，必断既有连接。
2. handleWifiStateChanged(I)：state=3(ENABLED)→IWifiP2pManager.setDirectEnabled(true)（WifiP2pManagerJb→WifiP2pExtManager.setDirectEnabled）。
3. handleDirectStateChanged(I,I)：packed-switch state=3(ENABLED)→startGroupOwner()；后者 setSsidPostfix()+startGo(networkId)→WifiP2pManagerJb.startGo→WifiP2pExtManager.createGroup(channel,listener)。失败重试 handleGroupCreateFailure 也调 startGroupOwner。启动自动建 DIRECT 组（GO）。
4. 无"加入已有 Wi-Fi/选择网络/AP 客户端"入口：全 DEX 未出现 WifiManager.addNetwork/startScan/getScanResults/WifiConfiguration 调用。WPS PBC/PIN 仅由 NwWaitingState.handleProvisioningRequest（"Provisioning Request: WPS PUSH BUTTON/PIN"）进入 ID_WPS_PBC/PIN 界面，属 GO 接受对端入组；startWpsPbc/Pin→WifiP2pExtManager.connect。建 GO 无独立 UI 按钮，由生命周期+广播链自动触发。
5. 仅字符串层面：'DIRECT-'、'createGroup'、'startGroupOwner' 等字符串存在；com.sony.wifi.* 为相机厂商系统类，不在 APK 内，其内部实现无法从本 APK 判定。

结论：用户观察成立——启动 4.30 强制重启 Wi-Fi 并自动创建 P2P Group Owner；未发现相机作为客户端加入已有 AP 的界面入口。无法确定：厂商私有 createGroup 是否保留/复用既有连接（需固件侧证据）。
