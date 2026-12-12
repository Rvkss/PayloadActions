# HyperOS-style Control Center implementation map — 2026-12-12

## Verified Android 16 SystemUI entry points

Pinned target: LineageOS frameworks/base 9267ac4a5fd7a2480466c486f956b5c1698b147d.

- packages/SystemUI/src/com/android/systemui/qs/QSFragmentLegacy.java: inflates R.layout.qs_panel and delegates header/panel lifecycle.
- packages/SystemUI/src/com/android/systemui/qs/QSPanel.java: owns brightness slider placement, tile-layout inflation, media/footer integration, tile columns and panel measurement.
- packages/SystemUI/src/com/android/systemui/qs/QSContainerImpl.java: coordinates the expanded shade header, QS panel, padding, bounds and expansion measurements.
- packages/SystemUI/src/com/android/systemui/qs/QuickStatusBarHeader.java: hosts the collapsed Quick QS panel and header interaction.
- packages/SystemUI/src/com/android/systemui/qs/PagedTileLayout.java: handles pages and tile grid measurement.
- packages/SystemUI/src/com/android/systemui/qs/QSAnimator.java: coordinates collapsed/expanded tile transitions.
- Layout resources include res/layout/qs_panel.xml, quick_status_bar_expanded_header.xml, qs_paged_page.xml and qs_paged_tile_layout.xml.
- A newer panels UI structure also exists under packages/SystemUI/src/com/android/systemui/qs/panels/; the active path must be established from the pinned build's feature-flag configuration before changing UI behavior.

## Recommended implementation boundary

Phase 1 (this batch): existing device RROs change only exposed visual resources. They do not change the shade's hierarchy or add features.

Phase 2 (separate source patch): modify the active QS panel/layout implementation while retaining the platform's QSHost, QSTile APIs, tile-service lifecycle, brightness controller, media controls, privacy indicators, footer actions, shade gestures and notification-shade coordination. Prefer a new layout/renderer behind an explicit feature flag with stock fallback rather than replacing the whole SystemUI package.

Phase 3: build SystemUI and dependent tests from the pinned Android 16 source; run resource, unit and SystemUI tests; verify boot, shade expansion/collapse, tile add/remove, tile detail dialogs, brightness, Wi-Fi/mobile network dialogs, media, screen recording, privacy chips, rotation, accessibility and low-memory behavior.

## Device-specific release gates

- Preserve the existing side-fingerprint sensor coordinate resources in the camellia SystemUI overlay.
- Do not change cutout/status-bar geometry, telephony/IMS/RIL resources, carrier configuration, modem or vendor partitions.
- Verify Jio 5G/VoLTE, SIM dialogs, emergency calling, Wi-Fi/Bluetooth, camera, audio and sensors on M2103K19I.
- Do not flash the phone until a complete Android 16 build and all compatibility gates are reviewed.

## Current limitation

The current batch produces only a HyperOS-inspired QS visual treatment. A genuinely different full-screen HyperOS Control Center requires the separate SystemUI source implementation above; it cannot be achieved by RRO alone.
