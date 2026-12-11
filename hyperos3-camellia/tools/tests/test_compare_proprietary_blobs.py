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

    def test_system_as_root_path_is_resolved(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            system = root / "system"
            nested = system / "system" / "lib64"
            nested.mkdir(parents=True)
            blob = nested / "libstagefright_bufferqueue_helper.so"
            blob.write_bytes(b"system-as-root-library")
            listing = root / "proprietary-files.txt"
            listing.write_text(
                "system/lib64/libstagefright_bufferqueue_helper.so:vendor/lib64/libstagefright_bufferqueue_helper-v33.so;FIX_SONAME\\n",
                encoding="utf-8",
            )
            report = compare(listing, {"system": system})
            self.assertEqual(report["counts"], {"present_at_regional_alias": 1})
            self.assertEqual(report["regional_source_manifest"][0]["resolved_india_path"],
                             "system/lib64/libstagefright_bufferqueue_helper.so")
            self.assertEqual(report["unresolved_entries"], 0)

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

    def test_system_and_system_ext_source_entries_are_audited(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            system = root / "system"
            system_ext = root / "system_ext"
            (system / "lib64").mkdir(parents=True)
            (system_ext / "etc" / "permissions").mkdir(parents=True)
            lib = system / "lib64" / "libstagefright_bufferqueue_helper.so"
            perm = system_ext / "etc" / "permissions" / "com.android.hotwordenrollment.common.util.xml"
            lib.write_bytes(b"system-side-library")
            perm.write_bytes(b"<permissions/>")
            listing = root / "proprietary-files.txt"
            listing.write_text(
                "system/lib64/libstagefright_bufferqueue_helper.so:vendor/lib64/libstagefright_bufferqueue_helper-v33.so;FIX_SONAME\n"
                "system_ext/etc/permissions/com.android.hotwordenrollment.common.util.xml\n",
                encoding="utf-8",
            )
            parsed = list(expected_entries(listing))
            self.assertEqual(parsed, [
                ("system", "lib64/libstagefright_bufferqueue_helper.so", None),
                ("system_ext", "etc/permissions/com.android.hotwordenrollment.common.util.xml", None),
            ])
            report = compare(listing, {
                "vendor": None, "odm": None, "product": None,
                "system": system, "system_ext": system_ext,
            })
            self.assertEqual(report["entries_checked"], 2)
            self.assertEqual(report["resolved_entries"], 2)
            self.assertEqual(report["unresolved_entries"], 0)
            self.assertEqual(report["counts"], {"present_unhashed": 2})

if __name__ == "__main__":
    unittest.main()
