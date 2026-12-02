import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

def find_rod_ends(rod_name):
    h = bpy.data.objects.get(rod_name)
    verts = [h.matrix_world @ v.co for v in h.data.vertices]
    c = sum(verts, mathutils.Vector((0,0,0))) / len(verts)
    v1 = max(verts, key=lambda v: (v - c).length)
    v2 = max(verts, key=lambda v: -(v - c).dot(v1 - c))
    cluster1 = [v for v in verts if (v - v1).length < 0.005]
    cluster2 = [v for v in verts if (v - v2).length < 0.005]
    c1 = sum(cluster1, mathutils.Vector((0,0,0))) / len(cluster1)
    c2 = sum(cluster2, mathutils.Vector((0,0,0))) / len(cluster2)
    print(f"{rod_name:10}: End1=({c1.x:+.4f}, {c1.y:+.4f}, {c1.z:+.4f}) | End2=({c2.x:+.4f}, {c2.y:+.4f}, {c2.z:+.4f}) | Length={(c1-c2).length*1000:.1f}mm")

for r in ['Part 27', 'Part 28', 'Part 38', 'Part 39']:
    find_rod_ends(r)
