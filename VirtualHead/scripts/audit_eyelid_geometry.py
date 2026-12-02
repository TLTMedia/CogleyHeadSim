import bpy
import bmesh
import mathutils
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

def exact_bbox_of_region(obj, pred):
    vs = [obj.matrix_world @ v.co for v in obj.data.vertices]
    sub = [v for v in vs if pred(v)]
    if not sub:
        return None
    return mathutils.Vector((
        0.5 * (min(v.x for v in sub) + max(v.x for v in sub)),
        0.5 * (min(v.y for v in sub) + max(v.y for v in sub)),
        0.5 * (min(v.z for v in sub) + max(v.z for v in sub)),
    )), (
        max(v.x for v in sub) - min(v.x for v in sub),
        max(v.y for v in sub) - min(v.y for v in sub),
        max(v.z for v in sub) - min(v.z for v in sub),
    ), len(sub)

print("="*70)
print("1. EXACT EYELID SERVO SPLINES (X-AXIS CYLINDERS)")
print("="*70)
for s_name, is_pos in [('SG90.004', True), ('SG90.002', False), ('SG90.003', True), ('SG90.005', False)]:
    obj = bpy.data.objects[s_name]
    vs = [obj.matrix_world @ v.co for v in obj.data.vertices]
    ext_x = max(v.x for v in vs) if is_pos else min(v.x for v in vs)
    c, sz, n = exact_bbox_of_region(obj, lambda v: abs(v.x - ext_x) < 0.0005)
    print(f"  {s_name:10}: Spline outer tip at X={ext_x*1000:6.2f}mm | Center YZ=({c.y*1000:6.2f}, {c.z*1000:6.2f})mm | Dia=({sz[1]*1000:.2f}, {sz[2]*1000:.2f})mm")

print("\n" + "="*70)
print("2. EXACT EYELID HORN HUBS & SNAP-PINS (4xTopLidHorn*)")
print("="*70)
for h_name, is_top in [
    ('4xTopLidHorn.003', True),
    ('4xTopLidHorn.002', True),
    ('4xTopLidHorn.001', False),
    ('4xTopLidHorn', False),
]:
    obj = bpy.data.objects[h_name]
    vs = [obj.matrix_world @ v.co for v in obj.data.vertices]
    # Hub is near Z=0..8 (top) or Z=-8..0 (bottom), specifically find widest circular lobe near Z=+/-4
    # Pin end is near Z=+/-17 (far end), and the pin protrudes INWARD (smaller |X| than body)!
    abs_x_min = min(abs(v.x) for v in vs)
    abs_x_max = max(abs(v.x) for v in vs)
    # Hub lobe: outer half of horn near |Z| < 0.0085
    c_hub_outer, sz_hub, _ = exact_bbox_of_region(obj, lambda v: abs(v.z) < 0.0085)
    # Actually let's check Z center of hub more accurately by checking the inner spline hole or cylindrical collar!
    # The horn thickness is ~3.6mm at hub (|X| from 55.5 to 59.1). Wait: the circular boss has max Y diameter around its Z center!
    # Let's find Z where Y-span is maximum inside |Z| < 9mm!
    best_z = None
    best_yspan = -1
    for zi in range(-85, 86):
        z_m = zi * 0.0001
        pts = [v for v in vs if abs(v.z - z_m) < 0.0002]
        if pts:
            yspan = max(p.y for p in pts) - min(p.y for p in pts)
            if yspan > best_yspan:
                best_yspan = yspan
                best_z = z_m
    pts_hub_z = [v for v in vs if abs(v.z - best_z) < 0.0003]
    hub_y = 0.5*(min(p.y for p in pts_hub_z) + max(p.y for p in pts_hub_z))
    hub_x_min = min(v.x for v in vs if abs(v.z) < 0.009)
    hub_x_max = max(v.x for v in vs if abs(v.z) < 0.009)

    # Pin tip: vertices with smallest |X| (protruding inward into lever hole!)
    c_pin, sz_pin, _ = exact_bbox_of_region(obj, lambda v: abs(v.x) < abs_x_min + 0.003)
    print(f"  {h_name:18}: HubCenter=(X:[{hub_x_min*1000:5.2f}..{hub_x_max*1000:5.2f}], Y:{hub_y*1000:6.2f}, Z:{best_z*1000:6.2f}) (dia={best_yspan*1000:.2f}mm)")
    print(f"                      PinProtrusion=(X:{c_pin.x*1000:6.2f}, Y:{c_pin.y*1000:6.2f}, Z:{c_pin.z*1000:6.2f}) (len_Z={sz_pin[2]*1000:.2f}mm)")
    dist_hp = math.hypot(c_pin.y - hub_y, c_pin.z - best_z)
    print(f"                      Center-to-Center arm length = {dist_hp*1000:.2f}mm")

