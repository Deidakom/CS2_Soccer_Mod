# Modern stadium dugout (home red; variant away blue) sized 1:1 to tools/arena/geometry.mjs
# DUGOUTS and tools/arena/generate-arena-bench.mjs substitutes:
#   - Floor at z = 0 (world z = -32), facing +X towards the pitch
#   - Width 258 along Y (-129 .. +129), depth 80 along X (-40 .. +40)
#   - 6 Recaro-style stadium bucket seats at y = -95, -57, -19, +19, +57, +95 (step 38)
#   - Seat cushion top at z = 19 (world z = -13), hip anchor at x = -17 (world x = -1557)
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- Bezier roof arch from back (-40, 92) over peak (~105) to overhanging front (+42, 90) ------
ROOF_P = [(-40.0, 92.0), (-26.0, 111.0), (14.0, 109.0), (42.0, 90.0)]


def roof_pt(t):
    u = 1.0 - t
    x = (u**3) * ROOF_P[0][0] + 3 * (u**2) * t * ROOF_P[1][0] + 3 * u * (t**2) * ROOF_P[2][0] + (t**3) * ROOF_P[3][0]
    z = (u**3) * ROOF_P[0][1] + 3 * (u**2) * t * ROOF_P[1][1] + 3 * u * (t**2) * ROOF_P[2][1] + (t**3) * ROOF_P[3][1]
    return x, z


def roof_normal(t):
    dt = 1e-3
    x0, z0 = roof_pt(max(0.0, t - dt))
    x1, z1 = roof_pt(min(1.0, t + dt))
    dx, dz = x1 - x0, z1 - z0
    ln = math.hypot(dx, dz) or 1.0
    # Outward/upward normal in XZ plane
    return (-dz / ln, dx / ln)


def roof_z_at_x(target_x):
    lo, hi = 0.0, 1.0
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        if roof_pt(mid)[0] < target_x:
            lo = mid
        else:
            hi = mid
    return roof_pt(0.5 * (lo + hi))[1]


def sweep_arch(material, width, y_center, thickness, steps=22, z_offset=0.0, t0=0.0, t1=1.0, name="arch"):
    """Smooth curved ribbon extruded along Y with top/bottom thickness."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    y0, y1 = y_center - width / 2.0, y_center + width / 2.0
    rings = []
    for i in range(steps + 1):
        t = t0 + (t1 - t0) * (i / steps)
        x, z = roof_pt(t)
        nx, nz = roof_normal(t)
        x_lo, z_lo = x + nx * z_offset, z + nz * z_offset
        x_hi, z_hi = x + nx * (z_offset + thickness), z + nz * (z_offset + thickness)
        v0 = bm.verts.new((x_lo, y0, z_lo))
        v1 = bm.verts.new((x_lo, y1, z_lo))
        v2 = bm.verts.new((x_hi, y1, z_hi))
        v3 = bm.verts.new((x_hi, y0, z_hi))
        rings.append((v0, v1, v2, v3))
    for i in range(steps):
        a0, a1, a2, a3 = rings[i]
        b0, b1, b2, b3 = rings[i + 1]
        bm.faces.new((a0, b0, b1, a1))  # underside
        bm.faces.new((a3, a2, b2, b3))  # topside
        bm.faces.new((a0, a3, b3, b0))  # -Y side
        bm.faces.new((a1, b1, b2, a2))  # +Y side
    # End caps
    bm.faces.new((rings[0][0], rings[0][1], rings[0][2], rings[0][3]))
    bm.faces.new((rings[-1][0], rings[-1][3], rings[-1][2], rings[-1][1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat(material))
    return ob


def loft_mesh(material, rings_pts, name="loft", cap_start=True, cap_end=True, smooth=True):
    """Build a smooth lofted mesh from a list of vertex rings (each ring same length)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in ring] for ring in rings_pts]
    n = len(rings[0])
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(n):
            jn = (j + 1) % n
            bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
    if cap_start:
        bm.faces.new(list(reversed(rings[0])))
    if cap_end:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat(material))
    return ob


# ---- 1. Technical-area rubberized floor deck + aluminum trim + front LED strip -----------------
box("floor_rubber", (82.0, 260.0, 1.8), (0.0, 0.0, 0.9), bevel=0.35, name="deck_mat")
# Brushed aluminum perimeter trim
box("steel_brushed", (1.8, 261.2, 2.0), (41.2, 0.0, 1.0), bevel=0.35, name="deck_trim_front")
box("steel_brushed", (1.8, 261.2, 2.0), (-41.2, 0.0, 1.0), bevel=0.35, name="deck_trim_back")
for s in (-1, 1):
    box("steel_brushed", (83.6, 1.8, 2.0), (0.0, s * 130.2, 1.0), bevel=0.35, name=f"deck_trim_side_{s}")
