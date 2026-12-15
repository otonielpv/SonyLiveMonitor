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
import re
import shutil
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

import _slog_patch

HERE = Path(__file__).resolve().parent
BASE_APK = HERE / "SonyLiveMonitor-a6000-avcontent.apk"
ORIGINAL_APK = HERE / "SmartRemote-a6000-original-v4.30.apk"
WIFI_ICON_RESOURCE = "res/drawable-notlong-nodpi/p_16_aa_parts_smartremote_wifi_evf.png"
OUT_APK = HERE / "SonyLiveMonitor-a6000-apmodes-K-memlog.apk"
UNSIGNED_APK = HERE / "SonyLiveMonitor-a6000-avcontent-apmodes-unsigned.apk"
SIGNED_TMP = HERE / "SonyLiveMonitor-a6000-avcontent-apmodes-v1.apk"
SIGNER_JAVA = HERE / "SignV1.java"

ROOT_STATE = Path("smali/com/sony/imaging/app/srctrl/SRCtrlRootState.smali")
DD_STATE = Path("smali/com/sony/imaging/app/srctrl/network/dd/SRCtrlDeviceDescription.smali")
ROOT_FACTORY = Path("smali/com/sony/imaging/app/srctrl/Factory$RootStateFactory.smali")
MODESELECT_DIR = Path("smali/com/sony/imaging/app/srctrl/network/modeselect")

NATIVE_UI = False

# Native (ScalarUI MenuListView) network-mode picker: title + STA label per
# camera locale; the P2P label is a technical term Sony keeps untranslated.
NATIVE_STRINGS = {
    "": ("Network mode", "Keep current Wi-Fi (STA)"),
    "ar": ("وضع الشبكة", "استخدام Wi-Fi الحالي (STA)"),
    "bg": ("Мрежов режим", "Текущата Wi-Fi мрежа (STA)"),
    "cs": ("Režim sítě", "Použít aktuální Wi-Fi (STA)"),
    "da": ("Netværkstilstand", "Brug nuværende Wi-Fi (STA)"),
    "de": ("Netzwerkmodus", "Aktuelles WLAN verwenden (STA)"),
    "el": ("Λειτουργία δικτύου", "Χρήση τρέχοντος Wi-Fi (STA)"),
    "es": ("Modo de red", "Usar la red Wi-Fi actual (STA)"),
    "fa": ("حالت شبکه", "استفاده از Wi-Fi فعلی (STA)"),
    "fi": ("Verkkotila", "Käytä nykyistä Wi-Fi-yhteyttä (STA)"),
    "fr": ("Mode réseau", "Utiliser le réseau Wi-Fi actuel (STA)"),
    "fr_CA": ("Mode réseau", "Utiliser le réseau Wi-Fi actuel (STA)"),
    "hr": ("Mrežni način", "Koristi trenutnu Wi-Fi mrežu (STA)"),
    "hu": ("Hálózati mód", "Jelenlegi Wi-Fi használata (STA)"),
    "in": ("Mode jaringan", "Gunakan Wi-Fi saat ini (STA)"),
    "it": ("Modalità rete", "Usa la rete Wi-Fi attuale (STA)"),
    "ja": ("ネットワークモード", "現在のWi-Fiを使う（STA）"),
    "ko": ("네트워크 모드", "현재 Wi-Fi 사용 (STA)"),
    "ms": ("Mod rangkaian", "Guna Wi-Fi semasa (STA)"),
    "nl": ("Netwerkmodus", "Huidige wifi gebruiken (STA)"),
    "no": ("Nettverksmodus", "Bruk gjeldende Wi-Fi (STA)"),
    "pl": ("Tryb sieci", "Użyj bieżącej sieci Wi-Fi (STA)"),
    "pt": ("Modo de rede", "Usar a rede Wi-Fi atual (STA)"),
    "pt_BR": ("Modo de rede", "Usar a rede Wi-Fi atual (STA)"),
    "ro": ("Mod rețea", "Utilizare rețeaua Wi-Fi actuală (STA)"),
    "ru": ("Режим сети", "Использовать текущую сеть Wi-Fi (STA)"),
    "sv": ("Nätverksläge", "Använd aktuellt Wi-Fi (STA)"),
    "th": ("โหมดเครือข่าย", "ใช้ Wi-Fi ปัจจุบัน (STA)"),
    "tr": ("Ağ modu", "Geçerli Wi-Fi ağını kullan (STA)"),
    "uk": ("Режим мережі", "Використовувати поточну мережу Wi-Fi (STA)"),
    "vi": ("Chế độ mạng", "Dùng Wi-Fi hiện tại (STA)"),
    "zh_CN": ("网络方式选择", "保持当前 Wi-Fi 连接（STA）"),
    "zh_TW": ("網路方式選擇", "保持目前 Wi-Fi 連線（STA）"),
    "zh_HK": ("網路方式選擇", "保持目前 Wi-Fi 連線（STA）"),
}
P2P_LABEL = "Wi-Fi Direct (P2P)"


def run(*cmd, **kw):
    print("[+]", " ".join(str(x) for x in cmd))
    subprocess.run([str(x) for x in cmd], check=True, **kw)


def restore_native_ui_icon(work):
    """Restore the visible Wi-Fi icon from the original Smart Remote APK.

    The patched avContent base carries a 1x1 transparent placeholder at this
    resource, so copy the original bitmap over both drawable variants and
    reference it by resource ID; no external asset or generated PNG is used.
    """
    with zipfile.ZipFile(ORIGINAL_APK) as z:
        wifi_icon = z.read(WIFI_ICON_RESOURCE)
    assert wifi_icon[:8] == b"\x89PNG\r\n\x1a\n", "original Wi-Fi icon is not a PNG"
    assert struct.unpack(">II", wifi_icon[16:24]) == (44, 22), \
        "unexpected original Wi-Fi icon size"
    targets = (
        work / "res/drawable-notlong-nodpi/p_16_aa_parts_smartremote_wifi_evf.png",
        work / "res/drawable-long-nodpi/p_16_aa_parts_smartremote_wifi_evf.png",
    )
    for target in targets:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(wifi_icon)
    print("[+] native UI icon restored from original APK resource")


