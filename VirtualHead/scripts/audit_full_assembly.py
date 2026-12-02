import bpy
import os
import math
import mathutils

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
OBJ_PATH = os.path.join(PROJECT_ROOT, "Printing and Assembly", "Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj")
RENDER_DIR = os.path.join(SCRIPT_DIR, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=OBJ_PATH, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

def world_verts(obj):
    return [obj.matrix_world @ v.co for v in obj.data.vertices]

def bbox_mm(verts):
    xs = [v.x * 1000 for v in verts]
    ys = [v.y * 1000 for v in verts]
    zs = [v.z * 1000 for v in verts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

def ctr_mm(verts):
    s = sum(verts, mathutils.Vector((0,0,0))) / len(verts)
    return (s.x * 1000, s.y * 1000, s.z * 1000)

def circle_info_yz(pts_mm):
    # Compute midpoint of bounding box in YZ (often more accurate than vertex mean for asymmetric cylinder meshes)
    ys = [p[1] for p in pts_mm]
    zs = [p[2] for p in pts_mm]
    cy = 0.5 * (min(ys) + max(ys))
    cz = 0.5 * (min(zs) + max(zs))
    ry = 0.5 * (max(ys) - min(ys))
    rz = 0.5 * (max(zs) - min(zs))
    return cy, cz, ry*2, rz*2

print("\n" + "="*80)
print("1. NAMED OBJECTS INVENTORY & MIRROR SYMMETRY CHECK (excluding 'mesh*' sub-faces)")
print("="*80)
all_objs = sorted(bpy.data.objects, key=lambda o: o.name)
named_objs = [o for o in all_objs if not o.name.startswith('mesh')]
print(f"Total objects: {len(all_objs)} | Named objects (non-'mesh*'): {len(named_objs)}")
named_stats = {}
for o in named_objs:
    vs = world_verts(o)
    if not vs: continue
    c = ctr_mm(vs)
    b = bbox_mm(vs)
    named_stats[o.name] = (len(vs), c, b)
    print(f"  {o.name:42s} | v={len(vs):5d} | ctr=({c[0]:6.2f},{c[1]:6.2f},{c[2]:6.2f}) | "
          f"X[{b[0]:6.2f},{b[1]:6.2f}] Y[{b[2]:6.2f},{b[3]:6.2f}] Z[{b[4]:6.2f},{b[5]:6.2f}]")

print("\n" + "="*80)
print("2. DETAILED EYELID CHAINS (Raw OBJ exact features in mm)")
print("="*80)

def analyze_servo(name):
    o = bpy.data.objects.get(name)
    if not o: return
    vs = [ (v.x*1000, v.y*1000, v.z*1000) for v in world_verts(o) ]
    xs = [v[0] for v in vs]
    pos_x = sum(xs)/len(xs) > 0
    # Scan X slices from outer tip inward
    x_extreme = max(xs) if pos_x else min(xs)
    print(f"\nServo {name} (x_extreme={x_extreme:.2f}, {'+X' if pos_x else '-X'}):")
    for dx in [0.5, 1.5, 2.5, 3.5, 4.5, 6.0, 8.0]:
        if pos_x:
            sl = [v for v in vs if v[0] >= x_extreme - dx]
        else:
            sl = [v for v in vs if v[0] <= x_extreme + dx]
        if sl:
            cy, cz, dy, dz = circle_info_yz(sl)
            print(f"  within {dx:3.1f}mm of tip: n={len(sl):4d} YZ=({cy:6.2f}, {cz:6.2f}) dia=({dy:5.2f}, {dz:5.2f})")

for sn in ['SG90.004', 'SG90.002', 'SG90.003', 'SG90.005']:
    analyze_servo(sn)

def analyze_horn(name):
    o = bpy.data.objects.get(name)
    if not o: return
    vs = [ (v.x*1000, v.y*1000, v.z*1000) for v in world_verts(o) ]
    xs = [v[0] for v in vs]
    pos_x = sum(xs)/len(xs) > 0
    # Hub is on the outer side, pin is on the inner side! Let's check X distribution
    print(f"\nHorn {name}: X[{min(xs):.2f}, {max(xs):.2f}]")
    if pos_x:
        hub = [v for v in vs if v[0] > max(xs) - 3.0]
        pin = [v for v in vs if v[0] < min(xs) + 3.0]
    else:
        hub = [v for v in vs if v[0] < min(xs) + 3.0]
        pin = [v for v in vs if v[0] > max(xs) - 3.0]
    h_cy, h_cz, h_dy, h_dz = circle_info_yz(hub)
    p_cy, p_cz, p_dy, p_dz = circle_info_yz(pin)
    hx = sum(v[0] for v in hub)/len(hub)
    px = sum(v[0] for v in pin)/len(pin)
    # Also find inner bore of hub if it has teeth/hole: check vertices closest to (h_cy, h_cz)
    hub_r = sorted([math.hypot(v[1]-h_cy, v[2]-h_cz) for v in hub])
    arm_len = math.hypot(p_cy - h_cy, p_cz - h_cz)
    print(f"  Hub: X[{min(v[0] for v in hub):.2f},{max(v[0] for v in hub):.2f}] YZ=({h_cy:.2f}, {h_cz:.2f}) outer_dia=({h_dy:.2f}, {h_dz:.2f}) r_min={hub_r[0]:.2f}")
    print(f"  Pin: X[{min(v[0] for v in pin):.2f},{max(v[0] for v in pin):.2f}] YZ=({p_cy:.2f}, {p_cz:.2f}) dia=({p_dy:.2f}, {p_dz:.2f}) | arm_len={arm_len:.3f}mm")

for hn in ['4xTopLidHorn.003', '4xTopLidHorn.002', '4xTopLidHorn.001', '4xTopLidHorn']:
    analyze_horn(hn)

def analyze_lever(name):
    o = bpy.data.objects.get(name)
    if not o: return
    vs = [ (v.x*1000, v.y*1000, v.z*1000) for v in world_verts(o) ]
    ys = [v[1] for v in vs]
    ymin, ymax = min(ys), max(ys)
    print(f"\nLever {name}: X[{min(v[0] for v in vs):.2f}, {max(v[0] for v in vs):.2f}] Y[{ymin:.2f}, {ymax:.2f}] Z[{min(v[2] for v in vs):.2f}, {max(v[2] for v in vs):.2f}]")
    # For rear and front ends, outer ring radius around end vs inner hole:
    # Let's inspect vertices within 9mm of ymin and ymax and look at local radial distribution
    for end_name, end_pts in [
        ("REAR",  [v for v in vs if v[1] < ymin + 8.0]),
        ("FRONT", [v for v in vs if v[1] > ymax - 8.0]),
    ]:
        # Approximate center from outer circle of end
        ey, ez, edy, edz = circle_info_yz(end_pts)
        # Filter vertices within radius < 3.0mm of approximate center -> those form the cylindrical bore!
        # Let's iterate once using bore vertices
        bore_pts = [v for v in end_pts if math.hypot(v[1]-ey, v[2]-ez) < 2.2]
        if bore_pts:
            by, bz, bdy, bdz = circle_info_yz(bore_pts)
            # Check inner diameter and verify radial uniformity around (by, bz)
            rs = [math.hypot(v[1]-by, v[2]-bz) for v in bore_pts]
            print(f"  {end_name:5s} end: outer_YZ=({ey:.2f},{ez:.2f}) outer_dia=({edy:.2f},{edz:.2f}) | "
                  f"bore_n={len(bore_pts):3d} bore_YZ=({by:.3f},{bz:.3f}) bore_dia=({bdy:.2f},{bdz:.2f}) r=[{min(rs):.2f},{max(rs):.2f}]")
        else:
            print(f"  {end_name:5s} end: outer_YZ=({ey:.2f},{ez:.2f}) outer_dia=({edy:.2f},{edz:.2f}) NO BORE <2.2mm")

for ln in ['2xTopLidLever', '2xTopLidLever.001', '2xBottomLidLever', '2xBottomLidLever.001']:
    analyze_lever(ln)

def analyze_eyelid(name):
    o = bpy.data.objects.get(name)
    if not o: return
    vs = [ (v.x*1000, v.y*1000, v.z*1000) for v in world_verts(o) ]
    xs = [v[0] for v in vs]
    pos_x = sum(xs)/len(xs) > 0
    # Snap pin is the extreme X feature on the outer side!
    x_ext = max(xs) if pos_x else min(xs)
    pin = [v for v in vs if (v[0] > x_ext - 2.5 if pos_x else v[0] < x_ext + 2.5)]
    py, pz, pdy, pdz = circle_info_yz(pin)
    px = sum(v[0] for v in pin)/len(pin)
    # Also find main shell pivot: outer shell vertices have radius around eyeball center
    # Check vertices NOT near pin (|x| < |x_ext| - 6)
    shell = [v for v in vs if (v[0] < x_ext - 6.0 if pos_x else v[0] > x_ext + 6.0)]
    sb = (min(v[0] for v in shell), max(v[0] for v in shell),
          min(v[1] for v in shell), max(v[1] for v in shell),
          min(v[2] for v in shell), max(v[2] for v in shell))
    print(f"\nEyelid {name}: total_X[{min(xs):.2f},{max(xs):.2f}]")
    print(f"  Shell bbox: X[{sb[0]:.2f},{sb[1]:.2f}] Y[{sb[2]:.2f},{sb[3]:.2f}] Z[{sb[4]:.2f},{sb[5]:.2f}]")
    print(f"  Pin: X={px:.2f} YZ=({py:.3f}, {pz:.3f}) dia=({pdy:.2f}, {pdz:.2f})")

for lidn in ['LidBR', 'LidBR.001', 'LidTR', 'LidTR.001']:
    analyze_eyelid(lidn)

print("\n" + "="*80)
print("3. EYEBALLS & ALL SERVO HORNS/LINKS ALIGNMENT")
print("="*80)
for en in ['Component74', 'Component74.001']:
    o = bpy.data.objects.get(en)
    if o:
        vs = world_verts(o)
        b = bbox_mm(vs)
        c = ((b[0]+b[1])*0.5, (b[2]+b[3])*0.5, (b[4]+b[5])*0.5)
        print(f"Eyeball {en}: bbox_ctr=({c[0]:.3f}, {c[1]:.3f}, {c[2]:.3f}) "
              f"dia=({b[1]-b[0]:.2f}, {b[3]-b[2]:.2f}, {b[5]-b[4]:.2f})")

# Check symmetry pairs of named objects across X=0
print("\nMirror symmetry outliers (named objects differing by >0.5mm after X-negation):")
by_pos = [(name, c, b) for name, (_, c, b) in named_stats.items()]

for name, c, b in by_pos:
    if c[0] > 1.0: # +X side
        # find closest mirror on -X
        best = None
        best_d = 9999
        for name2, c2, b2 in by_pos:
            if name2 == name: continue
            # compare (-c[0], c[1], c[2]) with c2 AND check bbox size similarity
            d = math.dist((-c[0], c[1], c[2]), c2)
            sz1 = (b[1]-b[0], b[3]-b[2], b[5]-b[4])
            sz2 = (b2[1]-b2[0], b2[3]-b2[2], b2[5]-b2[4])
            sz_diff = max(abs(sz1[i]-sz2[i]) for i in range(3))
            if sz_diff < 2.0 and d < best_d:
                best_d = d
                best = (name2, c2, d)
        if best is None:
            print(f"  NO MIRROR FOUND for +X object: {name:38s} ctr=({c[0]:6.2f},{c[1]:6.2f},{c[2]:6.2f})")
        elif best[2] > 0.5:
            print(f"  ASYMMETRIC PAIR ({best[2]:.2f}mm): {name} {tuple(round(x,2) for x in c)} <-> {best[0]} {tuple(round(x,2) for x in best[1])}")

# Also check -X objects with no +X mirror
for name, c, b in by_pos:
    if c[0] < -1.0:
        best_d = 9999
        for name2, c2, b2 in by_pos:
            sz1 = (b[1]-b[0], b[3]-b[2], b[5]-b[4])
            sz2 = (b2[1]-b2[0], b2[3]-b2[2], b2[5]-b2[4])
            if max(abs(sz1[i]-sz2[i]) for i in range(3)) < 2.0:
                d = math.dist((-c[0], c[1], c[2]), c2)
                if d < best_d: best_d = d
        if best_d > 5.0:
            print(f"  NO MIRROR FOUND for -X object: {name:38s} ctr=({c[0]:6.2f},{c[1]:6.2f},{c[2]:6.2f}) (nearest={best_d:.2f}mm)")

# Render close-up views of Other Mechanisms in Raw OBJ
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'RANDOM'
scene.render.resolution_x = 1200
scene.render.resolution_y = 900

cam_data = bpy.data.cameras.new('Cam')
cam_obj = bpy.data.objects.new('Cam', cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

def aim_cam(pos, target, ortho_scale=0.14):
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = ortho_scale
    cam_obj.location = mathutils.Vector(pos)
    direction = mathutils.Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

def render_subset(names, pos, target, fname, ortho_scale=0.14):
    for o in all_objs:
        o.hide_render = (o.name not in names)
    aim_cam(pos, target, ortho_scale)
    scene.render.filepath = os.path.join(RENDER_DIR, fname)
    bpy.ops.render.render(write_still=True)

# Brow group
brow_names = [n for n in named_stats if any(k in n for k in ['Part 2', 'Part 3', 'Part 8', 'Part 9', 'Part 11', 'Part 12', 'Part 13', 'Part 14', 'MG90s_servo_FIX v1(Mirror).008', 'MG90s_servo_FIX v1(Mirror).009'])]
brow_servos = [n for n, (_, c, _) in named_stats.items() if ('SG90' in n or 'MG90' in n) and c[2] > 25]
brow_all = set(brow_names + brow_servos)
print("\nBrow group parts:", sorted(brow_all))
render_subset(brow_all, (0, 0.25, 0.045), (0, 0.05, 0.045), "audit_brows_front.png", 0.16)
render_subset(brow_all, (0, 0.045, 0.25), (0, 0.045, 0.045), "audit_brows_top.png", 0.16)

# Eye gaze group (Component74*, VerticalHorn, VerticalLever, CentralServoHorn, SG90, SG90.001, any eye parts)
eye_zone = set(n for n, (_, c, _) in named_stats.items() if abs(c[2]) < 25 and abs(c[0]) < 45 and c[1] > 0)
print("Eye gaze zone parts:", sorted(eye_zone))
render_subset(eye_zone, (0.20, 0.04, 0.0), (0, 0.04, 0.0), "audit_eyegaze_side.png", 0.12)
render_subset(eye_zone, (0, 0.04, 0.20), (0, 0.04, 0.0), "audit_eyegaze_top.png", 0.12)

# Jaw & Mouth group (Z < -0.020)
mouth_zone = set(n for n, (_, c, _) in named_stats.items() if c[2] < -20)
render_subset(mouth_zone, (0, 0.25, -0.06), (0, 0.04, -0.06), "audit_mouth_front.png", 0.14)
render_subset(mouth_zone, (0.25, 0.04, -0.06), (0, 0.04, -0.06), "audit_mouth_R.png", 0.13)
render_subset(mouth_zone, (-0.25, 0.04, -0.06), (0, 0.04, -0.06), "audit_mouth_L.png", 0.13)
