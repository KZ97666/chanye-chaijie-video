"""Blender 4.5 orthographic stage. All dimensions in scene units, 100 px/unit."""

import math, bpy, numpy as np
from math import pi, sin, cos
from math3d import sat

from mathutils import Vector


bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "BLENDER_EEVEE_NEXT"
S.eevee.taa_render_samples = 8
S.eevee.use_raytracing = False
S.eevee.use_shadows = True
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - High Contrast"
R = S.render
R.resolution_x = 1080
R.resolution_y = 1160
R.resolution_percentage = 100
R.film_transparent = True
R.image_settings.file_format = "PNG"
R.image_settings.color_mode = "RGBA"
R.image_settings.compression = 22
R.fps = 24
bpy.ops.object.camera_add(location=(0, 0, 20))
cam = bpy.context.object
cam.data.type = "ORTHO"
cam.data.ortho_scale = 11.6
S.camera = cam
W = bpy.data.worlds.new("黑棚 · 柔光箱")
S.world = W
W.use_nodes = True
env = W.node_tree.nodes.new("ShaderNodeTexEnvironment")
m = np.zeros((512, 1024, 4), dtype=np.float32)
m[:, :, :3] = (0.036, 0.054, 0.084)
m[:, :, 3] = 1
for x, y, w, h, I in [
    (65, 257, 27, 174, 3),
    (368, 330, 22, 93, 4.2),
    (580, 274, 85, 81, 1.3),
    (782, 368, 142, 24, 4.5),
    (910, 221, 24, 195, 2.4),
    (201, 150, 87, 9, 2),
]:
    m[y - h // 2 : y + h // 2, x - w // 2 : x + w // 2, :3] = I
im = bpy.data.images.new("Strip HDRI", width=1024, height=512, float_buffer=True)
im.pixels.foreach_set(m.ravel())
im.pack()
env.image = im
W.node_tree.links.new(
    env.outputs[0], next(x for x in W.node_tree.nodes if x.type == "BACKGROUND").inputs[0]
)


def light(x, y, z, p, w, h, c):
    bpy.ops.object.light_add(type="AREA", location=(x, y, z))
    o = bpy.context.object
    o.rotation_euler = Vector((-x, -y, -z)).to_track_quat("-Z", "Y").to_euler()
    d = o.data
    d.energy = p
    d.color = c
    d.shape = "RECTANGLE"
    d.size = w
    d.size_y = h


light(-4, 4, 5, 750, 1.5, 8, (1, 0.89, 0.76))
light(5, 2, 2, 580, 0.65, 9, (0.67, 0.82, 1))
light(0, -5, 3, 155, 6, 0.45, (0.64, 0.77, 1))
light(1, 6, -3, 950, 7, 1, (1, 0.86, 0.72))
light(1, 1, 7, 85, 5, 6, (1, 0.93, 0.92))


def mat(n, c, met, rough, glow=0):
    a = bpy.data.materials.new(n)
    a.use_nodes = True
    nt = a.node_tree
    b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    i = b.inputs
    for k, v in [
        ("Base Color", (*c, 1)),
        ("Metallic", met),
        ("Roughness", rough),
        ("Coat Weight", 0.23),
        ("Coat Roughness", 0.18),
        ("Emission Color", (*c, 1)),
        ("Emission Strength", glow),
    ]:
        i[k].default_value = v
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeVectorMath")
    mp.operation = "MULTIPLY"
    mp.inputs[1].default_value = (2, 65, 2)
    nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9
    noise.inputs["Detail"].default_value = 1
    nt.links.new(mp.outputs[0], noise.inputs[0])
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs[3].default_value = rough - 0.115
    ramp.inputs[4].default_value = rough + 0.115
    nt.links.new(noise.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], i["Roughness"])
    return a


red = mat("朱砂", (0.79, 0.014, 0.042), 0.58, 0.31, 0.22)
green = mat("翡翠", (0.002, 0.40, 0.172), 0.53, 0.34, 0.18)
gold = mat("拉丝金", (1, 0.54, 0.11), 0.89, 0.23, 0.12)
sil = mat("铂", (0.65, 0.78, 0.94), 0.89, 0.235)
dark = mat("钛", (0.095, 0.139, 0.23), 0.86, 0.33)
amber = mat("亮金", (1, 0.52, 0.06), 0.5, 0.225, 1.95)
aqua = mat("青", (0.04, 0.62, 0.94), 0.53, 0.22, 0.85)


