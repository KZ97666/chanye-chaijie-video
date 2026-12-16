"""
KDJ EP04 v9 Cover — Exact Fusion of:
  - v8 Crystal-Clear Layout (8 chunky red candles climbing + bold White K / Gold D flat at 100 + Purple J piercing >100)
  - EP03 Black-Studio Frameless True 3D Luxury Materiality (ZERO backboard, ZERO display cabinet,
    ultra-thin obsidian plinth + gold pinstripe, glossy dark studio floor gradient, Cycles Metal GPU PBR!)
"""
import json
import math
import os
import re

import bpy

PROJ = "/Users/leo/.gemini/antigravity/scratch/ai-indicator-kdj-ep04-v2"
DATA_JS = os.path.join(PROJ, "assets", "ind_data.js")
OUT_PNG = os.path.join(PROJ, "assets", "pilot_v9_cover_raw.png")


def load_ind_data():
    with open(DATA_JS, "r", encoding="utf-8") as f:
        raw = f.read()
    m = re.search(r"window\.__IND_DATA\s*=\s*(\{.*\})\s*;", raw, re.S)
    return json.loads(m.group(1))


def init_cycles(samples=64):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 4
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type == "METAL")
        sc.cycles.device = "GPU"
    except Exception:
        sc.cycles.device = "CPU"

    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1440
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - High Contrast"
    except Exception:
        sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.25

    world = bpy.data.worlds.new("PureBlackStudio")
    sc.world = world
    world.use_nodes = True
    wn = world.node_tree.nodes
    wl = world.node_tree.links
    wn.clear()
    bg = wn.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.002, 0.003, 0.006, 1.0)
    bg.inputs["Strength"].default_value = 0.15
    wo = wn.new("ShaderNodeOutputWorld")
    wl.new(bg.outputs["Background"], wo.inputs["Surface"])
    return sc


