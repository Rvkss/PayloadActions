# Run 95 — India product identity carry-forward and build safety gate — 2026-12-12

## Work completed
- Carried the India product variant candidate into the active carry-forward branch as `hyperos3-camellia/patches/0002-camellia-india-product-identity.patch`.
- Candidate adds `lineage_camellia_in`, declares `lineage_camellia_in-bp4a-userdebug`, sets `PRODUCT_MODEL := M2103K19I`, preserves `ro.product.mod_device=camellia_in_global`, and strips inherited Global TKSMIXM BuildDesc/Fingerprint overrides.
- Removed the candidate's hardcoded `PRODUCT_VENDOR_PROPERTIES` fingerprint override. Runtime handset capture and extracted stock vendor partition audit disagree on the vendor fingerprint path segment; neither value is now forced into the product makefile.
- `tools/camellia-integration.sh integrate` now applies the India product patch idempotently only after checking the read-only India HWC/SKU and partition fingerprint capture evidence.
- `tools/camellia-integration.sh build` refuses to proceed unless the fingerprint reconciliation file is changed to `STATUS: VERIFIED` and contains one `VERIFIED_VENDOR_FINGERPRINT=` value. After a build it must confirm the generated `vendor/build.prop` matches that exact value.
- Added `INDIA_VENDOR_FINGERPRINT_RECONCILIATION_2026-12-12.md` with the conflict and exact resolution procedure. Its current state is BLOCKED.

## Fingerprint discrepancy that must not be guessed
- User handset runtime capture: `ro.vendor.build.fingerprint=Redmi/camellia_in/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`.
- Exact stock vendor partition audit: `Redmi/camellia/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys`.
- Both share the same Android 12 vendor build ID and SPL, but differ in the product path segment. Resolve by inspecting the exact extracted TKSINXM `vendor/build.prop`, live handset `ro.vendor.build.fingerprint` and `ro.product.vendor.build.fingerprint`, and generated Android 16 vendor build.prop. Do not hardcode either candidate.
- Stock product partition audit separately records `Xiaomi/miproduct_camellia_in/missi:13/TP1A.220624.014/V14.0.6.0.TKSINXM:user/release-keys`; this is not the same property as runtime `ro.build.fingerprint`.

## CI evidence
- Run `48940705421`, job `150524703109` — SUCCESS. Carry-forward integration bundle checks passed shell syntax, patch format, pinned manifest counts/revisions, India product patch identity policy, fingerprint BLOCKED gate, India extraction opt-in and eight-hash checks, read-only capture helper privacy checks, and upstream shared patch source checks.
- Run `48940744506`, job `150524829909` — SUCCESS. The separate integrated branch's disposable device-tree workbench applied the 4GB patch and India product candidate; India lunch target, M2103K19I product model and AOSP 4GB heap profile assertions passed. This is a patch/preflight test, not a full Android source build.
- Run `48939797783`, job `150521710246` — SUCCESS. The India manifest preflight checked the 1,280-entry derivation, guarded selector, pinned extract-utils API and all eight regional firmware hash cross-consistency pairs.
- Run `48939736751`, job `150521512076` — SUCCESS. Exact upstream product/lunch target and 4GB Dalvik heap profile preflight passed; upstream Global identity was explicitly left unchanged.
- Run `48939566441`, job `150520960224` — SUCCESS. Older disposable partial sync applied the 4GB patch and six shared patches. It did not sync `tools/extract-utils` and did not apply the India product variant; artifact 16602276495 was inspected and contains only the six APPLIED patch records.
- Run `48940705447` — IN PROGRESS at report time. It is the first carry-forward partial sync with the pinned `tools/extract-utils` project and India product patch, and will record project revisions plus applied-patch evidence. Its result is not yet claimed.

## Branch reconciliation
Current carry-forward head at the start of this report: `5d9db4206861b90cd8b7d2f5979447460e9bda1d`.
Current compare results versus carry-forward:
- port: diverged, carry-forward ahead 78 / behind 2
- integrated: diverged, ahead 78 / behind 61
- workbench: diverged, ahead 199 / behind 77
- next-stage: diverged, ahead 450 / behind 20
- build-integration: diverged, ahead 81 / behind 21
- main: diverged, ahead 450 / behind 19
No wholesale merge, rebase, force-update or branch deletion was performed.

## Not completed / release blockers
- No full Android 16 source sync; only selected project sync.
- No proprietary blob extraction. India list remains metadata only; no binary blobs were copied.
- No qualified build host. Standard runner is approximately 15 GiB RAM / 86 GiB free disk; project build gate remains 64 GiB RAM / 400 GiB free disk.
- No ROM compilation, flashable ZIP, AVB image validation, boot test or flash.
- VINTF/FCM 6 vs Linux 4.14.357, SELinux, linker/ELF, overlays, kernel/DTB/boot/recovery/partition sizing and generated partition fingerprints remain to be validated.
- Jio IMS/VoLTE/5G, camera, audio, Wi-Fi, Bluetooth, sensors, suspend/resume, encryption, thermal and battery tests remain device-side release gates.
- Daily handset flashing remains prohibited.

## Exact next actions
1. Inspect run `48940705447` after completion; download and inspect both revision manifest and applied-patches artifact.
2. Resolve the vendor fingerprint conflict from exact India stock `vendor/build.prop` and the live handset's two vendor fingerprint properties; only then mark the reconciliation file VERIFIED.
3. On a qualified persistent build host, full-sync the pinned manifest, apply 0001/0002/0003 plus six shared patches, and extract blobs explicitly with `CAMELLIA_INDIA_BLOBS=1`.
4. Verify the 1,280-entry India extraction and eight connectivity hashes; then run lunch, VINTF, SELinux, AVB, linker, generated build.prop and package/signature gates.
5. Do not flash until a real build passes and a spare exact M2103K19I device has a tested stock restore path.


## Run 96 — per-partition identity capture expansion — 2026-12-12
- Expanded both ADB and on-device Termux read-only identity capture helpers to request `ro.product.build.fingerprint`, `ro.product.vendor.build.fingerprint`, `ro.product.mod_device`, `ro.system.build.fingerprint`, `ro.system_ext.build.fingerprint`, `ro.odm.build.fingerprint` and `ro.odm.build.security_patch`, in addition to existing model/HWC/SKU/RSC/product/vendor values. No serial, IMEI, IMSI, ICCID, account or personal file data is requested.
- Repaired the static validation workflow after a malformed intermediate edit. The malformed workflow run `48940883849` had no jobs and failed at workflow parsing; corrected workflow commit `531cd0f143a9ba90fa2fa955194b51b8ab31f27c` then passed run `48940931880`, job `150525462823` — SUCCESS. All shell/patch syntax, manifest checks, product/fingerprint safety gates, India blob/hash gates, capture privacy checks and upstream patch source checks passed.
- Integrated branch workbench run `48940744506`, job `150524829909` — SUCCESS; 4GB and India product patch application checks passed in the disposable device-tree checkout.
- Carry-forward partial selected-project source sync run `48940705447` remained IN_PROGRESS at the latest poll. It has not produced an artifact yet; its sync step is still active. Do not mark it complete until job/artifact results are inspected.
- The vendor fingerprint conflict remains BLOCKED; the new helper captures both `ro.vendor.build.fingerprint` and `ro.product.vendor.build.fingerprint` so the next device capture can resolve runtime-vs-stock partition identity without guessing.
