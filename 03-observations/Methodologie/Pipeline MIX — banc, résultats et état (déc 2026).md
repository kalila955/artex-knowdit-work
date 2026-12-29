---
tags: [pipeline, mix, banc, resultats, methodologie]
created: 2026-12-21
updated: 2026-12-22
---

# Pipeline MIX — banc, résultats et état (22 déc 2026)

Projet : `~/bb-work/pipeline` (scripts/, data/, packages/, runs/, proofs/, docs/).
But : produire des **PoC Foundry honnêtes et rentables sur fork** (le fork PoC est le livrable), pas de rapport ni de bug bounty.
Modèle unique : deepseek-v4.1-flash-1214 (Alibaba Token Plan ; quota mensuel ~171 M tokens ; ~46 % utilisé à la mi-nuit du 21).

## Noms courts
- **FULL** = `scripts/mix.py` — pipeline complète : KICKOFF → INDEX → BIBLE → AGENTS (routeur de lentilles) → REFUTE → invariants/fuzz (off par défaut) → REVIEW → FALSIFY → PRECHECK → PROVE → VALIDATE.
- **PROOF** = `scripts/prove.py` — preuve sur une hypothèse (`--hunt mix_hunt.json --hyp id`). Écrit le test, le répare, le passe sur fork (anvil local).
- **prove-only** = `mix.py --prove-only` : saute toute la détection, rejoue la preuve sur mix_hunt.json existant (détection/preuve séparées).
- **Baseline** = PoC de référence figé dans `runs/_baselines/` (+ sha256).
- **RECON** = phase de reconnaissance on-chain dans prove.py : le modèle demande ≤ 8 requêtes en lecture seule (eth_call, logs, balance, code, storage) au bloc du fork, les réponses réelles sont injectées dans le prompt de génération.

## Banc GYM
- 418 notes 2026 → 66 ready Solidity → 10 exclus → **56 utiles (38 dev / 18 holdout)**.
- Sources : 27 cas (18 dev + 9 holdout). Les 9 holdout avec source : singularity-finance, squidroutermodule, elevatefi, map-protocol, novabox, labubu-olpc, ocean-protocol, aidc, balancer-v1.
- 8 cas dev propres avec source : vtswaphook, sharwa-finance, new-market-trading, aztec-connect, royal-io, dlmc, verus-ethereum-bridge, goldpesa.
- Contaminés (vérité/truth lue) : judao, kipseli, ethervista, makina, bitbay, truebit, dxsale, squidmulticall, sharwa (paquet), **singularity (justification du juge lue 22/12)**, **nmt (hyps choisies via le juge le 22/12)**.

## Mesure aveugle holdout (9 cas, 22 déc 00h05, --force, 31 min, 7,66 M tokens, 0 erreur)
- **DÉTECTÉ 4/9** (4/8 hors singularity contaminé) : elevatefi 0.95 (ORACL-A1), map-protocol 1.00 (FLOW-A1), novabox 0.85 (EXECU-A1), ocean-protocol 1.00 (BOUND-A1). Non détectés : squidrouter 0.30, labubu-olpc 0.0, aidc 0.20, balancer-v1 0.0, singularity 0.0 (contaminé depuis).
- **PROUVÉ 0/9**, faux positifs 0 (le validateur durci rejette tout test non prouvé).
- Échecs de preuve : map-protocol FLOW-A1 test auto-déclaré NON CONFIRMÉ (précondition on-chain introuvable sans données) ; ocean/elevatefi tests compilés qui échouent (pas de profit) ; novabox jamais compilé ; nouveau cas limite : singularity ECONO-A1 forge PASS mais gain −1 (invalid).
- Leçon : la détection tient (~50 %), le goulot est le passage hypothèse → PoC, puis (après les progrès de la nuit 2) la détection + la sélection review.

## Résultats dev (au 22 déc 11h)
| Cas dev | DÉTECTÉ (juge) | PROUVÉ chaîne complète sans juge | Gain |
|---|---|---|---|
| vtswaphook | 0.0 | déjà validé avant (hors chaîne, baseline max) | 4 874 766 vATH (99 % réserve VT) |
| dlmc | 0.45 | déjà validé avant (30 déc) | BEST 223 542 (pool USDT 226 119 → 0) ; valid=2 |
| nmt (new-market-trading) | ✓ 0.95 (contaminé) | ✓ **1/8** : BOUND-A1 valid=True (forge PASS, hard=[], flags=[]) | **6 329,95 USDC** (109 % du Safe victime) |
| sharwa | ✓ 0.8 (ORACL-A1) | ✗ 0 valid (2 essais sans juge : 0/3 puis 0/4) | — |
| royal-io | ✓ 0.8 (BOUND-A1) | ✗ 0 valid (near-miss démystifié en dust ; 3× NON CONFIRMÉ honnête) | — |
| aztec-connect | 0.2 | non tenté | — |
| verus-ethereum-bridge | 0.0 | non tenté | — |
| goldpesa | 0.2 | non tenté | — |

