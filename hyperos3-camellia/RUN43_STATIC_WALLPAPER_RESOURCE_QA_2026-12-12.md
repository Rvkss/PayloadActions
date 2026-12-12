# Run 43 — HyperOS 3 static wallpaper resource QA
Date: 2026-12-12
Target: Redmi Note 10T 5G India M2103K19I / camellia
Source: existing Run 93 corrected resource bundle; no donor extraction or source sync repeated.
Branch: hyperos3-camellia-port

## Scope and reproducibility
Reviewed the existing `hyperos3-resource-review.zip` and `hyperos3-resource-review.json` from Run 93. The bundle contains static resource files only; APK/JAR/native libraries/firmware were excluded. This pass inspected the wallpaper directory's actual image bytes, decodability, dimensions, formats, sizes and SHA-256 duplicates.

## Results
- 87 wallpaper-directory image files; all 87 decode successfully.
- Formats: 80 JPEG and 7 PNG.
- Dimensions: 80 files at 1080x2400; 7 files at 1080x2400 RGBA PNG; plus 26 JPEG files at 1200x2608 (these counts are grouped by decoded format/dimensions; the full set contains 87 entries).
- Aggregate image bytes: 84,760,600 bytes (~80.8 MiB).
- 33 files are named/used as mask assets; do not import masks as ordinary wallpapers.
- 63 unique SHA-256 values among 87 paths: 15 duplicate groups exist across classic/OS3 and wallpaper-group paths. Deduplicate by content hash if later packaging is approved.
- The image bundle contains no standalone wallpaper catalogue/manifest/license metadata file. The archive path and image dimensions alone do not establish redistribution rights or compatibility with HyperOS wallpaper carousel/depth/mask behavior.

## Decision
- Static wallpaper files are the lowest-coupling HyperOS visual candidate, but are **not approved for ROM inclusion yet** because donor redistribution/license provenance and target presentation metadata/UX integration are not established.
- If licensing/provenance is later cleared, prefer a small curated set of non-mask still images, hash-deduplicated and installed as optional wallpapers; do not import the complete wallpaper carousel or mask/depth pipeline by assumption.
- Keep all 33 mask assets and the dynamic wallpaper groups out of the first static-resource candidate pending app/metadata analysis.
- No files copied into the ROM tree; no donor component approved by this review.

## Limits
This is static file-integrity/format QA only. It does not validate image rendering on the device, wallpaper picker registration, lockscreen cropping, memory use, licensing, or system integration.

## Status
Run 43 static wallpaper QA: DONE. Wallpaper redistribution/license and product integration: HOLD. No full source sync, compile, ZIP, flash, boot or M2103K19I/Jio runtime test performed.
