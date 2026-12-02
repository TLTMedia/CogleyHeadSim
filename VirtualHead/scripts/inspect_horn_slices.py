import bpy
import bmesh
import mathutils
import os

os.makedirs("VirtualHead/scripts/renders", exist_ok=True)

def find_hole_or_pin_centers_detailed(obj_name):
    obj = bpy.data.objects[obj_name]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)

    # Check cylinder-like ring loops by finding coplanar circular boundary/manifold loops or sharp edges
    # Actually let's inspect the geometry directly by printing slices in Y/Z or fitting circles to edges of fixed X
    verts = [v.co for v in bm.verts]
    bm.free()
    return verts

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

# Let's check ALL cylindrical / circular features of:
# SG90.004, 4xTopLidHorn.003, 2xTopLidLever, LidBR
# SG90.002, 4xTopLidHorn.002, 2xTopLidLever.001, LidBR.001

def find_spline_center(servo_obj):
    # SG90 gear teeth/spline cylinder is at the outermost X vertices!
    vs = [servo_obj.matrix_world @ v.co for v in servo_obj.data.vertices]
    is_pos = sum(v.x for v in vs)/len(vs) > 0
    max_x = max(v.x for v in vs) if is_pos else min(v.x for v in vs)
    # Outer face vertices within 0.5mm of max_x
    face_vs = [v for v in vs if abs(v.x - max_x) < 0.0005]
    # Note: spline teeth tip circle is symmetric around spline axis
    yc = 0.5 * (min(v.y for v in face_vs) + max(v.y for v in face_vs))
    zc = 0.5 * (min(v.z for v in face_vs) + max(v.z for v in face_vs))
    return mathutils.Vector((max_x, yc, zc)), face_vs

def find_horn_features(horn_obj):
    # A TopLidHorn has two axes:
    # 1) Spline socket (cylinder axis along X)
    # 2) Drive pin (cylinder axis along X at the other end of the horn arm)
    vs = [horn_obj.matrix_world @ v.co for v in horn_obj.data.vertices]
    # Let's bin vertices by Z every 1mm and print Y bounds & X bounds!
    print(f"  [{horn_obj.name}] Z-slices (1mm):")
    z_min = int(min(v.z for v in vs)*1000)
    z_max = int(max(v.z for v in vs)*1000) + 1
    for z in range(z_min, z_max, 2):
        pts = [v for v in vs if z/1000 <= v.z < (z+2)/1000]
        if pts:
            print(f"    Z=[{z:3d},{z+2:3d}] n={len(pts):3d}: X=[{min(p.x for p in pts)*1000:5.2f},{max(p.x for p in pts)*1000:5.2f}] Y=[{min(p.y for p in pts)*1000:5.2f},{max(p.y for p in pts)*1000:5.2f}]")

for s_name, h_name in [
    ('SG90.004', '4xTopLidHorn.003'),
    ('SG90.002', '4xTopLidHorn.002'),
    ('SG90.003', '4xTopLidHorn.001'),
    ('SG90.005', '4xTopLidHorn'),
]:
    sc, _ = find_spline_center(bpy.data.objects[s_name])
    print(f"\nServo {s_name} spline tip center: ({sc.x*1000:.2f}, {sc.y*1000:.2f}, {sc.z*1000:.2f}) mm")
    find_horn_features(bpy.data.objects[h_name])
