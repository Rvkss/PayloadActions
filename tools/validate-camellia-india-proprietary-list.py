#!/usr/bin/env python3
"""Validate the India proprietary list as a constrained transformation of the pinned Global list."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

HASH_OVERRIDES = {
    "vendor/firmware/soc2_2_ram_bt_1_1_hdr.bin|7c1f091e8afddaf6d8df19146c277a550ab5ebb9": "vendor/firmware/soc2_2_ram_bt_1_1_hdr.bin|bcc3697ae5277b9761dbab665bb511f1e06ea2e1",
    "vendor/firmware/soc2_2_ram_bt_1a_1_hdr.bin|adb55cb709ded3bf19b2dd26e19fbc369bd57f72": "vendor/firmware/soc2_2_ram_bt_1a_1_hdr.bin|9dd6783981c3d9d47457a5f44dd19a75f4ea8a23",
    "vendor/firmware/soc2_2_ram_mcu_1_1_hdr.bin|2a13e989871b6d8e46131f7e058bc74081497e63": "vendor/firmware/soc2_2_ram_mcu_1_1_hdr.bin|f79b7e31e0d19efc2d63daa9060cb742fdb2950b",
    "vendor/firmware/soc2_2_ram_mcu_1a_1_hdr.bin|e3c72fe950c4e6a121f5a4522776678cda9b9c46": "vendor/firmware/soc2_2_ram_mcu_1a_1_hdr.bin|d149d1555bf86a09b27a3ef1a3d537836657e231",
    "vendor/firmware/WIFI_RAM_CODE_soc2_2_1_1.bin|e4d3097818eca0b722d3525efcbe96b462dea636": "vendor/firmware/WIFI_RAM_CODE_soc2_2_1_1.bin|582f6ffc5520e6dee4851bc402ce7dbb3aeb6233",
    "vendor/firmware/WIFI_RAM_CODE_soc2_2_1a_1.bin|4b3b27b07e6b770a66b66cfe0be8a2ad5e113c11": "vendor/firmware/WIFI_RAM_CODE_soc2_2_1a_1.bin|d075fe5331a40a44dd1cf4731e0581f184592214",
    "vendor/firmware/soc2_2_ram_wifi_1_1_hdr.bin|d0be6f604ace05053743b0226ba96f3be4785035": "vendor/firmware/soc2_2_ram_wifi_1_1_hdr.bin|c12e1173e987fa8e47bd554b371026cfb25223cd",
    "vendor/firmware/soc2_2_ram_wifi_1a_1_hdr.bin|1b3d484e6ad23cd61047b31584b2e96a6ac8a328": "vendor/firmware/soc2_2_ram_wifi_1a_1_hdr.bin|de6378eaf7c611ca34fe0b342a44724d1fb55911",
}

AUDIO_SOURCE_DEST = {
    "vendor/etc/audio_param_global/VoWEngineFeature_AudioParam.xml": "vendor/etc/audio_param/VoWEngineFeature_AudioParam.xml:vendor/etc/audio_param_global/VoWEngineFeature_AudioParam.xml",
    "vendor/etc/audio_param_global/VoWEngineFeature_ParamUnitDesc.xml": "vendor/etc/audio_param/VoWEngineFeature_ParamUnitDesc.xml:vendor/etc/audio_param_global/VoWEngineFeature_ParamUnitDesc.xml",
    "vendor/etc/audio_param_global/VoWVoiceCommand_AudioParam.xml": "vendor/etc/audio_param/VoWVoiceCommand_AudioParam.xml:vendor/etc/audio_param_global/VoWVoiceCommand_AudioParam.xml",
}

HEADER = [
    "# India-only proprietary source list for camellia M2103K19I / V14.0.6.0.TKSINXM.",
    "# Derived from pinned device tree proprietary-files.txt plus verified India stock audit.",
    "# Source archive: camellia_in_global_images_V14.0.6.0.TKSINXM_20230922.0000.00_13.0_in_940393ef3c.tgz",
    "# Archive MD5: 940393ef3cb6e722b8953ad14247dc16.",
    "# 1280 paths were resolved in the India stock audit; eight connectivity firmware hashes differ from Global.",
    "# Three India audio-param sources are remapped to the existing audio_param_global destination paths.",
    "# Manual-only: audit automatic_copy_allowed=false. Never auto-extract or flash; use an explicitly selected India stock source.",
    "",
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="Pinned upstream proprietary-files.txt")
    parser.add_argument("--india", required=True, help="Generated proprietary-files-india.txt")
    args = parser.parse_args()
    base = Path(args.base).read_text(encoding="utf-8").splitlines()
    india = Path(args.india).read_text(encoding="utf-8").splitlines()

    expected = []
    for line in base:
        if line in HASH_OVERRIDES:
            expected.append(HASH_OVERRIDES[line])
        elif line in AUDIO_SOURCE_DEST:
            expected.append(AUDIO_SOURCE_DEST[line])
        else:
            expected.append(line)

    if india != HEADER + expected:
        print("FAIL: India list differs from the pinned upstream list outside the approved 8 hash and 3 path remaps.", file=sys.stderr)
        return 1

    entries = [line for line in india if line.strip() and not line.lstrip().startswith("#")]
    if len(entries) != 1280:
        print(f"FAIL: expected 1280 entries, found {len(entries)}.", file=sys.stderr)
        return 1

    for line in HASH_OVERRIDES.values():
        if entries.count(line) != 1:
            print(f"FAIL: India firmware pin missing or duplicated: {line}", file=sys.stderr)
            return 1
    for line in AUDIO_SOURCE_DEST.values():
        if entries.count(line) != 1:
            print(f"FAIL: India audio source remap missing or duplicated: {line}", file=sys.stderr)
            return 1

    print("PASS: 1280 entries; exact pinned base list; 8 India firmware SHA1 overrides; 3 India audio source remaps.")
    print("PASS: manual-only list; no blob extraction or file copying performed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
