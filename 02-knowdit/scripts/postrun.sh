#!/bin/bash
# postrun.sh <slug> <project_name>
# Triage rapide des specs -> si money/privesc : prune + catchup (fuzz/reflect/review).
# Sinon skip fuzz MAIS on lance quand meme la review s'il reste des valid_finding non revus.
set -uo pipefail
SLUG="${1:?slug}"; PN="${2:?project_name}"
ROOT=/home/f/bb-work/knowdit
cd "$ROOT"
LOG="$ROOT/postrun_$SLUG.log"
DB="$ROOT/targets/$SLUG/knowdit.sqlite3"
export OPENAI_API_URL="${OPENAI_API_URL:-http://127.0.0.1:8799/v1}"
export OPENAI_API_MODEL="${OPENAI_API_MODEL:-deepseek-v4-flash}"
export OPENAI_API_KEY="${OPENAI_API_KEY:-proxy}"
export OPENAI_BILLING_CAP="${OPENAI_BILLING_CAP:-1000}"
echo "[postrun $(date '+%F %T')] START $SLUG" >> "$LOG"
python3 spec_triage.py "$SLUG" >> "$LOG" 2>&1
KEEP=$(python3 - "$SLUG" <<'PY'
import json,sys
d=json.load(open(f"/home/f/bb-work/knowdit/triage_specs_{sys.argv[1]}.json"))
print(",".join(str(x) for x in d.get("keep", [])))
PY
)
echo "[postrun $(date '+%F %T')] keep=$KEEP" >> "$LOG"
if [ -n "$KEEP" ]; then
  python3 spec_prune.py "$SLUG" "$KEEP" >> "$LOG" 2>&1
  bash "$ROOT/catchup.sh" "$SLUG" "$PN" >> "$LOG" 2>&1
  echo "[postrun $(date '+%F %T')] catchup done" >> "$LOG"
else
  echo "[postrun $(date '+%F %T')] no money/privesc spec -> skip fuzz" >> "$LOG"
fi

# --- garde-fou : des valid_finding ne sont pas encore revus -> lancer la review ---
UNREV=$(python3 - "$DB" <<'PY'
import sqlite3, sys
try:
    c = sqlite3.connect(sys.argv[1])
    print(c.execute("""select count(*) from valid_finding v
        left join finding_review f on f.reflection_id = v.reflection_id
        where f.reflection_id is null""").fetchone()[0])
except Exception:
    print(0)
PY
)
echo "[postrun $(date '+%F %T')] unreviewed valid_finding=$UNREV" >> "$LOG"
if [ "${UNREV:-0}" != "0" ]; then
  echo "[postrun $(date '+%F %T')] review-findings lance pour les valid_finding non revus" >> "$LOG"
  systemd-run --user --scope --quiet -p MemoryMax=4G -p MemorySwapMax=1G -p CPUQuota=200% -- \
    /home/f/.local/bin/knowdit workflow review-findings --project "$PN:$ROOT/targets/$SLUG" \
      --output-folder "$ROOT/scan-$SLUG" --scope-file "$ROOT/STANDARD_MONEY_LIVE.md" >> "$LOG" 2>&1
  echo "[postrun $(date '+%F %T')] review-findings rc=$?" >> "$LOG"
fi
