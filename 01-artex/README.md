# 01 — ARTEX (agent de pentest autonome)

## Ce que c'est

ARTEX est un agent de pentest autonome auto-hébergé, model-agnostic, avec findings « evidence-backed ». On utilise le dépôt `github.com/BaaRai/ARTEX` (AGPL-3.0), commit de base `e5907c0` (cloné shallow le 26/12/2026). Stack Docker : panel + runner + worker + egress-proxy.

## Ce qu'on a observé

- Run réel sur `lecarmarket77.fr` (~16 h) : **7 findings prouvés** (4 medium, 3 low), 0 high, 0/2 objectifs.
- Blocage : en mode sandbox, le tool Bash de l'agent tourne dans l'image **`artex-worker`**, pas dans l'image panel (`Dockerfile`). Le worker n'avait que `ffuf` + un wrapper `nmap` + python3 + frida/adb.
  - Résultat : `nuclei: command not found` → `ask_operator` → planner en wait → tâche en pause.
  - `/opt/wordlists` : 4 petites listes (common/api/params/subdomains), **aucune liste de mots de passe** (`fetch-seclists.sh` n'a pas de bucket Passwords) → passe credentials plafonnée (~400 essais).
  - Images panel + runner restées en **0.7.2** (~14 déc) alors que le checkout est au HEAD du 26 déc (CHANGELOG « Unreleased » : `attack_state`, ctf mode, `skip_goal_decomposition`, stall escalation…).
- Ce que ça a donné côté run : la piste « code source fuité » était morte (aucun secret, générateur de site statique), la passe wordlist SecLists n'a rien donné, toutes les voies lecture seule négatives → **il attendait juste le prérequis nuclei**.

## Ce qu'on a changé (et pourquoi)

### `Dockerfile.worker` — parité sandbox

Patch : [`changes/artex-worker-sandbox-toolchain.patch`](changes/artex-worker-sandbox-toolchain.patch) (2 fichiers modifiés : `Dockerfile.worker`, `requirements-bbot-meteorjson.lock`).
Fichiers à ajouter : `changes/requirements-bbot-py311.lock`, scripts ci-dessous.

1. **Scanners web/recon/scan/cred** (versions + SHA256 par arch, comme `Dockerfile`) :
   - nuclei v3.11.1 + **nuclei-templates v10.5.1 baked** (`/opt/nuclei-templates`, commit épinglé, >10 000 templates)
   - httpx v1.12.0, subfinder v2.17.0, katana v1.8.0, dalfox v3.2.4, sqlmap 1.9.9
   - `ENV NUCLEI_TEMPLATES_DIR=/opt/nuclei-templates`, `DISABLE_NUCLEI_TEMPLATES_PUBLIC_DOWNLOAD=true`
   - Pourquoi : sans templates bakés, un premier run sous egress allowlist échoue silencieusement (0 template vu).

2. **bbot 3.1.0** dans `/opt/bbot` (venv Python 3.11) :
   - le lock `requirements-bbot.lock` d'origine est une résolution CPython **3.12** (ansible-core 2.21.6 exige ≥3.12), or le worker est en **python3.11** → nouveau lock indépendant `requirements-bbot-py311.lock` ; hashes cp311 ajoutés à `requirements-bbot-meteorjson.lock` ;
   - deps dans `/opt/bbot-deps` (`BBOT_SHARED_DEPS_DIR`) car `$HOME` runtime est un tmpfs par tâche ;
   - `helper.py` patché (`mkdir(tools_dir/lib_dir, check_writable=False)`) pour rootfs read-only ;
   - cache/temp symlinkés vers le tmpfs HOME ;
   - orjson remplacé par meteorjson (`assert orjson is meteorjson`).

3. **Credlists SecLists** (rev `081acf4`, SHA256) :
   - `passwords/` : `10k-most-common.txt`, `xato-100000.txt`, `pwdb-top-100000.txt`
   - `usernames/` : `top-usernames-shortlist.txt`, `cirt-default-usernames.txt`

4. **apt** (parité skills) : hydra, hashcat, john, ncrack, sshpass, ssh-audit, whois, wget, unzip, xz-utils, inetutils-telnet, iproute2, net-tools, fping, arping, arp-scan, netdiscover, rpcbind, nfs-common, binutils, file, strace, **gdb, radare2, ltrace**, python3-venv, python3-bs4/lxml/yaml/jinja2/tqdm/scapy/impacket/paramiko, **python-is-python3** (sqlmap a `#!/usr/bin/env python`), sqlite3, xxd, ripgrep.

5. **Outils k8s** (skill cloud-k8s-audit) : kubectl v1.38.0, trivy 0.77.0, kube-bench 0.17.0 (SHA256 par arch, cfg `/etc/kube-bench/cfg`).

6. **Node 22.23.4 + playwright-cli 0.1.25 + @playwright/mcp 0.0.86 + playwright 1.65.1 + Chromium** dans `/opt/ms-playwright` (world-readable, `PLAYWRIGHT_BROWSERS_PATH`).

7. **Check ELF arch** étendu aux nouveaux binaires ; strip setuid après bbot et playwright.

### Scripts ajoutés

- [`changes/scripts/worker-preflight.sh`](changes/scripts/worker-preflight.sh) — vérifie binaires + modules py + templates + wordlists + bbot dry-run + versions kubectl/trivy/kube-bench/node/playwright ; exit 1 + lignes `MISS`.
- [`changes/scripts/rebuild-local-images.sh`](changes/scripts/rebuild-local-images.sh) — rebuild `ghcr.io/baarai/artex*:0.7.2` (panel/runner/worker/egress-proxy) depuis le checkout au lieu de tirer les images publiées.
- [`changes/scripts/enable-egress-guard.sh`](changes/scripts/enable-egress-guard.sh) — exporte le scope depuis la DB + `compose -f docker-compose.ghcr.yml -f docker-compose.egress.yml up -d`.

### Pièges rencontrés pendant le build (pour un ami)

- `python-is-python3` manquant → sqlmap ne démarre pas (`/usr/bin/env python`).
- `NUCLEI_TEMPLATES_DIR` doit être positionné **avant** le check build (`nuclei -tl`) sinon 0 template vu.
- bbot en 3.11 : lock 3.12 incompatible (ansible-core), deps dans un dir world-readable, patch read-only, cache/temp symlinkés.
- Worker = 5,9 Go (bbot deps lourdes : jadx, chromium gowitness, etc.).
- `docker run --read-only` + `--tmpfs /home/exec:rw,uid=10001,gid=10001,mode=0755` pour tester comme le runner.

## État au 30/12/2026

Fait :
- Image worker rebuildée (5,9 Go) ; **preflight : rc=0, 47 ok, 0 MISS** (nuclei 13 899 templates, bbot dry-run OK).
- Tâche 1 reprise **sans toucher au mot de passe** : JWT HS256 signé avec `/app/keys/jwt.key` + session active → `POST /api/tasks/1/control {"action":"resume"}` → 200.
- Message opérateur au main agent → intents **#357 (nuclei)** et **#358 (recon passive subfinder/bbot/httpx/katana)** ; container `artex-worker-1` recréé depuis la nouvelle image (nuclei 14 104 templates, proxy set).
- Fichier de mot de passe temporaire supprimé ; directives opérateur 270/272 maintenues (pas de credential guessing sans accord).

Reste à faire (prochaine session sudo) :
1. `sudo ./scripts/rebuild-local-images.sh` → rebuild **panel + runner + worker** depuis HEAD (attack_state, ctf mode, stall escalation ; browser/k8s/RE) ; relancer preflight.
2. `sudo ./scripts/enable-egress-guard.sh` → supprime le warning « EGRESS ENFORCEMENT IS OFF » (vérifier que les listes de scope sont non vides).
3. `docker compose -f docker-compose.ghcr.yml up -d`.
4. **Bench** Juice Shop (conteneur déjà up) ou XBOW validation (`scripts/xbow_bench.py`) → baseline flags/temps/tokens.
5. `sudo ./scripts/rebuild-local-images.sh worker` + preflight (les ajouts browser/k8s/RE ne sont pas encore buildés).

Notes :
- La dédup existe déjà dans HEAD (`agent/tools.go` : fingerprint + `triageDuplicate`), et `ask_operator Turbo` ne pause plus dans HEAD (`server/ask_operator.go`) → récupérés par le rebuild panel.
- Le planner crée bien des intents de suivi à partir des findings (observé #357/#358 après déblocage) ; son wait venait de la prerequisite bloquée.

## Comment appliquer

```bash
cd ~/bb-work/artex   # checkout du dépôt (base e5907c0)
git apply /chemin/01-artex/changes/artex-worker-sandbox-toolchain.patch
cp /chemin/01-artex/changes/requirements-bbot-py311.lock .
cp /chemin/01-artex/changes/scripts/*.sh scripts/
chmod +x scripts/worker-preflight.sh scripts/rebuild-local-images.sh scripts/enable-egress-guard.sh

# rebuild worker
sudo ./scripts/rebuild-local-images.sh worker

# preflight dans l'image (comme le runner)
docker run --rm --read-only \
  --tmpfs /tmp --tmpfs /home/exec:rw,uid=10001,gid=10001,mode=0755 \
  -v "$PWD/scripts/worker-preflight.sh:/mnt/extra/worker-preflight.sh:ro" \
  --entrypoint bash ghcr.io/baarai/artex-worker:0.7.2 /mnt/extra/worker-preflight.sh

# stack + egress
sudo ./scripts/rebuild-local-images.sh        # all
sudo ./scripts/enable-egress-guard.sh
docker compose -f docker-compose.ghcr.yml up -d
```

## Notes de run

- [`notes/2026-12-27 ARTEX — lecarmarket77, bilan.md`](notes/2026-12-27%20ARTEX%20—%20lecarmarket77,%20bilan.md)
- [`notes/2026-12-28 ARTEX — worker réparé + plan.md`](notes/2026-12-28%20ARTEX%20—%20worker%20réparé%20+%20plan.md)
