# -*- coding: utf-8 -*-
"""File logger (SLog) + heartbeat + crash capture for the camera patch.

All instrumentation writes to /mnt/sdcard/srctrl_debug.log (adia64-readable),
falling back to the app data dir if the sdcard mount rejects writes.
"""

SLOG_SMALI = r'''.class public Lcom/sony/imaging/app/srctrl/SLog;
.super Ljava/lang/Object;
.source "SLog.java"


# direct methods
.method public constructor <init>()V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method private static writeLine(Ljava/lang/String;Ljava/lang/String;)V
    .locals 4

    :try_start_0
    new-instance v0, Ljava/io/FileOutputStream;

    const/4 v1, 0x1

    invoke-direct {v0, p0, v1}, Ljava/io/FileOutputStream;-><init>(Ljava/lang/String;Z)V

    invoke-virtual {p1}, Ljava/lang/String;->getBytes()[B

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/io/FileOutputStream;->write([B)V

    const-string v1, "\n"

    invoke-virtual {v1}, Ljava/lang/String;->getBytes()[B

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/io/FileOutputStream;->write([B)V

    invoke-virtual {v0}, Ljava/io/FileOutputStream;->close()V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    :goto_0
    return-void

    :catch_0
    move-exception v2

    goto :goto_0
.end method

.method public static w(Ljava/lang/String;)V
    .locals 6

    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    new-instance v1, Ljava/text/SimpleDateFormat;

    const-string v2, "MM-dd HH:mm:ss.SSS"

    invoke-direct {v1, v2}, Ljava/text/SimpleDateFormat;-><init>(Ljava/lang/String;)V

    new-instance v2, Ljava/util/Date;

    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J

    move-result-wide v3

    invoke-direct {v2, v3, v4}, Ljava/util/Date;-><init>(J)V

    invoke-virtual {v1, v2}, Ljava/text/DateFormat;->format(Ljava/util/Date;)Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, " ["

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-static {}, Ljava/lang/Thread;->currentThread()Ljava/lang/Thread;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/Thread;->getName()Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "] "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    const-string v1, "/data/data/mod.sony.imaging.app.srctrl/srctrl_debug.log"

    invoke-static {v1, v0}, Lcom/sony/imaging/app/srctrl/SLog;->writeLine(Ljava/lang/String;Ljava/lang/String;)V

    const-string v1, "/mnt/sdcard/srctrl_debug.log"

    invoke-static {v1, v0}, Lcom/sony/imaging/app/srctrl/SLog;->writeLine(Ljava/lang/String;Ljava/lang/String;)V

    const-string v1, "/sdcard/srctrl_debug.log"

    invoke-static {v1, v0}, Lcom/sony/imaging/app/srctrl/SLog;->writeLine(Ljava/lang/String;Ljava/lang/String;)V

    const-string v1, "/mnt/wv_cache/srctrl_debug.log"

    invoke-static {v1, v0}, Lcom/sony/imaging/app/srctrl/SLog;->writeLine(Ljava/lang/String;Ljava/lang/String;)V

    new-instance v1, Ljava/io/File;

    const-string v2, "/data/data/mod.sony.imaging.app.srctrl/srctrl_debug.log"

    invoke-direct {v1, v2}, Ljava/io/File;-><init>(Ljava/lang/String;)V

    invoke-virtual {v1}, Ljava/io/File;->length()J

    move-result-wide v2

    const-wide/32 v4, 0x20000

    cmp-long v5, v2, v4

    if-lez v5, :cond_trim_skip

    invoke-virtual {v1}, Ljava/io/File;->delete()Z

    :cond_trim_skip
    return-void
.end method

.method public static tail()Ljava/lang/String;
    .locals 7

    :try_start_0
    new-instance v0, Ljava/io/File;

    const-string v1, "/data/data/mod.sony.imaging.app.srctrl/srctrl_debug.log"

    invoke-direct {v0, v1}, Ljava/io/File;-><init>(Ljava/lang/String;)V

    invoke-virtual {v0}, Ljava/io/File;->length()J

    move-result-wide v1

    long-to-int v3, v1

    new-array v4, v3, [B

    new-instance v5, Ljava/io/FileInputStream;

    invoke-direct {v5, v0}, Ljava/io/FileInputStream;-><init>(Ljava/io/File;)V

    invoke-virtual {v5, v4}, Ljava/io/FileInputStream;->read([B)I

    invoke-virtual {v5}, Ljava/io/FileInputStream;->close()V

    const/16 v5, 0xbb8

    sub-int v5, v3, v5

    const/4 v6, 0x0

    invoke-static {v5, v6}, Ljava/lang/Math;->max(II)I

    move-result v5

    sub-int v1, v3, v5

    new-instance v6, Ljava/lang/String;

    invoke-direct {v6, v4, v5, v1}, Ljava/lang/String;-><init>([BII)V

    return-object v6
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    :catch_0
    move-exception v0

    const-string v0, "(no log file)"

    return-object v0
.end method

.method public static wi(Ljava/lang/String;I)V
    .locals 2

    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    invoke-virtual {v0, p0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, ": "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    return-void
.end method

.method public static wt(Ljava/lang/String;Ljava/lang/String;)V
    .locals 2

    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    invoke-virtual {v0, p0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, ": "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    return-void
.end method
'''


