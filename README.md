# ARTEX × Knowdit — notre travail en cours (décembre 2026)

> Dépôt de partage pour un ami. Objectif : montrer **ce qu'on utilise en ce moment**, **ce qu'on a observé**, **les findings**, **les améliorations** et **pourquoi / comment** on travaille.
> Tout ce qui est ici est du travail **white-hat** : PoC sur fork uniquement, jamais broadcast, pas de clé privée, pas de secret.

---

## 1. En une phrase

On cherche des **vulnérabilités Solidity qui rapportent de l'argent réel sur l'état live** (pas des rapports théoriques), pendant qu'ARTEX sert de bras armé pour le **pentest web/réseau autonome**. Deux outils, un même objectif : **un finding = preuve on-chain + chemin non privilégié + gain net**.

État au **30/12/2026** : `~300 findings` triés/revus sur une quarantaine de cibles → **0 LIVE prenable à ce jour**, mais plusieurs bugs réels **latents** documentés, un cas **live mitigé** (ether.fi AtomicQueue) et beaucoup de leçons de pipeline.

---

## 2. Les deux outils

### 2.1 ARTEX — l'agent de pentest autonome

- **Quoi** : ARTEX, agent de pentest autonome auto-hébergé, model-agnostic, « evidence-backed findings ». Dépôt de base : `github.com/BaaRai/ARTEX` (AGPL-3.0, commit de base `e5907c0`).
- **Ce qu'on en fait** : on le fait tourner en Docker (panel + runner + worker + egress-proxy) sur une cible web réelle (test `lecarmarket77.fr`), avec sandbox worker et garde-fou egress.
- **Notre travail** : le run était bloqué parce que l'image **worker** n'avait ni `nuclei`, ni `bbot`, ni listes de mots de passe, ni outils k8s/browser/RE. On a complété `Dockerfile.worker`, ajouté 3 scripts (`worker-preflight.sh`, `rebuild-local-images.sh`, `enable-egress-guard.sh`) et un lock bbot Python 3.11. Preflight validé **47/47** dans l'image worker.
- **Détail** : voir [`01-artex/README.md`](01-artex/README.md).

### 2.2 Knowdit — le chasseur de bugs Solidity

- **Quoi** : CLI locale `~/.local/bin/knowdit` (v2.0.1) — graphe de connaissance (KG) construit depuis les contests Code4rena + hacks DeFiHackLabs, puis **autoloop** : extraction de sémantiques → mapping → génération de specs → harness Foundry → fuzz → reflect → `valid_finding` → `review-findings` sous standard « money-only ».
- **Ce qu'on a construit autour** : le standard `STANDARD_MONEY_LIVE.md`, le triage on-chain `triage.py` (LIVE/KILL/UNSURE), le pont `to_hunt.py`, les scripts de nuit `safe_wave.sh` / `night_loop2.sh` / `catchup.sh` / `postrun.sh` / `spec_prune.py` / `spec_triage.py`, le KG filtré `knowdit_money.db` (196 findings MONEY + 208 hacks DHL 2025-26).
- **Détail** : voir [`02-knowdit/README.md`](02-knowdit/README.md).

---

## 3. La méthode (why / how)

### 3.1 Le funnel

```
cible live (TVL + holdings réels)
  → restauration des sources + contrôleurs/oracles (Sourcify / on-chain)
  → autoloop Knowdit (specs → harness → fuzz → reflect)
  → triage on-chain (triage.py : LIVE / KILL / UNSURE au bloc du paquet)
  → review money-only (STANDARD_MONEY_LIVE.md)
  → preuve fork Foundry (prove.py / PoC manuel)
  → verdict : LIVE prenable, latent, ou tué
```

### 3.2 Le standard « money-only » (pourquoi)

Ce qui compte **uniquement** : un chemin qui finit en **profit net en $ pour un attaquant non privilégié sur l'état on-chain au bloc du fork**, et que **nous pourrions prendre si on voulait** (on ne le fait pas).

