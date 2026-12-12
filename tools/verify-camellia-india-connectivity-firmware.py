#!/usr/bin/env python3
"""Read-only guard for India-specific MTK connectivity firmware and audio parameter blobs."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import sys

EXPECTED_SHA1 = {
    "vendor/firmware/soc2_2_ram_bt_1_1_hdr.bin": "bcc3697ae5277b9761dbab665bb511f1e06ea2e1",
    "vendor/firmware/soc2_2_ram_bt_1a_1_hdr.bin": "9dd6783981c3d9d47457a5f44dd19a75f4ea8a23",
    "vendor/firmware/soc2_2_ram_mcu_1_1_hdr.bin": "f79b7e31e0d19efc2d63daa9060cb742fdb2950b",
    "vendor/firmware/soc2_2_ram_mcu_1a_1_hdr.bin": "d149d1555bf86a09b27a3ef1a3d537836657e231",
    "vendor/firmware/WIFI_RAM_CODE_soc2_2_1_1.bin": "582f6ffc5520e6dee4851bc402ce7dbb3aeb6233",
    "vendor/firmware/WIFI_RAM_CODE_soc2_2_1a_1.bin": "d075fe5331a40a44dd1cf4731e0581f184592214",
    "vendor/firmware/soc2_2_ram_wifi_1_1_hdr.bin": "c12e1173e987fa8e47bd554b371026cfb25223cd",
    "vendor/firmware/soc2_2_ram_wifi_1a_1_hdr.bin": "de6378eaf7c611ca34fe0b342a44724d1fb55911",
    "vendor/etc/audio_param_global/VoWEngineFeature_AudioParam.xml": "6aa5f4f9ec2ad64d2c24c4cbef7e728a157442fd",
    "vendor/etc/audio_param_global/VoWEngineFeature_ParamUnitDesc.xml": "070f85b60e443d6cc70af16b89ee9ebe39e16dc7",
    "vendor/etc/audio_param_global/VoWVoiceCommand_AudioParam.xml": "102e50f748a5879a105e6b4a7303318811da09df",
}


def sha1(path: Path) -> str:
    digest = hashlib.sha1()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        required=True,
        help="Path to vendor/xiaomi/camellia/proprietary (the extraction-utils output root)",
    )
    args = parser.parse_args()
    root = Path(args.root).expanduser().resolve()
    failures = []
    for relative, expected in EXPECTED_SHA1.items():
        path = root / relative
        if not path.is_file():
            failures.append(f"MISSING {relative}")
            continue
        actual = sha1(path)
        if actual != expected:
            failures.append(f"MISMATCH {relative}: {actual} != {expected}")
        else:
            print(f"PASS {relative} {actual}")
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    print(f"PASS: all {len(EXPECTED_SHA1)} India regional firmware/audio hashes match TKSINXM.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
