#!/usr/bin/env bash
# Read-only India radio/RSC property capture. No identifiers, dumpsys payloads or files are collected.
set -Eeuo pipefail

command -v adb >/dev/null 2>&1 || { echo "ERROR: adb is required." >&2; exit 1; }
count="$(adb devices | awk 'NR>1 && $2=="device" {n++} END {print n+0}')"
[[ "$count" -eq 1 ]] || {
  echo "ERROR: connect exactly one authorized Android device; found $count." >&2
  exit 1
}

getprop() { adb shell getprop "$1" | tr -d '\r'; }

props=(
  ro.product.model
  ro.product.device
  ro.boot.hardware
  ro.boot.hwc
  ro.boot.product.hardware.sku
  ro.boot.rsc
  ro.vendor.mediatek.rsc_name
  ro.vendor.build.fingerprint
  ro.vendor.build.security_patch
  persist.vendor.radio.default_network
  persist.vendor.radio.mtk_ps2_rat
  persist.vendor.radio.mtk_ct3g
  ro.vendor.mtk_rsc_support
  persist.vendor.mtk_ims_support
  persist.vendor.mtk_volte_support
  persist.vendor.mtk_wfc_support
  persist.vendor.mtk_vilte_support
  persist.vendor.mtk_vonr_support
  persist.vendor.mtk_nr_support
)

echo '# Read-only camellia India radio/RSC property capture'
echo '# Only an explicit property allowlist and service names are printed.'
for p in "${props[@]}"; do
  printf '%-42s %s\n' "$p" "$(getprop "$p")"
done

echo
echo '# Radio/IMS-related Android service names (names only; no dumpsys data)'
adb shell service list 2>/dev/null | tr -d '\r' | grep -Ei 'radio|phone|ims|telephony' || true

echo
echo '# No partitions were written; no IMEI, phone number, cell identity or user files were requested.'
