#!/usr/bin/env python3
"""Compare Linux Kconfig .config/defconfig files without selecting a winner.

The report is a static symbol/value diff. It does not prove a config is correct
for a device or that the resulting kernel will build or boot.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

SET_RE = re.compile(r"^CONFIG_([A-Z0-9_]+)=(.*)$")
UNSET_RE = re.compile(r"^# CONFIG_([A-Z0-9_]+) is not set$")


def parse_config(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for number, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#") and not UNSET_RE.match(line):
            continue
        match = SET_RE.match(line)
        if match:
            key, value = match.groups()
            values[key] = value.strip()
            continue
        match = UNSET_RE.match(line)
        if match:
            values[match.group(1)] = "n"
    return values


def compare(reference: dict[str, str], candidate: dict[str, str]) -> list[dict]:
    rows = []
    for key in sorted(reference.keys() | candidate.keys()):
        left, right = reference.get(key), candidate.get(key)
        if left != right:
            rows.append({
                "symbol": key,
                "reference": left if left is not None else "not_recorded",
                "candidate": right if right is not None else "not_recorded",
            })
    return rows


def build_report(reference_path: Path, candidates: dict[str, Path]) -> dict:
    reference = parse_config(reference_path)
    comparisons = {}
    for name, path in sorted(candidates.items()):
        candidate = parse_config(path)
        differences = compare(reference, candidate)
        comparisons[name] = {
            "path": str(path),
            "symbol_count": len(candidate),
            "difference_count": len(differences),
            "differences": differences,
        }
    return {
        "schema": "camellia-kconfig-defconfig-comparison-v1",
        "mode": "static_symbol_value_diff_not_device_compatibility_proof",
        "reference": {"path": str(reference_path), "symbol_count": len(reference)},
        "comparisons": comparisons,
        "limitations": [
            "A missing symbol may mean an implicit Kconfig default; this tool does not run Kconfig.",
            "Dependencies, select/imply relationships and generated .config values are not resolved.",
            "No device-specific correctness, kernel build, boot or runtime compatibility is proven.",
            "The report does not recommend changing the selected defconfig.",
        ],
        "automatic_config_selection": False,
        "kernel_build_approved": False,
        "flash_approved": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--compare", action="append", default=[], metavar="NAME=PATH")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    candidates = {}
    for item in args.compare:
        if "=" not in item:
            parser.error("--compare must use NAME=PATH")
        name, raw_path = item.split("=", 1)
        if not name or not raw_path or name in candidates:
            parser.error("comparison names and paths must be non-empty and names unique")
        candidates[name] = Path(raw_path)
    report = build_report(args.reference, candidates)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "reference_symbols": report["reference"]["symbol_count"],
        "comparisons": {k: v["difference_count"] for k, v in report["comparisons"].items()},
        "automatic_config_selection": False,
    }, indent=2))


if __name__ == "__main__":
    main()
