import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

for h_name in ['4xTopLidHorn', '4xTopLidHorn.001', '4xTopLidHorn.002', '4xTopLidHorn.003']:
    h = bpy.data.objects.get(h_name)
    verts = [h.matrix_world @ v.co for v in h.data.vertices]
    c = sum(verts, mathutils.Vector((0,0,0))) / len(verts)
    v1 = max(verts, key=lambda v: (v - c).length)
    v2 = max(verts, key=lambda v: -(v - c).dot(v1 - c))
    cluster1 = [v for v in verts if (v - v1).length < 0.005]
    cluster2 = [v for v in verts if (v - v2).length < 0.005]
    c1 = sum(cluster1, mathutils.Vector((0,0,0))) / len(cluster1)
    c2 = sum(cluster2, mathutils.Vector((0,0,0))) / len(cluster2)
    spline, pin = (c1, c2) if len(cluster1) > len(cluster2) else (c2, c1)
    print(f"{h_name:18}: Spline Center=({spline.x:+.4f}, {spline.y:+.4f}, {spline.z:+.4f}) | Pin Center=({pin.x:+.4f}, {pin.y:+.4f}, {pin.z:+.4f})")
