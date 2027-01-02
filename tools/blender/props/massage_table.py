# V11 Pro Electric Physiotherapy Treatment Table with scissor-lift frame, contoured multi-section
# upholstery, ergonomic face-cradle headrest, bolster roll, and folded towel tray.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Heavy electric scissor-lift base frame, hydraulic actuator & 4 locking casters ---------
# Base floor perimeter H-frame
for sy in (-11.0, 11.0):
    box("steel_dark", (68.0, 3.2, 3.2), (0.0, sy, 5.2), bevel=0.5, name=f"base_rail_{sy:.0f}")
for sx in (-32.0, 32.0):
    box("steel_dark", (3.2, 24.0, 3.2), (sx, 0.0, 5.2), bevel=0.5, name=f"base_end_{sx:.0f}")
    for sy in (-11.0, 11.0):
        cyl("rubber_black", 2.4, 1.8, (sx, sy, 2.4), rot=(90, 0, 0), verts=14, name=f"caster_{sx:.0f}_{sy:.0f}")
        box("steel_brushed", (2.4, 2.4, 2.0), (sx, sy, 4.0), name=f"caster_fork_{sx:.0f}_{sy:.0f}")

# Scissor-lift X-arms on both sides + central electric lift actuator piston
for sy in (-10.5, 10.5):
    box("steel_brushed", (48.0, 2.0, 2.8), (0.0, sy, 18.0), rot=(0, 30, 0), bevel=0.35, name=f"scissor_a_{sy:.0f}")
    box("steel_brushed", (48.0, 2.0, 2.8), (0.0, sy, 18.0), rot=(0, -30, 0), bevel=0.35, name=f"scissor_b_{sy:.0f}")
    cyl("steel_dark", 1.8, 2.6, (0.0, sy, 18.0), rot=(90, 0, 0), verts=14, name=f"scissor_pivot_{sy:.0f}")
# Central hydraulic/electric motor cylinder + foot height-control pedal bar
cyl("steel_dark", 3.2, 22.0, (-8.0, 0.0, 16.5), rot=(0, 72, 0), verts=16, name="actuator_body")
cyl("steel_brushed", 1.6, 18.0, (10.0, 0.0, 21.5), rot=(0, 72, 0), verts=14, name="actuator_rod")
for sy in (-14.5, 14.5):
    box("steel_brushed", (34.0, 1.4, 1.4), (0.0, sy, 4.2), bevel=0.25, name=f"foot_pedal_{sy:.0f}")

# Lower brushed steel towel shelf + neatly folded stacked white towels
box("steel_dark", (46.0, 18.0, 1.2), (0.0, 0.0, 8.2), bevel=0.2, name="towel_shelf")
for tx in (-14.0, 0.0, 14.0):
    for tz in (9.8, 12.2):
        box("towel", (11.5, 14.5, 2.2), (tx, 0.0, tz), bevel=0.8, segments=2, name=f"folded_towel_{tx:.0f}_{tz:.0f}")

# ---- 2. Multi-section contoured leather upholstery, paper-roll dispenser & face cradle ---------
# Upper sub-frame rail supporting the cushions
box("steel_dark", (72.0, 23.0, 2.2), (0.0, 0.0, 29.8), bevel=0.4, name="upper_frame")
# Main torso/leg cushion (thick plush rounded leather) + subtle center seam
box("leather_dark", (52.0, 29.0, 6.8), (-11.0, 0.0, 34.0), bevel=2.4, segments=3, name="cushion_main")
# Slightly elevated upper chest/back section with hinged gap
box("leather_dark", (24.0, 29.0, 6.8), (28.0, 0.0, 34.6), rot=(0, -5, 0), bevel=2.4, segments=3, name="cushion_chest")
# Ergonomic U-shaped face-cradle headrest on brushed steel twin rods (+X end)
for sy in (-5.5, 5.5):
    cyl("steel_brushed", 0.9, 10.0, (42.5, sy, 33.5), rot=(0, 90, 0), verts=10, name=f"cradle_rod_{sy:.0f}")
box("leather_dark", (13.0, 22.0, 4.8), (47.0, 0.0, 34.8), bevel=1.8, segments=3, name="headrest_pad")
box("steel_dark", (6.0, 8.0, 5.2), (46.5, 0.0, 35.0), bevel=1.2, name="face_cutout")

# Half-round physio ankle bolster pillow + draped white hygienic paper roll at foot end
cyl("towel", 4.2, 26.5, (-28.0, 0.0, 39.2), rot=(90, 0, 0), verts=18, bevel=0.8, name="bolster_roll")
cyl("steel_brushed", 1.0, 28.0, (-39.5, 0.0, 30.5), rot=(90, 0, 0), verts=12, name="paper_rod")
cyl("towel", 3.2, 25.0, (-39.5, 0.0, 30.5), rot=(90, 0, 0), verts=16, name="paper_roll")

collision((96.0, 32.0, 42.0), (4.0, 0.0, 21.0))
PREVIEW_COLOURS.update(
    leather_dark=(0.09, 0.11, 0.16),
    steel_dark=(0.11, 0.12, 0.13),
    steel_brushed=(0.74, 0.76, 0.79),
    rubber_black=(0.07, 0.07, 0.08),
    towel=(0.95, 0.95, 0.94),
)
export()
