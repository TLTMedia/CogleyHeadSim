import bpy
import mathutils
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

levers = {
    'Lever_TR': '2xTopLidLever',
    'Lever_TL': '2xTopLidLever.001',
    'Lever_BR': '2xBottomLidLever',
    'Lever_BL': '2xBottomLidLever.001'
}

print("="*60)
print("LEVER ORIENTATIONS IN RAW CAD")
print("="*60)

for label, name in levers.items():
    obj = bpy.data.objects[name]
    verts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    ys = [v.y for v in verts]
    min_y = min(ys)
    max_y = max(ys)
    
    end_rear = [v for v in verts if v.y < min_y + 0.005] # Horn end
    end_front = [v for v in verts if v.y > max_y - 0.005] # Eyelid shell end
    
    rear_c = sum(end_rear, mathutils.Vector((0,0,0))) / len(end_rear)
    front_c = sum(end_front, mathutils.Vector((0,0,0))) / len(end_front)
    rod_vec = front_c - rear_c
    rod_angle_yz = math.degrees(math.atan2(rod_vec.z, rod_vec.y))

    print(f"\n{label} ({name}):")
    print(f"  Rear End (Horn pin) : ({rear_c.x*1000:7.2f}, {rear_c.y*1000:7.2f}, {rear_c.z*1000:7.2f}) mm")
    print(f"  Front End (Lid pin) : ({front_c.x*1000:7.2f}, {front_c.y*1000:7.2f}, {front_c.z*1000:7.2f}) mm")
    print(f"  Rod Vector          : ({rod_vec.x*1000:7.2f}, {rod_vec.y*1000:7.2f}, {rod_vec.z*1000:7.2f}) mm")
    print(f"  Rod Length          : {rod_vec.length*1000:6.2f} mm")
    print(f"  Rod Angle in Y-Z    : {rod_angle_yz:6.2f}°")
