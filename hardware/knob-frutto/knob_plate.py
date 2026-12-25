# Printed cover plate, BTicino Living International style, with a round opening for
# the CrowPanel rotary knob. Goes with wall_frame and hides the old MC04 footprint.
# Run: /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd knob_plate.py
# Output (next to this file): knob_plate.step/.stl. Also rebuilds wall_frame and fit_test,
# whose parameters (outline, opening, tongues) are shared.
#
# Pressed on last, over the knob: four tongues bend on the ribs in the frame seats.
# Print face down, 0.2 mm, no supports, no brim.
# Frame: as wall_frame.py (x = height, y = width, +z = into the wall, z=0 = plate front).
import os
import sys
import FreeCAD, Part
from FreeCAD import Vector as V

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wall_frame as k

# ---- parameters ------------------------------------------------------------
EDGE_R = 6.0             # soft front edge: an arc from 45 deg (prints clean) to vertical
CHAMFER = 0.6            # opening edge
ROOT_R = 1.5             # tongue root fillet; fits the seat lead-in

H, W, CORNER_R, RIM, DEPTH = k.PLATE_H, k.PLATE_W, k.PLATE_R, k.RIM, k.WALL_FACE
TONGUE_X, TONGUE_Y, TONGUE_Z = k.TONGUE_X, k.TONGUE_Y, k.TONGUE_Z
T, R0 = k.PLATE_T, k.OPEN_R


def outline(inset, z):               # rounded rectangle wire
    a, b, r = H / 2 - inset, W / 2 - inset, CORNER_R - inset
    q = r * (1 - 0.5 ** 0.5)
    e = []
    for (x0, y0), (xm, ym), (x1, y1), (x2, y2) in (
            ((a, b - r), (a - q, b - q), (a - r, b), (r - a, b)),
            ((r - a, b), (q - a, b - q), (-a, b - r), (-a, r - b)),
            ((-a, r - b), (q - a, q - b), (r - a, -b), (a - r, -b)),
            ((a - r, -b), (a - q, q - b), (a, r - b), (a, b - r))):
        e.append(Part.Arc(V(x0, y0, z), V(xm, ym, z), V(x1, y1, z)).toShape())
        e.append(Part.makeLine(V(x1, y1, z), V(x2, y2, z)))
    return Part.Wire(e)


def slab(inset, z0, z1):
    return Part.Face(outline(inset, z0)).extrude(V(0, 0, z1 - z0))


def tongue(sx, sy):
    x0, x1 = TONGUE_X
    zc = T + ROOT_R                  # fillet centre height
    y0 = TONGUE_Y[0]
    p = lambda x, z: V(x, y0, z)
    c = ROOT_R * 0.5 ** 0.5
    e = [Part.makeLine(p(x0 - ROOT_R, T - 0.5), p(x0 - ROOT_R, T)),
         Part.Arc(p(x0 - ROOT_R, T), p(x0 - ROOT_R + c, zc - c), p(x0, zc)).toShape(),
         Part.makeLine(p(x0, zc), p(x0, TONGUE_Z)),
         Part.makeLine(p(x0, TONGUE_Z), p(x1, TONGUE_Z)),
         Part.makeLine(p(x1, TONGUE_Z), p(x1, zc)),
         Part.Arc(p(x1, zc), p(x1 + ROOT_R - c, zc - c), p(x1 + ROOT_R, T)).toShape(),
         Part.makeLine(p(x1 + ROOT_R, T), p(x1 + ROOT_R, T - 0.5)),
         Part.makeLine(p(x1 + ROOT_R, T - 0.5), p(x0 - ROOT_R, T - 0.5))]
    s = Part.Face(Part.Wire(e)).extrude(V(0, TONGUE_Y[1] - y0, 0))
    if sx < 0:
        s = s.mirror(V(0, 0, 0), V(1, 0, 0))
    return s if sy > 0 else s.mirror(V(0, 0, 0), V(0, 1, 0))


def build():
    h = EDGE_R * 0.5 ** 0.5          # height of the rounded edge
    n = 8
    wires = [outline(EDGE_R - (EDGE_R ** 2 - (h - h * i / n) ** 2) ** 0.5, h * i / n) for i in range(n + 1)]
    s = Part.makeLoft(wires, True, False).fuse(slab(0, h, DEPTH))
    s = s.cut(slab(RIM, T, DEPTH + 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            s = s.fuse(tongue(sx, sy))
    s = s.cut(k.cyl(R0, -1, DEPTH + 1))
    s = s.cut(Part.makeCone(R0 + CHAMFER, R0, CHAMFER))
    return s.removeSplitter()


plate = build()
k.check("knob_plate", plate)
k.export("knob_plate", plate)
