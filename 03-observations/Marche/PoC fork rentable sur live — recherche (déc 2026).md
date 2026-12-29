---
tags: [recherche, live, poc-fork, rentable, 2026]
created: 2026-12-21
---

# PoC fork rentable sur protocoles live — ce que dit la recherche (déc 2026)

Objectif : passer de « leads tués » à un **PoC fork honnête avec profit** sur un protocole live (de préférence dans un programme actif). Cette note compile les données 2026 + les méthodes qui marchent + ce qu'on change dans la boucle.

## 1. Où sont vraiment les pertes en 2026 (et donc les PoC qui payent)
- **Sherlock (234 incidents, jan–oct 2026, 1,19 Md$)** : Token & Share Accounting + Oracle + Protocol Logic = **46,6 % des incidents mais 22,3 % des pertes** ; Access Control + Bridge = **26,5 % des incidents mais 57,8 % des pertes** (gros montants via clés/signers/settings). Autrement dit : les bugs de contrat on-chain sont fréquents et accessibles à un PoC fork ; les grosses pertes passent souvent par des clés (hors périmètre d'un PoC smart contract).
- **Guardian, oracles 2026** : 14 incidents — thin/spot market (6, 159 M$ : Tectonic, Venus, YieldBlox, Moonwell MAMO, Nostra, Papertrade), signer/price verification (2, 32,8 M$), faulty/misconfigured feed (3, 30,8 M$), unvalidated swap output (1, 18,4 M$), manipulable accounting/NAV (2, 10,2 M$ : Summer.fi, Makina).
- **Guardian, novembre 2026 (40 incidents, 65,56 M$)** : infra/clés/social engineering = 71 % des pertes ; Protocol Logic = 14 incidents (7,62 M$), Input Validation 3 (4,13 M$), Token & Share Accounting 3 (3,82 M$).
- **Nov–déc 2026, hacks Solidity ≥ 100 k$** (DeFiLlama) : ApeChain Bridge (9,87 M$ unbacked mint), Bebop (5,3 M$ signature verification), K3 Capital (3,43 M$ input validation), Dory (2,31 M$ protocol logic), MSTFinance (1,19 M$ reward logic), Endurance Bridge (1,04 M$), ACryptoS (0,67 M$), TENDRIL (0,55 M$ swap logic), Premia V3 (0,44 M$ withdrawal logic), Panoptic V2 (0,4 M$ fee accounting, 19 déc).
- **Classes à viser en priorité pour un PoC fork** : (1) fee/reward/accounting (mise à jour dans le mauvais ordre, échelle, arrondi, don), (2) withdrawal/swap/input validation, (3) oracle intégration (signature, fraîcheur, bande, staleness), (4) rôles/authority (bypass, capability), (5) freezes.
- **À déprioriser** : key compromise, frontend/infra, social engineering — pas de PoC fork possible.

## 2. Programmes live exploitables maintenant (déc 2026)
- **Metric** (Immunefi, live 10 nov 2026, max **500 k$**, TVL ~34,6 M$, ETH+BSC, PoC runnable requis) — cible active. Impacts acceptés (page scope, 20 déc) : Critical = update de prix acceptée sans signature Pyth/Chainlink valide ou push compressed-feed par un pusher non autorisé ; vol direct de fonds ; freeze permanent ; insolvabilité. High = bypass des caps de frais admin ou du timelock price-provider ; swap hors bande / au-delà de la staleness ; usage non autorisé des rôles (factory owner, oracle ADMIN_ROLE, propAMM adapter admin) ; vol de yield/royalties non réclamés ; freeze temporaire. → **générer les leads directement depuis ces impacts** (fait le 21 déc, cf. leads.jsonl).
- **Derive v3** (Immunefi, live 17 déc 2026, max **250 k$**, smart contracts, margining/settlement options, perps, spot) — à considérer comme cible suivante.
- **Immunefi audit competitions** (pool ~14–21 k$, PoC runnable requis) : Intmax V3 (~29,9k nSLOC, fin 20 déc 2026), Polyester (Zipper bridge + FundingAccount, ~2 236 nSLOC, fin 20 déc 2026) — fenêtres très courtes, à surveiller.
- Autres programmes récents à scope Solidity modéré : Royco (audits publics), Kleidi, Strata (250 k$), Alchemix V3 (150 k$), Intuition (100 k$). Règle : vérifier fenêtre + known issues + KYC **avant** de lire le code (cf. selfagent : vrai bug, 0 $ car le concours était fermé).

## 3. Ce que les IA ont réellement trouvé sur du live (2025-2026)
- **Octane** (fév 2026) : l'IA produit la root cause + le chemin d'exploit, un chercheur humain valide/reproduit/disclose → **bounty Immunefi 100 k$**.
- **Veria AI / Aleo snarkVM** (juin 2026) : forge de preuve (Fiat-Shamir non absorbé) trouvée en ~4 h, PoC le lendemain, 65 k$.
- **Claude Opus 4.8 / Zcash Orchard** (29 mai 2026) : faille de soundness vieille de ~4 ans trouvée en ~1 jour avec PoC.
- **Starknet legacy Cairo 0** (nov 2026, Verity Labs) : Gemini Carbon cherche les contrats vulnérables, DeepSeek/Kimi simulent les attaques sur forks, 82,8 ETH sauvés sur 12 000 wallets en < 1 jour.
- **zksecurity** (2026) : pipeline double-agent — Opus 4.6 auditeur + Codex 5.3 validateur indépendant (et inversement) + skills → 30 findings, bounties ; OpenVM zkVM : bug critique CVE-2026-46669.
- **selfagent / Alchemix v3** (2026) : 3 280 lignes lues, 1 vrai bug (rôle `operator` réécrit le mapping vault d'un adapter), PoC tourne → 0 $ car la fenêtre du concours était fermée.
- **Bartosz Barwikowski (Devconnect 2026)** : « How to steal $5M with a read-only bug » — bug read-only + oracles déterministes + flash loan → Metastable 2 M$ et Bucket 3 M$ ; il a écrit un outil sur bytecode décompilé pour scanner ~50 candidats au lieu de lire à la main.
- **API3** (nov 2026) : bug de staking vieux de 5 ans, passé 4 audits, trouvé en 2026 ; l'équipe a supprimé le mint plutôt que de continuer à défendre le code legacy.
- **Verity/AI agents** : « AI agents now find smart contract exploits for about a dollar an attempt » (API3) — le coût d'attaque a chuté ; la fenêtre est aux agents + validation humaine.

## 4. Méthodes qui marchent (PoC fork sur état live)
1. **Anyone-Can-Take (TxRay, arXiv 2602.01317)** : chercher les opportunités « permissionless » déclenchables par n'importe qui avec l'état public et les interfaces standard. Sur 114 incidents ACT, TxRay identifie 109 ACT et 105 root causes alignées. Question à poser à chaque fonction : *qu'est-ce que n'importe qui peut faire avec l'état public pour gagner de l'argent ?*
2. **PoCEvaluator (fév 2026)** : un bon PoC fork = C1 compile, C2 s'exécute sans revert inattendu et satisfait des **oracles sémantiques** (assertions d'invariant/perte/profit), C3 sur un fork déterministe d'état live (pas des mocks). → notre `check_poc.py` + `gate.py` couvrent C1-C2-C3 ; ajouter des assertions d'invariant explicites dans le test.
3. **Fork-state fuzzing** : IntentFuzz (arXiv 2609.13004) forke 24 déploiements live et confirme 17 violations d'invariants sur 8 repos ; harnais d'invariants stateful sur bytecode live (Cybernetic Security Fleet) ; Echidna/Medusa/Foundry invariant sur états live. À ajouter dans nos cycles sur LiquidityLib/SwapMath/extensions.
4. **Orchestration multi-agents + validation** : A1 (arXiv 2507.05558) — 6 outils, oracle de profitabilité binaire, traces, raisons de revert, itérations ; jusqu'à 8,59 M$ par exploit. EvoPoC (arXiv 2605.02868) — graphes de connaissances hiérarchiques + SMT + simulation d'actifs : 96,6 % de succès d'exploit sur 88 attaques réelles, 85 PoC reproduits. V2E — PoC guidé par le profit (triggerability + profitability).
5. **Double agent / avocat du diable** : un modèle propose, un autre (ou le même avec un prompt adversarial) cherche à casser l'hypothèse ; zksecurity + Octane (« human validates ») montrent que la validation séparée est le facteur de survie.
6. **Décompilation + recherche outillée** : quand la source manque (comme les extensions privées de Metric), `cast disassemble`/`cast sig` + recherche sur bytecode décompilé (Bartosz) — et vérifier on-chain plutôt que croire l'API (leçon cycle 4).
7. **Fenêtre & unicité d'abord** : vérifier known issues, audits, concours passés, date de fin du programme ; un vrai bug hors fenêtre vaut 0 $.

## 5. Ce qu'on change dans la boucle (appliqué le 21 déc)
- Leads Metric régénérés depuis la page scope : (a) bypass fee caps / timelock price-provider, (b) update de prix acceptée sans signature Pyth/Chainlink valide ou pusher non autorisé, (c) usage non autorisé des rôles (factory owner, ADMIN_ROLE, propAMM adapter admin), (d) vol de yield/royalties non réclamés, (e) freeze permanent/temporaire, (f) swap hors bande/staleness.
- Ajout d'une étape « ACT check » dans le planner : pour chaque invariant, formuler l'attaque comme une action permissionless.
- Ajout d'assertions sémantiques (profit attacker + perte cible + invariant) dans le test, et d'un test baseline négative.
- Priorité de cibles : Metric puis Derive v3 (250 k$, live 17 déc) ; surveiller les audit competitions Immunefi (fenêtres courtes).
- Ne pas oublier : le **PoC fork** est la seule preuve ; les résultats d'API/parametric (ex. metadata Metric) peuvent mentir → toujours lire on-chain.

## 6. Sources
- sherlock.xyz/post/attack-vectors-defense-standards-2027 (2026) ; guardian.security/blog/oracle-exploits-2026/ ; guardian.security/blog/defi-exploits-monthly-review/ (nov 2026) ; kannaudits.com/blog/web3-exploits-2026-causes-losses-lessons
- immunefi.com/bug-bounty/metric/scope/ (20 déc 2026) ; docs.immunefi.foundation/november-2026-immunefi-ecosystem-update/ ; x.com/immunefi/status/2133555887285719301 (Derive, 17 déc 2026)
- arxiv.org/pdf/2602.01317 (TxRay) ; arxiv.org/pdf/2609.13004 (IntentFuzz) ; arxiv.org/html/2605.02868 (EvoPoC) ; arxiv.org/html/2507.05558 (A1)
- octane.security/post/octane-hits-top-of-immunefi-leaderboard-for-identifying-critical-vulnerability (12 fév 2026) ; verialabs.com/blog/forging-transactions-on-aleo/ ; dev.to/ofirbaranesadagent/i-read-3280-lines-of-a-live-defi-protocol-and-found-a-real-bug-with-nowhere-to-send-it-3dhg ; veritylabs.dev/our-work/starknet-legacy-contract-rescue ; blog.zksecurity.xyz/posts/bron-bugs/
- streameth.org Devconnect 2026 « How to steal $5M with a read-only bug » (Bartosz Barwikowski) ; bitkub.com article API3 (nov 2026)
