import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from integration_release_gate import evaluate

class ReleaseGateTests(unittest.TestCase):
    def test_missing_evidence_blocks_release(self):
        p={"apk_scan":{"target_scan_complete":False,"donor_scan_complete":False,"donor_parse_errors":62},
           "release_gate":{"automatic_merge_allowed":False}}
        r=evaluate(p,{}, {})
        self.assertEqual(r["result"],"BLOCKED")
        self.assertFalse(r["flashable_zip_authorized"])
    def test_india_blob_missing_or_hash_mismatch_blocks_release(self):
        p={"apk_scan":{"target_scan_complete":True,"donor_scan_complete":True,"donor_parse_errors":0},
           "release_gate":{"automatic_merge_allowed":False}}
        i={"entries_checked":1277,"counts":{"present_unhashed":1266,"missing":3,"hash_mismatch":8}}
        d={"model":"M2103K19I","sku_verified":True,"jio_volte_5g":"PASS","required_tests":"ALL_PASS"}
        r=evaluate(p,i,d)
        self.assertEqual(r["result"],"BLOCKED")
        self.assertFalse(r["flashable_zip_authorized"])

    def test_complete_evidence_passes_gate(self):
        p={"apk_scan":{"target_scan_complete":True,"donor_scan_complete":True,"donor_parse_errors":0},
           "release_gate":{"automatic_merge_allowed":False}}
        i={"entries_checked":1277,"counts":{"present_unhashed":1277,"missing":0,"hash_mismatch":0}}
        d={"model":"M2103K19I","sku_verified":True,"jio_volte_5g":"PASS","required_tests":"ALL_PASS"}
        r=evaluate(p,i,d)
        self.assertEqual(r["result"],"PASS")
        self.assertTrue(r["flashable_zip_authorized"])

if __name__=="__main__":
    unittest.main()
