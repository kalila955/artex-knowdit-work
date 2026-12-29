#!/usr/bin/env bash
# Turn the host-level egress allowlist (egress-guard) ON for the GHCR stack.
#
# Why: with the plain docker-compose.ghcr.yml the panel logs at startup
#   "EGRESS ENFORCEMENT IS OFF (EGRESS_MODE=unset/off)"
# — the per-task sandbox egress proxy still enforces the task scope, but the
# host firewall allowlist (dnsmasq + ipset + DOCKER-USER chain) is not active.
# This overlay is the documented way to enforce it (needs NET_ADMIN, edits the
# host firewall, Linux only — see egress-guard/README.md).
#
# Usage:
#   sudo ./scripts/enable-egress-guard.sh
#   sudo ./scripts/enable-egress-guard.sh --no-export   # keep the lists as they are
#
# Disable: bring the stack up again without the overlay
#   docker compose -f docker-compose.ghcr.yml up -d
#
# IMPORTANT: egress-guard reads the lists at startup. With EGRESS_MODE unset it
# enforces when a scope list has at least one entry; an empty list makes it fall
# back to monitor (log only). Check the line counts printed below.
set -euo pipefail
cd "$(dirname "$0")/.."

if docker info >/dev/null 2>&1; then DOCKER=(docker); else DOCKER=(sudo docker); fi
COMPOSE=("${DOCKER[@]}" compose -f docker-compose.ghcr.yml -f docker-compose.egress.yml)

if [ "${1:-}" != "--no-export" ]; then
  # Derive scope-domains.txt / scope-cidrs.txt from the operator-approved task
  # scope in the ARTEX database (same boundary as the per-task egress proxy).
  if ! egress-guard/export-scope.sh; then
    echo "WARN: export-scope failed; keeping the current scope lists" >&2
  fi
fi

echo "scope lists:"
wc -l egress-guard/lists/scope-domains.txt egress-guard/lists/scope-cidrs.txt || true

# Bring the overlay up: builds egress-guard, gives the default network the fixed
# subnet/gateway (172.31.250.1 = dnsmasq), and points artex DNS at it.
"${COMPOSE[@]}" up -d

echo
echo "egress-guard enabled. Verify:"
echo "  ${DOCKER[*]} compose -f docker-compose.ghcr.yml -f docker-compose.egress.yml logs -f egress-guard"
echo "  sudo egress-guard/report.sh    # what was blocked / resolved outside the allowlist"
