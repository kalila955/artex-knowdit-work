---
tags: [outils-ia, concurrence]
created: 2026-12-20
---

# Concurrence et outils IA (déc 2026)

Panorama des acteurs qui font (ou vendent) la même chose. À utiliser pour : (a) choisir un outil d'appoint, (b) savoir ce qui est déjà trouvé sur ta cible (les outils IA passent sur les mêmes scopes), (c) t'inspirer de leurs méthodes.

## Auditeurs IA autonomes
| Outil | Éditeur | Preuve publiée | Prix / accès | Limites |
|---|---|---|---|---|
| **Helix** | Guardian | Tourne comme « Team B » sur chaque audit Guardian ; humains vérifient tout ; centaines d'agents parallèles | services Guardian | non autonome pour un solo |
| **V12** | Zellic puis spin-off | Bounty 2,5 M$ (bug blockchain >100 M$ à risque) ; Better Auth CVSS 9,1 ; benchmark maison 62,6 % recall | $100 de crédits gratuits, CLI/API/MCP | faux positifs ; précision non publiée |
| **Sherlock Audit Engine** | Sherlock | 1 engagement : 217 findings valides sur Polygon Heimdall v2 (20+ auditeurs IA) | tiers | |
| **Nethermind AuditAgent** | Nethermind | 30 % des findings des auditeurs humains (29 audits) ; run EVMbench 67 % recall après validation | $0,05/ligne (moitié prix) | |
| **Octane** | Octane Security | #1 concours Monad C4 (168,78 k$ sur 500 k$), #1 leaderboard annuel C4 avril 2026 | entreprise | « 97,4 % TPR » non défini |
| **Almanax** | Almanax (rejoint depthfirst juin 2026) | aucune donnée de précision | essai 7 jours | |
| **Hound** | Bernhard Mueller (open source, Apache 2.0) | 31,2 % recall ScaBench (5 projets) | gratuit | |
| **Olympix** | Olympix | 94/160 findings sur 15 protocoles (benchmark maison, oct 2026) | entreprise | |
| **QuillShield** | QuillAudits | 38 findings valides dont 3 Crit / 9 High (mars-déc 2026) | entreprise | |
| **Savant Chat** | Savant | Top-6 Sherlock contre humains ; RAG sur ~20k vulns ; clients 1inch, Lido, Gearbox… | SaaS | |
| **Cecuro** | Cecuro | Claims de findings manqués par V12 (Olas, janv 2026) | SaaS | |
| **TestMachine Azimuth** | TestMachine | Validation fork d'un hack réel (NovaBox, $107K) | SaaS | |

## Assistants + skills (le plus accessible pour toi)
- **Claude Code / Codex CLI / Cursor** + skills :
  - Trail of Bits `building-secure-contracts` (scanners pour 6 blockchains, CC-BY-SA-4.0).
  - Pashov Audit Group `solidity-auditor`, `x-ray`, `fizz` (MIT ; 44,0 % sur le sous-ensemble Solidity du bench V12).
  - Anthropic `claude-code-security-review` (attention prompt injection).
  - QuillAudits `qs_skills` (10 skills OWASP SC Top 10).
  - Archethect SC-Auditor (6 agents parallèles, Devil's Advocate, 8 MCP).
- **MCP** :
  - Slither MCP (Trail of Bits) : 12 outils (callers, callees, détecteurs).
  - Claudit : recherche dans 20k+ findings Solodit.
  - Foundry MCP / harnais SCONE : bash + éditeur + forge dans un conteneur.
- **Analyse statique** : Slither, Aderyn (Cyfrin, Rust, MD/JSON/SARIF), Solodit (50k+ findings), Phalcon/Tenderly/Dedaub.

## Ce que ça change pour ta stratégie
1. **Tu ne peux pas gagner sur la quantité de leads** (les outils ci-dessus scannent tout, tout le temps, et les plateformes reçoivent +136 % de soumissions).
2. **Tu peux gagner sur** :
   - les scopes que les grands outils traitent mal (petits, récents, non listés dans les concours) ;
   - la compréhension de l'intention et des hypothèses économiques (ce que l'IA rate) ;
   - la qualité du PoC et du rapport (ce qui fait accepter) ;
   - la rapidité : trouver et soumettre avant que le bug ne soit connu/dupliqué ;
   - les bugs multi-systèmes (ex. Grego : « traces logic across 7+ layers »).
3. **Les outils gratuits** (Hound, Trail of Bits/Pashov skills, Slither MCP, Solodit) valent le coup comme first pass, mais le rapport reste le tien.

## Règles d'or vues chez les gagnants
- V12, Octane, Grego, QuillShield : tous **scannent large, puis valident par exécution** (PoC, fork).
- Tous insistent sur **l'unicité** (doublons, known issues) et le **respect des règles plateforme**.
- Grego AI : « Deep Invariant Analysis » = graphe de modules + invariants + sous-agents parallèles + sandbox + itération du PoC → c'est la méthode à copier.
