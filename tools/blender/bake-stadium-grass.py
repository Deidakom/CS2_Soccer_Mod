# V11 Photorealistic 3D Stadium Turf Baker (Blender 5.3 Cycles GPU)
# Generates seamless 1024x1024 Color + Normal maps for pitch_light, pitch_mid, pitch_dark
# (plus 50% darker _d variants and base pitch_grass) from real 3D curved grass-blade geometry
# tiled seamlessly across a 3x3 periodic wrap so there are ZERO tile seams in CS2.
#
# Usage:
#   blender -b --factory-startup -P tools/blender/bake-stadium-grass.py -- <addon-content-dir>
import bpy, bmesh, math, random, sys, os, struct, zlib
from pathlib import Path
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argv:
    raise SystemExit("Usage: bake-stadium-grass.py -- <addon-content-dir>")
addon = Path(argv[0])
out_arena = addon / "materials" / "soccermod_arena"
out_md = addon / "materials" / "soccermod_matchday"
out_arena.mkdir(parents=True, exist_ok=True)
out_md.mkdir(parents=True, exist_ok=True)

TILE = 1.0  # 1m x 1m periodic turf tile
RES = 1024

def build_scene(lean_x, lean_y, seed, color_scale):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev_type in ("OPTIX", "CUDA", "NONE"):
        try:
            prefs.compute_device_type = dev_type
            prefs.get_devices()
            if any(d.type != "CPU" for d in prefs.devices):
                for d in prefs.devices:
                    d.use = (d.type != "CPU")
                scene.cycles.device = "GPU"
                break
        except Exception:
            pass
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    scene.render.resolution_x = RES
    scene.render.resolution_y = RES
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    # Soil / dark thatch underlayer (3x3 tile coverage)
    me_soil = bpy.data.meshes.new("soil")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=TILE * 2.0)
    bm.to_mesh(me_soil); bm.free()
    ob_soil = bpy.data.objects.new("soil", me_soil)
    bpy.context.collection.objects.link(ob_soil)
    m_soil = bpy.data.materials.new("soil_mat")
    m_soil.use_nodes = True
    bsdf = m_soil.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.045 * color_scale[0], 0.068 * color_scale[1], 0.022 * color_scale[2], 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    ob_soil.data.materials.append(m_soil)

    # Build 12,000 real 3D curved tapered grass blades wrapped periodically across edges!
    rng = random.Random(seed)
    me_grass = bpy.data.meshes.new("turf_blades")
    bm = bmesh.new()
    col_layer = bm.loops.layers.color.new("Col")

    N_BLADES = 14000
    margin = 0.075  # wrap blades near tile edges to opposite side for 100% seamless tiling

    def add_blade(bx, by, h, w, yaw, bend, c_root, c_tip):
        cy, sy = math.cos(yaw), math.sin(yaw)
        # Perpendicular width direction
        px, py = -sy * w * 0.5, cy * w * 0.5
        # Lean vector (combines mowing direction + individual organic bend)
        lx = cy * bend + lean_x * h
        ly = sy * bend + lean_y * h
        # 3 segments (base -> mid -> tip) for smooth natural curve
        v0l = bm.verts.new((bx - px, by - py, 0.0))
        v0r = bm.verts.new((bx + px, by + py, 0.0))
        v1l = bm.verts.new((bx + lx * 0.42 - px * 0.72, by + ly * 0.42 - py * 0.72, h * 0.55))
        v1r = bm.verts.new((bx + lx * 0.42 + px * 0.72, by + ly * 0.42 + py * 0.72, h * 0.55))
        v2  = bm.verts.new((bx + lx, by + ly, h * 0.92))
        c_mid = (
            c_root[0] * 0.42 + c_tip[0] * 0.58,
            c_root[1] * 0.42 + c_tip[1] * 0.58,
            c_root[2] * 0.42 + c_tip[2] * 0.58,
            1.0,
        )
        f1 = bm.faces.new((v0l, v0r, v1r, v1l))
        f1.smooth = True
        for lp, col in zip(f1.loops, (c_root, c_root, c_mid, c_mid)):
            lp[col_layer] = col
        f2 = bm.faces.new((v1l, v1r, v2))
        f2.smooth = True
        for lp, col in zip(f2.loops, (c_mid, c_mid, c_tip)):
            lp[col_layer] = col

    for _ in range(N_BLADES):
        x = rng.uniform(-0.5, 0.5)
        y = rng.uniform(-0.5, 0.5)
        h = rng.uniform(0.024, 0.048)
        w = rng.uniform(0.0055, 0.0105)
        yaw = rng.uniform(0.0, math.tau)
        bend = rng.uniform(0.006, 0.022)
        # Rich organic blade variation (mostly lush warm stadium green, tiny golden thatch speckle)
        var = rng.uniform(0.84, 1.18)
        warm = rng.uniform(-0.04, 0.06)
        is_dry = rng.random() < 0.045
        if is_dry:
            cr = (0.09 * color_scale[0], 0.095 * color_scale[1], 0.032 * color_scale[2], 1.0)
            ct = (0.19 * color_scale[0], 0.185 * color_scale[1], 0.065 * color_scale[2], 1.0)
        else:
            cr = (
                max(0.01, (0.052 + warm * 0.2) * var * color_scale[0]),
                max(0.01, 0.092 * var * color_scale[1]),
                max(0.005, 0.022 * var * color_scale[2]),
                1.0,
            )
            ct = (
                max(0.01, (0.145 + warm * 0.4) * var * color_scale[0]),
                max(0.01, 0.225 * var * color_scale[1]),
                max(0.005, 0.042 * var * color_scale[2]),
                1.0,
            )
        # Place blade + periodic boundary wraps for 100% seamless tile edges
        xs = [x]
        if x < -0.5 + margin: xs.append(x + 1.0)
        elif x > 0.5 - margin: xs.append(x - 1.0)
        ys = [y]
        if y < -0.5 + margin: ys.append(y + 1.0)
        elif y > 0.5 - margin: ys.append(y - 1.0)
        for wx in xs:
            for wy in ys:
                add_blade(wx, wy, h, w, yaw, bend, cr, ct)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me_grass); bm.free()
    ob_grass = bpy.data.objects.new("turf_blades", me_grass)
    bpy.context.collection.objects.link(ob_grass)

    m_grass = bpy.data.materials.new("grass_mat")
    m_grass.use_nodes = True
    nt = m_grass.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    vcol = nt.nodes.new("ShaderNodeVertexColor")
    vcol.layer_name = "Col"
    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.72
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
    ob_grass.data.materials.append(m_grass)

    # Soft studio sky + angled directional sun for crisp micro-shadow depth between blades
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.88, 0.92, 0.86, 1.0)
    bg.inputs["Strength"].default_value = 0.95

    sun_data = bpy.data.lights.new("sun", "SUN")
    sun_data.energy = 2.6
    sun_data.angle = math.radians(14.0)
    sun_ob = bpy.data.objects.new("sun", sun_data)
    sun_ob.rotation_euler = (math.radians(32), math.radians(18), math.radians(25))
    bpy.context.collection.objects.link(sun_ob)

    # Exact orthographic top-down camera covering [-0.5..0.5] x [-0.5..0.5]
    cam_data = bpy.data.cameras.new("cam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = TILE
    cam_ob = bpy.data.objects.new("cam", cam_data)
    cam_ob.location = (0.0, 0.0, 2.0)
    cam_ob.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.collection.objects.link(cam_ob)
    scene.camera = cam_ob
    return scene, m_grass, m_soil

def render_normal_pass(scene, m_grass, m_soil, out_path):
    # Replace shaders with exact tangent-space (+Z up) world-normal emission for crisp normal map!
    for m in (m_grass, m_soil):
        nt = m.node_tree
        nt.nodes.clear()
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        # Map normal (-1..1) -> RGB (0..1), flip Y for DirectX/Source 2 tangent-space convention
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 0.5; mx.inputs[2].default_value = 0.5
        my = nt.nodes.new("ShaderNodeMath"); my.operation = "MULTIPLY_ADD"; my.inputs[1].default_value = -0.5; my.inputs[2].default_value = 0.5
        mz = nt.nodes.new("ShaderNodeMath"); mz.operation = "MULTIPLY_ADD"; mz.inputs[1].default_value = 0.5; mz.inputs[2].default_value = 0.5
        em = nt.nodes.new("ShaderNodeEmission")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(geo.outputs["Normal"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["X"], mx.inputs[0])
        nt.links.new(sep.outputs["Y"], my.inputs[0])
        nt.links.new(sep.outputs["Z"], mz.inputs[0])
        nt.links.new(mx.outputs["Value"], comb.inputs["X"])
        nt.links.new(my.outputs["Value"], comb.inputs["Y"])
        nt.links.new(mz.outputs["Value"], comb.inputs["Z"])
        nt.links.new(comb.outputs["Vector"], em.inputs["Color"])
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    scene.cycles.samples = 16
    scene.view_settings.view_transform = "Raw"
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)

def read_png_rgb(p):
    b = p.read_bytes()
    pos = 8; w = h = ct = 0; idat = bytearray()
    while pos < len(b):
        ln = struct.unpack(">I", b[pos:pos+4])[0]; tp = b[pos+4:pos+8]; d = b[pos+8:pos+8+ln]; pos += 12 + ln
        if tp == b"IHDR": w, h, bd, ct = struct.unpack(">IIBB", d[:10])
        elif tp == b"IDAT": idat.extend(d)
    raw = zlib.decompress(bytes(idat))
    bpp = 3 if ct == 2 else 4
    stride = 1 + w * bpp
    # Unfilter PNG scanlines (handles all 5 PNG filters)
    recon = [bytearray(w * bpp) for _ in range(h)]
    for y in range(h):
        ft = raw[y * stride]
        src = raw[y * stride + 1:(y + 1) * stride]
        cur = recon[y]
        prev = recon[y - 1] if y > 0 else None
        for i in range(w * bpp):
            a = cur[i - bpp] if i >= bpp else 0
            bb = prev[i] if prev else 0
            c = prev[i - bpp] if (prev and i >= bpp) else 0
            v = src[i]
            if ft == 0: cur[i] = v
            elif ft == 1: cur[i] = (v + a) & 255
            elif ft == 2: cur[i] = (v + bb) & 255
            elif ft == 3: cur[i] = (v + ((a + bb) >> 1)) & 255
            elif ft == 4:
                pa, pb, pc = abs(bb - c), abs(a - c), abs(a + bb - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (bb if pb <= pc else c)
                cur[i] = (v + pr) & 255
    if bpp == 3:
        return w, h, [bytes(r) for r in recon]
    rows = []
    for r in recon:
        out = bytearray(w * 3)
        for x in range(w):
            out[x*3:x*3+3] = r[x*4:x*4+3]
        rows.append(bytes(out))
    return w, h, rows

def write_png_rgb(p, w, h, rows):
    raw = b"".join(b"\0" + r for r in rows)
    ch = lambda t, bb: struct.pack(">I", len(bb)) + t + bb + struct.pack(">I", zlib.crc32(t + bb))
    p.write_bytes(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw, 6)) + ch(b"IEND", b""))

