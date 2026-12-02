import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

horns = {
    'TR': '4xTopLidHorn.003',
    'TL': '4xTopLidHorn.002',
    'BR': '4xTopLidHorn.001',
    'BL': '4xTopLidHorn'
}

servos = {
    'TR': 'SG90.004',
    'TL': 'SG90.002',
    'BR': 'SG90.003',
    'BL': 'SG90.005'
}

print("="*60)
print("HORN VS SERVO ALIGNMENT IN RAW CAD")
print("="*60)

for side in ['TR', 'TL', 'BR', 'BL']:
    h = bpy.data.objects[horns[side]]
    s = bpy.data.objects[servos[side]]
    h_verts = [h.matrix_world @ v.co for v in h.data.vertices]
    s_verts = [s.matrix_world @ v.co for v in s.data.vertices]

    hc = sum(h_verts, mathutils.Vector((0,0,0))) / len(h_verts)
    sc = sum(s_verts, mathutils.Vector((0,0,0))) / len(s_verts)

    print(f"\n--- SIDE {side} ---")
    print(f"  Horn: {horns[side]}")
    print(f"    Bounds X: [{min(v.x for v in h_verts)*1000:6.2f}, {max(v.x for v in h_verts)*1000:6.2f}] mm")
    print(f"    Bounds Y: [{min(v.y for v in h_verts)*1000:6.2f}, {max(v.y for v in h_verts)*1000:6.2f}] mm")
    print(f"    Bounds Z: [{min(v.z for v in h_verts)*1000:6.2f}, {max(v.z for v in h_verts)*1000:6.2f}] mm")
    print(f"  Servo: {servos[side]}")
    print(f"    Bounds X: [{min(v.x for v in s_verts)*1000:6.2f}, {max(v.x for v in s_verts)*1000:6.2f}] mm")
    print(f"    Bounds Y: [{min(v.y for v in s_verts)*1000:6.2f}, {max(v.y for v in s_verts)*1000:6.2f}] mm")
    print(f"    Bounds Z: [{min(v.z for v in s_verts)*1000:6.2f}, {max(v.z for v in s_verts)*1000:6.2f}] mm")
