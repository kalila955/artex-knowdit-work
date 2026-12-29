#!/bin/bash
# Vague 3 (nuit 27-28/12/2026) — VERSION SÉCURISÉE anti-OOM.
# L'original (10 jobs en parallèle sans limite) est conservé dans wave3_small.sh.orig
# Toute la logique de garde-fous est dans safe_wave.sh (2 jobs max, cgroup 4G/job, flock, check mémoire).
exec /home/f/bb-work/knowdit/safe_wave.sh "$@"
