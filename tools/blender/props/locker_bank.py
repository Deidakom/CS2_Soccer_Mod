# V2 Pro Champions-League Player Locker Bank (4 open player cubbies, wall at +Y, open towards -Y).
# Drop-in replacement for tools/blender/props/locker_bank.py with exact footprint & away variant:
#   - Matte dark steel architectural framing + warm oak wood interior + glowing team LED channels
#   - Illuminated player number header plaques + 3D contoured jerseys on chrome hangers
#   - Built-in padded dark-leather player bench with recessed under-bench LED strip & ventilated boot bay
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

SHIRT = [(-0.48, 0.0), (0.48, 0.0), (0.48, 0.60), (0.86, 0.52), (1.0, 0.74), (0.58, 0.98), (0.20, 1.0),
         (0.0, 0.88), (-0.20, 1.0), (-0.58, 0.98), (-1.0, 0.74), (-0.86, 0.52), (-0.48, 0.60)]
N, CW, CD, CH = 4, 34.0, 24.0, 98.0
TOTAL_W = N * CW

# Continuous architectural matte-steel outer surround, crown canopy & recessed toe-kick
box("steel_dark", (TOTAL_W + 4.0, CD + 6.0, 4.5), (0.0, -2.0, CH + 7.2), bevel=0.5, name="locker_crown")
box("strip_home", (TOTAL_W - 4.0, 1.0, 1.2), (0.0, -CD / 2.0 - 4.8, CH + 7.2), bevel=0.15, name="crown_led_strip")
box("steel_dark", (TOTAL_W + 2.0, CD, 5.0), (0.0, 0.0, 2.5), bevel=0.3, name="locker_plinth")

for k in range(N):
    x = -TOTAL_W / 2.0 + CW * (k + 0.5)
    num = str([7, 10, 9, 4][k])
    # Warm wood back panel + dark matte architectural divider fins with brushed aluminum front edge
    box("locker_wood", (CW - 2.0, 1.8, CH), (x, CD / 2.0 - 1.0, CH / 2.0 + 5.0), name=f"back_{k}")
    for s in (-1, 1):
        box("steel_dark", (2.0, CD, CH), (x + s * (CW / 2.0 - 1.0), 0.0, CH / 2.0 + 5.0), bevel=0.25, name=f"div_{k}_{s}")
        box("steel_brushed", (0.7, 1.2, CH - 6.0), (x + s * (CW / 2.0 - 1.0), -CD / 2.0 - 0.4, CH / 2.0 + 5.0), bevel=0.15, name=f"div_trim_{k}_{s}")

    # Vertical glowing team LED light channels inside each cubby (instant pro-club ambiance!)
    for s in (-1, 1):
        box("strip_home", (0.7, 0.8, 56.0), (x + s * (CW / 2.0 - 2.5), CD / 2.0 - 3.0, 56.0), bevel=0.1, name=f"cubby_led_{k}_{s}")

    # Padded team-colored acoustic backboard insert behind the jersey
    box("team_paint", (CW - 7.0, 1.2, 54.0), (x, CD / 2.0 - 2.4, 56.0), bevel=0.4, name=f"back_pad_{k}")

    # Upper personal shelf + lower boot cubby shelf + warm under-shelf LED light bar
    box("steel_dark", (CW - 4.0, CD - 1.5, 1.8), (x, -0.5, CH - 12.0), bevel=0.2, name=f"shelf_top_{k}")
    box("ceiling_light", (CW - 8.0, 2.2, 0.5), (x, -6.5, CH - 13.1), name=f"shelf_light_{k}")
    box("steel_dark", (CW - 4.0, CD - 1.5, 1.8), (x, -0.5, 21.0), bevel=0.2, name=f"shelf_boot_{k}")

    # Illuminated player header plaque (dark frame + team color bar + raised crisp jersey number)
    box("steel_dark", (CW - 4.0, 1.8, 9.5), (x, -CD / 2.0 - 0.5, CH + 0.5), bevel=0.35, name=f"plaque_bg_{k}")
    box("team_paint", (CW - 7.0, 0.8, 6.8), (x, -CD / 2.0 - 1.3, CH + 0.5), bevel=0.2, name=f"plaque_col_{k}")
    lbl = text("jersey_number", num, 4.6, (x, -CD / 2.0 - 1.9, CH + 0.5), depth=0.3)
    lbl.data.bevel_depth = 0
    lbl.data.resolution_u = 3

    # Chrome clothes rail + sculpted curved hanger + contoured 3D jersey with white collar/hem trim
    cyl("steel_brushed", 0.75, CW - 4.0, (x, 1.5, 81.0), rot=(0, 90, 0), verts=12, name=f"rail_{k}")
    tube("steel_brushed", [(x - 9.0, 1.5, 67.0), (x - 5.5, 1.5, 72.0), (x, 1.5, 75.5), (x + 5.5, 1.5, 72.0), (x + 9.0, 1.5, 67.0)],
         0.55, resolution=4, bevel_res=2, name=f"hanger_{k}")
    tube("steel_brushed", [(x, 1.5, 74.5), (x, 1.5, 79.5), (x, 0.0, 81.8), (x, 2.2, 82.0)],
         0.38, resolution=4, bevel_res=1, name=f"hook_{k}")

    sh = profile("jersey_home", [(px * 14.2, pz * 23.0) for px, pz in SHIRT], 2.2, bevel=0.55, segments=2, smooth=True, name=f"shirt_{k}")
    sh.location = (x, 1.5, 45.5)
    # Crisp jersey number + white collar/hem accents
    jnum = text("jersey_number", num, 7.6, (x, 0.1, 57.5), depth=0.3)
    jnum.data.bevel_depth = 0
    jnum.data.resolution_u = 3
    box("jersey_number", (13.6, 0.4, 0.7), (x, 0.35, 47.0), name=f"hem_{k}")
    for side in (-1, 1):
        box("jersey_number", (3.6, 0.4, 0.65), (x + side * 1.4, 0.35, 67.2), rot=(0, -side * 34, 0), name=f"collar_{k}_{side}")

    # Upper personal shelf items: neatly folded team towels & sports water bottle
    for ti in range(2):
        box("towel", (14.5, 11.5, 2.2), (x - 4.5, -1.0, CH - 10.0 + ti * 2.3), bevel=0.65, name=f"towel_top_{k}_{ti}")
    cyl("water_blue" if k % 2 == 0 else "bottle_red", 2.0, 7.8, (x + 8.5, -2.5, CH - 7.2), verts=14, name=f"l_bot_{k}")
    cyl("jersey_number", 1.7, 1.4, (x + 8.5, -2.5, CH - 2.7), verts=12, name=f"l_cap_{k}")

    # Lower ventilated boot cubby: pair of sculpted football boots + glowing ventilation louvers
    for s in (-1, 1):
        bx = x + s * 5.6
        sphere("boot", 1.0, (bx, -2.0, 25.0), scale=(3.8, 8.8, 3.0), segments=12, rings=6, name=f"boot_f_{k}_{s}")
        sphere("boot", 1.0, (bx, 2.2, 27.5), scale=(3.4, 4.4, 3.8), segments=10, rings=5, name=f"boot_h_{k}_{s}")
        box("team_paint", (5.8, 12.6, 0.65), (bx, -2.0, 22.3), bevel=0.2, name=f"sole_{k}_{s}")
        for ly in (-3.2, -1.2, 0.8):
            box("jersey_number", (3.2, 0.45, 0.25), (bx, ly, 28.1 + 0.25 * (ly + 3.2)), rot=(14, 0, 0), name=f"lace_{k}_{s}_{ly:.1f}")

    # Individual upholstered dark-leather seat cushion & team piping integrated in front of each locker
    box("leather_dark", (CW - 3.5, 16.5, 3.8), (x, -CD / 2.0 - 9.0, 19.6), bevel=1.1, segments=2, name=f"seat_pad_{k}")
    box("team_paint", (CW - 5.5, 1.0, 1.0), (x, -CD / 2.0 - 17.2, 19.6), bevel=0.2, name=f"seat_pipe_{k}")

    # Folded/rolled sideline towel resting on alternate seats
    if k in (0, 3):
        box("towel", (13.0, 9.5, 1.6), (x + (4.0 if k == 0 else -4.0), -CD / 2.0 - 9.5, 22.2), bevel=0.55, name=f"seat_towel_{k}")
    elif k == 2:
        cyl("towel", 2.5, 12.0, (x, -CD / 2.0 - 9.0, 23.8), rot=(0, 90, 0), verts=16, name=f"roll_towel_{k}")

