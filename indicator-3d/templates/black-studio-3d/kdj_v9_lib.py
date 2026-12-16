"""
blender/kdj_v9_lib.py — Shared Frameless Black-Studio True 3D Library for EP04 · KDJ (v9)
=========================================================================================
100% matches the user-approved v9 Cover (EP03 frameless black-studio PBR hardware DNA +
v8 near-frontal full-width clarity):
  - ZERO backboard, ZERO display cabinet, ZERO pressure gauge.
  - Ultra-thin matte-obsidian plinth + brushed gold pinstripe + glossy dark studio floor.
  - Sculpted EP03-style brushed-ruby & emerald candlesticks with silver top caps & gold wicks.
  - Thick sculpted 3D metallic K (Silver-White), D (Champagne Gold), J (Orchid Purple) curves
    with smooth real-time bevel_factor_end growth animation.
  - Floating 0 / 20 / 50 / 80 / 100 metallic rails + 3D extruded scale numerals.
"""
import json
import math
import os
import re

import bpy

PROJ = "/Users/leo/.gemini/antigravity/scratch/ai-indicator-kdj-ep04-v2"
DATA_JS = os.path.join(PROJ, "assets", "ind_data.js")
TIMELINE_JSON = os.path.join(PROJ, "assets", "audio", "timeline.json")
VIDEO_DIR = os.path.join(PROJ, "assets", "video")


def load_ind_data():
    with open(DATA_JS, "r", encoding="utf-8") as f:
        raw = f.read()
    m = re.search(r"window\.__IND_DATA\s*=\s*(\{.*\})\s*;", raw, re.S)
    return json.loads(m.group(1))


def load_timeline():
    with open(TIMELINE_JSON, "r", encoding="utf-8") as f:
        return json.load(f)


def init_eevee_v9(frames, fps=24, samples=8):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = samples
    sc.eevee.use_raytracing = True
    sc.eevee.use_shadows = True
    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1440
    sc.render.resolution_percentage = 100
    sc.render.fps = fps
    sc.frame_start = 1
    sc.frame_end = frames
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - High Contrast"
    except Exception:
        sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.20

    world = bpy.data.worlds.new("PureBlackStudioV9")
    sc.world = world
    world.use_nodes = True
    wn = world.node_tree.nodes
    wl = world.node_tree.links
    wn.clear()
    bg = wn.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.002, 0.003, 0.006, 1.0)
    bg.inputs["Strength"].default_value = 0.20
    wo = wn.new("ShaderNodeOutputWorld")
    wl.new(bg.outputs["Background"], wo.inputs["Surface"])
    return sc


