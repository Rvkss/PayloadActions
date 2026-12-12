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

## Work completed in earlier stages
- Added docs/HYPEROS3_COMPONENT_COMPATIBILITY_MATRIX.md with explicit portable / patch-required / device-bound / reject gates, subsystem review criteria, and integration exit criteria.
- Matrix initial commit: 8fc761bcc35ea5dbf3a32aae6d913dc751ec88cf; evidence update commit: 39a384319a1e31e48b56f591540691c2332916bc on hyperos3-camellia-next-stage.
- Checkpoint prior update commit: c9ce6b3f94024589f697678b30101cd4ddfa9bd3.
- Pinned Android 16 target ZIP: lineage-23.2-20261208-UNOFFICIAL-camellia.zip, SHA-256 01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af.
- Upstream blobs are Global-derived from V14.0.6.0.TKSMIXM while handset stock is India V14.0.6.0.TKSINXM. Existing audit reports 1,280 paths resolve but eight connectivity firmware hashes differ; preserve India bytes.
- M2103K19I is listed in upstream device tree but remains untested; M2103K19C is maintainer-tested. Product model/fingerprint are Global/C-derived and must not be blindly rewritten.
- 4 GB Dalvik/heap patch is recorded as prepared but not applied to a complete tree or runtime-tested.
- Keep camellia kernel 4.14.357-openela with BPF 5.10 backport; never transplant beryl kernel.
- Existing run-82 static scan evidence: 146 donor framework JARs vs 45 target; missing class counts include Settings 90, SystemUI 80, HyperOS launcher 53, SystemUI plugin 37, Camera 126, Security Center 97. 133 APKs reference Xiaomi/MIUI-specific types; 900 unresolved native dependency records and 114 ABI/machine mismatch records remain unresolved. First-wave apps remain review-only.
- Fastboot TGZ checksum d01576a00fce56df137f5bb6e24a164f is for local read-only audit; recovery OTA ZIP checksum ec2e1f86e6513e25a040d09e48f88f8f is for donor inspection workflow. They are not interchangeable.
- Existing Actions runner measurement: 15 GiB RAM / 86 GiB free disk, below project build gate 64 GiB RAM / 400 GiB free disk.

## Work completed in this continuation
- Re-read the checkpoint, compatibility matrix and porting audit; confirmed six relevant branches remain visible. No extraction was repeated.
- Re-read the main and next-stage donor inspection workflow and the focused India ipsec_mon workflow.
- Confirmed the donor workflow previously allowed an arbitrary custom OTA URL without checksum validation and did not assert that all three requested partition images were actually produced.
- Hardened .github/workflows/inspect-hyperos3-beryl-donor.yml on hyperos3-camellia-next-stage:
  - removed the custom donor URL input so only the pinned India beryl OTA is accepted;
  - made its known MD5 check unconditional;
  - fail-fast checks that system.img, system_ext.img and product.img all exist and are non-empty;
  - records payload-dumper-go binary SHA-256 in the uploaded inspection bundle.
- Workflow hardening commit: cd661535b7ee6afaf82e2f06d28354fd0ef124c1.
- The workflow was not dispatched in this continuation, because the prior donor extraction is already recorded complete and repeating a large extraction without retrieving its old artifact would duplicate work. This commit is not a run or build result.
- The payload-dumper-go release is still selected from GitHub "latest"; its binary hash is now captured per run, but version selection is not yet pinned. Treat this as a remaining reproducibility improvement.
- Rechecked workflow runs for old workbench commits e50f3a0 and 176d4ea using push and workflow_dispatch event filters; all four queries returned empty lists. This connector does not expose repository-wide run listing, so the historical run 82 / Run 31 IDs and artifacts remain unresolved. Do not infer that no runs ever existed.
- Confirmed e50f3a0 is the earlier workflow image-report formatting fix; 176d4ea added the port audit document.

## Workflow evidence caveat
- Main branch contains .github/workflows/camellia-ipsec-stock-review.yml. It downloads India stock V14.0.6.0.TKSINXM (pinned MD5 940393ef3cb6e722b8953ad14247dc16), extracts only vendor, and reports ipsec_mon ELF metadata, exact init service, SELinux references and DT_NEEDED providers.
- That workflow definition exists on main and next-stage, but no actual run/artifact result has been verified in this continuation.
- Existing workflow definitions are not execution evidence. No full merged ROM build, successful Android compile, boot test, Jio VoLTE/5G test, or India M2103K19I validation is claimed.

