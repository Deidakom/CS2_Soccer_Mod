# V10 Matchday Players' Tunnel Walkout Portal Arch (fits exact 160-unit tunnel opening from
# tools/arena/geometry.mjs: y = -80..+80, z = 0..96, facing +X towards the pitch!).
# Home (Red) variant on East tunnel, Away (Blue) variant on West tunnel.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

HALF_W = 86.0   # clears 160-unit open tunnel mouth with sleek framing
TOP_Z = 98.0    # clears 96-unit tunnel head cleanly

# ---- 1. Sculpted angled architectural steel portal columns (left & right of tunnel mouth) -----
for s in (-1, 1):
    py = s * HALF_W
    # Heavy outer brushed-steel & matte-dark-steel layered portal pilaster
    profile("steel_dark", [
        (-16.0, 0.0), (16.0, 0.0), (10.0, TOP_Z + 22.0), (-16.0, TOP_Z + 22.0)
    ], 14.0, loc=(0.0, py, 0.0), bevel=0.8, name=f"portal_col_{s}")
    # Angled brushed aluminum front rib fin
    profile("steel_brushed", [
        (11.0, 2.0), (18.5, 2.0), (13.0, TOP_Z + 20.0), (7.5, TOP_Z + 20.0)
    ], 4.5, loc=(0.0, py + s * 3.5, 0.0), bevel=0.45, name=f"portal_fin_{s}")
    # Recessed vertical glowing team LED portal edge lighting the walkout!
    profile("strip_home", [
        (8.0, 4.0), (11.5, 4.0), (6.5, TOP_Z + 2.0), (3.5, TOP_Z + 2.0)
    ], 2.0, loc=(0.0, py - s * 7.2, 0.0), bevel=0.2, name=f"portal_led_{s}")
    # Heavy floor base plinth
    box("steel_brushed", (36.0, 18.0, 2.4), (0.0, py, 1.2), bevel=0.35, name=f"portal_foot_{s}")

# ---- 2. Dramatic overhanging illuminated walkout header fascia + 3D "SOCCERMOD" lettering -----
box("steel_dark", (32.0, HALF_W * 2.0 + 18.0, 24.0), (-1.0, 0.0, TOP_Z + 12.0), bevel=0.9, name="portal_header")
box("steel_brushed", (34.5, HALF_W * 2.0 + 20.0, 2.4), (-1.0, 0.0, TOP_Z + 24.2), bevel=0.35, name="portal_crown")
# Team-colored horizontal signature band & glowing LED strip along the arch lintel
box("team_paint", (3.0, HALF_W * 2.0 - 8.0, 15.0), (14.8, 0.0, TOP_Z + 12.5), bevel=0.4, name="portal_band")
box("strip_home", (1.6, HALF_W * 2.0 - 10.0, 2.2), (16.4, 0.0, TOP_Z + 2.8), bevel=0.2, name="portal_top_led")

# Bold 3D illuminated "SOCCERMOD" extruded lettering facing +X across the walkout header!
lbl = text("arena_letters", "SOCCERMOD", 10.5, (16.6, 0.0, TOP_Z + 12.8), rot=(90, 0, 90), depth=1.6)
lbl.data.bevel_depth = 0.25

# ---- 3. Recessed warm walkout ceiling downlights illuminating players stepping onto the pitch -
for dy in (-52.0, -26.0, 0.0, 26.0, 52.0):
    box("steel_brushed", (8.0, 12.0, 1.2), (4.0, dy, TOP_Z + 0.1), bevel=0.2, name=f"dl_rim_{dy:.0f}")
    box("ceiling_light", (6.0, 9.5, 0.8), (4.0, dy, TOP_Z - 0.3), name=f"dl_lens_{dy:.0f}")

# Side architectural light-blades inside the tunnel throat (2 ribs stepping back — stays clear of tunnel_sign)
for idx, tx in enumerate([-22.0, -44.0]):
    for s in (-1, 1):
        box("steel_dark", (3.5, 3.0, TOP_Z), (tx, s * (HALF_W - 7.0), TOP_Z / 2.0), bevel=0.3, name=f"throat_rib_{idx}_{s}")
        box("strip_home", (1.4, 1.0, TOP_Z - 14.0), (tx + 1.4, s * (HALF_W - 8.6), TOP_Z / 2.0), bevel=0.15, name=f"throat_led_{idx}_{s}")
    box("steel_dark", (3.5, (HALF_W - 6.0) * 2.0, 3.5), (tx, 0.0, TOP_Z - 1.5), bevel=0.3, name=f"throat_beam_{idx}")

# ---- 4. Collision (columns & top lintel only — center 150-unit opening stays 100% walkable!) ---
collision((34.0, 16.0, TOP_Z + 24.0), (0.0, -HALF_W, (TOP_Z + 24.0) / 2.0))
collision((34.0, 16.0, TOP_Z + 24.0), (0.0, HALF_W, (TOP_Z + 24.0) / 2.0))
collision((34.0, HALF_W * 2.0 + 18.0, 26.0), (0.0, 0.0, TOP_Z + 12.0))

PREVIEW_COLOURS.update(
    steel_dark=(0.10, 0.11, 0.12),
    steel_brushed=(0.74, 0.76, 0.79),
    team_paint=(0.74, 0.07, 0.09),
    team_paint_away=(0.09, 0.22, 0.68),
    strip_home=(0.98, 0.14, 0.16),
    strip_away=(0.16, 0.48, 1.0),
    arena_letters=(1.0, 0.99, 0.95),
    ceiling_light=(1.0, 0.96, 0.88),
)

export(variants={"away": {"team_paint": "team_paint_away", "strip_home": "strip_away"}})
