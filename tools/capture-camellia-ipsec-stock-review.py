#!/usr/bin/env python3
"""Read-only metadata report for the exact India MIUI 14 vendor ipsec_mon stack."""
from pathlib import Path
import hashlib
import re
import subprocess
import sys

root = Path("filesystem/vendor")
binary = root / "bin/ipsec_mon"
init_rc = root / "etc/init/ipsec_mon.rc"
if not binary.is_file():
    raise SystemExit(f"MISSING required vendor binary: {binary}")
if not init_rc.is_file():
    raise SystemExit(f"MISSING required init service: {init_rc}")

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def run(args):
    p = subprocess.run(args, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
    return p.stdout

def metadata(path):
    st = path.stat()
    return f"path={path.as_posix()}\nsize_bytes={st.st_size}\nmode={oct(st.st_mode & 0o777)}\nsha256={sha256(path)}"

lines = [
    "Source: MIUI 14 V14.0.6.0.TKSINXM",
    "Scope: text/metadata only; no vendor binaries are exported.",
    "",
    "=== ipsec_mon binary metadata ===",
    metadata(binary),
    "file(1): " + run(["file", str(binary)]).strip(),
    "readelf -h -d:",
]
elf = run(["readelf", "-h", "-d", str(binary)])
lines.extend(x for x in elf.splitlines() if re.search(r"Class:|Data:|Machine:|Type:|NEEDED|SONAME|RPATH|RUNPATH|Error:", x))
needed = re.findall(r"Shared library: \[([^\]]+)\]", elf)

lines += ["", "=== exact India init service stanza ===", metadata(init_rc), init_rc.read_text(errors="replace")]
for prop in (root / "build.prop", root / "etc/build.prop"):
    if prop.is_file():
        lines += ["", f"=== {prop.as_posix()} identity/radio properties ===", metadata(prop)]
        for number, line in enumerate(prop.read_text(errors="replace").splitlines(), 1):
            if re.search(r"ro\.(vendor|product\.vendor|mediatek|telephony)|fingerprint|rsc|ims|radio|ril", line, re.I):
                lines.append(f"{number}:{line}")

def scan_text_dirs(title, dirs, pattern, limit=350):
    lines.extend(["", f"=== {title} ==="])
    count = 0
    for base in dirs:
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.stat().st_size > 2_000_000:
                continue
            try:
                raw = path.read_bytes()
            except OSError:
                continue
            # The extracted vendor tree contains binary policy databases (for
            # example precompiled_sepolicy). Never decode/emit those as text.
            if b"\x00" in raw[:4096]:
                continue
            content = raw.decode("utf-8", errors="replace")
            for number, line in enumerate(content.splitlines(), 1):
                if pattern.search(line):
                    lines.append(f"{path.as_posix()}:{number}:{line[:700]}")
                    count += 1
                    if count >= limit:
                        lines.append(f"TRUNCATED after {limit} matching lines")
                        return
    if count == 0:
        lines.append("No matching text references found.")

scan_text_dirs("stock vendor SELinux/init/permission/VINTF references",
               [root / "etc/selinux", root / "etc/init", root / "etc/permissions", root / "etc/vintf"],
               re.compile(r"ipsec_mon|ims_ipsec_data_file|ims|radio|ril|IRadio|mediatek\.hardware", re.I))
scan_text_dirs("vendor VINTF XML contents",
               [root / "etc/vintf"], re.compile(r"<|>"), limit=1200)

lines += ["", "=== vendor-local providers for DT_NEEDED libraries ==="]
all_files = list(root.rglob("*"))
for lib in needed:
    matches = [p.as_posix() for p in all_files if p.is_file() and p.name == lib]
    lines.append(f"{lib}: " + ("; ".join(matches[:30]) if matches else "NOT FOUND under vendor"))

out = Path("ipsec-mon-stock-review.txt")
out.write_text("\n".join(lines) + "\n")
print(f"REPORT={out}")
print(f"REPORT_SHA256={sha256(out)}")
print(f"REPORT_BYTES={out.stat().st_size}")
