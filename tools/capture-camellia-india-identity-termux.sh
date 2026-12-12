#!/usr/bin/env sh
set -eu

if ! command -v getprop >/dev/null 2>&1; then
  echo "ERROR: Android getprop is unavailable. Run this on the target phone in Termux." >&2
  exit 1
fi

printf '%s\n' '# Read-only camellia India identity report (run directly on the phone)'
printf '%s\n' '# No serial number, account data or personal files are collected.'
for p in \
  ro.product.model \
  ro.product.device \
  ro.product.vendor.device \
  ro.product.odm.device \
  ro.build.version.release \
  ro.build.version.sdk \
  ro.build.version.incremental \
  ro.build.fingerprint \
  ro.product.build.fingerprint \
  ro.product.vendor.build.fingerprint \
  ro.product.mod_device \
  ro.system.build.fingerprint \
  ro.system_ext.build.fingerprint \
  ro.vendor.build.fingerprint \
  ro.odm.build.fingerprint \
  ro.vendor.build.security_patch \
  ro.odm.build.security_patch \
  ro.boot.hardware \
  ro.boot.hwc \
  ro.boot.product.hardware.sku \
  ro.vendor.mediatek.rsc_name \
  ro.boot.slot_suffix \
  ro.boot.verifiedbootstate \
  ro.boot.vbmeta.device_state; do
  printf '%-38s %s\n' "$p" "$(getprop "$p")"
done

if [ -r /proc/cmdline ]; then
  echo
  echo '# Boot command line (SKU/HWC-related tokens only)'
  tr ' ' '\n' < /proc/cmdline | grep -Ei '^(androidboot\.(hwc|rsc|product\.hardware\.sku|sku)=|bootconfig)$' || true
fi

echo
echo 'Read-only complete. No partitions, files or properties were changed.'
