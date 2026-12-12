import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from india_ims_radio_audit import audit


class IndiaImsRadioAuditTests(unittest.TestCase):
    def test_finds_named_files_and_init_references_without_copy_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "vendor"
            (root / "bin").mkdir(parents=True)
            (root / "etc" / "init").mkdir(parents=True)
            (root / "bin" / "ipsec_mon").write_bytes(b"not-a-real-binary")
            rc = root / "etc" / "init" / "ipsec_mon.rc"
            rc.write_text("service ipsec_mon /vendor/bin/ipsec_mon\n", encoding="utf-8")
            manifest = Path(tmp) / "proprietary.txt"
            manifest.write_text("vendor/bin/ipsec_mon\n", encoding="utf-8")
            report = audit({"vendor": str(root)}, str(manifest))
            self.assertEqual(report["candidate_file_count"], 2)
            binary = next(x for x in report["candidates"] if x["path"] == "vendor/bin/ipsec_mon")
            self.assertTrue(binary["listed_in_device_proprietary_manifest"])
            self.assertFalse(report["automatic_copy_allowed"])
            self.assertTrue(any(x["init_or_policy_reference_lines"] for x in report["candidates"]))

    def test_flags_unlisted_candidate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "vendor"
            (root / "etc" / "mdota").mkdir(parents=True)
            (root / "etc" / "mdota" / "operator.mcf").write_text("operator config", encoding="utf-8")
            report = audit({"vendor": str(root)})
            self.assertEqual(report["candidate_file_count"], 1)
            self.assertFalse(report["candidates"][0]["listed_in_device_proprietary_manifest"])
            self.assertFalse(report["automatic_copy_allowed"])


if __name__ == "__main__":
    unittest.main()
