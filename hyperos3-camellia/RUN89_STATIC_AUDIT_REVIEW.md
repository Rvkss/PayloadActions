# Run 89 — HyperOS 3 / camellia Static Audit Review

Date: 2026-12-12
Branch: hyperos3-camellia-port
Workflow run: 48917497607
Commit: 733c195ddf9f05aadbb599b01b966f40b2245548
Artifact: camellia-rom-extraction-inventory
Artifact ID: 16591334583
Artifact SHA-256: f24b0b2273a50a035f25fe39e11671357518ae61d9d22aa533b51f9a60403631

## Inputs verified by the workflow

- Target: LineageOS 23.2 Android 16 for camellia.
- Target ZIP SHA-256: 01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af
- Donor: HyperOS 3 Android 16, beryl, OS3.0.303.0.WOQINXM.
- Donor fastboot archive MD5: d01576a00fce56df137f5bb6e24a164f
- Donor archive contains beryl-specific boot, dtbo, modem (md1img), preloader, vendor_boot, vbmeta, super and other device images. These are not camellia-compatible and must not be transplanted.

## Run result and inventory

All workflow steps completed successfully, including extraction, parser unit tests, component inventory, source archive inventory, resource-only pack and artifact upload.

- Target files inventoried: 9,082
- Donor files inventoried: 6,518
- Donor-only review items: 6,335
- APK/JAR/overlay/permission XML/native/init-config counts from path inventory:
  - APK: target 112, donor 209; donor-only paths 200; same-path hash differences 8
  - Framework JAR: target 45, donor 75; donor-only paths 70; same-path hash differences 5
  - Overlay: target 47, donor 88; donor-only paths 77; same-path hash differences 11
  - Permission XML: target 115, donor 71; donor-only paths 57; same-path hash differences 4
  - Native library: target 2,347, donor 956; donor-only paths 910; same-path hash differences 46
  - Init/config: target 165, donor 58; donor-only paths 56; same-path hash differences 0

Note: inventory path counts, parsed APK counts and signer-audit counts use different scan scopes. Do not treat them as interchangeable. APK metadata comparison scanned 159 target and 287 donor packages with complete metadata and no parse errors. The signer audit scanned 159 target and 354 donor APK files, verified all signatures cryptographically, but found zero certificate matches among 43 matched package variants.

## Blocking findings

1. **APK signing:** 159/159 target and 354/354 donor APKs verified, but 0 of 43 matched package variants shared the same certificate digest. No donor APK is approved for direct replacement. Certificate mismatch also does not establish platform signature lineage or shared-UID eligibility.
2. **Framework/API coupling:** DEX static audit found 133 donor APKs with Xiaomi/MIUI vendor type references. Donor framework JARs expose many vendor classes absent from the target framework inventory; examples include miui-framework, miui-services, xiaomi-framework, mi-conscrypt, NetworkBoost and miui-cameraopt. This is a major framework dependency gap, not a drop-in APK port.
3. **Native dependencies:** ELF audit inventoried 2,368 target and 2,800 donor shared objects. It flagged 900 donor libraries with dependencies missing from target SONAME inventory, 114 machine/ABI mismatches, and 853 donor device-critical named libraries. This statically blocks wholesale donor native-library copying. DT_NEEDED analysis is not symbol-version or runtime proof.
4. **Permissions:** Permission audit processed 8,306 requests across 354 APKs. It counted 5,782 permission names not defined in the target permission XML inventory; this is a static policy gap signal, not proof all are fatal. Two donor removable-APK XML files failed parsing due to multiple document roots. No permission/privapp policy copy is approved.
5. **Donor hardware stack:** beryl is a different device. Keep all camellia boot/vendor/modem/firmware/DTBO/ODM and device-specific HAL/radio/camera dependencies from the camellia base or a separately validated camellia source. Never flash donor images.

## Resource-only review pack

The review pack contains 739 resources (234,188,788 uncompressed bytes). It explicitly excludes APKs, JARs, native libraries and firmware; it is not a flashable ZIP and proves no compatibility. Treat wallpapers, fonts, sounds and theme assets as review-only until licensing, format, resource references and UI behavior are checked.

## Candidate ranking

311 donor-only APK variants were ranked for manual static review:
- First-wave static review: 5
- Blocked: 62
- Later review: 180
- Optional GApps: 64

The first-wave tier is only a review priority, not approval to install or copy. Every candidate still needs signature, framework/API, permissions, native ABI, resource, SELinux, service and runtime analysis.

## Release gate

The generated policy explicitly sets:
- automatic merge allowed: false
- flashable ZIP allowed: false

No ROM build, installation, boot test, camera test, modem/IMS test, Jio VoLTE test, fingerprint test, Wi-Fi/Bluetooth test or thermal/stability test was performed. Do not flash this project.

## Next engineering work

1. Validate parser scope/count discrepancies and improve APK scan coverage for zero-byte/stub files and duplicate paths.
2. Review the five first-wave APK candidates individually, starting with non-telephony, non-security, non-framework-dependent user-facing apps.
3. Build a per-component dependency graph for overlays and resource assets, including target resource IDs, framework references and package ownership.
4. Separate pure resource assets from framework-bound overlays and privileged apps; only stage a reversible, non-flashable review bundle.
5. Keep telephony, IMS, carrier config, security center, SystemUI, Settings, launcher, camera, vendor and all hardware-facing components blocked until device-specific dependency evidence exists.
6. After static review, design an isolated build/test matrix. No device flash until exact M2103K19I compatibility and recovery/rollback are independently established.

## Conclusion

Run 89 is a successful *read-only inventory and static triage* run, not a compatibility pass. The evidence supports a conservative port strategy: preserve camellia hardware/software foundations, investigate only individually isolated user-facing features, and do not transplant beryl's hardware stack or bulk system components.
