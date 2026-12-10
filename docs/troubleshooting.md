# Troubleshooting & Lessons Learned

Real issues encountered while building and tuning this system.

## 1. CC1101 Pulses on `GPIO27` but Radiates Nothing

- **Symptom**: ESPHome logs show `transmit_raw` running and an oscilloscope/logic
  analyzer sees pulses on `GPIO27`, yet the ceiling fan never responds.
- **Cause**: The CC1101 component stays in **RX mode** by default.
- **Fix**: Give `cc1101` an `id` (`radio`) and hook `remote_transmitter` with:
  - `on_transmit: cc1101.begin_tx: radio`
  - `on_complete: cc1101.begin_rx: radio`

## 2. `numeric_state` Triggers Only Fire on Crossing

- **Symptom**: You enter the dark room (`lux < threshold` already), or reboot HA
  while it is dark, and the lux trigger never fires.
- **Cause**: Home Assistant `numeric_state` triggers fire **only when the value
  crosses from above the threshold to below it**, not while it remains below.
- **Fix**: Pair the `numeric_state` trigger with a presence-entry trigger (`to: "on"`)
  and duplicate both the presence check and the `numeric_state` lux check in
  `conditions:`.

## 3. Turning the Lamp Off Immediately Turns It Back On

- **Symptom**: Switching off `light.luce_ventilatore` while in the room drops the
  BH1750 reading below `luce_soglia_accensione`, and 5 seconds later the
  automation turns the lamp right back on.
- **Cause**: The BH1750 sees the ceiling lamp's own light.
- **Fix**:
  1. Software: `camera_manual_override.yaml` latches
     `input_boolean.luce_auto_bloccata` whenever you turn off a light while the
     room is occupied, cleared only when you leave.
  2. Hardware (planned enclosure): orient the BH1750 light window **away from
     the ceiling lamp** toward indirect room/window light.

## 4. BLE Presence Flaps or Triggers from Another Floor

- **Symptom**: Lights turn off while sitting still, or turn on when someone is on
  the floor below.
- **Causes**: Phones throttle BLE advertisements when locked/idle; conversely, a
  single noisy RSSI sample can briefly place a device inside `Max Distance`.
- **Fix**:
  - Use `delay_off: "00:03:00"` on `binary_sensor.presenza_camera`.
  - Add `for: "00:00:15"` on the automation presence trigger (recommended tuning).
  - Inspect raw distances on `espresense/devices/#` and tune `Max Distance`
    (`3.0 m`) and `Absorption` (`2.7`) on the ESPresense node.
  - Add a second presence source (Apple Watch or LD2410C mmWave radar).

## 5. Home Assistant `template:` YAML Indentation & Reload Traps

- **Symptom**: Template entities silently fail to load or throw `Invalid config
  for 'template'`.
- **Causes**:
  - Modern `template:` expects 2-space list indentation (`  - light:`,
    `  - button:`). A 1-space misalignment breaks parsing.
  - Adding a **new template entity platform** (e.g., adding `- button:` when
    only `- fan:` existed) requires a **full Home Assistant restart**, not just
    *Reload Template Entities*.

## 6. Slider Brightness Moves Do Not Turn On the Light

- **Symptom**: Dragging the `light.luce_ventilatore` brightness slider while the
  light is off updates the slider or steps brightness without turning the bulb on.
- **Cause**: Home Assistant invokes `set_level` directly on brightness changes,
  skipping `turn_on`.
- **Fix**: `set_level` in `fan_light_camera.yaml` explicitly checks
  `input_boolean.luce_on == 'off'` and presses `button.hub_camera_luce_on_off`
  (followed by a `500 ms` delay) before sending brightness steps.

## 7. Sensor Refresh Load

- Polling the BH1750 every `2s` with `filters: - delta: 1.0` keeps updates silent
  whenever ambient lux changes by less than `1.0` lx and **does not overload
  Home Assistant**.

## 8. When Automations Do Not Fire: Quick Checklist

1. Confirm all entity IDs exist in **Developer Tools → States** (especially
   `button.hub_camera_*`, `input_number.luce_soglia_accensione`, and
   `sensor.phone_presence`).
2. Check helper states (`input_boolean.luce_auto_bloccata` stuck `on`, or
   `input_boolean.luce_on` out of sync with the physical lamp).
3. Open **Settings → Automations → Traces** to see which trigger fired and
   which condition evaluated `false`.
