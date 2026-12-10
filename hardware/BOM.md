# Bill of Materials (BOM)

All active components on the main bridge board run at **3.3 V**. No prices are
listed here; optional vendor links are left as `TODO(user)`.

## Main Bridge Node

| Qty | Component | Exact Specification / Notes | Link |
| --- | --- | --- | --- |
| 1 | Microcontroller | ESP32-WROOM-32D DevKit (`HW-394`, USB-C, 30-pin; shield marking `ESP-32D WIFI+BT N4XX`) | `TODO(user)` |
| 1 | Sub-GHz RF transceiver | CC1101 433 MHz module with SMA connector + 433 MHz whip antenna (**3.3 V ONLY**) | `TODO(user)` |
| 1 | Ambient light sensor | BH1750FVI breakout (GY-302 style, white dome diffuser, I2C address `0x23`) | `TODO(user)` |
| 1 | Jumper wires | Female-to-female Dupont wires (SPI, GDO0/GDO2, I2C, shared 3V3/GND) | `TODO(user)` |
| 1 | Power supply | 5 V USB-C power adapter + USB-C cable | `TODO(user)` |
| 1 | Prototype bumper | Minimal 3D-printed yellow snap-on sleeve for the ESP32 DevKit (not the final enclosure) | `TODO(user)` |

## Separate Room Presence Node (ESPresense)

> This node is physically separate and not wired to the main bridge board; it
> communicates over Wi-Fi / MQTT.

| Qty | Component | Exact Specification / Notes | Link |
| --- | --- | --- | --- |
| 1 | BLE presence node | ESP32-S3 dev board running ESPresense `v4.0.6` | `TODO(user)` |
| 1 | Power supply | 5 V USB power adapter + cable | `TODO(user)` |

## Planned Additions (Not Built Yet)

| Qty | Component | Purpose | Link |
| --- | --- | --- | --- |
| 1 | HLK-LD2410C mmWave radar | 24 GHz presence sensor (UART `GPIO16`/`GPIO17`) for detecting anyone in the room without BLE devices | `TODO(user)` |
| 1 | 3D-printed enclosure | Full project housing (see [`../3d/README.md`](../3d/README.md), status: planned) | `TODO(user)` |
