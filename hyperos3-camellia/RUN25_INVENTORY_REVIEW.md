# Run 25 — HyperOS 3 / camellia inventory review

Date: 2026-12-11
Workflow: https://github.com/Rvkss/PayloadActions/actions/runs/48773579071
Artifact: `camellia-rom-extraction-inventory` (ID `16518590345`)
Artifact SHA-256: `2e59178fb151f3ecf3b58c14d4ee871b2456a7a728a933def6d806fa3c38dedc`

## Source verification
- Target LineageOS 23.2 ZIP SHA-256: `01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af`.
- Donor beryl OS3.0.303.0.WOQINXM fastboot archive MD5: `d01576a00fce56df137f5bb6e24a164f`.
- Run 25 completed successfully. Target payload extraction and donor logical partition extraction completed; APK metadata, component inventory, and comparison reports were generated.

## Extracted component inventory

| Category | Target entries | Donor entries | Donor-only paths | Same-path hash differences |
|---|---:|---:|---:|---:|
| APK | 112 | 209 | 200 | 8 |
| Framework JAR | 45 | 75 | 70 | 5 |
| Overlay APK | 47 | 88 | 77 | 11 |
| Permission XML | 115 | 71 | 57 | 4 |
| Native library | 2,347 | 956 | 910 | 46 |
| Init/config | 165 | 58 | 56 | 0 |

These are path/inventory counts, not proof of compatibility. The target and donor use different partition layouts and the beryl counts must never be used as camellia image-sizing data.

## APK metadata scan status

- 159 target package records; 253 donor package records.
- 0 target hard parse errors and 62 donor hard parse errors.
- 103 target and 39 donor records are partial.
- Both scans are explicitly marked incomplete.
- Only 16 package matches were produced, including duplicate path variants. Metadata comparison does not inspect signing certificates, shared UID, framework API use, privileged permission allowlists, native linker closure, SELinux or runtime behavior.

The parser improvement retained partial `aapt` output instead of discarding it. That is useful triage, but it is not a complete Android 16 APK manifest audit. Next step: use Android 16-capable `aapt2` or an independent binary manifest/resource parser, then re-run and reconcile package identities.

## High-risk finding: telephony / IMS

The donor `com.mediatek.ims` is version 36 / SDK 36; target is version 33 / SDK 33. Their declared permission sets differ. Beryl's IMS is tied to a different chipset, modem/RIL, vendor stack and carrier configuration. **Do not replace camellia's pinned MediaTek IMS package or its India-stock modem/vendor dependencies with the beryl IMS.** Keep the pinned camellia IMS revision and validate Jio VoLTE only on the exact M2103K19I handset.

## Candidate strategy

- Keep beryl boot, init_boot, vendor_boot, vendor, odm, super firmware contents, modem, preloader, lk, tee, scp, md1img, dtbo, vbmeta, kernel, hardware HALs and radio/camera stack out of the camellia port.
- Do not transplant donor framework JARs, telephony JARs, system services, Settings/SystemUI or Control Center based on path presence. The donor-only framework list includes MIUI/HyperOS framework and MediaTek telephony/IMS extensions, which have strong framework and hardware coupling.
- Correctly classified donor overlays are now visible (77 donor-only overlay paths). They remain unapproved until target resource names, overlayable groups, OverlayConfig policy, signatures and device-specific assumptions are checked.
- Start with non-executable visual assets (wallpapers, fonts, sounds, icons, boot animation) and independently testable apps. Do not copy an APK into a privileged partition until signature, SDK, permission, shared-library, native ABI, SELinux and runtime gates pass.

## Current release gate

No ROM source build, modified image, flashable ZIP, flash or M2103K19I/Jio device test has occurred. This workflow is a successful static inventory and triage run only. The next engineering task is to make APK scanning complete, generate an explicit dependency/signature audit, and build a conservative candidate list. India SKU and Jio remain NOT TESTED.