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
  (( mem_kb >= 62914560 )) || die "Need at least 60 GiB RAM (project gate: 64 GiB); refusing full source sync/build."
  (( disk_kb >= 419430400 )) || die "Need at least 400 GiB free disk; refusing full source sync/build."
  [[ -f "$MANIFEST" ]] || die "Pinned camellia local manifest missing: $MANIFEST"
  [[ -f "$HEAP_PATCH" ]] || die "4GB Dalvik patch missing: $HEAP_PATCH"
  printf 'PRE-FLIGHT PASS: host meets the conservative build gate.\n'
}

sync_tree() {
  preflight
  mkdir -p "$TOP"
  if [[ ! -d "$TOP/.repo" ]]; then
    repo init -u https://github.com/LineageOS/android.git -b lineage-23.2 --git-lfs -d "$TOP"
  fi
  mkdir -p "$TOP/.repo/local_manifests"
  install -m 0644 "$MANIFEST" "$TOP/.repo/local_manifests/camellia.xml"
  repo -C "$TOP" sync -c --no-clone-bundle --no-tags -j8
  mkdir -p "$TOP/prebuilts/clang/host/linux-x86-r383902"
  touch "$TOP/prebuilts/clang/host/linux-x86-r383902/.find-ignore"
  printf 'SOURCE SYNC COMPLETE. No proprietary blobs or donor binaries were inserted.\n'
}

integrate_tree() {
  [[ -d "$TOP/.repo" ]] || die "Source tree not found; run sync first."
  [[ -d "$TOP/device/xiaomi/camellia/.git" || -d "$TOP/device/xiaomi/camellia" ]] || die "Camellia device tree missing."
  local target="$TOP/device/xiaomi/camellia"
  git -C "$target" apply --check "$HEAP_PATCH" || die "4GB heap patch does not match this pinned device tree; no patch applied."
  git -C "$target" apply "$HEAP_PATCH"
  printf 'Applied only the reviewed 4GB Dalvik heap patch.\n'
  printf 'STOP: shared Wi-Fi/Bluetooth/LiveDisplay/sensors/codec2/FMRadio patches still require per-project git apply --check and maintainer review.\n'
  printf 'STOP: extract proprietary India blobs from the exact M2103K19I stock firmware/device using device/xiaomi/camellia/extract-files.py.\n'
  printf 'STOP: resolve SKU/model/fingerprint/RSC identity before build.\n'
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
