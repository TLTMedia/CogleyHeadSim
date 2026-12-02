import bpy
import mathutils
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

print("=== ALL SERVO OBJECTS IN RAW CAD ===")
for o in sorted(bpy.data.objects, key=lambda x: x.name):
    if any(k in o.name.lower() for k in ['sg90', 'mg90', 'mg996', 'servo']):
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        c = sum(vs, mathutils.Vector((0,0,0))) / len(vs)
        print(f"  {o.name:28}: center=({c.x*1000:6.1f}, {c.y*1000:6.1f}, {c.z*1000:6.1f})mm | X:[{min(v.x for v in vs)*1000:5.1f},{max(v.x for v in vs)*1000:5.1f}] Y:[{min(v.y for v in vs)*1000:5.1f},{max(v.y for v in vs)*1000:5.1f}] Z:[{min(v.z for v in vs)*1000:5.1f},{max(v.z for v in vs)*1000:5.1f}]")

print("\n=== ALL HORN / LEVER / LINK / EYELID / BROW / LIP OBJECTS IN RAW CAD ===")
for o in sorted(bpy.data.objects, key=lambda x: x.name):
    if any(k in o.name.lower() for k in ['horn', 'lever', 'lid', 'lip', 'jaw', 'part ']):
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        c = sum(vs, mathutils.Vector((0,0,0))) / len(vs)
        print(f"  {o.name:28}: n={len(vs):5d} | center=({c.x*1000:6.1f}, {c.y*1000:6.1f}, {c.z*1000:6.1f})mm | X:[{min(v.x for v in vs)*1000:5.1f},{max(v.x for v in vs)*1000:5.1f}] Y:[{min(v.y for v in vs)*1000:5.1f},{max(v.y for v in vs)*1000:5.1f}] Z:[{min(v.z for v in vs)*1000:5.1f},{max(v.z for v in vs)*1000:5.1f}]")
