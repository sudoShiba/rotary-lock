"""
RotaryLock - parametric 3D-printable enclosure

Generates three STL files:
  box.stl            electronics box (protoboard standoffs, DC jack, USB slot, motor cable hole)
  lid.stl            lid with button hole and vent slots above the A4988
  motor_bracket.stl  NEMA 17 stand-off bracket (shaft points towards the door, pulley in the gap)

Usage:
  pip install manifold3d trimesh numpy
  python rotarylock_enclosure.py

All sizes are in millimetres. Measure your own parts and adjust the
parameters below before printing. Print in PETG, 0.2 mm layers, 3 walls,
20 % infill. The box prints open side up, the lid prints top face down,
the bracket prints with the motor plate on the bed.
"""

from pathlib import Path
import numpy as np
import trimesh
from manifold3d import Manifold

SEG = 64  # circle smoothness

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------

# Protoboard
PCB_L, PCB_W, PCB_T = 90.0, 70.0, 1.6
PCB_HOLE_INSET = 2.5          # mounting hole centre distance from the board edges
PCB_CLEARANCE = 2.0           # gap between board edge and inner wall
STANDOFF_H = 6.0              # space under the board for solder joints
STANDOFF_D = 6.0
STANDOFF_HOLE = 2.6           # M3 self-tapping into plastic

# Box
WALL = 2.4
FLOOR = 2.0
INNER_H = 40.0                # floor to lid; A4988 + heatsink on sockets is ~30 mm above the board
CORNER_R = 4.0                # outer corner rounding
EAR_R = 4.5                   # external lid-screw columns
EAR_HOLE = 2.6                # M3 self-tapping
EAR_HOLE_DEPTH = 12.0

# Openings in the box (short wall at x = 0: power side, x = max: USB side)
DC_JACK_D = 11.0              # DC-022B panel jack
DC_JACK_Y = 20.0              # centre, measured from the outer edge at y = 0
DC_JACK_Z = 22.0              # centre height from the bottom of the box
MOTOR_SLOT_W, MOTOR_SLOT_H = 17.0, 9.0   # lets the 6-pin XH plug through
MOTOR_SLOT_Y = 55.0
MOTOR_SLOT_Z = 22.0
USB_SLOT_W, USB_SLOT_H = 14.0, 10.0      # micro-USB / USB-C plug body
USB_SLOT_Y = 22.0
USB_SLOT_Z = 21.5             # ESP32 on female headers: USB plug ~12 mm above the protoboard
ENDSTOP_HOLE_D = 5.0
ENDSTOP_Y = 55.0
ENDSTOP_Z = 15.0

# Mounting tabs on the short sides
TAB_L, TAB_W, TAB_T = 12.0, 24.0, 4.0
TAB_HOLE = 4.5

# Lid
LID_T = 2.5
LIP_H = 4.0
LIP_T = 1.6
LIP_CLEARANCE = 0.3
BUTTON_D = 12.2               # 12 mm panel push button
BUTTON_X, BUTTON_Y = 25.0, 55.0          # position on the lid, from the box origin
VENT_X, VENT_Y = 28.0, 28.0              # centre of the vent area (above the A4988)
VENT_COUNT, VENT_W, VENT_LEN, VENT_PITCH = 6, 2.0, 26.0, 4.0

# Motor bracket (NEMA 17)
NEMA_FACE = 42.3
NEMA_HOLE_SPACING = 31.0
NEMA_SCREW = 3.4
NEMA_PILOT_D = 23.0           # 22 mm pilot boss + clearance
PLATE_T = 5.0
PLATE_W = 70.0                # along the door
PLATE_H = 46.0
STANDOFF_LEG = 22.0           # gap between door and motor plate (room for a GT2 pulley)
LEG_W = 12.0
DOOR_SCREW = 4.5

