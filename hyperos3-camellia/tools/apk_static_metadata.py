#!/usr/bin/env python3
"""Extract conservative APK metadata, including binary AndroidManifest.xml fallback."""
from __future__ import annotations
import argparse
import json
import pathlib
import re
import struct
import subprocess
import zipfile
import xml.etree.ElementTree as ET

KNOWN_ABIS = {"arm64-v8a", "armeabi-v7a", "armeabi", "x86", "x86_64", "riscv64"}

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

def _u16(data: bytes, off: int) -> int:
    return struct.unpack_from("<H", data, off)[0]

def _u32(data: bytes, off: int) -> int:
    return struct.unpack_from("<I", data, off)[0]

def _length8(data: bytes, off: int) -> tuple[int, int]:
    first = data[off]
    if first & 0x80:
        return ((first & 0x7f) << 8) | data[off+1], off+2
    return first, off+1

def _length16(data: bytes, off: int) -> tuple[int, int]:
    first = _u16(data, off)
    if first & 0x8000:
        return ((first & 0x7fff) << 16) | _u16(data, off+2), off+4
    return first, off+2

def parse_binary_manifest(data: bytes) -> dict:
    """Read package, SDK, permission, library and shared UID attributes from AXML."""
    if len(data) < 8 or _u16(data, 0) != 0x0003:
        raise ValueError("not Android binary XML")
    total_size = _u32(data, 4)
    if total_size > len(data) or total_size < 8:
        raise ValueError("invalid binary XML size")
    strings = []
    out = {"requested_permissions": [], "declared_permissions": [], "shared_libraries": [], "components": []}
    offset = 8
    while offset + 8 <= total_size:
        chunk_type = _u16(data, offset)
        header_size = _u16(data, offset+2)
        chunk_size = _u32(data, offset+4)
        if chunk_size < header_size or offset + chunk_size > total_size:
            raise ValueError("invalid binary XML chunk size")
        if chunk_type == 0x0001:  # RES_STRING_POOL_TYPE
            count = _u32(data, offset+8)
            flags = _u32(data, offset+16)
            strings_start = _u32(data, offset+20)
            if count > 1_000_000 or header_size < 28 or header_size + count*4 > chunk_size:
                raise ValueError("invalid string pool")
            for i in range(count):
                rel = _u32(data, offset+header_size+i*4)
                pos = offset + strings_start + rel
                if flags & 0x100:  # UTF-8
                    _, pos = _length8(data, pos)
                    byte_len, pos = _length8(data, pos)
                    raw = data[pos:pos+byte_len]
                    if pos+byte_len >= offset+chunk_size:
                        raise ValueError("truncated UTF-8 string")
                    strings.append(raw.decode("utf-8", errors="replace"))
                else:  # UTF-16
                    char_len, pos = _length16(data, pos)
                    byte_len = char_len * 2
                    raw = data[pos:pos+byte_len]
                    if pos+byte_len+2 > offset+chunk_size:
                        raise ValueError("truncated UTF-16 string")
                    strings.append(raw.decode("utf-16le", errors="replace"))
        elif chunk_type == 0x0102:  # RES_XML_START_ELEMENT_TYPE
            if header_size < 16 or chunk_size < 36:
                raise ValueError("short start-element chunk")
            name_idx = _u32(data, offset+20)
            if name_idx >= len(strings):
                raise ValueError("element name index out of range")
            element = strings[name_idx]
            attr_start = _u16(data, offset+24)
            attr_size = _u16(data, offset+26)
            attr_count = _u16(data, offset+28)
            if attr_size < 20 or attr_count > 65535:
                raise ValueError("invalid attribute table")
            attrs_off = offset + 16 + attr_start
            attrs = {}
            for i in range(attr_count):
                pos = attrs_off + i*attr_size
                if pos+20 > offset+chunk_size:
                    raise ValueError("attribute extends beyond element")
                attr_name_idx = _u32(data, pos+4)
                raw_idx = _u32(data, pos+8)
                value_type = data[pos+15]
                value_data = _u32(data, pos+16)
                if attr_name_idx >= len(strings):
                    continue
                attr_name = strings[attr_name_idx]
                if raw_idx != 0xffffffff and raw_idx < len(strings):
                    value = strings[raw_idx]
                elif value_type == 0x03 and value_data < len(strings):
                    value = strings[value_data]
                elif value_type in (0x10, 0x11):
                    value = str(value_data)
                elif value_type == 0x12:
                    value = "true" if value_data else "false"
                else:
                    value = None
                attrs[attr_name] = value
            if element == "manifest":
                if attrs.get("package"): out["package_name"] = attrs["package"]
                if attrs.get("versionCode") is not None: out["version_code"] = attrs["versionCode"]
                if attrs.get("versionName") is not None: out["version_name"] = attrs["versionName"]
                if attrs.get("sharedUserId"): out["shared_user_id"] = attrs["sharedUserId"]
            elif element == "uses-sdk":
                if attrs.get("minSdkVersion") is not None: out["min_sdk"] = attrs["minSdkVersion"]
                if attrs.get("targetSdkVersion") is not None: out["target_sdk"] = attrs["targetSdkVersion"]
            elif element.startswith("uses-permission"):
                if attrs.get("name"): out["requested_permissions"].append(attrs["name"])
            elif element == "permission":
                if attrs.get("name"): out["declared_permissions"].append(attrs["name"])
            elif element in ("uses-library", "uses-native-library"):
                if attrs.get("name"): out["shared_libraries"].append(attrs["name"])
            elif element in ("activity", "activity-alias", "service", "receiver", "provider"):
                component = {"type": element}
                for source, target in (
                    ("name", "name"), ("exported", "exported"),
                    ("permission", "permission"), ("process", "process"),
                    ("enabled", "enabled"), ("directBootAware", "direct_boot_aware"),
                    ("authorities", "authorities"), ("targetActivity", "target_activity"),
                ):
                    if attrs.get(source) is not None:
                        component[target] = attrs[source]
                if component.get("name"):
                    out["components"].append(component)
        offset += chunk_size
    if not out.get("package_name"):
        raise ValueError("binary manifest has no package attribute")
    for key in ("requested_permissions", "declared_permissions", "shared_libraries"):
        out[key] = sorted(set(out[key]))
    return out

