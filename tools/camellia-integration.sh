#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TOP="${CAMELLIA_TOP:-$HOME/android/camellia}"
MANIFEST="$ROOT/hyperos3-camellia/local_manifests/camellia.xml"
HEAP_PATCH="$ROOT/hyperos3-camellia/patches/0001-camellia-4gb-dalvik-heap.patch"
INDIA_PRODUCT_PATCH="$ROOT/hyperos3-camellia/patches/0002-camellia-india-product-identity.patch"
INDIA_IDENTITY_CAPTURE="$ROOT/hyperos3-camellia/USER_DEVICE_INDIA_IDENTITY_CAPTURE_2026-12-12.md"
INDIA_VENDOR_IDENTITY_RESOLUTION="$ROOT/hyperos3-camellia/INDIA_VENDOR_FINGERPRINT_RECONCILIATION_2026-12-12.md"
INDIA_SWITCH_PATCH="$ROOT/hyperos3-camellia/patches/0003-camellia-india-extraction-switch.patch"
INDIA_BLOB_VERIFY="$ROOT/tools/verify-camellia-india-connectivity-firmware.py"
INDIA_LIST_VALIDATE="$ROOT/tools/validate-camellia-india-proprietary-list.py"
INDIA_LIST="$ROOT/hyperos3-camellia/proprietary-files-india.txt"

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
  [[ -d "$disk_path" ]] || disk_path="$(dirname "$TOP")"
  disk_kb="$(df -Pk "$disk_path" | awk 'NR==2 {print $4}')"
  printf 'Host: %s %s\n' "$(uname -s)" "$(uname -m)"
  printf 'RAM: %.1f GiB\n' "$(awk -v n="$mem_kb" 'BEGIN {print n/1048576}')"
  printf 'Free disk at source path: %.1f GiB\n' "$(awk -v n="$disk_kb" 'BEGIN {print n/1048576}')"
  (( mem_kb >= 67108864 )) || die "Need at least 64 GiB RAM; refusing full source sync/build."
  (( disk_kb >= 419430400 )) || die "Need at least 400 GiB free disk; refusing full source sync/build."
  [[ -f "$MANIFEST" ]] || die "Pinned camellia local manifest missing: $MANIFEST"
  [[ -f "$HEAP_PATCH" ]] || die "4GB Dalvik patch missing: $HEAP_PATCH"
  [[ -f "$INDIA_PRODUCT_PATCH" ]] || die "India product identity patch missing: $INDIA_PRODUCT_PATCH"
  [[ -f "$INDIA_IDENTITY_CAPTURE" ]] || die "Read-only India handset identity evidence missing."
  [[ -f "$INDIA_VENDOR_IDENTITY_RESOLUTION" ]] || die "India vendor fingerprint reconciliation gate missing."
  [[ -f "$INDIA_SWITCH_PATCH" ]] || die "India extraction selector patch missing: $INDIA_SWITCH_PATCH"
  [[ -f "$INDIA_BLOB_VERIFY" ]] || die "India firmware hash verifier missing: $INDIA_BLOB_VERIFY"
  [[ -f "$INDIA_LIST_VALIDATE" ]] || die "India proprietary-list validator missing: $INDIA_LIST_VALIDATE"
  [[ -f "$INDIA_LIST" ]] || die "India proprietary list missing: $INDIA_LIST"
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

  grep -Fq '| `ro.boot.hwc` | `India` |' "$INDIA_IDENTITY_CAPTURE" || die "Captured handset HWC is not India."
  grep -Fq '| `ro.boot.product.hardware.sku` | `camellia` |' "$INDIA_IDENTITY_CAPTURE" || die "Captured handset SKU is not camellia."
  grep -Fq 'Redmi/camellia_in/camellia:13/TP1A.220624.014/V14.0.6.0.TKSINXM:user/release-keys' "$INDIA_IDENTITY_CAPTURE" || die "Captured India product fingerprint is missing."
  grep -Fq 'Redmi/camellia_in/camellia:12/SP1A.210812.016/V14.0.6.0.TKSINXM:user/release-keys' "$INDIA_IDENTITY_CAPTURE" || die "Captured India vendor fingerprint is missing."
  if git -C "$TOP" apply --reverse --check "$INDIA_PRODUCT_PATCH" >/dev/null 2>&1; then
    printf 'India product identity patch already applied; skipping.\n'
  else
    git -C "$TOP" apply --check "$INDIA_PRODUCT_PATCH" || die "India product identity patch does not match the pinned device tree."
    git -C "$TOP" apply "$INDIA_PRODUCT_PATCH"
    printf 'Applied India M2103K19I product variant using captured partition identities.\n'
  fi

  python3 "$INDIA_LIST_VALIDATE" --base "$target/proprietary-files.txt" --india "$INDIA_LIST" || die "India proprietary list differs from the pinned Global base."
  local extractor="$target/extract-files.py"
  [[ -f "$extractor" ]] || die "Camellia extraction script missing."
  if git -C "$TOP" apply --reverse --check "$INDIA_SWITCH_PATCH" >/dev/null 2>&1; then
    printf 'India extraction selector already applied; skipping.\n'
  else
    git -C "$TOP" apply --check "$INDIA_SWITCH_PATCH" || die "India extraction selector does not match the pinned device tree."
    git -C "$TOP" apply "$INDIA_SWITCH_PATCH"
    printf 'Applied guarded India extraction selector. Set CAMELLIA_INDIA_BLOBS=1 explicitly when extracting TKSINXM blobs.\n'
  fi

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
  assert_revision tools/extract-utils 44e3b07397a339c2721c637e40cb73159c78ad46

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
  grep -q 'phone-xhdpi-4096-dalvik-heap.mk' "$TOP/device/xiaomi/camellia/device.mk" || die "4GB Dalvik profile is not integrated; run integrate first."
  [[ "$(git -C "$TOP/tools/extract-utils" rev-parse HEAD)" == "44e3b07397a339c2721c637e40cb73159c78ad46" ]] || die "extract-utils revision differs from the validated India selector API pin."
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
  local india_blob_root="$TOP/vendor/xiaomi/camellia/proprietary"
  [[ -d "$india_blob_root" ]] || die "Exact camellia proprietary extraction output missing: $india_blob_root"
  [[ -f "$ROOT/hyperos3-camellia/proprietary-files-india.txt" ]] || die "India proprietary list missing."
  python3 "$INDIA_BLOB_VERIFY" --root "$india_blob_root" || die "India TKSINXM connectivity firmware hash gate failed."
  local india_product="$TOP/device/xiaomi/camellia/lineage_camellia_in.mk"
  [[ -f "$india_product" ]] || die "India product variant is not integrated; refusing to build Global lineage_camellia."
  grep -Fq 'lineage_camellia_in-bp4a-userdebug' "$TOP/device/xiaomi/camellia/AndroidProducts.mk" || die "India userdebug lunch target is not declared."
  grep -Fq 'PRODUCT_MODEL := M2103K19I' "$india_product" || die "India product model identity is not explicit."
  grep -Fq 'PRODUCT_NAME := lineage_camellia_in' "$india_product" || die "India product name is not explicit."
  grep -Fq 'ro.product.mod_device=camellia_in_global' "$india_product" || die "India product mod-device identity is not explicit."
  grep -Fq 'ro.product.mod_device=camellia_in_global' "$india_product" || die "India mod-device identity is not explicit."
  grep -Fq 'STATUS: VERIFIED' "$INDIA_VENDOR_IDENTITY_RESOLUTION" || die "India vendor fingerprint differs between runtime capture and stock partition audit; reconcile before building."
  local expected_vendor_fp
  expected_vendor_fp="$(sed -n 's/^VERIFIED_VENDOR_FINGERPRINT=//p' "$INDIA_VENDOR_IDENTITY_RESOLUTION")"
  [[ -n "$expected_vendor_fp" ]] || die "Verified vendor fingerprint value is missing."
  cd "$TOP"
  source build/envsetup.sh
  lunch lineage_camellia_in-bp4a-userdebug
  mka bacon
  local built_vendor_prop="$TOP/out/target/product/camellia/vendor/build.prop"
  [[ -f "$built_vendor_prop" ]] || die "Built vendor/build.prop missing; cannot verify partition identity."
  grep -Fq "ro.vendor.build.fingerprint=$expected_vendor_fp" "$built_vendor_prop" || die "Generated vendor fingerprint does not match the reconciled India stock value."
}

case "${1:-}" in
  preflight) preflight ;;
  sync) sync_tree ;;
  integrate) integrate_tree ;;
  build) build_tree ;;
  *) echo "Usage: $0 {preflight|sync|integrate|build}"; exit 2 ;;
esac
