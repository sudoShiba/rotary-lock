# Assembly guide

Take it one step at a time and **test after every step**. A multimeter in continuity mode catches almost every soldering mistake before it costs you a part.

## 0. Before you start

- Read [`WIRING.md`](WIRING.md) and keep the connection list next to you.
- Dry-fit all headers on the protoboard first and mark positions with a marker.
- Never solder with the ESP32 or A4988 plugged into their sockets.

## 1. Set the buck converter to 5.0 V

Do this **before** it goes anywhere near the ESP32 – out of the box these modules can output up to 20 V.

1. Connect the 12 V adapter to IN+ / IN−.
2. Measure OUT+ / OUT− (multimeter on DC 20 V).
3. Turn the small brass potentiometer until you read **5.0 V**. Many turn counter-clockwise to lower the voltage and take many turns.
4. Disconnect power.

## 2. Sockets and headers

1. Solder the two ESP32 female headers. Plug the ESP32 in **while soldering the first pin of each header** so the spacing is exact, then remove it and finish the rest.
2. Same trick for the A4988 female headers.
3. Solder the motor header, the screw terminal J1, JP1, the button header and the end stop header.

✅ Test: no continuity between neighbouring pins anywhere.

## 3. Power section

1. Wire J1 + to VMOT and to MP1584 IN+; J1 − to the GND net.
2. Mount C1 (100 µF) right next to VMOT/GND – **long leg / no stripe on VMOT**.
3. Optional: 100 nF ceramic across VMOT/GND.
4. Mount the buck converter (short pin headers or wire legs), OUT+ to JP1, OUT− to GND.
5. JP1 to the ESP32 5V/VIN pin, ESP32 GND to the GND net.

✅ Test without any modules plugged in:
- Continuity check: J1 − ↔ every GND point.
- **No** continuity between 12 V and GND, and between 5 V and GND.
- Power up with 12 V: VMOT socket pin = 12 V, ESP32 5V socket pin = 5.0 V (with JP1 fitted). Power down.

## 4. Logic and motor wiring

1. ESP32 3V3 → A4988 VDD, ESP32 GND → A4988 logic GND.
2. GPIO 25 → DIR, GPIO 26 → STEP, GPIO 27 → EN.
3. R1 10 kΩ between EN and 3V3.
4. Bridge RESET ↔ SLEEP.
5. 1A → motor pin 1, 1B → pin 4, 2A → pin 3, 2B → pin 6.
6. GPIO 33 → button header, other pin to GND. GPIO 32 / GND / 3V3 → end stop header.

✅ Test: continuity for every line in the connection list, and no shorts between neighbouring traces.

## 5. First power-up

1. Plug in the **A4988 only** (check orientation: VMOT pin on the J1 side). No motor yet.
2. Power up, check Vref is still ≈ 0.64 V (pot screw ↔ GND). Power down.
3. Plug in the ESP32, **remove JP1**, connect USB and flash the firmware (see the main README).
4. Unplug USB, **fit JP1**, connect the motor cable, then power up with 12 V.
5. Press the button: the motor should turn one full turn. Press again: back.
6. Connect from your phone and test lock/unlock.

## 6. Into the enclosure

1. Print `box.stl`, `lid.stl` and `motor_bracket.stl` (see [`enclosure/`](../enclosure)).
2. Mount the DC jack and the push button in their holes, wire them to J1 and the button header.
3. Screw the protoboard onto the standoffs (M3 × 6).
4. Route the motor cable through the slot, close the lid (M3 × 10).

## Safety notes

- Never plug or unplug the motor while 12 V is on.
- Don't have USB and JP1 connected at the same time unless you've confirmed your ESP32 board has a protection diode on its 5 V input.
- The A4988 heatsink gets warm: keep the vent slots in the lid above it free.
