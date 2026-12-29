#!/bin/bash
# catchup.sh <slug> <project_name> — rejoue les specs restantes (fuzz sans plafond), reflect, review avec notre standard.
# Reparations 2026-12-29 :
#   - post-reflect : detecte les violated runs sans reflection (bug de persistance WAL observe
#     sur steer/harmonix/bifi) -> relance reflect (max 2 fois) + checkpoint WAL avant la review.
#   - post-review : signale les valid_finding restes sans finding_review.
set -uo pipefail
SLUG="${1:?slug}"; PNAME="${2:?project_name}"
ROOT=/home/f/bb-work/knowdit
cd "$ROOT"
export OPENAI_API_URL="${OPENAI_API_URL:-http://127.0.0.1:8799/v1}"
export OPENAI_API_MODEL="${OPENAI_API_MODEL:-deepseek-v4-flash}"
export OPENAI_API_KEY="${OPENAI_API_KEY:-proxy}"
export OPENAI_BILLING_CAP="${OPENAI_BILLING_CAP:-1000}"
K=/home/f/.local/bin/knowdit
F=/home/f/.local/bin/forge
LOG="$ROOT/catchup_$SLUG.log"
DB="$ROOT/targets/$SLUG/knowdit.sqlite3"

missing_reflections() {
  python3 - "$DB" <<'PY'
import sqlite3, sys
try:
    c = sqlite3.connect(sys.argv[1])
    n = c.execute("""select count(*) from harness_run h
        where h.violated = 1
          and not exists (select 1 from reflection r where r.run_id = h.id)""").fetchone()[0]
    print(n)
except Exception:
    print(0)
PY
}

run_reflect() {
  systemd-run --user --scope --quiet -p MemoryMax=4G -p MemorySwapMax=1G -p CPUQuota=200% -- \
    "$K" agentic reflect --project "$PNAME:$ROOT/targets/$SLUG" >> "$LOG" 2>&1
  echo "[catchup $(date '+%F %T')] REFLECT rc=$?" >> "$LOG"
}

echo "[catchup $(date '+%F %T')] START $SLUG ($PNAME)" >> "$LOG"
systemd-run --user --scope --quiet -p MemoryMax=4G -p MemorySwapMax=1G -p CPUQuota=200% -- \
  "$K" agentic fuzz --project "$PNAME:$ROOT/targets/$SLUG" \
    -b "$F" --forge-test-runs 50 --forge-coverage-runs 20 --forge-mem-cap-gb 3 \
    --fuzz-max-specs 0 --fuzz-concurrency 1 >> "$LOG" 2>&1
echo "[catchup $(date '+%F %T')] FUZZ rc=$?" >> "$LOG"

run_reflect

# --- garde-fou post-reflect : reflections perdues a la persistance (WAL/sqlite) ---
for attempt in 1 2 3; do
  MISSING=$(missing_reflections)
  if [ "${MISSING:-0}" = "0" ]; then break; fi
  echo "[catchup $(date '+%F %T')] WARN: $MISSING violated run(s) sans reflection (tentative $attempt/3)" >> "$LOG"
  if [ "$attempt" -lt 3 ]; then
    run_reflect
  fi
done
MISSING=$(missing_reflections)
if [ "${MISSING:-0}" != "0" ]; then
  echo "[catchup $(date '+%F %T')] ALERTE: $MISSING violated run(s) TOUJOURS sans reflection apres 3 passes reflect" >> "$LOG"
fi

# checkpoint WAL avant la review (au cas ou des ecritures restent dans -wal)
python3 - "$DB" >> "$LOG" 2>&1 <<'PY'
import sqlite3, sys
try:
    c = sqlite3.connect(sys.argv[1])
    print("[catchup] wal_checkpoint:", c.execute("pragma wal_checkpoint(TRUNCATE)").fetchall())
    c.close()
except Exception as e:
    print("[catchup] wal_checkpoint err:", e)
PY

systemd-run --user --scope --quiet -p MemoryMax=4G -p MemorySwapMax=1G -p CPUQuota=200% -- \
  "$K" workflow review-findings --project "$PNAME:$ROOT/targets/$SLUG" \
    --output-folder "$ROOT/scan-$SLUG" --scope-file "$ROOT/STANDARD_MONEY_LIVE.md" >> "$LOG" 2>&1
echo "[catchup $(date '+%F %T')] REVIEW rc=$?" >> "$LOG"

# --- garde-fou post-review : valid_finding restes sans review ---
python3 - "$DB" >> "$LOG" 2>&1 <<'PY'
import sqlite3, sys
try:
    c = sqlite3.connect(sys.argv[1])
    n = c.execute("""select count(*) from valid_finding v
        left join finding_review f on f.reflection_id = v.reflection_id
        where f.reflection_id is null""").fetchone()[0]
    print("[catchup] unreviewed valid_finding apres review:", n)
except Exception as e:
    print("[catchup] post-review check err:", e)
PY
