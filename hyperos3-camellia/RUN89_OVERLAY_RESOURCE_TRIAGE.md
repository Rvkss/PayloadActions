# Run 89 — Overlay and non-executable resource triage

Date: 2026-12-12
Source: Run 89 artifact 16591334583
Branch: hyperos3-camellia-port
Mode: path/hash/resource taxonomy only; overlay APK manifests and resource tables were not decoded in this pass.

## Overlay comparison

- Target overlay paths: 47
- Donor overlay paths: 88
- Donor-only overlay paths: 77
- Same relative path in both ROMs: 11
- Same-path exact SHA-256 matches: 0
- Same-path hash differences: 11

Therefore, even the 11 overlays whose filenames/relative paths appear in both trees are different binaries. None is an exact reusable overlay. Filename similarity is not a compatibility signal.

### Donor-only overlay triage

- 35 MIUI/beryl/telephony/security/theme/launcher-oriented overlays: includes MiuiBerylIn*, MiuiFramework*, MiuiSystemUIResOverlay, MiuiTelephony*, MiuiCarrierConfigOverlay, MiuiSecurityCoreOverlay, MiuiHomeLauncherResOverlay and MiuiStkResOverlay. Block: donor framework, beryl device, telephony, carrier, security and MIUI service dependencies.
- 38 AOSP/GMS/device-configuration overlays: includes AospFrameworkResOverlay, AospFrameworkTelephonyResOverlay, AospWifiResOverlay, DevicesOverlay (20.5 MB), GMS overlays, Google permission/settings overlays, SettingsRroDeviceTypeOverlay (6.0 MB), CircleToSearchOverlay and Wi-Fi mainline overlays. Review only if target package names, target resource IDs, overlayable policy, target SDK, partition, signing and device values are proven to match. No copying approved.
- 3 carrier/country customization overlays: H3gCotaResOverlay, MccMncOverlay, VodafoneCotaResOverlay. Block due to carrier/region-specific behavior.
- 1 additional overlay: SettingsProviderCustResOverlay. Hold pending manifest/resource-table inspection.

### Common-path overlays

All 11 common relative paths have different SHA-256 hashes: the five display-cutout emulation overlays, FontNotoSerifSourceOverlay, 3-button navigation, gestural navigation, NetworkStackOverlay, NotesRoleEnabledOverlay and TransparentNavigationBarOverlay. These must be treated as separate builds. The target already has its own camellia-specific CarrierConfigOverlayCamellia, TelephonyOverlayCamellia, WifiOverlayCamellia, SystemUIOverlayCamellia, SettingsOverlayCamellia and FrameworksResOverlayCamellia; preserve those target device overlays.

## Non-executable resource pack taxonomy

The bounded review pack has 739 files / 234,188,788 uncompressed bytes:
- 58 fonts (.ttf/.otf), approx 87.0 MB
- 264 audio files (.ogg/.mp3), approx 33.3 MB
- 222 icon/theme assets, approx 6.3 MB
- 87 wallpaper-related files, approx 84.8 MB
- 65 precust theme preview assets, approx 13.6 MB
- Remaining images include other theme previews and support artwork.

These categories overlap by path (for example, preview art is also image content); counts should not be summed as mutually exclusive categories. The extension counts are 290 PNG, 127 JPG, 58 font files and 264 audio files.

### Asset decisions

- Wallpapers and static preview artwork are the lowest technical-risk candidates, but still require source/licensing review, resolution/format checks, metadata review and manual visual QA. No extracted image is approved for redistribution or system integration by this report.
- Fonts are not just cosmetic files: font family metadata, fallback ordering, language coverage, glyph shaping, weight axes, licensing and framework font configuration must be checked. MiSans/other Xiaomi font files remain review-only; no system font replacement approved.
- Audio assets require codec, sample-rate, duration, loudness and filename/resource reference checks. No audio file replacement approved.
- Icon/theme assets under miui_mod_icons depend on MIUI theme naming, icon masks, dynamic icon conventions and app package names. They are not drop-in launcher resources.
- precust_theme preview assets are previews, not proof that the corresponding theme package or framework resources are present.

## Next gates

1. Add aapt2 manifest/resource-table inspection for all 88 donor overlays and all 47 target overlays.
2. Record each overlay's package name, targetPackage, targetName, isStatic, priority, category, resources, overlayable policy, certificate and partition.
3. Compare resource IDs and configuration qualifiers against the exact target APK/JAR resource tables.
4. Explicitly block beryl/device, telephony, carrier, security and MIUI framework overlays.
5. Keep asset files in a quarantined review pack only; do not copy fonts/audio/icons into the target image until configuration and licensing are established.

## Release status

Automatic merge remains disabled. No overlay APK, font, sound, wallpaper or theme file has been installed or integrated. No build/flash/device test has occurred. The flashable ZIP gate remains closed.
