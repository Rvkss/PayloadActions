# Camellia Android 16 cross-fork findings

Date: 2026-12-11

## Scope and provenance
Compared the public Android 16 camellia device-tree branches:
- `cristidclxvi/android_device_xiaomi_camellia:lineage-23.2` at `b66891910372565684035903164a1aadb916cd69`
- `fieldmar/android_device_xiaomi_camellia:camellian-23.2` at `27be24c9dc3b033dca8681315691a056adec2ba6`

They have diverged: 22 commits on the fieldmar branch and 14 on the cristidclxvi branch since their merge base. Do not blindly merge either branch; review patches and kernel/module pins individually.

## High-priority findings to evaluate for M2103K19I

1. **IMS / VoLTE: ViLTE must be tested disabled.**
   The fieldmar branch carries a change disabling ViLTE. Its commit explains that enabling video calling makes the MTK RIL send `AT+EIMSCFG=1,1`, after which the modem fails to request the IMS PDN; disabling ViLTE sends the stock-MIUI-style `AT+EIMSCFG=1,0` and restores IMS registration on the two tested UK carriers. This is strong device-specific evidence, but it is not proof for Jio India. Treat as a mandatory A/B test in our build, preserve MTK IMS and India carrier configuration, and validate Jio VoLTE both directions before release.

2. **Wi-Fi country code and MTK HAL compatibility.**
   Fieldmar documents an Android 16 vs Android 13-era MTK Wi-Fi HAL mismatch and a country-code path that must reach the MTK chip-level vendor HAL. Evaluate its patches against the exact India vendor/WLAN driver and test regulatory country, range, hotspot and client mode. Do not apply without checking whether cristidclxvi's current branch already has equivalent fixes.

3. **Bluetooth HCI sniff-subrating crash.**
   Fieldmar reports a controller returning an error in an event form that AOSP's Bluetooth stack asserts on, causing Bluetooth process crash loops for affected headsets. Its patch reportedly disables the feature globally and is explicitly noted as not upstreamable as written. Do not adopt this global workaround without a device-scoped implementation and regression testing.

4. **MediaTek Codec2 release-fence leak.**
   Fieldmar reports a long-video playback file-descriptor leak in the MTK Codec2 HAL and a frameworks/av workaround. This may be relevant to our exact MT6833 vendor stack; inspect the patch and verify with sustained playback before considering it.

5. **Sensor type 75 and LP64 FM RDS ABI.**
   Fieldmar documents Android 16 sensor conversion assertions on Xiaomi vendor sensor type 75 and an LP64 struct-size mismatch in FM RDS. These are plausible shared-framework compatibility hazards, but must be checked against the pinned target tree and exact proprietary vendor behavior.

6. **Connectivity/BPF and 4.14 kernel maturity.**
   Fieldmar's notes describe a Connectivity BPF compatibility patch for 4.14 and a separate claim that a newer OpenELA 4.14 stable base may remove the need. Our pinned kernel is 4.14.357-openela and the current target tree states its kernel BPF backport reports a 5.10 compatibility level. Do not import an old workaround without reproducing the exact BPF loader failure on the pinned kernel.

7. **Display outdoor mode / LiveDisplay.**
   Fieldmar documents a configurable sysfs enable value because the panel expects values 2 or 3 for sunlight enhancement. Check the existing target tree's implementation and actual panel hardware ID before adopting.

## Device identity and limits
Fieldmar README lists M2103K19I as a supported SKU in the unified camellia build, but its explicit test device is M2103K19G. The cristidclxvi tree reports its maintainer tested M2103K19C. Therefore M2103K19I remains expected but not independently proven by either maintainer. The final ROM still requires physical validation on the user's Indian M2103K19I.

## Donor separation
These findings concern the camellia Android 16 target tree and its MediaTek integration. They do not authorize copying hardware partitions or binaries from the HyperOS 3 beryl donor. Keep beryl limited to audited apps, framework resources, overlays and compatible userspace components.

## References
- https://github.com/cristidclxvi/android_device_xiaomi_camellia/tree/lineage-23.2
- https://github.com/fieldmar/android_device_xiaomi_camellia/tree/camellian-23.2
- https://github.com/fieldmar/android_device_xiaomi_camellia/blob/camellian-23.2/patches/README.md
- https://github.com/fieldmar/android_device_xiaomi_camellia/blob/camellian-23.2/README.md
