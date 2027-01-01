# Plaza bench, seat facing -Y.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *
reset()
for k in range(4):
    box("locker_wood", (100, 4.5, 2), (0, -6 + k * 5, 18), bevel=0.5)
for k in range(3):
    box("locker_wood", (100, 2, 4.5), (0, 10 + k * 1.28, 24 + k * 6), rot=(-12, 0, 0), bevel=0.5)
for x in (-40, 40):
    box("steel_dark", (3, 22, 3), (x, 0, 16), bevel=0.6)
    box("steel_dark", (3, 3, 18), (x, -8, 9))
    box("steel_dark", (3, 3, 36), (x, 10, 18), rot=(-12, 0, 0))
    tube("steel_dark", [(x,-7,18), (x,-7,28), (x,-5,29), (x,7,29), (x,11,28)], 1, resolution=4, bevel_res=1)
    for y in (-8, 6.4):
        box("steel_dark", (6, 6, 1), (x,y,.5))
collision((102, 24, 20), (0, 2, 10))
PREVIEW_COLOURS.update(locker_wood=(0.55, 0.35, 0.18), steel_dark=(0.1, 0.1, 0.1))
export()
