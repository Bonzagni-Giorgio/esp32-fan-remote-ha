# Home Assistant Integration

Because the 433.92 MHz ceiling fan remote has no return channel, Home Assistant
tracks **assumed state** in helper entities and exposes native `fan`, `light`,
`binary_sensor`, and `button` entities using modern `template:` syntax.

## Files & Secrets

- Package: [`homeassistant/packages/fan_light_camera.yaml`](../homeassistant/packages/fan_light_camera.yaml)
- Automations: [`homeassistant/automations/`](../homeassistant/automations)
- Dashboard view: [`homeassistant/dashboard/camera.yaml`](../homeassistant/dashboard/camera.yaml)

In your Home Assistant `secrets.yaml`, define the two secrets referenced by the
`mqtt_room` sensor:

```yaml
espresense_device_id: "irk:YOUR_ENROLLED_PHONE_IRK"
espresense_state_topic: "espresense/devices/YOUR_DEVICE_TOPIC"
```

## Assumed-State Helpers

| Entity | Type | Range / Role |
| --- | --- | --- |
| `input_boolean.ventilatore_on` | `input_boolean` | Assumed fan power state |
| `input_boolean.luce_on` | `input_boolean` | Assumed main light power state |
| `input_boolean.luce_auto_bloccata` | `input_boolean` | Latches manual light-off override until room is empty |
| `input_number.ventilatore_velocita` | `input_number` | Last fan speed (`0`–`5`, step `1`) |
| `input_number.luce_livello` | `input_number` | Tracked brightness step (`1`–`17`; lamp has ~16 clicks min→max) |
| `input_number.luce_soglia_accensione` | `input_number` | Lux turn-on threshold (`min: 0`, `max: <MAX>`, `step: <STEP>`, `unit_of_measurement: lx`; tuned around `25–100` lx, originally created from the HA UI) |

## Template Entities

All template entries use modern `template:` YAML syntax with **2-space list
indentation** (`  - fan:`, `  - binary_sensor:`, `  - light:`, `  - button:`).

### `fan.ventilatore`

- `speed_count: 5` (`percentage = speed * 20`, or `0` when off).
- `turn_on` presses `button.hub_camera_velocita_{{ n }}` (defaulting to speed `1`
  if stored speed was `0`) and updates helpers.
- `set_percentage` maps percentage (`0–100%`) to `1..5` and presses the
  corresponding speed button directly.
- `turn_off` presses `button.hub_camera_fan_on_off` and clears
  `input_boolean.ventilatore_on`.

### `light.luce_ventilatore`

- Exposes a 17-step brightness slider (`1..17` mapped to `0..255`).
- Moving the brightness slider in Home Assistant invokes `set_level` directly
  without calling `turn_on`. Therefore, `set_level` checks
  `input_boolean.luce_on`: if `'off'`, it first presses
  `button.hub_camera_luce_on_off`, waits `500 ms`, and then steps brightness.
- Brightness changes repeat `button.hub_camera_luce_2` (`Luce +`) or
  `button.hub_camera_luce` (`Luce -`) by `|target - current|` with a `400 ms`
  delay between presses.

### `binary_sensor.presenza_camera`

- `device_class: occupancy` with `delay_off: "00:03:00"`.
- Combines three sources (`OR`):
  1. `binary_sensor.hub_camera_presenza` (planned LD2410C radar)
  2. `sensor.phone_presence == 'bedroom'` (ESPresense `mqtt_room`)
  3. `sensor.watch_presence == 'bedroom'` (planned Apple Watch ESPresense)

### Template Buttons

Six helper buttons wrap toggles and stepped adjustments (`button.luce_toggle`,
`button.ventilatore_toggle`, `button.luce_piu`, `button.luce_meno`,
`button.ventola_piu`, `button.ventola_meno`) so dashboard controls keep
`input_number` helpers in sync.

## Neutral Entity Mapping

To avoid publishing personal device names in the repository, neutral entity IDs
are used in YAML:

| Repository Entity ID | Purpose | Replace With in Your HA |
| --- | --- | --- |
| `sensor.phone_presence` | Primary phone `mqtt_room` sensor | Your phone's `mqtt_room` entity |
| `sensor.watch_presence` | Optional watch `mqtt_room` sensor | Your watch's `mqtt_room` entity |
| `light.scrivania` | Secondary night-time desk lamp | Your desk lamp `light.*` entity |

## Dashboard Design

[`homeassistant/dashboard/camera.yaml`](../homeassistant/dashboard/camera.yaml)
builds a native-looking Lovelace view (`title: Camera`) from:

- Side-by-side `tile` cards for `light.luce_ventilatore` (`light-brightness`
  feature) and `fan.ventilatore` (`fan-speed` feature).
- Icon-only `-` / `+` button rows directly under each slider for single-step
  fine adjustments.
- A 3-column colour tile grid (`Gialla` in `amber`, `Bianca` in `grey` because
  white icons disappear on light cards, `Blu` in `blue`).
- A 3-column timer tile grid (`2 ore`, `4 ore`, `8 ore`).
- Presence status card (`sensor.phone_presence`) and night desk lamp (`light.scrivania`).
