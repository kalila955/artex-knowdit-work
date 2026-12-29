#!/bin/bash
# safe_wave.sh — lanceur knowdit autoloop avec garde-fous anti-OOM (PC 14 Go RAM / 4 Go swap).
#
# Garde-fous :
#   - 2 jobs max en parallèle (MAX_PARALLEL=2)
#   - limite mémoire cgroup par job : 4 Go RAM + 1 Go swap (MemoryMax / MemorySwapMax via systemd-run --user --scope)
#   - quota CPU par job : 200% (2 cœurs) pour garder le bureau réactif
#   - anti-doublon : un seul autoloop par cible (flock)
#   - attend que MemAvailable >= 3 Go avant chaque lancement
#   - flags fuzzing allégés par défaut : 50 test-runs / 20 coverage-runs / 1 fuzz spec
#
# Usage :
#   ./safe_wave.sh                      # les 10 cibles de la vague 3 (défaut)
#   ./safe_wave.sh rollx detrade        # cibles précises
#   MAX_PARALLEL=1 ./safe_wave.sh ...   # encore plus prudent
#   FORGE_RUNS=500 COVERAGE_RUNS=200 FUZZ_SPECS=4 ./safe_wave.sh rollx   # réglages lourds, toujours bornés en RAM
#
# Le proxy LLM local (flash_proxy.py sur 127.0.0.1:8799) doit tourner avant.

set -uo pipefail

cd /home/f/bb-work/knowdit

export OPENAI_API_URL="${OPENAI_API_URL:-http://127.0.0.1:8799/v1}"
export OPENAI_API_MODEL="${OPENAI_API_MODEL:-deepseek-v4-flash}"
export OPENAI_API_KEY="${OPENAI_API_KEY:-proxy}"
export OPENAI_BILLING_CAP="${OPENAI_BILLING_CAP:-1000}"

# ---- garde-fous (modifiables par variables d'environnement) ----
MAX_PARALLEL="${MAX_PARALLEL:-2}"
MEM_PER_JOB="${MEM_PER_JOB:-4G}"
SWAP_PER_JOB="${SWAP_PER_JOB:-1G}"
CPU_QUOTA="${CPU_QUOTA:-200%}"
MIN_AVAILABLE_KB="${MIN_AVAILABLE_KB:-3145728}"   # 3 Go libres minimum
FORGE_RUNS="${FORGE_RUNS:-50}"
COVERAGE_RUNS="${COVERAGE_RUNS:-20}"
FUZZ_SPECS="${FUZZ_SPECS:-1}"
MAX_CYCLES="${MAX_CYCLES:-2}"
GEN_LINKS="${GEN_LINKS:-8}"
OUT_NAME="${OUT_NAME:-}"
MAP_BATCH_SIZE="${MAP_BATCH_SIZE:-}"
FORGE_MEM_CAP_GB="${FORGE_MEM_CAP_GB:-3}"
KNOWDIT_BIN="${KNOWDIT_BIN:-knowdit}"
FORGE_BIN="${FORGE_BIN:-/home/f/.local/bin/forge}"
LOG_DIR="${LOG_DIR:-/home/f/bb-work/knowdit}"
LOCK_DIR="${LOCK_DIR:-${XDG_RUNTIME_DIR:-/tmp}/knowdit-locks}"

mkdir -p "$LOCK_DIR"

# borne dure : on refuse toute valeur aberrante
case "$MAX_PARALLEL" in ''|*[!0-9]*) MAX_PARALLEL=2;; esac
[ "$MAX_PARALLEL" -lt 1 ] && MAX_PARALLEL=1
[ "$MAX_PARALLEL" -gt 2 ] && MAX_PARALLEL=2

DEFAULT_NAMES="almanak sera rollx vaultedge moneyfi-v1 frgmnt clovis forest-road-vault bitty-vaults detrade"
if [ "$#" -gt 0 ]; then NAMES="$*"; else NAMES="$DEFAULT_NAMES"; fi

LOG="$LOG_DIR/safe_wave.log"
log() { echo "[safe_wave $(date '+%F %T')] $*" | tee -a "$LOG"; }

# Le proxy LLM est indispensable : sans lui les jobs tournent à vide.
if ! curl -s -o /dev/null --max-time 3 http://127.0.0.1:8799/ ; then
  log "ERREUR: flash_proxy (127.0.0.1:8799) ne répond pas. Démarre-le d'abord :"
  log "  cd /home/f/bb-work/knowdit && PORT=8799 python3 flash_proxy.py > flash_proxy.stdout 2>&1 &"
  exit 1
fi

