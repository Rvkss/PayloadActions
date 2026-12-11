#!/usr/bin/env python3
"""Compare ELF shared-library dependencies in extracted target and donor ROM trees.

This is a static inventory only. It does not approve cross-device libraries.
"""
from __future__ import annotations
import argparse
import json
import re
import subprocess
from pathlib import Path

NEEDED_RE = re.compile(r"\(NEEDED\).*\[([^]]+)\]")
SONAME_RE = re.compile(r"\(SONAME\).*\[([^]]+)\]")
MACHINE_RE = re.compile(r"^\s*Machine:\s*(.+)$", re.M)
CLASS_RE = re.compile(r"^\s*Class:\s*(.+)$", re.M)
CRITICAL_WORDS = (
    "mtk", "mediatek", "camera", "audio", "radio", "ims", "sensor",
    "gralloc", "composer", "vulkan", "codec", "power", "thermal",
    "fingerprint", "hidl", "wifi", "bluetooth", "connectivity", "modem",
)

def readelf(path: Path, flag: str) -> str:
    p = subprocess.run(["readelf", flag, str(path)], stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                       errors="replace")
    if p.returncode:
        raise ValueError(p.stdout.strip()[:500] or f"readelf {flag} failed")
    return p.stdout

def inspect_elf(path: Path) -> dict:
    header = readelf(path, "-h")
    dynamic = readelf(path, "-d")
    machine = MACHINE_RE.search(header)
    elf_class = CLASS_RE.search(header)
    needed = sorted(set(NEEDED_RE.findall(dynamic)))
    sonames = SONAME_RE.findall(dynamic)
    return {
        "path": path.as_posix(),
        "elf_class": elf_class.group(1).strip() if elf_class else None,
        "machine": machine.group(1).strip() if machine else None,
        "soname": sonames[0] if sonames else path.name,
        "needed": needed,
    }

def inventory(root: Path) -> tuple[list[dict], list[dict]]:
    rows, errors = [], []
    for path in sorted(root.rglob("*.so")):
        if not path.is_file():
            continue
        try:
            item = inspect_elf(path)
            item["relative_path"] = path.relative_to(root).as_posix()
            rows.append(item)
        except Exception as exc:
            errors.append({"path":path.relative_to(root).as_posix(),"error":str(exc)})
    return rows, errors

def critical(name: str) -> bool:
    low = name.lower()
    return any(word in low for word in CRITICAL_WORDS)

def audit(target_root: Path, donor_root: Path) -> dict:
    target, target_errors = inventory(target_root)
    donor, donor_errors = inventory(donor_root)
    target_names = set()
    target_machines = {}
    for item in target:
        target_names.add(item["soname"])
        target_names.add(Path(item["relative_path"]).name)
        target_machines.setdefault(item["soname"], set()).add(item["machine"])
    rows = []
    for item in donor:
        missing = [name for name in item["needed"] if name not in target_names]
        machine_mismatch = []
        for name in item["needed"]:
            if name in target_machines and item["machine"] not in target_machines[name]:
                machine_mismatch.append({
                    "needed":name,
                    "donor_machine":item["machine"],
                    "target_machines":sorted(x for x in target_machines[name] if x),
                })
        rows.append({
            **item,
            "missing_target_dependencies":missing,
            "machine_mismatches":machine_mismatch,
            "device_critical_name":critical(item["soname"]) or critical(item["relative_path"]),
            "static_review_only":True,
        })
    rows.sort(key=lambda x:(-len(x["missing_target_dependencies"]),
                            -len(x["machine_mismatches"]),x["relative_path"]))
    return {
        "schema":"camellia-elf-native-dependency-audit-v1",
        "mode":"readelf_elf_header_and_dynamic_needed_inventory_not_runtime_compatibility",
        "target_shared_object_count":len(target),
        "donor_shared_object_count":len(donor),
        "target_soname_count":len({x["soname"] for x in target}),
        "donor_soname_count":len({x["soname"] for x in donor}),
        "target_parse_errors":target_errors,
        "donor_parse_errors":donor_errors,
        "donor_libraries_with_missing_target_dependencies":sum(bool(x["missing_target_dependencies"]) for x in rows),
        "donor_libraries_with_machine_mismatches":sum(bool(x["machine_mismatches"]) for x in rows),
        "donor_device_critical_named_libraries":sum(x["device_critical_name"] for x in rows),
        "libraries":rows,
        "limitations":[
            "DT_NEEDED name presence does not prove symbol or symbol-version compatibility",
            "No relocation, JNI, linker namespace, VNDK, APEX or runtime loading test is performed",
            "Partition, vendor API level, linker namespace and SELinux access are not validated",
            "All Beryl hardware libraries remain prohibited from transplantation to MT6833 camellia",
            "No library is approved for copying or installation by this report",
        ],
        "automatic_copy_allowed":False,
        "flashable_zip_allowed":False,
    }

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--target-root",required=True,type=Path)
    ap.add_argument("--donor-root",required=True,type=Path)
    ap.add_argument("--out",required=True,type=Path)
    args=ap.parse_args()
    report=audit(args.target_root,args.donor_root)
    args.out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({k:report[k] for k in (
        "target_shared_object_count","donor_shared_object_count",
        "donor_libraries_with_missing_target_dependencies",
        "donor_libraries_with_machine_mismatches","donor_device_critical_named_libraries",
        "automatic_copy_allowed")},indent=2))

if __name__=="__main__":
    main()
