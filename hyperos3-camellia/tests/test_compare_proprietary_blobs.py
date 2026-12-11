import importlib.util
import pathlib
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).parents[1] / "tools" / "compare_proprietary_blobs.py"
SPEC = importlib.util.spec_from_file_location("compare_proprietary_blobs", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class BlobCoverageTests(unittest.TestCase):
    def test_vendor_and_odm_paths(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            listing = root / "proprietary-files.txt"
            listing.write_text("vendor/lib64/libfoo.so\nodm/etc/camera.xml;FIX_SONAME\n# comment\n")
            self.assertEqual(list(MODULE.expected_entries(listing)), [
                ("vendor", "lib64/libfoo.so", None),
                ("odm", "etc/camera.xml", None),
            ])

if __name__ == "__main__":
    unittest.main()
