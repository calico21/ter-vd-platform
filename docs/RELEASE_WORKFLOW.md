# Release Workflow

1. Freeze validated vehicle configs in `ter-vd-lab/vehicles/<id>/manifest.json` (`status: "frozen_release"`).
2. Export to `vehicle-dynamics/` via `export_to_godot.py --apply` (generates `export_manifest.json` with SHA-256).
3. Update `releases/ter27-baseline.json` in `ter-vd-platform/` with matching commit hashes and tag both repos with synchronized tags (`ter27-vX.Y`).
