# M2103K19I / Jio validation checklist

Status at creation: **NOT TESTED**. This file is a future test record template; no handset test is implied.

## Identity and baseline
- [ ] Confirm model is M2103K19I and codename camellia from boot properties.
- [ ] Record current stock build, active slot, bootloader state, AVB state and partition sizes.
- [ ] Save complete stock fastboot firmware, checksums and tested restore path.
- [ ] Verify the selected Android 16 base's India SKU assumptions against this exact phone.

## Boot and core OS
- [ ] First boot and setup wizard
- [ ] Encryption and decryption
- [ ] Reboot, shutdown and recovery entry (recovery-in-boot layout)
- [ ] SELinux enforcing
- [ ] A/B slot and OTA behavior
- [ ] Dynamic partition sizes and AVB/vbmeta consistency

## Radio and Jio
- [ ] SIM detection and network registration
- [ ] 2G/3G/4G/5G registration and data
- [ ] Jio IMS registration / VoLTE incoming and outgoing calls
- [ ] SMS, dual SIM and carrier aggregation where applicable
- [ ] Airplane-mode recovery and radio restart

## Hardware
- [ ] Main/front camera, video, flash, focus and microphone
- [ ] Wi-Fi 2.4/5 GHz, hotspot and reconnect
- [ ] Bluetooth pairing, calls and audio
- [ ] GPS, fingerprint, proximity, light, motion sensors and compass
- [ ] IR, FM, audio, display 90 Hz, touch and auto-brightness
- [ ] Charging, thermal behavior, idle drain and memory pressure

## App/security/maintenance
- [ ] DRM/Widevine and banking-app behavior
- [ ] Root/Magisk state and integrity-sensitive app behavior
- [ ] Recovery/stock restore procedure
- [ ] Logs captured for every FAIL or intermittent result

Record each case as PASS / FAIL / NOT TESTED with build fingerprint, date, logs and reproduction steps. Do not mark a case PASS from static source analysis.