- Repro prover sur nmt (hyps justes, via juge, prove-only) : passe 1 = 1/3 (PERIP-A1), passe 2 = 3/3 (TRUST-A1, PERIP-A1, ORACL-A1) → **4/6 = 67 %**, ≥ 1 valid par run sur 2/2. Gains 5 705,95 → 6 329,95 USDC (Safe victime, SquidRouterModule + flash loan Balancer + pool Uniswap V3 manipulé + Axelar expressExecuteWithToken).
- Chaîne complète sans juge : **1/16 hypothèses valides** (~6 %).
- Baselines clés : vtswaphook `a074645c…` (4 874 766 vATH), dlmc BEST `d91c4aae…` (223 542), nmt TRUST-A1 `e18b5e9e…`, nmt BOUND-A1 `8d6c4d01…` (6 329,95 USDC). Fichiers dans `runs/_baselines/`.

## GO / NO-GO live (22 déc 08h55) → **NO-GO**
Conditions : (1) ≥ 2 cas dev validés par la chaîne complète sans juge ; (2) taux valid prover sur hyps choisies par la pipeline ≥ 1/3 ; (3) aucun contournement linter/validateur.
- Cond. 1 : **1/2 ✗** (nmt BOUND-A1 seulement, et cas contaminé).
- Cond. 2 : **~6 % ✗** (1/16 hyps).
- Cond. 3 : **✓** (hard=[], pas de cheatcode, gain ≫ dust ; anti-triche renforcé).
Outils live prêts mais NON utilisés : `scripts/live_pick.py` → `data/live_candidates.json` (21/40 candidats, TVL 0,5–20 M$, Eth/Arb/Poly, Sourcify v2) ; `scripts/live_package.py` → paquet test `packages/live-2026-12-22-01` (dolomite, arbitrum, bloc 535 573 029, 4 cibles, 113 sources, anonymat OK). Aucun run live, aucune transaction.

## Ce qui a changé dans la pipeline (21-22 déc)
- **prove.py** : phase RECON (onchain_tools.py : call/logs/balance/code/storage) ; budget `--budget` 1200 s + arrêt propre avec résultat partiel ; tentative max 3 (gén + 2 réparations) ; relance courte si reasoning sature ; logfix (forge PASS mais gain illisible → 1 relance « réécris UNIQUEMENT les logs ») ; addr_precheck (littéraux 39/41 hex, solc 9429, correction ciblée) ; prompt : « logge les soldes avant/après du token QUE TU GAGNES (`Attacker <NOM> Before/After`) ».
- **validate_proof.py** : lit toutes les paires `Attacker <nom> Before/After` (hors `Native`) ; contrôle dust avec décimales (USDC/USDT=6, WBTC=8, sinon 18) ; anti auto-financement (wrap WETH) ; gain > 10× gaz.
- **linter (prove.py)** : `mint()` interdit seulement pour les mints ERC20 (interface `mint(address,uint256)`/`mint(uint256)` ou contrat local avec mint) — les mints légitimes (NonfungiblePositionManager.mint(MintParams), etc.) passent.
- **mix.py** : round2 OFF par défaut (`--with-round2`) ; falsify = 1 appel groupé ; plafond carryover (conf ≤ 0.6, max 1 carryover, `apply_carryover_cap` + règle diversité) ; timeouts prove 2100 s.
- **llm.py** : streaming SSE obligatoire (`stream: true`, `include_usage`) — sans ça la passerelle coupe toute réponse > ~125 s ; parser `_parse_stream`.
- Scripts utiles : `pick_hunt.py`, `refresh_ledger.py`, `pass_summary.py`, `pass_cost.py`, `score_summary.py`, `lint_probe.py`, `probe_llm.py`, `probe_stream.py`, `probe_rpc.py`, `live_pick.py`, `live_package.py`.
- Bug corrigé : `from_block: 0` traité comme absent dans les requêtes logs (fenêtre forcée à block−50000) ; fenêtres logs bornées (≤ 100k blocs, RPC public limite 10k logs).

## Le vrai goulot restant (22 déc)
1. **Détection** : 3/8 dev, 4/9 holdout aveugle — la moitié des bugs réels ne sont pas détectés.
2. **Sélection sans juge** : la review ne retient l'hypothèse juste que sur 1 cas détecté sur 3 (sharwa ORACL-A1 évincé deux fois).
3. **Aucune validation propre de bout en bout** : le seul cas validé sans juge (nmt) est contaminé.
Le prover, lui, est stable et honnête (67 % sur hyps justes). Prochaines priorités : détection (diversité des prismes, feedback detect→prove), puis valider la chaîne complète sur des cas dev propres avant tout live.

## Coûts
- Holdout aveugle (10 cas en parallèle) : 7,66 M tokens, 31 min, 168 appels, 0 erreur (0,42–1,04 M par cas).
- Nuit 2 (02h20 → 10h30, fenêtre officielle) : 3,80 M tokens, 80 appels, 0 erreur ; nuit totale ≈ 11,5 M.
- Quota plan : ~171 M/mois (à ~23h47 le 21 : 46 % utilisé).

## Voir aussi
- Journal : [[Journal/2026-12-22 nuit 2 — pipeline]], [[Journal/2026-12-21 nuit auto — pipeline MIX]]
- Docs projet : `docs/AMELIORATIONS.md` (journal détaillé des changements), `docs/AUTO_PLAN_NUIT2.md`
- [[Architecture MIX — synthèse des projets connus]], [[Harness de replay]], [[Benchmarks]]
