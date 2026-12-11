# HyperOS 3 framework dependency and service mapping — static pass

Date: 2026-12-11
Source: extraction artifact from workflow run 48790898883, miui-api-dependency-audit.json.
Mode: static DEX class-reference comparison; not runtime compatibility approval.

## Summary

- Target framework JARs scanned: 45; donor framework JARs scanned: 146.
- Target framework class definitions counted: 61,039; donor framework class definitions counted: 29,196.
- Donor APKs with Xiaomi/MIUI type references: 133.
- Provider paths are donor-side JAR ownership evidence. They do not establish that the JAR can be transplanted safely or that its services exist in the target.
- This report distinguishes framework class providers from runtime Binder/service providers. The latter require service registration, init, permissions, SELinux, VINTF and runtime validation.

## First-wave and core UI class mapping

| Package / component | Missing classes | Donor provider JARs (class counts) | Static decision |
|---|---:|---|---|
| com.android.settings (Settings.apk) | 90 | miui-framework.jar (77), miuix.jar (1), security-device-credential-sdk.jar (12) | BLOCK: core framework/service coupling |
| com.android.systemui (MiuiSystemUI.apk) | 80 | miui-framework.jar (80), miuix.jar (8) | BLOCK: core framework/service coupling |
| com.mi.android.globallauncher (MiLauncherGlobal.apk) | 53 | NetworkBoost.jar (1), com.xiaomi.NetworkBoost.jar (2), miui-framework.jar (51), miui-services.jar (1) | BLOCK: core framework/service coupling |
| miui.systemui.plugin (MIUISystemUIPlugin.apk) | 37 | miui-framework.jar (27), miuix.jar (10) | BLOCK: core framework/service coupling |
| com.android.camera (MiuiCamera.apk) | 126 | miui-framework.jar (125), miuix.jar (1) | BLOCK: core framework/service coupling |
| com.miui.securitycenter (MIUISecurityCenterGlobal.apk) | 97 | NetworkBoost.jar (4), com.xiaomi.slalib.jar (4), miui-framework.jar (84), miui-services.jar (4), miui-telephony-common.jar (3), miuix.jar (1), security-device-credential-sdk.jar (5) | BLOCK: core framework/service coupling |
| com.android.thememanager | 23 | miui-framework.jar (23) | REVIEW ONLY: missing API/service dependencies |
| com.miui.gallery | 37 | miui-framework.jar (37) | REVIEW ONLY: missing API/service dependencies |
| com.mi.android.globalFileexplorer | 20 | miui-framework.jar (19), miuix.jar (1) | REVIEW ONLY: missing API/service dependencies |
| com.miui.miwallpaper | 19 | miui-framework.jar (19), miuix.jar (8) | REVIEW ONLY: missing API/service dependencies |
| com.android.soundrecorder | 9 | miui-framework.jar (9) | REVIEW ONLY: missing API/service dependencies |
| com.xiaomi.cameramind | 7 | miui-cameraopt.jar (5), miui-framework.jar (2) | REVIEW ONLY: missing API/service dependencies |

Provider counts are class-owner summaries and can overlap; they are not additional missing-class totals. Duplicate copies under system and system_ext must not be summed.

## Class families and likely service boundaries

These groups are inferred from exact missing class/package names and Binder interface names in donor APK DEX references. They are useful for tracing, but they are not proof that a named service is registered or that the corresponding target hardware supports it.

### Settings (90 missing classes)

Main provider: miui-framework.jar (77 classes), plus security-device-credential-sdk.jar (12) and miuix.jar (1). Important groups:
- android.miui.AppOpsUtils: Xiaomi AppOps extension; depends on matching AppOps implementation and permission semantics.
- com.xiaomi.mirror.*: PC/mirroring manager and callbacks; requires matching mirror service and display/input integration.
- com.xiaomi.security.devicecredential.*: remote device-credential Binder API; requires matching credential provider/service and signature permissions.
- com.miui.darkmode.*, com.miui.tof.gesture.*, com.miui.enterprise.*: vendor settings screens/features; target may not implement the associated service or hardware.

