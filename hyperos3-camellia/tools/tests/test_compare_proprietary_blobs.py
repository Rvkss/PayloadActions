import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compare_proprietary_blobs import compare, expected_entries

class CompareProprietaryBlobsTests(unittest.TestCase):
    def test_hash_suffix_is_not_treated_as_filename(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vendor = root / "vendor"
            vendor.mkdir()
            blob = vendor / "firmware.bin"
            blob.write_bytes(b"camellia-stock-firmware")
            digest = hashlib.sha1(blob.read_bytes()).hexdigest()
            listing = root / "proprietary-files.txt"
            listing.write_text(f"vendor/firmware.bin|{digest}\n", encoding="utf-8")
            self.assertEqual(list(expected_entries(listing)), [("vendor", "firmware.bin", digest)])
            report = compare(listing, {"vendor": vendor, "odm": None, "product": None})
            self.assertEqual(report["counts"], {"hash_match": 1})
            self.assertEqual(report["regional_source_manifest"][0]["sha1"], digest)

    def test_regional_hash_difference_is_pinned_not_hidden(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vendor = root / "vendor"
            vendor.mkdir()
            blob = vendor / "wifi.bin"
            blob.write_bytes(b"India-region-firmware")
            listing = root / "proprietary-files.txt"
            listing.write_text("vendor/wifi.bin|" + "0" * 40 + "\n", encoding="utf-8")
            report = compare(listing, {"vendor": vendor, "odm": None, "product": None})
            self.assertEqual(report["counts"], {"regional_hash_difference": 1})
            self.assertEqual(report["regional_source_manifest"][0]["sha1"],
                             hashlib.sha1(blob.read_bytes()).hexdigest())
            self.assertEqual(report["unresolved_entries"], 0)

    def test_india_audio_parameter_directory_alias(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vendor = root / "vendor"
            actual = vendor / "etc" / "audio_param"
            actual.mkdir(parents=True)
            (actual / "VoWVoiceCommand_AudioParam.xml").write_text("India audio config")
            listing = root / "proprietary-files.txt"
            listing.write_text("vendor/etc/audio_param_global/VoWVoiceCommand_AudioParam.xml\n", encoding="utf-8")
            report = compare(listing, {"vendor": vendor, "odm": None, "product": None})
            self.assertEqual(report["counts"], {"present_at_regional_alias": 1})
            self.assertEqual(report["regional_source_manifest"][0]["resolved_india_path"],
                             "etc/audio_param/VoWVoiceCommand_AudioParam.xml")
            self.assertEqual(report["unresolved_entries"], 0)

    def test_missing_path_remains_unresolved(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vendor = root / "vendor"
            vendor.mkdir()
            listing = root / "proprietary-files.txt"
            listing.write_text("vendor/not-present.bin\n", encoding="utf-8")
            report = compare(listing, {"vendor": vendor, "odm": None, "product": None})
            self.assertEqual(report["counts"], {"missing": 1})
            self.assertEqual(report["unresolved_entries"], 1)

    def test_unpinned_file_gets_local_sha1(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vendor = root / "vendor"
            vendor.mkdir()
            blob = vendor / "audio.xml"
            blob.write_text("stock")
            listing = root / "proprietary-files.txt"
            listing.write_text("vendor/audio.xml\n", encoding="utf-8")
            report = compare(listing, {"vendor": vendor, "odm": None, "product": None})
            self.assertEqual(report["counts"], {"present_unhashed": 1})
            self.assertEqual(report["regional_source_manifest"][0]["sha1"],
                             hashlib.sha1(blob.read_bytes()).hexdigest())

if __name__ == "__main__":
    unittest.main()
