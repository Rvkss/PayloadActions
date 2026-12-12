#!/usr/bin/env python3
"""Inventory India-stock IMS/radio support files without exporting file contents.

The report contains paths, sizes, hashes and selected init/SELinux reference lines.
It never copies files into a ROM and always marks automatic copy as disabled.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

NAME_RE = re.compile(r"(?:ipsec[_-]?mon|mdota|atci)", re.IGNORECASE)
TEXT_RE = re.compile(r"(?:ipsec[_-]?mon|mdota|atci)", re.IGNORECASE)
TEXT_SUFFIXES = {".rc", ".te", ".fc", ".cil", ".prop", ".xml", ".mk"}


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_blob_paths(path):
    if not path:
        return set()
    found = set()
    for raw in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        token = line.split()[0].split(":", 1)[0]
        if token.startswith(("vendor/", "odm/", "system/", "system_ext/", "product/")):
            found.add(token.lstrip("/"))
    return found


def audit(roots, proprietary_list=None):
    blob_paths = load_blob_paths(proprietary_list)
    records = []
    references = []
    for partition, root_value in roots.items():
        root = Path(root_value)
        if not root.exists():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root).as_posix()
            full_rel = f"{partition}/{rel}"
            named = bool(NAME_RE.search(path.name))
            text_hits = []
            if path.suffix.lower() in TEXT_SUFFIXES and path.stat().st_size <= 4 * 1024 * 1024:
                try:
                    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
                    text_hits = [
                        {"line": index, "text": line.strip()[:300]}
                        for index, line in enumerate(lines, 1)
                        if TEXT_RE.search(line)
                    ]
                except OSError:
                    text_hits = []
            if named or text_hits:
                records.append({
                    "partition": partition,
                    "path": full_rel,
                    "size_bytes": path.stat().st_size,
                    "sha256": sha256_file(path),
                    "listed_in_device_proprietary_manifest": full_rel in blob_paths,
                    "filename_match": named,
                    "init_or_policy_reference_lines": text_hits,
                })
        for context_file in root.rglob("file_contexts*"):
            if context_file.is_file() and context_file.stat().st_size <= 4 * 1024 * 1024:
                for index, line in enumerate(context_file.read_text(
                        encoding="utf-8", errors="replace").splitlines(), 1):
                    if TEXT_RE.search(line):
                        references.append({
                            "partition": partition,
                            "file": context_file.relative_to(root).as_posix(),
                            "line": index,
                            "text": line.strip()[:300],
                        })
    records.sort(key=lambda item: (item["partition"], item["path"]))
    return {
        "schema": "camellia-india-ims-radio-dependency-audit-v1",
        "source_firmware": "V14.0.6.0.TKSINXM",
        "automatic_copy_allowed": False,
        "candidate_file_count": len(records),
        "device_proprietary_manifest_path_count": len(blob_paths),
        "candidates": records,
        "selinux_file_context_references": references,
        "required_manual_review": [
            "Compare candidate hashes and ELF dependencies with the target device tree.",
            "Review init service user, groups, capabilities, disabled/oneshot state and triggers.",
            "Review SELinux domains, file labels and neverallow constraints.",
            "Preserve India mdota/operator configuration; do not import another region's carrier files.",
            "Do not enable ATCI in production without a reviewed modem diagnostic requirement.",
            "Validate IMS registration, IPsec, VoLTE, SMS over IMS and 5G on exact M2103K19I with Jio SIM.",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", action="append", default=[], metavar="PARTITION=PATH")
    parser.add_argument("--proprietary-list")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    roots = {}
    for item in args.root:
        if "=" not in item:
            parser.error("--root must be PARTITION=PATH")
        name, value = item.split("=", 1)
        roots[name] = value
    report = audit(roots, args.proprietary_list)
    Path(args.out).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "candidate_file_count": report["candidate_file_count"],
        "automatic_copy_allowed": report["automatic_copy_allowed"],
        "selinux_reference_count": len(report["selinux_file_context_references"]),
    }))


if __name__ == "__main__":
    main()
