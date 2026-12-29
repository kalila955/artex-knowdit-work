# 2026-12-24 — Boucle prouveur (cron pipeline-proveur-auto)

Banc : data/prover_bench.json (5 vraies / 5 fausses). Objectif : ≥ 90 % des vraies prouvées, 0 fausse validée, fausses écartées < 10 min.

- **17:03** — Première vraie prouvée : ambient D1-D1, valid=True, hard=[], flag vm.warp/roll, **+160,62 WBNB** (~36 % du pool), 3 tentatives, ~16 min, ~462k tokens.
- **17:35** — bitmor ACCES-A2 (vraie) : valid=False, stopped=budget (1344 s, 208k tok). Mode d'échec : NO PROFIT — attaque passe mais la récupération finale est incomplète (~19 990 USDT leftover non récupérés ; 26,54 misés → 0,14 récupérés). Erreur compile n°1 : `console.log` ambigu.
- **17:40** — Correctif générique appliqué (prove.py PROMPT) : imports = forge-std seul + interfaces inline + jamais `library console` ; durée de test < 120 s, boucles ≤ 50, vm.warp/roll. Journalisé dans docs/AMELIORATIONS.md.
- **17:45** — Deux lots lancés en parallèle : `--only true` (bitmor PERIP-A1, boosthook BOUND-A1, unistreets MATH-A1) et `--only false` (ambient EXECU-A2, bitmor ACCES-A1, boosthook D1-D1, unistreets D1-D2, whalebit ACCES-A1).
- **17:51** — ambient EXECU-A2 (fausse) : valid=False en **496 s (~8,3 min, sous la cible 10 min)**, 291k tok. Le test s'est auto-déclaré NON CONFIRMÉ → rejeté comme preuve. Aucune fausse validation.
- **17:55** — Cycle cron : bitmor PERIP-A1 (vraie) en cours — recon 3 tours faisable=incertain (20 requêtes, ~312 s), 1er appel de génération revenu VIDE (finish=length, quirk reasoning connu) → retry court ; bitmor ACCES-A1 (fausse) en cours (recon tours 1-2 incertain). Rien lancé d'autre.

**Bilan à 17:55** — Vraies : 1/2 mesurées prouvée (ambient D1-D1 ✓, bitmor ACCES-A2 ✗). Fausses : 1/1 écartée vite ✓. Restent 3 vraies + 4 fausses en file.

