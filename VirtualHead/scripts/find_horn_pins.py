import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

# Let's find the exact cylinder center for Part 31, 32, 42, 43, Part 3 series
def find_spline_and_pin(horn_name):
    h = bpy.data.objects.get(horn_name)
    verts = [h.matrix_world @ v.co for v in h.data.vertices]
    c = sum(verts, mathutils.Vector((0,0,0))) / len(verts)
    # The horn has two circular hubs/holes: one large (spline, 4.8mm dia) and one small (pin, 1.5mm dia)
    # Let's compute average radius of vertices near both ends
    v1 = max(verts, key=lambda v: (v - c).length)
    v2 = max(verts, key=lambda v: -(v - c).dot(v1 - c))
    
    # Cluster around v1 and v2
    cluster1 = [v for v in verts if (v - v1).length < 0.006]
    cluster2 = [v for v in verts if (v - v2).length < 0.006]
    c1 = sum(cluster1, mathutils.Vector((0,0,0))) / len(cluster1)
    c2 = sum(cluster2, mathutils.Vector((0,0,0))) / len(cluster2)
    
    # The spline has thicker cross-section (more vertices and larger diameter)
    spline, pin = (c1, c2) if len(cluster1) > len(cluster2) else (c2, c1)
    print(f"{horn_name:15}: Spline Center=({spline.x:+.4f}, {spline.y:+.4f}, {spline.z:+.4f}) | Pin Center=({pin.x:+.4f}, {pin.y:+.4f}, {pin.z:+.4f}) | Arm Length={(spline-pin).length*1000:.1f}mm")

for h in ['Part 31', 'Part 32', 'Part 42', 'Part 43', 'Part 3', 'Part 3.001', 'Part 3.002', 'Part 3.003']:
    find_spline_and_pin(h)
