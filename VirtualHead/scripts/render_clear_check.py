import bpy
import mathutils
import os

os.makedirs("VirtualHead/scripts/renders", exist_ok=True)

def render_clear_check():
    # 1. RAW CAD without servos (only horns, levers, lids) vs with servos as wireframe/colored
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
    bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

    keep = {
        'SG90.004': (1.0, 0.85, 0.1, 1.0),
        '4xTopLidHorn.003': (1.0, 0.15, 0.15, 1.0),
        '2xTopLidLever': (0.15, 0.9, 0.15, 1.0),
        'LidBR': (0.2, 0.6, 1.0, 1.0),

        'SG90.002': (1.0, 0.85, 0.1, 1.0),
        '4xTopLidHorn.002': (1.0, 0.15, 0.15, 1.0),
        '2xTopLidLever.001': (0.15, 0.9, 0.15, 1.0),
        'LidBR.001': (0.2, 0.6, 1.0, 1.0),

        'SG90.003': (1.0, 0.85, 0.1, 1.0),
        '4xTopLidHorn.001': (1.0, 0.45, 0.05, 1.0),
        '2xBottomLidLever': (0.1, 0.8, 0.8, 1.0),
        'LidTR': (0.5, 0.5, 1.0, 1.0),

        'SG90.005': (1.0, 0.85, 0.1, 1.0),
        '4xTopLidHorn': (1.0, 0.45, 0.05, 1.0),
        '2xBottomLidLever.001': (0.1, 0.8, 0.8, 1.0),
        'LidTR.001': (0.5, 0.5, 1.0, 1.0),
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
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 900

    cam_data = bpy.data.cameras.new('Cam')
    cam_data.clip_start = 0.001
    cam_data.clip_end = 10.0
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = 0.13
    cam_obj = bpy.data.objects.new('Cam', cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Ortho views looking directly at Right (+X -> -X) and Left (-X -> +X), and INSIDE (-X -> +X on Right side, etc.)
    views = [
        # Right side looking from inside (+Y front is right? Wait: from X=0 looking +X: +Y is LEFT, +Z is UP)
        ('raw_R_from_inside.png', (0.0, 0.030, 0.005), (0.055, 0.030, 0.005)),
        # Left side looking from inside (from X=0 looking -X: +Y is RIGHT, +Z is UP)
        ('raw_L_from_inside.png', (0.0, 0.030, 0.005), (-0.055, 0.030, 0.005)),
    ]
    for fname, pos, target in views:
        cam_obj.location = mathutils.Vector(pos)
        direction = mathutils.Vector(target) - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.abspath(f'VirtualHead/scripts/renders/{fname}')
        bpy.ops.render.render(write_still=True)

    # Also render WITHOUT servo bodies (hide SG90*) from outside so we see horn+lever+lid mating cleanly!
    for s in ['SG90.002', 'SG90.003', 'SG90.004', 'SG90.005']:
        bpy.data.objects[s].hide_render = True

    views_no_servo = [
        ('raw_R_no_servo.png', (0.15, 0.030, 0.005), (0.055, 0.030, 0.005)),
        ('raw_L_no_servo.png', (-0.15, 0.030, 0.005), (-0.055, 0.030, 0.005)),
    ]
    for fname, pos, target in views_no_servo:
        cam_obj.location = mathutils.Vector(pos)
        direction = mathutils.Vector(target) - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.abspath(f'VirtualHead/scripts/renders/{fname}')
        bpy.ops.render.render(write_still=True)

    # Also render GLB from outside without Skull_Static_Frame vs inside!
    bpy.ops.wm.read_factory_settings(use_empty=True)
    glb_path = r'VirtualHead\web\assets\cogley_head.glb'
    bpy.ops.import_scene.gltf(filepath=glb_path)
    colors = {
        'Horn_Lid_TR': (1.0, 0.15, 0.15, 1.0),
        'Lever_Lid_TR': (0.15, 0.9, 0.15, 1.0),
        'Lid_TR': (0.2, 0.6, 1.0, 1.0),
        'Horn_Lid_TL': (1.0, 0.15, 0.15, 1.0),
        'Lever_Lid_TL': (0.15, 0.9, 0.15, 1.0),
        'Lid_TL': (0.2, 0.6, 1.0, 1.0),
        'Horn_Lid_BR': (1.0, 0.45, 0.05, 1.0),
        'Lever_Lid_BR': (0.1, 0.8, 0.8, 1.0),
        'Lid_BR': (0.5, 0.5, 1.0, 1.0),
        'Horn_Lid_BL': (1.0, 0.45, 0.05, 1.0),
        'Lever_Lid_BL': (0.1, 0.8, 0.8, 1.0),
        'Lid_BL': (0.5, 0.5, 1.0, 1.0),
    }
    for obj in bpy.data.objects:
        if obj.type != 'MESH': continue
        if obj.name in colors:
            mat = bpy.data.materials.new(name="M_" + obj.name)
            mat.diffuse_color = colors[obj.name]
            obj.data.materials.clear()
            obj.data.materials.append(mat)
        else:
            obj.hide_render = True

    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.show_cavity = True
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 900

    cam_data = bpy.data.cameras.new('Cam')
    cam_data.clip_start = 0.001
    cam_data.clip_end = 10.0
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = 0.13
    cam_obj = bpy.data.objects.new('Cam', cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    for fname, pos, target in [
        ('glb_R_no_servo.png', (0.15, 0.030, 0.005), (0.055, 0.030, 0.005)),
        ('glb_L_no_servo.png', (-0.15, 0.030, 0.005), (-0.055, 0.030, 0.005)),
    ]:
        cam_obj.location = mathutils.Vector(pos)
        direction = mathutils.Vector(target) - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.abspath(f'VirtualHead/scripts/renders/{fname}')
        bpy.ops.render.render(write_still=True)

render_clear_check()
