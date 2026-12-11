#!/usr/bin/env python3
"""Rank donor APKs for static review; never stages, installs, or approves binaries."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

FIRST_WAVE = {
    "com.android.deskclock": "clock",
    "com.android.thememanager": "themes",
    "com.miui.miwallpaper": "wallpaper",
    "com.miui.gallery": "gallery",
    "com.mi.android.globalFileexplorer": "file_manager",
    "com.android.soundrecorder": "sound_recorder",
}
DEVICE_CRITICAL_PREFIXES = (
    "com.android.systemui", "com.android.settings", "com.miui.home",
    "com.mi.android.globallauncher", "com.android.phone", "com.android.incallui",
    "com.android.camera", "com.miui.securitycenter", "com.android.mms",
    "com.android.providers.", "com.android.server.", "com.mediatek.",
    "com.goodix.", "com.jiiov.", "com.xiaomi.cameramind",
)
DEVICE_CRITICAL_EXACT = {
    "com.xiaomi.misettings", "com.miui.powerkeeper", "com.miui.permission",
    "com.miui.guardprovider", "com.miui.packageinstaller",
}

def rank(donor_report: dict, comparison: dict) -> dict:
    target_paths = {x.get("path") for x in comparison.get("packages", [])}
    # Package presence, rather than filename alone, is the useful initial discriminator.
    donor_only = set(comparison.get("donor_only_packages", []))
    rows = []
    seen = set()
    for item in donor_report.get("apks", []):
        package = item.get("package_name")
        if not package or package not in donor_only:
            continue
        path = item.get("path", "")
        key = (package, path)
        if key in seen:
            continue
        seen.add(key)
        if package in DEVICE_CRITICAL_EXACT or package.startswith(DEVICE_CRITICAL_PREFIXES):
            tier, decision = "blocked", "BLOCK_DEVICE_CRITICAL_DEPENDENCY_REVIEW"
            reason = "Device/framework/telephony/camera/security integration risk; do not transplant from Beryl."
        elif package in FIRST_WAVE:
            tier, decision = "first_wave_static_review", "STATIC_REVIEW_PRIORITY_ONLY"
            reason = "User-facing app candidate for manifest, signature, MIUI API, native ABI and runtime dependency analysis; not approved to install."
        elif package.startswith(("com.google.", "com.facebook.")):
            tier, decision = "optional_gapps", "SKIP_UNLESS_USER_REQUESTS"
            reason = "Optional third-party/GMS component; not a HyperOS core port requirement."
        else:
            tier, decision = "later_review", "HOLD_FOR_DEPENDENCY_ANALYSIS"
            reason = "Package identity alone cannot establish compatibility with camellia Android 16."
        rows.append({
            "package_name": package, "path": path, "tier": tier, "decision": decision,
            "min_sdk": item.get("min_sdk"), "target_sdk": item.get("target_sdk"),
            "version_code": item.get("version_code"), "version_name": item.get("version_name"),
            "native_abis": item.get("native_code", []),
            "requested_permissions": item.get("requested_permissions", []),
            "metadata_partial": item.get("metadata_partial", True),
            "copied": False, "installed": False, "reason": reason,
        })
    rows.sort(key=lambda x: ({"first_wave_static_review":0,"blocked":1,"later_review":2,"optional_gapps":3}.get(x["tier"],9), x["package_name"], x["path"]))
    counts = {}
    for row in rows:
        counts[row["tier"]] = counts.get(row["tier"], 0) + 1
    return {
        "schema": "camellia-hyperos3-apk-review-priority-v1",
        "mode": "static_review_ranking_only_no_binary_staging",
        "target": "LineageOS 23.2 Android 16 / camellia",
        "donor": "HyperOS 3 Android 16 / beryl",
        "donor_only_apk_variants": len(rows),
        "tier_counts": counts,
        "scan_complete": donor_report.get("complete", False) and comparison.get("donor_scan_complete", False),
        "limitations": [
            "No APK signing-certificate or shared-UID verification",
            "No Xiaomi framework API or class dependency resolution",
            "No SELinux, privapp allowlist, overlay or runtime validation",
            "No APK is copied, installed or approved by this report",
        ],
        "review_queue": rows,
        "automatic_copy_allowed": False,
        "flashable_zip_allowed": False,
    }

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--donor-apks", required=True, type=Path)
    ap.add_argument("--apk-comparison", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    report = rank(json.loads(a.donor_apks.read_text()), json.loads(a.apk_comparison.read_text()))
    a.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"output":str(a.out),"donor_only_apk_variants":report["donor_only_apk_variants"],"tier_counts":report["tier_counts"],"automatic_copy_allowed":False},indent=2))

if __name__ == "__main__":
    main()
