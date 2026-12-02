import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

# Inspect all 4 eyelid servos and 4 horns
horns = {
    '4xTopLidHorn': 'Horn_Lid_BL (Left Lower)',
    '4xTopLidHorn.001': 'Horn_Lid_BR (Right Lower)',
    '4xTopLidHorn.002': 'Horn_Lid_TL (Left Upper)',
    '4xTopLidHorn.003': 'Horn_Lid_TR (Right Upper)',
}

servos = {
    'SG90.002': 'Left Upper Servo',
    'SG90.005': 'Left Lower Servo',
    'SG90.004': 'Right Upper Servo',
    'SG90.003': 'Right Lower Servo',
}

print("=== DETAILED ALIGNMENT IN SOURCE CAD OBJ ===")
for h_name, h_desc in horns.items():
    h = bpy.data.objects.get(h_name)
    h_verts = [h.matrix_world @ v.co for v in h.data.vertices]
    h_c = sum(h_verts, mathutils.Vector((0,0,0))) / len(h_verts)
    print(f"\n{h_name} [{h_desc}]: Center=({h_c.x:+.4f}, {h_c.y:+.4f}, {h_c.z:+.4f})")
    
    # Find closest servo
    for s_name, s_desc in servos.items():
        s = bpy.data.objects.get(s_name)
        s_verts = [s.matrix_world @ v.co for v in s.data.vertices]
        s_c = sum(s_verts, mathutils.Vector((0,0,0))) / len(s_verts)
        # Find minimum distance between any vertex of horn and any vertex of servo
        d_min = min((v1 - v2).length for v1 in h_verts[::4] for v2 in s_verts[::10])
        # Find distance between horn spline and servo shaft
        if d_min < 0.005:
            print(f"  --> MOUNTED ON {s_name} [{s_desc}]! Min surface dist: {d_min*1000:.2f} mm")

    # Find closest lever
    for l_name in ['2xTopLidLever', '2xTopLidLever.001', '2xBottomLidLever', '2xBottomLidLever.001', '2xBottomLidLever.002']:
        l = bpy.data.objects.get(l_name)
        l_verts = [l.matrix_world @ v.co for v in l.data.vertices]
        d_min = min((v1 - v2).length for v1 in h_verts[::4] for v2 in l_verts[::4])
        if d_min < 0.005:
            print(f"  --> CONNECTED TO LEVER {l_name}! Min pin dist: {d_min*1000:.2f} mm")
