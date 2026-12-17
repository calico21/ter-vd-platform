# Platform Architecture

- `ter-vd-platform/` is a lightweight hub Git repository (no nested Git submodules, preserving `src/rclgd` inside `vehicle-dynamics/`).
- `vehicle-dynamics/` contains exclusively Godot 4 + ROS 2 packages.
- `ter-vd-lab/` contains SSOT vehicle configs, `kinematics_core/`, `vd_correlation_lab/`, FastAPI `api/`, and `frontend/`.
- `datasets/` stores heavy local TTC and CAN datasets outside Git.
