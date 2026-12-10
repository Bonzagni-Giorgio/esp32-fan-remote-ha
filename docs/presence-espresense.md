# Room Presence with ESPresense

Room-level BLE tracking is handled by a **separate ESPresense node** (not wired
to the main ESP32 + CC1101 bridge board).

## Node Configuration

| Setting | Value | Notes |
| --- | --- | --- |
| Hardware | `ESP32-S3` dev board | Standalone USB-powered node |
| Firmware | ESPresense `v4.0.6` | Reports over Wi-Fi / MQTT |
| Room name | `bedroom` | Must match template condition `'bedroom'` |
| `Max Distance` | `3.0 m` | Limits bleed-through from adjacent rooms / floor below |
| `Absorption` | `2.7` | Path-loss exponent tuned for room walls |
| Phone tracking | BLE **IRK** | Enrolled from the ESPresense node web UI |

## Home Assistant `mqtt_room` Sensor

In [`homeassistant/packages/fan_light_camera.yaml`](../homeassistant/packages/fan_light_camera.yaml):

```yaml
sensor:
  - platform: mqtt_room
    device_id: !secret espresense_device_id
    name: "Phone Presence"
    state_topic: !secret espresense_state_topic
    timeout: 10
    away_timeout: 30
```

- State equals the configured room name (`bedroom`) when detected within
  `Max Distance`, or `not_home` after `away_timeout` (`30 s`).
- `binary_sensor.presenza_camera` wraps this sensor with `delay_off: "00:03:00"`
  so brief BLE advertisement gaps when the phone is locked or idle do not turn
  the room lights off mid-stay.

## Tuning & Anti-Flapping Notes

- **Inspect raw MQTT traffic**: Subscribe to `espresense/devices/#` (for
  example via MQTT Explorer or Home Assistant's MQTT integration) to see actual
  RSSI-derived distances and confirm which node reports the closest reading.
- **Noisy readings from other floors/rooms**: A single noisy RSSI spike within
  `Max Distance` (such as from the floor below) can falsely mark `bedroom` as
  occupied. Lower `Max Distance` (currently `3.0 m`) or raise `Absorption`
  (`2.7`), and add a `for:` duration on presence triggers or a second source.
- **Multi-source roadmap**: Combining the phone IRK with an **Apple Watch** and
  a wired **LD2410C mmWave radar** (`UART` `GPIO16`/`GPIO17`) is planned in
  [Roadmap](roadmap.md) so presence works even without carrying a phone.
