#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TOP="${CAMELLIA_TOP:-$HOME/android/camellia}"
MANIFEST="$ROOT/hyperos3-camellia/local_manifests/camellia.xml"
HEAP_PATCH="$ROOT/hyperos3-camellia/patches/0001-camellia-4gb-dalvik-heap.patch"

die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
have() { command -v "$1" >/dev/null 2>&1 || die "Missing required command: $1"; }

preflight() {
  have repo
  have git
  have python3
  [[ "$(uname -m)" == x86_64 ]] || die "Android build host must be x86_64 Linux."
  [[ "$(uname -s)" == Linux ]] || die "Android build host must be Linux."
  local mem_kb disk_kb
  mem_kb="$(awk '/MemTotal/ {print $2}' /proc/meminfo)"
  disk_kb="$(df -Pk "$HOME" | awk 'NR==2 {print $4}')"
  printf 'Host: %s %s\n' "$(uname -s)" "$(uname -m)"
  printf 'RAM: %.1f GiB\n' "$(awk -v n="$mem_kb" 'BEGIN {print n/1048576}')"
  printf 'Free disk at HOME: %.1f GiB\n' "$(awk -v n="$disk_kb" 'BEGIN {print n/1048576}')"
  (( mem_kb >= 67108864 )) || die "Need at least 64 GiB RAM; refusing full source sync/build."
  (( disk_kb >= 419430400 )) || die "Need at least 400 GiB free disk; refusing full source sync/build."
  [[ -f "$MANIFEST" ]] || die "Pinned camellia local manifest missing: $MANIFEST"
  [[ -f "$HEAP_PATCH" ]] || die "4GB Dalvik patch missing: $HEAP_PATCH"
  printf 'PRE-FLIGHT PASS: host meets the conservative build gate.\n'
}

sync_tree() {
  preflight
  mkdir -p "$TOP"
  cd "$TOP"
  if [[ ! -d "$TOP/.repo" ]]; then
    repo init -u https://github.com/LineageOS/android.git -b lineage-23.2 --git-lfs
  fi
  mkdir -p "$TOP/.repo/local_manifests"
  install -m 0644 "$MANIFEST" "$TOP/.repo/local_manifests/camellia.xml"
  repo sync -c --no-clone-bundle --no-tags -j8
  printf 'SOURCE SYNC COMPLETE. No proprietary blobs or donor binaries were inserted.\n'
}

integrate_tree() {
  [[ -d "$TOP/.repo" ]] || die "Source tree not found; run sync first."
  local target="$TOP/device/xiaomi/camellia"
  [[ -d "$target" ]] || die "Camellia device tree missing."

  if ! grep -q 'phone-xhdpi-4096-dalvik-heap.mk' "$target/device.mk"; then
    (cd "$TOP" && git apply --check "$HEAP_PATCH") || die "4GB heap patch does not match this pinned device tree; no patch applied."
    (cd "$TOP" && git apply "$HEAP_PATCH")
    printf 'Applied 4GB Dalvik heap profile.\n'
  else
    printf '4GB Dalvik heap profile already present; skipping.\n'
  fi

  apply_shared_patch() {
    local project="$1" patch_name="$2" patch_file="$target/patches/$patch_name"
    [[ -d "$TOP/$project" ]] || die "Shared project missing: $project"
    [[ -f "$patch_file" ]] || die "Required device patch missing: $patch_file"
    if git -C "$TOP/$project" apply --reverse --check -p1 "$patch_file" >/dev/null 2>&1; then
      printf 'Already applied: %s\n' "$patch_name"
      return
    fi
    git -C "$TOP/$project" apply --check -p1 "$patch_file" || die "Patch context conflict: $patch_name in $project"
    git -C "$TOP/$project" apply -p1 "$patch_file"
    printf 'Applied: %s -> %s\n' "$patch_name" "$project"
  }

  # Six patches with clean apply-check results, applied in disposable CI first.
  apply_shared_patch packages/modules/Bluetooth bluetooth_a2dp_reconnect_after_profile_drop.patch
  apply_shared_patch packages/modules/Wifi wifi_countrycode_chip_fallback.patch
  apply_shared_patch packages/modules/Wifi wifi_softap_share_sta_channel.patch
  apply_shared_patch frameworks/av codec2_mtk_dequeue_fence_leak.patch
  apply_shared_patch packages/apps/FMRadio fmradio_rds_lp64_struct.patch
  apply_shared_patch hardware/interfaces sensors_multihal_vendor_type.patch

  for project in packages/modules/Bluetooth packages/modules/Wifi frameworks/av packages/apps/FMRadio hardware/interfaces; do
    git -C "$TOP/$project" diff --check || die "Whitespace validation failed in $project"
  done

  printf 'Deferred: bluetooth_mtk_sniff_subrating.patch (global feature disable); bluetooth_mtk_stray_command_response.patch (HCI assertion behavior); wifi_mtk_configurechip_quirk.patch (wrong shared layer); livedisplay_sysfs_se_value.patch (needs Soong config parameterization).\n'
  printf 'STOP: extract proprietary India blobs from exact M2103K19I stock firmware/device using device/xiaomi/camellia/extract-files.py.\n'
  printf 'STOP: confirm India HWC/SKU and exact stock fingerprints before identity changes/build.\n'
}

build_tree() {
  preflight
  [[ -f "$TOP/build/envsetup.sh" ]] || die "Source tree not synced."
  [[ -d "$TOP/vendor/xiaomi/camellia" || -d "$TOP/vendor/xiaomi" ]] || die "Vendor blobs missing. Extract from the exact India stock firmware/device first."
  cd "$TOP"
  source build/envsetup.sh
  lunch lineage_camellia-bp4a-userdebug
  mka bacon
}

case "${1:-}" in
  preflight) preflight ;;
  sync) sync_tree ;;
  integrate) integrate_tree ;;
  build) build_tree ;;
  *) echo "Usage: $0 {preflight|sync|integrate|build}"; exit 2 ;;
esac
