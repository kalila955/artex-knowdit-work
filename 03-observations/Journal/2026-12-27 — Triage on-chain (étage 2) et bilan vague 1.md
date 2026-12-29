---
tags: [journal, triage, onchain, knowdit, 2026-12-27]
created: 2026-12-27
---

# 2026-12-27 — Triage on-chain (étage 2) + bilan vague 1

## En une phrase
Vague 2 stoppée par l'opérateur. L'étage manquant du funnel est construit (`triage.py` + `to_hunt.py`) et passé sur la vague 1 : **30 findings distincts → 19 KILL, 11 UNSURE, 0 LIVE** → aucune piste rentable, **aucun token de prover dépensé**.

## Ce qui a été construit
- `~/bb-work/knowdit/triage.py` — **étage 2 (triage on-chain)** des `valid_findings` Knowdit :
  - entrée : `scan-<slug>/cycle_*/valid_findings/*.json` + paquet live (`pipeline/data/live_packages.json` + `pipeline/packages/<cid>/package.json`) ;
  - **panneau on-chain** : code, solde natif, holdings du paquet (USD), slots EIP-1967 impl/admin/beacon, `owner()`, `implementation()` ;
  - par finding : modèle flash (clé token-plan) + accès **lecture seule** à la chaîne au bloc du paquet (≤ 8 requêtes/tour, 2 tours) → verdict **LIVE / KILL / UNSURE** + fait + raison + gain estimé ;
  - dédup par cause racine (préfixe summary normalisé) ; sorties `triage/<slug>.json`, `triage/summary.json`, `triage/ledger.jsonl` (tokens/secs/requêtes par finding), `triage/<slug>.panel.txt`.
  - Règles : KILL seulement sur un FAIT vérifiable (code ou on-chain) ; jamais sur un doute, un storage vide, une liquidité absente ou un code incomplet.
- `~/bb-work/knowdit/to_hunt.py` — **pont triage → preuve** : transforme un finding LIVE/UNSURE en hypothèse `prove.py` (titre/preconditions/sequence/refs/impact/confiance) et écrit `pipeline/runs/<cid>/hunt_knowdit.json`. Refuse un KILL. Commande affichée :
  `cd ~/bb-work/pipeline && python3 scripts/prove.py --case <cid> --hunt runs/<cid>/hunt_knowdit.json --hyp <slug>-<T#>`
