# 03 — Observations (vault Obsidian)

Copie des notes de travail (Markdown/HTML) du vault Obsidian, sans `.obsidian/` ni le dossier `Hacks 2026` (1,8 Mo généré depuis DeFiHackLabs, pas notre travail).

## Par où commencer

- [`00 - Index.md`](00%20-%20Index.md) — carte du vault (outils, méthodo, journal).
- [`Journal/`](Journal/) — chronologie réelle du travail, du 20 au 30 décembre 2026.
- [`Methodologie/`](Methodologie/) — guide complet, workflow 10 étapes, pipelines, réflexions et leçons.
- [`Outils/`](Outils/) — Knowdit, triage on-chain, Foundry cookbook, harness de replay, prompts IA.
- [`Attaques/`](Attaques/) — checklists, classes de bugs critiques DeFi, OWASP SC Top 10 2026.
- [`Marche/`](Marche/) — benchmarks, concurrence, état de l'art IA x Web3, cibles live.
- [`Templates/`](Templates/) — lead, note cible, rapport, PoC.

## Les notes qui racontent « pourquoi / comment »

| Date | Note | À retenir |
|---|---|---|
| 27/12 | [`Journal/2026-12-27 — Knowdit chasseur + PoC norekt.md`](Journal/2026-12-27%20—%20Knowdit%20chasseur%20+%20PoC%20norekt.md) | 27 contests appris, 16 cibles autoloop, PoC norekt `provide(0)` (latent), 4 faux High « init front-run ». |
| 27/12 | [`Journal/2026-12-27 — Triage on-chain (étage 2) et bilan vague 1.md`](<Journal/2026-12-27 — Triage on-chain (étage 2) et bilan vague 1.md>) | Construction de `triage.py` + `to_hunt.py` ; 30 distincts → 19 KILL, 11 UNSURE, 0 LIVE. |
| 27/12 | [`Journal/2026-12-27 ARTEX — lecarmarket77, bilan.md`](Journal/2026-12-27%20ARTEX%20—%20lecarmarket77,%20bilan.md) | 7 findings (4 med, 3 low), blocage nuclei dans le worker. |
| 28/12 | [`Journal/2026-12-28 — Knowdit money-only + chasse (AtomicQueue, Squid, KG).md`](<Journal/2026-12-28 — Knowdit money-only + chasse (AtomicQueue, Squid, KG).md>) | Standard money-only, KG filtré, AtomicQueue/Squid vérifiés. |
| 28/12 | [`Journal/2026-12-28 ARTEX — worker réparé + plan.md`](Journal/2026-12-28%20ARTEX%20—%20worker%20réparé%20+%20plan.md) | Worker reconstruit, preflight 47/47, intents 357/358. |
| 29/12 | [`Journal/2026-12-29 — Nuit knowdit money-only (boucle auto).md`](<Journal/2026-12-29 — Nuit knowdit money-only (boucle auto).md>) | Boucle 20 cibles, 1 in-scope Medium (wildcat), bugs du chasseur corrigés. |
| 29/12 | [`Journal/2026-12-29 — JACKPOT wildcat-protocol.md`](Journal/2026-12-29%20—%20JACKPOT%20wildcat-protocol.md) | Le candidat wildcat + suivi 30/12 : latent. |
| 30/12 | [`Journal/2026-12-30 — Post-nuit : findings perdus, vérifs, fixes pipeline.md`](Journal/2026-12-30%20—%20Post-nuit%20:%20findings%20perdus,%20vérifs,%20fixes%20pipeline.md) | Re-vérif complète : 0 live-takeable, 2 pertes mécaniques réparées, 4 cibles restantes. |

## Note

Les journaux mentionnent des chemins locaux `/home/f/...` et le nom du vault d'origine ; les liens Obsidian `[[...]]` ne sont pas tous résolus ici (fichiers à plat). C'est une copie de lecture, pas un vault fonctionnel.
