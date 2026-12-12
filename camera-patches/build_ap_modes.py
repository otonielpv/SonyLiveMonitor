#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build camera-side dual-network-mode APK from the existing avContent patch.

Input : camera-patches/SonyLiveMonitor-a6000-avcontent.apk
Output: camera-patches/SonyLiveMonitor-a6000-avcontent-apmodes.apk

STA_KEEP selection (persistent Android system setting):
    settings put system mod_srctrl_network_mode sta_keep   # or 1
    settings put system mod_srctrl_network_mode p2p        # or 0 / unset

P2P remains the default. The original avContent patch (encodeAtPlay true,
movie model blacklist removal, mod.sony package, /sony/avContent) is the
input and is preserved byte-for-byte apart from the targeted smali edits.
"""

import argparse
import os
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE_APK = HERE / "SonyLiveMonitor-a6000-avcontent.apk"
OUT_APK = HERE / "SonyLiveMonitor-a6000-avcontent-apmodes.apk"
UNSIGNED_APK = HERE / "SonyLiveMonitor-a6000-avcontent-apmodes-unsigned.apk"
SIGNED_TMP = HERE / "SonyLiveMonitor-a6000-avcontent-apmodes-v1.apk"
SIGNER_JAVA = HERE / "SignV1.java"

ROOT_STATE = Path("smali/com/sony/imaging/app/srctrl/SRCtrlRootState.smali")
DD_STATE = Path("smali/com/sony/imaging/app/srctrl/network/dd/SRCtrlDeviceDescription.smali")


def run(*cmd, **kw):
    print("[+]", " ".join(str(x) for x in cmd))
    subprocess.run([str(x) for x in cmd], check=True, **kw)


def method_span(text, signature):
    a = text.index(signature)
    b = text.index("\n.end method", a) + len("\n.end method")
    return a, b


def replace_in_method(text, signature, old, new, count=1):
    a, b = method_span(text, signature)
    method = text[a:b]
    assert old in method, f"pattern not found in {signature}: {old[:70]!r}"
    method = method.replace(old, new, count)
    return text[:a] + method + text[b:]


def insert_helpers(text):
    anchor = ".method public onResume()V"
    assert anchor in text, "onResume anchor missing"
    helpers = r'''.method private maybeShowNetworkModeDialog()Z
    .locals 1

    .prologue
    iget v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->networkMode:I

    if-nez v0, :cond_0

    invoke-static {p0}, Lcom/sony/imaging/app/srctrl/NetworkModeDialog;->show(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    const/4 v0, 0x1

    return v0

    :cond_0
    const/4 v0, 0x0

    return v0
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
    invoke-direct {p0, v1}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->handleGroupCreateSuccess(Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;)V

    return-void
.end method

'''
    return text.replace(anchor, helpers + anchor, 1)


def patch_on_resume(text):
    sig = ".method public onResume()V"
    anchor = """    .line 163
    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiManager:Landroid/net/wifi/WifiManager;

    invoke-virtual {v1}, Landroid/net/wifi/WifiManager;->getWifiState()I
"""
    sta = """    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isStaMode()Z

    move-result v1

    if-eqz v1, :cond_p2p_wifi_check

    sget-object v1, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v2, "STA_KEEP: preserve existing Wi-Fi connection"

    invoke-static {v1, v2}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_sta_keep

    :cond_p2p_wifi_check
"""
    text = replace_in_method(text, sig, anchor, sta + anchor)

    marker = """    .line 174
    :goto_1
    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/StateController;->getInstance()Lcom/sony/imaging/app/srctrl/util/StateController;
"""
    replacement = """    .line 174
    :goto_sta_keep
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->startStaServices()V

    :goto_1
    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/StateController;->getInstance()Lcom/sony/imaging/app/srctrl/util/StateController;
