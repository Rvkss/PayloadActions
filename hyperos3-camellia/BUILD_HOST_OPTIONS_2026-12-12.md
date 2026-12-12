# Android 16 build host decision — 2026-12-12

## Why the current runner cannot compile the ROM

The recorded standard GitHub Actions runner had approximately 15 GiB RAM and 86 GiB free disk. The project build gate is 64 GiB RAM and at least 400 GiB free fast storage. Do not lower the gate just to force a likely failed or incomplete Android build.

GitHub's public runner documentation lists standard Ubuntu runners at 4 vCPU / 16 GB RAM / 14 GB SSD for public repositories. GitHub larger runners include a 16-vCPU / 64-GB RAM / 600-GB SSD x64 Ubuntu option, but larger runners require an organization on GitHub Team or Enterprise Cloud. Published Linux x64 16-core larger-runner rate is USD 0.042/minute (USD 2.52/hour), before account-specific included usage/tax.

References:
- https://docs.github.com/en/actions/reference/runners/larger-runners
- https://docs.github.com/en/billing/reference/actions-runner-pricing
- https://docs.github.com/en/actions/concepts/runners/larger-runners

## Cloud VM alternative (price snapshot; not provisioned)

A Google Cloud Mumbai C4 high-CPU 32-vCPU VM has 64 GiB RAM. A current third-party region price index reports approximately USD 1.415/hour on-demand and USD 0.467/hour Spot for asia-south1. The on-demand figure is the safer baseline for a long compile; Spot can be preempted. A separately provisioned SSD disk of at least 500 GB is required; a current price index reports Mumbai SSD persistent disk at about USD 0.204/GB-month (about USD 102/month for 500 GB at full-month provisioning). Taxes, disk performance tier, snapshot/storage, network egress and exchange rate are additional.

Reference price indexes (verify in the Google Cloud calculator before creating anything):
- https://instances.usage.ai/gcp/compute/c4-highcpu-32
- https://cloudcostdb.com/gcp/storage/block/pd-ssd/
- https://cloud.google.com/compute/pricing

## Recommendation and safety

Preferred technical option: x86_64 Linux, at least 64 GiB RAM, at least 500 GB fast SSD, persistent disk for source/cache/artifacts, and a hard budget/shutdown policy. A 120-GiB C4 standard VM offers more memory headroom but costs more.

No cloud VM, paid runner, billing account, or subscription was created or changed by this project. Do not provision until the account owner explicitly approves a provider, maximum spend and billing setup. The GitHub connector available to this workflow can manage repository content but does not provision Google Cloud resources.

## Next steps once an approved host exists

1. Install build dependencies and repo tool; verify x86_64, RAM, free SSD and swap.
2. Initialize the pinned LineageOS 23.2 manifest and perform full `repo sync`.
3. Apply the 4GB Dalvik patch and six reviewed shared fixes; retain the four deferred fixes.
4. Extract/resolve India M2103K19I proprietary blobs from the verified TKSINXM source, preserving all eight India-specific connectivity firmware files.
5. Run lunch target, VINTF, SELinux, AVB, package/signature, partition and ZIP assertions before any test package.
6. Keep hardware validation and daily-device flashing blocked until a spare India handset passes the full release checklist.

This document is a hosting decision record, not a build result or approval to spend.
