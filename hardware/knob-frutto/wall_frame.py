# Printed wall frame that puts the Elecrow CrowPanel 1.28" rotary knob in the hole left
# by a Webasto MultiControl MC04. Hidden behind the printed cover plate (knob_plate.py).
# Run: /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd wall_frame.py
# Output (next to this file): wall_frame.step/.stl, fit_test.step/.stl
#
# wall_frame = flange on the wall, screwed through the 4 old MC04 holes, with a plug that
#              drops into the cutout. The knob goes in from the front and is held by two
#              M2x6 screws from the back (they replace the stock back-shell screws).
# fit_test   = thin flange ring and plug only: try it in the real hole first.
# Order: knob into the frame, cables, frame on the wall (4 screws), plate pressed on last.
# Print both front face down, no brim. wall_frame needs supports only inside the bore,
# under the back floor.
# Frame: x = height, y = width, z = depth, z=0 = plate front, +z = into the wall.
import os
import FreeCAD, Part
from FreeCAD import Vector as V

OUT = os.path.dirname(os.path.abspath(__file__))

# ---- wall, from the MC04 drilling template ----------------------------------
CUT_H, CUT_W = 63.0, 98.0
HOLE_X, HOLE_Y = 21.5, 54.0          # screw holes, from the cutout centre (4 mm in the wall)

# ---- parameters -------------------------------------------------------------
WALL_FACE = 7.0          # plate front to the wall
PLATE_H, PLATE_W, PLATE_R = 82.4, 124.2, 12.0   # old MC04 footprint 80.4 x 122.2, + 1 per side
PLATE_T = 1.5
RIM = 2.0                # plate side wall
GAP = 0.3                # plate back to frame face
PROUD = -3.0             # plate front to the back edge of the rotating ring (v3: sunk, 3 mm behind;
                         # v2 had it 2 mm in front, so v3 is 5 mm deeper)
OPEN_R = 25.5            # round plate opening: 1.85 mm halo around the 47.3 mm ring
CUP_CL = 0.3             # halo cup radius beyond the opening, so its edge stays hidden
CL = 0.25                # radial clearance around the 46 mm base
FIT = 0.3                # plug to cutout, per side
EDGE = 0.4               # frame to plate rim, per side
SKIN = 2.0               # front skin over the cutout
WALL = 2.0               # plug walls
FLOOR = 2.0              # back floor: the knob is screwed against it
SCREW = 2.4              # M2 clearance hole
HOLE_D, HEAD_D = 4.2, 5.4            # original MC04 screws: 4 mm shaft, 5 mm countersunk head
ROT = 0                  # turn the knob in 90 deg steps, e.g. to bring the USB-C to a side slot
SLOT = 14.0              # cable slots left and right of the knob
# clip seats: the plate tongues bend on two small ribs (TUNE: more = tighter)
TONGUE_X, TONGUE_Y, TONGUE_Z = (25.5, 27.0), (38.5, 43.5), 9.0
PINCH = 0.15

# ---- CrowPanel, from the vendor STEP (distances along its axis) -------------
BASE_R = 23.0
RING_R = 23.65
BASE_BACK = -0.5         # back of the LED base
RING_BACK = 4.7          # back edge of the ring
SHELL_BACK = -7.7        # back of the shell
SCREW_XY = 13.51         # the two screws sit on one diagonal

Z0 = RING_BACK - PROUD               # z = Z0 - knob axis position
Z_SEAT = Z0 - SHELL_BACK             # the shell back rests here
Z_END = Z_SEAT + FLOOR               # back of the frame
FACE_Z = PLATE_T + GAP               # frame front face
CUP_Z = Z0 - BASE_BACK               # halo cup, level with the back of the LED base
CUP_R = OPEN_R + CUP_CL
R_IN = BASE_R + CL
R_OUT = CUP_R + 1.5


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, z0, z1, x=0, y=0):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0))


def cone(r0, r1, z0, z1, x=0, y=0):
    return Part.makeCone(r0, r1, z1 - z0, V(x, y, z0))


def rect(h, w, r, z0, z1):           # block with rounded corners
    b = box(-h / 2, h / 2, -w / 2, w / 2, z0, z1)
    return b.makeFillet(r, [e for e in b.Edges if abs(e.BoundBox.ZLength - (z1 - z0)) < 1e-6])


def four(s):                         # same thing in all four corners
    m = s.mirror(V(0, 0, 0), V(1, 0, 0))
    return [s, m] + [t.mirror(V(0, 0, 0), V(0, 1, 0)) for t in (s, m)]


def flange(z0):
    i = 2 * (RIM + EDGE)
    return rect(PLATE_H - i, PLATE_W - i, PLATE_R - RIM - EDGE, z0, WALL_FACE)


def plug(z0, z1):
    h, w = CUT_H - 2 * FIT, CUT_W - 2 * FIT
    return rect(h, w, 2.5, z0, z1), rect(h - 2 * WALL, w - 2 * WALL, 1.0, z0, z1 + 1)


