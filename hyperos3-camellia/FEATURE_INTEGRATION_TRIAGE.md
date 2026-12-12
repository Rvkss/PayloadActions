# HyperOS 3 camellia — Feature integration triage after Run 89

Date: 2026-12-12
Scope: Static evidence from Run 89 only. This is a prioritization report, not runtime compatibility approval.

## Recommended order

| Priority | Feature/component family | Evidence | Decision |
|---|---|---|---|
| 1 | Standalone wallpaper image files | Resource-only review pack contains 739 files / 234,188,788 bytes; wallpaper-related subset was separately inventoried. Images do not require donor executable code merely to preview. | **REVIEW FIRST** — inspect dimensions, formats, duplicates, licensing/source and Android wallpaper handling; do not copy until provenance and user-facing QA are recorded. |
| 2 | Static theme preview images | Resource-only assets include preview artwork; technically separate from theme engine code. | **REVIEW** — image-only preview/visual use can be evaluated, but not a theme package or dynamic theme behavior. |
| 3 | Fonts | 58 font assets (~87 MB) in taxonomy; font configuration, licensing and rendering fallback need review. | **HOLD** — no system font replacement before license, glyph coverage, fallback and memory tests. |
| 4 | Audio/ringtones | 264 audio assets (~33.3 MB); file format and licensing/source still need validation. | **HOLD** — no system sound replacement until format, volume normalization, attribution and user-selectable packaging are checked. |
| 5 | MIUI icons/theme assets | 222 icons/theme assets (~6.3 MB); rely on theme/icon resource mapping and Xiaomi theme services. | **HOLD** — do not assume PNG/SVG assets alone reproduce MIUI icon theming. |
| 6 | HyperOS APKs | 5 first-wave candidates still show Xiaomi/MIUI framework/API and privileged dependency blockers; 62 blocked-tier, 180 later-review and 64 optional-GApps variants in static ranking. | **BLOCKED** — no APK is approved for direct installation/replacement. Prefer target-native reimplementation of isolated UI behavior. |
| 7 | SystemUI / framework / settings overlays | 77 donor-only overlays; all 11 common relative paths differ by SHA-256. Target has camellia-specific telephony, Wi-Fi, carrier, SystemUI, Settings and framework overlays. | **BLOCKED pending manifest/resource/policy review** — preserve target overlays and hardware configuration. |
| 8 | Native libraries and device services | Run 89 reports missing target dependencies, machine/ABI mismatches and many device-critical named libraries. | **PROHIBITED for cross-device transplant** — preserve camellia hardware stack. |

## First-wave APKs: all remain blocked

| Package | Donor app | Static blockers / concern |
|---|---|---|
| `com.android.soundrecorder` | MIUI Sound Recorder | 61 requested permissions; Xiaomi/MIUI API references; audio capture and privileged capabilities |
| `com.android.thememanager` | MIUI Theme Manager | 72 requested permissions; theme engine/service dependencies and privileged capabilities |
| `com.mi.android.globalFileexplorer` | MIUI File Explorer | 76 requested permissions; Xiaomi APIs and embedded native/Java dependencies |
| `com.miui.gallery` | MIUI Gallery | 85 requested permissions; Xiaomi framework, media and privileged dependencies |
| `com.miui.miwallpaper` | HyperOS Wallpaper | 53 requested permissions; Mimotion/theme service APIs; not equivalent to standalone wallpaper image files |

These permission counts are requests found by static metadata parsing, not proof that every permission is granted or required at runtime. The signer audit found no matching certificate digests among the matched target/donor variants; no donor APK was approved for replacement. See the Run 89 static audit and first-wave APK review reports for limitations and per-package evidence.

## Parallel tasks to shorten the critical path

1. **Overlay track:** finish Run 93's corrected overlay command; parse manifest metadata and map target packages/resources/overlayable policies. Do not approve by package name alone.
2. **APK track:** reconcile APK path inventories (112/209 path inventory vs 159/287 metadata and 159/354 signer scopes) using a canonical non-empty APK path/hash manifest; then prioritize only isolated user-facing candidates.
3. **Framework track:** map missing Xiaomi classes to provider JARs and classify which donor apps depend on absent services; no wholesale framework transplant.
4. **Native track:** produce a hard blocklist of beryl hardware components and a camellia-preservation checklist; resolve ABI/provider evidence without copying donor binaries.
5. **Asset track:** start with image-only wallpaper/preview metadata, then fonts/audio only after licensing and platform integration review.
6. **Device/release track:** prepare the exact M2103K19I/Jio test record and build gates in parallel; actual PASS results require the physical phone and SIM.

## Current release decision

- Automatic donor copy/merge: **DISABLED**
- Flashable ZIP: **NOT AUTHORIZED**
- Physical device test: **NOT RUN**
- Boot/VoLTE/5G/camera compatibility: **NOT PROVEN**

Run 89 static results and successful automation steps are evidence for triage only; they are not proof of runtime compatibility.
