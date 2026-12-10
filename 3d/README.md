# 3D Enclosure (Status: Planned)

> **Status: PLANNED — Not designed yet.**  
> The yellow 3D-printed sleeve visible in the prototype photos (`docs/images/02-prototype-overview.jpg`, `05-bumper-back.jpg`, `06-bumper-side.jpg`) is only a **minimal prototype bumper** for the ESP32 DevKit (`HW-394`), not the final project enclosure.

This directory holds the planned enclosure skeleton:

- `stl/` — printable `.stl` meshes (`TODO(user)`)
- `step/` — neutral `.step` CAD exports (`TODO(user)`)
- `source/` — native CAD source files (`TODO(user)`)
- `renders/` — CAD screenshots and renders (`TODO(user)`)

## Planned Print Settings

| Parameter | Planned Target | Notes |
| --- | --- | --- |
| Material | PETG or PLA | PETG preferred if placed near warm electronics or sunlight |
| Layer height | `0.20 mm` | Standard draft/structural quality |
| Walls / Perimeters | `3` | Rigid snap/screw bosses |
| Infill | `15–20%` (Gyroid or Grid) | Sufficient for a static desk/wall housing |
| Supports | Minimal / None | Design lid and base to print flat |

## Planned Fasteners & Hardware

- `TODO(user)` M2 / M2.5 / M3 heat-set inserts or self-tapping screws (depending on final PCB mounting boss dimensions)

## Planned Assembly Steps

1. Mount the ESP32-WROOM-32D (`HW-394`) with the USB-C port aligned to the side cutout.
2. Seat the CC1101 module so the SMA bulkhead/connector exits cleanly without stressing the Dupont/PCB headers.
3. Place the BH1750FVI (GY-302) behind its dedicated diffuser/window aperture.
4. Connect internal harness (double-checking 3.3 V power only for CC1101 and BH1750).
5. Close and fasten the lid.

## Key Design Notes

- **BH1750 light window**: Aim the sensor window **away from the ceiling fan lamp** (and away from direct lamp glare) toward ambient room light, so turning the ceiling lamp on/off creates less self-feedback on the lux reading.
- **433 MHz SMA antenna clearance**: Keep the SMA connector and external whip antenna clear of the ESP32 Wi-Fi PCB antenna and metal surfaces; provide a recessed or external bulkhead exit.
- **USB-C access**: Keep the `HW-394` USB-C port accessible from outside the enclosure for power and wired serial reflashing, plus optional access to the `EN` / `BOOT` buttons.
- **Airflow & mounting**: Include passive ventilation slots (similar to the prototype bumper's honeycomb pattern) and keyhole/wall-mount or desk-stand options.
- **Future LD2410C bay**: Leave internal space and a non-metallic front wall section for the planned HLK-LD2410C 24 GHz mmWave radar (`UART` on `GPIO16`/`GPIO17`).
