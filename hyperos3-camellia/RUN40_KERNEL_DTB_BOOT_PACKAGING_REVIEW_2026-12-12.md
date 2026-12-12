# Run 40 — Kernel DTB packaging versus India-EEA defconfig review
Date: 2026-12-12
Target device: Redmi Note 10T 5G India M2103K19I / camellia
Device tree: cristidclxvi/android_device_xiaomi_camellia @ b66891910372565684035903164a1aadb916cd69
Kernel: cristidclxvi/android_kernel_xiaomi_camellia @ 2c7bbf580bee5d0848cb8a9f29110ca629533d99

## Exact device-tree boot packaging settings
The pinned `BoardConfig.mk` declares:
- `BOARD_INCLUDE_DTB_IN_BOOTIMG := true`
- `BOARD_PREBUILT_DTBIMAGE_DIR := $(DEVICE_PATH)/prebuilt/dtb`
- `BOARD_KERNEL_IMAGE_NAME := Image.gz`
- `BOARD_BOOT_HEADER_VERSION := 2`
- `BOARD_MKBOOTIMG_ARGS` carries the board base, DTB, ramdisk and tags offsets.
- The device tree contains `prebuilt/dtb/camellia.dtb` (161,191 bytes) and separately ships the stock `prebuilt/dtbo.img`.

This means the current build recipe explicitly supplies a prebuilt DTB into boot.img, separately from the DTBO partition.

## Defconfig interaction
The previously compared Android 16 maintained `camellian_gl_defconfig` has `CONFIG_BUILD_ARM64_APPENDED_DTB_IMAGE=n`.
The older `camellian_in_eea_defconfig` has:
- `CONFIG_BUILD_ARM64_APPENDED_DTB_IMAGE=y`
- `CONFIG_BUILD_ARM64_APPENDED_DTB_IMAGE_NAMES="mediatek/camellian"`

Therefore switching wholesale to the India-EEA config would change the kernel's own DTB-appending behavior while the device-tree boot recipe already includes a prebuilt DTB. This creates a boot-image packaging interaction that must be deliberately resolved; the config filename alone is not a safe reason to switch. Do not enable appended-DTB merely because the handset is India.

## Decision
Keep `camellian_gl_defconfig` provisionally. Do not change the kernel config or boot packaging until:
1. The exact India stock boot.img is inspected for kernel payload and appended DTB layout.
2. The prebuilt `camellia.dtb` is hash-compared with the DTB extracted from the verified India stock boot/vendor_boot package.
3. The actual Android 16 kernel build output is checked for embedded/appended DTB and the final boot.img is unpacked to confirm exactly one intended DTB path.
4. Boot image geometry, header v2 fields, offsets, DTBO index and SKU-specific board selection are validated on a disposable test device.

The existence of a prebuilt DTB file does not itself prove it matches the user's exact India panel/touch/fingerprint SKU. The eight regional firmware differences remain separate and protected.

## Status
Source-level packaging audit only. No kernel compile, boot image, DTB extraction/hash comparison, flash or boot test was performed. This report does not authorize flashing.
