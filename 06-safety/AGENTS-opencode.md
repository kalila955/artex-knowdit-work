# Règles de sécurité machine — À RESPECTER PAR TOUS LES AGENTS (opencode / Vigilo / Hermes)

Machine : 14 Go RAM, 4 Go swap. Un OOM global gèle le PC et force un reboot.
Ces règles passent avant toute demande de « lancer une vague / une chasse / des autoloops ».

## 1. Jobs lourds (knowdit / forge / fuzzing / triage)

- **Jamais plus de 2 processus `knowdit workflow autoloop` ou `forge` lourds en même temps.**
  Interdit : une boucle `for ...; do knowdit ... & done; wait` qui lance 8–10 jobs en parallèle.
- **Ne jamais lancer knowdit/forge avec `setsid nohup ... &` en masse** : les jobs détachés survivent
  à la session et saturent la RAM même après fermeture d'opencode.
- **Toujours passer par les lanceurs bornés** :
  - `~/bb-work/knowdit/safe_wave.sh` (ou `~/bb-work/knowdit/wave3_small.sh`) : 2 jobs max,
    `MemoryMax=4G` + `MemorySwapMax=1G` par job via `systemd-run --user --scope`, flock anti-doublon,
    attente que `MemAvailable >= 3 Go`.
  - Pour un job isolé : `systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=1G -- knowdit workflow autoloop ...`
- **Avant de lancer** : `free -h` et `dmesg | grep -i "out of memory"`. Si un OOM récent apparaît dans
  `dmesg` (ou `/var/log/syslog`) : **NE PAS RELANCER**. Stopper et prévenir l'utilisateur.
- **Flags maximum par défaut** : `--forge-test-runs 50 --forge-coverage-runs 20 --fuzz-max-specs 1 --max-cycles 1`
  (ne pas remettre 500/200/4 sans demande explicite de l'utilisateur, et jamais sur plusieurs cibles en parallèle).
- **Après lancement** : vérifier `ps -eo pid,rss,cmd --sort=-rss | head -10` et `free -h`.
  Si un `knowdit`/`forge` dépasse ~4 Go de RSS : tuer ce job (`kill <pid>`), ne pas relancer.
- Si le PC devient lent / gèle : ne pas relancer ; demander à l'utilisateur de redémarrer.

## 2. NVIDIA / affichage (cause du crash Xorg du 27/12)

- **Ne jamais exécuter `modprobe nvidia*` (ni recharger le module NVIDIA) pendant que Xorg tourne** :
  si le driver userspace et le module kernel diffèrent, Xorg est tué (API mismatch) → écran noir.
- **Toute mise à jour de driver NVIDIA via apt doit être suivie d'un reboot** (ou `systemctl stop gdm3`
  avant de recharger le module). Ne pas faire de `pkexec apt-get install` + `modprobe` à chaud.
- Ne pas installer/modifier les pilotes GPU pour « améliorer les FPS » de Roblox (Sober) sans
  consentement explicite de l'utilisateur.

## 3. Bonnes pratiques générales

- Préférer `tmux`/`systemd-run` à `setsid nohup` pour les processus longs.
- Un lancement de vague doit toujours être fait via un script qui limite la concurrence (ne pas
  écrire un nouveau script « 10 cibles en parallèle »).
- Avant de relancer une cible après un crash/OOM : vérifier `safe_wave.log`, `dmesg`, `free -h`,
  et demander l'accord de l'utilisateur.

- **Forge peut sortir de votre scope cgroup** : knowdit lance `forge` dans son propre cgroup (`app.slice/knowdit-forge-…`) avec un cap par défaut de **12 GiB** → OOM global possible même avec `MemoryMax=4G` sur knowdit. Toujours passer `--forge-mem-cap-gb 3` (déjà dans `safe_wave.sh` via `FORGE_MEM_CAP_GB=3`).
