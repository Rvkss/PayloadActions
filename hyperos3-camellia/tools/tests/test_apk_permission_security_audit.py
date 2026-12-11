import pathlib,sys,tempfile,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from apk_permission_security_audit import audit
class PermissionAuditTests(unittest.TestCase):
 def test_flags_privileged_permission_missing_target_allowlist(self):
  with tempfile.TemporaryDirectory() as td:
   r=pathlib.Path(td)
   for n in ("tp","dp","ta","da"): (r/n).mkdir()
   xml='<permissions><permission name="com.xiaomi.permission.SERVICE" protectionLevel="signature|privileged"/></permissions>'
   (r/"tp"/"p.xml").write_text(xml); (r/"dp"/"p.xml").write_text(xml)
   (r/"da"/"a.xml").write_text('<permissions><privapp-permissions package="com.miui.demo"><permission name="com.xiaomi.permission.SERVICE"/></privapp-permissions></permissions>')
   q=audit({"apks":[{"package_name":"com.miui.demo","path":"demo.apk","requested_permissions":["com.xiaomi.permission.SERVICE"]}]},r/"tp",r/"dp",r/"ta",r/"da")
   row=q["permissions"][0]; self.assertTrue(row["privileged"]); self.assertTrue(row["signature_protected"])
   self.assertFalse(row["target_privapp_allowed"]); self.assertEqual(q["privileged_missing_target_allowlist_count"],1)
   self.assertFalse(q["flashable_zip_allowed"])
 def test_detects_explicit_target_denial(self):
  with tempfile.TemporaryDirectory() as td:
   r=pathlib.Path(td)
   for n in ("tp","dp","ta","da"): (r/n).mkdir()
   (r/"tp"/"p.xml").write_text('<permissions><permission name="p" protectionLevel="privileged"/></permissions>')
   (r/"ta"/"a.xml").write_text('<permissions><privapp-permissions package="pkg"><deny-permission name="p"/></privapp-permissions></permissions>')
   q=audit({"apks":[{"package_name":"pkg","requested_permissions":["p"]}]},r/"tp",r/"dp",r/"ta",r/"da")
   self.assertEqual(q["privileged_explicitly_denied_count"],1)
if __name__=="__main__": unittest.main()
