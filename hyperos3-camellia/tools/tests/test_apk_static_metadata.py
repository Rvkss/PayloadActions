import sys
import pathlib
import unittest
from unittest.mock import patch, Mock
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from apk_static_metadata import parse_badging, parse_permissions, parse_xmltree, inspect


class ApkMetadataTests(unittest.TestCase):
    def test_parses_identity_sdk_permissions_and_native_abis(self):
        sample = """package: name='com.example.app' versionCode='42' versionName='3.1'
sdkVersion:'26'
targetSdkVersion:'35'
uses-permission: name='android.permission.INTERNET'
uses-library: name='com.xiaomi.feature'
native-code: 'arm64-v8a' 'armeabi-v7a'
"""
        got = parse_badging(sample)
        self.assertEqual(got["package_name"], "com.example.app")
        self.assertEqual(got["version_code"], "42")
        self.assertEqual(got["min_sdk"], "26")
        self.assertEqual(got["target_sdk"], "35")
        self.assertIn("android.permission.INTERNET", got["requested_permissions"])
        self.assertEqual(got["shared_libraries"], ["com.xiaomi.feature"])
        self.assertEqual(got["native_code"], ["arm64-v8a", "armeabi-v7a"])

    def test_permission_dump_is_deduplicated(self):
        sample = """uses-permission: name='android.permission.INTERNET'
uses-permission: name='android.permission.INTERNET'
uses-permission-sdk-23: name='android.permission.CAMERA'
"""
        self.assertEqual(parse_permissions(sample), [
            "android.permission.CAMERA", "android.permission.INTERNET"])

    def test_xmltree_fallback_extracts_package_permissions_and_libraries(self):
        sample = """E: manifest
  A: package="com.miui.example"
  E: uses-sdk
    A: android:minSdkVersion(0x0101020c)=(type 0x10)0x1a
    A: android:targetSdkVersion(0x01010270)=(type 0x10)0x23
  E: uses-permission
    A: android:name(0x01010003)="android.permission.INTERNET"
  E: uses-library
    A: android:name(0x01010003)="miui.framework"
"""
        got = parse_xmltree(sample)
        self.assertEqual(got["package_name"], "com.miui.example")
        self.assertEqual(got["min_sdk"], "26")
        self.assertEqual(got["target_sdk"], "35")
        self.assertEqual(got["requested_permissions"], ["android.permission.INTERNET"])
        self.assertEqual(got["shared_libraries"], ["miui.framework"])

    @patch("apk_static_metadata.subprocess.run")
    def test_inspect_uses_xmltree_when_badging_has_no_identity(self, run):
        run.side_effect = [
            Mock(stdout="ERROR: resource table invalid", returncode=1),
            Mock(stdout="ERROR: resource table invalid", returncode=1),
            Mock(stdout='E: manifest\\n  A: package="com.miui.fallback"\\n  E: uses-permission\\n    A: android:name(0x01010003)="android.permission.CAMERA"\\n', returncode=0),
        ]
        got = inspect(pathlib.Path("fallback.apk"), "aapt")
        self.assertEqual(got["package_name"], "com.miui.fallback")
        self.assertEqual(got["requested_permissions"], ["android.permission.CAMERA"])
        self.assertTrue(got["manifest_xmltree_fallback"])
        self.assertFalse(got["metadata_partial"])

    @patch("apk_static_metadata.subprocess.run")
    def test_inspect_preserves_partial_output_on_nonzero_aapt_exit(self, run):
        run.side_effect = [
            Mock(stdout="package: name='com.example.partial' versionCode='7'\nsdkVersion:'36'\nuses-permission: name='android.permission.CAMERA'\nERROR: resource table warning", returncode=1),
            Mock(stdout="uses-permission: name='android.permission.INTERNET'\n", returncode=1),
        ]
        got = inspect(pathlib.Path("partial.apk"), "aapt")
        self.assertEqual(got["package_name"], "com.example.partial")
        self.assertEqual(got["min_sdk"], "36")
        self.assertEqual(got["requested_permissions"], [
            "android.permission.CAMERA", "android.permission.INTERNET"])
        self.assertTrue(got["metadata_partial"])
        self.assertEqual(got["aapt_exit_codes"], {"badging": 1, "permissions": 1})


if __name__ == "__main__":
    unittest.main()
