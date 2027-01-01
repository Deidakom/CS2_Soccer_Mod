# Row of waist-high tripod turnstiles across a gate (350 wide), entry towards +Y. Only the
# cabinets collide, the 46-unit lanes between them stay open.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *
reset()
N = 6
for k in range(N):
    x = -175 + k * 70
    box("steel_brushed", (16, 60, 40), (x, 0, 20), bevel=2)
    box("steel_dark", (17, 30, 4), (x, 0, 41), bevel=1)
    box("steel_dark", (12, 14, 4), (x, -20, 41), bevel=.6)
    box("car_glass", (9, 10, 1), (x, -20, 43))
    box("ticket_glow", (6, 1, 1), (x, -24, 43.5))
    box("steel_dark", (12, 1, 10), (x, -30, 32))
    for side in (-1, 1):
        box("ticket_glow", (5, .6, 1.4), (x + side*1.6, -30.6, 32), rot=(0, side*40, 0))
    if k < N - 1:
        cyl("steel_dark", 4, 6, (x + 10, -6, 34), rot=(0, 90, 0), verts=12)
        # Three separate arms on a tilted hub. No collision in the lanes.
        for a in (0, 120, 240):
            rad = math.radians(a)
            delta = Vector((17, 19*math.sin(rad), 19*math.cos(rad)-15))
            arm = cyl("steel_brushed", 1.15, delta.length,
                      Vector((x + 12, -6, 34)) + delta / 2, verts=10)
            arm.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    collision((16, 60, 40), (x, 0, 20))
PREVIEW_COLOURS.update(steel_brushed=(0.55, 0.56, 0.58), steel_dark=(0.1, 0.1, 0.1), ticket_glow=(0.1, 0.9, 0.3))
export()
