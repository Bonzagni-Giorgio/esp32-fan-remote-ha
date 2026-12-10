# ESP32 433.92 MHz Fan & Light Bridge for Home Assistant

[English](README.md) | [Italiano](README.it.md)

[![ESPHome](https://img.shields.io/badge/ESPHome-2026.4%2B-blue?logo=esphome)](https://esphome.io/)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-Dashboard%20%26%20Automations-41BDF5?logo=homeassistant)](https://www.home-assistant.io/)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-green.svg)](LICENSE)
[![Hardware License: CC BY-SA 4.0](https://img.shields.io/badge/Hardware%20%26%20Docs-CC%20BY--SA%204.0-lightgrey.svg)](LICENSE-HARDWARE.md)
[![CI](https://img.shields.io/github/actions/workflow/status/TODO_USER/esp32-fan-remote-ha/ci.yml?label=CI)](.github/workflows/ci.yml)

> **Project Status**: Working hardware prototype & Home Assistant integration (`v0.1.0`). The yellow sleeve visible in photos is a **minimal prototype bumper**; a dedicated 3D-printed enclosure is **planned** (see [`3d/README.md`](3d/README.md)).

An inexpensive **ESP32-WROOM-32D + CC1101** sub-GHz bridge that captures and replays the **433.92 MHz ASK/OOK** remote of a ceiling fan with dimmable/multi-colour light into **Home Assistant**, paired with an I2C **BH1750** ambient light sensor, a native tile dashboard, dark-room/presence automations, and BLE room presence via a separate **ESPresense** node.

![Physical remote next to the wired ESP32, CC1101, and BH1750 prototype](docs/images/01-hero.jpg)

## Features

- **Full 433.92 MHz remote replay**: 15 captured buttons (Fan ON/OFF, Speed 1–5, Light ON/OFF, Light `+/-`, Yellow/White/Blue presets, `2H`/`4H`/`8H` timers).
- **Reliable raw RF capture & replay**: `remote_receiver` (`dump: raw`, 50% tolerance) + `remote_transmitter.transmit_raw` (`repeat: count: 2`) with explicit `cc1101.begin_tx` / `cc1101.begin_rx` mode switching.
- **Real-time ambient illuminance**: BH1750FVI (`0x23`) sampled every `2s` with a `delta: 1.0` lx filter to avoid flooding Home Assistant.
- **Native Home Assistant entities**: Modern `template:` `fan.ventilatore` (5 speeds), `light.luce_ventilatore` (17 brightness steps), `binary_sensor.presenza_camera`, and helper buttons backed by assumed-state helpers.
- **Presence & lux automations**: Auto-on when dark and occupied (routing to a desk lamp between `23:00` and `07:00`), auto-off when empty, and a manual-override latch when you switch a light off yourself.
- **Raw capture CLI tool**: [`tools/clean_raw.py`](tools/clean_raw.py) strips ESPHome log prefixes, splits frames on `~-8900` µs gaps, drops incomplete trailing frames, checks sign alternation, and outputs YAML.

## Architecture

```mermaid
flowchart LR
  Phone["Phone (BLE IRK)"] -. "BLE" .-> ESPres["Separate ESP32-S3<br/>ESPresense v4.0.6"]
  ESPres -->|"MQTT (espresense/devices/#)"| HA["Home Assistant<br/>Helpers, Templates, Automations"]
  BH["BH1750 (I2C 0x23)"] -->|"Lux (2s, delta 1.0)"| ESP["ESP32-WROOM-32D<br/>(HW-394, ESPHome)"]
  ESP <-->|"Native API"| HA
  ESP <-->|"SPI + GDO0/GDO2"| CC["CC1101 433 MHz<br/>(3.3 V ONLY)"]
  CC -->|"433.92 MHz ASK/OOK (1-way)"| Fan["Ceiling Fan & Light<br/>(FF2016-16T4)"]
```

See [Architecture](docs/architecture.md) for the full topology.

## Hardware & BOM

| Component | Exact Specification | Notes |
| --- | --- | --- |
| Microcontroller | **ESP32-WROOM-32D DevKit** (`HW-394`, USB-C, 30-pin; shield `ESP-32D WIFI+BT N4XX`) | Arduino framework, ESPHome `>= 2026.4.0` |
| Sub-GHz Radio | **CC1101 433 MHz** module with SMA whip antenna | **3.3 V ONLY** — `433.92MHz`, `ASK/OOK`, `symbol_rate: 5000` |
| Light Sensor | **BH1750FVI** breakout (GY-302 style, white dome diffuser) | I2C `0x23` (`ADDR` unconnected) |
| Presence Node *(separate)* | **ESP32-S3** running **ESPresense `v4.0.6`** | Not wired to the main board; MQTT room `bedroom` (`Max Distance 3.0 m`, `Absorption 2.7`) |
| Target Remote | `FF2016-16T4` (`XIN HUI A. A. ELECTRONICS LTD.`, `DC MOTOR`, 2× AAA) | 15 of 16 buttons mapped (`F/R` planned) |

Full parts table: [`hardware/BOM.md`](hardware/BOM.md) | Deep dive: [Hardware & Wiring](docs/hardware.md)

## Wiring

![Cirkit Designer wiring diagram of ESP32-WROOM-32D, CC1101 433 MHz module, and BH1750 light sensor](docs/images/wiring.png)

- **Cirkit Designer project**: `TODO(user)`
- **How to read this diagram**: The exported Cirkit diagram has no text labels. Center is the 30-pin **ESP32-WROOM-32D** (`HW-394`, USB at bottom); left is the **CC1101** module (SMA connector at bottom); right is the **BH1750FVI** breakout. Use the verified pin table below as the authoritative connection reference:

| Signal | ESP32 Pin | Notes |
| --- | --- | --- |
| `CC1101 VCC` / `BH1750 VCC` | `3V3` | Shared `3V3` pin (**3.3 V only**) |
| `CC1101 GND` / `BH1750 GND` | `GND` | Shared ground |
| `CC1101 SCK` | `GPIO18` | SPI clock |
| `CC1101 MOSI (SI)` | `GPIO23` | SPI MOSI |
| `CC1101 MISO (SO)` | `GPIO22` | Remapped from default `GPIO19` |
| `CC1101 CSN` | `GPIO21` | SPI chip select |
| `CC1101 GDO0` (TX) | `GPIO27` | `remote_transmitter` output |
| `CC1101 GDO2` (RX) | `GPIO4` | `remote_receiver` input |
| `BH1750 SDA` / `SCL` | `GPIO32` / `GPIO33` | I2C (`scan: true`) |

## Quick Start

1. **Create your local ESPHome secrets** (keep `esphome/secrets.yaml` private — it is gitignored):

   ```yaml
   # esphome/secrets.yaml
   wifi_ssid: "YOUR_WIFI_SSID"
   wifi_password: "YOUR_WIFI_PASSWORD"
   static_ip: 192.0.2.50
   gateway: 192.0.2.1
   subnet: 255.255.255.0
   ```

2. **Flash ESPHome** onto the ESP32-WROOM-32D:

   ```bash
   esphome run esphome/fan-remote.yaml
   ```

3. **Capture your own remote (if different)**: Point your handset at the CC1101 antenna while running `esphome logs esphome/fan-remote.yaml`, then clean the log dump with [`tools/clean_raw.py`](tools/clean_raw.py):

   ```bash
   pbpaste | python3 tools/clean_raw.py --single-frame --repeat 2
   ```

4. **Load Home Assistant config**: Copy [`homeassistant/packages/fan_light_camera.yaml`](homeassistant/packages/fan_light_camera.yaml) into your HA `packages/` folder, add `espresense_device_id` and `espresense_state_topic` to HA `secrets.yaml`, replace neutral entities (`sensor.phone_presence`, `light.scrivania`) if needed, import [`homeassistant/automations/`](homeassistant/automations), and restart Home Assistant.
5. **Import the dashboard**: Create a new Lovelace view from [`homeassistant/dashboard/camera.yaml`](homeassistant/dashboard/camera.yaml).

<details>
<summary><strong>Dashboard Preview & Photo Gallery</strong> (click to expand)</summary>

| Compact Tile View | Prototype Overview |
| --- | --- |
| ![Home Assistant compact tile dashboard](docs/images/09-dashboard-compact.png) | ![Wired prototype with yellow bumper, CC1101, and domed BH1750](docs/images/02-prototype-overview.jpg) |

See [`docs/images/README.md`](docs/images/README.md) for all 11 processed assets and missing-shot placeholders.

</details>

## How Raw Capture & Replay Works

The fan remote sends fixed **RCSwitch protocol 6 (32-bit)** bursts at **433.92 MHz** (roughly 5 repeated frames separated by a `~-8900` µs gap). Because the final frame in a capture is often cut off, [`tools/clean_raw.py`](tools/clean_raw.py) drops the trailing partial frame and validates alternating signs.

Crucially, ESPHome keeps the CC1101 in **RX mode** by default: calling `remote_transmitter.transmit_raw` toggles `GPIO27` with **zero RF output** unless `on_transmit: cc1101.begin_tx: radio` and `on_complete: cc1101.begin_rx: radio` are configured.

<details>
<summary><strong>Mapped Buttons & Slug Collision Details</strong> (15 buttons, click to expand)</summary>

- **Buttons 1–3** (`Luce ON/OFF`, `Fan ON/OFF`, `Luce gialla`) keep 5 captured frames; **buttons 4–15** (`Luce bianca`, `Luce blu`, `Luce -`, `Luce +`, `Velocità 1–5`, `2H`, `4H`, `8H`) use a single clean frame. All transmit with `repeat: count: 2`.
- **Slug collision**: `"Luce -"` becomes `button.hub_camera_luce` and `"Luce +"` becomes `button.hub_camera_luce_2`. Kept as-is to preserve existing HA templates; renaming is on the roadmap.
- Full reference: [Capturing Remote Codes](docs/capturing-remote-codes.md).

</details>

## Automation Logic & Honest Limits

- **Automations** ([`docs/automations.md`](docs/automations.md)):
  1. **Turn on**: Lux `< input_number.luce_soglia_accensione` for `5 s` OR `binary_sensor.presenza_camera` transitions to `on` (with night routing `23:00–07:00` → `light.scrivania`).
  2. **Leave**: Room empty (`off` for `10 s` after `3 min` `delay_off`) → clear manual lock and turn off active lights/fan only if HA assumes they are `on`.
  3. **Manual override**: Turning off a light while occupied sets `input_boolean.luce_auto_bloccata` so the lux drop from switching off the lamp does not immediately turn it back on.
- **Known limits**:
  - **Assumed state only**: The RF link is one-way; pressing the physical handset will put Home Assistant's assumed state out of sync.
  - **BLE flapping**: Locked phones throttle BLE ads and noisy RSSI spikes can bleed from adjacent floors. Mitigated with `delay_off: 3 min`, tuned `Max Distance: 3.0 m` / `Absorption: 2.7`, and recommended `for: "00:00:15"` trigger stability (see [ESPresense Guide](docs/presence-espresense.md)).

## Short Lessons Learned

- `cc1101` needs `begin_tx` / `begin_rx` hooks on `remote_transmitter` to radiate anything.
- HA `numeric_state` triggers fire **only when crossing** the threshold, not when entering a room that is already dark.
- Moving a Lovelace brightness slider calls `set_level` directly without `turn_on`.
- Adding a new `template:` entity platform (`- button:`) requires a full HA restart, not just YAML reload.

Full write-up: [Troubleshooting & Lessons Learned](docs/troubleshooting.md)

## Roadmap

Planned work (not built yet — see [Roadmap](docs/roadmap.md)):

- **HLK-LD2410C mmWave radar** (`UART` `RX=GPIO16`, `TX=GPIO17`) for non-BLE occupancy.
- **Apple Watch** as a second ESPresense source (`sensor.watch_presence`).
- **Custom 3D enclosure** ([`3d/README.md`](3d/README.md)) with the BH1750 window aimed away from the ceiling lamp.
- **Daylight auto-off** above a second lux threshold, **mapping `F/R`**, clearer button names (fixing `luce` / `luce_2`), and an **Android tablet dashboard + voice control**.

## Documentation Index

- [Architecture](docs/architecture.md)
- [Hardware & Wiring](docs/hardware.md) & [`hardware/BOM.md`](hardware/BOM.md)
- [Capturing & Replaying Remote Codes](docs/capturing-remote-codes.md)
- [Home Assistant Integration](docs/home-assistant.md)
- [Presence with ESPresense](docs/presence-espresense.md)
- [Automations & Flowchart](docs/automations.md)
- [Troubleshooting & Lessons Learned](docs/troubleshooting.md)
- [Roadmap](docs/roadmap.md)
- [3D Enclosure (Planned)](3d/README.md)

## Credits

Built on [ESPHome](https://esphome.io/), [Home Assistant](https://www.home-assistant.io/), and [ESPresense](https://espresense.com/).

## License

This repository uses a dual-license split:

- **Software & Configuration** (`esphome/`, `homeassistant/`, `tools/`, `.github/`): **MIT License**, Copyright (c) 2026 `<Bonzagni Giorgio>` — see [`LICENSE`](LICENSE).
- **Hardware, Media & Documentation** (`docs/`, `hardware/`, `3d/`, `README*.md`): **CC BY-SA 4.0**, Copyright (c) 2026 `<Bonzagni Giorgio>` — see [`LICENSE-HARDWARE.md`](LICENSE-HARDWARE.md).
