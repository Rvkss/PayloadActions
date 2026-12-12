# India SKU kernel defconfig comparison

Date: 2026-12-12  
Device: Redmi Note 10T 5G India, M2103K19I / camellia  
Kernel source pin: `cristidclxvi/android_kernel_xiaomi_camellia` commit `2c7bbf580bee5d0848cb8a9f29110ca629533d99`  
Device-tree source pin: `cristidclxvi/android_device_xiaomi_camellia` commit `b66891910372565684035903164a1aadb916cd69`

## Question

The device tree currently selects `camellian_gl_defconfig`. Since the target handset is the India M2103K19I SKU, determine whether an alternate regional defconfig exists and whether switching is justified.

## Repository evidence

The pinned kernel tree contains these camellian-family defconfigs:
- `camellian_gl_defconfig`
- `camellian_in_eea_defconfig`
- `camellian_id_defconfig`
- `camellian_defconfig`
- plus corresponding debug variants.

There is no file explicitly named `camellian_in_defconfig` in the enumerated config set. The `in_eea` filename must not be treated as proof that it is the India build config; EEA and India are distinct region labels.

The pinned device tree currently sets:
`TARGET_KERNEL_CONFIG := camellian_gl_defconfig`.

Its libinit variant table explicitly maps `ro.boot.hwc=India` plus `ro.boot.product.hardware.sku=camellia` to Redmi Note 10T 5G / M2103K19I. The runtime identity mapping is separate from the kernel defconfig choice.

## Measured config differences

A direct config-symbol comparison of the GL and IN_EEA files found 16 differing symbol/value entries. Notable differences include:
- `ZRAM_WRITEBACK=y` in GL, absent in IN_EEA.
- `LOG_BUF_SHIFT=22` in GL vs `21` in IN_EEA.
- `MTK_VOW_DUAL_MIC_SUPPORT=y` in GL, absent in IN_EEA.
- `USB_CONFIGFS_NCM=y` in GL, absent in IN_EEA.
- GL explicitly disables `IKHEADERS`, `MILLET`, `BUILD_ARM64_APPENDED_DTB_IMAGE`, `UNICODE`, `SONY_FF` and EROFS options; IN_EEA has differing unset/module/enabled states, including appended DTB image support and `MILLET=y`.

GL vs ID has 15 differing entries, with the same main differences above. The generic `camellian_defconfig` differs from GL in 39 entries, including several additional MTK security/TEE and infrared-related options. These are real kernel feature/configuration differences, not cosmetic region labels.

## Decision

**Do not switch away from `camellian_gl_defconfig` based only on the handset's India HWC.** The alternate regional configs are not proven to be correct for M2103K19I, and switching would alter memory/zRAM, audio, USB networking, filesystem and other kernel features. The GL config may still be the upstream maintainer's shared supported config for this branch, but this remains a hypothesis until compared with the exact India stock kernel config and runtime requirements.

Required follow-up:
1. Extract the exact running kernel config from the M2103K19I (`/proc/config.gz` if enabled, otherwise a matching stock boot image/config source).
2. Compare the stock India config against GL, IN_EEA, ID and generic configs with normalized Kconfig values.
3. Trace each delta to the device-tree kernel source, modules, vendor init and Android 16 requirements.
4. Build test kernels for the selected config only after the source tree is fully synced; test boot, suspend/resume, zRAM pressure, audio/dual-mic, USB tethering, Wi-Fi/BT, camera, sensors and thermal behavior on a spare exact-SKU device.
5. Keep the existing GL choice unchanged until evidence supports a safer alternative.

## Limitations

This is a static source-config comparison. It does not establish which config shipped in the user's stock India firmware, which config the handset currently boots, or whether any option is required by the user's hardware. No kernel was built or flashed.


## 4 GB Dalvik profile cross-check (separate from kernel defconfig)

The device tree's current `device.mk` inherits AOSP's `phone-xhdpi-6144-dalvik-heap.mk`, whose own comment identifies it as the 6 GB profile. The AOSP 4 GB profile exists in the pinned LineageOS 23.2 frameworks/native branch and sets:
- heapstartsize 8m (6 GB profile: 16m)
- heapgrowthlimit 192m (6 GB profile: 256m)
- heapsize 512m (same)
- heaptargetutilization 0.6 (6 GB profile: 0.5)
- heapminfree 8m (same)
- heapmaxfree 16m (6 GB profile: 32m)

This confirms the proposed heap patch points to a real 4 GB profile, but it is still only a managed-runtime tuning candidate. It does not prove that all 4 GB camellia SKUs should use it, nor does it replace testing under app and memory pressure. Kernel defconfig and Dalvik heap profile are separate decisions.