"""
    return replace_in_method(text, sig, marker, replacement)


def patch_wifi_state(text):
    sig = ".method private handleWifiStateChanged(I)V"
    anchor = """    .line 242
    :cond_0
    iput-boolean v3, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    .line 243
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    invoke-interface {v0, v4}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->setDirectEnabled(Z)Z
"""
    replacement = """    .line 242
    :cond_0
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isStaMode()Z

    move-result v0

    if-eqz v0, :cond_p2p_direct

    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "STA_KEEP: skip setDirectEnabled(true)"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    :cond_p2p_direct
    iput-boolean v3, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    .line 243
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    invoke-interface {v0, v4}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->setDirectEnabled(Z)Z
"""
    return replace_in_method(text, sig, anchor, replacement)


def patch_direct_state(text):
    sig = ".method private handleDirectStateChanged(II)V"
    anchor = """    .line 297
    :cond_1
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->startGroupOwner()V
"""
    replacement = """    .line 297
    :cond_1
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isStaMode()Z

    move-result v0

    if-eqz v0, :cond_p2p_go

    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "STA_KEEP: skip startGroupOwner()"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_0

    :cond_p2p_go
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->startGroupOwner()V
"""
    return replace_in_method(text, sig, anchor, replacement)


def patch_group_failure(text):
    sig = ".method private handleGroupCreateFailure(I)V"
    anchor = """    .line 386
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isGroupCreateActionFiltered:Z
"""
    replacement = """    .line 386
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isStaMode()Z

    move-result v0

    if-eqz v0, :cond_p2p_group_fail

    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "STA_KEEP: ignore stale P2P group failure"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    return-void

    :cond_p2p_group_fail
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isGroupCreateActionFiltered:Z
"""
    return replace_in_method(text, sig, anchor, replacement)


def patch_finish(text):
    sig = ".method private invokeFinishProcess()V"
    anchor = """    .line 510
    .end local v1    # "startTime":J
    :cond_1
    iget-object v4, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;
"""
    replacement = """    .line 510
    .end local v1    # "startTime":J
    :cond_1
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isStaMode()Z

    move-result v4

    if-eqz v4, :cond_p2p_finish

    sget-object v4, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v5, "STA_KEEP: keep STA Wi-Fi enabled on exit"

    invoke-static {v4, v5}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    return-void

    :cond_p2p_finish
    iget-object v4, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;
"""
    return replace_in_method(text, sig, anchor, replacement)


def patch_dd_fallback(text):
    """In STA mode getMyDevice() may be unavailable; fall back to model.name."""
    sig = ".method private getFriendlyName()Ljava/lang/String;"
    anchor = """    :cond_0
    const/4 v2, 0x0

    goto :goto_0
.end method"""
    replacement = """    :cond_0
    const-string v2, "model.name"

    invoke-static {v2}, Lcom/sony/scalar/sysutil/ScalarProperties;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v2

    goto :goto_0
.end method"""
    return replace_in_method(text, sig, anchor, replacement)


def write_network_mode_dialog_classes(work):
    d = work / "smali/com/sony/imaging/app/srctrl"
    d.mkdir(parents=True, exist_ok=True)

    dialog = r'''.class public final Lcom/sony/imaging/app/srctrl/NetworkModeDialog;
.super Ljava/lang/Object;

.method public constructor <init>()V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static show(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 6

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v0

    new-instance v1, Landroid/app/AlertDialog$Builder;

    invoke-direct {v1, v0}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V

    const-string v2, "Network mode"

    invoke-virtual {v1, v2}, Landroid/app/AlertDialog$Builder;->setTitle(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    move-result-object v1

    const/4 v3, 0x2

    new-array v3, v3, [Ljava/lang/CharSequence;

    const/4 v4, 0x0

    const-string v5, "Keep current Wi-Fi (STA)"

    aput-object v5, v3, v4

    const/4 v4, 0x1

    const-string v5, "Wi-Fi Direct (P2P)"

    aput-object v5, v3, v4

    new-instance v4, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;

    invoke-direct {v4, p0}, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;-><init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    invoke-virtual {v1, v3, v4}, Landroid/app/AlertDialog$Builder;->setItems([Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object v1

    const/4 v3, 0x0

    invoke-virtual {v1, v3}, Landroid/app/AlertDialog$Builder;->setCancelable(Z)Landroid/app/AlertDialog$Builder;

    move-result-object v1

    invoke-virtual {v1}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;

    return-void
.end method
'''
    (d / "NetworkModeDialog.smali").write_text(dialog, encoding="utf8")

    listener = r'''.class final Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;
.super Ljava/lang/Object;

# instance fields
.field private final val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;


# direct methods
.method constructor <init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    return-void
.end method


# virtual methods
.method public onClick(Landroid/content/DialogInterface;I)V
    .locals 2

    const/4 v0, 0x1

    add-int v0, p2, v0

    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-virtual {v1, v0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->setNetworkMode(I)V

    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-virtual {v0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->onResume()V

    return-void
.end method
'''
    (d / "NetworkModeDialog$1.smali").write_text(listener, encoding="utf8")


def patch_state_field(text):
    anchor = ".field private bReceiver:Lcom/sony/imaging/app/srctrl/util/SafeBroadcastReceiver;"
    assert anchor in text, "state field anchor missing"
    field = ".field private networkMode:I\n\n"
    return text.replace(anchor, field + anchor, 1)


def patch_state_methods(text):
    anchor = ".method public onResume()V"
    assert anchor in text, "onResume anchor missing"
    setter = r'''.method public setNetworkMode(I)V
    .locals 0

    iput p1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->networkMode:I

    return-void
.end method

'''
    return text.replace(anchor, setter + anchor, 1)


def patch_on_resume_dialog(text):
    sig = ".method public onResume()V"
    anchor = """.method public onResume()V
    .locals 6

    .prologue
    const/4 v5, 0x1