print("\n" + "="*70)
print("3. EXACT EYELID LEVER HOLES (2xTopLidLever* & 2xBottomLidLever*)")
print("="*70)
for l_name in ['2xTopLidLever', '2xTopLidLever.001', '2xBottomLidLever', '2xBottomLidLever.001']:
    obj = bpy.data.objects[l_name]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    vs = [v.co for v in bm.verts]
    y_min = min(v.y for v in vs)
    y_max = max(v.y for v in vs)

    # Rear end (horn end) vs Front end (lid end)
    # Note: circular ends have circular inner hole vertices! Let's inspect rear (y < y_min + 0.010) and front (y > y_max - 0.010)
    rear_vs = [v for v in vs if v.y < y_min + 0.010]
    front_vs = [v for v in vs if v.y > y_max - 0.010]

    # Wait: the rounded tip radius is ~4.7mm (diameter ~9.5mm), so extreme Y is center - R!
    # Better: find the ring of inner boundary/cavity normals or just check Y/Z bounds of the rounded tip!
    c_rear, sz_r, _ = exact_bbox_of_region(obj, lambda v: v.y < y_min + 0.009)
    c_front, sz_f, _ = exact_bbox_of_region(obj, lambda v: v.y > y_max - 0.009)

    # Even more exact: find vertices at extreme X=mid where the hole cylinder runs in X!
    # Any vertex on the cylindrical inner bore has normal perpendicular to X!
    rear_bore = [f.calc_center_median() for f in bm.faces if f.calc_center_median().y < y_min + 0.0095 and abs(f.normal.x) < 0.1]
    front_bore = [f.calc_center_median() for f in bm.faces if f.calc_center_median().y > y_max - 0.0095 and abs(f.normal.x) < 0.1]
    # Note: that includes outer rim too, wait: the circular rim center is the centroid of the rim cylinder!
    # Wait: rear_vs for Z max/min gives exact Z of the round boss if boss is round at the very end!
    print(f"  {l_name:22}: X=[{min(v.x for v in vs)*1000:5.2f}, {max(v.x for v in vs)*1000:5.2f}]")
    print(f"                          RearTipBounds  Y:[{min(v.y for v in rear_vs)*1000:6.2f},{max(v.y for v in rear_vs)*1000:6.2f}] Z:[{min(v.z for v in rear_vs)*1000:6.2f},{max(v.z for v in rear_vs)*1000:6.2f}]")
    print(f"                          FrontTipBounds Y:[{min(v.y for v in front_vs)*1000:6.2f},{max(v.y for v in front_vs)*1000:6.2f}] Z:[{min(v.z for v in front_vs)*1000:6.2f},{max(v.z for v in front_vs)*1000:6.2f}]")
    bm.free()

print("\n" + "="*70)
print("4. EXACT EYELID SHELL PINS (LidBR*, LidTR*)")
print("="*70)
for d_name in ['LidBR', 'LidBR.001', 'LidTR', 'LidTR.001']:
    obj = bpy.data.objects[d_name]
    vs = [obj.matrix_world @ v.co for v in obj.data.vertices]
    # Shell outer snap-pin is at extreme |X| (|X| > 52mm) and extreme +Z (top) or -Z (bottom)!
    is_top = 'BR' in d_name
    pin_vs = [v for v in vs if abs(v.x) > 0.0525 and (v.z > 0.012 if is_top else v.z < -0.012)]
    c_pin = mathutils.Vector((
        0.5*(min(v.x for v in pin_vs)+max(v.x for v in pin_vs)),
        0.5*(min(v.y for v in pin_vs)+max(v.y for v in pin_vs)),
        0.5*(min(v.z for v in pin_vs)+max(v.z for v in pin_vs)),
    ))
    print(f"  {d_name:12}: ShellSnapPin center=({c_pin.x*1000:6.2f}, {c_pin.y*1000:6.2f}, {c_pin.z*1000:6.2f}) | X:[{min(v.x for v in pin_vs)*1000:5.2f},{max(v.x for v in pin_vs)*1000:5.2f}] Y:[{min(v.y for v in pin_vs)*1000:5.2f},{max(v.y for v in pin_vs)*1000:5.2f}] Z:[{min(v.z for v in pin_vs)*1000:5.2f},{max(v.z for v in pin_vs)*1000:5.2f}]")