def finish(o, m, b=0):
    o.data.materials.append(m)
    if b:
        e = o.modifiers.new("32°", "EDGE_SPLIT")
        e.split_angle = math.radians(32)
        e.show_render = True
        e.show_viewport = True
        be = o.modifiers.new("精铣", "BEVEL")
        be.width = b
        be.segments = 5
        be.harden_normals = True
        o.modifiers.new("法向", "WEIGHTED_NORMAL")
        o.modifiers.move(0, 2)
    return o


def cube(n, p, d, m, b=0.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p)
    o = bpy.context.object
    o.name = n
    o.dimensions = d
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, m, b)


def cyl(n, p, r, l, m):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=40, radius=r, depth=l, location=p, rotation=(pi / 2, 0, 0)
    )
    o = bpy.context.object
    o.name = n
    return finish(o, m, min(r * 0.23, 0.019))


def orb(p, r, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=p)
    o = bpy.context.object
    for f in o.data.polygons:
        f.use_smooth = True
    return finish(o, m)


def curve(pts, r, m):
    c = bpy.data.curves.new("轨迹", "CURVE")
    c.dimensions = "3D"
    c.resolution_u = 1
    c.bevel_depth = r
    c.bevel_resolution = 4
    c.use_fill_caps = True
    s = c.splines.new("POLY")
    s.points.add(len(pts) - 1)
    s.points.foreach_set("co", np.array([(*v, 1) for v in pts], dtype="f").ravel())
    o = bpy.data.objects.new("轨迹", c)
    S.collection.objects.link(o)
    c.materials.append(m)
    return o


def pack(objs):
    o = bpy.data.objects.new("总成", None)
    S.collection.objects.link(o)
    for v in objs:
        v.parent = o
    return o


bronze = mat("青铜", (0.39, 0.21, 0.091), 0.82, 0.33)
steel = mat("钨钢", (0.029, 0.053, 0.092), 0.81, 0.38)
white = mat("锌白", (0.72, 0.82, 0.94), 0.76, 0.21, 0.22)
ruby = mat("红宝石", (0.94, 0.009, 0.041), 0.6, 0.19, 0.6)
jade = mat("绿宝石", (0.0, 0.56, 0.201), 0.6, 0.18, 0.6)
groups = []
cache = {}


def item(key, make):
    if key not in cache:
        obj = make()
        cache[key] = obj
        groups.append(obj)
    return cache[key]


def put(o, x, y, z, sx=1, sy=1, sz=1, rot=0, rx=0, rz=0):
    o.location = (x, y, z)
    o.scale = (max(0.0001, sx), max(0.0001, sy), max(0.0001, sz))
    o.rotation_euler = (rx, rot, rz)
    return o


def hide():
    for o in groups:
        o.location.x = 100


def rail(key, x, y, l, m=gold, v=False, w=0.045, z=-0.48):
    if l < 0.005:
        return
    o = item(("rail", key, m), lambda: cube("直尺", (0, 0, 0), (1, 0.05, 0.077), m, 0.019))
    put(o, x, y, z, l, w / 0.05, 1, rz=pi / 2 if v else 0)


def dot(key, x, y, r=0.095, m=amber, z=0.8):
    o = item(("dot", key, m), lambda: orb((0, 0, 0), 1, m))
    put(o, x, y, z, r, r, r)


def createblock(m):
    rim = ruby if m == red else jade if m == green else sil
    a = [
        cube("精铣外壳", (0, 0, 0), (2, 3.2, 0.89), m, 0.102),
        cube("拉丝面", (0, 0, 0.431), (1.91, 3.09, 0.076), m, 0.035),
    ]
    for s in [-1, 1]:
        a.append(cube("铣边", (0, s * 1.555, 0.402), (1.84, 0.023, 0.048), rim, 0.01))
        a.append(cube("侧边", (s * 0.953, 0, 0.408), (0.022, 3.02, 0.04), rim, 0.008))
        for k in range(3):
            a.append(
                cube("蚀刻", (s * 0.999, -1.23 + k * 0.078, 0), (0.016, 0.03, 0.62), rim, 0.005)
            )
    return pack(a)


