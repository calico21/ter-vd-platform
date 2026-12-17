# Onboarding: Equipo Driverless y ROS 2

Si solo trabajas en el simulador Godot 4, ROS 2 o control autónomo, **no necesitas** clonar `ter-vd-lab/` ni instalar sus dependencias Python/Node.

## 1. Clonar e Inicializar Solo `vehicle-dynamics`

```bash
git clone <URL_TER_VD_PLATFORM>
cd ter-vd-platform
./scripts/setup.sh --only vehicle-dynamics
```

Esto ejecuta `git submodule update --init --recursive -- vehicle-dynamics`, descargando también el submódulo anidado **`vehicle-dynamics/src/rclgd`**.

Si clonaste directamente el repo hijo:
```bash
git clone --recurse-submodules -b chore/godot-only-cleanup-pr https://github.com/calico21/ter27-vehicle-dynamics.git
```

## 2. Ejecutar la Suite Headless de Godot

```bash
cd vehicle-dynamics
godot --headless --path src/mirena_sim -s ../../tests/run_tests.gd
```

Deberías ver **34 suites** en verde (`891/891` aserciones). Si `ter-vd-lab/` no está presente, las pruebas de integración de menú LTS omiten automáticamente las rutas externas opcionales.

## 3. Arrancar Godot con o sin Telemetría UDP hacia `ter-vd-lab`

- **Modo normal Driverless (cero overhead):** `TelemetryUdpSender.gd` está **desactivado por defecto** y no abre ningún socket.
- **Modo telemetría en vivo hacia `ter-vd-lab` (`UDP 9876`):**
  ```bash
  godot --path vehicle-dynamics/src/mirena_sim -- --telemetry-udp=127.0.0.1:9876 --telemetry-udp-hz=60
  ```
  También puedes usar la variable de entorno `TER_TELEMETRY_UDP=127.0.0.1:9876` o la opción 3 de `python3 scripts/menu.py`.
