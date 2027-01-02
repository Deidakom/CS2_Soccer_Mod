# Pitchside VAR Review Monitor & Fourth Official Station (sits between the two dugouts at midfield).
# Facing +X towards the pitch (screen angled ergonomically towards the referee standing on +X side).
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Weighted floor base plate with brushed trim & status LED -------------------------------
box("floor_rubber", (34.0, 42.0, 1.8), (0.0, 0.0, 0.9), bevel=0.5, name="var_base_mat")
box("steel_dark", (30.0, 38.0, 2.4), (0.0, 0.0, 2.6), bevel=0.6, name="var_base_plate")
box("steel_brushed", (31.0, 39.0, 0.8), (0.0, 0.0, 1.8), bevel=0.2, name="var_base_trim")
box("pad_glow", (0.8, 34.0, 0.7), (15.4, 0.0, 2.8), bevel=0.15, name="var_base_led")

# ---- 2. Sculpted angled aluminum/steel column with cable channel -------------------------------
profile("steel_dark", [
    (-9.0, 3.6), (4.5, 3.6), (1.0, 50.0), (-7.0, 50.0)
], 14.0, loc=(0.0, 0.0, 0.0), bevel=0.7, name="var_column_core")
# Brushed steel side accent blades flanking the column
for s in (-1, 1):
    profile("steel_brushed", [
        (-7.5, 4.0), (2.5, 4.0), (-0.5, 49.0), (-6.2, 49.0)
    ], 1.6, loc=(0.0, s * 7.8, 0.0), bevel=0.35, name=f"var_blade_{s}")
# Recessed glowing cyan/blue VAR vertical accent strip on front of column
profile("pad_glow", [
    (2.6, 8.0), (3.5, 8.0), (0.6, 46.0), (-0.2, 46.0)
], 2.2, loc=(0.0, 0.0, 0.0), bevel=0.15, name="var_col_led")

# Small mid-height shelf for fourth-official electronics / substitution board cradle
box("steel_dark", (16.0, 28.0, 1.6), (6.5, 0.0, 36.0), bevel=0.35, name="var_shelf")
box("steel_brushed", (16.6, 28.6, 0.5), (6.5, 0.0, 35.1), bevel=0.15, name="var_shelf_trim")
# Compact electronic substitution board resting on the shelf
box("sub_board", (3.2, 16.0, 11.0), (7.5, -5.0, 42.2), rot=(0, -14, 0), bevel=0.5, name="var_sub_board")
box("ticket_glow", (0.5, 13.0, 7.6), (9.0, -5.0, 42.4), rot=(0, -14, 0), bevel=0.1, name="var_sub_led")
# Match radio / intercom unit on right side of shelf
box("camera_body", (5.5, 7.5, 2.2), (8.0, 8.0, 37.8), bevel=0.35, name="var_comms")
cyl("steel_dark", 0.35, 7.0, (6.5, 10.2, 41.5), verts=8, name="var_antenna")

# ---- 3. Weatherproof open-front sun/rain hood & tilted VAR review monitor ----------------------
# Monitor housing tilted slightly up (-14 deg around Y) facing +X
hx, hz = -1.0, 59.0
box("steel_dark", (6.5, 34.0, 21.0), (hx, 0.0, hz), rot=(0, -14, 0), bevel=0.8, name="var_monitor_body")
# High-brightness broadcast screen face (proud of front face, completely unobstructed!)
box("screen_led", (0.8, 29.8, 16.8), (hx + 3.4, 0.0, hz + 0.8), rot=(0, -14, 0), bevel=0.1, name="var_screen")
# Brushed aluminum screen bezel frame
for bs in (-1, 1):
    box("steel_brushed", (1.6, 32.4, 1.3), (hx + 3.5 + bs * 2.3, 0.0, hz + 0.8 + bs * 9.0), rot=(0, -14, 0), bevel=0.2, name=f"bezel_tb_{bs}")
    box("steel_brushed", (1.6, 1.3, 19.2), (hx + 3.5, bs * 15.6, hz + 0.8), rot=(0, -14, 0), bevel=0.2, name=f"bezel_lr_{bs}")

# Open-front weatherproof sun/rain hood (top overhang + left/right sculpted cheek walls + bottom lip)
# Top canopy overhanging forward to +15
box("steel_dark", (21.0, 38.6, 2.6), (4.8, 0.0, 72.6), rot=(0, -6, 0), bevel=0.6, name="var_hood_top")
box("steel_brushed", (21.6, 39.2, 0.9), (4.8, 0.0, 74.1), rot=(0, -6, 0), bevel=0.25, name="var_hood_cap")
# Left & right sculpted sunshade cheek walls (keeping front completely open!)
for s in (-1, 1):
    profile("steel_dark", [
        (-5.0, 48.0), (10.5, 49.5), (15.5, 71.5), (-5.0, 72.5)
    ], 2.2, loc=(0.0, s * 18.2, 0.0), bevel=0.45, name=f"var_hood_cheek_{s}")
# Slim lower chin lip under screen
box("steel_dark", (12.0, 38.2, 1.8), (4.2, 0.0, 48.6), rot=(0, -8, 0), bevel=0.35, name="var_hood_chin")
# Top glowing cyan VAR live-check indicator bar + small referee-cam lens
box("pad_glow", (1.4, 24.0, 1.5), (15.5, 0.0, 72.4), bevel=0.25, name="var_top_status")
cyl("camera_body", 1.7, 3.0, (14.8, 0.0, 69.8), rot=(0, 90, 0), verts=14, name="var_refcam")
cyl("car_glass", 1.15, 0.6, (16.3, 0.0, 69.8), rot=(0, 90, 0), verts=12, name="var_refcam_lens")

# ---- 4. Referee headset hanging on brushed steel side hook -------------------------------------
tube("steel_brushed", [(0.0, 18.8, 56.0), (0.0, 23.2, 56.0), (0.0, 23.2, 58.2)], 0.55, resolution=4, bevel_res=2, name="headset_hook")
# Headset headband arch + twin earcups + mic boom
tube("leather_dark", [(0.0, 21.8, 50.0), (0.0, 20.5, 56.8), (0.0, 25.0, 56.8), (0.0, 24.2, 50.0)],
     0.75, resolution=6, bevel_res=2, name="headset_band")
for ey in (21.6, 24.4):
    cyl("camera_body", 2.2, 1.6, (0.0, ey, 49.5), rot=(90, 0, 0), verts=12, name=f"earcup_{ey:.1f}")
tube("steel_dark", [(0.0, 24.4, 49.2), (3.8, 23.6, 46.5), (5.2, 22.4, 46.8)], 0.25, resolution=4, bevel_res=1, name="headset_mic")

# ---- 5. Collision ------------------------------------------------------------------------------
collision((34.0, 44.0, 76.0), (2.0, 0.0, 38.0))

PREVIEW_COLOURS.update(
    floor_rubber=(0.12, 0.13, 0.14),
    steel_dark=(0.10, 0.11, 0.12),
    steel_brushed=(0.74, 0.76, 0.79),
    pad_glow=(0.12, 0.78, 0.98),
    screen_led=(0.12, 0.45, 0.22),
    sub_board=(0.14, 0.14, 0.16),
    ticket_glow=(0.15, 0.92, 0.32),
    camera_body=(0.14, 0.15, 0.17),
    car_glass=(0.04, 0.06, 0.09),
    leather_dark=(0.08, 0.09, 0.12),
)

export()
