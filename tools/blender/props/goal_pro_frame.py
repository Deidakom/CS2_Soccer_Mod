# V10 Pro Champions-League Stadium Goal Frame Upgrade (exact 1:1 dimensions to GoalFrame.cs
# and tools/kickoff/generate-kickoff-curtain.mjs so DynamicNet.cs and v8 ball physics stay untouched!).
# Local frame: origin = centre of goal line on floor (z = 0), +Y into the goal, no collision.
#   - Width: x = -128 .. +128 (GF_HALF = 128)
#   - Top rear bar: y = 47.5, z = 101 (GF_TOPD = 47.5, GF_TOPZ = 101)
#   - Ground rear U-bar: y = 83 (GF_DEPTH = 83)
#   - Added: tensioned rear pro-stadium stanchion poles + turnbuckle cables + flanged anchors + goal-cams
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

GF_HALF = 128.0
GF_DEPTH = 83.0
GF_TOPD = 47.5
GF_TOPZ = 101.0
R_MAIN = 2.4
R_BACK = 3.6  # covers legacy map slanted struts cleanly


def rod(material, a, b, radius, verts=16, name="rod"):
    """Smooth straight cylindrical tube from 3D point a to b."""
    va, vb = Vector(a), Vector(b)
    d = vb - va
    length = d.length
    mid = (va + vb) * 0.5
    ob = cyl(material, radius, length, tuple(mid), verts=verts, name=name)
    ob.rotation_euler = d.normalized().to_track_quat("Z", "Y").to_euler()
    return ob


# ---- 1. Precision white aluminum net-edge U-frame, top bars & heavy slanted back struts -------
for s in (-1, 1):
    sx = s * GF_HALF
    # Ground side bar along grass edge
    rod("paint_white", (sx, 0.0, R_MAIN), (sx, GF_DEPTH, R_MAIN), R_MAIN, name=f"g_side_{s}")
    # Heavy slanted back post covering legacy struts
    rod("paint_white", (sx, GF_DEPTH, R_MAIN), (sx, GF_TOPD, GF_TOPZ), R_BACK, name=f"b_strut_{s}")
    # Top roof side bar from crossbar back
    rod("paint_white", (sx, 0.0, GF_TOPZ), (sx, GF_TOPD, GF_TOPZ), R_MAIN, name=f"t_side_{s}")

    # Machined brushed-steel elbow couplings at every corner joint
    sphere("steel_brushed", R_BACK * 1.18, (sx, GF_DEPTH, R_MAIN), segments=14, rings=8, name=f"j_bot_{s}")
    sphere("steel_brushed", R_BACK * 1.18, (sx, GF_TOPD, GF_TOPZ), segments=14, rings=8, name=f"j_top_{s}")
    # Ground socket anchor plates + bolts at post base & rear corner
    box("steel_dark", (10.0, 10.0, 1.2), (sx, 0.0, 0.6), bevel=0.25, name=f"post_socket_{s}")
    box("steel_dark", (11.0, 11.0, 1.4), (sx, GF_DEPTH, 0.7), bevel=0.25, name=f"rear_anchor_{s}")
    # Net tension clip studs along the side ground bar
    for ny in (16.0, 34.0, 52.0, 70.0):
        cyl("steel_dark", 0.9, 1.4, (sx, ny, R_MAIN * 2.0), verts=8, name=f"clip_s_{s}_{ny:.0f}")

# Ground rear bar & top rear crossbar
rod("paint_white", (-GF_HALF, GF_DEPTH, R_MAIN), (GF_HALF, GF_DEPTH, R_MAIN), R_MAIN, name="g_back")
rod("paint_white", (-GF_HALF, GF_TOPD, GF_TOPZ), (GF_HALF, GF_TOPD, GF_TOPZ), R_MAIN, name="t_back")

# Machined net-clip studs + center ground stabilizer weight plate along rear bar
for nx in range(-108, 109, 24):
    cyl("steel_dark", 0.9, 1.4, (float(nx), GF_DEPTH, R_MAIN * 2.0), verts=8, name=f"clip_b_{nx}")