# Recessed team LED accent along front threshold
box("strip_home", (0.7, 250.0, 0.7), (42.1, 0.0, 1.1), bevel=0.15, name="deck_led_front")

# ---- 2. Heavy dark-steel rear kick-panel + team stripe + structural frame ----------------------
# Solid lower back wall (z = 1.8 .. 28)
box("steel_dark", (3.2, 258.0, 26.5), (-39.6, 0.0, 15.05), bevel=0.4, name="back_kick_panel")
# Recessed horizontal team-colored accent stripe on inside & outside of rear panel
box("team_paint", (3.7, 252.0, 4.6), (-39.6, 0.0, 14.5), bevel=0.3, name="back_team_stripe")
box("jersey_trim", (3.9, 252.0, 0.9), (-39.6, 0.0, 17.4), bevel=0.15, name="back_white_piping")
# Brushed steel mid-rail separating kick panel and back glass
box("steel_brushed", (4.2, 259.6, 2.4), (-39.6, 0.0, 29.2), bevel=0.4, name="back_mid_rail")

# Five arched main steel structural ribs (back column + curved roof rib)
RIB_YS = [-129.0, -64.5, 0.0, 64.5, 129.0]
for idx, ry in enumerate(RIB_YS):
    is_end = (idx == 0 or idx == len(RIB_YS) - 1)
    rw = 3.2 if is_end else 2.2
    # Rear upright column
    box("steel_dark", (4.2, rw, 91.0), (-40.2, ry, 46.5), bevel=0.45, name=f"rear_col_{idx}")
    # Floor mounting flange plate + bolts
    box("steel_brushed", (8.5, rw + 3.2, 1.0), (-39.2, ry, 2.2), bevel=0.2, name=f"rear_foot_{idx}")
    # Brushed steel gusset / curved roof rib
    sweep_arch("steel_brushed" if is_end else "steel_dark", rw, ry, 3.0 if is_end else 2.4,
               steps=22, z_offset=-2.6, t0=0.0, t1=1.0, name=f"roof_rib_{idx}")

# Horizontal rear top beam & sleek overhanging front fascia / rain gutter
box("steel_dark", (4.0, 261.0, 3.6), (-40.2, 0.0, 91.0), bevel=0.45, name="rear_top_beam")
box("steel_dark", (4.8, 263.0, 4.0), (42.2, 0.0, 89.2), bevel=0.6, name="front_fascia_beam")
# Team-color accent trim on front fascia & underside glowing LED strip
box("team_paint", (0.9, 256.0, 1.5), (44.6, 0.0, 89.4), bevel=0.2, name="front_fascia_accent")
box("strip_home", (1.2, 252.0, 0.8), (41.0, 0.0, 87.0), bevel=0.15, name="canopy_led_strip")
# Intermediate longitudinal purlins under canopy glass
for tp in (0.33, 0.68):
    px, pz = roof_pt(tp)
    nx, nz = roof_normal(tp)
    box("steel_brushed", (1.6, 258.0, 1.6), (px - nx * 1.4, 0.0, pz - nz * 1.4), bevel=0.25, name=f"purlin_{tp:.2f}")

# ---- 3. Curved translucent polycarbonate canopy & tempered glass windshields -------------------
# Main curved canopy shell
sweep_arch("shop_glass", 262.0, 0.0, 1.2, steps=26, z_offset=0.2, t0=-0.01, t1=1.01, name="canopy_glass")

# Upper back glass panels between the 5 rear columns + brushed steel spider clamps
for i in range(len(RIB_YS) - 1):
    ya, yb = RIB_YS[i] + 1.8, RIB_YS[i + 1] - 1.8
    ym = 0.5 * (ya + yb)
    box("shop_glass", (0.9, yb - ya, 59.0), (-39.6, ym, 59.8), bevel=0.1, name=f"back_glass_{i}")
    # Spider clamps (4 per panel)
    for cz in (34.5, 85.0):
        for cy in (ya + 3.5, yb - 3.5):
            cyl("steel_brushed", 1.3, 2.2, (-39.6, cy, cz), rot=(0, 90, 0), verts=10, name=f"clamp_b_{i}")

