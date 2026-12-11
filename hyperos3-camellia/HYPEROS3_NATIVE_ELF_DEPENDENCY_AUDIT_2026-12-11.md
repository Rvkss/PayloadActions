# Native ELF dependency audit — HyperOS 3 Beryl donor vs camellia Android 16

Date: 2026-12-11  
Artifact: extraction run 48788968194  
Tool: `tools/elf_native_dependency_audit.py` using GNU `readelf`

## Results

- Target extracted ROM: 2,356 ELF shared objects, 1,656 unique SONAMEs.
- Beryl HyperOS 3 donor: 1,908 ELF shared-object records, 582 unique SONAMEs.
- ELF header and dynamic-section parsing errors: 0 on both sides.
- 879 donor library records reference at least one dependency name not found in the extracted target partition files.
- 275 distinct dependency names are unresolved by that path-based target inventory.
- 94 donor library records have at least one dependency whose only extracted target provider has a different ELF machine; these correspond to 47 unique donor SONAMEs.
- 790 donor library records have names/paths matching the hardware-critical keyword filter (camera, audio, radio, IMS, MTK, graphics, sensors, power, etc.). This is a triage flag, not a semantic classifier.

The donor image contains many repeated system/system_ext library paths, so record counts are not unique library counts. Do not add these totals together as if every row were a distinct implementation.

## High-signal findings

The donor has a substantial HyperOS-private Rust shared-library family that is not found in the extracted target partition set. Frequent unresolved names include:
- `libhyper_os_sys.dylib.so` (162 references)
- `libhyper_os_aidl.dylib.so` (148)
- `libhyper_os_app_private.dylib.so` (102)
- `libhyper_os_foundation_private.dylib.so` (78)
- `libhyper_os_service_manager.dylib.so` (74)
- `libhyper_os_core_system_private.dylib.so` (70)
- `libhyper_os_core_data_private.dylib.so` (64)
- `libhyper_os_bundle_private.dylib.so` (54)

There are also MTK/vendor-specific dependencies such as `libmvpu_config.mtk.so`, `libgralloc_extra_sys.so`, APU/codec libraries and newer graphics AIDL interfaces. These are especially unsafe to borrow from Beryl because its SoC is MT6855, while camellia is MT6833.

The 47 unique SONAMEs with 32-bit dependency machine mismatches need individual review. Several involve SurfaceFlinger, camera, audio policy and MediaTek telephony libraries; do not attempt to replace camellia's platform or vendor implementations with these donor builds.

## Important caveats

"Missing" means not found by filename/SONAME in the extracted target dynamic partitions. The target's APEX packages were not unpacked recursively for this audit, so some platform libraries (for example ART/nativehelper-related libraries) may be supplied from APEX at runtime and can appear falsely missing. The tool also does not resolve linker namespaces, VNDK versions, symbol versions, relocations, JNI, or runtime service dependencies.

The machine-mismatch count compares a donor library's ELF machine to the extracted target provider for each needed name. It is a useful ABI warning, not proof of load failure without namespace and ABI context.

## Decision

- Do not transplant donor native libraries as a bulk operation.
- Do not transplant Beryl camera, audio, radio, IMS, graphics, display, sensor, power or MTK hardware libraries.
- Any app-specific native library candidate must be traced to its exact app, SONAME, architecture, needed libraries, target APEX/VNDK provider, JNI caller and permission/SELinux requirements.
- Continue to keep the camellia kernel, vendor, firmware, modem, DTBO and hardware HAL stack device-native.
- No library is approved for copying or installation by this report; no flashable ZIP is authorized.
