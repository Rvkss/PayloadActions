import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from integration_release_gate import evaluate


class ReleaseGateTests(unittest.TestCase):
    def base_inputs(self):
        policy = {
            "apk_scan": {
                "target_scan_complete": True,
                "donor_scan_complete": True,
                "donor_parse_errors": 0,
            },
            "release_gate": {"automatic_merge_allowed": False},
        }
        india = {
            "entries_checked": 1280,
            "resolved_entries": 1280,
            "unresolved_entries": 0,
            "regional_source_manifest_entries": 1280,
        }
        device = {
            "model": "M2103K19I",
            "sku_verified": True,
            "jio_volte_5g": "PASS",
            "required_tests": "ALL_PASS",
        }
        return policy, india, device

    def test_missing_evidence_blocks_release(self):
        policy, india, device = self.base_inputs()
        policy["apk_scan"]["target_scan_complete"] = False
        policy["apk_scan"]["donor_parse_errors"] = 62
        result = evaluate(policy, india, device)
        self.assertEqual(result["result"], "BLOCKED")
        self.assertFalse(result["flashable_zip_authorized"])

    def test_unresolved_india_blob_paths_block_release(self):
        policy, india, device = self.base_inputs()
        india["resolved_entries"] = 1277
        india["unresolved_entries"] = 3
        india["regional_source_manifest_entries"] = 1277
        result = evaluate(policy, india, device)
        self.assertEqual(result["result"], "BLOCKED")
        self.assertFalse(result["flashable_zip_authorized"])

    def test_static_scans_and_jio_claims_alone_cannot_authorize_release(self):
        policy, india, device = self.base_inputs()
        result = evaluate(policy, india, device)
        self.assertEqual(result["result"], "BLOCKED")
        self.assertFalse(result["flashable_zip_authorized"])
        self.assertTrue(any(not item["passed"] for item in result["checks"]
                            if item["gate"] == "build_completed"))

    def test_complete_explicit_evidence_passes_gate(self):
        policy, india, device = self.base_inputs()
        policy["integration_validation"] = {
            "selected_components_reviewed": True,
            "framework_dependencies_resolved": True,
            "signers_and_permissions_approved": True,
            "overlays_validated": True,
            "native_dependencies_resolved": True,
            "build_completed": True,
            "boot_test_passed": True,
            "recovery_restore_verified": True,
            "india_rsc_selection_verified": True,
            "ims_ipsec_dependencies_resolved": True,
            "source_patches_apply_to_pinned_revisions": True,
            "four_gb_memory_profile_validated": True,
            "india_connectivity_firmware_hashes_reviewed": True,
        }
        result = evaluate(policy, india, device)
        self.assertEqual(result["result"], "PASS")
        self.assertTrue(result["flashable_zip_authorized"])


if __name__ == "__main__":
    unittest.main()
