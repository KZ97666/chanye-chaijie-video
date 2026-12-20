"""feimao_cycles_3d.py — Half-Fat-Cat Permanent Zero-Plastic Cycles Metal GPU Industrial 3D Library.

Hard-locked anti-plastic architecture (distilled from Haiguang DCU4 EP2 V2):
  1. ENGINE LOCK: Strictly CYCLES + Apple Silicon METAL GPU + OpenImageDenoise + Adaptive Sampling.
     EEVEE / use_raytracing=False is physically absent from this library.
  2. PHOTOREAL SHADERS: Every machined metal includes ShaderNodeBevel (real CNC edge catchlights),
     ShaderNodeAmbientOcclusion (crevice darkening), dual-scale anisotropic brushed + smudge roughness.
  3. ZERO NEON STRIPS: Glowing edge-strip shaders (teal_fine / cobalt_fine / emerald_fine / gold_fine)
     are physically removed. Only `micro_led_dot` exists for <=10mm pinpoint status LEDs.
  4. ORTHO TEXTURE / CAD REQUIREMENT: init_cycles_hardware_scene() enforces at least one real
     90-degree orthographic PBR texture in `tex_dir`
     unless `allow_external_cad=True` (when importing real .glb/.obj/.blend industrial CAD models).
  5. PURE #000000 BLACK STUDIO: Reflection-only darkroom Strip-HDRI + obsidian slate floor with tight
     radial fade to #000000 (ZERO gray floor washout / ZERO horizon line).
  6. HARD GATE-A LOCK: `render_with_gate()` defaults to `preview` (2-3 stills + automatic side-by-side
     comparison against the golden benchmark). `--mode video` refuses to run unless a version-bound review in
     `<proj>/gateA.approved` is valid AND scene passes the anti-plastic geometry/emission audit.
"""
import math
import os
import subprocess
import shutil
import sys

import bpy

BENCHMARK_DIR = os.path.join(os.path.dirname(__file__), "../benchmarks/feimao")
GUARD_SCRIPT = os.path.join(os.path.dirname(__file__), "blender_3d_guard.py")


def _mix_rgba_in(node, which):
    """Blender 4.5 ShaderNodeMix has duplicate 'A'/'B' names (Float/Vector/RGBA); pick the RGBA socket."""
    target = "A" if which == "A" else "B"
    for sock in node.inputs:
        if sock.name == target and sock.type == "RGBA":
            return sock
    return node.inputs[6 if which == "A" else 7]


def _mix_rgba_out(node):
    for sock in node.outputs:
        if sock.type == "RGBA":
            return sock
    return node.outputs[2]


def _mix_float_in(node, which):
    target = "A" if which == "A" else "B"
    for sock in node.inputs:
        if sock.name == target and sock.type == "VALUE":
            return sock
    return node.inputs[2 if which == "A" else 3]


def _mix_float_out(node):
    for sock in node.outputs:
        if sock.type == "VALUE":
            return sock
    return node.outputs[0]


def enable_cycles_metal(scene, samples=24, adaptive_threshold=0.035):
    """Hard-lock Cycles + Apple Silicon Metal GPU + OpenImageDenoise."""
    scene.render.engine = "CYCLES"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        found_gpu = False
        for d in prefs.devices:
            is_gpu = (d.type == "METAL")
            d.use = is_gpu
            if is_gpu:
                found_gpu = True
        if not found_gpu:
            raise RuntimeError("No METAL device")
        scene.cycles.device = "GPU"
    except Exception as exc:
        raise RuntimeError("Metal 不可用，停止硬件镜头渲染") from exc

    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = adaptive_threshold
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 2
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.sample_clamp_indirect = 8.0
    # Persistent BVH on Metal GPU: 2-3x faster animation rendering with zero flicker
    scene.render.use_persistent_data = True


