import importlib.util
import pathlib
import unittest

SCRIPT = pathlib.Path(__file__).parents[1] / "tools" / "audit_rom_inputs.py"
SPEC = importlib.util.spec_from_file_location("audit_rom_inputs", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class PartitionTokenTests(unittest.TestCase):
    def test_plain_image(self):
        self.assertEqual(MODULE.partition_token("images/vendor.img"), "vendor")

    def test_sparsechunk(self):
        self.assertEqual(MODULE.partition_token("images/vendor.img_sparsechunk.3"), "vendor")

    def test_bootloader_partition(self):
        self.assertEqual(MODULE.partition_token("images/lk.img"), "lk")

if __name__ == "__main__":
    unittest.main()
