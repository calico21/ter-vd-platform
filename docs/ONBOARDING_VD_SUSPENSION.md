# Onboarding: Equipo de Dinámica Vehicular, Suspensión y Control

Puedes trabajar al 100 % en `ter-vd-lab/` **sin instalar Godot 4 ni ROS 2**.

## 1. Clonar e Inicializar Solo `ter-vd-lab`

```bash
git clone <URL_TER_VD_PLATFORM>
cd ter-vd-platform
./scripts/setup.sh --only ter-vd-lab
```

## 2. Estructura de `ter-vd-lab/`

- **`vehicles/` (SSOT):** cada coche (`ter26_rwd/`, `ter27_4wd/`, `_template/`) contiene `manifest.json`, `hardpoints_3d.json`, `packaging_constraints.json`, `compliance.json`, subsistemas (`vehicle.json`, `suspension.json`, `steering.json`, `tires.json`, `brakes.json`, `powertrain.json`, `aero.json`) y `setups/`.
- **`kinematics_core/`:** solver 3D exacto 6-DOF, Plücker $6\times 6$, IFT, barridos 1D/2D, KPIs, sensibilidad, Monte Carlo y exportación B-Spline $C^2$.
- **`vd_correlation_lab/`:** modelos 14-DOF (`ter26_high_fidelity_model.py`, `vehicle_14dof_casadi.py`), MF6.2+PINN, Torque Vectoring y LTS.
- **`api/`:** servidor FastAPI (`/api/v1/...`) con caché SHA-256 y SQLite (`outputs/lab_index.db`).
- **`frontend/`:** workbench React + TypeScript + Vite (navegador Windows).

## 3. Comandos Esenciales

```bash
cd ter-vd-lab

# Validar todos los vehículos SSOT
python3 scripts/validate_vehicle_ssot.py

# Ejecutar tests de infraestructura, solver 3D, paridad y API
pytest tests/ -q

# Arrancar FastAPI (puerto 8000) + Vite (puerto 5173)
./scripts/dev.sh
```

## 4. Previsualizar Exportación a Godot (`--dry-run`)

Antes de publicar cambios aprobados hacia `../vehicle-dynamics`:
```bash
python3 scripts/export_to_godot.py --vehicle ter27_4wd --dry-run
# Solo cuando esté validado y se disponga del submódulo vehicle-dynamics:
python3 scripts/export_to_godot.py --vehicle ter27_4wd --apply
```
Los vehículos con `"status": "draft"` quedan bloqueados automáticamente para no contaminar Driverless.
