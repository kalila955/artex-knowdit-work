---
tags: [architecture, mix, harness, methodologie]
created: 2026-12-21
---

# Architecture MIX — prendre le meilleur des projets aboutis et les combiner

Décision (2026-12-21) : pour le projet « cyber smart contracts », on **mixte** les architectures des projets reconnus (XBOW, ARTEX, Aardvark/Codex Security, Big Sleep, AIxCC, Strix, Shannon, V12/QuillShield) dans notre propre harness Solidity.
Précision licence : on reprend les **idées et architectures**, pas le code. ARTEX et Shannon sont AGPL-3.0 (copier du code contaminerait le projet), Strix est Apache-2.0, l'essentiel des autres est propriétaire. Toute implémentation chez nous est écrite indépendamment.

## Ce qu'on prend de chaque projet
| Source | Composant retenu | Où c'est chez nous |
|---|---|---|
| **XBOW** | Coordinateur + workers éphémères (1 objectif, contexte rechargé) ; **validation déterministe séparée de la découverte** ; scope imposé ; « plausibilité ≠ preuve » | cron 30 min = worker frais ; `check_poc.py` (validateur) + `gate.py` (conformité) ; `scope.json` |
| **ARTEX** | **Graphe actifs + graphe exploration** (intents → facts → findings), planner/worker, budgets, frontière untrusted output, preuve liée au finding | `context.json` (actifs) + `leads.jsonl` (intents) + `facts.jsonl` (facts/dead-ends/leçons) + `poc_results.jsonl` + `FINDING.md` |
| **Aardvark / Codex Security** | **Threat model d'abord**, puis validation sandbox, puis suggestion de patch | section Threat model de `NOTE.md` ; `check_poc.py` ; fix dans `FINDING.md` |
| **Big Sleep** | 5 principes : raisonnement, env interactif, outils spécialisés, **vérification parfaite**, échantillonnage | fork Foundry/anvil (env), catalogue d'outils (cast/forge/invariant fuzz/Echidna/Halmos), `check_poc`+`gate`, best-of-2 par lead |
| **AIxCC** | **Hybride LLM + outils classiques** (fuzzing dirigé, symbolique, statique), séparation détection/validation, ensembling | boucle LLM + `forge invariant`/Echidna/Halmos à ajouter sur les invariants comptables ; `check_poc` séparé |
| **Strix** | Boucle RL : reward = preuve vérifiée, baselines négatifs (cas sains), env paramétrique, anti-reward-hacking | (plus tard, si fine-tuning) ; dès maintenant : tester aussi un scénario sain, scanner de cheatcodes strict |
| **Shannon** | Pipeline par phases : recon → threat model → analyse → exploitation (PoC) → rapport | ordre imposé dans le prompt de cycle |
| **V12 / QuillShield / Guardian / Zealynx** | Invariants explicites, lenses, kill gates (8), known issues d'abord, rapport à preuve | `NOTE.md` (invariants/lenses), prompt de cycle, `Skills de replay`, `Rapport et severite` |
| **Notre boucle** | STATE.md, leads, check_poc, vault, cron continuity | `~/bb-work/discovery` |

## Le cycle MIX v2 (30 min, un lead)
1. **Planner** (début de cycle) : lire `STATE.md`, `NOTE.md`, `facts.jsonl`, `leads.jsonl`, `scope.json`. Regarder la **couverture** : quels invariants/fonctions n'ont pas de lead testé ? Choisir **un** intent : lead `open`/`testing` existant, sinon en créer un (invariant × lens).
2. **Worker** : 1 hypothèse falsifiable, 1 test fork ≤ 120 lignes dans `test/Exploit.t.sol` (bloc épinglé, acteurs non privilégiés).
3. **Validateur** : `check_poc.py` (PASS + profit + zéro cheatcode). Si échec : 2 essais max, puis `dead` ; écrire un `fact` kind=`dead-end` (et `lesson` si réutilisable) — **dédupliquer** contre les dead-ends existants avant de créer un lead.
4. **Gate de conformité** (uniquement si `honest_profit_poc=true`) : `gate.py` vérifie adresse in-scope dans le test, bloc épinglé, zéro cheatcode, `FINDING.md` complet. Si PASS → `confirmed`, écrire `FINDING.md`, STOP. Si FAIL → `testing`, corriger.
5. **Mémoire** : mettre à jour `leads.jsonl`, `facts.jsonl`, `STATE.md` (journal + prochaine action). Leçon éventuelle dans le skill/vault.

## Nouveaux fichiers (ajoutés le 2026-12-21)
- `scripts/gate.py` — gate de conformité (scope + bloc épinglé + anti-triche + FINDING.md). Sortie JSON, exit 0 si PASS, historisé dans `gate_results.jsonl`.
- `scripts/facts.py` — graphe de faits append-only (`add`/`list`, kinds : recon, known-issue, invariant, fact, dead-end, lesson).
- `targets/metric/scope.json` — adresses in-scope (core, periphery, extensions, oracles, pool helper) + métadonnées programme.

## Commandes
```bash
cd /home/f/bb-work/discovery
python3 scripts/facts.py add metric known-issue "..." --ref "Known_issues/zellic/..." 
python3 scripts/facts.py list metric --kind dead-end
python3 scripts/gate.py metric targets/metric/repos/pool-contracts test/Exploit.t.sol
```

## Ce qui n'est pas encore fait (backlog)
- [ ] Injecter un vrai **threat model** (actifs/acteurs/frontières/chemins critiques) dans `NOTE.md`.
- [ ] **Coverage ledger** automatique : lier chaque lead/fact à une fonction/invariant du `context.json` et afficher les trous.
- [ ] Cibles d'invariants **Echidna/Medusa/Halmos** sur `LiquidityLib`/`SwapMath`.
- [ ] **Best-of-2** systématique avec angles différents par lead.
- [ ] Sous-rôles : générateur d'hypothèses / écrivain de PoC / avocat du diable (dans le même cycle).
- [ ] Si fine-tuning plus tard : SFT + GRPO reward = `honest_profit_poc` (Strix-like).

## Voir aussi
- [[Decouverte 24-7 (AI auditor loop)]] · [[Specialiser une IA — web et cyber (2025-2026)]] · [[Pro vs amateur (auditeur Solidity)]]
