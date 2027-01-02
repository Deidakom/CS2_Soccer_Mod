# V2 Pro Rolling Digital Touch-Tactics Board (facing -Y, drop-in replacement for tactics_board.py).
# Mobile brushed-steel & dark-steel studio stand on casters, 65" backlit tactics display, magnetic
# red/blue formation pucks, marker tray, top status LED bar & coach clipboard.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Wide studio rolling base with 4 lockable casters --------------------------------------
for sx in (-34.0, 34.0):
    box("steel_dark", (5.5, 36.0, 3.6), (sx, 0.0, 6.2), bevel=0.5, name=f"foot_bar_{sx:.0f}")
    for sy in (-15.0, 15.0):
        cyl("car_tyre", 2.4, 1.8, (sx, sy, 2.4), rot=(0, 90, 0), verts=14, name=f"caster_{sx:.0f}_{sy:.0f}")
        box("steel_brushed", (2.4, 2.4, 2.4), (sx, sy, 4.2), bevel=0.2, name=f"caster_fork_{sx:.0f}_{sy:.0f}")
box("steel_brushed", (72.0, 4.0, 3.0), (0.0, 4.0, 6.6), bevel=0.4, name="base_crossbar")

# Twin vertical brushed-steel telescopic columns
for sx in (-30.0, 30.0):
    box("steel_dark", (4.5, 5.5, 68.0), (sx, 4.0, 41.0), bevel=0.45, name=f"col_main_{sx:.0f}")
    box("steel_brushed", (2.2, 6.2, 56.0), (sx, 4.0, 44.0), bevel=0.25, name=f"col_trim_{sx:.0f}")

# ---- 2. Sleek 65" framed digital touch-tactics display (facing -Y) -----------------------------
BZ = 69.0
box("steel_dark", (88.0, 4.2, 58.0), (0.0, 0.0, BZ), bevel=0.85, name="display_chassis")
box("steel_brushed", (89.4, 2.0, 59.4), (0.0, -1.2, BZ), bevel=0.35, name="display_bezel")
# Actual tactics board surface (mapped 1:1 by lib.py PICTURES["tactics_board"])
box("tactics_board", (82.0, 0.8, 52.0), (0.0, -2.2, BZ), name="tactics_surface")
# Top slim team LED accent bar & coach webcam
box("strip_home", (62.0, 1.0, 1.0), (0.0, -2.2, BZ + 29.8), bevel=0.15, name="board_top_led")
box("camera_body", (7.0, 3.0, 2.4), (0.0, -2.0, BZ + 31.2), bevel=0.35, name="board_cam")

# ---- 3. 3D Magnetic Formation Pucks (5 Red vs 5 Blue + Yellow Ball Magnet on the board!) -------
RED_PUCKS = [(-26, 0), (-14, -12), (-14, 12), (-5, -5), (-5, 6)]
BLUE_PUCKS = [(26, 0), (14, -11), (14, 11), (5, -6), (5, 5)]
for idx, (px, pz) in enumerate(RED_PUCKS):
    cyl("team_paint", 1.75, 0.8, (px, -2.85, BZ + pz), rot=(90, 0, 0), verts=14, name=f"puck_r_{idx}")
    cyl("jersey_trim", 0.7, 0.9, (px, -2.92, BZ + pz), rot=(90, 0, 0), verts=10, name=f"puck_rc_{idx}")
for idx, (px, pz) in enumerate(BLUE_PUCKS):
    cyl("team_paint_away", 1.75, 0.8, (px, -2.85, BZ + pz), rot=(90, 0, 0), verts=14, name=f"puck_b_{idx}")
    cyl("jersey_trim", 0.7, 0.9, (px, -2.92, BZ + pz), rot=(90, 0, 0), verts=10, name=f"puck_bc_{idx}")
cyl("bar_lit", 1.15, 0.95, (0.0, -2.9, BZ + 2.0), rot=(90, 0, 0), verts=14, name="puck_ball")

# ---- 4. Brushed-steel front marker & touch-stylus tray + lower coach storage shelf -------------
box("steel_brushed", (84.0, 5.5, 1.4), (0.0, -4.4, BZ - 29.8), bevel=0.25, name="marker_tray")
# Markers & eraser sitting in tray
for mx, mmat in [(-24.0, "team_paint"), (-16.0, "team_paint_away"), (-8.0, "steel_dark")]:
    cyl(mmat, 0.65, 6.0, (mx, -4.6, BZ - 28.5), rot=(0, 90, 0), verts=10, name=f"marker_{mx:.0f}")
box("leather_dark", (6.5, 2.8, 1.8), (18.0, -4.6, BZ - 28.2), bevel=0.3, name="eraser")

# Lower media/laptop shelf between the columns
box("steel_dark", (58.0, 14.0, 1.6), (0.0, 0.0, 26.0), bevel=0.35, name="media_shelf")
# Coach laptop / tablet resting on shelf
box("steel_brushed", (16.0, 11.0, 0.8), (-10.0, 0.0, 27.2), bevel=0.2, name="coach_laptop_base")
box("camera_body", (16.0, 0.7, 10.0), (-10.0, 5.2, 32.0), rot=(-12, 0, 0), bevel=0.2, name="coach_laptop_lid")
box("screen_led", (14.4, 0.3, 8.6), (-10.0, 4.7, 32.0), rot=(-12, 0, 0), name="coach_laptop_screen")

collision((90.0, 38.0, 102.0), (0.0, 0.0, 51.0))

PREVIEW_COLOURS.update(
    steel_dark=(0.10, 0.11, 0.12),
    steel_brushed=(0.74, 0.76, 0.79),
    tactics_board=(0.12, 0.44, 0.18),
    team_paint=(0.74, 0.07, 0.09),
    team_paint_away=(0.09, 0.22, 0.68),
    strip_home=(0.95, 0.15, 0.16),
    strip_away=(0.16, 0.48, 0.98),
    jersey_trim=(0.95, 0.95, 0.93),
    bar_lit=(1.0, 0.78, 0.12),
    car_tyre=(0.08, 0.08, 0.09),
    camera_body=(0.14, 0.15, 0.17),
    screen_led=(0.12, 0.42, 0.24),
    leather_dark=(0.08, 0.09, 0.12),
)

export(variants={"away": {"strip_home": "strip_away"}})
