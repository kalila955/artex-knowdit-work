# 05 — Améliorations (pourquoi / comment)

Log des bugs corrigés et des garde-fous ajoutés au cours des nuits du 27 au 30 décembre 2026. Chaque entrée : **symptôme → cause → fix → pourquoi ça compte**.

## A. Knowdit — pipeline de chasse

### A1. `spec_triage.py` plantait (JSONDecodeError)

- **Symptôme** : le triage d'une cible (eth-strategy) a crashé ; `keep` vide → fuzz sauté à tort.
- **Cause** : réponse LLM trop longue / JSON tronqué sur un gros lot de specs.
- **Fix** : découpage en **chunks de 10**, **4 retries**, `max_tokens=32768`.
- **Pourquoi** : un triage raté ne doit pas faire perdre une cible silencieusement.

### A2. Détecteur « JACKPOT » trop large (`night_loop.sh` → `night_loop2.sh`)

- **Symptôme** : notes « JACKPOT » parasites pour steer/eth/index/stargate/thedeep/origin alors que les findings étaient out-of-scope.
- **Cause** : le détecteur regardait n'importe quel `valid_finding`.
- **Fix** : `night_loop2.sh` déclenche uniquement sur `finding_review` **High/Medium in-scope** (le vrai étage review money-only).
- **Pourquoi** : ne pas crier au loup ; le jackpot = finding revu in-scope, pas un `valid_finding` brut.

### A3. `spec_prune.py` supprimait des `valid_finding`

- **Symptôme** : 7 findings perdus en une nuit (steer, harmonix, bifi, etc.). Le prune supprimait les specs non gardées **et** leurs reflections/valid_finding.
- **Cause** : le triage classe parfois en `dup`/`other`/`grief` des specs qui avaient déjà produit un ValidFinding.
- **Fix** :
  - toute spec portant un `valid_finding` est **ajoutée de force au keep** (`PROTECT:`, log) ;
  - archive dans `rescued_valid_findings_<slug>_<ts>.json` ;
  - testé sur une copie DB steer (spec 12 protégée).
- **Pourquoi** : ne jamais détruire un finding sous prétexte de nettoyage.

### A4. Perte `reflect → review` (DB/WAL non élucidée)

- **Symptôme** : `INSERT INTO reflection ... RETURNING` réussit dans le log (`rows_returned=1`) mais la ligne n'existe pas dans la DB vue par `review-findings` ; `sqlite_sequence` n'a même pas alloué l'id (harmonix 0/12 reflections, steer 1/6, bifi 2/4).
- **Fix (défensif)** :
  - `catchup.sh` : après `reflect`, compte les `harness_run.violated=1` sans `reflection` → `WARN` + relance `agentic reflect` (max 2) + `ALERTE` si reste ;
  - `PRAGMA wal_checkpoint(TRUNCATE)` avant la review ;
  - log `unreviewed valid_finding apres review`.
- **Pourquoi** : même si la cause SQLite/WAL n'est pas totalement comprise, on détecte et on rattrape la perte.

### A5. `postrun.sh` sautait la review quand `keep` était vide

- **Symptôme** : index-coop / thedeep avaient des `valid_finding` sans review alors que `keep` était vide (triage non-money).
- **Fix** : même si `keep` est vide, lancer `workflow review-findings` s'il reste des `valid_finding` sans `finding_review`.
- **Pourquoi** : le triage des specs et la review des findings sont deux étages différents.

### A6. `safe_wave.sh` — anti-OOM (machine 14 Go RAM / 4 Go swap)

- **Symptôme** : OOM global à 08:47 le 28 (forge 11 Go dans le cgroup `knowdit-forge-…` créé par knowdit, cap par défaut **12 GiB**), la machine est restée debout mais c'est passé près.
- **Fix** :
  - max **2 jobs** en parallèle (`MAX_PARALLEL=2`, borné dur) ;
  - `systemd-run --user --scope` : `MemoryMax=4G`, `MemorySwapMax=1G`, `CPUQuota=200%` par job ;
  - **`--forge-mem-cap-gb 3`** (le cap forge est dans son propre cgroup `app.slice/knowdit-forge-…`) ;
  - `flock` anti-doublon par cible ;
  - attente `MemAvailable ≥ 3 Go` avant chaque lancement ;
  - flags par défaut : `FORGE_RUNS=50`, `COVERAGE_RUNS=20`, `FUZZ_SPECS=1`, `MAX_CYCLES=2`, `GEN_LINKS=8`, `MAP_BATCH_SIZE=64` ;
  - `systemd-run` pour les relances longues (pas de `setsid nohup` en masse).
- **Pourquoi** : un OOM global gèle le PC et force un reboot. Voir [`../06-safety/AGENTS-machine.md`](../06-safety/AGENTS-machine.md).

### A7. Triages et sources