def calibrate_and_darken(src_path, target_rgb, darker_path):
    w, h, rows = read_png_rgb(src_path)
    rs = gs = bs = 0; n = 0
    for y in range(0, h, 2):
        r = rows[y]
        for x in range(0, w * 3, 6):
            rs += r[x]; gs += r[x+1]; bs += r[x+2]; n += 1
    ar, ag, ab = max(1.0, rs / n), max(1.0, gs / n), max(1.0, bs / n)
    sr, sg, sb = target_rgb[0] / ar, target_rgb[1] / ag, target_rgb[2] / ab
    lr = bytes(min(255, max(0, int(round(i * sr)))) for i in range(256))
    lg = bytes(min(255, max(0, int(round(i * sg)))) for i in range(256))
    lb = bytes(min(255, max(0, int(round(i * sb)))) for i in range(256))
    cal_rows, dark_rows = [], []
    for row in rows:
        cr = bytearray(w * 3); dr = bytearray(w * 3)
        for i in range(0, w * 3, 3):
            r0, g0, b0 = lr[row[i]], lg[row[i+1]], lb[row[i+2]]
            cr[i] = r0; cr[i+1] = g0; cr[i+2] = b0
            dr[i] = r0 >> 1; dr[i+1] = g0 >> 1; dr[i+2] = b0 >> 1
        cal_rows.append(bytes(cr)); dark_rows.append(bytes(dr))
    write_png_rgb(src_path, w, h, cal_rows)
    write_png_rgb(darker_path, w, h, dark_rows)
    print(f"Calibrated {src_path.name} -> target {target_rgb}, darker -> {darker_path.name}")

