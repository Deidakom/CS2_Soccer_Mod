# V11 Commercial 2-Tier Pro Gym Dumbbell & Bumper-Plate Rack, front -Y.
# Angled A-frame steel uprights with rubber floor pads, lipped trays holding 16 graduated pro
# urethane dumbbells with knurled chrome handles, plus side Olympic bumper plate storage horn.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Heavy-duty angled A-frame uprights & lipped dumbbell trays -----------------------------
for sx in (-51.0, 0.0, 51.0):
    box("steel_dark", (4.0, 30.0, 3.0), (sx, 0.0, 2.2), bevel=0.5, name=f"rack_foot_{sx:.0f}")
    box("rubber_black", (4.6, 31.0, 1.0), (sx, 0.0, 0.5), name=f"rack_pad_{sx:.0f}")
    box("steel_dark", (3.8, 5.5, 38.0), (sx, 6.0, 21.0), rot=(-12, 0, 0), bevel=0.5, name=f"rack_post_b_{sx:.0f}")
    box("steel_dark", (3.8, 5.5, 24.0), (sx, -8.5, 14.0), rot=(10, 0, 0), bevel=0.5, name=f"rack_post_f_{sx:.0f}")

# Two angled steel dumbbell shelves with front catch lips & brushed accent trim
for idx, (tz, ty) in enumerate([(22.0, -7.5), (36.5, 4.5)]):
    box("steel_dark", (106.0, 13.5, 2.2), (0.0, ty, tz), rot=(-16, 0, 0), bevel=0.4, name=f"shelf_{idx}")
    box("steel_brushed", (106.4, 1.2, 3.2), (0.0, ty - 6.6, tz - 1.2), rot=(-16, 0, 0), bevel=0.25, name=f"shelf_lip_{idx}")

# ---- 2. 16 graduated pro urethane dumbbells with knurled chrome handles & weight endcaps -------
for k in range(8):
    dx = -42.0 + k * 12.0
    for tier, (tz, ty, r_base) in enumerate([(26.2, -7.5, 3.4), (40.5, 4.5, 4.1)]):
        rad = r_base + k * 0.16
        # Chrome handle + grip center swell
        cyl("steel_brushed", 0.95, 6.8, (dx, ty, tz), rot=(0, 90, 0), verts=12, name=f"db_bar_{tier}_{k}")
        # Thick beveled rubber weight heads + brushed center endcap discs
        for s in (-1, 1):
            cyl("rubber_black", rad, 3.2, (dx + s * 4.2, ty, tz), rot=(0, 90, 0), verts=16, bevel=0.45, name=f"db_head_{tier}_{k}_{s}")
            cyl("steel_brushed", rad * 0.42, 3.5, (dx + s * 4.2, ty, tz), rot=(0, 90, 0), verts=14, name=f"db_cap_{tier}_{k}_{s}")

# ---- 3. Side Olympic bumper plate tree horn (+X side) with color-coded plates ------------------
box("steel_dark", (16.0, 22.0, 2.6), (68.0, 0.0, 1.8), bevel=0.4, name="plate_base")
box("steel_dark", (4.0, 4.0, 34.0), (68.0, 0.0, 18.0), bevel=0.5, name="plate_post")
cyl("steel_brushed", 1.8, 16.0, (68.0, 0.0, 17.5), rot=(90, 0, 0), verts=16, name="plate_horn")
for idx, (py, rad, trim_mat) in enumerate([(-5.2, 13.5, "team_paint"), (-1.8, 12.0, "paint_blue"), (1.6, 10.5, "trophy_gold"), (4.8, 9.0, "paint_white")]):
    cyl("rubber_black", rad, 2.8, (68.0, py, 17.5), rot=(90, 0, 0), verts=28, bevel=0.45, name=f"plate_{idx}")
    cyl(trim_mat, rad * 0.72, 3.0, (68.0, py, 17.5), rot=(90, 0, 0), verts=24, name=f"plate_ring_{idx}")
    cyl("steel_brushed", 2.4, 3.1, (68.0, py, 17.5), rot=(90, 0, 0), verts=16, name=f"plate_hub_{idx}")

collision((134.0, 32.0, 46.0), (10.0, 0.0, 23.0))
export()
