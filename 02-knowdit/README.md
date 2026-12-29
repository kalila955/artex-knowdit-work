# 02 — Knowdit (chasseur de bugs Solidity)

## Ce que c'est

`~/.local/bin/knowdit` (v2.0.1, binaire local **non inclus** dans ce dépôt) : un graphe de connaissance (KG) qui apprend des contests Code4rena + des hacks DeFiHackLabs, puis lance un **autoloop** sur du code Solidity live :

```
static call-graph → extract-semantics → map-semantics → gen-specs → fuzz (Foundry) → reflect → valid_finding
                                                                                          ↓
                                                                              review-findings --scope-file
```

Le KG global `~/bb-work/knowdit/knowdit.db` est une base SQLite (project, semantic_node, audit_finding, semantic_finding_link, finding_link_status, merge_status…). État 27/12 : 27 contests, 341 sémantiques, 502 findings, 1 404 liens.
Version « money-only » : `knowdit_money.db` = 196 findings MONEY / 240 sémantiques / 566 liens + 208 hacks DeFiHackLabs 2025-26 importés = **404 findings / 448 sémantiques / 774 liens**.

## Le standard (pourquoi)

Le seul critère qui compte est dans [`docs/STANDARD_MONEY_LIVE.md`](docs/STANDARD_MONEY_LIVE.md) et [`docs/REGLE_CRITERE.md`](docs/REGLE_CRITERE.md) :