HTTP_SMALI = r'''.class public Lcom/sony/imaging/app/srctrl/SLog$Http;
.super Ljava/lang/Object;
.source "SLog.java"

# interfaces
.implements Ljava/lang/Runnable;


# static fields
.field private static started:Z


# direct methods
.method public constructor <init>()V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static start()V
    .locals 3

    sget-boolean v0, Lcom/sony/imaging/app/srctrl/SLog$Http;->started:Z

    if-eqz v0, :cond_0

    return-void

    :cond_0
    const/4 v0, 0x1

    sput-boolean v0, Lcom/sony/imaging/app/srctrl/SLog$Http;->started:Z

    new-instance v0, Ljava/lang/Thread;

    new-instance v1, Lcom/sony/imaging/app/srctrl/SLog$Http;

    invoke-direct {v1}, Lcom/sony/imaging/app/srctrl/SLog$Http;-><init>()V

    invoke-direct {v0, v1}, Ljava/lang/Thread;-><init>(Ljava/lang/Runnable;)V

    const-string v1, "slog-http"

    invoke-virtual {v0, v1}, Ljava/lang/Thread;->setName(Ljava/lang/String;)V

    const/4 v1, 0x1

    invoke-virtual {v0, v1}, Ljava/lang/Thread;->setDaemon(Z)V

    invoke-virtual {v0}, Ljava/lang/Thread;->start()V

    const-string v1, "SR"

    const-string v2, "http log server started on port 8099"

    invoke-static {v1, v2}, Lcom/sony/imaging/app/srctrl/SLog;->wt(Ljava/lang/String;Ljava/lang/String;)V

    return-void
.end method

.method private static readLog()[B
    .locals 6

    :try_start_0
    new-instance v0, Ljava/io/File;

    const-string v1, "/data/data/mod.sony.imaging.app.srctrl/srctrl_debug.log"

    invoke-direct {v0, v1}, Ljava/io/File;-><init>(Ljava/lang/String;)V

    invoke-virtual {v0}, Ljava/io/File;->length()J

    move-result-wide v1

    long-to-int v1, v1

    new-array v2, v1, [B

    new-instance v3, Ljava/io/FileInputStream;

    invoke-direct {v3, v0}, Ljava/io/FileInputStream;-><init>(Ljava/io/File;)V

    const/4 v4, 0x0

    invoke-virtual {v3, v2, v4, v1}, Ljava/io/FileInputStream;->read([BII)I

    invoke-virtual {v3}, Ljava/io/FileInputStream;->close()V

    return-object v2
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    :catch_0
    move-exception v0

    const-string v0, "(no log yet)"

    invoke-virtual {v0}, Ljava/lang/String;->getBytes()[B

    move-result-object v0

    return-object v0
.end method

.method private static serve(Ljava/net/Socket;)V
    .locals 6

    :try_start_0
    invoke-virtual {p0}, Ljava/net/Socket;->getInputStream()Ljava/io/InputStream;

    move-result-object v0

    const/16 v1, 0x400

    new-array v1, v1, [B

    invoke-virtual {v0, v1}, Ljava/io/InputStream;->read([B)I

    invoke-static {}, Lcom/sony/imaging/app/srctrl/SLog$Http;->readLog()[B

    move-result-object v2

    invoke-virtual {p0}, Ljava/net/Socket;->getOutputStream()Ljava/io/OutputStream;

    move-result-object v3

    new-instance v4, Ljava/lang/StringBuilder;

    invoke-direct {v4}, Ljava/lang/StringBuilder;-><init>()V

    const-string v5, "HTTP/1.1 200 OK\r\nContent-Type: text/plain; charset=utf-8\r\nConnection: close\r\nContent-Length: "

    invoke-virtual {v4, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v4

    array-length v5, v2

    invoke-virtual {v4, v5}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v4

    const-string v5, "\r\n\r\n"

    invoke-virtual {v4, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v4

    invoke-virtual {v4}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v4

    invoke-virtual {v4}, Ljava/lang/String;->getBytes()[B

    move-result-object v4

    invoke-virtual {v3, v4}, Ljava/io/OutputStream;->write([B)V

    invoke-virtual {v3, v2}, Ljava/io/OutputStream;->write([B)V

    invoke-virtual {v3}, Ljava/io/OutputStream;->flush()V

    invoke-virtual {p0}, Ljava/net/Socket;->close()V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    :goto_0
    return-void

    :catch_0
    move-exception v0

    :try_start_1
    invoke-virtual {p0}, Ljava/net/Socket;->close()V
    :try_end_1
    .catch Ljava/lang/Throwable; {:try_start_1 .. :try_end_1} :catch_1

    goto :goto_0

    :catch_1
    move-exception v0

    goto :goto_0
.end method

.method public run()V
    .locals 2

    :try_start_0
    new-instance v0, Ljava/net/ServerSocket;

    const/16 v1, 0x1fa3

    invoke-direct {v0, v1}, Ljava/net/ServerSocket;-><init>(I)V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    :goto_0
    :try_start_1
    invoke-virtual {v0}, Ljava/net/ServerSocket;->accept()Ljava/net/Socket;

    move-result-object v1

    invoke-static {v1}, Lcom/sony/imaging/app/srctrl/SLog$Http;->serve(Ljava/net/Socket;)V
    :try_end_1
    .catch Ljava/lang/Throwable; {:try_start_1 .. :try_end_1} :catch_1

    goto :goto_0

    :catch_1
    move-exception v1

    goto :goto_0

    :catch_0
    move-exception v0

    return-void
.end method
'''


