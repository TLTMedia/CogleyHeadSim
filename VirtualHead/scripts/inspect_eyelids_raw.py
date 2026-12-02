import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

lid_objs = [
    '4xTopLidHorn', '4xTopLidHorn.001', '4xTopLidHorn.002', '4xTopLidHorn.003',
    '2xTopLidLever', '2xTopLidLever.001',
    '2xBottomLidLever', '2xBottomLidLever.001', '2xBottomLidLever.002',
    'LidTR', 'LidTR.001', 'LidBR', 'LidBR.001'
]

print("=== RAW CAD EYELID OBJECTS ===")
for name in lid_objs:
    o = bpy.data.objects.get(name)
    if not o:
        print(f"{name:22}: NOT FOUND")
        continue
    verts = [o.matrix_world @ v.co for v in o.data.vertices]
    c = sum(verts, mathutils.Vector((0,0,0))) / len(verts)
    min_x, max_x = min(v.x for v in verts), max(v.x for v in verts)
    min_y, max_y = min(v.y for v in verts), max(v.y for v in verts)
    min_z, max_z = min(v.z for v in verts), max(v.z for v in verts)
    print(f"{name:22}: Center=({c.x:+.4f}, {c.y:+.4f}, {c.z:+.4f}) | X=[{min_x:+.4f}, {max_x:+.4f}] Y=[{min_y:+.4f}, {max_y:+.4f}] Z=[{min_z:+.4f}, {max_z:+.4f}]")

print("\n=== RAW CAD SERVOS ===")
servos = [o for o in bpy.data.objects if 'sg90' in o.name.lower()]
for s in servos:
    verts = [s.matrix_world @ v.co for v in s.data.vertices]
    c = sum(verts, mathutils.Vector((0,0,0))) / len(verts)
    print(f"{s.name:22}: Center=({c.x:+.4f}, {c.y:+.4f}, {c.z:+.4f})")
