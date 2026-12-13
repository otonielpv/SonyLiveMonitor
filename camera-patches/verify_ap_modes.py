#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static verification for the dual-network-mode camera APK (no Java required)."""

import argparse
import hashlib
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_APK = HERE / "SonyLiveMonitor-a6000-avcontent-apmodes.apk"


def check(apk):
    with zipfile.ZipFile(apk) as z:
        names = set(z.namelist())
        manifest = z.read("AndroidManifest.xml")
        dex = z.read("classes.dex")

        package = "mod.sony.imaging.app.srctrl".encode("utf-16le")
        assert package in manifest, "manifest package not found"
        assert "classes.dex" in names
        assert "assets/scalarwebapi_noAvContent_template_dd.xml" in names
        assert "assets/scalarwebapi_template_dd.xml" in names
        assert any(n.startswith("META-INF/") and n.endswith(".RSA") for n in names), "not signed"

        required = [
            b"NetworkModeDialog",
            b"maybeShowNetworkModeDialog",
            b"networkMode",
            b"STA_KEEP: preserve existing Wi-Fi connection",
            b"STA_KEEP: skip setDirectEnabled(true)",
            b"STA_KEEP: skip startGroupOwner()",
            b"STA_KEEP: initialize SSDP/WebAPI directly",
            b"STA_KEEP: keep STA Wi-Fi enabled on exit",
            b"SLog",
            b"srctrl_debug.log",
            b"heartbeat alive #",
            b"/sony/avContent",
            b"encodeAtPlay",
            b"startGroupOwner",
            b"setDirectEnabled",
            b"enqueueStartServer",
        ]
        missing = [t.decode() for t in required if t not in dex]
        assert not missing, "missing DEX strings: " + ", ".join(missing)

    print(f"OK: {apk}")
    print("sha256:", hashlib.sha256(apk.read_bytes()).hexdigest())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("apk", nargs="?", default=str(DEFAULT_APK))
    args = ap.parse_args()
    check(Path(args.apk))


if __name__ == "__main__":
    main()
