import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

# For each horn, let's find the cylindrical spline hole
# The spline hole vertices are usually near one end and form a circular profile
def find_spline_center(obj_name):
    o = bpy.data.objects.get(obj_name)
    if not o: return None
    verts = [o.matrix_world @ v.co for v in o.data.vertices]
    c = sum(verts, mathutils.Vector((0,0,0))) / len(verts)
    # The horn has a broad/thick circular hub at one end (the spline) and a narrower arm at the other end.
    # Let's find vertices within a slice along the length
    # Group vertices into 10 bins along distance from center
    # The spline hub has many vertices clustered closely around the cylinder axis.
    return c

horns = [
    'Part 3', 'Part 3.001', 'Part 3.002', 'Part 3.003',
    'Part 31', 'Part 32', 'Part 42', 'Part 43',
    '4xTopLidHorn', '4xTopLidHorn.001', '4xTopLidHorn.002', '4xTopLidHorn.003'
]

print("=== HORN SPLINE ANALYSIS ===")
for h in horns:
    o = bpy.data.objects.get(h)
    if not o: continue
    verts = [o.matrix_world @ v.co for v in o.data.vertices]
    # Find bounding box
    min_x, max_x = min(v.x for v in verts), max(v.x for v in verts)
    min_y, max_y = min(v.y for v in verts), max(v.y for v in verts)
    min_z, max_z = min(v.z for v in verts), max(v.z for v in verts)
    c = sum(verts, mathutils.Vector((0,0,0))) / len(verts)
    
    # Let's inspect nearest SG90 servo gear output shaft!
    servos = [s for s in bpy.data.objects if 'sg90' in s.name.lower()]
    nearest_servo = min(servos, key=lambda s: (sum([s.matrix_world @ v.co for v in s.data.vertices], mathutils.Vector((0,0,0)))/len(s.data.vertices) - c).length)
    s_verts = [nearest_servo.matrix_world @ v.co for v in nearest_servo.data.vertices]
    s_c = sum(s_verts, mathutils.Vector((0,0,0))) / len(s_verts)
    print(f"{h:18}: Horn Center=({c.x:+.4f}, {c.y:+.4f}, {c.z:+.4f}) | Nearest Servo={nearest_servo.name} (center {s_c.x:+.4f}, {s_c.y:+.4f}, {s_c.z:+.4f})")
