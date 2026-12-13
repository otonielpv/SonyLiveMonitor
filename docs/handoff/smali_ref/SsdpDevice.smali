.class public Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;
.super Ljava/lang/Object;
.source "SsdpDevice.java"


# annotations
.annotation system Ldalvik/annotation/MemberClasses;
    value = {
        Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice$DdStatusListener;
    }
.end annotation


# static fields
.field public static final RETRY_INTERVAL:I = 0x3e8


# instance fields
.field private conf:Lcom/sony/scalar/lib/ssdpdevice/ServerConf;

.field private ipAddress:Ljava/lang/String;

.field private lock:Landroid/net/wifi/WifiManager$MulticastLock;

.field private statusListener:Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice$DdStatusListener;


# direct methods
.method public constructor <init>(Landroid/content/Context;Lcom/sony/scalar/lib/ssdpdevice/ServerConf;Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice$DdStatusListener;)V
    .locals 3
    .param p1, "context"    # Landroid/content/Context;
    .param p2, "conf"    # Lcom/sony/scalar/lib/ssdpdevice/ServerConf;
    .param p3, "listener"    # Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice$DdStatusListener;

    .prologue
    .line 27
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    .line 29
    iput-object p2, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->conf:Lcom/sony/scalar/lib/ssdpdevice/ServerConf;

    .line 30
    iput-object p3, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->statusListener:Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice$DdStatusListener;

    .line 33
    const-string v1, "wifi"

    invoke-virtual {p1, v1}, Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;

    move-result-object v0

    .line 32
    check-cast v0, Landroid/net/wifi/WifiManager;

    .line 34
    .local v0, "wifi":Landroid/net/wifi/WifiManager;
    if-eqz v0, :cond_0

    .line 35
    const-string v1, "fliing_lock"

    invoke-virtual {v0, v1}, Landroid/net/wifi/WifiManager;->createMulticastLock(Ljava/lang/String;)Landroid/net/wifi/WifiManager$MulticastLock;

    move-result-object v1

    iput-object v1, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->lock:Landroid/net/wifi/WifiManager$MulticastLock;

    .line 36
    iget-object v1, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->lock:Landroid/net/wifi/WifiManager$MulticastLock;

    const/4 v2, 0x1

    invoke-virtual {v1, v2}, Landroid/net/wifi/WifiManager$MulticastLock;->setReferenceCounted(Z)V

    .line 38
    :cond_0
    return-void
.end method

.method static synthetic access$0(Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;)Lcom/sony/scalar/lib/ssdpdevice/ServerConf;
    .locals 1

    .prologue
    .line 21
    iget-object v0, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->conf:Lcom/sony/scalar/lib/ssdpdevice/ServerConf;

    return-object v0
.end method

.method static synthetic access$1(Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;)Ljava/lang/String;
    .locals 1

    .prologue
    .line 22
    iget-object v0, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->ipAddress:Ljava/lang/String;

    return-object v0
.end method

.method static synthetic access$2(Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;)Landroid/net/wifi/WifiManager$MulticastLock;
    .locals 1

    .prologue
    .line 25
    iget-object v0, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->lock:Landroid/net/wifi/WifiManager$MulticastLock;

    return-object v0
.end method

.method static synthetic access$3(Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;ILjava/lang/String;)V
    .locals 0

    .prologue
    .line 135
    invoke-direct {p0, p1, p2}, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->notifyServerStatus(ILjava/lang/String;)V

    return-void
.end method

