import json, pathlib, sys, tempfile, unittest
from unittest.mock import patch
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from overlay_static_audit import build, run_dump

class OverlayStaticAuditTests(unittest.TestCase):
    @patch("overlay_static_audit.subprocess.run")
    def test_xmltree_dump_targets_manifest_file(self, run):
        from unittest.mock import Mock
        run.return_value = Mock(returncode=0, stdout="manifest")
        with tempfile.TemporaryDirectory() as td:
            apk = pathlib.Path(td) / "overlay.apk"
            apk.touch()
            run_dump("aapt", "xmltree", apk)
        self.assertEqual(run.call_args.args[0][-1], "AndroidManifest.xml")

    @patch("overlay_static_audit.run_dump")
    def test_bundles_nonempty_overlay_and_skips_empty(self, dump):
        dump.return_value = {"exit_code": 0, "output": "ok", "truncated": False}
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "target-fs/product/overlay").mkdir(parents=True)
            (root / "donor-fs/product/overlay").mkdir(parents=True)
            good = root / "target-fs/product/overlay/a.apk"
            empty = root / "donor-fs/product/overlay/b.apk"
            good.write_bytes(b"apk-bytes")
            empty.write_bytes(b"")
            inv = {"target": [{"path": str(good), "category": "overlay", "size": 9}],
                   "donor": [{"path": str(empty), "category": "overlay", "size": 0}]}
            ip, zp, jp = root / "inventory.json", root / "overlays.zip", root / "out.json"
            ip.write_text(json.dumps(inv))
            result = build(ip, zp, jp)
            self.assertEqual(result["bundled_count"], 1)
            self.assertEqual(result["placeholder_or_missing_count"], 1)
            self.assertTrue(result["overlays"][0]["included"])
            self.assertEqual(result["overlays"][1]["status"], "zero_byte_placeholder")
            self.assertFalse(result["safety"]["flashable_zip_created"])

if __name__ == "__main__":
    unittest.main()
