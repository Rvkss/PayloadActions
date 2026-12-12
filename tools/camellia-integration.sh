#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TOP="${CAMELLIA_TOP:-$HOME/android/camellia}"
MANIFEST="$ROOT/hyperos3-camellia/local_manifests/camellia.xml"
HEAP_PATCH="$ROOT/hyperos3-camellia/patches/0001-camellia-4gb-dalvik-heap.patch"
INDIA_PATCH="$ROOT/hyperos3-camellia/patches/0002-camellia-india-product-identity.patch"
EXTRACT_PATCH="$ROOT/hyperos3-camellia/patches/0003-camellia-india-extraction-switch.patch"
INDIA_LIST="$ROOT/hyperos3-camellia/proprietary-files-india.txt"
INDIA_LIST_VALIDATOR="$ROOT/tools/validate-camellia-india-proprietary-list.py"
INDIA_BLOB_VERIFIER="$ROOT/tools/verify-camellia-india-connectivity-firmware.py"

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
  local disk_path="$TOP"
  while [[ ! -d "$disk_path" ]]; do disk_path="$(dirname "$disk_path")"; done
  disk_kb="$(df -Pk "$disk_path" | awk 'NR==2 {print $4}')"
  printf 'Host: %s %s\n' "$(uname -s)" "$(uname -m)"
  printf 'RAM: %.1f GiB\n' "$(awk -v n="$mem_kb" 'BEGIN {print n/1048576}')"
  printf 'Free disk at source path: %.1f GiB\n' "$(awk -v n="$disk_kb" 'BEGIN {print n/1048576}')"
  (( mem_kb >= 67108864 )) || die "Need at least 64 GiB RAM; refusing full source sync/build."
  (( disk_kb >= 419430400 )) || die "Need at least 400 GiB free disk; refusing full source sync/build."
  [[ -f "$MANIFEST" ]] || die "Pinned camellia local manifest missing: $MANIFEST"
  [[ -f "$HEAP_PATCH" ]] || die "4GB Dalvik patch missing: $HEAP_PATCH"
  [[ -f "$INDIA_PATCH" ]] || die "India product identity patch missing: $INDIA_PATCH"
  [[ -f "$EXTRACT_PATCH" ]] || die "India extraction selector patch missing: $EXTRACT_PATCH"
  [[ -f "$INDIA_LIST" ]] || die "India proprietary source list missing: $INDIA_LIST"
  [[ -f "$INDIA_LIST_VALIDATOR" ]] || die "India list validator missing: $INDIA_LIST_VALIDATOR"
  [[ -f "$INDIA_BLOB_VERIFIER" ]] || die "India firmware verifier missing: $INDIA_BLOB_VERIFIER"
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

  if [[ ! -f "$target/lineage_camellia_in.mk" ]] || ! grep -q 'lineage_camellia_in-bp4a-userdebug' "$target/AndroidProducts.mk"; then
    (cd "$TOP" && git apply --check "$INDIA_PATCH") || die "India product identity patch does not match this pinned device tree; no patch applied."
    (cd "$TOP" && git apply "$INDIA_PATCH")
    printf 'Applied India M2103K19I product target and partition identity policy.\n'
  else
    printf 'India M2103K19I product target already present; skipping.\n'
  fi

  if ! grep -q 'CAMELLIA_INDIA_BLOBS' "$target/extract-files.py"; then
    (cd "$TOP" && git apply --check "$EXTRACT_PATCH") || die "India extraction selector patch does not match this pinned device tree."
    (cd "$TOP" && git apply "$EXTRACT_PATCH")
    printf 'Applied opt-in India proprietary-list selector.\n'
  else
    printf 'India extraction selector already present; skipping.\n'
  fi
  install -m 0644 "$INDIA_LIST" "$target/proprietary-files-india.txt"
  python3 "$INDIA_LIST_VALIDATOR" --base "$target/proprietary-files.txt" --india "$target/proprietary-files-india.txt"

  assert_revision() {
    local project="$1" expected="$2" actual
    actual="$(git -C "$TOP/$project" rev-parse HEAD)"
    [[ "$actual" == "$expected" ]] || die "Unexpected source revision for $project: $actual (expected $expected)"
  }

  # The six reviewed patch projects must match the revisions recorded in the pinned manifest.
  assert_revision packages/modules/Bluetooth 52cfc06f1464df726c11b47b7ad764ebc5b8f0bf
  assert_revision packages/modules/Wifi 6629ba6a3d04fa7c43e803b824ee5acdfd79867e
  assert_revision frameworks/av 132526da922d3a8c0163f8b840ce00006bb149d3
  assert_revision packages/apps/FMRadio 04898d4503ca755be7fa12022cc84a00968aee45
  assert_revision hardware/lineage/interfaces 805d25348106e8cc6f378c0b153789f3cf8da667
  assert_revision hardware/interfaces 82c9b52a80f1a7bd9cd6797d52d586334bfa6a0d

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
  printf 'MANUAL STEP: after confirming the exact TKSINXM archive, run CAMELLIA_INDIA_BLOBS=1 python3 device/xiaomi/camellia/extract-files.py /absolute/path/to/extracted/TKSINXM --extract-factory.\n'
  printf 'No blob extraction was performed by this script. The build command will refuse to proceed until all eleven India regional firmware/audio hashes pass.\n'
}

