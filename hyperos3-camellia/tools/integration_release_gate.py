#!/usr/bin/env python3
"""Release gate for camellia HyperOS 3 integration.

This deliberately fails closed. It does not copy donor files or create a ROM.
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
    check("donor_apk_parse_errors_zero", errors == 0, f"donor_parse_errors={errors}")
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
    check("india_regional_sha1_manifest_complete", manifest_entries == entries_checked and entries_checked > 0,
          f"regional_manifest_entries={manifest_entries}, entries_checked={entries_checked}")
    check("exact_india_sku_verified", device.get("model") == "M2103K19I" and
          device.get("sku_verified") is True, f"model={device.get('model')}, sku_verified={device.get('sku_verified')}")
    check("jio_volte_5g_device_test_passed", device.get("jio_volte_5g") == "PASS",
          f"jio_volte_5g={device.get('jio_volte_5g')}")
    check("all_required_device_tests_passed", device.get("required_tests") == "ALL_PASS",
          f"required_tests={device.get('required_tests')}")
    check("candidate_policy_does_not_auto_merge",
          policy.get("release_gate", {}).get("automatic_merge_allowed") is False,
          "Static donor triage must never auto-copy executable components.")
    passed = all(x["passed"] for x in checks)
    return {
        "schema": "camellia-hyperos3-release-gate-v1",
        "result": "PASS" if passed else "BLOCKED",
        "flashable_zip_authorized": passed,
        "checks_passed": sum(x["passed"] for x in checks),
        "checks_total": len(checks),
        "checks": checks,
        "note": "This gate only authorizes a separate reviewed build step; it does not itself build or flash a ROM."
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--policy", required=True)
    ap.add_argument("--india-audit", required=True)
    ap.add_argument("--device-tests", required=True)
    ap.add_argument("--out", required=True)
    a=ap.parse_args()
    result=evaluate(load(a.policy),load(a.india_audit),load(a.device_tests))
    Path(a.out).write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"result":result["result"],"checks_passed":result["checks_passed"],
                      "checks_total":result["checks_total"],"flashable_zip_authorized":result["flashable_zip_authorized"]}))
    if not result["flashable_zip_authorized"]:
        raise SystemExit(2)
if __name__=="__main__":
    main()
