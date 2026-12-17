# TeR Vehicle Dynamics Platform (`ter-vd-platform`)

Repositorio padre (**superproyecto Git**) de **Tecnun eRacing** que coordina como submódulos independientes el simulador de Driverless (**Godot 4 + ROS 2**) y la plataforma de **I+D de Dinámica Vehicular y Cinemática 3D**.

---

## Estructura del Repositorio

```text
ter-vd-platform/
├── .gitmodules                     # Submódulos: vehicle-dynamics + ter-vd-lab
├── vehicle-dynamics/               # [Submódulo 1] Godot 4 (MirenaSim) + ROS 2 (incluye src/rclgd)
├── ter-vd-lab/                     # [Submódulo 2] SSOT vehicles/, kinematics_core/, api/, frontend/
├── datasets/                       # Datos pesados locales FUERA de Git (TTC, CAN, rosbags)
├── releases/
│   └── ter27-baseline.json         # Manifiesto de compatibilidad y hashes fijados
├── scripts/
│   ├── setup.sh / setup.ps1        # Inicialización selectiva (--only) o completa de submódulos
│   └── menu.py                     # Menú interactivo + --doctor + sincronización segura
├── docs/                           # Arquitectura, onboarding por rol y flujo de releases
├── repos.json                      # Metadata de roles, puertos y versión de esquema UDP
└── ter-vd-platform.code-workspace  # Workspace multi-root VS Code
```

## Submódulos y Responsabilidades

| Submódulo | Rama en `.gitmodules` | Submódulo anidado | Rol |
| --- | --- | --- | --- |
| `vehicle-dynamics/` | `chore/godot-only-cleanup-pr` | `src/rclgd` | Simulador Godot 4 + 14 paquetes ROS 2 para Driverless |
| `ter-vd-lab/` | `main` | — | SSOT (`vehicles/`), solver 3D (`kinematics_core/`), FastAPI `api/` y `frontend/` |

## Flujo de Datos Entre Proyectos

```text
ter-vd-lab/vehicles/ (SSOT)
   │
   ├──► scripts/export_to_godot.py ──► vehicle-dynamics/src/mirena_sim/Scenes/Vehicle/Config/vehicles/
   │         (export_manifest.json)             │
   │                                            ▼ (opcional, desactivado por defecto: UDP 9876, schema_version: 1)
   └──► api/ (/api/v1/live/ws + /api/v1/kinematics) ◄── TelemetryUdpSender.gd
            │
            ▼
       Frontend Web (Navegador GPU Windows / Google AI Studio)
```

---

## Arranque Rápido

### Linux / WSL2
```bash
git clone --recurse-submodules <URL_TER_VD_PLATFORM>
cd ter-vd-platform
./scripts/setup.sh                  # O --only vehicle-dynamics | --only ter-vd-lab
python3 scripts/menu.py --doctor    # Diagnóstico de herramientas, submódulos y puertos
python3 scripts/menu.py             # Menú interactivo
```

### Windows (PowerShell)
```powershell
git clone --recurse-submodules <URL_TER_VD_PLATFORM>
cd ter-vd-platform
.\scripts\setup.ps1                 # O -Only vehicle-dynamics | -Only ter-vd-lab
python scripts\menu.py --doctor
```

---

## Chuleta de Comandos de Submódulos

- **Clonar todo (incluyendo `rclgd` dentro de `vehicle-dynamics`):**
  ```bash
  git clone --recurse-submodules <URL_TER_VD_PLATFORM>
  ```
- **Inicializar submódulos si clonaste sin `--recurse-submodules`:**
  ```bash
  git submodule update --init --recursive
  ```
- **Ver estado real de todos los submódulos (y si `rclgd` está inicializado):**
  ```bash
  git submodule status --recursive
  ```
- **Fijar un nuevo commit de un submódulo en el repo padre:**
  ```bash
  # 1. Haz commit y push dentro de ter-vd-lab/ o vehicle-dynamics/
  # 2. En ter-vd-platform/:
  git add ter-vd-lab
  git commit -m "chore: bump ter-vd-lab submodule pointer"
  ```
- **¿Ves `HEAD detached at ...` dentro de un submódulo?**
  Es el comportamiento normal de `git submodule update` (apunta al commit exacto fijado por el padre). Antes de hacer nuevos commits dentro del submódulo, sitúa la rama:
  ```bash
  cd ter-vd-lab   # o vehicle-dynamics
  git checkout main   # o chore/godot-only-cleanup-pr
  ```

---

## Documentación Detallada

- [Arquitectura y Contratos](file:///home/alexr/ter-vd-platform/docs/ARCHITECTURE.md)
- [Onboarding Driverless](file:///home/alexr/ter-vd-platform/docs/ONBOARDING_DRIVERLESS.md)
- [Onboarding Dinámica Vehicular y Suspensión](file:///home/alexr/ter-vd-platform/docs/ONBOARDING_VD_SUSPENSION.md)
- [Flujo de Releases y Tags](file:///home/alexr/ter-vd-platform/docs/RELEASE_WORKFLOW.md)
