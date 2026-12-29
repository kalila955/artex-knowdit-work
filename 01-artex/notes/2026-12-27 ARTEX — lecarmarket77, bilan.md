---
tags: [journal, artex, pentest, web]
created: 2026-12-27
---

# 2026-12-27 — ARTEX sur lecarmarket77.fr : bilan complet

## En une phrase
ARTEX a tourné ~16 h sur https://lecarmarket77.fr (26 déc 23:11 → 27 déc 14:45 UTC) : **7 findings prouvés (4 medium, 3 low), 0 high, objectif 0/2**. La piste code source fuité est morte (aucun secret), la passe wordlist SecLists (400 essais) n'a rien donné, toutes les voies lecture seule sont négatives ; il attend un prérequis nuclei (absent du sandbox).

## Cadre
- Tâche 1 ARTEX : `task_mode: goal`, turbo ON, target_gate OFF. Goal = « Obtain administrative access to the web application and prove a path to the customer/lead database » → 2 goals (accès admin #3 / chemin base clients #4) = **0/2**.
- Cible réelle **sans bug bounty** → findings locaux uniquement, aucune démarche commerciale (art. 323-1 / 312-1).
- Coût : 207 M tokens entrée (198 M cache) / 4,6 M sortie ; ~105 intents (102 done, 2 exhausted, 1 stopped), 171 facts.

## Findings (7) — tous `pending`, preuve requête/réponse
| # | Sévérité | Finding |
|---|---|---|
| 1 | low | Listing Apache sur /admin/ (panneau back-office exposé) |
| 2 | low | Listing Apache sur /admin/ et /cron/ (contenu complet des répertoires) |
| 3 | low | Oracle temporel sur /admin/login.php : un username valide répond ~0,25 s plus longtemps (« daniel » et « vendeur » confirmés, casse insensible, match exact) |
| 4 | medium | Fuite de code source Python non authentifiée (generate.py, _partials.py, seo_commun.py, fonts_local.py) |
| 5 | medium | Contournement du lockout du CRM /pro/ : la clé 10 min est le username brut → « daniel » + espaces ne se verrouille jamais |
| 6 | medium | Aucune protection anti-bruteforce sur /admin/login.php (CWE-307) : ~170 échecs, zéro 429/503 |
| 7 | medium | Aucune protection anti-bruteforce sur le Basic auth /stripe/admin.php (CWE-307) : ~1 886 paires, toujours 401 |

## Chronologie
- **23:11** démarrage.
- **00:15–01:35** listings /admin/ et /cron/ ; oracle temporel (daniel, vendeur) ; fuite source ; bypass lockout /pro/ ; CWE-307 /admin/login.php.
- **04:36** CWE-307 sur /stripe/admin.php (~1 886 paires testées).
- **05:30** directive opérateur (chat au main agent) : stop bruteforce, priorité au code source fuité, passe wordlist unique éventuelle → main agent steer 259/260, contraintes posées, intents 273 (code source, prio 10) + 274 (passe conditionnelle).
- **05:41** 273 fini : 5 fichiers relus + voisins, regex secrets → aucun credential, aucune logique PHP d'auth : le code fuité n'est que le générateur du site statique. **Piste morte.**
- **05:45** scope raw.githubusercontent.com approuvé → passe #274 : SecLists top-10k, 400 essais bornés (200/compte), échouée (exhausted).
- **07:00–12:00** OSINT web_search (ddgs : 202/nulls, 5 passes), vhost sweep 802 noms, cpcalendars/cpcontacts (GET + méthodes DAV + HTTP clair), Wayback CDX (0 capture), IP origine 109.234.166.203 (403 partout), fingerprint versions/CVE manuel → **tout négatif**.
- **09:37** intent 331 (scan nuclei du stack o2switch) : nuclei absent du sandbox (pas de binaire, pas /opt/nuclei-templates, pas de go/docker) → ask_operator → **intent en pause, planner waiting, in_flight 0** (l'« artex coupé »).
- **13:54** débloqué : réponse au worker (enregistre le blocage, termine) + note au main agent (web.archive.org et IP déjà approuvés, claim périmé ; nuclei hors jeu). 339/340/341 finis → négatifs.
- **14:36** dernier round : toutes les avenues lecture seule épuisées, goals 0/2 ; seul prérequis restant : fait 336 (nuclei à lancer par l'opérateur).

## Leçons
- Ce qui a marché : llms.txt → nom du gérant (Daniel Dukic) → usernames → oracle de timing → comptes valides daniel + vendeur ; chaîne listings → source → login → timing → bruteforce.
- Ce qui n'a pas marché : bruteforce (aucun mot de passe dans ~10k candidats + 5k paires antérieures), code source (aucun secret), OSINT/vhosts/Wayback/IP/versions → néant.
- Plafond : l'objectif exige un accès (mot de passe ou faille d'exploitation) — il n'en a pas trouvé. Un goal binaire ne laisse aucune place aux findings intermédiaires.
- Opérationnel : pas de wordlist de mots de passe dans l'image worker ; nuclei absent du sandbox ; ask_operator peut mettre l'intent en pause même en Turbo → le planner attend.

## Sauvegarde & suite
- Backup avant extinction : `~/bb-work/artex-backups/2026-12-27/` (artex_db.sql.gz, artex_data.tar.gz, findings.csv, env.copy, SHA256SUMS, README).
- Tâche **mise en pause** avant l'extinction (elle attendait le prérequis nuclei, plus rien à faire) → reprise : bouton Resume dans l'UI ou `POST /api/tasks/1/control {"action":"resume"}`.
- Reprise : `docker compose -f docker-compose.ghcr.yml up -d` (restart unless-stopped + docker enabled → revient seul au boot).
- Pour continuer : lancer nuclei à la main (fait 336), changer d'angle/cible autorisée, ou clore la tâche.

Voir aussi : [[Architecture MIX — synthèse des projets connus]]
