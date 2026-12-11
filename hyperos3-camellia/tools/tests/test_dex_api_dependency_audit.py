import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dex_api_dependency_audit import dex_tables, uleb128, summarize_providers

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

    def test_uleb128(self):
        self.assertEqual(uleb128(bytes([0xAC,0x02]),0),(300,2))

if __name__=="__main__":
    unittest.main()
