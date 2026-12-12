#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TOP="${CAMELLIA_TOP:-$HOME/android/lineage-camellia}"
STOCK_SOURCE="${CAMELLIA_STOCK_SOURCE:-}"
PATCH_DIR="$PROJECT_ROOT/hyperos3-camellia/patches"
MANIFEST_DIR="$PROJECT_ROOT/hyperos3-camellia/local_manifests"
DEVICE="$TOP/device/xiaomi/camellia"
OUT="$TOP/out/target/product/camellia"

die() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

need() {
  command -v "$1" >/dev/null 2>&1 || die "Missing required command: $1"
}

preflight() {
  [[ "$(uname -s)" == Linux ]] || die "Build host must be Linux."
  [[ "$(uname -m)" == x86_64 ]] || die "Build host must be x86_64."
  need repo
  need git
  need python3
  need sha256sum
  need awk
  need df
  mkdir -p "$TOP"
  local ram_kb free_kb
  ram_kb="$(awk '/MemTotal/ {print $2}' /proc/meminfo)"
  free_kb="$(df -Pk "$TOP" | awk 'NR==2 {print $4}')"
  (( ram_kb >= 67108864 )) || die "At least 64 GiB RAM is required."
  (( free_kb >= 419430400 )) || die "At least 400 GiB free disk is required at $TOP."
  [[ -s "$MANIFEST_DIR/camellia.xml" ]] || die "Missing pinned device/kernel/vendor manifest."
  [[ -s "$MANIFEST_DIR/camellia-ui.xml" ]] || die "Missing pinned SystemUI/Settings manifest."
  for n in 0001-camellia-4gb-dalvik-heap.patch 0002-camellia-india-product-identity.patch 0003-camellia-india-extraction-switch.patch 0004-systemui-vendor-overlayable-ui-style.patch 0005-settings-vendor-overlayable-ui-style.patch 0006-camellia-hyperos-style-rro-resources.patch 0007-camellia-hyperos-control-center-compose.patch; do
    [[ -s "$PATCH_DIR/$n" ]] || die "Missing patch: $n"
  done
  printf 'PASS: x86_64 Linux host, RAM and free-disk gates\n'
}

sync_sources() {
  preflight
  cd "$TOP"
  repo init -u https://github.com/LineageOS/android.git -b lineage-23.2 --git-lfs
  mkdir -p "$TOP/.repo/local_manifests"
  install -m 0644 "$MANIFEST_DIR/camellia.xml" "$TOP/.repo/local_manifests/camellia.xml"
  install -m 0644 "$MANIFEST_DIR/camellia-ui.xml" "$TOP/.repo/local_manifests/camellia-ui.xml"
  repo sync -c --no-clone-bundle --no-tags -j8

  assert_revision() {
    local project="$1" expected="$2" actual
    actual="$(git -C "$TOP/$project" rev-parse HEAD)"
    [[ "$actual" == "$expected" ]] || die "Unexpected revision for $project: $actual (expected $expected)"
  }
  assert_revision frameworks/base 9267ac4a5fd7a2480466c486f956b5c1698b147d
  assert_revision packages/apps/Settings 252409ee930c9f002fe63f7abc339cb61897e63a
  assert_revision device/xiaomi/camellia b66891910372565684035903164a1aadb916cd69
  assert_revision kernel/xiaomi/camellia 2c7bbf580bee5d0848cb8a9f29110ca629533d99
  assert_revision kernel/xiaomi/vendor edb6d7d434f6ba43f669c1efedcc64d79312ecb9
  assert_revision device/mediatek/sepolicy_vndr b1c50f4903504168e7bd0e32b44c72d139d38d09
  assert_revision hardware/mediatek 68f9be72a32bca66e7c63d69e9739b18f13c8b48
  assert_revision hardware/xiaomi 942fd15e260a1fe75121038fe45c2f5bd0646be4
  assert_revision vendor/mediatek/ims 32a265afc6a297b20e8c8a4c870133de0e188884
  assert_revision system/sepolicy 885cc500f6078a766d1f6def5ce4c06c55841773
  printf 'PASS: pinned LineageOS 23.2 and camellia source sync\n'
}

apply_one() {
  local target="$1" strip="$2" patch="$3"
  [[ -d "$target" ]] || die "Patch target missing: $target"
  if git -C "$target" apply --reverse --check "-p$strip" "$PATCH_DIR/$patch" >/dev/null 2>&1; then
    printf 'Already applied: %s\n' "$patch"
    return
  fi
  git -C "$target" apply --check "-p$strip" "$PATCH_DIR/$patch"
  git -C "$target" apply "-p$strip" "$PATCH_DIR/$patch"
  printf 'Applied: %s\n' "$patch"
}

