# HyperOS-style RRO integration — camellia

## Current verified state

- Existing camellia SystemUIOverlayCamellia and SettingsOverlayCamellia modules are reused; both are already wired in the device product.
- Source patches 0004 and 0005 add narrowly scoped vendor overlayable policies to the exact pinned Android 16 SystemUI and Settings source.
- Source patch 0006 adds visual-only resources to the existing camellia RROs and binds each manifest to its explicit overlayable target name.
- The standalone AAPT2 inputs are under SystemUIOverlayCamellia/ and SettingsOverlayCamellia/.
- Source patch application, target resource names/types, vendor overlay policy membership, existing product wiring and fingerprint geometry all passed in GitHub workflow 48963578678.
- AAPT2 compile/link, zipalign and test-key signing of both RRO APKs passed in the same workflow.

## SystemUI scope

Quick Settings resource-only polish:
- Tile divider and disabled-state colors.
- Tile height, spacing, text size and icon size.
- QS panel corner radius and padding.
- Brightness slider top/bottom spacing.

The original device-tree fingerprint sensor coordinate values remain untouched. This is a visual Quick Settings refinement, not a complete HyperOS Control Center.

## Settings scope

Visual-only changes:
- Pastel category icon background colors.
- Existing homepage/search/card dimensions and rounded-corner values.
- No Settings activities, services, permissions or privileged allowlists are changed.

## Build outputs

- Workflow run: 48963578678 (both jobs passed).
- RRO APK artifact: 16612127243.
- Source validation artifact: 16612092663.
- SystemUI APK SHA-256: 6f029b2ffcd905a5baef39e5fb1f525649e87d83d13b98f4eb8b6229f1b897cd.
- Settings APK SHA-256: 4bb72c6bb314e93c1075d6e3c0f0ce217cdb35bbbdd25a0cc6fe32f0a30c892f.

The APKs are test-key signed, not platform-signed. They are not ordinary user-installable apps; eventual integration is through the existing vendor RRO product modules.

## Important validation boundary

Source validation and AAPT2 packaging passed. idmap2 generation against the final compiled target APKs, OverlayManager activation and on-device UI behavior have NOT been tested. A successful APK build does not prove runtime overlay activation.

Framework android overlays remain separate and are not included in this batch. No framework radius/color overlay is being guessed.

A resource overlay cannot create new Control Center structure, gesture behavior, tile management, animations or Xiaomi services. Those require a separately compiled SystemUI source implementation. Do not replace donor SystemUI.apk, Settings.apk, MiuiHome.apk, Xiaomi framework JARs or beryl hardware partitions.
