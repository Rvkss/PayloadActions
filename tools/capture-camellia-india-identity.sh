#!/usr/bin/env bash
set -Eeuo pipefail

command -v adb >/dev/null 2>&1 || { echo "ERROR: adb is required." >&2; exit 1; }
count="$(adb devices | awk 'NR>1 && $2=="device" {n++} END {print n+0}')"
[[ "$count" -eq 1 ]] || {
  echo "ERROR: connect exactly one Android device with USB debugging enabled; found $count authorized devices." >&2
  exit 1
}

getprop() {
  adb shell getprop "$1" | tr -d '\r'
}

props=(
  ro.product.model
  ro.product.device
  ro.product.vendor.device
  ro.product.odm.device
  ro.build.version.release
  ro.build.version.sdk
  ro.build.version.incremental
  ro.build.fingerprint
  ro.product.build.fingerprint
  ro.product.vendor.build.fingerprint
  ro.product.mod_device
  ro.system.build.fingerprint
  ro.system_ext.build.fingerprint
  ro.vendor.build.fingerprint
  ro.odm.build.fingerprint
  ro.vendor.build.security_patch
  ro.odm.build.security_patch
  ro.boot.hardware
  ro.boot.hardware.sku
  ro.boot.product.hardware.sku
  ro.boot.hwc
  ro.boot.rsc
  ro.boot.slot_suffix
  ro.boot.verifiedbootstate
  ro.boot.vbmeta.device_state
)

printf '%s\n' '# Read-only camellia India device identity capture'
printf '%s\n' '# Device serial numbers and user data are intentionally not collected.'
for p in "${props[@]}"; do
  printf '%-38s %s\n' "$p" "$(getprop "$p")"
done

model="$(getprop ro.product.model)"
device="$(getprop ro.product.device)"
incremental="$(getprop ro.build.version.incremental)"

if [[ "$model" != "M2103K19I" ]]; then
  echo "WARNING: model property is not exactly M2103K19I; confirm SKU from stock settings/box and boot properties."
fi
if [[ "$device" != "camellia" && "$device" != "camellian" ]]; then
  echo "WARNING: device property is not camellia/camellian; stop before extracting or flashing until resolved."
fi
if [[ "$incremental" != "V14.0.6.0.TKSINXM" ]]; then
  echo "WARNING: incremental build is not V14.0.6.0.TKSINXM; confirm exact India MIUI 14 V14.0.x firmware before proceeding."
fi

echo
echo "No partitions were written. No files were pulled. This is a read-only identity report."
