# Run 37 — India vs Global kernel defconfig comparison
Date: 2026-12-12
Kernel repo: cristidclxvi/android_kernel_xiaomi_camellia
Exact pinned revision: 2c7bbf580bee5d0848cb8a9f29110ca629533d99
Comparison:
- arch/arm64/configs/camellian_gl_defconfig
- arch/arm64/configs/camellian_in_eea_defconfig
- arch/arm64/configs/camellian_defconfig (generic)

## Exact comparison
At the pinned revision, GL vs IN_EEA has 13 configuration differences:
1. CONFIG_BUILD_ARM64_APPENDED_DTB_IMAGE: GL=n, IN_EEA=y
2. CONFIG_BUILD_ARM64_APPENDED_DTB_IMAGE_NAMES: GL unset, IN_EEA="mediatek/camellian"
3. CONFIG_EROFS_FS: GL=y, IN_EEA unset
4. CONFIG_EROFS_FS_PCPU_KTHREAD: GL=y, IN_EEA unset
5. CONFIG_EROFS_FS_PCPU_KTHREAD_HIPRI: GL=y, IN_EEA unset
6. CONFIG_IKHEADERS: GL=n, IN_EEA=m
7. CONFIG_LOG_BUF_SHIFT: GL=22, IN_EEA=21
8. CONFIG_MILLET: GL=n, IN_EEA=y
9. CONFIG_MTK_VOW_DUAL_MIC_SUPPORT: GL=y, IN_EEA unset
10. CONFIG_SONY_FF: GL=y, IN_EEA unset
11. CONFIG_UNICODE: GL=y, IN_EEA unset
12. CONFIG_USB_CONFIGFS_NCM: GL=y, IN_EEA unset
13. CONFIG_ZRAM_WRITEBACK: GL=y, IN_EEA unset

The generic camellian_defconfig is also present (earlier file inventory only checked for a plain camellian_in_defconfig; that filename is absent). Across all three configs there are 37 option/value differences in total. The generic config enables appended DTB and several debug/remote-control options, but lacks some options enabled by GL.

## Assessment
- The device tree's BoardConfig.mk explicitly selects camellian_gl_defconfig.
- The India-specific filename is IN_EEA, not a plain India config. Its appended-DTB setting and missing EROFS/ZRAM writeback options are meaningful build/boot differences; do not switch configs based only on the word "in".
- Upstream device maintainer tests M2103K19C only; India M2103K19I remains unreported/unvalidated. There is no verified proof that IN_EEA is the correct config for the Indian retail SKU.
- Keep camellian_gl_defconfig provisionally because it is the upstream tree's declared build config. Before any final build, verify DTB packaging mode against the actual boot image layout and compare the exact India stock kernel config (if extractable) and device bootloader behavior. Do not enable appended DTB in addition to separate DTB packaging without proof.
- Do not alter kernel defconfig as part of the HyperOS donor merge. This is a target hardware compatibility decision.

## Next validation
1. Obtain/compare the India stock kernel config evidence, if available from /proc/config.gz or kernel release artifacts.
2. Confirm the stock boot image carries kernel+DTB as separate or appended data and that the selected build path produces the same expected layout.
3. Validate EROFS/ZRAM requirements against the Android 16 target image and actual fstab/filesystem use.
4. Preserve India stock boot/dtbo and a full restore image before any device test.

## Status
Source-level config comparison only. No kernel compilation, boot image generation, boot test, flash or runtime validation was performed.
