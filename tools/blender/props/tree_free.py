# Tree for the lawns and the plaza edge (no planter): trunk, branches, clustered leaf crowns.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *
reset()
import random
random.seed(23)
tube("bark", [(0, 0, -4), (3, 1, 70), (-2, 3, 140), (1, 0, 200)], 7, resolution=4, bevel_res=1)
crowns = []
for k in range(6):
    a = k * 60 + random.uniform(-20, 20)
    ex, ey = math.cos(math.radians(a)) * 54, math.sin(math.radians(a)) * 54
    tube("bark", [(0, 0, 110 + k * 8), (ex * 0.5, ey * 0.5, 145 + k * 6), (ex, ey, 168 + k * 6)], 3, resolution=3, bevel_res=1)
    crowns.append((ex, ey, 180 + k * 6))
crowns.append((0, 0, 225))
# Broad irregular overlapping crowns. Vary the silhouettes instead of stacking
# identical round balls, with a lower triangle budget for all 120 instances.
for i, (cx, cy, cz) in enumerate(crowns):
    for j in range(5):
        a = i * 1.7 + j * math.pi / 2
        offset = 19 if j else 0
        center = (cx + math.cos(a)*offset, cy + math.sin(a)*offset, cz + random.uniform(-8, 10))
        scale = (random.uniform(.9, 1.25), random.uniform(.85, 1.2), random.uniform(.85, 1.3))
        tuft = sphere("leaves", 29 if not j else random.uniform(17, 24), center, scale=scale, segments=8, rings=5)
        for v in tuft.data.vertices:
            v.co *= random.uniform(.86, 1.14)
        tuft.data.update()
collision((14, 14, 200), (0, 0, 100))
PREVIEW_COLOURS.update(bark=(0.3, 0.2, 0.12), leaves=(0.15, 0.4, 0.12))
export()