## Next exact tasks
1. Retrieve original workbench run-82 and Run 31 artifact IDs using GitHub Actions UI or another authorized repository-wide run-list route; connector methods currently available only look up runs by commit or artifacts by known run ID.
2. Obtain exact eight India-vs-Global connectivity firmware differing paths/hashes from existing report and reconcile with the 1,280 proprietary blob paths.
3. Retrieve and review the prepared 4 GB Dalvik patch; apply only on a separate branch after source diff review and run static checks.
4. Pin payload-dumper-go to an immutable release and verified digest rather than moving latest, then YAML-validate the hardened donor workflow before any dispatch.
5. Retrieve the focused India ipsec_mon workflow artifact; reconcile stock init, SELinux and native providers with Android 16 camellia vendor/IMS/RIL.
6. Build a package-level allowlist only after reviewing candidate APK signer, manifest, SDK, ABI, permissions, shared libraries, framework classes and native dependency closure.
7. No full ROM build until a host meeting the recorded RAM/disk gate is available. No device flash until exact India SKU, partition, AVB, recovery and radio/IMS gates pass.


## Follow-up continuation — target archive verification hardening

- Rechecked all six known camellia project branches, the latest visible commit list, the compatibility matrix and the prior checkpoint before making changes.
- Inspected the separate `hyperos3-camellia-port` source workspace and its actual Python tooling:
  - `hyperos3-camellia/tools/audit_rom_inputs.py`
  - `hyperos3-camellia/tools/rom_inventory.py`
  - `hyperos3-camellia/tools/compare_inventories.py`
  - `hyperos3-camellia/COMPATIBILITY_MATRIX.md`
  - `hyperos3-camellia/README.md`
- Found a safety gap in `audit_rom_inputs.py`: it calculated and reported the target ZIP SHA-256 but did not compare it with the pinned Android 16 target digest; it also did not stop when target `payload.bin` was absent.
- Fixed the read-only audit script to compare against the pinned target SHA-256 `01b457d09090ebadaa68f79231bc35109ffd1d10f65b49790ea1c3c73f7c38af`, record `expected_sha256` and `checksum_ok`, and fail closed on target checksum mismatch or missing `payload.bin`. Existing donor fastboot TGZ MD5 check remains separate and unchanged.
- Source commit on `hyperos3-camellia-port`: `546514d14da22c4359fed8b3d60283eda718b769`.
- GitHub Actions push run triggered by this tool change: run ID `48942913062`, run number `286`; job `checks` completed with conclusion `success`. Steps verified successful: checkout, Python setup, compile audit and port-policy tools, and project tests. No artifact was produced by this run. This is a tooling/test result only, not a ROM build.
- The separate project health-check workflow exists on main and schedules daily, but its latest run was not identified. The push run above is the actual run associated with the audit-tool change.
- Re-read of the port README confirms the India stock archive is the correct firmware audit source and the beryl fastboot TGZ is separate from the beryl recovery OTA ZIP used by the other workflow.
- No ROM extraction, integration, full Android build, device flash or handset test was performed in this continuation.

## Current next tasks
1. Retrieve original run-82 / Run 31 artifacts and exact eight India-vs-Global firmware paths/hashes; connector still lacks repository-wide workflow-run listing and no historical run IDs have been established.
2. Retrieve the prepared 4 GB Dalvik patch source and review exact diff before applying it to a separate work branch.
3. Extend inventory coverage for APEX, VINTF, init, SELinux, permissions, linker namespaces and HAL service declarations only after reviewing existing tests and schema compatibility.
4. Pin payload-dumper-go to an immutable release and verified checksum in both inspection workflows; current workflow captures its binary hash per run but selects moving latest.
5. Retrieve the focused India `ipsec_mon` workflow artifact and reconcile its ELF/init/SELinux/native dependency report with camellia IMS/RIL.
6. Build a package-level allowlist from exact APK metadata, signer, ABI, native dependency closure, framework API and permission evidence. No framework/UI direct replacement yet.
7. No full source build until the 64 GiB RAM / 400 GiB disk host gate is met; no flash until exact India SKU, partition, AVB, recovery, IMS and radio gates pass.


## Recovery of historical Actions runs and artifacts — 2026-12-12

The previously unresolved run IDs were found in the recovered project status Library record and then independently queried through GitHub Actions. The following are now verified:

