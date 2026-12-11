# HyperOS 3 first-wave APK permission risk review

Date: 2026-12-11  
Input: refreshed donor APK metadata from the verified Beryl HyperOS 3 Android 16 extraction.

This report refines the "first-wave static review" label. It is not a compatibility approval. Requested permission names alone do not establish their protection level, whether the target defines them, whether a package can be granted them, or whether the app actually exercises the associated feature.

| App | Requested permissions | Xiaomi/MIUI-namespaced permissions | Sensitive permission names requiring definition/grant audit |
|---|---:|---:|---|
| Sound Recorder | 61 | 17 | CAPTURE_AUDIO_OUTPUT, CAPTURE_VOICE_COMMUNICATION_OUTPUT, MODIFY_PHONE_STATE, STATUS_BAR_SERVICE, READ_PRIVILEGED_PHONE_STATE* |
| File Explorer | 76 | 22 | ACCESS_ALL_EXTERNAL_STORAGE, DELETE_PACKAGES, GET_ACCOUNTS_PRIVILEGED, MOUNT_UNMOUNT_FILESYSTEMS, READ_PRIVILEGED_PHONE_STATE, WRITE_SECURE_SETTINGS |
| Theme Manager | 72 | 12 | ACCESS_CACHE_FILESYSTEM, ACCESS_MTP, READ_PRIVILEGED_PHONE_STATE, REBOOT, WRITE_SECURE_SETTINGS |
| Gallery | 85 | 44 | ACCESS_ALL_EXTERNAL_STORAGE, DEVICE_POWER, WRITE_SECURE_SETTINGS |
| Wallpaper OS3 | 53 | 18 | INTERNAL_SYSTEM_WINDOW, MANAGE_APP_TOKENS, READ_FRAME_BUFFER, START_ANY_ACTIVITY, WRITE_SECURE_SETTINGS |

`*` The Sound Recorder metadata contains a whitespace anomaly in one permission string: `android.permission. READ_PRIVILEGED_PHONE_STATE`. Confirm from the raw manifest before using it as an exact permission name.

## Consequences

- Do not install these APKs as ordinary user apps and assume their full feature set will work.
- Do not blindly add every requested permission to a privileged allowlist. Verify each permission's declaration and `protectionLevel` in the Android 16 target framework and provider packages, then inspect the donor's package placement and permission allowlists.
- Signature permissions may require a matching signing certificate; placing an APK in `priv-app` does not make an arbitrary signature permission grantable.
- Xiaomi-namespaced permissions may be undefined on the LineageOS target, or may be declared by donor-only services such as Security Center, MiShare, Xiaomi account/cloud, Voice Assistant, Gallery, Wallpaper or Theme services.
- Some features can be selectively disabled or patched to AOSP APIs, but this requires source/smali-level analysis and runtime validation. It is not safe to delete permission strings without tracing the code paths.

## Review order update

Sound Recorder remains the first app to inspect because its framework missing-type count is the lowest among the five candidates (9). However, it requests audio-capture and phone-state capabilities that may be signature/privileged and its DEX references include `miui/media/MiuiAudioPlaybackRecorder`. Treat it as a **high-permission, framework-dependent app**, not a low-risk transplant.

File Explorer and Theme Manager are next. Their filesystem-management and theme-engine permissions/services are not available by assumption on the target. Gallery and Wallpaper remain later because their framework API and Xiaomi service dependencies are broader.

## Required next evidence

1. Extract raw manifest permission names without parser whitespace artifacts.
2. Inventory permission declarations and protection levels from target framework and provider APK manifests.
3. Compare donor `privapp-permissions*.xml` allowlists and package partition placement.
4. Compare platform/vendor signing certificates and shared UID declarations without copying Xiaomi keys.
5. Map each Xiaomi permission to the declaring provider/service and SELinux domain.
6. Produce per-feature allow/deny decisions and a rollback plan before packaging.

No APK is approved for copy/install by this report. No proprietary signing key or binary is added to the repository.
