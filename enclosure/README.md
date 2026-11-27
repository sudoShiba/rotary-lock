# Enclosure

Parametric, 3D-printable parts for RotaryLock, generated with Python ([manifold3d](https://github.com/elalish/manifold)).

![Preview](preview.png)

| File | What | Print orientation |
|---|---|---|
| `stl/box.stl` | Electronics box for a 70 × 90 mm protoboard, with DC jack hole, motor cable hole, USB slot for reflashing, end stop cable hole and two mounting tabs | Open side up |
| `stl/lid.stl` | Lid with push-button hole and vent slots above the A4988 | Top face down (as exported) |
| `stl/motor_bracket.stl` | NEMA 17 stand-off bracket: motor plate parallel to the door, shaft pointing towards the door with a 22 mm gap for a GT2 pulley | Motor plate on the bed |

Outer size of the box: ~108 × 88 × 42 mm (123 mm wide including the mounting tabs).

## Print settings

- **PETG** (PLA can deform on a door in direct sunlight)
- 0.2 mm layers, 3 walls, 20 % infill
- No supports needed except, optionally, for the side holes of the box

## Before you print: measure!

All dimensions are parameters at the top of [`rotarylock_enclosure.py`](rotarylock_enclosure.py). Check these against your own parts:

| Parameter | Default | Check |
|---|---|---|
| `PCB_L`, `PCB_W`, `PCB_HOLE_INSET` | 90, 70, 2.5 | Your protoboard size and mounting hole positions |
| `DC_JACK_D` | 11.0 | Hole size for your panel jack |
| `BUTTON_D` | 12.2 | Hole size for your push button |
| `USB_SLOT_Y`, `USB_SLOT_Z` | 22, 21.5 | Where the ESP32's USB port ends up after soldering |
| `VENT_X`, `VENT_Y` | 28, 28 | Above the A4988 on your board layout |
| `STANDOFF_LEG` | 22 | Space for the pulley between motor plate and door |

Then regenerate:

```bash
pip install manifold3d trimesh numpy
python rotarylock_enclosure.py
```

## Hardware

- 4 × M3 × 6 mm – protoboard onto the standoffs (self-tapping into the plastic)
- 4 × M3 × 10 mm – lid onto the box
- 4 × M3 × 6 mm – motor onto the bracket
- 4 × ~4 × 35 mm wood screws – bracket to the door (or VHB tape / a clamp if you rent)

## Status

The box and lid are ready to print. The motor bracket is a **first version**: the coupling to the actual lock (pulley on the thumb turn) is designed once the lock has been measured.
