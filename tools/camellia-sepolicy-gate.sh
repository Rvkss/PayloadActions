#!/usr/bin/env bash
# Non-destructive target SELinux gate for camellia Android 16.
# Run from the Android source root after a FULL qualified source sync.
# This script never edits policy sources and never flashes a device.
set -Eeuo pipefail

TOP="$(pwd -P)"
REPORT="${SEPOLICY_GATE_REPORT:-$TOP/camellia-sepolicy-gate.txt}"
EXPECTED_DEVICE_TREE="b66891910372565684035903164a1aadb916cd69"
EXPECTED_VENDOR_SEPOLICY="b1c50f4903504168e7bd0e32b44c72d139d38d09"
EXPECTED_SYSTEM_SEPOLICY="885cc500f6078a766d1f6def5ce4c06c55841773"
PRODUCT="lineage_camellia_in-bp4a-userdebug"
FAILED=0

fail() { echo "BLOCKED: $*" | tee -a "$REPORT"; FAILED=1; }
pass() { echo "PASS: $*" | tee -a "$REPORT"; }
section() { printf '\n## %s\n' "$*" | tee -a "$REPORT"; }

: > "$REPORT"
{
  echo "# Camellia Android 16 SELinux compile/neverallow gate"
  echo "UTC: $(date -u +%FT%TZ)"
  echo "TOP: $TOP"
  echo "Product: $PRODUCT"
  echo "Policy inputs are read-only; no policy edits are performed."
} | tee -a "$REPORT"

section "Source tree and pinned revisions"
for p in build device/xiaomi/camellia device/mediatek/sepolicy_vndr system/sepolicy; do
  if [[ ! -d "$TOP/$p/.git" && ! -f "$TOP/$p/.git" ]]; then
    fail "missing git project: $p"
  else
    sha="$(git -C "$TOP/$p" rev-parse HEAD 2>/dev/null || true)"
    echo "$p HEAD=$sha" | tee -a "$REPORT"
    [[ -n "$sha" ]] || fail "cannot resolve HEAD for $p"
  fi
done

actual_device="$(git -C "$TOP/device/xiaomi/camellia" rev-parse HEAD 2>/dev/null || true)"
actual_vendor_policy="$(git -C "$TOP/device/mediatek/sepolicy_vndr" rev-parse HEAD 2>/dev/null || true)"
[[ "$actual_device" == "$EXPECTED_DEVICE_TREE" ]] && pass "camellia device tree pinned revision" || fail "device tree revision mismatch: expected $EXPECTED_DEVICE_TREE got ${actual_device:-MISSING}"
[[ "$actual_vendor_policy" == "$EXPECTED_VENDOR_SEPOLICY" ]] && pass "MediaTek vendor sepolicy pinned revision" || fail "vendor sepolicy revision mismatch: expected $EXPECTED_VENDOR_SEPOLICY got ${actual_vendor_policy:-MISSING}"

actual_system_policy="$(git -C "$TOP/system/sepolicy" rev-parse HEAD 2>/dev/null || true)"
[[ "$actual_system_policy" == "$EXPECTED_SYSTEM_SEPOLICY" ]] && pass "system/sepolicy pinned revision" || fail "system/sepolicy revision mismatch: expected $EXPECTED_SYSTEM_SEPOLICY got ${actual_system_policy:-MISSING}"
if [[ -n "${SYSTEM_SEPOLICY_SHA:-}" && "$SYSTEM_SEPOLICY_SHA" != "$EXPECTED_SYSTEM_SEPOLICY" ]]; then
  fail "supplied SYSTEM_SEPOLICY_SHA conflicts with manifest pin $EXPECTED_SYSTEM_SEPOLICY"
fi

section "Required build inputs"
for f in build/envsetup.sh device/xiaomi/camellia/BoardConfig.mk device/xiaomi/camellia/AndroidProducts.mk device/xiaomi/camellia/lineage_camellia_in.mk device/mediatek/sepolicy_vndr/SEPolicy.mk; do
  [[ -f "$TOP/$f" ]] && pass "present: $f" || fail "missing required input: $f"
done
if [[ -f "$TOP/device/mediatek/sepolicy_vndr/base/vendor/ipsec_mon.te" ]]; then
  pass "existing ipsec_mon policy source present (not modified)"
else
  fail "expected existing ipsec_mon policy source missing"
fi
if [[ -f "$TOP/device/mediatek/sepolicy_vndr/base/vendor/file_contexts" ]] && grep -Fq 'ipsec_mon_exec' "$TOP/device/mediatek/sepolicy_vndr/base/vendor/file_contexts"; then
  pass "ipsec_mon file-context declaration present"
else
  fail "ipsec_mon file-context declaration absent"
fi

section "Cleanliness and product selection"
if [[ -n "$(git -C "$TOP/device/xiaomi/camellia" status --porcelain -- sepolicy BoardConfig.mk)" ]]; then
  fail "device-tree policy/BoardConfig inputs have local modifications; refusing ambiguous policy inputs"
else
  pass "device-tree sepolicy and BoardConfig inputs clean (India product patch files may remain applied)"
fi
if [[ -n "$(git -C "$TOP/device/mediatek/sepolicy_vndr" status --porcelain)" ]]; then
  fail "vendor sepolicy worktree has local modifications; refusing to compile ambiguous inputs"
else
  pass "vendor sepolicy worktree clean"
fi
if ! grep -RqsF "$PRODUCT" "$TOP/device/xiaomi/camellia"; then
  fail "India product $PRODUCT not found in camellia device tree"
else
  pass "India product declaration found"
fi

if [[ "$FAILED" -ne 0 ]]; then
  echo "RESULT=BLOCKED_PREREQUISITES" | tee -a "$REPORT"
  exit 2
fi

section "Android 16 policy build"
if [[ ! -x "$TOP/build/soong/soong_ui.bash" ]]; then
  fail "Soong build entrypoint missing"
  echo "RESULT=BLOCKED_BUILD_SYSTEM" | tee -a "$REPORT"
  exit 2
fi

# Build only the policy target; no images, packages, or device operations.
set +e
(
  source "$TOP/build/envsetup.sh"
  lunch "$PRODUCT"
  m sepolicy
) 2>&1 | tee -a "$REPORT"
build_rc=${PIPESTATUS[0]}
set -e

if [[ "$build_rc" -ne 0 ]]; then
  echo "RESULT=FAIL_SEPOLICY_BUILD rc=$build_rc" | tee -a "$REPORT"
  exit "$build_rc"
fi
if grep -Eqi 'neverallow.*(violation|failed)|neverallow check failed|could not satisfy.*neverallow' "$REPORT"; then
  echo "RESULT=FAIL_NEVERALLOW" | tee -a "$REPORT"
  exit 3
fi
echo "RESULT=PASS_SEPOLICY_TARGET_BUILD" | tee -a "$REPORT"
echo "NOTE=This is a source build gate only; it does not prove device boot or runtime SELinux behavior." | tee -a "$REPORT"
