.class public Lcom/sony/imaging/app/srctrl/SRCtrlRootState;
.super Lcom/sony/imaging/app/fw/ContainerState;
.source "SRCtrlRootState.java"

# interfaces
.implements Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice$DdStatusListener;


# static fields
.field public static final APP_NETWORK:Ljava/lang/String; = "APP_NETWORK"

.field public static final APP_PLAYBACK:Ljava/lang/String; = "APP_PLAYBACK"

.field public static final APP_SHOOTING:Ljava/lang/String; = "APP_SHOOTING"

.field public static final DELAY_WIFI_GO_TO_FATAL_ERR:I = 0x1388

.field private static final DEVICE_DESCRIPTION_FILE:Ljava/lang/String; = "/scalarwebapi_dd.xml"

.field private static final DEVICE_DESCRIPTION_FILEPATH:Ljava/lang/String; = "/data/data"

.field private static final DEVICE_DESCRIPTION_PORT:I = 0xfb41

.field private static final DEVICE_DESCRIPTION_TEMPLATE_FILE:Ljava/lang/String;

.field public static final FATAL_ERROR:Ljava/lang/String; = "FATAL_ERROR"

.field private static final TAG:Ljava/lang/String;

.field private static mStopDdServerThread:Ljava/lang/Thread;

.field public static wsController:Lcom/sony/imaging/app/srctrl/webapi/util/WsController;


# instance fields
.field private bReceiver:Lcom/sony/imaging/app/srctrl/util/SafeBroadcastReceiver;

.field public curWifiDirectMgrState:I

.field public curWifiMgrState:I

.field private delayedGoToFatalError:Ljava/lang/Runnable;

.field private delayedWifiEnabler:Ljava/lang/Runnable;

.field private handler:Landroid/os/Handler;

.field private iFilter:Landroid/content/IntentFilter;

.field private isDisableActionFiltered:Z

.field private isDisablingForFinish:Z

.field private isEnableActionFiltered:Z

.field private isGroupCreateActionFiltered:Z

.field private isInitialDisabling:Z

.field private isRetrying:Z

.field private networkMode:I

.field private serverConf:Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;

.field private ssdpDevice:Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;

.field private stateHandle:Lcom/sony/imaging/app/fw/StateHandle;

.field private wifiManager:Landroid/net/wifi/WifiManager;

.field private wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;


# direct methods
.method static constructor <clinit>()V
    .locals 1

    .prologue
    .line 55
    const-class v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-virtual {v0}, Ljava/lang/Class;->getSimpleName()Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    .line 63
    sget-boolean v0, Lcom/sony/imaging/app/util/PfBugAvailability;->encodeAtPlay:Z

    if-eqz v0, :cond_0

    const-string v0, "scalarwebapi_noAvContent_template_dd.xml"

    :goto_0
    sput-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->DEVICE_DESCRIPTION_TEMPLATE_FILE:Ljava/lang/String;

    .line 91
    const/4 v0, 0x0

    sput-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->mStopDdServerThread:Ljava/lang/Thread;

    return-void

    .line 63
    :cond_0
    const-string v0, "scalarwebapi_template_dd.xml"

    goto :goto_0
.end method

.method public constructor <init>()V
    .locals 2

    .prologue
    .line 54
    invoke-direct {p0}, Lcom/sony/imaging/app/fw/ContainerState;-><init>()V

    const-string v1, "SR: SRCtrlRootState <init>"

    invoke-static {v1}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    .line 93
    const/4 v0, 0x4

    iput v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->curWifiMgrState:I

    .line 94
    const/4 v0, 0x5

    iput v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->curWifiDirectMgrState:I

    return-void
.end method

.method static synthetic access$000()Ljava/lang/String;
    .locals 1

    .prologue
    .line 54
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    return-object v0
.end method

.method static synthetic access$100(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)Landroid/net/wifi/WifiManager;
    .locals 1
    .param p0, "x0"    # Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    .prologue
    .line 54
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiManager:Landroid/net/wifi/WifiManager;

    return-object v0
.end method

.method static synthetic access$200(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)Z
    .locals 1
    .param p0, "x0"    # Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    .prologue
    .line 54
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    return v0
.end method

