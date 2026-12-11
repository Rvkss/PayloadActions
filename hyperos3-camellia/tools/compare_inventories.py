#!/usr/bin/env python3
"""Compare two rom_inventory.json files and produce a conservative port-candidate report.

This is metadata triage only: it never copies files or declares an APK compatible.
"""
from __future__ import annotations
import argparse
import json
import pathlib

HIGH_RISK = {"framework_jar", "java_jar", "native_library"}
APP_KINDS = {"apk", "system_apk", "privileged_apk", "overlay_apk"}
XML_KINDS = {"xml", "overlay_xml", "permissions_or_sysconfig_xml"}

def load_inventory(path: pathlib.Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data.get("files"), list):
        raise ValueError(f"{path}: missing files array")
    return data

def compare(donor: dict, target: dict) -> dict:
    target_paths = {r["path"] for r in target["files"]}
    target_hashes = {r.get("sha256") for r in target["files"] if r.get("sha256")}
    donor_only = [r for r in donor["files"] if r["path"] not in target_paths]
    candidates, review, blocked = [], [], []
    for rec in sorted(donor_only, key=lambda x: x["path"]):
        item = dict(rec)
        if rec["kind"] in HIGH_RISK:
            item["decision"] = "blocked_until_dependency_mapping"
            blocked.append(item)
        elif rec["kind"] in APP_KINDS:
            item["decision"] = "inspect_apk_metadata_and_dependencies"
            candidates.append(item)
        elif rec["kind"] in XML_KINDS:
            item["decision"] = "manual_overlay_permission_and_resource_review"
            review.append(item)
        else:
            item["decision"] = "manual_review"
            review.append(item)
    return {
        "mode": "metadata_only_no_copy_no_compatibility_claim",
        "donor_file_count": len(donor["files"]),
        "target_file_count": len(target["files"]),
        "donor_paths_absent_from_target": len(donor_only),
        "apk_candidates_for_inspection": candidates,
        "xml_and_other_manual_review": review,
        "high_risk_framework_and_native_files_blocked": blocked,
        "same_hash_seen_in_target_count": sum(1 for r in donor_only if r.get("sha256") and r.get("sha256") in target_hashes),
        "safety": {"files_copied": False, "flashable_zip_created": False,
                   "compatibility_proven": False}
    }

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("donor", type=pathlib.Path)
    ap.add_argument("target", type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("port_candidates.json"))
    args = ap.parse_args()
    report = compare(load_inventory(args.donor), load_inventory(args.target))
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "mode", "donor_paths_absent_from_target", "apk_candidates_for_inspection",
        "xml_and_other_manual_review", "high_risk_framework_and_native_files_blocked",
        "safety")}, indent=2))
    print(f"Report written to: {args.out}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
