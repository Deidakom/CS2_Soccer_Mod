# Broadcast Sideline Jib Camera Crane (Jimmy Jib / Technocrane) for behind the goal / touchline.
# Boom points along +X (towards the pitch), origin on floor z = 0.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *

reset()

# ---- 1. Heavy 4-wheel mobile studio dolly base -------------------------------------------------
box("steel_dark", (52.0, 40.0, 4.5), (0.0, 0.0, 12.0), bevel=0.7, name="dolly_deck")
box("floor_rubber", (46.0, 34.0, 0.8), (0.0, 0.0, 14.5), bevel=0.2, name="dolly_grip")
# Corner bumper rails
for sx in (-1, 1):
    for sy in (-1, 1):
        wx, wy = sx * 22.0, sy * 19.0
        # Caster fork
        box("steel_brushed", (4.0, 5.2, 6.5), (wx, wy, 9.0), bevel=0.35, name=f"fork_{sx}_{sy}")
        # Pneumatic rubber studio wheel + brushed rim
        cyl("car_tyre", 5.8, 3.6, (wx, wy, 5.8), rot=(90, 0, 0), verts=18, name=f"wheel_{sx}_{sy}")
        cyl("car_rim", 3.2, 3.9, (wx, wy, 5.8), rot=(90, 0, 0), verts=14, name=f"rim_{sx}_{sy}")
        cyl("steel_dark", 1.1, 4.3, (wx, wy, 5.8), rot=(90, 0, 0), verts=10, name=f"hub_{sx}_{sy}")

# Stabilizer outrigger screw-jacks at corners
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl("steel_brushed", 1.0, 12.0, (sx * 25.5, sy * 13.0, 6.2), verts=10, name=f"jack_{sx}_{sy}")
        cyl("rubber_black", 2.8, 1.2, (sx * 25.5, sy * 13.0, 0.6), verts=12, name=f"jackpad_{sx}_{sy}")

# ---- 2. Pedestal column, pan-turret & operator monitor -----------------------------------------
cyl("steel_dark", 7.5, 4.0, (0.0, 0.0, 16.2), verts=20, bevel=0.4, name="turret_base")
cyl("steel_dark", 4.6, 48.0, (0.0, 0.0, 42.0), verts=20, name="pedestal_col")
cyl("steel_brushed", 5.4, 3.2, (0.0, 0.0, 54.0), verts=20, name="pedestal_collar")
# Heavy fulcrum yoke at top of column (z = 66..76)
box("steel_dark", (14.0, 14.0, 8.0), (0.0, 0.0, 69.0), bevel=0.6, name="fulcrum_hub")
for sy in (-1, 1):
    box("steel_brushed", (10.0, 2.2, 12.0), (0.0, sy * 8.2, 74.0), bevel=0.4, name=f"yoke_arm_{sy}")
cyl("steel_brushed", 2.2, 20.5, (0.0, 0.0, 77.5), rot=(90, 0, 0), verts=14, name="fulcrum_axle")

# Operator control box + dual preview monitors mounted on the column
box("camera_body", (9.0, 15.0, 10.0), (-12.0, 11.0, 54.0), rot=(0, 18, -20), bevel=0.5, name="op_monitor_case")
box("screen_led", (0.7, 13.0, 8.0), (-16.2, 12.5, 54.8), rot=(0, 18, -20), name="op_monitor_screen")
tube("steel_brushed", [(0.0, 4.0, 54.0), (-8.5, 9.5, 54.0)], 0.9, resolution=4, bevel_res=2, name="op_monitor_arm")

# ---- 3. Triangular aluminum truss jib boom (angled upward towards +X) --------------------------
# Boom runs from tail (-62, 0, 62) through fulcrum (0, 0, 77.5) out to nose (+116, 0, 106.5)
TAIL = Vector((-62.0, 0.0, 62.0))
NOSE = Vector((116.0, 0.0, 106.5))
BOOM_DIR = (NOSE - TAIL).normalized()
BOOM_LEN = (NOSE - TAIL).length
# Local perpendiculars in XZ and Y
BOOM_UP = Vector((-BOOM_DIR.z, 0.0, BOOM_DIR.x)).normalized()
BOOM_Y = Vector((0.0, 1.0, 0.0))


def boom_pt(s, dy, du):
    return tuple(TAIL + BOOM_DIR * (s * BOOM_LEN) + BOOM_Y * dy + BOOM_UP * du)


# 3 main chord rails forming a sleek triangular studio truss
CHORDS = [(-5.0, -3.5), (5.0, -3.5), (0.0, 5.2)]
for ci, (dy, du) in enumerate(CHORDS):
    tube("truss_steel", [boom_pt(0.0, dy, du), boom_pt(1.0, dy, du)], 0.95, resolution=4, bevel_res=2, name=f"boom_chord_{ci}")

