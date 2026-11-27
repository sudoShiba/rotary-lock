# Bill of Materials

Everything needed to go from breadboard to a soldered, enclosed RotaryLock.

## Electronics

| Qty | Part | Notes |
|---|---|---|
| 1 | ESP32-WROOM-32D dev board | The one from the breadboard build |
| 1 | A4988 stepper driver + heatsink | Red StepStick clone, R100 sense resistors |
| 1 | NEMA 17 stepper, 17HS3401S | With its 6-pin XH cable |
| 1 | 12 V / 2 A power adapter | 5.5 × 2.1 mm barrel plug, centre positive |
| 1 | Panel-mount DC jack, 5.5 × 2.1 mm | DC-022B style (needs an 11 mm hole) |
| 1 | Mini buck converter, MP1584EN (adjustable) | 12 V → 5 V for the ESP32. **Set to 5.0 V before connecting!** |
| 1 | Double-sided protoboard, 70 × 90 mm | 2.54 mm pitch |
| 2 | Female pin header 1 × 15 (or 1 × 19) | Socket for the ESP32 – match your board's pin count |
| 2 | Female pin header 1 × 8 | Socket for the A4988 |
| 1 | JST-XH 6-pin male header (or 1 × 6 male pin header) | Motor cable connector |
| 1 | 2-pin screw terminal, 5.08 mm | 12 V input from the DC jack |
| 1 | 1 × 2 male header + jumper cap | 5 V link to the ESP32 – remove when flashing over USB |
| 2 | 1 × 2 male header | Button connector, spare |
| 1 | 1 × 3 male header | End stop connector (GND / signal / 3V3) |
| 1 | 100 µF electrolytic capacitor, 35 V | Across VMOT and GND, right next to the A4988 |
| 1 | 100 nF ceramic capacitor | Across VMOT and GND (optional, extra filtering) |
| 1 | 10 kΩ resistor | Pull-up on A4988 EN so the motor stays off during boot |
| 1 | 12 mm momentary push button (panel mount) | Manual lock/unlock |
| – | Solid core wire (22–24 AWG), heat shrink | For bridges and the jack/button wires |

## Mechanical

| Qty | Part | Notes |
|---|---|---|
| 1 | Printed enclosure: `box.stl` + `lid.stl` | See [`enclosure/`](../enclosure) |
| 1 | Printed motor bracket: `motor_bracket.stl` | |
| 4 | M3 × 6 mm screws | Protoboard onto standoffs |
| 4 | M3 × 10 mm screws | Lid onto box |
| 4 | M3 × 6 mm screws | Motor onto bracket |
| 4 | Wood screws or strong double-sided tape | Mounting box and bracket on the door |
| 1 | GT2 pulley + belt | Already have them – for the lock coupling (design pending) |

## Tools

- Soldering iron (~330 °C for leaded / ~360 °C for lead-free solder), solder, flux
- Multimeter (continuity mode is your best friend here)
- Side cutters, wire stripper
- 3D printer (PETG recommended – PLA can soften on a sunny door)
