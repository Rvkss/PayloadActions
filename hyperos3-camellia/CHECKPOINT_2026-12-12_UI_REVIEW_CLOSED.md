# HyperOS 3 camellia continuation checkpoint — 2026-12-12 (UI review closure)

## Project/safety identity
- Redmi Note 10T 5G India M2103K19I, camellia, MT6833, 4GB RAM.
- Android 16 base: LineageOS 23.2; donor: Redmi Note 14 5G India beryl HyperOS 3 OS3.0.303.0.WOQINXM.
- Never transplant Beryl boot/vendor/odm/modem/firmware/dtbo/vbmeta/kernel/camera/display/HAL binaries. Keep India V14.0.6.0.TKSINXM firmware and exact India RSC/connectivity files.
- No flashable release, no daily-phone flash, no boot/recovery/radio claims without exact M2103K19I test evidence.

## Branch heads last verified
- hyperos3-camellia-port: 8b73b5f855e6d0b7280cc29d13ad3ae4540099db before this checkpoint commit.
- hyperos3-camellia-integration-workbench: 95ac3d190f77616c34684b199846da058ba63083.
- hyperos3-camellia-next-stage: 7174990f41f61fb84a5b7f32921b607657fd2785.
- main: d37be7bdbc37d64b429e0ecb361ec4af97965c14.
- Workbench is divergent from port (common base 26cb44469c73bcd306353947f3f1e9c88a82b82e; prior compare showed 72 workbench-only vs 117 port-only commits). Do not merge wholesale; selective file-level carry-forward only.

## Newly closed work in this continuation
1. Polled deeper SystemUI/Settings run 48936973895. It is now COMPLETED SUCCESS (job source-review passed; updated 2026-12-12T05:44:58Z).
2. Artifact 16601172836, camellia-hos3-systemui-settings-review, 40,704 bytes compressed / 394,669-byte Markdown report, downloaded and inspected.
3. Exact reviewed revisions: device/xiaomi/camellia b66891910372565684035903164a1aadb916cd69; frameworks/base 9267ac4a5fd7a2480466c486f956b5c1698b147d; packages/apps/Settings 252409ee930c9f002fe63f7abc339cb61897e63a.
4. Existing camellia RRO modules remain source-owned: SystemUIOverlayCamellia and SettingsOverlayCamellia (along with telephony, Wi-Fi, framework, tethering, carrier and Lineage SDK overlays). Their current manifests target com.android.systemui and com.android.settings, are static priority 100. Existing SystemUI overlay sets config_vibrateOnIconAnimation=true; existing Settings overlay sets config_show_smooth_display=true.
5. The deeper workflow's target-source scan found no literal <overlayable> blocks in the SystemUI, Settings and core resource trees searched. Treat this as a caution requiring exact AAPT2/idmap policy validation; do not infer that donor RROs are allowed. The report's grep of all device-tree name= strings is broad/noisy and not a precise resource ownership map. It does not compile RROs or run idmap.
6. No donor SystemUI/Settings APK, framework JAR or beryl RRO was copied. No overlay resource was changed. Static source review only.
7. Confirmed extraction Run 93 (48920964488) completed SUCCESS with artifact 16593696211, camellia-rom-extraction-inventory (249,432,457 bytes). This is the existing target/donor inventory; do not repeat extraction without changed inputs.
8. Prior source sync run 48936891572 remains SUCCESS with artifact 16600457231; it applied 4GB Dalvik profile and six selected shared fixes only in a disposable CI workspace. It did not create a full persistent source tree or ROM build.
9. Workbench validation run 48937698721 completed SUCCESS with no artifact. Earlier 48937644371 and 48937563898 also passed. Static source/patch checks only.
10. ROM audit tooling run 48937797806 completed SUCCESS on port checkpoint commit 8b73b5f855e6d0b7280cc29d13ad3ae4540099db. This validates Python tooling/tests only.

## New critical India SKU findings confirmed against pinned upstream device source
- Pinned device tree's `lineage_camellia.mk` still declares PRODUCT_MODEL=M2103K19C, BuildDesc camellia-user 13 ... V14.0.6.0.TKSMIXM, and BuildFingerprint Redmi/camellia/camellia:13/.../V14.0.6.0.TKSMIXM:user/release-keys.
- `proprietary-files.txt` header says the default source blobs are camellian_global M2103K19C/TKSMIXM. This is not a verified India M2103K19I blob baseline.
- The tree has a runtime libinit row for HWC=India and SKU=camellia mapping model to M2103K19I, but that does not change the static product makefile fingerprint or automatically swap every Global blob.
- The project separately verified India TKSINXM stock firmware and 1,280 source paths plus eight India-specific Bluetooth/MCU/Wi-Fi firmware hash differences. Those India bytes are recorded in audit evidence but are not yet shown to be incorporated as a dedicated India product/blob source in the pinned device tree.
- This is a hard blocker: do not build/release from the default global blob manifest as if it were India-ready. Implement a dedicated India product identity and regional blob manifest only after mapping exact stock partition properties and validating each path/hash. Do not spoof fingerprint/model values.

## New source-level boot/RRO observations
- BoardConfig uses recovery-in-boot (no dedicated recovery partition), boot header v2, separate prebuilt camellia DTB and stock DTBO. Preserve this chain; exact M2103K19I boot/DTB comparison and test-device recovery/restore are not done.
- BoardConfig says TARGET_OTA_ASSERT_DEVICE=camellia,camellian; stock SKU-specific gating still needs India validation.
- `device.mk` at pinned upstream source still inherits phone-xhdpi-6144-dalvik-heap.mk. The 4GB profile patch is not yet committed/applied to a canonical full source tree.
- Product makefile sets `PRODUCT_ENABLE_UFFD_GC := false` because kernel 4.14 lacks required userfaultfd GC support; preserve this constraint and validate ART boot behavior in a real build.

## Current evidence state
- Run 48936973895: SUCCESS; artifact 16601172836 inspected; source-only UI/RRO review.
- Run 48920964488: SUCCESS; artifact 16593696211 existing extraction inventory.
- Run 48936891572: SUCCESS; artifact 16600457231 disposable partial source integration only.
- Run 48937644371, 48937563898, 48937698721: workbench static validation SUCCESS.
- Run 48937797806: audit tooling tests SUCCESS.
- Full Android source sync: NOT COMPLETE.
- Persistent canonical source patch integration: NOT COMPLETE.
- India product/blob split: NOT IMPLEMENTED.
- RRO build/idmap: NOT DONE.
- Full ROM build/ZIP: NOT STARTED.
- M2103K19I boot, Jio VoLTE/5G, camera, audio, Wi-Fi, Bluetooth, sensors, thermal, encryption, OTA tests: NOT TESTED.

## Exact next actions
1. Create a dedicated India SKU product/blob strategy based on the exact TKSINXM stock source; ensure product fingerprint, vendor fingerprint and SPL remain partition-accurate; preserve all eight India connectivity firmware hashes.
2. Selectively reconcile workbench 4GB and six shared patches onto a clean branch from current port; verify exact pinned revisions and make integration idempotent. Do not merge the divergent workbench wholesale.
3. Obtain explicitly approved x86_64 Linux build host with at least 64 GiB RAM and 400+ GiB fast free storage; current standard Actions runner is insufficient. No cloud VM or paid runner has been provisioned.
4. Full repo sync, extract exact India blobs, apply selected patches persistently, run affected module tests, VINTF, SELinux/neverallow, ELF/linker, AAPT2/idmap, package/signature, partition and AVB gates.
5. Only then build; test on expendable exact M2103K19I with Jio SIM and verify recovery/stock restore before any user device use.