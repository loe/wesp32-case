#!/usr/bin/env python3
"""Build the DIN-rail version of the wESP32 case base.

Reads stl/5657-wesp32-box.stl, writes stl/wesp32-case-base-din.stl and
stl/wesp32-case-din-plate.3mf (base + lid; 3MF files are git-ignored).

    pip install trimesh numpy scipy networkx shapely mapbox_earcut manifold3d lxml
    python scripts/build_din_base.py

Coordinates (mm): origin at the corner of the original shell.
  x  0 = Ethernet wall (points DOWN when mounted), 90.2 = opposite wall (UP)
  y  along the DIN rail
  z  0 = underside of the original 3 mm floor; the DIN mount is below it
"""
from pathlib import Path
import numpy as np
import trimesh
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union

STL = Path(__file__).resolve().parent.parent / "stl"
E = 0.01                 # overlap so unions fuse cleanly

# --- DIN rail mount (EN 60715 35 mm top-hat rail) ---------------------------
DEPTH = 5.6              # how far the mount reaches behind the rail face (whole 0.2 mm layers)
# Rail spacing copied from the USW-Flex DIN clip, whose fit test printed and latched well.
X_LO, X_HI = 11.0, 46.5  # rail channel: 35 mm rail + 0.25 each side
LEDGE = 3.0              # fixed hook reach under the rail's lower lip: flat 1.6, then a chamfer
SLOT = 1.4               # slot height for the 1 mm lip
BITE = 1.8               # how far the latch reaches behind the rail's upper lip
HOOK_TIP = X_HI - 0.25 - BITE
GAP_XY, GAP_Z = 0.8, 0.8   # print-in-place clearances
Y_MID = 31.3
SPRING_T = 1.2
# Ceilings step up (springs, then latch, then rail channel at 0) so the slicer sees
# three short bridges instead of one 79 mm one that would sag onto the latch.
Z_GUIDE, Z_SPRING = -0.4, -0.8

# --- Board clips ------------------------------------------------------------
# PCB sits at x 2.85-77.85, y 10.3-50.3, z 9.0-10.6
PCB_Y = (10.3, 50.3)
SIDE_PLAY = 0.30         # was 0.15
LIP_GAP = 0.30           # above the board at the Ethernet end; was 0.10
LIP_TILT = 6.5           # degrees the board can tilt on the way in; was ~1
ARM_T, ARM_X, ARM_ROOT = 1.3, (66.0, 74.0), -4.0
CLIP_GRIP = 1.0          # overlap onto the board; was 2.2


def prism(points, axis, lo, hi):
    """Extrude a 2D polygon along an axis. 2D coords: x->(y,z) y->(x,z) z->(x,y)."""
    poly = points if isinstance(points, Polygon) else Polygon(points)
    m = trimesh.creation.extrude_polygon(poly.buffer(0), hi - lo)
    v = m.vertices.copy()
    a, b, h = v[:, 0], v[:, 1], v[:, 2] + lo
    m.vertices = np.column_stack({"x": (h, a, b), "y": (a, h, b), "z": (a, b, h)}[axis])
    m.fix_normals()
    return m


def block(x, y, z):
    return prism(rect(x[0], y[0], x[1], y[1]), "z", *z)


def union(*m):
    return trimesh.boolean.union(list(m), engine="manifold")


def cut(a, *b):
    return trimesh.boolean.difference([a, *b], engine="manifold")


def mirror_y(m):
    """Mirror about the board's centre line."""
    m = m.copy()
    m.vertices[:, 1] = sum(PCB_Y) - m.vertices[:, 1]
    m.invert()
    return m


def load_parts():
    m = trimesh.load(STL / "5657-wesp32-box.stl", force="mesh")
    parts = sorted(m.split(only_watertight=False), key=lambda p: -p.bounding_box.volume)
    origin = parts[0].bounds[0].copy()
    for p in parts:
        p.apply_translation(-origin)
    return parts


