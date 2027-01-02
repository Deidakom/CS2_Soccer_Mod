# V11 Broadcast Press Conference / Mixed-Zone Media Stage, front towards -Y.
# Includes backlit step-and-repeat sponsor wall in brushed aluminum frame, overhead studio light
# bar on truss arms, raised dark press platform with brushed chrome edging, sculpted press podium
# desk (with LED trim, press tablet & water bottles), and 3 realistic broadcast gooseneck mics.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Raised press stage riser platform with brushed aluminum perimeter edge -----------------
box("rubber_black", (336.0, 88.0, 5.0), (0.0, -34.0, 2.5), bevel=0.5, name="stage_deck")
box("steel_brushed", (338.0, 2.0, 5.4), (0.0, -78.2, 2.7), bevel=0.3, name="stage_trim_front")
for sx in (-168.5, 168.5):
    box("steel_brushed", (2.0, 90.0, 5.4), (sx, -34.0, 2.7), bevel=0.3, name=f"stage_trim_side_{sx:.0f}")
# Recessed glowing front riser LED strip
box("ceiling_light", (330.0, 0.8, 1.0), (0.0, -79.2, 1.2), name="stage_led")

# ---- 2. Framed backlit sponsor step-and-repeat wall (324 x 174) --------------------------------
box("steel_dark", (328.0, 8.0, 178.0), (0.0, 2.0, 94.0), bevel=1.0, name="wall_chassis")
box("frame_alu", (330.0, 9.2, 3.0), (0.0, 1.5, 183.0), bevel=0.4, name="wall_top_trim")
for sx in (-164.5, 164.5):
    box("frame_alu", (3.2, 9.2, 180.0), (sx, 1.5, 94.0), bevel=0.4, name=f"wall_side_trim_{sx:.0f}")
    # Heavy rear stabilizing feet
    box("steel_dark", (7.0, 54.0, 4.5), (sx * 0.92, 4.0, 7.0), bevel=0.6, name=f"wall_foot_{sx:.0f}")
# Sponsor backdrop graphics face
box("art_mediawall", (320.0, 0.6, 170.0), (0.0, -2.3, 94.0), name="backdrop_art")

# ---- 3. Overhead broadcast softbox light bar cantilevered from the top frame -------------------
for sx in (-120.0, 0.0, 120.0):
    tube("steel_brushed", [(sx, 2.0, 182.0), (sx, -22.0, 186.0), (sx, -42.0, 184.0)], 1.2, resolution=6, name=f"light_arm_{sx:.0f}")
box("steel_dark", (280.0, 10.0, 5.5), (0.0, -44.0, 183.0), rot=(18, 0, 0), bevel=0.6, name="light_bar_housing")
box("ceiling_light", (272.0, 7.0, 1.2), (0.0, -44.8, 180.2), rot=(18, 0, 0), name="light_bar_diffuser")

# ---- 4. Sculpted modern broadcast interview podium desk (centered at y = -54) ------------------
PY = -54.0
# Base plinth + angled trapezoidal desk carcass
box("steel_dark", (88.0, 26.0, 3.0), (0.0, PY, 6.5), bevel=0.4, name="podium_plinth")
box("steel_dark", (82.0, 22.0, 38.0), (0.0, PY + 1.0, 26.5), bevel=0.9, name="podium_body")
# Front wood/team accent fascia panel with recessed glowing LED bars
box("frame_wood", (74.0, 2.0, 32.0), (0.0, PY - 10.6, 26.5), bevel=0.4, name="podium_front_wood")
box("team_paint", (68.0, 1.4, 7.0), (0.0, PY - 11.8, 36.0), bevel=0.3, name="podium_team_band")
box("arena_letters", (66.0, 0.8, 1.1), (0.0, PY - 12.2, 31.2), name="podium_led_strip")
# Brushed aluminum side accent pillars
for sx in (-41.5, 41.5):
    box("steel_brushed", (2.6, 24.5, 40.0), (sx, PY + 0.5, 26.5), bevel=0.4, name=f"podium_cheek_{sx:.0f}")
# Overhanging angled lectern tabletop with lip
box("steel_dark", (94.0, 30.0, 3.2), (0.0, PY - 1.0, 47.0), rot=(7, 0, 0), bevel=0.6, name="podium_top")
box("steel_brushed", (92.0, 1.2, 2.4), (0.0, PY - 15.2, 47.5), bevel=0.2, name="podium_lip")

# Desk accessories: press tablet + 2 water bottles
box("camera_body", (16.0, 11.0, 0.9), (-24.0, PY - 2.0, 49.0), rot=(7, 0, 8), bevel=0.2, name="press_tablet")
box("ticket_glow", (14.0, 9.0, 0.3), (-24.0, PY - 2.0, 49.5), rot=(7, 0, 8), name="press_tablet_screen")
for bx in (26.0, 33.5):
    cyl("water_blue", 2.0, 9.5, (bx, PY - 1.5, 53.0), verts=14, bevel=0.3, name=f"bottle_{bx:.0f}")
    cyl("paint_white", 1.1, 1.6, (bx, PY - 1.5, 58.2), verts=12, name=f"bottle_cap_{bx:.0f}")

# ---- 5. Three detailed broadcast gooseneck microphones with shock mounts & colored mic flags ---
for idx, (mx, flag_mat) in enumerate([(-13.0, "team_paint"), (0.0, "trophy_gold"), (13.0, "paint_blue")]):
    # Weighted circular desk base + XLR collar
    cyl("steel_dark", 3.2, 1.4, (mx, PY - 8.5, 48.6), verts=16, bevel=0.2, name=f"mic_base_{idx}")
    cyl("steel_brushed", 1.1, 2.0, (mx, PY - 8.5, 50.0), verts=12, name=f"mic_collar_{idx}")
    # Curved flexible gooseneck stem arcing back toward speaker (+Y)
    tube("steel_dark", [
        (mx, PY - 8.5, 50.5), (mx, PY - 9.5, 57.0), (mx, PY - 5.5, 62.5), (mx, PY - 0.5, 63.5)
    ], 0.45, resolution=8, bevel_res=2, name=f"mic_neck_{idx}")
    # Mic body + foam windscreen capsule + branded cube broadcast mic flag
    cyl("steel_brushed", 1.1, 4.5, (mx, PY + 1.5, 63.6), rot=(85, 0, 0), verts=12, name=f"mic_body_{idx}")
    sphere("leather_dark", 2.0, (mx, PY + 4.2, 63.9), scale=(1.0, 1.35, 1.0), segments=12, rings=8, name=f"mic_foam_{idx}")
    box(flag_mat, (4.2, 4.0, 4.2), (mx, PY + 0.5, 63.5), rot=(5, 0, 0), bevel=0.35, name=f"mic_flag_{idx}")

collision((336.0, 90.0, 186.0), (0.0, -34.0, 93.0))
export()
