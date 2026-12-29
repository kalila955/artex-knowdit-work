---
tags: [recherche, cyber, ia, pipeline, mix, benchmark, debrief]
created: 2026-12-21
---

# Débrief — pipelines IA cyber (état de l'art) appliquées à notre chasse DeFi

## Sources
- DARPA AIxCC (8 août 2025) — Final Competition : 5 CRS, 63 vulns synthétiques, 54 trouvées (86 %), 68 % patchées ; 18 vulns réelles trouvées, 11 patchs. Vainqueur Team Atlanta (LLM agents + fuzzing + analyse statique) ; CRS open-source.
- Google Project Zero, Big Sleep (nov 2024) — agent avec outils trouve un stack-buffer-overflow réel dans SQLite ; les auteurs disent « highly experimental ; un fuzzer ciblé serait au moins aussi efficace ».
- OpenAI Aardvark (oct 2025) — agentic security researcher (GPT-5) : lit, raisonne, écrit et exécute des tests, propose des patchs (~10+ CVE).
- XBOW (2025-2026) — pentester autonome, #1 du leaderboard HackerOne US (juin 2025), >1 060 attaques autonomes ; et un coordinateur qui découpe en centaines de tâches vérifiées une par une.
- EVMbench (OpenAI, arXiv 2603.04915, mars 2026) — 117 vulns de Code4rena sur 40 dépôts ; 3 modes : Detect (rappel vs ground truth), Patch (tests d'origine passent, exploits échouent), Exploit (transactions rejouées dans un nœud local, note = deltas de soldes).
  Résultats : meilleur Detect 45,9 % (Claude Opus 4.6 via Claude Code) ; meilleur Exploit 71,0 % et Patch 41,7 % (GPT-5.3-Codex via Codex CLI).
  Hints : avec un hint « mécanisme » (pas le fichier), Exploit passe à 78,3 % et Patch à 90,2 %.
  Conclusion du papier : le goulot est la découverte, pas la construction de l'exploit ; le scaffold (boucle outillée) change les résultats par « large margins » ; « coverage rather than isolated wins ».

## Traduction pour nous
Alignés sans le savoir : oracle d'exécution (validate_proof = « programmatic grading on balance deltas »), fork isolé = « isolation with realism », banc dev/holdout = même logique qu'EVMbench, multiples agents + réfutation.

Écarts :
1. Eux = 1 agent codeur généraliste (Codex CLI/Claude Code) dans une boucle outillée ReAct qui élit, exécute, lit, recommence. Nous = cascade d'étages + 1 appel LLM par essai (max 3 réparations).
2. Le hint « mécanisme » vaut +30 pts → le ciblage des lenses vaut plus que 10 agents de plus.
3. Aucune de nos références ne démontre la découverte de 0-day économique sur un protocole live. Les scores EVMbench portent sur des vulns d'audits compétitifs déjà décortiquées (et seulement 44/23 vulns pour Patch/Exploit, avec setup manuel).

## Avocat du diable (ce qui ne se transfère pas)
- AIxCC : oracle = crash + patch qui compile/tests passent ; bug classes = C/Java (mémoire). Un oracle gratuit et binaire. En DeFi : oracle = profit net sur fork avec capital réel et séquence économique.
- Big Sleep : 1 seul bug réel, et l'équipe dit que le fuzzing ciblé ferait aussi bien.
- XBOW : oracle binaire simple (payload → flag), outils déterministes (nuclei-like), scope énorme. Le « payload » en DeFi = séquence de transactions + manipulation de prix.
- EVMbench : « 71 % d'exploits » ≠ trouver des 0-days ; le papier dit « coverage, pas victoires isolées », et les vulns sont déjà connues et documentées.

## À ajouter (uniquement si intérêt réel pour le live)
1. **Boucle d'exploration outillée pour la preuve (codex-like)** : l'agent écrit le test, lance forge, lit la sortie, corrige, recommence librement dans le workspace (N itérations, budget temps), et s'arrête quand validate dirait oui. Transformerait un échec bête (ERC721Receiver) en auto-résolution. C'est le levier « scaffold » d'EVMbench.
2. **Hints / lenses par mécanisme** : banque de lenses courtes (oracle spot, callback pendant mise à jour d'état, première position, arrondi, allowance, kill/blacklist, upgrade/proxy…) + routeur qui en donne 1-2 ciblées au lieu de 14 agents généralistes. C'est le levier « hint » (+30 pts dans EVMbench).
3. **Variant analysis** : chercher systématiquement les variantes d'une vuln/primitive donnée dans les autres contrats (méthode Project Zero). Peu de code, se mesure sur le banc.
4. **Recon / sélecteur de cibles live** : contrats vérifiés, TVL, upgradables, rôles, allowances géantes, fonctions permissionless, tokens exotiques → score. Sans ça, pas de premier jour de live.
5. **Pool de candidats + cycles courts** : detect once, prove many ; cycles 10-12 min au lieu de 25.

## À NE PAS ajouter (avocat du diable sur nos propres idées)
- Plus d'agents (14 → 20+) : coût de couverture sans garantie de résultat.
- Slither/Echidna/Medusa « pour faire bien » sans harnais : aucune preuve que ça aurait trouvé un de nos 8. On n'en fait un que si un banc montre un gain (ex. fuzzer d'invariants guidé par l'oracle de profit).
- RAG/mémoire vectorielle, dashboards, « brain » de règles : pas de preuve de valeur.
- Remplacer l'oracle par des juges LLM : jamais (c'est la source de nos faux positifs).
- Ajuster les lenses aux cas du banc (overfit) : interdit.

## Verdict
L'état de l'art dit : ce qui gagne = oracle dur + boucle outillée + hints ciblés + volume de tâches parallèles. Notre pipeline est aligné sur l'oracle et l'honnêteté ; nos deux vrais leviers pour le live sont le **sélecteur de cibles** et **la boucle d'exploration outillée / lenses dirigées**. On n'est pas prêt pour le live : 2/8 sur le banc dont 1 seul nouveau (dlmc, 10 % du hack), et le goulot reste la découverte.
