# Run 89 — First-wave APK candidate dependency review

Date: 2026-12-12
Source artifact: run 48917497607 / artifact 16591334583
Mode: static DEX/manifest/signature review only

## Decision summary

The five entries ranked by the automated policy as first-wave review candidates are **not approved for installation or copying**. The ranking only selects packages for manual investigation. All five have direct references to Xiaomi/MIUI vendor classes that are absent from the target LineageOS framework inventory. Their donor certificates also do not match the corresponding target certificate in the signer audit where package variants overlap. No candidate has been runtime-tested on M2103K19I.

## Candidate-by-candidate findings

| Package | Donor version | Target SDK | Missing target framework/vendor types | Current decision |
|---|---:|---:|---:|---|
| com.android.soundrecorder | 7.8.9 | 35 | 9 | Hold; MIUI audio recorder + backup/API dependencies |
| com.android.thememanager | 3.0.4.55-global | 36 | 23 | Hold; MIUI theme/resource/native APIs and privileged policy |
| com.mi.android.globalFileexplorer | V1-250224 | 35 | 20 | Hold; MIUI mirror, theme, account and freeform APIs |
| com.miui.gallery | 4.3.1.9-global | 35 | 37 | Hold; MiShare service interfaces and Xiaomi account/privacy APIs |
| com.miui.miwallpaper | 5.5.3-ALPHA-05062146 | 37 | 19 | Hold; MIUI theme/resource APIs and Mimotion service interfaces |

## Detailed evidence

- Sound Recorder: 8,462 vendor type references; unresolved target dependencies include MiuiAudioPlaybackRecorder, MiuiAudio utilities, backup APIs, FeatureParser and HapticFeedbackUtil. Its manifest requests high-privilege audio/phone/system capabilities, including MODIFY_PHONE_STATE, READ_PRIVILEGED_PHONE_STATE, CAPTURE_AUDIO_OUTPUT and CALL_AUDIO_INTERCEPTION. Not a simple standalone recorder APK.
- Theme Manager: 5,771 vendor type references; missing types include android.miui.Shell, ThemeManagerConstants, ThemeNativeUtils, ThemeResources, IconCustomizer and preloaded-app manager interfaces. Requires broad theme framework and privileged integration.
- File Explorer: 2,618 vendor type references; missing types include Xiaomi mirror interfaces, MimotionUtils, IconCustomizer, ThemeNativeUtils and MIUI account/freeform classes. Manifest requests broad storage, package-management, account and cross-user privileges.
- Gallery: 16,269 vendor type references; 37 missing framework types, including MiShare binder/service interfaces. It also references Xiaomi account/privacy APIs. It is highly coupled to framework services and should remain blocked.
- Wallpaper: 1,602 vendor type references; missing types include Mimotion binder/service interfaces, ThemeResources, ThemeNativeUtils, IconCustomizer and MIUI backup/preloaded-app APIs. Its manifest requests internal-window, framebuffer, shell and wallpaper-internal capabilities. The APK is not equivalent to a plain wallpaper image pack.

## Important limits

- DEX type-reference analysis does not resolve reflection, dynamic class loading, JNI behavior or every service contract.
- Static permission declarations do not prove runtime enforcement or whether all requested permissions are granted.
- Signature match is a gate, not proof of shared UID/platform signing eligibility; mismatched certificates are a clear blocker for privileged replacements.
- No APK was installed, patched, repacked or copied into a system image.

## Revised practical priority

1. Keep all five APKs out of the integration branch for now.
2. Extract and review independent image/audio/font assets separately from executable packages; retain original paths, hashes and licensing/source notes.
3. If the user-facing look is the goal, implement equivalent visual behavior on the target framework rather than transplanting privileged donor apps.
4. Revisit any APK only after its missing MIUI API/service dependencies are implemented or proven available, signature/policy gates are resolved, native libraries are closed over, and isolated runtime tests pass.

Conclusion: automated first-wave ranking was useful for triage, but deeper static evidence shows these five are framework-coupled. No binary integration is justified yet.
