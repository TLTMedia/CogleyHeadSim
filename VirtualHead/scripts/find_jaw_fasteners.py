import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

fasteners = [o for o in bpy.data.objects if any(k in o.name.lower() for k in ['shoulder', 'screw', 'washer'])]

for target_name in ['JawLink', 'Part 33', 'JawBase']:
    target = bpy.data.objects.get(target_name)
    if not target: continue
    t_verts = [target.matrix_world @ v.co for v in target.data.vertices]
    t_center = sum(t_verts, mathutils.Vector((0,0,0))) / len(t_verts)
    print(f"\n--- Fasteners near {target_name} ---")
    for f in fasteners:
        f_verts = [f.matrix_world @ v.co for v in f.data.vertices]
        f_center = sum(f_verts, mathutils.Vector((0,0,0))) / len(f_verts)
        min_dist = min((v - f_center).length for v in t_verts)
        if min_dist < 0.008:
            print(f" {f.name:45}: center=({f_center.x:+.4f}, {f_center.y:+.4f}, {f_center.z:+.4f}), dist={min_dist*1000:.1f}mm")
