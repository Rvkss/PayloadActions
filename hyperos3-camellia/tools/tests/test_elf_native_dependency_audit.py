import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from elf_native_dependency_audit import audit, critical

class ElfNativeDependencyAuditTests(unittest.TestCase):
    def test_critical_hardware_names_are_flagged(self):
        self.assertTrue(critical("vendor/lib64/libmtkcam.so"))
        self.assertTrue(critical("libaudio.primary.so"))
        self.assertFalse(critical("libexample_ui_helper.so"))

    def test_missing_dependencies_and_machine_mismatch_are_reported(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            target = root / "target"
            donor = root / "donor"
            (target / "vendor/lib64").mkdir(parents=True)
            (donor / "vendor/lib64").mkdir(parents=True)
            (target / "vendor/lib64/libc.so").write_bytes(b"fixture")
            (donor / "vendor/lib64/libmtkcam.so").write_bytes(b"fixture")
            def fake_inspect(path):
                if path.name == "libc.so":
                    return {"path":path.as_posix(),"relative_path":"vendor/lib64/libc.so",
                            "elf_class":"ELF64","machine":"AArch64","soname":"libc.so","needed":[]}
                return {"path":path.as_posix(),"relative_path":"vendor/lib64/libmtkcam.so",
                        "elf_class":"ELF64","machine":"ARM","soname":"libmtkcam.so",
                        "needed":["libc.so","libmissingvendor.so"]}
            with patch("elf_native_dependency_audit.inspect_elf", side_effect=fake_inspect):
                report = audit(target, donor)
            self.assertEqual(report["target_shared_object_count"],1)
            self.assertEqual(report["donor_shared_object_count"],1)
            item = report["libraries"][0]
            self.assertEqual(item["missing_target_dependencies"],["libmissingvendor.so"])
            self.assertEqual(item["machine_mismatches"][0]["needed"],"libc.so")
            self.assertTrue(item["device_critical_name"])
            self.assertFalse(report["automatic_copy_allowed"])

    def test_empty_roots_are_valid(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            (root/"target").mkdir()
            (root/"donor").mkdir()
            report=audit(root/"target",root/"donor")
            self.assertEqual(report["donor_shared_object_count"],0)
            self.assertEqual(report["libraries"],[])

if __name__ == "__main__":
    unittest.main()
