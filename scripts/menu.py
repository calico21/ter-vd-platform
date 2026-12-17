#!/usr/bin/env python3
"""Interactive launcher & diagnostics menu for `~/ter-vd-platform/`."""

from __future__ import annotations

import argparse
import json
import shutil
import socket
import subprocess
import sys
from pathlib import Path

HUB_ROOT = Path(__file__).resolve().parents[1]
REPOS_JSON = HUB_ROOT / "repos.json"
BASELINE_JSON = HUB_ROOT / "releases" / "ter27-baseline.json"
PYTHON_BIN = Path("/home/alexr/project_gp_env/bin/python3")


def _git_info(repo_dir: Path) -> tuple[str, str]:
    if not (repo_dir / ".git").exists():
        return ("missing", "missing")
    branch = subprocess.check_output(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=str(repo_dir), text=True
    ).strip()
    commit = subprocess.check_output(
        ["git", "rev-parse", "--short", "HEAD"], cwd=str(repo_dir), text=True
    ).strip()
    return (branch, commit)


def _port_in_use(host: str, port: int, udp: bool = False) -> bool:
    kind = socket.SOCK_DGRAM if udp else socket.SOCK_STREAM
    with socket.socket(socket.AF_INET, kind) as s:
        try:
            s.bind((host, port))
            return False
        except OSError:
            return True


def run_doctor() -> int:
    print("=== ter-vd-platform DOCTOR ===")
    py_ok = PYTHON_BIN.is_file() or shutil.which("python3") is not None
    node_bin = shutil.which("node")
    npm_bin = shutil.which("npm")
    godot_bin = shutil.which("godot") or str(Path.home() / ".gemini/antigravity/bin/godot")
    godot_ok = Path(godot_bin).exists() or shutil.which("godot") is not None

    print(f"  Python (project_gp_env): {'OK' if py_ok else 'MISSING'} ({PYTHON_BIN})")
    print(f"  Node / npm:              {'OK' if (node_bin and npm_bin) else 'MISSING'} ({node_bin or '-'})")
    print(f"  Godot 4:                 {'OK' if godot_ok else 'MISSING'} ({godot_bin})")

    baseline = json.loads(BASELINE_JSON.read_text(encoding="utf-8")) if BASELINE_JSON.is_file() else {}
    base_repos = baseline.get("repos", {})
    for name in ("vehicle-dynamics", "ter-vd-lab"):
        rdir = HUB_ROOT / name
        branch, commit = _git_info(rdir)
        exp = base_repos.get(name, {}).get("commit", "-")
        match = "MATCH" if commit == exp else f"DIFF (baseline={exp})"
        print(f"  Repo {name:<18} branch={branch} commit={commit} [{match}]")

    udp_busy = _port_in_use("127.0.0.1", 9876, udp=True)
    api_busy = _port_in_use("127.0.0.1", 8000, udp=False)
    print(f"  UDP 9876 (telemetry):    {'IN USE (active listener)' if udp_busy else 'FREE'}")
    print(f"  TCP 8000 (FastAPI):      {'IN USE (active API)' if api_busy else 'FREE'}")
    return 0


def show_git_summary() -> None:
    print("=== Git Summary ===")
    for name in (".", "vehicle-dynamics", "ter-vd-lab"):
        rdir = (HUB_ROOT / name).resolve()
        branch, commit = _git_info(rdir)
        print(f"  {rdir.name:<20} branch={branch:<25} commit={commit}")


def main() -> int:
    parser = argparse.ArgumentParser(description="ter-vd-platform Hub Menu")
    parser.add_argument("--doctor", action="store_true", help="Run non-interactive diagnostics")
    args = parser.parse_args()

    if args.doctor:
        return run_doctor()

    while True:
        print("\n=== ter-vd-platform HUB MENU ===")
        print("1. Doctor (check tools, repos, baseline hashes, ports)")
        print("2. Start ter-vd-lab (FastAPI + Vite)")
        print("3. Start Godot MirenaSim with --telemetry-udp=127.0.0.1:9876")
        print("4. Export vehicle to Godot (dry-run / apply)")
        print("5. Run tests (ter-vd-lab pytest / Godot headless)")
        print("6. Git branches & commits summary")
        print("0. Exit")
        choice = input("Select [0-6]: ").strip()

        if choice == "0":
            return 0
        if choice == "1":
            run_doctor()
        elif choice == "2":
            subprocess.run(["bash", str(HUB_ROOT / "ter-vd-lab/scripts/dev.sh")], check=False)
        elif choice == "3":
            print("Note: under WSL2, ensure Windows/WSLg or target IP is reachable on UDP 9876.")
            godot = shutil.which("godot") or str(Path.home() / ".gemini/antigravity/bin/godot")
            subprocess.run(
                [godot, "--path", str(HUB_ROOT / "vehicle-dynamics/src/mirena_sim"), "--", "--telemetry-udp=127.0.0.1:9876"],
                check=False,
            )
        elif choice == "4":
            vid = input("Vehicle ID [ter27_4wd]: ").strip() or "ter27_4wd"
            py = str(PYTHON_BIN if PYTHON_BIN.is_file() else sys.executable)
            script = str(HUB_ROOT / "ter-vd-lab/scripts/export_to_godot.py")
            subprocess.run([py, script, "--vehicle", vid, "--dry-run"], check=False)
            if input("Apply export to vehicle-dynamics? [y/N]: ").strip().lower() == "y":
                subprocess.run([py, script, "--vehicle", vid, "--apply"], check=False)
        elif choice == "5":
            py = str(PYTHON_BIN if PYTHON_BIN.is_file() else sys.executable)
            subprocess.run([py, "-m", "pytest", "tests/", "-q"], cwd=str(HUB_ROOT / "ter-vd-lab"), check=False)
        elif choice == "6":
            show_git_summary()


if __name__ == "__main__":
    raise SystemExit(main())
