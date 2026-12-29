#!/bin/bash
# Vague live 1 (27/12/2026 soir) — 8 cibles non scannees par Knowdit, autoloop en parallele via flash proxy 8799.
cd /home/f/bb-work/knowdit
export OPENAI_API_URL=http://127.0.0.1:8799/v1
export OPENAI_API_MODEL=deepseek-v4-flash
export OPENAI_API_KEY=proxy
export OPENAI_BILLING_CAP=1000

NAMES="origin-arm mstable-v2 alphagrowth lido-lend narausd privacy-boost jpy-defi fake-world-assets-v2"

for nm in $NAMES; do
  knowdit workflow autoloop \
    --project "name:/home/f/bb-work/knowdit/targets/$nm" \
    --database-url 'sqlite:///home/f/bb-work/knowdit/knowdit.db?mode=rwc' \
    -o "scan-$nm" \
    -b /home/f/.local/bin/forge \
    --force-allow-partial-historical \
    --forge-test-runs 500 --forge-coverage-runs 200 \
    --max-cycles 2 --gen-specs-max-links 4 --fuzz-max-specs 4 --map-concurrency 2 \
    > "autoloop_$nm.log" 2>&1 &
  echo "$(date +%H:%M:%S) launched $nm pid $!"
done
wait
echo "$(date +%H:%M:%S) wave1 done"
