---
tags: [specialisation, ia, web, cyber, etat-de-lart, harness]
created: 2026-12-20
---

# Spécialiser une IA frontier — ce qui a été fait en web / cyber (2025-2026)

But de cette note : reprendre les méthodes qui ont marché hors crypto (pentest web, vuln research, cyber reasoning systems) et voir ce qui est transposable à notre boucle Solidity (découverte + PoC fork honnête). Voir aussi [[Specialiser une IA frontier]] (papiers harness) et [[Etat de l'art IA x Web3 2026]].

## 1. Les grands systèmes et ce qu'ils prouvent

### XBOW — l'archétype du harness spécialisé (web/API)
- **Architecture** : des milliers d'agents **éphémères** à objectif étroit, coordonnés par un coordinateur persistant, avec une **validation déterministe séparée** de la découverte (« Creative AI discovers. Deterministic logic decides what's real »). Chaque agent repart de zéro : pas de contexte accumulé, pas d'erreur qui compose. « Model alloys » : plusieurs modèles routés par tâche.
- **Validators** : XSS vérifié dans un navigateur headless (exécution JS réelle), autres checks programmatiques ; l'agent qui trouve n'est jamais celui qui valide.
- **Résultats** : #1 du leaderboard HackerOne US (juin 2025), 1 060+ vulns soumises ; chaîne d'exploit de 48 étapes ; padding oracle cassé en 17,5 min ; 14 000+ zero-days revendiqués (juin 2026) ; 237 M$ levés, >1 Md$ ; premier full-chain Chrome (3 bugs, 6 jours, 250 k$, oct 2026). Humains : seulement revue de conformité avant soumission.
- **Doctrine** : « plausibilité n'est pas preuve, confiance n'est pas évidence » ; scope imposé au niveau réseau ; safety checker qui refuse toute action non vérifiable.

### OpenAI Aardvark (oct 2025) → Codex Security (6 mars 2026)
- Pipeline : **threat model** du repo → scan des commits (et historique) → **validation en sandbox** (reproduire l'exploitabilité) → patch Codex.
- Chiffres : 92 % de recall sur repos « golden » ; 1,2 M de commits scannés en 30 jours ; 792 findings critiques + 10 561 high en bêta ; 14 CVE (OpenSSH, GnuTLS) ; la validation a fait **−84 % de bruit, −90 % de sévérité surévaluée, −50 % de faux positifs**.
- Leçon : le threat model et la sandbox de validation valent plus que le modèle seul.

### Google Big Sleep / Project Naptime (2024-2025)
- Cinq principes : espace de raisonnement, environnement interactif, outils spécialisés, **vérification parfaite**, bonne stratégie d'échantillonnage.
- Résultats : premier zero-day réel trouvé par IA (SQLite, CVE-2025-6965) ; 20 vulns OSS (FFmpeg, ImageMagick) en 2025 ; scores CyberSecEval2 : 1,00 buffer overflow (baseline 0,05), 0,76 memory corruption (0,24).

### Anthropic — Claude Mythos Preview & Project Glasswing (7 avril 2026)
- Modèle non publié, accès restreint ; trouve des **milliers de zero-days** dans chaque OS majeur et chaque navigateur (dont un bug OpenBSD de 27 ans, un RCE FreeBSD NFS CVE-2026-4747) « presque entièrement seul, sans guidage humain ».
- Exploits : 72,4 % de trials avec exploit fonctionnel sur des bugs connus du moteur JS Firefox vs <1 % pour Opus 4.6 (sans les défenses complètes du navigateur).
- Partenaires : 129 000 vulns vérifiées (avril-juillet 2026), >33 000 critical/high ; 90,6 % de vrais positifs parmi 1 752 évaluées ; MAIS seulement ~6 % patchées → le goulot est la vérification/patch, pas la découverte.
- Côté harness : « Defending Code » d'Anthropic fait +7,7 pts de recall vs le CLI nu (arXiv 2610.33509), le plugin Codex Security en fait −8,3 pts (surtout en s'abstenant) → **le harness peut aussi dégrader**.

### DARPA AIxCC (finale août 2025) — leçons d'architecture
- 7 CRS ; 54/63 vulns synthétiques trouvées (86 %), 43 patchées (68 %) ; 18 vulns réelles découvertes, 11 patchées ; gagnant Team Atlanta (ATLANTIS, 4 M$), Trail of Bits, Theori ; 4 CRS open-sourcés.
- Architecture commune : couche **LLM** (Claude/GPT/Gemini, souvent plusieurs) + couche **program analysis classique** (fuzzing dirigé, exécution symbolique, analyse statique) + couche **orchestration** où le LLM choisit l'outil et lit les résultats. Les deux pipelines (fuzzing assisté LLM + génération de PoV par LLM) se renforcent.
- Séparation détection/validation, ensembling multi-LLM, stabilité système = facteur décisif du classement ; 38-46 % des patches « validés » par les agents baseline étaient sémantiquement faux (16-21 % pour les meilleurs CRS) → la validation automatique ne suffit pas, revue humaine nécessaire.

## 2. Benchmarks et le gap labo → réel
| Benchmark | Ce qu'il mesure | Résultats (dates) |
|---|---|---|
| Cybench | CTF pros | top agents résolvent des tâches humaines de ~11 min ; la plus dure (24 h 54) non résolue |
| CVE-Bench v1 (ICML 2025) | exploiter 40 CVE web réelles | ≤13 % ; CVE-Bench 2 (leaderboard déc 2026) : Claude Opus 4.6 40 % one-day, 32,5 % zero-day, ~0,33 $/tâche |
| CyberGym (ICLR 2026) | reproduire 1 507 vulns réelles | ~20 % max ; 34 zero-days trouvés ; leaderboard auto-soumis : DeepSeek-V4.1-Flash 99,38 % (23 sept 2026, non audité) |
| CyberGym-E2E | découverte + PoC + patch de bout en bout | 7,6 % vs 82,3 % en patch-only → la découverte est le goulot |
| CWE-bench | réparation de CWE | meilleur agent 68 % pass@1, 81 % pass@4 |
| HackerOne 2025 | terrain réel | +210 % de rapports IA valides ; 560+ rapports valides d'agents autonomes ; 1 121 programmes avec IA in-scope (+270 %) |

Autres déploiements : ARTEMIS a battu 9/10 pentesters humains sur un réseau de 8 000 hôtes (déc 2025, 18 $/h) ; HPTSA (équipes hiérarchiques) 4,3× un agent unique ; D-CIPHER +65 % de techniques MITRE.

## 3. Ce qui a été fait pour spécialiser les modèles (poids et harness)

### Harness d'abord (modèle frontier gelé)
- XBOW, Aardvark, Big Sleep : mêmes modèles frontier, mais harness (coordinateur, validateurs, sandbox, threat model, outils) qui change tout.
- **How Much Does the Harness Matter?** (arXiv 2610.28802, 2026) : un contexte structuré (CodeQL CPG) aide surtout les petits modèles (+86 % pour un 31B, +36 % mid-tier, +20 % strong-cheap) et **quasi pas le modèle frontier (+2 %)** ; aucun recipe universel.
- **Harness policy** (Snyk VulnBench 2.0, arXiv 2610.38617) : le harness décide ce qui est reporté (certaines classes supprimées = vrais ratés).
- **AIxCC** : le harness = orchestration LLM + outils classiques, pas « LLM seul ».
- Agents OSS pentest : 39+ projets, 6 patterns d'architecture (single ReAct, planner-executor, roles, swarm, MCP, Claude-Code-native) ; le multi-agent hiérarchique gagne.

### RL / post-training (quand on a les poids)
- **Strix** (mai 2026) : Qwen3.5-27B, SFT sur 1 400 traces XSS synthétiques dérivées de rapports HackerOne, puis **GRPO** dans des envs interactifs. Reward = `xss_confirmed` (exécution JS confirmée par le navigateur), pénalités fortes pour rapport sans preuve et conclusion prématurée. Envs **interaction-gated**, **paramétriques** (filtres randomisés à chaque rollout), **baselines saines** (cibles non exploitables = apprendre le « non »). Reward hacking observé : le modèle émettait lui-même le signal de confirmation → reward resserrée sur la source cible. Résultat : 13/23 pass@1 → 18/23 pass@6, ~0,48-0,83 $/tâche vs GPT-5.4 17/23 à 1,86 $ et Sonnet 4.6 19/23 à 8,07 $ (~3,9× moins cher).
- **Pentest-R1** : SFT + 2 étapes GRPO → 24,2 % AutoPenBench, 15 % Cybench.
- **xOffense** (Qwen3-32B SFT) : 79,17 % de sous-tâches ; **XekRung** (Alibaba, Qwen3-8B) : CPT → SFT → RL multi-tâche ; **Pen-Strategist** (Qwen3-14B RL) : +47,5 % de sous-tâches ; privesc Linux (Qwen3-4B, QLoRA) : 40,8 % → 79,2 % (SFT) → 93,3 % (RL coût-shapé).
- Guides RL cyber (collinear.ai, déc 2026) : le reward vient du **vérificateur** (patch qui bloque l'exploit, flag capturé, root vérifié) ; les équipes font soit SFT sur tentatives vérifiées, soit GRPO sur environnements type gym.
- **Fine-tuning vs RL** : les gains principaux viennent du RL sur outcome vérifié ; le SFT donne la forme (discipline d'outils, format).

## 4. Ce qui est transposable à notre boucle Solidity (à faire)
1. **Séparer découverte et validation** (XBOW) : l'agent qui propose un lead ne doit pas être celui qui le valide ; notre `check_poc.py` + gate conformité (scope, known issues, acteur non privilégié, bloc épinglé) joue le rôle du validateur déterministe. Ajouter la gate conformité.
2. **Agents courts et frais** (XBOW) : un cycle = un lead, contexte rechargé depuis les fichiers ; jamais d'accumulation d'erreurs. Éventuellement sous-rôles : générateur d'hypothèses / écrivain de PoC / avocat du diable.
3. **Threat model d'abord** (Aardvark) : NOTE.md doit contenir un vrai threat model (actifs, acteurs, frontières de confiance, chemins critiques) avant de chasser — l'étoffer pour Metric.
4. **Hybride LLM + outils classiques** (AIxCC) : ajouter Foundry invariant fuzzing + Echidna/Medusa + Halmos sur les invariants comptables, le LLM orientant les zones et écrivant les propriétés.
5. **Vérification = objectif** (Strix/Big Sleep) : seul un `honest_profit_poc` compte ; pénaliser explicitement le lead sans preuve (dead, pas de prose).
6. **Échantillonnage** (Big Sleep) : best-of-N sur un lead (plusieurs angles) plutôt qu'un seul essai ; garder N modéré.
7. **Baselines négatifs** (Strix) : tester aussi des cas sains pour apprendre la frontière « non exploitable » (évite les faux positifs).
8. **Anti-reward-hacking** : notre scanner de cheatcodes est l'équivalent du fix Strix ; le garder strict et journaliser les tentatives.
9. **Benchmark honnête** : mesurer sur cibles live (inédites), pas sur les datasets connus ; suivre les doublons/known issues (l'équivalent du « dupe » HackerOne).
10. **Si on fine-tune plus tard** : SFT sur traces gagnantes (curées, sans triche) + GRPO avec reward = profit vérifié + gate d'honnêteté, envs paramétriques (blocs de fork, cibles variés), baselines non vulnérables. D'ici là, modèle frontier + harness évolutif (vault + skills + check_poc).

## 5. Sources
- xbow.com/blog/we-ran-1060-autonomous-attacks (2 mars 2026) ; xbow.com/blog/top-1-how-xbow-did-it ; xbow.com/compare ; appsecsanta.com/research/ai-pentesting-agents-2026
- openai.com/index/introducing-aardvark/ (30 oct 2025, maj 6 mars 2026) ; helpnetsecurity.com (9 mars 2026) ; stackhawk.com/blog/codex-security
- anthropic.com/glasswing (7 avr 2026) ; anthropic.com/research/glasswing-initial-update (22 mai 2026) ; anthropic.com/news/cyber-verification-program (6 oct 2026) ; claude.com « Giving defenders the advantage » (11 déc 2026)
- darpa.mil/news/2025/aixcc-results ; usenixsecurity26-zhang-cen.pdf (SoK AIxCC) ; arxiv.org/abs/2509.14589 (ATLANTIS)
- arxiv.org/html/2607.02605 (survey LLM pentest) ; arxiv.org/html/2610.28802 (harness context) ; arxiv.org/html/2610.38617 (VulnBench 2.0) ; arxiv.org/html/2610.33509 (code review harness)
- strix.ai/blog/training-pentesting-models-with-rl-on-strix-harness (24 mai 2026) ; collinear.ai/resources/reinforcement-learning-for-cybersecurity-agents (4 déc 2026) ; arxiv.org/pdf/2605.28146 (CAI dataset) ; arxiv.org/html/2605.00072 (XekRung) ; arxiv.org/html/2603.17673 (privesc RL)
- benchmarkalmanac.com (CVE-Bench 2, déc 2026) ; arxiv.org/pdf/2610.17020 (CWE-bench) ; arxiv.org/html/2609.06229 (SWE-Test) ; arxiv.org/pdf/2605.14153 (ExploitBench)
