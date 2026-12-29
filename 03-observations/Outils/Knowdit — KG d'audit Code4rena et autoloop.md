---
tags: [outils, knowdit, kg, audit, solidity, autoloop]
created: 2026-12-27
---

# Knowdit — KG d'audit Code4rena et autoloop

Outil : `~/.local/bin/knowdit` (v2.0.1). Il construit un **graphe de connaissance** (sémantiques DeFi + findings de vulnérabilité + liens) depuis des rapports d'audit Code4rena, puis l'utilise pour **générer des specs → harness Foundry → fuzz → reflect** sur du code live.

## Fichiers
- `~/bb-work/knowdit/knowdit.db` — KG global (SQLite : project, semantic_node, audit_finding, semantic_finding_link, finding_link_status, merge_status…).
  État 27/12 : **27 projets, 341 sémantiques, 502 findings, 1 404 liens**.
- `~/bb-work/knowdit/out_train/` — 312 contests C4 téléchargés (rapports + sources ; 254 Mo ; 2021→2026).
- `~/bb-work/knowdit/{ids_2024_2026.txt, ids_small*.txt}` — sélections de contests.
- `~/bb-work/knowdit/flash_proxy.py` — proxy LLM local (127.0.0.1:8799), voir Pièges.
- `~/bb-work/knowdit/restore_target.py` — reconstruit l'arbre d'une cible depuis un paquet Sourcify aplati (choix du `src`, remappings, symlink forge-std).
- `~/bb-work/knowdit/targets/<slug>_r/` — cibles restaurées ; chacune a son `knowdit.sqlite3` de projet (specs, reflections, valid_finding).
- `~/bb-work/knowdit/scan-<slug>/`, `autoloop_<slug>.log`, `RESULTAT_NUIT.md`, `poc-norekt/`.

## Commandes

```bash
cd ~/bb-work/knowdit
export OPENAI_API_URL="http://127.0.0.1:8799/v1" OPENAI_API_MODEL="deepseek-v4-flash" \
       OPENAI_API_KEY="proxy" OPENAI_BILLING_CAP=1000

# 1) apprendre des contests (extraction → merge → commit)
~/.local/bin/knowdit learn --database-url "sqlite:///home/f/bb-work/knowdit/knowdit.db?mode=rwc" \
  c4 --c4-dir out_train --c4-ids "$(cat ids_small6.txt)" --concurrency 4 --merge-concurrency 4

# 2) lier les findings orphelins (une fois, plutôt en deepseek-v4-pro)
~/.local/bin/knowdit learn --database-url ... link --until-all-linked

# 3) autoloop sur une cible (static call-graph → extract-semantics → map-semantics → gen-specs → fuzz → reflect)
~/.local/bin/knowdit workflow autoloop \
  --project <slug>:/home/f/bb-work/knowdit/targets/<slug>_r \
  --database-url "sqlite:///home/f/bb-work/knowdit/knowdit.db?mode=rwc" \
  -o /home/f/bb-work/knowdit/scan-<slug> -b /home/f/.local/bin/forge -i \
  --force-allow-partial-historical --forge-test-runs 500 --forge-coverage-runs 200 \
  --max-cycles 2 --gen-specs-max-links 4 --fuzz-max-specs 4 --map-concurrency 2 \
  [--gen-specs-min-strength medium]
```

- `-i` = `--via-ir` ; `--gen-specs-min-strength medium` est **souvent nécessaire** (défaut high → 0 spec).
- Autres commandes : `workflow review-findings`, `workflow streamloop`, `workflow learn`, `agentic {extract-semantics,profile,map-semantics,gen-specs,fuzz,reflect,regen}`, `db copy`, `init-db`.

## Pièges (importants)
- **Fenêtre du modèle** : llmy ne connaît pas `deepseek-v4.1-flash-1214` (fenêtre 0) → chunks de 2 000 tokens → ~40 min/contest. `flash_proxy.py` (FastAPI sur 8799, `requests.post` en `asyncio.to_thread`) présente le modèle sous le nom `deepseek-v4-flash` (registre : 655k) et réécrit `model` en `deepseek-v4.1-flash-1214` (+ clamp max_tokens 32768) → 1 chunk par contest, 2-10 min/contest, 80-98 % de cache.
- **Merge lent** : défaut merge-concurrency 1 → 78 min/contest pour commit ; mettre `--concurrency 4 --merge-concurrency 4`.
- **`learn link`** en flash : `finding_link_status` bloque → faire en `deepseek-v4-pro` (0,14 $) ou via `--link-concurrency 2 --until-all-linked`.
- **Restore Sourcify** : sources avec chemins absolus `/Users/...` → `restore_target.py` échoue (PermissionError) ; `lib/forge-std` doit pointer sur `/home/f/bb-work/harness/lib/forge-std` (piège : `harness/lib`).
- **Build** : `Stack too deep` → `via_ir = true` en fin de `foundry.toml` ; `clz` Osaka-only → `evm_version = "osaka"`.
- **Grader non dédupliqué** : plusieurs specs → même bug (fynd 5×, alcor 4×). Compter en *bugs distincts*.
- **« init front-run » = faux positif classique** (initialiseur public sur proxy) : vérifier on-chain que le proxy est déjà initialisé avant de crier High.
- **Share inflation** : un bug de premier déposant ne rapporte que si un dépôt arrive → vérifier l'historique on-chain du pool (events Provide).

## Résultats (nuit 26→27 déc. 2026)
- 16 cibles autoloop ; 1 seul finding exploitable : **norekt `provide(0)`** → PoC fork +18,5 WETH (36,26 en amplifiant) mais victime ultérieure requise → voir [[2026-12-27 — Knowdit chasseur + PoC norekt]].
- 4 « High » = faux positifs (init front-run déjà initialisé) ; le reste Medium/Low = grief/DoS/rôles.
