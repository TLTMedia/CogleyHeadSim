import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
obj_path = r'Printing and Assembly\Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj'
bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

names = {o.name for o in bpy.data.objects}

all_specs = [
    # Jaw
    ['JawLink'],
    ['Part 33'],
    ['JawBase'],
    # Corners
    ['Part 29', 'Part 30'],
    ['Part 40', 'Part 41'],
    ['Part 31'], ['Part 27'],
    ['Part 32'], ['Part 28'],
    ['Part 42'], ['Part 38'],
    ['Part 43'], ['Part 39'],
    # Brows
    ['Part 3'], ['Part 2', 'Part 13'],
    ['Part 3.001'], ['Part 2.002', 'Part 12'],
    ['Part 3.002'], ['Part 2.003', 'Part 8'],
    ['Part 3.003'], ['Part 2.001', 'Part 9'],
    # Lips
    ['UpperLeftLip', 'ULLLinkA', 'ULLLinkB'],
    ['Part 34', 'Part 35', 'Part 36'],
    ['LowerLeftLip'],
    ['Part 37'],
    # Tongue
    ['Part 21', 'Part 20', 'Part 19'],
    # Eyes & Lids
    ['Part 14'], ['Part 11'],
    ['LidTR.001'], ['LidTR'], ['LidBR.001'], ['LidBR'],
    ['4xTopLidHorn.002'], ['4xTopLidHorn.003'], ['4xTopLidHorn'], ['4xTopLidHorn.001'],
    ['2xTopLidLever.001'], ['2xTopLidLever'], ['2xBottomLidLever.001'], ['2xBottomLidLever']
]

missing = []
for spec in all_specs:
    for n in spec:
        if n not in names:
            missing.append(n)

print(f"Total checked: {sum(len(s) for s in all_specs)}, Missing: {len(missing)}")
if missing:
    print("Missing objects:", missing)
else:
    print("All mechanism objects successfully verified!")
