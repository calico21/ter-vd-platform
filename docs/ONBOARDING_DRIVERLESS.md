# Onboarding: Driverless Team

1. Clone only `vehicle-dynamics/` via `./scripts/setup.sh --only vehicle-dynamics`.
2. Run headless verification: `godot --headless --path src/mirena_sim -s ../../tests/run_tests.gd`.
3. `TelemetryUdpSender.gd` is **disabled by default** (zero overhead). Enable only when streaming to `ter-vd-lab` via `--telemetry-udp=127.0.0.1:9876`.
