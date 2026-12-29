---
tags: [methode, decouverte, ia, 24-7]
created: 2026-12-20
---

# Découverte 24/7 — la boucle « auditeur IA »

## Ce qui change
- **Les replays ne sont pas le but.** Rejouer DeFiHackLabs (`~/bb-work/harness`) sert uniquement à **calibrer le harness et le vérificateur** (fork, profit, anti-triche). Le but est de **découvrir** des failles inédites sur des protocoles live (TVL, programme actif) et de les prouver par un PoC fork rentable.
- On n'utilise pas l'IA pour retrouver un bug connu : on l'utilise pour **penser comme les meilleurs auditeurs, sans fatigue**, en continu, avec une mémoire disque et une vérification exécutable qui filtre les hallucinations.

## Le système (fichiers réels)
- `~/bb-work/discovery/STATE.md` — état courant, règles, prochaines actions
- `~/bb-work/discovery/targets/<cible>/NOTE.md` — scope, architecture, invariants, plan de chasse
- `~/bb-work/discovery/targets/<cible>/context.md|json` — contexte généré par `scripts/recon.py`
- `~/bb-work/discovery/targets/<cible>/leads.jsonl` — file de leads (open/testing/dead/confirmed)
- `~/bb-work/discovery/scripts/lead.py` — gestion de la file
- `~/bb-work/discovery/scripts/check_poc.py` — **vérificateur honnête** : scanne les cheatcodes interdits, lance `forge test`, exige PASS + profit loggé + aucune triche → `honest_profit_poc: true`
- `~/bb-work/discovery/prompts/auditor_cycle.md` — prompt d'un cycle de 30 min
- Cible active : **Metric** (Immunefi, max 500 k$, TVL ~34,6 M$, live 10 nov 2026) — voir `targets/metric/NOTE.md`

## Un cycle (30 min max)
1. Lire `STATE.md`, `NOTE.md`, `context.md`, known issues.
2. Prendre **un** lead à la fois (`lead.py next`), le passer `testing`.
3. Écrire un test fork minimal (≤ 120 lignes) dans `targets/<cible>/repos/pool-contracts/test/Exploit.t.sol`.
4. `check_poc.py` → si PASS + profit + pas de triche = `confirmed` → écrire `FINDING.md` et **stop** (pas de publication).
   Sinon `dead` avec la raison, ou `testing` avec la prochaine étape. 2 essais max par lead et par cycle.
5. Mettre à jour `STATE.md` + `leads.jsonl`. Réponse de 3-6 lignes.

## Règles d'honnêteté (le vérificateur les impose)
- Fork local, jamais le mainnet, aucune transaction réelle.
- Interdits : `vm.store`, `vm.load`, `vm.mockCall`, `vm.etch`, `deal(token,…)`, `vm.prank` d'admin/owner/keeper/operator/timelock. `vm.deal` pour le gas toléré.
- Profit **et** perte de la cible chiffrés dans les logs/assertions.
- L'acteur est non privilégié ; le capital vient d'un chemin réel (swap, flash loan, dépôt).

## Comment l'IA « réfléchit comme les meilleurs » (encodé dans le prompt et le vault)
- **Invariants d'abord** : choisir une propriété (« le pool ne peut pas payer plus qu'il ne détient »), puis chercher la séquence qui la casse.
- **Suivre l'argent** : chaque transfert/mint/burn/callback, de bout en bout.
- **Rotation de lentilles** à chaque cycle : comptabilité/arrondis → callbacks/réentrance → contrôle d'accès/proxy → oracle/prix → économie/incitations → ordre des mises à jour.
- **Penser en séquences et états intermédiaires**, pas en lignes isolées ; supposer flash loans et contrats helper, mais **aucun rôle privilégié**.
- **Tue vite** : un lead non testable dans le cycle → `dead` + leçon (leçon compilée dans [[Skills de replay]] ou `STATE.md`).
- **Avocat du diable** systématique avant de conclure : rôle trusted ? known issue ? cheatcode ? impact chiffrable ?
- **Anti-biais de familiarité** : ne pas chercher le pattern DeFiHackLabs ; chercher ce que le code **promet** vs ce qu'il **fait** quand on compose les fonctions.

## Rythme 24/7
- Un **cron Hermes** « auditor-loop-metric » toutes les 30 min, `continuity=true`, workdir `/home/f/bb-work/discovery` : il reprend l'état sur disque, exécute un cycle et rend compte en 3-6 lignes. Les runs ratés sont rattrapés (`catch_up` par défaut).
- Budget : un cycle = un lead. Les cycles sans progrès écrits sont du gaspillage → toujours au moins une ligne ajoutée à `STATE.md` (résultat, prochaine action, leçon).

## Métriques de succès (à suivre)
- Leads testés / cycle, leads `confirmed` (PoC honnête + profit), faux positifs tués, temps médian par lead.
- Couverture des invariants de la cible (combien d'invariants ont au moins un test).
- Qualité des maths : chaque `FINDING.md` contient cause racine (fichier:ligne), séquence, impact chiffré, commande de repro unique.

## Cibles suivantes (quand Metric est épuisée ou un finding est trouvé)
- Voir [[Cibles live]] et la file `Solidity 2026 - Replay queue` pour les classes.
- Autres programmes Immunefi récents à scope Solidity modéré : Royco (audits publics), Kleidi (wallet, repo + KNOWN_ISSUES), Alchemix V3 (REJECTED.md), Strata (250 k$, TVL 250 M$), Intuition (100 k$).
- Règle : vérifier le scope + known issues + règle IA + KYC le jour même, puis créer `targets/<nom>/NOTE.md` et lancer `recon.py`.
