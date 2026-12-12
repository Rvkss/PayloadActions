#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TOP="${CAMELLIA_TOP:-$HOME/android/camellia}"
MANIFEST="$ROOT/hyperos3-camellia/local_manifests/camellia.xml"
HEAP_PATCH="$ROOT/hyperos3-camellia/patches/0001-camellia-4gb-dalvik-heap.patch"
die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
have() { command -v "$1" >/dev/null 2>&1 || die "Missing required command: $1"; }
preflight() {
  have repo; have git; have python3
  [[ "$(uname -m)" == x86_64 && "$(uname -s)" == Linux ]] || die "Android build host must be x86_64 Linux."
  local mem_kb disk_kb
  mem_kb="$(awk '/MemTotal/ {print $2}' /proc/meminfo)"
  disk_kb="$(df -Pk "$HOME" | awk 'NR==2 {print $4}')"
  printf 'RAM: %.1f GiB; free disk: %.1f GiB\n' "$(awk -v n="$mem_kb" 'BEGIN {print n/1048576}')" "$(awk -v n="$disk_kb" 'BEGIN {print n/1048576}')"
  (( mem_kb >= 67108864 )) || die "Need at least 64 GiB RAM."
  (( disk_kb >= 419430400 )) || die "Need at least 400 GiB free disk."
  [[ -f "$MANIFEST" && -f "$HEAP_PATCH" ]] || die "Pinned manifest or 4GB patch missing."
  echo "PRE-FLIGHT PASS"
}
sync_tree() {
  preflight; mkdir -p "$TOP"; cd "$TOP"
  [[ -d "$TOP/.repo" ]] || repo init -u https://github.com/LineageOS/android.git -b lineage-23.2 --git-lfs
  mkdir -p "$TOP/.repo/local_manifests"
  install -m 0644 "$MANIFEST" "$TOP/.repo/local_manifests/camellia.xml"
  repo sync -c --no-clone-bundle --no-tags -j8
}
integrate_tree() {
  [[ -d "$TOP/.repo" ]] || die "Source tree not found; run sync first."
  local target="$TOP/device/xiaomi/camellia"
  [[ -d "$target" ]] || die "Camellia device tree missing."
  if ! grep -q 'phone-xhdpi-4096-dalvik-heap.mk' "$target/device.mk"; then
    (cd "$TOP" && git apply --check "$HEAP_PATCH") || die "4GB patch context mismatch."
    (cd "$TOP" && git apply "$HEAP_PATCH")
  else echo "4GB profile already applied; skipping."; fi
  apply_shared_patch() {
    local project="$1" name="$2" file="$target/patches/$2"
    [[ -d "$TOP/$project" && -f "$file" ]] || die "Missing project or device patch: $name"
    if git -C "$TOP/$project" apply --reverse --check -p1 "$file" >/dev/null 2>&1; then echo "Already applied: $name"; return; fi
    git -C "$TOP/$project" apply --check -p1 "$file" || die "Patch context conflict: $name"
    git -C "$TOP/$project" apply -p1 "$file"; echo "Applied: $name"
  }
  apply_shared_patch packages/modules/Bluetooth bluetooth_a2dp_reconnect_after_profile_drop.patch
  apply_shared_patch packages/modules/Wifi wifi_countrycode_chip_fallback.patch
  apply_shared_patch packages/modules/Wifi wifi_softap_share_sta_channel.patch
  apply_shared_patch frameworks/av codec2_mtk_dequeue_fence_leak.patch
  apply_shared_patch packages/apps/FMRadio fmradio_rds_lp64_struct.patch
  apply_shared_patch hardware/interfaces sensors_multihal_vendor_type.patch
  for p in packages/modules/Bluetooth packages/modules/Wifi frameworks/av packages/apps/FMRadio hardware/interfaces; do git -C "$TOP/$p" diff --check || die "Whitespace validation failed: $p"; done
  echo "India M2103K19I blobs and identity checks remain mandatory before build."
}
build_tree() {
  preflight; [[ -f "$TOP/build/envsetup.sh" ]] || die "Source tree not synced."
  [[ -d "$TOP/vendor/xiaomi/camellia" || -d "$TOP/vendor/xiaomi" ]] || die "Exact India stock vendor blobs missing."
  cd "$TOP"; source build/envsetup.sh; lunch lineage_camellia-bp4a-userdebug; mka bacon
}
case "${1:-}" in preflight) preflight;; sync) sync_tree;; integrate) integrate_tree;; build) build_tree;; *) echo "Usage: $0 {preflight|sync|integrate|build}"; exit 2;; esac
