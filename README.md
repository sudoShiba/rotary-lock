# RotaryLock

A DIY remote-controlled rotary door lock: an ESP32 drives a NEMA 17 stepper motor through an A4988 driver, and you lock or unlock it from your phone over Bluetooth Low Energy (BLE).

> 📖 **Read the full build log on my blog: [blog.robertozunica.dev](https://blog.robertozunica.dev)**

![Breadboard prototype](images/breadboard-setup.jpg)

> ⚠️ **Work in progress.** The electronics and BLE control work on a breadboard. Mounting on a real door is not done yet. Don't rely on this as your only way into your home.

## Features

- 🔓 / 🔒 Unlock and lock with one tap from your phone
- BLE pairing with a PIN, so only bonded devices can send commands
- Live lock state on your phone
- Manual push button on the enclosure
- Driver is only powered while moving (cooler, less power)
- Simple web control page (Web Bluetooth) – no app to build or install
- Soldered protoboard build + parametric 3D-printed enclosure

## Repository layout

| Path | Contents |
|---|---|
| [`firmware/`](firmware) | ESP32 Arduino sketch |
| [`docs/`](docs) | Web control page (served with GitHub Pages) |
| [`hardware/`](hardware) | [Bill of materials](hardware/BOM.md), [wiring](hardware/WIRING.md), [assembly guide](hardware/ASSEMBLY.md) |
| [`enclosure/`](enclosure) | Parametric enclosure script + STL files |

## Hardware

| Part | Notes |
|---|---|
| ESP32-WROOM-32D dev board | Any classic ESP32 with BLE works |
| A4988 stepper driver + heatsink | Red "StepStick" clone with R100 sense resistors |
| NEMA 17 bipolar stepper | 17HS3401S (34 mm), 4 wires |
| Motor power supply | 12 V / 2 A adapter (8–35 V accepted by the A4988) |
| 100 µF electrolytic capacitor (≥ 25 V) | Across VMOT and GND, close to the driver |
| Breadboard + jumper wires | |

## Wiring (breadboard prototype)

For the soldered version with buck converter, button and enable pin, see [`hardware/WIRING.md`](hardware/WIRING.md).

![Prototype wiring diagram](hardware/wiring-diagram.svg)

| A4988 | Connects to |
|---|---|
| STEP | ESP32 GPIO 26 |
| DIR | ESP32 GPIO 25 |
| VDD | ESP32 3V3 |
| GND (logic) | ESP32 GND |
| VMOT | Motor supply + |
| GND (motor) | Motor supply − (shared ground with the ESP32) |
| EN | ESP32 GPIO 27 (optional on the breadboard – unconnected means always enabled) |
| RESET ↔ SLEEP | Bridged together |
| MS1 / MS2 / MS3 | Not connected (full-step mode) |
| 1A / 1B | Motor coil A |
| 2A / 2B | Motor coil B |

**Finding the coil pairs:** measure resistance between the motor wires. A coil pair reads a few ohms (≈ 3–4 Ω here); wires from different coils read open. On this motor the coils are on connector pins 1–3 and 4–6 (pins 2 and 5 are empty).

⚠️ Never connect or disconnect the motor while VMOT is powered – it can destroy the driver.

## Setting the current limit (Vref)

Set the A4988 current limit **before** running the motor:

```
I_max = Vref / (8 × R_sense)
```

With R100 (0.1 Ω) sense resistors, `Vref = I × 0.8`. I used **Vref ≈ 0.64 V → ~0.8 A**, a safe value for the 17HS3401S. Measure between the potentiometer screw and GND with a multimeter (DC 2 V range) and turn the pot to adjust.

## Firmware

1. Install the [Arduino IDE](https://www.arduino.cc/en/software).
2. In **Boards Manager**, install **esp32 by Espressif Systems**.
3. Copy `firmware/rotary_lock_ble/secrets.example.h` to `secrets.h` in the same folder and set your own 6-digit PIN.
4. Open `firmware/rotary_lock_ble/rotary_lock_ble.ino`, select **ESP32 Dev Module** and your serial port, and upload.
5. Open the Serial Monitor at **115200 baud** – you should see `Ready, waiting for Bluetooth...`.

Settings at the top of the sketch:

| Setting | Default | Meaning |
|---|---|---|
| `STEPS` | `200` | Steps per lock/unlock move (200 = one full turn) |
| `STEP_DELAY_US` | `2000` | Delay per half step – higher is slower but stronger |
| `UNLOCK_DIR` | `HIGH` | Flip to `LOW` if unlocking turns the wrong way |

> 💡 **Mac with Apple Silicon?** If compiling fails with `bad CPU type in executable`, install Rosetta 2:
> `softwareupdate --install-rosetta --agree-to-license`

## BLE protocol

| | UUID |
|---|---|
| Service | `8f1c0001-4b6e-4f2a-9c3d-7a1e5b2c9d10` |
| Command characteristic (write) | `8f1c0002-4b6e-4f2a-9c3d-7a1e5b2c9d10` |
| State characteristic (read, notify) | `8f1c0003-4b6e-4f2a-9c3d-7a1e5b2c9d10` |

Write `1` (or byte `0x01`) to unlock and `0` (or byte `0x00`) to lock. The state characteristic returns `locked` or `unlocked`. Both require an encrypted, authenticated (paired) connection.

There is no position sensor yet: the firmware remembers the last state in flash and ignores a command that matches the current state. If the lock gets out of sync (e.g. you turned the key by hand), use the push button once to bring them back in line.

## Phone control

Safari on iPhone doesn't support Web Bluetooth, so use the free **Bluefy – Web BLE Browser** app from the App Store:

1. Open the control page in Bluefy: `https://<your-github-username>.github.io/rotary-lock/`
2. Tap **Connect** and choose **RotaryLock**.
3. Enter your PIN when iOS asks to pair.
4. Tap **🔓 Unlock** or **🔒 Lock**.

On Android or desktop, Chrome and Edge support Web Bluetooth directly.

The page lives in [`docs/index.html`](docs/index.html) and is served with GitHub Pages.

## Roadmap

- [ ] Measure how far the real lock needs to turn and tune `STEPS`
- [ ] Mechanical coupling to the lock (GT2 pulley + belt)
- [x] Enable the driver only while moving (save power, less heat)
- [x] Manual push button
- [ ] Lock state feedback (end stop or position sensor – input already reserved on GPIO 32)
- [x] Soldered build, 12 V supply with 5 V buck converter
- [x] 3D-printable enclosure (box + lid), first motor bracket

## Photos

| | |
|---|---|
| ![A4988 on the breadboard](images/a4988-breadboard.jpg) | ![Arduino wiring](images/arduino-wiring.jpg) |
| ![17HS3401S motor](images/motor-label.jpg) | ![6-pin motor connector](images/motor-connector.jpg) |

## Blog

The whole build – from the first breadboard test to the finished lock – is documented at **[blog.robertozunica.dev](https://blog.robertozunica.dev)**.
