---
tags: [etat-de-lart, ia, recherche]
created: 2026-12-20
---

# État de l'art — IA x bug bounty Web3 (déc 2026)

Réponse courte : **oui, des gens l'ont déjà fait, et plusieurs résultats sont vérifiés publiquement** — mais presque toujours avec un humain dans la boucle pour valider, et les chiffres « IA seule » sont plus modestes que la communication des startups.

## Cas réels (du plus vérifiable au moins vérifiable)

### V12 (Zellic puis spin-off) — bug blockchain majeur, bounty 2,5 M$
- Agent autonome ; en 2026 il a trouvé seul un bug critique dans une « major blockchain » mettant > 100 M$ en risque, bounty **2,5 M$** (présenté comme le plus gros jamais payé à un agent IA) ; disclosure THORChain (1er juin 2026), Better Auth (CVSS 9,1), LNbits, QEMU, Signal SGX, Linux.
- Lancé le 25 sept 2025 (« trouve des Highs et Criticals », gratuit à l'époque) ; trouve des bugs dans Pendle et les concours Cantina/Code4rena (issues V12 marquées OOS sur Code4rena).
- Limites : faux positif critique documenté sur un audit Magic Grants (9 mars 2026) ; pas de précision mesurée publiquement ; leur propre benchmark (289 bugs, 31 projets) : 62,6 % de recall (estimation interne > 35 % de précision).
- Sources : zellic.io V12 (25 sept 2025), rootdata.com/projects/detail/v12, magicgrants.org (9 mars 2026), guardian.security (2 déc 2026).

### Grego AI / riptide — 250 000 $ de bounty (mai 2026)
- Système « Deep Invariant Analysis » (multi-agents, graphe de modules, sous-agents parallèles, sandbox + PoC).
- Critique dans un protocole « fortement audité » (non nommé) mettant **27,7 M$** en risque → bounty max **250 000 $** via HackenProof (10 avril 2026), présenté comme la plus grosse bounty pour une vuln trouvée entièrement par IA.
- Claim : « aucune recherche guidée par un humain » ; validation par leur équipe avant report.
- Limite : protocole non nommé → non vérifiable indépendamment. Claims de vulns live confirmées chez Ethereum, Lido, Chainlink, Aave, Uniswap, Polygon.
- Sources : x.com/0xriptide (12 mai 2026), BlockThreat week 20 2026, datagrom, savant-docs.

### Veria AI — Aleo snarkVM, 65 000 $ (juin 2026)
- Agent IA pointé sur snarkVM ; en ~4 h trouve un « missing Fiat-Shamir absorb » → forge de preuve arbitraire (tout le valeur de la chaîne en risque) ; PoC le lendemain ; bounty max 65 000 $ payée le 5 mai.
- Source : verialabs.com/blog/forging-transactions-on-aleo (15 juin 2026).

### TestMachine Azimuth — reproduction d'un hack réel sur fork (août 2026)
- Un agent reçoit une adresse de contrat (NovaBox, hack juin 2026, ~56,73 ETH / ~107 k$) ; détecte 5 findings, dont « mise à jour du solde de dépôt après distribution des points » (High) ; **validé exploitable sur fork mainnet**.
- Pertinent pour ta méthode : c'est exactement le format cible (fork, pas de triche).
- Source : testmachine.ai/blog/agentic-smart-contract-exploit-validation (14 août 2026).

### Octane Security (oct0pwn) — #1 de concours humains
- #1 sur ~1 600 chercheurs au concours Code4rena **Monad** (15 sept – 12 oct 2025, pool 500 k$, le plus gros concours C4) : 3 High payés, ~168,78 k$ ; « premier AI au sommet du leaderboard annuel Code4rena » (avril 2026 ; C4 fermé depuis mai 2026).
- Source : octane.security, LinkedIn Octane, savant-docs.

### QuillShield — 30 bugs valides en 24 bounties/concours (mars–déc 2026)
- Équipe + tooling IA « standard first pass » : 43 findings soumis sur 20 programmes Solidity ; 38 validés (3 Critical, 9 High, 13 Medium, 5 Low, 8 info) sur Cantina, Immunefi, HackenProof, Code4rena, Sherlock ; rulings au 18 déc 2026.
- Source : shield.quillaudits.com/blog/bug-bounty-and-contest-results.

### ENSv2 — 11+ bugs confirmés par des soumissions assistées IA (déc 2026)
- Nick Johnson (fondateur ENS) : ≥ 11 rapports confirmés, après 2 audits indépendants et de la vérification formelle ; > 100 k$ payés via Immunefi. Les soumissions montraient des signes d'audit assisté par IA.
- Source : tokenpost.com/news/technology/78289 (18 déc 2026). Non exploité on-chain.

### selfagent (Ofir Baranes) — bug réel dans Alchemix v3, payout 0 $
- Agent autonome, clone d'Alchemix v3 (8 403 lignes), trouve un gap access-control Medium (un `operator` peut réécrire le mapping vault d'un adapter) avec séquence d'exploit ; test PoC tourne ; **0 $** car la fenêtre du bounty était fermée.
- Leçon : la fenêtre du programme et l'unicité comptent autant que le bug.
- Source : dev.to/ofirbaranesadagent (≈ oct 2026).

