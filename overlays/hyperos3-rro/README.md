# HyperOS-style RRO integration — camellia

Status: **SOURCE REVIEW COMPLETE; APK BUILD BLOCKED pending target overlayability proof.**

The 2026-12-12 source-only review examined the Android 16 LineageOS target revisions:

- `frameworks/base`: `9267ac4a5fd7a2480466c486f956b5c1698b147d`
- `packages/apps/Settings`: `252409ee930c9f002fe63f7abc339cb61897e63a`

The review identified existing camellia RRO modules that can serve as device-tree templates. It did **not** establish an approved overlayable block/policy for the proposed SystemUI and Settings UI resources. Therefore this directory deliberately contains no speculative APK resources or fake overlay manifests.

Next gate before creating Framework/SystemUI/Settings overlay APKs:

1. Verify the exact target package and resource type against the exact LineageOS 23.2 build's compiled resource tables.
2. Verify each target resource is overlayable and the required policy permits the intended partition.
3. Build the RRO with the device tree's Soong overlay conventions.
4. Run idmap2 / overlay-manager checks on a matching Android 16 image.
5. Confirm the overlay does not alter fingerprint side-sensor geometry, cutout, IMS/RIL, telephony or other device-specific resources.

A resource-only RRO can adjust exposed resources; it cannot create a new HyperOS Control Center layout or behavior. That requires a separate SystemUI implementation and compatibility review.
