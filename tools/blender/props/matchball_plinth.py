# Matchday Official Matchball Plinth (placed at the players' tunnel exit / midfield walkout).
# Home variant uses red team LED accents; away variant swaps to blue.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Stepped octagonal/circular stadium plinth base -----------------------------------------
cyl("steel_dark", 18.0, 2.2, (0.0, 0.0, 1.1), verts=32, bevel=0.35, name="plinth_base_lo")
cyl("steel_brushed", 16.4, 1.0, (0.0, 0.0, 2.5), verts=32, bevel=0.2, name="plinth_base_ring")
cyl("strip_home", 15.6, 1.1, (0.0, 0.0, 3.4), verts=32, name="plinth_led_bottom")

# ---- 2. Sculpted tapered central column with 4 vertical brushed-steel fins ---------------------
cyl("steel_dark", 11.5, 36.0, (0.0, 0.0, 21.8), verts=28, radius2=8.2, name="plinth_core")
# Subtle recessed glowing inner core collar
cyl("strip_home", 9.6, 1.2, (0.0, 0.0, 37.2), verts=28, name="plinth_led_top")

# 4 sculptural brushed-aluminum vertical ribs wrapping the column
for k in range(4):
    ang = k * 90.0 + 45.0
    r = math.radians(ang)
    ob = profile("steel_brushed", [
        (7.5, 3.0), (14.8, 3.0), (11.2, 39.5), (6.5, 39.5)
    ], 2.2, loc=(0.0, 0.0, 0.0), bevel=0.35, name=f"plinth_fin_{k}")
    ob.rotation_euler = (0.0, 0.0, r)

# 4 team-colored vertical accent inlay strips between the fins
for k in range(4):
    ang = k * 90.0
    r = math.radians(ang)
    ob = profile("team_paint", [
        (8.8, 5.5), (12.0, 5.5), (9.2, 36.0), (7.2, 36.0)
    ], 3.2, loc=(0.0, 0.0, 0.0), bevel=0.3, name=f"plinth_inlay_{k}")
    ob.rotation_euler = (0.0, 0.0, r)

# ---- 3. Illuminated glass crown & stainless ball cradle ring -----------------------------------
cyl("steel_dark", 11.8, 2.4, (0.0, 0.0, 40.2), verts=32, bevel=0.4, name="plinth_crown_lo")
cyl("shop_glass", 11.2, 2.6, (0.0, 0.0, 42.6), verts=32, name="plinth_glass_disc")
cyl("steel_brushed", 11.6, 1.0, (0.0, 0.0, 44.2), verts=32, bevel=0.2, name="plinth_crown_rim")

# Sculpted 3-prong brushed-steel cradle ring supporting the matchball
ring_pts = [(6.2 * math.cos(a), 6.2 * math.sin(a), 47.0) for a in [i * 2 * math.pi / 24 for i in range(24)]]
tube("steel_brushed", ring_pts, 0.65, closed=True, resolution=4, bevel_res=2, name="ball_cradle_ring")
for k in range(3):
    a = math.radians(k * 120.0)
    tube("steel_brushed", [
        (8.5 * math.cos(a), 8.5 * math.sin(a), 44.4),
        (7.2 * math.cos(a), 7.2 * math.sin(a), 46.2),
        (6.2 * math.cos(a), 6.2 * math.sin(a), 47.0),
    ], 0.65, resolution=4, bevel_res=2, name=f"cradle_arm_{k}")

# ---- 4. Detailed Matchball resting cleanly in the cradle (radius 7.5 = real CS2 matchball!) ----
R = 7.5
BZ = 52.2
sphere("ball_white", R, (0.0, 0.0, BZ), segments=20, rings=12, name="matchball_base")

# Geometric classic star/pentagon accent panels floating 0.14 units proud for real 3D panel depth
phi = (1.0 + math.sqrt(5.0)) / 2.0
ico_dirs = [
    (0, 1, phi), (0, -1, phi), (0, 1, -phi), (0, -1, -phi),
    (1, phi, 0), (-1, phi, 0), (1, -phi, 0), (-1, -phi, 0),
    (phi, 0, 1), (-phi, 0, 1), (phi, 0, -1), (-phi, 0, -1),
]
for idx, d in enumerate(ico_dirs):
    v = Vector(d).normalized()
    p = Vector((0.0, 0.0, BZ)) + v * (R - 0.15)
    ob = cyl("team_paint" if idx % 2 == 0 else "steel_dark", 2.35, 0.55, tuple(p), verts=5, name=f"ball_panel_{idx}")
    ob.rotation_euler = v.to_track_quat("Z", "Y").to_euler()

# ---- 5. Collision ------------------------------------------------------------------------------
collision((34.0, 34.0, 62.0), (0.0, 0.0, 31.0))

PREVIEW_COLOURS.update(
    steel_dark=(0.10, 0.11, 0.12),
    steel_brushed=(0.76, 0.78, 0.81),
    shop_glass=(0.55, 0.78, 0.90),
    team_paint=(0.72, 0.07, 0.09),
    team_paint_away=(0.09, 0.22, 0.68),
    strip_home=(0.95, 0.15, 0.16),
    strip_away=(0.16, 0.48, 0.98),
    ball_white=(0.95, 0.95, 0.93),
)

export(variants={"away": {"team_paint": "team_paint_away", "strip_home": "strip_away"}})