def candle(k, x, a, c, h, l, w=1.65, rot=-0.32, z=0, m=None, hidebody=False, rx=0):
    m = m or (red if c >= a else green)
    if not hidebody:
        o = item(("Body", k, m), lambda: createblock(m))
        put(o, x, (a + c) / 2, z, w * 0.5, max(0.016, abs(c - a) / 3.2), w * 0.5, rot, rx)
    if h - l > 0.005:
        o = item(("stem", k, m), lambda: pack([cyl("芯", (0, 0, 0), 0.064, 1, m)]))
        put(o, x, (h + l) / 2, z, w * 0.79, h - l, w * 0.79)


def bracket(key, x, a, c, m=gold, w=1):
    if abs(a - c) < 0.02:
        return
    rail(key, x, (a + c) / 2, abs(a - c), m, True, 0.062 * w, 0.02)
    for s, n in enumerate([a, c]):
        rail((key, s), x, n, 0.33 * w, m, False, 0.068 * w, 0.03)
        dot((key, s), x, n, 0.071 * w, m, 0.07)


def scaleplate():
    a = [cube("黑钛标尺", (0, 0, -0.84), (0.38, 8.48, 0.21), steel, 0.066)]
    for i in range(-20, 21):
        l = 0.248 if i % 5 == 0 else 0.13
        a.append(
            cube(
                "镶嵌刻度",
                (0.12 - l / 2, i * 0.2, -0.727),
                (l, 0.029 if i % 5 == 0 else 0.016, 0.02),
                gold if i % 5 == 0 else sil,
                0.005,
            )
        )
    for s in (-1, 1):
        a.append(orb((0, s * 4.08, -0.74), 0.063, gold))
    return pack(a)


def pointer(x, v, width=1, angle=0, z=0.75):
    def make():
        a = [
            cube("滑块", (0, 0, 0), (0.46, 0.29, 0.26), gold, 0.059),
            orb((0, 0, 0.111), 0.108, steel),
            orb((0, 0, 0.182), 0.052, amber),
        ]
        for i in [-1, 1]:
            o = cube("指针", (0.305, 0.055 * i, 0), (0.239, 0.042, 0.08), gold, 0.014)
            o.rotation_euler.z = -i * 0.51
            a.append(o)
        return pack(a)

    put(item("cursor", make), x, v, z, width, width, width, 0, 0, angle)


def disk(k, x, y, r, m, z):
    o = item(("disc", k, m), lambda: cyl("表面", (0, 0, 0), 1, 0.11, m))
    put(o, x, y, z, r, r, 1)


def wheel(k, x, y, rad, angle):
    def make():
        a = []
        for r, m, d in [
            (1.04, steel, -0.48),
            (0.966, bronze, -0.416),
            (0.88, dark, -0.335),
            (0.7, steel, -0.26),
            (0.37, gold, -0.15),
            (0.25, dark, -0.05),
        ]:
            o = cyl("绞盘", (0, 0, d), r, 0.108, m)
            a.append(o)
        for j in range(8):
            th = j * pi / 4
            o = cube(
                "辐条", (0.59 * cos(th), 0.59 * sin(th), -0.18), (0.53, 0.113, 0.11), bronze, 0.031
            )
            o.rotation_euler.z = th
            a.append(o)
            a.append(orb((0.8 * cos(th), 0.8 * sin(th), -0.229), 0.061, sil))
        for j in range(36):
            th = j * pi / 18
            o = cube(
                "滚花", (0.993 * cos(th), 0.993 * sin(th), -0.36), (0.120, 0.069, 0.11), gold, 0.017
            )
            o.rotation_euler.z = th
            a.append(o)
        return pack(a)

    put(item(("wheel", k), make), x, y, -0.4, rad, rad, rad, rz=angle)


def path(key, pts, q, m, r=0.049, sx=1, sy=1, x=0, y=0, z=0.32, bead=True):
    def make():
        o = curve(pts, r, m)
        o.data.bevel_factor_mapping_end = "RESOLUTION"
        return o

    o = item(("path", key), make)
    put(o, x, y, z, sx, sy, 1)
    o.data.bevel_factor_end = max(0.00001, q)
    v = q * (len(pts) - 1)
    i = min(int(v), len(pts) - 2)
    pt = Vector(pts[i]).lerp(Vector(pts[i + 1]), v - i)
    if bead:
        dot(key, x + pt.x * sx, y + pt.y * sy, 0.094, amber if m != aqua else aqua, z + 0.03)
