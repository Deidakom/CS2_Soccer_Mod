# V11 High-Relief Sculpted 3D Stadium Club Crest (Home Red; variant Away Blue), front -Y.
# Multi-layer beveled metallic gold shield, recessed team enamel field, brushed silver diagonal
# sash, realistic multi-panel 3D soccer ball, 2 extruded 5-pointed gold stars, and subtle backlit halo.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# Smooth multi-point classic European club crest outline (x, z)
shield_pts = [
    (-38.0, 42.0), (0.0, 46.0), (38.0, 42.0),
    (40.0, 12.0), (35.0, -14.0), (20.0, -34.0), (0.0, -48.0),
    (-20.0, -34.0), (-35.0, -14.0), (-40.0, 12.0),
]

# Backlit warm LED wall-halo plate behind the crest
profile("ceiling_light", [(x * 1.15, z * 1.15) for x, z in shield_pts], 1.2, loc=(0.0, 1.8, 0.0), name="crest_halo")

# Heavy metallic gold outer shield border + recessed dark metallic shadow frame
profile("crest_rim", [(x * 1.12, z * 1.12) for x, z in shield_pts], 4.5, loc=(0.0, 0.0, 0.0), bevel=1.2, name="crest_outer_gold")
profile("steel_dark", [(x * 1.02, z * 1.02) for x, z in shield_pts], 5.2, loc=(0.0, -0.4, 0.0), bevel=0.6, name="crest_inner_rim")

# Enamel team-colored inner shield face (red home / blue away)
profile("crest_field", [(x * 0.96, z * 0.96) for x, z in shield_pts], 5.6, loc=(0.0, -0.9, 0.0), bevel=0.8, name="crest_enamel")

# Brushed silver championship diagonal sash across the shield
profile("steel_brushed", [(-32.0, 18.0), (-14.0, 34.0), (31.0, -14.0), (14.0, -30.0)], 2.2, loc=(0.0, -3.2, 0.0), bevel=0.4, name="crest_sash")

# Central 3D sculpted soccer ball medallion on brushed gold ring
cyl("crest_rim", 19.0, 3.0, (0.0, -3.8, -2.0), rot=(90, 0, 0), verts=28, bevel=0.5, name="ball_ring")
sphere("jersey_trim", 16.5, (0.0, -4.5, -2.0), scale=(1.0, 0.55, 1.0), segments=24, rings=14, name="ball_core")
# Center pentagon + 5 surrounding pentagon panels on the ball face
def pentagon_panel(cx, cz, rad, y_off, name):
    pts = [(cx + rad * math.cos(math.radians(90 + i * 72)), cz + rad * math.sin(math.radians(90 + i * 72))) for i in range(5)]
    profile("steel_dark", pts, 1.4, loc=(0.0, y_off, 0.0), bevel=0.2, name=name)

pentagon_panel(0.0, -2.0, 4.8, -13.6, "ball_p_center")
for i in range(5):
    ang = math.radians(90 + i * 72)
    px, pz = math.cos(ang) * 10.6, -2.0 + math.sin(ang) * 10.6
    pentagon_panel(px, pz, 4.0, -11.4, f"ball_p_{i}")

# Two crisp extruded 5-pointed 3D championship gold stars along the crown
def star_5(cx, cz, r_out, r_in, idx):
    pts = []
    for k in range(10):
        a = math.radians(90 + k * 36)
        r = r_out if k % 2 == 0 else r_in
        pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    profile("crest_star", pts, 2.4, loc=(0.0, -4.2, 0.0), bevel=0.35, name=f"star_{idx}")

star_5(-18.0, 29.0, 8.2, 3.4, 0)
star_5(18.0, 29.0, 8.2, 3.4, 1)

# Clean gold top crown bar
box("crest_rim", (48.0, 2.6, 2.6), (0.0, -3.8, 39.0), bevel=0.4, name="crown_bar")

PREVIEW_COLOURS.update(
    crest_rim=(0.90, 0.74, 0.22),
    crest_field=(0.74, 0.06, 0.08),
    crest_field_away=(0.08, 0.22, 0.68),
    jersey_trim=(0.96, 0.96, 0.96),
    steel_dark=(0.10, 0.11, 0.13),
    steel_brushed=(0.78, 0.80, 0.83),
    crest_star=(0.96, 0.80, 0.24),
    ceiling_light=(1.0, 0.96, 0.88),
)

export(variants={"away": {"crest_field": "crest_field_away"}})
