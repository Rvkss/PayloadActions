import tempfile
import unittest
from pathlib import Path

from kernel_defconfig_compare import parse_config, compare, build_report


class KernelDefconfigCompareTests(unittest.TestCase):
    def test_parse_set_and_unset_symbols(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.config"
            path.write_text('CONFIG_FOO=y\nCONFIG_BAR="abc"\n# CONFIG_BAZ is not set\n# comment\n')
            self.assertEqual(parse_config(path), {"FOO": "y", "BAR": '"abc"', "BAZ": "n"})

    def test_compare_reports_changed_and_missing_symbols(self):
        self.assertEqual(compare({"FOO": "y", "BAR": "m"}, {"FOO": "n", "BAZ": "y"}), [
            {"symbol": "BAR", "reference": "m", "candidate": "not_recorded"},
            {"symbol": "BAZ", "reference": "not_recorded", "candidate": "y"},
            {"symbol": "FOO", "reference": "y", "candidate": "n"},
        ])

    def test_report_never_approves_selection_or_flash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ref, candidate, output = root / "ref", root / "candidate", root / "out.json"
            ref.write_text("CONFIG_FOO=y\n")
            candidate.write_text("# CONFIG_FOO is not set\n")
            report = build_report(ref, {"candidate": candidate})
            self.assertEqual(report["comparisons"]["candidate"]["difference_count"], 1)
            self.assertFalse(report["automatic_config_selection"])
            self.assertFalse(report["kernel_build_approved"])
            self.assertFalse(report["flash_approved"])


if __name__ == "__main__":
    unittest.main()
