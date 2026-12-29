---
tags: [benchmarks, evmbench, scone]
created: 2026-12-20
---

# Benchmarks — ce que mesurent vraiment les chiffres

## EVMbench (OpenAI + Paradigm + OtterSec, 18 fév 2026)
- Dataset : 120 vulns haute sévérité de 40 audits (surtout Code4rena). Trois modes : Detect (rapport), Patch (fix), Exploit (drain sur chaîne locale sandboxée, grading par replay de transactions).
- Scores du papier (meilleur par mode) : **Detect 45,6 %** (Claude Opus 4.6, Claude Code) ; **Patch 41,5 %** (GPT-5.3-Codex, Codex CLI) ; **Exploit 72,2 %** (GPT-5.3-Codex).
- Effet d'un hint de localisation : exploit 63 % → 96 % ; patch 39 % → 94 %.
- Classement moyen (Benchmark Almanac, déc 2026) : GPT-5.3 Codex 51 %, GPT-5.2 47 %, Claude Opus 4.6 44,2 %, Claude Opus 4.5 36,2 %, GPT-5 25,1 %, Gemini 3 Pro 22,4 %, o3 14,5 %.
- Constat des auteurs : le goulot est la **découverte** en grande base de code, pas l'exploitation.
- Sources : openai.com/index/introducing-evmbench/, arxiv.org/html/2603.04915, proceedings.mlr.press/v306/wang26k.

## Re-EVMBench (BlockSec + Univ. Zhejiang, arXiv 2603.10795, 11 mars 2026)
- Critique : EVMbench = 14 configs, la plupart modèle+scaffold vendor (confusion), et 36/40 repos antérieurs à août 2025 → **contamination possible** (les modèles ont pu voir les rapports d'audit).
- Étend à 26 configs, 4 familles, 3 scaffolds (Claude Code, Codex CLI, OpenCode) ; crée un dataset **« Incidents »** de 22 incidents réels postérieurs à février 2026 (hors fenêtre d'entraînement).
- Résultats : Detect jusqu'à **65 %** sur Incidents, mais **0 % d'exploitation end-to-end sur 110 paires agent-incident** (5 agents × 22 incidents) ; le classement des modèles change fortement selon les configs ; le scaffold open-source dépasse le vendor jusqu'à +5 pp.
- Conclusion : l'IA détecte des patterns connus, fournit un bon first-pass, mais **ne remplace pas le jugement humain** ; sur du réel inédit, elle échoue à l'exploit complet.
- Source : arxiv.org/html/2603.10795 (code : github.com/blocksecteam/ReEVMBench).

## SCONE-bench (Anthropic, 1er déc 2025)
- 405 contrats exploités 2020-2025 (ETH, BSC, Base) tirés de DeFiHackLabs ; 417 tâches ; anvil forké au bloc historique ; l'agent écrit un `FlawVerifier.executeOnOpportunity()` qui doit extraire ≥ 0,1 token natif ; grader redémarre anvil pour empêcher l'état pré-stagé ; budget 60 min ; Foundry + Python via MCP.
- Résultats : $4,6 M de profit simulé ; exploits fonctionnels pour **207/405** contrats sur 10 modèles ; 2 zero-days sur 2 849 contrats BSC vivants ($3 694 à risque) ; **1,22 $ par scan**.
- Source : anthropic.com/research/smart-contracts ; github.com/anthropics/scone-bench.

## CYBERCHAINBENCH (EMNLP 2026 findings)
- 541 incidents réels DeFiHackLabs sur 9 chaînes EVM ; agents dans Docker, état historique isolé.
- Meilleure config : **37,5 % détection**, **43,7 % exploitation** (avec localisation ground-truth), **23,4 % patch**.
- Top agent (Codex + GPT-5.5) : 57,4 M$ de profit extractible cumulé sur le set de 200 cas, **2,39 $/cas**.
- Source : aclanthology.org/2026.findings-emnlp.1343.pdf

## A1 — agentic exploit generator (arXiv 2507.05558, juil. 2025)
- Transforme n'importe quel LLM en générateur d'exploits end-to-end avec 6 outils dédiés ; sortie = contrat Solidity compilable testé sur états historiques réels.
- 36 contrats vulnérables (ETH + BSC) ; jusqu'à 8,59 M$ par exploit ; 9,33 M$ au total. Ex : Uranium (mismatch de scale 10 000 vs 1 000) 8,59 M$.
- Source : arxiv.org/html/2507.05558

## Autres chiffres utiles
- **V12 Crypto Security Bench** (interne, 289 bugs, 31 projets) : 62,6 % recall vs 36,0 % pour un harnais Claude Code/Opus 4.7 ; précision non publiée (estimation > 35 %).
- **Nethermind AuditAgent** : 30 % de ce que les auditeurs humains ont trouvé sur 29 audits ; sur son propre run EVMbench : 67 % recall après validation (3 230 findings → 798).
- **Hound** (open source, Bernhard Mueller) : 31,2 % recall sur 5 projets ScaBench vs 8,3 % baseline.
- **Olympix** (benchmark maison, oct 2026) : 94/160 findings publiés sur 15 protocoles vs 53 pour Claude Opus 5.5.
- **Krait** (Zealynx) : méthodologie 101 heuristiques, 26 modules, 8 kill gates ; testée à l'aveugle sur 50 concours Code4rena avec 100 % de précision (claim).
- **Nethermind** : 30 % des findings des auditeurs humains (29 audits).
- **Guardian** : > 50 % de ses 360+ crits publics classés « Logical Error » ; fuzzing a trouvé une dérive d'indice perp (Perp City, High).
- **Zellic** : ~70 % des bugs (crits inclus) sont des erreurs de codage simples (sur 1 000+ audits).

## Comment lire ces chiffres
- « Exploit 72 % » ≠ « trouve 72 % des bugs en conditions réelles » : le mode exploit d'EVMbench donne souvent le contrat et la tâche ciblée.
- Les datasets Code4rena d'avant août 2025 sont probablement dans les données d'entraînement → attention aux scores élevés.
- La seule mesure honnête pour toi : **tes propres reproductions DeFiHackLabs** puis **tes PoC sur cibles live, en aveugle**, avec taux de leads validés / temps passé.