def parse_xmltree(text: str) -> dict:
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
        if line.lstrip().startswith("E: "): current = line.strip()[3:].split()[0]
        elif "android:name" in line and current:
            m = re.search(r'android:name[^=]*="([^"]+)"', line)
            if m:
                if current.startswith("uses-permission"): out["requested_permissions"].append(m.group(1))
                elif current == "uses-library": out["shared_libraries"].append(m.group(1))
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
                           if name.startswith("lib/") and len(name.split("/")) > 2
                           and name.split("/")[1] in KNOWN_ABIS})
    except (zipfile.BadZipFile, OSError):
        return []

def _manifest_fallback(apk: pathlib.Path, aapt: str) -> tuple[dict, str]:
    try:
        with zipfile.ZipFile(apk) as zf:
            raw = zf.read("AndroidManifest.xml")
    except (zipfile.BadZipFile, KeyError, OSError) as exc:
        raise RuntimeError(f"cannot read AndroidManifest.xml: {exc}") from exc
    try:
        return parse_binary_manifest(raw), "binary_axml"
    except Exception as axml_exc:
        try:
            root = ET.fromstring(raw)
            ns = "{http://schemas.android.com/apk/res/android}"
            result = {"package_name":root.attrib.get("package"),
                      "requested_permissions":[],"declared_permissions":[],"shared_libraries":[],"components":[]}
            app = next((child for child in root if child.tag.split("}")[-1] == "application"), None)
            if app is not None:
                for child in app:
                    tag = child.tag.split("}")[-1]
                    if tag in ("activity", "activity-alias", "service", "receiver", "provider"):
                        component = {"type": tag}
                        for source, target in (
                            ("name", "name"), ("exported", "exported"),
                            ("permission", "permission"), ("process", "process"),
                            ("enabled", "enabled"), ("directBootAware", "direct_boot_aware"),
                            ("authorities", "authorities"), ("targetActivity", "target_activity"),
                        ):
                            value = child.attrib.get(ns + source)
                            if value is not None: component[target] = value
                        if component.get("name"): result["components"].append(component)
            for child in root:
                tag = child.tag.split("}")[-1]
                if tag.startswith("uses-permission"):
                    name=child.attrib.get(ns+"name")
                    if name: result["requested_permissions"].append(name)
                elif tag=="permission":
                    name=child.attrib.get(ns+"name")
                    if name: result["declared_permissions"].append(name)
                elif tag=="uses-sdk":
                    for key,attr in (("min_sdk","minSdkVersion"),("target_sdk","targetSdkVersion")):
                        if ns+attr in child.attrib: result[key]=child.attrib[ns+attr]
                elif tag in ("uses-library","uses-native-library"):
                    name=child.attrib.get(ns+"name")
                    if name: result["shared_libraries"].append(name)
            if result.get("package_name"):
                return result, "plain_xml"
        except Exception:
            pass
        xmltree, _ = run_xmltree(aapt, apk)
        result = parse_xmltree(xmltree)
        if result.get("package_name"):
            return result, "aapt_xmltree"
        raise RuntimeError(f"manifest parse failed (AXML: {axml_exc}); no package from XML fallback")

