# Android 16 SystemUI / Settings RRO source review — 2026-12-12

Target: Redmi Note 10T 5G India (M2103K19I / camellia / MT6833).
Base: LineageOS 23.2 / Android 16.
Source review workflow: run 48935465974, successful; artifact 16600067509.
Pinned source revisions:
- device tree: `b66891910372565684035903164a1aadb916cd69`
- `frameworks/base`: `9267ac4a5fd7a2480466c486f956b5c1698b147d`
- `packages/apps/Settings`: `252409ee930c9f002fe63f7abc339cb61897e63a`

## Existing camellia RRO structure

The device tree already builds static vendor RRO modules for both target packages:
- `SystemUIOverlayCamellia` → `com.android.systemui`
- `SettingsOverlayCamellia` → `com.android.settings`

Both modules use `runtime_resource_overlay { vendor: true }`; their manifests mark the overlays static at priority 100. The device product sets `PRODUCT_ENFORCE_RRO_TARGETS := *` and includes both modules in `PRODUCT_PACKAGES`.

Existing overlay resource values were checked against the exact pinned Android 16 target source:

| Overlay module | Resource | Existing camellia value | Target default |
|---|---|---:|---:|
| SystemUI | `config_vibrateOnIconAnimation` | `true` | `false` |
| SystemUI | `status_bar_padding_start` | `3px` | `4dp` |
| SystemUI | `status_bar_padding_end` | `3px` | `4dp` |
| SystemUI | `status_bar_padding_top` | `18px` | `0dp` |
| SystemUI | `rounded_corner_content_padding` | `50px` | Android framework resource reference |
| SystemUI | `physical_fingerprint_sensor_center_screen_location_x` | `1080px` | `@null` (horizontal center fallback) |
| SystemUI | `physical_fingerprint_sensor_center_screen_location_y` | `955px` | `610px` |
| Settings | `config_show_smooth_display` | `true` | `false` |

All eight resource names exist with matching types in the exact pinned SystemUI/Settings source. This confirms the current overlay references are not misspelled or stale resource IDs. It does not prove the RRO compiles, receives an idmap, is enabled at runtime, or has the desired visual result.

## Overlayability finding

The exact pinned `packages/SystemUI/res/values` directory contains `config.xml`, `dimens.xml`, Lineage and shade value files, but no `overlayable.xml`. The exact pinned Settings `res/values` directory likewise has config/dimens/Lineage files and no `overlayable.xml`.

Do not infer from this alone that arbitrary new overlays will be accepted. The final overlay decision must be made against Android 16's actual overlay enforcement/idmap configuration and the built target APK resource table. The successful source review was not a build or idmap test.

## Device-specific caution

The existing SystemUI overlay sets physical fingerprint coordinates to (1080px, 955px). The target source consumes these values in `AuthController.updateFingerprintLocation()` for the physical fingerprint location fallback when no UDFPS location is available. Keep the current camellia coordinates unchanged unless a display-orientation and side-sensor geometry check proves they need adjustment. Do not copy donor/beryl coordinates.

## Integration decision

- Keep the current camellia SystemUI and Settings packages as the base.
- Do not replace either APK with HyperOS donor SystemUI/Settings; prior signer/API audit keeps both blocked.
- Any HyperOS-inspired visual change should be a small source-built camellia RRO, using only exact Android 16 resource names/types and preserving the existing device-specific status bar, fingerprint and display geometry.
- Prioritize visual resources (colors, dimensions, icons/drawables) only after their donor-to-target resource mapping and licensing are documented.
- Do not add service, Binder, permission, framework or privileged behavior through an RRO.
- Required next validation: build the two overlay modules in the full Android 16 tree; inspect target and overlay APK resource tables with `aapt2 dump overlayable` / `aapt2 dump resources`; generate and validate idmap2 under the actual product overlay policy; then inspect enabled overlays on an expendable M2103K19I.

## Build and safety state

- UI source sync and static resource-name checks: PASS.
- Overlay compilation/idmap/runtime: NOT DONE.
- Full Android 16 source sync and ROM build: NOT DONE.
- HyperOS donor APK/JAR/native transplant: NOT APPROVED.
- Jio IMS/VoLTE/5G and handset runtime: NOT TESTED.
- No flashable ZIP is available and no flash to the daily handset is authorized.
