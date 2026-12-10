# Bridge ESP32 433.92 MHz per Ventilatore e Luce in Home Assistant

[English](README.md) | [Italiano](README.it.md)

[![ESPHome](https://img.shields.io/badge/ESPHome-2026.4%2B-blue?logo=esphome)](https://esphome.io/)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-Dashboard%20%26%20Automations-41BDF5?logo=homeassistant)](https://www.home-assistant.io/)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-green.svg)](LICENSE)
[![Hardware License: CC BY-SA 4.0](https://img.shields.io/badge/Hardware%20%26%20Docs-CC%20BY--SA%204.0-lightgrey.svg)](LICENSE-HARDWARE.md)
[![CI](https://img.shields.io/github/actions/workflow/status/TODO_USER/esp32-fan-remote-ha/ci.yml?label=CI)](.github/workflows/ci.yml)

> **Stato del progetto**: Prototipo hardware funzionante e integrazione Home Assistant completa (`v0.1.0`). Il guscio giallo visibile nelle foto è solo un **bumper prototipale** per l'ESP32; il case 3D definitivo è **pianificato** (vedi [`3d/README.md`](3d/README.md)).

Un bridge economico basato su **ESP32-WROOM-32D + CC1101** che cattura e ritrasmette i comandi a **433.92 MHz ASK/OOK** di un ventilatore da soffitto con luce dimmerabile in **Home Assistant**, abbinato a un sensore di luminosità I2C **BH1750**, una dashboard nativa a tile, automazioni basate su presenza e luce ambientale e rilevamento BLE tramite un nodo **ESPresense** separato.

![Telecomando fisico accanto al prototipo cablato ESP32, CC1101 e BH1750](docs/images/01-hero.jpg)

## Funzionalità Principali

- **Controllo completo a 433.92 MHz**: 15 tasti catturati (Fan ON/OFF, Velocità 1–5, Luce ON/OFF, Luce `+/-`, Luce gialla/bianca/blu, timer `2H`/`4H`/`8H`).
- **Cattura e replay RAW affidabili**: `remote_receiver` (`dump: raw`, tolleranza 50%) + `remote_transmitter.transmit_raw` (`repeat: count: 2`) con commutazione esplicita `cc1101.begin_tx` / `cc1101.begin_rx`.
- **Luminosità ambientale in tempo reale**: BH1750FVI (`0x23`) letto ogni `2s` con filtro `delta: 1.0` lx per non sovraccaricare Home Assistant.
- **Entità native in Home Assistant**: Sintassi moderna `template:` per `fan.ventilatore` (5 velocità), `light.luce_ventilatore` (17 livelli di luminosità), `binary_sensor.presenza_camera` e pulsanti ausiliari con stato assunto.
- **Automazioni presenza + lux**: Accensione automatica al buio quando la stanza è occupata (tra le `23:00` e le `07:00` accende `light.scrivania`), spegnimento a stanza vuota e blocco manuale se si spegne la luce restando nella stanza.
- **Utility Python per log RAW**: [`tools/clean_raw.py`](tools/clean_raw.py) rimuove i prefissi di log ESPHome, separa i frame sui gap da `~-8900` µs, scarta il frame finale troncato, verifica l'alternanza dei segni e genera YAML pronto all'uso.

## Architettura

```mermaid
flowchart LR
  Phone["Telefono (BLE IRK)"] -. "BLE" .-> ESPres["Nodo separato ESP32-S3<br/>ESPresense v4.0.6"]
  ESPres -->|"MQTT (espresense/devices/#)"| HA["Home Assistant<br/>Helper, Template, Automazioni"]
  BH["BH1750 (I2C 0x23)"] -->|"Lux (2s, delta 1.0)"| ESP["ESP32-WROOM-32D<br/>(HW-394, ESPHome)"]
  ESP <-->|"API nativa"| HA
  ESP <-->|"SPI + GDO0/GDO2"| CC["CC1101 433 MHz<br/>(SOLO 3.3 V)"]
  CC -->|"433.92 MHz ASK/OOK (1 via)"| Fan["Ventilatore e Luce<br/>(FF2016-16T4)"]
```

Dettagli completi in [Architettura](docs/architecture.md) (documentazione tecnica dettagliata in inglese).

## Hardware e Distinta Componenti (BOM)

| Componente | Specifica Confermata | Note |
| --- | --- | --- |
| Microcontrollore | **ESP32-WROOM-32D DevKit** (`HW-394`, USB-C, 30 pin; serigrafia `ESP-32D WIFI+BT N4XX`) | Framework Arduino, ESPHome `>= 2026.4.0` |
| Modulo RF Sub-GHz | **CC1101 433 MHz** con antenna SMA | **SOLO 3.3 V** — `433.92MHz`, `ASK/OOK`, `symbol_rate: 5000` |
| Sensore Luce | **BH1750FVI** (stile GY-302 con cupola diffondente) | I2C `0x23` (`ADDR` non collegato) |
| Nodo Presenza *(separato)* | **ESP32-S3** con **ESPresense `v4.0.6`** | Non cablato alla scheda principale; stanza `bedroom` (`Max Distance 3.0 m`, `Absorption 2.7`) |
| Telecomando originale | `FF2016-16T4` (`XIN HUI A. A. ELECTRONICS LTD.`, `DC MOTOR`, 2× AAA) | 15 tasti su 16 mappati (`F/R` in roadmap) |

Lista completa: [`hardware/BOM.md`](hardware/BOM.md) | Dettagli cablaggio: [`docs/hardware.md`](docs/hardware.md)

## Cablaggio

![Schema Cirkit Designer tra ESP32-WROOM-32D, modulo CC1101 433 MHz e sensore BH1750](docs/images/wiring.png)

- **Link progetto Cirkit Designer**: `TODO(user)`
- **Come leggere lo schema**: Lo schema esportato da Cirkit non ha etichette testuali. Al centro si trova l'**ESP32-WROOM-32D** a 30 pin (`HW-394`, porta USB in basso); a sinistra il modulo **CC1101** (connettore SMA in basso); a destra il modulo **BH1750FVI**. Fare sempre riferimento alla tabella pin seguente:

| Segnale | Pin ESP32 | Note |
| --- | --- | --- |
| `CC1101 VCC` / `BH1750 VCC` | `3V3` | Pin `3V3` condiviso (**solo 3.3 V**) |
| `CC1101 GND` / `BH1750 GND` | `GND` | Massa comune |
| `CC1101 SCK` | `GPIO18` | Clock SPI |
| `CC1101 MOSI (SI)` | `GPIO23` | SPI MOSI |
| `CC1101 MISO (SO)` | `GPIO22` | Rimappato dal default `GPIO19` |
| `CC1101 CSN` | `GPIO21` | Chip select SPI |
| `CC1101 GDO0` (TX) | `GPIO27` | Uscita `remote_transmitter` |
| `CC1101 GDO2` (RX) | `GPIO4` | Ingresso `remote_receiver` |
| `BH1750 SDA` / `SCL` | `GPIO32` / `GPIO33` | Bus I2C (`scan: true`) |

## Avvio Rapido

1. **Crea il file `esphome/secrets.yaml` locale** (ignorato da Git, non pubblicarlo):

   ```yaml
   # esphome/secrets.yaml
   wifi_ssid: "YOUR_WIFI_SSID"
   wifi_password: "YOUR_WIFI_PASSWORD"
   static_ip: 192.0.2.50
   gateway: 192.0.2.1
   subnet: 255.255.255.0
   ```

2. **Flasha ESPHome** sull'ESP32-WROOM-32D:

   ```bash
   esphome run esphome/fan-remote.yaml
   ```

3. **Cattura nuovi codici (se necessario)**: Premi il telecomando vicino all'antenna leggendo `esphome logs esphome/fan-remote.yaml`, poi pulisci il log con [`tools/clean_raw.py`](tools/clean_raw.py):

   ```bash
   pbpaste | python3 tools/clean_raw.py --single-frame --repeat 2
   ```

4. **Configura Home Assistant**: Carica [`homeassistant/packages/fan_light_camera.yaml`](homeassistant/packages/fan_light_camera.yaml) nella cartella `packages/`, aggiungi `espresense_device_id` ed `espresense_state_topic` nel `secrets.yaml` di HA, adatta le entità neutre (`sensor.phone_presence`, `light.scrivania`), importa [`homeassistant/automations/`](homeassistant/automations) e **riavvia** Home Assistant.
5. **Importa la dashboard**: Incolla [`homeassistant/dashboard/camera.yaml`](homeassistant/dashboard/camera.yaml) in una nuova vista Lovelace.

<details>
<summary><strong>Anteprima Dashboard e Galleria Foto</strong> (clicca per espandere)</summary>

| Dashboard a Tile | Vista Prototipo |
| --- | --- |
| ![Dashboard Home Assistant a tile](docs/images/09-dashboard-compact.png) | ![Prototipo cablato con bumper giallo, CC1101 e BH1750](docs/images/02-prototype-overview.jpg) |

Galleria completa e checklist immagini mancanti in [`docs/images/README.md`](docs/images/README.md).

</details>

## Come Funzionano Cattura e Replay RAW

Il telecomando utilizza codici fissi **RCSwitch protocollo 6 (32 bit)** a **433.92 MHz** (circa 5 frame ripetuti separati da un gap di `~-8900` µs). Poiché l'ultimo frame del log è spesso troncato, [`tools/clean_raw.py`](tools/clean_raw.py) lo scarta automaticamente e verifica l'alternanza dei segni.

Nota fondamentale: il componente `cc1101` rimane in **RX di default**. `remote_transmitter.transmit_raw` genera gli impulsi sul pin `GPIO27` ma non irradia nulla finché non si aggiungono `on_transmit: cc1101.begin_tx: radio` e `on_complete: cc1101.begin_rx: radio`.

<details>
<summary><strong>Tasti Mappati e Collisione degli Slug</strong> (15 tasti, clicca per espandere)</summary>

- I tasti 1–3 (`Luce ON/OFF`, `Fan ON/OFF`, `Luce gialla`) mantengono 5 frame catturati; i tasti 4–15 usano un singolo frame pulito. Tutti trasmettono con `repeat: count: 2`.
- **Collisione slug**: `"Luce -"` è diventato `button.hub_camera_luce` e `"Luce +"` è diventato `button.hub_camera_luce_2`. I nomi originali sono mantenuti per compatibilità con i template esistenti.
- Guida completa: [`docs/capturing-remote-codes.md`](docs/capturing-remote-codes.md).

</details>

## Logica delle Automazioni e Limiti Noti

- **Automazioni** ([`docs/automations.md`](docs/automations.md)):
  1. **Accensione**: Lux `< input_number.luce_soglia_accensione` per `5 s` OPPURE `binary_sensor.presenza_camera` passa a `on` (tra le `23:00` e le `07:00` accende `light.scrivania`).
  2. **Uscita**: Stanza vuota (`off` per `10 s` dopo `delay_off: 3 min`) → azzera il blocco manuale e spegne luci e ventilatore solo se Home Assistant li ritiene accesi.
  3. **Override manuale**: Spegnere una luce a stanza occupata attiva `input_boolean.luce_auto_bloccata`, impedendo che il calo dei lux riaccenda subito la lampada.
- **Limiti reali**:
  - **Stato assunto**: Il telecomando è unidirezionale; usare il telecomando fisico disallinea lo stato assunto in Home Assistant.
  - **Oscillazioni BLE**: Il telefono in standby rallenta gli annunci BLE e un pacchetto rumoroso può arrivare dal piano inferiore. Mitigato con `delay_off: 3 min`, `Max Distance: 3.0 m` / `Absorption: 2.7` e opzione `for: "00:00:15"` sul trigger di presenza.

## Lezioni Apprese in Breve

- Senza `cc1101.begin_tx` / `cc1101.begin_rx` sul `remote_transmitter`, il modulo CC1101 non trasmette nulla via radio.
- I trigger `numeric_state` scattano **solo al superamento della soglia**, non se il valore è già sotto soglia.
- Lo slider luminosità di Lovelace chiama `set_level` direttamente senza `turn_on`.
- Aggiungere un nuovo tipo di entità sotto `template:` (es. `- button:`) richiede un **riavvio completo** di Home Assistant.

Approfondimento completo: [`docs/troubleshooting.md`](docs/troubleshooting.md)

## Roadmap

Sviluppi futuri pianificati (non ancora realizzati — dettagli in [`docs/roadmap.md`](docs/roadmap.md)):

- **Radar mmWave HLK-LD2410C** (`UART` `RX=GPIO16`, `TX=GPIO17`) per rilevare chiunque in stanza senza dipendere dal BLE.
- **Apple Watch** come seconda sorgente ESPresense (`sensor.watch_presence`).
- **Case 3D definitivo** ([`3d/README.md`](3d/README.md)) con finestra BH1750 orientata lontano dalla lampada a soffitto.
- **Spegnimento automatico con luce diurna**, mappatura del tasto **`F/R`**, nomi tasti più chiari (`luce` / `luce_2`), e **dashboard su tablet Android + controllo vocale**.

## Crediti

Basato su [ESPHome](https://esphome.io/), [Home Assistant](https://www.home-assistant.io/) e [ESPresense](https://espresense.com/).

## Licenza

Questo repository adotta una doppia licenza:

- **Codice e Configurazioni** (`esphome/`, `homeassistant/`, `tools/`, `.github/`): **Licenza MIT**, Copyright (c) 2026 `<Bonzagni Giorgio>` — vedi [`LICENSE`](LICENSE).
- **Hardware, Media e Documentazione** (`docs/`, `hardware/`, `3d/`, `README*.md`): **CC BY-SA 4.0**, Copyright (c) 2026 `<Bonzagni Giorgio>` — vedi [`LICENSE-HARDWARE.md`](LICENSE-HARDWARE.md).
