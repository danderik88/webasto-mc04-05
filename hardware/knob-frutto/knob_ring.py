# Translucent diffuser ring for the sunk CrowPanel knob (v3): a thin tube in the halo cup,
# between the rotating ring (R 23.65) and the cup wall, at the level of the 5 WS2812 LEDs.
# The black plate is lit only through it. Press fit: six crush ribs (TUNE: RIB_PINCH).
# Run: /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd knob_ring.py
# Output (next to this file): knob_ring.step/.stl. Print standing on its end, clear
# PLA, no supports, no brim.
# Seating: dropped in from the front after the knob; its back face is a 45 deg cone that sits on
# the cone floor of the cup (axial stop, self-centring); six ribs grip the cup wall R 25.8;
# two notches in the front edge let a screwdriver tip pry it out (plate off first). Frame: as wall_frame.py (+z = into the wall).
import os
import sys
import FreeCAD, Part
from FreeCAD import Vector as V

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wall_frame as k

R_IN = k.RING_R + 0.25           # clears the rotating ring (R 23.65) and the base (R 23)
R_OUT = k.CUP_R - 0.2            # loose in the cup; the ribs do the gripping
Z0, Z1 = k.FACE_Z, k.CUP_Z + k.CUP_R - R_IN + 0.5   # long; the back is trimmed to the cup cone below
SEAT_GAP = 0.05          # ring back to cup cone
RIBS, RIB_W, RIB_PINCH, RIB_Z0 = 6, 1.0, 0.15, k.FACE_Z + 2.0


WALLS = (2.4,)     # chosen after the diffusion test (0.8/1.2/1.7/2.4 tried); add more to build variants
STEP_Z = 3.4             # in front of this the bore stays at R_IN (the rotating ring is R 23.65)


def build(wall):
    r_in = R_OUT - wall
    # in front of STEP_Z the bore clears the rotating ring; behind it only the base (R 23)
    s = k.cyl(R_OUT, Z0, Z1).cut(k.cyl(max(r_in, R_IN), Z0 - 1, STEP_Z)).cut(k.cyl(r_in, STEP_Z, Z1 + 1))
    for i in range(RIBS):
        r = k.box(R_OUT - 0.5, k.CUP_R + RIB_PINCH, -RIB_W / 2, RIB_W / 2, RIB_Z0, Z1)
        r.rotate(V(0, 0, 0), V(0, 0, 1), i * 360 / RIBS)
        s = s.fuse(r)
    # back face = the cup's 45 deg cone floor, shifted back by SEAT_GAP
    top = k.CUP_Z - SEAT_GAP
    s = s.common(k.cone(k.CUP_R + top - Z0, k.CUP_R + top - Z1, Z0, Z1))
    for t in (k.box(-1.5, 1.5, 22.5, R_OUT + 1, Z0 - 1, Z0 + 1.2),
              k.box(-1.5, 1.5, -R_OUT - 1, -22.5, Z0 - 1, Z0 + 1.2)):
        s = s.cut(t)
    return s.removeSplitter()


assert R_OUT - WALLS[-1] >= k.BASE_R + 0.15, "thickest variant touches the knob base"
for w in WALLS:
    ring = build(w)
    name = "knob_ring" if w == WALLS[0] else "knob_ring_w%02d" % round(w * 10)
    k.check(name, ring)
    k.export(name, ring)
