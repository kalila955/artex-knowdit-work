# Bilan de la nuit du 28/12/2026 (02:50 → 11:05)

## Objectif
Trouver un PoC fork live rentable (quelques centaines/milliers €) en poursuivant le pipeline Knowdit, sans faire crasher le PC.

## Résultat
- **0 verdict LIVE** sur **146 findings triés** (111 KILL, 35 UNSURE) répartis sur **38 slugs**.
- **Tous les UNSURE ont été tranchés manuellement** (voir `RESOLUTIONS_UNSURE.md`) : aucun n'est un exploit rentable par un acteur non privilégié dans l'état live.
- **2 bugs réels mais non exploitables aujourd'hui** (fonds absents / préconditions non réunies) :
  1. **cork-v1 T1 (High)** — `ProtectedUnit` : mint ne paie pas RA, burn rend une part pro-rata de `raReserve` ; `raDustThreshold=1e17` comparé à des décimales natives → un marché RA 6 décimales permettrait mint+burn pour vider la réserve RA. **Live : `CorkConfig.protectedUnitFactory()=0x0` et `paused()=true` → aucun ProtectedUnit déployé, chemin inexistant.**
  2. **uncx-network-v3 T2 (Medium)** — `increaseLiquidity` laisse l'excédent dans le locker V2 `0x7f5c…8234` ; `lock()` → `_convertPositionToFullRange` minte avec `balanceOf(locker)` entier + envoie le reste au `dustRecipient`. **Live : 85 locks actifs, 87 tokens vérifiés + 13 tokens majeurs → `balanceOf(V2)=0` partout ; aucun token égaré à voler.**
- **1 bug mitigé par le contrôleur** : lido-lend T1/T2 (settle sans write-off) : 9 borrowers tous sains (LTV max 0,9677 < LLTV 0,98), `hasBadDebt()=false`, `hasBadDebt()` gate revert `SettlementBadDebt` si le root devient bad debt.
- **0 crash/reboot** pendant la nuit (uptime 8h48). 4 OOM kernel : 3 cgroup OOM (jobs tués proprement), **1 OOM global à 08:47** (forge 11 Go dans le cgroup `knowdit-forge-…` créé par knowdit avec un cap par défaut de 12 GiB) — machine restée debout, corrigé depuis (`--forge-mem-cap-gb 3`).

## Vagues lancées cette nuit (safe_wave.sh : 2 jobs max, cgroup 4G/job, CPU 200%, GEN_LINKS=2/4)
| Vague | Cibles | Résultats |
|---|---|---|
| reprise v3 | forest-road-vault (+ rollx) | forest-road-vault 2 cycles → 4 findings : 3 KILL + 1 UNSURE Low ; rollx cycle 2 tué par cgroup (4G puis 6G) |
| triage 16 cibles | skycore, the-interfold, fynd-amm, zk.money, alcor-bridge, lucid-labs, soulbound, superreturn, milk-finance, gloam, vara-bridge, saabfi, onrail, votre, common, norekt | 102 KILL, 30 UNSURE, 0 LIVE (au total) |
| 4 | derive-v3-options (1 Medium → KILL owner déjà set) ; nonce-capital (0 finding) | 0 LIVE |
| 5 | usd-ai (0 finding) ; origin-ether (2 Medium → KILL : T1 saturation uint128 inatteignable (OETH supply 2,78e4 vs 3,4e20 requis), T2 DoS de rôle) | 0 LIVE |
| 6 | templar-lending (0) ; yieldnest (2 Medium → KILL : Guard.processor onlyRole PROCESSOR_ROLE) | 0 LIVE |
| 7 | uncx-network-v3 (2 Medium : T1 KILL DoS ; T2 bug réel sans victime) ; bedrock-unieth (OOM cgroup, 0 finding) | 0 LIVE |
| 8 | ultrayield-vaults (0) ; drakewell-usddw (0 — vault whitelisté) ; dolomite (échec parsing AST solc 0.5) | 0 LIVE |
| 9 | gearbox (1 Medium → KILL) ; cork-v1 (1 High + 1 Medium : High réel mais non déployé, Medium DoS) ; origami-finance (mapping infini, arrêté) | 0 LIVE |

## Infrastructure anti-crash (améliorée)
- `safe_wave.sh` : 2 jobs max, `systemd-run --user --scope` (MemoryMax=4G, MemorySwapMax=1G, CPUQuota=200%), flock, check MemAvailable≥3G, flags 50/20/1, `GEN_LINKS`, et désormais **`--forge-mem-cap-gb 3`** (cap par invocation forge, sinon knowdit crée un cgroup `app.slice/knowdit-forge-…` à 12 GiB → OOM global possible).
- `wave3_small.sh` → wrapper vers safe_wave.sh (original `.orig`).
- `~/.config/opencode/AGENTS.md` + `/home/f/AGENTS.md` : règles mises à jour (dont le cap forge).

## Fichiers produits
- `RESULTATS_VAGUE3.md` / `.json` (rapport vague 3)
- `RESOLUTIONS_UNSURE.md` (tous les UNSURE tranchés avec preuves on-chain)
- `NUIT_28_LOG.md`, `BILAN_NUIT_28.md` (ce fichier)
- `triage/*.json` (38 slugs, 146 findings), `scan-*/cycle_*` (63 dossiers de scan)

## Reste non scanné (échecs techniques)
yuzu-money / lunarbase / silent-protocol (pas de source protocole), mezzanine / predmart (proxy seul), zoo-finance (OZ 4/5 incohérent), native-credit-pool (solc 0.7/0.8 mix), native-credit-pool, origami-finance (mapping trop long, arrêté), dolomite (AST solc 0.5), degenprime (deps OZ), regents-autolaunch (chemins), ripe-protocol (Vyper).
