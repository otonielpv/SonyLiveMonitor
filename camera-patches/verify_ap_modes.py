#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static verification for the dual-network-mode camera APK (no Java required)."""

import argparse
import hashlib
import subprocess
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_APK = HERE / "SonyLiveMonitor-a6000-apmodes-K-memlog.apk"
DEXDUMP = Path(r"D:/Project/SonyCamera/_tools/android-sdk/build-tools/36.0.0/dexdump.exe")


def check_field_access(apk, field="staPhaseB"):
    """Instance fields must not be touched through sget/sput: the old dalvik
    verifier cannot resolve such a reference and throws NoSuchFieldError."""
    if not DEXDUMP.exists():
        print("skip: dexdump not found, field access check skipped")
        return
    with zipfile.ZipFile(apk) as z:
        dex = z.read("classes.dex")
    tmp = Path(tempfile.gettempdir()) / "verify_classes.dex"
    tmp.write_bytes(dex)
    out = subprocess.run([str(DEXDUMP), "-d", str(tmp)], capture_output=True,
                         text=True, errors="replace").stdout
    lines = out.splitlines()
    for i, line in enumerate(lines):
        if f"name          : '{field}'" in line:
            access = ""
            for nxt in lines[i + 1:i + 6]:
                if "access" in nxt:
                    access = nxt.strip()
                    break
            assert "STATIC" not in access, f"{field} must be an instance field: {access}"
            print(f"  {field}: {access}")
    bad = [l.strip() for l in lines if f"->{field}" in l and ("sget" in l or "sput" in l)]
    assert not bad, f"static access to instance field {field}: {bad[:3]}"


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
            b"SLog$Writer",
            b"StaConnectPoll",
            b"wifisettings.WifiSettings",
            b"fabricated GROUP_CREATE_SUCCESS",
            b"networkMode",
            b"STA_KEEP: preserve existing Wi-Fi connection",
            b"STA_KEEP: skip setDirectEnabled(true)",
            b"STA_KEEP: skip startGroupOwner()",
            b"STA_KEEP: broadcast fabricated GROUP_CREATE_SUCCESS",
            b"STA_KEEP: keep STA Wi-Fi enabled on exit",
            b"SLog",
            b"heartbeat alive #",
            b"/sony/avContent",
            b"encodeAtPlay",
            b"startGroupOwner",
            b"setDirectEnabled",
            b"enqueueStartServer",
        ]
        missing = [t.decode() for t in required if t not in dex]
        assert not missing, "missing DEX strings: " + ", ".join(missing)

    check_field_access(apk)

    print(f"OK: {apk}")
    print("sha256:", hashlib.sha256(apk.read_bytes()).hexdigest())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("apk", nargs="?", default=str(DEFAULT_APK))
    args = ap.parse_args()
    check(Path(args.apk))


if __name__ == "__main__":
    main()