### SystemUI (80 missing classes) and plugin (37)

Main provider: miui-framework.jar; plugin also depends on miuix.jar. References include com.miui.analytics.ITrackBinder, com.miui.misight.*, com.miui.mpam.*, com.xiaomi.aon.*, com.xiaomi.joyose.*, com.xiaomi.mimotion.*, miui.hardware.input.*, miui.content.res.* and blur SDK classes. These span analytics, attention/always-on sensing, game/performance service, theme resources, input and blur composition. Some require device capabilities and proprietary system services absent from a generic Lineage base. A launcher/SystemUI APK swap alone cannot supply these.

### HyperOS launcher (53 missing classes)

Main provider: miui-framework.jar (51), plus NetworkBoost-related JARs (2). References include miui.app.ToggleManager, backup/preloaded-app APIs, miui.content.res.* theme/icon customization, com.xiaomi.mirror.*, com.xiaomi.NetworkBoost.* and com.xiaomi.mimotion.*. It is coupled to framework UI, theme manager, mirror, backup and network/performance services.

### Camera (126 missing classes)

Main provider: miui-framework.jar (125), miuix.jar (1). All 126 references in the donor camera APK are absent from the target framework JAR inventory. The set includes com.xiaomi.camera.imagecodec.* (image pool, reprocessor, vendor capture tags and image queues). This is not a generic app dependency: it is tied to Xiaomi camera processing and the donor camera HAL/vendor contract. Keep camellia camera HAL/vendor stack; do not copy Beryl camera framework/native binaries. Camera port remains blocked pending exact MT6833 camera pipeline mapping.

### Security Center (97 missing classes)

Providers include miui-framework.jar (84), security-device-credential-sdk.jar (5), NetworkBoost/SLALib and telephony framework JARs. Missing Binder families include com.xiaomi.NetworkBoost.slaservice.IAIDLSLAService, com.xiaomi.joyose.* and device-credential APIs. Security Center depends on proprietary game/performance/network and credential services; installing APK alone is unsafe and can leave nonfunctional security/permission controls.

### First-wave apps

#### Theme Manager (23)
All 23 classes map to donor miui-framework.jar in this scan: theme constants, IPreloadedAppManager, IconCustomizer, ThemeResources, ThemeRuntimeManager, DRM, MIUI Build/UserHandle, cross-user and telephony APIs. Requires theme resource/installer/runtime services and framework hooks.

#### Gallery (37)
All 37 classes map to donor miui-framework.jar: MiShare Binder interfaces (IMiShareService, discover/state/task callbacks), mirror manager APIs and motion utility. Requires matching MiShare/mirror service and framework interfaces. Also has two unresolved native dependency names documented in the native audit.

#### File Explorer (20)
19 classes map to miui-framework.jar, 1 to miuix.jar: mirror APIs, theme resources/icon customization, MIUI account, cross-user, telephony and haptic APIs. Requires mirror/theme/account service integration.

#### WallpaperOS3 (19)
19 classes map to miui-framework.jar / miuix.jar: IMimotionModeService and callbacks, backup/preloaded-app, theme resources, MIUI Build/UserHandle, FeatureParser and haptics. Motion Binder API is a runtime service dependency; do not assume camellia has a compatible motion service.

#### Sound Recorder (9)
All 9 classes map to miui-framework.jar: MiuiAudioPlaybackRecorder, Xiaomi account/backup APIs, MIUI Build, FeatureParser and haptics. Audio playback capture needs Android permission/app-op and policy support; validate camellia audio policy and capture permissions before considering this app.

## Duplicate framework paths and interpretation

