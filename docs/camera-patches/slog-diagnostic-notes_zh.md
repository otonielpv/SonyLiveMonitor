# SLog 文件日志埋点（诊断构建）

English version: [slog-diagnostic-notes.md](slog-diagnostic-notes.md) · [Español](slog-diagnostic-notes_es.md)

## 日志位置（双路径，每行同时写入两处）
1. `/data/data/mod.sony.imaging.app.srctrl/srctrl_debug.log` —— 始终可写
   （基础 APK 的 DD 文件也写在这里）。这是上一次运行中真正生效的兜底路径，
   尽管当时 sdcard 上什么都没出现。
2. `/mnt/sdcard/srctrl_debug.log` —— 仅在插入 SD 卡时可用。
   之前为空 = 没有卡，或挂载为只读；这并不代表埋点执行了零次。

## 不使用 adb / root 取回日志
- 先跑一次测试。如果发生卡死，断电重启，然后只重新启动应用一次
  并立刻退出 —— 这样会追加新的条目，证明该文件确实存在。
- data 目录中的副本位于应用私有存储。有两种方式把它取出来：
  a) adia64：检查设备是否开放应用数据目录。
  b) 如果相机通过任何 OEM 调试服务暴露了应用的 /data/data，
     就用它；否则 sdcard 路径就是实际可用的通道 —— 插入一张
     已格式化的卡，同样的行会自动落到那里。


## 新增内容（在 apmodes 对话框补丁之上的诊断构建）
- `SLog.smali`：时间戳 + 线程名行，追加模式，失败安全。
- `SLog$Heartbeat`：守护线程，每 5 秒写入 `heartbeat alive #N`。
  在相机卡死时，用于区分“进程还活着但已挂起”（心跳继续）
  与“进程已死”（心跳停止）。
- 崩溃捕获：`AppUncaughtExceptionHandler.uncaughtException` 现在会在返回前
  把 `CRASH thread=<name>` 以及完整堆栈写入同一个日志。
- 已插桩（入口 + 关键返回/分支判定）：
  SRCtrlRootState `<init>`、onResume（入口、对话框已显示、wifi 分支、
  startStaServices 调用/返回）、onPause、handleEvent（action）、
  handleWifiStateChanged(state)、handleDirectStateChanged(current)、
  handleGroupCreateSuccess（入口 + ssdp enqueueStartServer 返回 +
  wsController.start 返回）、handleGroupCreateFailure(err)、
  handleStationConnected/Disconnected、startGroupOwner、
  startStaServices（handleGroupCreateSuccess 之前/之后）、
  goToFatalErrorState、delayedGoToFatalErrorState、invokeFinishProcess、
  notifyStatus、NetworkModeDialog.show、对话框点击（item 索引）。

## 已完成的验证
- 通过 build_ap_modes.py 构建（apktool d -r -> smali 补丁 -> b -> SignV1 -> zipalign）。
- 静态 token 校验通过；apksigner verify（v1 JAR）通过。
- 最终 APK 重新 baksmali；对 SRCtrlRootState 中全部 30 个方法在 .locals 递增之后
  扫描越界的原始 v 寄存器：0 处问题。
- SHA-256: ca4a23e0557ea858b91c59afcc5c95fe2e8fb6af1edf7bfe44bb0cd2f57c15d1

## 测试流程（仅一次安装）
1. 安装并启动应用。对话框出现。
2. 选择一种模式；复现卡死。
3. 视需要给相机断电重启，然后通过 adia64（大容量存储）把
   `/mnt/sdcard/srctrl_debug.log` 拷出来。
4. 关键判读：
   - 日志以心跳结尾 -> 主线程挂起（记录最后一条真实日志行）
   - 出现 `CRASH thread=...` -> 未捕获异常，附带堆栈
   - `SR: onResume enter` 之后什么都没有 -> 卡死在 onResume 内部
   - 有 `STA: calling handleGroupCreateSuccess` 却没有 `returned` ->
     卡在 SSDP/WebAPI 服务器启动过程内部

## 实现说明
- 新增代码位于 camera-patches/_slog_patch.py；build_ap_modes.py 在
  patch_tree 中调用 write_slog_classes / patch_uncaught_handler / patch_slog_entries，
  另外在 onResume/startStaServices/对话框处有显式的 SLog 调用。
- 顺序约束：patch_slog_entries 必须在 patch_on_resume_dialog 之后运行，
  但它插入的 entry() 不能破坏后续 patch_* 的锚点
  （正因如此，handleGroupCreateFailure 的入口日志就放在 .prologue 之后）。
- 踩到的锚点坑：enqueueStartServer 的签名是
  (ServerConf; SsdpDevice$DdStatusListener;)Z；patch_on_resume_dialog 的
  锚点是原始 prologue，而不是对话框处理之后的文本。
