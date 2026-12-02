import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

if '2xBottomLidLever.002' in bpy.data.objects:
    bpy.data.objects.remove(bpy.data.objects['2xBottomLidLever.002'], do_unlink=True)

chains = [
    ('SG90.002', '4xTopLidHorn.002', '2xTopLidLever.001', 'TL'),
    ('SG90.004', '4xTopLidHorn.003', '2xTopLidLever', 'TR'),
    ('SG90.005', '4xTopLidHorn', '2xBottomLidLever.001', 'BL'),
    ('SG90.003', '4xTopLidHorn.001', '2xBottomLidLever', 'BR'),
]

for s_name, h_name, l_name, label in chains:
    s_obj = bpy.data.objects[s_name]
    h_obj = bpy.data.objects[h_name]
    l_obj = bpy.data.objects[l_name]
    
    s_verts = [s_obj.matrix_world @ v.co for v in s_obj.data.vertices]
    h_verts = [h_obj.matrix_world @ v.co for v in h_obj.data.vertices]
    l_verts = [l_obj.matrix_world @ v.co for v in l_obj.data.vertices]
    
    is_pos_x = sum(v.x for v in s_verts) > 0
    s_shaft_pts = [v for v in s_verts if (v.x > 0.053 if is_pos_x else v.x < -0.053)]
    s_shaft_c = sum(s_shaft_pts, mathutils.Vector((0,0,0))) / len(s_shaft_pts)
    
    h_hub_pts = sorted(h_verts, key=lambda v: (v - s_shaft_c).length)[:100]
    h_hub_c = sum(h_hub_pts, mathutils.Vector((0,0,0))) / len(h_hub_pts)
    
    delta_horn = s_shaft_c - h_hub_c
    h_obj.location += delta_horn
    bpy.context.view_layer.update()
    
    h_verts_new = [h_obj.matrix_world @ v.co for v in h_obj.data.vertices]
    h_hub_new = h_hub_c + delta_horn
    h_pin_pts = sorted(h_verts_new, key=lambda v: -(v - h_hub_new).length)[:50]
    h_pin_c = sum(h_pin_pts, mathutils.Vector((0,0,0))) / len(h_pin_pts)
    
    l_hole1_pts = sorted(l_verts, key=lambda v: (v - h_pin_c).length)[:50]
    l_hole1_c = sum(l_hole1_pts, mathutils.Vector((0,0,0))) / len(l_hole1_pts)
    
    delta_lever = h_pin_c - l_hole1_c
    l_obj.location += delta_lever
    bpy.context.view_layer.update()
    
    l_verts_new = [l_obj.matrix_world @ v.co for v in l_obj.data.vertices]
    l_c = sum(l_verts_new, mathutils.Vector((0,0,0))) / len(l_verts_new)
    
    print(f"Lever_{label} ({l_name}) post-snap center: ({l_c.x:+.4f}, {l_c.y:+.4f}, {l_c.z:+.4f})")
    print(f"Horn_{label} ({h_name}) post-snap pivot: ({s_shaft_c.x:+.4f}, {s_shaft_c.y:+.4f}, {s_shaft_c.z:+.4f})")