HEARTBEAT_SMALI = r'''.class public Lcom/sony/imaging/app/srctrl/SLog$Heartbeat;
.super Ljava/lang/Object;
.source "SLog.java"

# interfaces
.implements Ljava/lang/Runnable;


# static fields
.field private static count:I

.field private static started:Z


# direct methods
.method public constructor <init>()V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static start()V
    .locals 3

    sget-boolean v0, Lcom/sony/imaging/app/srctrl/SLog$Heartbeat;->started:Z

    if-eqz v0, :cond_0

    return-void

    :cond_0
    const/4 v0, 0x1

    sput-boolean v0, Lcom/sony/imaging/app/srctrl/SLog$Heartbeat;->started:Z

    new-instance v0, Ljava/lang/Thread;

    new-instance v1, Lcom/sony/imaging/app/srctrl/SLog$Heartbeat;

    invoke-direct {v1}, Lcom/sony/imaging/app/srctrl/SLog$Heartbeat;-><init>()V

    invoke-direct {v0, v1}, Ljava/lang/Thread;-><init>(Ljava/lang/Runnable;)V

    const-string v1, "slog-heartbeat"

    invoke-virtual {v0, v1}, Ljava/lang/Thread;->setName(Ljava/lang/String;)V

    const/4 v1, 0x1

    invoke-virtual {v0, v1}, Ljava/lang/Thread;->setDaemon(Z)V

    invoke-virtual {v0}, Ljava/lang/Thread;->start()V

    const-string v1, "SR"

    const-string v2, "heartbeat thread started"

    invoke-static {v1, v2}, Lcom/sony/imaging/app/srctrl/SLog;->wt(Ljava/lang/String;Ljava/lang/String;)V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 4

    :goto_0
    const-wide/16 v0, 0x1388

    :try_start_0
    invoke-static {v0, v1}, Ljava/lang/Thread;->sleep(J)V
    :try_end_0
    .catch Ljava/lang/InterruptedException; {:try_start_0 .. :try_end_0} :catch_0

    :goto_1
    sget v0, Lcom/sony/imaging/app/srctrl/SLog$Heartbeat;->count:I

    const/4 v2, 0x1

    add-int/2addr v0, v2

    sput v0, Lcom/sony/imaging/app/srctrl/SLog$Heartbeat;->count:I

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "heartbeat alive #"

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1, v0}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v1}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    goto :goto_0

    :catch_0
    move-exception v3

    goto :goto_1
.end method
'''


