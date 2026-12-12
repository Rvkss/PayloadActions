# Run 42 — Focused first-wave HyperOS APK dependency triage
Date: 2026-12-12
Target: Redmi Note 10T 5G India M2103K19I / camellia
Source dataset: existing Run 93 corrected extraction artifact 16593696211
Dataset ZIP SHA-256: 6c33e2dc07db9e9da0e76aba8d9693d737efeaab9b13abd4860fb880d0f33e78
No extraction or source sync was repeated for this review.

## Scope
Reused the existing static DEX API dependency, APK package, signer, permission and ELF inventories. Reviewed the five first-wave donor apps already in the review queue.

## Candidate matrix

| App / package | Donor APK SHA-256 | Min SDK / target SDK | Xiaomi framework classes missing from target | Embedded ARM64 .so | Missing ELF DT_NEEDED dependencies |
|---|---|---:|---:|---:|---:|
| Sound Recorder / com.android.soundrecorder | 37dec95fb898770bc1322669f234a92186ce7911f391fb784308f16877beff1c | 33 / 35 | 9 | 9 | 0 |
| Theme Manager / com.android.thememanager | f830ec141c3a4ab8796dd0ba8b460696d8d387d2fdab8489402673331a9a8abd | 27 / 36 | 23 | 12 | 0 |
| File Explorer / com.mi.android.globalFileexplorer | 4f020088c40cdd4fb1c36e63d087a04aae059c94066ae07c2f2b5fb4f08465df | 26 / 35 | 20 | 5 | 0 |
| Gallery / com.miui.gallery | APK >64 MiB; SHA skipped by inventory policy | 31 / 35 | 37 | 25 | 2 |
| WallpaperOS3 / com.miui.miwallpaper | 4c696758cfd12aae79b0e416ec0eb291ddbc16dc40a32611a32368425b9228ee | 33 / 37 | 19 | 5 | 0 |

## Findings
- All five package names are in the donor-only package set; there is no same-package target APK variant to treat as a drop-in replacement.
- The static DEX audit records 133 donor APKs with Xiaomi/MIUI type references. It reports 7,215 donor framework vendor-class definitions overall. The five candidates have the missing target-framework class counts shown above.
- The missing references are primarily supplied on the donor side by Xiaomi framework JAR families such as miui-framework.jar; File Explorer and WallpaperOS3 also reference miuix.jar classes. These framework JARs are not part of the LineageOS target framework set. Do not transplant the donor framework JARs wholesale.
- Gallery's embedded libvideo_extra_interpolator_mialgo.so has two unresolved target dependencies: libmialgo_utils.so and libxmi_slow_motion_mein.so. Both remain blocked; no donor native library is approved.
- The other four APKs show no missing direct DT_NEEDED dependency in this static scan. This does not prove symbol-version, linker-namespace, JNI, API or runtime compatibility.
- The signer audit found 43 overlapping package variants and zero certificate matches. These five candidates are donor-only packages, so that 43-pair comparison is not a direct signer comparison for them. The donor certificates are recorded, but target signing/privileged identity cannot be assumed.
- The permission audit produced 5,782 permission names without a target definition and has parser/coverage limitations. Treat that count as a noisy review signal, not as proof that all those permissions are truly undefined. A package-by-package manifest/permission and target policy review remains required.
- All five remain HOLD_APK_DEPENDENCY_SIGNATURE_AND_API_REVIEW; automatic copy and flashable ZIP remain disallowed.

## Practical triage decision
1. Do not copy any of the five APKs yet.
2. Keep Gallery lowest priority because it has the largest missing Xiaomi API set and two unresolved native libraries.
3. Theme Manager and File Explorer remain blocked on 23 and 20 missing framework classes respectively.
4. Sound Recorder is the smallest API gap (9 classes) and its embedded native libraries have no direct DT_NEEDED gaps in this scan, but it still requires exact class/provider, permission, signing and runtime analysis.
5. WallpaperOS3 has 19 missing framework classes, including Xiaomi motion-service APIs and miuix references. Do not import its framework dependencies.
6. Prefer static wallpaper/media resources as the first low-coupling feature candidate, subject to licensing, format, metadata and resource QA.

## Status
This is a focused static triage based entirely on the existing Run 93 artifact. No APK, JAR, library, overlay or resource was copied. No component is approved for ROM integration. No build, ZIP, flash or device test was performed.
