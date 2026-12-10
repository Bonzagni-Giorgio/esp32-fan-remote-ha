# Roadmap (Planned — Not Built Yet)

Everything below is **planned future work** and is **not implemented** in the
current `v0.1.0` build.

- **HLK-LD2410C 24 GHz mmWave Radar (`UART` `RX=GPIO16`, `TX=GPIO17`)**
  - Detect any person in the bedroom (even without a phone/watch or while
    stationary) and feed `binary_sensor.hub_camera_presenza`.
- **Apple Watch as Second ESPresense Source**
  - Enroll the watch IRK on the `ESP32-S3` ESPresense node and add its
    `mqtt_room` entity (`sensor.watch_presence`) to `binary_sensor.presenza_camera`.
- **Daylight Auto-Off Automation**
  - Automatically switch off `light.luce_ventilatore` when ambient lux stays
    above a second (higher) daylight threshold with hysteresis.
- **Custom 3D-Printed Enclosure (`3d/README.md`)**
  - Replace the yellow prototype ESP32 bumper with a full housing featuring an
    angled BH1750 light window facing away from the ceiling lamp, SMA antenna
    clearance, USB-C access, and space for the LD2410C radar.
- **Map Remaining `F/R` Remote Button**
  - Capture and add the center `F/R` (forward/reverse fan direction) button
    visible on the physical `FF2016-16T4` remote.
- **Cleaner ESPHome Button Names (Fix Slug Collision)**
  - Rename `"Luce -"` and `"Luce +"` (for example to `"Luce meno"` and
    `"Luce piu"`) so Home Assistant no longer generates `button.hub_camera_luce`
    and `button.hub_camera_luce_2` — coordinated with updating the HA package.
- **Voice Control + Wall/Desk Tablet Dashboard**
  - Repurpose an old Android tablet as a dedicated bedroom dashboard and add
    local/HA voice control.