for wx in (-56.0, 0.0, 56.0):
    box("steel_dark", (16.0, 7.5, 2.2), (wx, GF_DEPTH + 3.0, 1.1), bevel=0.35, name=f"counterweight_{wx:.0f}")

# ---- 2. Champions-League free-hanging rear net tension stanchion poles & guy cables -----------
# Iconic modern stadium stanchions standing cleanly behind the net (y = 98, x = ±139)
for s in (-1, 1):
    px, py = s * 139.0, 98.0
    # Heavy buried-socket steel base flange + team-colored protective base sleeve
    cyl("steel_dark", 6.2, 2.0, (px, py, 1.0), verts=18, bevel=0.25, name=f"stanch_base_{s}")
    cyl("team_paint", 3.4, 24.0, (px, py, 13.0), verts=16, name=f"stanch_sleeve_{s}")
    cyl("steel_brushed", 3.7, 1.6, (px, py, 25.5), verts=16, name=f"stanch_collar_{s}")
    # Swept curved brushed-steel tension stanchion pole rising to z = 114 and leaning forward
    tube("steel_brushed", [
        (px, py, 25.0),
        (px, py, 74.0),
        (px - s * 2.0, py - 8.0, 104.0),
        (px - s * 7.0, py - 24.0, 113.5),
    ], 2.1, resolution=8, bevel_res=3, name=f"stanch_pole_{s}")
    # Top pulley wheel & steel tension cable down to the rear net top corner!
    cyl("steel_dark", 2.6, 2.0, (px - s * 7.0, py - 24.0, 113.5), rot=(0, 90, 0), verts=14, name=f"pulley_{s}")
    rod("steel_brushed", (px - s * 7.0, py - 24.0, 113.5), (s * GF_HALF, GF_TOPD, GF_TOPZ), 0.55, verts=8, name=f"tension_wire_{s}")
    # Lower tension spring / turnbuckle coupling connecting stanchion to rear ground corner
    rod("steel_brushed", (px, py, 14.0), (s * GF_HALF, GF_DEPTH, R_MAIN + 1.0), 0.65, verts=8, name=f"lower_wire_{s}")
    cyl("steel_dark", 1.5, 6.5, ((px + s * GF_HALF) * 0.5, (py + GF_DEPTH) * 0.5, 8.5), rot=(55, 0, s * 25), verts=10, name=f"turnbuckle_{s}")

# ---- 3. Mini Broadcast Goal-Line Camera tucked cleanly behind the right rear stanchion --------
gx, gy, gz = 132.0, 92.0, 14.0
cyl("steel_dark", 1.2, 12.0, (gx, gy, 6.5), verts=10, name="goalcam_post")
box("camera_body", (7.5, 11.0, 6.5), (gx, gy, gz), rot=(0, 0, 48), bevel=0.6, name="goalcam_body")
cyl("steel_dark", 2.1, 4.0, (gx - 5.2, gy - 4.8, gz), rot=(90, 0, 48), verts=14, name="goalcam_lens")
cyl("car_glass", 1.6, 0.6, (gx - 6.6, gy - 6.1, gz), rot=(90, 0, 48), verts=12, name="goalcam_glass")
box("car_taillight", (1.2, 2.2, 0.9), (gx - 2.0, gy - 2.0, gz + 3.6), rot=(0, 0, 48), name="goalcam_tally")

PREVIEW_COLOURS.update(
    paint_white=(0.95, 0.95, 0.93),
    steel_brushed=(0.76, 0.78, 0.82),
    steel_dark=(0.10, 0.11, 0.12),
    team_paint=(0.74, 0.07, 0.09),
    team_paint_away=(0.09, 0.22, 0.68),
    camera_body=(0.13, 0.14, 0.16),
    car_glass=(0.04, 0.06, 0.10),
    car_taillight=(0.98, 0.08, 0.08),
)

export(variants={"away": {"team_paint": "team_paint_away"}})
