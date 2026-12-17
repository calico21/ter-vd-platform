#!/usr/bin/env bash
set -euo pipefail

HUB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ONLY="all"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --only) ONLY="${2:-all}"; shift 2 ;;
    *) echo "Usage: $0 [--only vehicle-dynamics|ter-vd-lab|all]"; exit 1 ;;
  esac
done

cd "${HUB_ROOT}"
if [[ ! -f ".env" && -f ".env.workspace.example" ]]; then
  cp .env.workspace.example .env
  echo "[setup.sh] Created .env from .env.workspace.example"
fi

clone_if_missing() {
  local name="$1"
  local url="$2"
  local branch="$3"
  local rec="$4"
  if [[ -d "${HUB_ROOT}/${name}/.git" ]]; then
    echo "[setup.sh] ${name}/ already exists (preserving local changes)."
    return
  fi
  if [[ "${url}" == TODO_* ]]; then
    echo "[setup.sh] ${name}/ remote_url is '${url}'. Set remote_url in repos.json before cloning."
    return
  fi
  if [[ "${rec}" == "True" ]]; then
    git clone --recurse-submodules -b "${branch}" "${url}" "${HUB_ROOT}/${name}"
  else
    git clone -b "${branch}" "${url}" "${HUB_ROOT}/${name}"
  fi
}

if [[ "${ONLY}" == "all" || "${ONLY}" == "vehicle-dynamics" ]]; then
  clone_if_missing "vehicle-dynamics" "https://github.com/calico21/ter27-vehicle-dynamics.git" "chore/godot-only-cleanup" "True"
fi
if [[ "${ONLY}" == "all" || "${ONLY}" == "ter-vd-lab" ]]; then
  clone_if_missing "ter-vd-lab" "TODO_SET_REMOTE_URL" "main" "False"
fi
