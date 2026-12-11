# Shared LineageOS patch integration decisions

Date: 2026-12-11
Target branch: LineageOS 23.2 / Android 16
Device patch source: pinned camellia tree revision `b66891910372565684035903164a1aadb916cd69`

## Compatibility result
All ten shared device patch files from the pinned camellia device tree were checked against the corresponding LineageOS 23.2 shared project branches in six parallel disposable CI worktrees. Every patch passed `git apply --check` and sequential application in its project worktree.

Audit run: https://github.com/Rvkss/PayloadActions/actions/runs/48820099339

A clean apply is only a source-context result. It is not proof of runtime correctness.

## Selected for this integration pass
| Patch | Shared project | Reason |
|---|---|---|
| `bluetooth_a2dp_reconnect_after_profile_drop.patch` | packages/modules/Bluetooth | Bounded reconnect behavior; maintainer notes existing retry guards prevent loops. |
| `wifi_countrycode_chip_fallback.patch` | packages/modules/Wifi | Sends country code through the MTK chip-level path available on this device. |
| `wifi_softap_share_sta_channel.patch` | packages/modules/Wifi | Improves same-radio STA+AP channel behavior for the 1x1 radio. |
| `codec2_mtk_dequeue_fence_leak.patch` | frameworks/av | Fixes a described release-fence leak in the MTK Codec2 path. |
| `fmradio_rds_lp64_struct.patch` | packages/apps/FMRadio | Corrects LP64 structure-size mismatch in RDS JNI. |
| `sensors_multihal_vendor_type.patch` | hardware/interfaces | Avoids fatal handling of Xiaomi vendor sensor type 75 in the AIDL conversion path. |

The partial source integration workflow syncs these projects and applies the selected six patches only in its disposable CI source tree. The reusable host script applies the same six after clean apply-checks.

## Deferred pending design or focused testing
| Patch | Reason |
|---|---|
| `bluetooth_mtk_sniff_subrating.patch` | Disables sniff-subrating globally. Keep deferred until converted to a device-specific Soong/sysprop gate and tested. |
| `bluetooth_mtk_stray_command_response.patch` | Changes behavior around a deliberate HCI assertion. Keep deferred until focused regression tests prove controller resynchronization remains safe. |
| `wifi_mtk_configurechip_quirk.patch` | Device-tree patch notes identify the framework as the wrong layer; port to the MediaTek Wi-Fi HAL wrapper if still required. |
| `livedisplay_sysfs_se_value.patch` | Contains hardcoded device CFLAGS and default behavior in a shared project. Parameterize via Soong config from the camellia device tree before applying. |

## Safety
- These patches modify shared Android framework/services, not donor HyperOS binaries.
- Do not switch SELinux to permissive or broaden permissions to make them pass.
- Re-run unit tests/build checks for affected modules, then test Bluetooth, Wi-Fi STA/SoftAP, video playback, FM RDS and sensors on a spare camellia device.
- No ROM build or device runtime test is claimed by this document.
