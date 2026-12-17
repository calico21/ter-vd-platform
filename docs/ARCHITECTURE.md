# Arquitectura de la Plataforma (`ter-vd-platform`)

## 1. Separación de Responsabilidades

`ter-vd-platform` actúa como superproyecto Git ligero que fija versiones compatibles de dos repositorios independientes:

1. **`vehicle-dynamics/` (Driverless & Simulación):**
   - Contiene exclusivamente Godot 4 (`src/mirena_sim/`), paquetes ROS 2 (`src/mirena_*`) y el submódulo anidado `src/rclgd`.
   - No depende de Python R&D (`kinematics_core`, `vd_correlation_lab`, FastAPI ni React) para compilar ni ejecutar los tests de física/ROS.
2. **`ter-vd-lab/` (I+D Dinámica Vehicular, Cinemática y Control):**
   - **SSOT (`vehicles/`):** fuente única de verdad de parámetros de vehículo, *hardpoints* 3D (`ISO 8855`, metros), restricciones de *packaging* y setups.
   - **Motor puro (`kinematics_core/`):** solver 6-DOF $SE(3)$ con Jacobiano analítico, diferenciación implícita exacta (IFT), equilibrio estático de Plücker $6\times 6$, barridos 1D/2D, KPIs, sensibilidad y Monte Carlo.
   - **Backend (`api/`):** FastAPI `/api/v1/...` con caché SHA-256, SQLite WAL (`outputs/lab_index.db`), receptor UDP en vivo y WebSocket.
   - **Frontend (`frontend/`):** React + TypeScript + Vite. Regla estricta: cero matemática física o cinemática en TypeScript/Three.js; solo renderiza coordenadas, vectores y métricas devueltas por Python.

---

## 2. Contratos de Datos Entre Repositorios

### A. Puente Estático (`export_to_godot.py` → `export_manifest.json`)
- El único camino autorizado para publicar parámetros validados hacia `vehicle-dynamics/` es `ter-vd-lab/scripts/export_to_godot.py`.
- Bloquea vehículos con `"status": "draft"` (salvo `--allow-draft`), filtra exclusivamente archivos runtime de Godot, copia localmente la calibración de sensores si aplica y genera `export_manifest.json` con:
  - `source_git_commit`, `exported_at_utc`, `source_status`
  - `sha256` y tamaño en bytes de cada archivo exportado.

### B. Puente de Telemetría en Tiempo Real (UDP `schema_version: 1`)
- `TelemetryUdpSender.gd` (desactivado por defecto en Godot) emite paquetes JSON compactos *fire-and-forget* por UDP (puerto `9876`, 50–60 Hz por defecto, tope 100 Hz) en sistema **ISO 8855 / ROS REP-103** (`+X` adelante, `+Y` izquierda, `+Z` arriba), unidades **SI** y orden `[FL, FR, RL, RR]`.
- Incluye `schema_version: 1`, `seq`, `t_sim_s`, `vehicle_id`, `setup_name`, `export_sha256`, `lap_number`, `dist_m`, `pos_ros`, chasis, 4 esquinas (`delta_z_m`, `fz_n`, `fx_n`, `fy_n`, `alpha_rad`, `kappa`, etc.), aero, HV y ECU TV.
- `api/services/live_telemetry.py` ingiere el flujo en un buffer circular, segmenta vueltas automáticamente y lo expone en `/api/v1/live/...` y `WebSocket /api/v1/live/ws`.

---

## 3. Red Windows ↔ WSL2

- **Backend FastAPI (`api/`) y Godot (`vehicle-dynamics/`)** corren típicamente en **WSL2/Linux**.
- **Frontend (`frontend/`)** se ejecuta en navegador nativo de **Windows** (GPU nativa sin WSLg).
- Vite en `frontend/vite.config.ts` expone proxy para `/api` (con `ws: true`) hacia `http://localhost:8000`, permitiendo que `VITE_API_BASE_URL` y `VITE_WS_URL` funcionen de forma transparente entre Windows y WSL2.

---

## 4. Por Qué `datasets/` Queda Fuera de Git

`datasets/` (ensayos Calspan TTC R20/R25B, logs CAN crudos y rosbags) ocupa cientos de MB o varios GB binarios. Mantenerlo en `.gitignore` y referenciado mediante `DATASETS_DIR=../datasets` evita inflar el historial Git de `ter-vd-lab` y permite a cada desarrollador descargar solo los conjuntos que necesite.
