from studio import *
import os

R.resolution_y = 1440
R.resolution_percentage = 200
cam.data.ortho_scale = 14.4
S.eevee.taa_render_samples = 36
red = mat("朱红拉丝", (0.885, 0.016, 0.045), 0.61, 0.305, 0.38)
green = mat("孔雀绿", (0.003, 0.498, 0.199), 0.65, 0.32, 0.49)
import studio

studio.red, studio.green = red, green


def duo(x, cy, w, h, top, bot, material, angle):
    x = (x - 540) / 100
    y = (720 - cy) / 100
    obj = put(
        item(x, lambda: createblock(material)), x, y, 0, w / 200, h / 320, w / 185, angle, 0.109
    )
    obj.rotation_mode = "YXZ"
    cyl("影线", (x, (720 - (top + bot) * 0.5) / 100, 0), 0.097, (bot - top) / 100, material)


duo(414, 984, 201, 349, 699, 1295, red, -0.445)
duo(732, 1030, 199, 216, 787, 1250, green, -0.349)
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.location.y < 0:
        o.data.energy = 61
    if o.type == "LIGHT" and o.location.x < 0:
        o.data.energy = 633
R.filepath = os.path.abspath("duo.png")
bpy.ops.render.render(write_still=True)