def make_pbr(name, color, metallic=0.85, roughness=0.20, coat=0.0, emit_color=None, emit_str=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.06
    if emit_color and emit_str > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit_color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_floor_mat():
    # Exact EP03 sleek obsidian satin studio floor that catches soft specular light pool & dissolves seamlessly into black
    mat = bpy.data.materials.new("EP03Floor")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.015, 0.019, 0.028, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.18
    bsdf.inputs["Roughness"].default_value = 0.28
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.35
        bsdf.inputs["Coat Roughness"].default_value = 0.22
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_box(name, size, loc, mat, parent=None, bevel=0.016):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 3
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_cyl(name, r, h, loc, mat, parent=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    for p in obj.data.polygons:
        p.use_smooth = True
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.split_angle = math.radians(32.0)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_torus(name, major_r, minor_r, loc, mat, parent=None):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_r, minor_radius=minor_r,
        major_segments=56, minor_segments=20,
        location=loc, rotation=(math.radians(90), 0, 0),
    )
    obj = bpy.context.active_object
    obj.name = name
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_3d_curve(name, points, radius, mat, parent=None):
    cd = bpy.data.curves.new(name=name + "_Data", type="CURVE")
    cd.dimensions = "3D"
    cd.resolution_u = 18
    cd.bevel_depth = radius
    cd.bevel_resolution = 12
    cd.use_fill_caps = True
    sp = cd.splines.new("NURBS")
    sp.points.add(len(points) - 1)
    for i, (px, py, pz) in enumerate(points):
        sp.points[i].co = (px, py, pz, 1.0)
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(points))
    obj = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_3d_numeral(name, txt, loc, size, mat, parent=None):
    fd = bpy.data.curves.new(name=name + "_Font", type="FONT")
    fd.body = txt
    fd.size = size
    fd.extrude = 0.030
    fd.bevel_depth = 0.005
    fd.bevel_resolution = 2
    fd.align_x = "LEFT"
    fd.align_y = "CENTER"
    for fp in [
        "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf",
        "/System/Library/Fonts/HelveticaNeue.ttc",
    ]:
        if os.path.exists(fp):
            try:
                fd.font = bpy.data.fonts.load(fp)
                break
            except Exception:
                pass
    obj = bpy.data.objects.new(name, fd)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (math.radians(90), 0, 0)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_area_light(name, loc, rot_deg, energy, sx, sy, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return lo


def main():
    data = load_ind_data()
    bars = data["bars"]
    sc = init_cycles(samples=64)

    mats = {
        "floor": make_floor_mat(),
        "plinth": make_pbr("Plinth", (0.030, 0.034, 0.044), metallic=0.82, roughness=0.22, coat=0.35),
        "gold_trim": make_pbr("GoldTrim", (0.94, 0.76, 0.34), metallic=0.96, roughness=0.14, emit_color=(0.98, 0.78, 0.32), emit_str=0.18),
        # EP03 Signature Deep Brushed-Ruby Candlesticks (dimmed early -> rich crimson -> glowing ruby hero rightmost!)
        "candle_dim": make_pbr("CandleDim", (0.28, 0.03, 0.06), metallic=0.58, roughness=0.38, coat=0.15),
        "candle_red": make_pbr("CandleRed", (0.76, 0.06, 0.11), metallic=0.62, roughness=0.24, coat=0.55, emit_color=(0.88, 0.08, 0.14), emit_str=0.12),
        "candle_hot": make_pbr("CandleHot", (0.94, 0.10, 0.18), metallic=0.48, roughness=0.20, coat=0.75, emit_color=(0.98, 0.12, 0.20), emit_str=0.45),
        "cap_silver": make_pbr("CapSilver", (0.76, 0.80, 0.88), metallic=0.92, roughness=0.16),
        "wick_gold":  make_pbr("WickGold",  (0.95, 0.78, 0.36), metallic=0.95, roughness=0.14, emit_color=(1.00, 0.82, 0.38), emit_str=0.25),

        # Floating KDJ 3D Pipes — Exact EP03 luxury specular metallic pipes (NO flat neon!)
        "k_white":  make_pbr("K_White",  (0.94, 0.97, 1.00), metallic=0.84, roughness=0.12, coat=0.95, emit_color=(0.86, 0.94, 1.00), emit_str=0.16),
        "d_gold":   make_pbr("D_Gold",   (0.98, 0.76, 0.24), metallic=0.92, roughness=0.15, coat=0.80, emit_color=(1.00, 0.76, 0.22), emit_str=0.12),
        "j_purple": make_pbr("J_Purple", (0.84, 0.24, 1.00), metallic=0.72, roughness=0.14, coat=0.98, emit_color=(0.88, 0.26, 1.00), emit_str=0.32),

        # Floating minimalist metallic rails (NO solid backboard!)
        "rail_100": make_pbr("Rail100", (0.94, 0.20, 0.22), metallic=0.80, roughness=0.18, emit_color=(0.98, 0.22, 0.24), emit_str=0.30),
        "rail_80":  make_pbr("Rail80",  (0.92, 0.26, 0.26), metallic=0.75, roughness=0.20, emit_color=(0.95, 0.26, 0.26), emit_str=0.22),
        "rail_20":  make_pbr("Rail20",  (0.16, 0.86, 0.54), metallic=0.75, roughness=0.20, emit_color=(0.16, 0.88, 0.56), emit_str=0.24),
        "rail_0":   make_pbr("Rail0",   (0.34, 0.40, 0.52), metallic=0.85, roughness=0.26),
        "num_red":  make_pbr("NumRed",  (1.00, 0.36, 0.34), metallic=0.72, roughness=0.18, emit_color=(1.00, 0.36, 0.32), emit_str=0.45),
        "num_grn":  make_pbr("NumGrn",  (0.24, 0.94, 0.62), metallic=0.72, roughness=0.18, emit_color=(0.24, 0.94, 0.62), emit_str=0.40),
        "num_slv":  make_pbr("NumSlv",  (0.76, 0.82, 0.90), metallic=0.82, roughness=0.20, emit_color=(0.70, 0.78, 0.88), emit_str=0.25),
        "ring_j":   make_pbr("RingJ",   (0.96, 0.56, 1.00), metallic=0.85, roughness=0.12, emit_color=(0.95, 0.45, 1.00), emit_str=1.10),
    }

    # Seamless glossy dark obsidian floor (EXACT EP03 studio feel!)
    bpy.ops.mesh.primitive_plane_add(size=120.0, location=(0, 0, 0))
    fl = bpy.context.active_object
    fl.name = "StudioFloor"
    fl.data.materials.append(mats["floor"])

    root = bpy.data.objects.new("KDJ_V9_Hero", None)
    bpy.context.collection.objects.link(root)

    # 1. EP03 Signature Ultra-Thin Obsidian Plinth + Gold Front Pinstripe (NO BACKBOARD! NO WALLS!)
    add_box("Plinth", (10.0, 1.95, 0.22), (0.05, 0.0, 0.11), mats["plinth"], root, bevel=0.025)
    add_box("PlinthGoldEdge", (10.02, 0.032, 0.026), (0.05, -0.97, 0.19), mats["gold_trim"], root, bevel=0.004)

    # 2. LOWER HERO (z: 0.68..3.15): Floating 3D Software KDJ Sub-Chart (White K / Gold D / Purple J + 0/20/80/100!)
    x_min, x_max = -4.25, 3.45
    def kdj_z(v):
        return 0.72 + (v / 100.0) * 2.25  # 0->0.72, 20->1.17, 80->2.52, 100->2.97, 125->3.53

    # Crisp floating metallic rails (NO box behind them — floating pure in dark studio!)
    add_box("Rail100", (8.05, 0.12, 0.055), (-0.32, 0.30, kdj_z(100)), mats["rail_100"], root, bevel=0.008)
    add_box("Rail0",   (8.00, 0.06, 0.022), (-0.32, 0.34, kdj_z(0)),   mats["rail_0"],   root, bevel=0.003)
    for di in range(18):
        cx = -4.25 + ((di + 0.5) / 18.0) * 7.85
        dlen = (7.85 / 18.0) * 0.54
        add_box(f"D80_{di}", (dlen, 0.07, 0.028), (cx, 0.32, kdj_z(80)), mats["rail_80"], root, bevel=0.004)
        add_box(f"D20_{di}", (dlen, 0.07, 0.028), (cx, 0.32, kdj_z(20)), mats["rail_20"], root, bevel=0.004)

    # Crisp 3D Extruded Scale Numerals on Right (100 / 80 / 20 / 0 — 100% INSIDE SAFE FRAME!)
    nx = 3.86
    add_3d_numeral("N100", "100", (nx, 0.25, kdj_z(100)), 0.36, mats["num_red"], root)
    add_3d_numeral("N80",  "80",  (nx, 0.25, kdj_z(80)),  0.34, mats["num_red"], root)
    add_3d_numeral("N20",  "20",  (nx, 0.25, kdj_z(20)),  0.34, mats["num_grn"], root)
    add_3d_numeral("N0",   "0",   (nx, 0.25, kdj_z(0)),   0.32, mats["num_slv"], root)

    # Three Thick Sculpted 3D Metallic K / D / J Pipes (Days 14..30 -> sweeping cleanly up & flattening at 100!)
    dense = bars[13:30]
    def x_dense(i):
        return x_min + (i / (len(dense) - 1)) * (x_max - x_min)

    pts_d = [(x_dense(i),  0.14, kdj_z(b["d"])) for i, b in enumerate(dense)]
    pts_k = [(x_dense(i), -0.08, kdj_z(b["k"])) for i, b in enumerate(dense)]
    pts_j = [(x_dense(i), -0.32, kdj_z(b["j"])) for i, b in enumerate(dense)]

    add_3d_curve("Curve_D", pts_d, 0.095, mats["d_gold"],   root)
    add_3d_curve("Curve_K", pts_k, 0.102, mats["k_white"],  root)
    add_3d_curve("Curve_J", pts_j, 0.088, mats["j_purple"], root)

    # Machined glowing ring right on J=125 peak above 100 ceiling!
    add_torus("JPeakRing", 0.22, 0.034, (x_dense(4), -0.32, kdj_z(dense[4]["j"])), mats["ring_j"], root)

    # 3. UPPER HERO (z: 3.95..6.35): 8 CHUNKY EP03-STYLE 3D BRUSHED-RUBY CANDLESTICKS CLIMBING +36%!
    # Floating cleanly above the KDJ curves with crisp silver top caps & gold wicks — EXACT EP03 hardware feel!
    cover_days = [16, 18, 20, 21, 23, 25, 28, 30]
    sub8 = [next(b for b in bars if b["day"] == d) for d in cover_days]
    p_min, p_max = 40.0, 67.5
    def price_z(p):
        return 4.10 + ((p - p_min) / (p_max - p_min)) * 2.05

    for i, b in enumerate(sub8):
        cx = x_min + 0.15 + (i / 7.0) * (x_max - x_min - 0.15)
        zt = price_z(b["c"])
        bh = 0.56 + i * 0.075
        zc = zt - bh * 0.5
        bm = mats["candle_hot"] if i == 7 else (mats["candle_red"] if i >= 3 else mats["candle_dim"])
        bw = 0.56
        # Sculptural beveled brushed-ruby body + EP03 silver cap + gold top/bottom wicks!
        add_box(f"CBody_{i}", (bw, bw, bh), (cx, -0.05, zc), bm, root, bevel=0.025)
        add_box(f"CCap_{i}",  (bw + 0.015, bw + 0.015, 0.042), (cx, -0.05, zt + 0.015), mats["cap_silver"], root, bevel=0.008)
        add_cyl(f"CWickT_{i}", 0.032, 0.28, (cx, -0.05, zt + 0.16), mats["wick_gold"], root, verts=20)
        add_cyl(f"CWickB_{i}", 0.026, 0.22, (cx, -0.05, zt - bh - 0.10), mats["wick_gold"], root, verts=20)

    # 4. EP03 EXACT STUDIO LIGHTING (creates that iconic cool silver-blue floor glow + warm crimson reflection!)
    # Top-front specular strip (gives crisp metallic streak across all 3 K/D/J pipes & candle caps!)
    add_area_light("TopStrip",  (0.5, -6.5, 9.8),  (32, 0, 5),    1100, 10.5, 1.8, (1.0, 0.96, 0.90))
    # Right warm key softbox (lights up the hero rightmost red candle & champagne D-pipe!)
    add_area_light("KeyRight",  (8.5, -7.2, 5.2),  (58, 0, 46),   920,  5.2,  2.6, (1.0, 0.86, 0.72))
    # Left cool blue-white studio softbox placed low-side so it lights the glossy floor pool without washing out left candles!
    add_area_light("CoolPool",  (-9.6, -2.5, 3.8), (68, 0, -76),  620,  6.5,  2.6, (0.62, 0.80, 1.0))
    # Back cool rim light (separates dark brushed metal edges cleanly from pure black void!)
    add_area_light("RimBack",   (-4.5, 6.2, 6.0),  (66, 0, -148), 750,  9.0,  1.8, (0.58, 0.80, 1.0))

    # 5. GENTLE NEAR-FRONTAL 3/4 CAMERA (~13° yaw — WIDE, BOLD, ZERO DISTORTION, 100% 3D!)
    cd = bpy.data.cameras.new("MainCam")
    cd.lens = 42.0
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 4.5
    cam = bpy.data.objects.new("MainCam", cd)
    bpy.context.collection.objects.link(cam)
    tgt = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(tgt)
    cam.location = (2.8, -14.8, 3.85)
    tgt.location = (0.15, 0.0, 4.65)  # Leaves upper 38% open pure black for 3-line bold cover title!
    tr = cam.constraints.new("TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    cd.dof.focus_object = tgt
    sc.camera = cam

    sc.render.filepath = OUT_PNG
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED -> {OUT_PNG}")


if __name__ == "__main__":
    main()
