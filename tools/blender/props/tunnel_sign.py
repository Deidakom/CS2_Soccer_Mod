# V11 Illuminated Players' Tunnel Exit Sign: SOCCERMOD ARENA, hung from the ceiling, front towards -Y.
# Uses self-illuminated arena_letters + clean margins inside brushed-steel backlit bezel so the full
# text stays bright and crisp from end to end (never clipped or darkened).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# Sleek beveled dark housing + brushed aluminum perimeter trim bezel
box("steel_dark", (148.0, 5.0, 20.0), (0.0, 0.5, 1.5), bevel=0.8, segments=2, name="sign_body")
for sz in (-8.8, 11.8):
    box("steel_brushed", (150.0, 6.2, 1.4), (0.0, 0.2, sz), bevel=0.3, name=f"sign_trim_h_{sz:.0f}")
for sx in (-74.2, 74.2):
    box("steel_brushed", (1.6, 6.2, 22.0), (sx, 0.2, 1.5), bevel=0.3, name=f"sign_trim_v_{sx:.0f}")

# Backlit LED light strips along top & bottom inner edge
for sz in (-7.2, 10.2):
    box("ceiling_light", (140.0, 0.8, 0.9), (0.0, -2.1, sz), name=f"sign_led_{sz:.0f}")

# Bold self-illuminated 3D lettering cleanly centered with generous side margins (fits well inside 148)
label = text("arena_letters", "SOCCERMOD ARENA", 8.8, (0.0, -2.4, 1.5), depth=0.9)
label.data.bevel_depth = 0.15
label.data.resolution_u = 4

# Ceiling suspension rods with flange mounts
for x in (-58.0, 58.0):
    cyl("steel_brushed", 1.1, 6.0, (x, 0.5, 14.5), verts=12, name=f"rod_{x:.0f}")
    cyl("steel_dark", 2.4, 1.2, (x, 0.5, 17.2), verts=12, name=f"flange_{x:.0f}")

export()
