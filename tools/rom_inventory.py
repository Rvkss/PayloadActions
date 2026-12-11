#!/usr/bin/env python3
"""Create a reproducible inventory of a Xiaomi recovery ROM ZIP and extracted tree.

This tool does not modify, flash, or repack firmware. It uses only Python's
standard library; optional external tools are used only for APK metadata.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import zipfile
from pathlib import Path

PARTITION_HINTS = (
    "payload.bin", "META-INF/com/android/metadata", "META-INF/com/google/android",
    "care_map.pb", "compatibility.zip", "payload_properties.txt",
)
IMAGE_NAMES = {
    "boot.img", "init_boot.img", "vendor_boot.img", "dtbo.img", "vbmeta.img",
    "super.img", "system.img", "system_ext.img", "product.img", "vendor.img",
    "odm.img", "vendor_dlkm.img", "odm_dlkm.img", "modem.img",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def run_aapt(aapt: str, apk: Path) -> dict:
    try:
        proc = subprocess.run(
            [aapt, "dump", "badging", str(apk)],
            check=False, capture_output=True, text=True, timeout=30,
        )
        first = next((line for line in proc.stdout.splitlines()
                      if line.startswith("package:")), "")
        fields = {}
        for key in ("name", "versionCode", "versionName", "platformBuildVersionName"):
            marker = key + "='"
            if marker in first:
                fields[key] = first.split(marker, 1)[1].split("'", 1)[0]
        return {"aapt_exit": proc.returncode, **fields}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"aapt_error": str(exc)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom_zip", type=Path, help="Recovery ROM ZIP (read-only)")
    parser.add_argument("--tree", type=Path, help="Optional extracted system tree")
    parser.add_argument("--aapt", default="aapt", help="aapt executable for APK metadata")
    parser.add_argument("--out", type=Path, default=Path("rom-inventory.json"))
    args = parser.parse_args()

    if not args.rom_zip.is_file():
        parser.error(f"ROM ZIP not found: {args.rom_zip}")

    report = {
        "input": str(args.rom_zip),
        "size_bytes": args.rom_zip.stat().st_size,
        "sha256": sha256(args.rom_zip),
        "zip_test": False,
        "zip_entries": [],
        "partition_candidates": [],
        "apk_inventory": [],
        "notes": [
            "Inventory only; no firmware files are modified.",
            "Recovery ZIP contents vary by release; payload.bin may contain dynamic partitions.",
            "Do not use donor boot/vendor/modem/firmware/dtbo images on the camellia target.",
        ],
    }

    with zipfile.ZipFile(args.rom_zip) as archive:
        bad = archive.testzip()
        if bad:
            raise SystemExit(f"ZIP integrity failure at entry: {bad}")
        report["zip_test"] = True
        names = archive.namelist()
        report["zip_entries"] = [
            {"name": name, "size": info.file_size, "compressed": info.compress_size}
            for name, info in ((n, archive.getinfo(n)) for n in names)
        ]
        report["partition_candidates"] = [
            name for name in names
            if Path(name).name in IMAGE_NAMES or any(hint in name for hint in PARTITION_HINTS)
        ]

    if args.tree:
        root = args.tree.resolve()
        if not root.is_dir():
            parser.error(f"tree directory not found: {root}")
        for apk in sorted(root.rglob("*.apk")):
            rel = apk.relative_to(root).as_posix()
            item = {"path": rel, "size_bytes": apk.stat().st_size}
            item.update(run_aapt(args.aapt, apk))
            report["apk_inventory"].append(item)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(f"ROM ZIP SHA-256: {report['sha256']}")
    print(f"ZIP integrity: {'PASS' if report['zip_test'] else 'FAIL'}")
    print(f"ZIP entries: {len(report['zip_entries'])}")
    print(f"Partition/payload candidates: {len(report['partition_candidates'])}")
    print(f"APKs inventoried: {len(report['apk_inventory'])}")
    print(f"Report: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
