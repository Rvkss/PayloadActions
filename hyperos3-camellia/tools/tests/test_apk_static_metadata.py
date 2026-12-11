import struct
import sys
import pathlib
import tempfile
import zipfile
import unittest
from unittest.mock import patch, Mock
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from apk_static_metadata import parse_badging, parse_permissions, parse_xmltree, parse_binary_manifest, archive_native_abis, inspect

def make_axml():
    strings = ["manifest","package","com.miui.example","versionCode","uses-sdk",
               "minSdkVersion","targetSdkVersion","uses-permission","name",
               "android.permission.INTERNET","uses-library","miui.framework","application","service",
               "com.example.SyncService","exported","permission","com.example.BIND_SYNC"]
    index = {s:i for i,s in enumerate(strings)}
    pool_data = bytearray()
    offsets = []
    for value in strings:
        raw = value.encode("utf-8")
        offsets.append(len(pool_data))
        pool_data.extend(bytes([len(value),len(raw)]))
        pool_data.extend(raw + b"\0")
    pool_header_size = 28
    pool_size = pool_header_size + len(strings)*4 + len(pool_data)
    pool = bytearray(pool_header_size)
    struct.pack_into("<HHI",pool,0,0x0001,pool_header_size,pool_size)
    struct.pack_into("<I",pool,8,len(strings))
    struct.pack_into("<I",pool,12,0)
    struct.pack_into("<I",pool,16,0x100)
    struct.pack_into("<I",pool,20,pool_header_size+len(strings)*4)
    struct.pack_into("<I",pool,24,0)
    pool.extend(b"".join(struct.pack("<I",x) for x in offsets))
    pool.extend(pool_data)

    def start(name, attrs):
        size = 36 + len(attrs)*20
        chunk = bytearray(size)
        struct.pack_into("<HHI",chunk,0,0x0102,16,size)
        struct.pack_into("<II",chunk,8,1,0xffffffff)
        struct.pack_into("<II",chunk,16,0xffffffff,index[name])
        struct.pack_into("<HHHHHH",chunk,24,20,20,len(attrs),0,0,0)
        pos=36
        for attr,value,kind in attrs:
            struct.pack_into("<IIIHBBI",chunk,pos,0xffffffff,index[attr],
                             index[value] if kind=="string" else 0xffffffff,
                             8,0,0x03 if kind=="string" else (0x12 if kind=="bool" else 0x10),
                             index[value] if kind=="string" else int(value))
            pos += 20
        return chunk

    chunks = bytes(pool)
    chunks += bytes(start("manifest",[("package","com.miui.example","string"),
                                      ("versionCode","42","int")]))
    chunks += bytes(start("uses-sdk",[("minSdkVersion","26","int"),
                                      ("targetSdkVersion","35","int")]))
    chunks += bytes(start("uses-permission",[("name","android.permission.INTERNET","string")]))
    chunks += bytes(start("uses-library",[("name","miui.framework","string")]))
    chunks += bytes(start("application",[]))
    chunks += bytes(start("service",[("name","com.example.SyncService","string"),
                                     ("exported","1","bool"),
                                     ("permission","com.example.BIND_SYNC","string")]))
    total = 8 + len(chunks)
    header = struct.pack("<HHI",0x0003,8,total)
    return header + chunks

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

    def test_binary_manifest_fallback_extracts_core_metadata(self):
        got = parse_binary_manifest(make_axml())
        self.assertEqual(got["package_name"], "com.miui.example")
        self.assertEqual(got["version_code"], "42")
        self.assertEqual(got["min_sdk"], "26")
        self.assertEqual(got["target_sdk"], "35")
        self.assertEqual(got["requested_permissions"], ["android.permission.INTERNET"])
        self.assertEqual(got["shared_libraries"], ["miui.framework"])
        self.assertEqual(got["components"], [{
            "type":"service", "name":"com.example.SyncService",
            "exported":"true", "permission":"com.example.BIND_SYNC"}])

    def test_native_abi_scan_ignores_non_abi_lib_entries(self):
        with tempfile.TemporaryDirectory() as td:
            apk=pathlib.Path(td)/"sample.apk"
            with zipfile.ZipFile(apk,"w") as zf:
                zf.writestr("lib/arm64-v8a/libsample.so",b"x")
                zf.writestr("lib/javax.servlet-3.0.jar",b"x")
            self.assertEqual(archive_native_abis(apk),["arm64-v8a"])

    @patch("apk_static_metadata.subprocess.run")
    def test_binary_manifest_fallback_completes_partial_aapt_metadata(self, run):
        run.side_effect = [
            Mock(stdout="package: name='com.example.partial' versionCode='7'\nsdkVersion:'36'\nuses-permission: name='android.permission.CAMERA'\nERROR: resource table warning", returncode=1),
            Mock(stdout="uses-permission: name='android.permission.INTERNET'\n", returncode=1),
        ]
        with tempfile.TemporaryDirectory() as td:
            apk=pathlib.Path(td)/"partial.apk"
            with zipfile.ZipFile(apk,"w") as zf:
                zf.writestr("AndroidManifest.xml",make_axml())
            got = inspect(apk, "aapt")
        self.assertEqual(got["package_name"], "com.example.partial")
        self.assertEqual(got["min_sdk"], "36")
        self.assertEqual(got["requested_permissions"], [
            "android.permission.CAMERA", "android.permission.INTERNET"])
        self.assertEqual(got["manifest_fallback"], "binary_axml")
        self.assertFalse(got["metadata_partial"])
        self.assertEqual(got["aapt_exit_codes"], {"badging":1,"permissions":1,"xmltree":None})

if __name__ == "__main__":
    unittest.main()
