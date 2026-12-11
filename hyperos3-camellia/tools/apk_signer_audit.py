#!/usr/bin/env python3
"""Compare APK signing-certificate digests for matching target and donor packages."""
from __future__ import annotations
import argparse,json,re,subprocess
from pathlib import Path
CERT=re.compile(r"Signer #\d+ certificate SHA-256 digest:\s*([0-9a-fA-F:]+)")
SCHEME=re.compile(r"Verified using (v[123]) scheme \(APK Signature Scheme (v[123])\):\s*(true|false)",re.I)
def verify(apk:Path,tool:str)->dict:
    try:
        p=subprocess.run([tool,"verify","--verbose","--print-certs",str(apk)],
          stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",timeout=30)
        output=p.stdout
        certs=sorted({x.replace(":","").lower() for x in CERT.findall(output)})
        schemes={m.group(1).lower():m.group(3).lower()=="true" for m in SCHEME.finditer(output)}
        return {"verified":p.returncode==0,"exit_code":p.returncode,"certificate_sha256":certs,
          "signature_schemes":schemes,"error":None if p.returncode==0 else output[-2000:]}
    except (OSError,subprocess.TimeoutExpired) as exc:
        return {"verified":False,"exit_code":None,"certificate_sha256":[],"signature_schemes":{},"error":str(exc)}
def scan(report:dict,tool:str)->dict:
    rows=[]
    for apk in report.get("apks",[]):
        path=Path(apk.get("path",""))
        result=verify(path,tool) if path.is_file() else {"verified":False,"exit_code":None,"certificate_sha256":[],"signature_schemes":{},"error":"APK path unavailable"}
        rows.append({"package_name":apk.get("package_name"),"path":apk.get("path"),**result})
    return {"scan_complete":bool(rows) and all(x["verified"] for x in rows),"apk_count":len(rows),
      "verified_count":sum(x["verified"] for x in rows),"failed_count":sum(not x["verified"] for x in rows),"apks":rows}
def compare(target:dict,donor:dict)->dict:
    def grouped(report):
        out={}
        for x in report.get("apks",[]): out.setdefault(x.get("package_name"),[]).append(x)
        return out
    t,d=grouped(target),grouped(donor); rows=[]
    for pkg in sorted(set(t)&set(d)):
        for a in t[pkg]:
            for b in d[pkg]:
                same=bool(a.get("certificate_sha256")) and a.get("certificate_sha256")==b.get("certificate_sha256")
                rows.append({"package_name":pkg,"target_path":a.get("path"),"donor_path":b.get("path"),
                  "target_verified":a.get("verified",False),"donor_verified":b.get("verified",False),
                  "target_certificates":a.get("certificate_sha256",[]),"donor_certificates":b.get("certificate_sha256",[]),
                  "certificate_match":same if a.get("verified") and b.get("verified") else None,
                  "decision":"SAME_CERTIFICATE_STATIC_ONLY" if same else "SIGNER_MISMATCH_OR_UNVERIFIED"})
    return {"schema":"camellia-apk-signer-audit-v1","mode":"apksigner_certificate_digest_comparison",
      "target_scan_complete":target.get("scan_complete",False),"donor_scan_complete":donor.get("scan_complete",False),
      "target_apk_count":target.get("apk_count",0),"donor_apk_count":donor.get("apk_count",0),
      "matched_package_variants":len(rows),"certificate_matches":sum(x["certificate_match"] is True for x in rows),
      "certificate_mismatches_or_unverified":sum(x["certificate_match"] is not True for x in rows),
      "target_only_packages":sorted(set(grouped(target))-set(grouped(donor))),
      "donor_only_packages":sorted(set(grouped(donor))-set(grouped(target))),"packages":rows,
      "limitations":["Certificate equality alone does not prove platform signature lineage, shared UID or privileged permission eligibility",
        "Rotation lineage, signing block policy, installer behavior and runtime enforcement are not tested",
        "No APK is copied, installed or approved"],"automatic_copy_allowed":False,"flashable_zip_allowed":False}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--target-apks",required=True,type=Path);p.add_argument("--donor-apks",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path);p.add_argument("--apksigner",default="apksigner")
    a=p.parse_args()
    t=scan(json.loads(a.target_apks.read_text(encoding="utf-8")),a.apksigner)
    d=scan(json.loads(a.donor_apks.read_text(encoding="utf-8")),a.apksigner)
    result=compare(t,d);result["target_verification"]= {k:v for k,v in t.items() if k!="apks"};result["donor_verification"]={k:v for k,v in d.items() if k!="apks"}
    result["target_apks"]=t["apks"];result["donor_apks"]=d["apks"]
    a.out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("target_apk_count","donor_apk_count","matched_package_variants","certificate_matches","certificate_mismatches_or_unverified")},indent=2))
if __name__=="__main__":main()
