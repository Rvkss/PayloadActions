# Run 94 — India blob selector and exact product preflight (2026-12-12)

## Scope
This is a source/metadata integration checkpoint only. It does not extract proprietary binaries, compile Android, create a ROM ZIP, or flash a handset.

## Verified inputs
- Camellia device tree: `cristidclxvi/android_device_xiaomi_camellia` revision `b66891910372565684035903164a1aadb916cd69`.
- India stock source: MIUI 14 `V14.0.6.0.TKSINXM`, archive MD5 `940393ef3cb6e722b8953ad14247dc16`.
- Lineage extract-utils: `LineageOS/android_tools_extract-utils` revision `44e3b07397a339c2721c637e40cb73159c78ad46`.
- Target lunch product: `lineage_camellia-bp4a-userdebug`; no India-specific lunch product exists in the pinned upstream AndroidProducts.mk.
- 4GB patch: `0001-camellia-4gb-dalvik-heap.patch`, changes the 6GB heap profile to `phone-xhdpi-4096-dalvik-heap.mk`.

## New India proprietary-list handling
- Carried forward `hyperos3-camellia/proprietary-files-india.txt` (65,267 bytes; 1,280 non-comment entries).
- Added exact transformation validator `tools/validate-camellia-india-proprietary-list.py`. It requires the list to equal the pinned Global list plus exactly eight India connectivity SHA1 overrides and three audio-parameter source/destination remaps.
- Added `tools/verify-camellia-india-connectivity-firmware.py` to verify all eight TKSINXM Bluetooth/Wi-Fi SOC2 firmware hashes under the extraction-utils output root.
- Added `0003-camellia-india-extraction-switch.patch`. It preserves upstream Global extraction as the default and selects the India list only when `CAMELLIA_INDIA_BLOBS=1` is explicitly set. No proprietary binary is included in this repository.
- Pinned extract-utils API in the local manifest because the selector relies on `skip_main_proprietary_file` and `add_proprietary_file`.

## CI evidence
1. Exact product and 4GB preflight: run `48939126500`, job `150519568813` — SUCCESS. It checked the pinned upstream lunch target, applied the 4GB patch in a disposable checkout, and explicitly confirmed the Global product identity remains unresolved. It did not run `lunch` or build Android.
2. India manifest/selector preflight: run `48939450262`, job `150520582043` — SUCCESS. It validated all 1,280 entries against the pinned base, applied the guarded selector patch, Python-compiled the modified extractor and validators, and verified the required APIs at the pinned extract-utils revision.
3. Integration bundle static checks: run `48939600244`, job `150521071587` — SUCCESS. Shell syntax, both patch formats, seven pinned manifest extensions, India blob gates, privacy-minimal capture helpers, and upstream patch URLs passed.
4. Partial Android 16 source sync: run `48939566441` — IN PROGRESS at checkpoint time. It includes the newly pinned `tools/extract-utils` project. Do not start another sync while this run is active; inspect its result/artifact when it completes.

## Important failure corrections retained in history
- Product-preflight run `48939054503` failed due an over-specific grep for a literal trailing slash; `48939084763` then failed because the 4GB patch was applied from the device-tree root with the wrong strip level. The corrected run `48939126500` passed.
- India selector preflight initially exposed malformed hunk line counts/context in the candidate patch. The patch was corrected and the final run `48939450262` passed. Earlier failures are not successful evidence and should not be repeated.

## Integration script hardening
- `tools/camellia-integration.sh` now validates the India proprietary list before applying the selector, pins/asserts extract-utils, requires the exact `vendor/xiaomi/camellia/proprietary` extraction output path, and checks all eight regional connectivity firmware hashes before the build command.
- The previous unsafe permissive check for any generic `vendor/xiaomi` directory was removed.
- These guards passed shell/static CI. They have not yet been exercised against a persistent full Android source tree or real extracted India blobs.

## Current blockers / not done
- No qualified full-build host. The recorded standard Actions runner has about 15 GiB RAM and 86 GiB free disk; project gate remains at least 64 GiB RAM and 400 GiB free disk.
- Full Android 16 source sync and persistent integration are not complete.
- Exact India blob extraction has not been run; all source-list work is metadata only.
- India product model/fingerprint policy remains open: upstream product makefile still defaults to M2103K19C / Global TKSMIXM. Do not spoof or silently override it.
- VINTF/FCM 6 vs Linux 4.14.357 closure, kernel/DTB/recovery/AVB validation, compiled SELinux, ELF/linker, overlay AAPT2/idmap, and complete framework dependency closure remain open.
- No full ROM build, flashable ZIP, spare-device boot test, Jio IMS/VoLTE/5G test, or camera/audio/Wi-Fi/Bluetooth/sensor/thermal/encryption/OTA test has occurred.
- Daily-phone flashing remains prohibited.

## Next exact actions
1. Let run `48939566441` finish; inspect its steps and artifact. It is the only active partial sync for this pinned manifest update.
2. Execute the read-only India identity/radio capture on the actual M2103K19I handset; confirm HWC=India, SKU=camellia, RSC=camelliain, and live slot/partition facts before product identity work.
3. Only after a qualified host and exact source, run India blob extraction with explicit `CAMELLIA_INDIA_BLOBS=1`; verify all eight regional hashes and the full 1,280-entry extraction output.
4. Resolve India product/fingerprint, boot/recovery/DTB/AVB and check_vintf/SELinux/linker/IMS gates before a real build.
5. No flash until a bootable image is built and tested on an expendable exact M2103K19I with a proven recovery/stock-restore path.


## Follow-up verification — AOSP heap source and extraction output path
- Exact product/4GB preflight was extended and passed: run 48939736751, job 150521512076. It confirmed the pinned LineageOS 23.2 branch contains `phone-xhdpi-4096-dalvik-heap.mk` with the 4GB profile values (heap growth limit 192m; heap size 512m).
- Reviewed pinned extract-utils source `44e3b07397a339c2721c637e40cb73159c78ad46`: `ExtractUtilsModule("camellia","xiaomi")` resolves vendor path `vendor/xiaomi/camellia`, and the default proprietary subpath is `proprietary`. This confirms the verifier/build gate root `vendor/xiaomi/camellia/proprietary` matches extract-utils path construction.
- Partial source sync run 48939566441 remains IN_PROGRESS at this update; selected project sync has not completed, so no artifact or six-patch result is yet available.


## Regional firmware cross-consistency CI — 2026-12-12
- India manifest preflight extended with an AST-based cross-check between the eight SHA1 overrides in the proprietary-list validator and the eight expected hashes in the post-extraction firmware verifier.
- Run 48939797783, job 150521710246 — SUCCESS. All 8 path/hash pairs matched exactly; the 1,280-entry derivation, selector patch, pinned extract-utils API and Python compile checks also passed.
- Partial source sync run 48939566441 remains IN_PROGRESS at this checkpoint; source project sync has not yet completed. No new partial-source artifact is available.
