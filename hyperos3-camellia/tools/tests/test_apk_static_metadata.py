import sys
import pathlib
import unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from apk_static_metadata import parse_badging, parse_permissions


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


if __name__ == "__main__":
    unittest.main()