# Side glass windshields & front side mullions (y = ±128.8)
SIDE_FRONT_X = 28.0
SIDE_TOP_Z = roof_z_at_x(SIDE_FRONT_X) - 1.2
for s in (-1, 1):
    sy = s * 128.8
    # Front upright mullion post (angled slightly forward at base for modern look)
    box("steel_dark", (3.2, 3.0, SIDE_TOP_Z - 1.5), (SIDE_FRONT_X, sy, 1.8 + (SIDE_TOP_Z - 1.5) / 2.0),
        bevel=0.4, name=f"side_post_{s}")
    box("steel_brushed", (6.5, 5.5, 1.0), (SIDE_FRONT_X, sy, 2.2), bevel=0.2, name=f"side_foot_{s}")
    # Lower side kick-plate matching back panel
    box("steel_dark", (68.0, 2.4, 14.0), (-6.0, sy, 8.8), bevel=0.3, name=f"side_kick_{s}")
    box("team_paint", (64.0, 2.8, 3.2), (-6.0, sy, 12.2), bevel=0.2, name=f"side_stripe_{s}")
    # Contoured tempered glass side panel hugging the curved roof arch
    pts = [(-38.0, 15.8), (SIDE_FRONT_X - 1.6, 15.8)]
    # Sample curve backwards from SIDE_FRONT_X to -38.0
    n_arc = 14
    for k in range(n_arc + 1):
        xk = (SIDE_FRONT_X - 1.6) - (SIDE_FRONT_X - 1.6 - (-38.0)) * (k / n_arc)
        zk = roof_z_at_x(xk) - 2.2
        pts.append((xk, zk))
    profile("shop_glass", pts, 1.0, loc=(0.0, sy, 0.0), bevel=0.1, name=f"side_glass_{s}")
    # Brushed-steel side spider clamps
    for cx, cz in [(-34.0, 22.0), (22.0, 22.0), (-34.0, 84.0), (22.0, 84.0)]:
        cyl("steel_brushed", 1.3, 2.4, (cx, sy, cz), rot=(90, 0, 0), verts=10, name=f"clamp_s_{s}")
    # Inner stainless handrail bar
    tube("steel_brushed", [(-36.0, s * 125.5, 42.0), (24.0, s * 125.5, 42.0)], 0.9,
         resolution=6, bevel_res=3, name=f"side_rail_{s}")

# ---- 4. Heavy-duty horizontal bench rail & floor pedestals -------------------------------------
# Continuous under-seat steel beam (keeps under-seat area clean and modern)
box("steel_dark", (8.0, 228.0, 4.2), (-19.0, 0.0, 12.0), bevel=0.45, name="seat_beam_main")
box("steel_brushed", (2.2, 224.0, 1.2), (-14.8, 0.0, 12.0), bevel=0.2, name="seat_beam_trim")
# 3 sculptural angled pedestals supporting the beam
for py in (-95.0, 0.0, 95.0):
    profile("steel_dark", [(-30.0, 1.8), (-10.0, 1.8), (-14.0, 11.5), (-25.0, 11.5)],
            5.0, loc=(0.0, py, 0.0), bevel=0.4, name=f"bench_pedestal_{py:.0f}")
    box("steel_brushed", (24.0, 9.0, 1.0), (-20.0, py, 2.2), bevel=0.2, name=f"bench_foot_{py:.0f}")

# ---- 5. Six sculpted Recaro-style stadium bucket seats -----------------------------------------
# Exact alignment with generate-arena-bench.mjs:
#   SEAT_Z = 19 (world -13), HIP_X = -17 (world -1557), 6 seats at y = -95..+95 step 38
SEAT_YS = [-95.0 + k * 38.0 for k in range(6)]


