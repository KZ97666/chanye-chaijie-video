"""Blender 4.5 offline demonstration. Run with --factory-startup in background.
Exploded liquid cold plate, generic educational geometry, not production CAD.
"""
import bpy
from math import pi
from mathutils import Vector
from pathlib import Path
import sys
import random

def build(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 6
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    if sys.platform == 'darwin':
        prefs = bpy.context.preferences.addons['cycles'].preferences
        if any(d.type == 'METAL' for d in prefs.get_devices_for_type('METAL')):
            prefs.compute_device_type = 'METAL'
            for dev in prefs.devices:
                dev.use = dev.type == 'METAL'
            scene.cycles.device = 'GPU'
    scene.render.resolution_x, scene.render.resolution_y = 960, 720
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start, scene.frame_end = 1, 96
    scene.render.filepath = '//frames/cold-'
    scene.render.image_settings.file_format = 'PNG'
    scene.render.use_persistent_data = True
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.world = bpy.data.worlds.new('Softbox studio')
    scene.world.color = (.075,.088,.118)
    def material(name, color, metal, rough):
        ma = bpy.data.materials.new(name)
        ma.use_nodes = True
        node = ma.node_tree.nodes.get('Principled BSDF')
        for k, val in [('Base Color', (*color,1)), ('Metallic',metal), ('Roughness',rough)]:
            node.inputs[k].default_value = val
        return ma
    copper = material('Microchannel copper',(.85,.315,.119),.91,.28)
    satin = material('Satin aluminium',(.155,.202,.25),.87,.29)
    steel = material('Nickel',(.54,.59,.63),.92,.23)
    ink = material('Black elastomer',(.009,.013,.017),.1,.45)
    base = material('Anodized graphite',(.032,.049,.068),.68,.38)
    brass = material('Brass',(.82,.46,.135),.9,.27)
    board = material('PCB',(.009,.058,.058),.46,.38)
    ceramic = material('Ceramic',(.24,.146,.083),.26,.49)
    def group(name):
        o = bpy.data.objects.new(name,None)
        scene.collection.objects.link(o)
        return o
    lid = group('02 | manifold cover')
    def finish(o, name, mat, bevel=0, parent=None):
        o.name = name
        o.data.materials.append(mat)
        o.parent = parent
        if bevel:
            mod = o.modifiers.new('Edge radius','BEVEL')
            mod.width, mod.segments, mod.harden_normals = bevel,3,True
            o.modifiers.new('Machined normals','WEIGHTED_NORMAL')
        return o
    def box(name,xyz,dims,ma,r=.02,g=None):
        bpy.ops.mesh.primitive_cube_add(size=1,location=xyz)
        o = bpy.context.object
        o.dimensions = dims
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        return finish(o,name,ma,r,g)
    def cyl(x,y,z,r,h,ma,g=None,n=48,b=.01):
        bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=(x,y,z))
        return finish(bpy.context.object,ma.name,ma,b,g)
    def bore(o,x,y,z,r,h,n=48):
        tool=cyl(x,y,z,r,h,ink,None,n,0)
        mod=o.modifiers.new('Port','BOOLEAN')
        mod.object,mod.operation=tool,'DIFFERENCE'
        bpy.context.view_layer.objects.active=o
        mod.solver='FAST'
        bpy.context.view_layer.update()
        bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(tool,do_unlink=True)
    # A board, solder lands and passives give a fixed scale reference.
    box('Ground',(0,0,-.51),(1000,1000,.12),ink)
    box('PCB',(0,0,-.31),(8.5,6.3,.16),board,.065)
    box('Socket',(0,0,-.115),(5.12,3.9,.23),base,.08)
    rng=random.Random(904)
    for sign in (-1,1):
        for i in range(6):
            x,y=sign*3.42,-2.1+i*.81
            box('Power stage',(x,y,-.097),(.75,.61,.25),base,.047)
            box('Cap',(x,y,.039),(.67,.53,.03),satin,.012)
            for j in range(4):
                box('Contact',(x-sign*.5,y+j*.12-.18,-.19),(.18,.059,.052),brass,.009)
        for j in range(23):
            x,y=j*.245-2.7,sign*2.46
            box('Pad',(x,y,-.191),(.148,.365,.08),steel,.015)
            box('MLCC',(x,y,-.162),(.149,.22,.109),ceramic if j%3 else ink,.015)
            box('Trace',(x,y+sign*.355,-.228),(.018,rng.uniform(.19,.57),.006),brass,.001)
    cold = box('01 | copper base',(0,0,.135),(4.8,3.58,.27),copper,.065)
    for i in range(45):
        box('Fin %02d'%i,(0,(i-22)*.055,.424),(2.68,.024,.308),copper,.007)
    for y in (-1.30,1.30):
        box('Channel wall',(0,y,.425),(4.14,.16,.31),copper,.014)
        box('Seal',(0,y,.592),(4.15,.082,.038),ink,.015)
    for x in (-2.05,2.05):
        box('Channel wall',(x,0,.425),(.16,2.76,.31),copper,.014)
        box('Seal',(x,0,.592),(.082,2.67,.038),ink,.015)
    cover=box('Lid',(0,0,.774),(4.8,3.58,.33),satin,.055,lid)
    box('Inset',(0,0,.95),(2.34,2.87,.035),base,.015,lid)
    for i in range(17):
        box('Flute',((i-8)*.131,0,.996),(.061,2.66,.061),satin,.018,lid)
    for x in (-1.67,1.67):
        bore(cover,x,0,.77,.193,.65)
        for z,r,h,m,n in [(1.00,.384,.12,ink,56),(1.105,.36,.15,brass,6),
                          (1.25,.286,.15,steel,64),(1.355,.322,.07,steel,64),
                          (1.413,.295,.05,brass,64)]:
            port=cyl(x,0,z,r,h,m,lid,n)
            bore(port,x,0,z,.193,h+.2)
    def lift(obj,keys,turn=False):
        for frame,dz in keys:
            obj.location.z=dz
            obj.keyframe_insert('location',frame=frame)
            if turn:
                obj.rotation_euler.z=min(dz/.95,1)*pi*3
                obj.keyframe_insert('rotation_euler',frame=frame)
    lift(lid,[(1,0),(32,0),(67,1.97),(96,1.97)])
    scene.frame_set(1)
    for i,(x,y) in enumerate([(-2.11,-1.52),(2.11,1.52),(2.11,-1.52),(-2.11,1.52)]):
        bore(cold,x,y,.172,.092,.32)
        bore(cover,x,y,.77,.119,.76)
        ring=cyl(x,y,.95,.211,.024,base,lid,48,.003)
        bore(ring,x,y,.95,.121,.1)
        bolt=group('03 | bolt %d'%i)
        bolt.location=(x,y,0)
        cyl(0,0,.54,.081,.845,steel,bolt)
        for j in range(11):
            cyl(0,0,.15+j*.035,.093,.018,satin,bolt,24,.004)
        head=cyl(0,0,1.071,.183,.22,satin,bolt)
        bore(head,x,y,1.15,.097,.158,6)
        cyl(0,0,1.083,.094,.009,ink,bolt,6,.001)
        lift(bolt,[(1,0),(4+i*2,0),(29+i*2,.98),(68,3.04),(96,3.04)],True)
    def aim(o,p):
        o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    def light(name,pos,energy,size,height,col):
        data=bpy.data.lights.new(name,'AREA')
        data.energy,data.shape,data.size,data.size_y,data.color=energy,'RECTANGLE',size,height,col
        o=bpy.data.objects.new(name,data)
        scene.collection.objects.link(o)
        o.location=pos
        aim(o,(0,0,.8))
    light('Softbox',(-4,-4,8),920,6,3,(1,.91,.79))
    light('Rim',(1,4,6),1400,5,.85,(.61,.82,1))
    light('Strip',(6,-1,3),720,1.3,5,(.82,.92,1))
    light('Warm bounce',(-3,1,2.1),46,3,.75,(1,.54,.27))
    light('Front strip',(0,-6,2.3),340,5,.6,(1,.74,.54))
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    cam.data.lens=56
    for fr,pos,target in [(1,(5.3,-9,7.45),(0,0,.48)),(34,(5,-10,6.8),(0,0,1.05)),
                           (71,(4.5,-12.8,6.3),(0,0,1.84)),(96,(2.5,-12.55,5.65),(0,0,1.85))]:
        cam.location=pos
        aim(cam,target)
        cam.keyframe_insert('location',frame=fr)
        cam.keyframe_insert('rotation_euler',frame=fr)
    scene.frame_set(1)
    folder.mkdir(parents=True,exist_ok=True)
    path=folder/'coldplate.blend'
    if path.exists():
        raise FileExistsError('Use a new output directory')
    bpy.ops.wm.save_as_mainfile(filepath=str(path))

if __name__=='__main__':
    build(Path(sys.argv[sys.argv.index('--')+1]).resolve())
