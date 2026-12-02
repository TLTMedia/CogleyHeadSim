import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

levers = ['2xTopLidLever', '2xTopLidLever.001', '2xBottomLidLever', '2xBottomLidLever.001', '2xBottomLidLever.002']

for name in levers:
    o = bpy.data.objects.get(name)
    verts = [o.matrix_world @ v.co for v in o.data.vertices]
    c = sum(verts, mathutils.Vector((0,0,0))) / len(verts)
    print(f"\n{name} ({len(verts)} verts):")
    print(f"  Center: ({c.x:+.4f}, {c.y:+.4f}, {c.z:+.4f})")
    print(f"  X span: [{min(v.x for v in verts):+.4f}, {max(v.x for v in verts):+.4f}]")
    print(f"  Y span: [{min(v.y for v in verts):+.4f}, {max(v.y for v in verts):+.4f}]")
    print(f"  Z span: [{min(v.z for v in verts):+.4f}, {max(v.z for v in verts):+.4f}]")

# Also let's check distance between 2xBottomLidLever.001 and 2xBottomLidLever.002
v1 = [bpy.data.objects['2xBottomLidLever.001'].matrix_world @ v.co for v in bpy.data.objects['2xBottomLidLever.001'].data.vertices]
v2 = [bpy.data.objects['2xBottomLidLever.002'].matrix_world @ v.co for v in bpy.data.objects['2xBottomLidLever.002'].data.vertices]
c1 = sum(v1, mathutils.Vector((0,0,0))) / len(v1)
c2 = sum(v2, mathutils.Vector((0,0,0))) / len(v2)
print(f"\nDisplacement between 2xBottomLidLever.001 and .002: ({(c2-c1).x*1000:.2f}mm, {(c2-c1).y*1000:.2f}mm, {(c2-c1).z*1000:.2f}mm)")
print(f"Distance: {(c2-c1).length*1000:.2f}mm")
