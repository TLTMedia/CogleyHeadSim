import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

horns = [
    'Part 3', 'Part 3.001', 'Part 3.002', 'Part 3.003',
    'Part 31', 'Part 32', 'Part 42', 'Part 43',
    '4xTopLidHorn', '4xTopLidHorn.001', '4xTopLidHorn.002', '4xTopLidHorn.003',
    'JawLink', 'Part 33'
]

print("=== SERVO HORN AXES & PINS ===")
for h_name in horns:
    o = bpy.data.objects.get(h_name)
    if not o: continue
    verts = [o.matrix_world @ v.co for v in o.data.vertices]
    c = sum(verts, mathutils.Vector((0,0,0))) / len(verts)
    # Find cylindrical hole or extreme points
    # Let's inspect min and max along each axis
    xs = [v.x for v in verts]
    ys = [v.y for v in verts]
    zs = [v.z for v in verts]
    print(f"{h_name:20}: Center=({c.x:+.4f}, {c.y:+.4f}, {c.z:+.4f}) | X=[{min(xs):+.4f}, {max(xs):+.4f}], Y=[{min(ys):+.4f}, {max(ys):+.4f}], Z=[{min(zs):+.4f}, {max(zs):+.4f}]")
