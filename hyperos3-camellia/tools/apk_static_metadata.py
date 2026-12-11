#!/usr/bin/env python3
"""Extract conservative APK metadata; retain useful data from imperfect aapt dumps."""
from __future__ import annotations
import argparse
import json
import pathlib
import re
import subprocess
import zipfile

def run_aapt(aapt: str, apk: pathlib.Path, mode: str) -> tuple[str, int]:
    proc = subprocess.run([aapt, "dump", mode, str(apk)], text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          encoding="utf-8", errors="replace")
    return proc.stdout, proc.returncode

def parse_badging(text: str) -> dict:
    out = {"requested_permissions": [], "declared_permissions": [],
           "shared_libraries": [], "native_code": []}
    for line in text.splitlines():
        if line.startswith("package:"):
            for key, value in re.findall(r"([A-Za-z][A-Za-z0-9]*)='([^']*)'", line):
                if key == "name": out["package_name"] = value
                elif key == "versionCode": out["version_code"] = value
                elif key == "versionName": out["version_name"] = value
        elif line.startswith("sdkVersion:"):
            out["min_sdk"] = line.split(":", 1)[1].strip().strip("'")
        elif line.startswith("targetSdkVersion:"):
            out["target_sdk"] = line.split(":", 1)[1].strip().strip("'")
        elif line.startswith(("uses-permission:", "uses-permission-sdk-")):
            m = re.search(r"name='([^']+)'", line)
            if m: out["requested_permissions"].append(m.group(1))
        elif line.startswith("uses-library:"):
            m = re.search(r"name='([^']+)'", line)
            if m: out["shared_libraries"].append(m.group(1))
        elif line.startswith("native-code:"):
            out["native_code"].extend(re.findall(r"'([^']+)'", line))
    for key in ("requested_permissions", "shared_libraries", "native_code"):
        out[key] = sorted(set(out[key]))
    return out

def parse_permissions(text: str) -> list[str]:
    return sorted(set(re.findall(r"uses-permission(?:-sdk-\d+)?: name='([^']+)'", text)))

def parse_xmltree(text: str) -> dict:
    """Recover manifest identity and selected attributes if badging fails."""
    out = {"requested_permissions": [], "shared_libraries": []}
    m = re.search(r'\bpackage="([^"]+)"', text)
    if m: out["package_name"] = m.group(1)
    for key, attr in (("version_code", "versionCode"), ("version_name", "versionName"),
                      ("shared_user_id", "sharedUserId")):
        m = re.search(r'android:' + attr + r'[^=]*="([^"]*)"', text)
        if m: out[key] = m.group(1)
    for key, attr in (("min_sdk", "minSdkVersion"), ("target_sdk", "targetSdkVersion")):
        m = re.search(r'android:' + attr + r'[^=]*=\(type 0x10\)0x([0-9a-fA-F]+)', text)
        if m: out[key] = str(int(m.group(1), 16))
        else:
            m = re.search(r'android:' + attr + r'[^=]*="([^"]+)"', text)
            if m: out[key] = m.group(1)
    current = None
    for line in text.splitlines():
        if line.lstrip().startswith("E: "):
            current = line.strip()[3:].split()[0]
        elif "android:name" in line and current:
            m = re.search(r'android:name[^=]*="([^"]+)"', line)
            if m:
                if current.startswith("uses-permission"):
                    out["requested_permissions"].append(m.group(1))
                elif current == "uses-library":
                    out["shared_libraries"].append(m.group(1))
    for key in ("requested_permissions", "shared_libraries"):
        out[key] = sorted(set(out[key]))
    return out

def run_xmltree(aapt: str, apk: pathlib.Path) -> tuple[str, int]:
    proc = subprocess.run([aapt, "dump", "xmltree", str(apk), "AndroidManifest.xml"],
                          text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          encoding="utf-8", errors="replace")
    return proc.stdout, proc.returncode

