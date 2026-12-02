import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

def get_stats(obj_name):
    o = bpy.data.objects.get(obj_name)
    if not o:
        return f"{obj_name}: NOT FOUND"
    verts = [o.matrix_world @ v.co for v in o.data.vertices]
    c = sum(verts, mathutils.Vector((0,0,0))) / len(verts)
    min_v = mathutils.Vector((min(v.x for v in verts), min(v.y for v in verts), min(v.z for v in verts)))
    max_v = mathutils.Vector((max(v.x for v in verts), max(v.y for v in verts), max(v.z for v in verts)))
    size = max_v - min_v
    return f"{obj_name:24} | Center: ({c.x:+.4f}, {c.y:+.4f}, {c.z:+.4f}) | BBox: ({size.x:.4f}, {size.y:.4f}, {size.z:.4f})"

print("=== JAW & SUSPENSION ===")
for n in ['JawBase', 'JawLink', 'Part 33', 'M4 Shoulder SSHE-M4-5-5-A2.002', 'M4 Shoulder SSHE-M4-5-5-A2.003']:
    print(get_stats(n))

print("=== MOUTH CORNERS (LEFT) ===")
for n in ['Part 29', 'Part 27', 'Part 28', 'Part 30', 'Part 31', 'Part 32', 'M3 Shoulder.012', 'M3 Shoulder.011', 'M3 Shoulder.010', 'M3 Shoulder.009']:
    print(get_stats(n))

print("=== MOUTH CORNERS (RIGHT) ===")
for n in ['Part 40', 'Part 38', 'Part 39', 'Part 41', 'Part 42', 'Part 43', 'M3 Shoulder.003', 'M3 Shoulder.002', 'M3 Shoulder.001', 'M3 Shoulder']:
    print(get_stats(n))

print("=== BROWS ===")
for n in ['Part 2', 'Part 2.001', 'Part 2.002', 'Part 2.003', 'Part 3', 'Part 3.001', 'Part 3.002', 'Part 3.003']:
    print(get_stats(n))

print("=== LIPS & TONGUE ===")
for n in ['UpperLeftLip', 'ULLLinkA', 'ULLLinkB', 'Part 34', 'Part 35', 'Part 36', 'LowerLeftLip', 'Part 37', 'Part 21', 'Part 20']:
    print(get_stats(n))

print("=== EYELIDS & SERVOS ===")
for n in ['4xTopLidHorn', '4xTopLidHorn.001', '4xTopLidHorn.002', '4xTopLidHorn.003', '2xTopLidLever', '2xTopLidLever.001', '2xBottomLidLever', '2xBottomLidLever.001', 'LidTR', 'LidTR.001', 'LidBR', 'LidBR.001']:
    print(get_stats(n))