apply_patches() {
  [[ -d "$TOP/.repo" ]] || die "Run sync first."
  # Device-tree patches 0001-0003 carry Android-source-root paths.
  apply_one "$TOP" 1 0001-camellia-4gb-dalvik-heap.patch
  apply_one "$TOP" 1 0002-camellia-india-product-identity.patch
  apply_one "$TOP" 1 0003-camellia-india-extraction-switch.patch
  apply_one "$TOP/frameworks/base" 1 0004-systemui-vendor-overlayable-ui-style.patch
  apply_one "$TOP/packages/apps/Settings" 1 0005-settings-vendor-overlayable-ui-style.patch
  # Patch 0006 is relative to the device-tree repository root.
  apply_one "$DEVICE" 1 0006-camellia-hyperos-style-rro-resources.patch
  apply_one "$TOP/frameworks/base" 1 0007-camellia-hyperos-control-center-compose.patch

  install -m 0644 "$PROJECT_ROOT/hyperos3-camellia/proprietary-files-india.txt" "$DEVICE/proprietary-files-india.txt"
  git -C "$TOP" diff --check
  git -C "$TOP/frameworks/base" diff --check
  git -C "$TOP/packages/apps/Settings" diff --check
  git -C "$DEVICE" diff --check
  grep -Fq 'phone-xhdpi-4096-dalvik-heap.mk' "$DEVICE/device.mk" || die "4GB Dalvik heap patch not present."
  grep -Fq 'PRODUCT_MODEL := M2103K19I' "$DEVICE/lineage_camellia_in.mk" || die "India M2103K19I product variant missing."
  printf 'PASS: all seven source patches applied\n'
}

prepare_india_blobs() {
  [[ -f "$DEVICE/extract-files.py" ]] || die "Pinned camellia extraction script missing."
  [[ -s "$DEVICE/proprietary-files-india.txt" ]] || die "India proprietary-files list missing."
  if [[ -n "$STOCK_SOURCE" ]]; then
    [[ -d "$STOCK_SOURCE" ]] || die "CAMELLIA_STOCK_SOURCE must be an extracted India TKSINXM firmware dump directory."
    (
      cd "$DEVICE"
      CAMELLIA_INDIA_BLOBS=1 python3 extract-files.py --src "$STOCK_SOURCE"
    )
  fi

  local blob_root="$TOP/vendor/xiaomi/camellia/proprietary"
  [[ -d "$blob_root" ]] || die "India stock blobs not extracted. Set CAMELLIA_STOCK_SOURCE to the exact M2103K19I V14.0.6.0.TKSINXM firmware dump."
  [[ -s "$TOP/vendor/xiaomi/camellia/BoardConfigVendor.mk" ]] || die "Generated camellia vendor makefiles are missing."
  [[ -s "$TOP/vendor/mediatek/ims/proprietary/system/priv-app/ImsService/ImsService.apk" ]] || die "Pinned MediaTek IMS service APK is missing."
  python3 "$PROJECT_ROOT/tools/verify-camellia-india-connectivity-firmware.py" --root "$blob_root"
  printf 'PASS: exact India connectivity firmware hashes and pinned IMS service\n'
}

build_rom() {
  [[ -f "$TOP/build/envsetup.sh" ]] || die "Android source tree missing; run sync first."
  [[ -f "$DEVICE/lineage_camellia_in.mk" ]] || die "India product variant missing; apply patches first."
  [[ -f "$TOP/vendor/xiaomi/camellia/BoardConfigVendor.mk" ]] || die "India proprietary vendor tree missing."
  grep -Fq 'phone-xhdpi-4096-dalvik-heap.mk' "$DEVICE/device.mk" || die "4GB Dalvik heap profile not active."

  grep -Fq 'include device/mediatek/sepolicy_vndr/SEPolicy.mk' "$DEVICE/BoardConfig.mk" || die "Pinned MTK vendor SELinux policy include missing."
  grep -Fq 'BOARD_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/vendor' "$DEVICE/BoardConfig.mk" || die "Camellia vendor SELinux policy directory missing."
  if grep -RniE 'androidboot\.selinux=permissive|selinux=permissive' "$DEVICE" "$TOP/device/mediatek/sepolicy_vndr" "$TOP/vendor/xiaomi/camellia" 2>/dev/null; then
    die "A permissive SELinux override was found; refusing to build."
  fi

  cd "$TOP"
  source build/envsetup.sh
  lunch lineage_camellia_in-bp4a-userdebug
  m sepolicy
  printf 'PASS: SELinux policy build completed; no permissive override is configured\n'
  m SystemUI
  printf 'PASS: SystemUI smoke build completed\n'
  mka bacon

  mkdir -p "$OUT"
  find "$OUT" -maxdepth 1 -type f -name '*.zip' -print0 | sort -z | xargs -0 -r sha256sum > "$OUT/SHA256SUMS"
  [[ -s "$OUT/SHA256SUMS" ]] || die "No OTA ZIP was produced; SHA256SUMS was not generated."
  printf 'ROM build complete. Checksums: %s/SHA256SUMS\n' "$OUT"
}

case "${1:-all}" in
  preflight) preflight ;;
  sync) sync_sources ;;
  patches) apply_patches ;;
  blobs) prepare_india_blobs ;;
  build) build_rom ;;
  all)
    preflight
    sync_sources
    apply_patches
    prepare_india_blobs
    build_rom
    ;;
  *)
    echo "Usage: $0 {preflight|sync|patches|blobs|build|all}" >&2
    exit 2
    ;;
esac
