#!/usr/bin/env python3
"""Inventory an already-extracted Android ROM tree without modifying it."""
from __future__ import annotations
import argparse
import hashlib
import json
import pathlib

INTERESTING = {'.apk': 'apk', '.jar': 'framework_jar', '.xml': 'xml'}


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def classify(rel: pathlib.PurePosixPath, suffix: str) -> str:
    parts = [p.lower() for p in rel.parts]
    if suffix == '.apk':
        if 'overlay' in parts or any(p.endswith('-overlay') for p in parts):
            return 'overlay_apk'
        if 'priv-app' in parts:
            return 'privileged_apk'
        if 'app' in parts:
            return 'system_apk'
        return 'apk'
    if suffix == '.jar':
        return 'framework_jar' if 'framework' in parts else 'java_jar'
    if suffix == '.xml':
        if 'permissions' in parts or 'sysconfig' in parts:
            return 'permissions_or_sysconfig_xml'
        if 'overlay' in parts:
            return 'overlay_xml'
        return 'xml'
    return 'other'


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root', type=pathlib.Path,
                    help='directory containing extracted system/product/system_ext/vendor/odm trees')
    ap.add_argument('--out', type=pathlib.Path, default=pathlib.Path('rom_inventory.json'))
    ap.add_argument('--hash', action='store_true',
                    help='calculate SHA-256 for every matched file')
    args = ap.parse_args()
    if not args.root.is_dir():
        ap.error(f'not a directory: {args.root}')
    records = []
    counts = {}
    for p in sorted(args.root.rglob('*')):
        if not p.is_file():
            continue
        suffix = p.suffix.lower()
        if suffix not in INTERESTING and p.name.endswith('.so'):
            kind = 'native_library'
        elif suffix in INTERESTING:
            kind = classify(p.relative_to(args.root), suffix)
        else:
            continue
        rec = {'path': p.relative_to(args.root).as_posix(),
               'kind': kind, 'size': p.stat().st_size}
        if args.hash:
            rec['sha256'] = sha256(p)
        records.append(rec)
        counts[kind] = counts.get(kind, 0) + 1
    report = {'root': str(args.root), 'file_count': len(records),
              'counts': counts, 'files': records}
    args.out.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'root': str(args.root), 'file_count': len(records),
                      'counts': counts, 'output': str(args.out)}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
