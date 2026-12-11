# Camellia kernel and custom-recovery research

Updated: 2026-12-11

## Purpose
Track reusable, device-specific kernel and recovery source for Redmi Note 10T 5G India (M2103K19I, codename camellia). This is research/build preparation only; no image in this document is approved to flash.

## Kernel source baseline
- Primary Android 16 kernel source: https://github.com/cristidclxvi/android_kernel_xiaomi_camellia/tree/lineage-23.2
- Reported kernel: Linux 4.14.357-openela, with Android 16 compatibility backports.
- Connectivity modules: https://github.com/cristidclxvi/android_kernel_modules_xiaomi_camellia/tree/lineage-23.2
- The LineageOS 23.2 release notes describe a substantial BPF 5.10 backport on top of 4.14 so Android 16 networking/firewall features can use the expected BPF behavior.
- Device-tree manifest pins kernel and modules revisions. Keep those exact revisions together until a deliberate, tested update.
- Do not substitute an arbitrary MT6833 kernel from another model: display panel, touch controller, fingerprint, camera, modem, power and device-tree differences matter.

## Recovery source discovered
- Repository: https://github.com/rwxrx-rx/twrp-android-device-xiaomi-camellia
- Branch inspected: `12.1`
- It is an unofficial OrangeFox/TWRP device tree for camellia / MT6833.
- Its BoardConfig declares:
  - `BOARD_USES_RECOVERY_AS_BOOT := true` (recovery is integrated into boot image; no standalone recovery partition).
  - A/B OTA partition list including boot, dtbo, system, system_ext, product, vendor and vbmeta partitions.
  - 64 MiB boot image partition declaration and 9,126,805,504-byte super partition declaration.
  - MT6833 platform, ARM64, ext4/f2fs support, FBE/metadata decryption options, 90 Hz recovery display.
  - Kernel-from-source path exists, but the checked-in configuration and build history must be reconciled before use.
- Its BoardConfig includes `TW_INPUT_BLACKLIST := "hbtp_vm"`, and device.mk copies a recovery touch-fix script. This is a lead for diagnosing the user's earlier non-working recovery touch, not proof that it fixes the replacement display.
- The tree's CHANGES file documents a TWRP 12.1 adaptation and itself warns that the defconfig and toolchain need verification. The file names `camellia_user_defconfig`, while the inspected BoardConfig's source-build branch says `camellia_defconfig`. This mismatch must be resolved against the exact kernel branch before a build.
- The tree contains an old build identity/fingerprint for a different regional firmware. Never copy its fingerprint or regional assumptions into the India ROM.
- It also declares `BOARD_KERNEL_CMDLINE += androidboot.selinux=permissive`; do not carry permissive SELinux into a daily-use ROM or recovery without a narrowly justified, isolated recovery-only need.

## Recovery design decision
1. The ROM's own matching recovery-in-boot image is the safest installation/update path for this device. The LineageOS 23.2 install guide explicitly says TWRP/OrangeFox replace the boot image (and therefore the ROM kernel) and its package has no installer script for them.
2. A separate recovery partition must never be assumed or created by a flash script.
3. We may build a dedicated OrangeFox/TWRP recovery-in-boot image from the discovered device tree for maintenance and research, but it must be paired with the exact camellia kernel/DTB and correct boot header, ramdisk compression, fstab, dynamic-partition metadata and encryption support.
4. Before considering it usable, run static checks, boot it only through a verified safe route if the device supports that route, and test display/touch, USB/ADB, MTP, decryption, slot detection, dynamic partitions, backup/restore and sideload. The recovery source itself says this device does not support fastboot boot; verify against the exact tree and bootloader before attempting any temporary boot.
5. Do not flash an OrangeFox/TWRP boot image over the active daily ROM merely to test touch. Preserve the known-good boot image and a verified stock fastboot restore route first.
6. Recovery UI touch is not required for the ROM's recovery to function: the upstream Lineage recovery is intentionally volume/power navigated. Touch failure is therefore not automatically a ROM blocker.

