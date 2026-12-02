import bpy
import bmesh
import mathutils
import math

def inspect_obj_detail(obj):
    verts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    print(f"  {obj.name}: verts={len(verts)}")
    print(f"    X: [{min(v.x for v in verts)*1000:7.2f}, {max(v.x for v in verts)*1000:7.2f}] mm")
    print(f"    Y: [{min(v.y for v in verts)*1000:7.2f}, {max(v.y for v in verts)*1000:7.2f}] mm")
    print(f"    Z: [{min(v.z for v in verts)*1000:7.2f}, {max(v.z for v in verts)*1000:7.2f}] mm")

# 1. Inspect RAW OBJ
bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

print("=== RAW OBJ INSPECTION ===")
for name in [
    'SG90.004', '4xTopLidHorn.003', '2xTopLidLever', 'LidBR',
    'SG90.002', '4xTopLidHorn.002', '2xTopLidLever.001', 'LidBR.001',
    'SG90.003', '4xTopLidHorn.001', '2xBottomLidLever', 'LidTR',
    'SG90.005', '4xTopLidHorn', '2xBottomLidLever.001', 'LidTR.001', '2xBottomLidLever.002'
]:
    o = bpy.data.objects.get(name)
    if o: inspect_obj_detail(o)

# Let's profile 4xTopLidHorn.003 and 2xTopLidLever by Y and Z slices!
print("\n=== PROFILE OF 4xTopLidHorn.003 (TR) IN RAW OBJ ===")
h = bpy.data.objects['4xTopLidHorn.003']
hv = [h.matrix_world @ v.co for v in h.data.vertices]
for z_bin in range(-1, 23, 3):
    pts = [v for v in hv if z_bin <= v.z*1000 < z_bin+3]
    if pts:
        print(f"  Z=[{z_bin:2d},{z_bin+3:2d}]mm: n={len(pts):4d}, X=[{min(p.x for p in pts)*1000:5.2f},{max(p.x for p in pts)*1000:5.2f}], Y=[{min(p.y for p in pts)*1000:5.2f},{max(p.y for p in pts)*1000:5.2f}]")

print("\n=== PROFILE OF 2xTopLidLever (TR) IN RAW OBJ ===")
l = bpy.data.objects['2xTopLidLever']
lv = [l.matrix_world @ v.co for v in l.data.vertices]
for y_bin in range(18, 72, 6):
    pts = [v for v in lv if y_bin <= v.y*1000 < y_bin+6]
    if pts:
        print(f"  Y=[{y_bin:2d},{y_bin+6:2d}]mm: n={len(pts):4d}, X=[{min(p.x for p in pts)*1000:5.2f},{max(p.x for p in pts)*1000:5.2f}], Z=[{min(p.z for p in pts)*1000:5.2f},{max(p.z for p in pts)*1000:5.2f}]")

print("\n=== PROFILE OF 4xTopLidHorn.002 (TL) IN RAW OBJ ===")
h2 = bpy.data.objects['4xTopLidHorn.002']
h2v = [h2.matrix_world @ v.co for v in h2.data.vertices]
for z_bin in range(-1, 23, 3):
    pts = [v for v in h2v if z_bin <= v.z*1000 < z_bin+3]
    if pts:
        print(f"  Z=[{z_bin:2d},{z_bin+3:2d}]mm: n={len(pts):4d}, X=[{min(p.x for p in pts)*1000:5.2f},{max(p.x for p in pts)*1000:5.2f}], Y=[{min(p.y for p in pts)*1000:5.2f},{max(p.y for p in pts)*1000:5.2f}]")

print("\n=== PROFILE OF 2xTopLidLever.001 (TL) IN RAW OBJ ===")
l2 = bpy.data.objects['2xTopLidLever.001']
l2v = [l2.matrix_world @ v.co for v in l2.data.vertices]
for y_bin in range(12, 66, 6):
    pts = [v for v in l2v if y_bin <= v.y*1000 < y_bin+6]
    if pts:
        print(f"  Y=[{y_bin:2d},{y_bin+6:2d}]mm: n={len(pts):4d}, X=[{min(p.x for p in pts)*1000:5.2f},{max(p.x for p in pts)*1000:5.2f}], Z=[{min(p.z for p in pts)*1000:5.2f},{max(p.z for p in pts)*1000:5.2f}]")

# Also check SG90.004 shaft! Where is the gear shaft of SG90.004?
print("\n=== PROFILE OF SG90.004 (TR SERVO) OUTER X FACE (X > 52mm) ===")
s = bpy.data.objects['SG90.004']
sv = [s.matrix_world @ v.co for v in s.data.vertices if (s.matrix_world @ v.co).x > 0.052]
for z_bin in range(-10, 12, 2):
    pts = [v for v in sv if z_bin <= v.z*1000 < z_bin+2]
    if pts:
        print(f"  Z=[{z_bin:3d},{z_bin+2:3d}]mm: n={len(pts):4d}, X=[{min(p.x for p in pts)*1000:5.2f},{max(p.x for p in pts)*1000:5.2f}], Y=[{min(p.y for p in pts)*1000:5.2f},{max(p.y for p in pts)*1000:5.2f}]")
