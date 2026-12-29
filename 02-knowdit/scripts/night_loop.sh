#!/bin/bash
# night_loop.sh — boucle de nuit : traite la file de cibles par lots de 2 via safe_wave.sh,
# post-mortem, détection de jackpot (finding_review High/Medium in-scope) -> note Obsidian.
set -uo pipefail
ROOT=/home/f/bb-work/knowdit
cd "$ROOT" || exit 1
Q="$ROOT/night_queue.txt"; D="$ROOT/night_done.txt"; LOG="$ROOT/night_loop.log"
touch "$D"
log(){ echo "[night $(date '+%F %T')] $*" >> "$LOG"; }

log "=== START night_loop (queue=$(wc -l < "$Q") done=$(wc -l < "$D")) ==="
while true; do
  mapfile -t BATCH < <(comm -23 <(sort -u "$Q") <(sort -u "$D") | head -2)
  if [ "${#BATCH[@]}" -eq 0 ]; then log "FILE VIDE - arret de la boucle"; break; fi
  log "BATCH START: ${BATCH[*]}"
  ./safe_wave.sh "${BATCH[@]}" >> "$LOG" 2>&1
  log "BATCH END: ${BATCH[*]} rc=$?"
  for t in "${BATCH[@]}"; do
    echo "$t" >> "$D"
    python3 "$ROOT/postmortem.py" "$t" >> "$LOG" 2>&1
    python3 - "$t" >> "$LOG" 2>&1 <<'PY'
import sqlite3, sys, os, datetime
t = sys.argv[1]
db = f"/home/f/bb-work/knowdit/targets/{t}/knowdit.sqlite3"
try:
    c = sqlite3.connect(db)
except Exception:
    sys.exit(0)
try:
    rows = c.execute("select severity,title,review_reason from finding_review where severity in ('High','Medium')").fetchall()
except Exception:
    rows = []
try:
    vf = c.execute("select severity from valid_finding where severity in ('High','Medium')").fetchall()
except Exception:
    vf = []
if rows or vf:
    stamp = datetime.datetime.now().strftime('%Y-%m-%d')
    p = f"/home/f/Documents/Obsidian Vault/Journal/{stamp} — JACKPOT {t}.md"
    with open(p, 'a') as f:
        f.write(f"# JACKPOT CANDIDATE — {t} ({stamp})\n\n")
        for sev, title, reason in rows:
            f.write(f"- [{sev}] {title}\n  {reason[:600]}\n")
        for sev, in vf:
            f.write(f"- valid_finding [{sev}]\n")
    print("JACKPOT_CANDIDATE", t, rows[0][0] if rows else '', (rows[0][1] if rows else '')[:120])
else:
    print("no in-scope High/Medium finding for", t)
PY
  done
  log "post-batch done"
done
log "=== END night_loop ==="