def _setup_black_studio_world(scene, refl_strength=0.18):
    """Camera sees pure #000000; metallic reflections catch sculpted cool-cyan & warm-gold strips."""
    world = bpy.data.worlds.new("FeimaoCyclesStudioHDRI")
    scene.world = world
    world.use_nodes = True
    wn = world.node_tree.nodes
    wl = world.node_tree.links
    wn.clear()

    tc = wn.new("ShaderNodeTexCoord")
    sep = wn.new("ShaderNodeSeparateXYZ")
    wl.new(tc.outputs["Generated"], sep.inputs["Vector"])

    m_top = wn.new("ShaderNodeMapRange")
    m_top.inputs["From Min"].default_value = 0.74
    m_top.inputs["From Max"].default_value = 0.90
    m_top.clamp = True
    wl.new(sep.outputs["Z"], m_top.inputs["Value"])

    m_warm = wn.new("ShaderNodeMapRange")
    m_warm.inputs["From Min"].default_value = 0.56
    m_warm.inputs["From Max"].default_value = 0.86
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
    _mix_rgba_in(c_base, "A").default_value = (0.008, 0.010, 0.014, 1.0)
    _mix_rgba_in(c_base, "B").default_value = (2.0, 1.96, 1.90, 1.0)
    wl.new(m_top.outputs["Result"], c_base.inputs["Factor"])

    c_warm = wn.new("ShaderNodeMix")
    c_warm.data_type = "RGBA"
    c_warm.blend_type = "ADD"
    _mix_rgba_in(c_warm, "B").default_value = (1.85, 1.30, 0.68, 1.0)
    wl.new(m_warm.outputs["Result"], c_warm.inputs["Factor"])
    wl.new(_mix_rgba_out(c_base), _mix_rgba_in(c_warm, "A"))

    c_cool = wn.new("ShaderNodeMix")
    c_cool.data_type = "RGBA"
    c_cool.blend_type = "ADD"
    _mix_rgba_in(c_cool, "B").default_value = (0.42, 0.92, 1.30, 1.0)
    wl.new(m_cool.outputs["Result"], c_cool.inputs["Factor"])
    wl.new(_mix_rgba_out(c_warm), _mix_rgba_in(c_cool, "A"))

    bg_refl = wn.new("ShaderNodeBackground")
    bg_refl.inputs["Strength"].default_value = refl_strength
    wl.new(_mix_rgba_out(c_cool), bg_refl.inputs["Color"])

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


