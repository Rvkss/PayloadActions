#!/usr/bin/env python3
"""Static DEX type-reference audit for donor APK dependencies on Xiaomi/MIUI framework APIs.

This parser reads DEX headers/type/string/class tables only. It does not execute APKs,
resolve reflection, inspect native linker imports, or prove runtime compatibility.
"""
from __future__ import annotations
import argparse
import json
import struct
import zipfile
from pathlib import Path

VENDOR_PREFIXES = ("Lcom/miui/", "Lmiui/", "Lcom/xiaomi/", "Landroid/miui/", "Lcom/xiaomi/")
DEX_MAGIC = b"dex\n"

def u32(data: bytes, off: int) -> int:
    if off < 0 or off + 4 > len(data):
        raise ValueError("DEX table offset out of bounds")
    return struct.unpack_from("<I", data, off)[0]

def uleb128(data: bytes, off: int) -> tuple[int, int]:
    value = shift = 0
    for _ in range(5):
        if off >= len(data):
            raise ValueError("truncated ULEB128")
        byte = data[off]
        off += 1
        value |= (byte & 0x7f) << shift
        if not byte & 0x80:
            return value, off
        shift += 7
    raise ValueError("invalid ULEB128")

def dex_tables(data: bytes) -> tuple[set[str], set[str]]:
    if len(data) < 112 or not data.startswith(DEX_MAGIC):
        raise ValueError("not a supported DEX file")
    string_count, string_off = u32(data, 0x38), u32(data, 0x3c)
    type_count, type_off = u32(data, 0x40), u32(data, 0x44)
    class_count, class_off = u32(data, 0x60), u32(data, 0x64)
    if max(string_count, type_count, class_count) > 2_000_000:
        raise ValueError("unreasonable DEX table count")
    if string_off + string_count * 4 > len(data) or type_off + type_count * 4 > len(data) or class_off + class_count * 32 > len(data):
        raise ValueError("DEX table extends beyond file")
    strings = []
    for i in range(string_count):
        item_off = u32(data, string_off + i * 4)
        _, pos = uleb128(data, item_off)  # UTF-16 length; descriptors are ASCII.
        end = data.find(b"\0", pos)
        if end < 0:
            raise ValueError("unterminated DEX string")
        strings.append(data[pos:end].decode("utf-8", errors="replace"))
    types = []
    for i in range(type_count):
        string_idx = u32(data, type_off + i * 4)
        if string_idx >= len(strings):
            raise ValueError("DEX type string index out of range")
        types.append(strings[string_idx])
    refs = set(types)
    defined = set()
    for i in range(class_count):
        class_idx = u32(data, class_off + i * 32)
        if class_idx >= len(types):
            raise ValueError("DEX class index out of range")
        defined.add(types[class_idx])
    return refs, defined

def archive_dex(path: Path):
    try:
        with zipfile.ZipFile(path) as zf:
            names = [n for n in zf.namelist() if n == "classes.dex" or
                     (n.startswith("classes") and n.endswith(".dex") and n[7:-4].isdigit())]
            for name in names:
                yield name, zf.read(name)
    except (zipfile.BadZipFile, OSError):
        return

def scan_archive(path: Path) -> tuple[set[str], set[str], list[str]]:
    refs, defined, errors = set(), set(), []
    try:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
            # Some Android framework JARs contain ordinary JVM .class files
            # instead of DEX. Their entry paths are sufficient to recover
            # class definitions for provider mapping (not method references).
            for name in names:
                if not name.endswith(".class") or name.startswith("META-INF/versions/"):
                    continue
                class_name = name[:-6]
                if class_name in ("module-info", "package-info") or class_name.endswith("/package-info"):
                    continue
                defined.add("L" + class_name + ";")
            dex_names = [n for n in names if n == "classes.dex" or
                         (n.startswith("classes") and n.endswith(".dex") and n[7:-4].isdigit())]
            for name in dex_names:
                try:
                    r, d = dex_tables(zf.read(name))
                    refs.update(r)
                    defined.update(d)
                except Exception as exc:
                    errors.append(f"{name}: {exc}")
    except (zipfile.BadZipFile, OSError) as exc:
        errors.append(f"archive: {exc}")
    # APK overlays and metadata stubs commonly contain resources only. A
    # valid archive without DEX or .class code is not a parser failure.
    return refs, defined, errors

def scan_tree(root: Path, suffixes: tuple[str, ...]):
    all_defs, errors, count = set(), [], 0
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in suffixes:
            continue
        count += 1
        _, defs, errs = scan_archive(path)
        all_defs.update(defs)
        if errs:
            errors.append({"path":path.as_posix(),"errors":errs})
    return all_defs, errors, count

def scan_framework_owners(root: Path):
    owners, errors, jar_count = {}, [], 0
    for path in sorted(root.rglob("*.jar")):
        if not path.is_file():
            continue
        jar_count += 1
        _, defined, errs = scan_archive(path)
        if errs:
            errors.append({"path":path.as_posix(),"errors":errs})
        for descriptor in defined:
            if descriptor.startswith(VENDOR_PREFIXES):
                owners.setdefault(descriptor, []).append(path.relative_to(root).as_posix())
    return owners, errors, jar_count

