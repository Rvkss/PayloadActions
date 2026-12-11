#!/usr/bin/env python3
"""Compare target and donor APK metadata. Findings are triage leads, not port approval."""
from __future__ import annotations
import argparse
import json
import pathlib
from collections import defaultdict


def load(path: pathlib.Path) -> tuple[dict, dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data.get("apks"), list):
        raise ValueError(f"{path}: expected an 'apks' array")
    grouped = defaultdict(list)
    for item in data["apks"]:
        name = item.get("package_name")
        if name:
            grouped[name].append(item)
    return grouped, data


def summarize(target: pathlib.Path, donor: pathlib.Path) -> dict:
    t, td = load(target)
    d, dd = load(donor)
    result = {
        "mode": "static_apk_metadata_comparison_not_compatibility_approval",
        "target_packages": len(t),
        "donor_packages": len(d),
        "target_apk_parse_errors": len(td.get("errors", [])),
        "donor_apk_parse_errors": len(dd.get("errors", [])),
        "target_partial_metadata_count": td.get("partial_metadata_count", sum(1 for x in td["apks"] if x.get("metadata_partial"))),
        "donor_partial_metadata_count": dd.get("partial_metadata_count", sum(1 for x in dd["apks"] if x.get("metadata_partial"))),
        "target_scan_complete": td.get("complete", len(td.get("errors", [])) == 0),
        "donor_scan_complete": dd.get("complete", len(dd.get("errors", [])) == 0),
        "donor_only_packages": sorted(set(d) - set(t)),
        "target_only_packages": sorted(set(t) - set(d)),
        "packages": [],
        "duplicate_package_names": {
            "target": {k: len(v) for k, v in t.items() if len(v) > 1},
            "donor": {k: len(v) for k, v in d.items() if len(v) > 1},
        },
        "limitations": [
            "No signing-certificate or shared-UID comparison",
            "No framework/API or privileged-permission compatibility proof",
            "No native linker dependency or runtime validation",
            "A donor-only APK is not automatically safe or suitable to port",
        ],
    }
    for name in sorted(set(t) & set(d)):
        for ti in t[name]:
            for di in d[name]:
                def values(item, key):
                    return sorted(set(item.get(key, [])))
                result["packages"].append({
                    "package_name": name,
                    "target_path": ti.get("path"),
                    "donor_path": di.get("path"),
                    "target_version_code": ti.get("version_code"),
                    "donor_version_code": di.get("version_code"),
                    "target_version_name": ti.get("version_name"),
                    "donor_version_name": di.get("version_name"),
                    "target_min_sdk": ti.get("min_sdk"),
                    "donor_min_sdk": di.get("min_sdk"),
                    "target_sdk": ti.get("target_sdk"),
                    "donor_target_sdk": di.get("target_sdk"),
                    "target_permissions": values(ti, "requested_permissions"),
                    "donor_permissions": values(di, "requested_permissions"),
                    "donor_added_permissions": sorted(set(values(di, "requested_permissions")) - set(values(ti, "requested_permissions"))),
                    "donor_removed_permissions": sorted(set(values(ti, "requested_permissions")) - set(values(di, "requested_permissions"))),
                    "target_shared_libraries": values(ti, "shared_libraries"),
                    "donor_shared_libraries": values(di, "shared_libraries"),
                    "target_native_abis": values(ti, "native_code"),
                    "donor_native_abis": values(di, "native_code"),
                })
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("target", type=pathlib.Path)
    ap.add_argument("donor", type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("apk-package-comparison.json"))
    args = ap.parse_args()
    report = summarize(args.target, args.donor)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"target_packages": report["target_packages"],
                      "donor_packages": report["donor_packages"],
                      "target_apk_parse_errors": report["target_apk_parse_errors"],
                      "donor_apk_parse_errors": report["donor_apk_parse_errors"],
                      "target_partial_metadata_count": report["target_partial_metadata_count"],
                      "donor_partial_metadata_count": report["donor_partial_metadata_count"],
                      "matched_variants": len(report["packages"]),
                      "donor_only": len(report["donor_only_packages"]),
                      "output": str(args.out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
