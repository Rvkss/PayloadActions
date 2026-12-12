# Camellia HyperOS 3 — Release Checklist

## Phase 1 — Magisk UI module (API 36)

- **Run #13:** its exact workflow result is not independently verified in the available run records; do not treat it as a pass.
- **Run #14:** `48974159442` — **SUCCESS**. Stages 1A, 1B, 1C, 1D, 2E and 2F completed successfully.
- Emulator `idmap2 create --policy product` results against the cached LineageOS 23.2 target:
  - SystemUI: **10 mapped entries** (12 expected in the overlay set; 2 did not map).
  - Settings: **14 mapped entries** (14 expected; all mapped).
- Produced artifact: `Camellia-HyperOS3-Magisk-v0.2.zip`.
  - Archive contents: `module.prop`, `system.prop`, `README.md`, `idmap2-mapped-counts.txt`, `system/product/overlay/SystemUIOverlayCamellia.apk`, `system/product/overlay/SettingsOverlayCamellia.apk`, and `system/product/app/MIUIOneUILauncher/MIUIOneUILauncher.apk`.
  - ZIP SHA-256 (from the packaging job): `ed4af947b2860728fd01fdefc62b38511434801e7a28a3352b29548be093ecae`.
- **Compatibility lock:** LineageOS 23.2 / Android 16 (API 36) ONLY. **Never flash this module on stock MIUI 14.0.6.0 / Android 13.** The emulator mapping result is not an on-device compatibility test.

## Phase 2A — ROM patchset

Pinned target revisions in the branch manifests and patch-validation workflow:

- `frameworks/base`: `9267ac4a5fd7a2480466c486f956b5c1698b147d`
- `packages/apps/Settings`: `252409ee930c9f002fe63f7abc339cb61897e63a`
- `device/xiaomi/camellia`: `b66891910372565684035903164a1aadb916cd69`

Patch validation run `48975286292` cloned all three exact revisions successfully, then **FAILED on patch 0001** with `error: camellia/device.mk: No such file or directory`. The validator invokes patch 0001 with `-p3`, while its header path is `device/xiaomi/camellia/device.mk`; the resulting path is `camellia/device.mk`, which is not at the root of the cloned device tree. **0001 is not validated as passing; 0002–0007 were not reached and remain unvalidated by this run.** Do not describe the seven-patch set as passed.

## Phase 2B — Cloud build

The checked-in `hyperos3-camellia/scripts/build-camellia-rom-cloud.sh` preflight enforces Linux x86_64, at least **64 GiB RAM**, and at least **400 GiB free disk**. It does not check vCPU count or whether the disk is NVMe. Provisioning guidance: **16–32 vCPU, 64 GB RAM, 400 GB NVMe**; only the RAM and free-space thresholds are enforced by the script.

The branch does **not** contain `.github/workflows/camellia-cloud-rom-build.yml`; use the checked-in shell script route below. The script's `all` mode runs preflight, source sync, patch application, India blob checks, SELinux policy build, SystemUI smoke build, and ROM build.

1. Clone the project branch:
   ```bash
   git clone --branch hyperos3-camellia-integration-carryforward https://github.com/Rvkss/PayloadActions.git "$HOME/PayloadActions"
   ```
2. Enter the checkout:
   ```bash
   cd "$HOME/PayloadActions"
   ```
3. Run the full cloud build, pointing to an extracted India `M2103K19I V14.0.6.0.TKSINXM` stock firmware dump:
   ```bash
   CAMELLIA_STOCK_SOURCE="$HOME/india-stock-dump" ./hyperos3-camellia/scripts/build-camellia-rom-cloud.sh all
   ```

The script writes ROM ZIP checksums to `out/target/product/camellia/SHA256SUMS` after a successful build. A successful compile does not prove live Jio IMS/VoLTE/5G operation.

## Post-flash device verification — NOT YET RUN

Run these only after a separately reviewed, compatible LineageOS 23.2 build is installed; they are checks, not evidence of a completed device test.

```bash
# Inspect radio/IMS/NR properties and telephony state
adb shell getprop | grep -iE 'ims|volte|nr|radio'
adb shell dumpsys telephony.registry | grep -iE 'mServiceState|mDataNetworkType|mVoiceNetworkType|nrState|ims'

# SELinux must report Enforcing
adb shell getenforce

# Confirm the two overlays are registered
adb shell cmd overlay list --user 0

# Confirm the 4GB Dalvik profile
adb shell getprop dalvik.vm.heapgrowthlimit
adb shell getprop dalvik.vm.heapsize
```

Expected SELinux result: `Enforcing`. Expected Dalvik values: `192m` heap growth limit and `512m` maximum heap. For Jio, verify 5G data registration and place/receive a VoLTE call on the actual Jio SIM; property output alone is not proof of service.

**Magisk rollback:** if the UI module causes a boot/UI failure, hold **Volume Down during boot** to invoke Magisk safe mode, then disable/remove module ID `camellia_hyperos3_ui` in the Magisk app and reboot. Do not attempt this module on MIUI 14.0.6.0.
