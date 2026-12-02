import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

horn = bpy.data.objects.get('4xTopLidHorn.001')
servo = bpy.data.objects.get('SG90.003')

h_verts = [horn.matrix_world @ v.co for v in horn.data.vertices]
s_verts = [servo.matrix_world @ v.co for v in servo.data.vertices]

# Find the cylindrical spline hub of horn
# Center of the circular hole
h_c = sum(h_verts, mathutils.Vector((0,0,0))) / len(h_verts)
# On the horn, find the spline hub center (the cylindrical end)
# The horn extends along Z and Y. The spline hub is at one end along X
print("Horn 4xTopLidHorn.001 bounds:")
print("  X:", min(v.x for v in h_verts), "to", max(v.x for v in h_verts))
print("  Y:", min(v.y for v in h_verts), "to", max(v.y for v in h_verts))
print("  Z:", min(v.z for v in h_verts), "to", max(v.z for v in h_verts))

print("\nServo SG90.003 bounds:")
print("  X:", min(v.x for v in s_verts), "to", max(v.x for v in s_verts))
print("  Y:", min(v.y for v in s_verts), "to", max(v.y for v in s_verts))
print("  Z:", min(v.z for v in s_verts), "to", max(v.z for v in s_verts))

# The servo output gear/shaft is a cylinder. Let's find vertices of the servo with highest/lowest X (where the shaft protrudes)
# In SG90, the shaft protrudes along X!
# Let's find servo vertices with X > 0.050 (near the horn)
shaft_verts = [v for v in s_verts if v.x > 0.052]
if shaft_verts:
    shaft_c = sum(shaft_verts, mathutils.Vector((0,0,0))) / len(shaft_verts)
    print(f"\nServo SG90.003 output shaft center: ({shaft_c.x:.4f}, {shaft_c.y:.4f}, {shaft_c.z:.4f})")
    
    # Let's find the horn hub center (vertices of horn near the shaft)
    hub_verts = [v for v in h_verts if (v - shaft_c).length < 0.008]
    hub_c = sum(hub_verts, mathutils.Vector((0,0,0))) / len(hub_verts)
    print(f"Horn 4xTopLidHorn.001 spline hub center: ({hub_c.x:.4f}, {hub_c.y:.4f}, {hub_c.z:.4f})")
    print(f"Displacement between horn hub and servo shaft: ({(hub_c - shaft_c).x*1000:.2f}mm, {(hub_c - shaft_c).y*1000:.2f}mm, {(hub_c - shaft_c).z*1000:.2f}mm)")
    print(f"Total distance: {(hub_c - shaft_c).length*1000:.2f}mm")
