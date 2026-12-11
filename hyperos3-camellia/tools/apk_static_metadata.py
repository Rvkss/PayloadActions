#!/usr/bin/env python3
"""Extract conservative APK metadata using aapt dump badging/permissions.

This is static triage only. It does not inspect signing certificates, prove
framework compatibility, or authorize installation as a privileged app.
"""
from __future__ import annotations
import argparse
import json
import pathlib
import re
import subprocess


def run_aapt(aapt: str, apk: pathlib.Path, mode: str) -> str:
    proc = subprocess.run([aapt, "dump", mode, str(apk)], text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding='utf-8', errors='replace')
    if proc.returncode:
        raise RuntimeError(f"aapt dump {mode} failed for {apk}: {proc.stdout[-2000:]}")
    return proc.stdout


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
        elif line.startswith("uses-permission:") or line.startswith("uses-permission-sdk-23:"):
            m = re.search(r"name='([^']+)'", line)
            if m: out["requested_permissions"].append(m.group(1))
        elif line.startswith("uses-library:"):
            m = re.search(r"name='([^']+)'", line)
            if m: out["shared_libraries"].append(m.group(1))
        elif line.startswith("native-code:"):
            out["native_code"].extend(re.findall(r"'([^']+)'", line))
    return out


def parse_permissions(text: str) -> list[str]:
    return sorted(set(re.findall(r"uses-permission(?:-sdk-\d+)?: name='([^']+)'", text)))


def inspect(apk: pathlib.Path, aapt: str) -> dict:
    badging = run_aapt(aapt, apk, "badging")
    permissions = run_aapt(aapt, apk, "permissions")
    meta = parse_badging(badging)
    meta["requested_permissions_from_dump"] = parse_permissions(permissions)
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
    results, errors = [], []
    for apk in sorted(args.root.rglob("*.apk")):
        try: results.append(inspect(apk, args.aapt))
        except Exception as exc: errors.append({"path": apk.as_posix(), "error": str(exc)})
    report = {"mode": "static_apk_triage_not_compatibility_approval",
              "root": str(args.root), "apk_count": len(results),
              "error_count": len(errors), "complete": not errors, "apks": results, "errors": errors}
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"apk_count": len(results), "error_count": len(errors),
                      "output": str(args.out)}, indent=2))
    # Preserve partial findings and allow the workflow to publish the error list.
    # A non-zero exit here previously discarded the entire ROM inventory artifact.
    if errors:
        print("Sample APK inspection errors:", json.dumps(errors[:5], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
