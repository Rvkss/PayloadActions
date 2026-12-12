#!/usr/bin/env python3
"""Read-only archive audit for the camellia / beryl HyperOS feature-port project."""
from __future__ import annotations
import argparse
import hashlib
import json
import pathlib
import sys
import tarfile
import zipfile

DONOR_MD5 = "d01576a00fce56df137f5bb6e24a164f"
DONOR_NAME = "beryl_in_global_images_OS3.0.303.0.WOQINXM_20261020.0000.00_16.0_in_d01576a00f.tgz"
TARGET_NAME = "lineage-23.2-20261208-UNOFFICIAL-camellia.zip"
TARGET_SHA256 = "01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af"
PROTECTED = (
    "boot", "vendor", "vendor_boot", "odm", "modem", "md1img", "lk",
    "tee", "scp", "sspm", "dtbo", "vbmeta", "vbmeta_system",
    "preloader", "logo", "persist",
)


def digest(path: pathlib.Path, algorithm: str) -> str:
    h = hashlib.new(algorithm)
    with path.open("rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def donor_members(path: pathlib.Path) -> list[str]:
    with tarfile.open(path, "r:gz") as tf:
        return [m.name for m in tf.getmembers() if m.isfile()]


def target_members(path: pathlib.Path) -> list[str]:
    with zipfile.ZipFile(path) as zf:
        return zf.namelist()


def partition_token(name: str) -> str:
    base = pathlib.PurePosixPath(name).name.lower()
    # Xiaomi fastboot images may be split into system.img_sparsechunk.N.
    for marker in ("_sparsechunk", ".sparsechunk"):
        if marker in base:
            base = base.split(marker, 1)[0]
    for suffix in (".img", ".bin", ".dat", ".br", ".lz4"):
        if base.endswith(suffix):
            base = base[:-len(suffix)]
    return base


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--donor", required=True, type=pathlib.Path)
    ap.add_argument("--target", required=True, type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("camellia_hyperos3_input_audit.json"))
    args = ap.parse_args()
    for p in (args.donor, args.target):
        if not p.is_file():
            ap.error(f"file not found: {p}")

    donor_md5 = digest(args.donor, "md5")
    target_sha256 = digest(args.target, "sha256")
    donor_files = donor_members(args.donor)
    target_files = target_members(args.target)
    donor_tokens = sorted({partition_token(n) for n in donor_files})
    protected_found = sorted(t for t in donor_tokens if any(t == p or t.startswith(p + "_") for p in PROTECTED))
    target_payload_present = any(pathlib.PurePosixPath(n).name == "payload.bin" for n in target_files)

    report = {
        "device": "Redmi Note 10T 5G (M2103K19I / camellia)",
        "donor": {"file": args.donor.name, "expected_file": DONOR_NAME,
                  "md5": donor_md5, "expected_md5": DONOR_MD5,
                  "checksum_ok": donor_md5.lower() == DONOR_MD5,
                  "archive_file_count": len(donor_files),
                  "partition_tokens": donor_tokens,
                  "protected_partitions_present_in_donor": protected_found},
        "target": {"file": args.target.name, "expected_file": TARGET_NAME,
                   "sha256": target_sha256, "expected_sha256": TARGET_SHA256,
                   "checksum_ok": target_sha256.lower() == TARGET_SHA256,
                   "archive_file_count": len(target_files),
                   "payload_bin_present": target_payload_present,
                   "top_level_entries": sorted({n.split("/", 1)[0] for n in target_files})[:200]},
        "safety": {
            "read_only": True,
            "donor_hardware_partitions_must_not_be_flashed": True,
            "protected_donor_partitions_detected": protected_found,
            "flashable_rom_created": False
        }
    }
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["donor"]["checksum_ok"]:
        print("ERROR: donor MD5 mismatch; stop and obtain the exact official package.", file=sys.stderr)
        return 2
    if not report["target"]["checksum_ok"]:
        print("ERROR: target SHA-256 mismatch; stop and obtain the exact pinned Android 16 package.", file=sys.stderr)
        return 4
    if not target_payload_present:
        print("ERROR: target ZIP has no payload.bin; refusing to continue.", file=sys.stderr)
        return 3
    print(f"Audit report written to: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
