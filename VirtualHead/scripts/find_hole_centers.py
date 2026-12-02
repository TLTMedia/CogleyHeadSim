import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

# Analyze Part 31, Part 32, Part 27, Part 28, Part 29
def analyze_holes(obj_name):
    o = bpy.data.objects.get(obj_name)
    if not o: return
    # Find connected components or extreme ends
    verts = [o.matrix_world @ v.co for v in o.data.vertices]
    # Find two ends along principal axis
    c = sum(verts, mathutils.Vector((0,0,0))) / len(verts)
    # PCA or find furthest vertices from center
    v_furthest = max(verts, key=lambda v: (v - c).length)
    v_opposite = max(verts, key=lambda v: -(v - c).dot(v_furthest - c))
    print(f"\n{obj_name} (center {c.x:.4f}, {c.y:.4f}, {c.z:.4f}):")
    print(f" End 1: ({v_furthest.x:.4f}, {v_furthest.y:.4f}, {v_furthest.z:.4f})")
    print(f" End 2: ({v_opposite.x:.4f}, {v_opposite.y:.4f}, {v_opposite.z:.4f})")

for n in ['Part 31', 'Part 32', 'Part 27', 'Part 28', 'Part 29', 'JawLink', 'Part 33', 'Part 3', 'Part 2']:
    analyze_holes(n)
