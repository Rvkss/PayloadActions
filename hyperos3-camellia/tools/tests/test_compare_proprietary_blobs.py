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
            listing.write_text(f"vendor/firmware.bin|{digest}\\n", encoding="utf-8")
            entries = list(expected_entries(listing))
            self.assertEqual(entries, [("vendor", "firmware.bin", digest)])
            report = compare(listing, {"vendor": vendor, "odm": None, "product": None})
            self.assertEqual(report["counts"], {"hash_match": 1})
            self.assertEqual(report["entries"][0]["actual_sha1"], digest)

    def test_hash_mismatch_is_reported(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vendor = root / "vendor"
            vendor.mkdir()
            (vendor / "blob.bin").write_bytes(b"wrong")
            listing = root / "proprietary-files.txt"
            listing.write_text("vendor/blob.bin|" + "0" * 40 + "\\n", encoding="utf-8")
            report = compare(listing, {"vendor": vendor, "odm": None, "product": None})
            self.assertEqual(report["counts"], {"hash_mismatch": 1})

    def test_unpinned_file_is_presence_only(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vendor = root / "vendor"
            vendor.mkdir()
            (vendor / "audio.xml").write_text("stock")
            listing = root / "proprietary-files.txt"
            listing.write_text("vendor/audio.xml\\n", encoding="utf-8")
            report = compare(listing, {"vendor": vendor, "odm": None, "product": None})
            self.assertEqual(report["counts"], {"present_unhashed": 1})

if __name__ == "__main__":
    unittest.main()
