# Camellia Android 16 SELinux compile/neverallow gate

Status: **PREPARED — NOT EXECUTED**. No target policy was modified.

## Purpose
Provide a fail-closed, non-destructive gate for the existing Android 16 target policy. It checks the pinned camellia device tree and MediaTek vendor sepolicy source, refuses ambiguous/dirty inputs, requires the resolved `system/sepolicy` SHA to be explicitly frozen, selects the India product, and invokes only the Android build target `m sepolicy`. It does not build or flash boot/system images.

## Exact source requirements
- `device/xiaomi/camellia`: `b66891910372565684035903164a1aadb916cd69`
- `device/mediatek/sepolicy_vndr`: `b1c50f4903504168e7bd0e32b44c72d139d38d09`
- `system/sepolicy`: currently branch-tracked by the LineageOS 23.2 manifest, not commit-pinned in `camellia.xml`. The gate therefore requires `SYSTEM_SEPOLICY_SHA` and verifies it against the actual checkout. Do not call the result exact/reproducible until this SHA is recorded and frozen.
- Product: `lineage_camellia_in-bp4a-userdebug`.

## Run
From the root of a fully synced Android 16 source tree, after recording the resolved system policy SHA:

```bash
SYSTEM_SEPOLICY_SHA="$(git -C system/sepolicy rev-parse HEAD)" bash tools/camellia-sepolicy-gate.sh
```

For a genuinely reproducible run, copy the observed SHA into the controlled run record before executing; do not derive a new expected SHA silently on every run.

## Gate behavior
1. Verifies all required Git projects and exact pinned device/vendor policy revisions.
2. Requires an explicit frozen SHA for `system/sepolicy`.
3. Checks required build inputs, existing `ipsec_mon.te` and file-context declaration without adding or changing either.
4. Refuses modifications to device-tree SELinux/BoardConfig inputs and any vendor-policy source changes; permits the already reviewed India product-identity patch files, and confirms the India product declaration.
5. Sources the Android build environment, selects the India product, and runs only `m sepolicy`.
6. Records the complete log and a machine-readable result marker.

Exit codes:
- `0`: policy target built; no neverallow failure pattern detected.
- `2`: prerequisites or source identity are blocked.
- Other nonzero: Android policy build failed; inspect captured log.

## Important limitations
- A clean `m sepolicy` result is compile/neverallow evidence only, not proof of successful full ROM build, boot, modem, IMS, VoLTE or 5G.
- Do not add `ipsec_mon` binary/init rc to proprietary manifest on this gate alone. Direct IMS/ePDG consumer and linker closure remain separate blockers.
- No CI runner is invoked here: standard hosted runners are not a qualified Android build host, and no paid host is authorized.
- No source sync, donor binary transplant, flashing, or bootloader operation is performed.
