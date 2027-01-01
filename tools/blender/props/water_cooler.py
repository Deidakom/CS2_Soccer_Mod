# Water cooler with a blue bottle.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *
reset()
box("paint_white", (24, 24, 70), (0, 0, 35), bevel=2)
cyl("water_blue", 10, 34, (0, 0, 88), verts=24, bevel=2)
box("steel_dark", (14, 2, 10), (0, -12.5, 52), bevel=0.6)
for x in (-4, 4):
    box("team_paint" if x < 0 else "paint_blue", (2.4, 2, 2.4), (x, -14, 55), bevel=0.4)
box("steel_dark", (17,4,1), (0,-13,46), segments=1)
for x in (-4,4):
    cyl("steel_brushed", .8, 3.6, (x,-14,52.4), verts=10)
for z in (75,79,97,101):
    cyl("water_blue", 10.45, 1.25, (0,0,z), verts=24)
for z in range(7,19,2):
    box("steel_dark", (15,.4,.6), (0,-12,z))
collision((24, 24, 106), (0, 0, 53))
export()
