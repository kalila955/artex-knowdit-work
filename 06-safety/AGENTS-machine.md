# Règles anti-crash machine (lues par opencode/Vigilo)

Machine : 14 Go RAM, 4 Go swap.

- **Max 2 jobs lourds en parallèle** (`knowdit workflow autoloop`, `forge`, fuzzing). Jamais 8–10.
- **Toujours utiliser `~/bb-work/knowdit/safe_wave.sh`** (ou `wave3_small.sh`) : cgroup `MemoryMax=4G`
  + `MemorySwapMax=1G` par job, `CPUQuota=200%`, flock, check `MemAvailable >= 3 Go` avant lancement.
  Jamais de `setsid nohup` en masse.
- **Avant lancement** : `free -h` + `dmesg | grep -i "out of memory"`. Si OOM récent → NE PAS RELANCER, prévenir l'utilisateur.
- **Flags par défaut** : `--forge-test-runs 50 --forge-coverage-runs 20 --fuzz-max-specs 1 --max-cycles 1`.
  Ne pas remettre 500/200/4 sans demande explicite, jamais sur plusieurs cibles à la fois.
- **Après lancement** : vérifier `ps -eo pid,rss,cmd --sort=-rss | head` ; si un knowdit/forge > ~4 Go RSS → `kill <pid>`, ne pas relancer.
- **NVIDIA** : jamais `modprobe nvidia*` pendant que Xorg tourne (API mismatch → Xorg tué, écran noir).
  Après tout `apt` de driver NVIDIA → reboot obligatoire (ou stop gdm3 avant modprobe).
  Ne pas toucher aux drivers GPU pour Roblox/FPS sans accord explicite.
- Scripts de référence : `~/bb-work/knowdit/safe_wave.sh`, règles complètes `~/.config/opencode/AGENTS.md`.

- **Forge peut sortir de votre scope cgroup** : knowdit lance `forge` dans son propre cgroup (`app.slice/knowdit-forge-…`) avec un cap par défaut de **12 GiB** → OOM global possible même avec `MemoryMax=4G` sur knowdit. Toujours passer `--forge-mem-cap-gb 3` (déjà dans `safe_wave.sh` via `FORGE_MEM_CAP_GB=3`).
