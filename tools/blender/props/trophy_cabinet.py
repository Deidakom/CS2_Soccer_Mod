# V11 Luxury Illuminated Stadium Trophy Showcase Vitrine, front towards -Y.
# Architectural dark-wood & brushed-steel display cabinet with recessed ceiling LED downlights,
# glass shelves on chrome standoffs, 6 richly sculpted multi-tier trophies + brass nameplates,
# and framed club pennants on the back panel.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Architectural cabinet carcass (118 x 40 x 130) -----------------------------------------
# Recessed dark steel plinth + walnut wood lower cabinet base with double doors & handles
box("steel_dark", (112.0, 36.0, 5.0), (0.0, 1.0, 2.5), bevel=0.4, name="cab_plinth")
box("frame_wood", (118.0, 40.0, 26.0), (0.0, 0.0, 18.0), bevel=0.8, name="cab_base")
for sx in (-29.0, 29.0):
    box("steel_dark", (54.0, 1.2, 22.0), (sx, -20.1, 18.0), bevel=0.3, name=f"cab_door_{sx:.0f}")
    cyl("steel_brushed", 0.7, 10.0, (sx + (-22.0 if sx > 0 else 22.0), -21.2, 20.0), verts=10, name=f"cab_handle_{sx:.0f}")

# Side structural wood + brushed steel display columns + overhanging cornice header
for sx in (-57.0, 57.0):
    box("frame_wood", (4.5, 40.0, 94.0), (sx, 0.0, 78.0), bevel=0.6, name=f"cab_side_{sx:.0f}")
    box("steel_brushed", (1.6, 41.2, 94.0), (sx + (1.8 if sx > 0 else -1.8), -0.4, 78.0), bevel=0.25, name=f"cab_trim_{sx:.0f}")
box("frame_wood", (120.0, 42.0, 8.0), (0.0, -0.5, 127.0), bevel=0.8, name="cab_crown")
box("steel_brushed", (121.0, 2.0, 2.2), (0.0, -21.0, 127.0), bevel=0.3, name="cab_crown_trim")

# Velvet-dark back panel with subtle brushed gold vertical accent strips
box("leather_dark", (110.0, 2.5, 94.0), (0.0, 18.5, 78.0), name="cab_back")
for sx in (-36.0, 0.0, 36.0):
    box("trophy_gold", (1.2, 0.8, 90.0), (sx, 17.1, 78.0), name=f"back_inlay_{sx:.0f}")

# 4 recessed ceiling spotlight pucks illuminating the trophies inside
for sx in (-40.0, -14.0, 14.0, 40.0):
    cyl("steel_brushed", 3.4, 1.0, (sx, -2.0, 122.8), verts=16, name=f"spot_rim_{sx:.0f}")
    cyl("ceiling_light", 2.4, 0.8, (sx, -2.0, 122.3), verts=16, name=f"spot_lens_{sx:.0f}")

# 2 floating tempered glass shelves on brushed chrome corner standoffs + front glass doors
for sz in (60.0, 92.0):
    box("glass_shelf", (108.0, 33.0, 1.2), (0.0, 0.5, sz), bevel=0.2, name=f"shelf_{sz:.0f}")
    for sx in (-52.0, 52.0):
        for sy in (-13.0, 14.0):
            cyl("steel_brushed", 1.2, 2.6, (sx, sy, sz - 1.4), verts=10, name=f"standoff_{sz:.0f}_{sx:.0f}_{sy:.0f}")
box("shop_glass", (109.0, 0.9, 92.0), (0.0, -18.8, 77.0), name="front_glass")
# Subtle vertical metal door center mullion
box("steel_brushed", (1.2, 1.4, 92.0), (0.0, -19.0, 77.0), bevel=0.2, name="glass_mullion")