- **LIVE TAKEABLE MONEY ONLY** : profit net en $ pour un **attaquant non privilégié** sur l'**état live au bloc du fork**.
- Capital illimité (flash loans, multi-tx) → **jamais** un motif de KILL.
- `PRIVILEGE ESCALATION IS IN SCOPE` : obtenir un rôle par un bug = valide.
- Pas de DoS/griefing/event/typo/gas/dust ; pas de « admin pourrait faire X » ; pas de précondition hypothétique/future ; **pas de précondition fabriquée par le harness** (`vm.deal`, `vm.store`, mock d'un actif absent) ; la vuln doit vivre dans le **code du projet** (pas dans un contrat auxiliaire).

L'autoloop **ne lit pas** le standard : il faut lancer `workflow review-findings --scope-file STANDARD_MONEY_LIVE.md` après chaque run (ou passer par `postrun.sh`).

## Pipeline et commandes

```bash
cd ~/bb-work/knowdit
export OPENAI_API_URL="http://127.0.0.1:8799/v1" OPENAI_API_MODEL="deepseek-v4-flash" \
       OPENAI_API_KEY="proxy" OPENAI_BILLING_CAP=1000

# 0) proxy LLM local : corrige la fenêtre de contexte inconnue de deepseek-v4.1-flash-1214
PORT=8799 python3 flash_proxy.py > flash_proxy.stdout 2>&1 &

# 1) apprendre des contests Code4rena (extraction → merge → commit)
knowdit learn --database-url "sqlite:///home/f/bb-work/knowdit/knowdit.db?mode=rwc" \
  c4 --c4-dir out_train --c4-ids "$(cat ids_small6.txt)" --concurrency 4 --merge-concurrency 4

# 2) lier les findings orphelins (plutôt en deepseek-v4-pro)
knowdit learn --database-url "sqlite:///home/f/bb-work/knowdit/knowdit.db?mode=rwc" link --until-all-linked

# 3) autoloop sur une cible (lancé de préférence via safe_wave.sh pour les garde-fous RAM)
knowdit workflow autoloop \
  --project <slug>:/home/f/bb-work/knowdit/targets/<slug> \
  --database-url "sqlite:///home/f/bb-work/knowdit/knowdit_money.db?mode=rwc" \
  -o /home/f/bb-work/knowdit/scan-<slug> -b /home/f/.local/bin/forge -i \
  --force-allow-partial-historical --forge-test-runs 50 --forge-coverage-runs 20 \
  --max-cycles 2 --gen-specs-max-links 8 --fuzz-max-specs 1 --map-concurrency 2 \
  --gen-specs-min-strength medium

# 4) review money-only
knowdit workflow review-findings --project <slug>:targets/<slug> \
  --output-folder scan-<slug> --scope-file STANDARD_MONEY_LIVE.md

# 5) triage on-chain (LIVE / KILL / UNSURE)
python3 triage.py --slugs slug1,slug2 --rounds 2 --workers 3

# 6) pont vers le prouveur (refuse un KILL)
python3 to_hunt.py --slug <slug> --id T1
```

> Les chemins `/home/f/...` sont ceux de la machine d'origine : à adapter.

Astuce : lancer une vague bornée avec [`scripts/safe_wave.sh`](scripts/safe_wave.sh) (2 jobs max, cgroups 4G, CPU 200%, flock, `MemAvailable ≥ 3 Go`, `--forge-mem-cap-gb 3`).
Puis [`scripts/postrun.sh`](scripts/postrun.sh) pour `spec_triage.py` → `spec_prune.py` → `catchup.sh` → review.
Ou la boucle de nuit [`scripts/night_loop2.sh`](scripts/night_loop2.sh) (file `night_queue.txt`, lots de 2, post-mortem, détection jackpot **finding_review High/Medium in-scope**).

## Pièges importants (leçons apprises)

- **Fenêtre du modèle** : llmy ne connaît pas `deepseek-v4.1-flash-1214` → fenêtre 0 → chunks de 2 000 tokens → ~40 min/contest. `flash_proxy.py` (FastAPI 8799) présente `deepseek-v4-flash` (registre 655k) et réécrit `model` → 1 chunk/contest, 2-10 min, 80-98 % de cache.
- **Merge lent** : défaut `merge-concurrency 1` → 78 min/contest ; mettre `--concurrency 4 --merge-concurrency 4`.
- **`learn link`** en flash : `finding_link_status` bloque → faire en `deepseek-v4-pro` (0,14 $) ou `--link-concurrency 2 --until-all-linked`.
- **Restore Sourcify** : chemins absolus `/Users/...` → `restore_target.py` échoue (PermissionError) ; `lib/forge-std` doit pointer sur `~/bb-work/harness/lib/forge-std`.
- **Build** : `Stack too deep` → `via_ir = true` en fin de `foundry.toml` ; `clz` Osaka-only → `evm_version = "osaka"`.
- **Grader non dédupliqué** : plusieurs specs → même bug (fynd 5×, alcor 4×). Compter en **bugs distincts**.
- **« Init front-run » = faux positif classique** : vérifier on-chain que le proxy est déjà initialisé avant de crier High.
- **Share inflation** : un bug de premier déposant ne rapporte que si un dépôt arrive → vérifier l'historique on-chain (events `Provide`) avant de promettre un profit.
- **`--fuzz-max-specs 1` × 2 cycles** = 2 specs testées sur 19 (17 hypothèses jamais fuzzées) → trier les specs (`spec_triage.py` : garde `money` + `privesc`, jette `priv`/`grief`/`dup`/`other`) avant de fuzzer, et `--fuzz-max-specs 0` pour le catchup (fuzz illimité seulement sur les specs retenues).
- **Leçon RPC** : 35/146 UNSURE = 24 %, presque tous dus à des `eth_call` en erreur (429/revert/timeout) → pools RPC plus larges + retry/backoff + pin au bloc exact + cache.

## Améliorations du pipeline (détail dans `05-improvements/IMPROVEMENTS.md`)

- `spec_triage.py` : chunks de 10 + 4 retries + `max_tokens=32768` (fix JSONDecodeError).
- `night_loop2.sh` : jackpot seulement sur `finding_review` High/Medium in-scope.
- `spec_prune.py` : **protège** toute spec portant un `valid_finding` (jamais supprimée, ajoutée de force au keep + archive `rescued_valid_findings_*`).
- `catchup.sh` : détecte `harness_run.violated=1` sans `reflection` → relance `reflect` (max 2) ; `PRAGMA wal_checkpoint(TRUNCATE)` avant review ; log des `valid_finding` non revus.
- `postrun.sh` : lance `review-findings` même si `keep` vide (s'il reste des `valid_finding` sans review).
- `safe_wave.sh` : 2 jobs max, cgroups 4G/1G/200%, flock, check mémoire, flags 50/20/1, `FORGE_MEM_CAP_GB=3`, `GEN_LINKS=8`, `MAP_BATCH_SIZE=64`.
- `triage.py` / `to_hunt.py` : triage on-chain (panneau, verdicts, dédup par cause racine) + pont vers `prove.py`.
- KG money-only : classification des 996 findings, `knowdit_money.db`, import des 208 hacks DHL 2025-26.
- Recommandations : compléter les sources (contrôleurs/oracles/stratégies), pré-triage on-chain auto (initializer/rôles/mocks), harness fork-first, ciblage (holdings du contrat cible > TVL répartie, protocoles récents/peu audités, éviter les blue-chips et les paquets sans source).

## Documents de référence

- [`docs/STANDARD_MONEY_LIVE.md`](docs/STANDARD_MONEY_LIVE.md) — le standard engagement (autorité)
- [`docs/REGLE_CRITERE.md`](docs/REGLE_CRITERE.md) — la règle de critère de l'utilisateur
- [`docs/PIPELINE_OPTIM.md`](docs/PIPELINE_OPTIM.md) — constat + 7 optimisations
- [`docs/BILAN_NUIT_28.md`](docs/BILAN_NUIT_28.md) — bilan de la nuit du 28 (146 findings, 0 LIVE)
- [`docs/RESOLUTIONS_UNSURE.md`](docs/RESOLUTIONS_UNSURE.md) — tous les UNSURE tranchés avec preuves on-chain
- [`docs/RESULTAT_NUIT.md`](docs/RESULTAT_NUIT.md) — nuit 26→27 (norekt, leçons)
- [`docs/RUNBOOK_NIGHT.md`](docs/RUNBOOK_NIGHT.md) — runbook de nuit
- [`docs/RESULTATS_VAGUE3.md`](docs/RESULTATS_VAGUE3.md) — rapport de la vague 3 (brut, 90 Ko)
- [`docs/NUIT_28_LOG.md`](docs/NUIT_28_LOG.md) — log de la nuit du 28

## PoC fork (dans ce dépôt)

- [`poc/norekt/`](poc/norekt/) — `ProvideZero.t.sol` : share inflation `provide(0)` (Arbitrum fork 536954561), 18,5 / 36,26 WETH — **latent** (pool vide). README incluse.
- [`poc/atomicqueue/`](poc/atomicqueue/) — 3 tests fork (AtomicQueueLive, LiquidUSDPoC, SETHFIPoC) : tentatives de drain via la queue ether.fi. Ils **revert** (hook / EOA / 7702), c'est la preuve de la mitigation.
- Pour rejouer : chaque dossier a son `foundry.toml` ; recréer `lib/forge-std` (symlink vers `~/bb-work/harness/lib/forge-std`) et lancer `forge test -vv`. Les tests norekt/AtomicQueue font un `vm.createSelectFork` sur un RPC public.

## Scripts inclus

`safe_wave.sh`, `night_loop.sh`, `night_loop2.sh`, `postrun.sh`, `catchup.sh`, `triage.py`, `spec_triage.py`, `spec_prune.py`, `to_hunt.py`, `classify_findings.py`, `restore_target.py`, `make_target_from_candidate.py`, `set_mission_profile.py`, `build_dataset.py`, `build_dataset_all.py`, `build_money_db.py`, `import_dhl_kg.py`, `rewrite_dhl_semantics.py`, `postmortem.py`, `flash_proxy.py`, `wave1_live.sh`, `wave1b_live.sh`, `wave2_live.sh`, `wave3_small.sh`, `night_queue.txt`.

> Non inclus : le binaire `knowdit`, les bases SQLite, les logs, les dossiers `scan-*` et `targets/` (trop lourds, ~2,7 Go), les fichiers `.env`/secrets.