CRASH_BLOCK = '''    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "CRASH thread="

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {p1}, Ljava/lang/Thread;->getName()Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "\\n"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-static {p2}, Landroid/util/Log;->getStackTraceString(Ljava/lang/Throwable;)Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

'''


def method_span(text, signature):
    a = text.index(signature)
    b = text.index("\n.end method", a) + len("\n.end method")
    return a, b


def bump_locals(text, sig, old, new):
    a, b = method_span(text, sig)
    body = text[a:b]
    tgt = "    .locals %d\n" % old
    assert tgt in body, "locals %d not found in %s" % (old, sig)
    body = body.replace(tgt, "    .locals %d\n" % new, 1)
    return text[:a] + body + text[b:]


def ins_after(text, sig, anchor, add):
    a, b = method_span(text, sig)
    body = text[a:b]
    assert anchor in body, "anchor not found in %s: %r" % (sig, anchor[:60])
    body = body.replace(anchor, anchor + add, 1)
    return text[:a] + body + text[b:]


def write_slog_classes(work):
    d = work / "smali/com/sony/imaging/app/srctrl"
    d.mkdir(parents=True, exist_ok=True)
    (d / "SLog.smali").write_text(SLOG_SMALI, encoding="utf8")
    (d / "SLog$Heartbeat.smali").write_text(HEARTBEAT_SMALI, encoding="utf8")
    (d / "SLog$Http.smali").write_text(HTTP_SMALI, encoding="utf8")
    try:
        marker = d / ".slog_tag"
        marker.write_text("1", encoding="utf8")
    except OSError:
        pass


def patch_uncaught_handler(work):
    p = work / "smali/com/sony/imaging/app/fw/AppUncaughtExceptionHandler.smali"
    s = p.read_text(encoding="utf-8")
    sig = ".method public uncaughtException(Ljava/lang/Thread;Ljava/lang/Throwable;)V"
    a, b = method_span(s, sig)
    body = s[a:b]
    assert "    .prologue\n" in body
    body = body.replace("    .prologue\n", "    .prologue\n" + CRASH_BLOCK, 1)
    s = s[:a] + body + s[b:]
    p.write_text(s, encoding="utf-8")