# Continuous dark-steel bench base, recessed under-bench LED strip & brushed-steel foot rail
box("steel_dark", (TOTAL_W, 17.5, 14.0), (0.0, -CD / 2.0 - 8.8, 10.5), bevel=0.4, name="bench_base")
box("strip_home", (TOTAL_W - 6.0, 0.8, 1.0), (0.0, -CD / 2.0 - 17.6, 4.2), bevel=0.15, name="bench_under_led")
cyl("steel_brushed", 0.9, TOTAL_W - 4.0, (0.0, -CD / 2.0 - 19.8, 5.5), rot=(0, 90, 0), verts=12, name="bench_footrail")
for fx in (-TOTAL_W / 2.0 + 10.0, 0.0, TOTAL_W / 2.0 - 10.0):
    box("steel_brushed", (2.0, 3.0, 1.6), (fx, -CD / 2.0 - 18.2, 5.5), bevel=0.2, name=f"rail_br_{fx:.0f}")

collision((TOTAL_W + 4.0, CD + 2.0, CH + 10.0), (0.0, 0.0, (CH + 10.0) / 2.0))
collision((TOTAL_W, 20.0, 22.0), (0.0, -CD / 2.0 - 10.0, 11.0))

PREVIEW_COLOURS.update(
    locker_wood=(0.52, 0.34, 0.18),
    team_paint=(0.72, 0.07, 0.09),
    team_paint_away=(0.09, 0.22, 0.68),
    jersey_home=(0.74, 0.07, 0.09),
    jersey_away=(0.09, 0.22, 0.68),
    jersey_number=(0.98, 0.98, 0.98),
    strip_home=(0.98, 0.14, 0.16),
    strip_away=(0.16, 0.48, 0.98),
    ceiling_light=(1.0, 0.96, 0.86),
    steel_brushed=(0.74, 0.76, 0.79),
    steel_dark=(0.10, 0.11, 0.12),
    leather_dark=(0.08, 0.09, 0.12),
    boot=(0.05, 0.05, 0.06),
    towel=(0.94, 0.94, 0.91),
    water_blue=(0.24, 0.56, 0.90),
    bottle_red=(0.76, 0.08, 0.09),
)

export(variants={"away": {"jersey_home": "jersey_away", "team_paint": "team_paint_away", "strip_home": "strip_away"}})
