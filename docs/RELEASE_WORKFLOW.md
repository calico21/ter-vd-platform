# Flujo de Releases y Versionado Sincronizado

Este documento describe cómo promover un vehículo desde borrador hasta una release congelada y sincronizada entre `ter-vd-lab/`, `vehicle-dynamics/` y `ter-vd-platform/`.

---

## 1. Ciclo de Vida de un Vehículo en SSOT

1. **Borrador (`"status": "draft"`):**
   - Se clona desde `_template` o un coche existente (`POST /api/v1/vehicles`).
   - Se iteran *hardpoints*, restricciones (`packaging_constraints.json`) y revisiones inmutables (`rev_0001`, `rev_0002`, ...).
   - Invisible para `export_to_godot.py`.
2. **Validado (`"status": "validated"`):**
   - Todos los tests de `kinematics_core` (`pytest tests/ -q`) y `validate_vehicle_ssot.py` pasan.
   - Se habilita `"godot_export_enabled": true` en `manifest.json`.
3. **Congelado (`"status": "frozen_release"`):**
   - El backend bloquea mutaciones directas con **HTTP `409 Conflict`**. Cualquier cambio posterior exige clonar a un nuevo borrador.

---

## 2. Publicar Configuración hacia `vehicle-dynamics`

```bash
cd ter-vd-lab
python3 scripts/export_to_godot.py --vehicle ter27_4wd --dry-run
python3 scripts/export_to_godot.py --vehicle ter27_4wd --apply
```
Esto escribe de forma atómica los JSON runtime y genera `export_manifest.json` con SHA-256 en `vehicle-dynamics/src/mirena_sim/Scenes/Vehicle/Config/vehicles/ter27_4wd/`.

---

## 3. Mergear PRs y Actualizar Punteros en `ter-vd-platform`

1. Abre y mergea el PR en `ter-vd-lab` (`main`) y en `vehicle-dynamics` (ej. rama de feature/cleanup → `main`).
2. Crea tags sincronizados en ambos submódulos (ej. `ter27-v2.1`):
   ```bash
   git -C ter-vd-lab tag -a ter27-v2.1 -m "Release ter27-v2.1"
   git -C vehicle-dynamics tag -a ter27-v2.1 -m "Release ter27-v2.1"
   ```
3. Actualiza los punteros de submódulo y `releases/ter27-baseline.json` (o nuevo `releases/ter27-v2.1.json`) en `ter-vd-platform/`:
   ```bash
   cd ter-vd-platform
   git add vehicle-dynamics ter-vd-lab releases/
   git commit -m "release(ter27-v2.1): sync vehicle-dynamics and ter-vd-lab pointers"
   git tag -a ter27-v2.1 -m "Platform release ter27-v2.1"
   ```
4. Verifica coherencia final con `python3 scripts/menu.py --doctor`.
