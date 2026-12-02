import bpy
import bmesh
import mathutils
import numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

def analyze_mesh_features(obj_name):
    obj = bpy.data.objects.get(obj_name)
    if not obj:
        print(f"Object {obj_name} not found!")
        return
    
    verts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    xs = [v.x for v in verts]
    ys = [v.y for v in verts]
    zs = [v.z for v in verts]
    
    print(f"\n==========================================")
    print(f"OBJECT: {obj_name}")
    print(f"Vert count: {len(verts)}, Face count: {len(obj.data.polygons)}")
    print(f"Bounds X: [{min(xs)*1000:7.2f}, {max(xs)*1000:7.2f}] mm (size: {(max(xs)-min(xs))*1000:6.2f} mm)")
    print(f"Bounds Y: [{min(ys)*1000:7.2f}, {max(ys)*1000:7.2f}] mm (size: {(max(ys)-min(ys))*1000:6.2f} mm)")
    print(f"Bounds Z: [{min(zs)*1000:7.2f}, {max(zs)*1000:7.2f}] mm (size: {(max(zs)-min(zs))*1000:6.2f} mm)")
    print(f"Centroid: ({sum(xs)/len(xs)*1000:7.2f}, {sum(ys)/len(ys)*1000:7.2f}, {sum(zs)/len(zs)*1000:7.2f}) mm")

    # Let's inspect faces to find circular / cylindrical clusters
    # Specifically, check vertex clusters along principal dimensions
    # For a lever or horn, where are the ends?
    # Let's analyze local curvature / circular edge loops
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    
    # Find circular edge loops (loops of edges forming circles)
    # Group vertices by connected components or find holes
    # Let's find vertices with highest/lowest coordinates and inspect local topology
    bm.free()

parts = [
    '4xTopLidHorn.003', '2xTopLidLever', 'LidBR', 'SG90.004',
    '4xTopLidHorn.002', '2xTopLidLever.001', 'LidBR.001', 'SG90.002',
    '4xTopLidHorn.001', '2xBottomLidLever', 'LidTR', 'SG90.003',
    '4xTopLidHorn', '2xBottomLidLever.001', 'LidTR.001', 'SG90.005'
]

for p in parts:
    analyze_mesh_features(p)