- Flash proxy relancé via `uv run --with fastapi --with uvicorn --with requests --no-project python flash_proxy.py` (le python système n'a plus fastapi).

## Résultat vague 1 — 8 cibles, 47 lignes → 30 distincts

| cible | chaîne | holdings $ (paquet) | distincts | KILL | UNSURE |
|---|---|---:|---:|---:|---:|
| origin-arm | mainnet | 372 056 | 7 | 4 | 3 |
| privacy-boost | optimism | 283 378 | 6 | 6 | 0 |
| alphagrowth | mainnet | 368 986 | 5 | 1 | 4 |
| mstable-v2 | mainnet | ~52 423 | 4 | 3 | 1 |
| jpy-defi | mainnet | 176 859 | 3 | 3 | 0 |
| fake-world-assets-v2 | mainnet | 313 298 | 2 | 2 | 0 |
| lido-lend | mainnet | 2 649 072 | 2 | 0 | 2 |
| narausd | mainnet | 9 186 952 | 1 | 0 | 1 |
| **total** | | | **30** | **19** | **11** |

Coût du triage : 287 289 tokens in / 216 555 out / 95 040 cached, 159 requêtes on-chain, ~30 min cumulées (workers 3, ~20 min mur). **0 token de prover.**

### Ce que le triage a tué (échantillon vérifié)
- **privacy-boost** (`0xca68…f620`, Optimism) : proxy EIP-1967 déjà initialisé — impl `0xb48a…`, admin `0x9d3f…`, `owner()` = `0x6476…` non nul → les 2 High « initialize front-run » + les 4 Medium « initialize » = **FP**. Les 2 Medium « bool du verifier ignoré » exigent `submitDepositEpoch` (`nonReentrant onlyRelay`) + `setDepositVerifier` (`onlyOwner`) → pas d'acteur non privilégié.
- **mstable-v2** : proxies Aave initialisés → 3 KILL, 1 UNSURE.
- **jpy-defi** : 3 KILL — griefing/DoS sans transfert de valeur à l'attaquant (« no attacker profit is realised »).
- **fake-world-assets-v2** : 2 KILL — `setCollectionsWhitelisted` = owner/whitelistManager (rôle), `payoutFees` ne paie pas l'appelant.
- **origin-arm** : 4 KILL (proxies/owner déjà en place, `registerLidoWithdrawalRequests` DoS sans gain), 3 UNSURE (pause ne gate pas les swaps, `collectFees` checkpoint, Proxy init `_data` vide).
- **lido-lend** : 2 UNSURE. Vérif manuelle : marché **settlement-enabled réel** (`id 0xe4af…de29`, controller `0xcf1b…`), 1 296,8 WETH supply / 1 174,1 WETH borrow, **9 borrowers tous HEALTHY** au bloc 26 715 674 (le plus tendu : 74,05 / 74,995), oracle = `WstEthRateOracle` (taux comptable Lido, non manipulable en flash loan). Le scénario bad-debt n'a **pas de victime aujourd'hui** ; et le gain attaquant est relatif (éviter une perte), pas un profit net.
- **alphagrowth** : 4 UNSURE (FoT dépôt ×2, permit2 ×2). Vérif manuelle : `reUSDe` = `ShareToken` OZ standard (pas de fee-on-transfer), Permit2 canonique `0x0000…78BA3` a 9 152 octets de code → probablement dead.
- **narausd** : 1 UNSURE (SafeProxy constructor, Low, pas d'exploit).

## Leçons
- Le grader Knowdit reste riche en « spec violations » qui ne sont pas des profits : **0/30** de chemin d'extraction par acteur non privilégié après triage.
- Le triage coûte ~10 k tokens par finding et tue 63 % sans prover ; les 11 UNSURE sont à trancher au cas par cas (le modèle ne conclut pas sans fait).
- Les classes « init front-run » se tuent avec 1 getter (`owner()` + slots proxy) → à mettre en filtre automatique dès l'étage 1.
- Toujours vérifier l'état réel : lido-lend a de l'argent et un marché settlement-enabled, mais aucun unhealthy borrower → pas de PoC.
- Ne pas compter sur un « Medium » pour un PoC rentable : viser les classes où l'attaquant **gagne** (share accounting, access control sur fonctions qui bougent les fonds, oracle spot).

## Suite — vague 3 (détection + triage d'abord, preuve seulement si LIVE)
Shortlist « première réussite petite mais réelle » (fonds réels + petit scope + récent, non scannés) :
`forest-road-vault` (489 k$, 1 contrat), `bitty-vaults` (492 k$, 6), `detrade` (747 k$, 4, base+mainnet),
`monolith-market` (8,7 M$, 2), `mezzanine` (15,5 M$, 2 — **déjà restaurée**), `nawa-protocol` (3,9 M$, 1),
`thedeep` (9,2 M$, 1, polygon), `the-gavel-protocol` (24 k$, 1, arbitrum).
Déjà restaurées non scannées : `derive-v3-options` (157 M$), `nonce-capital` (464 M$), `yuzu-money` (40,8 M$), `mezzanine` (15,5 M$).

## Vague 3 lancée — 10 petites cibles (27 déc 23:18 UTC)
Demande opérateur : « plus petit avec plus de chance ». Paquets `live-2026-12-28-01…15`, bloc 26 724 869–26 724 882 (mainnet) / 76 114 117–76 115 304 (base) / 537 274 498 (arbitrum).

| slug | cid | chaîne | holdings $ | cibles | force |
|---|---|---|---:|---:|---|
| almanak | live-2026-12-28-01 | mainnet | ~54 k | 2 | vault-as-a-service (43 k + 11 k) |
| sera | live-2026-12-28-03 | mainnet | 75 k | 1 | vault unique |
| rollx | live-2026-12-28-04 | base | 56 k | 2 | diamond / derivatives |
| vaultedge | live-2026-12-28-08 | base | 9 k | 1 | CDP |
| moneyfi-v1 | live-2026-12-28-10 | base | 11 k | 1 | yield strategies ERC4626 |
| frgmnt | live-2026-12-28-11 | base | 6 k | 1 | vault + flashloan (Aave/Morpho) |
| clovis | live-2026-12-28-12 | arbitrum | 24 k | 1 | vault V2 |
| forest-road-vault | live-2026-12-28-13 | mainnet | 489 k | 1 | RWA vault, 1 contrat |
| bitty-vaults | live-2026-12-28-14 | mainnet | 492 k | 6 | capital allocator |
| detrade | live-2026-12-28-15 | base | 747 k | 1 | risk-curator vault |

Écartés au packaging : `panoptic-v2`, `pepeteam-dex`, `gvnr-diamond-hands` (Sourcify 404) ; `lunarbase`, `predmart` (source de l'implémentation 404 → proxy seul) ; `ripe-protocol` (Vyper) ; `degenprime` (surtout tokens meme). Corrigés : `rollx`/`vaultedge`/`frgmnt` (forge-std symlink + remap), `almanak` (deps forge-std-1.9.7 absent → symlink).
Autoloop lancé en parallèle sur les 10 (flash proxy 8799) ; logs `autoloop_<slug>.log`, sorties `scan-<slug>/`.

Voir [[Triage on-chain (étage 2)]] · [[Knowdit — KG d'audit Code4rena et autoloop]] · [[2026-12-27 — Knowdit chasseur + PoC norekt]]