.method static synthetic access$300(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 0
    .param p0, "x0"    # Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    .prologue
    .line 54
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->goToFatalErrorState()V

    return-void
.end method

.method static synthetic access$400(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;Landroid/content/Intent;)V
    .locals 0
    .param p0, "x0"    # Lcom/sony/imaging/app/srctrl/SRCtrlRootState;
    .param p1, "x1"    # Landroid/content/Intent;

    .prologue
    .line 54
    invoke-direct {p0, p1}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handleEvent(Landroid/content/Intent;)V

    return-void
.end method

.method static synthetic access$500(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;
    .locals 1
    .param p0, "x0"    # Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    .prologue
    .line 54
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->ssdpDevice:Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;

    return-object v0
.end method

.method static synthetic access$502(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;)Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;
    .locals 0
    .param p0, "x0"    # Lcom/sony/imaging/app/srctrl/SRCtrlRootState;
    .param p1, "x1"    # Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;

    .prologue
    .line 54
    iput-object p1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->ssdpDevice:Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;

    return-object p1
.end method

.method static synthetic access$staStart(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 0

    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->startStaServices()V

    return-void
.end method

.method private delayedGoToFatalErrorState()V
    .locals 5

    .prologue
    .line 624
    const-string v4, "SR: fatal error state in 5s"

    invoke-static {v4}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Go to Fatal Error State after few sec."

    invoke-static {v0, v1}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    .line 625
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handler:Landroid/os/Handler;

    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->delayedGoToFatalError:Ljava/lang/Runnable;

    const-wide/16 v2, 0x1388

    invoke-virtual {v0, v1, v2, v3}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    .line 626
    return-void
.end method

.method private getDeviceName()Ljava/lang/String;
    .locals 5

    .prologue
    .line 590
    const/4 v1, 0x0

    .line 591
    .local v1, "name":Ljava/lang/String;
    const/16 v2, 0x8

    invoke-static {}, Lcom/sony/imaging/app/util/Environment;->getVersionPfAPI()I

    move-result v3

    if-gt v2, v3, :cond_1

    .line 592
    const-string v2, "net.service.device.name.valid"

    invoke-static {v2}, Lcom/sony/scalar/sysutil/ScalarProperties;->getInt(Ljava/lang/String;)I

    move-result v0

    .line 593
    .local v0, "deviceNameValid":I
    if-nez v0, :cond_0

    .line 595
    const-string v2, "model.name"

    invoke-static {v2}, Lcom/sony/scalar/sysutil/ScalarProperties;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    .line 602
    .end local v0    # "deviceNameValid":I
    :goto_0
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    new-instance v3, Ljava/lang/StringBuilder;

    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V

    const-string v4, "getDeviceName:"

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    invoke-static {v2, v3}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 603
    return-object v1

    .line 597
    .restart local v0    # "deviceNameValid":I
    :cond_0
    const-string v2, "net.service.device.name"

    invoke-static {v2}, Lcom/sony/scalar/sysutil/ScalarProperties;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    goto :goto_0

    .line 600
    .end local v0    # "deviceNameValid":I
    :cond_1
    const-string v2, "model.name"

    invoke-static {v2}, Lcom/sony/scalar/sysutil/ScalarProperties;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    goto :goto_0
.end method

.method private goToFatalErrorState()V
    .locals 4

    .prologue
    .line 629
    const-string v3, "SR: goToFatalErrorState"

    invoke-static {v3}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/StateController;->getInstance()Lcom/sony/imaging/app/srctrl/util/StateController;

    move-result-object v0

    const/4 v1, 0x1

    invoke-virtual {v0, v1}, Lcom/sony/imaging/app/srctrl/util/StateController;->setFatalError(Z)V

    .line 630
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->stateHandle:Lcom/sony/imaging/app/fw/StateHandle;

    const-string v1, "FATAL_ERROR"

    const/4 v2, 0x0

    invoke-virtual {p0, v0, v1, v2}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->replaceChildState(Lcom/sony/imaging/app/fw/StateHandle;Ljava/lang/String;Landroid/os/Bundle;)V

    .line 631
    return-void
.end method

.method private handleDirectStateChanged(II)V
    .locals 4
    .param p1, "previousState"    # I
    .param p2, "currentState"    # I

    .prologue
    .line 289
    const-string v3, "directStateChanged"

    invoke-static {v3, p2}, Lcom/sony/imaging/app/srctrl/SLog;->wi(Ljava/lang/String;I)V

    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "handleDirectStateChanged: "

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1, p2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 290
    iput p2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->curWifiDirectMgrState:I

    .line 291
    packed-switch p2, :pswitch_data_0

    .line 330
    :cond_0
    :goto_0
    :pswitch_0
    return-void

    .line 293
    :pswitch_1
    const/4 v0, 0x0

    iput-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    .line 294
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isEnableActionFiltered:Z

    if-eqz v0, :cond_1

    .line 295
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Ignore DIRECT_STATE_ENABLED"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    .line 297
    :cond_1
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isStaMode()Z

    move-result v0

    if-eqz v0, :cond_2

    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "STA_KEEP: skip startGroupOwner()"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    :cond_2
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->startGroupOwner()V

    goto :goto_0

    .line 303
    :pswitch_2
    const/4 v0, 0x3

    if-eq p1, v0, :cond_0

    .line 306
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isDisableActionFiltered:Z

    if-eqz v0, :cond_3

    .line 307
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Ignore DIRECT_STATE_DISABLED"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    .line 308
    :cond_3
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isDisablingForFinish:Z

    if-eqz v0, :cond_4

    .line 309
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Wi-Fi Direct is Disabled for Finish"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    .line 310
    :cond_4
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isInitialDisabling:Z

    if-nez v0, :cond_0

    .line 311
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "DirectStateChanged: DIRECT_STATE_DISABLED"

    invoke-static {v0, v1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    .line 312
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    if-nez v0, :cond_5

    .line 313
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->delayedGoToFatalErrorState()V

    goto :goto_0

    .line 315
    :cond_5
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "now Retrying Enable Wi-Fi. maybe Eanable Wi-Fi Direct soon after Enabled Wi-Fi."

    invoke-static {v0, v1}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    .line 320
    :pswitch_3
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isDisableActionFiltered:Z

    if-eqz v0, :cond_6

    .line 321
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Ignore DIRECT_STATE_UNKNOWN"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    .line 323
    :cond_6
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "DirectStateChanged: DIRECT_STATE_UNKNOWN"

    invoke-static {v0, v1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    .line 324
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->delayedGoToFatalErrorState()V

    goto :goto_0

    nop

    .line 291
    :pswitch_data_0
    .packed-switch 0x1
        :pswitch_2
        :pswitch_0
        :pswitch_1
        :pswitch_0
        :pswitch_3
    .end packed-switch
.end method

.method private handleEvent(Landroid/content/Intent;)V
    .locals 6
    .param p1, "intent"    # Landroid/content/Intent;

    .prologue
    const/4 v4, 0x5

    .line 212
    invoke-virtual {p1}, Landroid/content/Intent;->getAction()Ljava/lang/String;

    move-result-object v0

    .line 213
    .local v0, "action":Ljava/lang/String;
    const-string v5, "event"

    invoke-static {v5, v0}, Lcom/sony/imaging/app/srctrl/SLog;->wt(Ljava/lang/String;Ljava/lang/String;)V

    sget-object v1, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V

    const-string v3, "intent: action="

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v2

    invoke-static {v1, v2}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 215
    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/StateController;->getInstance()Lcom/sony/imaging/app/srctrl/util/StateController;

    move-result-object v1

    invoke-virtual {v1}, Lcom/sony/imaging/app/srctrl/util/StateController;->isFatalError()Z

    move-result v1

    if-nez v1, :cond_0

    .line 216
    sget-object v1, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V

    const-string v3, "Wi-Fi Action in handleEvent(): "

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v2

    invoke-static {v1, v2}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 217
    const-string v1, "android.net.wifi.WIFI_STATE_CHANGED"

    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_1

    .line 218
    const-string v1, "wifi_state"

    const/4 v2, 0x4

    invoke-virtual {p1, v1, v2}, Landroid/content/Intent;->getIntExtra(Ljava/lang/String;I)I

    move-result v1

    invoke-direct {p0, v1}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handleWifiStateChanged(I)V

    .line 232
    :cond_0
    :goto_0
    return-void

    .line 219
    :cond_1
    sget-object v1, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->DIRECT_STATE_CHANGED_ACTION:Ljava/lang/String;

    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_2

    .line 220
    const-string v1, "previous_direct_state"

    invoke-virtual {p1, v1, v4}, Landroid/content/Intent;->getIntExtra(Ljava/lang/String;I)I

    move-result v1

    const-string v2, "direct_state"

    invoke-virtual {p1, v2, v4}, Landroid/content/Intent;->getIntExtra(Ljava/lang/String;I)I

    move-result v2

    invoke-direct {p0, v1, v2}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handleDirectStateChanged(II)V

    goto :goto_0

    .line 222
    :cond_2
    sget-object v1, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->GROUP_CREATE_SUCCESS_ACTION:Ljava/lang/String;

    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_3

    .line 223
    const-string v1, "direct_config"

    invoke-virtual {p1, v1}, Landroid/content/Intent;->getParcelableExtra(Ljava/lang/String;)Landroid/os/Parcelable;

    move-result-object v1

    check-cast v1, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;

    invoke-direct {p0, v1}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handleGroupCreateSuccess(Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;)V

    goto :goto_0

    .line 224
    :cond_3
    sget-object v1, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->STA_DISCONNECTED_ACTION:Ljava/lang/String;

    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_4

    .line 225
    const-string v1, "sta_addr"

    invoke-virtual {p1, v1}, Landroid/content/Intent;->getStringExtra(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    invoke-direct {p0, v1}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handleStationDisconnected(Ljava/lang/String;)V

    goto :goto_0

    .line 226
    :cond_4
    sget-object v1, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->GROUP_CREATE_FAILURE_ACTION:Ljava/lang/String;

    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_5

    .line 227
    const-string v1, "error_code"

    const/4 v2, -0x1

    invoke-virtual {p1, v1, v2}, Landroid/content/Intent;->getIntExtra(Ljava/lang/String;I)I

    move-result v1

    invoke-direct {p0, v1}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handleGroupCreateFailure(I)V

    goto :goto_0

    .line 228
    :cond_5
    sget-object v1, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->STA_CONNECTED_ACTION:Ljava/lang/String;

    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_0

    .line 229
    const-string v1, "sta_addr"

    invoke-virtual {p1, v1}, Landroid/content/Intent;->getStringExtra(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    invoke-direct {p0, v1}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handleStationConnected(Ljava/lang/String;)V

    goto :goto_0
.end method

.method private handleGroupCreateFailure(I)V
    .locals 4
    .param p1, "err"    # I

    .prologue
    const-string v3, "groupCreateFailure err"

    invoke-static {v3, p1}, Lcom/sony/imaging/app/srctrl/SLog;->wi(Ljava/lang/String;I)V

    .line 386
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isStaMode()Z

    move-result v0

    if-eqz v0, :cond_0

    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "STA_KEEP: ignore stale P2P group failure"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    return-void

    :cond_0
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isGroupCreateActionFiltered:Z

    if-eqz v0, :cond_1

    .line 387
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Ignore GROUP_CREATE_FAILURE"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 395
    :goto_0
    return-void

    .line 388
    :cond_1
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    if-eqz v0, :cond_2

    .line 389
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->stateHandle:Lcom/sony/imaging/app/fw/StateHandle;

    const-string v1, "FATAL_ERROR"

    const/4 v2, 0x0

    invoke-virtual {p0, v0, v1, v2}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->replaceChildState(Lcom/sony/imaging/app/fw/StateHandle;Ljava/lang/String;Landroid/os/Bundle;)V

    goto :goto_0

    .line 391
    :cond_2
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Retrying group creation"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 392
    const/4 v0, 0x1

    iput-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    .line 393
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->startGroupOwner()V

    goto :goto_0
.end method

.method private handleGroupCreateSuccess(Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;)V
    .locals 8
    .param p1, "config"    # Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;

    .prologue
    const/4 v6, 0x0

    const-string v7, "SR: groupCreateSuccess enter"

    invoke-static {v7}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    .line 333
    const/4 v2, 0x0

    iput-boolean v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    .line 334
    iget-boolean v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isGroupCreateActionFiltered:Z

    if-eqz v2, :cond_1

    .line 335
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v3, "Ignore GROUP_CREATE_SUCCESS"

    invoke-static {v2, v3}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 383
    :cond_0
    :goto_0
    return-void

    .line 337
    :cond_1
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v3, "in handleGroupCreateSucccess"

    invoke-static {v2, v3}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 340
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->mStopDdServerThread:Ljava/lang/Thread;

    if-eqz v2, :cond_2

    .line 343
    :try_start_0
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->mStopDdServerThread:Ljava/lang/Thread;

    invoke-virtual {v2}, Ljava/lang/Thread;->join()V
    :try_end_0
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_0} :catch_0

    .line 350
    :cond_2
    :goto_1
    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/StateController;->getInstance()Lcom/sony/imaging/app/srctrl/util/StateController;

    move-result-object v2

    invoke-virtual {v2}, Lcom/sony/imaging/app/srctrl/util/StateController;->isDdServerReady()Z

    move-result v2

    if-nez v2, :cond_4

    .line 351
    const/4 v2, 0x1

    invoke-static {v2}, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DevLog;->enable(Z)V

    .line 353
    :try_start_1
    invoke-virtual {p1}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;->getSsid()Ljava/lang/String;

    move-result-object v1

    .line 354
    .local v1, "ssid":Ljava/lang/String;
    iget-object v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->serverConf:Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;

    new-instance v3, Lcom/sony/imaging/app/srctrl/network/dd/SRCtrlDeviceDescription;

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v4

    sget-object v5, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->DEVICE_DESCRIPTION_TEMPLATE_FILE:Ljava/lang/String;

    invoke-direct {v3, v4, v5, v1}, Lcom/sony/imaging/app/srctrl/network/dd/SRCtrlDeviceDescription;-><init>(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)V

    invoke-virtual {v3}, Lcom/sony/imaging/app/srctrl/network/dd/SRCtrlDeviceDescription;->getDescription()Ljava/lang/String;

    move-result-object v3

    iput-object v3, v2, Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;->deviceDescription:Ljava/lang/String;

    .line 355
    iget-object v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->serverConf:Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;

    iget-object v2, v2, Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;->deviceDescription:Ljava/lang/String;

    if-eqz v2, :cond_5

    .line 356
    iget-object v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->serverConf:Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;

    new-instance v3, Ljava/lang/StringBuilder;

    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V

    const-string v4, "/data/data/"

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v4

    invoke-virtual {v4}, Landroid/app/Activity;->getPackageName()Ljava/lang/String;

    move-result-object v4

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    iput-object v3, v2, Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;->descriptionPath:Ljava/lang/String;

    .line 357
    iget-object v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->serverConf:Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;

    const-string v3, "/scalarwebapi_dd.xml"

    iput-object v3, v2, Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;->descriptionFile:Ljava/lang/String;

    .line 358
    iget-object v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->serverConf:Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;

    const v3, 0xfb41

    iput v3, v2, Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;->ssdpPort:I

    .line 359
    iget-object v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->serverConf:Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;

    const/4 v3, 0x3

    iput v3, v2, Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;->retry:I

    .line 361
    invoke-static {}, Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;->getInstance()Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;

    move-result-object v2

    iput-object v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->ssdpDevice:Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;

    .line 362
    iget-object v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->ssdpDevice:Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v3

    invoke-virtual {v3}, Landroid/app/Activity;->getApplicationContext()Landroid/content/Context;

    move-result-object v3

    invoke-virtual {v2, v3}, Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;->initialize(Landroid/content/Context;)V
    :try_end_1
    .catch Ljava/lang/Exception; {:try_start_1 .. :try_end_1} :catch_1

    .line 371
    .end local v1    # "ssid":Ljava/lang/String;
    :goto_2
    iget-object v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->ssdpDevice:Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;

    if-eqz v2, :cond_3

    iget-object v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->ssdpDevice:Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;

    iget-object v3, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->serverConf:Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;

    invoke-virtual {v2, v3, p0}, Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;->enqueueStartServer(Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice$DdStatusListener;)Z

    move-result v2

    const-string v7, "ssdp enqueueStartServer ret"

    invoke-static {v7, v2}, Lcom/sony/imaging/app/srctrl/SLog;->wi(Ljava/lang/String;I)V

    if-nez v2, :cond_6

    .line 372
    :cond_3
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v3, "Failed Binding DD Server Service"

    invoke-static {v2, v3}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    .line 373
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->goToFatalErrorState()V

    .line 378
    :cond_4
    :goto_3
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wsController:Lcom/sony/imaging/app/srctrl/webapi/util/WsController;

    invoke-virtual {v2}, Lcom/sony/imaging/app/srctrl/webapi/util/WsController;->start()Z

    move-result v2

    const-string v7, "wsController.start ret"

    invoke-static {v7, v2}, Lcom/sony/imaging/app/srctrl/SLog;->wi(Ljava/lang/String;I)V

    if-nez v2, :cond_0

    .line 379
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v3, "Failed Binding Web Server Service"

    invoke-static {v2, v3}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    .line 380
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->goToFatalErrorState()V

    goto/16 :goto_0

    .line 345
    :catch_0
    move-exception v0

    .line 346
    .local v0, "e":Ljava/lang/Exception;
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    new-instance v3, Ljava/lang/StringBuilder;

    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V

    const-string v4, "Exception at mStopDdServerThread.join()= "

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v0}, Ljava/lang/Exception;->toString()Ljava/lang/String;

    move-result-object v4

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    invoke-static {v2, v3}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    goto/16 :goto_1

    .line 364
    .end local v0    # "e":Ljava/lang/Exception;
    .restart local v1    # "ssid":Ljava/lang/String;
    :cond_5
    const/4 v2, 0x0

    :try_start_2
    iput-object v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->ssdpDevice:Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;
    :try_end_2
    .catch Ljava/lang/Exception; {:try_start_2 .. :try_end_2} :catch_1

    goto :goto_2

    .line 366
    .end local v1    # "ssid":Ljava/lang/String;
    :catch_1
    move-exception v0

    .line 367
    .restart local v0    # "e":Ljava/lang/Exception;
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    invoke-virtual {v0}, Ljava/lang/Exception;->toString()Ljava/lang/String;

    move-result-object v3

    invoke-static {v2, v3}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    .line 368
    invoke-virtual {v0}, Ljava/lang/Exception;->printStackTrace()V

    .line 369
    iput-object v6, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->ssdpDevice:Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;

    goto :goto_2

    .line 375
    .end local v0    # "e":Ljava/lang/Exception;
    :cond_6
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v3, "Start DD Server Service"

    invoke-static {v2, v3}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_3
.end method

.method private handleStationConnected(Ljava/lang/String;)V
    .locals 4
    .param p1, "addr"    # Ljava/lang/String;

    .prologue
    .line 439
    const-string v3, "SR: stationConnected"

    invoke-static {v3}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    sget-object v1, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v2, "SRCtrlRootState#handleStationConnected() was called."

    invoke-static {v1, v2}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 440
    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/StateController;->getInstance()Lcom/sony/imaging/app/srctrl/util/StateController;

    move-result-object v0

    .line 441
    .local v0, "stateController":Lcom/sony/imaging/app/srctrl/util/StateController;
    const/4 v1, 0x0

    invoke-virtual {v0, v1}, Lcom/sony/imaging/app/srctrl/util/StateController;->setGoBackFlag(Z)V

    .line 442
    return-void
.end method

.method private handleStationDisconnected(Ljava/lang/String;)V
    .locals 6
    .param p1, "addr"    # Ljava/lang/String;

    .prologue
    .line 398
    const-string v5, "SR: stationDisconnected"

    invoke-static {v5}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v3, "SRCtrlRootState#handleStationDisconnected() was called."

    invoke-static {v2, v3}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 400
    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/cameraoperation/CameraOperationLiveviewFrameInfo;->get()Ljava/lang/Boolean;

    move-result-object v2

    invoke-virtual {v2}, Ljava/lang/Boolean;->booleanValue()Z

    move-result v2

    if-eqz v2, :cond_0

    .line 401
    const/4 v2, 0x0

    invoke-static {v2}, Ljava/lang/Boolean;->valueOf(Z)Ljava/lang/Boolean;

    move-result-object v2

    invoke-static {v2}, Lcom/sony/imaging/app/srctrl/util/cameraoperation/CameraOperationLiveviewFrameInfo;->set(Ljava/lang/Boolean;)Z

    .line 404
    :cond_0
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wsController:Lcom/sony/imaging/app/srctrl/webapi/util/WsController;

    invoke-virtual {v2}, Lcom/sony/imaging/app/srctrl/webapi/util/WsController;->unbind()Z

    .line 405
    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/StateController;->getInstance()Lcom/sony/imaging/app/srctrl/util/StateController;

    move-result-object v1

    .line 406
    .local v1, "stateController":Lcom/sony/imaging/app/srctrl/util/StateController;
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wsController:Lcom/sony/imaging/app/srctrl/webapi/util/WsController;

    invoke-virtual {v2}, Lcom/sony/imaging/app/srctrl/webapi/util/WsController;->start()Z

    move-result v2

    if-nez v2, :cond_2

    .line 407
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v3, "Failed Binding Web Server Service"

    invoke-static {v2, v3}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    .line 408
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->goToFatalErrorState()V

    .line 436
    :cond_1
    :goto_0
    return-void

    .line 411
    :cond_2
    invoke-virtual {v1}, Lcom/sony/imaging/app/srctrl/util/StateController;->getAppCondition()Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    move-result-object v0

    .line 412
    .local v0, "appCondition":Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    new-instance v3, Ljava/lang/StringBuilder;

    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V

    const-string v4, "Current state= "

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v1}, Lcom/sony/imaging/app/srctrl/util/StateController;->getAppCondition()Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    move-result-object v4

    invoke-virtual {v4}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->name()Ljava/lang/String;

    move-result-object v4

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    invoke-static {v2, v3}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 413
    sget-object v2, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->SHOOTING_INHIBIT:Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    invoke-virtual {v2, v0}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_3

    sget-object v2, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->SHOOTING_MOVIE_INHIBIT:Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    invoke-virtual {v2, v0}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-eqz v2, :cond_4

    :cond_3
    invoke-virtual {v1}, Lcom/sony/imaging/app/srctrl/util/StateController;->getState()Lcom/sony/imaging/app/fw/State;

    move-result-object v2

    instance-of v2, v2, Lcom/sony/imaging/app/srctrl/shooting/state/MfAssistStateEx;

    if-eqz v2, :cond_4

    .line 416
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v3, "Change the state to network state now."

    invoke-static {v2, v3}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 417
    invoke-virtual {v1}, Lcom/sony/imaging/app/srctrl/util/StateController;->changeToNetworkState()Z

    goto :goto_0

    .line 418
    :cond_4
    sget-object v2, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->SHOOTING_INHIBIT:Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    invoke-virtual {v2, v0}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_5

    sget-object v2, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->SHOOTING_LOCAL:Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    invoke-virtual {v2, v0}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_5

    sget-object v2, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->SHOOTING_STILL_SAVING:Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    invoke-virtual {v2, v0}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_5

    sget-object v2, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->SHOOTING_STILL_POST_PROCESSING:Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    invoke-virtual {v2, v0}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_5

    sget-object v2, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->SHOOTING_REMOTE:Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    invoke-virtual {v2, v0}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_5

    sget-object v2, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->SHOOTING_MOVIE_INHIBIT:Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    invoke-virtual {v2, v0}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_5

    sget-object v2, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->SHOOTING_MOVIE_REC:Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    invoke-virtual {v2, v0}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_5

    sget-object v2, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->SHOOTING_MOVIE_REC_MENU:Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    invoke-virtual {v2, v0}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_5

    sget-object v2, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->SHOOTING_MOVIE_WAIT_REC_START:Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    invoke-virtual {v2, v0}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_5

    sget-object v2, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->SHOOTING_MOVIE_WAIT_REC_STOP:Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    invoke-virtual {v2, v0}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-eqz v2, :cond_6

    .line 430
    :cond_5
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v3, "Change the state to network state later."

    invoke-static {v2, v3}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 431
    const/4 v2, 0x1

    invoke-virtual {v1, v2}, Lcom/sony/imaging/app/srctrl/util/StateController;->setGoBackFlag(Z)V

    goto/16 :goto_0

    .line 432
    :cond_6
    sget-object v2, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->PREPARATION:Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    invoke-virtual {v1}, Lcom/sony/imaging/app/srctrl/util/StateController;->getAppCondition()Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;

    move-result-object v3

    invoke-virtual {v2, v3}, Lcom/sony/imaging/app/srctrl/util/StateController$AppCondition;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_1

    .line 433
    sget-object v2, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v3, "Change the state to network state now."

    invoke-static {v2, v3}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 434
    invoke-virtual {v1}, Lcom/sony/imaging/app/srctrl/util/StateController;->changeToNetworkState()Z

    goto/16 :goto_0
.end method

.method private handleWifiStateChanged(I)V
    .locals 8
    .param p1, "state"    # I

    .prologue
    const-wide/16 v5, 0x1388

    const/4 v4, 0x1

    const/4 v3, 0x0

    .line 235
    const-string v7, "wifiStateChanged"

    invoke-static {v7, p1}, Lcom/sony/imaging/app/srctrl/SLog;->wi(Ljava/lang/String;I)V

    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "handleWifiStateChanged: "

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1, p1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 236
    iput p1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->curWifiMgrState:I

    .line 237
    packed-switch p1, :pswitch_data_0

    .line 286
    :goto_0
    return-void

    .line 239
    :pswitch_0
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isEnableActionFiltered:Z

    if-eqz v0, :cond_0

    .line 240
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Ignore WIFI_STATE_ENABLED"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    .line 242
    :cond_0
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isStaMode()Z

    move-result v0

    if-eqz v0, :cond_1

    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "STA_KEEP: skip setDirectEnabled(true)"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    :cond_1
    iput-boolean v3, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    .line 243
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    invoke-interface {v0, v4}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->setDirectEnabled(Z)Z

    goto :goto_0

    .line 247
    :pswitch_1
    iput-boolean v3, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isDisableActionFiltered:Z

    goto :goto_0

    .line 250
    :pswitch_2
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isDisableActionFiltered:Z

    if-eqz v0, :cond_2

    .line 251
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Ignore WIFI_STATE_DISABLED"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    .line 252
    :cond_2
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isInitialDisabling:Z

    if-eqz v0, :cond_3

    .line 253
    iput-boolean v3, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isInitialDisabling:Z

    .line 254
    iput-boolean v3, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isEnableActionFiltered:Z

    .line 255
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Restarting Wi-Fi"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 256
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handler:Landroid/os/Handler;

    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->delayedWifiEnabler:Ljava/lang/Runnable;

    invoke-virtual {v0, v1, v5, v6}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    goto :goto_0

    .line 258
    :cond_3
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isDisablingForFinish:Z

    if-eqz v0, :cond_4

    .line 259
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Wi-Fi is Disabled for Finish"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    .line 260
    :cond_4
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    if-eqz v0, :cond_5

    .line 261
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "WifiStateChanged: WIFI_STATE_DISABLED"

    invoke-static {v0, v1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    .line 262
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->delayedGoToFatalErrorState()V

    goto :goto_0

    .line 264
    :cond_5
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Retrying Wi-Fi Enable"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 265
    iput-boolean v4, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    .line 266
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handler:Landroid/os/Handler;

    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->delayedWifiEnabler:Ljava/lang/Runnable;

    invoke-virtual {v0, v1, v5, v6}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    goto :goto_0

    .line 271
    :pswitch_3
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isDisableActionFiltered:Z

    if-eqz v0, :cond_6

    .line 272
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Ignore WIFI_STATE_UNKNOWN"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    .line 273
    :cond_6
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    if-eqz v0, :cond_7

    .line 274
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "WifiStateChanged: WIFI_STATE_UNKNOWN"

    invoke-static {v0, v1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    .line 275
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->delayedGoToFatalErrorState()V

    goto/16 :goto_0

    .line 277
    :cond_7
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "Retrying Wi-Fi Enable"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 278
    iput-boolean v4, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    .line 279
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handler:Landroid/os/Handler;

    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->delayedWifiEnabler:Ljava/lang/Runnable;

    invoke-virtual {v0, v1, v5, v6}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    goto/16 :goto_0

    nop

    .line 237
    :pswitch_data_0
    .packed-switch 0x1
        :pswitch_2
        :pswitch_1
        :pswitch_0
        :pswitch_3
    .end packed-switch
.end method

.method private initFlags()V
    .locals 2

    .prologue
    const/4 v1, 0x1

    const/4 v0, 0x0

    .line 186
    iput-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isInitialDisabling:Z

    .line 187
    iput-boolean v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isDisableActionFiltered:Z

    .line 188
    iput-boolean v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isEnableActionFiltered:Z

    .line 189
    iput-boolean v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isGroupCreateActionFiltered:Z

    .line 190
    iput-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isDisablingForFinish:Z

    .line 191
    iput-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    .line 192
    return-void
.end method

.method private invokeFinishProcess()V
    .locals 10

    .prologue
    const/4 v8, 0x0

    const-string v9, "SR: invokeFinishProcess"

    invoke-static {v9}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    .line 448
    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/StateController;->getInstance()Lcom/sony/imaging/app/srctrl/util/StateController;

    move-result-object v3

    .line 449
    .local v3, "stateController":Lcom/sony/imaging/app/srctrl/util/StateController;
    invoke-virtual {v3}, Lcom/sony/imaging/app/srctrl/util/StateController;->onPauseCalled()V

    .line 451
    sget-object v4, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wsController:Lcom/sony/imaging/app/srctrl/webapi/util/WsController;

    if-eqz v4, :cond_0

    .line 452
    sget-object v4, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wsController:Lcom/sony/imaging/app/srctrl/webapi/util/WsController;

    invoke-virtual {v4}, Lcom/sony/imaging/app/srctrl/webapi/util/WsController;->unbind()Z

    .line 455
    :cond_0
    invoke-virtual {v3}, Lcom/sony/imaging/app/srctrl/util/StateController;->isDdServerReady()Z

    move-result v4

    if-eqz v4, :cond_1

    .line 456
    sget-object v4, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v5, "Unbinding DD Server"

    invoke-static {v4, v5}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 458
    new-instance v4, Lcom/sony/imaging/app/srctrl/SRCtrlRootState$4;

    invoke-direct {v4, p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState$4;-><init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    sput-object v4, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->mStopDdServerThread:Ljava/lang/Thread;

    .line 494
    sget-object v4, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v5, "finish ssdpDevice start."

    invoke-static {v4, v5}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 495
    sget-object v4, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->mStopDdServerThread:Ljava/lang/Thread;

    invoke-virtual {v4}, Ljava/lang/Thread;->start()V

    .line 496
    sget-object v4, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v5, "finish ssdpDevice join."

    invoke-static {v4, v5}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 497
    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J

    move-result-wide v1

    .line 499
    .local v1, "startTime":J
    :try_start_0
    sget-object v4, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->mStopDdServerThread:Ljava/lang/Thread;

    invoke-virtual {v4}, Ljava/lang/Thread;->join()V
    :try_end_0
    .catch Ljava/lang/InterruptedException; {:try_start_0 .. :try_end_0} :catch_0

    .line 503
    :goto_0
    sget-object v4, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    new-instance v5, Ljava/lang/StringBuilder;

    invoke-direct {v5}, Ljava/lang/StringBuilder;-><init>()V

    const-string v6, "finish ssdpDevice join end. blocking time = ["

    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J

    move-result-wide v6

    sub-long/2addr v6, v1

    invoke-virtual {v5, v6, v7}, Ljava/lang/StringBuilder;->append(J)Ljava/lang/StringBuilder;

    move-result-object v5

    const-string v6, "]ms"

    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    invoke-virtual {v5}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v5

    invoke-static {v4, v5}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 510
    .end local v1    # "startTime":J
    :cond_1
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isStaMode()Z

    move-result v4

    if-eqz v4, :cond_2

    sget-object v4, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v5, "STA_KEEP: keep STA Wi-Fi enabled on exit"

    invoke-static {v4, v5}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    return-void

    :cond_2
    iget-object v4, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    if-eqz v4, :cond_3

    .line 511
    iget-object v4, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    invoke-interface {v4, v8}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->setDirectEnabled(Z)Z

    .line 513
    :cond_3
    iget-object v4, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiManager:Landroid/net/wifi/WifiManager;

    if-eqz v4, :cond_4

    .line 514
    iget-object v4, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiManager:Landroid/net/wifi/WifiManager;

    invoke-virtual {v4, v8}, Landroid/net/wifi/WifiManager;->setWifiEnabled(Z)Z

    .line 516
    :cond_4
    return-void

    .line 500
    .restart local v1    # "startTime":J
    :catch_0
    move-exception v0

    .line 501
    .local v0, "e":Ljava/lang/InterruptedException;
    sget-object v4, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    new-instance v5, Ljava/lang/StringBuilder;

    invoke-direct {v5}, Ljava/lang/StringBuilder;-><init>()V

    const-string v6, "StopDdServerThread.join() error = "

    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    invoke-virtual {v0}, Ljava/lang/InterruptedException;->toString()Ljava/lang/String;

    move-result-object v6

    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    invoke-virtual {v5}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v5

    invoke-static {v4, v5}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0
.end method

.method private isStaMode()Z
    .locals 2

    .prologue
    iget v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->networkMode:I

    const/4 v1, 0x1

    if-eq v0, v1, :cond_0

    const/4 v0, 0x0

    return v0

    :cond_0
    const/4 v0, 0x1

    return v0
.end method

.method private maybeShowNetworkModeDialog()Z
    .locals 1

    .prologue
    iget v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->networkMode:I

    if-nez v0, :cond_0

    invoke-static {p0}, Lcom/sony/imaging/app/srctrl/NetworkModeDialog;->show(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    invoke-static {p0}, Lcom/sony/imaging/app/srctrl/NetworkModeDialog;->showLog(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    const/4 v0, 0x1

    return v0

    :cond_0
    const/4 v0, 0x0

    return v0
.end method

.method private setKeysForLensCaution()V
    .locals 3

    .prologue
    const/4 v1, 0x0

    .line 607
    new-instance v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState$5;

    invoke-direct {v0, p0, v1, v1}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState$5;-><init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;Lcom/sony/imaging/app/base/caution/CautionProcessingFunction;Lcom/sony/imaging/app/fw/Layout;)V

    .line 620
    .local v0, "changeModeKey":Lcom/sony/imaging/app/base/caution/IkeyDispatchEach;
    invoke-static {}, Lcom/sony/imaging/app/base/caution/CautionUtilityClass;->getInstance()Lcom/sony/imaging/app/base/caution/CautionUtilityClass;

    move-result-object v1

    const/16 v2, 0x577

    invoke-virtual {v1, v2, v0}, Lcom/sony/imaging/app/base/caution/CautionUtilityClass;->setDispatchKeyEvent(ILcom/sony/imaging/app/base/caution/IkeyDispatchEach;)V

    .line 621
    return-void
.end method

.method private startGroupOwner()V
    .locals 9

    .prologue
    .line 551
    const-string v8, "SR: startGroupOwner enter"

    invoke-static {v8}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    const/4 v5, 0x0

    iput-boolean v5, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isGroupCreateActionFiltered:Z

    .line 552
    iget-object v5, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    invoke-interface {v5}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->getMyDevice()Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pDeviceInfo;

    move-result-object v1

    .line 553
    .local v1, "dDevice":Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pDeviceInfo;
    if-nez v1, :cond_0

    .line 555
    :try_start_0
    sget-object v5, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v6, "Waiting for DirectDevice"

    invoke-static {v5, v6}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 556
    const-wide/16 v5, 0xc8

    invoke-static {v5, v6}, Ljava/lang/Thread;->sleep(J)V
    :try_end_0
    .catch Ljava/lang/InterruptedException; {:try_start_0 .. :try_end_0} :catch_0

    .line 560
    :goto_0
    iget-object v5, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    invoke-interface {v5}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->getMyDevice()Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pDeviceInfo;

    move-result-object v1

    .line 568
    :cond_0
    iget-object v5, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    invoke-interface {v5}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->getConfigurations()Ljava/util/List;

    move-result-object v0

    .line 570
    .local v0, "confList":Ljava/util/List;, "Ljava/util/List<Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;>;"
    invoke-interface {v0}, Ljava/util/List;->size()I

    move-result v5

    if-lez v5, :cond_1

    .line 571
    sget-object v5, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v6, "#### Use device info ####"

    invoke-static {v5, v6}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    .line 572
    invoke-virtual {v1}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pDeviceInfo;->getName()Ljava/lang/String;

    move-result-object v2

    .line 573
    .local v2, "deviceName":Ljava/lang/String;
    invoke-static {v2}, Lcom/sony/imaging/app/srctrl/network/NetworkRootState;->setMyDeviceName(Ljava/lang/String;)V

    .line 574
    iget-object v5, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    new-instance v6, Ljava/lang/StringBuilder;

    invoke-direct {v6}, Ljava/lang/StringBuilder;-><init>()V

    invoke-static {}, Lcom/sony/scalar/sysnetutil/ScalarWifiInfo;->getProductCode()Ljava/lang/String;

    move-result-object v7

    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v6

    const-string v7, ":"

    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v6

    invoke-virtual {v6, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v6

    invoke-virtual {v6}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v6

    invoke-interface {v5, v6}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->setSsidPostfix(Ljava/lang/String;)Z

    .line 575
    iget-object v6, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    invoke-interface {v0}, Ljava/util/List;->size()I

    move-result v5

    add-int/lit8 v5, v5, -0x1

    invoke-interface {v0, v5}, Ljava/util/List;->get(I)Ljava/lang/Object;

    move-result-object v5

    check-cast v5, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;

    invoke-virtual {v5}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;->getNetworkId()I

    move-result v5

    invoke-interface {v6, v5}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->startGo(I)Z

    .line 587
    :goto_1
    return-void

    .line 557
    .end local v0    # "confList":Ljava/util/List;, "Ljava/util/List<Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;>;"
    .end local v2    # "deviceName":Ljava/lang/String;
    :catch_0
    move-exception v3

    .line 558
    .local v3, "e":Ljava/lang/InterruptedException;
    sget-object v5, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v6, "InterruptedException"

    invoke-static {v5, v6}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    .line 577
    .end local v3    # "e":Ljava/lang/InterruptedException;
    .restart local v0    # "confList":Ljava/util/List;, "Ljava/util/List<Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;>;"
    :cond_1
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getDeviceName()Ljava/lang/String;

    move-result-object v2

    .line 578
    .restart local v2    # "deviceName":Ljava/lang/String;
    const-string v5, "model.name"

    invoke-static {v5}, Lcom/sony/scalar/sysutil/ScalarProperties;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v4

    .line 579
    .local v4, "modelName":Ljava/lang/String;
    sget-object v5, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    new-instance v6, Ljava/lang/StringBuilder;

    invoke-direct {v6}, Ljava/lang/StringBuilder;-><init>()V

    const-string v7, "deviceName:"

    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v6

    invoke-virtual {v6, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v6

    const-string v7, "  modelName:"

    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v6

    invoke-virtual {v6, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v6

    invoke-virtual {v6}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v6

    invoke-static {v5, v6}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 581
    invoke-static {v2}, Lcom/sony/imaging/app/srctrl/network/NetworkRootState;->setMyDeviceName(Ljava/lang/String;)V

    .line 582
    iget-object v5, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    new-instance v6, Ljava/lang/StringBuilder;

    invoke-direct {v6}, Ljava/lang/StringBuilder;-><init>()V

    invoke-static {}, Lcom/sony/scalar/sysnetutil/ScalarWifiInfo;->getProductCode()Ljava/lang/String;

    move-result-object v7

    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v6

    const-string v7, ":"

    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v6

    invoke-virtual {v6, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v6

    invoke-virtual {v6}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v6

    invoke-interface {v5, v6}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->setSsidPostfix(Ljava/lang/String;)Z

    .line 583
    iget-object v5, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    invoke-interface {v5, v4}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->setModelName(Ljava/lang/String;)Z

    .line 584
    iget-object v5, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    invoke-interface {v5, v2}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->setDeviceName(Ljava/lang/String;)Z

    .line 585
    iget-object v5, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    const/4 v6, -0x2

    invoke-interface {v5, v6}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->startGo(I)Z

    goto :goto_1
.end method

.method private startStaServices()V
    .locals 3

    .prologue
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "STA_KEEP: initialize SSDP/WebAPI directly (no P2P group)"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 2
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "DIRECT-00000"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "model.name"

    invoke-static {v1}, Lcom/sony/scalar/sysutil/ScalarProperties;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    .line 3
    new-instance v1, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;

    invoke-direct {v1}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;-><init>()V

    invoke-virtual {v1, v0}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;->setSsid(Ljava/lang/String;)V

    .line 4
    const/4 v2, 0x0

    iput-boolean v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isGroupCreateActionFiltered:Z

    iput-boolean v2, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    .line 5
    const-string v2, "STA: calling handleGroupCreateSuccess"

    invoke-static {v2}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    invoke-direct {p0, v1}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handleGroupCreateSuccess(Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;)V

    const-string v2, "STA: handleGroupCreateSuccess returned"

    invoke-static {v2}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    return-void
.end method


# virtual methods
.method public notifyStatus(Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;I)V
    .locals 4
    .param p1, "status"    # Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;
    .param p2, "opt"    # I

    .prologue
    .line 520
    const-string v3, "SR: notifyStatus"

    invoke-static {v3}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    sget-object v0, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->OK:Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;

    if-ne p1, v0, :cond_1

    .line 521
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isDisablingForFinish:Z

    if-nez v0, :cond_0

    .line 522
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "DD Server is ready"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 523
    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/StateController;->getInstance()Lcom/sony/imaging/app/srctrl/util/StateController;

    move-result-object v0

    const/4 v1, 0x1

    invoke-virtual {v0, v1}, Lcom/sony/imaging/app/srctrl/util/StateController;->setDdServerReady(Z)V

    .line 548
    :cond_0
    :goto_0
    return-void

    .line 525
    :cond_1
    sget-object v0, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->FINISHED:Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;

    if-ne p1, v0, :cond_2

    .line 527
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "DD Server Status notify: FINISHED"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    .line 528
    :cond_2
    sget-object v0, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->ON_GOING:Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;

    if-ne p1, v0, :cond_3

    .line 530
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "DD Server Status notify: ON_GOING"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    .line 531
    :cond_3
    sget-object v0, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->SKIPPED:Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;

    if-ne p1, v0, :cond_4

    .line 533
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "DD Server Status notify: SKIPPED"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    .line 535
    :cond_4
    sget-object v0, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->ERROR_SERVICE_START:Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;

    invoke-virtual {v0, p1}, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_6

    .line 536
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "DD Server Error: ERROR_SERVICE_START"

    invoke-static {v0, v1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    .line 546
    :cond_5
    :goto_1
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->stateHandle:Lcom/sony/imaging/app/fw/StateHandle;

    const-string v1, "FATAL_ERROR"

    const/4 v2, 0x0

    invoke-virtual {p0, v0, v1, v2}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->replaceChildState(Lcom/sony/imaging/app/fw/StateHandle;Ljava/lang/String;Landroid/os/Bundle;)V

    goto :goto_0

    .line 537
    :cond_6
    sget-object v0, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->ERROR_FROM_SERVICE:Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;

    invoke-virtual {v0, p1}, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_7

    .line 538
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "DD Server Error: ERROR_FROM_SERVICE"

    invoke-static {v0, v1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_1

    .line 539
    :cond_7
    sget-object v0, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->ERROR_NETWORK:Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;

    invoke-virtual {v0, p1}, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_8

    .line 540
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "DD Server Error: ERROR_NETWORK"

    invoke-static {v0, v1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_1

    .line 541
    :cond_8
    sget-object v0, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->ERROR_SERVICE_NOT_FOUND:Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;

    invoke-virtual {v0, p1}, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_9

    .line 542
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "DD Server Error: ERROR_SERVICE_NOT_FOUND"

    invoke-static {v0, v1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_1

    .line 543
    :cond_9
    sget-object v0, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->ERROR_DEVICE_NAME:Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;

    invoke-virtual {v0, p1}, Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_5

    .line 544
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "DD Server Error: ERROR_DEVICE_NAME"

    invoke-static {v0, v1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_1
.end method

.method public onPause()V
    .locals 3

    .prologue
    .line 196
    const-string v2, "SR: onPause enter"

    invoke-static {v2}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->delayedWifiEnabler:Ljava/lang/Runnable;

    if-eqz v0, :cond_0

    .line 197
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handler:Landroid/os/Handler;

    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->delayedWifiEnabler:Ljava/lang/Runnable;

    invoke-virtual {v0, v1}, Landroid/os/Handler;->removeCallbacks(Ljava/lang/Runnable;)V

    .line 199
    :cond_0
    const/4 v0, 0x1

    iput-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isDisablingForFinish:Z

    .line 201
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->bReceiver:Lcom/sony/imaging/app/srctrl/util/SafeBroadcastReceiver;

    if-eqz v0, :cond_1

    .line 202
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->bReceiver:Lcom/sony/imaging/app/srctrl/util/SafeBroadcastReceiver;

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v1

    invoke-virtual {v0, v1}, Lcom/sony/imaging/app/srctrl/util/SafeBroadcastReceiver;->unregisterThis(Landroid/app/Activity;)V

    .line 207
    :cond_1
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->invokeFinishProcess()V

    .line 208
    invoke-super {p0}, Lcom/sony/imaging/app/fw/ContainerState;->onPause()V

    .line 209
    return-void
.end method

.method public onResume()V
    .locals 7

    .prologue
    invoke-static {}, Lcom/sony/imaging/app/srctrl/SLog$Heartbeat;->start()V

    invoke-static {}, Lcom/sony/imaging/app/srctrl/SLog$Http;->start()V

    const-string v6, "SR: onResume enter"

    invoke-static {v6}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->maybeShowNetworkModeDialog()Z

    move-result v6

    if-eqz v6, :cond_0

    const-string v6, "SR: dialog shown, onResume deferred"

    invoke-static {v6}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    return-void

    :cond_0
    const/4 v5, 0x1

    const/4 v4, 0x0

    .line 98
    invoke-super {p0}, Lcom/sony/imaging/app/fw/ContainerState;->onResume()V

    .line 100
    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v1

    invoke-virtual {v1}, Landroid/app/Activity;->getContentResolver()Landroid/content/ContentResolver;

    move-result-object v1

    const-string v2, "airplane_mode_on"

    invoke-static {v1, v2, v4}, Landroid/provider/Settings$System;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;I)I

    move-result v1

    if-ne v1, v5, :cond_1

    .line 101
    sget-object v1, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v2, "AIRPLANE MODE IS ON. FORCE EXIT APPLICATION WITHOUT CONFIRMATION !!!!"

    invoke-static {v1, v2}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 102
    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v1

    check-cast v1, Lcom/sony/imaging/app/base/BaseApp;

    invoke-virtual {v1, v4}, Lcom/sony/imaging/app/base/BaseApp;->finish(Z)V

    .line 183
    :goto_0
    return-void

    .line 106
    :cond_1
    new-instance v1, Landroid/os/Handler;

    invoke-direct {v1}, Landroid/os/Handler;-><init>()V

    iput-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handler:Landroid/os/Handler;

    .line 107
    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v1

    const-string v2, "wifi"

    invoke-virtual {v1, v2}, Landroid/app/Activity;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;

    move-result-object v1

    check-cast v1, Landroid/net/wifi/WifiManager;

    iput-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiManager:Landroid/net/wifi/WifiManager;

    .line 108
    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v1

    invoke-virtual {v1}, Landroid/app/Activity;->getApplicationContext()Landroid/content/Context;

    move-result-object v1

    invoke-static {v1}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory;->getInstance(Landroid/content/Context;)Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    move-result-object v1

    iput-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    .line 110
    new-instance v1, Lcom/sony/imaging/app/srctrl/SRCtrlRootState$1;

    invoke-direct {v1, p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState$1;-><init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    iput-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->delayedWifiEnabler:Ljava/lang/Runnable;

    .line 118
    new-instance v1, Lcom/sony/imaging/app/srctrl/SRCtrlRootState$2;

    invoke-direct {v1, p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState$2;-><init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    iput-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->delayedGoToFatalError:Ljava/lang/Runnable;

    .line 136
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->initFlags()V

    .line 137
    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/StateController;->getInstance()Lcom/sony/imaging/app/srctrl/util/StateController;

    move-result-object v1

    invoke-virtual {v1}, Lcom/sony/imaging/app/srctrl/util/StateController;->init()V

    .line 139
    new-instance v1, Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;

    invoke-direct {v1}, Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;-><init>()V

    iput-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->serverConf:Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;

    .line 145
    new-instance v1, Lcom/sony/imaging/app/srctrl/webapi/util/WsController;

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v2

    invoke-direct {v1, v2}, Lcom/sony/imaging/app/srctrl/webapi/util/WsController;-><init>(Landroid/content/Context;)V

    sput-object v1, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wsController:Lcom/sony/imaging/app/srctrl/webapi/util/WsController;

    .line 147
    new-instance v1, Landroid/content/IntentFilter;

    invoke-direct {v1}, Landroid/content/IntentFilter;-><init>()V

    iput-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->iFilter:Landroid/content/IntentFilter;

    .line 148
    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->iFilter:Landroid/content/IntentFilter;

    const-string v2, "android.net.wifi.WIFI_STATE_CHANGED"

    invoke-virtual {v1, v2}, Landroid/content/IntentFilter;->addAction(Ljava/lang/String;)V

    .line 149
    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->iFilter:Landroid/content/IntentFilter;

    sget-object v2, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->DIRECT_STATE_CHANGED_ACTION:Ljava/lang/String;

    invoke-virtual {v1, v2}, Landroid/content/IntentFilter;->addAction(Ljava/lang/String;)V

    .line 150
    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->iFilter:Landroid/content/IntentFilter;

    sget-object v2, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->GROUP_CREATE_SUCCESS_ACTION:Ljava/lang/String;

    invoke-virtual {v1, v2}, Landroid/content/IntentFilter;->addAction(Ljava/lang/String;)V

    .line 151
    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->iFilter:Landroid/content/IntentFilter;

    sget-object v2, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->GROUP_CREATE_FAILURE_ACTION:Ljava/lang/String;

    invoke-virtual {v1, v2}, Landroid/content/IntentFilter;->addAction(Ljava/lang/String;)V

    .line 152
    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->iFilter:Landroid/content/IntentFilter;

    sget-object v2, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->STA_DISCONNECTED_ACTION:Ljava/lang/String;

    invoke-virtual {v1, v2}, Landroid/content/IntentFilter;->addAction(Ljava/lang/String;)V

    .line 153
    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->iFilter:Landroid/content/IntentFilter;

    sget-object v2, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->STA_CONNECTED_ACTION:Ljava/lang/String;

    invoke-virtual {v1, v2}, Landroid/content/IntentFilter;->addAction(Ljava/lang/String;)V

    .line 155
    new-instance v1, Lcom/sony/imaging/app/srctrl/SRCtrlRootState$3;

    invoke-direct {v1, p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState$3;-><init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    iput-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->bReceiver:Lcom/sony/imaging/app/srctrl/util/SafeBroadcastReceiver;

    .line 161
    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->bReceiver:Lcom/sony/imaging/app/srctrl/util/SafeBroadcastReceiver;

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v2

    iget-object v3, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->iFilter:Landroid/content/IntentFilter;

    invoke-virtual {v1, v2, v3}, Lcom/sony/imaging/app/srctrl/util/SafeBroadcastReceiver;->registerThis(Landroid/app/Activity;Landroid/content/IntentFilter;)V

    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isStaMode()Z

    move-result v1

    if-eqz v1, :cond_2

    sget-object v1, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v2, "STA_KEEP: preserve existing Wi-Fi connection"

    invoke-static {v1, v2}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    const-string v1, "STA: onResume wifi branch - preserving connection"

    invoke-static {v1}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    goto :goto_1

    .line 163
    :cond_2
    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiManager:Landroid/net/wifi/WifiManager;

    invoke-virtual {v1}, Landroid/net/wifi/WifiManager;->getWifiState()I

    move-result v1

    if-eq v1, v5, :cond_3

    .line 164
    iput-boolean v4, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isDisableActionFiltered:Z

    .line 165
    iput-boolean v5, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isInitialDisabling:Z

    .line 166
    sget-object v1, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v2, "Disable Wi-Fi for initialization"

    invoke-static {v1, v2}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 167
    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiManager:Landroid/net/wifi/WifiManager;

    invoke-virtual {v1, v4}, Landroid/net/wifi/WifiManager;->setWifiEnabled(Z)Z

    .line 174
    :goto_1
    const-string v1, "SR: calling startStaServices"

    invoke-static {v1}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->startStaServicesDefer()V

    const-string v1, "SR: startStaServices returned"

    invoke-static {v1}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    :goto_2
    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/StateController;->getInstance()Lcom/sony/imaging/app/srctrl/util/StateController;

    move-result-object v1

    invoke-virtual {v1, v5}, Lcom/sony/imaging/app/srctrl/util/StateController;->setInitialWifiSetup(Z)V

    .line 175
    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/StateController;->getInstance()Lcom/sony/imaging/app/srctrl/util/StateController;

    move-result-object v1

    invoke-virtual {v1, v4}, Lcom/sony/imaging/app/srctrl/util/StateController;->setFatalError(Z)V

    .line 176
    const-string v1, "APP_NETWORK"

    const/4 v2, 0x0

    invoke-virtual {p0, v1, v2}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->addChildState(Ljava/lang/String;Landroid/os/Bundle;)Lcom/sony/imaging/app/fw/StateHandle;

    move-result-object v1

    iput-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->stateHandle:Lcom/sony/imaging/app/fw/StateHandle;

    .line 178
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->setKeysForLensCaution()V

    .line 181
    new-instance v0, Lcom/sony/imaging/app/srctrl/network/dd/DigitalImagingDeviceInfo;

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v1

    invoke-virtual {v1}, Landroid/app/Activity;->getApplicationContext()Landroid/content/Context;

    move-result-object v1

    invoke-direct {v0, v1}, Lcom/sony/imaging/app/srctrl/network/dd/DigitalImagingDeviceInfo;-><init>(Landroid/content/Context;)V

    .line 182
    .local v0, "digitalImagingDeviceInfo":Lcom/sony/imaging/app/srctrl/network/dd/DigitalImagingDeviceInfo;
    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "/data/data/"

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v2

    invoke-virtual {v2}, Landroid/app/Activity;->getPackageName()Ljava/lang/String;

    move-result-object v2

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Lcom/sony/imaging/app/srctrl/network/dd/DigitalImagingDeviceInfo;->createDigitalImagingDeviceInfoFile(Ljava/lang/String;)Z

    goto/16 :goto_0

    .line 169
    .end local v0    # "digitalImagingDeviceInfo":Lcom/sony/imaging/app/srctrl/network/dd/DigitalImagingDeviceInfo;
    :cond_3
    iput-boolean v4, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isEnableActionFiltered:Z

    .line 170
    sget-object v1, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v2, "Clean start Wi-Fi"

    invoke-static {v1, v2}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    .line 171
    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiManager:Landroid/net/wifi/WifiManager;

    invoke-virtual {v1, v5}, Landroid/net/wifi/WifiManager;->setWifiEnabled(Z)Z

    goto :goto_2
.end method

.method public setNetworkMode(I)V
    .locals 0

    iput p1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->networkMode:I

    return-void
.end method

.method public startStaServicesDefer()V
    .locals 4

    const-string v0, "SR: deferring startStaServices to next looper pass"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    new-instance v0, Landroid/os/Handler;

    invoke-direct {v0}, Landroid/os/Handler;-><init>()V

    new-instance v1, Lcom/sony/imaging/app/srctrl/StaRunnable;

    invoke-direct {v1, p0}, Lcom/sony/imaging/app/srctrl/StaRunnable;-><init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    invoke-virtual {v0, v1}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z

    return-void
.end method
