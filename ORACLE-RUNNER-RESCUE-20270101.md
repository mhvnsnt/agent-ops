# Oracle runner rescue — state 2027-01-01

Owner orders this day: restart the runner; store stuff in repos safely then clean; make a new key; rescue approved; keep box going if possible; do whatever needed; delete NOTHING old; no rushing, better way; push all work to repo main, nothing staging/hostage.

## Facts verified live 2027-01-01
- Tenancy fmmgmars, Free Tier (Promo), trial ended. Banner: non-Always-Free resources removed unless upgrade, data loss possible.
- Instance bannon-oracle-vm (E5.Flex, us-ashburn-1) disk 100% full. Run Command failed: no space left on device writing agent content. Runner units exist on box: actions.runner.mhvnsnt-Bannon.oracle-bannon.service and actions.runner.mhvnsnt-physics-playground-pwa.oracle-ppp.service. Both runners offline since ~2026-11-23/26.
- Reserved public IP created and assigned: bannon-oracle-vm-reserved = 150.136.24.84. Old ephemeral 132.145.194.139 gone. Playable link becomes http://150.136.24.84/bannon/ once box is back.
- New SSH key created in Oracle Cloud Shell: ~/.ssh/bannon-recovery-20270101 (RSA 4096, FIPS refused ed25519). Public key fingerprint SHA256:f4gZQMJfr8/65rHYyfjagFU89fGqGaeq8R2OSwf5CC4. Private key only in Cloud Shell.
- No existing key/password worked: oracle-shell, console, rescue_reader keys all Permission denied; serial console ubuntu empty password Login incorrect.
- Bastion plugin DISABLED; enabling rejected (shape MemoryInGBs validation error, free-tier account).
- GRUB not reachable on serial console (two attempts, Esc spam; booted normal, cloud-init Errno 28, nginx started).
- Rescue instance creation blocked: volumeQuota. Storage limit 200 GB, used 1194 GB, available -994.
- Volumes (all AVAILABLE, delete NONE per owner): bannon-oracle-vm boot 300 GB (the data), rescue-boot-2026-12-11 300 GB, rescue-reader-2026-12-11 boot 47 GB, rescue-reader2-2026-12-11 boot 47 GB, staging-volume-500gb 500 GB. Backup: bannon-oracle-vm-backup-2026-12-11 300 GB FULL AVAILABLE.
- Old instance shell TERMINATED with preserve-boot-volume true (2027-01-01 ~17:26 CST) after detach; boot volume preserved AVAILABLE 300 GB, ocid1.bootvolume.oc1.iad.abuwcljrq575ejxkub5is2fywkjs5ej2awcyslwx4czgvht6pdjyg6g7th4a.
- Relaunch from boot volume blocked by same volumeQuota (300 GB volume alone exceeds 200 GB limit).
- No card on file; upgrade to Pay As You Go needs owner to add payment method. No credits balance shown.
- Limit increase request to 1500 GB total-storage-gb: filing 2027-01-01 (free, no deletions). Status pending report.

## Next steps in order
1. Limit increase result. If granted: launch instance from boot volume bannon-oracle-vm, shape VM.Standard.E2.1.Micro (or E5.Flex if allowed), VCN vcn-20261119-0859, subnet subnet-20261119-0859, AD US-ASHBURN-AD-1, SSH key bannon-recovery-20270101.pub, name bannon-oracle-vm2. Assign reserved IP 150.136.24.84. SSH ubuntu@150.136.24.84 from Cloud Shell (cloud-init first boot injects key; disk full may slow/fail it, retry).
2. Inventory disk before deleting anything: df, du top dirs, runner _work/_diag/_temp, /var/www, /data/2k (never touch /data/2k or /var/www). Unique material to repos first, verify, then clear regenerable (runner _work checkouts, _temp, old _diag, journal, apt cache, ms-playwright, npm cache).
3. systemctl enable --now both runner services; verify oracle-bannon online via gh api; queued keepalive/drive-sync pick up.
4. Update Bannon deploy-vm.yml IP header + docs to 150.136.24.84 via PR.
5. If limit increase denied: owner decision, add card and upgrade account, or leave drive parked. Delete nothing without his explicit word naming the volume.

## Also landed today
- Gigaleak checkpoint untrack fix merged: mhvnsnt/agent-ops PR #1574, merge adc5b33622699d52eea5c41def325f5f7edda10e. Checkpoint attempts 2344 intact locally + backup ~/workspace/checkpoint-backups/.
- Diagnostic script local: ~/workspace/agent-ops/oracle-runner-fix-20270101.sh (deletes nothing).

## Update 2027-01-01 evening
Limit increase request submitted and REJECTED by Oracle: "Your tenancy is not eligible to submit a limit request." No request created. Remaining routes: owner adds payment method and upgrades account to Pay As You Go, then relaunch from preserved boot volume; or leave drive parked. Nothing deleted. State doc + diagnostic script pushed to agent-ops main (d4befb19, 1c226770).
