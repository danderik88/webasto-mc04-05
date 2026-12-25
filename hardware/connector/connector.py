# Printed 2x2 connectors for the MC04/05 X9(a)/X9(b) lines (2.54 mm pitch).
# Run: /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd connector.py
# Output (next to this file): plug_2x2.step/.stl, socket_2x2.step/.stl
#
# plug_2x2   = copy of the MC04 shrouded header: the harness housing plugs in.
#              Dupont MALE terminals, pushed in from the back, lance outwards.
#              Used on the sniffer (J1/J2) and on the future display.
# socket_2x2 = copy of the harness housing, with the key tab: goes into the MC04.
#              Dupont FEMALE terminals, pushed in from the back, lance outwards.
# Release a terminal: needle in the window, press the lance, pull the wire.
# Print WITHOUT brim: the brim flares the base and eats the shroud clearance.
# Frame: z = pin axis, z=0 = plug floor top (mating face). Key on the +y side.
import os
import FreeCAD, Part
from FreeCAD import Vector as V

OUT = os.path.dirname(os.path.abspath(__file__))

# ---- parameters: MEASURE the harness housing and the MC04 shroud -----------
PITCH = 2.54
HOUSING = (6.0, 6.0)     # harness housing body x, y without the key tab (MEASURE)
KEY_W = 2.0              # key tab width (MEASURE)
KEY_T = 1.0              # how far the tab sticks out of the body (MEASURE)
CL = 0.15                # clearance per side
SHROUD_H = 6.0           # MC04 shroud depth = housing insertion depth (MEASURE)
FLOOR = 1.5              # plug floor; male pins stick out ~6 - FLOOR
BACK_H = 11.0            # plug cavity for terminal bodies + crimp
SOCKET_H = 14.0          # socket total height (female terminal ~7.5 + crimp)
FRONT = 1.0              # socket front wall; the female terminal tip rests on it
PIN_HOLE = 1.3           # socket front holes for the 0.64 mm pins
TERM = 1.9               # Dupont terminal box side (MEASURE); channel = TERM + 2*0.1
SOCKET_CL = 0.2          # socket body undersize per side: v1 (0) was too tight in the MC04 shroud
SOCKET_CH = TERM + 0.0   # socket channel: v1 (TERM + 0.2) let the female terminals wobble
CATCH = 4.5              # plug: shoulder -> male lance tip (MEASURE)
CATCH_F = 5.0            # socket: female tip -> lance tip (MEASURE)
WIN_W = 1.2              # lance window width
WALL_SIDE = 1.4          # plug walls
WALL_END = 2.6           # plug x walls: carry the zip-tie grooves
PIN_SLOT = 1.0           # square slot for the 0.64 mm square pin (keeps it from turning)
TIE = (3.2, 1.2)         # zip-tie groove width x depth
MIN_WALL = 0.4           # thinnest printable wall (0.4 nozzle)

CH = TERM + 0.2
cav_w = PITCH + CH                       # outer faces of the two channel rows
inner_x, inner_y = HOUSING[0] + 2 * CL, HOUSING[1] + 2 * CL
out_x, out_y = inner_x + 2 * WALL_END, inner_y + 2 * WALL_SIDE
PINS = [(sx * PITCH / 2, sy * PITCH / 2) for sx in (-1, 1) for sy in (-1, 1)]


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def window(x, y, z0, z1, half):        # lance window from the channel out through the wall
    ya, yb = (cav_w / 2 - 0.1, half + 2) if y > 0 else (-half - 2, -cav_w / 2 + 0.1)
    return box(x - WIN_W / 2, x + WIN_W / 2, ya, yb, z0, z1)


# ---- plug (MC04-style shrouded header) ----
plug = box(-out_x / 2, out_x / 2, -out_y / 2, out_y / 2, -FLOOR - BACK_H, SHROUD_H)
plug = plug.cut(box(-inner_x / 2, inner_x / 2, -inner_y / 2, inner_y / 2, 0, SHROUD_H + 1))
plug = plug.cut(box(-KEY_W / 2 - CL, KEY_W / 2 + CL, 0, inner_y / 2 + KEY_T + CL, 0, SHROUD_H + 1))
for x, y in PINS:
    plug = plug.cut(box(x - CH / 2, x + CH / 2, y - CH / 2, y + CH / 2, -FLOOR - BACK_H - 1, -FLOOR))
    plug = plug.cut(box(x - PIN_SLOT / 2, x + PIN_SLOT / 2, y - PIN_SLOT / 2, y + PIN_SLOT / 2, -FLOOR - 1, 1))
    plug = plug.cut(window(x, y, -FLOOR - CATCH, -FLOOR - 0.3, out_y / 2))
for sx in (-1, 1):                                                           # zip-tie grooves
    x0 = sx * out_x / 2
    plug = plug.cut(box(min(x0, x0 - sx * TIE[1]), max(x0, x0 - sx * TIE[1]),
                        -TIE[0] / 2, TIE[0] / 2, -FLOOR - BACK_H - 1, SHROUD_H + 1))
plug = plug.removeSplitter()

# ---- socket (harness-style housing with key tab) ----
hx, hy = HOUSING[0] - 2 * SOCKET_CL, HOUSING[1] - 2 * SOCKET_CL
key_w, key_t = KEY_W - 2 * SOCKET_CL, KEY_T - SOCKET_CL
socket = box(-hx / 2, hx / 2, -hy / 2, hy / 2, 0, SOCKET_H).fuse(
    box(-key_w / 2, key_w / 2, hy / 2 - 0.01, hy / 2 + key_t, 0, SHROUD_H))
for x, y in PINS:
    socket = socket.cut(box(x - SOCKET_CH / 2, x + SOCKET_CH / 2, y - SOCKET_CH / 2, y + SOCKET_CH / 2, FRONT, SOCKET_H + 1))
    socket = socket.cut(box(x - PIN_HOLE / 2, x + PIN_HOLE / 2, y - PIN_HOLE / 2, y + PIN_HOLE / 2, -1, FRONT + 0.1))
    socket = socket.cut(window(x, y, FRONT + 0.3, FRONT + CATCH_F, hy / 2 + key_t))
socket = socket.removeSplitter()

import MeshPart
for name, shape in (("plug_2x2", plug), ("socket_2x2", socket)):
    shape.exportStep(os.path.join(OUT, name + ".step"))
    MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.2).write(
        os.path.join(OUT, name + ".stl"))

# ---- self-check: the socket must fit the plug one way only ----
fit = plug.common(socket).Volume
flipped = socket.copy(); flipped.rotate(V(0, 0, 0), V(0, 0, 1), 180)
wrong = plug.common(flipped).Volume
wall_x = (hx - PITCH - SOCKET_CH) / 2                       # socket outer wall next to the channels
web = PITCH - CH                                # wall between channels (both parts)
ok = all(s.isValid() and len(s.Solids) == 1 for s in (plug, socket))
print("spina  %.1f x %.1f x %.1f mm" % (out_x, out_y, FLOOR + BACK_H + SHROUD_H))
print("presa  %.1f x %.1f x %.1f mm" % (hx, hy + key_t, SOCKET_H))
print("presa nel verso giusto: interferenza=%.2f (deve essere 0)" % fit)
print("presa girata 180: interferenza=%.2f (deve essere >0 = non entra)" % wrong)
print("parete esterna presa %.2f mm, setto tra canali %.2f mm (min %.1f)" % (wall_x, web, MIN_WALL))
ok &= fit < 0.01 and wrong > 0.5 and wall_x >= MIN_WALL and web >= MIN_WALL
print("OK" if ok else "FALLITO")
