#!/usr/bin/env python3
"""Interactive launcher, submodule sync & diagnostics menu for `~/ter-vd-platform/`."""

from __future__ import annotations

import argparse
import json
import shutil
import socket
import subprocess
import sys
from pathlib import Path
from typing import Dict

HUB_ROOT = Path(__file__).resolve().parents[1]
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


def _pinned_gitlinks() -> Dict[str, str]:
    out = subprocess.check_output(
        ["git", "ls-files", "--stage"], cwd=str(HUB_ROOT), text=True
    )
    pinned: Dict[str, str] = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 4 and parts[0] == "160000":
            pinned[parts[3]] = parts[1][:7]
    return pinned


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
    pinned = _pinned_gitlinks()

    for name in ("vehicle-dynamics", "ter-vd-lab"):
        rdir = HUB_ROOT / name
        branch, commit = _git_info(rdir)
        pin = pinned.get(name, "-")
        exp = base_repos.get(name, {}).get("commit", "-")
        pin_status = "MATCH" if commit == pin else f"DRIFT(pin={pin})"
        base_status = "MATCH" if commit == exp else f"DIFF(base={exp})"
        detached_warn = " [DETACHED HEAD]" if branch == "HEAD" else ""
        print(
            f"  Submodule {name:<17} branch={branch} head={commit} "
            f"gitlink=[{pin_status}] baseline=[{base_status}]{detached_warn}"
        )

    sub_status = subprocess.check_output(
        ["git", "submodule", "status", "--recursive"], cwd=str(HUB_ROOT), text=True
    ).strip()
    for line in sub_status.splitlines():
        if "rclgd" in line:
            state = "UNINITIALIZED (-)" if line.startswith("-") else "INITIALIZED"
            print(f"  Nested    rclgd             {state} ({line.strip()})")

    udp_busy = _port_in_use("127.0.0.1", 9876, udp=True)
    api_busy = _port_in_use("127.0.0.1", 8000, udp=False)
    print(f"  UDP 9876 (telemetry):    {'IN USE (active listener)' if udp_busy else 'FREE'}")
    print(f"  TCP 8000 (FastAPI):      {'IN USE (active API)' if api_busy else 'FREE'}")
    return 0


def sync_submodules_interactive() -> None:
    print("\n=== Submodule Status (--recursive) ===")
    subprocess.run(["git", "submodule", "status", "--recursive"], cwd=str(HUB_ROOT), check=False)

    for name in ("vehicle-dynamics", "ter-vd-lab"):
        rdir = HUB_ROOT / name
        branch, commit = _git_info(rdir)
        print(f"  {name}: branch={branch}, commit={commit}")

    print("\nOptions:")
    print("  1. Initialize missing submodules (git submodule update --init --recursive)")
    print("  2. Pull tracking branches for attached submodules (safe: skips detached HEAD)")
    print("  0. Back")
    sub_choice = input("Select [0-2]: ").strip()

    if sub_choice == "1":
        if input("Run `git submodule update --init --recursive`? [y/N]: ").strip().lower() == "y":
            subprocess.run(["git", "submodule", "update", "--init", "--recursive"], cwd=str(HUB_ROOT), check=False)
    elif sub_choice == "2":
        for name in ("vehicle-dynamics", "ter-vd-lab"):
            rdir = HUB_ROOT / name
            branch, _ = _git_info(rdir)
            if branch in ("HEAD", "missing"):
                print(f"  [SKIP] {name} is on '{branch}' (detached HEAD or missing). Checkout a branch first.")
                continue
            if input(f"  Pull origin/{branch} inside {name}/? [y/N]: ").strip().lower() == "y":
                subprocess.run(["git", "pull", "--ff-only", "origin", branch], cwd=str(rdir), check=False)


def show_git_summary() -> None:
    print("=== Git Summary ===")
    for name in (".", "vehicle-dynamics", "ter-vd-lab"):
        rdir = (HUB_ROOT / name).resolve()
        branch, commit = _git_info(rdir)
        print(f"  {rdir.name:<20} branch={branch:<28} commit={commit}")


def main() -> int:
    parser = argparse.ArgumentParser(description="ter-vd-platform Hub Menu")
    parser.add_argument("--doctor", action="store_true", help="Run non-interactive diagnostics")
    args = parser.parse_args()

    if args.doctor:
        return run_doctor()

    while True:
        print("\n=== ter-vd-platform HUB MENU ===")
        print("1. Doctor (tools, submodules vs gitlink/baseline, rclgd, ports)")
        print("2. Start ter-vd-lab (FastAPI + Vite)")
        print("3. Start Godot MirenaSim with --telemetry-udp=127.0.0.1:9876")
        print("4. Export vehicle to Godot (dry-run / apply)")
        print("5. Run tests (ter-vd-lab pytest / Godot headless)")
        print("6. Sync submodules (status / safe pull tracking branch)")
        print("7. Git branches & commits summary")
        print("0. Exit")
        choice = input("Select [0-7]: ").strip()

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
            sync_submodules_interactive()
        elif choice == "7":
            show_git_summary()


if __name__ == "__main__":
    raise SystemExit(main())
