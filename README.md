# TeR Vehicle Dynamics Platform (`ter-vd-platform`)

Hub workspace coordinating **Godot 4 + ROS 2 Driverless** (`vehicle-dynamics/`) and the **Vehicle Dynamics & 3D Kinematics R&D Workbench** (`ter-vd-lab/`).

## Quick Guide by Role

| Role | Primary Repo | Entrypoint |
| --- | --- | --- |
| **Driverless / ROS 2** | `vehicle-dynamics/` | `src/mirena_sim/` + `tests/run_tests.gd` |
| **Suspension & Kinematics R&D** | `ter-vd-lab/` | `kinematics_core/` + `vehicles/` (SSOT) + `api/` |
| **Control / ECU / LTS** | `ter-vd-lab/` | `vd_correlation_lab/` + `scripts/export_to_godot.py` |

## Data Flow

```text
ter-vd-lab/vehicles/ (SSOT)
   │
   ├──► scripts/export_to_godot.py ──► vehicle-dynamics/src/mirena_sim/Scenes/Vehicle/Config/vehicles/
   │                                            │
   │                                            ▼ (optional UDP 9876, schema_version: 1)
   └──► api/ (/api/v1/live/ws + /api/v1/kinematics) ◄── TelemetryUdpSender.gd
            │
            ▼
       Web Frontend (Windows GPU Browser / Google AI Studio)
```

## Quick Start

```bash
python3 scripts/menu.py --doctor   # Check environment, repos, baseline & ports
python3 scripts/menu.py            # Interactive launcher menu
```

- [Architecture](file:///home/alexr/ter-vd-platform/docs/ARCHITECTURE.md)
- [Onboarding: Driverless](file:///home/alexr/ter-vd-platform/docs/ONBOARDING_DRIVERLESS.md)
- [Onboarding: VD & Suspension](file:///home/alexr/ter-vd-platform/docs/ONBOARDING_VD_SUSPENSION.md)
- [Release Workflow](file:///home/alexr/ter-vd-platform/docs/RELEASE_WORKFLOW.md)