## 18:24 — cycle cron
- 2e PoC VALIDE sur hypothèse VRAIE : **unistreets MATH-A1**, valid=True, hard=[], flags=[] (aucun drapeau), gain **+17 595,02 USDT** mesuré sur les soldes de l'attaquant (mise 26,54 USDT), soit **~99 % du hack réel (17 750 $)** — seuil des 50 % largement dépassé. 382 s, 120k tokens, 2 tentatives. Baseline figée (runs/_baselines/, sha256) ; ambient D1-D1 (+160,62 WBNB) figée aussi.
- bitmor PERIP-A1 (vraie) ✗ : mode = revert d'exécution ×2, réparation sans effet, budget épuisé (1246 s, 603k tok).
- boosthook BOUND-A1 : le gate recon avait tué à tort (faisable=« non » alors qu'un acteur non privilégié peut franchir le seuil dans la même tx) → correctif générique 18:12, re-mesure en cours (recon maintenant « incertain » ✓).
- Fausses : 4/5 écartées, **0 fausse validée** ✓. Mais unistreets D1-D2 écartée lentement (1140 s / 438k tok > cible 10 min / 300k). whalebit ACCES-A1 en cours.
- Score banc : VRAIES 2/4 validées (5e en cours) — cible ≥ 90 %.
- Quirk récurrent : 1er appel de génération vide (finish=length) sur 3 runs → ~4-5 min perdues à chaque fois.

## 18:52 — cycle cron (instance 2)
- BOUND-A1 (vraie) re-mesurée : valid=False, 1227 s / 483k tok, 3 essais. Modes : compile (conflit library console malgré la règle imports 17:40), NO PROFIT (flash loan cherché mais don finançable non calculé), createSelectFork au bloc latest+1 refusé.
- L'instance parallèle du cron a appliqué le correctif FORK (18:52) et relancé entry 3 + entries 1,2 (bitmor ACCES-A2, PERIP-A1) à 18:50.
- Banc : VRAIES 2/5 (ambient D1-D1, unistreets MATH-A1), FAUSSES 5/5 écartées, 0 validée.

## 19:15 — cycle cron
- BOUND-A1 (vraie) re-mesurée : valid=False, 0 essai forge — test « NON CONFIRMÉ » rejeté hard à la génération, run avorté sans réparation (287 s / 197k tok).
- ACCES-A2 (vraie) : valid=False, NO PROFIT — manipulation échoue à toutes les tailles (1306 s / 409k tok, 3 essais).
- Correctif générique (prove.py) : hard-lint à la génération → 1 régénération avec feedback du linter (règles NON CONFIRMÉ ≠ preuve, imports forge-std, fork au bloc exact, assertGt de gain mesuré). Trace `refixes`.
- Relancé BOUND-A1 (--entry 3 --force, pid 366600) ; PERIP-A1 (lot 1,2) toujours en preuve. Banc : VRAIES 2/5, FAUSSES 5/5 écartées, 0 fausse validée.

- 19:47 (cron) : BOUND-A1 tuée une 2e fois par le gate recon (« non » = seuil non atteint, jamais vérifié franchissable financé) en 179 s / 0 essai forge ; PERIP-A1 échoue en revert d'exécution (budget, 571k tok). Correctif générique : double-check adverse du « non » (1 appel court ; franchissable → reclasse incertain + ordre de chiffrer/financer la précondition). Relancé entry 3 --force (pid 401304) en parallèle du lot entries 10,11. Banc : vraies 2/5 validées, fausses 5/5 écartées.

## Cycle 20:05 (cron prouveur)
- BOUND-A1 (vraie) : le double-check du gate marche — plus de kill à 0 essai ; nouveau mode = revert précoce car l'emprunt (1 BNB) était 40 000× sous le seuil requis.
- EXECU-A2 (vraie) : NO PROFIT (60 rounds, -40 USDT de frais) ; run antérieur au correctif « boucles de distribution ».
- Correctif générique : règle TAILLE DU FINANCEMENT dans prove.py (emprunt = seuil + marge, montant symbolique interdit, logs Requis/Emprunte).
- Banc : VRAIES 2/9 mesurées validées, FAUSSES 5/5 écartées (0 validée). En cours : BOUND-A1 relancé, INVAR-A1, mix whalebit.

## Cycle 20:35 (cron)
- BOUND-A1 (run 20:05, règle TAILLE) : valid=False, 968 s / 3,2M tok, 0 forge. Cause racine : 1er appel finish=length → le retry court reconstruit le prompt SANS la section RECLASSEMENT (recon_block disait encore « faisable: non, seuil 40 000 BNB ») → test NON CONFIRMÉ → refix muet → REJETÉ. Vieux ws archivé (bench_BOUND-A1_bak2001).
- INVAR-A1 (run 20:22) : valid=False, 1021 s / 792k tok, génération muette DOUBLE (main + retry finish=length), recon « oui » perdue.
- EXECU-A2 re-mesuré avec PLAN DE RECONNAISSANCE + TAILLE : progrès net — 682 s / 970k (vs 1420 s budget), test financé dimensionné (logs Requis/Emprunte, flash 6 000 USDT), mode restant = REVERT D'EXÉCUTION précis (Pancake: INSUFFICIENT_LIQUIDITY_MINTED au mint LP), 3 réparations sans effet. Candidat correctif prochain cycle : boucle de réparation sur ce revert.
- Correctifs prove.py 20:35 (génériques) : recon_block hérite du RECLASSEMENT (le retry/refix le gardent) ; 3e relance minimale si retry muet ; raw retry/refix toujours sauvés.
- Relancé entries 3+11 --force (pid 477841, persistant). Banc : VRAIES 2/10 mesurées validées, FAUSSES 5/5 écartées, 0 fausse validée.

## 21:00 — cycle cron
- BOUND-A1 (run 20:33) : valid=False, 1355 s, stopped=budget, 1 essai forge. Progrès : reclassement hérité par le retry ✓, test financé (Requis 42 235 / Emprunte 42 735 BNB) ✓. Échec : `Flash reverted` — aucune source ne détient 42,7k BNB ; 0 réparation (budget mangé par appels muets finish=length).
- INVAR-A1 (run 20:34, code pré-20:58) : valid=False, revert INSUFFICIENT_LIQUIDITY_MINTED (couvert par correctif TOKEN À FRAIS de l'instance parallèle).
- Correctif générique 21:00 (prove.py) : LIQUIDITÉ SOURCE — recon interroge les soldes réels des sources de financement (1-3 requêtes), règle TAILLE item (4) : emprunt flash ≤ solde de la source sinon fractionner / log `Requis X > disponible Y`, consigne aussi dans le reclassement.
- Relancé : BOUND-A1 entry 3 --force (job persistant pid 519166) ; en cours : INVAR-A1 (post-20:35), EXECU-A2 (post-20:58).
- Banc : VRAIES 2/10 validées (ambient D1-D1, unistreets MATH-A1) ; FAUSSES 5/5 écartées, 0 validée.

## 21:30 — cycle cron (capitulation financière)
- BOUND-A1 (run 21:02) : valid=False, 855 s / 2,17M tok, 0 essai forge — recon « seuil de 40 000 BNB incompatible » SANS aucun solde de source interrogé, générateur écrit un test négatif NON CONFIRMÉ, refix muet (finish=length) → REJETÉ. La vérité du cas (diagnostic autorisé) confirme que l'attaque réelle finance le seuil par flash loan : échec prouveur.
- EXECU-A2 (run 20:58, correctif TOKEN À FRAIS) : valid=False, 1401 s / 2,78M tok, budget — le revert de mint LP a disparu ✓, nouveau mode NO PROFIT avec leftover (~6,28M tokens invendus, -8,7 USDT de frais).
- Correctif générique CAPITULATION FINANCIÈRE (prove.py) : (1) recon : soldes réels de ≥2 sources obligatoires avant un verdict de financement ; (2) génération : une raison sans soldes n'est pas un fait, écrire le test financé et laisser forge trancher ; (3) refix muet → relance minimale (miroir du retry 20:35).
- Relancé : BOUND-A1 --force + FIRST-A1 (entry 12, vraie, non mesurée). Banc : VRAIES 2/10, FAUSSES 5/5 écartées 0 validée.

## Cycle 21:53
- BOUND-A1 (relance 21:30, CAPITULATION FINANCIÈRE) : valid=False budget MAIS gros progrès — gate « franchissable », test financé par 3 flash loans fractionnés (44 853 WBNB requis = somme exacte), 2 essais forge ; échec restant = revert externe « Pancake: INSUFFICIENT_INPUT_AMOUNT » (jambe buy) réparé à l'aveugle (pas de trace car raison lisible).
- Correctif appliqué (prove.py) : trace -vvvv généralisée à TOUT FAIL non-NO PROFIT + sortie bornée tail -c 300k ; consigne « répare l'appel EXACT localisé ». Smoke test OK.
- FIRST-A1 (entry 12) : valid=False — mort INFRA (anvil 429 Rate limit sur eth_getStorage, test jamais exécuté, gas 0). Correctif « retry infra sans consommer d'essai » DIFFÉRÉ (entries 13,14 tournent) ; re-mesure FIRST-A1 au prochain cycle.
- Relancé : BOUND-A1 --force (pid 608466) + entries 13,14 ORACL-A1/ASYMM-A1 (pid 608491, vraies jamais mesurées). Banc : VRAIES 2/10, FAUSSES 5/5 écartées 0 validée.

## Cycle 22:28
- Lot 21:58 clos : ORACL-A1 ✗ (require suicidaire NO_V3_FLASH_POOL + refix muet coupé par le budget, 2,38 M tok) ; BOUND-A1 ✗ (essai 2 tué par son propre require « flash liquidity too low » — la réparation avec trace a fonctionné mais le financement est retombé sur une source unique). Banc : VRAIES 2/10, FAUSSES 0/5 validées.
- 2 correctifs génériques (prove.py) : (1) règle prompt « GARDES SUICIDAIRES DE FINANCEMENT INTERDITES » — liste de prêts construite à l'écriture depuis les sources réelles de la recon, fractionnée, require de découverte interdit ; (2) INFRA RPC 429 (différé à 22:02, appliqué) — retry anvil sur RPC roté sans consommer d'essai ni d'appel LLM, max 2, sinon stopped="infra".
- Relancé : FIRST-A1 (morte INFRA) + ORACL-A1 (pid 647586) et BOUND-A1 (pid 647597) avec les deux correctifs ; ASYMM-A1 finit sur le code 21:58.
- Prochaine étape : lire FIRST-A1 (l'INFRA retry sauve-t-il la mesure ?), ORACL-A1/BOUND-A1 (la règle (5) élimine-t-elle les requires suicidaires ?), ASYMM-A1.
- 22h49 boucle prouveur : ASYMM-A1 ✗ (split flash 4 pools TRANSFER_FROM_FAILED, requis 47,85k BNB) et BOUND-A1 ✗ budget (requires suicidaires disparus ✓ mais Buy success false — seuil 40k non financé). Instance parallèle : correctifs accélération + TEST EN ÉTAGES appliqués. Banc vraies 2/10, fausses 5/5 écartées. FIRST-A1/ORACL-A1 en cours.

## 23:11 — cycle cron prouveur
- FIRST-A1 (vraie) ✗ valid=False budget, 1435 s / 1,86M tok — mode = INFRA RPC 429 (fork anvil saturé par le mix balancer-v1 parallèle). Run démarré 21:45 sur le code PRÉ-correctif-infra → pas de retry infra. Le correctif (infra_sign + rotation RPC) est déjà dans prove.py : juste re-mesurer --force.
- ORACL-A1 (entry 13) en cours sur le code post-correctifs (étages + infra) : test initial hard-rejeté « NON CONFIRMÉ », régénération en cours.
- Rien lancé ni modifié ce cycle (lot actif). Banc : VRAIES 2/10, FAUSSES 0/5 validées.

## 00:33 (25 déc) — cycle cron prouveur
- FIRST-A1 (entry 12, vraie) enregistrée valid=True à 00:19 = **FAUX POSITIF** : le test swappe le solde natif PAR DÉFAUT de Foundry (2^96−1 wei ≈ 79 Mds de BNB) en USDT (native 2^96−1 → 0) ; le gain de 6 720 560 USDT vient du drain du pool WBNB-USDT, l'exploit réel n'a rien rapporté (`LP gained from split 0`). Blanchiment du solde artificiel = auto-financé.
- Correctif GÉNÉRIQUE du **VALIDATEUR** (validate_proof.py, oracle durci, pas prove.py) : hard-rejet si `native_before ≈ 2^96−1` (défaut Foundry) ET natif dépensé > 1 ether (capital) ⇒ profit auto-financé. Complète le check WETH-wrap existant.
- Vérifié : hors-ligne (rejette FIRST-A1 + un cas « 5 ether dépensés » ; garde ambient D1-D1, unistreets MATH-A1, dlmc — spent 0/None —, un cas gaz 0,5 ether, un gain natif légitime na>nb) + re-run réel `validate_proof --ws bench_FIRST-A1` ⇒ **valid=False** (forge passe toujours, 27,5 s).
- ORACL-A1 (entry 13, r3) tourne toujours (pid 800230, entré en forge/réparation à 00:29) ; il sera validé avec le validateur durci. prove.py NON touché. Une instance cron PARALLÈLE a appliqué la règle de boucle 00:20 (exploit bitmor ~5000 itérations).
- Banc : VRAIES **2/10** validées (FIRST-A1 retiré), FAUSSES 5/5 écartées, 0 validée ✓.
- Prochaine étape : lire ORACL-A1 r3 ; rejouer FIRST-A1 avec financement honnête (fee 0,1 BNB payé par USDT flash-swappé, PAS le défaut natif) + boucle ~5000 ; puis BOUND-A1 + ASYMM-A1.

## Cycle 00:54 (25 déc)
- ORACL-A1 r3 lu : **valid=False** (forge PASS 5/5 mais ABORT de tous les étages, gain 0→0 ; 1383 s / 2,28 M tok). Mode exact : la recon s'est terminée **sans aucun solde de source de financement** — le seuil (40 000 BNB vs 146) n'est apparu qu'au dernier tour et le prompt de continuation avait perdu la règle obligatoire « ≥2 sources » ; le générateur a vérifié UNE adresse fabriquée (Aave=0) puis abandonné (garde suicidaire), sans tenter le flash du DEX dominant.
- Référence (cas de travail) : pic ~77 036 WBNB injectés pour un gain net de 146,6 WBNB (~87 k$) ⇒ finançable par flash loans **fractionnés** (prime tolérée ≤0,19 %) — PAS non-prouvable par construction, c'est une faiblesse du prouveur.
- Correctifs génériques ×2 (prove.py) : (1) RECON_CONT_PROMPT réinsère la liquidité des sources OBLIGATOIRE ; (2) PROMPT génération : le solde natif par défaut de Foundry (2^96−1 wei) n'est jamais du capital (parité avec le validateur durci de 00:32). Vérifiés (py_compile, format_map, généricité).
- Relancé en fond persistant (pid 869677) : entry 12 **FIRST-A1** --force puis entry 13 **ORACL-A1** --force. Le mix.py live d'une autre instance n'est pas touché.
- Banc : VRAIES **2/10** validées ; FAUSSES 5/5 écartées, 0 validée ✓.
- Prochaine étape : lire les r4 ; puis re-mesurer BOUND-A1 + ASYMM-A1.
