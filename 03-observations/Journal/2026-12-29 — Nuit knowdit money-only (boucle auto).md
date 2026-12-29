---
tags: [journal, knowdit, 2026-12-29, nuit, money-only, wildcat, bifi, loop]
created: 2026-12-29
---

# 2026-12-29 — Nuit knowdit money-only (boucle auto 02:31 → 13:48)

## En une phrase
Boucle automatique `night_loop.sh` sur 20 cibles (2 slots, safe_wave → postrun triage/prune/catchup/review) :
**aucun PoC live rentable confirmé**, mais **1 seul finding in-scope (Medium) : wildcat-protocol** (taux mélangé du batch de retrait) — à vérifier/aprofondir. Plusieurs bugs du chasseur corrigés en route.

## Le jackpot (unique in-scope de la nuit) — wildcat-protocol (7,1 M$, mainnet)
`finding_review` **Medium in-scope** (reflection 3) :
> « Withdrawal batch pays every participant at one blended rate, letting an early queuer take assets reserved for later participants »

- `WildcatMarketWithdrawals._executeWithdrawal` (`src/market/WildcatMarketWithdrawals.sol:244`) convertit chaque participant avec le ratio unique du batch `mulDiv(normalizedAmountPaid, scaledAmount, scaledTotalAmount)`.
- `_applyWithdrawalBatchPayment` réserve les assets au **scale factor courant** ; `_queueWithdrawal` laisse rejoindre un batch encore pending sans garde.
- Deux burns dans le même batch à des scale factors différents (intérêt accru) → le ratio mélangé **surpaie l'early queuer** et **sous-paie le participant qui rejoint après** (ex. repro : +13,7% pour l'early, réservation 1e24 → payé 1.136985e24). Le surplus va à l'early queuer qui appelle `executeWithdrawal`.
- Précondition : un autre participant rejoint le batch pendant `withdrawalBatchDuration` (volontairement, ou via le permissionless `nukeFromOrbit` sur un holder sanctionné). **Pas encore vérifié on-chain / pas de PoC fork au bloc courant.**
- Note : `2026-12-29 — JACKPOT wildcat-protocol.md` dans le Journal.

## Lots de la nuit (night_queue.txt)
| Lot | Cibles | Résultat |
|---|---|---|
| 1 (02:31→03:12) | binaryx-platform + chamber-vaults | proxy-only (aucune implémentation) → keep=vide → 0 |
| 2 (03:13→04:08) | deri-v4 + eth-strategy | deri : keep 1 (`Deployer2.deploy2` CREATE2 admin) → OutOfScope ; eth-strategy : **triage planté** (JSONDecodeError) puis relancé |
| 3 (04:08→05:20) | contango-v2 + index-coop | keep=vide ; index-coop 1 valid Medium (reentrancy `SetToken.removeModule`, griefing) → ignoré |
| 4 (05:20→06:22) | eth-strategy (repris) + nawa-protocol | eth-strategy : 55 specs → keep 5 → 1 valid (`EthStrategyPerpetualNote._deposit` reentrancy) → **ReviewedOutOfScope** ; nawa keep=vide |
| 5 (06:22→07:40) | nucleus + stargate-v1 | nucleus keep=vide ; stargate keep 3 → 2 valid Medium (LPStaking) → **ReviewedOutOfScope** |
| 6 (07:40→08:54) | steer-protocol + thedeep | steer 14→keep 6 (money) → 1 valid (`emergencyBurn` fees non bookés) → **ReviewedOutOfScope** (onlyRole STEER_ROLE) ; thedeep keep=vide (lens) |
| 7 (09:31→11:08) | wildcat-protocol + zyfai | zyfai keep 1 → ExpectedViolation (nonce Morpho, by design) ; **wildcat : 2 valid → 1 OutOfScope + 1 IN-SCOPE Medium ⭐** |
| 8 (11:08→12:39) | bifi + harmonix-finance | harmonix keep 12 → 0 valid ; bifi keep 4 → 2 valid (Medium reward + **High `handlerViewProxy` delegatecall sans garde**) → les 2 **ReviewedOutOfScope** |
| 9 (12:39→13:25) | mux-perps + origin-dollar | mux keep 1 → 0 valid ; origin-dollar keep 2 (privesc) → 1 valid → **ReviewedOutOfScope** |
| 10 (13:25→…) | toros + wing-finance | **en cours à l'arrêt** (toros 14 specs/1 harness, wing 4 specs) |
| file | kuma-protocol, bancor-v2.1 | prêtes (compilées), pas encore lancées |

## Bugs/améliorations pendant la nuit
- **`spec_triage.py`** : Crash (`JSONDecodeError`) → **chunk de 10 + 4 retries + max_tokens 32768** (corrigé après eth-strategy). Triage qui échouait → `keep` vide → skip fuzz à tort.
- **Détecteur jackpot de `night_loop.sh`** : trop large (déclenchait aussi sur `valid_finding` hors-scope → notes « JACKPOT » parasites steer/eth/index/stargate/thedeep/origin). Nettoyées. Version corrigée prête : **`night_loop2.sh`** (déclenche seulement sur `finding_review` High/Medium in-scope).
- **Cibles** : filtre proxy-only (retiré privacy-pools, stablehodl, radpie, stakingverse); 20 cibles construites/compilées (toros, wing-finance, origin-dollar, kuma-protocol, bancor-v2.1 ajoutées).
- Rappels : `GEN_LINKS=8` + `--gen-specs-min-strength medium` + `--gen-specs-concurrency 2` + `--map-concurrency 4` ; KG money-only + 208 hacks DHL (sémantiques réécrites) ; standard durci (précondition au bloc, pas de `vm.deal`, vuln dans le code projet).

## Fichiers
- `~/bb-work/knowdit/night_loop.sh`, `night_loop2.sh`, `night_queue.txt` (22), `night_done.txt` (18), `night_loop.log`.
- `~/bb-work/knowdit/targets/*/knowdit.sqlite3` (résultats par cible), `triage_specs_*.json`, `postrun_*.log`, `catchup_*.log`.
- `~/bb-work/knowdit/spec_triage.py` (corrigé), `spec_prune.py` (corrigé : nettoie reflections/code_gen liés).

## À faire au réveil
1. Vérifier **wildcat-protocol** on-chain : marchés Wildcat live, batches pending, `withdrawalBatchDuration`, holders sanctionnés/nukeFromOrbit → PoC fork.
2. Vérifier bifi High (`handlerViewProxy` delegatecall) : le contrat tokenProxy live a-t-il un `handler` + des fonds ? (la review l'a jugé out-of-scope car état fabriqué par le harness).
3. Relancer la boucle avec `night_loop2.sh` (détection jackpot fixée) ; cibles restantes : toros/wing-finance (en cours), kuma-protocol, bancor-v2.1, + ~20 candidats.

## Suivi 2026-12-30
Re-vérification complète le 30/12 : 2 pertes mécaniques trouvées (prune + reflect→review) + 7 findings supprimés par le triage — tous re-checkés on-chain → **aucun live-takeable** ; wildcat et monolith restent latents ; scripts réparés ; 4 cibles restantes (toros, wing-finance, kuma-protocol, bancor-v2.1) pas encore relancées. Voir [[2026-12-30 — Post-nuit : findings perdus, vérifs, fixes pipeline]].
