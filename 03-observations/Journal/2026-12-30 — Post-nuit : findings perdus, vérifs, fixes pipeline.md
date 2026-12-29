---
tags: [journal, knowdit, 2026-12-30, wildcat, monolith, steer, harmonix, post-mortem, pipeline-fix]
created: 2026-12-30
---

# 2026-12-30 — Post-nuit : findings perdus, vérifs on-chain, fixes pipeline

## En une phrase
En re-vérifiant la nuit du 29 (et les vagues précédentes), on a trouvé **2 pertes mécaniques de findings** (prune + persistance reflect→review) et **7 findings supprimés par le triage** — tout a été revérifié on-chain : **aucun live-takeable**. Les scripts sont réparés. Les 2 seuls findings revus in-scope (**wildcat**, **monolith**) restent latents.

## 1. Ce qui avait été perdu

### A. `spec_prune.py` supprimait des `valid_finding`
Le prune de triage supprime les specs non gardées ET leurs reflections/valid_finding. Or certaines specs non gardées avaient déjà produit un ValidFinding (autoloop). Comparaison backup `*.bak_triage_*` vs DB :

| Cible | Spec supprimée | Sév. | Sujet | Devenir |
|---|---|---|---|---|
| eth-strategy | 7 | Medium | réentrance `_deposit` via asset à hook | classé « other — HookAsset aux » ; **asset live = USDS (pas de hook)** → non exploitable |
| harmonix-finance | 3 | Medium | replay signature ERC721/BurnRegistry | pas déployé |
| monolith-market | 3 | Medium | (dup de keep #2 — stale-oracle) | couvert par le Medium in-scope déjà revu |
| origin-dollar | 2 | Medium | pendingGovernor survit à initialize | doublon de keep #1 → ReviewedOutOfScope (privilégié) |
| spectra-metavaults-outside-v2 | 2 | Medium | bridgePaths survit à unregister | classé « priv » (re-registration requiert l'autorité) |
| steer-protocol | 2, 6 | Medium | manip spot au deposit / inflation 1er déposant | doublons des keep #5 et #1 ; pas de vault live |
| wildcat-protocol | 1 | OOS | OutOfScope | — |

### B. Persistance reflect → review (bug DB/WAL, non élucidé)
Les `INSERT INTO reflection ... RETURNING` réussissent dans le log (`rows_returned=1`) mais les lignes n'existent pas dans la DB vue par `review-findings` (même DB, même fichier). `sqlite_sequence` montre que les ids n'ont même pas été alloués.

| Cible | `Reflect finished` | DB finale |
|---|---|---|
| harmonix-finance | 4 ValidFinding (1 High + 3 Med), 12 réflexions | **0** reflection |
| steer-protocol | 5 ValidFinding (1 High + 4 Med), 6 réflexions | **1** (seule la 1re, id 3) |
| bifi | 3 ValidFinding (1 High + 2 Med), 4 réflexions | **2** (runs 9, 13) |
| stargate / origin-dollar / wildcat / eth-strategy | — | tout OK |

→ `review-findings` a vu 1 finding au lieu de 6 (steer) / 0 au lieu de 12 (harmonix) / 2 au lieu de 4 (bifi).
Contenu des perdus : **steer** (base « bare vaults » 0.7.6) — High : `_calcSharesAndAmounts` branche `_totalSupply==0` → `shares=max(amount0,amount1)` ignorant le solde préexistant (drain 1 wei) ; Med : inflation 1er déposant, manip spot au deposit (pas de `_checkVolatility`), fees `emergencyBurn`. **harmonix** — High : replay signature `ERC721V1.mint`→`ERC721V2.burn`→`BurnRegistryV1.burn` paie `recoverETH()` en boucle. **bifi** — Medium BFCModel (reward lane).

### C. Backlog « jamais revu » = déjà trié le 28/12
42 targets de la vague 28/12 22:36 avaient des `valid_finding` sans `finding_review` : en fait **traités par le triage du 28** (`triage/*.json`, `BILAN_NUIT_28.md`, `RESOLUTIONS_UNSURE.md`) : 153 findings → 117 KILL + 36 UNSURE, **tous résolus en KILL → 0 LIVE**. Seuls 2 Low restent « ouverts » sans gain (narausd T1, forest-road-vault T3).

## 2. Vérifs on-chain — aucun live-takeable

- **steer-protocol** (9,5 M$) : impls auditées déployées sur Arbitrum (`SushiSinglePosition… 0xd5532a58…`, `WhitelistedSingle… 0xdca3251e…`) + 4 beacons `SinglePositionUniswapV3/Sushi/Camelot/Horiza` pointent bien vers du code SinglePosition (`lowerTick()`), **mais 0 vault créé dessus** : les 716 `VaultCreated` du BareVaultRegistry (`0x9f5b097a…`) sont tous MultiPosition (395 Uni, 152 Sushi, 101 Camelot, 26 Horiza, 19 Pancake) + ScheduledJobs/Stability/DynamicJobs. ETH/OP/BSC/AVAX/Linea échantillons = multi ; Base = multi/staked ; Polygon = proxy beacon `getPositions()` (multi) + supply 0.
- **harmonix-finance** : aucune création ERC721/BurnRegistry (58 créations Arbitrum + 18 mainnet du deployer `0x8737…`, impls des proxies vérifiés, emitters `Burned`/`Minted` passés au crible) → jamais déployé.
- **bifi** : High `handlerViewProxy` réfuté (pas de `setAmount` dans le `TokenHandler` réel `0x47be…`, pas de collision, `eth_call` revert) ; BFCModel live `0x488933…` a `rewardPerBlock=0` (10,4 M BiFi mais émission finie).
- **wildcat-protocol** : dépôts **ouverts** via `OpenAccessRoleProvider 0x5620…` (correction : pas bloqués par les hooks), mais aucun chemin live : pas de holder sanctionné (top-100 de 14 marchés = 0), oracle Chainalysis actif, sentinel unique `0x437e…`, batches pending tous uniformes (SLNUSDC 1,224427 < sf 1,22470 ; wmtUSDT/wmtcbBTC expirés ; kPhoenix burn=0), seuls kPhoenix/HALAL ont des batches mélangés avec TA≈0. `nukeFromOrbit` sim → revert `BadLaunchCode`.
- **monolith-market** (8,7 M$) : **Medium in-scope déjà revu** (reflection 2) — « Stale-oracle unwind lets any caller liquidate healthy borrowers at a fabricated decayed price ». Vérif : 2 factories → 7 Lenders, feeds frais vs `stalenessThreshold` (âges 1,2k–25k s / seuils 86k–108k s ; 2 feeds seuil 1 an à ~50 j) → précondition fausse aujourd'hui.
- Autres : eth-strategy (asset USDS), origin-dollar (privilégié), privacy-boost pools initialisés (Optimism `0xca68…`, Base `0x71a0…`), mstable/origin-arm proxies initialisés, alphagrowth (permit2 canonique + pas de FoT), bitty-vaults (Aave v1 legacy), moneyfi/cork clones initialisés, index-coop (DoS), thedeep (lens view).

### Latents re-checkés le 30/12 00:16 (bloc 26 739 187)
- **wildcat** : rien à prendre ni bientôt. SLNUSDC pending batch expire ~15,9 h mais déjà full-burned à taux < sf (rejoindre = perdre 0,022 %). wmtUSDT/wmtcbBTC/kPhoenix expirés non traités, uniformes ou burn=0.
- **monolith** : feeds frais et actifs (1er s'est mis à jour 2426→1226 s). Seuls les 2 Lenders à seuil 1 an (âge 50 j) pourraient devenir stale dans ~10,5 mois sans update.

## 3. Fixes appliqués
- **`spec_prune.py`** : ne supprime plus jamais une spec portant un `valid_finding` (ajoutée de force au `keep`, log `PROTECT:`), et archive dans `rescued_valid_findings_<slug>_<ts>.json`. Testé (copie DB steer : spec 12 protégée).
- **`catchup.sh`** : après reflect, compte les `harness_run.violated=1` sans `reflection` → `WARN` + **relance `agentic reflect`** (max 2 fois) + `ALERTE` si reste ; `PRAGMA wal_checkpoint(TRUNCATE)` avant la review ; log `unreviewed valid_finding apres review`.
- **`postrun.sh`** : même si `keep=` est vide (triage non-money), lance `workflow review-findings` s'il reste des `valid_finding` sans `finding_review` (cas index-coop / thedeep).
- Syntaxe `bash -n` OK. `dreamhost` n/a.

## 4. État & suite
- **Rien de prenable trouvé** dans tout ce qui a été audité/trié (~300 findings) — latents : wildcat (2ᵉ burn), monolith (oracle stale).
- **4 cibles de la nuit non finies** : toros, wing-finance (interrompus lot 10), kuma-protocol, bancor-v2.1 (jamais lancées) → à lancer (safe_wave borné, 2 slots).
- **12 cibles jamais scannées** (échecs 28/12) : yuzu-money, lunarbase, silent-protocol, mezzanine, predmart, zoo-finance, native-credit-pool, origami-finance, dolomite, degenprime, regents-autolaunch, ripe-protocol.
- **Lancement des 4 : 30/12 00:24 — EN COURS.** `flash_proxy` relancé sur 8799 avec le python uv qui a fastapi (`/home/f/.cache/uv/archive-v0/KxdZceiuF2bBO9sQ/bin/python3`) via `systemd-run --user --unit=flash-proxy` (l'unité système précédente était en échec avec `/usr/bin/python3` : `ModuleNotFoundError: fastapi`). Vague lancée via `systemd-run --user --unit=wave-jackpot --collect ... bash safe_wave.sh toros wing-finance kuma-protocol bancor-v2.1` — un premier lancement en `nohup` (00:22) a été tué au timeout du shell, relancé en service systemd. Slots : toros + wing-finance, puis kuma-protocol, bancor-v2.1. Logs : `safe_wave.log`, `autoloop_<cible>.log`, `postrun_<cible>.log`.

## 5. Fichiers
- `~/bb-work/knowdit/spec_prune.py`, `catchup.sh`, `postrun.sh` (modifiés 29/12 23:57)
- `~/bb-work/knowdit/triage/*.json`, `BILAN_NUIT_28.md`, `RESOLUTIONS_UNSURE.md`
- `~/bb-work/knowdit/catchup_{steer-protocol,harmonix-finance,bifi}.log` (les verdicts perdus sont dans ces logs)
- `~/bb-work/knowdit/targets/*/knowdit.sqlite3.bak_triage_*` (états pré-prune)
- `~/bb-work/knowdit/targets/steer-protocol/knowdit.sqlite3` : 5 violated sans reflection ; harmonix 12 ; bifi 2 (non restaurés)
- `/tmp/opencode/wildcat_state3.json`, `steer_beacons.json`, `steer_impls.json` (scans on-chain)
