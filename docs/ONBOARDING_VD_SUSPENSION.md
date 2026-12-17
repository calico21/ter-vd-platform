# Onboarding: Vehicle Dynamics & Suspension Team

1. Edit vehicle parameters and 3D hardpoints only in `ter-vd-lab/vehicles/<vehicle_id>/`.
2. Validate SSOT: `python3 scripts/validate_vehicle_ssot.py`.
3. Start FastAPI + Vite: `./scripts/dev.sh` (or `dev.ps1` on Windows).
4. Publish approved vehicles to Godot: `python3 scripts/export_to_godot.py --vehicle <id> --apply`.