def build_bucket_seat(yc, idx):
    # Under-seat mounting cradle
    box("steel_dark", (14.0, 14.0, 2.6), (-18.5, yc, 15.2), bevel=0.3, name=f"seat_mount_{idx}")

    # Sculpted seat pan (hard team-colored lower shell + dark leather center cushion + raised thigh bolsters)
    # Outer shell
    profile("team_paint", [
        (-28.5, 16.0), (-6.0, 16.6), (-3.5, 18.2), (-5.5, 19.3), (-27.5, 18.8)
    ], 29.0, loc=(0.0, yc, 0.0), bevel=0.7, segments=2, smooth=True, name=f"seat_shell_{idx}")

    # Dark leather center cushion (top surface sits right at z = 19.0 so substitutes sit cleanly on it!)
    profile("leather_dark", [
        (-27.0, 17.6), (-5.5, 17.9), (-4.2, 19.0), (-7.0, 19.2), (-26.5, 19.0)
    ], 19.0, loc=(0.0, yc, 0.0), bevel=0.6, segments=2, smooth=True, name=f"seat_cushion_{idx}")

    # Raised ergonomic side thigh bolsters (left & right)
    for bs in (-1, 1):
        profile("team_paint", [
            (-27.5, 17.2), (-5.2, 17.8), (-4.6, 20.6), (-11.0, 21.8), (-27.0, 21.6)
        ], 4.8, loc=(0.0, yc + bs * 12.2, 0.0), bevel=0.85, segments=2, smooth=True, name=f"thigh_bolster_{idx}_{bs}")
        # Inner leather bolster cheek
        profile("leather_dark", [
            (-26.5, 18.2), (-6.2, 18.6), (-6.0, 20.8), (-11.5, 21.5), (-26.2, 21.3)
        ], 2.2, loc=(0.0, yc + bs * 9.5, 0.0), bevel=0.5, segments=2, smooth=True, name=f"thigh_pad_{idx}_{bs}")

    # Sculpted reclined backrest shell (lofted profile tapering towards sporty shoulder wings & headrest)
    # 7 cross-sections from lower lumbar (z=18) up to headrest top (z=56)
    # Format per section: (x_back, x_front, half_width, z)
    back_sections = [
        (-30.5, -26.5, 13.8, 18.0),
        (-31.8, -27.4, 14.2, 24.5),  # lower lumbar
        (-33.2, -28.6, 13.5, 32.0),  # mid back
        (-34.6, -29.8, 14.6, 40.5),  # sporty shoulder wings flare out
        (-35.4, -30.8, 11.4, 46.5),  # neck taper
        (-35.8, -31.0, 9.6, 52.0),   # headrest mid
        (-35.6, -32.2, 7.2, 55.8),   # headrest top
    ]
    shell_rings = []
    for xb, xf, hw, z in back_sections:
        # 8-point rounded cross-section in XY at height z
        ring = [
            (xb, yc - hw * 0.72, z),
            (xb + 1.2, yc - hw, z),
            (xf + 1.2, yc - hw * 0.96, z),
            (xf, yc - hw * 0.62, z),
            (xf, yc + hw * 0.62, z),
            (xf + 1.2, yc + hw * 0.96, z),
            (xb + 1.2, yc + hw, z),
            (xb, yc + hw * 0.72, z),
        ]
        shell_rings.append(ring)
    loft_mesh("team_paint", shell_rings, name=f"back_shell_{idx}", smooth=True)

    # Dark leather quilted center backrest pad (slightly proud of front face)
    pad_sections = [
        (-27.2, -25.2, 8.8, 19.5),
        (-28.0, -25.8, 9.0, 26.0),
        (-29.2, -27.2, 8.4, 33.5),
        (-30.3, -28.4, 8.8, 41.0),
        (-31.2, -29.5, 6.8, 46.2),
    ]
    pad_rings = []
    for xb, xf, hw, z in pad_sections:
        pad_rings.append([
            (xb, yc - hw, z),
            (xf, yc - hw * 0.85, z),
            (xf, yc + hw * 0.85, z),
            (xb, yc + hw, z),
        ])
    loft_mesh("leather_dark", pad_rings, name=f"back_pad_{idx}", smooth=True)

    # Sculpted side torso bolsters wrapping forward on left & right of backrest
    for bs in (-1, 1):
        bolster_sections = [
            (-29.8, -24.2, 2.5, 19.5, 12.0),
            (-30.8, -24.6, 2.6, 27.5, 12.4),
            (-32.2, -26.0, 2.4, 35.5, 11.8),
            (-33.4, -27.4, 2.4, 42.0, 12.6),
            (-34.2, -29.8, 1.6, 46.0, 9.8),
        ]
        b_rings = []
        for xb, xf, r, z, yoff in bolster_sections:
            cy = yc + bs * yoff
            b_rings.append([
                (xb, cy - r, z),
                (xf, cy - r * 0.75, z),
                (xf, cy + r * 0.75, z),
                (xb, cy + r, z),
            ])
        loft_mesh("leather_dark", b_rings, name=f"back_bolster_{idx}_{bs}", smooth=True)

    # Headrest leather pillow + sporty harness pass-through bezel + crisp white accent stripe
    box("leather_dark", (3.0, 13.4, 6.8), (-31.6, yc, 51.6), rot=(0, -10, 0), bevel=1.0, name=f"headrest_pad_{idx}")
    box("steel_dark", (4.8, 7.6, 2.2), (-32.8, yc, 45.8), rot=(0, -10, 0), bevel=0.35, name=f"harness_slot_{idx}")
    box("jersey_trim", (1.2, 11.2, 1.0), (-30.1, yc, 53.8), rot=(0, -10, 0), bevel=0.2, name=f"headrest_stripe_{idx}")

    # Fold-down side armrests between seats (dark steel pivot + padded leather top)
    for bs in (-1, 1):
        ay = yc + bs * 15.6
        box("steel_dark", (14.0, 1.6, 2.2), (-20.0, ay, 27.0), bevel=0.35, name=f"arm_bar_{idx}_{bs}")
        box("leather_dark", (13.0, 2.4, 1.4), (-19.2, ay, 28.4), bevel=0.45, name=f"arm_pad_{idx}_{bs}")


