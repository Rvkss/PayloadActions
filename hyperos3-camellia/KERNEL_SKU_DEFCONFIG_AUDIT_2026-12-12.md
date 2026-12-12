# Kernel SKU defconfig audit — Redmi Note 10T 5G India

Date: 2026-12-12  
Target: Redmi Note 10T 5G India, M2103K19I / camellia / MT6833  
Target kernel source: `cristidclxvi/android_kernel_xiaomi_camellia`  
Pinned kernel revision: `2c7bbf580bee5d0848cb8a9f29110ca629533d99`

## Scope

Read-only comparison of the exact defconfigs in the pinned Android 16 target kernel tree and the device tree's current kernel selection. No kernel config or build file was changed.

## Verified device identity

The user's read-only stock properties establish:
- `ro.product.model=M2103K19I`
- `ro.boot.hwc=India`
- `ro.boot.product.hardware.sku=camellia`
- `ro.boot.rsc=camelliain`
- Stock build `V14.0.6.0.TKSINXM`

This proves the handset's reported regional identity, but does not prove which kernel defconfig Xiaomi used for this exact SKU.

## Device-tree selection

At the pinned target device-tree revision:
- `BoardConfig.mk` selects `TARGET_KERNEL_CONFIG := camellian_gl_defconfig`.
- It builds the kernel from source and separately supplies a prebuilt stock DTB through `BOARD_PREBUILT_DTBIMAGE_DIR`.
- The BoardConfig explicitly disables appended-DTB image generation in its comments because the LOS device tree ships the stock base DTB separately.
- The vendor security patch comment references Global MIUI V14.0.6.0.TKSMIXM blobs; the actual India stock vendor fingerprint is separately confirmed as TKSINXM with SPL 2023-09-01.

## Defconfig inventory

The pinned kernel tree contains:
- `camellian_gl_defconfig`
- `camellian_in_eea_defconfig`
- `camellian_id_defconfig`
- `camellian_tr_defconfig`
- `camellian_defconfig`
- debug variants

There is no plainly named `camellian_in_defconfig` in this inventory. The presence of `camellian_in_eea_defconfig` is not, by itself, proof that it is correct for the user's India INXM handset.

## Exact Global vs India-EEA comparison

A normalized key/value comparison of `camellian_gl_defconfig` and `camellian_in_eea_defconfig` found 13 differences:

| Kernel option | Global config | India-EEA config |
|---|---|---|
| CONFIG_LOG_BUF_SHIFT | 22 | 21 |
| CONFIG_ZRAM_WRITEBACK | y | unset |
| CONFIG_USB_CONFIGFS_NCM | y | unset |
| CONFIG_MTK_VOW_DUAL_MIC_SUPPORT | y | unset |
| CONFIG_UNICODE | y | unset |
| CONFIG_SONY_FF | y | unset |
| CONFIG_EROFS_FS | y | unset |
| CONFIG_EROFS_FS_PCPU_KTHREAD | y | unset |
| CONFIG_EROFS_FS_PCPU_KTHREAD_HIPRI | y | unset |
| CONFIG_IKHEADERS | unset | m |
| CONFIG_BUILD_ARM64_APPENDED_DTB_IMAGE | unset | y |
| CONFIG_BUILD_ARM64_APPENDED_DTB_IMAGE_NAMES | unset | mediatek/camellian |
| CONFIG_MILLET | unset | y |

The Global config includes several later LOS-specific adjustments (including EROFS, Unicode/casefold and Sony force-feedback settings) that are absent from the India-EEA file. The India-EEA config enables appended DTB generation, which conflicts with the current device-tree design that supplies a separate prebuilt DTB. These differences must not be copied mechanically.

## Decision

**Keep `camellian_gl_defconfig` provisionally; do not switch to `camellian_in_eea_defconfig` yet.**

Reasons:
1. The user's exact firmware is India INXM, not evidence of the EEA regional software branch.
2. No exact Xiaomi build-to-defconfig mapping for M2103K19I / TKSINXM has yet been verified.
3. The India-EEA config changes appended-DTB behavior, which conflicts with the current BoardConfig's separate prebuilt-DTB approach.
4. The Global config contains LOS-specific fixes required by the current target integration; removing them may regress filesystem, data casefold, memory or input behavior.
5. A config filename is not proof of board compatibility. The final decision needs stock boot/kernel config evidence or a controlled config merge and build-time validation.

## Required follow-up before kernel build

1. Search the exact India stock boot image/kernel source metadata for a recoverable `.config`, config.gz, build banner or Xiaomi build mapping.
2. Compare the exact M2103K19I India stock DTB and panel/touch/camera SKU selection with the target tree's prebuilt DTB and runtime libinit rules.
3. Check each of the 13 differing options against target-tree requirements and the actual 4GB use case; preserve the LOS-specific required options unless proven unnecessary.
4. Keep appended-DTB generation disabled while the current prebuilt-DTB layout is used; only change both sides together after image-layout verification.
5. Run kernel `olddefconfig`, inspect the resulting effective config, build kernel/modules and validate boot on an expendable M2103K19I test device.

## Safety

- This is a static source comparison, not a kernel build or hardware test.
- No kernel config, BoardConfig, boot image, vendor blob or partition was modified.
- Do not flash a kernel or ROM to the user's daily handset based on this report.
