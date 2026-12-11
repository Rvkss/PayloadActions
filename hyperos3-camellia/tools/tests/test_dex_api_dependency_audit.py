import sys
import unittest
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dex_api_dependency_audit import dex_tables, uleb128, summarize_providers, scan_archive

def make_dex():
    # Tiny valid DEX header with two strings, two type IDs and one class definition.
    strings = [b"Lcom/miui/Test;", b"Ljava/lang/Object;"]
    header = bytearray(112)
    header[:8] = b"dex\n035\0"
    string_off = len(header)
    type_off = string_off + 8
    class_off = type_off + 8
    data_off = class_off + 32
    data = bytearray()
    string_offsets=[]
    for value in strings:
        string_offsets.append(data_off + len(data))
        data.append(len(value))
        data.extend(value + b"\0")
    struct = __import__("struct")
    struct.pack_into("<I",header,0x38,2)
    struct.pack_into("<I",header,0x3c,string_off)
    struct.pack_into("<I",header,0x40,2)
    struct.pack_into("<I",header,0x44,type_off)
    struct.pack_into("<I",header,0x60,1)
    struct.pack_into("<I",header,0x64,class_off)
    tables=bytearray()
    for off in string_offsets: tables.extend(struct.pack("<I",off))
    tables.extend(struct.pack("<II",0,1))
    tables.extend(struct.pack("<I",0)+bytes(28))
    return bytes(header+tables+data)

class DexApiDependencyAuditTests(unittest.TestCase):
    def test_reads_type_references_and_defined_classes(self):
        refs, defined = dex_tables(make_dex())
        self.assertIn("Lcom/miui/Test;",refs)
        self.assertIn("Ljava/lang/Object;",refs)
        self.assertEqual(defined,{"Lcom/miui/Test;"})

    def test_missing_classes_are_grouped_by_donor_provider_jar(self):
        owners = {
            "Lmiui/os/Build;":["system_ext/framework/miui-framework.jar"],
            "Lmiui/content/res/ThemeResources;":["system_ext/framework/miui-framework.jar"],
            "Lcom/xiaomi/mirror/MirrorManager;":["system_ext/framework/xiaomi-framework.jar"],
        }
        result = summarize_providers(set(owners), owners)
        self.assertEqual(result[0]["jar"], "system_ext/framework/miui-framework.jar")
        self.assertEqual(result[0]["missing_class_count"], 2)
        self.assertEqual(result[1]["missing_class_count"], 1)

    def test_reads_jvm_class_entries_from_framework_jar(self):
        with tempfile.TemporaryDirectory() as td:
            jar = Path(td) / "vendor.xiaomi.hardware.test.jar"
            with zipfile.ZipFile(jar, "w") as zf:
                zf.writestr("com/xiaomi/NetworkBoost/BoostManager.class", b"not-parsed-class-bytes")
            refs, defined, errors = scan_archive(jar)
            self.assertEqual(refs, set())
            self.assertEqual(defined, {"Lcom/xiaomi/NetworkBoost/BoostManager;"})
            self.assertEqual(errors, [])

    def test_resource_only_apk_is_not_a_dex_parse_error(self):
        with tempfile.TemporaryDirectory() as td:
            apk = Path(td) / "overlay.apk"
            with zipfile.ZipFile(apk, "w") as zf:
                zf.writestr("res/values/strings.xml", "<resources/>")
            refs, defined, errors = scan_archive(apk)
            self.assertEqual(refs, set())
            self.assertEqual(defined, set())
            self.assertEqual(errors, [])

    def test_corrupt_archive_is_reported(self):
        with tempfile.TemporaryDirectory() as td:
            apk = Path(td) / "broken.apk"
            apk.write_bytes(b"not-a-zip")
            _, _, errors = scan_archive(apk)
            self.assertTrue(errors)

    def test_uleb128(self):
        self.assertEqual(uleb128(bytes([0xAC,0x02]),0),(300,2))

if __name__=="__main__":
    unittest.main()
