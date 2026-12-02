import bpy
import os
import math
import mathutils

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
OBJ_PATH = os.path.join(PROJECT_ROOT, "Printing and Assembly", "Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=OBJ_PATH, use_split_objects=False, use_split_groups=True, forward_axis='NEGATIVE_Y', up_axis='Z')

def get_verts_mm(name):
    o = bpy.data.objects[name]
    return [ (v.x*1000, v.y*1000, v.z*1000) for v in (o.matrix_world @ vv.co for vv in o.data.vertices) ]

def fit_circle_yz(pts):
    # Algebraic circle fit (Kasa) in YZ plane -> (cy, cz, r, max_err)
    n = len(pts)
    if n < 3: return None
    sy = sum(p[1] for p in pts) / n
    sz = sum(p[2] for p in pts) / n
    # Solve 3x3 normal equations for (y-sy)^2 + (z-sz)^2 + A*y + B*z + C = 0
    s_yy = s_yz = s_zz = s_yr = s_zr = s_r = 0.0
    for _, y, z in pts:
        dy, dz = y - sy, z - sz
        rr = dy*dy + dz*dz
        s_yy += dy*dy
        s_yz += dy*dz
        s_zz += dz*dz
        s_yr += dy*rr
        s_zr += dz*rr
        s_r  += rr
    mat = mathutils.Matrix((
        (s_yy, s_yz, 0.0),
        (s_yz, s_zz, 0.0),
        (0.0,  0.0,  float(n))
    ))
    # Wait: centered sums have sum(dy)=0, sum(dz)=0!
    rhs = mathutils.Vector((-s_yr, -s_zr, -s_r))
    if abs(mat.determinant()) < 1e-12:
        return None
    sol = mat.inverted() @ rhs
    A, B, C = sol.x, sol.y, sol.z
    cy_loc = -A / 2.0
    cz_loc = -B / 2.0
    r2 = cy_loc*cy_loc + cz_loc*cz_loc - C
    r = math.sqrt(max(0.0, r2))
    cy, cz = sy + cy_loc, sz + cz_loc
    errs = [abs(math.hypot(p[1]-cy, p[2]-cz) - r) for p in pts]
    return cy, cz, r, max(errs)

def cluster_by_x(pts, tol=0.05):
    xs = sorted(set(round(p[0], 2) for p in pts))
    groups = []
    for x in xs:
        if not groups or abs(x - groups[-1][-1]) > tol:
            groups.append([x])
        else:
            groups[-1].append(x)
    return [(sum(g)/len(g), [p for p in pts if g[0]-tol <= p[0] <= g[-1]+tol]) for g in groups]

print("\n--- HORNS (X-slices -> YZ features) ---")
for hn in ['4xTopLidHorn.003', '4xTopLidHorn.002', '4xTopLidHorn.001', '4xTopLidHorn']:
    vs = get_verts_mm(hn)
    print(f"\n{hn}:")
    for xm, pts in cluster_by_x(vs, tol=0.2):
        ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
        print(f"  x={xm:6.2f} (n={len(pts):4d}) Y[{min(ys):6.2f},{max(ys):6.2f}] Z[{min(zs):6.2f},{max(zs):6.2f}] ctr=({0.5*(min(ys)+max(ys)):6.2f},{0.5*(min(zs)+max(zs)):6.2f})")

print("\n--- SERVO SPLINES (X-slices) ---")
for sn in ['SG90.004', 'SG90.002', 'SG90.003', 'SG90.005']:
    vs = get_verts_mm(sn)
    pos_x = sum(p[0] for p in vs)/len(vs) > 0
    outer = [p for p in vs if (p[0] > 53.0 if pos_x else p[0] < -53.0)]
    print(f"\n{sn}:")
    for xm, pts in cluster_by_x(outer, tol=0.25):
        ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
        print(f"  x={xm:6.2f} (n={len(pts):4d}) Y[{min(ys):6.2f},{max(ys):6.2f}] Z[{min(zs):6.2f},{max(zs):6.2f}] ctr=({0.5*(min(ys)+max(ys)):6.2f},{0.5*(min(zs)+max(zs)):6.2f})")

print("\n--- LEVERS (inspect faces at ends) ---")
for ln in ['2xTopLidLever', '2xTopLidLever.001', '2xBottomLidLever', '2xBottomLidLever.001']:
    vs = get_verts_mm(ln)
    ys = [p[1] for p in vs]
    ymin, ymax = min(ys), max(ys)
    print(f"\n{ln}: X[{min(p[0] for p in vs):.2f},{max(p[0] for p in vs):.2f}] Y[{ymin:.2f},{ymax:.2f}] Z[{min(p[2] for p in vs):.2f},{max(p[2] for p in vs):.2f}]")
    # Print vertices grouped by Y proximity to ends to see bore rings!
    rear = [p for p in vs if p[1] < ymin + 10.0]
    front = [p for p in vs if p[1] > ymax - 10.0]
    for tag, pts in [("REAR", rear), ("FRONT", front)]:
        # Find X layers in lever end
        for xm, xpts in cluster_by_x(pts, tol=0.1):
            ys2 = [p[1] for p in xpts]; zs2 = [p[2] for p in xpts]
            print(f"  {tag:5s} x={xm:6.2f} (n={len(xpts):3d}) Y[{min(ys2):6.2f},{max(ys2):6.2f}] Z[{min(zs2):6.2f},{max(zs2):6.2f}]")
        # Inner stepped/bore faces sit at interior X or form inner loop!
        # Detect hole by finding vertices on mesh edges or looking at distance from outer rounded tip center
        # Wait: let's find vertices at each unique X that lie on a circle by testing interior radii from outer center!
        cy0 = 0.5*(min(p[1] for p in pts) + max(p[1] for p in pts))
        cz0 = 0.5*(min(p[2] for p in pts) + max(p[2] for p in pts))
        # Sort by distance from (cy0, cz0) and print histogram bins
        ds = sorted(math.hypot(p[1]-cy0, p[2]-cz0) for p in pts)
        print(f"  {tag:5s} approx_ctr=({cy0:.2f},{cz0:.2f}) | radial dists: min={ds[0]:.2f} 25%={ds[len(ds)//4]:.2f} 50%={ds[len(ds)//2]:.2f} max={ds[-1]:.2f}")
        # Inner ring vertices: take inner cluster around min radius
        inner = [p for p in pts if math.hypot(p[1]-cy0, p[2]-cz0) < ds[0] + 1.5]
        fit = fit_circle_yz(inner)
        if fit:
            print(f"  {tag:5s} inner_fit (n={len(inner)}): YZ=({fit[0]:.3f}, {fit[1]:.3f}) r={fit[2]:.3f} max_err={fit[3]:.3f}")

print("\n--- EYELID PINS & EYEBALLS ---")
for lidn in ['LidBR', 'LidBR.001', 'LidTR', 'LidTR.001']:
    vs = get_verts_mm(lidn)
    pos_x = sum(p[0] for p in vs)/len(vs) > 0
    # Outer arm vertices: |x| > 52.0
    arm = [p for p in vs if (p[0] > 52.0 if pos_x else p[0] < -52.0)]
    print(f"\n{lidn} arm |x|>52:")
    for xm, pts in cluster_by_x(arm, tol=0.25):
        ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
        print(f"  x={xm:6.2f} (n={len(pts):3d}) Y[{min(ys):6.2f},{max(ys):6.2f}] Z[{min(zs):6.2f},{max(zs):6.2f}] ctr=({0.5*(min(ys)+max(ys)):6.2f},{0.5*(min(zs)+max(zs)):6.2f})")
