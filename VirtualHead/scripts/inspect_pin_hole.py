import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
glb_path = r'VirtualHead\web\assets\cogley_head.glb'
bpy.ops.import_scene.gltf(filepath=glb_path)

horn = bpy.data.objects['Horn_Lid_TR']
lever = bpy.data.objects['Lever_Lid_TR']

h_verts = [horn.matrix_world @ v.co for v in horn.data.vertices]
l_verts = [lever.matrix_world @ v.co for v in lever.data.vertices]

print("="*60)
print("INSPECTING HORN_LID_TR AND LEVER_LID_TR IN GLB")
print("="*60)
print("Horn_Lid_TR:")
print(f"  X: [{min(v.x for v in h_verts)*1000:7.2f}, {max(v.x for v in h_verts)*1000:7.2f}] mm")
print(f"  Y: [{min(v.y for v in h_verts)*1000:7.2f}, {max(v.y for v in h_verts)*1000:7.2f}] mm")
print(f"  Z: [{min(v.z for v in h_verts)*1000:7.2f}, {max(v.z for v in h_verts)*1000:7.2f}] mm")

print("\nLever_Lid_TR:")
print(f"  X: [{min(v.x for v in l_verts)*1000:7.2f}, {max(v.x for v in l_verts)*1000:7.2f}] mm")
print(f"  Y: [{min(v.y for v in l_verts)*1000:7.2f}, {max(v.y for v in l_verts)*1000:7.2f}] mm")
print(f"  Z: [{min(v.z for v in l_verts)*1000:7.2f}, {max(v.z for v in l_verts)*1000:7.2f}] mm")

# Find the pin on Horn_Lid_TR:
# The pin is near Z = 18 mm. What are the X bounds of the pin?
pin_verts = [v for v in h_verts if v.z > 0.015]
print(f"\nHorn pin vertices count (Z > 15mm): {len(pin_verts)}")
print(f"  Pin X: [{min(v.x for v in pin_verts)*1000:7.2f}, {max(v.x for v in pin_verts)*1000:7.2f}] mm")
print(f"  Pin Y: [{min(v.y for v in pin_verts)*1000:7.2f}, {max(v.y for v in pin_verts)*1000:7.2f}] mm")
print(f"  Pin Z: [{min(v.z for v in pin_verts)*1000:7.2f}, {max(v.z for v in pin_verts)*1000:7.2f}] mm")
pin_c = sum(pin_verts, mathutils.Vector((0,0,0))) / len(pin_verts)
print(f"  Pin Center: ({pin_c.x*1000:7.2f}, {pin_c.y*1000:7.2f}, {pin_c.z*1000:7.2f}) mm")

# Find the rear hole on Lever_Lid_TR:
# The rear end is near Y = 23 mm (min Y is ~18 mm).
# Let's inspect the rear hole vertices (Y < 25 mm):
rear_lever_verts = [v for v in l_verts if v.y < 0.026]
print(f"\nLever rear vertices count (Y < 26mm): {len(rear_lever_verts)}")
print(f"  Rear X: [{min(v.x for v in rear_lever_verts)*1000:7.2f}, {max(v.x for v in rear_lever_verts)*1000:7.2f}] mm")
print(f"  Rear Y: [{min(v.y for v in rear_lever_verts)*1000:7.2f}, {max(v.y for v in rear_lever_verts)*1000:7.2f}] mm")
print(f"  Rear Z: [{min(v.z for v in rear_lever_verts)*1000:7.2f}, {max(v.z for v in rear_lever_verts)*1000:7.2f}] mm")
rear_c = sum(rear_lever_verts, mathutils.Vector((0,0,0))) / len(rear_lever_verts)
print(f"  Rear Center: ({rear_c.x*1000:7.2f}, {rear_c.y*1000:7.2f}, {rear_c.z*1000:7.2f}) mm")

# Find the hole center on Lever_Lid_TR:
# A hole has inner cylindrical faces. Let's find vertices forming the inner cylinder of the hole!
# In the rear end of the lever, find the centroid of inner vertices
print(f"\nDisplacement between Horn Pin and Lever Rear: ({(rear_c - pin_c).x*1000:7.2f}, {(rear_c - pin_c).y*1000:7.2f}, {(rear_c - pin_c).z*1000:7.2f}) mm")
print(f"Total distance: {(rear_c - pin_c).length*1000:7.2f} mm")