- **Le capital n'est pas un critère** : flash loans, fonds propres, plusieurs tx → autorisés. Ne jamais rejeter « parce qu'il faut des fonds ».
- **In-scope** : escalade de privilèges (obtenir un rôle par un bug), vol de fonds, manipulation de prix/oracle, partage de shares, etc.
- **Out-of-scope / KILL** :
  - pas de transfert de valeur net à l'attaquant (DoS, griefing, event manquant, admin parameter, typo, gas) ;
  - rôle privilégié sans chemin public pour l'obtenir ;
  - dust (< ~0,2 $, 10× gas) ;
  - précondition **non vraie au bloc du fork** (latent, oracle qui « deviendra » stale, admin qui « pourrait » faire X) ;
  - état fabriqué par le harness (`vm.deal`/`vm.store`/mock d'un actif que la cible ne détient pas) — **PoC theatre = hors scope**.

> Règle de l'utilisateur (28/12) : *« On s'en fout que ça coûte du capital. L'important est qu'il y a un bénéfice et qu'il est prenable par nous si on voulait. »* → voir [`02-knowdit/docs/REGLE_CRITERE.md`](02-knowdit/docs/REGLE_CRITERE.md).

La règle d'or complète est dans [`02-knowdit/docs/STANDARD_MONEY_LIVE.md`](02-knowdit/docs/STANDARD_MONEY_LIVE.md).

---

## 4. Ce qu'on a observé (résumé honnête)

### 4.1 Chiffres clés

| Moment | Ce qui a été trié | Résultat |
|---|---|---|
| Vague 1 (27/12) | 30 findings distincts (8 cibles) | 19 KILL, 11 UNSURE → 0 LIVE |
| Nuit 28/12 | 146 findings (38 slugs) | 111 KILL, 35 UNSURE → **tous tranchés manuellement → 0 LIVE** |
| Nuit 29/12 (boucle auto 20 cibles) | ~20 cibles | **1 seul in-scope Medium** (wildcat), latent ; 7 findings perdus puis re-checkés → 0 LIVE |
| 30/12 (re-vérif) | ~300 findings cumulés | **0 live-takeable** ; 2 latents (wildcat, monolith) |

### 4.2 Pourquoi l'IA produit autant de faux positifs

Sur les 146 findings triés de la nuit du 28, les KILL ressemblent à :

- **~40 %** : chemins réservés à un rôle (`onlyOwner`, `OPERATOR`, `TRADER_ROLE`, timelock) — le harness peut appeler n'importe qui, le live non.
- **~20 %** : l'état on-chain **contredit** la précondition (proxy déjà initialisé, `paused`, `emergencyStop`, slot rempli).
- **~20 %** : **aucun gain** pour l'attaquant (DoS, griefing, lecture seule, perte pour l'utilisateur lui-même, dilution vers le manager).
- **~15 %** : tokens/comportements **fictifs** (fee-on-transfer, token qui retourne `false`, réponse RPC inexistante) : mocks du harness, pas la réalité.
- **~5 %** : préconditions non déclenchables (opérateur, liquidation, etc.).

**Les 4 « High » de la première nuit** étaient tous la même classe : `initialize()` public sur proxy → **vérifiés on-chain : proxy déjà initialisé**. Leçon : un getter (`owner()`, slots EIP-1967) tue la classe en 1 requête.

**Les doublons** : le grader Knowdit ne déduplique pas entre specs (fynd 5×, alcor 4×…). Compter en **bugs distincts**.

### 4.3 Findings réels (mais pas prenables aujourd'hui)