def make_photoreal_metal(
    name,
    color,
    metallic=0.92,
    rough=0.26,
    aniso=0.38,
    grain_scale=110.0,
    brush_stretch=6.0,
    bump_str=0.045,
    bevel_rad=0.0022,
    coat=0.14,
):
    """Cycles machined metal: Crevice AO + anisotropic brushed grain + handling smudge + Bevel normal."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    links.new(bsdf.outputs[0], out.inputs[0])

    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.08
    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.62
    _mix_rgba_in(mix_ao, "A").default_value = (*color, 1.0)
    links.new(ao.outputs["AO"], _mix_rgba_in(mix_ao, "B"))
    links.new(_mix_rgba_out(mix_ao), bsdf.inputs["Base Color"])

    tc = nodes.new("ShaderNodeTexCoord")

    mp_br = nodes.new("ShaderNodeMapping")
    mp_br.inputs["Scale"].default_value = (grain_scale, grain_scale * brush_stretch, grain_scale)
    links.new(tc.outputs["Object"], mp_br.inputs["Vector"])
    ns_br = nodes.new("ShaderNodeTexNoise")
    ns_br.inputs["Scale"].default_value = 1.0
    ns_br.inputs["Detail"].default_value = 8.0
    ns_br.inputs["Roughness"].default_value = 0.68
    links.new(mp_br.outputs["Vector"], ns_br.inputs["Vector"])

    ns_sm = nodes.new("ShaderNodeTexNoise")
    ns_sm.inputs["Scale"].default_value = 4.5
    ns_sm.inputs["Detail"].default_value = 5.0
    ns_sm.inputs["Roughness"].default_value = 0.55
    links.new(tc.outputs["Object"], ns_sm.inputs["Vector"])

    mix_r = nodes.new("ShaderNodeMix")
    mix_r.data_type = "FLOAT"
    mix_r.inputs["Factor"].default_value = 0.42
    links.new(ns_br.outputs["Fac"], _mix_float_in(mix_r, "A"))
    links.new(ns_sm.outputs["Fac"], _mix_float_in(mix_r, "B"))

    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.25
    mr.inputs["From Max"].default_value = 0.78
    mr.inputs["To Min"].default_value = max(0.05, rough - 0.09)
    mr.inputs["To Max"].default_value = min(0.88, rough + 0.13)
    mr.clamp = True
    links.new(_mix_float_out(mix_r), mr.inputs["Value"])
    links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bev = nodes.new("ShaderNodeBevel")
    bev.samples = 2
    bev.inputs["Radius"].default_value = bevel_rad

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.002
    links.new(ns_br.outputs["Fac"], bump.inputs["Height"])
    links.new(bev.outputs["Normal"], bump.inputs["Normal"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Metallic"].default_value = metallic
    if "Anisotropic" in bsdf.inputs:
        bsdf.inputs["Anisotropic"].default_value = aniso
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return mat


def make_micro_led_pinpoint(name, color, emit_str=2.2):
    """STRICTLY for <=10mm physical status LED pinpoints (NEVER edge strips or rings!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.05
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = emit_str
    links.new(bsdf.outputs[0], out.inputs[0])
    return mat


def make_braid_hose_mat(name="BraidedEPDM"):
    """Woven stainless-carbon flexible braided hose shader."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    links.new(bsdf.outputs[0], out.inputs[0])

    tc = nodes.new("ShaderNodeTexCoord")
    wv = nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "DIAGONAL"
    wv.inputs["Scale"].default_value = 42.0
    wv.inputs["Distortion"].default_value = 0.4
    links.new(tc.outputs["Generated"], wv.inputs["Vector"])

    mc = nodes.new("ShaderNodeMix")
    mc.data_type = "RGBA"
    _mix_rgba_in(mc, "A").default_value = (0.018, 0.020, 0.024, 1.0)
    _mix_rgba_in(mc, "B").default_value = (0.095, 0.105, 0.120, 1.0)
    links.new(wv.outputs["Fac"], mc.inputs["Factor"])
    links.new(_mix_rgba_out(mc), bsdf.inputs["Base Color"])

    bsdf.inputs["Metallic"].default_value = 0.48
    bsdf.inputs["Roughness"].default_value = 0.36
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.18

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.38
    bump.inputs["Distance"].default_value = 0.0025
    links.new(wv.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_textured_pbr_cycles(
    name,
    img_path,
    metallic=0.80,
    rough_lo=0.18,
    rough_hi=0.48,
    bump_str=0.45,
    coat=0.20,
    emit_str=0.04,
    tint=(0.62, 0.65, 0.68),
    uv_scale=(1.0, 1.0),
    bevel_rad=0.0018,
):
    """90-deg orthographic photoreal PBR surface shader with Bevel + Bump + Roughness mapping."""
    if not os.path.isfile(img_path):
        raise FileNotFoundError(f"[feimao_cycles_3d] Missing required ortho PBR texture: {img_path}")
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    links.new(bsdf.outputs[0], out.inputs[0])

    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    links.new(tc.outputs["UV"], mp.inputs["Vector"])

    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(img_path, check_existing=True)
    links.new(mp.outputs["Vector"], tex.inputs["Vector"])

    # Multiply with restrained darkroom tint + AO so panel never looks washed-out
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
    ao.inputs["Distance"].default_value = 0.07
    mix_t = nodes.new("ShaderNodeMix")
    mix_t.data_type = "RGBA"
    mix_t.blend_type = "MULTIPLY"
    mix_t.inputs["Factor"].default_value = 1.0
    _mix_rgba_in(mix_t, "B").default_value = (*tint, 1.0)
    links.new(tex.outputs["Color"], _mix_rgba_in(mix_t, "A"))

    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.50
    links.new(_mix_rgba_out(mix_t), _mix_rgba_in(mix_ao, "A"))
    links.new(ao.outputs["AO"], _mix_rgba_in(mix_ao, "B"))
    links.new(_mix_rgba_out(mix_ao), bsdf.inputs["Base Color"])

    bw = nodes.new("ShaderNodeRGBToBW")
    links.new(tex.outputs["Color"], bw.inputs["Color"])

    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.08
    mr.inputs["From Max"].default_value = 0.90
    mr.inputs["To Min"].default_value = rough_hi
    mr.inputs["To Max"].default_value = rough_lo
    mr.clamp = True
    links.new(bw.outputs["Val"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bev = nodes.new("ShaderNodeBevel")
    bev.samples = 2
    bev.inputs["Radius"].default_value = bevel_rad

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.004
    links.new(bw.outputs["Val"], bump.inputs["Height"])
    links.new(bev.outputs["Normal"], bump.inputs["Normal"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emit_str > 0:
        links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = min(emit_str, 0.08)
    return mat


def make_obsidian_floor_cycles():
    """Dark obsidian studio floor with tight UV radial fade to pure #000000 (ZERO gray horizon!)."""
    mat = bpy.data.materials.new("CyclesFloorObsidian")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.005, 0.006, 0.009, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.06

    tc = nodes.new("ShaderNodeTexCoord")
    ns = nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 18.0
    ns.inputs["Detail"].default_value = 7.0
    ns.inputs["Roughness"].default_value = 0.62
    links.new(tc.outputs["Object"], ns.inputs["Vector"])

    mr_r = nodes.new("ShaderNodeMapRange")
    mr_r.inputs["From Min"].default_value = 0.25
    mr_r.inputs["From Max"].default_value = 0.75
    mr_r.inputs["To Min"].default_value = 0.24
    mr_r.inputs["To Max"].default_value = 0.46
    mr_r.clamp = True
    links.new(ns.outputs["Fac"], mr_r.inputs["Value"])
    links.new(mr_r.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    bump.inputs["Distance"].default_value = 0.002
    links.new(ns.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    sub = nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    links.new(tc.outputs["UV"], sub.inputs[0])
    vm = nodes.new("ShaderNodeVectorMath")
    vm.operation = "LENGTH"
    links.new(sub.outputs["Vector"], vm.inputs[0])

    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.08
    mr.inputs["From Max"].default_value = 0.24
    mr.inputs["To Min"].default_value = 0.82
    mr.inputs["To Max"].default_value = 0.0
    mr.clamp = True
    links.new(vm.outputs["Value"], mr.inputs["Value"])

    blk = nodes.new("ShaderNodeBsdfDiffuse")
    blk.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    mx = nodes.new("ShaderNodeMixShader")
    links.new(mr.outputs["Result"], mx.inputs["Fac"])
    links.new(blk.outputs[0], mx.inputs[1])
    links.new(bsdf.outputs[0], mx.inputs[2])
    links.new(mx.outputs[0], out.inputs[0])
    return mat


def _verify_tex_dir(tex_dir):
    if not tex_dir or not os.path.isdir(tex_dir):
        return []
    exts = (".jpg", ".jpeg", ".png", ".webp")
    found = []
    for fn in sorted(os.listdir(tex_dir)):
        p = os.path.join(tex_dir, fn)
        if fn.lower().endswith(exts) and os.path.isfile(p) and os.path.getsize(p) > 20 * 1024:
            found.append(p)
    return found


def init_cycles_hardware_scene(
    frames,
    tex_dir,
    fps=30,
    samples=24,
    width=1920,
    height=1080,
    exposure=-0.65,
    require_tex=True,
    allow_external_cad=False,
):
    """Initialize a hard-locked Cycles Metal GPU black-studio industrial scene.

    Raises RuntimeError immediately if `tex_dir` has zero ortho PBR textures (unless loading external CAD).
    """
    tex_files = _verify_tex_dir(tex_dir)
    if require_tex and not allow_external_cad and len(tex_files) == 0:
        raise RuntimeError(
            f"[3D_BLOCKED] Zero 90-deg orthographic PBR textures found in '{tex_dir}'. "
            "Provide verified, rights-cleared surface maps "
            "(assets/tex/*.jpg) BEFORE building Blender hardware scenes, or pass allow_external_cad=True "
            "when importing real .glb/.obj/.blend CAD models."
        )

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = frames

    enable_cycles_metal(scene, samples=samples)
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = exposure

    _setup_black_studio_world(scene, refl_strength=0.16)

    # Restrained optical glare (never blows out highlights or turns thin edges into neon tubes)
    scene.use_nodes = True
    cn = scene.node_tree.nodes
    cl = scene.node_tree.links
    cn.clear()
    c_rl = cn.new("CompositorNodeRLayers")
    c_gl = cn.new("CompositorNodeGlare")
    c_gl.glare_type = "FOG_GLOW"
    c_gl.quality = "HIGH"
    c_gl.threshold = 3.20
    c_gl.size = 6
    c_gl.mix = -0.78
    c_comp = cn.new("CompositorNodeComposite")
    cl.new(c_rl.outputs["Image"], c_gl.inputs["Image"])
    cl.new(c_gl.outputs["Image"], c_comp.inputs["Image"])

    M = {
        "floor": make_obsidian_floor_cycles(),
        "steel_dark": make_photoreal_metal("SteelDark", (0.014, 0.017, 0.022), metallic=0.86, rough=0.38, aniso=0.38, bevel_rad=0.0025, coat=0.10),
        "steel_frame": make_photoreal_metal("SteelFrame", (0.026, 0.031, 0.039), metallic=0.90, rough=0.30, aniso=0.48, bevel_rad=0.0028, coat=0.16),
        "steel_vent": make_photoreal_metal("SteelVent", (0.008, 0.010, 0.013), metallic=0.76, rough=0.52, aniso=0.20, bevel_rad=0.0015, coat=0.03),
        "titanium": make_photoreal_metal("BrushedTi", (0.36, 0.40, 0.45), metallic=0.96, rough=0.25, aniso=0.58, bevel_rad=0.0020, coat=0.18),
        "chrome": make_photoreal_metal("Chrome", (0.68, 0.72, 0.76), metallic=0.99, rough=0.13, aniso=0.35, bevel_rad=0.0018, coat=0.26),
        "copper": make_photoreal_metal("CncCopper", (0.84, 0.36, 0.18), metallic=0.98, rough=0.20, aniso=0.55, bevel_rad=0.0020, coat=0.24),
        "brass": make_photoreal_metal("MachBrass", (0.82, 0.60, 0.20), metallic=0.97, rough=0.20, aniso=0.45, bevel_rad=0.0016, coat=0.20),
        "gold": make_photoreal_metal("EnigGold", (0.90, 0.68, 0.22), metallic=0.98, rough=0.18, aniso=0.32, bevel_rad=0.0016, coat=0.22),
        "cold_pipe": make_photoreal_metal("ColdStainless", (0.48, 0.54, 0.60), metallic=0.97, rough=0.19, aniso=0.55, bevel_rad=0.0020, coat=0.24),
        "warm_pipe": make_photoreal_metal("WarmCopperPipe", (0.82, 0.35, 0.16), metallic=0.97, rough=0.20, aniso=0.55, bevel_rad=0.0020, coat=0.24),
        "anod_blue": make_photoreal_metal("AnodCobalt", (0.02, 0.34, 0.80), metallic=0.88, rough=0.24, aniso=0.38, bevel_rad=0.0015, coat=0.30),
        "anod_red": make_photoreal_metal("AnodCrimson", (0.72, 0.08, 0.06), metallic=0.86, rough=0.24, aniso=0.38, bevel_rad=0.0015, coat=0.30),
        "ferrite": make_photoreal_metal("FerriteChoke", (0.028, 0.030, 0.034), metallic=0.18, rough=0.46, aniso=0.05, bevel_rad=0.0012, coat=0.06),
        "ceramic": make_photoreal_metal("MatteCeramic", (0.42, 0.45, 0.48), metallic=0.02, rough=0.18, aniso=0.0, bevel_rad=0.0020, coat=0.68),
        "epdm_braid": make_braid_hose_mat("BraidedEPDM"),
        "micro_led_dot": make_micro_led_pinpoint("MicroLedPinpoint", (0.14, 0.82, 0.96), emit_str=2.2),
    }
    return scene, M


def add_area_light(name, loc, rot_deg, energy, sx, sy, color=(1, 1, 1), spread_deg=65):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.color = color
    if hasattr(ld, "spread"):
        ld.spread = math.radians(spread_deg)
    obj = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return obj


def add_leica_studio_lights(scale=1.0):
    """Tight-spread commercial Leica black-studio strip rig (deep obsidian + razor specular catchlights)."""
    k = add_area_light("KeySilkTop", (0.15 * scale, -1.6 * scale, 4.5 * scale), (18, 4, 0), 210 * scale * scale, 2.8 * scale, 1.8 * scale, (0.92, 0.96, 1.00), spread_deg=58)
    rc = add_area_light("StripCoolL", (-3.7 * scale, -0.8 * scale, 1.9 * scale), (74, 0, -74), 250 * scale * scale, 0.55 * scale, 3.2 * scale, (0.42, 0.88, 1.00), spread_deg=50)
    rw = add_area_light("StripWarmR", (3.6 * scale, 0.8 * scale, 2.0 * scale), (72, 0, 108), 240 * scale * scale, 0.55 * scale, 3.0 * scale, (1.00, 0.72, 0.44), spread_deg=48)
    ff = add_area_light("BounceFront", (-0.9 * scale, -4.5 * scale, 1.1 * scale), (80, 0, -12), 55 * scale * scale, 2.0 * scale, 1.2 * scale, (0.84, 0.92, 1.00), spread_deg=76)
    sp = add_area_light("MacroKick", (2.6 * scale, -1.2 * scale, 2.9 * scale), (52, 0, 56), 85 * scale * scale, 1.0 * scale, 0.7 * scale, (1.00, 0.86, 0.72), spread_deg=46)
    return k, rc, rw, ff, sp


def add_empty(name, loc=(0, 0, 0), parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    if parent:
        obj.parent = parent
    return obj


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
        bpy.ops.object.modifier_apply(modifier="Bevel")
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


def add_uv_front_panel(name, w, h, loc, mat, parent=None):
    return add_plane(name, w, h, loc, mat, parent=parent, rot=(math.radians(90), 0, 0))


def add_crisp_cyl(name, r, depth, loc, mat, parent=None, rot=(0, 0, 0), verts=32, bevel=0.002):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.shade_smooth()
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.split_angle = math.radians(32)
    bpy.ops.object.modifier_apply(modifier="EdgeSplit")
    if bevel > 0:
        bv = obj.modifiers.new("Bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 2
        bv.limit_method = "ANGLE"
        bpy.ops.object.modifier_apply(modifier="Bevel")
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_hollow_ring(name, r_out, r_in, height, loc, mat, parent=None, rot=(0, 0, 0), segs=48):
    """CNC hollow ring with sharp flat caps (zero smooth-shaded pillow distortion)."""
    import bmesh
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    top_out, top_in, bot_out, bot_in = [], [], [], []
    hz = height * 0.5
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        top_out.append(bm.verts.new((r_out * ca, r_out * sa, hz)))
        top_in.append(bm.verts.new((r_in * ca, r_in * sa, hz)))
        bot_out.append(bm.verts.new((r_out * ca, r_out * sa, -hz)))
        bot_in.append(bm.verts.new((r_in * ca, r_in * sa, -hz)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((top_out[i], top_out[j], top_in[j], top_in[i]))
        bm.faces.new((bot_in[i], bot_in[j], bot_out[j], bot_out[i]))
        bm.faces.new((bot_out[i], bot_out[j], top_out[j], top_out[i]))
        bm.faces.new((top_in[i], top_in[j], bot_in[j], bot_in[i]))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_smooth()
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.split_angle = math.radians(32)
    bpy.ops.object.modifier_apply(modifier="EdgeSplit")
    obj.select_set(False)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def add_hose_curve(name, pts, radius, mat, parent=None):
    """Smooth 3D NURBS curved flexible braided hose."""
    cd = bpy.data.curves.new(name=name, type="CURVE")
    cd.dimensions = "3D"
    cd.resolution_u = 16
    cd.bevel_depth = radius
    cd.bevel_resolution = 5
    sp = cd.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts):
        sp.points[i].co = (x, y, z, 1.0)
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(pts))
    obj = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def _make_shared_box_mesh(name, size, mat, bevel=0.0015):
    obj = add_box(name, size, (0, 0, 0), mat, bevel=bevel)
    mesh = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    return mesh


def _make_shared_cyl_mesh(name, r, depth, mat, verts=16):
    obj = add_crisp_cyl(name, r, depth, (0, 0, 0), mat, verts=verts, bevel=0.0)
    mesh = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    return mesh


def make_instanced_hardware_kit(M):
    """Pre-built shared micro-hardware meshes for instant high-density industrial realism."""
    return {
        "hex_bolt": _make_shared_cyl_mesh("M_HexBolt", 0.008, 0.014, M["chrome"], verts=6),
        "tiny_torx": _make_shared_cyl_mesh("M_TinyTorx", 0.0042, 0.009, M["chrome"], verts=6),
        "vrm_choke": _make_shared_box_mesh("M_VRMChoke", (0.015, 0.015, 0.012), M["ferrite"], bevel=0.0018),
        "vrm_cap": _make_shared_cyl_mesh("M_VRMCap", 0.0052, 0.013, M["chrome"], verts=14),
        "cam_lever": _make_shared_box_mesh("M_CamLever", (0.014, 0.044, 0.056), M["chrome"], bevel=0.0022),
        "tab_blue": _make_shared_box_mesh("M_TabBlue", (0.016, 0.022, 0.020), M["anod_blue"], bevel=0.0018),
        "tab_red": _make_shared_box_mesh("M_TabRed", (0.016, 0.022, 0.020), M["anod_red"], bevel=0.0018),
    }


def place_inst(name, mesh, loc, parent=None, rot=(0, 0, 0)):
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    if parent:
        obj.parent = parent
    return obj


def add_bolt_ring(prefix, bolt_mesh, radius, z, count, parent=None, rot=(0, 0, 0)):
    """Populate a circular flange bolt array on chambers, valves, or cylindrical housings."""
    objs = []
    for i in range(count):
        a = 2.0 * math.pi * i / count
        objs.append(place_inst(f"{prefix}_{i}", bolt_mesh, (radius * math.cos(a), radius * math.sin(a), z), parent, rot))
    return objs


def add_uqd_coupling(name, M, loc, direction_x, parent=None, is_warm=False):
    """Staubli-style machined hex quick-disconnect coupling + anodized collar + curved braided hose."""
    collar_mat = M["anod_red"] if is_warm else M["anod_blue"]
    x, y, z = loc
    s = 1.0 if direction_x >= 0 else -1.0
    add_crisp_cyl(f"{name}_Hex", 0.016, 0.056, (x + s * 0.036, y, z), M["chrome"], parent, rot=(0, math.radians(90), 0), verts=6, bevel=0.001)
    add_crisp_cyl(f"{name}_Collar", 0.019, 0.015, (x + s * 0.050, y, z), collar_mat, parent, rot=(0, math.radians(90), 0), verts=24, bevel=0.001)
    pts = [
        (x + s * 0.062, y, z),
        (x + s * 0.095, y - 0.037, z - 0.008),
        (x + s * 0.115, y + 0.006, z - 0.014),
    ]
    return add_hose_curve(f"{name}_Hose", pts, 0.0095, M["epdm_braid"], parent)


def add_coldplate_module(name, M, kit, loc, parent=None):
    """Reusable CNC stepped copper liquid cold-plate + nickel plenum + Torx bolts + VRM bank."""
    root = add_empty(name, loc, parent)
    add_box(f"{name}_Sub", (0.114, 0.228, 0.009), (0, 0, 0.005), M["steel_dark"], root, bevel=0.002)
    add_box(f"{name}_CuBase", (0.104, 0.206, 0.018), (0, 0, 0.019), M["copper"], root, bevel=0.003)
    add_box(f"{name}_Plenum", (0.082, 0.162, 0.012), (0, 0, 0.034), M["titanium"], root, bevel=0.0025)
    for rj in (-0.044, 0.0, 0.044):
        add_box(f"{name}_Rib_{rj:.2f}", (0.070, 0.012, 0.005), (0, rj, 0.042), M["chrome"], root, bevel=0.001)
    for bx_o in (-0.044, 0.044):
        for by_o in (-0.088, 0.088):
            place_inst(f"{name}_TB_{bx_o:.2f}_{by_o:.2f}", kit["tiny_torx"], (bx_o, by_o, 0.033), root)
    for vi in range(4):
        vx = -0.042 + vi * 0.028
        place_inst(f"{name}_Chk_{vi}", kit["vrm_choke"], (vx, -0.132, 0.006), root)
        place_inst(f"{name}_Cap_{vi}", kit["vrm_cap"], (vx, -0.150, 0.007), root)
    return root


def import_external_asset(filepath, name, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), parent=None):
    """Import real CC0 / industrial CAD mesh (.glb/.gltf/.obj/.fbx/.stl) into Cycles scene."""
    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"[feimao_cycles_3d] External CAD asset not found: {filepath}")
    before = set(bpy.data.objects)
    ext = os.path.splitext(filepath)[1].lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=filepath)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=filepath)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=filepath)
    elif ext == ".stl":
        bpy.ops.wm.stl_import(filepath=filepath)
    else:
        raise ValueError(f"Unsupported external CAD format: {ext}")
    imported = [o for o in bpy.data.objects if o not in before and o.type=="MESH"]
    for obj in imported:
        obj["feimao_cad_source"]=os.path.basename(filepath)
    root = add_empty(name, loc, parent)
    root.scale = scale
    root.rotation_euler = rot
    for obj in bpy.data.objects:
        if obj not in before and obj.parent is None and obj != root:
            obj.parent = root
    return root


