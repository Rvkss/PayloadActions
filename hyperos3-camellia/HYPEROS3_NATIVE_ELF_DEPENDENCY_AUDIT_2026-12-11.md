# Native ELF dependency audit — HyperOS 3 Beryl donor vs camellia Android 16

Date: 2026-12-11  
Latest artifact: extraction run 48790898883 (commit e2c396dc857e407b11d79252717550108404939e)  
Tool: `tools/elf_native_dependency_audit.py` using GNU `readelf`

## Latest results (partition + APK embedded libraries)

- Target: 2,368 ELF shared-object records: 2,356 partition files and 12 APK-embedded libraries; 1,667 unique SONAMEs.
- Beryl donor: 2,800 ELF records: 1,908 partition files and 892 APK-embedded libraries; 1,077 unique SONAMEs.
- Donor parser errors: 8. Three are zero-byte/non-ZIP APK stubs (Calendar, messaging, Contacts); four are placeholder/non-ELF WebView/Chrome APK entries; one is a non-ELF updater JNI payload.
- 900 donor library records have at least one dependency name not resolved by the extracted target partitions or (for APK-private libraries) the same APK and ABI.
- 114 donor library records have at least one dependency with a target provider of a different ELF machine.
- 853 donor records are flagged by hardware-critical name/path keywords. This is only a triage filter, not a semantic classifier.
- No automated copy or flashable ZIP is authorized.

Counts are records, not unique implementations. Duplicate paths across partitions and APKs mean they must not be summed as unique binaries.

## APK-embedded native library findings

The scanner inventories `lib/<abi>/*.so` entries inside APKs and scopes private dependency resolution to the same APK and same ABI. This prevents a 32-bit private library or another application's private library from falsely satisfying a dependency.

The five first-wave review apps show:
- Sound Recorder: 9 embedded native libraries; no unresolved `DT_NEEDED` names in this static scan.
- Theme Manager: 12; no unresolved names.
- File Explorer: 5; no unresolved names.
- Gallery: 25; one library has two unresolved names: `libmialgo_utils.so` and `libxmi_slow_motion_mein.so`.
- WallpaperOS3: 5; no unresolved names.

Provider trace for Gallery/camera: the donor inventory does not contain exact `libmialgo_utils.so` or `libxmi_slow_motion_mein.so` providers. It contains differently named `libmialgo_utils_extraphoto.so` and `libmialgo_utils_mtk.so` inside the separate MiuiExtraPhoto APK; these are not interchangeable aliases. Camera also has unresolved `libcdsprpc.so` and `libmialgo_ai_vision.so` edges in a saliency library, while `libmialgo_ai_vision.so` appears only in MiuiExtraPhoto. Treat these as donor algorithm/hardware dependency blockers, not missing files to copy. No Beryl camera/AI library should be added to camellia.

"No unresolved names" is not approval: it only means the scanner found names in the same APK/ABI or target partition inventory. It does not validate symbols, linker namespaces, signatures, JNI behavior, framework APIs, services, permissions or SELinux. Gallery's two unresolved dependencies need provider tracing; do not source them from Beryl hardware partitions.

## Framework/API blockers found in the same extraction

The DEX audit scanned 146 donor framework JARs and 45 target framework JARs. It found 133 donor APKs referencing Xiaomi/MIUI types. For the five first-wave apps, donor framework references absent from target framework JARs are:

| App | Missing framework classes |
|---|---:|
| Sound Recorder | 9 |
| Theme Manager | 23 |
| File Explorer | 20 |
| Gallery | 37 |
| WallpaperOS3 | 19 |

Examples identify actual dependency families: Sound Recorder needs `MiuiAudioPlaybackRecorder`, `FeatureParser`, and Xiaomi backup/account classes; Theme Manager needs theme resource/customization APIs and preloaded-app manager; File Explorer needs Xiaomi mirror APIs and theme/account classes; Gallery needs MiShare binder interfaces; WallpaperOS3 needs MiMotion binder interfaces and theme/backup APIs. The target does not supply these classes in its scanned framework JAR set. Adding an APK alone cannot satisfy these references.

The provider-JAR mapping points many missing classes to donor `miui-framework.jar`, `miui-services.jar`, `xiaomi-framework.jar`, and `miuix.jar`. This is a dependency map, not permission to transplant those JARs: they are coupled to matching services, binder interfaces, framework internals, permission definitions and SELinux policy. A safe next step is class-by-class API/provider and service mapping, not wholesale framework copying.

## Earlier partition-only result superseded

The earlier run 48788968194 scanned only partition `.so` files (2,356 target / 1,908 donor) and reported 879 missing-dependency records and 94 machine-mismatch records. The latest run includes APK-embedded native libraries and reports 900 / 114 respectively. Use the latest totals above; do not mix totals from the two runs.

## Important caveats

- "Missing" means not found by SONAME/filename in extracted target dynamic partitions, plus the same APK and ABI for APK-private libraries. APEX contents are not recursively unpacked, so some platform dependencies may be supplied by APEX and appear missing.
- The scan does not resolve linker namespaces, VNDK versions, symbol names/versions, relocations, JNI loading, runtime services, partition API levels, or SELinux access.
- ELF machine comparison is a static architecture warning, not proof of load failure.
- APKs with zero-byte placeholder payloads and placeholder `.so` entries are reported as parser errors rather than treated as valid binaries.

## Decision

- Do not transplant donor native libraries as a bulk operation.
- Do not transplant Beryl camera, audio, radio, IMS, graphics, display, sensor, power or MTK hardware libraries. Beryl is MT6855; camellia is MT6833.
- Any app-specific native library candidate must be traced to its exact APK, SONAME, architecture, target APEX/VNDK provider, JNI caller and permission/SELinux requirements.
- Keep camellia kernel, vendor, firmware, modem, DTBO and hardware HAL stack device-native.
- No library is approved for copying or installation by this report; no flashable ZIP is authorized.