| # | Cible | Sévérité | Statut | En bref |
|---|---|---|---|---|
| 1 | **ether.fi AtomicQueue** (`0xD458…ee07`, mainnet) | High (logique live) | **Live mais mitigé, non prenable** | `solve()` n'authentifie pas `solver`. Les hooks `operatorDenyList` bloquent les vaults sauf **liquidUSD** : 132 holders / ~84 267 liquidUSD ≈ **100 k$** → mais `finishSolve` obligatoire, aucun holder avec code l'acceptant (109 EOA, 23 comptes 7702 revert). À signaler à ether.fi (liquidUSD sans hook). |
| 2 | **norekt / SharwaFinance** (Arbitrum) | Medium | **Latent** (PoC fork PASS) | `provide(0)` minta 1e18 shares si pool vide. 18,5 WETH avec 1 appel / 36,26 WETH avec 49 appels sur un dépôt victime de 37 WETH. Mais pool WETH vide depuis 172 j (TVL 452 USDC) → ticket gratuit en attente d'un premier déposant. |
| 3 | **wildcat-protocol** (mainnet, ~6-7 M$ TVL) | Medium **in-scope** | **Latent** | `_executeWithdrawal` paie tout le batch à un ratio unique : un early queuer est surpayé si un 2ᵉ burn rejoint le batch à un autre scale factor. Vérifié 30/12 : batches pending uniformes/expirés, pas de holder sanctionné (`nukeFromOrbit` revert `BadLaunchCode`), aucun 2ᵉ burn exploitable. |
| 4 | **monolith-market** (mainnet, 8,7 M$) | Medium **in-scope** | **Latent** | « Stale-oracle unwind » : liquidation d'emprunteurs sains à un prix décroissant fabriqué. Au 30/12 les feeds sont frais vs `stalenessThreshold` ; seuls 2 Lenders à seuil 1 an (~50 j) pourraient devenir stale dans ~10,5 mois. |
| 5 | **cork-v1** | High | **Non déployé** | `ProtectedUnit` : mint/burn asymétrique avec `raDustThreshold` en décimales natives. Live : `CorkConfig.protectedUnitFactory()=0x0` et `paused()=true` → aucun contrat déployé. |
| 6 | **uncx-network-v3** | Medium | **Pas de victime** | Excédent laissé dans le locker V2 → `lock()` le convertit en position full-range + envoie le reste à `dustRecipient`. Live : 85 locks, 87 tokens vérifiés → `balanceOf(V2)=0` partout. |
| 7 | **steer-protocol** | High / Medium | **Pas de vault concerné** | Les implémentations auditées (bare vaults) sont déployées, mais les **716 vaults** du registry sont tous MultiPosition → 0 vault bare. |
| 8 | **harmonix-finance** | High | **Jamais déployé** | Replay ERC721/BurnRegistry : aucune création ERC721/BurnRegistry sur Arbitrum/mainnet (58+18 créations du deployer passées au crible). |
| 9 | **lido-lend** | Medium | **Précondition absente** | Settle sans write-off : il faut un borrower en bad debt. Live : 9 borrowers tous sains (LTV max 0,9677 < LLTV 0,98), `hasBadDebt()=false`. |
| 10 | **bifi** | High (réfuté) | **Faux positif** | `handlerViewProxy` : pas de `setAmount` dans le TokenHandler réel, pas de collision, `eth_call` revert ; `rewardPerBlock=0` sur BFCModel. |

Détails, preuves et liens : [`04-findings/FINDINGS.md`](04-findings/FINDINGS.md), [`04-findings/ATOMICQUEUE_FINDING.md`](04-findings/ATOMICQUEUE_FINDING.md), [`02-knowdit/docs/RESOLUTIONS_UNSURE.md`](02-knowdit/docs/RESOLUTIONS_UNSURE.md), et les PoC dans [`02-knowdit/poc/`](02-knowdit/poc/).

### 4.4 Pistes live vérifiées sans succès (28/12)

- **SquidMulticall** (`run()` permissionless) : scan exhaustif des `Approval` (spender) mainnet/OP/Base/Polygon/Avalanche/Arbitrum → **0 pullable** ; BSC non scanné (RPC bloqués).
- **SquidRouterModule** (`expressExecuteWithToken` public) : 322 grants mainnet → 66 Safe module activé → 33 Safe avec permission SWAP → **tous vides** ; Base 335 grants → 0 fonds.
- **Argent** : replay signatures 2020 → wallets déjà drainés.

### 4.5 Ce qu'on n'a pas trouvé

**Aucun PoC fork rentable sur des fonds déjà présents** à ce jour. Les bugs réels sont soit non déployés, soit sans victime, soit latents (précondition future), soit mitigés. C'est le résultat honnête à la date du 30/12/2026.

---

## 5. Améliorations (le pourquoi / comment)

