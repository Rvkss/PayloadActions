#!/usr/bin/env python3
"""Compare camellia proprietary-files.txt entries against extracted stock partition trees."""
from __future__ import annotations
import argparse
import json
import pathlib

def expected_entries(path: pathlib.Path):
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        line = line.split(";", 1)[0].strip()
        source = line.split(":", 1)[0].strip()
        if source.startswith("vendor/"):
            yield "vendor", source[len("vendor/"):]
        elif source.startswith("odm/"):
            yield "odm", source[len("odm/"):]
        elif source.startswith("product/"):
            yield "product", source[len("product/"):]
        else:
            # Ignore absolute or non-partition entries rather than guessing a root.
            continue

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--proprietary-list", required=True, type=pathlib.Path)
    ap.add_argument("--vendor-root", required=True, type=pathlib.Path)
    ap.add_argument("--odm-root", type=pathlib.Path)
    ap.add_argument("--product-root", type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("blob-coverage.json"))
    args = ap.parse_args()

    roots = {"vendor": args.vendor_root, "odm": args.odm_root, "product": args.product_root}
    records = []
    for partition, rel in expected_entries(args.proprietary_list):
        root = roots[partition]
        if root is None:
            status, size = "partition_not_extracted", None
        else:
            candidate = root / rel
            if candidate.is_file() or candidate.is_symlink():
                status = "present"
                try:
                    size = candidate.stat().st_size
                except OSError:
                    size = None
            else:
                status, size = "missing", None
        records.append({"partition": partition, "path": rel, "status": status, "size": size})

    counts = {}
    for item in records:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    report = {
        "mode": "read_only_path_coverage",
        "source_list": str(args.proprietary_list),
        "entries_checked": len(records),
        "counts": counts,
        "entries": records,
        "warning": "Presence is not proof of correct version, hash, ABI, firmware compatibility or runtime functionality."
    }
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"entries_checked": len(records), "counts": counts, "report": str(args.out)}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