def seat():                          # (block, slot) for one plate tongue
    (x0, x1), (y0, y1) = TONGUE_X, TONGUE_Y
    block = box(x0 - 2.5, CUT_H / 2 - FIT - 0.5, y0 - 2.25, y1 + 2.25, FACE_Z, Z_END)
    a, b, c, d = x0 - 0.4, x1 + 0.3, y0 - 0.25, y1 + 0.25
    slot = box(a, b, c, d, 0, Z_END + 1)

    def loop(o, z):
        p = [V(a - o, c - o, z), V(b + o, c - o, z), V(b + o, d + o, z), V(a - o, d + o, z)]
        return Part.makePolygon(p + p[:1])
    slot = slot.fuse(Part.makeLoft([loop(1.7, FACE_Z - 0.2), loop(0, FACE_Z + 1.5)], True, True))
    t = x1 - PINCH                   # rib: ramp, then straight to the back
    for y in (c + 0.8, d - 1.6):
        p = [V(b + .1, y, 5.2), V(b, y, 5.2), V(t, y, 6.4), V(t, y, Z_END), V(b + .1, y, Z_END)]
        slot = slot.cut(Part.Face(Part.makePolygon(p + p[:1])).extrude(V(0, 0.8, 0)))
    return block, slot


def build_frame():
    outer, inner = plug(FACE_Z + SKIN, Z_END)
    s = flange(FACE_Z).fuse(outer).cut(inner)
    # collar around the knob, tied to the top and bottom plug walls
    s = s.fuse(cyl(R_OUT, FACE_Z, Z_END)).fuse(box(-CUT_H / 2 + 1, CUT_H / 2 - 1, -14, 14, FACE_Z, Z_END))
    block, slot = seat()
    for b in four(block):
        s = s.fuse(b)
    s = s.cut(cyl(R_IN, 0, Z_SEAT))
    s = s.cut(cyl(CUP_R, 0, CUP_Z)).cut(cone(CUP_R, R_IN, CUP_Z, CUP_Z + CUP_R - R_IN))
    # back floor: connectors, buttons, cables, two screws
    tools = [box(-10, 11.8, -16.5, 16.5, Z_SEAT - 1, Z_END + 1),
             box(5, 16.6, 10, 16.5, Z_SEAT - 1, Z_END + 1)]
    tools += [cyl(SCREW / 2, Z_SEAT - 1, Z_END + 1, k * SCREW_XY, -k * SCREW_XY) for k in (-1, 1)]
    for t in tools:
        t.rotate(V(0, 0, 0), V(0, 0, 1), ROT)
        s = s.cut(t)
    # side slots, open to the back, behind the halo cup so no light gets out
    s = s.cut(box(-SLOT / 2, SLOT / 2, -R_OUT - 1, R_OUT + 1, CUP_Z + CUP_R - R_IN + 0.2, Z_END + 1))
    for t in four(slot):
        s = s.cut(t)
    r, h = HEAD_D / 2, (HEAD_D - HOLE_D) / 2
    hole = cone(r, HOLE_D / 2, FACE_Z, FACE_Z + h).fuse(cyl(HOLE_D / 2, 0, 20))   # 90 deg
    hole.translate(V(HOLE_X, HOLE_Y, 0))
    for t in four(hole):
        s = s.cut(t)
    return s.removeSplitter()


def build_test():
    z0 = WALL_FACE - 1.2             # thin, but the holes and outline are the real ones
    outer, inner = plug(z0, WALL_FACE + 3)
    s = flange(z0).fuse(outer).cut(inner)
    for t in four(cyl(HOLE_D / 2, 0, 20, HOLE_X, HOLE_Y)):
        s = s.cut(t)
    return s.removeSplitter()


def check(name, s):
    assert s.isValid() and len(s.Solids) == 1, (name, s.isValid(), len(s.Solids))
    b = s.BoundBox
    print("%s: %.1f x %.1f x %.1f mm, %.1f cm3" % (name, b.XLength, b.YLength, b.ZLength, s.Volume / 1000))


def export(name, s):
    import MeshPart
    s.exportStep(os.path.join(OUT, name + ".step"))
    MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=0.2).write(
        os.path.join(OUT, name + ".stl"))


def main():
    assert Z0 - RING_BACK >= PLATE_T + GAP + 1, "ring would touch the frame face"
    assert OPEN_R >= RING_R + 1, "the plate must pass over the ring"
    assert HOLE_Y + HEAD_D / 2 < PLATE_W / 2 - RIM - EDGE - 0.8, "screw head too close to the frame edge"
    assert Z_END - WALL_FACE <= 30, "deeper than the old MC04"
    for name, s in (("wall_frame", build_frame()), ("fit_test", build_test())):
        check(name, s)
        export(name, s)
    print("frame face z=%.1f, wall z=%.1f, frame back z=%.1f (%.1f behind the wall)"
          % (FACE_Z, WALL_FACE, Z_END, Z_END - WALL_FACE))


main()
