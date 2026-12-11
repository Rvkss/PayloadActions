# 4GB memory profile review — camellia

Date: 2026-12-11

## Source facts
The pinned camellia device tree currently inherits AOSP's `phone-xhdpi-6144-dalvik-heap.mk`, whose header describes a 6GB phone profile. The target handset is the 4GB RAM M2103K19I.

The Android 16 LineageOS branch provides `phone-xhdpi-4096-dalvik-heap.mk`, explicitly described as a 4GB phone profile. The 4GB profile sets:
- heapstartsize: 8m
- heapgrowthlimit: 192m
- heapsize: 512m
- heaptargetutilization: 0.6
- heapminfree: 8m
- heapmaxfree: 16m

The 6GB profile sets:
- heapstartsize: 16m
- heapgrowthlimit: 256m
- heapsize: 512m
- heaptargetutilization: 0.5
- heapminfree: 8m
- heapmaxfree: 32m

## Change staged
Patch `patches/0001-camellia-4gb-dalvik-heap.patch` changes only the inherited Dalvik heap profile from 6144 to 4096. It does not change kernel memory, zRAM, LMK, vendor blobs, modem, or hardware settings.

## Validation
- CI verified the patch applies cleanly to the exact pinned camellia device-tree revision.
- CI verified the lunch target is `lineage_camellia-bp4a-userdebug`.
- CI verified the AOSP 4096 profile file exists on LineageOS 23.2.
- Validation run: https://github.com/Rvkss/PayloadActions/actions/runs/48819288430

## Runtime gate
This profile is a correct source-level match for the physical RAM class, but it is not a performance claim. Test zygote stability, low-memory kills, app launch/reload, camera/video memory, background retention, thermal load and sustained multitasking on the actual 4GB M2103K19I. Do not increase heap values merely to make benchmark scores look better.