# ---------------------------------------------------------------------------
# Derived
# ---------------------------------------------------------------------------
IN_L = PCB_L + 2 * PCB_CLEARANCE
IN_W = PCB_W + 2 * PCB_CLEARANCE
OUT_L = IN_L + 2 * WALL
OUT_W = IN_W + 2 * WALL
OUT_H = FLOOR + INNER_H


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def cube(x, y, z, at=(0, 0, 0)):
    return Manifold.cube([x, y, z]).translate(list(at))


def cyl(h, d, at=(0, 0, 0)):
    return Manifold.cylinder(h, d / 2, d / 2, SEG).translate(list(at))


def rounded_box(x, y, z, r, at=(0, 0, 0)):
    corners = [cyl(z, 2 * r, (cx, cy, 0)) for cx in (r, x - r) for cy in (r, y - r)]
    return Manifold.batch_hull(corners).translate(list(at))


def hole_x(d, y, z, length):
    """Round hole through a wall perpendicular to the X axis."""
    return Manifold.cylinder(length, d / 2, d / 2, SEG).rotate([0, 90, 0]).translate([-1, y, z])


def ear_positions():
    return [(0, 0), (OUT_L, 0), (0, OUT_W), (OUT_L, OUT_W)]


def export(manifold, name, out_dir):
    mesh = manifold.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3],
                         faces=np.asarray(mesh.tri_verts), process=True)
    path = out_dir / name
    tm.export(path)
    print(f"{name}: {tm.bounds[1] - tm.bounds[0]} mm, watertight={tm.is_watertight}")
    return tm


# ---------------------------------------------------------------------------
# Box
# ---------------------------------------------------------------------------
def make_box():
    shell = rounded_box(OUT_L, OUT_W, OUT_H, CORNER_R)
    for ex, ey in ear_positions():
        shell += cyl(OUT_H, 2 * EAR_R, (ex, ey, 0))
    # mounting tabs
    shell += cube(TAB_L, TAB_W, TAB_T, (-TAB_L, OUT_W / 2 - TAB_W / 2, 0))
    shell += cube(TAB_L, TAB_W, TAB_T, (OUT_L, OUT_W / 2 - TAB_W / 2, 0))

    box = shell - cube(IN_L, IN_W, INNER_H + 1, (WALL, WALL, FLOOR))

    # lid screw holes in the ears
    for ex, ey in ear_positions():
        box -= cyl(EAR_HOLE_DEPTH + 1, EAR_HOLE, (ex, ey, OUT_H - EAR_HOLE_DEPTH))
    # tab holes
    box -= cyl(TAB_T + 2, TAB_HOLE, (-TAB_L / 2 - 1, OUT_W / 2, -1))
    box -= cyl(TAB_T + 2, TAB_HOLE, (OUT_L + TAB_L / 2 + 1, OUT_W / 2, -1))

    # protoboard standoffs
    x0, y0 = WALL + PCB_CLEARANCE, WALL + PCB_CLEARANCE
    for hx in (PCB_HOLE_INSET, PCB_L - PCB_HOLE_INSET):
        for hy in (PCB_HOLE_INSET, PCB_W - PCB_HOLE_INSET):
            pos = (x0 + hx, y0 + hy, FLOOR - 0.01)
            box += cyl(STANDOFF_H, STANDOFF_D, pos)
            box -= cyl(STANDOFF_H + 1, STANDOFF_HOLE, (pos[0], pos[1], FLOOR))

    # power side (x = 0): DC jack + motor cable
    box -= hole_x(DC_JACK_D, DC_JACK_Y, DC_JACK_Z, WALL + 2)
    box -= cube(WALL + 2, MOTOR_SLOT_W, MOTOR_SLOT_H,
                (-1, MOTOR_SLOT_Y - MOTOR_SLOT_W / 2, MOTOR_SLOT_Z - MOTOR_SLOT_H / 2))
    # USB side (x = max): USB slot + end stop cable
    box -= cube(WALL + 2, USB_SLOT_W, USB_SLOT_H,
                (OUT_L - WALL - 1, USB_SLOT_Y - USB_SLOT_W / 2, USB_SLOT_Z - USB_SLOT_H / 2))
    box -= hole_x(ENDSTOP_HOLE_D, ENDSTOP_Y, ENDSTOP_Z, WALL + 2).translate([OUT_L - WALL, 0, 0])
    return box