# ---- 2. Richly sculpted multi-tier trophies + marble/wood plinths & brass plaques --------------
def chalice(x, z, s, mat="trophy_gold", big_ears=True, idx=0):
    # Stepped marble/wood base + engraved brass nameplate
    box("steel_dark", (10.5 * s, 10.5 * s, 3.2 * s), (x, 0.0, z + 1.6 * s), bevel=0.35 * s, name=f"t_base_{idx}")
    box("trophy_gold", (6.5 * s, 0.4 * s, 1.8 * s), (x, -5.3 * s, z + 1.6 * s), name=f"t_plaque_{idx}")
    # Sculpted tapered stem & collar rings (lathe-style stack)
    cyl(mat, 3.8 * s, 1.6 * s, (x, 0.0, z + 4.0 * s), radius2=2.2 * s, verts=20, name=f"t_foot_{idx}")
    cyl(mat, 1.3 * s, 6.5 * s, (x, 0.0, z + 8.0 * s), radius2=1.9 * s, verts=16, name=f"t_stem_{idx}")
    sphere(mat, 2.3 * s, (x, 0.0, z + 8.0 * s), scale=(1.0, 1.0, 0.65), segments=14, rings=8, name=f"t_knop_{idx}")
    # Deep flared cup bowl + rim lip + inner hollow shadow
    cyl(mat, 2.2 * s, 10.5 * s, (x, 0.0, z + 16.0 * s), radius2=6.6 * s, verts=24, bevel=0.3 * s, name=f"t_bowl_{idx}")
    cyl(mat, 7.0 * s, 1.2 * s, (x, 0.0, z + 21.4 * s), verts=24, bevel=0.25 * s, name=f"t_rim_{idx}")
    if big_ears:
        for sx in (-1, 1):
            tube(mat, [
                (x + sx * 5.8 * s, 0.0, z + 20.5 * s),
                (x + sx * 10.5 * s, 0.0, z + 21.5 * s),
                (x + sx * 11.2 * s, 0.0, z + 16.0 * s),
                (x + sx * 5.2 * s, 0.0, z + 12.0 * s),
            ], 0.75 * s, resolution=8, bevel_res=3, name=f"t_ear_{idx}_{sx}")

def golden_ball_award(x, z, s, idx=0):
    box("steel_dark", (11.0 * s, 11.0 * s, 4.5 * s), (x, 0.0, z + 2.25 * s), bevel=0.4 * s, name=f"gb_base_{idx}")
    box("trophy_gold", (7.0 * s, 0.4 * s, 2.0 * s), (x, -5.6 * s, z + 2.2 * s), name=f"gb_plaque_{idx}")
    cyl("trophy_gold", 3.2 * s, 4.0 * s, (x, 0.0, z + 6.5 * s), radius2=1.8 * s, verts=20, name=f"gb_neck_{idx}")
    sphere("trophy_gold", 6.2 * s, (x, 0.0, z + 14.5 * s), segments=20, rings=12, name=f"gb_ball_{idx}")

def championship_shield(x, z, s, idx=0):
    box("steel_dark", (12.0 * s, 7.0 * s, 3.0 * s), (x, 1.0, z + 1.5 * s), bevel=0.3 * s, name=f"sh_base_{idx}")
    cyl("trophy_silver", 9.5 * s, 1.6 * s, (x, 1.0, z + 12.5 * s), rot=(82, 0, 0), verts=28, bevel=0.4 * s, name=f"sh_plate_{idx}")
    cyl("trophy_gold", 5.8 * s, 2.0 * s, (x, 0.6, z + 12.5 * s), rot=(82, 0, 0), verts=24, bevel=0.2 * s, name=f"sh_boss_{idx}")

# Bottom shelf (z = 31): Hero Big-Ears Champions Cup center + Golden Ball + Silver Cup
chalice(0.0, 31.0, 1.25, "trophy_silver", big_ears=True, idx=0)
chalice(-36.0, 31.0, 1.10, "trophy_gold", big_ears=True, idx=1)
golden_ball_award(36.0, 31.0, 1.05, idx=2)

# Middle shelf (z = 60.6): League Championship Shield + Gold & Bronze Cups
championship_shield(0.0, 60.6, 1.15, idx=3)
chalice(-34.0, 60.6, 1.05, "trophy_gold", big_ears=False, idx=4)
chalice(34.0, 60.6, 1.00, "trophy_bronze", big_ears=True, idx=5)

# Top shelf (z = 92.6): Hero Gold Cup + framed triangular club pennants on back wall
chalice(0.0, 92.6, 1.15, "trophy_gold", big_ears=True, idx=6)
for sx, mat in ((-36.0, "team_paint"), (36.0, "paint_blue")):
    box("trophy_gold", (22.0, 1.2, 1.2), (sx, 16.2, 114.0), bevel=0.2, name=f"pennant_bar_{sx:.0f}")
    profile(mat, [(-9.5, 0.0), (9.5, 0.0), (0.0, -18.0)], 0.8, loc=(sx, 16.2, 113.5), bevel=0.15, name=f"pennant_{sx:.0f}")

collision((120.0, 42.0, 132.0), (0.0, 0.0, 66.0))
export()
