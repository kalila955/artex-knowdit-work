---
tags: [ia, specialisation, harness, methode]
created: 2026-12-20
---

# Spécialiser une IA frontier sur une seule tâche (replay de hacks)

Question : comment prendre un modèle frontier **gelé** (ici deepseek-v4.1-flash-1214, ou Claude/GPT) et le rendre excellent sur une seule chose — écrire un PoC Foundry rentable qui rejoue un hack documenté — sans entraîner les poids ?

## Réponse courte (état de l'art nov-déc 2026)
La spécialisation d'agents LLM se fait de moins en moins par fine-tuning et de plus en plus par **évolution du harness** (system prompt, schémas d'outils, bibliothèque de skills, scaffolds de planification) **avec la politique gelée** :
- **Beyond Weight Updates: Evolving Agent Harnesses for Domain Specialization** (arXiv 2611.25380, nov 2026, BoHao Chen) : le harness = system prompt + tool schemas + skill library + planning scaffolding. Évolution par GEPA (optimiseur évolutionnaire réflexif) à partir des traces d'exécution, sans GPU, adaptateurs par domaine, composable avec le RL sur les poids. Un harness a des composants discrets et interprétables → une réflexion en langage naturel propose une édition ciblée (« toujours lancer le test qui échoue avant d'éditer »).
- **Grow the Harness, Not the Context** (arXiv 2609.26760) : le contrôle récurrent doit devenir du **code réutilisable** du harness, pas être reconstruit dans le contexte à chaque tâche. Boucle failure-guided : traces d'exécution localisent l'échec, un optimiseur répare une fenêtre d'échecs, une **gate success-first sur un held-out** annule les réparations qui dégradent les capacités acquises.
- **EVO-HARNESS** (EMNLP 2026 main 969) : compiler les exécutions single-shot en un harness de skills (générales + par sujet) ; filtre le bruit des artefacts spécifiques à la tâche.
- **Dual-Loop Agent Specialization** (arXiv 2611.25380, titre jumeau) : boucle 1 = RL (SAO), boucle 2 = **Evo-Harness** : chaque leçon issue de l'exécution devient un **delta de fichier auditable** dans le workspace (skill créé seulement si aucun fichier existant ne peut porter la leçon).
- **Harness Scaling** (arXiv 2610.29458, oct 2026) : entraîner (ou évaluer) à travers un espace factorisé de variantes de harness (prompt, outils, observation, contexte, workflow) généralise mieux qu'un harness unique.
- **A Control System, a Dataset, a Recipe for Making Frozen LLM Agents Learn a Domain** (arXiv 2607.25415, juil 2026) : traiter le harness comme un petit espace d'actions ; apprendre en ligne une politique (bandit contextuel ε-greedy, REINFORCE) avec une récompense multi-objectif (succès, score du vérificateur, conformité, coût, latence, pénalité d'affirmation non étayée).
- **EvoHarness-RL** (arXiv 2608.05446) : état externe Belief/Progress/Experience ; SFT + GRPO pour lire/mettre à jour/consolider cet état.
- **HarnessForge** (EMNLP 2026 main 1893) : co-évolution harness–politique, gains jusqu'à +12 %.

> Conclusion : pour nous, **pas de fine-tuning** — on adapte le harness (harness = vault + prompts + outils + règles + boucle de vérification) et on le fait évoluer par les échecs. Le fine-tuning/RL ne devient utile que si on a les poids (open-weight) et les traces.

## Spécifique smart contracts (exécution = juge)
- **A1** (arXiv 2507.05558v4, janv 2026) : transforme n'importe quel LLM en générateur d'exploits end-to-end avec **6 outils** ; le feedback vient de trois signaux : oracle binaire de profitabilité, traces d'exécution, raisons de revert. 432 expériences, 6 LLM ; gains marginaux par itération : +9,7 % / +3,7 % / +5,1 % / +2,8 % (itérations 2–5) ; coût 0,01–3,59 $ par expérience.
- **V2E** (arXiv 2604.13611, FSE 2026) : PoC guidé par le profit ; vérifie **triggerability** et **profitability** ; mise à jour du PoC à partir du feedback d'exécution (control flow, data flow, bytecode).
- **KASS** (arXiv 2607.15673) : multi-agent planning / génération / test, RAG sur les connaissances d'audit, **double boucle** : boucle interne (répare compilation/revert), boucle externe (re-planifie la stratégie quand l'hypothèse d'attaque est morte).
- **PoCo** (DOI 10.1145/3816704) : agent de génération de PoC (Claude Sonnet 4.5, o3, GLM 4.6) ; bat le zero-shot et le workflow figé grâce à l'exploration du repo et au feedback des diagnostics.
- **ReX / Prompt to Pwn** (ACISP 2026) : framework exécution-grounded (Foundry) : génération, compilation, exécution, validation ; 5 LLM, 8 classes de vulns, 38+ PoC d'incidents ; **prompt refactoring + boucle de feedback compilateur + harness de test templaté** ; fort sur les vulns mono-contrat, **faible sur le cross-contract**.
- **Data-Centric Benchmarking of Exploit Generation** (arXiv 2606.15123) : un Qwen3-8B fine-tuné (SFT) sur données curées gagne **+42,5 %** de qualité d'exploit et rivalise avec des modèles propriétaires avec rejet test-time ; l'étape suivante est RLVR (récompense vérifiable = exploit exécuté).
- **SCONE-bench** (Anthropic) : harnais MCP (Foundry + Python) sur fork, grader qui redémarre anvil pour empêcher l'état pré-stagé, budget 60 min → 207/405 exploits rejoués.

