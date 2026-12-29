---
tags: [roadmap, bugbounty]
created: 2026-12-20
---

# Roadmap — replays fork rentables d'abord (PoC), bug bounty plus tard

## Priorité actuelle (décidé le 2026-12-20)
- **Objectif** : **découvrir** des failles inédites sur des protocoles live (TVL, programme actif) et les prouver par un **PoC Foundry honnête sur fork** (profit > 0, zéro cheatcode). Les replays DeFiHackLabs ne servent que de **calibration** du harness/vérificateur, pas de finalité.
- **Moyen** : boucle « auditeur IA » 24/7 (`~/bb-work/discovery`, cron toutes les 30 min, `continuity`), vault Obsidian (mémoire + invariants + skills), vérificateur `check_poc.py` (anti-triche + profit), cible active **Metric** (Immunefi, 500 k$ max, TVL ~34,6 M$). Voir [[Decouverte 24-7 (AI auditor loop)]].
- **Mesure du succès** : leads testés, invariants couverts, PoC honnêtes `confirmed` (profit sur fork), temps médian par lead ; trouver un vrai bug et le prouver avant de penser au bounty live.
- **Piste Knowdit (27 déc. 2026)** : KG Code4rena + autoloop specs/fuzz → 16 cibles ; 1 PoC (norekt `provide(0)`, conditionnel — victime ultérieure requise). Voir [[Knowdit — KG d'audit Code4rena et autoloop]] et [[2026-12-27 — Knowdit chasseur + PoC norekt]].

## Cadre (non négociable)
- **Périmètre** : uniquement les assets listés in-scope d'un programme actif (Immunefi, Cantina, Sherlock, CodeHawks, HackenProof).
- **Test** : fork local (anvil / `forge test --fork-url`), jamais le mainnet. Aucune transaction signée vers un contrat live. Aucun retrait de fonds.
- **PoC honnête** : pas de `vm.store`/`deal`/`vm.prank` d'un admin ou d'un rôle trusted pour créer la condition ; on part de l'état réel du fork, on utilise des acteurs que le programme considère comme non privilégiés.
- **Divulgation** : respecter la politique de publication du programme (catégories Immunefi). Ne jamais publier avant accord.

## Phase 0 — Setup (fait le 2026-12-20)
- Foundry 1.11.0 installé (`forge`, `cast`, `anvil`, `chisel`), test de fork validé sur `ethereum-rpc.publicnode.com` (WETH totalSupply lu au bloc courant).
- Vault Obsidian créé avec roadmap, méthode, checklists, cookbook.
- Fichier de travail : `/home/f/bb-work/fork-template` (voir [[Foundry cookbook PoC]]).

## Phase 1 — Entraînement par reproduction (en cours, 2026-12-20)
Objectif : savoir écrire un PoC fork qui marche **avant** de chercher sur du code inconnu.
- Harness construit : `/home/f/bb-work/harness` (voir [[Harness de replay]]), RPC archive validés, adaptations basetest/attacker/imports.
- Dataset : DeFiHackLabs 2026 (193 tests) + les 418 hacks 2026 DeFiLlama dans le vault ([[00 - Hacks 2026 Index]]).
- Premiers résultats (2026-01) : 4 pass / 1 partiel / 1 timeout (voir [[Harness de replay]]).
- Batch complet 2026 lancé en arrière-plan (`--all-2026 --jobs 3 --timeout 300 --skip-done`).
1. Cloner `SunWeb3Sec/DeFiHackLabs` (`git clone --depth 1 https://github.com/SunWeb3Sec/DeFiHackLabs`).
2. Choisir 10 incidents récents (2025-2026) de classes différentes : accounting, oracle, reentrancy, access control, signature/permit, ERC4626 inflation, rounding.
3. Pour chacun : écrire soi-même le test fork au bloc historique (`--fork-block-number`), faire passer, puis comparer à la reproduction officielle.
4. Garder chaque PoC dans `~/bb-work/training/<incident>/` et créer une note `Patterns/<incident>.md` avec : cause racine, invariant violé, lignes clés, grep réutilisable.
5. KPI de sortie : 10/10 reproduits sans copier le test, temps médian < 45 min par reproduction.

## Phase 2 — Sélection de cibles (jours 5 à 8)
1. Tirer 40-60 protocoles avec TVL via l'API DeFiLlama (voir [[Recon et selection de cible]]).
2. Croiser avec les programmes live (Immunefi / Cantina / HackenProof / Sherlock / CodeHawks) : Solidity in-scope, criticité payée, KYC, règle IA, known issues.
3. Scorer : TVL, payout max critical, taille du scope (< 3 000 lignes idéalement pour un solo), âge du déploiement, fraîcheur des commits, densité de chercheurs (concours passés, submissions).
4. Shortlist 3 cibles max. Remplir une [[Note cible]] par cible.
5. Vérifier laTVL **on-chain** au bloc épinglé (pas seulement DeFiLlama) : `cast call` sur les contrats de vault/pool.

## Phase 3 — Boucle de chasse (quotidien)
Rituel de 4 h (voir [[Workflow 10 etapes]]) :
- 30 min : contexte (README, docs, audits précédents, known issues, scope exact, commit).
- 60 min : recon & carte des flux de fonds (fonctions qui bougent les tokens, rôles, appels externes).
- 60 min : invariants en anglais clair → tests de propriété / fuzz ciblé.
- 60 min : hypothèses IA + humaines, kill rapide (< 10 min par lead), PoC fork.
- 30 min : journal (`Leads/<id>.md`), mise à jour de la [[Note cible]].

Règle : **un lead non testable en 10 minutes est archivé**, pas poursuivi.

## Phase 4 — Validation et soumission
- PoC minimal, un seul fichier, `forge test --match-test test_exploit -vvvv` reproductible par un tiers.
- Tableau de preuve : reachability, préconditions, impact chiffré, unicité, scope, sévérité.
- Rapport rédigé par soi-même (l'IA corrige le style uniquement), conforme [[Rapport et severite]].
- Soumettre via la plateforme, respecter le délai de review avant toute publication.

## KPI mensuels
- 10+ heures de lecture de code ciblé par semaine.
- 3 à 5 cibles sérieusement traitées par mois.
- ≥ 1 lead testé par slot de 4 h ; taux de leads tués assumé (>90 %).
- 1 rapport de qualité par mois minimum une fois la phase 3 rodée.

## Ce qui fait échouer la plupart des chasseurs (à relire chaque semaine)
- Lire sans carte des flux de fonds → se noyer.
- Croire l'IA sur parole → rapports « slop », bannis sur Immunefi.
- Chercher sur du code trop grand pour soi → 20k lignes sans système.
- Ne pas vérifier known issues / audits précédents → doublon.
- Tester sur le live (interdit) ou utiliser des cheatcodes qui fabriquent l'état → PoC rejeté.
