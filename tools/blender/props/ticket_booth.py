# Ticket booth beside a gate: glass windows on the -Y side, TICKETS sign.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *
reset()
box("paint_blue", (120, 90, 110), (0, 0, 55), bevel=2)
box("paint_white", (130, 100, 8), (0, 0, 114), bevel=2)
for x in (-30, 30):
    box("shop_glass", (44, 2, 46), (x, -45, 70))
    box("steel_brushed", (50, 10, 2), (x, -50, 46), bevel=0.5)
    box("steel_dark", (4, 1, 8), (x, -46.5, 54))
    for s in (-1, 1):
        box("steel_brushed", (1.3, 2, 46), (x + 22*s, -46, 70))
    box("steel_dark", (45, 2, 2), (x, -46, 85))
    # Talkback grille, transaction slot, hooded contactless reader.
    cyl("steel_dark", 4, 1, (x, -46.5, 66), rot=(90,0,0), verts=16)
    for k in (-2, 0, 2):
        box("steel_brushed", (5, .5, .7), (x, -47, 66+k))
    box("steel_dark", (12, 4, .4), (x, -50, 47.1))
    box("steel_dark", (7, 7, 3), (x+16, -50, 49), rot=(20,0,0), bevel=.5)
    box("ticket_glow", (4, 2, .5), (x+16, -51, 50.5), rot=(20,0,0))
    box("ceiling_light", (36, 3, 1), (x, -47, 109.7))
box("steel_dark", (119, 1.5, 7), (0, -45, 5))
box("sign_back", (110, 8, 24), (0, -20, 130), bevel=2)
text("sign_letters", "TICKETS", 16, (0, -24.5, 130), depth=1.5)
collision((122, 92, 118), (0, 0, 59))
PREVIEW_COLOURS.update(paint_blue=(0.05, 0.15, 0.5), paint_white=(0.85, 0.85, 0.85), shop_glass=(0.5, 0.65, 0.75), sign_back=(0.05, 0.05, 0.08), sign_letters=(1, 0.85, 0.1))
export()
