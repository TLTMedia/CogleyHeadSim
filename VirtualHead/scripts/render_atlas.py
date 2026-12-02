import bpy
import mathutils
import os

os.makedirs("VirtualHead/scripts/renders", exist_ok=True)

# 1. Identify eye/brow/face parts by rendering them colored in Reference Assembly.obj
bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

part_colors = {
    'Component74': (1.0, 1.0, 1.0, 1.0),       # White
    'Component74.001': (1.0, 1.0, 1.0, 1.0),   # White
    'Part 11': (1.0, 0.1, 0.1, 1.0),           # Red
    'Part 14': (1.0, 0.1, 0.1, 1.0),           # Red
    'Part 12': (0.1, 0.9, 0.1, 1.0),           # Green
    'Part 13': (0.1, 0.4, 1.0, 1.0),           # Blue
    'Part 8': (0.1, 0.9, 0.1, 1.0),            # Green
    'Part 9': (0.1, 0.4, 1.0, 1.0),            # Blue
    'Part 2': (1.0, 0.8, 0.0, 1.0),            # Yellow
    'Part 2.001': (1.0, 0.8, 0.0, 1.0),
    'Part 2.002': (1.0, 0.5, 0.0, 1.0),        # Orange
    'Part 2.003': (1.0, 0.5, 0.0, 1.0),
    'Part 3': (1.0, 0.0, 1.0, 1.0),            # Magenta
    'Part 3.001': (0.6, 0.0, 1.0, 1.0),        # Purple
    'Part 3.002': (0.6, 0.0, 1.0, 1.0),
    'Part 3.003': (1.0, 0.0, 1.0, 1.0),
    'LidBR': (0.2, 0.8, 0.9, 1.0),             # Cyan
    'LidBR.001': (0.2, 0.8, 0.9, 1.0),
    'LidTR': (0.4, 0.5, 0.9, 1.0),
    'LidTR.001': (0.4, 0.5, 0.9, 1.0),
    'Part 4': (0.5, 0.5, 0.5, 1.0),
    'CheekBone': (0.3, 0.3, 0.35, 1.0),
}

for obj in bpy.data.objects:
    if obj.type != 'MESH': continue
    mat = bpy.data.materials.new(name="M_" + obj.name)
    if obj.name in part_colors:
        mat.diffuse_color = part_colors[obj.name]
    else:
        mat.diffuse_color = (0.22, 0.24, 0.28, 1.0)
    obj.data.materials.clear()
    obj.data.materials.append(mat)

scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_cavity = True
scene.render.resolution_x = 1000
scene.render.resolution_y = 1000

cam_data = bpy.data.cameras.new('Cam')
cam_data.clip_start = 0.001
cam_data.clip_end = 10.0
cam_obj = bpy.data.objects.new('Cam', cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

views = [
    ('atlas_front.png', (0.0, 0.45, 0.00), (0.0, 0.04, 0.00)),
    ('atlas_34.png', (0.25, 0.35, 0.12), (0.0, 0.04, 0.00)),
]
for fname, pos, target in views:
    cam_obj.location = mathutils.Vector(pos)
    direction = mathutils.Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.abspath(f'VirtualHead/scripts/renders/{fname}')
    bpy.ops.render.render(write_still=True)

# Now render ONLY Eye & Eyebrow parts (hiding everything else except CheekBone/Skull)
for obj in bpy.data.objects:
    if obj.type != 'MESH': continue
    if obj.name not in part_colors:
        obj.hide_render = True

cam_obj.location = mathutils.Vector((0.0, 0.35, 0.02))
direction = mathutils.Vector((0.0, 0.06, 0.02)) - cam_obj.location
cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
scene.render.filepath = os.path.abspath('VirtualHead/scripts/renders/atlas_eye_brow_front.png')
bpy.ops.render.render(write_still=True)

# Now render GLB front view for comparison!
bpy.ops.wm.read_factory_settings(use_empty=True)
glb_path = r'VirtualHead\web\assets\cogley_head.glb'
bpy.ops.import_scene.gltf(filepath=glb_path)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_cavity = True
scene.render.resolution_x = 1000
scene.render.resolution_y = 1000
cam_data = bpy.data.cameras.new('Cam')
cam_data.clip_start = 0.001
cam_data.clip_end = 10.0
cam_obj = bpy.data.objects.new('Cam', cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

for fname, pos, target in [
    ('atlas_glb_front.png', (0.0, 0.45, 0.00), (0.0, 0.04, 0.00)),
    ('atlas_glb_34.png', (0.25, 0.35, 0.12), (0.0, 0.04, 0.00)),
]:
    cam_obj.location = mathutils.Vector(pos)
    direction = mathutils.Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.abspath(f'VirtualHead/scripts/renders/{fname}')
    bpy.ops.render.render(write_still=True)
