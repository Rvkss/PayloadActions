import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from port_candidate_policy import build_report

class PortCandidatePolicyTests(unittest.TestCase):
    def test_no_component_is_auto_approved(self):
        components = {
            "target": [{"path": "target-fs/system/app/Base/Base.apk", "category": "apk"}],
            "donor": [
                {"path": "donor-fs/system/app/New/New.apk", "category": "apk", "size": 12},
                {"path": "donor-fs/system/framework/new.jar", "category": "framework_jar"},
                {"path": "donor-fs/product/overlay/new.apk", "category": "overlay"},
            ],
        }
        comparison = {"target_scan_complete": False, "donor_scan_complete": False,
                      "donor_apk_parse_errors": 2, "donor_only_packages": ["com.example.new"]}
        donor_apks = {"apks": [{"path": "donor-fs/system/app/New/New.apk",
                                "package_name": "com.example.new", "min_sdk": 31}]}
        report = build_report(components, comparison, donor_apks)
        self.assertFalse(report["release_gate"]["automatic_merge_allowed"])
        self.assertFalse(report["release_gate"]["flashable_zip_allowed"])
        self.assertEqual(len(report["review_queue"]), 3)
        self.assertTrue(all(x["copied"] is False for x in report["review_queue"]))
        apk = next(x for x in report["review_queue"] if x["category"] == "apk")
        self.assertEqual(apk["package_name"], "com.example.new")
        self.assertTrue(any(x["decision"].startswith("BLOCKED_") for x in report["review_queue"]))

    def test_same_relative_path_not_donor_only(self):
        report = build_report(
            {"target": [{"path": "target-fs/system/app/A/A.apk", "category": "apk"}],
             "donor": [{"path": "donor-fs/system/app/A/A.apk", "category": "apk"}]},
            {}, {"apks": []})
        self.assertEqual(report["review_queue"], [])

    def test_different_partitions_remain_distinct(self):
        report = build_report(
            {"target": [{"path": "target-fs/system/app/A/A.apk", "category": "apk"}],
             "donor": [{"path": "donor-fs/product/app/A/A.apk", "category": "apk"}]},
            {}, {"apks": []})
        self.assertEqual(len(report["review_queue"]), 1)

if __name__ == "__main__":
    unittest.main()