def din_mount(shell):
    s = shell.section(plane_origin=[0, 0, 0.5], plane_normal=[0, 0, 1])
    outline = Polygon(max(s.discrete, key=len)[:, :2]).buffer(0)
    length = outline.bounds[2]
    slab = prism(outline, "z", -DEPTH, E)

    # rail channel, leaving the fixed hook; the slot widens so the rail can tilt in
    channel = prism([(X_LO, 0), (X_HI, 0), (X_HI, -DEPTH - 1), (X_LO + LEDGE, -DEPTH - 1),
                     (X_LO + LEDGE, -SLOT - 0.8), (X_LO + 1.6, -SLOT), (X_LO, -SLOT)], "y", -1, 64)
    # relieve the bottom edge so it clears the wall while tilting on
    relief = prism([(-1, -DEPTH - 1), (2.5, -DEPTH - 1), (-1, -DEPTH + 2.5)], "y", -1, 64)

    # sliding latch: wider at the top so it cannot fall out of its 45 degree guide
    b, t, z0, z1 = 5.5, 8.3, -DEPTH, -4.6
    prof = [(b, z0), (b, z1), (t, z1 + t - b), (t, Z_GUIDE - GAP_Z)]
    slider = prism([(Y_MID + y, z) for y, z in prof] + [(Y_MID - y, z) for y, z in prof[::-1]],
                   "x", HOOK_TIP, length + 2)
    g = GAP_XY
    gprof = [(b + g, z0 - 1), (b + g, z1), (t + g, z1 + t - b), (t + g, Z_GUIDE)]
    guide = prism([(Y_MID + y, z) for y, z in gprof] + [(Y_MID - y, z) for y, z in gprof[::-1]],
                  "x", X_HI - 1, length + 5)
    # hook: 1 mm lip slides in above it, 45 degree cam pushes it back when snapping on
    slider = cut(slider,
                 block((HOOK_TIP - 1, X_HI + 0.4), (0, 63), (-SLOT, 1)),
                 prism([(HOOK_TIP - 1, -DEPTH - 1), (HOOK_TIP - 1, -2.2), (HOOK_TIP, -2.2),
                        (HOOK_TIP + 3.3, -DEPTH), (HOOK_TIP + 3.3, -DEPTH - 1)], "y", 0, 63))
    # pull tab with a screwdriver slot, sticking out of the top of the case
    tab = cut(block((length + 1, length + 9), (Y_MID - t, Y_MID + t), (-DEPTH, Z_GUIDE - GAP_Z)),
              block((length + 3.5, length + 6.5), (Y_MID - 4, Y_MID + 4), (-9, 1)))

    # folded springs either side of the latch
    xb, xa, wall = 51.7, 55.5, X_HI + 4
    pocket = block((wall, 59.5), (Y_MID - 28.2 - GAP_XY, Y_MID + 28.2 + GAP_XY), (-DEPTH - 1, Z_SPRING))
    z = (-DEPTH, Z_SPRING - GAP_Z)
    springs, posts = [], []
    for sgn in (1, -1):
        yy = lambda a, c: tuple(sorted((Y_MID + sgn * a, Y_MID + sgn * c)))
        springs += [block((xa, xa + SPRING_T), yy(5, 28.2), z),
                    block((xb, xa + SPRING_T), yy(26.5, 28.2), z),
                    block((xb, xb + SPRING_T), yy(9.5, 28.2), z)]
        posts.append(block((wall - 1, xb + SPRING_T), yy(8.9, 11), (-DEPTH, Z_SPRING + E)))

    fixed = union(cut(slab, channel, relief, guide, pocket), *posts)
    latch = union(slider, tab, *springs)
    return fixed, latch


def board_clips(base):
    """Loosen the rigid clips and replace the two snapping ones."""
    y0, y1 = PCB_Y[0] - SIDE_PLAY, PCB_Y[1] + SIDE_PLAY
    # Ethernet end: side play, plus a lip underside that slopes up so the board can tilt
    lip = lambda x: 10.6 + LIP_GAP + (x - 4.7) * np.tan(np.radians(LIP_TILT))
    front = prism([(4, 9), (10.5, 9), (10.5, lip(10.5)), (4, lip(4))], "y", y0, y1)
    # shorter lips (droop less when printed)
    trim = block((4, 10.5), (12.0, 48.6), (9, 14))
    # far end: side play and end play at the stops
    rear = block((68, 78.3), (y0, y1), (9, 11))
    base = cut(base, front, trim, rear)

    # new snap clips: thin, rooted in a well in the DIN mount so they are twice as long
    yi, yo, tip = 51.1, 51.1 + ARM_T, PCB_Y[1] - CLIP_GRIP
    well = block((ARM_X[0] - 0.6, ARM_X[1] + 0.6), (50.45, yo + 1.8), (ARM_ROOT, 3 + E))
    arm = prism([(yi - 0.4, ARM_ROOT - E), (yi, ARM_ROOT + 0.5), (yi, 10.2), (tip, 11.4), (tip, 12.0),
                 (yo - 0.5, 12.0 + yo - 0.5 - tip), (yo, 12.0 + yo - 0.5 - tip),
                 (yo, ARM_ROOT + 0.5), (yo + 0.5, ARM_ROOT - E)], "x", *ARM_X)
    return union(cut(base, well, mirror_y(well)), arm, mirror_y(arm))


def build():
    parts = load_parts()
    fixed, latch = din_mount(parts[0])
    # 0 shell; 11,12 far-end shelves; 17,18 Ethernet-end clips (2,3 ears and 19,20 old snaps dropped)
    base = board_clips(union(*(parts[i] for i in (0, 11, 12, 17, 18)), fixed))
    return parts, union(base, latch), latch


if __name__ == "__main__":
    _, base, _ = build()
    assert base.is_watertight and base.body_count == 1, (base.is_watertight, base.body_count)
    base.apply_translation(-base.bounds[0])
    base.export(STL / "wesp32-case-base-din.stl")
    lid = trimesh.load(STL / "wesp32-case-lid.stl")
    lid.apply_translation([0, base.extents[1] + 10, 0])
    scene = trimesh.Scene()
    scene.add_geometry(base, node_name="base-din", geom_name="base-din")
    scene.add_geometry(lid, node_name="lid", geom_name="lid")
    scene.export(STL / "wesp32-case-din-plate.3mf")
    print("base", base.extents.round(1), "mm,", round(base.volume / 1000, 1), "cm3")
