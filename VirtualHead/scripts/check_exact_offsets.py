import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

horn_servo_pairs = [
    ('4xTopLidHorn.002', 'Horn_Lid_TL', 'SG90.002', '2xTopLidLever.001'),
    ('4xTopLidHorn.003', 'Horn_Lid_TR', 'SG90.004', '2xTopLidLever'),
    ('4xTopLidHorn',     'Horn_Lid_BL', 'SG90.005', '2xBottomLidLever.001'),
    ('4xTopLidHorn.001', 'Horn_Lid_BR', 'SG90.003', '2xBottomLidLever'),
]

print("=== ACCURATE SHAFT VS HORN HUB ANALYSIS IN RAW CAD ===")
for h_name, label, s_name, l_name in horn_servo_pairs:
    h = bpy.data.objects.get(h_name)
    s = bpy.data.objects.get(s_name)
    l = bpy.data.objects.get(l_name)
    
    h_verts = [h.matrix_world @ v.co for v in h.data.vertices]
    s_verts = [s.matrix_world @ v.co for v in s.data.vertices]
    l_verts = [l.matrix_world @ v.co for v in l.data.vertices]
    
    # In SG90 servo, find the splined cylindrical gear
    # In each SG90, the gear has many small teeth with radius ~2.4mm
    # Find center of gear vertices
    # Let's find vertices with highest |X|
    is_positive_x = sum(v.x for v in h_verts) > 0
    if is_positive_x:
        s_shaft_verts = [v for v in s_verts if v.x > 0.052]
    else:
        s_shaft_verts = [v for v in s_verts if v.x < -0.052]
    
    s_shaft_center = sum(s_shaft_verts, mathutils.Vector((0,0,0))) / len(s_shaft_verts)
    
    # On the horn, the spline hub is the cylindrical hole
    # Vertices of horn closest to servo shaft
    h_hub_verts = sorted(h_verts, key=lambda v: (v - s_shaft_center).length)[:100]
    h_hub_center = sum(h_hub_verts, mathutils.Vector((0,0,0))) / len(h_hub_verts)
    
    # Pin end of horn (connecting to lever)
    h_pin_verts = sorted(h_verts, key=lambda v: -(v - h_hub_center).length)[:50]
    h_pin_center = sum(h_pin_verts, mathutils.Vector((0,0,0))) / len(h_pin_verts)
    
    # Corresponding hole on lever
    l_hole_verts = sorted(l_verts, key=lambda v: (v - h_pin_center).length)[:50]
    l_hole_center = sum(l_hole_verts, mathutils.Vector((0,0,0))) / len(l_hole_verts)
    
    dist_hub_shaft = (h_hub_center - s_shaft_center).length * 1000
    dist_pin_lever = (h_pin_center - l_hole_center).length * 1000
    
    print(f"\n{label} ({h_name}):")
    print(f"  Servo Shaft ({s_name}): ({s_shaft_center.x:+.4f}, {s_shaft_center.y:+.4f}, {s_shaft_center.z:+.4f})")
    print(f"  Horn Hub Center       : ({h_hub_center.x:+.4f}, {h_hub_center.y:+.4f}, {h_hub_center.z:+.4f})")
    print(f"  Hub <-> Servo Shaft Offset: {dist_hub_shaft:.2f} mm")
    print(f"  Horn Pin              : ({h_pin_center.x:+.4f}, {h_pin_center.y:+.4f}, {h_pin_center.z:+.4f})")
    print(f"  Lever Hole ({l_name}) : ({l_hole_center.x:+.4f}, {l_hole_center.y:+.4f}, {l_hole_center.z:+.4f})")
    print(f"  Pin <-> Lever Hole Offset : {dist_pin_lever:.2f} mm")
