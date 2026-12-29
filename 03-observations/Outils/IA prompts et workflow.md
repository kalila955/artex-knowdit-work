---
tags: [ia, prompts, workflow]
created: 2026-12-20
---

# IA — prompts et workflow

Principe : **l'IA est un moteur d'hypothèses, pas un oracle.** Elle élargit la couverture (lecture massive, patterns, génération de variantes), l'humain garde la profondeur (intention du protocole, économie, ordre des attaques) et **la preuve** (test Foundry, fork, chiffres).

Modèle actuel de la session : `deepseek-v4.1-flash-1214` (via Alibaba Token Plan). D'autres modèles (Claude Opus 4.6 / GPT-5.3-Codex / Gemini 3 Pro) peuvent être utilisés selon l'accès ; les benchmarks sont dans [[Benchmarks]].

## Pack de contexte à fournir à chaque session (à coller)
```
CIBLE : <nom du protocole> — <repo> @ <commit sha>
CHAÎNE / TVL : <chaîne> — TVL on-chain <montant> au bloc <n>
SCOPE : <fichiers / lignes / adresses in-scope>
HORS SCOPE : <...>
TRUST ASSUMPTIONS : <...>
KNOWN ISSUES : <...>
AUDITS PRÉCÉDENTS : <liens>
DOCS : <liens ou résumé>
INVARIANTS REVENDIQUÉS : <liste>
POINTS D'ATTENTION : <ce que je soupçonne déjà>
```
Sans ce pack, l'IA produit du générique → leads inutilisables.

## Prompts (à adapter)

### 1. Carte des flux de fonds
> Tu es auditeur Solidity senior. À partir des fichiers fournis, liste TOUTES les fonctions qui (a) transfèrent des tokens/ETH, (b) mintent ou brûlent des shares/positions, (c) modifient un solde interne, (d) lisent un prix/oracle, (e) font un appel externe. Pour chacune : signature, rôle autorisé, stockage modifié, formule, ce qui pourrait mal tourner. Format tableau. Ne speculate pas sur un bug, cartographie.

### 2. Extraction d'invariants
> Lis le README, les docs et le code. Écris 10 invariants que ce protocole doit garantir, en anglais clair, sous la forme « X ne peut jamais être < Y ». Pour chaque invariant, indique la fonction ou l'état qui pourrait le violer et le type de test (unit / fuzz / invariant / formel). Distingue invariants explicites (documentés) et implicites (déduits du code).

### 3. Générer des hypothèses (le cœur)
> Objectif : vol de fonds par un acteur non privilégié. Génère 10 hypothèses. Pour chacune : (1) propriété violée, (2) acteur et préconditions exactes, (3) séquence d'appels numérotée, (4) montant estimé à risque, (5) why it might be a false positive, (6) test Foundry minimal. Classe par (impact × probabilité / coût de test). Sois concret : cite fichier et ligne pour chaque affirmation ; si tu n'es pas sûr d'une ligne, dis-le.

### 4. Revue adversariale d'une hypothèse
> Voici mon hypothèse et le code pertinent. Joue l'avocat du diable : liste toutes les raisons pour lesquelles l'exploit échouerait (modificateurs, checks, rôles, arrondis, ordre, liquidité, gas). Puis, s'il reste un chemin, écris le test Foundry qui le prouve sur un fork <chaîne> au bloc <n>, sans vm.store ni deal d'état.

### 5. Revue de code ciblée (pattern)
> Cherche dans <fichiers> les occurrences de : <pattern, ex. mise à jour de solde après un appel externe>. Pour chaque occurrence, montre le contexte (20 lignes avant/après), explique si l'ordre est dangereux, et propose un test qui le démontre ou l'infirme.

### 6. Chiffrage d'impact
> Avec les soldes on-chain du fork (fournis) et les prix (fournis), calcule le gain net maximal d'un attaquant pour cette séquence, en USD. Détaille chaque étape du calcul, les frais, le slippage, le gas. Donne le montant conservateur (extractible immédiatement) et le montant théorique.

### 7. Self-check avant rapport
> Relis ce rapport contre : (a) le barème de sévérité du programme (fourni), (b) la liste des known issues, (c) le scope. Signale toute affirmation non étayée par le code ou le test, toute ligne inventée, toute condition nécessitant un rôle trusted. Propose une version corrigée.

## Règles d'hygiène
- **Vérifier chaque ligne citée** par l'IA (fichier, numéro, nom de fonction). Les modèles hallucinent des fonctions et des checks.
- **Non-déterminisme** : la même question peut donner des réponses différentes ; faire 2 passes avec des angles différents (ex. « cherche du côté des hooks » puis « du côté de la comptabilité »).
- **Ne jamais** laisser l'IA soumettre un rapport ; ne jamais copier-coller sa prose sans revue (Immunefi bannit les rapports IA).
- **Journaliser les leads tués** : un fichier `Leads/<date>.md` avec la raison du rejet sert de mémoire et améliore les prompts (les mêmes faux positifs reviennent).
- **Coût** : les benchmarks donnent ~1-2 $ par cas pour un agent (SCONE : 1,22 $/scan ; CYBERCHAINBENCH : 2,39 $/cas ; Agents IA codage plus chers). Faire tourner l'IA sur des tâches larges (lecture, variantes) et garder le temps humain pour la validation.

## Répartition des rôles (ce que l'IA fait bien / mal)
| Tâche | IA | Humain |
|---|---|---|
| Cartographier contrats, rôles, appels | ✅ | vérifier |
| Lister fonctions/patterns | ✅ | |
| Écrire invariants de base | ✅ | compléter (intention) |
| Générer séquences d'attaque | ✅ (breadth) | trier, tuer vite |
| Comprendre l'intention économique / le trust | ❌ | ✅ |
| Repérer un bug de rationalité / incitation | ❌ | ✅ |
| Écrire le squelette du test Foundry | ✅ | vérifier l'absence de triche |
| Trancher l'unicité / la sévérité | ❌ | ✅ |
| Rédiger le rapport final | reformuler | ✅ rédiger |

## Boucle multi-agents (si tu veux industrialiser)
- 1 agent « carte » (produit la surface), 1 agent « hypothèses » (par catégorie OWASP), 1 agent « PoC » (code le test), 1 agent « avocat du diable » (cherche pourquoi ça échoue), 1 humain arbitre.
- Fichier de coordination : `Leads.jsonl` ou un dossier `Leads/` avec statut (`new`, `testing`, `dead`, `confirmed`).
- Garder un budget par lead (temps de test) et couper court.
