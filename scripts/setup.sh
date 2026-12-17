#!/usr/bin/env bash
set -euo pipefail

HUB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ONLY="all"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --only) ONLY="${2:-all}"; shift 2 ;;
    -h|--help)
      echo "Usage: $0 [--only vehicle-dynamics|ter-vd-lab|all]"
      exit 0
      ;;
    *) echo "Usage: $0 [--only vehicle-dynamics|ter-vd-lab|all]"; exit 1 ;;
  esac
done

cd "${HUB_ROOT}"
if [[ ! -f ".env" && -f ".env.workspace.example" ]]; then
  cp .env.workspace.example .env
  echo "[setup.sh] Created .env from .env.workspace.example"
fi

case "${ONLY}" in
  all)
    echo "[setup.sh] Initializing all submodules recursively (including vehicle-dynamics/src/rclgd)..."
    git submodule update --init --recursive
    ;;
  vehicle-dynamics)
    echo "[setup.sh] Initializing vehicle-dynamics and its nested submodules (rclgd)..."
    git submodule update --init --recursive -- vehicle-dynamics
    ;;
  ter-vd-lab)
    echo "[setup.sh] Initializing ter-vd-lab..."
    git submodule update --init --recursive -- ter-vd-lab
    ;;
  *)
    echo "Unknown --only target: ${ONLY}" >&2
    exit 1
    ;;
esac

echo "[setup.sh] Done. Current submodule status:"
git submodule status --recursive
