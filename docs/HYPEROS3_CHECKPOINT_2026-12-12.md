# HyperOS 3 camellia checkpoint

Updated: 2026-12-12

## Active target and safety
- Redmi Note 10T 5G India, M2103K19I / camellia, MT6833, 4 GB RAM.
- Android 16 base: LineageOS 23.2 camellia.
- Donor: beryl India HyperOS 3.1 / Android 16, OS3.0.303.0.WOQINXM.
- Preserve camellia boot/kernel/DTB/DTBO/vendor/vendor_boot/modem/firmware/RIL/IMS/HAL and device policy. Never flash donor hardware partitions.
- Do not flash the user's daily-use phone; India M2103K19I is not proven by M2103K19C reports.

## Confirmed repository state
- Repository: Rvkss/PayloadActions.
- Relevant branches observed: hyperos3-camellia-build-integration, hyperos3-camellia-integrated, hyperos3-camellia-integration-carryforward, hyperos3-camellia-integration-workbench, hyperos3-camellia-next-stage, hyperos3-camellia-port.
- Main latest commits observed: d37be7b (ipsec review workflow sync), d4c2013 (focused India ipsec review workflow), 7bcaf19 (restore inspection status / next stage), 52db827 (pin donor and safe inspection), b897e07 (donor inspection workflow).
- Existing recorded inspection: ~9,082 camellia base files, ~6,518 beryl donor files, eight logical partitions, 26 earlier checks passed. Findings recorded: 133 vendor API references, 900 missing native dependency references, 114 architecture mismatches, four zero-byte APKs. These require item-level reconciliation; they are not universal rejection of all donor apps.
- Prior extraction/audit work is complete per docs/HYPEROS3_PORTING_AUDIT.md. Do not repeat extraction just because newer inspection workflows have no associated push runs.
- No full merged ROM build or exact India device boot/telephony validation is established.

## Work completed in this conversation
- Rechecked repository branches and recent commits.
- Re-read the current porting audit on hyperos3-camellia-next-stage.
- Added docs/HYPEROS3_COMPONENT_COMPATIBILITY_MATRIX.md with explicit portable / patch-required / device-bound / reject gates, subsystem review criteria, and integration exit criteria.
- Commit: 8fc761bcc35ea5dbf3a32aae6d913dc751ec88cf on hyperos3-camellia-next-stage.
- The new matrix is a planning/evidence gate, not an integration or build result.
- Follow-up recheck on 2026-12-12 confirmed this checkpoint exists only on hyperos3-camellia-next-stage; it is not present on main or the other historical branches. The compatibility matrix is also on next-stage only.
- Current main history now includes d37be7b, d4c2013 and 7bcaf19; six camellia branches remain visible.
- Re-read main audit and confirmed no merged ROM or India M2103K19I validation. Workflow definitions were inspected for the pinned beryl donor and focused stock ipsec_mon review.
- `fetch_commit_workflow_runs` returned no records for the latest sampled commit for push, workflow_dispatch, schedule or pull_request event filters. This is not a complete repository-wide Actions history query; workflow run/artifact IDs remain unresolved.
- Existing workflow definitions are not execution evidence. The focused ipsec_mon workflow captures stock binary ELF metadata, exact init stanza, vendor SELinux references and DT_NEEDED provider names, but its run/result is not verified.

## Outstanding work — exact next steps
1. Retrieve the original workbench inspection artifacts and reconcile every APK/library finding by exact path, SHA-256, signer, ABI, dependency closure, permissions and framework APIs.
2. Confirm the historical Actions run/artifact IDs and inspect existing artifacts before running new extraction jobs. Existing connector run lookup did not return runs for the sampled push commits; this does not prove there were no workflow_dispatch runs.
3. Review the latest India stock MIUI 14 V14.0.6.0.TKSINXM vendor evidence, especially ipsec_mon/init/SELinux and IMS/RIL dependencies, against the Android 16 base.
4. Build isolated integration patch series for static resources and screened non-privileged apps first; no framework replacement until dependency closure is proven.
5. Establish build-host feasibility and run a clean source build only after static integration checks.
6. Produce partition/AVB/restore reports and a separate M2103K19I test plan before any flashable package or device testing.

## Workflow evidence caveat
- fetch_commit_workflow_runs returned empty lists for sampled commits (including d37be7b, e50f3a0, 176d4ea, 38cdc09, 8557e7b, d4c2013). Those queries were push-event/commit scoped and may not include manual dispatch runs.
- Main branch contains .github/workflows/camellia-ipsec-stock-review.yml. It is a workflow definition only; do not call it run or successful without an actual run record and artifact review.