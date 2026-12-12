# HyperOS-style RRO integration — camellia

## Current state

- Existing camellia SystemUIOverlayCamellia and SettingsOverlayCamellia modules are reused; they are already wired in the device product.
- Source patches 0004 and 0005 add narrowly scoped vendor overlayable policies to the Android 16 SystemUI and Settings resource trees.
- Source patch 0006 adds visual-only resources to the existing camellia RROs and binds each manifest to its explicit overlayable target name.
- The matching source files under this directory are the standalone AAPT2 packaging inputs.
- GitHub Actions has successfully compiled and test-key-signed both RRO APKs using AAPT2, zipalign and apksigner.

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

## Important validation boundary

AAPT2 compile/link, zipalign and test-key signing have passed. Source-level validation must still confirm patch application and that every resource name/type is present in the exact pinned target source.

The generated APKs are not yet proven by idmap2, OverlayManager activation or on-device UI testing. A successful APK build does not prove runtime overlay activation. They are not ordinary user-installable apps; eventual integration is through the existing vendor RRO product modules.

Framework android overlays remain separate and are not included in this batch. No framework radius/color overlay is being guessed.

A resource overlay cannot create new Control Center structure, gesture behavior, tile management, animations or Xiaomi services. Those require a separately compiled SystemUI source implementation. Do not replace donor SystemUI.apk, Settings.apk, MiuiHome.apk, Xiaomi framework JARs or beryl hardware partitions.