def setup_camera(lens=46.0, dof_fstop=4.2):
    cam_data = bpy.data.cameras.new("StudioCam")
    cam_data.lens = lens
    cam_data.clip_start = 0.05
    cam_data.clip_end = 150.0
    cam = bpy.data.objects.new("StudioCam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    tgt = add_empty("CamTarget", (0, 0, 1.0))
    tr = cam.constraints.new(type="TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    cam_data.dof.use_dof = True
    cam_data.dof.focus_object = tgt
    cam_data.dof.aperture_fstop = dof_fstop
    bpy.context.scene.camera = cam
    return cam, tgt


def key_loc(obj, frame, loc, interp="BEZIER"):
    obj.location = loc
    obj.keyframe_insert(data_path="location", frame=frame)
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            if fc.data_path == "location":
                for kp in fc.keyframe_points:
                    if int(kp.co.x) == int(frame):
                        kp.interpolation = interp


def key_rot(obj, frame, rot, interp="BEZIER"):
    obj.rotation_euler = rot
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            if fc.data_path == "rotation_euler":
                for kp in fc.keyframe_points:
                    if int(kp.co.x) == int(frame):
                        kp.interpolation = interp


def key_damped_slide(obj, f_start, f_end, loc_start, loc_end, settle_frames=6, overshoot=0.0):
    """Physical mechanical slide with crisp acceleration and subtle damped lock-in (zero robotic LINEAR)."""
    key_loc(obj, f_start, loc_start, "BEZIER")
    if f_end<=f_start or overshoot<0 or (overshoot and not 0<settle_frames<f_end-f_start-1):
        raise ValueError("Invalid slide timing or travel")
    if not overshoot:
        key_loc(obj, f_end, loc_end, "BEZIER")
        return
    dx = loc_end[0] - loc_start[0]
    dy = loc_end[1] - loc_start[1]
    dz = loc_end[2] - loc_start[2]
    f_peak = max(f_start + 2, f_end - settle_frames)
    over_loc = (
        loc_end[0] + dx * overshoot,
        loc_end[1] + dy * overshoot,
        loc_end[2] + dz * overshoot,
    )
    key_loc(obj, f_peak, over_loc, "BEZIER")
    key_loc(obj, f_end, loc_end, "BEZIER")


def audit_cycles_scene(scene, min_objects=25, min_tris=1200):
    """In-Blender hard anti-plastic audit executed BEFORE rendering a single frame."""
    errors = []
    if scene.render.engine != "CYCLES":
        errors.append(f"[3D_ENGINE] Must use CYCLES, found '{scene.render.engine}'")

    if scene.cycles.device!="GPU" or not scene.cycles.use_denoising or scene.cycles.denoiser!="OPENIMAGEDENOISE":
        errors.append("[3D_DEVICE] GPU + OIDN required")
    mesh_objs = [o for o in scene.objects if not o.hide_render and o.type in ("MESH", "CURVE")]
    # Require evidence on materials in the scene, not an unused jpg in a directory.
    materials = {slot.material for obj in mesh_objs for slot in obj.material_slots if slot.material}
    mapped = any(n.type=="TEX_IMAGE" and n.image and n.image.size[0]>0 and
                 any(output.is_linked for output in n.outputs)
                 for m in materials if m.use_nodes for n in m.node_tree.nodes)
    if not mapped and not any(o.get("feimao_cad_source") for o in mesh_objs):
        errors.append("[3D_UNBOUND] No image map bound to a renderable mesh or imported CAD")
    total_tris = 0
    for o in mesh_objs:
        if o.type == "MESH" and o.data:
            total_tris += sum(max(1, len(p.vertices) - 2) for p in o.data.polygons)
        elif o.type == "CURVE":
            total_tris += 160  # beveled NURBS hose/cable estimate

    if len(mesh_objs) < min_objects:
        errors.append(f"[3D_LOW_DENSITY] Only {len(mesh_objs)} geometric parts (< {min_objects}); too sparse / primitive-block risk!")
    if total_tris < min_tris:
        errors.append(f"[3D_LOW_POLY] Only {total_tris} triangles (< {min_tris}); add beveled micro-hardware or CAD assets!")

    # Count distinct non-pinpoint emissive materials
    emissive_mats = []
    for mat in materials:
        if not mat.use_nodes or not mat.node_tree:
            continue
        if "MicroLed" in mat.name or "Tex_" in mat.name or "EP2Tex_" in mat.name:
            continue
        for node in mat.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                es = node.inputs.get("Emission Strength")
                if es and es.default_value > 0.25:
                    emissive_mats.append((mat.name, round(es.default_value, 2)))
            elif node.type == "EMISSION":
                emissive_mats.append((mat.name, "EmissionNode"))
    if emissive_mats:
        errors.append(f"[3D_NEON_STRIP_FORBIDDEN] Non-pinpoint emissive materials detected: {emissive_mats}")

    if errors:
        raise RuntimeError("FEIMAO 3D SCENE AUDIT BLOCKED:\n  - " + "\n  - ".join(errors))
    print(f"[PASS][3D_SCENE_AUDIT] engine=CYCLES | objects={len(mesh_objs)} | tris~={total_tris} | neon_strips=0")


def render_with_gate(
    scene,
    out_dir,
    shot_name,
    preview_frames,
    mode="preview",
    proj_root=None,
    video_filename=None,
):
    """Hard-locked Gate A render flow:
    - mode='preview': audits scene -> renders keyframe PNGs -> runs pixel floor/neon check -> builds
      side-by-side comparison PNG against the golden benchmark for USER sign-off!
    - mode='video': requires current review evidence. A CLI flag alone never grants approval.
    """
    os.makedirs(out_dir, exist_ok=True)
    audit_cycles_scene(scene)

    if mode == "preview":
        scene.render.image_settings.file_format = "PNG"
        rendered = []
        for f in preview_frames:
            scene.frame_set(f)
            out_png = os.path.join(out_dir, f"gateA_{shot_name}_f{f:03d}.png")
            scene.render.filepath = out_png
            bpy.ops.render.render(write_still=True)
            rendered.append(out_png)
        if len(set(preview_frames))<2:
            raise ValueError("请至少提供接触前、落位后两张不同样帧")
        python=os.environ.get("FEIMAO_PYTHON") or shutil.which("python3")
        if not python or not os.path.isfile(GUARD_SCRIPT):
            raise RuntimeError("缺少 Python 或审片脚本")
        failed=[]
        for png in rendered:
            cmp_png=png[:-4]+"_vs_benchmark.png"
            cmd=[python, GUARD_SCRIPT, "--image", png, "--compare-out", cmp_png]
            if subprocess.run(cmd).returncode:
                failed.append(png)
        if failed:
            raise RuntimeError("样帧未通过像素检查 " + str(failed))
        return rendered

    if not proj_root or mode not in ("pilot","video"):
        raise ValueError("缺少项目路径或非法渲染模式")
    if mode=="pilot":
        if scene.frame_end-scene.frame_start+1>120:
            raise ValueError("试动作只允许 120 帧以内")
        video_filename="pilot_"+shot_name+".mp4"
    else:
        python=os.environ.get("FEIMAO_PYTHON") or shutil.which("python3")
        if not python:
            raise RuntimeError("找不到外部 Python")
        subprocess.run([python, GUARD_SCRIPT, proj_root, "--require-approval"],check=True)

    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.ffmpeg.ffmpeg_preset = "GOOD"
    out_mp4 = os.path.join(out_dir, video_filename or f"{shot_name}.mp4")
    if os.path.exists(out_mp4):
        raise FileExistsError(out_mp4)
    scene.render.filepath = out_mp4
    bpy.ops.render.render(animation=True)
    print(f"[PASS] Cycles Metal GPU video rendered: {out_mp4}")
    return out_mp4
