import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

def get_bbox(obj):
    return [obj.matrix_world @ mathutils.Vector(c) for c in obj.bound_box]

def get_center(obj):
    return sum([obj.matrix_world @ v.co for v in obj.data.vertices], mathutils.Vector((0,0,0))) / len(obj.data.vertices)

print("--- JAW ANALYSIS ---")
for name in ['JawBase', 'JawLink', 'Part 33']:
    o = bpy.data.objects.get(name)
    if o:
        c = get_center(o)
        print(f"{name:15}: Center ({c.x:+.4f}, {c.y:+.4f}, {c.z:+.4f}), Verts: {len(o.data.vertices)}")

print("--- CORNER LEFT ANALYSIS ---")
for name in ['Part 29', 'Part 27', 'Part 28', 'Part 30', 'Part 31', 'Part 32', 'ULLLinkA', 'ULLLinkB']:
    o = bpy.data.objects.get(name)
    if o:
        c = get_center(o)
        print(f"{name:15}: Center ({c.x:+.4f}, {c.y:+.4f}, {c.z:+.4f}), Verts: {len(o.data.vertices)}")

print("--- CORNER RIGHT ANALYSIS ---")
for name in ['Part 40', 'Part 38', 'Part 39', 'Part 41', 'Part 42', 'Part 43', 'Part 35', 'Part 36']:
    o = bpy.data.objects.get(name)
    if o:
        c = get_center(o)
        print(f"{name:15}: Center ({c.x:+.4f}, {c.y:+.4f}, {c.z:+.4f}), Verts: {len(o.data.vertices)}")

print("--- BROW ANALYSIS ---")
for name in ['Part 2', 'Part 2.001', 'Part 2.002', 'Part 2.003', 'Part 3', 'Part 3.001', 'Part 3.002', 'Part 3.003']:
    o = bpy.data.objects.get(name)
    if o:
        c = get_center(o)
        print(f"{name:15}: Center ({c.x:+.4f}, {c.y:+.4f}, {c.z:+.4f}), Verts: {len(o.data.vertices)}")