.method private getIpAddress()Ljava/lang/String;
    .locals 9

    .prologue
    const/4 v6, 0x0

    .line 148
    :try_start_0
    invoke-static {}, Ljava/net/NetworkInterface;->getNetworkInterfaces()Ljava/util/Enumeration;
    :try_end_0
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_0} :catch_0

    move-result-object v4

    .line 154
    .local v4, "interfaces":Ljava/util/Enumeration;, "Ljava/util/Enumeration<Ljava/net/NetworkInterface;>;"
    :cond_0
    invoke-interface {v4}, Ljava/util/Enumeration;->hasMoreElements()Z

    move-result v7

    if-nez v7, :cond_1

    .line 172
    const-string v7, "No available IP found "

    invoke-static {v7}, Lcom/sony/scalar/lib/ssdpdevice/DevLog;->d(Ljava/lang/String;)V

    move-object v0, v6

    .line 173
    .end local v4    # "interfaces":Ljava/util/Enumeration;, "Ljava/util/Enumeration<Ljava/net/NetworkInterface;>;"
    :goto_0
    return-object v0

    .line 149
    :catch_0
    move-exception v2

    .line 150
    .local v2, "e":Ljava/lang/Exception;
    invoke-virtual {v2}, Ljava/lang/Exception;->toString()Ljava/lang/String;

    move-result-object v7

    invoke-static {v7}, Lcom/sony/scalar/lib/ssdpdevice/DevLog;->e(Ljava/lang/String;)V

    move-object v0, v6

    .line 151
    goto :goto_0

    .line 155
    .end local v2    # "e":Ljava/lang/Exception;
    .restart local v4    # "interfaces":Ljava/util/Enumeration;, "Ljava/util/Enumeration<Ljava/net/NetworkInterface;>;"
    :cond_1
    invoke-interface {v4}, Ljava/util/Enumeration;->nextElement()Ljava/lang/Object;

    move-result-object v5

    check-cast v5, Ljava/net/NetworkInterface;

    .line 156
    .local v5, "network":Ljava/net/NetworkInterface;
    invoke-virtual {v5}, Ljava/net/NetworkInterface;->getInetAddresses()Ljava/util/Enumeration;

    move-result-object v1

    .line 158
    .local v1, "addresses":Ljava/util/Enumeration;, "Ljava/util/Enumeration<Ljava/net/InetAddress;>;"
    :cond_2
    invoke-interface {v1}, Ljava/util/Enumeration;->hasMoreElements()Z

    move-result v7

    if-eqz v7, :cond_0

    .line 159
    invoke-interface {v1}, Ljava/util/Enumeration;->nextElement()Ljava/lang/Object;

    move-result-object v3

    check-cast v3, Ljava/net/InetAddress;

    .line 161
    .local v3, "inetAddr":Ljava/net/InetAddress;
    instance-of v7, v3, Ljava/net/Inet4Address;

    if-eqz v7, :cond_2

    .line 163
    invoke-virtual {v3}, Ljava/net/InetAddress;->getHostAddress()Ljava/lang/String;

    move-result-object v0

    .line 164
    .local v0, "address":Ljava/lang/String;
    new-instance v7, Ljava/lang/StringBuilder;

    const-string v8, "IP found "

    invoke-direct {v7, v8}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v7, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v7

    invoke-virtual {v7}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v7

    invoke-static {v7}, Lcom/sony/scalar/lib/ssdpdevice/DevLog;->d(Ljava/lang/String;)V

    .line 165
    const-string v7, "127.0.0.1"

    invoke-virtual {v7, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v7

    if-nez v7, :cond_2

    .line 166
    const-string v7, "0.0.0.0"

    invoke-virtual {v7, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v7

    if-nez v7, :cond_2

    goto :goto_0
.end method

.method private notifyServerStatus(ILjava/lang/String;)V
    .locals 2
    .param p1, "id"    # I
    .param p2, "str"    # Ljava/lang/String;

    .prologue
    .line 136
    new-instance v0, Ljava/lang/StringBuilder;

    const-string v1, "Service callback: ID="

    invoke-direct {v0, v1}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "  Param="

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-static {v0}, Lcom/sony/scalar/lib/ssdpdevice/DevLog;->d(Ljava/lang/String;)V

    .line 137
    if-nez p1, :cond_0

    .line 138
    sget-object v0, Lcom/sony/scalar/lib/ssdpdevice/DdStatus;->OK:Lcom/sony/scalar/lib/ssdpdevice/DdStatus;

    invoke-direct {p0, v0}, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->notifyStatus(Lcom/sony/scalar/lib/ssdpdevice/DdStatus;)V

    .line 142
    :goto_0
    return-void

    .line 140
    :cond_0
    sget-object v0, Lcom/sony/scalar/lib/ssdpdevice/DdStatus;->ERROR_FROM_SERVICE:Lcom/sony/scalar/lib/ssdpdevice/DdStatus;

    invoke-direct {p0, v0, p1}, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->notifyStatus(Lcom/sony/scalar/lib/ssdpdevice/DdStatus;I)V

    goto :goto_0
.end method

.method private notifyStatus(Lcom/sony/scalar/lib/ssdpdevice/DdStatus;)V
    .locals 1
    .param p1, "status"    # Lcom/sony/scalar/lib/ssdpdevice/DdStatus;

    .prologue
    .line 126
    const/4 v0, 0x0

    invoke-direct {p0, p1, v0}, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->notifyStatus(Lcom/sony/scalar/lib/ssdpdevice/DdStatus;I)V

    .line 127
    return-void
.end method

.method private notifyStatus(Lcom/sony/scalar/lib/ssdpdevice/DdStatus;I)V
    .locals 1
    .param p1, "status"    # Lcom/sony/scalar/lib/ssdpdevice/DdStatus;
    .param p2, "opt"    # I

    .prologue
    .line 130
    iget-object v0, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->statusListener:Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice$DdStatusListener;

    if-eqz v0, :cond_0

    .line 131
    iget-object v0, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->statusListener:Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice$DdStatusListener;

    invoke-interface {v0, p1, p2}, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice$DdStatusListener;->notifyStatus(Lcom/sony/scalar/lib/ssdpdevice/DdStatus;I)V

    .line 133
    :cond_0
    return-void
.end method

.method private writeDescription(Ljava/lang/String;Ljava/lang/String;)Z
    .locals 10
    .param p1, "deviceDescription"    # Ljava/lang/String;
    .param p2, "filePath"    # Ljava/lang/String;

    .prologue
    const/4 v6, 0x0

    .line 178
    const/4 v2, 0x0

    .line 179
    .local v2, "fout":Ljava/io/FileOutputStream;
    const/4 v4, 0x0

    .line 182
    .local v4, "out":Ljava/io/BufferedWriter;
    :try_start_0
    new-instance v1, Ljava/io/File;

    invoke-direct {v1, p2}, Ljava/io/File;-><init>(Ljava/lang/String;)V

    .line 183
    .local v1, "file":Ljava/io/File;
    invoke-virtual {v1}, Ljava/io/File;->getParentFile()Ljava/io/File;

    move-result-object v7

    invoke-virtual {v7}, Ljava/io/File;->mkdir()Z

    .line 185
    new-instance v3, Ljava/io/FileOutputStream;

    const/4 v7, 0x0

    invoke-direct {v3, p2, v7}, Ljava/io/FileOutputStream;-><init>(Ljava/lang/String;Z)V
    :try_end_0
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_0} :catch_0

    .line 186
    .end local v2    # "fout":Ljava/io/FileOutputStream;
    .local v3, "fout":Ljava/io/FileOutputStream;
    :try_start_1
    new-instance v5, Ljava/io/BufferedWriter;

    new-instance v7, Ljava/io/OutputStreamWriter;

    const-string v8, "UTF-8"

    invoke-direct {v7, v3, v8}, Ljava/io/OutputStreamWriter;-><init>(Ljava/io/OutputStream;Ljava/lang/String;)V

    invoke-direct {v5, v7}, Ljava/io/BufferedWriter;-><init>(Ljava/io/Writer;)V
    :try_end_1
    .catch Ljava/lang/Exception; {:try_start_1 .. :try_end_1} :catch_1

    .line 187
    .end local v4    # "out":Ljava/io/BufferedWriter;
    .local v5, "out":Ljava/io/BufferedWriter;
    :try_start_2
    invoke-virtual {v5, p1}, Ljava/io/BufferedWriter;->write(Ljava/lang/String;)V

    .line 188
    invoke-virtual {v5}, Ljava/io/BufferedWriter;->flush()V

    .line 189
    invoke-virtual {v5}, Ljava/io/BufferedWriter;->close()V

    .line 190
    invoke-virtual {v3}, Ljava/io/FileOutputStream;->close()V
    :try_end_2
    .catch Ljava/lang/Exception; {:try_start_2 .. :try_end_2} :catch_2

    .line 198
    new-instance v6, Ljava/lang/StringBuilder;

    const-string v7, "DD created: "

    invoke-direct {v6, v7}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v6, p2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v6

    invoke-virtual {v6}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v6

    invoke-static {v6}, Lcom/sony/scalar/lib/ssdpdevice/DevLog;->d(Ljava/lang/String;)V

    .line 199
    const/4 v6, 0x1

    move-object v4, v5

    .end local v5    # "out":Ljava/io/BufferedWriter;
    .restart local v4    # "out":Ljava/io/BufferedWriter;
    move-object v2, v3

    .end local v1    # "file":Ljava/io/File;
    .end local v3    # "fout":Ljava/io/FileOutputStream;
    .restart local v2    # "fout":Ljava/io/FileOutputStream;
    :goto_0
    return v6

    .line 192
    :catch_0
    move-exception v0

    .line 193
    .local v0, "e":Ljava/lang/Exception;
    :goto_1
    new-instance v7, Ljava/lang/StringBuilder;

    const-string v8, "Can\'t create file: "

    invoke-direct {v7, v8}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v7, p2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v7

    invoke-virtual {v7}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v7

    invoke-static {v7}, Lcom/sony/scalar/lib/ssdpdevice/DevLog;->e(Ljava/lang/String;)V

    .line 194
    const/4 v7, 0x2

    new-instance v8, Ljava/lang/StringBuilder;

    const-string v9, "File write error: "

    invoke-direct {v8, v9}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    .line 195
    invoke-virtual {v8, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/Object;)Ljava/lang/StringBuilder;

    move-result-object v8

    invoke-virtual {v8}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v8

    .line 194
    invoke-direct {p0, v7, v8}, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->notifyServerStatus(ILjava/lang/String;)V

    goto :goto_0

    .line 192
    .end local v0    # "e":Ljava/lang/Exception;
    .end local v2    # "fout":Ljava/io/FileOutputStream;
    .restart local v1    # "file":Ljava/io/File;
    .restart local v3    # "fout":Ljava/io/FileOutputStream;
    :catch_1
    move-exception v0

    move-object v2, v3

    .end local v3    # "fout":Ljava/io/FileOutputStream;
    .restart local v2    # "fout":Ljava/io/FileOutputStream;
    goto :goto_1

    .end local v2    # "fout":Ljava/io/FileOutputStream;
    .end local v4    # "out":Ljava/io/BufferedWriter;
    .restart local v3    # "fout":Ljava/io/FileOutputStream;
    .restart local v5    # "out":Ljava/io/BufferedWriter;
    :catch_2
    move-exception v0

    move-object v4, v5

    .end local v5    # "out":Ljava/io/BufferedWriter;
    .restart local v4    # "out":Ljava/io/BufferedWriter;
    move-object v2, v3

    .end local v3    # "fout":Ljava/io/FileOutputStream;
    .restart local v2    # "fout":Ljava/io/FileOutputStream;
    goto :goto_1
.end method


# virtual methods
.method public startServer()Z
    .locals 4

    .prologue
    const/4 v0, 0x0

    .line 41
    const-string v1, "Starting service... "

    invoke-static {v1}, Lcom/sony/scalar/lib/ssdpdevice/DevLog;->d(Ljava/lang/String;)V

    .line 43
    invoke-direct {p0}, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->getIpAddress()Ljava/lang/String;

    move-result-object v1

    iput-object v1, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->ipAddress:Ljava/lang/String;

    .line 44
    iget-object v1, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->ipAddress:Ljava/lang/String;

    if-nez v1, :cond_1

    .line 105
    :cond_0
    :goto_0
    return v0

    .line 48
    :cond_1
    iget-object v1, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->conf:Lcom/sony/scalar/lib/ssdpdevice/ServerConf;

    iget-object v1, v1, Lcom/sony/scalar/lib/ssdpdevice/ServerConf;->descriptionFile:Ljava/lang/String;

    if-eqz v1, :cond_0

    .line 49
    iget-object v1, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->conf:Lcom/sony/scalar/lib/ssdpdevice/ServerConf;

    iget-object v1, v1, Lcom/sony/scalar/lib/ssdpdevice/ServerConf;->deviceDescription:Ljava/lang/String;

    if-eqz v1, :cond_0

    .line 50
    iget-object v1, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->conf:Lcom/sony/scalar/lib/ssdpdevice/ServerConf;

    iget-object v1, v1, Lcom/sony/scalar/lib/ssdpdevice/ServerConf;->descriptionPath:Ljava/lang/String;

    if-eqz v1, :cond_0

    .line 51
    iget-object v1, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->conf:Lcom/sony/scalar/lib/ssdpdevice/ServerConf;

    iget-object v1, v1, Lcom/sony/scalar/lib/ssdpdevice/ServerConf;->deviceDescription:Ljava/lang/String;

    .line 52
    new-instance v2, Ljava/lang/StringBuilder;

    iget-object v3, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->conf:Lcom/sony/scalar/lib/ssdpdevice/ServerConf;

    iget-object v3, v3, Lcom/sony/scalar/lib/ssdpdevice/ServerConf;->descriptionPath:Ljava/lang/String;

    invoke-static {v3}, Ljava/lang/String;->valueOf(Ljava/lang/Object;)Ljava/lang/String;

    move-result-object v3

    invoke-direct {v2, v3}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    iget-object v3, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->conf:Lcom/sony/scalar/lib/ssdpdevice/ServerConf;

    iget-object v3, v3, Lcom/sony/scalar/lib/ssdpdevice/ServerConf;->descriptionFile:Ljava/lang/String;

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v2

    .line 51
    invoke-direct {p0, v1, v2}, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->writeDescription(Ljava/lang/String;Ljava/lang/String;)Z

    move-result v1

    if-eqz v1, :cond_0

    .line 56
    new-instance v0, Ljava/lang/Thread;

    new-instance v1, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice$1;

    invoke-direct {v1, p0}, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice$1;-><init>(Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;)V

    invoke-direct {v0, v1}, Ljava/lang/Thread;-><init>(Ljava/lang/Runnable;)V

    .line 103
    invoke-virtual {v0}, Ljava/lang/Thread;->start()V

    .line 105
    const/4 v0, 0x1

    goto :goto_0
.end method

.method public stopServer()V
    .locals 3

    .prologue
    .line 109
    const-string v1, "Stop server..."

    invoke-static {v1}, Lcom/sony/scalar/lib/ssdpdevice/DevLog;->d(Ljava/lang/String;)V

    .line 112
    invoke-static {}, Lcom/sony/scalar/lib/devicediscover/ssdpdevice/SsdpDeviceJni;->finishServer()V

    .line 113
    const-string v1, "Done."

    invoke-static {v1}, Lcom/sony/scalar/lib/ssdpdevice/DevLog;->d(Ljava/lang/String;)V

    .line 115
    iget-object v1, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->lock:Landroid/net/wifi/WifiManager$MulticastLock;

    if-eqz v1, :cond_0

    .line 117
    :try_start_0
    iget-object v1, p0, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->lock:Landroid/net/wifi/WifiManager$MulticastLock;

    invoke-virtual {v1}, Landroid/net/wifi/WifiManager$MulticastLock;->release()V
    :try_end_0
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_0} :catch_0

    .line 122
    :cond_0
    :goto_0
    const/4 v1, 0x0

    const-string v2, "Stop server"

    invoke-direct {p0, v1, v2}, Lcom/sony/scalar/lib/ssdpdevice/SsdpDevice;->notifyServerStatus(ILjava/lang/String;)V

    .line 123
    return-void

    .line 118
    :catch_0
    move-exception v0

    .line 119
    .local v0, "e":Ljava/lang/Exception;
    new-instance v1, Ljava/lang/StringBuilder;

    const-string v2, "E lock.release "

    invoke-direct {v1, v2}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v0}, Ljava/lang/Exception;->toString()Ljava/lang/String;

    move-result-object v2

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v1}, Lcom/sony/scalar/lib/ssdpdevice/DevLog;->e(Ljava/lang/String;)V

    goto :goto_0
.end method
