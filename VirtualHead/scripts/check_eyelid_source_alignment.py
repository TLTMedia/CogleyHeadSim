import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

horns = ['4xTopLidHorn', '4xTopLidHorn.001', '4xTopLidHorn.002', '4xTopLidHorn.003']
levers = ['2xTopLidLever', '2xTopLidLever.001', '2xBottomLidLever', '2xBottomLidLever.001', '2xBottomLidLever.002']
servos = ['SG90.002', 'SG90.003', 'SG90.004', 'SG90.005']
lids = ['LidTR', 'LidTR.001', 'LidBR', 'LidBR.001']

print("=== DISTANCE FROM HORNS TO SERVOS IN SOURCE OBJ ===")
for h_name in horns:
    h = bpy.data.objects.get(h_name)
    h_verts = [h.matrix_world @ v.co for v in h.data.vertices]
    print(f"\n--- {h_name} ---")
    for s_name in servos:
        s = bpy.data.objects.get(s_name)
        s_verts = [s.matrix_world @ v.co for v in s.data.vertices]
        min_d = min((v1 - v2).length for v1 in h_verts[::5] for v2 in s_verts[::20])
        print(f"  to {s_name}: {min_d*1000:.2f} mm")

print("\n=== DISTANCE FROM HORNS TO LEVERS IN SOURCE OBJ ===")
for h_name in horns:
    h = bpy.data.objects.get(h_name)
    h_verts = [h.matrix_world @ v.co for v in h.data.vertices]
    print(f"\n--- {h_name} ---")
    for l_name in levers:
        l = bpy.data.objects.get(l_name)
        l_verts = [l.matrix_world @ v.co for v in l.data.vertices]
        min_d = min((v1 - v2).length for v1 in h_verts[::3] for v2 in l_verts[::3])
        print(f"  to {l_name}: {min_d*1000:.2f} mm")

print("\n=== DISTANCE FROM LEVERS TO LIDS IN SOURCE OBJ ===")
for l_name in levers:
    l = bpy.data.objects.get(l_name)
    l_verts = [l.matrix_world @ v.co for v in l.data.vertices]
    print(f"\n--- {l_name} ---")
    for d_name in lids:
        d = bpy.data.objects.get(d_name)
        d_verts = [d.matrix_world @ v.co for v in d.data.vertices]
        min_d = min((v1 - v2).length for v1 in l_verts[::3] for v2 in d_verts[::5])
        print(f"  to {d_name}: {min_d*1000:.2f} mm")
