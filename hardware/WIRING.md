# Wiring (soldered version)

The breadboard prototype is shown in [`wiring-diagram.svg`](wiring-diagram.svg). The soldered version adds the buck converter, EN pin, button and end stop below.

## Block diagram

```
 12 V adapter
     │
 [DC jack] ──► screw terminal J1
                 │  +12V                         GND
                 ├──────────────► A4988 VMOT     ├──► A4988 GND (motor side)
                 │   (100 µF + 100 nF to GND)    │
                 └──► MP1584 IN+        IN− ◄────┤
                      MP1584 OUT+ (5.0 V)        │
                          │                      │
                      [jumper JP1]               │
                          │                      │
                      ESP32 5V/VIN    ESP32 GND ◄┤
                      ESP32 3V3 ──► A4988 VDD    └──► A4988 GND (logic side)
```

All grounds are one shared net: DC jack −, buck IN−/OUT−, both A4988 GND pins, ESP32 GND.

## Connection list

| From | To | Notes |
|---|---|---|
| J1 + (12 V) | A4988 **VMOT** | |
| J1 + (12 V) | MP1584 **IN+** | |
| J1 − | GND net | |
| C1 100 µF + | A4988 VMOT | As close to the driver as possible, mind polarity |
| C1 100 µF − | A4988 GND (motor side) | |
| MP1584 **OUT+** | JP1 pin 1 | |
| JP1 pin 2 | ESP32 **5V** (or **VIN**) | Remove jumper when the ESP32 is on USB |
| MP1584 IN− / OUT− | GND net | |
| ESP32 **3V3** | A4988 **VDD** | Logic supply – never 5 V here with an ESP32 |
| ESP32 **GND** | GND net | |
| ESP32 **GPIO 25** | A4988 **DIR** | |
| ESP32 **GPIO 26** | A4988 **STEP** | |
| ESP32 **GPIO 27** | A4988 **EN** | |
| R1 10 kΩ | A4988 EN ↔ 3V3 | Keeps the driver disabled while the ESP32 boots |
| A4988 **RESET** | A4988 **SLEEP** | Short bridge |
| A4988 MS1 / MS2 / MS3 | – | Leave unconnected (full step) |
| A4988 **1A** | Motor header pin 1 | Coil A |
| A4988 **1B** | Motor header pin 4 | Coil A |
| A4988 **2A** | Motor header pin 3 | Coil B |
| A4988 **2B** | Motor header pin 6 | Coil B |
| ESP32 **GPIO 33** | Button header pin 1 | Button to GND, internal pull-up |
| GND | Button header pin 2 | |
| ESP32 **GPIO 32** | End stop header (signal) | Reserved for a future position sensor |
| GND / 3V3 | End stop header | |

Motor header pin numbers refer to the **board end of the 6-pin cable**. The middle wires in that cable are crossed, so coil A is on pins 1 + 4 and coil B on pins 3 + 6 (measured ≈ 3.7 Ω per coil). Swapping the two wires of one coil only reverses the direction – fix that with `UNLOCK_DIR` in the firmware instead.

## Why these pins?

- GPIO 25, 26, 27, 32 and 33 are not strapping pins and have no boot-time behaviour, so the motor won't twitch on power-up.
- GPIO 2 is the on-board LED on most DevKits; it's used as a "moving" indicator.

## Suggested board layout (70 × 90 mm protoboard)

```
 ┌────────────────────────────────────────────┐
 │  J1 (12V)   MP1584 buck          JP1        │
 │  [+ -]      [========]           [::]       │
 │                                             │
 │  C1  ┌────────┐                             │
 │  (=) │ A4988  │◄── heatsink, keep airflow   │
 │      │ socket │                             │
 │      └────────┘                             │
 │  MOTOR [······]   BTN [··]  ENDSTOP [···]   │
 │                                             │
 │  ┌───────────────────────────────────────┐  │
 │  │          ESP32 socket                 │  │
 │  │   (USB port facing the board edge) ──►│  │
 │  └───────────────────────────────────────┘  │
 └────────────────────────────────────────────┘
```

Keep the USB port of the ESP32 at a board edge – the enclosure has a slot there so you can reflash without opening it.