The audit lists both system/framework and system_ext/framework copies for several provider JARs. These copies have identical class counts in the summary and are not additive missing-class totals. Do not install duplicate JARs into both partitions just because the inventory lists both locations. A class being found in donor miui-framework.jar does not prove the entire JAR is self-contained; it may rely on miui-services.jar, native libraries, permissions, service registration and SELinux policy.

## Donor-side service APK and privilege inventory

The extracted component inventory confirms that several likely service providers are separate APKs, not merely framework JARs:

| Component | Donor path | Manifest-level evidence | Integration status |
|---|---|---|---|
| Joyose | mi_ext/product/app/Joyose/Joyose.apk | Package com.xiaomi.joyose; declares vendor permissions miui.permission.JOYOSE and xiaomi.permission.joyose.*; requests WRITE_SECURE_SETTINGS, QUERY_ALL_PACKAGES, and PowerKeeper/Security Center permissions | Not approved; requires signer, exported component, service, permission owner and SELinux mapping |
| MiAONServiceV | mi_ext/product/app/MiAONServiceV/MiAONServiceV.apk | Package com.xiaomi.aon; requests WAKE_LOCK and Xiaomi analytics permission | Not approved; AON APIs may require compatible sensor/always-on hardware and daemon |
| MiShareGlobal | product/priv-app/MIShareGlobal/MIShareGlobal.apk | Package com.miui.mishare.connectivity; requests privileged Bluetooth, OVERRIDE_WIFI_CONFIG, STATUS_BAR, NETWORK_SETTINGS, TETHER_PRIVILEGED, READ_FRAME_BUFFER and custom MiShare/continuity permissions | Not approved; broad privileged surface and matching Bluetooth/Wi-Fi/mirror services required |
| MiSightService | system/app/MiSightService/MiSightService.apk (duplicate also under system_ext) | Package com.miui.misightservice; boot receiver, network permissions, REBOOT, voice-trigger permission and custom BIND_SERVICE/diagnosis permissions | Not approved; daemon/init configuration and signature/SELinux rules not mapped |

These are manifest strings from static metadata, not verified protection levels or successful grants. A requested permission may be signature/privileged and require the exact platform signer or an explicit platform permission definition and allowlist. A privileged APK placement alone does not satisfy signature permissions. Do not install these service APKs as a bundle.

The component inventory also contains donor-side cameraopt configuration, init files, permission XMLs and native libraries (for example init.miui.cameraopt.rc, miui-cameraopt.xml, libcameraopt.so and libcameraopt_jni.so), plus MiSight init/config and native payloads. Their presence shows that framework references are part of a larger system integration package. It does not show that these files are compatible with camellia; cameraopt in particular must remain donor-only until MT6833 camera pipeline and target SELinux/VINTF mapping are established.

## Required service-level follow-up

For every candidate API family, the next pass must establish:
1. Whether a corresponding donor Binder AIDL interface exists and what service name is registered with ServiceManager.
2. Which donor SystemServer/SystemService lifecycle class publishes it, or whether a separate APK/native daemon publishes it.
3. Its manifest service declarations, init .rc entries, VINTF declarations (if HAL), required signature permissions and SELinux domains/rules.
4. Whether the Android 16 target already has a standard AOSP/Lineage API that can replace the vendor-specific call without transplanting the vendor service.
5. Whether the function is optional and can be cleanly disabled in the app through resources/config/feature flags, rather than adding an incompatible framework component.

## Decision

- No donor framework JAR is approved for bulk transplant. miui-framework.jar, miui-services.jar, xiaomi-framework.jar, miui-cameraopt.jar and other provider JARs are not stand-alone libraries.
- Keep Settings, SystemUI, launcher, camera and Security Center as blocked for direct APK replacement until their API/service contracts are mapped.
- Prioritize feature isolation and small, self-contained apps; do not sacrifice core boot, telephony, camera, security or SELinux correctness for visual similarity.
- No flashable ZIP is authorized by this report.
