# Camellia HyperOS 3 — Release Checklist

## Phase 1 — Magisk UI module (API 36)

- **Run #13:** its exact workflow result is not independently verified in the available run records; do not treat it as a pass.
- **Final verification — Run #17:** `48977277641` on commit `301cafdda5d0599fdc0c91035a3f0d5b30460d7b` — **SUCCESS**. All six stages (1A, 1B, 1C, 1D, 2E and 2F) passed.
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

Final patch validation — **Run #5:** `48977277684` on commit `301cafdda5d0599fdc0c91035a3f0d5b30460d7b` — **SUCCESS**.

- All seven patches, `0001` through `0007`, applied cleanly to the exact pinned source revisions above.
- `git diff --check` passed for all three patched source projects.
- The workflow's sparse-clone and source-validation steps also passed.

## Phase 2B — Cloud build

The cloud build path is **configuration-verified and ready for a Linux x86_64 cloud VM provisioned with 64 GiB RAM and 400 GiB free NVMe storage**.

- `hyperos3-camellia/scripts/build-camellia-rom-cloud.sh` enforces Linux x86_64, at least **64 GiB RAM**, and at least **400 GiB free disk** at the build top directory.
- `.github/workflows/camellia-cloud-rom-build.yml` is present and provides manual `workflow_dispatch` targets for SystemUI and full-ROM (`bacon`) builds. It requires a self-hosted runner labelled `[self-hosted, linux, x64, camellia-builder]`, SELinux Enforcing, and the `CAMELLIA_STOCK_SOURCE` repository variable pointing to an extracted India `M2103K19I V14.0.6.0.TKSINXM` firmware dump.
- The workflow's preliminary host gate is 48 GiB / 350 GiB, but it then invokes the script's stricter 64 GiB / 400 GiB preflight; provision to the stricter values. NVMe is the recommended storage type, while the script measures free disk space rather than verifying the disk interface.
- Provisioning guidance remains **16–32 vCPU, 64 GB RAM, 400 GB NVMe**. vCPU count and NVMe interface are recommendations, not script-enforced checks.
- **No cloud ROM build is claimed as completed.** The build still requires the correctly labelled runner, stock dump/repository variable, and a manual workflow dispatch.

For a manual full build, clone the project branch and run:

```bash
git clone --branch hyperos3-camellia-integration-carryforward https://github.com/Rvkss/PayloadActions.git "$HOME/PayloadActions"
cd "$HOME/PayloadActions"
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
