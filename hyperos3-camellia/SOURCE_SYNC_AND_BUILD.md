# Camellia Android 16 source sync and build preparation

This is the reproducible source-sync recipe for the selected LineageOS 23.2 / Android 16 camellia base. It is not a build result; no full source sync or ROM compilation has been run yet.

## Host gate

Use a 64-bit x86_64 Linux host with at least 64 GB RAM and 400 GB free fast storage. The current GitHub Actions runner measured 15 GiB RAM and 86 GiB free disk and is not suitable for a full Android 16 source build. See [runner capacity](RUNNER_CAPACITY_2026-12-11.md).

## Initialize the LineageOS tree

On the build host:

```sh
mkdir -p ~/android/camellia && cd ~/android/camellia
repo init -u https://github.com/LineageOS/android.git -b lineage-23.2 --git-lfs
mkdir -p .repo/local_manifests
```

Copy this repository's `local_manifests/camellia.xml` to `.repo/local_manifests/camellia.xml`, then sync:

```sh
repo sync -c --no-clone-bundle --no-tags -j8
```

The manifest pins the device tree, kernel, kernel modules, MTK IMS service and the legacy clang r383902 toolchain. It also includes the required MediaTek/Xiaomi hardware repositories and vendor sepolicy.

After sync, hide the old clang tree's legacy Android.mk from the modern build scanner, as the device maintainer documents:

```sh
touch prebuilts/clang/host/linux-x86-r383902/.find-ignore
```

## Apply the device-tree patches

The device tree's `patches/README.md` explains why each shared LineageOS patch is required. These patches are not part of the device tree and must be applied to the corresponding synced project before building. The source device tree is:

`https://github.com/cristidclxvi/android_device_xiaomi_camellia/tree/lineage-23.2`

Patch-to-project mapping:

| Patch files | Synced project path |
|---|---|
| `wifi_mtk_configurechip_quirk.patch`, `wifi_countrycode_chip_fallback.patch`, `wifi_softap_share_sta_channel.patch` | `packages/modules/Wifi` |
| `bluetooth_mtk_sniff_subrating.patch`, `bluetooth_mtk_stray_command_response.patch`, `bluetooth_a2dp_reconnect_after_profile_drop.patch` | `packages/modules/Bluetooth` |
| `livedisplay_sysfs_se_value.patch` | `hardware/lineage/interfaces` |
| `sensors_multihal_vendor_type.patch` | `hardware/interfaces` |
| `codec2_mtk_dequeue_fence_leak.patch` | `frameworks/av` |
| `fmradio_rds_lp64_struct.patch` | `packages/apps/FMRadio` |

Apply each patch from its target repository with `git apply --check` first, then `git apply`. Stop on any conflict; do not force-apply or silently skip a required patch. Re-run the target repository's relevant tests after application.

### 4 GB RAM profile for this M2103K19I build

The upstream `device/xiaomi/camellia/device.mk` currently inherits `phone-xhdpi-6144-dalvik-heap.mk`, whose comments explicitly say it is for a 6 GB phone. This target handset has 4 GB RAM. AOSP provides `phone-xhdpi-4096-dalvik-heap.mk`, explicitly intended for a 4 GB phone; it sets heap start 8m, growth limit 192m, max heap 512m, target utilization 0.6, min free 8m and max free 16m.

A build-specific patch is prepared at `hyperos3-camellia/patches/0001-camellia-4gb-dalvik-heap.patch`. Copy it to the build host and apply it only after verifying the target file matches the pinned device-tree revision:

```sh
git -C device/xiaomi/camellia apply --check /absolute/path/0001-camellia-4gb-dalvik-heap.patch
git -C device/xiaomi/camellia apply /absolute/path/0001-camellia-4gb-dalvik-heap.patch
```

This changes only Dalvik managed-heap defaults. It does not tune ZRAM, LMK, kernel memory or vendor components. Treat it as a device-specific build candidate, not a validated optimization: after a test build, verify the effective properties and test zygote boot, app launch/reload, background retention, memory pressure and low-memory kills. Do not raise heap settings just to improve synthetic benchmark results. If the build target later includes 6 GB SKUs, split the build profile by actual RAM variant rather than assuming every camellia unit has 4 GB.

## India proprietary blobs

The user's stock firmware is MIUI 14 Android 13 `V14.0.6.0.TKSINXM`. Extract blobs from the actual India handset while it is on that stock build using the device tree's `extract-files.py`. Verify the exact tool options with `./extract-files.py --help` before choosing an offline-source mode.

The full pinned proprietary list has been audited against the exact India firmware: 1,280/1,280 source paths resolve, including the system-as-root library path. Eight connectivity firmware files have India hashes that differ from the Global-derived upstream pins. Do not substitute the Global or beryl donor binaries for these India blobs. No proprietary binaries are stored in this project repository.