# Diagonal lattice struts along the truss
SEGS = 12
for i in range(SEGS):
    s0, s1 = i / SEGS, (i + 1) / SEGS
    for a, b in [(0, 1), (1, 2), (2, 0)]:
        dy0, du0 = CHORDS[a]
        dy1, du1 = CHORDS[b]
        # Cross ring + diagonal brace
        tube("steel_dark", [boom_pt(s0, dy0, du0), boom_pt(s0, dy1, du1)], 0.45, resolution=2, bevel_res=1, name=f"brace_r_{i}_{a}")
        tube("steel_dark", [boom_pt(s0, dy0, du0), boom_pt(s1, dy1, du1)], 0.42, resolution=2, bevel_res=1, name=f"brace_d_{i}_{a}")

# Tension steel cable running over a kingpost above the fulcrum
king_top = Vector((0.0, 0.0, 96.0))
cyl("steel_dark", 1.1, 18.0, (0.0, 0.0, 87.0), verts=10, name="kingpost")
tube("steel_brushed", [boom_pt(0.03, 0.0, 5.2), tuple(king_top), boom_pt(0.96, 0.0, 5.2)],
     0.38, resolution=4, bevel_res=1, name="tension_cable")

# ---- 4. Counterweight bar & stacked cast-iron weight discs at the tail -------------------------
cw_c = Vector(boom_pt(0.02, 0.0, -1.5))
cyl("steel_brushed", 1.2, 34.0, tuple(cw_c), rot=(90, 0, 0), verts=12, name="cw_bar")
for sy in (-1, 1):
    for wi in range(3):
        wy = sy * (8.5 + wi * 3.0)
        cyl("steel_dark", 7.2 - wi * 0.4, 2.2, (cw_c.x, wy, cw_c.z), rot=(90, 0, 0), verts=18, bevel=0.25, name=f"cw_{sy}_{wi}")
    # Red safety end-collar
    cyl("extinguisher_red", 2.0, 1.5, (cw_c.x, sy * 16.5, cw_c.z), rot=(90, 0, 0), verts=12, name=f"cw_lock_{sy}")

# ---- 5. Stabilized 2-axis remote gimbal head + broadcast cinema camera at the nose -------------
nx, ny, nz = boom_pt(1.0, 0.0, -2.0)
# Gimbal top mount & L-bracket
cyl("steel_dark", 3.6, 5.0, (nx, 0.0, nz - 2.5), verts=14, name="gimbal_pan")
box("steel_dark", (5.5, 22.0, 2.4), (nx, 0.0, nz - 6.0), bevel=0.4, name="gimbal_top_bar")
for sy in (-1, 1):
    box("steel_dark", (5.0, 2.4, 18.0), (nx, sy * 10.5, nz - 14.0), bevel=0.4, name=f"gimbal_side_{sy}")
box("steel_brushed", (6.0, 22.0, 2.2), (nx, 0.0, nz - 22.2), bevel=0.35, name="gimbal_cradle")

# Broadcast camera body + telephoto zoom lens pointing +X towards the pitch
cz = nz - 14.0
box("camera_body", (22.0, 13.5, 12.5), (nx, 0.0, cz), bevel=1.2, name="jib_cam_body")
# Telephoto box lens + matte hood
cyl("camera_body", 4.6, 20.0, (nx + 18.0, 0.0, cz), rot=(0, 90, 0), verts=18, name="jib_lens")
for lx in (12.0, 18.5, 24.5):
    cyl("steel_brushed", 4.9, 1.4, (nx + lx, 0.0, cz), rot=(0, 90, 0), verts=16, name=f"lens_ring_{lx:.0f}")
# Matte box sunshade
box("steel_dark", (6.5, 13.0, 10.5), (nx + 29.5, 0.0, cz), bevel=0.6, name="matte_box")
cyl("car_glass", 4.0, 0.8, (nx + 28.0, 0.0, cz), rot=(0, 90, 0), verts=16, name="lens_glass")
# Glowing red ON-AIR tally light on top of matte box
box("car_taillight", (2.0, 5.0, 1.6), (nx + 28.0, 0.0, cz + 6.2), bevel=0.2, name="tally_light")
# V-mount battery pack at rear of camera
box("steel_dark", (5.0, 9.5, 9.5), (nx - 13.0, 0.0, cz), bevel=0.5, name="cam_battery")

# ---- 6. Collision ------------------------------------------------------------------------------
collision((56.0, 44.0, 82.0), (0.0, 0.0, 41.0))

PREVIEW_COLOURS.update(
    steel_dark=(0.10, 0.11, 0.12),
    steel_brushed=(0.74, 0.76, 0.79),
    truss_steel=(0.76, 0.78, 0.81),
    floor_rubber=(0.12, 0.13, 0.14),
    rubber_black=(0.08, 0.08, 0.09),
    car_tyre=(0.09, 0.09, 0.10),
    car_rim=(0.68, 0.70, 0.74),
    camera_body=(0.14, 0.15, 0.17),
    car_glass=(0.04, 0.06, 0.10),
    screen_led=(0.14, 0.45, 0.28),
    car_taillight=(0.95, 0.08, 0.08),
    extinguisher_red=(0.82, 0.08, 0.08),
)

export()
