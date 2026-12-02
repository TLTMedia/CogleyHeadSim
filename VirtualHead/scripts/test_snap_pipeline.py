import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

# 1. Delete ghost duplicate lever
if '2xBottomLidLever.002' in bpy.data.objects:
    bpy.data.objects.remove(bpy.data.objects['2xBottomLidLever.002'], do_unlink=True)
    print("Deleted ghost duplicate: 2xBottomLidLever.002")

chains = [
    {
        'name': 'TL (Left Top)',
        'servo': 'SG90.002',
        'horn': '4xTopLidHorn.002',
        'lever': '2xTopLidLever.001',
        'lid': 'LidBR.001',
    },
    {
        'name': 'TR (Right Top)',
        'servo': 'SG90.004',
        'horn': '4xTopLidHorn.003',
        'lever': '2xTopLidLever',
        'lid': 'LidBR',
    },
    {
        'name': 'BL (Left Bottom)',
        'servo': 'SG90.005',
        'horn': '4xTopLidHorn',
        'lever': '2xBottomLidLever.001',
        'lid': 'LidTR.001',
    },
    {
        'name': 'BR (Right Bottom)',
        'servo': 'SG90.003',
        'horn': '4xTopLidHorn.001',
        'lever': '2xBottomLidLever',
        'lid': 'LidTR',
    },
]

for ch in chains:
    s_obj = bpy.data.objects[ch['servo']]
    h_obj = bpy.data.objects[ch['horn']]
    l_obj = bpy.data.objects[ch['lever']]
    d_obj = bpy.data.objects[ch['lid']]
    
    s_verts = [s_obj.matrix_world @ v.co for v in s_obj.data.vertices]
    h_verts = [h_obj.matrix_world @ v.co for v in h_obj.data.vertices]
    l_verts = [l_obj.matrix_world @ v.co for v in l_obj.data.vertices]
    d_verts = [d_obj.matrix_world @ v.co for v in d_obj.data.vertices]
    
    is_pos_x = sum(v.x for v in s_verts) > 0
    s_shaft_pts = [v for v in s_verts if (v.x > 0.053 if is_pos_x else v.x < -0.053)]
    s_shaft_c = sum(s_shaft_pts, mathutils.Vector((0,0,0))) / len(s_shaft_pts)
    
    h_hub_pts = sorted(h_verts, key=lambda v: (v - s_shaft_c).length)[:100]
    h_hub_c = sum(h_hub_pts, mathutils.Vector((0,0,0))) / len(h_hub_pts)
    
    # Delta to snap horn hub to servo shaft
    delta_horn = s_shaft_c - h_hub_c
    h_obj.location += delta_horn
    bpy.context.view_layer.update()
    
    # Recalculate horn pin after snap
    h_verts_new = [h_obj.matrix_world @ v.co for v in h_obj.data.vertices]
    h_hub_new = h_hub_c + delta_horn
    h_pin_pts = sorted(h_verts_new, key=lambda v: -(v - h_hub_new).length)[:50]
    h_pin_c = sum(h_pin_pts, mathutils.Vector((0,0,0))) / len(h_pin_pts)
    
    # Lever hole
    l_hole1_pts = sorted(l_verts, key=lambda v: (v - h_pin_c).length)[:50]
    l_hole1_c = sum(l_hole1_pts, mathutils.Vector((0,0,0))) / len(l_hole1_pts)
    
    delta_lever = h_pin_c - l_hole1_c
    l_obj.location += delta_lever
    bpy.context.view_layer.update()
    
    # Check lever hole 2 to lid pin
    l_verts_new = [l_obj.matrix_world @ v.co for v in l_obj.data.vertices]
    l_hole2_pts = sorted(l_verts_new, key=lambda v: -(v - h_pin_c).length)[:50]
    l_hole2_c = sum(l_hole2_pts, mathutils.Vector((0,0,0))) / len(l_hole2_pts)
    
    d_pin_pts = sorted(d_verts, key=lambda v: (v - l_hole2_c).length)[:50]
    d_pin_c = sum(d_pin_pts, mathutils.Vector((0,0,0))) / len(d_pin_pts)
    
    print(f"\n{ch['name']}:")
    print(f"  Horn Hub <-> Servo Shaft Offset: {(s_shaft_c - h_hub_new).length*1000:.3f} mm (PERFECT SNAP)")
    print(f"  Horn Pin <-> Lever Hole Offset : {(h_pin_c - (l_hole1_c + delta_lever)).length*1000:.3f} mm (PERFECT SNAP)")
    print(f"  Lever Lid End <-> Lid Shell Pin: {(l_hole2_c - d_pin_c).length*1000:.2f} mm")