# Bake all 3 mowing shades (opposing mowing lean + distinct seeds for natural stadium turf!)
SPECS = [
    ("light",  0.34,  0.14, 101, (1.12, 1.12, 1.06), (71, 96, 34)),
    ("mid",    0.04, -0.04, 202, (1.00, 1.00, 1.00), (66, 88, 32)),
    ("dark",  -0.34, -0.14, 303, (0.90, 0.90, 0.94), (61, 82, 30)),
]

for shade, lx, ly, seed, cscale, target_rgb in SPECS:
    scene, m_grass, m_soil = build_scene(lx, ly, seed, cscale)
    c_path = out_arena / f"pitch_{shade}_color.png"
    d_path = out_arena / f"pitch_{shade}_d_color.png"
    n_path = out_arena / f"pitch_{shade}_normal.png"
    scene.render.filepath = str(c_path)
    bpy.ops.render.render(write_still=True)
    calibrate_and_darken(c_path, target_rgb, d_path)
    render_normal_pass(scene, m_grass, m_soil, n_path)

# Also update base pitch_grass (2048x2048 2x2 tiled from mid darker color + mid normal)
w, h, mid_d_rows = read_png_rgb(out_arena / "pitch_mid_d_color.png")
write_png_rgb(out_md / "pitch_grass_color.png", w * 2, h * 2, [r * 2 for r in mid_d_rows] * 2)
w, h, mid_n_rows = read_png_rgb(out_arena / "pitch_mid_normal.png")
write_png_rgb(out_md / "pitch_grass_normal.png", w * 2, h * 2, [r * 2 for r in mid_n_rows] * 2)
print("Baked all Blender 3D stadium turf Color + Normal maps successfully!")
