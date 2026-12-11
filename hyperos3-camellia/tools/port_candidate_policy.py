#!/usr/bin/env python3
"""Conservative HyperOS donor triage for camellia.

This tool never copies or approves donor binaries. It emits a review queue only.
"""
import argparse
import json
from pathlib import Path

PROTECTED = {"boot", "vendor", "odm", "vendor_dlkm", "odm_dlkm", "system_dlkm",
             "modem", "firmware", "dtbo", "vbmeta", "preloader"}

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def build_report(components, apk_compare, donor_apks):
    donor_entries = components.get("donor", [])
    target_entries = components.get("target", [])
    target_paths = {x.get("path", "").split("/", 1)[-1] for x in target_entries}
    donor_only = [x for x in donor_entries
                  if x.get("path", "").split("/", 1)[-1] not in target_paths]
    apk_by_path = {x.get("path"): x for x in donor_apks.get("apks", [])}
    rows = []
    for item in donor_only:
        cat = item.get("category", "other")
        path = item.get("path", "")
        meta = {}
        if cat == "apk":
            meta = apk_by_path.get(path, {})
            decision = "HOLD_APK_DEPENDENCY_SIGNATURE_AND_API_REVIEW"
            reason = "APK metadata is static triage only; framework APIs, signatures, shared UID, native ABI and runtime behavior are unproven."
        elif cat in {"framework_jar", "native_library", "init_config"}:
            decision = "BLOCKED_FRAMEWORK_OR_DEVICE_DEPENDENCY_REVIEW"
            reason = "Cross-device framework/native/init integration is high risk and cannot be approved from filename/hash inventory."
        elif cat in {"overlay", "permission_xml"}:
            decision = "HOLD_RESOURCE_PERMISSION_AND_TARGET_VALIDATION"
            reason = "Resource IDs, overlay target, privileged allowlists and signature requirements must match camellia."
        else:
            decision = "POSSIBLE_STATIC_ASSET_MANUAL_REVIEW_ONLY"
            reason = "Only consider non-executable visual/media assets after format, licensing and resource-resolution checks."
        rows.append({
            "path": path, "category": cat, "size": item.get("size"),
            "sha256": item.get("sha256"), "package_name": meta.get("package_name"),
            "min_sdk": meta.get("min_sdk"), "target_sdk": meta.get("target_sdk"),
            "decision": decision, "reason": reason, "copied": False,
        })
    rows.sort(key=lambda x: (x["category"], x["path"]))
    parse_errors = apk_compare.get("donor_apk_parse_errors", None)
    return {
        "schema": "camellia-hyperos3-port-candidate-policy-v1",
        "mode": "conservative_static_triage_no_binary_integration",
        "target_device": "camellia / M2103K19I",
        "target_base": "LineageOS 23.2 Android 16",
        "donor": "HyperOS 3 Android 16 / beryl",
        "protected_partitions": sorted(PROTECTED),
        "inventory_counts": {"target_files": len(target_entries), "donor_files": len(donor_entries),
                             "donor_only_review_items": len(rows)},
        "apk_scan": {"target_scan_complete": apk_compare.get("target_scan_complete"),
                     "donor_scan_complete": apk_compare.get("donor_scan_complete"),
                     "target_packages": apk_compare.get("target_packages"),
                     "donor_packages": apk_compare.get("donor_packages"),
                     "donor_parse_errors": parse_errors,
                     "donor_only_packages": apk_compare.get("donor_only_packages", [])},
        "release_gate": {
            "automatic_merge_allowed": False,
            "flashable_zip_allowed": False,
            "reason": "No component is runtime-validated on M2103K19I; APK scans are incomplete and donor hardware stack is incompatible.",
        },
        "review_queue": rows,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--components", required=True)
    ap.add_argument("--apk-comparison", required=True)
    ap.add_argument("--donor-apks", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    report = build_report(load(args.components), load(args.apk_comparison), load(args.donor_apks))
    Path(args.out).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": args.out, **report["inventory_counts"],
                      "automatic_merge_allowed": False,
                      "donor_apk_parse_errors": report["apk_scan"]["donor_parse_errors"]}))
if __name__ == "__main__":
    main()