### 5.1 Knowdit — pipeline

- **`spec_triage.py`** : crash JSON → chunks de 10, 4 retries, `max_tokens=32768`. Sans ça, un triage qui échoue = `keep` vide = fuzz sauté à tort.
- **`night_loop2.sh`** : le détecteur « jackpot » déclenchait sur n'importe quel `valid_finding` (même hors-scope) → notes parasites. Corrigé : déclenche seulement sur `finding_review` **High/Medium in-scope**.
- **`spec_prune.py`** : il supprimait des specs non gardées qui portaient déjà un `valid_finding` (perte de 7 findings en une nuit). Corrigé : **ne supprime jamais** une spec avec `valid_finding` (ajout de force au `keep`, log `PROTECT:`, archive `rescued_valid_findings_<slug>_<ts>.json`).
- **`catchup.sh`** : après `reflect`, compte les `harness_run.violated=1` sans `reflection` → `WARN` + relance `agentic reflect` (max 2) + `ALERTE` si reste ; `PRAGMA wal_checkpoint(TRUNCATE)` avant la review ; log `unreviewed valid_finding apres review`.
- **`postrun.sh`** : même si `keep` est vide, lance `workflow review-findings` s'il reste des `valid_finding` sans review.
- **`safe_wave.sh`** : 2 jobs max, `systemd-run --user --scope` (4G RAM + 1G swap + CPU 200%), flock anti-doublon, attente `MemAvailable ≥ 3 Go`, flags 50/20/1, `GEN_LINKS=8`, `MAP_BATCH_SIZE=64`, et surtout **`--forge-mem-cap-gb 3`** (sinon knowdit crée un cgroup forge à **12 GiB** → OOM global ; vu à 08:47 le 28).
- **Triage** : pools RPC plus larges + retry/backoff + pin au bloc exact + cache ; relance forcée des UNSURE ; panneau on-chain (code, solde natif, holdings USD, slots EIP-1967, `owner()`, `implementation()`).
- **Complétude des sources** : les paquets Sourcify ne contenaient que les « targets » ; les **contrôleurs/stratégies/oracles** qui encadrent les hooks n'étaient pas scannés (ex. LidoLend : 66 Ko de contrôleur absent). Ajoutés à la main pour `lido-lend-ctl`.
- **KG money-only** : `classify_findings.py` a classé 996 findings → **196 MONEY (~20 %)** ; `knowdit_money.db` = 196 findings / 240 sémantiques / 566 liens ; import de **208 hacks DeFiHackLabs 2025-26** → **404 findings / 448 sémantiques / 774 liens**.
- **Sécurité machine** : règles anti-OOM écrites dans `~/.config/opencode/AGENTS.md` et `~/AGENTS.md` (copiées dans [`06-safety/`](06-safety/)).

### 5.2 ARTEX — image worker

- **Constat** : en mode sandbox, le Bash de l'agent tourne dans l'image **`artex-worker`**, pas dans l'image panel. Le worker n'avait que `ffuf` + un wrapper `nmap` → `nuclei: command not found`, intent bloqué en `ask_operator`, tâche en pause.
- **Fix** : `Dockerfile.worker` complété (voir le patch) :
  - scanners pinnés + SHA256 : nuclei v3.11.1 + templates v10.5.1, httpx v1.12.0, subfinder v2.17.0, katana v1.8.0, dalfox v3.2.4, sqlmap 1.9.9 ;
  - **bbot 3.1.0** en venv Python 3.11 (`requirements-bbot-py311.lock`, deps dans `/opt/bbot-deps`, `helper.py` patché pour read-only, cache/temp symlinkés vers le tmpfs HOME) ;
  - **credlists SecLists** (rev `081acf4`, SHA256) : 3 listes de mots de passe + 2 d'usernames ;
  - apt : hydra, hashcat, john, ncrack, sshpass, ssh-audit, whois, ddns, net-tools, fping, arp-scan, netdiscover, rpcbind, nfs-common, binutils, file, strace, **gdb, radare2, ltrace**, python-scapy/impacket/paramiko, `python-is-python3` ;
  - **kubectl v1.38.0 / trivy 0.77.0 / kube-bench 0.17.0** ;
  - **Node 22.23.4 + playwright-cli + Chromium** (`/opt/ms-playwright`) ;
  - vérification ELF arch étendue + ENV (`NUCLEI_TEMPLATES_DIR`, `BBOT_SHARED_DEPS_DIR`, `PLAYWRIGHT_BROWSERS_PATH`).
