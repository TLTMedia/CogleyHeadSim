import bpy
import os
import math
import mathutils

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
OBJ_PATH = os.path.join(PROJECT_ROOT, "Printing and Assembly", "Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=OBJ_PATH, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

def verts_mm(name):
    o = bpy.data.objects.get(name)
    if not o: return []
    return [(v.x*1000, v.y*1000, v.z*1000) for v in (o.matrix_world @ vv.co for vv in o.data.vertices)]

def yz_box(pts):
    ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
    return 0.5*(min(ys)+max(ys)), 0.5*(min(zs)+max(zs)), max(ys)-min(ys), max(zs)-min(zs)

print("\n=== 1. EYEBALL & EYELID EXACT HINGE AXIS (in YZ & X) ===")
# Check Component74 outer spherical equator (max radial pts at Z~0 and max/min Z)
for en in ['Component74', 'Component74.001']:
    vs = verts_mm(en)
    xs = [p[0] for p in vs]; ys = [p[1] for p in vs]; zs = [p[2] for p in vs]
    cx = 0.5*(min(xs)+max(xs))
    cz = 0.5*(min(zs)+max(zs))
    R = 0.5*(max(zs)-min(zs)) # 15.99mm
    # Points at max/min Z or max/min X give exact Y of sphere center!
    top_z = [p for p in vs if abs(p[2] - max(zs)) < 0.2]
    bot_z = [p for p in vs if abs(p[2] - min(zs)) < 0.2]
    side_x = [p for p in vs if abs(abs(p[0]-cx) - 0.5*(max(xs)-min(xs))) < 0.2]
    front_y = [p for p in vs if abs(p[1] - max(ys)) < 0.2]
    print(f"  {en}: cx={cx:.3f}, cz={cz:.3f}, Z_R={R:.3f}, maxY={max(ys):.3f}")
    if top_z: print(f"    top_Z Y={sum(p[1] for p in top_z)/len(top_z):.3f}, side_X Y={sum(p[1] for p in side_x)/len(side_x):.3f}, front Y_ctr={max(ys)-R:.3f}")

# Check Base / Base.001 / Base.002 / Base.003 gimbal hinge holes around Y~70, Z~0
for bn in ['Base', 'Base.001', 'Base.002', 'Base.003']:
    vs = verts_mm(bn)
    tip = [p for p in vs if p[1] > 63.0]
    if tip:
        cy, cz, dy, dz = yz_box(tip)
        # Find hole inside tip (near max Y - 4mm? Let's print Z range at Y>66)
        tip2 = [p for p in vs if p[1] > 66.0]
        cy2, cz2, dy2, dz2 = yz_box(tip2)
        print(f"  {bn:10s} front Y>66 (n={len(tip2):3d}): Y[{min(p[1] for p in tip2):.2f},{max(p[1] for p in tip2):.2f}] Z[{min(p[2] for p in tip2):.2f},{max(p[2] for p in tip2):.2f}] ctr=({cy2:.3f},{cz2:.3f})")

# Check LidBR, LidTR hinge ring at x ~ ±52 (inner circular hinge boss on eyelid!)
for ln in ['LidBR', 'LidBR.001', 'LidTR', 'LidTR.001']:
    vs = verts_mm(ln)
    pos_x = sum(p[0] for p in vs)/len(vs) > 0
    # Outer pivot boss on Lid: look at vertices with |Z| < 5 and |X| > 49 and Y > 65
    boss = [p for p in vs if (p[0] > 49.0 if pos_x else p[0] < -49.0) and abs(p[2]) < 5.0 and p[1] > 65.0]
    if boss:
        cy, cz, dy, dz = yz_box(boss)
        print(f"  {ln:10s} hinge boss (n={len(boss):3d}): X[{min(p[0] for p in boss):.2f},{max(p[0] for p in boss):.2f}] YZ=({cy:.3f},{cz:.3f}) dia=({dy:.2f},{dz:.2f})")

print("\n=== 2. EYELID HORN PIN EXACT CYLINDER CHECK ===")
for hn in ['4xTopLidHorn.003', '4xTopLidHorn.002', '4xTopLidHorn.001', '4xTopLidHorn']:
    vs = verts_mm(hn)
    pos_x = sum(p[0] for p in vs)/len(vs) > 0
    # Look at ALL X layers of pin: x around ±50.5..55.5
    pin = [p for p in vs if (p[0] < 55.0 if pos_x else p[0] > -55.0)]
    # Pin has flat faces or snap chamfers? Check Y and Z histogram or circle fit at x_tip
    x_tip = min(p[0] for p in pin) if pos_x else max(p[0] for p in pin)
    # Check vertices at x near middle of pin (~52.5..55.0) which form cylinder without tip chamfer!
    mid_pin = [p for p in pin if (52.0 <= p[0] <= 54.5 if pos_x else -54.5 <= p[0] <= -52.0)]
    if not mid_pin:
        mid_pin = pin
    cy, cz, dy, dz = yz_box(mid_pin)
    xs_m = sorted(set(round(p[0],2) for p in pin))
    print(f"  {hn:16s}: pin X levels={xs_m[:6]}..{xs_m[-3:]} | mid_pin (n={len(mid_pin)}) YZ=({cy:.3f},{cz:.3f}) dia=({dy:.2f},{dz:.2f})")

print("\n=== 3. BROW HORN vs BROW SERVO SPLINE CHECK ===")
for bn, sn in [('Part 3.003', 'MG90s_servo_FIX v1(Mirror).008'), ('Part 3.002', 'MG90s_servo_FIX v1(Mirror).009')]:
    bv = verts_mm(bn)
    sv = verts_mm(sn)
    # Check horn hub vs servo spline
    b_xs = [p[0] for p in bv]; b_ys = [p[1] for p in bv]; b_zs = [p[2] for p in bv]
    s_xs = [p[0] for p in sv]; s_ys = [p[1] for p in sv]; s_zs = [p[2] for p in sv]
    # MG90s.008 faces +X (horn at X[61.2, 67.1], servo X[32.05, 63.95])
    # MG90s.009 faces -X (horn at X[10.0, 15.9], servo X[13.15, 45.05])
    if max(b_xs) > max(s_xs):
        s_tip = [p for p in sv if p[0] > max(s_xs) - 3.0]
        h_hub = [p for p in bv if p[0] > min(b_xs) + 3.0 and p[1] < 27.0]
    else:
        s_tip = [p for p in sv if p[0] < min(s_xs) + 3.0]
        h_hub = [p for p in bv if p[0] < max(b_xs) - 3.0 and p[1] < 61.0]
    sy, sz, sdy, sdz = yz_box(s_tip)
    hy, hz, hdy, hdz = yz_box(h_hub)
    print(f"  {bn} vs {sn}:")
    print(f"    servo tip YZ=({sy:.2f},{sz:.2f}) dia=({sdy:.2f},{sdz:.2f}) X[{min(p[0] for p in s_tip):.2f},{max(p[0] for p in s_tip):.2f}]")
    print(f"    horn  hub YZ=({hy:.2f},{hz:.2f}) dia=({hdy:.2f},{hdz:.2f}) X[{min(p[0] for p in h_hub):.2f},{max(p[0] for p in h_hub):.2f}]")

print("\n=== 4. EYE GAZE HORNS & SERVOS ===")
for hn, sn in [('VerticalHorn', 'SG90'), ('CentralServoHorn', 'SG90.001')]:
    hv = verts_mm(hn); sv = verts_mm(sn)
    print(f"  {hn} X[{min(p[0] for p in hv):.2f},{max(p[0] for p in hv):.2f}] Y[{min(p[1] for p in hv):.2f},{max(p[1] for p in hv):.2f}] Z[{min(p[2] for p in hv):.2f},{max(p[2] for p in hv):.2f}]")
    print(f"  {sn} X[{min(p[0] for p in sv):.2f},{max(p[0] for p in sv):.2f}] Y[{min(p[1] for p in sv):.2f},{max(p[1] for p in sv):.2f}] Z[{min(p[2] for p in sv):.2f},{max(p[2] for p in sv):.2f}]")
    if hn == 'VerticalHorn':
        s_tip = [p for p in sv if p[0] > max(p[0] for p in sv) - 3.0]
        print(f"    SG90 tip X>{max(p[0] for p in sv)-3:.2f}: YZ={yz_box(s_tip)}")
    else:
        s_tip = [p for p in sv if p[2] > max(p[2] for p in sv) - 3.0]
        xs = [p[0] for p in s_tip]; ys = [p[1] for p in s_tip]
        print(f"    SG90.001 tip Z>{max(p[2] for p in sv)-3:.2f}: XY=({0.5*(min(xs)+max(xs)):.2f},{0.5*(min(ys)+max(ys)):.2f}) dia=({max(xs)-min(xs):.2f},{max(ys)-min(ys):.2f})")

print("\n=== 5. BROW CORRUGATED BANDS (Part 11 / Part 14) CONNECTIONS ===")
for pband, parts_near in [('Part 14', ['Part 12', 'Part 13', 'Part 2', 'Part 2.002']), ('Part 11', ['Part 8', 'Part 9', 'Part 2.001', 'Part 2.003'])]:
    vb = verts_mm(pband)
    print(f"  {pband}: X[{min(p[0] for p in vb):.2f},{max(p[0] for p in vb):.2f}] Y[{min(p[1] for p in vb):.2f},{max(p[1] for p in vb):.2f}] Z[{min(p[2] for p in vb):.2f},{max(p[2] for p in vb):.2f}]")
    for pn in parts_near:
        vp = verts_mm(pn)
        print(f"    {pn:10s}: X[{min(p[0] for p in vp):.2f},{max(p[0] for p in vp):.2f}] Y[{min(p[1] for p in vp):.2f},{max(p[1] for p in vp):.2f}] Z[{min(p[2] for p in vp):.2f},{max(p[2] for p in vp):.2f}]")
