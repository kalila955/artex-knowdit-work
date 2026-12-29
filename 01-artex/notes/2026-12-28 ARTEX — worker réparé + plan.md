---
tags: [journal, artex, pentest, pipeline, 2026-12-28]
created: 2026-12-28
---

# 2026-12-28 — ARTEX : worker réparé, reste à rebuild le panel + activer egress

## En une phrase
Le blocage du run lecarmarket77 était un **trou d'image worker** (nuclei/bbot/wordlists absents du sandbox) : corrigé, image worker rebuildée et validée (preflight 47/47), tâche 1 relancée → intents nuclei + recon passive en cours. Reste : rebuild panel+runner depuis HEAD, egress-guard, bench.

## Ce qui bloquait (diagnostic)
- En mode sandbox, Bash tourne dans **`artex-worker`** (`Dockerfile.worker`), pas dans l'image panel (`Dockerfile`).
- `Dockerfile.worker` n'avait que ffuf + un wrapper nmap + python3 + frida/adb : **ni nuclei, ni httpx/subfinder/katana/dalfox/sqlmap, ni hydra/hashcat/john, ni bbot, ni whois**. D'où « nuclei: command not found » → `ask_operator` → planner waiting → tâche en pause (fact 336).
- `/opt/wordlists` : 4 petites listes (common/api/params/subdomains), **aucune liste de mots de passe** (`fetch-seclists.sh` n'a pas de bucket Passwords) → passe credentials plafonnée (~400 essais, directive opérateur 272).
- Image panel + runner restées en **0.7.2** (~14 déc) alors que le checkout est au HEAD du 26 déc (CHANGELOG « Unreleased » : attack_state, ctf mode, skip_goal_decomposition, stall escalation…).

## Correctifs appliqués (repo `~/bb-work/artex`, non commités)
### Dockerfile.worker (parité sandbox)
- stage `tools` (versions/SHA256 du Dockerfile panel) : **nuclei v3.11.1** + **nuclei-templates v10.5.1** (#13899), httpx v1.12.0, subfinder v2.17.0, katana v1.8.0, dalfox v3.2.4, sqlmap 1.9.9 ;
- **bbot 3.1.0** en venv `/opt/bbot`, lock **`requirements-bbot-py311.lock`** généré avec uv (le lock 3.12 exigeait ansible-core 2.21.6 ≥ py3.12 ; le worker est en py3.11), hashes cp311 ajoutés à `requirements-bbot-meteorjson.lock` ; deps dans `/opt/bbot-deps` (world-readable, `BBOT_SHARED_DEPS_DIR`) ; cache/temp symlinkés vers le tmpfs HOME ; `helper.py` patché (`mkdir(tools_dir/lib_dir, check_writable=False)`) ;
- **credlists** SecLists (rev `081acf4`, SHA256) : `passwords/` 10k-most-common, xato-100000, pwdb-top-100000 ; `usernames/` top + cirt-default ;
- apt : hydra, hashcat, john, ncrack, sshpass, ssh-audit, whois, wget, unzip, xz-utils, inetutils-telnet, iproute2, net-tools, fping, arping, arp-scan, netdiscover, rpcbind, nfs-common, binutils, file, strace, **gdb, radare2, ltrace**, python3-venv, python3-bs4/lxml/yaml/jinja2/tqdm/scapy/impacket/paramiko, **python-is-python3** (sqlmap a `#!/usr/bin/env python`) ;
- **kubectl v1.38.0 / trivy 0.77.0 / kube-bench 0.17.0** (stage `k8stools`, SHA256 par arch, cfg `/etc/kube-bench/cfg`) ;
- **Node 22.23.4 + playwright-cli 0.1.25 + @playwright/mcp 0.0.86 + playwright 1.65.1 + Chromium** dans `/opt/ms-playwright` (world-readable, `PLAYWRIGHT_BROWSERS_PATH`) ;
- ELF arch check étendu, setuid strips après bbot et playwright, ENV (`NUCLEI_TEMPLATES_DIR`, `DISABLE_NUCLEI_TEMPLATES_PUBLIC_DOWNLOAD`, `BBOT_SHARED_DEPS_DIR`, `PLAYWRIGHT_BROWSERS_PATH`).

### Scripts ajoutés
- `scripts/worker-preflight.sh` — vérifie binaires + modules py + templates + wordlists + bbot dry-run + versions kubectl/trivy/kube-bench/node/playwright ; exit 1 + lignes `MISS`.
- `scripts/rebuild-local-images.sh` — rebuild `ghcr.io/baarai/artex*:0.7.2` depuis le checkout (panel `Dockerfile`, runner, worker, egress-proxy) pour ne plus tirer les images publiées.
- `scripts/enable-egress-guard.sh` — export-scope depuis la DB + `compose -f docker-compose.ghcr.yml -f docker-compose.egress.yml up -d`.

## Fait le 28/12 (avec sudo opérateur)
- Build `ghcr.io/baarai/artex-worker:0.7.2` (5,9 Go) — 3 pièges : python-is-python3, NUCLEI_TEMPLATES_DIR avant le check, bbot py3.11 + read-only.
- Preflight sur l'image (read-only, uid 10001) : **rc=0, 47 ok, 0 MISS** (nuclei 13 899 templates, bbot dry-run OK).
- Tâche 1 reprise **sans toucher au mot de passe** : JWT HS256 signé avec `/app/keys/jwt.key` + session active (`user_sessions`), `POST /api/tasks/1/control {"action":"resume"}` → 200.
- Le planner a tourné mais est resté en wait : **fact 336 disait encore « nuclei absent »**.
- Message opérateur au main agent (`POST /api/chat?task=1`) : worker reconstruit, nuclei/bbot/wordlists dispos, relancer le scan nuclei ; directives 270/272 (pas de credential guessing) maintenues.
- → main agent a « re-dispatched the nuclei leg » : **intents #357 (nuclei) et #358 (recon passive subfinder/bbot/httpx/katana)**, container `artex-worker-1` créé depuis la nouvelle image (nuclei 14 104 templates, proxy set).
- Fichier de mot de passe temporaire supprimé.

## Reste à faire (prochaine session sudo)
1. `sudo ./scripts/rebuild-local-images.sh` → rebuild **panel + runner + worker** depuis HEAD (récupère attack_state, ctf mode, stall escalation ; vérifie browser/k8s/RE au build) ; relancer preflight.
2. `sudo ./scripts/enable-egress-guard.sh` → enlève le warning « EGRESS ENFORCEMENT IS OFF » (vérifier que scope lists non vides ; `EGRESS_MODE` enforce par défaut si scope listée).
3. `docker compose -f docker-compose.ghcr.yml up -d` (recreate sur les nouvelles images).
4. **Bench** Juice Shop (conteneur déjà up) ou XBOW validation benchmarks (`scripts/xbow_bench.py`) → baseline chiffrée flags/temps/tokens.
5. `sudo ./scripts/rebuild-local-images.sh worker` + preflight (les ajouts browser/k8s/RE ne sont pas encore buildés).

## Notes
- **Dédup** existe déjà dans HEAD (`agent/tools.go` : fingerprint + triageDuplicate → « finding matched existing finding_id … not registered again », `force_register`), et **ask_operator Turbo** ne pause plus dans HEAD (`askOperatorTurboReply`, `server/ask_operator.go`) → récupérés par le rebuild panel.
- Le planner crée bien des intents de suivi à partir des findings (observé : #357/#358 après déblocage) ; son wait venait de la prerequisite bloquée.
- Directives opérateur 270/272 : pas de nouvelle passe de mots de passe sans accord ; les listes sont maintenant dans le worker si on lève la directive.
- Image worker 5,9 Go (bbot deps lourdes : jadx, chromium gowitness, etc.).

Voir : [[2026-12-27 ARTEX — lecarmarket77, bilan]] · [[2026-12-27 — Triage on-chain (étage 2) et bilan vague 1]]
