# Automations & Logic

Three automations in [`homeassistant/automations/`](../homeassistant/automations)
coordinate lighting, fan shutoff, and manual override protection.

## Decision Flowchart

```mermaid
flowchart TD
  T1["Trigger: Lux < threshold for 5s<br/>OR presenza_camera -> on"] --> C1{"presenza_camera == on<br/>AND luce_auto_bloccata == off<br/>AND lux < threshold?"}
  C1 -- "No" --> Stop1["Do nothing"]
  C1 -- "Yes" --> Time{"Time between<br/>23:00 and 07:00?"}
  Time -- "Yes" --> Desk["Turn on light.scrivania<br/>(if off)"]
  Time -- "No" --> Main["Turn on light.luce_ventilatore<br/>(if off)"]

  T2["Trigger: Either light<br/>on -> off"] --> C2{"presenza_camera == on?"}
  C2 -- "Yes" --> Lock["Set luce_auto_bloccata = on<br/>(prevents lux-drop re-trigger)"]
  C2 -- "No" --> Stop2["Do nothing"]

  T3["Trigger: presenza_camera -> off<br/>for 10s (after 3m delay_off)"] --> Unlock["Reset luce_auto_bloccata = off"]
  Unlock --> OffLoop["Turn off light.luce_ventilatore,<br/>light.scrivania, fan.ventilatore<br/>(only if assumed 'on')"]
```

## 1. Turn On When Dark & Occupied

File: [`homeassistant/automations/camera_turn_on.yaml`](../homeassistant/automations/camera_turn_on.yaml)

- **Triggers**:
  - `sensor.hub_camera_luminosita` `numeric_state` below
    `input_number.luce_soglia_accensione` for `00:00:05`, **OR**
  - `binary_sensor.presenza_camera` `state` transitions to `"on"`.
- **Conditions**:
  - `binary_sensor.presenza_camera` is `"on"`
  - `input_boolean.luce_auto_bloccata` is `"off"`
  - `sensor.hub_camera_luminosita` is below
    `input_number.luce_soglia_accensione`
- **Actions**:
  - Between `23:00:00` and `07:00:00`: turn on `light.scrivania` (if `off`).
  - Outside night hours: turn on `light.luce_ventilatore` (if `off`).

### Recommended Tuning Options

- **Presence stability (`for: "00:00:15"`)**: The exported automation triggers
  immediately when `binary_sensor.presenza_camera` becomes `"on"`. Adding
  `for: "00:00:15"` on that trigger is recommended to ignore brief BLE glitches
  when someone walks past outside the room.
- **Instant vs. delayed presence condition**: `binary_sensor.presenza_camera` has
  `delay_off: "00:03:00"`. If lux drops right after you actually left (during the
  3-minute hold window), checking an instant presence sensor (such as `state`
  of `sensor.phone_presence == 'bedroom'` or future radar) in the condition block
  prevents turning the light on in an empty room.

## 2. Turn Off Everything When Empty

File: [`homeassistant/automations/camera_turn_off_empty.yaml`](../homeassistant/automations/camera_turn_off_empty.yaml)

- **Trigger**: `binary_sensor.presenza_camera` stays `"off"` for `00:00:10`
  (on top of its `00:03:00` `delay_off`).
- **Actions**:
  1. Turn off `input_boolean.luce_auto_bloccata` so future arrivals work normally.
  2. Conditionally turn off `light.luce_ventilatore`, `light.scrivania`, and
     `fan.ventilatore` **only if Home Assistant believes they are `'on'`**
     (avoids blindly toggling a one-way RF fan/light into the opposite state).

## 3. Manual Override Latch

File: [`homeassistant/automations/camera_manual_override.yaml`](../homeassistant/automations/camera_manual_override.yaml)

- **Trigger**: `light.luce_ventilatore` or `light.scrivania` changes `from: "on"`
  `to: "off"`.
- **Condition**: `binary_sensor.presenza_camera` is `"on"`.
- **Action**: Sets `input_boolean.luce_auto_bloccata` to `"on"`, stopping
  Automation 1 from turning the light back on until you leave the room.

## 4. Optional Daylight Auto-Off (Planned)

Turning the light off automatically when daylight stays above a second (higher)
lux threshold with hysteresis is documented in [Roadmap](roadmap.md).
