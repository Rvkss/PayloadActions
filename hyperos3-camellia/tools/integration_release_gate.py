#!/usr/bin/env python3
"""Fail-closed release gate for the camellia HyperOS 3 integration.

Static inventory success is not ROM compatibility. This gate never copies donor
files and requires explicit evidence for integration, build, recovery and device
validation before authorizing a separately reviewed release build.
"""
import argparse
import json
from pathlib import Path


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def evaluate(policy, india, device):
    checks = []

    def check(name, ok, detail):
        checks.append({"gate": name, "passed": bool(ok), "detail": detail})

    apk = policy.get("apk_scan", {})
    check("target_apk_scan_complete", apk.get("target_scan_complete") is True,
          f"target_scan_complete={apk.get('target_scan_complete')}")
    check("donor_apk_scan_complete", apk.get("donor_scan_complete") is True,
          f"donor_scan_complete={apk.get('donor_scan_complete')}")
    errors = apk.get("donor_parse_errors")
    check("donor_apk_parse_errors_zero", errors == 0,
          f"donor_parse_errors={errors}")

    entries_checked = int(india.get("entries_checked", 0) or 0)
    resolved = int(india.get("resolved_entries", 0) or 0)
    unresolved = int(india.get("unresolved_entries", entries_checked - resolved) or 0)
    coverage = (100.0 * resolved / entries_checked) if entries_checked else 0.0
    manifest_entries = int(india.get("regional_source_manifest_entries",
                                     len(india.get("regional_source_manifest", []))) or 0)
    check("india_firmware_audit_passed", entries_checked > 0 and unresolved == 0,
          f"entries_checked={entries_checked}, resolved={resolved}, unresolved={unresolved}")
    check("india_blob_coverage_complete", coverage == 100.0,
          f"India source path coverage={coverage:.2f}%")
    check("india_regional_sha1_manifest_complete",
          manifest_entries == entries_checked and entries_checked > 0,
          f"regional_manifest_entries={manifest_entries}, entries_checked={entries_checked}")

    check("exact_india_sku_verified",
          device.get("model") == "M2103K19I" and device.get("sku_verified") is True,
          f"model={device.get('model')}, sku_verified={device.get('sku_verified')}")
    check("jio_volte_5g_device_test_passed", device.get("jio_volte_5g") == "PASS",
          f"jio_volte_5g={device.get('jio_volte_5g')}")
    check("all_required_device_tests_passed", device.get("required_tests") == "ALL_PASS",
          f"required_tests={device.get('required_tests')}")

    # These are deliberately separate from static APK/overlay inventory checks.
    # Missing evidence is a blocker, never an implicit pass.
    integration = policy.get("integration_validation", {})
    required = {
        "selected_components_reviewed": "Every selected component has a documented target-side implementation/review.",
        "framework_dependencies_resolved": "Selected components have no unresolved framework/service/Binder dependencies.",
        "signers_and_permissions_approved": "Signer, shared UID, permission protection and privapp policy are reviewed.",
        "overlays_validated": "Resource IDs, overlayable policy, priority, partition and signing are validated.",
        "native_dependencies_resolved": "Included native libraries resolve for the target ABI/linker namespaces.",
        "build_completed": "A reproducible target build completed and artifact integrity checks passed.",
        "boot_test_passed": "The build booted on an exact M2103K19I test device.",
        "recovery_restore_verified": "A tested recovery/stock-restore path is available before release.",
        "india_rsc_selection_verified": "The exact India camelliain RSC profile is selected at runtime on M2103K19I.",
        "ims_ipsec_dependencies_resolved": "India stock IMS/IPsec daemon dependencies, init and SELinux are resolved for the Android 16 target.",
        "source_patches_apply_to_pinned_revisions": "All shared device patches apply to the exact revisions used by the build.",
        "four_gb_memory_profile_validated": "The 4 GB Dalvik/memory profile is validated on the target SKU under memory pressure.",
        "india_connectivity_firmware_hashes_reviewed": "All eight India Bluetooth/Wi-Fi firmware hash differences are explicitly resolved.",
    }
    for key, description in required.items():
        check(key, integration.get(key) is True, description)

    check("candidate_policy_does_not_auto_merge",
          policy.get("release_gate", {}).get("automatic_merge_allowed") is False,
          "Static donor triage must never auto-copy executable components.")

    passed = all(item["passed"] for item in checks)
    return {
        "schema": "camellia-hyperos3-release-gate-v2",
        "result": "PASS" if passed else "BLOCKED",
        "flashable_zip_authorized": passed,
        "checks_passed": sum(item["passed"] for item in checks),
        "checks_total": len(checks),
        "checks": checks,
        "note": "PASS only permits a separately reviewed release step; this tool does not build, sign or flash a ROM."
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy", required=True)
    ap.add_argument("--india-audit", required=True)
    ap.add_argument("--device-tests", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    result = evaluate(load(args.policy), load(args.india_audit), load(args.device_tests))
    Path(args.out).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "result": result["result"],
        "checks_passed": result["checks_passed"],
        "checks_total": result["checks_total"],
        "flashable_zip_authorized": result["flashable_zip_authorized"]
    }))
    if not result["flashable_zip_authorized"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
