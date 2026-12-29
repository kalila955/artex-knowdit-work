---
tags: [journal, knowdit, 2026-12-28, money-only, atomicqueue, squid, kg, triage]
created: 2026-12-28
---

# 2026-12-28 — Knowdit money-only + chasse (AtomicQueue, Squid, KG)

## En une phrase
Journée de chasse : 3 pistes live vérifiées (ether.fi AtomicQueue, SquidMulticall, SquidRouterModule) → **0 exploitable** ; puis refonte du chasseur **knowdit** pour qu'il ne chasse plus que **l'argent live prenable** (standard, mission dans le profil, triage des specs, KG money-only, 208 hacks DeFiHackLabs 2025-2026 importés).

## 1. Pistes live vérifiées (0 exploitable)
### ether.fi AtomicQueue (`0xD45884B5…ee07`, bug sept. 2026, non patché)
- `solve(offer, want, users, runData, solver)` **sans contrôle d'accès sur `solver`** : on peut désigner n'importe quel holder comme victime et tirer son `want` via `transferFrom`.
- **liquidUSD** (hook `0xdfa4…` ne bloque PAS l'opérateur) : 132 holders, **84 266 liquidUSD ≈ 100 k$** → mais `finishSolve` obligatoire : 109 EOA (`call to non-contract`), 23 comptes EIP-7702 revertent → **aucun callback-tolerant**.
- **sETHFI** : 173 holders (~302 k$) → hook bloque l'opérateur ; seule exception wallet Argent (61 sETHFI ≈ 24 $) → bloqué aussi.
- **eBTC** 49 holders / 0,19 eBTC ; **eEIGEN** 36 / 31 472 ; **weETHs** 154 / 443,86 → tous EOA/7702.
- liquidETH / liquidBTC : hook `operatorDenyList` bloque AtomicQueue.
- PoCs fork : `~/bb-work/knowdit/poc/atomicqueue/test/{AtomicQueueLive,LiquidUSDPoC,SETHFIPoC}.t.sol`.

### SquidMulticall (`run()` permissionless)
- mainnet `0xEa749Fd6…896c` (code vérifié exact_match) ; `0xad6Cea45…2D4` sur BSC, Optimism, Base, Polygon, Avalanche, Arbitrum.
- Scan exhaustif des `Approval` (spender) : mainnet **5 paires** (toutes = SquidRouter, solde 0) ; Optimism 30 (router + `0xacc0…` qui a révoqué) ; Base 62 ; Polygon 32 ; Avalanche 22 ; Arbitrum 2 → **0 pullable**.
- BSC non scanné (RPC publics bloqués : dataseed limit, publicnode 403, Tenderly BNB 5,5 s/req).

### SquidRouterModule (`0x1f1d37a3…23ca`, exploit mai 2026, ~3,2 M$ / 86 Safe)
- `expressExecuteWithToken` public, `delegate` fourni dans le payload → `permissionsManager.hasPermission(safe, delegate, {module, "SWAP"})`.
- Scans `PermissionGranted` : mainnet 322 grants → 312 paires → 66 Safe module activé → 64 paires / 33 Safe avec permission SWAP → **tous vides** (max 0,13 $) ; Base 335 grants → 60 paires / 31 Safe → **0 fonds**.

### Divers
- Argent (oct. 2026) : replay de signatures 2020 → wallets déjà drainés.

## 2. Tournant : les règles « argent live prenable »
- `~/bb-work/knowdit/REGLE_CRITERE.md` + `STANDARD_MONEY_LIVE.md` :
  - objectif unique = **profit net en $ pour un attaquant non privilégié sur l'état live** ;
  - **capital illimité** (flash loans, multi-tx) ; rejet incohérence/DoS/griefing/dust (< ~0,2 $) ;
  - chaîne de valeur complète et chiffrée ; **PRIVILEGE ESCALATION IS IN SCOPE** (obtenir un rôle par un bug = valide).
- `pipeline/scripts/mix.py` patché (REVIEW/FALSIFY) puis **abandonné** (pipeline pas performante ; le chasseur = knowdit).

## 3. Refonte du chasseur knowdit
- Constat : l'**autoloop ne lit pas** `knowdit-*.md` (seul `review-findings --scope-file` le fait) → lancer `workflow review-findings --scope-file STANDARD_MONEY_LIVE.md` après chaque run.
- `safe_wave.sh` :
  - `--project $nm:…` (avant : nom littéral « name » → conflits de DB) ;
  - `set_mission_profile.py` avant chaque autoloop (génère le profil si absent + injecte la mission dans `domain_summary`/`out_of_scope_notes`) ;
  - `knowdit-standard.md` + `AUDIT_SCOPE.md` copiés dans chaque repo cible ;
  - **postrun automatique** : `spec_triage.py` (garde `money` + `privesc`, jette `priv`/`grief`/`dup`/`other`) → `spec_prune.py` → `catchup.sh` (`agentic fuzz --fuzz-max-specs 0` → `reflect` → `review-findings --scope-file`) ;
  - `FUZZ_SPECS=1` pour l'autoloop (fuzz illimité seulement sur les specs retenues).
- Outils créés : `spec_triage.py`, `spec_prune.py`, `postrun.sh`, `catchup.sh`, `set_mission_profile.py`, `postmortem.py`, `classify_findings.py`, `build_money_db.py`, `import_dhl_kg.py`, `make_target_from_candidate.py`.

## 4. Runs et post-mortems
| Cible | TVL | Durée | Specs | Fuzzées | ValidFinding | Après review standard |
|---|---:|---:|---:|---:|---|---|
| native-credit-pool | 15,8 M$ | 57 min | 19 | 2 | 2 × Medium | 2 `ReviewedOutOfScope` (epochUpdater privilégié ; frais bloqués/griefing) |
| flying-tulip-lend | 8,5 M$ | 53 min | 13 | 2 | 1 × Low (permit EIP-2098) | `ReviewedOutOfScope` |
| strata-markets | 6,9 M$ | relancé 23:27 | — | — | — | en cours (KG money-only) |
| spectra-v2 | 9,2 M$ | relancé 23:27 | — | — | — | en cours (KG money-only) |

- **Goulot découvert** : `--fuzz-max-specs 1` × 2 cycles → **2 specs testées sur 19** (17 hypothèses jamais fuzzées).
- Triage des 28 specs non testées : 0 `money` (ncp) / 0 `money` (ftl) → pas de jackpot manqué, mais le tri évite de payer 2 h de forge.

## 5. KG money-only
- `classify_findings.py` : 996 findings historiques classés par LLM → **196 MONEY (~20 %)**.
- `knowdit_money.db` (copie filtrée de knowdit.db) : 196 findings / 240 sémantiques / 566 liens.
- `import_dhl_kg.py` : **208 hacks DeFiHackLabs 2025-2026 (usd>0)** importés (+208 findings, +208 sémantiques, +208 liens) → **404 findings / 448 sémantiques / 774 liens**.
- `safe_wave.sh` pointe sur `knowdit_money.db` → mapping allégé (strata-markets : 9 cibles vs **65** sémantiques hist. au lieu de ~220-450).

## 6. Leçons / à retenir
- Les drains connus ne laissent rien : après hack, les allowances sont révoquées et les contrats vidés.
- Un bug « privilégié » n'est un finding que si un non-privilégié peut **obtenir** le rôle (privesc).
- L'autoloop knowdit ne lit pas le standard d'engagement : passer par `review-findings --scope-file`.
- Toujours mettre `--fuzz-max-specs 0` (ou trier les specs avant) sinon 17/19 hypothèses sont jetées.
- Ne pas `pkill -f <motif>` dont le motif est dans sa propre commande (le shell se tue).

## Fichiers hors vault
- `~/bb-work/knowdit/` : `STANDARD_MONEY_LIVE.md`, `REGLE_CRITERE.md`, `ATOMICQUEUE_FINDING.md`, scripts du postrun.
- `/tmp/dhl/` : 365 PoCs DeFiHackLabs 2025-2026 ; `/tmp/dhl_usd.json` : analyse (montants, catégories, raisons).
- `~/bb-work/knowdit/poc/atomicqueue/test/` : PoCs fork AtomicQueue.
