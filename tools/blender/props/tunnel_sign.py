# Over the players' tunnel exit: THIS IS SOCCERMOD ARENA, hung from the ceiling, front towards -Y.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *
reset()
box("sign_back", (150,4,19), (0,0,1.5), bevel=.6, segments=1)
label = text("paint_white","SOCCERMOD ARENA",11,(0,-2.5,1.5),depth=.65)
label.data.bevel_depth=0
label.data.resolution_u=3
for x in (-62,62):
    cyl("steel_dark",1,5,(x,0,13),verts=8)
    box("ceiling_light",(16,.5,1.4),(x,-2.2,1.5))
export()
