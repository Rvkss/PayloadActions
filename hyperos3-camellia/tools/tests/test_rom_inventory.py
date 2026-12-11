import json
import pathlib
import subprocess
import sys
import tempfile
import unittest


SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "rom_inventory.py"


class RomInventoryOutputTests(unittest.TestCase):
    def test_writes_valid_json_with_terminal_newline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp) / "rom"
            root.mkdir()
            (root / "sample.apk").write_bytes(b"test-apk")
            output = pathlib.Path(tmp) / "inventory.json"
            subprocess.run(
                [sys.executable, str(SCRIPT), str(root), "--out", str(output)],
                check=True,
                capture_output=True,
                text=True,
            )
            raw = output.read_text(encoding="utf-8")
            self.assertTrue(raw.endswith("\n"))
            report = json.loads(raw)
            self.assertEqual(report["file_count"], 1)
            self.assertEqual(report["files"][0]["kind"], "apk")


if __name__ == "__main__":
    unittest.main()
