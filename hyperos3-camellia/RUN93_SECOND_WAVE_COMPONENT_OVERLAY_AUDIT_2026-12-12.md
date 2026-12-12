# Run 93 second-wave integration audit — 2026-12-12

Source evidence: verified extraction artifact from workflow run 93. Scope is static analysis of LineageOS 23.2 Android 16/camellia target and HyperOS 3 Android 16/beryl donor. No donor code was installed, copied to a ROM image, or approved for release.

## Workstreams completed in parallel

### A. Overlay decision matrix

- Target overlays: 47.
- Donor overlays: 88.
- Same relative overlay path on both sides: 11.
- Same-path SHA-256 matches: **0/11**.
- Donor-only overlay paths: 77.
- Every overlay APK was bundled for static review; this is not resource/overlayable compatibility proof.

Decisions:

| Overlay family | Examples / target packages | Decision |
|---|---|---|
| Target camellia overlays | Target's 47 existing overlays for Android, SystemUI, Settings, Phone, launcher, Wi-Fi, permission controller and Lineage components | **PRESERVE**. Do not replace with beryl versions. |
| MIUI framework / SystemUI / Settings / launcher | MiuiFrameworkResOverlay, MiuiSystemUIResOverlay, MiuiSettingsResOverlay, MiuiHomeLauncherResOverlay | **REBUILD ONLY AFTER RESOURCE AUDIT**. Their targets exist in the Android tree, but matching package name is not enough; resource IDs, overlayable policy, target SDK, partition, priority and signer need proof. |
| Telephony / carrier / SIM | MiuiTelephonyResOverlay, MiTelephonyExtResOverlay, MiuiCarrierConfigOverlay, MccMncOverlay, H3gCotaResOverlay, VodafoneCotaResOverlay, MiuiStkResOverlay | **BLOCK**. Preserve India stock and camellia carrier policy. H3G/Vodafone overlays are not an India/Jio basis. |
| Bluetooth / Wi-Fi / connectivity | MiuiBtRRODeviceConfigOverlay, AospBluetoothResOverlay, AospWifiResOverlay, WifiSystemResOverlay | **BLOCK DIRECT COPY**. Beryl device-specific settings and target resource differences are unresolved. Rebuild only from camellia/India source evidence. |
| Wallpaper / lockscreen / motion | MIWallpaperOverlay, MiuiBerylInLockscreenOverlay, MiuiBerylInWallpaperOverlay, MiuiCustomizeLockscreenOverlay, MiuiDefaultWallpaperOverlay, MiuiGlobalWallpaperOverlay, MiuiLundunWallpaperOverlay, MiuiPoco*WallpaperOverlay | **ASSET REVIEW ONLY** for image files. Runtime overlay and wallpaper engine are blocked; Beryl-specific overlays are rejected. |
| Google / AOSP platform overlays | GmsConfig*, GooglePermissionController*, GoogleDocumentsUIOverlay, AospFrameworkResOverlay, CaptivePortalLoginFrameworkOverlay | **REVIEW AGAINST TARGET BUILD**. GMS package variant and Android resource configuration differ; no direct donor copy. |
| Navigation / cutout / fonts | GestureLineOverlay, NavigationBarMode*, DisplayCutoutEmulation*, FontNotoSerifSourceOverlay | **REBUILD FROM TARGET CONFIG**. The 5 cutout and navigation variants are display/config-sensitive; font overlay requires glyph, fallback, licensing and rendering validation. |
| Device / regional / test overlays | DevicesOverlay, MiuiThemeManagerGlobalOverlayTest, NotesRoleEnabledOverlay, ElderlyNavigationBarOverlay, NetworkStackOverlay | **HOLD / REJECT AS DONOR BINARY** until target feature, package, signing and policy match are proven. Test-only and device identity overlays are not release candidates. |

A manifest parser emitted some aapt badging warnings for cutout overlays even though xmltree exposed their target package. Treat those entries as parser-limited; do not infer resource validity from the manifest alone.

### B. APK component and exported-surface audit

The five first-wave APK manifests parsed without metadata errors. Static component inventory:

| Package | Activities / aliases | Services | Receivers | Providers | Total components | Exported=true | Exported=true with no component permission |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sound Recorder | 24 | 15 | 17 | 11 | 67 | 37 | 27 |
| Theme Manager | 91 | 25 | 25 | 23 | 164 | 72 | 50 |
| File Explorer | 46 | 26 | 15 | 15 | 102 | 37 | 29 |
| Gallery | 114 | 34 | 39 | 25 | 212 | 106 | 68 |
| WallpaperOS3 | 1 | 8 | 0 | 7 | 16 | 13 | 7 |

