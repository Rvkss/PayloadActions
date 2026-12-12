# Run 44 — First-wave APK manifest, permission and exported-component risk triage
Date: 2026-12-12
Target: Redmi Note 10T 5G India M2103K19I / camellia
Source: existing Run 93 donor APK metadata and DEX dependency audit; no APK extraction or source sync repeated.
Branch: hyperos3-camellia-port

## Scope
Cross-checked the five Run 42 donor-only APK package records against the existing Run 93 manifest metadata inventory. Counted requested permissions, Xiaomi/MIUI namespace permissions, declared components and components marked exported. This is manifest triage, not target policy resolution or signer verification.

## Candidate risk matrix
| Package | min/target SDK | Requested permissions | Xiaomi/MIUI namespace permissions | Manifest components | Exported components |
|---|---:|---:|---:|---:|---:|
| com.android.soundrecorder | 33 / 35 | 61 | 21 | 67 | 37 |
| com.android.thememanager | 27 / 36 | 72 | 11 | 164 | 72 |
| com.mi.android.globalFileexplorer | 26 / 35 | 76 | 22 | 102 | 37 |
| com.miui.gallery | 31 / 35 | 85 | 43 | 212 | 106 |
| com.miui.miwallpaper | 33 / 37 | 53 | 17 | 16 | 13 |

## High-risk permission examples
- Sound Recorder requests privileged/cross-user/audio capture and phone-state related permissions, including READ_PRIVILEGED_PHONE_STATE, CAPTURE_AUDIO_OUTPUT, CAPTURE_VOICE_COMMUNICATION_OUTPUT, FORCE_STOP_PACKAGES, INTERACT_ACROSS_USERS(_FULL), MODIFY_PHONE_STATE and STATUS_BAR_SERVICE. It also requests Xiaomi account, cloud, MiShare, voice-assistant and AI service permissions.
- File Explorer requests GET_ACCOUNTS_PRIVILEGED, INTERACT_ACROSS_USERS, MANAGE_ACCOUNTS, MANAGE_USERS, READ_PRIVILEGED_PHONE_STATE and broad Xiaomi cloud/security/MiShare/gallery/advertising service permissions.
- Theme Manager requests cross-user/account access and MIUI alarm, internal-general-API, power-center, weather and cloud permissions. Its large component surface (164 entries, 72 exported) requires careful component-level exposure and permission review.
- Gallery has the broadest manifest surface: 85 requested permissions, 43 Xiaomi/MIUI namespace permissions, 212 components and 106 marked exported. It depends on MIUI Gallery/MiShare/media-editor/secret-album/cloud/security/assistant integrations as well as the 37 missing framework classes and two unresolved native dependencies from Run 42.
- WallpaperOS3 requests MANAGE_APP_TOKENS, MANAGE_USERS and INTERACT_ACROSS_USERS_FULL, plus AOD, calendar, PowerKeeper, personal-assistant and other MIUI permissions. Its exported-component surface is 13 of 16 and it still has 19 missing framework classes.

## Decision
- None of the five APKs is promoted to integration-ready.
- No permission allowlist, privapp-permissions XML, signature identity, shared UID or SELinux domain should be fabricated to satisfy these manifests.
- Do not grant broad privileged permissions or import Xiaomi framework JARs simply to make these packages install.
- Gallery remains lowest priority due to API/native/manifest breadth.
- Sound Recorder has the smallest missing framework API count, but its manifest requests multiple powerful platform permissions and many Xiaomi services; it is not automatically the safest candidate.
- Continue to prioritize independently usable static assets only after their provenance/licensing is cleared. No APK, manifest, permission XML or framework code was copied.

## Limitations
Requested permission names and exported flags are donor manifest metadata only. This pass does not prove whether each permission is defined/granted on the Android 16 target, whether privileged allowlisting is required, whether components are actually reachable, whether signing matches platform policy, or whether app behavior works. Some earlier metadata extraction was marked static/partial; use original APK manifest parsing and target build policy in a later qualified integration stage.

## Status
Run 44 manifest/permission exposure triage: DONE. Target permission ownership, signer/shared UID, SELinux and runtime closure: OPEN. No ROM build, ZIP, flash or exact-device test performed.