"""
    replacement = """.method public onResume()V
    .locals 6

    .prologue
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->maybeShowNetworkModeDialog()Z

    move-result v0

    if-eqz v0, :cond_network_mode_chosen

    return-void

    :cond_network_mode_chosen
    const/4 v5, 0x1
"""
    return replace_in_method(text, sig, anchor, replacement)



def patch_tree(work):
    write_network_mode_dialog_classes(work)
    p = work / ROOT_STATE
    s = p.read_text(encoding="utf-8")
    original = s
    s = patch_state_field(s)
    s = patch_state_methods(s)
    s = insert_helpers(s)
    s = patch_on_resume_dialog(s)
    s = patch_on_resume(s)
    s = patch_wifi_state(s)
    s = patch_direct_state(s)
    s = patch_group_failure(s)
    s = patch_finish(s)
    assert s != original
    p.write_text(s, encoding="utf-8")

    p = work / DD_STATE
    s = p.read_text(encoding="utf-8")
    s = patch_dd_fallback(s)
    p.write_text(s, encoding="utf-8")
    print("[+] smali patched")


def verify(apk):
    with zipfile.ZipFile(apk) as z:
        dex = z.read("classes.dex")
        manifest = z.read("AndroidManifest.xml")
        package_utf16 = "mod.sony.imaging.app.srctrl".encode("utf-16le")
        assert package_utf16 in manifest, "package name missing from binary manifest"
        for token in (b"NetworkModeDialog", b"maybeShowNetworkModeDialog",
                      b"networkMode", b"STA_KEEP",
                      b"/sony/avContent", b"startGroupOwner", b"setDirectEnabled",
                      b"enqueueStartServer", b"encodeAtPlay"):
            assert token in dex, f"missing DEX token: {token!r}"
    print("[+] static verification passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apktool", default=os.environ.get("APKTOOL_JAR", r"D:/Project/SonyCamera/_tools/apktool/apktool.jar"))
    ap.add_argument("--java", default=os.environ.get("JAVA_EXE") or shutil.which("java"))
    ap.add_argument("--javac", default=os.environ.get("JAVAC_EXE") or shutil.which("javac"))
    ap.add_argument("--keytool", default=os.environ.get("KEYTOOL_EXE") or shutil.which("keytool"))
    ap.add_argument("--zipalign", default=os.environ.get("ZIPALIGN_EXE") or shutil.which("zipalign"))
    ap.add_argument("--keystore", default=str(HERE / "apmodes.keystore"))
    ap.add_argument("--keep-unsigned", action="store_true")
    args = ap.parse_args()

    assert BASE_APK.exists(), BASE_APK
    apktool = Path(args.apktool)
    assert apktool.exists(), apktool
    assert SIGNER_JAVA.exists(), SIGNER_JAVA
    for name in ("java", "javac", "keytool", "zipalign"):
        assert getattr(args, name), f"--{name} or {name.upper()}_EXE is required"

    jt = args.keytool
    za = Path(args.zipalign)
    ks = Path(args.keystore)

    if not ks.exists():
        run(jt, "-genkeypair", "-storetype", "JKS", "-alias", "apmodes", "-keyalg", "RSA",
            "-keysize", "2048", "-validity", "10000", "-keystore", ks, "-storepass", "apmodes",
            "-keypass", "apmodes", "-dname", "CN=SonyLiveMonitor AP modes")

    work = Path(tempfile.mkdtemp(prefix="apmodes-"))
    signclasses = work / "signclasses"
    signclasses.mkdir()
    try:
        base = [args.java, "-jar", str(apktool)] if args.java else [str(apktool)]
        run(*(base + ["d", "-r", "-f", "-o", str(work / "src"), str(BASE_APK)]))
        patch_tree(work / "src")
        run(*(base + ["b", "-f", "-o", str(UNSIGNED_APK), str(work / "src")]))
        run(args.javac, "-d", str(signclasses), str(SIGNER_JAVA))
        run(args.java, "-cp", str(signclasses), "SignV1", str(UNSIGNED_APK), str(SIGNED_TMP),
            str(ks), "apmodes", "apmodes")
        run(za, "-f", "4", str(SIGNED_TMP), str(OUT_APK))
        verify(OUT_APK)
        print("[+] wrote", OUT_APK)
    finally:
        shutil.rmtree(work, ignore_errors=True)
        SIGNED_TMP.unlink(missing_ok=True)
        if not args.keep_unsigned:
            UNSIGNED_APK.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