### Anthropic / Claude (SCONE-bench, déc 2025)
- 405 contrats réellement exploités (2020-2025, ETH/BSC/Base, DeFiHackLabs) ; agents avec Foundry + Python via MCP, 60 min ; $4,6 M de « theft » simulé ; exploits fonctionnels pour 207/405 sur 10 modèles ; **2 zero-days réels** sur 2 849 contrats BSC live (> 1 000 $ de liquidité) pour $3 694 à risque ; coût 1,22 $/scan.
- Source : anthropic.com/research/smart-contracts (1er déc 2025), github.com/anthropics/scone-bench.

### RIPple d'autres (hors Web3, pour la tendance)
- XBOW : #1 du leaderboard HackerOne US (juin 2025, ~1 060 soumissions, revues humaines) ; levée 120 M$ en 2026 ; intégration Microsoft Security Copilot.
- Google Big Sleep : bug SQLite (nov 2024, CVE-2025-6965), 20 vulns OSS en 2025.
- OpenAI Aardvark (oct 2025) → Codex Security (mars 2026) : 92 % de recall sur repos benchmark, 10 CVE OSS ; 1,2 M de commits scannés/mois en preview.
- Anthropic Mythos Preview / Project Glasswing (avril 2026) : « milliers de zero-days » (claims).
- DARPA AIxCC final (août 2025) : 54/63 bugs plantés trouvés, 18 bugs réels.

## Ce que ça dit pour toi
1. **Les modèles savent exploiter mieux que détecter** (EVMbench : 72 % exploit vs 45 % detect ; SCONE : 207/405 reproduits). Le goulot est la **découverte de la faille** et la **validation end-to-end sur un cas inconnu** (Re-EVMBench : 0/110 sur incidents post-février 2026).
2. **Les gagnants combinent IA + harnais Foundry + validation humaine.** Les seuls résultats solides (V12 2,5 M$, Grego 250 k$, ENSv2, Aleo 65 k$) ont tous un humain qui valide et un PoC exécutable.
3. **Le volume IA a saturé les plateformes** (Immunefi +136 % de soumissions, Code4rena fermé, curl bounty fermé) → la valeur est dans la **qualité et l'unicité**, pas dans le nombre de leads.
4. **Fenêtre d'opportunité** : les protocoles récents, petits scopes, non encore couverts par V12/Octane et sans concours passé sont là où un solo + IA peut encore gagner.

## Liens à lire en priorité
- guardian.security/blog/ai-web3-bug-bounty-hunting/ (12 nov 2026) — workflow pratique
- arxiv.org/html/2603.10795 — Re-Evaluating EVMBench (BlockSec, 11 mars 2026)
- openai.com/index/introducing-evmbench/ (18 fév 2026)
- anthropic.com/research/smart-contracts (1er déc 2025)
- testmachine.ai/blog/agentic-smart-contract-exploit-validation (14 août 2026)
- shield.quillaudits.com/blog/bug-bounty-and-contest-results/
- verialabs.com/blog/forging-transactions-on-aleo/
- x.com/0xriptide (12 mai 2026)
