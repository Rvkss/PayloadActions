import pathlib,sys,tempfile,unittest
from unittest.mock import patch,Mock
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from apk_signer_audit import verify,compare
class SignerAuditTests(unittest.TestCase):
 @patch("apk_signer_audit.subprocess.run")
 def test_extracts_certificate_digest_and_schemes(self,run):
  run.return_value=Mock(returncode=0,stdout="Signer #1 certificate SHA-256 digest: AA:BB:CC\nVerified using v2 scheme (APK Signature Scheme v2): true\n")
  with tempfile.TemporaryDirectory() as td:
   apk=pathlib.Path(td)/"x.apk";apk.touch(); got=verify(apk,"apksigner")
  self.assertTrue(got["verified"]);self.assertEqual(got["certificate_sha256"],["aabbcc"]);self.assertTrue(got["signature_schemes"]["v2"])
 def test_flags_signer_mismatch(self):
  t={"scan_complete":True,"apk_count":1,"apks":[{"package_name":"pkg","path":"t.apk","verified":True,"certificate_sha256":["aa"]}]}
  d={"scan_complete":True,"apk_count":1,"apks":[{"package_name":"pkg","path":"d.apk","verified":True,"certificate_sha256":["bb"]}]}
  got=compare(t,d);self.assertEqual(got["certificate_mismatches_or_unverified"],1);self.assertFalse(got["flashable_zip_allowed"])
if __name__=="__main__":unittest.main()