build_tree() {
  preflight
  [[ -f "$TOP/build/envsetup.sh" ]] || die "Source tree not synced."
  grep -q 'phone-xhdpi-4096-dalvik-heap.mk' "$TOP/device/xiaomi/camellia/device.mk" || die "4GB Dalvik profile is not integrated; run integrate first."
  [[ -f "$TOP/device/xiaomi/camellia/lineage_camellia_in.mk" ]] || die "India M2103K19I product target is not integrated; run integrate first."
  grep -q 'lineage_camellia_in-bp4a-userdebug' "$TOP/device/xiaomi/camellia/AndroidProducts.mk" || die "India lunch target is missing."
  [[ -f "$TOP/device/xiaomi/camellia/proprietary-files-india.txt" ]] || die "India blob source list is missing; run integrate first."
  grep -q 'CAMELLIA_INDIA_BLOBS' "$TOP/device/xiaomi/camellia/extract-files.py" || die "India extraction selector is missing; run integrate first."
  python3 "$INDIA_LIST_VALIDATOR" --base "$TOP/device/xiaomi/camellia/proprietary-files.txt" --india "$TOP/device/xiaomi/camellia/proprietary-files-india.txt"
  [[ -d "$TOP/vendor/xiaomi/camellia/proprietary" ]] || die "India proprietary blobs are not extracted. Use the exact TKSINXM stock source with CAMELLIA_INDIA_BLOBS=1."
  python3 "$INDIA_BLOB_VERIFIER" --root "$TOP/vendor/xiaomi/camellia/proprietary"
  for spec in \
    "packages/modules/Bluetooth bluetooth_a2dp_reconnect_after_profile_drop.patch" \
    "packages/modules/Wifi wifi_countrycode_chip_fallback.patch" \
    "packages/modules/Wifi wifi_softap_share_sta_channel.patch" \
    "frameworks/av codec2_mtk_dequeue_fence_leak.patch" \
    "packages/apps/FMRadio fmradio_rds_lp64_struct.patch" \
    "hardware/interfaces sensors_multihal_vendor_type.patch"; do
    read -r project patch_name <<< "$spec"
    git -C "$TOP/$project" apply --reverse --check -p1 "$TOP/device/xiaomi/camellia/patches/$patch_name" >/dev/null 2>&1 || die "Required patch is not applied: $patch_name"
  done
  cd "$TOP"
  source build/envsetup.sh
  lunch lineage_camellia_in-bp4a-userdebug
  mka bacon
}

case "${1:-}" in
  preflight) preflight ;;
  sync) sync_tree ;;
  integrate) integrate_tree ;;
  build) build_tree ;;
  *) echo "Usage: $0 {preflight|sync|integrate|build}"; exit 2 ;;
esac
