# HyperOS 3 UI component dependency map — 2026-12-12

Evidence: recovered extraction inventory artifact 16591055108 from run 48914406783; static DEX API dependency and APK signer reports. Target is LineageOS 23.2 Android 16 / camellia; donor is beryl HyperOS 3 Android 16.

## 1. SystemUI and Settings: do not replace

| Component | Donor package | Missing target MIUI framework classes | Target/donor signing |
|---|---|---:|---|
| HyperOS SystemUI | `com.android.systemui` | 80 | Certificate mismatch |
| HyperOS Settings | `com.android.settings` | 90 | Certificate mismatch |
| HyperOS SystemUI plugin | `miui.systemui.plugin` | 37 | Donor-only package; target provider absent |

The target SystemUI/Settings certificate SHA-256 is `81fd008fa388be46d735209e9f8187479e902a3c815835c1e1e9b4353de602ce`. The donor SystemUI/Settings/plugin certificate SHA-256 is `c9009d01ebf9f5d0302bc71b2fe9aa9a47a432bba17308a3111b75d7b2149025`. Both sides verify cryptographically, but the certificates differ. Do not bypass signing or privileged-app enforcement.

SystemUI missing API families include:
- Joyose/game status and performance interfaces.
- AON and Mimotion Binder services.
- Mirror/remote-app APIs.
- MIUI theme runtime, icon customizer and theme resource APIs.
- MIUI process/foreground-window and scenario-recognition managers.
- MIUI telephony/subscription, input/display and security-space helpers.
- Analytics/MiSight/MPAM and other vendor-specific helpers.

Settings missing API families include:
- MIUI dark-mode and enterprise settings APIs.
- ToF gesture, Mimotion and Mirror APIs.
- Security-device-credential Binder SDK.
- MIUI theme/icon, display, input, security-space and telephony APIs.
- MIUI backup/account/process/feature-parser utilities.

The MIUI SystemUI plugin adds a separate blur SDK, Mimotion, theme runtime and MIUI input Binder dependencies. It is not a safe plug-in drop-in for Lineage SystemUI.

## 2. Launcher, Theme Manager and WallpaperOS3

| Component | Donor package | Missing target MIUI framework classes | Decision |
|---|---|---:|---|
| HyperOS Launcher | `com.mi.android.globallauncher` | 53 | Whole APK blocked |
| Theme Manager | `com.android.thememanager` | 23 | Review only |
| WallpaperOS3 | `com.miui.miwallpaper` | 19 | Static assets only; live/motion features blocked pending service proof |

Launcher dependencies include MIUI ProcessManager/foreground listeners, ThemeResources/IconCustomizer, MiShare, Mirror, Mimotion, NetworkBoost, backup, DRM and MIUI feature utilities. Its donor package has no same-package target counterpart and no target framework provider for these APIs.

WallpaperOS3's missing classes are concentrated in Mimotion Binder services, MIUI theme resources, backup, Build and haptic/feature utilities. Do not port the live wallpaper service or assume the phone supports donor motion effects. Static wallpaper images are a separate asset-only review path.

## 3. Safe integration boundary

The evidence supports a conservative implementation order:
1. Keep LineageOS SystemUI and Settings as the actual platform packages.
2. Add visual-only changes through the existing camellia RRO modules after exact resource-name/type mapping, overlay policy/idmap validation and licensing review.
3. Consider static wallpapers, sounds and fonts from the resource-only review pack separately; do not import theme runtime packages or proprietary theme containers.
4. Treat all behavior requiring MIUI Binder services, MIUI framework JAR classes, Joyose, NetworkBoost, Mimotion, Mirror, MiShare, security credential or vendor camera/ML providers as blocked until each provider is implemented and independently validated.
5. Do not solve missing APIs by copying donor framework JARs, donor SystemUI/Settings APKs, donor permission XML, broad SELinux rules or Beryl hardware binaries.

## 4. Build and release gates

- Static DEX reference counts are not a complete runtime call graph; some missing types may be in inactive code paths. They still block a safe wholesale transplant.
- Signer verification does not grant platform signature, shared UID or privileged permission compatibility.
- All APK/JAR/native integration requires full source sync, class/provider mapping, Binder/VINTF/init/SELinux review, permission allowlist review, native ABI/symbol/linker namespace closure and actual build tests.
- The current GitHub Actions runner is below the documented full-build host gate (about 15 GiB RAM and 86–87 GiB free disk versus the workbench requirement of 64 GiB RAM and 400 GiB fast free storage). No cloud build host has been provisioned.
- No complete Android 16 ROM compile, flashable ZIP, boot test or M2103K19I radio test is claimed. No daily-device flash is authorized.
