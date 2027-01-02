# Goal Celebration Pyro / Sparkular & Confetti Cannon Pod (sits behind goals & sideline boards
# to ground AtmoGoalFx / AtmoFx pyro, sparks and fireworks in real stadium hardware).
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Rugged IP65 stage flight-case housing on rubber feet -----------------------------------
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl("rubber_black", 2.0, 1.6, (sx * 11.5, sy * 8.5, 0.8), verts=12, name=f"foot_{sx}_{sy}")

box("steel_dark", (28.0, 21.0, 14.0), (0.0, 0.0, 8.6), bevel=0.8, name="pyro_housing")
# Brushed aluminum protective corner extrusions & top deck plate
box("steel_brushed", (26.4, 19.4, 1.2), (0.0, 0.0, 16.0), bevel=0.25, name="pyro_top_deck")
for sy in (-1, 1):
    # Protective tubular roll-cage handles on both sides
    tube("steel_brushed", [
        (-11.0, sy * 10.6, 15.6), (-11.0, sy * 11.8, 22.0), (11.0, sy * 11.8, 22.0), (11.0, sy * 10.6, 15.6)
    ], 0.75, resolution=4, bevel_res=2, name=f"roll_bar_{sy}")
    # Side ventilation louvers
    for vx in (-7.0, -3.5, 0.0, 3.5, 7.0):
        box("camera_body", (2.0, 0.8, 6.0), (vx, sy * 10.6, 8.6), bevel=0.15, name=f"vent_{sy}_{vx:.1f}")

# Team-colored safety stripe & warning LED panel on front (+X)
box("team_paint", (0.8, 18.0, 2.8), (14.2, 0.0, 5.0), bevel=0.2, name="pyro_front_stripe")
# Armed/Ready status LEDs (amber warning + green ready)
box("bar_lit", (0.9, 5.5, 1.4), (14.2, -4.2, 11.8), bevel=0.15, name="pyro_warn_led")
box("ticket_glow", (0.9, 2.2, 1.4), (14.2, 2.5, 11.8), bevel=0.15, name="pyro_ready_led")
# Pressure gauge dial on front right
cyl("steel_brushed", 2.0, 1.2, (14.2, 6.8, 11.5), rot=(0, 90, 0), verts=14, name="gauge_rim")
cyl("paint_white", 1.5, 1.35, (14.2, 6.8, 11.5), rot=(0, 90, 0), verts=14, name="gauge_face")

# ---- 2. Twin vertical Sparkular / Flame jet nozzles on top deck --------------------------------
for ny in (-4.8, 4.8):
    # Heavy machined stainless collar + inner burner nozzle + heat shield fins
    cyl("steel_brushed", 3.6, 3.0, (-3.5, ny, 17.8), verts=18, bevel=0.25, name=f"nozzle_base_{ny:.1f}")
    cyl("steel_dark", 2.6, 5.2, (-3.5, ny, 20.6), verts=18, radius2=2.2, name=f"nozzle_cone_{ny:.1f}")
    cyl("bronze", 1.6, 1.4, (-3.5, ny, 23.2), verts=14, name=f"nozzle_tip_{ny:.1f}")
    # Glowing igniter core deep inside nozzle
    cyl("bar_lit", 0.9, 0.8, (-3.5, ny, 23.6), verts=12, name=f"nozzle_glow_{ny:.1f}")

# ---- 3. Angled high-pressure CO2 / Confetti launch barrel pointing up & towards pitch (+X) -----
box("steel_dark", (6.5, 8.0, 5.5), (6.5, 0.0, 18.8), bevel=0.4, name="barrel_trunnion")
# Main tilted barrel (32 degrees forward towards +X)
cyl("steel_dark", 2.8, 18.0, (9.8, 0.0, 26.2), rot=(0, 28, 0), verts=18, name="confetti_barrel")
cyl("steel_brushed", 3.1, 2.2, (13.6, 0.0, 33.4), rot=(0, 28, 0), verts=18, bevel=0.25, name="barrel_muzzle")
cyl("extinguisher_red", 2.95, 2.0, (11.2, 0.0, 28.8), rot=(0, 28, 0), verts=18, name="barrel_band")

# Rear DMX / power cable whip curled neatly on the ground
tube("rubber_black", [(-14.0, -4.0, 5.0), (-20.0, -5.0, 1.2), (-24.0, 2.0, 1.2), (-18.0, 7.0, 1.2)],
     0.65, resolution=6, bevel_res=2, name="dmx_cable")

# ---- 4. Collision ------------------------------------------------------------------------------
collision((30.0, 24.0, 32.0), (1.0, 0.0, 16.0))

PREVIEW_COLOURS.update(
    steel_dark=(0.10, 0.11, 0.12),
    steel_brushed=(0.74, 0.76, 0.79),
    camera_body=(0.16, 0.16, 0.18),
    rubber_black=(0.08, 0.08, 0.09),
    team_paint=(0.72, 0.07, 0.09),
    team_paint_away=(0.09, 0.22, 0.68),
    bar_lit=(1.0, 0.75, 0.12),
    ticket_glow=(0.15, 0.92, 0.32),
    bronze=(0.72, 0.48, 0.22),
    extinguisher_red=(0.82, 0.08, 0.08),
    paint_white=(0.94, 0.94, 0.92),
)

export(variants={"away": {"team_paint": "team_paint_away"}})
