# Stadium Roof Suspended PA Line-Array Speaker Cluster (6 curved J-array acoustic cabinets
# suspended under the roof truss ring; z = 0 is top rigging point, faces +X towards the stands/pitch).
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Twin steel suspension cables & flying bumper frame -------------------------------------
for sy in (-16.0, 16.0):
    tube("steel_brushed", [(0.0, sy, 0.0), (0.0, sy, -18.0)], 0.55, resolution=4, bevel_res=2, name=f"rig_cable_{sy:.0f}")
box("steel_dark", (28.0, 44.0, 3.8), (0.0, 0.0, -20.0), bevel=0.45, name="flying_bumper")
box("steel_brushed", (30.0, 4.0, 4.6), (0.0, 0.0, -20.0), bevel=0.35, name="bumper_spine")

# ---- 2. Six progressively curved J-array line-array speaker cabinets ---------------------------
# Each cabinet tilts slightly steeper downwards to cover both upper & lower tiers evenly!
cur_x, cur_z = 2.0, -28.0
for k in range(6):
    tilt = 8.0 + k * 7.5
    rad = math.radians(tilt)
    ct, st = math.cos(rad), math.sin(rad)
    # Main trapezoidal acoustic cabinet body
    box("camera_body", (22.0, 40.0, 10.2), (cur_x, 0.0, cur_z), rot=(0, tilt, 0), bevel=0.7, name=f"pa_cab_{k}")
    # Perforated dark front grille face (+X side)
    gx, gz = cur_x + 11.1 * ct, cur_z - 11.1 * st
    box("steel_dark", (1.0, 36.8, 8.6), (gx, 0.0, gz), rot=(0, tilt, 0), bevel=0.2, name=f"pa_grille_{k}")
    # Brushed steel side rigging link plates & safety pins
    for sy in (-20.4, 20.4):
        box("steel_brushed", (16.0, 1.0, 9.6), (cur_x + 1.0, sy, cur_z), rot=(0, tilt, 0), bevel=0.2, name=f"pa_link_{k}_{sy:.0f}")
        cyl("steel_brushed", 0.9, 1.8, (cur_x + 6.5, sy, cur_z), rot=(90, 0, 0), verts=10, name=f"pa_pin_{k}_{sy:.0f}")
    # Subtle rear status LED on top amp module
    if k == 0:
        box("ticket_glow", (0.6, 2.8, 1.2), (cur_x - 11.2, 12.0, cur_z), rot=(0, tilt, 0), name="pa_amp_led")
    # Advance cleanly along the J-curve
    cur_x -= 11.6 * st
    cur_z -= 11.6 * ct

PREVIEW_COLOURS.update(
    steel_dark=(0.09, 0.10, 0.11),
    steel_brushed=(0.74, 0.76, 0.79),
    camera_body=(0.14, 0.15, 0.16),
    ticket_glow=(0.15, 0.92, 0.30),
)

export()