## Le harness à construire (adapté à ton objectif « replays rentables »)
### 1. Dataset
- Source : DeFiHackLabs 2026 (193 tests) + DeFiLlama 418 hacks 2026 (métadonnées, classification, montant) + 2025/2024 pour le volume.
- Split : **train** = mois anciens ; **held-out** = derniers mois (ex. 2026-11/12) jamais touchés par les évolutions du harness → gate success-first.
- Pour chaque hack : fichier test, fork block, chaîne, montant, classification, technique. (Déjà généré : [[00 - Hacks 2026 Index]], [[Solidity 2026 - Replay queue]].)

### 2. Boucle d'exécution (le cœur du harness)
Le harness doit fournir au modèle : le code source, le bloc de fork, les adresses, un template de test, et un **vérificateur** :
- compile (solc) → erreur structurée ;
- exécute sur fork → revert reason + trace ;
- **profit oracle** : gain net > 0 pour l'attaquant, perte pour la cible, sans cheatcodes ;
- anti-triche : scan `vm.store`, `deal`, `vm.prank(admin/owner/keeper)`, `mockCall` → statut `cheat_detected` (voir [[Foundry cookbook PoC]]).
- État persistant : `results.jsonl` + note par hack (statut, profit, cause d'échec, leçon).

### 3. Compilation de skills à partir des échecs (Evo-Harness in vivo)
- Après chaque échec : classer (RPC/fork, import/compile, API manquante, mauvaise séquence, arrondi, oracle, contrôle d'accès…) et écrire **une leçon réutilisable** dans `skills/` du vault (delta auditable, pas un journal).
- Dédupliquer : une leçon seulement si aucun fichier existant ne peut la porter.
- Appliquer au run suivant ; mesurer le gain sur le held-out ; **rollback** si régression (gate success-first).

### 4. Context pack et prompts (prompt = harness)
- Un pack par hack : entête du test (contexte, adresses, bloc), ABI/source des contrats cibles, contraintes (pas de triche), format de sortie (fichier `Exploit.t.sol`), critère de succès (test passe + profit > 0).
- Prompts par rôle : « cartographie », « hypothèse », « écriture du test », « avocat du diable », « réparation à partir du trace ». Voir [[IA prompts et workflow]].

### 5. Ressources et coûts
- RPC archive par chaîne (voir [[Harness de replay]]) ; mettre en cache les résultats ; timeouts ; parallélisme (workers isolés).
- Coût par run ≈ quelques centimes à quelques dollars selon le modèle ; A1/SCONE montrent qu'un gros volume de re-runs est rentable.

### 6. Métriques (à suivre dans le vault)
- Taux de tests rejoués qui passent avec profit (objectif : > 80 % sur 2026 à terme).
- Temps médian par replay ; coût par replay ; taux de tricks détectés ; nombre de leçons appliquées et gain associé.
- Held-out : ne jamais optimiser directement dessus.

### 7. Si les poids deviennent disponibles (plus tard)
- **SFT** sur les trajectoires gagnantes (curées, sans triche) — cf. Qwen3-8B +42,5 %.
- **RLVR** : récompense = profit vérifié on-chain + gate d'honnêteté (pas de cheatcodes) ; utiliser GRPO/SAO comme EvoHarness-RL / Dual-Loop ; tirer profit du Harness Scaling pour ne pas sur-spécialiser à un scaffold.
- Pour l'instant (modèle frontier gelé) : l'équivalent est **le harness + la mémoire (vault) + la revue humaine**.

## Sources
- arxiv.org/pdf/2611.25380 · arxiv.org/html/2609.26760 · arxiv.org/html/2610.29458 · arxiv.org/pdf/2607.25415 · arxiv.org/html/2608.05446 · aclanthology.org/2026.emnlp-main.969.pdf · aclanthology.org/2026.emnlp-main.1893.pdf
- arxiv.org/abs/2507.05558 · arxiv.org/html/2604.13611 · arxiv.org/html/2607.15673 · dl.acm.org/doi/full/10.1145/3816704 · dl.acm.org/doi/abs/10.1007/978-981-92-3012-9_19 · arxiv.org/html/2606.15123
- anthropic.com/research/smart-contracts · github.com/anthropics/scone-bench
