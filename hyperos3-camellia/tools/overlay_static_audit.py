#!/usr/bin/env python3
"""Package target/donor overlay APKs for manifest-level, read-only review."""
from __future__ import annotations
import argparse, hashlib, json, subprocess, zipfile
from pathlib import Path


def run_dump(tool: str, mode: str, apk: Path) -> dict:
    try:
        args = [tool, "dump", mode, str(apk)]
        if mode == "xmltree":
            args.append("AndroidManifest.xml")
        proc = subprocess.run(args, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                              errors="replace", timeout=90)
        return {"exit_code": proc.returncode, "output": proc.stdout[:120_000],
                "truncated": len(proc.stdout) > 120_000}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"exit_code": None, "output": "", "error": str(exc), "truncated": False}


def build(inventory_path: Path, output_zip: Path, output_json: Path,
          aapt: str = "aapt") -> dict:
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    rows = []
    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as bundle:
        for side in ("target", "donor"):
            for entry in inventory.get(side, []):
                if entry.get("category") != "overlay":
                    continue
                src = Path(entry["path"])
                row = {"side": side, "path": entry["path"], "size": entry.get("size", 0),
                       "sha256_inventory": entry.get("sha256"), "included": False}
                if not src.is_file():
                    row["status"] = "missing_from_runner_workspace"
                elif src.stat().st_size == 0:
                    row["status"] = "zero_byte_placeholder"
                else:
                    digest = hashlib.sha256(src.read_bytes()).hexdigest()
                    row["sha256_verified"] = digest
                    row["status"] = "bundled_for_static_review"
                    row["included"] = True
                    parts = src.parts
                    marker = side + "-fs"
                    rel_parts = parts[parts.index(marker) + 1:] if marker in parts else (src.name,)
                    arc = "/".join((side, *rel_parts))
                    bundle.write(src, arcname=arc)
                    row["badging"] = run_dump(aapt, "badging", src)
                    row["manifest_xmltree"] = run_dump(aapt, "xmltree", src)
                rows.append(row)
    result = {
        "mode": "overlay_manifest_static_review_only",
        "target_overlay_count": sum(x["side"] == "target" for x in rows),
        "donor_overlay_count": sum(x["side"] == "donor" for x in rows),
        "bundled_count": sum(x["included"] for x in rows),
        "placeholder_or_missing_count": sum(not x["included"] for x in rows),
        "overlays": rows,
        "safety": {"installed": False, "copied_to_rom": False,
                   "flashable_zip_created": False, "compatibility_proven": False},
    }
    output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--out-zip", type=Path, required=True)
    parser.add_argument("--out-json", type=Path, required=True)
    parser.add_argument("--aapt", default="aapt")
    args = parser.parse_args()
    result = build(args.inventory, args.out_zip, args.out_json, args.aapt)
    print(json.dumps({k: result[k] for k in ("mode", "target_overlay_count", "donor_overlay_count", "bundled_count", "placeholder_or_missing_count")}, indent=2))

if __name__ == "__main__":
    main()
