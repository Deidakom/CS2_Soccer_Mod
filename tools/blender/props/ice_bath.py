# V11 Pro Sports Cryo-Recovery Ice Bath Tub with digital chiller unit, entry stairs & handrail.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()
random.seed(42)

# ---- 1. Insulated stainless-steel tub with wood-slat outer cladding & wide rolled rim ----------
# Floor base & dark rubber vibration mat underneath
box("rubber_black", (92.0, 62.0, 1.4), (-4.0, 0.0, 0.7), bevel=0.3, name="anti_slip_mat")
box("steel_brushed", (80.0, 50.0, 5.0), (0.0, 0.0, 3.8), bevel=0.8, name="tub_floor")

# Inner stainless steel basin walls
for s in (-1, 1):
    box("steel_brushed", (5.5, 50.0, 33.0), (s * 37.2, 0.0, 19.5), bevel=1.0, name=f"tub_wall_x_{s}")
    box("steel_brushed", (70.0, 5.5, 33.0), (0.0, s * 22.2, 19.5), bevel=1.0, name=f"tub_wall_y_{s}")

# Outer vertical spa-wood architectural slats wrapping the front/back/right sides
for k in range(-11, 12):
    for sy in (-1, 1):
        box("frame_wood", (2.8, 1.6, 30.0), (k * 3.4, sy * 25.4, 18.0), bevel=0.25, name=f"slat_y_{sy}_{k}")
for k in range(-6, 7):
    box("frame_wood", (1.6, 2.8, 30.0), (40.4, k * 3.6, 18.0), bevel=0.25, name=f"slat_x_{k}")

# Wide ergonomic rolled brushed-steel top rim collar + internal seated bench ledge
for s in (-1, 1):
    box("steel_brushed", (8.5, 53.0, 2.8), (s * 37.2, 0.0, 36.2), bevel=0.9, name=f"rim_x_{s}")
    box("steel_brushed", (76.0, 8.5, 2.8), (0.0, s * 22.2, 36.2), bevel=0.9, name=f"rim_y_{s}")
box("steel_brushed", (16.0, 38.0, 14.0), (26.0, 0.0, 13.0), bevel=1.2, name="inner_seat")

# Water intake jets & recessed underwater blue LED glow bar
for sy in (-10.0, 10.0):
    cyl("steel_dark", 2.2, 1.5, (-34.2, sy, 22.0), rot=(0, 90, 0), verts=14, name=f"jet_{sy:.0f}")
box("ticket_glow", (48.0, 1.0, 1.2), (0.0, 19.2, 24.0), name="underwater_led")

# ---- 2. Chilled water surface + 28 varied crystalline ice blocks -------------------------------
box("water_blue", (69.0, 39.0, 1.2), (0.0, 0.0, 29.0), name="ice_water")
for k in range(28):
    ix = random.uniform(-29.0, 29.0)
    iy = random.uniform(-15.5, 15.5)
    sx = random.uniform(3.2, 7.2)
    sy = random.uniform(3.0, 6.5)
    sz = random.uniform(2.0, 4.2)
    box("ice", (sx, sy, sz), (ix, iy, 29.6 + random.uniform(-0.3, 0.5)),
        rot=(random.uniform(-18, 18), random.uniform(-18, 18), random.uniform(0, 90)),
        bevel=0.6, segments=1, name=f"ice_chunk_{k}")

# ---- 3. Digital Cryo-Chiller Tower on +X end (48..66) with glowing temperature readout ---------
box("steel_dark", (18.0, 26.0, 34.0), (50.5, 0.0, 18.0), bevel=1.0, name="chiller_body")
box("steel_brushed", (18.6, 26.6, 2.0), (50.5, 0.0, 35.2), bevel=0.35, name="chiller_top")
# Cooling louver slats on front of chiller
for kz in range(6):
    box("steel_brushed", (0.8, 18.0, 1.4), (50.5, -13.2, 7.0 + kz * 3.0), bevel=0.15, name=f"chiller_vent_{kz}")
# Glowing digital temperature display ("4°C" feel) + control buttons
box("camera_body", (9.0, 12.0, 1.2), (50.5, 0.0, 36.4), rot=(0, -18, 0), bevel=0.3, name="chiller_screen_bezel")
box("ticket_glow", (6.5, 9.5, 0.5), (50.9, 0.0, 36.9), rot=(0, -18, 0), name="chiller_lcd")
# Insulated braided hoses connecting chiller into tub
for sy in (-7.0, 7.0):
    tube("rubber_black", [(42.0, sy, 12.0), (40.5, sy, 12.0), (39.5, sy, 16.0)], 1.3, resolution=6, name=f"chiller_hose_{sy:.0f}")

# ---- 4. Two-step non-slip spa entry stairs on -X side + stainless steel safety handrail --------
for idx, (sx, sz) in enumerate([(-57.0, 10.0), (-46.5, 20.0)]):
    box("steel_dark", (10.5, 34.0, sz), (sx, 0.0, sz / 2.0 + 1.0), bevel=0.5, name=f"step_base_{idx}")
    box("frame_wood", (11.2, 35.0, 2.0), (sx, 0.0, sz + 1.2), bevel=0.35, name=f"step_tread_{idx}")
    box("rubber_black", (2.2, 32.0, 0.5), (sx - 3.6, 0.0, sz + 2.3), name=f"step_grip_{idx}")

# Swept brushed-steel entry safety handrail on one side of the steps
tube("steel_brushed", [
    (-61.0, -16.5, 1.5), (-61.0, -16.5, 36.0), (-54.0, -16.5, 44.0), (-38.0, -16.5, 46.0), (-38.0, -16.5, 36.0)
], 1.15, resolution=10, bevel_res=3, name="safety_rail")
cyl("steel_dark", 2.6, 1.0, (-61.0, -16.5, 1.8), verts=14, name="rail_flange")

collision((124.0, 56.0, 38.0), (2.0, 0.0, 19.0))
export()