# ---------------------------------------------------------------------------
# Lid (modelled upside down: top face on the bed, lip pointing up)
# ---------------------------------------------------------------------------
def make_lid():
    plate = rounded_box(OUT_L, OUT_W, LID_T, CORNER_R)
    for ex, ey in ear_positions():
        plate += cyl(LID_T, 2 * EAR_R, (ex, ey, 0))

    lip_l = IN_L - 2 * LIP_CLEARANCE
    lip_w = IN_W - 2 * LIP_CLEARANCE
    lip_outer = cube(lip_l, lip_w, LIP_H, (WALL + LIP_CLEARANCE, WALL + LIP_CLEARANCE, LID_T - 0.01))
    lip_inner = cube(lip_l - 2 * LIP_T, lip_w - 2 * LIP_T, LIP_H + 1,
                     (WALL + LIP_CLEARANCE + LIP_T, WALL + LIP_CLEARANCE + LIP_T, LID_T))
    lid = plate + (lip_outer - lip_inner)

    # screw holes with counterbore (head side is the bed side = outside of the lid)
    for ex, ey in ear_positions():
        lid -= cyl(LID_T + 2, 3.4, (ex, ey, -1))
        lid -= cyl(1.5 + 1, 6.2, (ex, ey, -1))

    # Lid is printed upside down, so mirror X/Y positions measured from the box origin
    def lid_xy(x, y):
        return x, OUT_W - y

    bx, by = lid_xy(BUTTON_X, BUTTON_Y)
    lid -= cyl(LID_T + LIP_H + 2, BUTTON_D, (bx, by, -1))

    vx, vy = lid_xy(VENT_X, VENT_Y)
    total = (VENT_COUNT - 1) * VENT_PITCH
    for i in range(VENT_COUNT):
        x = vx - total / 2 + i * VENT_PITCH - VENT_W / 2
        lid -= cube(VENT_W, VENT_LEN, LID_T + 2, (x, vy - VENT_LEN / 2, -1))
    return lid


# ---------------------------------------------------------------------------
# Motor bracket: plate parallel to the door, two legs to the door.
# Modelled with the motor plate on the bed (z = 0) and legs pointing up.
# ---------------------------------------------------------------------------
def make_bracket():
    plate = rounded_box(PLATE_W, PLATE_H, PLATE_T, 3)
    cx, cy = PLATE_W / 2, PLATE_H / 2

    # legs at both ends + feet with screw holes
    legs = Manifold()
    for lx in (0, PLATE_W - LEG_W):
        legs += cube(LEG_W, PLATE_H, STANDOFF_LEG + PLATE_T, (lx, 0, 0))
    bracket = plate + legs

    # motor pilot and screw holes
    bracket -= cyl(PLATE_T + 2, NEMA_PILOT_D, (cx, cy, -1))
    s = NEMA_HOLE_SPACING / 2
    for dx in (-s, s):
        for dy in (-s, s):
            bracket -= cyl(PLATE_T + 2, NEMA_SCREW, (cx + dx, cy + dy, -1))

    # door screw holes through the legs (two per leg), countersunk on the door side
    for lx in (LEG_W / 2, PLATE_W - LEG_W / 2):
        for ly in (10.0, PLATE_H - 10.0):
            bracket -= cyl(STANDOFF_LEG + PLATE_T + 2, DOOR_SCREW, (lx, ly, -1))
            bracket -= cyl(STANDOFF_LEG - 3, 9.0, (lx, ly, -1))   # screwdriver access from the plate side
    return bracket


if __name__ == "__main__":
    out = Path(__file__).parent / "stl"
    out.mkdir(exist_ok=True)
    export(make_box(), "box.stl", out)
    export(make_lid(), "lid.stl", out)
    export(make_bracket(), "motor_bracket.stl", out)