def inspect(apk: pathlib.Path, aapt: str) -> dict:
    badging, badging_rc = run_aapt(aapt, apk, "badging")
    permissions, permissions_rc = run_aapt(aapt, apk, "permissions")
    meta = parse_badging(badging)
    fallback_kind = None
    if not meta.get("package_name") or badging_rc or permissions_rc:
        fallback, fallback_kind = _manifest_fallback(apk, aapt)
        for key, value in fallback.items():
            if key in ("requested_permissions", "declared_permissions", "shared_libraries"):
                meta[key] = sorted(set(meta.get(key, [])) | set(value))
            elif key not in meta and value is not None:
                meta[key] = value
        meta["manifest_fallback"] = fallback_kind
    merged = set(meta.get("requested_permissions", []))
    merged.update(parse_permissions(badging))
    merged.update(parse_permissions(permissions))
    meta["requested_permissions"] = sorted(merged)
    meta["requested_permissions_from_dump"] = parse_permissions(permissions)
    meta["aapt_exit_codes"] = {"badging": badging_rc, "permissions": permissions_rc,
                               "xmltree": 0 if fallback_kind == "aapt_xmltree" else None}
    meta["aapt_errors"] = []
    if badging_rc: meta["aapt_errors"].append("badging returned non-zero; manifest fallback used where possible")
    if permissions_rc: meta["aapt_errors"].append("permissions returned non-zero; partial output retained")
    meta["native_code"] = sorted(set(meta.get("native_code", [])) | set(archive_native_abis(apk)))
    # Component declarations are needed for service-provider and exported-component review.
    # Parse the binary manifest even when aapt succeeded, since badging omits component details.
    try:
        with zipfile.ZipFile(apk) as zf:
            raw_manifest = zf.read("AndroidManifest.xml")
        component_meta = parse_binary_manifest(raw_manifest)
        meta["components"] = component_meta.get("components", [])
    except Exception as exc:
        meta.setdefault("components", [])
        meta["manifest_component_scan_error"] = str(exc)
    meta["metadata_partial"] = bool(meta["aapt_errors"]) and not fallback_kind
    meta["path"] = apk.as_posix()
    meta["static_review_only"] = True
    meta["not_proven"] = ["signing_certificate", "shared_uid", "privileged_permission_allowlist",
                          "framework_api_compatibility", "native_dependency_resolution",
                          "runtime_behavior", "device_compatibility"]
    return meta

def main() -> int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root",type=pathlib.Path)
    ap.add_argument("--aapt",default="aapt")
    ap.add_argument("--out",type=pathlib.Path,default=pathlib.Path("apk-static-metadata.json"))
    a=ap.parse_args()
    if not a.root.is_dir(): ap.error(f"not a directory: {a.root}")
    results,errors,empty_stubs=[],[],[]
    for apk in sorted(a.root.rglob("*.apk")):
        if apk.stat().st_size==0:
            empty_stubs.append({"path":apk.as_posix(),"status":"zero_byte_stub"})
            continue
        try: results.append(inspect(apk,a.aapt))
        except Exception as exc: errors.append({"path":apk.as_posix(),"error":str(exc)})
    partial=sum(1 for x in results if x.get("metadata_partial"))
    report={"mode":"static_apk_triage_not_compatibility_approval","root":str(a.root),
            "apk_paths_seen":len(results)+len(errors)+len(empty_stubs),"apk_count":len(results),
            "error_count":len(errors),"empty_stub_count":len(empty_stubs),"empty_stubs":empty_stubs,
            "partial_metadata_count":partial,"complete":not errors and partial==0, "complete_scope":"all non-empty APKs; zero-byte placeholders are separately listed",
            "apks":results,"errors":errors}
    a.out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"apk_paths_seen":report["apk_paths_seen"],"apk_count":len(results),
                      "hard_errors":len(errors),"empty_stubs":len(empty_stubs),
                      "partial_metadata_count":partial,"output":str(a.out)},indent=2))
    if errors: print("Sample APK inspection errors:",json.dumps(errors[:5],indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