### Run #87 — ROM extraction / static audit
- Run ID: `48802748638`; job `download-and-extract` completed successfully.
- Artifact: `camellia-rom-extraction-inventory`, ID `16531932158`, 2,162,059 bytes, GitHub digest `sha256:dd0c5a12a0a7ccb39cdcdd5d6c9ced83cffa5feb890b770c966447e6cfeb87ce`.
- Downloaded ZIP SHA-256 independently matched that digest.
- Contains 14 report files: source inventory, component inventory, component diff triage, APK metadata, target/donor static APK metadata, package comparison, candidate policy, review priority, permission/security audit, signer audit, DEX/MIUI API dependency audit, ELF/native dependency audit and donor super layout.
- Does not contain the original ROM images or extracted filesystem trees.
- Artifact report counts: target APK 159 (0 parse errors), donor 358 paths (354 parseable + 4 zero-byte stubs); 256 donor-only package IDs; 5 first-wave review, 62 blocked, 180 later review, 64 optional-GApps.
- Four zero-byte donor stubs: Calendar, messaging, Contacts and MtkCalendar under `mi_ext`.
- Signer audit: 43 matched package variants, 0 certificate digest matches. This blocks direct package replacement where matching platform/shared UID signatures are required.
- Permission audit: 8,306 requests, 5,782 not found in target permission-XML inventory. This is not proof they are undefined by Android; framework and package-manager permission definitions still need separate resolution.
- DEX audit: 146 donor framework JARs vs 45 target; 133 donor APKs reference Xiaomi/MIUI-specific types.
- ELF audit: 2,800 donor shared-object records; 900 unresolved target dependency records; 114 machine/ABI mismatches. Static findings only; symbol versions, namespaces, APEX/VNDK and runtime resolution remain incomplete.
- Count discrepancy to resolve: `component-inventory.json` has 9,082 target records, while `rom-source-inventory.txt` reports 8,621 target filesystem files. Both report 6,518 donor files. Do not use the two target counts interchangeably until the inventory scopes are reconciled.

### Run #7 — partial source sync and integration
- Run ID: `48826772033`; job completed successfully.
- Artifact: `camellia-partial-source-integration-review`, ID `16544773947`, 2,783 bytes, GitHub digest `sha256:f5caa41bb577c4a63878757077d10196707937bba1a3b74707889255ac52ef5a`.
- Downloaded ZIP SHA-256 independently matched that digest.
- Confirms 14 pinned project revisions in a disposable CI source tree, six selected shared patches applied, and 4 GB Dalvik profile inherited. Four patches were deferred.
- Applied patches: Bluetooth A2DP reconnect; Wi-Fi country-code fallback; Wi-Fi SoftAP share STA channel; frameworks/av Codec2 MTK dequeue-fence leak; FM Radio RDS LP64 struct; hardware/interfaces sensors multihal vendor type.
- Deferred patches: Bluetooth sniff-subrating, Bluetooth stray-command-response, Wi-Fi MTK configure-chip quirk, LiveDisplay sysfs SE value. Their reasons remain in the workbench's patches README; do not apply blindly.
- Exact 4 GB patch is one-line `device.mk` change from AOSP 6144 profile to 4096 profile. It was applied in the disposable partial source tree; it is not a full build or runtime memory test.

### Run #40 — workbench validation
- Run ID: `48911795912`; all reported jobs completed successfully.
- Passed static shell/XML/patch/safety checks, 4 GB Dalvik patch apply-check, exact product lunch target check, AOSP 4 GB heap profile presence and pinned source revision existence checks.
- This does not mean a complete source sync or Android build was performed in run #40.

### India SKU source clarification
- Upstream `libinit/init_xiaomi_camellia.cpp` has an explicit variant mapping for `ro.boot.hwc=India` plus `ro.boot.product.hardware.sku=camellia` to model M2103K19I / Redmi Note 10T 5G.
- Upstream `configs/rsc/camelliain/ro.prop` exists and configures the India RSC/RAT path.
- Build-time `PRODUCT_MODEL` default remains M2103K19C and stock fingerprint remains Global TKSMIXM; the upstream source deliberately leaves fingerprint to stock build property policy. Before device testing, read actual HWC, hardware SKU, RSC and resulting properties from the exact handset; do not blindly change fingerprint.

### Documentation commits after artifact recovery
- Updated compatibility matrix on `hyperos3-camellia-next-stage`: `1901e15c10483fd381e4bbf6bee2485622dea6de`.
- Corrected source-sync guide on `hyperos3-camellia-integration-workbench`: `0a83128941d1798a116d0e82baa71bfd7a98ddae`.
- Corrected workbench compatibility matrix: `252ec186bcf946a03749f415fafd306c27500402`.
- The next-stage checkpoint itself must record these recovered facts before the next continuation.

## Updated next steps
1. Reconcile target inventory count mismatch (9,082 component records vs 8,621 source-inventory filesystem count) from report schemas.
2. Recover exact eight India-vs-Global connectivity firmware paths/hashes; the extraction artifact does not include the India stock comparison report.
3. Review the six applied patches' exact diffs and four deferred patches' upstream tests; keep only the six currently evidenced as applied in the disposable tree.
4. Capture exact M2103K19I HWC/SKU/RSC/product properties from the handset before any identity or radio change.
5. Resolve signer, framework, native, permission, Binder, SELinux, VINTF and HAL dependencies candidate-by-candidate. No donor package is approved for direct copy.
6. Pin payload-dumper-go to immutable version/digest in inspection workflows; validate workflow YAML before any new extraction.
7. Full Android build remains blocked by 15 GiB RAM / 86 GiB free disk runner; require 64 GiB RAM / 400 GiB free storage host. No flash until all device/radio/AVB/recovery gates pass.
