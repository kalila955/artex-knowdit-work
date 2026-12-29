#!/usr/bin/env bash
# Rebuild the ARTEX images from this checkout and tag them with the same names
# docker-compose.ghcr.yml expects (ARTEX_IMAGE_TAG in .env), so the stack keeps
# using the local builds instead of pulling the published ones.
#
# The checkout is ahead of the 0.7.2 images (CHANGELOG "Unreleased": attack_state,
# ctf mode, skip_goal_decomposition, stall escalation, ...), and the panel image
# holds the sandbox egress / ask_operator Turbo logic. Rebuild panel + runner +
# worker + egress-proxy together so they stay in step.
#
# Usage:
#   sudo ./scripts/rebuild-local-images.sh            # all four
#   sudo ./scripts/rebuild-local-images.sh worker     # one: artex|runner|worker|egress-proxy
# Then:
#   docker compose -f docker-compose.ghcr.yml up -d   # recreates containers on the new images
#
# Needs docker; the Dockerfiles use BuildKit (FROM --platform=$BUILDPLATFORM), so
# the docker-buildx plugin must be installed (`docker buildx version`).
set -euo pipefail
cd "$(dirname "$0")/.."

TAG="${ARTEX_IMAGE_TAG:-0.7.2}"
if docker info >/dev/null 2>&1; then
  DOCKER=(docker)
else
  DOCKER=(sudo docker)
fi

if ! "${DOCKER[@]}" buildx version >/dev/null 2>&1; then
  echo "ERROR: docker buildx is required (install docker-buildx-plugin / docker-buildx)" >&2
  exit 1
fi

build() { # image-repo dockerfile
  echo "==> building $1:${TAG} from $2"
  "${DOCKER[@]}" build -f "$2" -t "$1:${TAG}" .
}

what="${1:-all}"
case "$what" in
  all)
    build ghcr.io/baarai/artex Dockerfile
    build ghcr.io/baarai/artex-runner Dockerfile.runner
    build ghcr.io/baarai/artex-worker Dockerfile.worker
    build ghcr.io/baarai/artex-egress-proxy Dockerfile.egress-proxy
    ;;
  artex|panel) build ghcr.io/baarai/artex Dockerfile ;;
  runner) build ghcr.io/baarai/artex-runner Dockerfile.runner ;;
  worker) build ghcr.io/baarai/artex-worker Dockerfile.worker ;;
  egress-proxy) build ghcr.io/baarai/artex-egress-proxy Dockerfile.egress-proxy ;;
  *) echo "usage: $0 [all|artex|runner|worker|egress-proxy]" >&2; exit 2 ;;
esac

echo
echo "done. Recreate the stack on the new images:"
echo "  docker compose -f docker-compose.ghcr.yml up -d"
echo "worker check after a task starts:"
echo "  docker exec artex-worker-1 sh -c 'which nuclei bbot kubectl playwright-cli; command -v chromium || true'"
