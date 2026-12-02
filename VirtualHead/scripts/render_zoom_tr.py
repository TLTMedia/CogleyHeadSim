import bpy
import mathutils
import os

os.makedirs("VirtualHead/scripts/renders", exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

keep = {
    'SG90.004': (1.0, 0.85, 0.1, 1.0),
    '4xTopLidHorn.003': (1.0, 0.15, 0.15, 1.0),
    '2xTopLidLever': (0.15, 0.9, 0.15, 1.0),
    'LidBR': (0.2, 0.6, 1.0, 1.0),
}
for obj in bpy.data.objects:
    if obj.type != 'MESH': continue
    if obj.name in keep:
        mat = bpy.data.materials.new(name="M_" + obj.name)
        mat.diffuse_color = keep[obj.name]
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    else:
        obj.hide_render = True

scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_cavity = True
scene.render.resolution_x = 1000
scene.render.resolution_y = 800

cam_data = bpy.data.cameras.new('Cam')
cam_data.clip_start = 0.001
cam_data.clip_end = 10.0
cam_obj = bpy.data.objects.new('Cam', cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

# 1. Render 4xTopLidHorn.003 + 2xTopLidLever + LidBR + SG90.004 from diagonal outside and diagonal inside
views = [
    ('zoom_TR_diag_out.png', (0.11, -0.01, 0.05), (0.054, 0.035, 0.012)),
    ('zoom_TR_diag_in.png', (0.01, 0.01, 0.045), (0.054, 0.035, 0.012)),
    ('zoom_TR_rear_joint_in.png', (0.025, 0.005, 0.025), (0.055, 0.023, 0.012)),
    ('zoom_TR_rear_joint_out.png', (0.085, 0.005, 0.025), (0.055, 0.023, 0.012)),
    ('zoom_TR_front_joint.png', (0.085, 0.055, 0.035), (0.053, 0.066, 0.017)),
]

for fname, pos, target in views:
    cam_obj.location = mathutils.Vector(pos)
    direction = mathutils.Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.abspath(f'VirtualHead/scripts/renders/{fname}')
    bpy.ops.render.render(write_still=True)

# 2. Hide servo and render zoom_TR_rear_joint_in/out without servo blocking!
bpy.data.objects['SG90.004'].hide_render = True
for fname, pos, target in [
    ('zoom_TR_noservo_diag_in.png', (0.020, 0.005, 0.030), (0.055, 0.025, 0.012)),
    ('zoom_TR_noservo_diag_out.png', (0.090, 0.005, 0.030), (0.055, 0.025, 0.012)),
]:
    cam_obj.location = mathutils.Vector(pos)
    direction = mathutils.Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.abspath(f'VirtualHead/scripts/renders/{fname}')
    bpy.ops.render.render(write_still=True)