- **Scripts** : `worker-preflight.sh` (vérifie binaires, modules py, templates, wordlists, bbot dry-run, versions — rc=0, **47 ok, 0 MISS**), `rebuild-local-images.sh`, `enable-egress-guard.sh`.
- **State** : worker rebuildé (5,9 Go) et validé ; tâche 1 reprise (JWT signé + session) → intents #357 nuclei et #358 recon passive. **Reste** : rebuild panel+runner depuis HEAD, activer egress-guard, up -d, bench Juice Shop/XBOW.

---

## 6. Arborescence du dépôt

```
01-artex/      ARTEX : notre patch worker, scripts, notes de run (bilan lecarmarket77, worker réparé)
02-knowdit/    Knowdit : docs (standard, règles, bilans, résolutions), scripts du pipeline, PoC fork
03-observations/  Vault Obsidian : journal jour par jour, méthodologie, outils, checklists, marché
04-findings/   Synthèse FINDINGS.md + AtomicQueue (cas live mitigé)
05-improvements/  Synthèse IMPROVEMENTS.md (bugs corrigés, pourquoi/comment)
06-safety/     Règles anti-OOM machine (2 jobs max, cgroups 4G, forge cap 3G, NVIDIA…)
```

- **Ce qui n'est pas inclus** : binaire `knowdit` (local), bases SQLite, logs volumineux (2,7 Go), scans `scan-*`, `.env`, clés, secrets, libs Foundry.
- **Licence** : le code ARTEX reste sous **AGPL-3.0** (dépôt amont `BaaRai/ARTEX`) ; nos notes/scripts sont fournis tels quels pour partage entre amis.

---

## 7. Reproduire rapidement

### Knowdit (résumé)

```bash
cd ~/bb-work/knowdit
# proxy LLM local (fenêtre de contexte corrigée)
PORT=8799 python3 flash_proxy.py > flash_proxy.stdout 2>&1 &

# une vague bornée (2 jobs max, cgroups 4G, forge cap 3G)
./safe_wave.sh toros wing-finance kuma-protocol bancor-v2.1

# après une cible : triage des specs → prune → catchup → review
./postrun.sh <slug> <project_name>
```

Voir [`02-knowdit/README.md`](02-knowdit/README.md) pour `learn`, `autoloop`, `review-findings`, `triage.py`, `to_hunt.py`, `prove.py`.

### ARTEX (résumé)

```bash
cd ~/bb-work/artex
git apply /chemin/vers/01-artex/changes/artex-worker-sandbox-toolchain.patch
cp 01-artex/changes/requirements-bbot-py311.lock .
cp 01-artex/changes/scripts/*.sh scripts/ && chmod +x scripts/*.sh
sudo ./scripts/rebuild-local-images.sh worker
# preflight 47/47 (commande complète dans 01-artex/README.md)
sudo ./scripts/enable-egress-guard.sh
docker compose -f docker-compose.ghcr.yml up -d
```

---

## 8. Éthique et limites

- On ne broadcast **rien** : les PoC tournent sur fork en local, avec un bloc épinglé.
- Pas de clé privée, pas d'exploit envoyé sur le live, pas de cible sans périmètre.
- Les findings réels non patchés (ex. AtomicQueue/liquidUSD) sont documentés pour **responsible disclosure** au protocole concerné.
- Ce dépôt est un **instantané de travail** : les chiffres sont datés (décembre 2026) et les pistes latentes peuvent devenir prenables (ou non) plus tard.

Bonne lecture — et si tu veux reprendre, commence par [`04-findings/FINDINGS.md`](04-findings/FINDINGS.md) et [`05-improvements/IMPROVEMENTS.md`](05-improvements/IMPROVEMENTS.md).
