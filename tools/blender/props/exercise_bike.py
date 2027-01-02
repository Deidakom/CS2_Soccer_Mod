# V11 Pro Stadium Spin / Wattbike Exercise Trainer, front towards +X. Home Red; variant Away Blue.
# Heavy sculpted H-base frame with leveling feet & transport wheels, exposed brushed-steel flywheel
# with magnetic brake caliper, belt guard, crank arms + pedals, contoured racing saddle, multi-grip
# aero handlebars with forearm pads, angled touchscreen display, and bottle cage.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Sculpted heavy-duty H-base stabilizer frame + feet & transport wheels ------------------
box("steel_dark", (58.0, 5.5, 3.6), (2.0, 0.0, 3.0), bevel=0.6, name="base_spine")
for sx in (-25.0, 29.0):
    box("steel_dark", (5.5, 24.0, 3.4), (sx, 0.0, 3.0), bevel=0.6, name=f"base_cross_{sx:.0f}")
    for sy in (-10.5, 10.5):
        cyl("rubber_black", 2.0, 1.6, (sx, sy, 0.8), verts=14, name=f"foot_{sx:.0f}_{sy:.0f}")
# Front transport roller wheels
for sy in (-8.5, 8.5):
    cyl("rubber_black", 2.8, 1.4, (32.5, sy, 3.0), rot=(90, 0, 0), verts=16, name=f"wheel_{sy:.0f}")

# ---- 2. Sculpted racing bike main chassis, precision flywheel & belt guard ---------------------
# Diagonal hydroformed main team-colored frame beam + rear seat stay
box("team_paint", (38.0, 5.2, 6.2), (6.0, 0.0, 21.0), rot=(0, -34, 0), bevel=1.4, segments=3, name="main_beam")
box("steel_dark", (28.0, 4.4, 4.8), (-6.0, 0.0, 14.0), rot=(0, 28, 0), bevel=1.0, name="rear_stay")

# Heavy machined brushed-steel flywheel (+X front) with magnetic resistance caliper & hub
cyl("steel_brushed", 12.2, 3.6, (21.0, 0.0, 17.5), rot=(90, 0, 0), verts=28, bevel=0.6, name="flywheel_rim")
cyl("steel_dark", 9.6, 4.0, (21.0, 0.0, 17.5), rot=(90, 0, 0), verts=24, name="flywheel_inner")
cyl("steel_brushed", 2.6, 5.6, (21.0, 0.0, 17.5), rot=(90, 0, 0), verts=16, name="flywheel_hub")
# Magnetic resistance caliper & red tension knob above flywheel
box("team_paint", (7.5, 6.0, 6.5), (15.5, 0.0, 26.5), rot=(0, -25, 0), bevel=0.6, name="brake_caliper")
cyl("team_paint", 2.0, 2.2, (11.0, 0.0, 31.0), verts=14, bevel=0.3, name="resistance_knob")

# Sleek belt shroud cover + crank arms & caged spin pedals
box("camera_body", (26.0, 4.2, 10.5), (4.5, 0.0, 15.0), rot=(0, -8, 0), bevel=1.2, name="belt_guard")
cyl("steel_brushed", 3.6, 6.8, (-5.5, 0.0, 13.5), rot=(90, 0, 0), verts=18, name="bottom_bracket")
for sy, ang_z in ((-5.2, -1), (5.2, 1)):
    box("steel_brushed", (1.8, 1.4, 10.0), (-5.5, sy, 13.5 + ang_z * 4.2), bevel=0.25, name=f"crank_{sy:.0f}")
    box("rubber_black", (5.5, 4.8, 1.4), (-5.5, sy + (2.4 if sy > 0 else -2.4), 13.5 + ang_z * 8.6), bevel=0.3, name=f"pedal_{sy:.0f}")

# ---- 3. Micro-adjustable seat post & contoured ergonomic racing saddle -------------------------
box("steel_brushed", (3.6, 3.6, 26.0), (-15.0, 0.0, 24.5), rot=(0, -14, 0), bevel=0.5, name="seat_post")
box("steel_dark", (11.0, 3.4, 2.6), (-17.5, 0.0, 37.0), bevel=0.4, name="seat_slider")
# Contoured racing saddle (wide rear + tapered nose)
box("leather_dark", (14.5, 9.5, 3.6), (-18.5, 0.0, 40.0), bevel=1.6, segments=3, name="saddle_rear")
box("leather_dark", (8.0, 4.2, 2.6), (-11.0, 0.0, 40.2), bevel=1.0, segments=2, name="saddle_nose")

# ---- 4. Sculpted handlebar stem, multi-grip aero bars, console & water bottle cage -------------
box("steel_brushed", (3.8, 3.8, 28.0), (20.0, 0.0, 31.5), rot=(0, 14, 0), bevel=0.5, name="stem_post")
# Multi-position curved bullhorn & aero spin handlebars
tube("rubber_black", [
    (22.5, -13.5, 45.0), (25.5, -12.0, 46.0), (24.0, 0.0, 45.0), (25.5, 12.0, 46.0), (22.5, 13.5, 45.0)
], 1.25, resolution=12, bevel_res=3, name="handlebar_main")
for sy in (-12.5, 12.5):
    tube("rubber_black", [(22.5, sy, 45.0), (15.5, sy * 0.92, 46.5)], 1.2, resolution=6, name=f"bar_horn_{sy:.0f}")
# Twin padded elbow armrests
for sy in (-7.5, 7.5):
    box("leather_dark", (6.5, 5.2, 1.6), (21.5, sy, 46.8), bevel=0.5, name=f"arm_pad_{sy:.0f}")

# Angled Peloton-style performance touchscreen display facing the rider (-X)
box("camera_body", (2.0, 15.0, 10.5), (27.5, 0.0, 53.5), rot=(0, -32, 0), bevel=0.6, name="bike_console")
box("ticket_glow", (0.8, 13.2, 8.6), (26.6, 0.0, 53.8), rot=(0, -32, 0), name="bike_screen")

# Down-tube water bottle cage + sports bottle
cyl("water_blue", 2.1, 9.5, (5.5, 0.0, 27.5), rot=(0, -34, 0), verts=14, bevel=0.3, name="bike_bottle")
cyl("paint_white", 1.0, 1.5, (2.2, 0.0, 32.4), rot=(0, -34, 0), verts=12, name="bike_bottle_cap")

collision((66.0, 28.0, 58.0), (3.0, 0.0, 29.0))
PREVIEW_COLOURS.update(
    steel_dark=(0.10, 0.11, 0.12),
    team_paint=(0.74, 0.07, 0.09),
    team_paint_away=(0.09, 0.22, 0.68),
    leather_dark=(0.09, 0.10, 0.13),
    steel_brushed=(0.74, 0.76, 0.79),
    camera_body=(0.14, 0.15, 0.17),
    rubber_black=(0.07, 0.07, 0.08),
    ticket_glow=(0.12, 0.88, 0.34),
    water_blue=(0.16, 0.56, 0.92),
    paint_white=(0.95, 0.95, 0.95),
)
export(variants={"away": {"team_paint": "team_paint_away"}})
