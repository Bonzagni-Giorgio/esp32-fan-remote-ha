# Capturing & Replaying 433.92 MHz Remote Codes

## RF Protocol Overview

The ceiling fan remote (`FF2016-16T4`) transmits fixed **433.92 MHz ASK/OOK**
codes compatible with **RCSwitch protocol 6 (32-bit)**.

In this repository, every button is captured and replayed as **raw microsecond
timings** (`remote_receiver` with `dump: raw` and `tolerance: 50%`, replayed via
`remote_transmitter.transmit_raw`). Raw replay proved rock-solid across all 15
mapped buttons. (`remote_transmitter.transmit_rc_switch_raw` is a valid
alternative for RCSwitch protocol 6 codes if you prefer decoded 32-bit hex
values over raw arrays.)

## Key Lesson: CC1101 TX/RX Switching

By default, ESPHome's `cc1101` component stays in **RX mode**. Calling
`remote_transmitter.transmit_raw` toggles `GPIO27` (`GDO0`), but **nothing is
radiated over the air** unless the radio is switched into TX mode for the burst
and returned to RX mode afterwards:

```yaml
cc1101:
  id: radio
  cs_pin: GPIO21
  frequency: 433.92MHz
  modulation_type: ASK/OOK
  symbol_rate: 5000

remote_transmitter:
  pin: GPIO27
  carrier_duty_percent: 100%
  on_transmit:
    then:
      - cc1101.begin_tx: radio
  on_complete:
    then:
      - cc1101.begin_rx: radio
```

## Frame Structure & Capture Workflow

1. Enable `remote_receiver` on `GPIO4` with `dump: raw` and `tolerance: 50%`.
2. Hold the physical remote near the CC1101 antenna and press a button once while
   streaming ESPHome logs (`esphome logs esphome/fan-remote.yaml`).
3. Each press emits roughly **5 repeated frames** separated by an inter-frame gap
   of about **`-8900` µs** (`~8.9 ms`).
4. The final frame in a log dump is frequently truncated when the receiver buffer
   closes. Drop the partial trailing frame and keep only complete frames.
5. In [`esphome/fan-remote.yaml`](../esphome/fan-remote.yaml), buttons 1–3
   (`Luce ON/OFF`, `Fan ON/OFF`, `Luce gialla`) retain 5 captured frames, while
   buttons 4–15 use a single clean frame (`65` timings); both work reliably with
   `repeat: count: 2`.

## Cleaning Logs with `tools/clean_raw.py`

Paste the raw ESPHome log lines into [`tools/clean_raw.py`](../tools/clean_raw.py)
to strip `[hh:mm:ss.mmm][I][remote.raw:NNN]:` prefixes, verify alternating
`+`/`-` signs, split on the `~-8900` gap, and drop the incomplete trailing frame:

```bash
# Keep all complete frames wrapped in a repeat: count: 2 YAML block
pbpaste | python3 tools/clean_raw.py

# Or extract only the first complete frame with repeat count 2
pbpaste | python3 tools/clean_raw.py --single-frame --repeat 2
```

## Captured Buttons & Home Assistant Entity Slugs

| # | ESPHome Button Name | Home Assistant Entity ID | Notes |
| --- | --- | --- | --- |
| 1 | `Luce ON/OFF` | `button.hub_camera_luce_on_off` | 5 frames × `repeat: 2` |
| 2 | `Fan ON/OFF` | `button.hub_camera_fan_on_off` | 5 frames × `repeat: 2` |
| 3 | `Luce gialla` | `button.hub_camera_luce_gialla` | 5 frames × `repeat: 2` |
| 4 | `Luce bianca` | `button.hub_camera_luce_bianca` | 1 frame × `repeat: 2` |
| 5 | `Luce blu` | `button.hub_camera_luce_blu` | 1 frame × `repeat: 2` |
| 6 | `Luce -` | `button.hub_camera_luce` | **Slug collision** (see below) |
| 7 | `Luce +` | `button.hub_camera_luce_2` | **Slug collision** (see below) |
| 8 | `Velocità 1` | `button.hub_camera_velocita_1` | 1 frame × `repeat: 2` |
| 9 | `Velocità 2` | `button.hub_camera_velocita_2` | 1 frame × `repeat: 2` |
| 10 | `Velocità 3` | `button.hub_camera_velocita_3` | 1 frame × `repeat: 2` |
| 11 | `Velocità 4` | `button.hub_camera_velocita_4` | 1 frame × `repeat: 2` |
| 12 | `Velocità 5` | `button.hub_camera_velocita_5` | 1 frame × `repeat: 2` |
| 13 | `2H` | `button.hub_camera_2h` | 2-hour timer |
| 14 | `4H` | `button.hub_camera_4h` | 4-hour timer |
| 15 | `8H` | `button.hub_camera_8h` | 8-hour timer |

> **Slug collision note**: Because ESPHome/Home Assistant strips `-` and `+` when
> generating entity IDs, `"Luce -"` became `button.hub_camera_luce` and
> `"Luce +"` became `button.hub_camera_luce_2`. The existing names are preserved
> here so existing automations and template entities keep working; clearer names
> (such as `Luce meno` / `Luce piu`) are listed in [Roadmap](roadmap.md).
>
> **Unmapped button**: The physical remote also has a center `F/R`
> (forward/reverse) button that has not been captured yet.
