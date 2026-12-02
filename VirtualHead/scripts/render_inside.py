import bpy
import mathutils
import os

os.makedirs("VirtualHead/scripts/renders", exist_ok=True)

def render_inside(mode):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if mode == 'raw':
        obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
        bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')
        keep = {
            'SG90.004': (1.0, 0.8, 0.1, 1.0),
            '4xTopLidHorn.003': (1.0, 0.2, 0.2, 1.0),
            '2xTopLidLever': (0.2, 1.0, 0.2, 1.0),
            'LidBR': (0.2, 0.6, 1.0, 1.0),

            'SG90.002': (1.0, 0.8, 0.1, 1.0),
            '4xTopLidHorn.002': (1.0, 0.2, 0.2, 1.0),
            '2xTopLidLever.001': (0.2, 1.0, 0.2, 1.0),
            'LidBR.001': (0.2, 0.6, 1.0, 1.0),

            'SG90.003': (1.0, 0.8, 0.1, 1.0),
            '4xTopLidHorn.001': (1.0, 0.5, 0.1, 1.0),
            '2xBottomLidLever': (0.1, 0.8, 0.8, 1.0),
            'LidTR': (0.5, 0.5, 1.0, 1.0),

            'SG90.005': (1.0, 0.8, 0.1, 1.0),
            '4xTopLidHorn': (1.0, 0.5, 0.1, 1.0),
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
    else:
        glb_path = r'VirtualHead\web\assets\cogley_head.glb'
        bpy.ops.import_scene.gltf(filepath=glb_path)
        colors = {
            'Horn_Lid_TR': (1.0, 0.2, 0.2, 1.0),
            'Lever_Lid_TR': (0.2, 1.0, 0.2, 1.0),
            'Lid_TR': (0.2, 0.6, 1.0, 1.0),
            'Horn_Lid_TL': (1.0, 0.2, 0.2, 1.0),
            'Lever_Lid_TL': (0.2, 1.0, 0.2, 1.0),
            'Lid_TL': (0.2, 0.6, 1.0, 1.0),
            'Horn_Lid_BR': (1.0, 0.5, 0.1, 1.0),
            'Lever_Lid_BR': (0.1, 0.8, 0.8, 1.0),
            'Lid_BR': (0.5, 0.5, 1.0, 1.0),
            'Horn_Lid_BL': (1.0, 0.5, 0.1, 1.0),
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
            elif obj.name == 'Skull_Static_Frame':
                # keep visible or hide? Wait, let's check both or hide Skull_Static_Frame? Wait, servos are INSIDE Skull_Static_Frame!
                # Let's keep Skull_Static_Frame visible in one view, or check from outside/above!
                pass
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
    cam_obj = bpy.data.objects.new('Cam', cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    views = [
        # Closeup right horn+lever+lid (looking from +X, +Y, +Z above/front so servo body doesn't block horn!)
        (f'{mode}_TR_horn_lever.png', (0.095, 0.045, 0.045), (0.054, 0.025, 0.01)),
        (f'{mode}_TR_horn_hub.png', (0.090, 0.005, 0.045), (0.056, 0.020, 0.005)),
        (f'{mode}_TL_horn_lever.png', (-0.095, 0.045, 0.045), (-0.054, 0.025, 0.01)),
    ]
    if mode == 'raw':
        views.append((f'{mode}_R_inside.png', (-0.01, 0.025, 0.01), (0.055, 0.025, 0.01)))
        views.append((f'{mode}_L_inside.png', (0.01, 0.025, 0.01), (-0.055, 0.025, 0.01)))

    for fname, pos, target in views:
        cam_obj.location = mathutils.Vector(pos)
        direction = mathutils.Vector(target) - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.abspath(f'VirtualHead/scripts/renders/{fname}')
        bpy.ops.render.render(write_still=True)

render_inside('raw')
render_inside('glb')
