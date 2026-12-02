import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

shells = ['LidBR', 'LidBR.001', 'LidTR', 'LidTR.001']

for s in shells:
    obj = bpy.data.objects[s]
    verts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    xs = [v.x for v in verts]
    ys = [v.y for v in verts]
    zs = [v.z for v in verts]
    print(f"\n{s}:")
    print(f"  X: [{min(xs)*1000:7.2f}, {max(xs)*1000:7.2f}] mm")
    print(f"  Y: [{min(ys)*1000:7.2f}, {max(ys)*1000:7.2f}] mm")
    print(f"  Z: [{min(zs)*1000:7.2f}, {max(zs)*1000:7.2f}] mm")
    c = sum(verts, mathutils.Vector((0,0,0))) / len(verts)
    print(f"  Center: ({c.x*1000:7.2f}, {c.y*1000:7.2f}, {c.z*1000:7.2f}) mm")
