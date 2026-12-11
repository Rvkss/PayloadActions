#!/usr/bin/env python3
"""Compare proprietary blob paths and optional SHA-1 pins against extracted stock partitions."""
from __future__ import annotations
import argparse
import hashlib
import json
import pathlib

def expected_entries(path: pathlib.Path):
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        line = line.split(";", 1)[0].strip()
        source_spec = line.split(":", 1)[0].strip()
        source, sep, expected_sha1 = source_spec.partition("|")
        source = source.strip()
        expected_sha1 = expected_sha1.strip().lower() if sep else None
        if source.startswith("vendor/"):
            yield "vendor", source[len("vendor/"):], expected_sha1
        elif source.startswith("odm/"):
            yield "odm", source[len("odm/"):], expected_sha1
        elif source.startswith("product/"):
            yield "product", source[len("product/"):], expected_sha1

def sha1_file(path: pathlib.Path) -> str:
    digest = hashlib.sha1()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def compare(proprietary_list, roots):
    records = []
    for partition, rel, expected_sha1 in expected_entries(proprietary_list):
        root = roots[partition]
        record = {"partition": partition, "path": rel, "expected_sha1": expected_sha1}
        if root is None:
            record.update(status="partition_not_extracted", size=None, actual_sha1=None)
        else:
            candidate = root / rel
            if not (candidate.is_file() or candidate.is_symlink()):
                record.update(status="missing", size=None, actual_sha1=None)
            else:
                try:
                    size = candidate.stat().st_size
                    actual_sha1 = sha1_file(candidate) if expected_sha1 else None
                    if expected_sha1:
                        status = "hash_match" if actual_sha1 == expected_sha1 else "hash_mismatch"
                    else:
                        status = "present_unhashed"
                    record.update(status=status, size=size, actual_sha1=actual_sha1)
                except OSError as exc:
                    record.update(status="read_error", size=None, actual_sha1=None, error=str(exc))
        records.append(record)
    counts = {}
    for item in records:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    return {"mode": "read_only_path_and_sha1_audit", "source_list": str(proprietary_list),
            "entries_checked": len(records), "counts": counts, "entries": records,
            "warning": "Path presence and SHA-1 matches do not prove runtime ABI or device functionality."}

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--proprietary-list", required=True, type=pathlib.Path)
    ap.add_argument("--vendor-root", required=True, type=pathlib.Path)
    ap.add_argument("--odm-root", type=pathlib.Path)
    ap.add_argument("--product-root", type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("blob-coverage.json"))
    args = ap.parse_args()
    report = compare(args.proprietary_list, {"vendor": args.vendor_root, "odm": args.odm_root,
                                             "product": args.product_root})
    args.out.write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps({"entries_checked": report["entries_checked"], "counts": report["counts"],
                      "report": str(args.out)}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
