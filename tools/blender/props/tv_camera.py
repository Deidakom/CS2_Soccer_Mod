# Broadcast camera on a tripod with a long lens, lens towards -Y.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *
reset()
for a in (0, 120, 240):
    r = math.radians(a)
    tube("steel_dark", [(0, 0, 44), (math.cos(r) * 18, math.sin(r) * 18, 0)], 1)
cyl("steel_dark", 2, 8, (0, 0, 46), verts=10)
box("camera_body", (16, 28, 16), (0, 2, 58), bevel=2)
cyl("camera_body", 5, 34, (0, -26, 60), rot=(90, 0, 0), verts=16)
cyl("car_glass", 4.2, 1, (0, -43.5, 60), rot=(90, 0, 0), verts=16)
box("steel_dark", (10, 8, 6), (0, 14, 70), bevel=1)
box("ticket_glow", (2, 1, 1), (5, 16, 62))
# Zoom rings and rectangular matte box, open at both ends.
for y, radius in [(-14, 6), (-21, 5.6), (-30, 5.8), (-37, 6)]:
    cyl("steel_dark", radius, 2, (0, y, 60), rot=(90, 0, 0), verts=16)
for s in (-1, 1):
    box("camera_body", (16, 11, .8), (0, -42, 60 + 6.5 * s))
    box("camera_body", (.8, 11, 13), (7.6 * s, -42, 60))
    for j in range(6):
        box("steel_dark", (.5, .9, 6), (s * 8, j * 2 - 4, 59))
    tube("steel_dark", [(s*4, -7, 66), (s*4, -7, 71), (s*4, 5, 71), (s*4, 5, 66)], .75, resolution=4, bevel_res=1)
    tube("steel_dark", [(s*4, 9, 52), (s*11, 16, 50), (s*13, 30, 49)], .8, resolution=3, bevel_res=1)
    cyl("camera_body", 1.4, 10, (s*13, 30, 49), rot=(90,0,0), verts=10)
box("camera_body", (16, 3, 10), (0, 17, 72), bevel=.7)
box("car_glass", (14, .5, 8), (0, 18.6, 72))
box("car_taillight", (5, 1, 1.6), (0, -12, 65))
tube("steel_dark", [(6,15,57), (12,24,46), (12,22,28), (3,15,27), (0,4,43)], .45, resolution=5, bevel_res=1)
for a in (0, 120, 240):
    x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
    tube("steel_dark", [(0, 0, 17), (11*x, 11*y, 17)], .55, resolution=2, bevel_res=1)
    cyl("steel_dark", 1.9, 1.2, (18*x, 18*y, .6), verts=8)
cyl("camera_body", 5, 4, (0, 0, 50), verts=12)
collision((40, 40, 70), (0, 0, 35))
PREVIEW_COLOURS.update(steel_dark=(0.1, 0.1, 0.1), camera_body=(0.15, 0.15, 0.16), car_glass=(0.04, 0.06, 0.09), ticket_glow=(1, 0.1, 0.1))
export()
