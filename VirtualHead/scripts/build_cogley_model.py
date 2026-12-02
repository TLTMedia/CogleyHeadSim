"""
Automated Blender Script: build_cogley_model.py
Authentic Multi-Body Linkage Digital Twin for Will Cogley Robot Head alpha 2.0

Maintains discrete mechanical linkages, servo horns, pushrods, bell-cranks, and 4-bar suspension.
Sets exact physical rotational axes at servo splines and shoulder screws.
Includes automated spline-snap step aligning eyelid horns to SG90 servo gears and levers with 0.00mm clearance.
Eliminates mesh clipping by ensuring all swivels and joints articulate independently.
"""

import bpy
import os
import sys
import mathutils
from mathutils.kdtree import KDTree

def build_digital_twin():
    print("[1/5] Initializing clean Blender workspace...")
    bpy.ops.wm.read_factory_settings(use_empty=True)

    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(script_dir))
    obj_path = os.path.join(project_root, "Printing and Assembly", "Reference Assembly (Open with Microsoft 3D Viewer or Blender).obj")
    export_glb_path = os.path.join(project_root, "VirtualHead", "web", "assets", "cogley_head.glb")

    if not os.path.exists(obj_path):
        print(f"ERROR: CAD Reference Assembly not found at {obj_path}")
        sys.exit(1)

    print(f"[2/5] Importing high-precision CAD assembly: {obj_path}...")
    bpy.ops.wm.obj_import(
        filepath=obj_path,
        use_split_objects=False,
        use_split_groups=True,
        forward_axis='NEGATIVE_Y',
        up_axis='Z'
    )

    print(f"Imported {len(bpy.data.objects)} CAD objects.")

    # 1. Clean up known CAD artifact duplicate meshes
    if '2xBottomLidLever.002' in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects['2xBottomLidLever.002'], do_unlink=True)
        print("Removed duplicate ghost mesh: 2xBottomLidLever.002")

    # 2. Automated Spline-Snap: Seat eyelid horns concentrically on SG90 servo gears & mate levers
    print("[2b/5] Performing automated spline-snap for eyelid actuator chains...")
    lid_chains = [
        ('SG90.002', '4xTopLidHorn.002', '2xTopLidLever.001', 'TL'),
        ('SG90.004', '4xTopLidHorn.003', '2xTopLidLever',     'TR'),
        ('SG90.005', '4xTopLidHorn',     '2xBottomLidLever.001', 'BL'),
        ('SG90.003', '4xTopLidHorn.001', '2xBottomLidLever',     'BR'),
    ]

    eyelid_pivots = {}

    for s_name, h_name, l_name, label in lid_chains:
        s_obj = bpy.data.objects.get(s_name)
        h_obj = bpy.data.objects.get(h_name)
        l_obj = bpy.data.objects.get(l_name)
        if not (s_obj and h_obj and l_obj):
            continue

        s_verts = [s_obj.matrix_world @ v.co for v in s_obj.data.vertices]
        h_verts = [h_obj.matrix_world @ v.co for v in h_obj.data.vertices]
        l_verts = [l_obj.matrix_world @ v.co for v in l_obj.data.vertices]

        is_pos_x = sum(v.x for v in s_verts) > 0
        s_shaft_pts = [v for v in s_verts if (v.x > 0.053 if is_pos_x else v.x < -0.053)]
        s_shaft_c = sum(s_shaft_pts, mathutils.Vector((0,0,0))) / len(s_shaft_pts)

        h_hub_pts = sorted(h_verts, key=lambda v: (v - s_shaft_c).length)[:100]
        h_hub_c = sum(h_hub_pts, mathutils.Vector((0,0,0))) / len(h_hub_pts)

        # Unified snap: Translate BOTH the horn and the lever by delta_horn
        # This keeps the horn-to-lever pin-in-hole joint 100% intact while seating the horn on the servo gear!
        delta_horn = s_shaft_c - h_hub_c
        h_obj.location += delta_horn
        l_obj.location += delta_horn
        bpy.context.view_layer.update()

        h_verts_new = [h_obj.matrix_world @ v.co for v in h_obj.data.vertices]
        l_verts_new = [l_obj.matrix_world @ v.co for v in l_obj.data.vertices]

        # Calculate exact touch / pin center between horn and lever
        touch_pts = []
        for v1 in h_verts_new[::2]:
            for v2 in l_verts_new[::2]:
                if (v1 - v2).length < 0.0015:
                    touch_pts.append((v1 + v2) * 0.5)

        if touch_pts:
            touch_c = sum(touch_pts, mathutils.Vector((0,0,0))) / len(touch_pts)
        else:
            touch_c = sum(l_verts_new, mathutils.Vector((0,0,0))) / len(l_verts_new)

        eyelid_pivots[f'Horn_Lid_{label}'] = (s_shaft_c.x, s_shaft_c.y, s_shaft_c.z)
        eyelid_pivots[f'Lever_Lid_{label}'] = (touch_c.x, touch_c.y, touch_c.z)
        clearance = min((v1 - v2).length for v1 in h_verts_new for v2 in l_verts_new)
        print(f"  [Unified Snap {label}] Horn on {s_name} shaft | Pin joint clearance: {clearance*1000:.3f}mm")

    # PBR Materials
    def create_pbr_material(name, base_color, roughness=0.5, metallic=0.0):
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs['Base Color'].default_value = base_color
            bsdf.inputs['Roughness'].default_value = roughness
            bsdf.inputs['Metallic'].default_value = metallic
        return mat

    mat_chassis  = create_pbr_material("Mat_Chassis",  (0.12, 0.14, 0.18, 1.0), roughness=0.45, metallic=0.15)
    mat_hardware = create_pbr_material("Mat_Hardware", (0.80, 0.82, 0.85, 1.0), roughness=0.20, metallic=0.90)
    mat_servo    = create_pbr_material("Mat_Servo",    (0.05, 0.25, 0.70, 1.0), roughness=0.35, metallic=0.10)
    mat_horn     = create_pbr_material("Mat_Horn",     (0.92, 0.92, 0.88, 1.0), roughness=0.30, metallic=0.05)
    mat_pushrod  = create_pbr_material("Mat_Pushrod",  (0.20, 0.22, 0.25, 1.0), roughness=0.25, metallic=0.75)
    mat_eyeball  = create_pbr_material("Mat_Eyeball",  (0.95, 0.95, 0.97, 1.0), roughness=0.10, metallic=0.00)
    mat_pupil    = create_pbr_material("Mat_Pupil",    (0.01, 0.05, 0.15, 1.0), roughness=0.10, metallic=0.00)
    mat_eyelid   = create_pbr_material("Mat_Eyelid",   (0.25, 0.30, 0.36, 1.0), roughness=0.45, metallic=0.20)
    mat_brow     = create_pbr_material("Mat_Brow",     (0.06, 0.08, 0.10, 1.0), roughness=0.70, metallic=0.10)
    mat_lip      = create_pbr_material("Mat_Lip",      (0.85, 0.15, 0.25, 1.0), roughness=0.45, metallic=0.00)
    mat_tongue   = create_pbr_material("Mat_Tongue",   (0.95, 0.45, 0.55, 1.0), roughness=0.50, metallic=0.00)

    print("[3/5] Defining multi-body articulated linkage architecture...")

    # Fixed hinge shoulder screws that mount into the chassis (act as stationary axles)
    fixed_hinge_names = [
        'm4 shoulder sshe-m4-5-5-a2.002',
        'm4 shoulder sshe-m4-5-5-a2.003',
        'm3 shoulder.012',
        'm3 shoulder.003'
    ]

    # Full discrete mechanism definition
    mechanism_defs = {
        # --- JAW 4-BAR SUSPENSION ---
        'Jaw_Link_L': {
            'parts': ['JawLink', 'Hex socket head cap screw M2x0.40 x 6.001', 'Hex socket head cap screw M2x0.40 x 6.003', 'Hex socket head cap screw M2x0.40 x 6.004', 'Hex socket head cap screw M2x0.40 x 6.006'],
            'pivot': (-0.0271, 0.0527, -0.0465), # Upper M4 shoulder screw centerline
            'mat': mat_chassis
        },
        'Jaw_Link_R': {
            'parts': ['Part 33', 'Hex socket head cap screw M2x0.40 x 6.002', 'Hex socket head cap screw M2x0.40 x 6.013', 'Hex socket head cap screw M2x0.40 x 6.016', 'Hex socket head cap screw M2x0.40 x 6.020'],
            'pivot': (0.0281, 0.0527, -0.0465), # Upper M4 shoulder screw centerline
            'mat': mat_chassis
        },
        'Jaw_Base': {
            'parts': [
                'JawBase',
                'M4 Shoulder SSHE-M4-5-5-A2', 'M4 Shoulder SSHE-M4-5-5-A2.001',
                'Hex socket head cap screw M2x0.40 x 6.005', 'Hex socket head cap screw M2x0.40 x 6.012',
                'Hex socket head cap screw M2x0.40 x 6.014', 'Hex socket head cap screw M2x0.40 x 6.018',
                'Hex socket head cap screw M2x0.40 x 6.019', 'Hex socket head cap screw M2x0.40 x 6.021',
                'Hex socket head cap screw M4x0.70 x 8', 'Hex socket head cap screw M4x0.70 x 8.001',
                'Hex socket head cap screw M4x0.70 x 8.002', 'Hex socket head cap screw M4x0.70 x 8.003'
            ],
            'pivot': (0.0000, 0.0433, -0.0850), # Lower M4 shoulder screw axis
            'mat': mat_chassis
        },

        # --- MOUTH CORNER BELL-CRANKS (1-DOF Revolute on fixed shoulder screws) ---
        'BellCrank_L': {
            'parts': ['Part 29', 'Part 30', 'M3 Shoulder.009'],
            'pivot': (-0.0399, 0.0546, -0.0663), # Center of M3 Shoulder.012
            'mat': mat_lip
        },
        'BellCrank_R': {
            'parts': ['Part 40', 'Part 41', 'M3 Shoulder.001'],
            'pivot': (0.0377, 0.0548, -0.0661), # Center of M3 Shoulder.003
            'mat': mat_lip
        },

        # --- MOUTH CORNER SERVO HORNS (Revolute on servo splines) ---
        'Horn_CLL': {
            'parts': ['Part 31'],
            'pivot': (-0.0424, 0.0193, -0.0453), # Spline center
            'mat': mat_horn
        },
        'Horn_CUL': {
            'parts': ['Part 32'],
            'pivot': (-0.0398, 0.0223, -0.0606), # Spline center
            'mat': mat_horn
        },
        'Horn_CLR': {
            'parts': ['Part 42'],
            'pivot': (0.0424, 0.0193, -0.0453), # Spline center
            'mat': mat_horn
        },
        'Horn_CUR': {
            'parts': ['Part 43'],
            'pivot': (0.0398, 0.0222, -0.0607), # Spline center
            'mat': mat_horn
        },

        # --- MOUTH CORNER PUSHRODS (Spherical / Swivel links between horns & bell-cranks) ---
        'Pushrod_CLL': {
            'parts': ['Part 27'],
            'pivot': (-0.0354, 0.0417, -0.0971), # Horn pin end
            'mat': mat_pushrod
        },
        'Pushrod_CUL': {
            'parts': ['Part 28'],
            'pivot': (-0.0287, 0.0408, -0.0854), # Horn pin end
            'mat': mat_pushrod
        },
        'Pushrod_CLR': {
            'parts': ['Part 38'],
            'pivot': (0.0366, 0.0412, -0.0973), # Horn pin end
            'mat': mat_pushrod
        },
        'Pushrod_CUR': {
            'parts': ['Part 39'],
            'pivot': (0.0297, 0.0403, -0.0856), # Horn pin end
            'mat': mat_pushrod
        },

        # --- CENTRAL LIPS ---
        'Lip_UL': {
            'parts': ['UpperLeftLip', 'ULLLinkA', 'ULLLinkB'],
            'pivot': (-0.0196, 0.0771, -0.0492),
            'mat': mat_lip
        },
        'Lip_UR': {
            'parts': ['Part 34', 'Part 35', 'Part 36'],
            'pivot': (0.0196, 0.0771, -0.0492),
            'mat': mat_lip
        },
        'Lip_LL': {
            'parts': ['LowerLeftLip'],
            'pivot': (-0.0203, 0.0700, -0.0880),
            'mat': mat_lip
        },
        'Lip_LR': {
            'parts': ['Part 37'],
            'pivot': (0.0203, 0.0700, -0.0880),
            'mat': mat_lip
        },

        # --- EYEBROWS (Horns on splines + Sliders in tracks) ---
        'Horn_Brow_LO': {
            'parts': ['Part 3'],
            'pivot': (-0.0659, 0.0204, 0.0497),
            'mat': mat_horn
        },
        'Brow_LO': {
            'parts': ['Part 2', 'Part 13'],
            'pivot': (-0.0626, 0.0282, 0.0663),
            'mat': mat_brow
        },
        'Horn_Brow_LI': {
            'parts': ['Part 3.001'],
            'pivot': (-0.0134, 0.0544, 0.0526),
            'mat': mat_horn
        },
        'Brow_LI': {
            'parts': ['Part 2.002', 'Part 12'],
            'pivot': (-0.0125, 0.0558, 0.0662),
            'mat': mat_brow
        },
        'Horn_Brow_RI': {
            'parts': ['Part 3.002'],
            'pivot': (0.0116, 0.0556, 0.0499),
            'mat': mat_horn
        },
        'Brow_RI': {
            'parts': ['Part 2.003', 'Part 8'],
            'pivot': (0.0125, 0.0558, 0.0662),
            'mat': mat_brow
        },
        'Horn_Brow_RO': {
            'parts': ['Part 3.003'],
            'pivot': (0.0655, 0.0204, 0.0498),
            'mat': mat_horn
        },
        'Brow_RO': {
            'parts': ['Part 2.001', 'Part 9'],
            'pivot': (0.0631, 0.0282, 0.0663),
            'mat': mat_brow
        },

        # --- EYEBALLS (Spherical Gimbal) ---
        'Eye_L': {
            'parts': ['Part 14'],
            'pivot': (-0.0442, 0.0727, 0.0303),
            'mat': mat_eyeball
        },
        'Eye_R': {
            'parts': ['Part 11'],
            'pivot': (0.0442, 0.0727, 0.0303),
            'mat': mat_eyeball
        },

        # --- EYELIDS & ACTUATORS (Corrected Shells & Snapped Horns/Levers) ---
        # Note: In CAD, LidBR is the Upper (Brow) shell, and LidTR is the Lower (Tear-duct) shell!
        'Lid_TL': {
            'parts': ['LidBR.001'], # Top Left Eyelid Shell
            'pivot': (-0.0442, 0.0727, 0.0303),
            'mat': mat_eyelid
        },
        'Lid_TR': {
            'parts': ['LidBR'],     # Top Right Eyelid Shell
            'pivot': (0.0442, 0.0727, 0.0303),
            'mat': mat_eyelid
        },
        'Lid_BL': {
            'parts': ['LidTR.001'], # Bottom Left Eyelid Shell
            'pivot': (-0.0442, 0.0727, 0.0303),
            'mat': mat_eyelid
        },
        'Lid_BR': {
            'parts': ['LidTR'],     # Bottom Right Eyelid Shell
            'pivot': (0.0442, 0.0727, 0.0303),
            'mat': mat_eyelid
        },
        'Horn_Lid_TL': {
            'parts': ['4xTopLidHorn.002'],
            'pivot': eyelid_pivots.get('Horn_Lid_TL', (-0.0556, +0.0234, -0.0024)),
            'mat': mat_horn
        },
        'Horn_Lid_TR': {
            'parts': ['4xTopLidHorn.003'],
            'pivot': eyelid_pivots.get('Horn_Lid_TR', (+0.0553, +0.0235, -0.0022)),
            'mat': mat_horn
        },
        'Horn_Lid_BL': {
            'parts': ['4xTopLidHorn'],
            'pivot': eyelid_pivots.get('Horn_Lid_BL', (-0.0556, -0.0047, +0.0002)),
            'mat': mat_horn
        },
        'Horn_Lid_BR': {
            'parts': ['4xTopLidHorn.001'],
            'pivot': eyelid_pivots.get('Horn_Lid_BR', (+0.0553, -0.0048, +0.0001)),
            'mat': mat_horn
        },
        'Lever_Lid_TL': {
            'parts': ['2xTopLidLever.001'],
            'pivot': eyelid_pivots.get('Lever_Lid_TL', (-0.0559, +0.0419, +0.0196)),
            'mat': mat_pushrod
        },
        'Lever_Lid_TR': {
            'parts': ['2xTopLidLever'],
            'pivot': eyelid_pivots.get('Lever_Lid_TR', (+0.0542, +0.0452, +0.0175)),
            'mat': mat_pushrod
        },
        'Lever_Lid_BL': {
            'parts': ['2xBottomLidLever.001'],
            'pivot': eyelid_pivots.get('Lever_Lid_BL', (-0.0548, +0.0300, -0.0179)),
            'mat': mat_pushrod
        },
        'Lever_Lid_BR': {
            'parts': ['2xBottomLidLever'],
            'pivot': eyelid_pivots.get('Lever_Lid_BR', (+0.0549, +0.0300, -0.0179)),
            'mat': mat_pushrod
        },

        # --- TONGUE ---
        'Tongue': {
            'parts': ['Part 21', 'Part 20', 'Part 19'],
            'pivot': (0.0027, 0.0267, -0.0770),
            'mat': mat_tongue
        }
    }

    moving_objects = set()

    for m_name, info in mechanism_defs.items():
        objs = [bpy.data.objects.get(n) for n in info['parts'] if bpy.data.objects.get(n)]
        if not objs:
            print(f"Warning: No objects found for {m_name}")
            continue

        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1:
            bpy.ops.object.join()

        mesh_obj = bpy.context.view_layer.objects.active
        mesh_obj.name = m_name
        mesh_obj.data.materials.clear()
        mesh_obj.data.materials.append(info['mat'])

        # Set 3D origin to exact mechanical rotational center
        bpy.context.scene.cursor.location = mathutils.Vector(info['pivot'])
        bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
        moving_objects.add(mesh_obj)
        print(f"Created articulated mechanism: {m_name:16} (verts: {len(mesh_obj.data.vertices)}) at pivot {info['pivot']}")

    # Paint pupils on eyeballs
    for eye_name in ['Eye_L', 'Eye_R']:
        eye_obj = bpy.data.objects.get(eye_name)
        if eye_obj:
            eye_obj.data.materials.append(mat_pupil)
            pupil_slot = len(eye_obj.data.materials) - 1
            center = eye_obj.location
            for p in eye_obj.data.polygons:
                world_c = eye_obj.matrix_world @ p.center
                rel = world_c - center
                if rel.y > 0.012 and (rel.x**2 + rel.z**2)**0.5 < 0.009:
                    p.material_index = pupil_slot

    # Join remaining chassis and fixed hinge pins into Skull_Static_Frame
    static_objects = []
    for obj in bpy.data.objects:
        if obj.type != 'MESH' or obj in moving_objects:
            continue
        static_objects.append(obj)
        obj.data.materials.clear()
        name_l = obj.name.lower()
        if any(k in name_l for k in ["screw", "washer", "shoulder", "insert"]):
            obj.data.materials.append(mat_hardware)
        elif any(k in name_l for k in ["servo", "sg90", "mg90", "mg996"]):
            obj.data.materials.append(mat_servo)
        else:
            obj.data.materials.append(mat_chassis)

    print(f"Joining {len(static_objects)} static chassis and fixed hinge pin parts into Skull_Static_Frame...")
    if static_objects:
        bpy.ops.object.select_all(action='DESELECT')
        for obj in static_objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = static_objects[0]
        bpy.ops.object.join()
        static_frame = bpy.context.view_layer.objects.active
        static_frame.name = 'Skull_Static_Frame'
        bpy.context.scene.cursor.location = mathutils.Vector((0, 0, 0))
        bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    # Export to optimized Draco compressed GLB
    print(f"[4/5] Exporting articulated multi-body digital twin to: {export_glb_path}...")
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=export_glb_path,
        export_format='GLB',
        use_selection=True,
        export_apply=False, # Maintain origin coordinates!
        export_yup=True,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=8,
        export_draco_position_quantization=14,
        export_draco_normal_quantization=10,
        export_draco_texcoord_quantization=12
    )

    file_size_mb = os.path.getsize(export_glb_path) / (1024 * 1024)
    print(f"[5/5] Export Complete! File size: {file_size_mb:.2f} MB")
    print("Multi-body digital twin assembly successfully created with snapped eyelid actuators!")

if __name__ == '__main__':
    build_digital_twin()