## Next engineering tasks
- Fetch and pin the full recovery repository commit and inspect every script, fstab, init rc, recovery module and touch configuration.
- Compare recovery tree kernel source URL, defconfig and toolchain with the pinned LineageOS 23.2 kernel commit; fix the defconfig mismatch only after confirming actual files.
- Inspect boot image headers and DTB/DTBO layout from the exact India stock firmware and target release.
- Inspect the recovery touch-fix scripts and identify the exact touchscreen driver/module and panel/controller IDs; do not assume the replacement display uses the same controller.
- Build recovery as a separate CI artifact first; never include it in a ROM flash package until its boot/recovery semantics are proven.
- Keep the daily ROM kernel and recovery built from the same camellia kernel source/configuration where practical.

## References
- Device tree / Android 16: https://github.com/cristidclxvi/android_device_xiaomi_camellia/tree/lineage-23.2
- Kernel: https://github.com/cristidclxvi/android_kernel_xiaomi_camellia/tree/lineage-23.2
- Recovery tree: https://github.com/rwxrx-rx/twrp-android-device-xiaomi-camellia/tree/12.1
- Install/recovery warning: https://github.com/cristidclxvi/android_device_xiaomi_camellia/blob/lineage-23.2/docs/INSTALL.md


## Deeper source inspection — recovery scripts and fstab (2026-12-11)

Inspected files from the public camellia recovery tree branch `12.1`:

- `recovery/root/system/bin/runatboot.sh`: identifies an NVT touchscreen wake issue specific to recovery boot. It toggles `/sys/class/graphics/fb*/blank` to trigger the framebuffer notifier and return the NVT driver from wake-gesture to normal touch reporting. The file in this branch contains the initial cold-boot toggle; inspect the full script/history before relying on any claim that a continuous retry loop exists.
- This is concrete evidence that at least one supported camellia touchscreen path uses NVT and that a recovery-only wake-state issue was encountered. It does **not** prove the user's replacement panel is NVT; identify the active touchscreen driver/controller from the exact handset's stock kernel/device properties before enabling the script.
- `recovery/root/first_stage_ramdisk/fstab.mt6833` describes dynamic ext4 logical partitions, slot-selected boot and vbmeta partitions, metadata, F2FS userdata with metadata encryption, and MediaTek firmware/NVRAM partitions. Treat it as a candidate reference only; verify every block name and flag against the India stock image and running device.
- `recovery/root/system/etc/recovery.fstab` adds OrangeFox/TWRP UI entries for boot, dtbo, persist, microSD and USB OTG. In particular, backup/flash UI entries must be audited against actual A/B by-name symlinks and slot behavior before inclusion.
- `inject_selinux.sh` writes a Magisk service script into `/data/adb/service.d` and forces SELinux enforcing after boot. This is an invasive recovery-side modification; do not include it in our ROM or recovery unless a specific, reproducible use case requires it. The ROM must boot enforcing by default without Magisk.
- `local_manifest.xml` references device-tree branch `fox_12.1`, while the inspected repository branch was `12.1`; the exact ref relationship must be resolved before reproducing that build.
- The recovery CI clones kernel repository `rwxrx-rx/android_kernel_xiaomi_camellia`, while our Android 16 ROM manifest pins `cristidclxvi/android_kernel_xiaomi_camellia`. These are not interchangeable by name. Compare commit ancestry, defconfig, patches, DTB and build outputs before choosing a single kernel source.
- The inspected recovery tree's first-stage fstab contains AVB key paths and slotselect options that may not match the final custom ROM signing/partition metadata. Generate recovery fstab from the final device configuration rather than copying it blindly.

## Recovery build blockers before artifact creation
- Resolve branch names and pin exact commits for the recovery tree and its kernel.
- Verify whether `camellia_defconfig` or `camellia_user_defconfig` exists in the selected kernel revision; fail CI if the selected config is absent.
- Compare all fstab entries against the exact M2103K19I partition map; do not expose write/format actions for firmware, NVRAM, protect, seccfg, efuse or other sensitive partitions.
- Detect the touchscreen controller on the user's actual panel before applying the NVT framebuffer wake workaround. Keep a generic volume/power navigation path regardless.
- Build as a separate artifact, archive build logs and image metadata, and do not auto-flash or include in the ROM installer.
