# Stadium VIP Executive Balcony Module (4 plush 3D padded VIP chairs, tempered glass parapet
# with brushed-steel handrail, drinks counter ledge & glowing LED tier fascia strip).
# Width 128 along Y (-64..+64), depth 58 along X (-32..+26), facing +X towards the pitch.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Elevated executive concrete/rubber floor slab + glowing tier fascia --------------------
box("steel_dark", (58.0, 128.0, 5.0), (-3.0, 0.0, 2.5), bevel=0.45, name="vip_slab")
box("floor_rubber", (54.0, 126.0, 0.8), (-3.0, 0.0, 5.4), bevel=0.15, name="vip_carpet")
# Front stadium fascia overhang with glowing team LED strip (visible from the pitch!)
box("steel_dark", (4.0, 128.0, 16.0), (26.0, 0.0, -2.0), bevel=0.4, name="vip_fascia")
box("steel_brushed", (4.6, 128.0, 1.8), (26.0, 0.0, 5.4), bevel=0.25, name="vip_fascia_cap")
box("strip_home", (1.2, 124.0, 2.2), (28.1, 0.0, -2.0), bevel=0.2, name="vip_fascia_led")

# ---- 2. Tempered glass balustrade with spider clamps, stainless handrail & drinks ledge --------
box("shop_glass", (1.2, 124.0, 32.0), (24.0, 0.0, 22.0), bevel=0.1, name="vip_glass_rail")
# Vertical brushed-steel stanchion posts + glass spider clamps
for py in (-62.0, -20.0, 20.0, 62.0):
    box("steel_dark", (2.6, 2.6, 33.5), (24.0, py, 22.2), bevel=0.35, name=f"vip_post_{py:.0f}")
    for cz in (12.0, 32.0):
        cyl("steel_brushed", 1.1, 2.6, (24.0, py + (3.2 if py < 60 else -3.2), cz), rot=(0, 90, 0), verts=10, name=f"vip_clamp_{py:.0f}_{cz:.0f}")
# Brushed stainless top handrail & dark wood/steel drinks counter ledge on the inside
cyl("steel_brushed", 1.4, 128.0, (24.0, 0.0, 39.2), rot=(90, 0, 0), verts=14, name="vip_handrail")
box("locker_wood", (9.5, 124.0, 1.6), (18.5, 0.0, 35.0), bevel=0.35, name="vip_drinks_ledge")
# 4 subtle cup-holders + drinks glasses on the VIP ledge
for cy in (-45.0, -15.0, 15.0, 45.0):
    cyl("steel_brushed", 2.0, 0.5, (18.5, cy + 7.5, 36.0), verts=14, name=f"cup_ring_{cy:.0f}")
    if cy in (-45.0, 15.0):
        cyl("shop_glass", 1.35, 5.0, (18.5, cy + 7.5, 38.6), verts=12, name=f"vip_glass_{cy:.0f}")

# ---- 3. Four plush 3D executive padded VIP stadium seats (facing +X) ---------------------------
# Continuous mounting rail under the 4 VIP seats
box("steel_dark", (6.5, 114.0, 3.2), (-14.0, 0.0, 12.5), bevel=0.35, name="vip_seat_beam")
for py in (-45.0, 0.0, 45.0):
    box("steel_dark", (14.0, 4.0, 7.0), (-14.0, py, 8.8), bevel=0.35, name=f"vip_seat_leg_{py:.0f}")

for idx, yc in enumerate([-45.0, -15.0, 15.0, 45.0]):
    # Outer sculpted team-color shell + thick dark-leather seat & backrest cushion
    box("team_paint", (20.0, 22.5, 3.8), (-11.0, yc, 17.5), bevel=0.8, name=f"vip_pan_shell_{idx}")
    box("leather_dark", (18.5, 19.5, 4.2), (-10.2, yc, 19.8), bevel=1.1, name=f"vip_pan_pad_{idx}")
    # Reclined ergonomic backrest shell + quilted leather cushion + headrest pillow
    box("team_paint", (4.2, 22.5, 29.0), (-21.8, yc, 33.0), rot=(0, -11, 0), bevel=0.9, name=f"vip_back_shell_{idx}")
    box("leather_dark", (4.4, 18.8, 25.0), (-19.2, yc, 33.2), rot=(0, -11, 0), bevel=1.1, name=f"vip_back_pad_{idx}")
    box("team_paint", (2.8, 13.5, 6.2), (-20.4, yc, 46.8), rot=(0, -11, 0), bevel=0.8, name=f"vip_headrest_{idx}")
    box("jersey_trim", (1.0, 10.5, 0.9), (-18.8, yc, 47.6), rot=(0, -11, 0), bevel=0.15, name=f"vip_head_trim_{idx}")
    # Shared padded VIP armrests with brushed trim
    for bs in (-1, 1):
        ay = yc + bs * 12.2
        box("steel_dark", (14.5, 1.8, 2.2), (-12.5, ay, 27.0), bevel=0.35, name=f"vip_arm_{idx}_{bs}")
        box("leather_dark", (14.0, 2.6, 1.6), (-12.0, ay, 28.6), bevel=0.5, name=f"vip_armpad_{idx}_{bs}")

# ---- 4. Collision ------------------------------------------------------------------------------
collision((58.0, 128.0, 42.0), (-3.0, 0.0, 21.0))

PREVIEW_COLOURS.update(
    steel_dark=(0.10, 0.11, 0.12),
    steel_brushed=(0.74, 0.76, 0.79),
    floor_rubber=(0.12, 0.13, 0.15),
    shop_glass=(0.55, 0.78, 0.88),
    locker_wood=(0.45, 0.28, 0.14),
    team_paint=(0.72, 0.07, 0.09),
    team_paint_away=(0.09, 0.22, 0.68),
    leather_dark=(0.08, 0.09, 0.12),
    strip_home=(0.95, 0.15, 0.16),
    strip_away=(0.16, 0.48, 0.98),
    jersey_trim=(0.94, 0.94, 0.92),
)

export(variants={"away": {"team_paint": "team_paint_away", "strip_home": "strip_away"}})
