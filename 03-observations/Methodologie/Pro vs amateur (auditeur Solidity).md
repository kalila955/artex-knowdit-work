---
tags: [methodologie, auditeur, pro-vs-amateur]
created: 2026-12-21
---

# Auditeur Solidity pro vs amateur

Sources : Guardian « Smart Contract Auditor: Role, Skills and Pay » ; Dedaub « How smart contracts are audited » ; Sherlock « 5 steps to becoming a top-level auditor » ; Secureum 101 ; Recon 2026 ; Zealynx manifeste 2026 ; blockchain-jobs.com ; web3.career 2026.

## La différence en une phrase
L'amateur cherche des **patterns connus** (sortie d'outil, checklist). Le pro cherche des **hypothèses cassées** : il construit un modèle mental du système, écrit ce qui doit toujours être vrai, puis attaque ces invariants avec des séquences d'appels. « Average auditors look for known patterns. Great auditors look for broken assumptions. »

## Tableau des différences
| Dimension | Amateur | Pro |
|---|---|---|
| Point de départ | lit le code ligne par ligne / lance Slither | scope, threat model, doc, flux de fonds, diagramme |
| Lecture | « que fait cette fonction ? » | « quel invariant casse-t-on ici, avec quelle séquence ? » |
| Outils | Slither = rapport | Slither/Echidna/Halmos/Foundry comme filtres + lecture lente ; PoC pour chaque High/Critical |
| Invariants | aucun | 5-10+ invariants écrits puis testés (fuzz stateful, formel ciblé) |
| PoC | « devrait mener à une perte » | test Foundry exécutable sur fork, acteur non privilégié, chiffres avant/après |
| Sévérité | gonflée, 12 Low pour montrer du volume | barème du programme, justification écrite, tri assumé |
| Unicité | ne lit pas les known issues / audits | lit known issues + audits + Solodit avant de conclure |
| Écriture | description vague | rapport qu'un dev peut corriger en une passe : cause, scénario, fix concret |
| Après | s'arrête au rapport | re-test des fixes, re-audit, étude des findings manqués |
| Comportement | travaille seul, ne pose aucune question | challenge les hypothèses (binôme senior chez Dedaub), pose des questions au protocole |
| Économie | ignore les incitations | modélise les acteurs rationnels, flash loans, MEV, liquidité |
| IA | remplace la lecture par un prompt | trie avec l'IA, vérifie chaque ligne, écrit le rapport |

## Ce que fait un pro, concrètement
1. **Deux phases (Dedaub)** : comprendre le comportement *voulu* (usage légitime, modèle mental) puis **changer de posture** et tenter de subvertir les hypothèses, guidé par « où peut-on casser ça ? ». Chez Dedaub : deux seniors se challengent en continu + 100+ algorithmes statiques + fuzzing + vérification formelle des invariants critiques.
2. **Trois voies vers un critical (Guardian)** : (a) remarquer le bug en lisant, (b) écrire le test qui l'expose, (c) écrire un invariant et laisser le fuzzer le casser. Le meilleur utilise les trois ; un invariant cassé donne l'impact d'abord, puis on remonte à la cause racine.
3. **Les 7 traits des top auditors (Guardian)** : diagrammes, persévérance (revenir une 9e fois sur un fichier), nouvelles perspectives (nouvelle lentille ou binôme), outillage (PoC, fuzz, formel), organisation (objectif de session, timer, notes), questions (au code, aux collègues, aux devs), itération (étudier chaque finding manqué après un concours).
4. **Lecture lente > outils** : Slither/Mythril ratent la majorité des bugs de logique ; les top auditors passent plus de temps à lire qu'à lancer des outils (web3.career 2026).
5. **Logique métier first** : en production, les exploits viennent surtout de logique métier / économie (flash loans, oracles, gouvernance) sur du code « correct », pas de patterns techniques (OWASP 2026 : SC02 business logic = 2e, SC01 access control = 1er).
6. **Prouver** : PoC fork exécutable pour chaque critique/high ; scénario chiffré ; sévérité selon barème ; fix précis ; retest. Le rapport se juge aussi sur la qualité du tri (pas de spam d'informational).
7. **Processus** : scope/commit figé, couverture ≥100 % des branches exigée par les meilleurs clients (Zealynx 2026), liste d'invariants formelle, code freeze, re-audit. Les entreprises paient la **méthode** (un audit à 40 k$ vs 20 k$ = « on a trouvé les issues qui auraient vidé le protocole » vs « on a trouvé des issues »).
8. **IA** : utilisée pour le tri initial / patterns (POCO, agents de PoC, fuzz guidé CFG), jamais comme remplacement de la revue manuelle — les audits « AI slop » sont rejetés.

## Comment ça se traduit pour notre boucle IA
- Ce qui fait de nous un « pro » artificiel : invariants explicites, suivi de l'argent, acteur non privilégié, fork au bloc épinglé, preuve `check_poc`, gate anti-triche, lecture des known issues, kill rapide documenté, leçons compilées — c'est déjà dans la boucle discovery.
- Ce qui manque encore pour égaler un pro : le **threat model** complet (actifs/acteurs/frontières), la **couverture** (quels invariants/fonctions n'ont pas été testés), le **challenge contradictoire** (avocat du diable / binôme), la **revue des fixes**, et une **revue humaine** du rapport.