def make_pbr(name, color, metallic=0.82, roughness=0.22, coat=0.0, emit_color=None, emit_str=0.0):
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
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if emit_color and emit_str > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit_color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_floor_mat():
    mat = bpy.data.materials.new("StudioFloorV9")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.18
    bsdf.inputs["Roughness"].default_value = 0.28
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.32
        bsdf.inputs["Coat Roughness"].default_value = 0.22
    # Radial black fade at horizon so zero gray horizon band ever appears
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.04, 0.04, 1.0)
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "QUADRATIC_SPHERE"
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.04
    rp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rp.color_ramp.elements[1].position = 0.80
    rp.color_ramp.elements[1].color = (0.020, 0.026, 0.038, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
    nt.links.new(gr.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_v9_materials():
    return {
        "floor": make_floor_mat(),
        "plinth": make_pbr("Plinth", (0.026, 0.030, 0.040), metallic=0.82, roughness=0.24, coat=0.30),
        "gold_trim": make_pbr("GoldTrim", (0.94, 0.76, 0.34), metallic=0.96, roughness=0.14, emit_color=(0.98, 0.78, 0.32), emit_str=0.20),
        "steel": make_pbr("Steel", (0.18, 0.21, 0.27), metallic=0.90, roughness=0.24),

        # EP03 Signature Deep Brushed-Ruby & Brushed-Emerald Candlesticks
        "candle_dim": make_pbr("CandleDim", (0.28, 0.03, 0.06), metallic=0.58, roughness=0.38, coat=0.15),
        "candle_red": make_pbr("CandleRed", (0.76, 0.06, 0.11), metallic=0.62, roughness=0.24, coat=0.55, emit_color=(0.88, 0.08, 0.14), emit_str=0.16),
        "candle_hot": make_pbr("CandleHot", (0.94, 0.10, 0.18), metallic=0.48, roughness=0.20, coat=0.75, emit_color=(0.98, 0.14, 0.22), emit_str=0.48),
        "candle_grn": make_pbr("CandleGrn", (0.07, 0.62, 0.42), metallic=0.62, roughness=0.24, coat=0.55, emit_color=(0.10, 0.72, 0.48), emit_str=0.16),
        "cap_silver": make_pbr("CapSilver", (0.76, 0.80, 0.88), metallic=0.92, roughness=0.16),
        "wick_gold":  make_pbr("WickGold",  (0.95, 0.78, 0.36), metallic=0.95, roughness=0.14, emit_color=(1.00, 0.82, 0.38), emit_str=0.26),

        # Floating KDJ 3D Pipes — Exact v9 Cover Luxury Specular Metallic Pipes
        "k_white":  make_pbr("K_White",  (0.94, 0.97, 1.00), metallic=0.80, roughness=0.14, coat=0.95, emit_color=(0.88, 0.95, 1.00), emit_str=0.26),
        "d_gold":   make_pbr("D_Gold",   (0.98, 0.76, 0.24), metallic=0.88, roughness=0.16, coat=0.80, emit_color=(1.00, 0.78, 0.24), emit_str=0.22),
        "j_purple": make_pbr("J_Purple", (0.86, 0.26, 1.00), metallic=0.68, roughness=0.14, coat=0.98, emit_color=(0.90, 0.28, 1.00), emit_str=0.40),

        # Floating minimalist metallic rails
        "rail_100": make_pbr("Rail100", (0.94, 0.20, 0.22), metallic=0.78, roughness=0.18, emit_color=(0.98, 0.22, 0.24), emit_str=0.36),
        "rail_80":  make_pbr("Rail80",  (0.92, 0.26, 0.26), metallic=0.72, roughness=0.20, emit_color=(0.95, 0.26, 0.26), emit_str=0.28),
        "rail_50":  make_pbr("Rail50",  (0.36, 0.42, 0.54), metallic=0.82, roughness=0.26, emit_color=(0.35, 0.44, 0.58), emit_str=0.12),
        "rail_20":  make_pbr("Rail20",  (0.16, 0.86, 0.54), metallic=0.72, roughness=0.20, emit_color=(0.16, 0.88, 0.56), emit_str=0.30),
        "rail_0":   make_pbr("Rail0",   (0.34, 0.40, 0.52), metallic=0.82, roughness=0.26, emit_color=(0.30, 0.36, 0.48), emit_str=0.10),

        # 3D Numerals
        "num_red":  make_pbr("NumRed",  (1.00, 0.36, 0.34), metallic=0.68, roughness=0.18, emit_color=(1.00, 0.36, 0.32), emit_str=0.55),
        "num_grn":  make_pbr("NumGrn",  (0.24, 0.94, 0.62), metallic=0.68, roughness=0.18, emit_color=(0.24, 0.94, 0.62), emit_str=0.50),
        "num_slv":  make_pbr("NumSlv",  (0.76, 0.82, 0.90), metallic=0.78, roughness=0.20, emit_color=(0.70, 0.78, 0.88), emit_str=0.32),
        "num_gold": make_pbr("NumGold", (0.98, 0.80, 0.30), metallic=0.88, roughness=0.16, emit_color=(1.00, 0.80, 0.28), emit_str=0.45),

        # Event Rings & RSV Cyan Crystal Column & MACD Finale
        "ring_j":     make_pbr("RingJ",    (0.96, 0.56, 1.00), metallic=0.80, roughness=0.12, emit_color=(0.95, 0.45, 1.00), emit_str=1.25),
        "ring_gold":  make_pbr("RingGold", (1.00, 0.82, 0.30), metallic=0.88, roughness=0.12, emit_color=(1.00, 0.82, 0.28), emit_str=1.20),
        "ring_red":   make_pbr("RingRed",  (1.00, 0.28, 0.32), metallic=0.80, roughness=0.14, emit_color=(1.00, 0.24, 0.28), emit_str=1.20),
        "ring_grn":   make_pbr("RingGrn",  (0.20, 0.96, 0.62), metallic=0.80, roughness=0.14, emit_color=(0.18, 0.96, 0.60), emit_str=1.15),
        "cyan_prism": make_pbr("CyanPrism",(0.22, 0.82, 0.98), metallic=0.62, roughness=0.16, coat=0.85, emit_color=(0.22, 0.84, 1.00), emit_str=0.42),
        "macd_gold":  make_pbr("MacdGold", (0.96, 0.76, 0.30), metallic=0.95, roughness=0.16, coat=0.60, emit_color=(0.98, 0.78, 0.30), emit_str=0.22),
        "macd_cyan":  make_pbr("MacdCyan", (0.28, 0.84, 1.00), metallic=0.72, roughness=0.16, coat=0.85, emit_color=(0.26, 0.86, 1.00), emit_str=0.36),
    }


def add_empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


def add_box(name, size, loc, mat, parent=None, bevel=0.015, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_cyl(name, r, h, loc, mat, parent=None, rot=(0, 0, 0), verts=28):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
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


def add_torus(name, major_r, minor_r, loc, mat, parent=None, rot=(math.radians(90), 0, 0)):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_r, minor_radius=minor_r,
        major_segments=48, minor_segments=16,
        location=loc, rotation=rot,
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
    cd.resolution_u = 16
    cd.bevel_depth = radius
    cd.bevel_resolution = 10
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


def add_3d_numeral(name, txt, loc, size, mat, parent=None, align_x="LEFT"):
    fd = bpy.data.curves.new(name=name + "_Font", type="FONT")
    fd.body = txt
    fd.size = size
    fd.extrude = 0.028
    fd.bevel_depth = 0.005
    fd.bevel_resolution = 2
    fd.align_x = align_x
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


def add_ep03_candle(name, cx, cy, z_bot, z_top, z_low, z_high, bw, body_mat, mats, parent):
    """Exact EP03/v9 beveled brushed-metal candlestick with silver cap + gold top/bottom wicks."""
    grp = add_empty(name, (cx, cy, z_bot), parent)
    bh = max(0.10, z_top - z_bot)
    add_box(name + "_Body", (bw, bw, bh), (0, 0, bh * 0.5), body_mat, grp, bevel=0.022)
    add_box(name + "_Cap",  (bw + 0.014, bw + 0.014, 0.038), (0, 0, bh + 0.015), mats["cap_silver"], grp, bevel=0.006)
    wt = max(0.08, z_high - z_top)
    wb = max(0.06, z_bot - z_low)
    add_cyl(name + "_WT", 0.028, wt, (0, 0, bh + wt * 0.5), mats["wick_gold"], grp, verts=16)
    add_cyl(name + "_WB", 0.024, wb, (0, 0, -wb * 0.5), mats["wick_gold"], grp, verts=16)
    return grp


def build_plinth(parent, mats, width=10.0, depth=1.95):
    add_box("Plinth", (width, depth, 0.22), (0.05, 0.0, 0.11), mats["plinth"], parent, bevel=0.024)
    add_box("PlinthGold", (width + 0.02, 0.032, 0.026), (0.05, -depth * 0.5, 0.19), mats["gold_trim"], parent, bevel=0.004)


def build_floating_kdj_rails(parent, mats, x_min=-4.25, x_max=3.45, z0=0.72, z_span=2.35, include_50=True):
    """Floating frameless 0/20/50/80/100 metallic rails + 3D extruded scale numerals (ZERO backboard!)."""
    def z_of(v):
        return z0 + (v / 100.0) * z_span

    w = (x_max - x_min) + 0.35
    xc = (x_min + x_max) * 0.5
    add_box("Rail100", (w, 0.12, 0.055), (xc, 0.30, z_of(100)), mats["rail_100"], parent, bevel=0.008)
    add_box("Rail0",   (w, 0.06, 0.022), (xc, 0.34, z_of(0)),   mats["rail_0"],   parent, bevel=0.003)
    if include_50:
        add_box("Rail50", (w, 0.05, 0.018), (xc, 0.34, z_of(50)), mats["rail_50"], parent, bevel=0.002)

    dash_n = 18
    for di in range(dash_n):
        cx = x_min + ((di + 0.5) / dash_n) * (x_max - x_min)
        dlen = ((x_max - x_min) / dash_n) * 0.54
        add_box(f"D80_{di}", (dlen, 0.07, 0.028), (cx, 0.32, z_of(80)), mats["rail_80"], parent, bevel=0.004)
        add_box(f"D20_{di}", (dlen, 0.07, 0.028), (cx, 0.32, z_of(20)), mats["rail_20"], parent, bevel=0.004)

    nx = x_max + 0.40
    add_3d_numeral("N100", "100", (nx, 0.25, z_of(100)), 0.35, mats["num_red"], parent)
    add_3d_numeral("N80",  "80",  (nx, 0.25, z_of(80)),  0.34, mats["num_red"], parent)
    if include_50:
        add_3d_numeral("N50", "50", (nx, 0.25, z_of(50)), 0.30, mats["num_slv"], parent)
    add_3d_numeral("N20",  "20",  (nx, 0.25, z_of(20)),  0.34, mats["num_grn"], parent)
    add_3d_numeral("N0",   "0",   (nx, 0.25, z_of(0)),   0.31, mats["num_slv"], parent)
    return z_of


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


def add_v9_studio_lights(ox=0.0):
    add_area_light(f"TopStrip_{ox}", (ox + 0.5, -6.5, 9.8),  (32, 0, 5),    980, 10.5, 1.8, (1.0, 0.96, 0.90))
    add_area_light(f"KeyRight_{ox}", (ox + 8.5, -7.2, 5.2),  (58, 0, 46),   840,  5.2, 2.6, (1.0, 0.86, 0.72))
    add_area_light(f"CoolPool_{ox}", (ox - 9.6, -2.5, 3.8),  (68, 0, -76),  580,  6.5, 2.6, (0.62, 0.80, 1.0))
    add_area_light(f"RimBack_{ox}",  (ox - 4.5,  6.2, 6.0),  (66, 0, -148), 680,  9.0, 1.8, (0.58, 0.80, 1.0))


def setup_floor_and_camera(sc, lens=42.0, fstop=4.5):
    bpy.ops.mesh.primitive_plane_add(size=120.0, location=(0, 0, 0))
    fl = bpy.context.active_object
    fl.name = "StudioFloor"
    fl.data.materials.append(bpy.data.materials["StudioFloorV9"])

    cd = bpy.data.cameras.new("MainCam")
    cd.lens = lens
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new("MainCam", cd)
    bpy.context.collection.objects.link(cam)
    tgt = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(tgt)
    tr = cam.constraints.new("TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    cd.dof.focus_object = tgt
    sc.camera = cam
    return cam, tgt


def key_loc(obj, frame, loc, interp="BEZIER"):
    obj.location = loc
    obj.keyframe_insert(data_path="location", frame=frame)
    _set_last_interp(obj.animation_data, "location", interp)


def key_scale(obj, frame, sc_xyz, interp="BEZIER"):
    obj.scale = sc_xyz
    obj.keyframe_insert(data_path="scale", frame=frame)
    _set_last_interp(obj.animation_data, "scale", interp)


def key_curve_reveal(curve_obj, f_start, f_end, v_start=0.0, v_end=1.0):
    cd = curve_obj.data
    cd.bevel_factor_mapping_start = "SPLINE"
    cd.bevel_factor_mapping_end = "SPLINE"
    cd.bevel_factor_start = 0.0
    cd.bevel_factor_end = v_start
    cd.keyframe_insert(data_path="bevel_factor_end", frame=f_start)
    cd.bevel_factor_end = v_end
    cd.keyframe_insert(data_path="bevel_factor_end", frame=f_end)


def _set_last_interp(anim_data, data_path, interp):
    if not anim_data or not anim_data.action:
        return
    for fc in anim_data.action.fcurves:
        if fc.data_path == data_path and fc.keyframe_points:
            fc.keyframe_points[-1].interpolation = interp


def render_mp4(sc, out_name):
    os.makedirs(VIDEO_DIR, exist_ok=True)
    out_path = os.path.join(VIDEO_DIR, out_name)
    sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "MPEG4"
    sc.render.ffmpeg.codec = "H264"
    sc.render.ffmpeg.constant_rate_factor = "HIGH"
    sc.render.ffmpeg.ffmpeg_preset = "GOOD"
    sc.render.filepath = out_path
    bpy.ops.render.render(animation=True)
    print(f"RENDERED VIDEO -> {out_path}")
