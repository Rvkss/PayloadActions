#!/usr/bin/env python3
"""Compare ELF shared-library dependencies in extracted target and donor ROM trees.

This is a static inventory only. It does not approve cross-device libraries.
"""
from __future__ import annotations
import argparse
import json
import re
import subprocess
import tempfile
import zipfile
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
            item["source_type"] = "partition"
            rows.append(item)
        except Exception as exc:
            errors.append({"path":path.relative_to(root).as_posix(),"error":str(exc)})
    # APK-native libraries are private to their APK; inventory them separately
    # so their own DT_NEEDED edges can be checked without treating another
    # package's private library as a global provider.
    for apk in sorted(root.rglob("*.apk")):
        if not apk.is_file():
            continue
        try:
            with zipfile.ZipFile(apk) as archive:
                entries = [n for n in archive.namelist()
                           if n.startswith("lib/") and n.endswith(".so") and len(n.split("/")) >= 3]
                for entry in entries:
                    try:
                        payload = archive.read(entry)
                        with tempfile.NamedTemporaryFile(suffix=".so") as tmp:
                            tmp.write(payload)
                            tmp.flush()
                            item = inspect_elf(Path(tmp.name))
                        item["path"] = apk.as_posix() + "!/" + entry
                        item["relative_path"] = apk.relative_to(root).as_posix() + "!/" + entry
                        item["source_type"] = "apk_embedded"
                        item["apk_path"] = apk.relative_to(root).as_posix()
                        item["apk_entry"] = entry
                        item["abi"] = entry.split("/")[1]
                        rows.append(item)
                    except Exception as exc:
                        errors.append({"path":apk.relative_to(root).as_posix() + "!/" + entry,
                                       "error":str(exc)})
        except (zipfile.BadZipFile, OSError) as exc:
            errors.append({"path":apk.relative_to(root).as_posix(),"error":f"APK archive: {exc}"})
    return rows, errors

def critical(name: str) -> bool:
    low = name.lower()
    return any(word in low for word in CRITICAL_WORDS)

def audit(target_root: Path, donor_root: Path) -> dict:
    target, target_errors = inventory(target_root)
    donor, donor_errors = inventory(donor_root)
    target_system = [x for x in target if x["source_type"] == "partition"]
    target_names = set()
    target_machines = {}
    for item in target_system:
        target_names.add(item["soname"])
        target_names.add(Path(item["relative_path"]).name)
        target_machines.setdefault(item["soname"], set()).add(item["machine"])
    donor_apk_own = {}
    for item in donor:
        if item["source_type"] == "apk_embedded":
            donor_apk_own.setdefault((item["apk_path"], item["abi"]), set()).update(
                [item["soname"], Path(item["apk_entry"]).name])
    rows = []
    for item in donor:
        providers = set(target_names)
        if item["source_type"] == "apk_embedded":
            providers.update(donor_apk_own.get((item["apk_path"], item["abi"]), set()))
        missing = [name for name in item["needed"] if name not in providers]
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
    donor_partition = [x for x in donor if x["source_type"] == "partition"]
    donor_apk = [x for x in donor if x["source_type"] == "apk_embedded"]
    target_apk = [x for x in target if x["source_type"] == "apk_embedded"]
    return {
        "schema":"camellia-elf-native-dependency-audit-v1",
        "mode":"readelf_elf_header_and_dynamic_needed_inventory_not_runtime_compatibility",
        "target_shared_object_count":len(target),
        "donor_shared_object_count":len(donor),
        "target_partition_shared_object_count":len(target_system),
        "donor_partition_shared_object_count":len(donor_partition),
        "target_apk_native_library_count":len(target_apk),
        "donor_apk_native_library_count":len(donor_apk),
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
            "APK-private libraries are matched only against the same APK's embedded libraries and target partition libraries",
            "No relocation, JNI, linker namespace, VNDK, APEX or runtime loading test is performed",
            "Partition, vendor API level and SELinux access are not validated",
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
