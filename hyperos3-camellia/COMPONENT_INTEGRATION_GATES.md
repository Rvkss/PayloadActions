# Machine-readable component integration gate

Schema: one row per component family. "review" is not approval to copy or install.

| Component | Priority | Static blocker | Allowed next action | Copy/install approved |
|---|---|---|---|---|
| Wallpapers/static artwork | P1 | Asset licensing, density and overlay/resource mapping | Inventory assets; compare formats and resource IDs | no |
| Fonts/icons | P1 | Overlay/resource ID and font compatibility | Validate formats, licenses and target resource mapping | no |
| Sound Recorder | P2 | 9 missing target MIUI framework classes; audio capture policy and Xiaomi account/backup APIs | Resolve each class/provider/service and signature/permission contract | no |
| File Explorer | P2 | 20 missing target framework classes; mirror/theme/account/telephony APIs | Resolve framework and Binder providers; inspect native/JNI | no |
| Theme Manager | P2 | 23 missing target framework classes; theme resource/runtime services | Map ThemeResources, ThemeRuntimeManager, IconCustomizer and overlay hooks | no |
| Gallery | P3 | 37 missing target framework classes; MiShare/mirror Binder and native gaps | Resolve service contracts and native dependencies; preserve camellia camera stack | no |
| WallpaperOS3 | P3 | 19 missing target framework classes; Mimotion Binder service and theme APIs | Verify camellia motion service/capability; otherwise omit live/motion feature | no |
| HyperOS Launcher | BLOCKED | 53 missing target framework classes; theme, mirror, NetworkBoost, backup APIs | Port isolated UI features only after API providers exist | no |
| SystemUI | BLOCKED | 80 missing target framework classes; analytics, AON, game/performance, theme, blur APIs | Build compatible service/API shims only when semantics and security are proven | no |
| Settings | BLOCKED | 90 missing target framework classes; device credential, mirror, dark mode, enterprise APIs | Port individual settings screens/features; keep base Settings provider | no |
| SystemUI plugin | BLOCKED | 37 missing target framework classes and MIUIX dependencies | Resolve framework + plugin/service compatibility | no |
| Security Center | BLOCKED | 97 missing target framework classes; device credential, NetworkBoost, telephony and Joyose | Do not replace security/permission controls without full service/signature audit | no |
| Camera | PROHIBITED DONOR PORT | 126 missing target framework classes; Xiaomi imagecodec pipeline and hardware HAL coupling | Keep camellia camera HAL/vendor; consider only non-HAL artwork/UI assets | no |
| Beryl kernel/vendor/modem/firmware/DTBO/vbmeta/HAL | PROHIBITED | Different device (MT6835-family beryl vs MT6833 camellia) | Never import | no |

## Global acceptance criteria for any future component
- All referenced classes resolve against the target build or a reviewed compatibility implementation.
- All Binder interfaces have a matching provider service, init registration, VINTF declaration where applicable, permissions and SELinux policy.
- All native ELF dependencies resolve with correct ABI, linker namespace, symbol versions and vendor interface.
- APK signing certificate, shared UID, privileged permissions and platform API access are compatible; no signature bypass.
- Resource overlays target the exact Android 16 resource IDs and are validated at build time.
- The component has a reversible patch, build result and device test evidence.