def archive_native_abis(apk: pathlib.Path) -> list[str]:
    try:
        with zipfile.ZipFile(apk) as zf:
            return sorted({name.split("/")[1] for name in zf.namelist()
                           if name.startswith("lib/") and len(name.split("/")) > 2})
    except (zipfile.BadZipFile, OSError):
        return []

def inspect(apk: pathlib.Path, aapt: str) -> dict:
    badging, badging_rc = run_aapt(aapt, apk, "badging")
    permissions, permissions_rc = run_aapt(aapt, apk, "permissions")
    meta = parse_badging(badging)
    xmltree_rc = None
    if not meta.get("package_name"):
        xmltree, xmltree_rc = run_xmltree(aapt, apk)
        fallback = parse_xmltree(xmltree)
        if fallback.get("package_name"):
            for key, value in fallback.items():
                if key in ("requested_permissions", "shared_libraries"):
                    meta[key] = sorted(set(meta.get(key, [])) | set(value))
                elif key not in meta:
                    meta[key] = value
            meta["manifest_xmltree_fallback"] = True
        else:
            detail = (badging + "\n" + permissions + "\n" + xmltree)[-3000:]
            raise RuntimeError(f"no package identity from {apk}; aapt rc={badging_rc}/{permissions_rc}/{xmltree_rc}: {detail}")
    merged = set(meta.get("requested_permissions", []))
    merged.update(parse_permissions(badging))
    merged.update(parse_permissions(permissions))
    meta["requested_permissions"] = sorted(merged)
    meta["requested_permissions_from_dump"] = parse_permissions(permissions)
    meta["aapt_exit_codes"] = {"badging": badging_rc, "permissions": permissions_rc,
                               "xmltree": xmltree_rc}
    meta["aapt_errors"] = []
    if badging_rc: meta["aapt_errors"].append("badging returned non-zero; partial output retained")
    if permissions_rc: meta["aapt_errors"].append("permissions returned non-zero; partial output retained")
    meta["native_code"] = sorted(set(meta.get("native_code", [])) | set(archive_native_abis(apk)))
    meta["metadata_partial"] = bool(meta["aapt_errors"]) and not meta.get("manifest_xmltree_fallback")
    meta["path"] = apk.as_posix()
    meta["static_review_only"] = True
    meta["not_proven"] = ["signing_certificate", "shared_uid", "privileged_permission_allowlist",
                          "framework_api_compatibility", "native_dependency_resolution",
                          "runtime_behavior", "device_compatibility"]
    return meta

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=pathlib.Path, help="root containing extracted APKs")
    ap.add_argument("--aapt", default="aapt")
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("apk-static-metadata.json"))
    args = ap.parse_args()
    if not args.root.is_dir(): ap.error(f"not a directory: {args.root}")
    results, errors, empty_stubs = [], [], []
    for apk in sorted(args.root.rglob("*.apk")):
        if apk.stat().st_size == 0:
            empty_stubs.append({"path": apk.as_posix(), "status": "zero_byte_stub"})
            continue
        try: results.append(inspect(apk, args.aapt))
        except Exception as exc: errors.append({"path": apk.as_posix(), "error": str(exc)})
    partial = sum(1 for item in results if item.get("metadata_partial"))
    report = {"mode": "static_apk_triage_not_compatibility_approval",
              "root": str(args.root), "apk_paths_seen": len(results) + len(errors) + len(empty_stubs),
              "apk_count": len(results), "error_count": len(errors),
              "empty_stub_count": len(empty_stubs), "empty_stubs": empty_stubs,
              "partial_metadata_count": partial,
              "complete": not errors and not empty_stubs and partial == 0,
              "apks": results, "errors": errors}
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"apk_paths_seen": report["apk_paths_seen"], "apk_count": len(results),
                      "hard_errors": len(errors), "empty_stubs": len(empty_stubs),
                      "partial_metadata_count": partial, "output": str(args.out)}, indent=2))
    if errors: print("Sample APK inspection errors:", json.dumps(errors[:5], indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
