#!/usr/bin/env python3
"""Audit APK-requested permissions against target/donor permission XML and privapp allowlists."""
from __future__ import annotations
import argparse, json
import xml.etree.ElementTree as ET
from pathlib import Path
ANDROID = "{http://schemas.android.com/apk/res/android}"
def attr(node, name): return node.attrib.get(ANDROID+name) or node.attrib.get(name)
def xmls(root): return sorted(root.rglob("*.xml")) if root and root.exists() else []
def definitions(root):
    out, errors = {}, []
    for path in xmls(root):
        try: tree=ET.parse(path)
        except (ET.ParseError,OSError) as exc: errors.append({"path":str(path),"error":str(exc)}); continue
        for node in tree.iter():
            if node.tag.split("}")[-1] != "permission": continue
            name=attr(node,"name")
            if name: out.setdefault(name,[]).append({"protection_level":attr(node,"protectionLevel") or "normal (implicit/unspecified)","source":path.as_posix()})
    return out,errors
def allowlists(root):
    out,errors={},[]
    for path in xmls(root):
        try: tree=ET.parse(path)
        except (ET.ParseError,OSError) as exc: errors.append({"path":str(path),"error":str(exc)}); continue
        for parent in tree.iter():
            if parent.tag.split("}")[-1]!="privapp-permissions": continue
            package=attr(parent,"package")
            if not package: continue
            row=out.setdefault(package,{"allow":set(),"deny":set(),"sources":[]}); row["sources"].append(path.as_posix())
            for child in parent:
                tag=child.tag.split("}")[-1]
                if tag not in ("permission","deny-permission"): continue
                name=attr(child,"name")
                if name: row["deny" if tag=="deny-permission" else "allow"].add(name)
    return {p:{"allow":sorted(v["allow"]),"deny":sorted(v["deny"]),"sources":sorted(set(v["sources"]))} for p,v in out.items()},errors
def audit(apk_report,tp,dp,ta,da):
    tdef,te=definitions(tp); ddef,de=definitions(dp); tal,tae=allowlists(ta); dal,dae=allowlists(da); rows=[]
    for apk in apk_report.get("apks",[]):
        pkg=apk.get("package_name")
        if not pkg: continue
        target=tal.get(pkg,{"allow":[],"deny":[]}); donor=dal.get(pkg,{"allow":[],"deny":[]})
        for perm in sorted(set(apk.get("requested_permissions",[]))):
            td=tdef.get(perm,[]); dd=ddef.get(perm,[])
            levels=sorted({x["protection_level"] for x in td+dd})
            privileged=any("privileged" in x.lower() for x in levels)
            signature=any("signature" in x.lower() for x in levels)
            rows.append({"package_name":pkg,"apk_path":apk.get("path"),"permission":perm,
              "target_definition_found":bool(td),"donor_definition_found":bool(dd),"protection_levels":levels,
              "privileged":privileged,"signature_protected":signature,
              "target_privapp_allowed":perm in target["allow"],"target_privapp_denied":perm in target["deny"],
              "donor_privapp_allowed":perm in donor["allow"],
              "decision":"REVIEW_PRIVILEGED_ALLOWLIST" if privileged else "REVIEW_SIGNATURE_PERMISSION" if signature else "REVIEW_UNDEFINED_TARGET_PERMISSION" if not td else "ORDINARY_PERMISSION_REVIEW",
              "static_review_only":True})
    rows.sort(key=lambda x:(x["package_name"],x["permission"]))
    return {"schema":"camellia-apk-permission-security-audit-v1","mode":"static_permission_xml_and_privapp_allowlist_comparison",
      "apk_count":len(apk_report.get("apks",[])),"permission_request_count":len(rows),
      "privileged_request_count":sum(x["privileged"] for x in rows),"signature_request_count":sum(x["signature_protected"] for x in rows),
      "undefined_target_permission_count":sum(not x["target_definition_found"] for x in rows),
      "privileged_missing_target_allowlist_count":sum(x["privileged"] and not x["target_privapp_allowed"] for x in rows),
      "privileged_explicitly_denied_count":sum(x["privileged"] and x["target_privapp_denied"] for x in rows),
      "parse_errors":{"target_permission_xml":te,"donor_permission_xml":de,"target_privapp_xml":tae,"donor_privapp_xml":dae},
      "permissions":rows,"limitations":["Static XML does not prove framework enforcement","Allowlist presence does not prove signer, shared UID, SELinux or runtime compatibility","No APK is copied, installed or approved"],
      "automatic_copy_allowed":False,"flashable_zip_allowed":False}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for flag in ("donor-apks","target-permissions","donor-permissions","target-privapp","donor-privapp","out"): p.add_argument("--"+flag,required=True,type=Path)
    a=p.parse_args()
    report=audit(json.loads(a.donor_apks.read_text(encoding="utf-8")),a.target_permissions,a.donor_permissions,a.target_privapp,a.donor_privapp)
    a.out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({k:report[k] for k in ("permission_request_count","privileged_request_count","signature_request_count","undefined_target_permission_count","privileged_missing_target_allowlist_count","privileged_explicitly_denied_count")},indent=2))
if __name__=="__main__": main()
