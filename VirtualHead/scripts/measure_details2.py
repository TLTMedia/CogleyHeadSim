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
    o = bpy.data.objects[name]
    return [(v.x*1000, v.y*1000, v.z*1000) for v in (o.matrix_world @ vv.co for vv in o.data.vertices)]

print("=== 1. 4xTopLidHorn.003 & .001 PIN NECK vs SNAP HEAD ===")
for hn in ['4xTopLidHorn.003', '4xTopLidHorn.001']:
    vs = verts_mm(hn)
    print(f"\n{hn}:")
    for xlo, xhi in [(50.5, 51.8), (51.8, 53.5), (53.5, 55.6)]:
        pts = [p for p in vs if xlo <= p[0] <= xhi]
        if pts:
            ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
            print(f"  X[{xlo:.1f},{xhi:.1f}] n={len(pts):3d} YZ=({0.5*(min(ys)+max(ys)):.3f},{0.5*(min(zs)+max(zs)):.3f}) dia=({max(ys)-min(ys):.2f},{max(zs)-min(zs):.2f})")

print("\n=== 2. EYELID HINGE HOLE/BOSS (Base.002, LidBR, LidTR) ===")
# Check LidBR and LidTR vertices at |x| < 52 around hinge boss (|z| < 4, Y between 64 and 74)
for ln in ['LidBR', 'LidTR']:
    vs = verts_mm(ln)
    # The circular hinge sleeve on LidBR/LidTR sits near x=50..52, Y~68.5, Z~0
    sleeve = [p for p in vs if 49.0 <= p[0] <= 53.0 and abs(p[2]) < 4.5 and 64.0 <= p[1] <= 73.5]
    if sleeve:
        ys = [p[1] for p in sleeve]; zs = [p[2] for p in sleeve]
        print(f"  {ln} sleeve X[49,53] |Z|<4.5 Y[64,73.5] (n={len(sleeve)}): YZ=({0.5*(min(ys)+max(ys)):.3f},{0.5*(min(zs)+max(zs)):.3f}) dia=({max(ys)-min(ys):.2f},{max(zs)-min(zs):.2f})")
# Check Base.002 hinge pin/hole around Z=0, Y>65
vs_b = verts_mm('Base.002')
pts_b = [p for p in vs_b if p[1] > 64.0 and abs(p[2]) < 5.0]
if pts_b:
    ys = [p[1] for p in pts_b]; zs = [p[2] for p in pts_b]
    print(f"  Base.002 Y>64 |Z|<5 (n={len(pts_b)}): X[{min(p[0] for p in pts_b):.2f},{max(p[0] for p in pts_b):.2f}] Y[{min(ys):.2f},{max(ys):.2f}] Z[{min(zs):.2f},{max(zs):.2f}]")

print("\n=== 3. COMPONENT74 FRONT FACE (PUPIL ZONE) ===")
vs_e = verts_mm('Component74')
front = [p for p in vs_e if p[1] > 81.5]
# Check X and Z rings at Y > 82.9
disc = [p for p in vs_e if p[1] > 82.8]
if disc:
    xs = [p[0] for p in disc]; zs = [p[2] for p in disc]
    print(f"  Component74 front disc Y>82.8 (n={len(disc)}): X[{min(xs):.2f},{max(xs):.2f}] Z[{min(zs):.2f},{max(zs):.2f}] maxY={max(p[1] for p in disc):.2f}")

print("\n=== 4. BROW HORN HUB EXACT CHECK ===")
for bn, sn, x_lo, x_hi in [
    ('Part 3.003', 'MG90s_servo_FIX v1(Mirror).008', 63.0, 65.5),
    ('Part 3.002', 'MG90s_servo_FIX v1(Mirror).009', 11.2, 13.5),
]:
    bv = verts_mm(bn)
    sv = verts_mm(sn)
    # Check servo spline tip (smallest diameter cylinder on spline side)
    if '008' in sn:
        sp = [p for p in sv if p[0] > 62.5]
        hp = [p for p in bv if p[0] < 64.5 and p[1] < 27.0]
    else:
        sp = [p for p in sv if p[0] < 14.5]
        hp = [p for p in bv if p[0] > 12.5 and p[1] < 61.5]
    if sp and hp:
        s_yz = (0.5*(min(p[1] for p in sp)+max(p[1] for p in sp)), 0.5*(min(p[2] for p in sp)+max(p[2] for p in sp)))
        h_yz = (0.5*(min(p[1] for p in hp)+max(p[1] for p in hp)), 0.5*(min(p[2] for p in hp)+max(p[2] for p in hp)))
        print(f"  {bn} hub YZ={h_yz} dia=({max(p[1] for p in hp)-min(p[1] for p in hp):.2f},{max(p[2] for p in hp)-min(p[2] for p in hp):.2f}) | {sn} spline YZ={s_yz} dia=({max(p[1] for p in sp)-min(p[1] for p in sp):.2f},{max(p[2] for p in sp)-min(p[2] for p in sp):.2f})")