## Build command (only after source and patch validation)

```sh
source build/envsetup.sh
lunch lineage_camellia_in-bp4a-userdebug
mka bacon
```

The output is a test build, not a release. Verify package metadata, ZIP integrity, boot image and partition assertions before any device test. Keep the bootloader unlocked. Do not flash until the India SKU identity, RSC selection, 4 GB memory profile, and all required hardware tests are resolved.

## Current stop conditions

- India model `M2103K19I` is listed by the tree but is not the maintainer's tested SKU.
- Confirm actual handset `ro.boot.hwc`, `ro.boot.product.hardware.sku`, `ro.boot.rsc` and effective radio properties before changing radio defaults.
- The 4 GB Dalvik heap patch has not yet been applied to a synced source tree or validated on-device.
- Keep the Android-16-maintained GL-derived kernel config; the old India/EEA config lacks Android 16 ZRAM writeback, Unicode and EROFS updates. Evaluate its extra dual-mic VOW option separately.
- Full source compilation requires a suitable build host; no paid server has been provisioned.


## Patch applicability preflight result (2026-12-12)

The GitHub Actions preflight checked the exact pinned camellia device-tree commit and all ten shared patches against shallow clones of the current LineageOS `lineage-23.2` branch. All ten `git apply --check` commands passed with zero conflicts. See `SOURCE_PATCH_PREFLIGHT_2026-12-12.md` and workflow run https://github.com/Rvkss/PayloadActions/actions/runs/48924416155.

This does not replace the full `repo sync`: the external project branch tips must be frozen to exact revisions in the final build manifest, and the patches must be rechecked against those exact synchronized revisions. No compilation has been performed.


## India M2103K19I product target

The integration branch carries `0002-camellia-india-product-identity.patch`, which adds `lineage_camellia_in-bp4a-userdebug` without changing the shared Global/C product. It sets model M2103K19I, removes the inherited Global/C Android 13 BuildDesc/Fingerprint literals so Android 16 generates system/product identity, preserves the exact India vendor fingerprint in the vendor partition, and retains `ro.product.mod_device=camellia_in_global`.

Apply it only to the exact pinned device-tree revision through `tools/camellia-integration.sh integrate`. This is a source-level candidate: generated `system/build.prop`, `product/build.prop`, `vendor/build.prop` and `odm/build.prop` must be inspected after a qualified full build. Do not use the old Global/C lunch target for the India handset.


## India TKSINXM proprietary extraction (manual opt-in)

The project now carries `proprietary-files-india.txt`, derived from the pinned device-tree list and the audited TKSINXM stock archive. It contains 1,280 entries, eight India-specific MTK Bluetooth/Wi-Fi firmware SHA1 overrides and three audio-param source-to-destination remaps. The audit metadata explicitly sets `automatic_copy_allowed=false`: this list is a manual-only source selection, not an instruction to copy blobs automatically.

After `tools/camellia-integration.sh integrate` installs the list and the extraction selector patch, use the exact extracted TKSINXM factory source yourself:

```sh
CAMELLIA_INDIA_BLOBS=1 python3 device/xiaomi/camellia/extract-files.py /absolute/path/to/extracted/TKSINXM --extract-factory
```

Do not run this against Global/C or beryl sources. The normal extraction path remains the original Global list unless the explicit environment flag is set. After extraction, run `python3 tools/verify-camellia-india-connectivity-firmware.py --root vendor/xiaomi/camellia/proprietary`; it must pass all eleven regional firmware/audio hashes. Then inspect generated product/vendor/odm/system build.prop and verify the source files against the stock audit. No extraction has been performed in this session.


## India product identity and blob selection patches

- `0002-camellia-india-product-identity.patch` adds `lineage_camellia_in-bp4a-userdebug`, sets model M2103K19I, removes inherited Global/C Android 13 BuildDesc/Fingerprint literals, and preserves the exact India vendor fingerprint and `camellia_in_global` product mod-device.
- `0003-camellia-india-extraction-switch.patch` makes the India proprietary list opt-in only. `proprietary-files-india.txt` is a 1,280-entry manual-only list derived from the exact TKSINXM audit (archive MD5 `940393ef3cb6e722b8953ad14247dc16`); it changes eight regional firmware hashes and three audio-param source paths. The normal Global list remains the default.
- To extract, the user must explicitly choose the extracted TKSINXM source and run `CAMELLIA_INDIA_BLOBS=1 python3 device/xiaomi/camellia/extract-files.py /absolute/path/to/extracted/TKSINXM --extract-factory`. This session has not run extraction.
- Before a build, run `python3 tools/verify-camellia-india-connectivity-firmware.py --root vendor/xiaomi/camellia/proprietary`. The integration script enforces this check; Global firmware hashes fail the gate.