def patch_slog_entries(text):
    W = 'invoke-static {v%d}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V'
    WI = 'invoke-static {v%d, %s}, Lcom/sony/imaging/app/srctrl/SLog;->wi(Ljava/lang/String;I)V'
    WT = 'invoke-static {v%d, v%s}, Lcom/sony/imaging/app/srctrl/SLog;->wt(Ljava/lang/String;Ljava/lang/String;)V'

    def entry(sig, old, new, anchor, lines):
        t = bump_locals(text_local[0], sig, old, new)
        add = "".join("    %s\n\n" % l for l in lines)
        text_local[0] = ins_after(t, sig, anchor, add)

    text_local = [text]

    entry(".method public constructor <init>()V", 1, 2,
          "    invoke-direct {p0}, Lcom/sony/imaging/app/fw/ContainerState;-><init>()V\n",
          ['const-string v1, "SR: SRCtrlRootState <init>"'] + [W % 1])

    entry(".method public onPause()V", 2, 3,
          "    .prologue\n    .line 196\n",
          ['const-string v2, "SR: onPause enter"'] + [W % 2])

    entry(".method private handleEvent(Landroid/content/Intent;)V", 5, 6,
          "    .line 213\n    .local v0, \"action\":Ljava/lang/String;\n",
          ['const-string v5, "event"'] + [WT % (5, 0)])

    entry(".method private handleWifiStateChanged(I)V", 7, 8,
          "    const/4 v3, 0x0\n\n    .line 235\n",
          ['const-string v7, "wifiStateChanged"'] + [WI % (7, "p1")])

    entry(".method private handleDirectStateChanged(II)V", 3, 4,
          "    .prologue\n    .line 289\n",
          ['const-string v3, "directStateChanged"'] + [WI % (3, "p2")])

    entry(".method private handleGroupCreateSuccess(Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;)V", 7, 8,
          "    .prologue\n    const/4 v6, 0x0\n",
          ['const-string v7, "SR: groupCreateSuccess enter"'] + [W % 7])

    text_local[0] = ins_after(text_local[0],
        ".method private handleGroupCreateSuccess(Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;)V",
        "    invoke-virtual {v2, v3, p0}, Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice;->enqueueStartServer(Lcom/sony/scalar/lib/ssdpdevice/v1_1/ServerConf;Lcom/sony/scalar/lib/ssdpdevice/v1_1/SsdpDevice$DdStatusListener;)Z\n\n    move-result v2\n",
        "    const-string v7, \"ssdp enqueueStartServer ret\"\n\n" + (WI % (7, "v2")) + "\n\n")

    text_local[0] = ins_after(text_local[0],
        ".method private handleGroupCreateSuccess(Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;)V",
        "    invoke-virtual {v2}, Lcom/sony/imaging/app/srctrl/webapi/util/WsController;->start()Z\n\n    move-result v2\n",
        "    const-string v7, \"wsController.start ret\"\n\n" + (WI % (7, "v2")) + "\n\n")

    entry(".method private handleGroupCreateFailure(I)V", 3, 4,
          "    .prologue\n",
          ['const-string v3, "groupCreateFailure err"'] + [WI % (3, "p1")])

    entry(".method private handleStationConnected(Ljava/lang/String;)V", 3, 4,
          "    .prologue\n    .line 439\n",
          ['const-string v3, "SR: stationConnected"'] + [W % 3])

    entry(".method private handleStationDisconnected(Ljava/lang/String;)V", 5, 6,
          "    .prologue\n    .line 398\n",
          ['const-string v5, "SR: stationDisconnected"'] + [W % 5])

    entry(".method private startGroupOwner()V", 8, 9,
          "    .prologue\n    .line 551\n",
          ['const-string v8, "SR: startGroupOwner enter"'] + [W % 8])

    entry(".method private goToFatalErrorState()V", 3, 4,
          "    .prologue\n    .line 629\n",
          ['const-string v3, "SR: goToFatalErrorState"'] + [W % 3])

    entry(".method private delayedGoToFatalErrorState()V", 4, 5,
          "    .prologue\n    .line 624\n",
          ['const-string v4, "SR: fatal error state in 5s"'] + [W % 4])

    entry(".method private invokeFinishProcess()V", 9, 10,
          "    .prologue\n    const/4 v8, 0x0\n",
          ['const-string v9, "SR: invokeFinishProcess"'] + [W % 9])

    entry(".method public notifyStatus(Lcom/sony/scalar/lib/ssdpdevice/v1_1/DdStatus;I)V", 3, 4,
          "    .prologue\n    .line 520\n",
          ['const-string v3, "SR: notifyStatus"'] + [W % 3])

    return text_local[0]
