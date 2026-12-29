# Nuit 28/12/2026 — chasse continue (post-vague 3)

## Infrastructure anti-crash
- `safe_wave.sh` : 2 jobs max, `systemd-run --user --scope` avec MemoryMax=4G / MemorySwapMax=1G / CPUQuota=200% par job, flock, check MemAvailable ≥ 3G, flags 50/20/1, GEN_LINKS configurable.
- `wave3_small.sh` remplacé (original `.orig`) ; AGENTS.md global + /home/f.
- flash_proxy (port 8799) en tmux `flashproxy`.

## Timeline
- 04:33 vague 3 reprise : forest-road-vault + rollx (rollx tué par cgroup 4G puis 6G = rc=137 sans crash machine ; forest-road-vault OK 4 findings → 3 KILL + 1 UNSURE Low).
- 05:29 triage des 16 cibles jamais triées (102 KILL, 30 UNSURE, 0 LIVE).
- 05:36 vague 4 : derive-v3-options (1 finding → KILL), nonce-capital (0 finding).
- 06:15 vague 5 : usd-ai (0 finding), origin-ether (2 findings → 1 KILL, 1 KILL inatteignable).
- 07:39 vague 6 : yieldnest + templar-lending (GEN_LINKS=2).

## Cibles restaurées pour la suite
drakewell-usddw (whitelisted), templar-lending, yieldnest, uncx-network-v3, bedrock-unieth, ultrayield-vaults, origami-finance (compile KO), gearbox (deps KO), cork-v1 (deps KO), native-credit-pool (solc KO).

## Bilan UNSURE
Tous les UNSURE des vagues 1–5 ont été tranchés manuellement (voir RESOLUTIONS_UNSURE.md) : aucun n'est un exploit rentable.
