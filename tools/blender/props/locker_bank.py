# Four open player lockers on a wall (wall at +Y, open towards -Y) with a bench in front: name
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *
reset()
# plate, shirt with number on a hanger, boots below, towel on the bench. Home; variant away.
SHIRT = [(-0.5, 0), (0.5, 0), (0.5, 0.62), (0.84, 0.54), (0.98, 0.76), (0.56, 0.98), (0.2, 1.0), (0, 0.9),
         (-0.2, 1.0), (-0.56, 0.98), (-0.98, 0.76), (-0.84, 0.54), (-0.5, 0.62)]
N, CW, CD, CH = 4, 34, 22, 96
for k in range(N):
    x = -N * CW / 2 + CW * (k + 0.5)
    num = str([7, 10, 9, 4][k])
    box("locker_wood", (CW, 2, CH), (x, CD / 2, CH / 2 + 6))
    for s in (-1, 1):
        box("locker_wood", (1.6, CD, CH), (x + s * (CW / 2 - 0.8), 0, CH / 2 + 6))
    box("locker_wood", (CW-3.2, CD, 1.6), (x, 0, CH + 6))
    box("locker_wood", (CW-3.2, CD, 1.6), (x, 0, 22))
    box("locker_wood", (CW-3.2, CD, 1.6), (x, 0, CH - 10))
    box("team_paint", (CW - 6, 1, 6), (x, -CD / 2 - 0.2, CH + 1), bevel=0.3)
    label = text("jersey_number", num, 4, (x, -CD / 2 - 0.9, CH + 1), depth=0.2)
    label.data.bevel_depth = 0
    label.data.resolution_u = 3
    sh = profile("jersey_home", [(px * 14, pz * 22) for px, pz in SHIRT], 1.4, bevel=0.3, segments=1)
    sh.location = (x, 2, 46)
    label = text("jersey_number", num, 7, (x, 0.8, 58), depth=0.2)
    label.data.bevel_depth = 0
    label.data.resolution_u = 3
    # Keep the whole hanger connected, from the shirt shoulders to the rail.
    cyl("steel_brushed", .7, CW - 2, (x,2,79), rot=(0,90,0), verts=10)
    tube("steel_brushed", [(x-8,2,66), (x-6,2,70), (x,2,74), (x+6,2,70), (x+8,2,66)], .55, resolution=4, bevel_res=1)
    tube("steel_brushed", [(x,2,72), (x,2,77), (x,0,80), (x,2,81), (x,3.8,79)], .38, resolution=4, bevel_res=1)
    # Under-shelf diffuser, perforated panel, padded team insert and toe kick.
    box("ceiling_light", (25, 2.4, .45), (x,-7,84.95))
    box("team_paint", (CW-4, .4, 57), (x,9.7,54))
    for vent in range(3):
        box("steel_dark", (19, .45, .6), (x,9.6,90+vent*2))
    box("steel_dark", (CW-3, CD-2, 2), (x,0,6), segments=1)
    box("locker_wood", (CW-4, CD-4, 5), (x,0,2.5), segments=1)
    # Contrasting hem and collar edging on both kits.
    box("jersey_number", (13.8,.22,.55), (x,1.24,47.3))
    for side in (-1,1):
        box("jersey_number", (3.4,.22,.55), (x+side*1.35,1.24,66.8), rot=(0,-side*36,0))
    if k % 2:
        for i in range(2):
            box("towel", (17,12,2.3), (x-2,0,88+i*2.35), bevel=.7, segments=1)
    else:
        cyl("water_blue", 2.2, 7.5, (x+7,-2,90.6), verts=12)
        cyl("steel_dark", 1.6, 1, (x+7,-2,94.8), verts=10)
        cyl("jersey_number", 2.26, 2, (x+7,-2,91), verts=12)
    for s in (-1, 1):
        sphere("boot", 1, (x + s * 5, -2, 26), scale=(4, 9, 3.2), segments=12, rings=6)
        sphere("boot", 1, (x+s*5, 2, 28), scale=(3.6,4.6,4), segments=10, rings=5)
        for y in (-3,-1,1):
            box("jersey_number", (3.4,.45,.24), (x+s*5, y,29.3 + .28*(y+3)), rot=(14,0,0))
        box("team_paint", (6,13,.55), (x+s*5,-2,23.2), bevel=.22, segments=1)
    if k != 2:
        tx = x + (6 if k % 2 else -3)
        box("towel", (14, 10, 1.4), (tx,-25,20.2), bevel=0.6)
        for d in (-5,5):
            box("team_paint", (.9,9.5,.15), (tx+d,-25,20.9))
    else:
        cyl("towel", 2.7, 13, (x,-24,22.2), rot=(0,90,0), verts=16)
        cyl("team_paint", 2.75, 1.2, (x+3.8,-24,22.2), rot=(0,90,0), verts=16)
box("locker_wood", (N * CW, 14, 3), (0, -CD / 2 - 13, 18), bevel=0.8)
for x in (-N * CW / 2 + 8, N * CW / 2 - 8):
    box("steel_dark", (4, 10, 16), (x, -CD / 2 - 13, 8))
collision((N * CW, CD, CH + 8), (0, 0, (CH + 8) / 2))
collision((N * CW, 14, 20), (0, -CD / 2 - 13, 10))
PREVIEW_COLOURS.update(locker_wood=(0.55, 0.35, 0.18), team_paint=(0.7, 0.05, 0.06), jersey_home=(0.7, 0.05, 0.06), jersey_number=(1, 1, 1),
                       steel_brushed=(0.55, 0.56, 0.58), steel_dark=(0.1, 0.1, 0.1), boot=(0.05, 0.05, 0.05), towel=(0.95, 0.95, 0.95))
export(variants={"away": {"jersey_home": "jersey_away", "team_paint": "team_paint_away"}})
