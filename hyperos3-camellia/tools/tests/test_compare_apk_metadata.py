import json
import pathlib
import tempfile
import unittest
from compare_apk_metadata import summarize


class CompareApkMetadataTests(unittest.TestCase):
    def test_reports_donor_only_and_permission_deltas(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            target = root / "target.json"
            donor = root / "donor.json"
            target.write_text(json.dumps({"apks": [
                {"package_name": "com.example.a", "version_code": "1",
                 "requested_permissions": ["android.permission.INTERNET"],
                 "shared_libraries": [], "native_code": ["arm64-v8a"]}
            ]}))
            donor.write_text(json.dumps({"apks": [
                {"package_name": "com.example.a", "version_code": "2",
                 "requested_permissions": ["android.permission.CAMERA"],
                 "shared_libraries": ["com.xiaomi.feature"],
                 "native_code": ["arm64-v8a"]},
                {"package_name": "com.example.b", "version_code": "1"}
            ]}))
            got = summarize(target, donor)
            self.assertEqual(got["donor_only_packages"], ["com.example.b"])
            match = got["packages"][0]
            self.assertEqual(match["donor_added_permissions"], ["android.permission.CAMERA"])
            self.assertEqual(match["donor_removed_permissions"], ["android.permission.INTERNET"])
            self.assertEqual(match["donor_version_code"], "2")
            self.assertIn("not automatically safe", got["limitations"][3])

    def test_duplicate_package_variants_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            t, d = root / "t.json", root / "d.json"
            data = {"apks": [
                {"package_name": "com.example.a", "path": "one.apk"},
                {"package_name": "com.example.a", "path": "two.apk"}
            ]}
            t.write_text(json.dumps(data))
            d.write_text(json.dumps(data))
            got = summarize(t, d)
            self.assertEqual(got["duplicate_package_names"]["target"]["com.example.a"], 2)
            self.assertEqual(len(got["packages"]), 4)


if __name__ == "__main__":
    unittest.main()
