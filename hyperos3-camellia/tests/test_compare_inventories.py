import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from compare_inventories import compare

class CompareInventoryTests(unittest.TestCase):
    def test_classifies_apk_xml_and_native_as_triage_only(self):
        donor = {"files": [
            {"path": "system/priv-app/Example/Example.apk", "kind": "privileged_apk"},
            {"path": "system/etc/permissions/example.xml", "kind": "permissions_or_sysconfig_xml"},
            {"path": "system/lib64/libexample.so", "kind": "native_library"},
        ]}
        target = {"files": []}
        result = compare(donor, target)
        self.assertEqual(len(result["apk_candidates_for_inspection"]), 1)
        self.assertEqual(len(result["xml_and_other_manual_review"]), 1)
        self.assertEqual(len(result["high_risk_framework_and_native_files_blocked"]), 1)
        self.assertFalse(result["safety"]["compatibility_proven"])
        self.assertFalse(result["safety"]["files_copied"])

    def test_shared_path_is_not_reported_as_donor_only(self):
        donor = {"files": [{"path": "system/app/A/A.apk", "kind": "system_apk"}]}
        target = {"files": [{"path": "system/app/A/A.apk", "kind": "system_apk"}]}
        result = compare(donor, target)
        self.assertEqual(result["donor_paths_absent_from_target"], 0)
        self.assertEqual(result["apk_candidates_for_inspection"], [])

if __name__ == "__main__":
    unittest.main()
