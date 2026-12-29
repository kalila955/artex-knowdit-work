---
tags: [journal, pipeline, mix, bilan]
created: 2026-12-22
---

# 2026-12-22 — Bilan nuit 2 et état de la pipeline

## En une phrase
Détection stable (~50 % sur cas jamais vus), prover enfin fonctionnel quand l'hypothèse est juste (67 %),
mais la chaîne complète sans juge n'a donné qu'1 PoC validé sur 16 hypothèses → **pas de live aujourd'hui**.

## Chiffres clés
- **Holdout aveugle (9 cas)** : DÉTECTÉ **4/9** (elevatefi 0.95, map-protocol 1.00, novabox 0.85, ocean-protocol 1.00),
  PROUVÉ **0/9**, 0 faux positif. 31 min, 7,66 M tokens.
- **Dev (8 cas avec source)** : DÉTECTÉ **3/8** (sharwa 0.8, royal-io 0.8, nmt 0.95) ; PROUVÉ chaîne complète sans juge **1/8**.
- **Prover sur hypothèses justes (nmt, prove-only)** : 4/6 = **67 %** (gains 5 705 à 6 330 USDC volés à un Safe).
- **Chaîne complète sans juge** : 1/16 hypothèses valides (~6 %).
- **Coût nuit 2** : 3,80 M tokens (80 appels, 0 erreur) ; nuit totale ≈ 11,5 M.

## PoC validés (baselines dans runs/_baselines/)
- vtswaphook : 4 874 766 vATH (99 % réserve VT), sha `a074645c…`.
- dlmc : BEST 223 542 (pool USDT 226 119 → 0), valid=2, sha `d91c4aae…`.
- nmt (2026-05-25-new-market-trading) : BOUND-A1 valid=True, **6 329,95 USDC** (109 % du Safe victime), sha `8d6c4d01…` ;
  aussi TRUST-A1 5 705,95 USDC (sha `e18b5e9e…`), PERIP-A1 5 805,95, ORACL-A1 6 230,09 (mode hyps via juge).
  Mécanisme : SquidRouterModule sur un Safe → flash loan Balancer → pool Uniswap V3 malicieux → Axelar expressExecuteWithToken.

## Ce qui a été construit/corrigé les 21-22 déc
- prove-only (détection et preuve séparées) + **RECON on-chain** (le modèle interroge la chaîne : calls, logs, balances, storage).
- llm.py en SSE streaming (la passerelle coupait toute réponse > ~125 s en non-stream).
- Linter : mint() seulement pour les mints ERC20 (le mint légitime de position Uniswap V3 était bloqué à tort).
- Validateur : lit `Attacker <nom> Before/After` (tous tokens) + décimales (USDC/USDT 6, WBTC 8) ; anti-dust correct ; anti-wrap.
- logfix (forge PASS mais gain illisible → relance « réécris les logs »), addr_precheck (39/41 hex), plafond carryover review,
  falsify 1 appel groupé, round2 OFF par défaut, budget prove 1200 s / 3 tentatives, timeout mix 2100 s.
- Préparation live SANS lancement : live_pick.py (21/40 candidats TVL 0,5–20 M$), live_package.py (paquet dolomite testé à blanc).

## GO/NO-GO live → NO-GO
- Cond. 1 (≥ 2 dev validés chaîne complète sans juge) : 1/2 ✗ (et le cas est contaminé).
- Cond. 2 (prover ≥ 1/3 sur hyps choisies par la pipeline) : ~6 % ✗.
- Cond. 3 (aucun contournement linter/validateur) : ✓.
→ Rester sur le banc. Outils live prêts, aucun run.

## Goulot restant
1. **Détection** : 3/8 dev, 4/9 holdout — la moitié des bugs réels passent à travers.
2. **Sélection review** : la bonne hypothèse n'est retenue que 1 fois sur 3 cas détectés (sharwa ORACL-A1 évincé 2×).
3. Le prover n'est plus le problème (stable, honnête : tous les échecs sont des « NON CONFIRMÉ » honnêtes ou du dust).

## Prochaines étapes proposées
1. Détection : diversité des prismes + feedback detect→prove (réinjecter les vecteurs prouvés : spoof, flash loan…).
2. Valider la chaîne complète sur des cas dev **propres** (jamais passés par le juge).
3. Ensuite seulement : GO live (1 protocole petite TVL, fork local au bloc courant, jamais de transaction réelle).

Voir aussi : [[Methodologie/Pipeline MIX — banc, résultats et état (déc 2026)]], [[Journal/2026-12-22 nuit 2 — pipeline]], `docs/AMELIORATIONS.md`.
