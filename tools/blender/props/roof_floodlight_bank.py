# V11 Sleek Architectural Stadium LED Floodlight Pod (unified roof ring luminaire).
# Continuous curved aerodynamic shroud with recessed glare-cut high-output LED optical bar,
# brushed-aluminum heatsink fins, twin slim structural roof hangers, and subtle team LED accent.
# z = 0 is top roof mounting plate, hanging into -Z, aimed forward (+X) and down (-34 deg).
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

TILT_DEG = 34.0
TILT_RAD = math.radians(TILT_DEG)
CT, ST = math.cos(TILT_RAD), math.sin(TILT_RAD)

def local(lx, ly, lz):
    return (3.0 + lx * CT + lz * ST, ly, -26.0 - lx * ST + lz * CT)

# ---- 1. Clean structural roof clamp & slim brushed-steel twin suspension struts ----------------
box("steel_dark", (20.0, 118.0, 2.4), (0.0, 0.0, -1.2), bevel=0.4, name="roof_clamp")
for sy in (-44.0, 44.0):
    box("steel_brushed", (6.5, 3.6, 18.0), (-1.5, sy, -10.5), bevel=0.4, name=f"strut_{sy:.0f}")
    box("steel_dark", (10.0, 7.0, 2.0), (-1.5, sy, -2.5), bevel=0.25, name=f"flange_{sy:.0f}")
    cyl("steel_brushed", 2.2, 5.5, (2.0, sy, -19.5), rot=(90, 0, 0), verts=14, name=f"pivot_{sy:.0f}")

# Compact rear power/driver spine tucked cleanly behind the shroud
box("camera_body", (8.0, 78.0, 8.5), local(-11.5, 0.0, 0.0), rot=(0, TILT_DEG, 0), bevel=0.6, name="driver_spine")

# ---- 2. Continuous aerodynamic stadium luminaire housing (138 units wide) ----------------------
W = 138.0
# Main sculpted outer body shell + brushed aluminum side endcaps
box("steel_dark", (14.0, W, 24.0), local(0.0, 0.0, 0.0), rot=(0, TILT_DEG, 0), bevel=1.2, segments=3, name="luminaire_body")
for sy in (-1, 1):
    box("steel_brushed", (16.5, 2.6, 25.5), local(0.8, sy * (W / 2.0 + 0.8), 0.0), rot=(0, TILT_DEG, 0), bevel=0.5, name=f"endcap_{sy}")

# Top & bottom aerodynamic glare-cut hood visors (sleek chamfered profile)
box("steel_dark", (15.0, W + 2.0, 1.8), local(10.5, 0.0, 12.2), rot=(0, TILT_DEG + 12, 0), bevel=0.35, name="top_visor")
box("steel_dark", (9.0, W + 2.0, 1.4), local(7.5, 0.0, -12.0), rot=(0, TILT_DEG - 8, 0), bevel=0.3, name="bot_lip")

# Brushed aluminum heatsink fins running cleanly along the rear
for k in range(-10, 11):
    box("steel_brushed", (4.5, 1.0, 19.0), local(-8.0, k * 6.0, 0.0), rot=(0, TILT_DEG, 0), bevel=0.1, name=f"fin_{k}")

# ---- 3. Recessed 6-bay high-output stadium LED optical matrix (clean, continuous, crisp) -------
# Inner brushed reflector frame
box("steel_brushed", (2.2, W - 6.0, 20.5), local(6.8, 0.0, 0.0), rot=(0, TILT_DEG, 0), bevel=0.3, name="reflector_frame")
# Glowing optical lens bays (6 sleek rectangular bays across the full width)
for bi in range(6):
    by = -52.5 + bi * 21.0
    box("arena_letters", (1.2, 18.2, 17.6), local(7.6, by, 0.0), rot=(0, TILT_DEG, 0), bevel=0.15, name=f"led_bay_{bi}")
    # Fine horizontal optical louver bar across each bay
    box("steel_dark", (1.4, 18.4, 0.8), local(8.0, by, 0.0), rot=(0, TILT_DEG, 0), name=f"louver_{bi}")

# Subtle architectural team-color signature LED line along the lower edge
box("strip_home", (1.5, W - 10.0, 1.5), local(9.2, 0.0, -13.2), rot=(0, TILT_DEG, 0), bevel=0.2, name="team_accent_strip")

PREVIEW_COLOURS.update(
    steel_dark=(0.10, 0.11, 0.12),
    steel_brushed=(0.74, 0.76, 0.79),
    camera_body=(0.14, 0.15, 0.17),
    arena_letters=(1.0, 0.98, 0.94),
    strip_home=(0.95, 0.14, 0.16),
    strip_away=(0.14, 0.45, 0.98),
)

export(variants={"away": {"strip_home": "strip_away"}})
