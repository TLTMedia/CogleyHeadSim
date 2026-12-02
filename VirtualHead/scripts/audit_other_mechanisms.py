import bpy
import os
import math
import mathutils

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
OBJ_PATH = os.path.join(PROJECT_ROOT, "Printing and Assembly", "Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj")
GLB_PATH = os.path.join(PROJECT_ROOT, "VirtualHead", "web", "assets", "cogley_head.glb")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=OBJ_PATH, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

def get_verts_mm(name):
    o = bpy.data.objects.get(name)
    if not o: return []
    return [ (v.x*1000, v.y*1000, v.z*1000) for v in (o.matrix_world @ vv.co for vv in o.data.vertices) ]

def fit_sphere(pts):
    # Algebraic sphere fit: x^2+y^2+z^2 + Ax + By + Cz + D = 0
    n = len(pts)
    sx = sum(p[0] for p in pts)/n
    sy = sum(p[1] for p in pts)/n
    sz = sum(p[2] for p in pts)/n
    M = [[0.0]*4 for _ in range(4)]
    b = [0.0]*4
    for x,y,z in pts:
        dx, dy, dz = x-sx, y-sy, z-sz
        r2 = dx*dx + dy*dy + dz*dz
        row = [dx, dy, dz, 1.0]
        for i in range(4):
            b[i] -= row[i]*r2
            for j in range(4):
                M[i][j] += row[i]*row[j]
    sol = mathutils.Matrix(M).inverted() @ mathutils.Vector(b)
    cx = sx - sol[0]/2.0
    cy = sy - sol[1]/2.0
    cz = sz - sol[2]/2.0
    R = math.sqrt(max(0.0, (sol[0]**2 + sol[1]**2 + sol[2]**2)/4.0 - sol[3]))
    errs = [abs(math.sqrt((p[0]-cx)**2 + (p[1]-cy)**2 + (p[2]-cz)**2) - R) for p in pts]
    return cx, cy, cz, R, max(errs), sum(errs)/len(errs)

print("\n=== 1. EYEBALL & EYELID SPHERE CENTERS ===")
for name in ['Component74', 'Component74.001']:
    vs = get_verts_mm(name)
    # Front hemisphere only (y > 75) to avoid back/socket cuts
    front = [p for p in vs if p[1] > 76.0]
    cx, cy, cz, R, emax, eavg = fit_sphere(front)
    print(f"  {name:18s}: front_n={len(front):4d} center=({cx:7.3f}, {cy:7.3f}, {cz:7.3f}) R={R:6.3f}mm err_avg={eavg:.4f} max={emax:.4f}")

for name in ['LidBR', 'LidBR.001', 'LidTR', 'LidTR.001']:
    vs = get_verts_mm(name)
    # Outer shell front-central band (|x| between 25 and 49, y > 72)
    x_mid = 37.5 if '001' not in name else -37.5
    front = [p for p in vs if abs(p[0] - x_mid) < 12.0 and p[1] > 72.0]
    # Note: shell has thickness (inner & outer sphere)! Take outermost radius points near max Y
    cx, cy, cz, R, emax, eavg = fit_sphere(front)
    print(f"  {name:18s}: shell_n={len(front):4d} center=({cx:7.3f}, {cy:7.3f}, {cz:7.3f}) R={R:6.3f}mm err_avg={eavg:.4f}")
    # Also find exact pin tip (|z| > 14, |x| > 56.2)
    pos_x = x_mid > 0
    pin = [p for p in vs if (p[0] > 56.2 if pos_x else p[0] < -56.2) and abs(p[2]) > 14.0]
    ys = [p[1] for p in pin]; zs = [p[2] for p in pin]
    print(f"    snap-pin (n={len(pin):3d}): X[{min(p[0] for p in pin):.2f},{max(p[0] for p in pin):.2f}] YZ=({0.5*(min(ys)+max(ys)):.3f}, {0.5*(min(zs)+max(zs)):.3f}) dia=({max(ys)-min(ys):.2f}, {max(zs)-min(zs):.2f})")

print("\n=== 2. EYE GAZE MECHANISM PARTS ===")
gaze_parts = ['SG90', 'SG90.001', 'VerticalHorn', 'VerticalLever', 'CentralServoHorn',
              'EyeAdaptor', 'EyeAdaptor.001', 'EyeCorePivotHolder',
              'SnapEyemech v20', 'SnapEyemech v20.001', 'SnapEyemech v20.002', 'SnapEyemech v20.003',
              'Base', 'Base.001', 'Base.002', 'Base.003']
for name in gaze_parts:
    vs = get_verts_mm(name)
    if not vs: continue
    xs = [p[0] for p in vs]; ys = [p[1] for p in vs]; zs = [p[2] for p in vs]
    print(f"  {name:22s}: X[{min(xs):6.2f},{max(xs):6.2f}] Y[{min(ys):6.2f},{max(ys):6.2f}] Z[{min(zs):6.2f},{max(zs):6.2f}]")

print("\n=== 3. BROW & MOUTH/JAW SERVOS vs HORNS PROXIMITY ===")
servos = [o.name for o in bpy.data.objects if 'SG90' in o.name or 'MG90' in o.name or 'MG996' in o.name]
for s in sorted(servos):
    vs = get_verts_mm(s)
    xs = [p[0] for p in vs]; ys = [p[1] for p in vs]; zs = [p[2] for p in vs]
    print(f"  Servo {s:32s}: X[{min(xs):6.2f},{max(xs):6.2f}] Y[{min(ys):6.2f},{max(ys):6.2f}] Z[{min(zs):6.2f},{max(zs):6.2f}]")

horns_other = ['Part 3', 'Part 3.001', 'Part 3.002', 'Part 3.003', 'Part 31', 'Part 32', 'Part 42', 'Part 43', 'Component1', 'Part 20', 'Part 21']
for h in horns_other:
    vs = get_verts_mm(h)
    if not vs: continue
    xs = [p[0] for p in vs]; ys = [p[1] for p in vs]; zs = [p[2] for p in vs]
    print(f"  Part  {h:32s}: X[{min(xs):6.2f},{max(xs):6.2f}] Y[{min(ys):6.2f},{max(ys):6.2f}] Z[{min(zs):6.2f},{max(zs):6.2f}]")

print("\n=== 4. CURRENT COGLEY_HEAD.GLB OBJECTS (exported coordinate check) ===")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB_PATH)
for o in sorted(bpy.data.objects, key=lambda x: x.name):
    if o.type != 'MESH': continue
    loc = o.location
    print(f"  GLB {o.name:20s} | v={len(o.data.vertices):5d} | loc=({loc.x*1000:7.2f}, {loc.y*1000:7.2f}, {loc.z*1000:7.2f})mm")