- **RPC** : 35/146 UNSURE (24 %) presque tous dus à des `eth_call` en erreur (429/revert/timeout) → pools RPC plus larges + retry/backoff + pin au bloc exact + cache.
- **Complétude des sources** : les paquets Sourcify ne contenaient que les « targets » ; les **contrôleurs/stratégies/oracles** encadrant les hooks n'étaient pas scannés (ex. LidoLend : 66 Ko de contrôleur absent → l'autoloop n'a jamais vu `_handleSettle`, `hasBadDebt`). Action : crawler les références on-chain (`marketController`, `oracle`, `irm`, `beacon`, `implementation`) → vérifier via Sourcify → ajouter au projet (fait à la main pour `targets/lido-lend-ctl`).
- **Pré-triage on-chain** (recommandé) : `initialize` → lire `owner()`, slot EIP-1967, `initialized` (tue ~15 findings/nuit) ; extraire les gardes `onlyOwner/onlyRole/checkRole` du call path ; rejeter les tokens mocks.
- **Fork-first** : générer les specs contre le fork (adresses/soldes/rôles réels) plutôt que redéployer un projet mocké ; à défaut, exiger un transfert de valeur net vers un caller non privilégié.
- **Ciblage** : privilégier les cibles dont le contrat audité **détient** les fonds (holdings_usd), récents/peu audités/petite surface ; éviter les blue-chips ultra-audités (Aave/Morpho/Euler/Gearbox/Dolomite) et les paquets sans source protocole ou incohérents (zoo OZ 4/5, dolomite AST 0.5, ripe Vyper…).

### A8. KG money-only

- `classify_findings.py` : 996 findings historiques classés par LLM → **196 MONEY (~20 %)**.
- `knowdit_money.db` : 196 findings / 240 sémantiques / 566 liens.
- `import_dhl_kg.py` : **208 hacks DeFiHackLabs 2025-26 (usd>0)** importés → **404 findings / 448 sémantiques / 774 liens**.
- **Pourquoi** : le mapping est plus léger (strata-markets : 9 cibles vs 65 sémantiques hist. au lieu de ~220-450) et le KG ne contient que ce qui rapporte de l'argent.

### A9. Divers

- `flash_proxy.py` : fenêtre de contexte inconnue de `deepseek-v4.1-flash-1214` → chunks 2 000 tokens / 40 min ; proxy local qui présente `deepseek-v4-flash` (655k) → 1 chunk/contest, 2-10 min, 80-98 % cache.
- `restore_target.py` : paquets Sourcify aplatis → arborescence + remappings ; `via_ir = true` pour Stack too deep ; `evm_version = "osaka"` pour `clz`.
- `to_hunt.py` : pont triage → `prove.py` (refuse un KILL).
- Ne pas `pkill -f <motif>` dont le motif est dans sa propre commande (le shell se tue).

## B. ARTEX — image worker

- **Symptôme** : `nuclei: command not found` dans le sandbox → intent en `ask_operator` → tâche en pause ; wordlists sans mots de passe (~400 essais).
- **Cause** : le Bash tourne dans l'image `artex-worker`, pas dans l'image panel ; le worker n'avait que ffuf + nmap-wrapper.
- **Fix** :
  - `Dockerfile.worker` : scanners pinnés + SHA256, nuclei-templates bakés, bbot 3.1.0 (venv py3.11 + lock dédié), credlists SecLists pinnées, apt RE/comptes, kubectl/trivy/kube-bench, Node/Playwright/Chromium, check ELF arch étendu, ENV ;
  - `scripts/worker-preflight.sh` (47 checks, exit 1 + `MISS`), `scripts/rebuild-local-images.sh`, `scripts/enable-egress-guard.sh` ;
  - `requirements-bbot-py311.lock` + hashes cp311 dans `requirements-bbot-meteorjson.lock`.
- **Pourquoi** : sans parité sandbox, l'agent ne peut pas exécuter les skills documentés et reste bloqué en ask_operator.
- **Validation** : preflight sur l'image `ghcr.io/baarai/artex-worker:0.7.2` en read-only uid 10001 → **rc=0, 47 ok, 0 MISS** (nuclei 13 899 templates, bbot dry-run OK).
- **Reste** : rebuild panel + runner depuis HEAD, activer egress-guard, bench.

## C. Méthode / hygiène

- **Toujours** vérifier l'état on-chain avant de crier High : `owner()`, slots proxy, `paused()`, balances/holdings réels.
- **Toujours** distinguer `valid_finding` (brut, non fiable) de `finding_review` in-scope (revu sous standard).
- **Toujours** compter en bugs distincts (dédup par cause racine), pas en specs.
- **Toujours** séparer : latent (précondition absente) / non déployé / sans victime / mitigé / réfuté.
- **Jamais** broadcaster un PoC ; fork + bloc épinglé uniquement.
