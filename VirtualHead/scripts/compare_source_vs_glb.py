import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

# Find 4xTopLidHorn.001 in source
src_horn = bpy.data.objects.get('4xTopLidHorn.001')
src_verts = [src_horn.matrix_world @ v.co for v in src_horn.data.vertices]
src_center = sum(src_verts, mathutils.Vector((0,0,0))) / len(src_verts)

# Find SG90.003 in source
src_servo = bpy.data.objects.get('SG90.003')
servo_verts = [src_servo.matrix_world @ v.co for v in src_servo.data.vertices]
servo_center = sum(servo_verts, mathutils.Vector((0,0,0))) / len(servo_verts)

# Find 2xBottomLidLever in source
src_lever = bpy.data.objects.get('2xBottomLidLever')
lever_verts = [src_lever.matrix_world @ v.co for v in src_lever.data.vertices]
lever_center = sum(lever_verts, mathutils.Vector((0,0,0))) / len(lever_verts)

print(f"SOURCE OBJ:")
print(f"  4xTopLidHorn.001 Center: ({src_center.x:.4f}, {src_center.y:.4f}, {src_center.z:.4f})")
print(f"  SG90.003 Center        : ({servo_center.x:.4f}, {servo_center.y:.4f}, {servo_center.z:.4f})")
print(f"  2xBottomLidLever Center: ({lever_center.x:.4f}, {lever_center.y:.4f}, {lever_center.z:.4f})")

# Now import GLB into another scene or check GLB
bpy.ops.wm.read_factory_settings(use_empty=True)
glb_path = r'VirtualHead\web\assets\cogley_head.glb'
bpy.ops.import_scene.gltf(filepath=glb_path)

glb_horn = bpy.data.objects.get('Horn_Lid_BR')
glb_verts = [glb_horn.matrix_world @ v.co for v in glb_horn.data.vertices]
glb_center = sum(glb_verts, mathutils.Vector((0,0,0))) / len(glb_verts)

print(f"\nGLB EXPORT:")
print(f"  Horn_Lid_BR Center     : ({glb_center.x:.4f}, {glb_center.y:.4f}, {glb_center.z:.4f})")
print(f"  Difference with SOURCE : ({(glb_center - src_center).x:.6f}, {(glb_center - src_center).y:.6f}, {(glb_center - src_center).z:.6f})")
