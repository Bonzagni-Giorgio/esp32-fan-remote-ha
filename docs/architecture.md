# System Architecture

This project bridges a one-way **433.92 MHz** ceiling fan and light remote into
**Home Assistant** using an **ESP32 + CC1101** node running ESPHome, paired with
a **BH1750** ambient light sensor and a separate **ESPresense** BLE presence node.

## High-Level Topology

```mermaid
flowchart LR
  subgraph Bedroom["Bedroom"]
    Phone["Phone (BLE IRK)"]
    Fan["Ceiling Fan & Light<br/>(433.92 MHz OOK, 1-way)"]
    Remote["Physical Remote<br/>(FF2016-16T4, capture only)"]
  end

  subgraph Bridge["Main ESPHome Bridge (3.3 V)"]
    ESP["ESP32-WROOM-32D<br/>(HW-394)"]
    CC["CC1101 433 MHz<br/>SPI + GDO0/GDO2"]
    BH["BH1750FVI<br/>I2C 0x23"]
    BH -->|"Lux (2s, delta 1.0)"| ESP
    ESP <-->|"SPI + TX/RX hooks"| CC
  end

  subgraph PresenceNode["Separate Presence Node"]
    ESPres["ESP32-S3<br/>ESPresense v4.0.6"]
  end

  subgraph HA["Home Assistant"]
    MQTT["MQTT Broker<br/>(espresense/devices/#)"]
    Helpers["Assumed-State Helpers<br/>& Template Entities"]
    Auto["Automations<br/>(Turn On / Leave / Override)"]
    Dash["Lovelace Tile Dashboard"]
  end

  Phone -. "BLE advertisements" .-> ESPres
  ESPres -->|"Wi-Fi / MQTT"| MQTT
  MQTT -->|"mqtt_room"| Helpers
  ESP <-->|"ESPHome Native API"| Helpers
  CC -->|"433.92 MHz ASK/OOK"| Fan
  Remote -. "Initial capture" .-> CC
  Helpers --> Auto
  Auto -->|"button.press"| Helpers
  Helpers --> Dash
```

## Key Design Boundaries

1. **One-way RF link**: The ceiling fan receiver does not report state back.
   Home Assistant maintains **assumed state** via `input_boolean` and
   `input_number` helpers (see [Home Assistant Integration](home-assistant.md)).
   Using the physical remote directly will desync Home Assistant's assumed state.
2. **Separated presence hardware**: The ESPresense node (`ESP32-S3`, firmware
   `v4.0.6`) is completely separate from the main RF/lux bridge and communicates
   only via MQTT.
3. **Self-feedback lux loop**: Because the BH1750 measures room illuminance in the
   same room as the ceiling light, turning the lamp off drops lux and can
   re-trigger the dark-room automation. This is handled in software via the
   manual-override latch (`input_boolean.luce_auto_bloccata`) and planned in
   hardware by aiming the enclosure sensor window away from the lamp.
