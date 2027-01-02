# V11 Commercial Pro Stadium Running Treadmill, front towards -Y.
# Sleek sculpted deck with rubber running belt, brushed-aluminum side footrails, front motor cowl
# with cooling vents, swept dual uprights with pulse handgrips, and angled touchscreen HUD console.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Low-profile sculpted treadmill deck & belt (38 x 84) -----------------------------------
# Anti-vibration rubber leveling feet
for sx in (-16.0, 16.0):
    for sy in (-38.0, 34.0):
        cyl("rubber_black", 2.4, 2.2, (sx, sy, 1.1), verts=12, name=f"foot_{sx:.0f}_{sy:.0f}")

# Main structural chassis + brushed aluminum side footrails with team accent stripe
box("steel_dark", (36.0, 82.0, 6.5), (0.0, 0.0, 5.5), bevel=1.2, name="deck_chassis")
for sx in (-16.5, 16.5):
    box("steel_brushed", (4.5, 72.0, 1.6), (sx, 4.0, 9.2), bevel=0.3, name=f"footrail_{sx:.0f}")
    box("team_paint", (1.2, 64.0, 1.8), (sx + (2.0 if sx > 0 else -2.0), 2.0, 5.8), bevel=0.2, name=f"deck_accent_{sx:.0f}")

# Textured matte running belt + front/rear precision steel roller endcaps
box("rubber_black", (26.5, 68.0, 1.2), (0.0, 5.0, 9.1), bevel=0.2, name="running_belt")
cyl("steel_dark", 3.0, 34.0, (0.0, 40.5, 6.0), rot=(0, 90, 0), verts=18, name="rear_roller")

# Sculpted front motor hood cowl with cooling louver vents
box("camera_body", (37.5, 18.0, 10.5), (0.0, -33.0, 9.2), bevel=2.2, segments=3, name="motor_hood")
for k in range(5):
    box("steel_dark", (26.0, 1.2, 0.9), (0.0, -40.5 + k * 2.2, 14.3), name=f"hood_vent_{k}")

# ---- 2. Swept structural dual upright columns & ergonomic side pulse handgrips -----------------
for sx in (-16.8, 16.8):
    # Main swept upright mast rising from motor cowl to console
    tube("steel_dark", [
        (sx, -35.0, 10.0), (sx, -39.0, 28.0), (sx, -37.0, 46.0), (sx, -32.0, 56.0)
    ], 2.1, resolution=10, bevel_res=3, name=f"upright_{sx:.0f}")
    # Brushed aluminum accent trim bar along outer side of upright
    tube("steel_brushed", [
        (sx + (1.2 if sx > 0 else -1.2), -35.5, 14.0), (sx + (1.2 if sx > 0 else -1.2), -38.5, 34.0), (sx + (1.2 if sx > 0 else -1.2), -34.5, 52.0)
    ], 0.7, resolution=8, bevel_res=2, name=f"upright_trim_{sx:.0f}")
    # Side ergonomic curved grab handrails with soft rubber grip sleeves
    tube("steel_brushed", [
        (sx, -34.0, 44.0), (sx, -20.0, 42.5), (sx, -8.0, 40.5)
    ], 1.35, resolution=8, bevel_res=3, name=f"handrail_{sx:.0f}")
    tube("rubber_black", [
        (sx, -26.0, 43.2), (sx, -14.0, 41.5)
    ], 1.65, resolution=6, bevel_res=2, name=f"handrail_grip_{sx:.0f}")

# Horizontal center crossbar with heart-rate pulse contact grips
tube("steel_brushed", [(-16.0, -32.0, 46.5), (0.0, -26.0, 46.0), (16.0, -32.0, 46.5)], 1.25, resolution=8, name="pulse_bar")
for sx in (-6.5, 6.5):
    cyl("steel_brushed", 1.55, 6.5, (sx, -27.5, 46.1), rot=(0, 90, 0), verts=14, name=f"pulse_sensor_{sx:.0f}")

# ---- 3. Commercial stadium touchscreen HUD console + dual bottle trays -------------------------
box("camera_body", (38.0, 14.0, 16.5), (0.0, -31.0, 58.0), rot=(-28, 0, 0), bevel=1.8, segments=3, name="console_shell")
box("steel_brushed", (34.5, 1.5, 13.5), (0.0, -24.8, 59.5), rot=(-28, 0, 0), bevel=0.35, name="console_bezel")
# Glowing bright touchscreen display
box("ticket_glow", (24.0, 0.8, 10.5), (0.0, -24.2, 60.2), rot=(-28, 0, 0), name="console_screen")
# Emergency stop magnetic red clip & quick-control buttons
box("team_paint", (3.2, 1.2, 2.4), (0.0, -26.2, 52.8), rot=(-28, 0, 0), bevel=0.2, name="estop_key")
for sx in (-14.5, 14.5):
    cyl("steel_dark", 3.2, 5.5, (sx, -28.0, 51.5), verts=16, bevel=0.3, name=f"cupholder_{sx:.0f}")
# One sports water bottle tucked in right holder
cyl("water_blue", 2.2, 10.0, (14.5, -28.0, 55.0), verts=14, bevel=0.3, name="tread_bottle")
cyl("paint_white", 1.1, 1.6, (14.5, -28.0, 60.5), verts=12, name="tread_bottle_cap")

collision((40.0, 86.0, 66.0), (0.0, 0.0, 33.0))
export()