These are manifest-declared counts, not a vulnerability verdict: some exported components are intended for system integration or protected by URI grants, role checks, signature checks in code, or other controls not proven by this parser. The result does show that the exported entry points need a component-by-component review before any package can be privileged or shipped.

Additional review gates:
- Do not add broad privileged allowlists to make the packages launch.
- Validate each exported activity/service/receiver/provider, its required permission, authorities, intent filters, process and caller trust boundary.
- Confirm android:exported semantics for all components with intent filters under target SDK 35. Missing parser fields are unresolved, not assumed safe.
- Review Gallery's AI/media/share providers and cloud/sync components separately; do not expose them without their Xiaomi permission and service dependencies.
- WallpaperOS3 exposes wallpaper binding services plus remote controller services/providers; do not add it as a normal standalone app without the MIUI wallpaper framework and policy.

### C. Framework dependency map — candidate blockers confirmed

| Candidate | Missing target framework types | Principal missing provider | Key API families |
|---|---:|---|---|
| Sound Recorder | 9 | miui-framework.jar | MiuiAudioPlaybackRecorder, FeatureParser, Xiaomi account/backup, haptics |
| Theme Manager | 23 | miui-framework.jar | ThemeResources, IconCustomizer, ThemeCompatibility, preloaded-app manager, Mimotion |
| File Explorer | 20 | miui-framework.jar (19) + miuix.jar (1) | Xiaomi Mirror, Mimotion, account, theme/icon customization |
| Gallery | 37 | miui-framework.jar | MiShare AIDL/Binder service interfaces and callbacks |
| WallpaperOS3 | 19 | miui-framework.jar (plus related miuix references) | MiMotion AIDL/Binder, backup, preloaded-app and theme APIs |

The missing classes are not solved by copying a framework JAR alone. The corresponding system services, Binder registration, permission definitions, signing, SELinux domains, init configuration and API version must be matched. No framework JAR transplant is authorized.

### D. Native dependency and ABI findings

- Donor ELF records: 2,800 total (1,908 partition libraries + 892 APK-embedded libraries).
- 900 donor ELF records have at least one dependency name not found in target partitions or the same APK/ABI.
- 114 records have ELF machine mismatches.
- First-wave APK embedded ELF scan: Sound Recorder 9, Theme Manager 12, File Explorer 5, Gallery 25, WallpaperOS3 5.
- Gallery's libvideo_extra_interpolator_mialgo.so references two unresolved names: libmialgo_utils.so and libxmi_slow_motion_mein.so. Their provider, ABI, symbol versions, linker namespace and camera/media coupling must be traced before any use.
- No other first-wave APK embedded ELF in this scan had an unresolved DT_NEEDED name; this does not remove the Java/framework/permission/signature blockers.

No donor native libraries are approved. In particular, preserve camellia's MT6833/kernel 4.14/Mali-G57 MC2 hardware stack; beryl is MT6855/kernel 6.12/PowerVR. Never transplant beryl vendor, modem, firmware, camera, GPU, HAL, boot or kernel components.

### E. India radio / Jio integration track

Existing India-stock evidence is retained:
- Exact MIUI 14 V14.0.6.0.TKSINXM source archive was checksum-verified in the prior India audit.
- The complete 1,280-entry proprietary source list was subsequently resolved by the expanded India audit; regional aliases and eight India-specific MediaTek connectivity firmware hash differences are documented.
- Preserve the India camelliain RSC profile and the eight India stock Bluetooth/MCU/Wi-Fi firmware files.
- ipsec_mon and its init service, modem operator OTA/ATCI files, and ViLTE behavior remain explicit IMS audit points. These must be checked against the exact India stock vendor; do not import donor radio configuration.
- Jio IMS registration, VoLTE incoming/outgoing, SMS over IMS, 5G, dual-SIM and reboot/SIM-swap behavior require physical M2103K19I testing. They are **NOT TESTED**, not passed.

## Build preparation decision

- Keep camellian_gl_defconfig unchanged until compared with the exact India stock kernel config; the regional in_eea name is not proof of an India config.
- The prepared 4 GB Dalvik profile patch points to AOSP's real phone-xhdpi-4096 profile, but is not yet applied to a synced source tree or device-tested.
- Full Android 16 source sync/compile remains blocked by available runner capacity (about 15 GiB RAM / 87 GiB free disk versus project gate of 64 GiB RAM / 400 GiB free fast storage).
- No full source sync, framework integration build, flashable ZIP, or handset test has been completed.

## Release gate

**BLOCKED.** Static audit work is progressing, but donor binaries, overlays, framework JARs and native libraries remain unapproved. A green tooling test proves only that the audit code runs. Do not flash the daily-use phone. The next real build step requires an adequately sized x86_64 Linux build host, a complete pinned source sync, reviewed target-native integrations and the exact-device/Jio validation sequence.
