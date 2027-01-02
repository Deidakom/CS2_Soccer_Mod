# V11 Architectural Indoor Plant (sculpted tropical Monstera / Ficus in fluted ceramic planter).
# Replaces sphere-blobs with realistic curved multi-segment bmesh botanical leaves & arching stems
# in a tapered matte-white ceramic planter with brushed gold rim collar & river pebbles.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import *
import bpy, bmesh
from mathutils import Vector, Euler

reset()
random.seed(11)

# ---- 1. Architectural tapered ceramic planter with brushed gold collar & fluted ribs -----------
cyl("pot_white", 11.5, 29.0, (0.0, 0.0, 14.5), radius2=15.0, verts=28, bevel=0.8, name="planter_body")
cyl("steel_dark", 10.8, 1.6, (0.0, 0.0, 0.8), verts=24, name="planter_foot")
cyl("trophy_gold", 15.2, 2.2, (0.0, 0.0, 28.4), radius2=15.4, verts=28, bevel=0.3, name="planter_rim")
# Vertical architectural fluting ribs around the pot
for k in range(16):
    ang = (k / 16.0) * 2.0 * math.pi
    rx, ry = math.cos(ang) * 13.1, math.sin(ang) * 13.1
    cyl("pot_white", 0.85, 25.0, (rx, ry, 14.5), rot=(math.degrees(math.sin(ang) * 0.11), math.degrees(-math.cos(ang) * 0.11), 0), verts=8, name=f"flute_{k}")

# Dark soil mound + scattered decorative river pebbles
cyl("soil", 13.8, 1.5, (0.0, 0.0, 27.6), verts=24, name="soil_bed")
for k in range(14):
    a = random.uniform(0, math.tau)
    r = random.uniform(2.5, 11.5)
    sphere("steel_brushed", random.uniform(1.0, 1.9), (math.cos(a) * r, math.sin(a) * r, 28.3), scale=(1.2, 0.9, 0.55), segments=8, rings=4, name=f"pebble_{k}")

# ---- 2. Realistic sculpted curved botanical leaf blades + arching stems ------------------------
def make_leaf(base_pt, tip_dir, length, width, droop, roll, idx):
    me = bpy.data.meshes.new(f"leaf_{idx}")
    bm = bmesh.new()
    # Build a 6-ring curved, pointed, V-channeled botanical leaf blade along +X local
    rings = [
        (0.00, 0.08, 0.00),
        (0.18, 0.45, 0.12),
        (0.42, 0.54, 0.16),
        (0.68, 0.42, 0.04),
        (0.88, 0.20, -0.14),
        (1.00, 0.00, -0.26),
    ]
    ring_verts = []
    for u, hw, z_arch in rings:
        x = u * length
        z_mid = z_arch * length * 0.35 - (u * u) * droop
        if hw == 0.0:
            v_tip = bm.verts.new((x, 0.0, z_mid))
            ring_verts.append([v_tip])
        else:
            w = hw * width
            v_l = bm.verts.new((x, -w, z_mid + w * 0.16))
            v_c = bm.verts.new((x, 0.0, z_mid - w * 0.06))
            v_r = bm.verts.new((x, w, z_mid + w * 0.16))
            ring_verts.append([v_l, v_c, v_r])
    for i in range(len(ring_verts) - 1):
        a, b = ring_verts[i], ring_verts[i + 1]
        if len(b) == 3:
            bm.faces.new((a[0], b[0], b[1], a[1]))
            bm.faces.new((a[1], b[1], b[2], a[2]))
        else:
            bm.faces.new((a[0], b[0], a[1]))
            bm.faces.new((a[1], b[0], a[2]))
    # Give leaf subtle physical thickness so both sides render cleanly in Source 2
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(f"leaf_{idx}", me)
    ob.location = base_pt
    yaw = math.atan2(tip_dir[1], tip_dir[0])
    pitch = math.radians(random.uniform(-22, 18))
    ob.rotation_euler = Euler((math.radians(roll), pitch, yaw), 'XYZ')
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat("plant_leaf"))
    sol = ob.modifiers.new("solidify", "SOLIDIFY")
    sol.thickness = 0.35
    return ob

# Inner taller upright fronds + outer arching wide foliage (18 natural leaves!)
for k in range(18):
    ang = math.radians(k * 137.508 + random.uniform(-10, 10))
    tier = k % 3  # 0 = lower outer, 1 = mid, 2 = upper crown
    r_base = random.uniform(1.0, 4.5)
    r_tip = [random.uniform(14.0, 21.0), random.uniform(9.0, 15.0), random.uniform(4.0, 10.0)][tier]
    h_tip = [random.uniform(38.0, 50.0), random.uniform(54.0, 68.0), random.uniform(70.0, 86.0)][tier]
    cx, cy = math.cos(ang), math.sin(ang)
    p0 = (cx * r_base, cy * r_base, 26.5)
    p1 = (cx * (r_base + r_tip * 0.45), cy * (r_base + r_tip * 0.45), 27.5 + (h_tip - 27.5) * 0.62)
    p2 = (cx * r_tip, cy * r_tip, h_tip)
    tube("plant_stem", [p0, p1, p2], 0.58 - tier * 0.06, resolution=6, bevel_res=2, name=f"stem_{k}")
    make_leaf(p2, (cx, cy), length=random.uniform(17.0, 24.0), width=random.uniform(11.0, 15.5), droop=random.uniform(3.5, 7.5), roll=random.uniform(-18, 18), idx=k)

collision((30.0, 30.0, 32.0), (0.0, 0.0, 16.0))
export()
