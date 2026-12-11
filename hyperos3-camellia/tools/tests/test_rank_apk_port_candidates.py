import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rank_apk_port_candidates import rank

class ApkPortCandidateRankingTests(unittest.TestCase):
    def test_user_facing_apps_are_review_only(self):
        report = rank(
            {"complete": True, "apks": [
                {"package_name":"com.android.deskclock","path":"product/app/Clock.apk","min_sdk":"26","target_sdk":"35","native_code":[],"metadata_partial":False},
                {"package_name":"com.miui.home","path":"product/priv-app/Home.apk","metadata_partial":False},
            ]},
            {"donor_scan_complete":True,"donor_only_packages":["com.android.deskclock","com.miui.home"],"packages":[]}
        )
        rows = {x["package_name"]:x for x in report["review_queue"]}
        self.assertEqual(rows["com.android.deskclock"]["tier"], "first_wave_static_review")
        self.assertFalse(rows["com.android.deskclock"]["copied"])
        self.assertEqual(rows["com.miui.home"]["tier"], "blocked")
        self.assertFalse(report["automatic_copy_allowed"])
        self.assertFalse(report["flashable_zip_allowed"])

    def test_shared_packages_are_not_ranked_as_donor_only(self):
        report = rank({"apks":[{"package_name":"com.android.deskclock","path":"Clock.apk"}]},
                      {"donor_only_packages":[],"packages":[]})
        self.assertEqual(report["review_queue"], [])

if __name__ == "__main__":
    unittest.main()
