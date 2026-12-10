# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-08

### Added

- Sanitized ESPHome firmware configuration (`esphome/fan-remote.yaml`) for
  ESP32-WROOM-32D + CC1101 (433.92 MHz ASK/OOK) + BH1750 (`0x23`), including
  all 15 captured remote buttons and TX/RX mode switching hooks.
- Home Assistant package (`homeassistant/packages/fan_light_camera.yaml`) with
  assumed-state helpers, `fan.ventilatore`, `light.luce_ventilatore`,
  `binary_sensor.presenza_camera`, template buttons, and `mqtt_room` config.
- Three sanitized bedroom automations (`homeassistant/automations/`): turn on
  by lux/presence (with night desk-lamp routing), turn off when empty, and
  manual-override lock.
- Native Lovelace tile dashboard (`homeassistant/dashboard/camera.yaml`).
- Python CLI helper (`tools/clean_raw.py`) and `pytest` suite to clean
  ESPHome `remote_receiver` raw dump logs into YAML arrays.
- Full bilingual documentation (`README.md`, `README.it.md`, and `docs/`),
  hardware BOM (`hardware/BOM.md`), planned `3d/` enclosure skeleton, Cirkit
  wiring diagram, and EXIF-stripped hardware/dashboard photos.
- GitHub Actions CI workflow running `yamllint`, `esphome config`, and `pytest`.
