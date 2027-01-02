# V11 Pro Stadium Medical & Physio Trolley with lipped stainless trays, curved push handles,
# swivel casters, detailed team medical bag, athletic tape rolls, cold-spray cans & bottles.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Lipped stainless steel 2-tier medical cart with tubular push handles & swivel casters --
for tz in (13.0, 39.0):
    box("steel_brushed", (50.0, 30.0, 1.8), (0.0, 0.0, tz), bevel=0.4, name=f"tray_{tz:.0f}")
    # Raised protective perimeter lip around each tray
    for sy in (-14.5, 14.5):
        box("steel_brushed", (50.4, 1.0, 3.0), (0.0, sy, tz + 1.4), bevel=0.2, name=f"lip_y_{tz:.0f}_{sy:.0f}")
    for sx in (-24.5, 24.5):
        box("steel_brushed", (1.0, 30.4, 3.0), (sx, 0.0, tz + 1.4), bevel=0.2, name=f"lip_x_{tz:.0f}_{sx:.0f}")

# Tubular corner posts curving into ergonomic push handles at both ends
for sx in (-24.0, 24.0):
    tube("steel_brushed", [
        (sx, -14.0, 5.0), (sx, -14.0, 44.0), (sx + (3.0 if sx > 0 else -3.0), -13.0, 47.5),
        (sx + (3.0 if sx > 0 else -3.0), 13.0, 47.5), (sx, 14.0, 44.0), (sx, 14.0, 5.0)
    ], 1.0, resolution=8, bevel_res=2, name=f"cart_rail_{sx:.0f}")
    for sy in (-14.0, 14.0):
        cyl("rubber_black", 2.4, 1.6, (sx, sy, 2.4), rot=(90, 0, 0), verts=14, name=f"wheel_{sx:.0f}_{sy:.0f}")
        box("steel_dark", (2.4, 2.2, 2.4), (sx, sy, 4.2), name=f"fork_{sx:.0f}_{sy:.0f}")

# ---- 2. Detailed pro team medical pitch bag on top tray + medical emblem -----------------------
box("team_paint", (30.0, 19.0, 15.0), (-5.0, 0.0, 47.5), bevel=2.4, segments=3, name="med_bag")
box("steel_dark", (30.8, 19.8, 2.6), (-5.0, 0.0, 53.5), bevel=0.8, name="med_bag_lid")
# Side pockets & black nylon carry straps
for sx in (-20.2, 10.2):
    box("steel_dark", (2.4, 14.0, 10.0), (sx, 0.0, 46.5), bevel=0.8, name=f"bag_pocket_{sx:.0f}")
for sx in (-12.0, 2.0):
    box("rubber_black", (2.0, 20.0, 15.6), (sx, 0.0, 47.5), bevel=0.3, name=f"bag_strap_{sx:.0f}")
# White medical cross badge on front face of bag
box("paint_white", (6.5, 0.6, 2.0), (-5.0, -9.8, 47.0), name="med_cross_h")
box("paint_white", (2.0, 0.6, 6.5), (-5.0, -9.8, 47.0), name="med_cross_v")

# Cold-spray aerosol cans beside the bag on top tray
for idx, (cx, cy) in enumerate([(16.0, -6.0), (16.0, 2.0), (20.5, -2.0)]):
    cyl("paint_white", 2.0, 10.5, (cx, cy, 45.2), verts=14, bevel=0.3, name=f"spray_can_{idx}")
    cyl("paint_blue", 1.8, 2.2, (cx, cy, 51.2), verts=14, name=f"spray_cap_{idx}")

# ---- 3. Lower tray: stack of athletic kinesio/white tape rolls + squeeze water bottles ---------
for k in range(5):
    cyl("paint_white", 2.4, 2.8, (-17.0 + k * 5.2, 7.5, 15.4), verts=14, bevel=0.3, name=f"tape_a_{k}")
    if k < 3:
        cyl("paint_white", 2.4, 2.8, (-14.5 + k * 5.2, 7.5, 18.2), verts=14, bevel=0.3, name=f"tape_b_{k}")
for k in range(4):
    cyl("water_blue", 2.4, 13.0, (6.0 + k * 5.2, -6.5, 20.5), verts=14, bevel=0.4, name=f"bottle_{k}")
    cyl("paint_white", 1.2, 1.8, (6.0 + k * 5.2, -6.5, 27.6), verts=12, name=f"bottle_nozzle_{k}")

collision((56.0, 32.0, 56.0), (0.0, 0.0, 28.0))
export()