def replace_native_ui_icon_in_apk(apk):
    """Replace both PNG zip entries after Apktool's raw resources.arsc build."""
    with zipfile.ZipFile(ORIGINAL_APK) as original:
        wifi_icon = original.read(WIFI_ICON_RESOURCE)
    targets = {
        "res/drawable-notlong-nodpi/p_16_aa_parts_smartremote_wifi_evf.png",
        "res/drawable-long-nodpi/p_16_aa_parts_smartremote_wifi_evf.png",
    }
    rewritten = Path(apk).with_name(Path(apk).stem + "-resources.apk")
    try:
        with zipfile.ZipFile(apk, "r") as src, zipfile.ZipFile(rewritten, "w") as dst:
            found = set()
            for info in src.infolist():
                data = wifi_icon if info.filename in targets else src.read(info.filename)
                if info.filename in targets:
                    found.add(info.filename)
                dst.writestr(info, data)
        assert found == targets, f"missing icon resources in built APK: {targets - found}"
        rewritten.replace(apk)
    finally:
        rewritten.unlink(missing_ok=True)
    print("[+] native UI icon PNGs replaced in built APK")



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
    .locals 4

    .prologue
    iget v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->networkMode:I

    if-eqz v0, :cond_detect

    const/4 v1, 0x1

    if-eq v0, v1, :cond_sta

    const/4 v0, 0x0

    return v0

    :cond_sta
    const/4 v0, 0x1

    return v0

    :cond_detect
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiManager:Landroid/net/wifi/WifiManager;

    if-eqz v0, :cond_p2p

    invoke-virtual {v0}, Landroid/net/wifi/WifiManager;->getConnectionInfo()Landroid/net/wifi/WifiInfo;

    move-result-object v0

    if-eqz v0, :cond_p2p

    invoke-virtual {v0}, Landroid/net/wifi/WifiInfo;->getSSID()Ljava/lang/String;

    move-result-object v0

    if-eqz v0, :cond_p2p

    const-string v1, "<unknown ssid>"

    invoke-virtual {v0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-nez v1, :cond_p2p

    const-string v1, "<no ssid>"

    invoke-virtual {v0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-nez v1, :cond_p2p

    const-string v1, ""

    invoke-virtual {v0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-nez v1, :cond_p2p

    const/4 v1, 0x1

    iput v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->networkMode:I

    const-string v1, "SR: auto-detected STA (AP already associated), mode=1"

    invoke-static {v1}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    const/4 v0, 0x1

    return v0

    :cond_p2p
    const/4 v1, 0x2

    iput v1, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->networkMode:I

    const-string v1, "SR: auto-detected P2P (no AP), mode=2"

    invoke-static {v1}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    const/4 v0, 0x0

    return v0
.end method

.method private startStaServices()V
    .locals 4

    .prologue
    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "STA_KEEP: broadcast fabricated GROUP_CREATE_SUCCESS"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    const/4 v0, 0x0

    iput-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isGroupCreateActionFiltered:Z

    iput-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    const-string v0, "SR: STA broadcasting fabricated GROUP_CREATE_SUCCESS"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "DIRECT-00000"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "model.name"

    invoke-static {v1}, Lcom/sony/scalar/sysutil/ScalarProperties;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    if-eqz v1, :cond_sony

    invoke-virtual {v1}, Ljava/lang/String;->isEmpty()Z

    move-result v2

    if-eqz v2, :cond_append

    :cond_sony
    const-string v1, "SONY"

    :cond_append
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    :goto_have_ssid
    new-instance v1, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;

    invoke-direct {v1}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;-><init>()V

    invoke-virtual {v1, v0}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;->setSsid(Ljava/lang/String;)V

    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->staIp:Ljava/lang/String;

    if-eqz v0, :cond_psk_empty

    invoke-virtual {v1, v0}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;->setPreSharedKey(Ljava/lang/String;)V

    goto :goto_psk_done

    :cond_psk_empty
    const-string v0, ""

    invoke-virtual {v1, v0}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pConfiguration;->setPreSharedKey(Ljava/lang/String;)V

    :goto_psk_done

    new-instance v2, Landroid/content/Intent;

    sget-object v0, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->GROUP_CREATE_SUCCESS_ACTION:Ljava/lang/String;

    invoke-direct {v2, v0}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V

    const-string v0, "direct_config"

    invoke-virtual {v2, v0, v1}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Landroid/os/Parcelable;)Landroid/content/Intent;

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v0

    invoke-virtual {v0, v2}, Landroid/app/Activity;->sendBroadcast(Landroid/content/Intent;)V

    const-string v0, "SR: STA broadcast sent"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    return-void
.end method

.method private startStaConnect()V
    .locals 4

    .prologue
    const-string v0, "SR: STA connect phase A"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiManager:Landroid/net/wifi/WifiManager;

    invoke-virtual {v0}, Landroid/net/wifi/WifiManager;->getWifiState()I

    move-result v1

    const/4 v2, 0x3

    if-eq v1, v2, :cond_sta_wifi_on

    const-string v0, "SR: STA enabling Wi-Fi, waiting for WIFI_STATE_ENABLED"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiManager:Landroid/net/wifi/WifiManager;

    const/4 v2, 0x1

    invoke-virtual {v0, v2}, Landroid/net/wifi/WifiManager;->setWifiEnabled(Z)Z

    return-void

    :cond_sta_wifi_on
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->connectStaPhase2()V

    return-void
.end method

.method private connectStaPhase2()V
    .locals 6

    .prologue
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->staPhaseB:Z

    if-eqz v0, :cond_do_phaseb

    const-string v0, "SR: STA phase B already ran, skip"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    return-void

    :cond_do_phaseb
    const/4 v0, 0x1

    iput-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->staPhaseB:Z

    const-string v0, "SR: STA connect phase B (system auto-reconnect + poll)"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    :cond_sta_launch_ui
    const-string v0, "SR: STA no IP yet - poll starts, WifiSettings after 30s"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    new-instance v2, Landroid/os/Handler;

    invoke-direct {v2}, Landroid/os/Handler;-><init>()V

    new-instance v3, Lcom/sony/imaging/app/srctrl/StaConnectPoll;

    invoke-direct {v3, v2, p0}, Lcom/sony/imaging/app/srctrl/StaConnectPoll;-><init>(Landroid/os/Handler;Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    const-wide/16 v4, 0x7d0

    invoke-virtual {v2, v3, v4, v5}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    return-void
.end method

.method static synthetic access$staStart(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 0

    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->startStaServices()V

    return-void
.end method

.method static synthetic access$staFatal(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 0

    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->goToFatalErrorState()V

    return-void
.end method

.method private launchWifiSettings()V
    .locals 5

    const-string v0, "SR: launching WifiSettings (ScalarAMarket style)"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    :try_start_0
    new-instance v0, Landroid/content/Intent;

    const-string v1, "com.sony.scalar.app.wifisettings.WifiSettings"

    invoke-direct {v0, v1}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V

    new-instance v1, Landroid/content/ComponentName;

    const-string v2, "com.sony.scalar.app.wifisettings"

    const-string v3, "com.sony.scalar.app.wifisettings.WifiSettingsActivity"

    invoke-direct {v1, v2, v3}, Landroid/content/ComponentName;-><init>(Ljava/lang/String;Ljava/lang/String;)V

    invoke-virtual {v0, v1}, Landroid/content/Intent;->setComponent(Landroid/content/ComponentName;)Landroid/content/Intent;

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v1

    invoke-virtual {v1, v0}, Landroid/app/Activity;->startActivity(Landroid/content/Intent;)V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    :goto_0
    return-void

    :catch_0
    move-exception v0

    invoke-virtual {v0}, Ljava/lang/Throwable;->toString()Ljava/lang/String;

    move-result-object v1

    const-string v2, "SR: WifiSettings launch failed"

    invoke-static {v2, v1}, Lcom/sony/imaging/app/srctrl/SLog;->wt(Ljava/lang/String;Ljava/lang/String;)V

    goto :goto_0
.end method

.method static synthetic access$launchSettings(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 0

    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->launchWifiSettings()V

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

    const-string v1, "STA: onResume wifi branch - preserving connection"

    invoke-static {v1}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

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
    const-string v1, "SR: STA mode selected - startStaConnect"

    invoke-static {v1}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->startStaConnect()V

    :goto_1
    invoke-static {}, Lcom/sony/imaging/app/srctrl/util/StateController;->getInstance()Lcom/sony/imaging/app/srctrl/util/StateController;
"""
    return replace_in_method(text, sig, marker, replacement)


def patch_wifi_state(text):
    sig = ".method private handleWifiStateChanged(I)V"
    anchor = """    .line 239
    :pswitch_0
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isEnableActionFiltered:Z

    if-eqz v0, :cond_0
"""
    replacement = """    .line 239
    :pswitch_0
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isStaMode()Z

    move-result v0

    if-eqz v0, :cond_nosta

    const-string v0, "SR: STA WIFI_STATE_ENABLED - clear filter, connectStaPhase2"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    const/4 v0, 0x0

    iput-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isEnableActionFiltered:Z

    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->connectStaPhase2()V

    goto :goto_0

    :cond_nosta
    iget-boolean v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isEnableActionFiltered:Z

    if-eqz v0, :cond_0
"""
    text = replace_in_method(text, sig, anchor, replacement)
    anchor2 = """    .line 242
    :cond_0
    iput-boolean v3, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    .line 243
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    invoke-interface {v0, v4}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->setDirectEnabled(Z)Z
"""
    replacement2 = """    .line 242
    :cond_0
    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isStaMode()Z

    move-result v0

    if-eqz v0, :cond_p2p_direct

    sget-object v0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->TAG:Ljava/lang/String;

    const-string v1, "STA_KEEP: skip setDirectEnabled(true)"

    invoke-static {v0, v1}, Landroid/util/Log;->v(Ljava/lang/String;Ljava/lang/String;)I

    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->connectStaPhase2()V

    goto :goto_0

    :cond_p2p_direct
    iput-boolean v3, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isRetrying:Z

    .line 243
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->wifiP2pManager:Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;

    invoke-interface {v0, v4}, Lcom/sony/imaging/app/srctrl/network/wifiWrapper/WifiP2pManagerFactory$IWifiP2pManager;->setDirectEnabled(Z)Z
"""
    return replace_in_method(text, sig, anchor2, replacement2)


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


def patch_dialog_relog(text):
    """Variant: dialog click logs selected mode then just logs; no onResume re-entry.
    Application re-enters onResume naturally when dialog dismisses? No - the
    framework does not; so this variant only makes sense combined with a
    delayed-post re-entry. Provided for isolating re-entry as crash cause."""
    return text


def write_network_mode_dialog_classes(work, reentry="direct"):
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

    const-string v0, "SR: NetworkModeDialog.show enter"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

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

.method public static showLog(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 6

    const-string v0, "SR: NetworkModeDialog.showLog enter"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v0

    if-eqz v0, :cond_0

    new-instance v1, Landroid/app/AlertDialog$Builder;

    invoke-direct {v1, v0}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V

    const-string v2, "SRCTRL LOG TAIL"

    invoke-virtual {v1, v2}, Landroid/app/AlertDialog$Builder;->setTitle(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    move-result-object v1

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V

    const-string v3, "OK - close log\n"

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-static {}, Lcom/sony/imaging/app/srctrl/SLog;->tail()Ljava/lang/String;

    move-result-object v3

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v2

    const-string v3, "\n"

    invoke-virtual {v2, v3}, Ljava/lang/String;->split(Ljava/lang/String;)[Ljava/lang/String;

    move-result-object v2

    new-instance v3, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$3;

    invoke-direct {v3}, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$3;-><init>()V

    invoke-virtual {v1, v2, v3}, Landroid/app/AlertDialog$Builder;->setItems([Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object v1

    const/4 v3, 0x0

    invoke-virtual {v1, v3}, Landroid/app/AlertDialog$Builder;->setCancelable(Z)Landroid/app/AlertDialog$Builder;

    move-result-object v1

    invoke-virtual {v1}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;

    :cond_0
    return-void
.end method

.method public static showLogDismiss(Landroid/content/DialogInterface;)V
    .locals 2

    const-string v0, "SR: log tail dialog dismissed by user"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    invoke-interface {p0}, Landroid/content/DialogInterface;->dismiss()V

    return-void
.end method
'''
    (d / "NetworkModeDialog.smali").write_text(dialog, encoding="utf8")

    dismiss = r'''.class final Lcom/sony/imaging/app/srctrl/NetworkModeDialog$3;
.super Ljava/lang/Object;

# direct methods
.method public constructor <init>()V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public onClick(Landroid/content/DialogInterface;I)V
    .locals 1

    invoke-static {p1}, Lcom/sony/imaging/app/srctrl/NetworkModeDialog;->showLogDismiss(Landroid/content/DialogInterface;)V

    return-void
.end method
'''
    (d / "NetworkModeDialog$3.smali").write_text(dismiss, encoding="utf8")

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

    const-string v0, "SR: dialog clicked"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "SR: selected item index "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    const/4 v0, 0x1

    add-int v0, p2, v0

    iget-object v1, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-virtual {v1, v0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->setNetworkMode(I)V

    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-virtual {v0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->onResume()V

    return-void
.end method
'''
    if reentry == "post":
        tail = """    new-instance v0, Landroid/os/Handler;

    invoke-direct {v0}, Landroid/os/Handler;-><init>()V

    new-instance v1, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$2;

    iget-object v2, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-direct {v1, v0, v2}, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$2;-><init>(Landroid/os/Handler;Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    const-wide/16 v2, 0x1f4

    invoke-virtual {v0, v1, v2, v3}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    return-void
.end method
"""
    else:
        tail = """    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-virtual {v0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->onResume()V

    return-void
.end method
"""
    listener = listener.replace('''    invoke-virtual {v0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->onResume()V

    return-void
.end method
''', tail)

    if reentry == "post":
        listener2 = r'''.class final Lcom/sony/imaging/app/srctrl/NetworkModeDialog$2;
.super Ljava/lang/Object;

# interfaces
.implements Ljava/lang/Runnable;

# instance fields
.field private final val$handler:Landroid/os/Handler;

.field private final val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;


# direct methods
.method constructor <init>(Landroid/os/Handler;Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 0

    iput-object p1, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$2;->val$handler:Landroid/os/Handler;

    iput-object p2, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$2;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 2

    const-string v0, "SR: postDelayed re-entry firing"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$2;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-virtual {v0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->onResume()V

    return-void
.end method
'''
        (d / "NetworkModeDialog$2.smali").write_text(listener2, encoding="utf8")

    (d / "NetworkModeDialog$1.smali").write_text(listener, encoding="utf8")


def patch_state_field(text, preset=0):
    anchor = ".field private bReceiver:Lcom/sony/imaging/app/srctrl/util/SafeBroadcastReceiver;"
    assert anchor in text, "state field anchor missing"
    field = ".field private networkMode:I\n\n.field private staPhaseB:Z\n\n.field public static staIp:Ljava/lang/String;\n\n"
    return text.replace(anchor, field + anchor, 1)


def patch_state_init_preset(text, preset):
    """Set networkMode in <init> so the dialog never shows (--preset builds)."""
    if not preset:
        return text
    sig = ".method public constructor <init>()V"
    anchor = """    const/4 v0, 0x4

    iput v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->curWifiMgrState:I
"""
    ins = """    const/4 v0, 0x%x

    iput v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->networkMode:I

    const-string v0, "SR: preset networkMode=%d (no dialog)"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

""" % (preset, preset)
    return replace_in_method(text, sig, anchor, ins + anchor)


STA_RUNNABLE_SMALI = r'''.class public final Lcom/sony/imaging/app/srctrl/StaRunnable;
.super Ljava/lang/Object;
.source "StaRunnable.java"

# interfaces
.implements Ljava/lang/Runnable;

# instance fields
.field private final val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;


# direct methods
.method public constructor <init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/sony/imaging/app/srctrl/StaRunnable;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    return-void
.end method


# virtual methods
.method public run()V
    .locals 2

    const-string v0, "SR: deferred startStaServices running"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/StaRunnable;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->access$staStart(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    const-string v0, "SR: deferred startStaServices returned"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    return-void
.end method
'''


def patch_sta_defer(work, text):
    """STA mode: run startStaServices (and the whole server-start chain) after
    onResume has returned, mirroring the stock async broadcast timing."""
    d = work / "smali/com/sony/imaging/app/srctrl"
    (d / "StaRunnable.smali").write_text(STA_RUNNABLE_SMALI, encoding="utf8")

    # replace the onResume call site FIRST (only occurrence at this point),
    # then insert the new methods - otherwise the inserted accessor body
    # itself matches the call-site pattern and gets rewritten instead.
    sig = "invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->startStaServices()V"
    assert sig in text, "startStaServices call site missing"
    text = text.replace(sig,
        "invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->startStaServicesDefer()V", 1)

    anchor = ".method public onResume()V"
    assert anchor in text, "onResume anchor missing"
    methods = r'''.method public startStaServicesDefer()V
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

.method static synthetic access$staStart(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 0

    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->startStaServices()V

    return-void
.end method

'''
    text = text.replace(anchor, methods + anchor, 1)
    return text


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


def patch_on_resume_head(text):
    sig = ".method public onResume()V"
    anchor = """.method public onResume()V
    .locals 6

    .prologue
    const/4 v5, 0x1
"""
    head = """.method public onResume()V
    .locals 7

    .prologue
    invoke-static {}, Lcom/sony/imaging/app/srctrl/SLog$Writer;->start()V

    invoke-static {}, Lcom/sony/imaging/app/srctrl/SLog$Heartbeat;->start()V

    invoke-static {}, Lcom/sony/imaging/app/srctrl/SLog$Http;->start()V

    const-string v6, "SR: onResume enter"

    invoke-static {v6}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->maybeShowNetworkModeDialog()Z

    move-result v6

    if-eqz v6, :cond_nm_chosen

    const-string v6, "SR: dialog shown, onResume deferred"

    invoke-static {v6}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    return-void

    :cond_nm_chosen
    const/4 v5, 0x1
"""
    return replace_in_method(text, sig, anchor, head)



STA_CONNECT_POLL_SMALI = r'''.class public Lcom/sony/imaging/app/srctrl/StaConnectPoll;
.super Ljava/lang/Object;
.source "StaConnectPoll.java"

# interfaces
.implements Ljava/lang/Runnable;

# instance fields
.field private handler:Landroid/os/Handler;

.field private state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

.field private tries:I


# direct methods
.method public constructor <init>(Landroid/os/Handler;Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 0

    iput-object p1, p0, Lcom/sony/imaging/app/srctrl/StaConnectPoll;->handler:Landroid/os/Handler;

    iput-object p2, p0, Lcom/sony/imaging/app/srctrl/StaConnectPoll;->state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 7

    :try_start_0
    invoke-static {}, Ljava/net/NetworkInterface;->getNetworkInterfaces()Ljava/util/Enumeration;

    move-result-object v0

    :goto_scan
    invoke-interface {v0}, Ljava/util/Enumeration;->hasMoreElements()Z

    move-result v1

    if-eqz v1, :cond_retry

    invoke-interface {v0}, Ljava/util/Enumeration;->nextElement()Ljava/lang/Object;

    move-result-object v1

    check-cast v1, Ljava/net/NetworkInterface;

    invoke-virtual {v1}, Ljava/net/NetworkInterface;->getName()Ljava/lang/String;

    move-result-object v2

    const-string v3, "lo"

    invoke-virtual {v2, v3}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :goto_scan

    invoke-virtual {v1}, Ljava/net/NetworkInterface;->getInetAddresses()Ljava/util/Enumeration;

    move-result-object v2

    :goto_addr
    invoke-interface {v2}, Ljava/util/Enumeration;->hasMoreElements()Z

    move-result v3

    if-eqz v3, :goto_scan

    invoke-interface {v2}, Ljava/util/Enumeration;->nextElement()Ljava/lang/Object;

    move-result-object v3

    instance-of v4, v3, Ljava/net/Inet4Address;

    if-eqz v4, :goto_addr

    check-cast v3, Ljava/net/Inet4Address;

    invoke-virtual {v3}, Ljava/net/Inet4Address;->getHostAddress()Ljava/lang/String;

    move-result-object v5

    invoke-virtual {v3}, Ljava/net/Inet4Address;->isLoopbackAddress()Z

    move-result v3

    if-nez v3, :goto_addr

    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    sput-object v5, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->staIp:Ljava/lang/String;

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V

    const-string v3, "SR: STA IPv4 found "

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    const-string v3, " - firing GROUP_CREATE_SUCCESS"

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v2

    invoke-static {v2}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    iget-object v3, p0, Lcom/sony/imaging/app/srctrl/StaConnectPoll;->state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-static {v3}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->access$staStart(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    return-void

    :catch_0
    move-exception v0

    :cond_retry
    iget v2, p0, Lcom/sony/imaging/app/srctrl/StaConnectPoll;->tries:I

    add-int/lit8 v2, v2, 0x1

    iput v2, p0, Lcom/sony/imaging/app/srctrl/StaConnectPoll;->tries:I

    const/16 v3, 0x12c

    if-lt v2, v3, :cond_post

    const-string v2, "SR: STA connect timeout - fatal"

    invoke-static {v2}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    iget-object v3, p0, Lcom/sony/imaging/app/srctrl/StaConnectPoll;->state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-static {v3}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->access$staFatal(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    return-void

    :cond_post
    const/16 v3, 0xf

    if-ne v2, v3, :cond_log

    iget-object v3, p0, Lcom/sony/imaging/app/srctrl/StaConnectPoll;->state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-static {v3}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->access$launchSettings(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    :cond_log
    new-instance v3, Ljava/lang/StringBuilder;

    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V

    const-string v4, "SR: STA waiting DHCP, try #"

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    invoke-static {v3}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    iget-object v4, p0, Lcom/sony/imaging/app/srctrl/StaConnectPoll;->handler:Landroid/os/Handler;

    const-wide/16 v5, 0x7d0

    invoke-virtual {v4, p0, v5, v6}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    return-void

    :cond_give
    return-void
.end method
'''


DIALOG_SMALI = r'''.class public final Lcom/sony/imaging/app/srctrl/NetworkModeDialog;
.super Ljava/lang/Object;

.method public constructor <init>()V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static show(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 7

    const-string v0, "SR: NetworkModeDialog.show enter (plain Dialog)"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v0

    new-instance v1, Landroid/app/Dialog;

    invoke-direct {v1, v0}, Landroid/app/Dialog;-><init>(Landroid/content/Context;)V

    new-instance v2, Landroid/widget/ListView;

    invoke-direct {v2, v0}, Landroid/widget/ListView;-><init>(Landroid/content/Context;)V

    sget v3, Landroid/R$layout;->simple_list_item_1:I

    const/4 v4, 0x2

    new-array v4, v4, [Ljava/lang/String;

    const/4 v5, 0x0

    const-string v6, "Connect router (STA)"

    aput-object v6, v4, v5

    const/4 v5, 0x1

    const-string v6, "Wi-Fi Direct (P2P)"

    aput-object v6, v4, v5

    new-instance v5, Landroid/widget/ArrayAdapter;

    invoke-direct {v5, v0, v3, v4}, Landroid/widget/ArrayAdapter;-><init>(Landroid/content/Context;I[Ljava/lang/Object;)V

    invoke-virtual {v2, v5}, Landroid/widget/ListView;->setAdapter(Landroid/widget/ListAdapter;)V

    new-instance v5, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;

    invoke-direct {v5, p0, v1}, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;-><init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;Landroid/app/Dialog;)V

    invoke-virtual {v2, v5}, Landroid/widget/ListView;->setOnItemClickListener(Landroid/widget/AdapterView$OnItemClickListener;)V

    invoke-virtual {v1, v2}, Landroid/app/Dialog;->setContentView(Landroid/view/View;)V

    const-string v2, "Network mode"

    invoke-virtual {v1, v2}, Landroid/app/Dialog;->setTitle(Ljava/lang/CharSequence;)V

    const/4 v2, 0x0

    invoke-virtual {v1, v2}, Landroid/app/Dialog;->setCancelable(Z)V

    invoke-virtual {v1}, Landroid/app/Dialog;->show()V

    return-void
.end method
'''


DIALOG_LISTENER_SMALI = r'''.class final Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;
.super Ljava/lang/Object;

# interfaces
.implements Landroid/widget/AdapterView$OnItemClickListener;

# instance fields
.field private final val$dialog:Landroid/app/Dialog;

.field private final val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;


# direct methods
.method constructor <init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;Landroid/app/Dialog;)V
    .locals 0

    iput-object p1, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    iput-object p2, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;->val$dialog:Landroid/app/Dialog;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public onItemClick(Landroid/widget/AdapterView;Landroid/view/View;IJ)V
    .locals 5

    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "SR: dialog selected mode "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    const/4 v0, 0x1

    add-int v1, p3, v0

    iget-object v2, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-virtual {v2, v1}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->setNetworkMode(I)V

    iget-object v2, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;->val$dialog:Landroid/app/Dialog;

    invoke-virtual {v2}, Landroid/app/Dialog;->dismiss()V

    new-instance v0, Landroid/os/Handler;

    invoke-direct {v0}, Landroid/os/Handler;-><init>()V

    new-instance v1, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$2;

    iget-object v2, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$1;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-direct {v1, v2}, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$2;-><init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    const-wide/16 v3, 0x12c

    invoke-virtual {v0, v1, v3, v4}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    return-void
.end method
'''


DIALOG_RUNNABLE_SMALI = r'''.class final Lcom/sony/imaging/app/srctrl/NetworkModeDialog$2;
.super Ljava/lang/Object;

# interfaces
.implements Ljava/lang/Runnable;

# instance fields
.field private final val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;


# direct methods
.method constructor <init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 0

    iput-object p1, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$2;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 1

    const-string v0, "SR: deferred onResume re-entry after dialog dismiss"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/NetworkModeDialog$2;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-virtual {v0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->onResume()V

    return-void
.end method
'''


def write_dialog_classes(work):
    d = work / "smali/com/sony/imaging/app/srctrl"
    d.mkdir(parents=True, exist_ok=True)
    (d / "NetworkModeDialog.smali").write_text(DIALOG_SMALI, encoding="utf8")
    (d / "NetworkModeDialog$1.smali").write_text(DIALOG_LISTENER_SMALI, encoding="utf8")
    (d / "NetworkModeDialog$2.smali").write_text(DIALOG_RUNNABLE_SMALI, encoding="utf8")


def write_sta_connect_poll(work):
    d = work / "smali/com/sony/imaging/app/srctrl"
    d.mkdir(parents=True, exist_ok=True)
    (d / "StaConnectPoll.smali").write_text(STA_CONNECT_POLL_SMALI, encoding="utf8")


def _native_strings_clinit():
    lines = [
        ".method static constructor <clinit>()V",
        "    .locals 5",
        "",
        "    new-instance v0, Ljava/util/HashMap;",
        "    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V",
        "    sput-object v0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectStrings;->MAP:Ljava/util/HashMap;",
        "",
    ]
    for key, (title, sta) in NATIVE_STRINGS.items():
        lines += [
            "    const/4 v2, 0x2",
            "    new-array v2, v2, [Ljava/lang/String;",
            "    const/4 v3, 0x0",
            f"    const-string v4, \"{title}\"",
            "    aput-object v4, v2, v3",
            "    const/4 v3, 0x1",
            f"    const-string v4, \"{sta}\"",
            "    aput-object v4, v2, v3",
            f"    const-string v1, \"{key}\"",
            "    invoke-virtual {v0, v1, v2}, Ljava/util/HashMap;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;",
            "",
        ]
    lines += ["    return-void", ".end method", ""]
    return "\n".join(lines)


def _write(work, name, body):
    d = work / MODESELECT_DIR
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text(body, encoding="utf8")


def write_native_ui_classes(work):
    """ScalarUI (fw/Layout + MenuListView) network-mode picker, cloned from
    ExitScreenLayout/ExitScreenState + DefaultListMenuLayout/DefaultListMenuAdapter."""
    strings = r'''.class public Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectStrings;
.super Ljava/lang/Object;
.source "NwModeSelectStrings.java"


# static fields
.field private static final MAP:Ljava/util/HashMap;


# direct methods
''' + _native_strings_clinit() + r'''.method private static lookup(Landroid/content/res/Resources;I)Ljava/lang/String;
    .locals 5

    .prologue
    invoke-virtual {p0}, Landroid/content/res/Resources;->getConfiguration()Landroid/content/res/Configuration;

    move-result-object v0

    iget-object v0, v0, Landroid/content/res/Configuration;->locale:Ljava/util/Locale;

    invoke-virtual {v0}, Ljava/util/Locale;->toString()Ljava/lang/String;

    move-result-object v1

    sget-object v0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectStrings;->MAP:Ljava/util/HashMap;

    invoke-virtual {v0, v1}, Ljava/util/HashMap;->get(Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object v0

    check-cast v0, [Ljava/lang/String;

    if-eqz v0, :cond_0

    move-object v2, v0

    goto :goto_0

    :cond_0
    const/4 v2, 0x0

    const/16 v3, 0x5f

    invoke-virtual {v1, v3}, Ljava/lang/String;->indexOf(I)I

    move-result v3

    if-lez v3, :cond_1

    const/4 v4, 0x0

    invoke-virtual {v1, v4, v3}, Ljava/lang/String;->substring(II)Ljava/lang/String;

    move-result-object v1

    sget-object v0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectStrings;->MAP:Ljava/util/HashMap;

    invoke-virtual {v0, v1}, Ljava/util/HashMap;->get(Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object v0

    check-cast v0, [Ljava/lang/String;

    move-object v2, v0

    :cond_1
    if-eqz v2, :cond_2

    goto :goto_0

    :cond_2
    sget-object v0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectStrings;->MAP:Ljava/util/HashMap;

    const-string v1, ""

    invoke-virtual {v0, v1}, Ljava/util/HashMap;->get(Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object v0

    check-cast v0, [Ljava/lang/String;

    move-object v2, v0

    :goto_0
    aget-object v0, v2, p1

    return-object v0
.end method


.method public static getItem(Landroid/content/res/Resources;I)Ljava/lang/String;
    .locals 1

    .prologue
    if-eqz p1, :cond_0

    const/4 v0, 0x1

    if-eq p1, v0, :cond_1

    :cond_0
    const/4 v0, 0x1

    invoke-static {p0, v0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectStrings;->lookup(Landroid/content/res/Resources;I)Ljava/lang/String;

    move-result-object v0

    return-object v0

    :cond_1
    const-string v0, "P2P_LABEL"

    return-object v0
.end method


.method public static getTitle(Landroid/content/res/Resources;)Ljava/lang/String;
    .locals 1

    .prologue
    const/4 v0, 0x0

    invoke-static {p0, v0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectStrings;->lookup(Landroid/content/res/Resources;I)Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method


.method public static getFooter(Landroid/content/res/Resources;)Ljava/lang/String;
    .locals 3

    .prologue
    invoke-virtual {p0}, Landroid/content/res/Resources;->getConfiguration()Landroid/content/res/Configuration;

    move-result-object v0

    iget-object v0, v0, Landroid/content/res/Configuration;->locale:Ljava/util/Locale;

    invoke-virtual {v0}, Ljava/util/Locale;->toString()Ljava/lang/String;

    move-result-object v0

    const-string v1, "zh_TW"

    invoke-virtual {v0, v1}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v1

    if-eqz v1, :check_zh_hk

    const-string v0, "選擇  進入  "

    return-object v0

    :check_zh_hk
    const-string v1, "zh_HK"

    invoke-virtual {v0, v1}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v1

    if-eqz v1, :check_zh_cn

    const-string v0, "選擇  進入  "

    return-object v0

    :check_zh_cn
    const-string v1, "zh"

    invoke-virtual {v0, v1}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v1

    if-eqz v1, :not_zh

    const-string v0, "选择  确定  "

    return-object v0

    :not_zh
    const-string v1, "es"

    invoke-virtual {v0, v1}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v1

    if-eqz v1, :not_es

    const-string v0, "Seleccionar  Introducir  "

    return-object v0

    :not_es
    const-string v1, "ja"

    invoke-virtual {v0, v1}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v1

    if-eqz v1, :not_ja

    const-string v0, "選択  決定  "

    return-object v0

    :not_ja
    const-string v0, "Select  Enter  "

    return-object v0
.end method
'''
    strings = strings.replace('const-string v0, "P2P_LABEL"', f'const-string v0, "{P2P_LABEL}"')

    adapter = r'''.class public Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter;
.super Lcom/sony/imaging/app/base/menu/layout/list/DefaultListMenuAdapter;
.source "NwModeSelectAdapter.java"


# direct methods
.method public constructor <init>(Landroid/content/Context;Ljava/util/ArrayList;Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuAdapter$ListMenuSelectedListener;)V
    .locals 0

    .prologue
    invoke-direct {p0, p1, p2, p3}, Lcom/sony/imaging/app/base/menu/layout/list/DefaultListMenuAdapter;-><init>(Landroid/content/Context;Ljava/util/ArrayList;Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuAdapter$ListMenuSelectedListener;)V

    return-void
.end method


# virtual methods
.method protected getYourView(ILandroid/view/View;Landroid/view/ViewGroup;)Landroid/view/View;
    .locals 5

    .prologue
    sget v0, Lcom/sony/imaging/app/base/R$id;->list_menu_item_title:I

    invoke-virtual {p2, v0}, Landroid/view/View;->findViewById(I)Landroid/view/View;

    move-result-object v0

    check-cast v0, Landroid/widget/TextView;

    sget v1, Lcom/sony/imaging/app/base/R$id;->list_menu_item_value:I

    invoke-virtual {p2, v1}, Landroid/view/View;->findViewById(I)Landroid/view/View;

    move-result-object v1

    check-cast v1, Landroid/widget/TextView;

    sget v2, Lcom/sony/imaging/app/base/R$id;->list_menu_item_image:I

    invoke-virtual {p2, v2}, Landroid/view/View;->findViewById(I)Landroid/view/View;

    move-result-object v2

    check-cast v2, Landroid/widget/ImageView;

    invoke-virtual {p0}, Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuAdapter;->getResources()Landroid/content/res/Resources;

    move-result-object v3

    invoke-static {v3, p1}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectStrings;->getItem(Landroid/content/res/Resources;I)Ljava/lang/String;

    move-result-object v4

    invoke-virtual {v0, v4}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    sget v4, Lcom/sony/imaging/app/base/R$color;->RESID_FONTSTYLE_CMN_WHITE_NO_SKIN:I

    invoke-virtual {v3, v4}, Landroid/content/res/Resources;->getColor(I)I

    move-result v4

    invoke-virtual {v0, v4}, Landroid/widget/TextView;->setTextColor(I)V

    const/16 v4, 0x8

    invoke-virtual {v1, v4}, Landroid/widget/TextView;->setVisibility(I)V

    invoke-virtual {v2, v4}, Landroid/widget/ImageView;->setVisibility(I)V

    new-instance v1, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter$1;

    invoke-direct {v1, p0, p1}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter$1;-><init>(Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter;I)V

    invoke-virtual {p2, v1}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V

    return-object p2
.end method


.method notifySelection(I)V
    .locals 2

    .prologue
    invoke-virtual {p0}, Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuAdapter;->getListMenuSelectedListener()Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuAdapter$ListMenuSelectedListener;

    move-result-object v0

    if-eqz v0, :cond_0

    const/4 v1, 0x1

    invoke-interface {v0, p1, v1}, Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuAdapter$ListMenuSelectedListener;->onItemSelected(IZ)V

    :cond_0
    return-void
.end method
'''

    adapter_click = r'''.class Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter$1;
.super Ljava/lang/Object;
.source "NwModeSelectAdapter.java"

# interfaces
.implements Landroid/view/View$OnClickListener;


# instance fields
.field final synthetic this$0:Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter;

.field final synthetic val$position:I


# direct methods
.method constructor <init>(Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter;I)V
    .locals 0

    .prologue
    iput-object p1, p0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter$1;->this$0:Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter;

    iput p2, p0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter$1;->val$position:I

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public onClick(Landroid/view/View;)V
    .locals 2

    .prologue
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter$1;->this$0:Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter;

    iget v1, p0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter$1;->val$position:I

    invoke-virtual {v0, v1}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter;->notifySelection(I)V

    return-void
.end method
'''

    callback = r'''.class public interface abstract Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout$Callback;
.super Ljava/lang/Object;
.source "NwModeSelectLayout.java"


# virtual methods
.method public abstract onSelect(I)V
.end method

.method public abstract onMenu()V
.end method
'''

    layout = r'''.class public Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout;
.super Lcom/sony/imaging/app/base/menu/layout/list/DefaultListMenuLayout;
.source "NwModeSelectLayout.java"


# instance fields
.field private callback:Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout$Callback;


# direct methods
.method public constructor <init>()V
    .locals 0

    .prologue
    invoke-direct {p0}, Lcom/sony/imaging/app/base/menu/layout/list/DefaultListMenuLayout;-><init>()V

    return-void
.end method


# virtual methods
.method public onCreateView(Landroid/view/LayoutInflater;Landroid/view/ViewGroup;Landroid/os/Bundle;)Landroid/view/View;
    .locals 3

    .prologue
    invoke-super {p0, p1, p2, p3}, Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuLayout;->onCreateView(Landroid/view/LayoutInflater;Landroid/view/ViewGroup;Landroid/os/Bundle;)Landroid/view/View;

    move-result-object v0

    sget v1, Lcom/sony/imaging/app/base/R$id;->headerTitle:I

    invoke-virtual {v0, v1}, Landroid/view/View;->findViewById(I)Landroid/view/View;

    move-result-object v1

    check-cast v1, Landroid/widget/TextView;

    if-eqz v1, :cond_0

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout;->getActivity()Landroid/app/Activity;

    move-result-object v2

    invoke-virtual {v2}, Landroid/app/Activity;->getResources()Landroid/content/res/Resources;

    move-result-object v2

    invoke-static {v2}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectStrings;->getTitle(Landroid/content/res/Resources;)Ljava/lang/String;

    move-result-object v2

    invoke-virtual {v1, v2}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    :cond_0
    :try_start_deco
    invoke-static {p0, v0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectDecorator;->decorate(Lcom/sony/imaging/app/fw/Layout;Landroid/view/View;)V
    :try_end_deco
    .catch Ljava/lang/Throwable; {:try_start_deco .. :try_end_deco} :catch_deco

    return-object v0

    :catch_deco
    const-string v1, "SR: deco outer err"

    invoke-static {v1}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    return-object v0
.end method


.method public onItemSelected(IZ)V
    .locals 1

    .prologue
    invoke-super {p0, p1, p2}, Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuLayout;->onItemSelected(IZ)V

    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout;->callback:Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout$Callback;

    if-eqz v0, :cond_0

    invoke-interface {v0, p1}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout$Callback;->onSelect(I)V

    :cond_0
    return-void
.end method


.method protected getInitialSelectedPosition()I
    .locals 1

    .prologue
    const/4 v0, 0x0

    return v0
.end method


.method protected getMenuItems()Ljava/util/ArrayList;
    .locals 3

    .prologue
    new-instance v0, Ljava/util/ArrayList;

    invoke-direct {v0}, Ljava/util/ArrayList;-><init>()V

    new-instance v1, Lcom/sony/imaging/app/base/menu/layout/list/DefaultListMenuItem;

    const/4 v2, 0x0

    invoke-direct {v1, v2}, Lcom/sony/imaging/app/base/menu/layout/list/DefaultListMenuItem;-><init>(I)V

    invoke-virtual {v0, v1}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z

    new-instance v1, Lcom/sony/imaging/app/base/menu/layout/list/DefaultListMenuItem;

    invoke-direct {v1, v2}, Lcom/sony/imaging/app/base/menu/layout/list/DefaultListMenuItem;-><init>(I)V

    invoke-virtual {v0, v1}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z

    return-object v0
.end method


.method protected getTitleBarStringId()I
    .locals 1

    .prologue
    const/4 v0, 0x0

    return v0
.end method


.method protected isInfiniteScrollByTouchEnabled()Z
    .locals 1

    .prologue
    const/4 v0, 0x0

    return v0
.end method


.method protected isInfiniteScrollEnabled()Z
    .locals 1

    .prologue
    const/4 v0, 0x0

    return v0
.end method


.method protected onKeyDownEx(IILandroid/view/KeyEvent;)I
    .locals 1

    .prologue
    const/4 v0, 0x0

    return v0
.end method


.method protected onKeyUpEx(IILandroid/view/KeyEvent;)I
    .locals 1

    .prologue
    const/16 v0, 0x212

    if-ne p2, v0, :check_menu_keycode

    goto :handle_menu

    :check_menu_keycode
    const/16 v0, 0x52

    if-ne p1, v0, :pass_key

    :handle_menu
    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout;->callback:Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout$Callback;

    if-eqz v0, :consume_menu

    invoke-interface {v0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout$Callback;->onMenu()V

    :consume_menu
    const/4 v0, 0x1

    return v0

    :pass_key
    const/4 v0, -0x1

    return v0
.end method


.method protected setAdapterOnListview()V
    .locals 3

    .prologue
    new-instance v0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter;

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout;->getActivity()Landroid/app/Activity;

    move-result-object v1

    invoke-virtual {v1}, Landroid/app/Activity;->getApplicationContext()Landroid/content/Context;

    move-result-object v1

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout;->getMenuItems()Ljava/util/ArrayList;

    move-result-object v2

    invoke-direct {v0, v1, v2, p0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectAdapter;-><init>(Landroid/content/Context;Ljava/util/ArrayList;Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuAdapter$ListMenuSelectedListener;)V

    invoke-virtual {p0, v0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout;->setAdapter(Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuAdapter;)V

    return-void
.end method


.method public setModeSelectCallback(Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout$Callback;)V
    .locals 0

    .prologue
    iput-object p1, p0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout;->callback:Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout$Callback;

    return-void
.end method
'''

    state = r'''.class public Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState;
.super Lcom/sony/imaging/app/fw/State;
.source "NwModeSelectState.java"

# interfaces
.implements Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout$Callback;


# static fields
.field public static owner:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;


# direct methods
.method public constructor <init>()V
    .locals 0

    .prologue
    invoke-direct {p0}, Lcom/sony/imaging/app/fw/State;-><init>()V

    return-void
.end method


# virtual methods
.method public onSelect(I)V
    .locals 6

    .prologue
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "SR: NwModeSelect item "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, " selected"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    sget-object v0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState;->owner:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    const/4 v1, 0x0

    sput-object v1, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState;->owner:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    if-eqz v0, :cond_0

    const/4 v1, 0x1

    add-int/2addr v1, p1

    invoke-virtual {v0, v1}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->setNetworkMode(I)V

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState;->removeState()V

    new-instance v2, Landroid/os/Handler;

    invoke-direct {v2}, Landroid/os/Handler;-><init>()V

    new-instance v3, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState$1;

    invoke-direct {v3, v0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState$1;-><init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    const-wide/16 v4, 0x1f4

    invoke-virtual {v2, v3, v4, v5}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    goto :goto_0

    :cond_0
    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState;->removeState()V

    :goto_0
    return-void
.end method


.method public onMenu()V
    .locals 2

    .prologue
    const-string v0, "SR: NwModeSelect MENU exit"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    const/4 v1, 0x1

    sput-boolean v1, Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuLayout;->navigationBlocked:Z

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState;->getActivity()Landroid/app/Activity;

    move-result-object v0

    if-eqz v0, :menu_done

    check-cast v0, Lcom/sony/imaging/app/base/BaseApp;

    invoke-virtual {v0}, Lcom/sony/imaging/app/base/BaseApp;->finish()V

    :menu_done
    return-void
.end method


.method public onPause()V
    .locals 1

    .prologue
    const-string v0, "NwModeSelect"

    invoke-virtual {p0, v0}, Lcom/sony/imaging/app/fw/State;->closeLayout(Ljava/lang/String;)V

    invoke-super {p0}, Lcom/sony/imaging/app/fw/State;->onPause()V

    return-void
.end method


.method public onResume()V
    .locals 3

    .prologue
    invoke-super {p0}, Lcom/sony/imaging/app/fw/State;->onResume()V

    const/4 v1, 0x0

    sput-boolean v1, Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuLayout;->navigationBlocked:Z

    const-string v0, "SR: NwModeSelect onResume"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    const-string v0, "NwModeSelect"

    invoke-virtual {p0, v0}, Lcom/sony/imaging/app/fw/State;->openLayout(Ljava/lang/String;)V

    invoke-virtual {p0, v0}, Lcom/sony/imaging/app/fw/State;->getLayout(Ljava/lang/String;)Lcom/sony/imaging/app/fw/Layout;

    move-result-object v0

    check-cast v0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout;

    if-eqz v0, :cond_0

    invoke-virtual {v0, p0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout;->setModeSelectCallback(Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout$Callback;)V

    goto :goto_0

    :cond_0
    const-string v0, "SR: native layout missing - legacy dialog fallback"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    sget-object v0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState;->owner:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    if-eqz v0, :cond_1

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/NetworkModeDialog;->show(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    :cond_1
    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState;->removeState()V

    :goto_0
    return-void
.end method
'''

    state_runnable = r'''.class Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState$1;
.super Ljava/lang/Object;
.source "NwModeSelectState.java"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field private final val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;


# direct methods
.method constructor <init>(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V
    .locals 0

    .prologue
    iput-object p1, p0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState$1;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 2

    .prologue
    const-string v0, "SR: NwModeSelect re-entry firing"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    iget-object v0, p0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState$1;->val$state:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-virtual {v0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->onResume()V

    return-void
.end method
'''

    layout_factory = r'''.class public Lcom/sony/imaging/app/srctrl/Factory$NwModeSelectLayoutFactory;
.super Lcom/sony/imaging/app/fw/LayoutFactory;
.source "Factory.java"


# direct methods
.method public constructor <init>()V
    .locals 0

    .prologue
    invoke-direct {p0}, Lcom/sony/imaging/app/fw/LayoutFactory;-><init>()V

    return-void
.end method


# virtual methods
.method public init()V
    .locals 2

    .prologue
    const-string v0, "NwModeSelect"

    const-class v1, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectLayout;

    invoke-virtual {p0, v0, v1}, Lcom/sony/imaging/app/srctrl/Factory$NwModeSelectLayoutFactory;->add(Ljava/lang/String;Ljava/lang/Class;)V

    return-void
.end method
'''

    decorator = r'''.class public Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectDecorator;
.super Ljava/lang/Object;
.source "NwModeSelectDecorator.java"


# direct methods
.method public constructor <init>()V
    .locals 0

    .prologue
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


.method public static decorate(Lcom/sony/imaging/app/fw/Layout;Landroid/view/View;)V
    .locals 3

    .prologue
    :try_start_0
    const-string v0, "SR: deco start"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    invoke-virtual {p0}, Lcom/sony/imaging/app/fw/Layout;->getActivity()Landroid/app/Activity;

    move-result-object v0

    if-eqz v0, :done

    if-eqz p1, :done

    check-cast p1, Landroid/view/ViewGroup;

    invoke-static {p0, p1}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectDecorator;->addFooter(Lcom/sony/imaging/app/fw/Layout;Landroid/view/ViewGroup;)V

    invoke-static {p0, p1}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectDecorator;->addWifi(Lcom/sony/imaging/app/fw/Layout;Landroid/view/ViewGroup;)V

    :done
    const-string v0, "SR: deco end"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    return-void

    :catch_0
    const-string v0, "SR: deco err"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    return-void
.end method


.method public static findCjkTypeface(Landroid/view/ViewGroup;)Landroid/graphics/Typeface;
    .locals 6

    invoke-virtual {p0}, Landroid/view/ViewGroup;->getChildCount()I

    move-result v0

    const/4 v1, 0x0

    :find_loop
    if-ge v1, v0, :find_none

    invoke-virtual {p0, v1}, Landroid/view/ViewGroup;->getChildAt(I)Landroid/view/View;

    move-result-object v2

    instance-of v3, v2, Landroid/widget/TextView;

    if-eqz v3, :find_group

    check-cast v2, Landroid/widget/TextView;

    invoke-virtual {v2}, Landroid/widget/TextView;->getText()Ljava/lang/CharSequence;

    move-result-object v3

    if-eqz v3, :find_next

    invoke-interface {v3}, Ljava/lang/CharSequence;->toString()Ljava/lang/String;

    move-result-object v3

    const-string v4, "选择"

    invoke-virtual {v3, v4}, Ljava/lang/String;->indexOf(Ljava/lang/String;)I

    move-result v4

    if-gez v4, :find_typeface

    const-string v4, "選擇"

    invoke-virtual {v3, v4}, Ljava/lang/String;->indexOf(Ljava/lang/String;)I

    move-result v4

    if-ltz v4, :find_next

    :find_typeface
    invoke-virtual {v2}, Landroid/widget/TextView;->getTypeface()Landroid/graphics/Typeface;

    move-result-object v5

    if-eqz v5, :find_next

    return-object v5

    :find_group
    instance-of v3, v2, Landroid/view/ViewGroup;

    if-eqz v3, :find_next

    check-cast v2, Landroid/view/ViewGroup;

    invoke-static {v2}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectDecorator;->findCjkTypeface(Landroid/view/ViewGroup;)Landroid/graphics/Typeface;

    move-result-object v5

    if-eqz v5, :find_next

    return-object v5

    :find_next
    add-int/lit8 v1, v1, 0x1

    goto :find_loop

    :find_none
    const/4 v0, 0x0

    return-object v0
.end method


.method public static addFooter(Lcom/sony/imaging/app/fw/Layout;Landroid/view/ViewGroup;)V
    .locals 10

    .prologue
    :try_start_footer
    invoke-virtual {p0}, Lcom/sony/imaging/app/fw/Layout;->getActivity()Landroid/app/Activity;

    move-result-object v0

    if-eqz v0, :footer_done

    new-instance v1, Landroid/widget/RelativeLayout;

    invoke-direct {v1, v0}, Landroid/widget/RelativeLayout;-><init>(Landroid/content/Context;)V

    const/high16 v2, -0x1000000

    invoke-virtual {v1, v2}, Landroid/view/View;->setBackgroundColor(I)V

    invoke-virtual {v0}, Landroid/app/Activity;->getResources()Landroid/content/res/Resources;

    move-result-object v5


    new-instance v2, Landroid/widget/RelativeLayout$LayoutParams;

    const/4 v3, -0x1

    const/16 v4, 0x34

    invoke-direct {v2, v3, v4}, Landroid/widget/RelativeLayout$LayoutParams;-><init>(II)V

    const/16 v3, 0xc

    invoke-virtual {v2, v3}, Landroid/widget/RelativeLayout$LayoutParams;->addRule(I)V

    new-instance v7, Landroid/widget/TextView;

    invoke-direct {v7, v0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V

    invoke-static {v5}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectStrings;->getFooter(Landroid/content/res/Resources;)Ljava/lang/String;

    move-result-object v8

    invoke-virtual {v7, v8}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    const v8, 0x01030085

    invoke-virtual {v7, v0, v8}, Landroid/widget/TextView;->setTextAppearance(Landroid/content/Context;I)V

    invoke-static {p1}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectDecorator;->findCjkTypeface(Landroid/view/ViewGroup;)Landroid/graphics/Typeface;

    move-result-object v8

    if-eqz v8, :footer_keep_typeface

    invoke-virtual {v7, v8}, Landroid/widget/TextView;->setTypeface(Landroid/graphics/Typeface;)V

    :footer_keep_typeface

    const/16 v8, 0x15

    invoke-virtual {v7, v8}, Landroid/widget/TextView;->setGravity(I)V

    new-instance v8, Landroid/widget/RelativeLayout$LayoutParams;

    const/16 v3, 0x262

    const/16 v4, 0x28

    invoke-direct {v8, v3, v4}, Landroid/widget/RelativeLayout$LayoutParams;-><init>(II)V

    const/16 v3, 0xf

    const/4 v4, 0x6

    const/4 v9, 0x0

    invoke-virtual {v8, v3, v4, v9, v9}, Landroid/widget/RelativeLayout$LayoutParams;->setMargins(IIII)V

    invoke-virtual {v1, v7, v8}, Landroid/widget/RelativeLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    invoke-virtual {p1, v1, v2}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    const-string v3, "SR: deco WiFi Settings footer ok"

    invoke-static {v3}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    :footer_done
    :try_end_footer
    .catch Ljava/lang/Throwable; {:try_start_footer .. :try_end_footer} :footer_fallback

    return-void

    :footer_fallback
    const-string v0, "SR: WiFi Settings footer background failed; using glyph text fallback"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    invoke-static {p0, p1}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectDecorator;->addFooterFallback(Lcom/sony/imaging/app/fw/Layout;Landroid/view/ViewGroup;)V

    return-void
.end method


.method public static addFooterFallback(Lcom/sony/imaging/app/fw/Layout;Landroid/view/ViewGroup;)V
    .locals 5

    .prologue
    :try_start_0
    invoke-virtual {p0}, Lcom/sony/imaging/app/fw/Layout;->getActivity()Landroid/app/Activity;

    move-result-object v0

    if-eqz v0, :done

    new-instance v1, Landroid/widget/TextView;

    invoke-direct {v1, v0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V

    invoke-virtual {v0}, Landroid/app/Activity;->getResources()Landroid/content/res/Resources;

    move-result-object v2

    invoke-static {v2}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectStrings;->getFooter(Landroid/content/res/Resources;)Ljava/lang/String;

    move-result-object v2

    invoke-virtual {v1, v2}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    const v3, 0x01030085

    invoke-virtual {v1, v0, v3}, Landroid/widget/TextView;->setTextAppearance(Landroid/content/Context;I)V

    invoke-static {p1}, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectDecorator;->findCjkTypeface(Landroid/view/ViewGroup;)Landroid/graphics/Typeface;

    move-result-object v3

    if-eqz v3, :fallback_keep_typeface

    invoke-virtual {v1, v3}, Landroid/widget/TextView;->setTypeface(Landroid/graphics/Typeface;)V

    :fallback_keep_typeface

    const/16 v2, 0x15

    invoke-virtual {v1, v2}, Landroid/widget/TextView;->setGravity(I)V

    new-instance v2, Landroid/widget/RelativeLayout$LayoutParams;

    const/4 v3, -0x1

    const/16 v4, 0x34

    invoke-direct {v2, v3, v4}, Landroid/widget/RelativeLayout$LayoutParams;-><init>(II)V

    const/16 v3, 0xc

    invoke-virtual {v2, v3}, Landroid/widget/RelativeLayout$LayoutParams;->addRule(I)V

    invoke-virtual {p1, v1, v2}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    const-string v3, "SR: deco footer ok"

    invoke-static {v3}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    :done
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    return-void

    :catch_0
    const-string v0, "SR: deco footer err"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    return-void
.end method


.method public static addWifi(Lcom/sony/imaging/app/fw/Layout;Landroid/view/ViewGroup;)V
    .locals 6

    .prologue
    :try_start_0
    invoke-virtual {p0}, Lcom/sony/imaging/app/fw/Layout;->getActivity()Landroid/app/Activity;

    move-result-object v0

    if-eqz v0, :done

    new-instance v1, Landroid/widget/ImageView;

    invoke-direct {v1, v0}, Landroid/widget/ImageView;-><init>(Landroid/content/Context;)V

    sget v2, Lcom/sony/imaging/app/srctrl/R$drawable;->p_16_aa_parts_smartremote_wifi_evf:I

    invoke-virtual {v1, v2}, Landroid/widget/ImageView;->setImageResource(I)V

    sget-object v3, Landroid/widget/ImageView$ScaleType;->FIT_CENTER:Landroid/widget/ImageView$ScaleType;

    invoke-virtual {v1, v3}, Landroid/widget/ImageView;->setScaleType(Landroid/widget/ImageView$ScaleType;)V

    new-instance v2, Landroid/widget/RelativeLayout$LayoutParams;

    const/16 v3, 0x3c

    const/16 v4, 0x1e

    invoke-direct {v2, v3, v4}, Landroid/widget/RelativeLayout$LayoutParams;-><init>(II)V

    const/16 v3, 0xa

    invoke-virtual {v2, v3}, Landroid/widget/RelativeLayout$LayoutParams;->addRule(I)V

    const/16 v3, 0xb

    invoke-virtual {v2, v3}, Landroid/widget/RelativeLayout$LayoutParams;->addRule(I)V

    const/4 v3, 0x0

    const/16 v4, 0x0e

    const/16 v5, 0x28

    invoke-virtual {v2, v3, v4, v5, v3}, Landroid/view/ViewGroup$MarginLayoutParams;->setMargins(IIII)V

    invoke-virtual {p1, v1, v2}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    const-string v3, "SR: deco wifi ok"

    invoke-static {v3}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    :done
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    return-void

    :catch_0
    const-string v0, "SR: deco wifi err"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    return-void
.end method
'''

    _write(work, "NwModeSelectStrings.smali", strings)
    _write(work, "NwModeSelectAdapter.smali", adapter)
    _write(work, "NwModeSelectAdapter$1.smali", adapter_click)
    _write(work, "NwModeSelectLayout$Callback.smali", callback)
    _write(work, "NwModeSelectLayout.smali", layout)
    _write(work, "NwModeSelectState.smali", state)
    _write(work, "NwModeSelectState$1.smali", state_runnable)
    _write(work, "NwModeSelectDecorator.smali", decorator)

    fac_path = work / "smali" / "com" / "sony" / "imaging" / "app" / "srctrl" / "Factory$NwModeSelectLayoutFactory.smali"
    fac_path.write_text(layout_factory, encoding="utf8")
    print("[+] native ui classes written")


def patch_root_state_factory(work):
    """Register ID_MODESELECT in Factory$RootStateFactory — mirrors the
    EXITSCREEN reference: BaseApp.finish() opens the exit screen via
    root(RootContainer).addChildState("EXITSCREEN", null), and RootContainer's
    StateFactory is RootStateFactory (fw/Factory ctor registers RootContainer
    with getTop()=RootStateFactory)."""
    p = work / ROOT_FACTORY
    s = p.read_text(encoding="utf-8")
    anchor = "Factory;->access$300(Ljava/lang/Class;Ljava/lang/Class;Ljava/lang/Class;Ljava/lang/Class;)V"
    assert s.count(anchor) == 1, "RootStateFactory FORCE_EXITSCREEN anchor not unique"
    a = s.index(anchor)
    b = s.index("return-void", a)
    assert s[b:b + len("return-void\n.end method")] == "return-void\n.end method", \
        "unexpected RootStateFactory tail"
    add = """    const-string v0, "ID_MODESELECT"

    const-class v1, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState;

    invoke-virtual {p0, v0, v1}, Lcom/sony/imaging/app/srctrl/Factory$RootStateFactory;->add(Ljava/lang/String;Ljava/lang/Class;)V

    const-class v0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState;

    const-class v1, Lcom/sony/imaging/app/srctrl/Factory$NwModeSelectLayoutFactory;

    const/4 v2, 0x0

    invoke-static {v0, v2, v1, v2}, Lcom/sony/imaging/app/srctrl/Factory;->access$200(Ljava/lang/Class;Ljava/lang/Class;Ljava/lang/Class;Ljava/lang/Class;)V

"""
    s = s[:b] + add + s[b:]
    p.write_text(s, encoding="utf-8")
    print("[+] RootStateFactory: ID_MODESELECT registered")


def patch_native_ui_helper(text):
    a, b = method_span(text, ".method private maybeShowNetworkModeDialog()Z")
    native = """.method private maybeShowNetworkModeDialog()Z
    .locals 4

    .prologue
    iget v0, p0, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->networkMode:I

    if-nez v0, :cond_0

    invoke-direct {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->isNativeUiStyle()Z

    move-result v0

    if-eqz v0, :cond_legacy

    const-string v0, "SR: native menu ui - opening ID_MODESELECT"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    :try_start_0
    sput-object p0, Lcom/sony/imaging/app/srctrl/network/modeselect/NwModeSelectState;->owner:Lcom/sony/imaging/app/srctrl/SRCtrlRootState;

    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v0

    check-cast v0, Lcom/sony/imaging/app/base/BaseApp;

    iget-object v0, v0, Lcom/sony/imaging/app/base/BaseApp;->root:Lcom/sony/imaging/app/fw/RootContainer;

    const-string v1, "ID_MODESELECT"

    invoke-virtual {v0, v1}, Lcom/sony/imaging/app/fw/RootContainer;->getState(Ljava/lang/String;)Lcom/sony/imaging/app/fw/State;

    move-result-object v3

    if-eqz v3, :catch_0

    const/4 v2, 0x0

    invoke-virtual {v0, v1, v2}, Lcom/sony/imaging/app/fw/RootContainer;->addChildState(Ljava/lang/String;Landroid/os/Bundle;)Lcom/sony/imaging/app/fw/StateHandle;

    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    const/4 v0, 0x1

    return v0

    :catch_0
    const-string v0, "SR: native ui open failed - legacy dialog fallback"

    invoke-static {v0}, Lcom/sony/imaging/app/srctrl/SLog;->w(Ljava/lang/String;)V

    invoke-static {p0}, Lcom/sony/imaging/app/srctrl/NetworkModeDialog;->show(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    const/4 v0, 0x1

    return v0

    :cond_legacy
    invoke-static {p0}, Lcom/sony/imaging/app/srctrl/NetworkModeDialog;->show(Lcom/sony/imaging/app/srctrl/SRCtrlRootState;)V

    const/4 v0, 0x1

    return v0

    :cond_0
    const/4 v0, 0x0

    return v0
.end method

.method private isNativeUiStyle()Z
    .locals 4

    .prologue
    const/4 v0, 0x1

    :try_start_0
    invoke-virtual {p0}, Lcom/sony/imaging/app/srctrl/SRCtrlRootState;->getActivity()Landroid/app/Activity;

    move-result-object v1

    invoke-virtual {v1}, Landroid/app/Activity;->getContentResolver()Landroid/content/ContentResolver;

    move-result-object v1

    const-string v2, "mod_srctrl_ui_style"

    const/4 v3, 0x0

    invoke-static {v1, v2, v3}, Landroid/provider/Settings$System;->getInt(Landroid/content/ContentResolver;Ljava/lang/String;I)I

    move-result v1

    const/4 v3, 0x1

    if-eq v1, v3, :cond_0
    :try_end_0
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_0} :catch_0

    return v0

    :cond_0
    const/4 v0, 0x0

    return v0

    :catch_0
    return v0
.end method

"""
    return text[:a] + native + text[b:]


def _check_guardable(method, name):
    """The injected guard uses v0/v1 right after .prologue."""
    assert "    .prologue\n" in method, f"{name}: no .prologue to anchor the guard"
    m = re.search(r"\.locals (\d+)", method)
    assert m and int(m.group(1)) >= 2, f"{name}: guard needs at least 2 locals"


def patch_abstract_list_menu_layout(work):
    # Block DPAD navigation while the stock exit confirmation is showing.
    # The list base class handles DPAD inside its final onKeyDown/onKeyUp.
    p = work / "smali/com/sony/imaging/app/base/menu/layout/list/AbstractListMenuLayout.smali"
    s = p.read_text(encoding="utf-8")
    assert "navigationBlocked" not in s, "navigationBlocked already patched"

    assert "# instance fields\n" in s, "AbstractListMenuLayout: instance fields marker not found"
    s = s.replace("# instance fields\n",
                  ".field public static navigationBlocked:Z\n\n\n# instance fields\n", 1)

    down = ".method public final onKeyDown(ILandroid/view/KeyEvent;)I\n"
    guard_down = r"""    sget-boolean v0, Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuLayout;->navigationBlocked:Z

    if-eqz v0, :normal_onkeydown

    const/16 v1, 0x13

    if-eq p1, v1, :blocked_onkeydown

    const/16 v1, 0x14

    if-eq p1, v1, :blocked_onkeydown

    goto :normal_onkeydown

    :blocked_onkeydown
    const/4 v0, 0x1

    return v0

    :normal_onkeydown
"""
    a = s.index(down)
    b = s.index("\n.end method", a)
    method = s[a:b]
    _check_guardable(method, "onKeyDown")
    method = method.replace("    .prologue\n", "    .prologue\n" + guard_down, 1)
    s = s[:a] + method + s[b:]

    up = ".method public final onKeyUp(ILandroid/view/KeyEvent;)I\n"
    guard_up = r"""    sget-boolean v0, Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuLayout;->navigationBlocked:Z

    if-eqz v0, :normal_onkeyup

    const/16 v1, 0x13

    if-eq p1, v1, :blocked_onkeyup

    const/16 v1, 0x14

    if-eq p1, v1, :blocked_onkeyup

    goto :normal_onkeyup

    :blocked_onkeyup
    const/4 v0, 0x1

    return v0

    :normal_onkeyup
"""
    a = s.index(up)
    b = s.index("\n.end method", a)
    method = s[a:b]
    _check_guardable(method, "onKeyUp")
    method = method.replace("    .prologue\n", "    .prologue\n" + guard_up, 1)
    s = s[:a] + method + s[b:]
    p.write_text(s, encoding="utf-8")
    print("[+] AbstractListMenuLayout navigation lock patched")


def patch_exit_screen_state(work):
    # EXITSCREEN cancel path is onClose(); the underlying picker's onResume()
    # is not called when the confirmation is dismissed with CANCEL.
    p = work / "smali/com/sony/imaging/app/base/common/ExitScreenState.smali"
    s = p.read_text(encoding="utf-8")
    sig = ".method public onClose()V" + chr(10)
    a = s.index(sig)
    b = s.index(chr(10) + ".end method", a)
    method = s[a:b]
    assert "    .locals 0" + chr(10) in method, "unexpected ExitScreenState.onClose locals"
    method = method.replace("    .locals 0" + chr(10), "    .locals 1" + chr(10), 1)
    clear = "    const/4 v0, 0x0" + chr(10) + chr(10) + "    sput-boolean v0, Lcom/sony/imaging/app/base/menu/layout/list/AbstractListMenuLayout;->navigationBlocked:Z" + chr(10) + chr(10)
    assert "    .prologue" + chr(10) in method, "ExitScreenState.onClose: no .prologue"
    method = method.replace("    .prologue" + chr(10), "    .prologue" + chr(10) + clear, 1)
    s = s[:a] + method + s[b:]
    p.write_text(s, encoding="utf-8")
    print("[+] ExitScreenState clears navigation lock on CANCEL")


def patch_tree(work):
    _slog_patch.write_slog_classes(work)
    _slog_patch.patch_uncaught_handler(work)
    write_dialog_classes(work)
    write_sta_connect_poll(work)
    if NATIVE_UI:
        restore_native_ui_icon(work)
        patch_abstract_list_menu_layout(work)
        patch_exit_screen_state(work)
        write_native_ui_classes(work)
    p = work / ROOT_STATE
    s = p.read_text(encoding="utf-8")
    original = s
    s = patch_state_field(s)
    s = patch_state_methods(s)
    s = insert_helpers(s)
    if NATIVE_UI:
        s = patch_native_ui_helper(s)
    s = patch_on_resume_head(s)
    s = _slog_patch.patch_slog_entries(s)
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

    if NATIVE_UI:
        patch_root_state_factory(work)
    print("[+] smali patched")


def check_field_access(apk, field="staPhaseB"):
    """Instance fields must not be touched via sget/sput: the old dalvik
    verifier cannot resolve such a reference and throws NoSuchFieldError."""
    dexdump = os.environ.get("DEXDUMP_EXE") or shutil.which("dexdump")
    if not dexdump:
        print("[!] dexdump not found (set DEXDUMP_EXE); field access check skipped")
        return
    with zipfile.ZipFile(apk) as z:
        dex = z.read("classes.dex")
    fd, tmp = tempfile.mkstemp(suffix=".dex")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(dex)
        out = subprocess.run([dexdump, "-d", tmp], capture_output=True,
                             text=True, errors="replace").stdout
    finally:
        os.remove(tmp)
    lines = out.splitlines()
    for i, line in enumerate(lines):
        if f"name          : '{field}'" in line:
            access = ""
            for nxt in lines[i + 1:i + 6]:
                if "access" in nxt:
                    access = nxt.strip()
                    break
            assert "STATIC" not in access, f"{field} must be an instance field: {access}"
    bad = [l.strip() for l in lines if f"->{field}" in l and ("sget" in l or "sput" in l)]
    assert not bad, f"static access to instance field {field}: {bad[:3]}"


def verify(apk):
    with zipfile.ZipFile(apk) as z:
        dex = z.read("classes.dex")
        manifest = z.read("AndroidManifest.xml")
        package_utf16 = "mod.sony.imaging.app.srctrl".encode("utf-16le")
        assert package_utf16 in manifest, "package name missing from binary manifest"
        for token in (b"SLog$Writer", b"StaConnectPoll",
                      b"wifisettings.WifiSettings",
                      b"fabricated GROUP_CREATE_SUCCESS",
                      b"SLog", b"heartbeat alive #",
                      b"/sony/avContent", b"startGroupOwner", b"setDirectEnabled",
                      b"enqueueStartServer", b"encodeAtPlay"):
            assert token in dex, f"missing DEX token: {token!r}"
        if NATIVE_UI:
            for token in (b"NwModeSelectLayout", b"NwModeSelectStrings",
                          b"NwModeSelectState",
                          b"onMenu", b"ID_MODESELECT",
                          b"mod_srctrl_ui_style", b"NwModeSelectDecorator",
                          b"p_16_aa_parts_smartremote_wifi_evf",
                          b"findCjkTypeface", b"navigationBlocked"):
                assert token in dex, f"missing native-ui DEX token: {token!r}"
            assert "assets/wifi_header.png" not in set(z.namelist()), \
                "Wi-Fi icon should come from the original APK resource, not an asset"
            assert b"wifisettings_footer_background.png" not in dex, \
                "footer should use a solid color background, not a PNG asset"
            assert "assets/wifisettings_footer_background.png" not in set(z.namelist()), \
                "footer PNG should not be bundled"
            icon = z.read("res/drawable-notlong-nodpi/p_16_aa_parts_smartremote_wifi_evf.png")
            with zipfile.ZipFile(ORIGINAL_APK) as orig:
                orig_icon = orig.read(WIFI_ICON_RESOURCE)
            assert icon == orig_icon, "bundled Wi-Fi icon is not the original APK resource"
            long_icon = z.read("res/drawable-long-nodpi/p_16_aa_parts_smartremote_wifi_evf.png")
            assert long_icon == icon, "long drawable Wi-Fi icon was not replaced"

    check_field_access(apk)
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
    ap.add_argument("--native-ui", action="store_true",
                    help="use the ScalarUI MenuListView picker instead of the plain dialog "
                         "(system setting mod_srctrl_ui_style=1 falls back to the dialog)")
    ap.add_argument("--out", default=None, help="override output apk path")
    args = ap.parse_args()

    global OUT_APK, UNSIGNED_APK, SIGNED_TMP, NATIVE_UI
    NATIVE_UI = args.native_ui
    if args.native_ui and not args.out:
        args.out = str(HERE / "SonyLiveMonitor-a6000-apmodes-L8-nativeui.apk")
    if args.out:
        out = Path(args.out)
        OUT_APK = out
        UNSIGNED_APK = out.with_name(out.stem + "-unsigned.apk")
        SIGNED_TMP = out.with_name(out.stem + "-v1.apk")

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
        if args.native_ui:
            replace_native_ui_icon_in_apk(UNSIGNED_APK)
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