def summarize_providers(missing_classes: set[str], owners: dict[str, list[str]]) -> list[dict]:
    counts = {}
    samples = {}
    for descriptor in missing_classes:
        for jar in owners.get(descriptor, []):
            counts[jar] = counts.get(jar, 0) + 1
            samples.setdefault(jar, []).append(descriptor)
    return [{"jar":jar,"missing_class_count":count,
             "sample_classes":sorted(samples[jar])[:12]}
            for jar,count in sorted(counts.items(),key=lambda x:(-x[1],x[0]))[:20]]

def audit(target_root: Path, donor_root: Path, donor_apk_report: dict) -> dict:
    target_defs, target_errors, target_count = scan_tree(target_root, (".jar", ".apk"))
    target_fw, target_fw_errors, target_fw_count = scan_tree(target_root, (".jar",))
    donor_fw, donor_fw_errors, donor_fw_count = scan_tree(donor_root, (".jar",))
    donor_fw_owners, donor_fw_owner_errors, _ = scan_framework_owners(donor_root)
    rows, apk_errors = [], []
    metadata = {x.get("path"):x for x in donor_apk_report.get("apks", [])}
    for apk in sorted(donor_root.rglob("*.apk")):
        refs, own_defs, errs = scan_archive(apk)
        if errs:
            apk_errors.append({"path":apk.as_posix(),"errors":errs})
        vendor_refs = {x for x in refs if x.startswith(VENDOR_PREFIXES)}
        donor_fw_refs = vendor_refs & donor_fw
        missing_fw = donor_fw_refs - target_fw
        unresolved = vendor_refs - target_defs - own_defs
        if vendor_refs:
            meta = metadata.get(apk.as_posix(), {})
            rows.append({
                "path":apk.as_posix(), "package_name":meta.get("package_name"),
                "vendor_type_refs":len(vendor_refs),
                "donor_framework_vendor_refs":len(donor_fw_refs),
                "missing_from_target_framework":sorted(missing_fw),
                "missing_class_provider_jars":summarize_providers(missing_fw, donor_fw_owners),
                "unresolved_vendor_refs_in_target_all":sorted(unresolved),
                "dex_errors":errs,
                "static_review_only":True,
            })
    rows.sort(key=lambda x:(-len(x["missing_from_target_framework"]),x["path"]))
    return {
        "schema":"camellia-miui-dex-api-dependency-audit-v1",
        "mode":"static_dex_type_reference_analysis_not_runtime_proof",
        "target_framework_jar_count":target_fw_count,
        "donor_framework_jar_count":donor_fw_count,
        "target_archive_count":target_count,
        "target_class_definition_count":len(target_defs),
        "target_framework_class_definition_count":len(target_fw),
        "donor_framework_class_definition_count":len(donor_fw),
        "target_scan_errors":target_errors,
        "target_framework_scan_errors":target_fw_errors,
        "donor_framework_scan_errors":donor_fw_errors,
        "donor_framework_owner_scan_errors":donor_fw_owner_errors,
        "donor_framework_vendor_class_count":len(donor_fw_owners),
        "donor_framework_vendor_class_provider_summary":summarize_providers(set(donor_fw_owners), donor_fw_owners),
        "donor_apk_scan_errors":apk_errors,
        "apk_count_with_vendor_type_refs":len(rows),
        "limitations":[
            "DEX type tables include references but do not resolve reflection or dynamic class loading",
            "Framework JAR classes are approximated by classes defined in extracted target JARs",
            "Some Xiaomi APIs may be supplied by APKs, APEX modules, boot class path or hidden services",
            "Native .so imports, JNI behavior, signatures, SELinux and runtime behavior are not checked",
            "No donor APK is copied, installed or approved by this report"
        ],
        "apk_dependencies":rows,
        "automatic_copy_allowed":False,
        "flashable_zip_allowed":False,
    }

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--target-root",required=True,type=Path)
    ap.add_argument("--donor-root",required=True,type=Path)
    ap.add_argument("--donor-apks",required=True,type=Path)
    ap.add_argument("--out",required=True,type=Path)
    a=ap.parse_args()
    report=audit(a.target_root,a.donor_root,json.loads(a.donor_apks.read_text(encoding="utf-8")))
    a.out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"output":str(a.out),"target_framework_classes":report["target_framework_class_definition_count"],
                      "donor_framework_classes":report["donor_framework_class_definition_count"],
                      "apks_with_vendor_refs":report["apk_count_with_vendor_type_refs"],
                      "target_scan_errors":len(report["target_scan_errors"]),
                      "donor_apk_scan_errors":len(report["donor_apk_scan_errors"]),
                      "automatic_copy_allowed":False},indent=2))

if __name__=="__main__":
    main()
