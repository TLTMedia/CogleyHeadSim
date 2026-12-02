import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
glb_path = r'VirtualHead\web\assets\cogley_head.glb'
bpy.ops.import_scene.gltf(filepath=glb_path)

print("=== GLB OBJECT POSITIONS & BOUNDS ===")
for o in bpy.data.objects:
    if 'lid' in o.name.lower() or 'horn' in o.name.lower() or 'lever' in o.name.lower():
        verts = [o.matrix_world @ v.co for v in o.data.vertices]
        if not verts: continue
        c = sum(verts, o.location*0) / len(verts)
        print(f"{o.name:20}: Location=({o.location.x:+.4f}, {o.location.y:+.4f}, {o.location.z:+.4f}) | Center=({c.x:+.4f}, {c.y:+.4f}, {c.z:+.4f})")
