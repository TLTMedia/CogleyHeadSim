import bpy
import mathutils

def inspect_cylinder_features():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
    bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

    # Inspect SG90.004 exact gear shaft (X > 55.5mm)
    for s_name, h_name, l_name, lid_name, is_pos in [
        ('SG90.004', '4xTopLidHorn.003', '2xTopLidLever', 'LidBR', True),
        ('SG90.002', '4xTopLidHorn.002', '2xTopLidLever.001', 'LidBR.001', False),
        ('SG90.003', '4xTopLidHorn.001', '2xBottomLidLever', 'LidTR', True),
        ('SG90.005', '4xTopLidHorn',     '2xBottomLidLever.001', 'LidTR.001', False),
    ]:
        s = bpy.data.objects[s_name]
        h = bpy.data.objects[h_name]
        l = bpy.data.objects[l_name]
        lid = bpy.data.objects[lid_name]

        sv = [s.matrix_world @ v.co for v in s.data.vertices]
        hv = [h.matrix_world @ v.co for v in h.data.vertices]
        lv = [l.matrix_world @ v.co for v in l.data.vertices]
        dv = [lid.matrix_world @ v.co for v in lid.data.vertices]

        # On SG90, the spline shaft sticks out past the collar: find max |x|
        max_ax = max(abs(v.x) for v in sv)
        tip_s = [v for v in sv if abs(v.x) > max_ax - 0.0025] # outer 2.5mm of spline
        sc = mathutils.Vector((
            sum(v.x for v in tip_s)/len(tip_s),
            0.5*(min(v.y for v in tip_s) + max(v.y for v in tip_s)),
            0.5*(min(v.z for v in tip_s) + max(v.z for v in tip_s)),
        ))

        # On horn, find the hub vs arm!
        # Top horns: hub is lower Z, pin is higher Z. Bottom horns: hub is higher Z, pin is lower Z.
        z_min = min(v.z for v in hv)
        z_max = max(v.z for v in hv)
        # Split into 2 ends: z near 0 vs z far from 0
        near0_h = [v for v in hv if abs(v.z) < 0.005]
        far0_h = [v for v in hv if abs(v.z) > 0.015]
        hc_hub = mathutils.Vector((
            0.5*(min(v.x for v in near0_h)+max(v.x for v in near0_h)),
            0.5*(min(v.y for v in near0_h)+max(v.y for v in near0_h)),
            0.5*(min(v.z for v in near0_h)+max(v.z for v in near0_h)),
        ))
        hc_tip = mathutils.Vector((
            0.5*(min(v.x for v in far0_h)+max(v.x for v in far0_h)),
            0.5*(min(v.y for v in far0_h)+max(v.y for v in far0_h)),
            0.5*(min(v.z for v in far0_h)+max(v.z for v in far0_h)),
        ))

        print(f"\n=== CHAIN {s_name} / {h_name} / {l_name} / {lid_name} ===")
        print(f"  Servo tip bounds X:[{min(v.x for v in tip_s)*1000:.2f},{max(v.x for v in tip_s)*1000:.2f}] Y:[{min(v.y for v in tip_s)*1000:.2f},{max(v.y for v in tip_s)*1000:.2f}] Z:[{min(v.z for v in tip_s)*1000:.2f},{max(v.z for v in tip_s)*1000:.2f}]")
        print(f"  Servo Spline Center: ({sc.x*1000:.2f}, {sc.y*1000:.2f}, {sc.z*1000:.2f}) mm")
        print(f"  Horn Hub Center    : ({hc_hub.x*1000:.2f}, {hc_hub.y*1000:.2f}, {hc_hub.z*1000:.2f}) mm")
        print(f"  Offset (Servo - HornHub) in RAW OBJ: ({(sc.x-hc_hub.x)*1000:.2f}, {(sc.y-hc_hub.y)*1000:.2f}, {(sc.z-hc_hub.z)*1000:.2f}) mm")
        print(f"  Horn Tip Center    : ({hc_tip.x*1000:.2f}, {hc_tip.y*1000:.2f}, {hc_tip.z*1000:.2f}) mm")

        # Lever ends
        y_min = min(v.y for v in lv)
        y_max = max(v.y for v in lv)
        l_rear = [v for v in lv if v.y < y_min + 0.009]
        l_front = [v for v in lv if v.y > y_max - 0.009]
        lc_rear = mathutils.Vector((0.5*(min(v.x for v in l_rear)+max(v.x for v in l_rear)), 0.5*(min(v.y for v in l_rear)+max(v.y for v in l_rear)), 0.5*(min(v.z for v in l_rear)+max(v.z for v in l_rear))))
        lc_front = mathutils.Vector((0.5*(min(v.x for v in l_front)+max(v.x for v in l_front)), 0.5*(min(v.y for v in l_front)+max(v.y for v in l_front)), 0.5*(min(v.z for v in l_front)+max(v.z for v in l_front))))
        print(f"  Lever Rear Bounds  : X:[{min(v.x for v in l_rear)*1000:.2f},{max(v.x for v in l_rear)*1000:.2f}] Y:[{min(v.y for v in l_rear)*1000:.2f},{max(v.y for v in l_rear)*1000:.2f}] Z:[{min(v.z for v in l_rear)*1000:.2f},{max(v.z for v in l_rear)*1000:.2f}]")
        print(f"  Lever Front Bounds : X:[{min(v.x for v in l_front)*1000:.2f},{max(v.x for v in l_front)*1000:.2f}] Y:[{min(v.y for v in l_front)*1000:.2f},{max(v.y for v in l_front)*1000:.2f}] Z:[{min(v.z for v in l_front)*1000:.2f},{max(v.z for v in l_front)*1000:.2f}]")

        # Min dist lever to lid in RAW OBJ
        d_ll = min((v1 - v2).length for v1 in lv[::2] for v2 in dv[::2])
        print(f"  RAW OBJ dist Lever <-> {lid_name}: {d_ll*1000:.3f} mm")

inspect_cylinder_features()