for idx, sy in enumerate(SEAT_YS):
    build_bucket_seat(sy, idx)

# ---- 6. Matchday sideline details (clear of all 6 seats & standing zone) -----------------------
# Drinks carrier crate with 6 sports bottles tucked on the +Y inner side
cx, cy = 8.0, 116.5
box("crate_blue", (16.0, 12.0, 7.5), (cx, cy, 5.6), bevel=0.4, name="drink_crate")
box("steel_dark", (14.0, 10.0, 5.5), (cx, cy, 7.0), bevel=0.2, name="drink_crate_inner")
# Handle arching cleanly over the bottle nozzles
tube("steel_brushed", [(cx - 7.5, cy, 8.8), (cx - 7.5, cy, 19.5), (cx + 7.5, cy, 19.5), (cx + 7.5, cy, 8.8)],
     0.65, resolution=6, bevel_res=2, name="crate_handle")
# 6 sports squeeze bottles (3 x 2 grid)
for bi in range(3):
    for bj in range(2):
        bx = cx + (bi - 1) * 4.4
        by = cy + (bj - 0.5) * 4.4
        bmat = "water_blue" if (bi + bj) % 2 == 0 else "bottle_red"
        cyl(bmat, 1.6, 8.5, (bx, by, 10.5), verts=12, name=f"bottle_{bi}_{bj}")
        cyl("jersey_trim", 1.35, 1.6, (bx, by, 15.2), verts=12, name=f"bottle_cap_{bi}_{bj}")
        cyl("steel_dark", 0.45, 1.4, (bx, by, 16.5), verts=8, name=f"bottle_nozzle_{bi}_{bj}")

# Folded white team towels stacked neatly on a small side bracket on the -Y inner wall (clear of seat 0)
box("steel_brushed", (18.0, 10.0, 1.0), (14.0, -121.5, 22.0), bevel=0.2, name="towel_shelf")
for ti in range(2):
    box("towel", (13.5, 8.2, 2.2), (14.0, -121.5, 23.6 + ti * 2.3), bevel=0.65, name=f"towel_{ti}")

# ---- 7. Collision hulls (matching back wall, side walls, roof, and bench slab) -----------------
collision((4.5, 260.0, 92.0), (-40.0, 0.0, 46.0))      # back wall
collision((72.0, 4.0, 88.0), (-6.0, -129.0, 44.0))     # -Y side wall
collision((72.0, 4.0, 88.0), (-6.0, 129.0, 44.0))      # +Y side wall
collision((86.0, 262.0, 6.0), (1.0, 0.0, 98.0))        # canopy roof
collision((28.0, 232.0, 20.0), (-19.0, 0.0, 10.0))     # bench base & seats

PREVIEW_COLOURS.update(
    floor_rubber=(0.14, 0.15, 0.17),
    steel_dark=(0.11, 0.12, 0.13),
    steel_brushed=(0.72, 0.74, 0.77),
    shop_glass=(0.55, 0.75, 0.85),
    team_paint=(0.72, 0.07, 0.09),
    team_paint_away=(0.09, 0.22, 0.68),
    leather_dark=(0.09, 0.10, 0.14),
    strip_home=(0.95, 0.14, 0.16),
    strip_away=(0.18, 0.45, 0.98),
    jersey_trim=(0.94, 0.94, 0.92),
    crate_blue=(0.12, 0.28, 0.65),
    water_blue=(0.30, 0.60, 0.92),
    bottle_red=(0.78, 0.09, 0.10),
    towel=(0.93, 0.93, 0.90),
)

export(variants={"away": {"team_paint": "team_paint_away", "strip_home": "strip_away"}})
