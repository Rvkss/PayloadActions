# Camellia Android 16 radio/IMS dependency audit

Date: 2026-12-11

## Critical additional findings from the fieldmar camellia fork

The fieldmar `camellian-23.2` branch is 14 commits ahead of the shared merge base with the cristidclxvi branch. Several of those commits affect stock MediaTek radio integration, and are particularly relevant because our target is the Indian M2103K19I and Jio VoLTE is a release requirement.

### 1. IMS IPsec monitor (`ipsec_mon`) — high priority
Commit `b1375fa3e9ad17ad34ce85cb73d04c79e96cb933` adds two stock-derived files to the proprietary blob list:
- `vendor/bin/ipsec_mon`
- `vendor/etc/init/ipsec_mon.rc`

The commit description says this daemon tracks kernel XFRM state for IMS IPsec and runs on stock MIUI; its vendor SELinux policy was already present. Omitting it may leave IMS registration over IPsec incomplete. This is a strong candidate dependency to audit against our exact V14.0.6.0.TKSINXM vendor image and target tree. Do not add blindly: confirm the binary exists in India stock, inspect init service user/groups/capabilities and SELinux labels, compare hashes and dependencies, then test IMS registration and VoLTE.

### 2. Modem operator OTA (MCF) configuration and ATCI
Commit `75654b1a58a31d027afba17a3291ba13a73736bd` adds stock `vendor/etc/mdota` operator configuration files, the ATCI service binary/libraries and its HAL declaration. The ATCI init service is disabled by default and can be started for modem diagnostics using `persist.vendor.service.atci.autostart=1`. These files may be important for carrier/operator behavior and modem diagnostics. Preserve exact India stock operator config; do not import UK carrier configuration. Keep ATCI disabled in production unless required; diagnostic use must be controlled and not expose modem command interfaces to ordinary apps.

### 3. ViLTE switch and Jio-specific validation
Commit `52bb19a279c2fc5327ab550bdebd4dba539cabda` disables ViLTE because the modem reportedly fails to request IMS PDN when video calling is enabled, while VoLTE works on two UK carriers when ViLTE is disabled. For our ROM, this is a test hypothesis, not a universal setting: compare stock MIUI's IMS config, preserve carrier policy, and test Jio IMS registration, incoming/outgoing VoLTE, SMS over IMS, emergency calling behavior and reboot/SIM-swap persistence. Do not promise Jio compatibility until the actual Indian handset is tested.

## Integration decision
- Add `ipsec_mon` and its init file to the mandatory audit checklist, not yet to the ROM.
- Audit `mdota` and ATCI against the exact India stock firmware; preserve carrier-specific data.
- Evaluate ViLTE-off as a device-level compatibility option only after confirming stock behavior and Jio results.
- Do not transplant vendor, modem, firmware or hardware partitions from beryl HyperOS 3.
- Do not remove these items as bloatware. They are potential core telephony dependencies.

## References
- https://github.com/fieldmar/android_device_xiaomi_camellia/commit/b1375fa3e9ad17ad34ce85cb73d04c79e96cb933
- https://github.com/fieldmar/android_device_xiaomi_camellia/commit/75654b1a58a31d027afba17a3291ba13a73736bd
- https://github.com/fieldmar/android_device_xiaomi_camellia/commit/52bb19a279c2fc5327ab550bdebd4dba539cabda
- https://github.com/fieldmar/android_device_xiaomi_camellia/blob/camellian-23.2/patches/README.md
