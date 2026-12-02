import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

# Let's inspect the 4 eyelid chains:
# 1. TL: SG90.002 -> 4xTopLidHorn.002 -> 2xTopLidLever.001 -> LidBR.001 (Wait! Earlier we saw 2xTopLidLever.001 connects to LidBR.001!)
# 2. TR: SG90.004 -> 4xTopLidHorn.003 -> 2xTopLidLever -> LidBR
# 3. BL: SG90.005 -> 4xTopLidHorn -> 2xBottomLidLever.001 -> LidTR.001
# 4. BR: SG90.003 -> 4xTopLidHorn.001 -> 2xBottomLidLever -> LidTR

chains = [
    {
        'id': 'TL',
        'servo': 'SG90.002',
        'horn': '4xTopLidHorn.002',
        'lever': '2xTopLidLever.001',
        'lid': 'LidBR.001',
    },
    {
        'id': 'TR',
        'servo': 'SG90.004',
        'horn': '4xTopLidHorn.003',
        'lever': '2xTopLidLever',
        'lid': 'LidBR',
    },
    {
        'id': 'BL',
        'servo': 'SG90.005',
        'horn': '4xTopLidHorn',
        'lever': '2xBottomLidLever.001',
        'lid': 'LidTR.001',
    },
    {
        'id': 'BR',
        'servo': 'SG90.003',
        'horn': '4xTopLidHorn.001',
        'lever': '2xBottomLidLever',
        'lid': 'LidTR',
    },
]

print("=== DETAILED EYELID CHAIN CONNECTIONS ===")
for ch in chains:
    s_obj = bpy.data.objects[ch['servo']]
    h_obj = bpy.data.objects[ch['horn']]
    l_obj = bpy.data.objects[ch['lever']]
    d_obj = bpy.data.objects[ch['lid']]
    
    s_verts = [s_obj.matrix_world @ v.co for v in s_obj.data.vertices]
    h_verts = [h_obj.matrix_world @ v.co for v in h_obj.data.vertices]
    l_verts = [l_obj.matrix_world @ v.co for v in l_obj.data.vertices]
    d_verts = [d_obj.matrix_world @ v.co for v in d_obj.data.vertices]
    
    # 1. Servo shaft cylinder center
    is_pos_x = sum(v.x for v in s_verts) > 0
    s_shaft_pts = [v for v in s_verts if (v.x > 0.053 if is_pos_x else v.x < -0.053)]
    s_shaft_c = sum(s_shaft_pts, mathutils.Vector((0,0,0))) / len(s_shaft_pts)
    
    # 2. Horn hub center
    h_hub_pts = sorted(h_verts, key=lambda v: (v - s_shaft_c).length)[:100]
    h_hub_c = sum(h_hub_pts, mathutils.Vector((0,0,0))) / len(h_hub_pts)
    
    # 3. Horn pin center
    h_pin_pts = sorted(h_verts, key=lambda v: -(v - h_hub_c).length)[:50]
    h_pin_c = sum(h_pin_pts, mathutils.Vector((0,0,0))) / len(h_pin_pts)
    
    # 4. Lever hole 1 (mating to horn pin)
    l_hole1_pts = sorted(l_verts, key=lambda v: (v - h_pin_c).length)[:50]
    l_hole1_c = sum(l_hole1_pts, mathutils.Vector((0,0,0))) / len(l_hole1_pts)
    
    # 5. Lever hole 2 (mating to lid shell)
    l_hole2_pts = sorted(l_verts, key=lambda v: -(v - l_hole1_c).length)[:50]
    l_hole2_c = sum(l_hole2_pts, mathutils.Vector((0,0,0))) / len(l_hole2_pts)
    
    # 6. Lid pin/contact
    d_pin_pts = sorted(d_verts, key=lambda v: (v - l_hole2_c).length)[:50]
    d_pin_c = sum(d_pin_pts, mathutils.Vector((0,0,0))) / len(d_pin_pts)
    
    delta_horn = s_shaft_c - h_hub_c
    delta_lever = (h_pin_c + delta_horn) - l_hole1_c
    
    print(f"\n--- CHAIN {ch['id']} ---")
    print(f"  Servo Shaft ({ch['servo']})    : ({s_shaft_c.x:+.4f}, {s_shaft_c.y:+.4f}, {s_shaft_c.z:+.4f})")
    print(f"  Horn Hub ({ch['horn']})        : ({h_hub_c.x:+.4f}, {h_hub_c.y:+.4f}, {h_hub_c.z:+.4f})")
    print(f"  Delta Horn (Snap to Shaft)     : ({delta_horn.x*1000:+.2f}mm, {delta_horn.y*1000:+.2f}mm, {delta_horn.z*1000:+.2f}mm) -> dist: {delta_horn.length*1000:.2f}mm")
    print(f"  Horn Pin                       : ({h_pin_c.x:+.4f}, {h_pin_c.y:+.4f}, {h_pin_c.z:+.4f})")
    print(f"  Lever Hole 1 ({ch['lever']})   : ({l_hole1_c.x:+.4f}, {l_hole1_c.y:+.4f}, {l_hole1_c.z:+.4f})")
    print(f"  Delta Lever (Snap to Horn Pin) : ({delta_lever.x*1000:+.2f}mm, {delta_lever.y*1000:+.2f}mm, {delta_lever.z*1000:+.2f}mm) -> dist: {delta_lever.length*1000:.2f}mm")
    print(f"  Lever Hole 2 (Lid-end)         : ({l_hole2_c.x:+.4f}, {l_hole2_c.y:+.4f}, {l_hole2_c.z:+.4f})")
    print(f"  Lid Pin ({ch['lid']})          : ({d_pin_c.x:+.4f}, {d_pin_c.y:+.4f}, {d_pin_c.z:+.4f})")
    print(f"  Lever-to-Lid Offset            : {(l_hole2_c - d_pin_c).length*1000:.2f}mm")
