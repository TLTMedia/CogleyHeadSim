import bpy
import mathutils
import os

os.makedirs("VirtualHead/scripts/renders", exist_ok=True)

def render_views(mode):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if mode == 'raw':
        obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
        bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')
        # Color code the relevant parts so they stand out!
        colors = {
            '4xTopLidHorn.003': (1.0, 0.2, 0.2, 1.0), # Red: Horn TR
            '2xTopLidLever': (0.2, 1.0, 0.2, 1.0),    # Green: Lever TR
            'LidBR': (0.2, 0.6, 1.0, 1.0),            # Blue: Lid TR
            'SG90.004': (1.0, 0.8, 0.1, 1.0),         # Yellow: Servo TR
            '4xTopLidHorn.002': (1.0, 0.2, 0.2, 1.0),
            '2xTopLidLever.001': (0.2, 1.0, 0.2, 1.0),
            'LidBR.001': (0.2, 0.6, 1.0, 1.0),
            'SG90.002': (1.0, 0.8, 0.1, 1.0),
            '4xTopLidHorn.001': (1.0, 0.5, 0.1, 1.0),
            '2xBottomLidLever': (0.1, 0.8, 0.8, 1.0),
            'LidTR': (0.5, 0.5, 1.0, 1.0),
            'SG90.003': (1.0, 0.8, 0.1, 1.0),
        }
        hide_names = ['Base', 'Part 1', 'JawBase']
        # Hide outer shell/skull base only? No, keep Skull visible but semi-transparent or hide Base so we see right through to the linkage!
        for obj in bpy.data.objects:
            if obj.type != 'MESH': continue
            if obj.name in colors:
                mat = bpy.data.materials.new(name="M_" + obj.name)
                mat.diffuse_color = colors[obj.name]
                obj.data.materials.clear()
                obj.data.materials.append(mat)
            elif obj.name.startswith('Base'):
                obj.hide_render = True
            else:
                mat = bpy.data.materials.new(name="M_gray")
                mat.diffuse_color = (0.3, 0.3, 0.35, 1.0)
                obj.data.materials.clear()
                obj.data.materials.append(mat)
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
        }
        for obj in bpy.data.objects:
            if obj.type != 'MESH': continue
            if obj.name in colors:
                mat = bpy.data.materials.new(name="M_" + obj.name)
                mat.diffuse_color = colors[obj.name]
                obj.data.materials.clear()
                obj.data.materials.append(mat)
            # In GLB, Skull_Static_Frame contains Base AND SG90 servos! Don't hide it, let's view from outside (+X side)!

    # Setup Workbench renderer (fast & super crisp for CAD geometry!)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.show_cavity = True
    scene.render.resolution_x = 1000
    scene.render.resolution_y = 800

    # Camera looking at Right side linkage TR & BR from +X, slightly +Y and +Z
    cam_data = bpy.data.cameras.new('Cam')
    cam_obj = bpy.data.objects.new('Cam', cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    views = [
        # Right side closeup of Horn_Lid_TR + Lever_Lid_TR + Servo
        (f'{mode}_TR_side.png', (0.14, 0.03, 0.01), (0.053, 0.03, 0.01)),
        (f'{mode}_TR_angle.png', (0.11, -0.02, 0.05), (0.053, 0.035, 0.01)),
        (f'{mode}_TR_top.png', (0.053, 0.035, 0.09), (0.053, 0.035, 0.01)),
        # Left side closeup of Horn_Lid_TL + Lever_Lid_TL + Servo
        (f'{mode}_TL_side.png', (-0.14, 0.03, 0.01), (-0.053, 0.03, 0.01)),
        (f'{mode}_TL_angle.png', (-0.11, -0.02, 0.05), (-0.053, 0.035, 0.01)),
    ]

    for fname, pos, target in views:
        cam_obj.location = mathutils.Vector(pos)
        direction = mathutils.Vector(target) - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.abspath(f'VirtualHead/scripts/renders/{fname}')
        bpy.ops.render.render(write_still=True)

render_views('raw')
render_views('glb')
print("Rendered all views!")
