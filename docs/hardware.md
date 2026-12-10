# Hardware & Wiring

See [`hardware/BOM.md`](../hardware/BOM.md) for the full parts list.

## Main Bridge Components

- **MCU**: ESP32-WROOM-32D DevKit (`HW-394`, USB-C, 30-pin; RF shield marking
  `ESP-32D WIFI+BT N4XX`), configured in ESPHome with `variant: esp32` and the
  `arduino` framework (`min_version: 2026.4.0`).
- **Sub-GHz Transceiver**: CC1101 433 MHz module with SMA whip antenna, operating
  at `433.92MHz`, `ASK/OOK`, `symbol_rate: 5000`.
  > **Warning**: The CC1101 is **3.3 V ONLY**. Connecting VCC to 5 V / VIN can
  > permanently damage the radio IC.
- **Ambient Light Sensor**: BH1750FVI breakout (GY-302 style with white dome
  diffuser), I2C address `0x23` (`ADDR` left unconnected), `update_interval: 2s`,
  `delta: 1.0` lx filter.
- **Prototype Housing**: In the prototype photos, the ESP32 sits in a minimal
  yellow 3D-printed **prototype bumper**. A full enclosure is planned under
  [`3d/README.md`](../3d/README.md).

## Separate Room Presence Node

- **ESP32-S3** running **ESPresense `v4.0.6`** (not wired to the main bridge
  board; reports to Home Assistant over Wi-Fi / MQTT). See
  [Presence with ESPresense](presence-espresense.md).

## Target Ceiling Fan Remote

- Physical remote model: **`FF2016-16T4`** (`XIN HUI A. A. ELECTRONICS LTD.`,
  `DC MOTOR`, powered by `2 × 1.5V AAA` batteries).
- 16 physical buttons on the handset; 15 are captured and mapped in
  [`esphome/fan-remote.yaml`](../esphome/fan-remote.yaml) (`F/R` is not mapped
  yet).

## Confirmed Pin Map

| Signal | ESP32 Pin | Notes |
| --- | --- | --- |
| CC1101 VCC / BH1750 VCC | `3V3` | Shared `3V3` rail (**3.3 V only**) |
| CC1101 GND / BH1750 GND | `GND` | Common ground |
| CC1101 `SCK` | `GPIO18` | Hardware SPI clock |
| CC1101 `MOSI` (`SI`) | `GPIO23` | Hardware SPI MOSI |
| CC1101 `MISO` (`SO`) | `GPIO22` | Remapped from default `GPIO19` |
| CC1101 `CSN` | `GPIO21` | SPI chip select |
| CC1101 `GDO0` (TX) | `GPIO27` | Connected to `remote_transmitter` |
| CC1101 `GDO2` (RX) | `GPIO4` | Connected to `remote_receiver` |
| BH1750 `SDA` | `GPIO32` | I2C data (`scan: true`) |
| BH1750 `SCL` | `GPIO33` | I2C clock |

## Wiring Diagram

![Wiring diagram connecting ESP32-WROOM-32D, CC1101 433 MHz module, and BH1750 light sensor](images/wiring.png)

- **Cirkit Designer project link**: `TODO(user)`
- **How to read this diagram**:
  - Center: **ESP32-WROOM-32D** 30-pin dev board (`HW-394`, USB port at the
    bottom).
  - Left: **CC1101 433 MHz** transceiver module (SMA antenna connector at the
    bottom) wired to `3V3`, `GND`, SPI (`GPIO18`/`23`/`22`/`21`), `GDO0`
    (`GPIO27`), and `GDO2` (`GPIO4`).
  - Right: **BH1750FVI** (GY-302 style) ambient light sensor wired to the shared
    `3V3` and `GND` rails plus I2C `SDA` (`GPIO32`) and `SCL` (`GPIO33`), with
    `ADDR` left unconnected (`0x23`).
  - Use the pin table above as the authoritative pin-to-pin reference, as the
    exported Cirkit image has no text labels.
