"""
blender_studio_lib.py — Shared Blender 4.5+ Black-Studio Strip-HDRI + Orthographic PBR + Precision CNC Library.

Battle-tested rules baked into every helper:
  1. BlackStudioHDRI world: camera sees pure #000000 black; metallic reflections catch warm-gold & cool-cyan studio strips.
  2. make_floor_pbr(): UV radial falloff mixes specular floor to pure #000000 black -> ZERO horizon seam!
  3. add_crisp_cyl() / add_hollow_ring(): always applies EDGE_SPLIT (32 deg) + BEVEL -> ZERO puffy smooth-shaded cylinder caps!
  4. build_cnc_spoked_gear() + assert_gear_clearance(): skeletonized spoked CNC gears with mathematically verified non-overlap!
  5. teal_fine hairline waveguide shader (emit <= 1.2) -> ZERO blown-out white neon torus!
"""
import bpy
import math
import os


def init_studio_scene(frames, fps=24, width=1920, height=1440, samples=12, engine="BLENDER_EEVEE_NEXT"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = engine
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = frames

    if engine == "BLENDER_EEVEE_NEXT":
        scene.eevee.taa_render_samples = samples
        scene.eevee.use_raytracing = True
        scene.eevee.use_shadows = True
    elif engine == "CYCLES":
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.18

    # Black-Studio Photography Strip-HDRI World
    world = bpy.data.worlds.new("BlackStudioHDRI")
    scene.world = world
    world.use_nodes = True
    wn = world.node_tree.nodes
    wl = world.node_tree.links
    wn.clear()

    tc = wn.new("ShaderNodeTexCoord")
    sep = wn.new("ShaderNodeSeparateXYZ")
    wl.new(tc.outputs["Generated"], sep.inputs["Vector"])

    m_top = wn.new("ShaderNodeMapRange")
    m_top.inputs["From Min"].default_value = 0.72
    m_top.inputs["From Max"].default_value = 0.90
    m_top.clamp = True
    wl.new(sep.outputs["Z"], m_top.inputs["Value"])

    m_warm = wn.new("ShaderNodeMapRange")
    m_warm.inputs["From Min"].default_value = 0.55
    m_warm.inputs["From Max"].default_value = 0.85
    m_warm.clamp = True
    wl.new(sep.outputs["X"], m_warm.inputs["Value"])

    m_cool = wn.new("ShaderNodeMapRange")
    m_cool.inputs["From Min"].default_value = -0.88
    m_cool.inputs["From Max"].default_value = -0.58
    m_cool.inputs["To Min"].default_value = 1.0
    m_cool.inputs["To Max"].default_value = 0.0
    m_cool.clamp = True
    wl.new(sep.outputs["X"], m_cool.inputs["Value"])

    c_base = wn.new("ShaderNodeMix")
    c_base.data_type = "RGBA"
    c_base.inputs["A"].default_value = (0.012, 0.015, 0.020, 1.0)
    c_base.inputs["B"].default_value = (2.1, 2.05, 1.98, 1.0)
    wl.new(m_top.outputs["Result"], c_base.inputs["Factor"])

    c_warm = wn.new("ShaderNodeMix")
    c_warm.data_type = "RGBA"
    c_warm.blend_type = "ADD"
    c_warm.inputs["B"].default_value = (1.9, 1.35, 0.72, 1.0)
    wl.new(m_warm.outputs["Result"], c_warm.inputs["Factor"])
    wl.new(c_base.outputs["Result"], c_warm.inputs["A"])

    c_cool = wn.new("ShaderNodeMix")
    c_cool.data_type = "RGBA"
    c_cool.blend_type = "ADD"
    c_cool.inputs["B"].default_value = (0.45, 0.95, 1.35, 1.0)
    wl.new(m_cool.outputs["Result"], c_cool.inputs["Factor"])
    wl.new(c_warm.outputs["Result"], c_cool.inputs["A"])

    bg_refl = wn.new("ShaderNodeBackground")
    bg_refl.inputs["Strength"].default_value = 0.55
    wl.new(c_cool.outputs["Result"], bg_refl.inputs["Color"])

    bg_cam = wn.new("ShaderNodeBackground")
    bg_cam.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    bg_cam.inputs["Strength"].default_value = 0.0

    lp = wn.new("ShaderNodeLightPath")
    mix_sh = wn.new("ShaderNodeMixShader")
    wl.new(lp.outputs["Is Camera Ray"], mix_sh.inputs["Fac"])
    wl.new(bg_refl.outputs["Background"], mix_sh.inputs[1])
    wl.new(bg_cam.outputs["Background"], mix_sh.inputs[2])
    w_out = wn.new("ShaderNodeOutputWorld")
    wl.new(mix_sh.outputs["Shader"], w_out.inputs["Surface"])

    # Restrained optical Fog-Glow compositor
    scene.use_nodes = True
    cn = scene.node_tree.nodes
    cl = scene.node_tree.links
    cn.clear()
    c_rl = cn.new("CompositorNodeRLayers")
    c_gl = cn.new("CompositorNodeGlare")
    c_gl.glare_type = "FOG_GLOW"
    c_gl.quality = "HIGH"
    c_gl.threshold = 1.25
    c_gl.size = 7
    c_gl.mix = -0.35
    c_out = cn.new("CompositorNodeComposite")
    cl.new(c_rl.outputs["Image"], c_gl.inputs["Image"])
    cl.new(c_gl.outputs["Image"], c_out.inputs["Image"])
    return scene


def make_textured_pbr(
    name,
    img_path,
    metallic=0.65,
    rough_lo=0.14,
    rough_hi=0.48,
    bump_str=0.40,
    coat=0.25,
    emit_str=0.0,
    tint=None,
    uv_scale=(1.0, 1.0),
):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    links.new(bsdf.outputs[0], out.inputs[0])

    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    links.new(tc.outputs["UV"], mp.inputs["Vector"])

    img = nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(img_path, check_existing=True)
    links.new(mp.outputs["Vector"], img.inputs["Vector"])

    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
    ao.inputs["Distance"].default_value = 0.08
    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.55
    links.new(img.outputs["Color"], mix_ao.inputs["A"])
    links.new(ao.outputs["AO"], mix_ao.inputs["B"])

    color_out = mix_ao.outputs["Result"]
    if tint is not None:
        mt = nodes.new("ShaderNodeMix")
        mt.data_type = "RGBA"
        mt.blend_type = "MULTIPLY"
        mt.inputs["Factor"].default_value = 0.35
        mt.inputs["B"].default_value = (*tint, 1.0)
        links.new(color_out, mt.inputs["A"])
        color_out = mt.outputs["Result"]
    links.new(color_out, bsdf.inputs["Base Color"])

    bw = nodes.new("ShaderNodeRGBToBW")
    links.new(img.outputs["Color"], bw.inputs["Color"])
    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.05
    mr.inputs["From Max"].default_value = 0.90
    mr.inputs["To Min"].default_value = rough_hi
    mr.inputs["To Max"].default_value = rough_lo
    links.new(bw.outputs["Val"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.008
    links.new(bw.outputs["Val"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emit_str > 0:
        links.new(img.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return mat


def make_metal_pbr(
    name,
    color,
    metallic=0.92,
    rough=0.28,
    grain_scale=60.0,
    brush_stretch=1.0,
    bump_str=0.07,
    coat=0.15,
    emit=None,
    emit_str=0.0,
):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    links.new(bsdf.outputs[0], out.inputs[0])

    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
    ao.inputs["Distance"].default_value = 0.12
    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.58
    mix_ao.inputs["A"].default_value = (*color, 1.0)
    links.new(ao.outputs["AO"], mix_ao.inputs["B"])
    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (grain_scale, grain_scale * brush_stretch, grain_scale)
    links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.0
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.65
    links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.06, rough - 0.08)
    mr.inputs["To Max"].default_value = min(0.85, rough + 0.10)
    links.new(ns.outputs["Fac"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.003
    links.new(ns.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emit is not None and emit_str > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return mat


def make_floor_pbr():
    """Obsidian studio floor fading seamlessly to pure #000000 beyond UV radius (ZERO horizon seam!)."""
    mat = bpy.data.materials.new("FloorObsidian")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.002, 0.003, 0.004, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.12
    bsdf.inputs["Roughness"].default_value = 0.34

    tc = nodes.new("ShaderNodeTexCoord")
    sub = nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    links.new(tc.outputs["UV"], sub.inputs[0])
    vm = nodes.new("ShaderNodeVectorMath")
    vm.operation = "LENGTH"
    links.new(sub.outputs["Vector"], vm.inputs[0])
    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.24
    mr.inputs["From Max"].default_value = 0.46
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    mr.clamp = True
    links.new(vm.outputs["Value"], mr.inputs["Value"])
    if "Specular IOR Level" in bsdf.inputs:
        links.new(mr.outputs["Result"], bsdf.inputs["Specular IOR Level"])

    blk = nodes.new("ShaderNodeBsdfDiffuse")
    blk.inputs["Color"].default_value = (0, 0, 0, 1)
    mx = nodes.new("ShaderNodeMixShader")
    links.new(mr.outputs["Result"], mx.inputs["Fac"])
    links.new(blk.outputs[0], mx.inputs[1])
    links.new(bsdf.outputs[0], mx.inputs[2])
    links.new(mx.outputs[0], out.inputs[0])
    return mat


def build_materials(tex_dir=None):
    """Build standard industrial PBR shaders + optionally bind any 90-degree ortho textures found in tex_dir."""
    mats = {
        "floor":     make_floor_pbr(),
        "chassis":   make_metal_pbr("ChassisAnod",   (0.024, 0.027, 0.034), metallic=0.84, rough=0.40, grain_scale=90.0, brush_stretch=4.0, bump_str=0.07, coat=0.08),
        "wall":      make_metal_pbr("ArmorWall",     (0.045, 0.052, 0.065), metallic=0.88, rough=0.34, grain_scale=50.0, brush_stretch=3.0, bump_str=0.08, coat=0.12),
        "rail":      make_metal_pbr("RailBrushed",   (0.36, 0.40, 0.46),    metallic=0.95, rough=0.22, grain_scale=120.0, brush_stretch=8.0, bump_str=0.06),
        "gold":      make_metal_pbr("ChampagneGold", (0.82, 0.60, 0.24),    metallic=0.96, rough=0.20, grain_scale=140.0, brush_stretch=6.0, bump_str=0.05, coat=0.25),
        "gold_glw":  make_metal_pbr("GoldPinGlow",   (0.96, 0.74, 0.26),    metallic=0.92, rough=0.18, emit=(1.0, 0.72, 0.22), emit_str=1.5),
        "copper":    make_metal_pbr("CncCopper",     (0.84, 0.41, 0.24),    metallic=0.96, rough=0.20, grain_scale=130.0, brush_stretch=5.0, bump_str=0.06, coat=0.22),
        "brass":     make_metal_pbr("MachinedBrass", (0.84, 0.64, 0.24),    metallic=0.96, rough=0.18, grain_scale=160.0, brush_stretch=6.0, bump_str=0.05),
        "bronze":    make_metal_pbr("DarkBronze",    (0.42, 0.28, 0.16),    metallic=0.92, rough=0.30, grain_scale=95.0, brush_stretch=4.0, bump_str=0.08),
        "titanium":  make_metal_pbr("BrushedTi",     (0.56, 0.58, 0.62),    metallic=0.95, rough=0.22, grain_scale=180.0, brush_stretch=12.0, bump_str=0.08, coat=0.20),
        "rubber":    make_metal_pbr("SealRubber",    (0.02, 0.22, 0.24),    metallic=0.05, rough=0.45, grain_scale=40.0, bump_str=0.03),
        "interp":    make_metal_pbr("Interposer",    (0.016, 0.022, 0.030), metallic=0.84, rough=0.20, grain_scale=80.0, bump_str=0.04),
        "hbm":       make_metal_pbr("DieHBM",        (0.05, 0.18, 0.64),    metallic=0.80, rough=0.16, grain_scale=120.0, bump_str=0.04, coat=0.65, emit=(0.06, 0.30, 0.85), emit_str=0.28),
        "teal_fine": make_metal_pbr("TealWaveguide", (0.04, 0.72, 0.68),    metallic=0.25, rough=0.18, emit=(0.04, 0.82, 0.78), emit_str=1.15),
        "cyan_glw":  make_metal_pbr("CyanFluid",     (0.10, 0.72, 1.00),    metallic=0.10, rough=0.12, emit=(0.10, 0.78, 1.00), emit_str=1.55),
        "amber_spk": make_metal_pbr("AmberSpark",    (1.00, 0.55, 0.12),    metallic=0.15, rough=0.18, emit=(1.00, 0.48, 0.08), emit_str=3.0),
        "purp_glw":  make_metal_pbr("UnifiedMem",    (0.62, 0.42, 1.00),    metallic=0.25, rough=0.16, emit=(0.64, 0.44, 1.00), emit_str=1.40),
    }
    if tex_dir and os.path.isdir(tex_dir):
        specs = [
            ("pcb",      "tex_pcb.jpg",         dict(metallic=0.42, rough_lo=0.14, rough_hi=0.52, bump_str=0.45, coat=0.35, uv_scale=(1.6, 1.6))),
            ("pcb_sub",  "tex_pcb.jpg",         dict(metallic=0.38, rough_lo=0.16, rough_hi=0.50, bump_str=0.40, coat=0.35, uv_scale=(1.2, 1.2))),
            ("die_comp", "tex_compute_die.jpg", dict(metallic=0.90, rough_lo=0.12, rough_hi=0.34, bump_str=0.45, coat=0.50, emit_str=0.22, tint=(1.0, 0.86, 0.55))),
            ("die_io",   "tex_io_die.jpg",      dict(metallic=0.86, rough_lo=0.14, rough_hi=0.38, bump_str=0.48, coat=0.45, emit_str=0.28)),
            ("cp_top",   "tex_coldplate.jpg",   dict(metallic=0.88, rough_lo=0.10, rough_hi=0.32, bump_str=0.55, coat=0.65, emit_str=0.36)),
            ("rc_front", "tex_rack_compute.jpg",dict(metallic=0.86, rough_lo=0.18, rough_hi=0.46, bump_str=0.60, coat=0.18, emit_str=0.16)),
            ("rs_front", "tex_rack_switch.jpg", dict(metallic=0.84, rough_lo=0.16, rough_hi=0.44, bump_str=0.60, coat=0.20, emit_str=0.48)),
        ]
        for key, fn, kw in specs:
            p = os.path.join(tex_dir, fn)
            if os.path.isfile(p):
                mats[key] = make_textured_pbr(f"Tex_{key}", p, **kw)
    return mats


def add_box(name, size, loc, mat, parent=None, bevel=0.004, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_plane(name, w, h, loc, mat, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (w, h, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_crisp_cyl(name, r, depth, loc, mat, parent=None, rot=(0, 0, 0), verts=64):
    """Machined cylinder with EdgeSplit (32 deg) + Bevel -> razor-flat caps, ZERO puffy dome shading!"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.shade_smooth()
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.split_angle = math.radians(32)
    bv = obj.modifiers.new("Bevel", "BEVEL")
    bv.width = min(0.004, depth * 0.12)
    bv.segments = 2
    bv.limit_method = "ANGLE"
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


# Alias so legacy callers automatically get razor-flat machined caps!
add_cyl = add_crisp_cyl


def add_hollow_ring(name, r_outer, r_inner, depth, loc, mat, parent=None, segs=64):
    """True hollow CNC-machined flat-capped metal ring with EdgeSplit + Bevel."""
    me = bpy.data.meshes.new(name)
    verts = []
    faces = []
    hz = depth * 0.5
    for i in range(segs):
        a = (i / segs) * 2 * math.pi
        ca, sa = math.cos(a), math.sin(a)
        verts.append((ca * r_outer, sa * r_outer, -hz))
        verts.append((ca * r_outer, sa * r_outer, hz))
        verts.append((ca * r_inner, sa * r_inner, hz))
        verts.append((ca * r_inner, sa * r_inner, -hz))
    for i in range(segs):
        j = (i + 1) % segs
        b0, b1 = i * 4, j * 4
        faces.append((b0 + 0, b1 + 0, b1 + 1, b0 + 1))
        faces.append((b0 + 1, b1 + 1, b1 + 2, b0 + 2))
        faces.append((b0 + 2, b1 + 2, b1 + 3, b0 + 3))
        faces.append((b0 + 3, b1 + 3, b1 + 0, b0 + 0))
    me.from_pydata(verts, [], faces)
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_smooth()
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.split_angle = math.radians(32)
    bv = obj.modifiers.new("Bevel", "BEVEL")
    bv.width = min(0.0035, depth * 0.10)
    bv.segments = 2
    bv.limit_method = "ANGLE"
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def build_cnc_spoked_gear(name, teeth, r_outer, thickness, loc, mat_main, mat_accent, parent=None):
    """Horological / CNC skeletonized spoked gear with hollow rim, 6 radial spokes, hex hub bolts & beveled teeth."""
    g = add_empty(name, loc, parent)
    r_rim_in = r_outer * 0.72
    r_hub = r_outer * 0.28
    add_hollow_ring(f"{name}_Rim", r_outer * 0.90, r_rim_in, thickness, (0, 0, 0), mat_main, g, segs=64)
    add_hollow_ring(f"{name}_Track", r_outer * 0.84, r_outer * 0.78, thickness * 1.06, (0, 0, 0), mat_accent, g, segs=64)
    for si in range(6):
        ang = (si / 6) * 2 * math.pi
        sp_len = (r_rim_in - r_hub) + 0.03
        sp_mid = (r_rim_in + r_hub) * 0.5
        add_box(
            f"{name}_Spk{si}",
            (sp_len, r_outer * 0.11, thickness * 0.72),
            (math.cos(ang) * sp_mid, math.sin(ang) * sp_mid, 0),
            mat_main,
            g,
            bevel=0.003,
            rot=(0, 0, ang),
        )
    add_hollow_ring(f"{name}_Hub", r_hub, r_hub * 0.42, thickness * 1.32, (0, 0, 0), mat_main, g, segs=48)
    add_hollow_ring(f"{name}_Bear", r_hub * 0.52, r_hub * 0.36, thickness * 1.48, (0, 0, 0), mat_accent, g, segs=36)
    for bi in range(6):
        ang = (bi / 6) * 2 * math.pi + math.pi / 6
        add_crisp_cyl(
            f"{name}_Bolt{bi}",
            r_outer * 0.028,
            thickness * 1.42,
            (math.cos(ang) * r_hub * 0.74, math.sin(ang) * r_hub * 0.74, 0),
            mat_accent,
            g,
            verts=6,
        )
    circ = 2 * math.pi * (r_outer * 0.90)
    tw = (circ / teeth) * 0.44
    th = r_outer * 0.115
    for ti in range(teeth):
        ang = (ti / teeth) * 2 * math.pi
        tx, ty = math.cos(ang) * (r_outer * 0.93), math.sin(ang) * (r_outer * 0.93)
        add_box(f"{name}_T{ti}", (th, tw, thickness * 0.88), (tx, ty, 0), mat_main, g, bevel=0.0025, rot=(0, 0, ang))
    return g


def assert_gear_clearance(gears, min_ratio=0.945):
    """Verify pairwise gear center distances >= min_ratio * (r_i + r_j) to prevent rim-to-rim clipping.
    gears: list of (name, x, y, r_outer)
    """
    for i in range(len(gears)):
        n1, x1, y1, r1 = gears[i]
        for j in range(i + 1, len(gears)):
            n2, x2, y2, r2 = gears[j]
            dist = math.hypot(x2 - x1, y2 - y1)
            min_d = min_ratio * (r1 + r2)
            if dist < min_d:
                raise ValueError(
                    f"Gear rim collision: {n1} & {n2} center dist {dist:.3f} < {min_d:.3f} (r1+r2={r1+r2:.3f})"
                )


def add_empty(name, loc=(0, 0, 0), parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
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
    lo = bpy.data.objects.new(name=name, object_data=ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return lo


def setup_camera(lens=50.0, dof_fstop=4.5):
    cd = bpy.data.cameras.new("CinemaCam")
    cd.lens = lens
    co = bpy.data.objects.new("CinemaCam", cd)
    bpy.context.scene.collection.objects.link(co)
    bpy.context.scene.camera = co
    tgt = add_empty("CamTarget", (0, 0, 0))
    trk = co.constraints.new("TRACK_TO")
    trk.target = tgt
    trk.track_axis = "TRACK_NEGATIVE_Z"
    trk.up_axis = "UP_Y"
    if dof_fstop > 0:
        cd.dof.use_dof = True
        cd.dof.focus_object = tgt
        cd.dof.aperture_fstop = dof_fstop
    return co, tgt


def key_loc(obj, frame, loc, interp="BEZIER"):
    obj.location = loc
    obj.keyframe_insert(data_path="location", frame=frame)
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                if kp.co[0] == frame:
                    kp.interpolation = interp


def key_rot(obj, frame, rot_deg, interp="BEZIER"):
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                if kp.co[0] == frame:
                    kp.interpolation = interp


def key_scale(obj, frame, sc):
    obj.scale = sc
    obj.keyframe_insert(data_path="scale", frame=frame)


def render_clip(scene, out_dir, name, mode="video", preview_frame=None):
    os.makedirs(out_dir, exist_ok=True)
    if mode == "preview":
        scene.render.image_settings.file_format = "JPEG"
        scene.render.image_settings.quality = 92
        fr = preview_frame or (scene.frame_end // 2)
        scene.frame_set(fr)
        out_p = os.path.join(out_dir, f"preview_{name}.jpg")
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        print("PREVIEW_OK:", out_p)
        return out_p
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    out_p = os.path.join(out_dir, f"{name}.mp4")
    scene.render.filepath = out_p
    bpy.ops.render.render(animation=True)
    print("CLIP_OK:", out_p)
    return out_p
