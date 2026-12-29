---
tags: [moc, bugbounty, solidity]
created: 2026-12-20
---

# Bug Bounty Solidity — Index

Objectif immédiat : **des PoC fork rentables** (replays de hacks documentés) via un harness Foundry et une IA spécialisée. Le bug bounty live viendra plus tard, une fois les replays maîtrisés.

Règles : zéro test sur le live, zéro triche (pas de `deal`/`vm.store` pour fabriquer l'état, pas de prank d'admin). Un PoC « passe » s'il compile, s'exécute sur un fork et logge un profit net honnête.

## Carte du vault

- [[01 - Roadmap]] — plan par phases, rituel quotidien, KPI
- [[Decouverte 24-7 (AI auditor loop)]] — le système de découverte en continu (cible active : Metric)
- [[Harness de replay]] — le runner de replays (`scripts/replay.py`) + premiers résultats (calibration seulement)
- [[Knowdit — KG d'audit Code4rena et autoloop]] — outil : graphe de connaissance depuis Code4rena → autoloop specs/fuzz (27 contests, proxy flash, pièges)
- [[Skills de replay]] — leçons compilées du harness (RPC archive, layout, compat, parsing)
- [[00 - Hacks 2026 Index]] — 418 hacks 2026 DeFiLlama (1 note par hack) + stats
- [[Solidity 2026 - Replay queue]] — file de replay Solidity 2026 (test DeFiHackLabs ↔ hack)
- [[Reflexion des meilleurs auditeurs]] — comment pensent les top auditeurs
- [[Pro vs amateur (auditeur Solidity)]] — les différences concrètes de méthode, preuve, rapport
- [[Domaines qui rapportent le plus (cyber 2026)]] — salaires, bug bounty Web3/web, niches AI security/cloud/red team
- [[Specialiser une IA frontier]] — méthodes 2026 pour spécialiser un modèle gelé (harness, skills, boucle d'échec)
- [[Specialiser une IA — web et cyber (2025-2026)]] — XBOW, Aardvark/Codex Security, Big Sleep, Glasswing, AIxCC, RL cyber : ce qui est transposable
- [[Workflow 10 etapes]] — la boucle complète
- [[Recon et selection de cible]] — critères, sources, API DeFiLlama, scoring
- [[Regles IA et plateformes]] — ce que Immunefi / Cantina / Sherlock acceptent en 2026
- [[Rapport et severite]] — template de rapport et barème de sévérité
- [[OWASP SC Top 10 2026]] — les 10 classes, questions d'audit
- [[Classes de bugs critiques DeFi]] — patterns qui volent vraiment des fonds
- [[Checklists]] — checklists opérationnelles
- [[Toolchain]] — outils installés sur cette machine + commandes
- [[Triage on-chain (étage 2)]] — étage 2 du funnel : verdict LIVE/KILL/UNSURE par finding avant `prove.py`
- [[Foundry cookbook PoC]] — recettes de PoC fork, cheatcodes, invariants
- [[IA prompts et workflow]] — comment faire travailler l'IA (deepseek v4.1 flash, etc.)
- [[Etat de l'art IA x Web3 2026]] — qui a déjà fait ça, résultats vérifiés
- [[Benchmarks]] — EVMbench, SCONE-bench, Re-EVMBench, CYBERCHAINBENCH
- [[Concurrence et outils]] — V12, Octane, Helix, Sherlock, QuillShield…
- [[Cibles live]] — programmes actifs, TVL, shortlist (plus tard)
- [[PoC fork rentable sur live — recherche (déc 2026)]] — classes qui payent, programmes live (Metric, Derive), méthodes ACT/fork-fuzz, cas IA réels
- [[2026-12-20 Setup]] — journal du jour
- [[Pipeline MIX — banc, résultats et état (déc 2026)]] — la pipeline FULL/PROOF, le banc GYM, les résultats (vtswaphook 4,87 M vATH, dlmc, verus) et les leçons
- [[2026-12-21 Pipeline MIX — 1er PoC max et examen]] — journal du 21 déc
- [[2026-12-22 Bilan — nuit 2 et état pipeline]] — journal du 22 déc (holdout aveugle 4/9 détectés, prover 67 %, NO-GO live)
- [[2026-12-27 — Knowdit chasseur + PoC norekt]] — Knowdit appris (27 contests), 16 cibles en autoloop, PoC norekt `provide(0)` (18,5→36,26 WETH, victime ultérieure requise ; TVL 452 $)
- [[2026-12-27 ARTEX — lecarmarket77, bilan]] — ARTEX sur lecarmarket77.fr : 7 findings (4 medium, 3 low), 0/2 goals, bilan complet de la journée
- [[2026-12-27 — Triage on-chain (étage 2) et bilan vague 1]] — triage construit ; vague 1 : 30 distincts → 19 KILL, 11 UNSURE, 0 LIVE ; shortlist vague 3
- [[2026-12-28 ARTEX — worker réparé + plan]] — worker sandbox complété (nuclei/bbot/wordlists/browser/k8s/RE), image rebuildée + preflight 47/47, tâche 1 relancée (intents 357/358) ; reste rebuild panel+runner, egress-guard, bench
- [[2026-12-28 — Knowdit money-only + chasse (AtomicQueue, Squid, KG)]] — 3 pistes live vérifiées (AtomicQueue, SquidMulticall, SquidRouterModule) = 0 exploitable ; refonte knowdit money-only (standard, mission, triage specs, KG 196 MONEY + 208 hacks DHL 2025-26 importés)

## Templates
- [[Note cible]]
- [[Lead]]
- [[Rapport]]

## Fichiers de travail (hors vault)
- `/home/f/bb-work/harness` — harness de replay (Foundry isolé, `replay.py`, `results.jsonl`)
- `/home/f/bb-work/DeFiHackLabs` — 979 tests d'exploits (193 en 2026)
- `/home/f/bb-work/fork-template` — projet Foundry avec test de fork vérifié
- `~/.foundry/bin` — forge 1.11.0, cast, anvil, chisel (dans le PATH via `~/.local/bin`)

## Règle d'or
Un lead IA n'est pas un finding. Un finding = une propriété violée + une séquence d'appels + un test Foundry qui passe sur le fork du bloc/commit épinglé + l'impact chiffré + la règle du programme. Voir [[Workflow 10 etapes]].

- [[2026-12-29 — Nuit knowdit money-only (boucle auto)]] — boucle auto 20 cibles ; 0 PoC live confirmé ; 1 in-scope Medium wildcat-protocol (taux mélangé batch retrait) ; bifi High handlerViewProxy out-of-scope ; bugs triage/jackpot corrigés
- [[2026-12-30 — Post-nuit : findings perdus, vérifs, fixes pipeline]] — re-vérif de la nuit : 2 pertes mécaniques (prune qui supprimait des valid_finding + perte reflect→review sur steer/harmonix/bifi), 7 findings perdus re-checkés (tous non live), latents wildcat/monolith re-checkés (toujours latents), fixes spec_prune.py + catchup.sh + postrun.sh ; 4 cibles restantes non lancées (flash_proxy à relancer avec le bon python)