run_one() {
  local nm="$1"
  local lock="$LOCK_DIR/$nm.lock"

  exec 9>"$lock"
  if ! flock -n 9; then
    echo "[safe_wave $(date '+%F %T')] $nm déjà en cours (lock $lock) -> skip" >> "$LOG"
    return 0
  fi

  # attend qu'il y ait assez de mémoire disponible
  while true; do
    local avail
    avail=$(awk '/MemAvailable:/{print $2}' /proc/meminfo)
    if [ "$avail" -ge "$MIN_AVAILABLE_KB" ]; then break; fi
    echo "[safe_wave $(date '+%F %T')] mémoire faible (${avail}kB < ${MIN_AVAILABLE_KB}kB) — attente 15s avant $nm" >> "$LOG"
    sleep 15
  done

  echo "[safe_wave $(date '+%F %T')] START $nm (MemoryMax=$MEM_PER_JOB swap=$SWAP_PER_JOB cpu=$CPU_QUOTA runs=$FORGE_RUNS cov=$COVERAGE_RUNS fuzz=$FUZZ_SPECS)" >> "$LOG"
  # --- mission objectif : garantir un ProjectProfile puis y injecter la mission (lue par le mapper) ---
  if [ -f "$LOG_DIR/set_mission_profile.py" ]; then
    if ! python3 "$LOG_DIR/set_mission_profile.py" "$nm" --check >/dev/null 2>&1; then
      systemd-run --user --scope --quiet \
        -p MemoryMax="$MEM_PER_JOB" -p MemorySwapMax="$SWAP_PER_JOB" -p CPUQuota="$CPU_QUOTA" \
        -- "$KNOWDIT_BIN" agentic profile --project "$nm:/home/f/bb-work/knowdit/targets/$nm" >> "$LOG_DIR/autoloop_$nm.log" 2>&1 || true
    fi
    python3 "$LOG_DIR/set_mission_profile.py" "$nm" >> "$LOG_DIR/autoloop_$nm.log" 2>&1 || true
  fi
  systemd-run --user --scope --quiet \
    -p MemoryMax="$MEM_PER_JOB" -p MemorySwapMax="$SWAP_PER_JOB" -p CPUQuota="$CPU_QUOTA" \
    -- "$KNOWDIT_BIN" workflow autoloop \
       --project "$nm:/home/f/bb-work/knowdit/targets/$nm" \
       --database-url "sqlite:///home/f/bb-work/knowdit/knowdit_money.db?mode=rwc" \
       -o "${OUT_NAME:-scan-$nm}" \
       -b "$FORGE_BIN" \
       --force-allow-partial-historical \
       --forge-test-runs "$FORGE_RUNS" --forge-coverage-runs "$COVERAGE_RUNS" \
       --max-cycles "$MAX_CYCLES" --gen-specs-max-links "$GEN_LINKS" --gen-specs-min-strength medium --gen-specs-concurrency 2 --fuzz-max-specs "$FUZZ_SPECS" \
       --forge-mem-cap-gb "$FORGE_MEM_CAP_GB" \
       --map-concurrency 4 ${MAP_BATCH_SIZE:+--map-batch-size "$MAP_BATCH_SIZE"} >> "$LOG_DIR/autoloop_$nm.log" 2>&1
  local rc=$?
  echo "[safe_wave $(date '+%F %T')] END   $nm rc=$rc" >> "$LOG"
  # post-run : triage rapide des specs (money|privesc) -> prune -> catchup fuzz/reflect/review
  if [ "$rc" -eq 0 ] && [ "${TRIAGE_POST:-1}" = "1" ] && [ -f "$LOG_DIR/postrun.sh" ]; then
    bash "$LOG_DIR/postrun.sh" "$nm" "$nm" >> "$LOG_DIR/postrun_$nm.log" 2>&1
    echo "[safe_wave $(date '+%F %T')] POSTRUN $nm done" >> "$LOG"
  fi
  return $rc
}
export -f run_one
export LOG LOCK_DIR MIN_AVAILABLE_KB MEM_PER_JOB SWAP_PER_JOB CPU_QUOTA FORGE_RUNS COVERAGE_RUNS FUZZ_SPECS MAX_CYCLES GEN_LINKS FORGE_MEM_CAP_GB OUT_NAME MAP_BATCH_SIZE KNOWDIT_BIN FORGE_BIN LOG_DIR

# --- standard chasseur : ARGENT LIVE PRENABLE uniquement (injecté dans chaque repo cible) ---
STANDARD_FILE="${STANDARD_FILE:-/home/f/bb-work/knowdit/STANDARD_MONEY_LIVE.md}"
if [ -f "$STANDARD_FILE" ]; then
  for nm in $NAMES; do
    if [ -d "targets/$nm" ]; then
      cp -f "$STANDARD_FILE" "targets/$nm/knowdit-standard.md"
      cp -f "$STANDARD_FILE" "targets/$nm/AUDIT_SCOPE.md"
    fi
  done
fi

log "démarrage vague : $NAMES (max_parallel=$MAX_PARALLEL, mem/job=$MEM_PER_JOB, swap/job=$SWAP_PER_JOB)"

for nm in $NAMES; do
  while [ "$(jobs -rp | wc -l)" -ge "$MAX_PARALLEL" ]; do
    wait -n 2>/dev/null || true
  done
  run_one "$nm" &
done
wait

log "vague terminée"
