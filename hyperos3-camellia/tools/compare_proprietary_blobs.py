#!/usr/bin/env python3
"""Compare camellia blob paths with India stock and emit a hash-pinned regional source manifest."""
from __future__ import annotations
import argparse
import hashlib
import json
import pathlib

ALIASES = {
    ("vendor", "etc/audio_param_global/"): "etc/audio_param/",
}

def expected_entries(path: pathlib.Path):
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line: continue
        line = line.split(";", 1)[0].strip()
        source_spec = line.split(":", 1)[0].strip()
        source, sep, expected_sha1 = source_spec.partition("|")
        source = source.strip()
        expected_sha1 = expected_sha1.strip().lower() if sep else None
        for partition in ("system_ext", "system", "vendor", "odm", "product"):
            prefix = partition + "/"
            if source.startswith(prefix):
                yield partition, source[len(prefix):], expected_sha1
                break

def sha1_file(path: pathlib.Path) -> str:
    digest = hashlib.sha1()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def resolve_path(partition: str, rel: str, root: pathlib.Path):
    direct = root / rel
    if direct.is_file() or direct.is_symlink():
        return direct, rel, False
    # Android system-as-root images can expose partition files below /system.
    # The extracted stock system image used here has build.prop at system/build.prop.
    if partition == "system":
        sar_rel = "system/" + rel
        sar_candidate = root / sar_rel
        if sar_candidate.is_file() or sar_candidate.is_symlink():
            return sar_candidate, sar_rel, True
    for (alias_partition, prefix), replacement in ALIASES.items():
        if partition == alias_partition and rel.startswith(prefix):
            alternate_rel = replacement + rel[len(prefix):]
            alternate = root / alternate_rel
            if alternate.is_file() or alternate.is_symlink():
                return alternate, alternate_rel, True
    return None, None, False

def compare(proprietary_list, roots):
    records, regional_manifest = [], []
    for partition, rel, expected_sha1 in expected_entries(proprietary_list):
        root = roots.get(partition)
        record = {"partition":partition,"path":rel,"expected_sha1":expected_sha1}
        if root is None:
            record.update(status="partition_not_extracted",resolved_path=None,size=None,actual_sha1=None)
        else:
            candidate, resolved_rel, is_alias = resolve_path(partition, rel, root)
            if candidate is None:
                record.update(status="missing",resolved_path=None,size=None,actual_sha1=None)
            else:
                try:
                    size = candidate.stat().st_size
                    actual_sha1 = sha1_file(candidate)
                    if expected_sha1 and actual_sha1 == expected_sha1:
                        status = "alias_hash_match" if is_alias else "hash_match"
                    elif expected_sha1:
                        status = "regional_hash_difference"
                    else:
                        status = "present_at_regional_alias" if is_alias else "present_unhashed"
                    record.update(status=status,resolved_path=resolved_rel,size=size,actual_sha1=actual_sha1)
                    regional_manifest.append({
                        "partition":partition,"source_list_path":rel,"resolved_india_path":resolved_rel,
                        "sha1":actual_sha1,"size":size,"upstream_expected_sha1":expected_sha1,
                        "upstream_pin_matches":(actual_sha1 == expected_sha1) if expected_sha1 else None,
                    })
                except OSError as exc:
                    record.update(status="read_error",resolved_path=resolved_rel,size=None,actual_sha1=None,error=str(exc))
        records.append(record)
    counts = {}
    for item in records:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    unresolved = counts.get("missing",0)+counts.get("read_error",0)+counts.get("partition_not_extracted",0)
    return {
        "mode":"read_only_india_source_path_hash_audit",
        "source_list":str(proprietary_list),
        "entries_checked":len(records),
        "counts":counts,
        "resolved_entries":len(regional_manifest),
        "unresolved_entries":unresolved,
        "india_source_path_coverage_percent":round(100.0*len(regional_manifest)/len(records),2) if records else 0.0,
        "regional_source_manifest":regional_manifest,
        "regional_source_manifest_entries":len(regional_manifest),
        "entries":records,
        "automatic_copy_allowed":False,
        "warning":"The manifest pins bytes from the verified India stock archive. It does not prove runtime compatibility or authorize donor binary integration.",
    }

def main() -> int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--proprietary-list",required=True,type=pathlib.Path)
    ap.add_argument("--vendor-root",required=True,type=pathlib.Path)
    ap.add_argument("--odm-root",type=pathlib.Path)
    ap.add_argument("--product-root",type=pathlib.Path)
    ap.add_argument("--system-root",type=pathlib.Path,
                    help="Extracted system filesystem root for source-list entries under system/")
    ap.add_argument("--system-ext-root",type=pathlib.Path,
                    help="Extracted system_ext filesystem root for source-list entries under system_ext/")
    ap.add_argument("--out",type=pathlib.Path,default=pathlib.Path("blob-coverage.json"))
    a=ap.parse_args()
    report=compare(a.proprietary_list,{"vendor":a.vendor_root,"odm":a.odm_root,
                                      "product":a.product_root,"system":a.system_root,
                                      "system_ext":a.system_ext_root})
    a.out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"entries_checked":report["entries_checked"],"counts":report["counts"],
                      "india_source_path_coverage_percent":report["india_source_path_coverage_percent"],
                      "manifest_entries":len(report["regional_source_manifest"]),
                      "automatic_copy_allowed":False,"report":str(a.out)},indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
