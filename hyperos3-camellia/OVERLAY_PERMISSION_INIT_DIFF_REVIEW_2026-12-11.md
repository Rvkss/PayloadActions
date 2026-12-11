# HyperOS 3 overlay, permission XML and init configuration diff review

Date: 2026-12-11
Source: read-only component diff from extraction run 48790898883.
Mode: path/hash inventory triage only; no APK resource or XML semantic merge approval.

## Inventory totals

| Component class | Target paths | Beryl donor paths | Donor-only paths | Same-path hash differences |
|---|---:|---:|---:|---:|
| Framework JARs | 45 | 75 | 70 | 5 |
| Runtime resource overlays | 47 | 88 | 77 | 11 |
| Permission XML / policy files | 115 | 71 | 57 | 4 |
| Init configuration files | 165 | 58 | 56 | 0 |

A donor-only path is not a compatible candidate by itself. A same-path hash difference is not a reason to overwrite the target file.

## Overlay triage

The donor-only overlay set includes:
- Core UI/resource families: MiuiFrameworkResOverlay, MiuiSettingsResOverlay, MiuiSystemUIResOverlay, MiuiHomeLauncherResOverlay, MiuiSystemSdkResOverlay, MiuiSecurityCoreOverlay.
- Telephony/connectivity: MiuiCarrierConfigOverlay, MiuiTelephonyResOverlay, MiuiTelephonyProviderResOverlay, MiuiFrameworkTelephonyResOverlay, MiTelephonyExtResOverlay, AospWifiResOverlay and AospBluetoothResOverlay.
- Device-specific Beryl overlays: MiuiBerylInLockscreenOverlay and MiuiBerylInWallpaperOverlay.
- Region/branding families: MiuiGlobalLockscreenOverlay, MiuiGlobalWallpaperOverlay and other country/region lockscreen and wallpaper overlays.
- Android platform overlays: AospFrameworkResOverlay, AospFrameworkTelephonyResOverlay, AospWifiResOverlay and Settings RRO overlays.

Decision:
- Do not copy the Beryl lockscreen/wallpaper overlays to camellia.
- Do not copy telephony, carrier-config, Bluetooth, Wi-Fi or framework overlays until target resource names, target package names, overlayable declarations, priority and partition policy are compared against the Android 16 camellia build.
- Some Global lockscreen/wallpaper assets may be reusable as data/resources, but the RRO APK itself still needs target resource and overlayable validation.
- UI overlays may be ported only as individually rebuilt RROs targeting the actual camellia package and existing resource IDs. Never install the entire donor overlay directory as a bundle.
- The 11 same-path overlay hash differences are mostly generic display-cutout/navigation/font/network/notes role overlays. Keep the target versions until their exact resource diffs and device geometry are checked.

## Framework JAR diff

70 donor framework JAR paths are donor-only. Examples include:
- Xiaomi framework/service extensions: miui-framework.jar, miui-services.jar, xiaomi-framework.jar, miui-cameraopt.jar, miui-connectivity-service.jar, miui-wifi-service.jar, miui-telephony-common.jar.
- HyperOS/MTK extensions: hyper-telephony-common.jar, hyperos.rustruntime.jar, mediatek-framework.jar, mediatek-services.jar, mediatek-ims-base.jar, mediatek-ims-extension-plugin.jar.
- Vendor API Java stubs: vendor.xiaomi.hardware.* Java JARs for intent-aware, background service, MiSys, post-processing and video service.
- Other extensions: NetworkBoost.jar, com.xiaomi.NetworkBoost.jar, security-device-credential-sdk.jar and miuix.jar.

The five same-path hash differences are SatelliteClient.jar, androidx.window.extensions.jar, androidx.window.sidecar.jar, com.android.extensions.appfunctions.jar and com.android.hotwordenrollment.common.util.jar. These require API/class/signature comparison before any replacement. Do not overwrite target JARs solely because donor build is newer.

## Permission XML and signing policy

57 donor permission XML paths are donor-only. High-risk examples:
- platform-miui.xml and package-shareduid-allowlist-miui-system-ext.xml;
- privapp-permissions-miui-product.xml and privapp-permissions-miui-system-ext.xml;
- product-permissions-mediatek.xml and system-ext-permissions-mediatek.xml;
- system-ext-permissions-xiaomi.xml;
- miui-cameraopt.xml and com.xiaomi.NetworkBoost.xml;
- vendor.xiaomi.hardware.* Java permission declarations;
- hyperos.rustruntime_v3.xml and system_launcher_private_permission.xml.

Four same-path hash differences affect:
- com.android.hotwordenrollment.common.util.xml;
- com.android.settings.xml;
- com.android.systemui.xml;
- system_ext_mac_permissions.xml.

The system_ext_mac_permissions.xml difference is especially sensitive: it participates in signer-to-SELinux domain mapping. Do not replace the target mapping with Beryl's. The same principle applies to platform permission definitions and shared-UID allowlists. Privapp allowlisting cannot grant a signature permission to an APK signed with the wrong key. Never add blanket allowlists to silence permission denials.

Required review for each permission XML:
1. Parse each permission's owner and protectionLevel from the actual Android 16 target and donor framework manifests.
2. Verify the donor APK signing certificate and shared UID against target platform signing policy.
3. Check whether the permission exists in target; if absent, identify the owning service and whether it is actually being ported.
4. Add only the minimum exact privapp permission entries after verifying package partition and protection level.
5. Review SELinux domain transitions and service access separately; XML allowlists do not replace SELinux.

## Init configuration diff

56 donor init RC paths are donor-only. Notable groups include:
- Xiaomi-specific integration: init.miui.ext.rc, init.miui.mi_ext.rc, init.miui.opconfig.rc, init.miui.opcust.rc, init.miui.cameraopt.rc, init.misight.rc, init.xiaomi.cammsger.rc.
- HyperOS services: init.hyos_spawner.rc, init.launch_boost.rc, hypsys_system.rc, hyper_bpfloader.rc.
- MediaTek/device services: init.vtservice.rc, init.thermald.rc, mbrain_client.rc, mtk_usermodehelper.rc, mediaserver_dynamicMTK.rc, consyslogger.rc and modem/logger services.
- Memory/performance services: memory.fbo.native@1.0-service.rc and memory.swap.native@1.0-service.rc.

These RC files can start daemons, set properties, change ownership/permissions, or alter boot sequencing. They are not safe to transplant based on filename. The Beryl donor has a different SoC, kernel and vendor stack; keep camellia init and hardware services device-native. A Xiaomi userspace daemon may be considered only after its exact executable, dependencies, property triggers, service context, UID/GID, capabilities, seclabel, init order and target SELinux policy are reviewed.

## Release decision

- No overlay APK, framework JAR, permission XML or init RC from Beryl is approved for direct copying.
- Prioritize rebuilding a small set of visual-only RROs against actual camellia Android 16 resource IDs.
- Keep signing policy, SELinux, telephony, Wi-Fi, Bluetooth, camera and all MTK hardware configuration target-native.
- No flashable ZIP is authorized by this review.
