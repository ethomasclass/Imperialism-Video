"""Walk-cycle pose-guide templates for Google Flow (character-neutral, reusable).

Two modes:
  1. Blender (renders the guides):
       blender -b --factory-startup -P ep3/tools/pose_guides.py
  2. System Python with Pillow (contact sheet + layout overlay check):
       python ep3/tools/pose_guides.py --sheet
     (set POSE_CHECK_DIR to put the _check overlays somewhere other than the output folder)

A plain grey artist's mannequin is built from primitives and posed by forward kinematics from the
joint-angle table WALK below. Character's RIGHT arm/leg dark grey, LEFT arm/leg light grey, dark toe cap
on the right foot. Flat Workbench shading, no shadows, background pure #00FF00, no text.

Layout matches TEMPLATE_v3_three_figures.png (1920x1080) scaled to 1376x768:
  box centres x = 231.5, 687.6, 1144.2 px; ground line y = 689.8 px; standing figure ~80 % of the box height.
"""
import os
import sys
import math

OUT_DIR = os.environ.get("POSE_OUT_DIR") or r"C:\15minhistorystyle\projects\American_Imperialism\flow_templates\pose_guides"
TEMPLATE = r"C:\15minhistorystyle\projects\American_Imperialism\ep1\flow\refs\TEMPLATE_v3_three_figures.png"
W, H = 1376, 768
SX, SY = W / 1920.0, H / 1080.0
BOX_CX = [323.0 * SX, 959.5 * SX, 1596.5 * SX]      # template box centres, scaled
GROUND_PY = 970.0 * SY                                # template ground line, scaled
BOX_H = (1020 - 50) * SY
FIG_H_M = 1.755                                       # mannequin standing height (m)
PPM = 0.80 * BOX_H / FIG_H_M                          # pixels per metre: standing figure = 80 % of box

# ---------------------------------------------------------------- colours (sRGB 0-255)
COL = {
    "body": (140, 140, 140),
    "dark": (70, 70, 70),       # character's RIGHT arm and leg
    "light": (210, 210, 210),   # character's LEFT arm and leg
    "toe": (25, 25, 25),        # toe cap, right foot
    "nose": (118, 118, 118),
    "eye": (40, 40, 40),
}
OUTLINE = (45, 45, 45)

# ---------------------------------------------------------------- views (yaw of the figure, degrees)
# The mannequin is built facing +Y (its right side is +X). Camera looks along +Y from -Y.
VIEW_YAW = {
    "front": 180.0,          # walking straight toward camera
    "q_front": -135.0,       # 3/4 front, walking toward image-right
    "profile": -90.0,        # strict profile, facing image-right
    "q_back": -45.0,         # 3/4 back, walking away toward image-right
    "back": 0.0,             # walking straight away
    "q_front_left": 135.0,   # 3/4 front, facing image-left (turnaround only)
}

# Camera tilt (deg, still orthographic). A level ortho camera makes front/back/3-4 walks unreadable
# (both feet on the same image line), so those views look down slightly: the forward foot sits lower in the
# image. The profile stays strictly level.
WALK_ELEV = {"front": 10.0, "q_front": 10.0, "profile": 0.0, "q_back": 10.0, "back": 10.0}
SIT_ELEV = 8.0

# ---------------------------------------------------------------- walk table
# Per frame, for the LEADING side "L" (the leg that is forward/stance in frames 1-3) and trailing "R".
# Leg: hip flex (+ = thigh forward), knee bend (+ = bent), ankle (+ = toe up); ankle None = solved so the
# toe touches the ground (push-off). Arm: shoulder flex (+ = forward), elbow bend (+ = bent).
# Body: pelvis yaw (deg, + = toward the trailing side), chest counter-yaw, spine lean (+ = forward).
# Frames 4-6 are the mirror (sides swapped). Head height comes out of the grounding:
# down lowest, passing highest.
WALK = [
    # 1 contact: lead heel down in front, trail leg back on its toe
    dict(L=(21, 3, 0), R=(-17, 12, None), aL=(-17, 8), aR=(18, 22), pelvis=5, chest=-6, lean=3),
    # 2 down: weight sinks onto lead leg (knee bent, lowest)
    dict(L=(20, 42, 22), R=(-25, 20, None), aL=(-19, 9), aR=(20, 26), pelvis=3, chest=-5, lean=4),
    # 3 passing: lead leg straight under body, trail leg bent swinging past it (highest)
    dict(L=(1, 2, -1), R=(24, 64, 20), aL=(-4, 10), aR=(5, 16), pelvis=0, chest=0, lean=3),
]
ARM_ABD = 7.0     # arms held slightly away from the body
LEG_ABD = 1.5


def walk_frame(i):
    """Frame index 0-5 -> dict with explicit 'left'/'right' keys."""
    f = WALK[i % 3]
    if i < 3:   # frames 1-3: LEFT leg leads
        return dict(left=f["L"], right=f["R"], arm_left=f["aL"], arm_right=f["aR"],
                    pelvis=-f["pelvis"], chest=-f["chest"], lean=f["lean"])
    return dict(left=f["R"], right=f["L"], arm_left=f["aR"], arm_right=f["aL"],
                pelvis=f["pelvis"], chest=f["chest"], lean=f["lean"])


STAND = dict(left=(1, 2, -1), right=(1, 2, -1), arm_left=(2, 10), arm_right=(2, 10),
             pelvis=0, chest=0, lean=1, leg_abd=3.0, arm_abd=9.0)
SIT = dict(left=(88, 92, 4), right=(86, 88, 2), arm_left=(14, 62), arm_right=(12, 64),
           pelvis=0, chest=0, lean=6, leg_abd=6.0, arm_abd=8.0, seated=True)


# =================================================================== v3 library (facing v3, Dec 2026)
# Run:  blender -b --factory-startup -P ep3/tools/pose_guides.py -- v3 [PG_P_point PG_T1 ...]
#       (default mode is v3; "v2" re-renders the Nov 29 walk/turn/sit files, which v3 never touches)
_ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = "v2" if "v2" in _ARGS else "v3"
ONLY = [a for a in _ARGS if a.startswith("PG_")]   # optional name-prefix filter for quick iteration

HEAD_V3, HEAD_OFF_V3 = 0.90, 0.105   # smaller head: ~7.7 heads crown-to-chin (v2 was ~7.1)
BOX_TOP_PY = 50.0 * SY               # template box top, scaled
PPM_V3 = 0.73 * BOX_H / FIG_H_M      # standing figure = 73 % of the box, so raised arms and props fit
ELEV_V3 = 10.0                       # camera tilt for every bearing except the strict profile (90)
COL_PROP = (105, 120, 150)           # props: cool slate grey, distinct from the neutral body and limbs


def _pose(**kw):
    base = dict(left=(1, 2, -1), right=(1, 2, -1), pelvis=0, chest=0, lean=1, leg_abd=3.0, arm_abd=9.0)
    base.update(kw)
    return base


# Hands are placed by IK: handR/handL = dict(p=hand-centre position, pole=elbow direction, roll=wrist roll deg),
# all in the figure's own frame (faces +Y, its RIGHT side is +X, z up, standing ground ~0, shoulders z 1.425,
# x +-0.19). Arms without a hand spec hang relaxed (FK). Props are in the same frame.
_RIFLE_SH_A, _RIFLE_SH_B = (0.21, 0.17, 0.98), (0.19, -0.264, 2.15)
POSES_V3 = {
    "point": _pose(handR=dict(p=(0.46, 0.53, 1.58), pole=(0, -0.3, -1))),   # forward-out, a little up
    "wave": _pose(handR=dict(p=(0.40, 0.10, 1.80), pole=(1, -0.3, -0.8))),
    "hat_raised": _pose(handR=dict(p=(0.26, 0.08, 1.98), pole=(1, 0, 0)),
                        props=[("hat", (0.275, 0.085, 2.09), 15)]),
    "applaud": _pose(handR=dict(p=(0.026, 0.27, 1.22), pole=(0.7, -0.2, -1)),
                     handL=dict(p=(-0.026, 0.27, 1.22), pole=(-0.7, -0.2, -1))),
    "hand_heart": _pose(handR=dict(p=(-0.05, 0.135, 1.27), pole=(1, -0.2, -0.6), roll=90)),
    "hold_up": _pose(handR=dict(p=(0.45, 0.10, 1.90), pole=(1, 0, -0.4)),
                     handL=dict(p=(-0.45, 0.10, 1.90), pole=(-1, 0, -0.4)),
                     props=[("box", (0.95, 0.025, 0.45), (0, 0.10, 2.0), (0, 0, 0))]),
    "read": _pose(handR=dict(p=(0.215, 0.33, 1.19), pole=(1, -0.5, -1)),
                  handL=dict(p=(-0.215, 0.33, 1.19), pole=(-1, -0.5, -1)),
                  head_pitch=-26, neck_pitch=-12,
                  props=[("box", (0.42, 0.012, 0.30), (0, 0.33, 1.20), (-35, 0, 0))]),
    "carry": _pose(handR=dict(p=(0.25, 0.30, 1.08), pole=(0.5, -1, -0.6)),
                   handL=dict(p=(-0.25, 0.30, 1.08), pole=(-0.5, -1, -0.6)),
                   props=[("box", (0.46, 0.36, 0.34), (0, 0.30, 1.10), (0, 0, 0))]),
    "shoulder_load": _pose(handR=dict(p=(0.20, 0.20, 1.47), pole=(0.4, 0.3, -1)),
                           props=[("ell", (0.13, 0.27, 0.14), (0.23, -0.06, 1.50), (10, 0, 0))]),
    "rope_pull": _pose(lean=-10, left=(28, 4, 18), right=(-8, 22, -8),
                       handR=dict(p=(0.03, 0.38, 1.82), pole=(1, -0.3, -0.8)),
                       handL=dict(p=(-0.03, 0.24, 1.70), pole=(-1, -0.3, -0.8)),
                       # rope runs forward and up from the hands; its tail hangs down in front of the body
                       props=[("cyl", 0.016, (0, 0.164, 1.635), (0, 0.72, 2.11)),
                              ("cyl", 0.016, (0, 0.164, 1.635), (0, 0.30, 0.62))]),
    "rifle_rest": _pose(handR=dict(p=(0.255, 0.06, 0.95), pole=(0.3, -1, 0)),
                        props=[("rifle", (0.27, 0.07, 0.0), (0.27, 0.07, 1.25), True)]),
    "rifle_shoulder": _pose(handR=dict(p=(0.21, 0.17, 1.00), pole=(0.3, -1, -0.5)),
                            props=[("rifle", _RIFLE_SH_A, _RIFLE_SH_B, False)]),
    "look_up": _pose(head_pitch=34, neck_pitch=16),
    "kneel": _pose(pelvis_z=0.51, right=(0, 90, -75), left=(90, 90, 0), leg_abd=5, lean=2,
                   handL=dict(p=(-0.11, 0.46, 0.57), pole=(-0.5, -0.3, -1))),
    "sit_chair": _pose(pelvis_z=0.52, left=(88, 90, 2), right=(88, 90, 2), leg_abd=6, lean=4,
                       handR=dict(p=(0.12, 0.38, 0.58), pole=(0.6, -0.4, -1)),
                       handL=dict(p=(-0.12, 0.38, 0.58), pole=(-0.6, -0.4, -1)),
                       props=[("seat", 0.42, 0.38, -0.04)]),
    "arms_crossed": _pose(handR=dict(p=(-0.17, 0.17, 1.17), pole=(0.6, -0.3, -1)),
                          handL=dict(p=(0.16, 0.13, 1.21), pole=(-0.6, -0.3, -1))),
    "hands_behind": _pose(leg_abd=7, handR=dict(p=(0.035, -0.16, 0.98), pole=(1, 0.3, -0.3)),
                          handL=dict(p=(-0.035, -0.17, 0.99), pole=(-1, 0.3, -0.3))),
    "salute": _pose(handR=dict(p=(0.11, 0.10, 1.665), pole=(1, 0, -0.2))),
    "shovel": _pose(lean=30, pelvis_z=0.85, left=(30, 35, 10), right=(-8, 30, -12),
                    handR=dict(p=(0.18, 0.05, 0.98), pole=(0.3, -1, -0.3)),
                    handL=dict(p=(0.04, 0.30, 0.70), pole=(-0.6, -0.3, -1)),
                    props=[("shovel", (0.2325, -0.044, 1.085), (-0.135, 0.6125, 0.35))]),
}
POSE_ORDER = list(POSES_V3)


# =================================================================== Blender side
def blender_main():
    import bpy
    import bmesh
    from mathutils import Vector

    def srgb_to_lin(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    def lin(rgb):
        return tuple(srgb_to_lin(v) for v in rgb)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    # ---------------------------------------------------------- geometry helpers
    def capsule_mesh(name, r1, r2, length, seg=32, rings=16):
        """Capsule hanging from the origin along -Z: top sphere r1 at z=0, bottom sphere r2 at z=-length."""
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
        for v in bm.verts:
            x, y, z = v.co
            if z >= 0:
                v.co = Vector((x * r1, y * r1, z * r1))
            else:
                v.co = Vector((x * r2, y * r2, z * r2 - length))
        bm.to_mesh(me)
        bm.free()
        return me

    def ellipsoid_mesh(name, sx, sy, sz, seg=32, rings=16):
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        bm.to_mesh(me)
        bm.free()
        return me

    def egg_mesh(name, sx, sy, sz_top, sz_bot, chin=0.85):
        """Egg head: rounder/bigger at the top, narrower toward the chin."""
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
        for v in bm.verts:
            x, y, z = v.co
            if z >= 0:
                v.co = Vector((x * sx, y * sy, z * sz_top))
            else:
                k = 1.0 - (1.0 - chin) * (-z)
                v.co = Vector((x * sx * k, y * sy * k, z * sz_bot))
        bm.to_mesh(me)
        bm.free()
        return me

    rig_meshes = {}

    def empty(name, parent=None, loc=(0, 0, 0)):
        e = bpy.data.objects.new(name, None)
        scene.collection.objects.link(e)
        e.parent = parent
        e.location = loc
        e.rotation_mode = "XYZ"
        return e

    def part(name, me, parent, colour, loc=(0, 0, 0), rot=(0, 0, 0), tag=None, rig=None):
        o = bpy.data.objects.new(name, me)
        scene.collection.objects.link(o)
        o.parent = parent
        o.location = loc
        o.rotation_euler = rot
        o.color = lin(colour) + (1.0,)
        if rig is not None:
            rig_meshes[rig].append((o, tag))
        return o

    # ---------------------------------------------------------- mannequin
    HIP_H = 0.92          # standing hip-joint height (m)
    THIGH, SHIN = 0.43, 0.41
    UPPER, FORE = 0.29, 0.26

    def build_rig(tag, hs=1.0, head_off=0.115):
        """hs = head scale (1.0 = the v2 head, ~7.1 heads tall; v3 uses HEAD_V3 for ~7.6 heads)."""
        rig_meshes[tag] = []
        J = {}
        root = empty(tag + "_root")
        pelvis = empty(tag + "_pelvis", root, (0, 0, HIP_H + 0.03))
        J["root"], J["pelvis"] = root, pelvis
        part(tag + "_pelvisM", ellipsoid_mesh("pel", 0.165, 0.11, 0.105), pelvis, COL["body"],
             rig=tag, tag="body")
        spine = empty(tag + "_spine", pelvis, (0, 0, 0.07))
        J["spine"] = spine
        part(tag + "_waist", ellipsoid_mesh("waist", 0.125, 0.09, 0.10), spine, COL["body"],
             (0, -0.005, 0.03), rig=tag, tag="body")
        chest = empty(tag + "_chest", spine)
        J["chest"] = chest
        # chest: capsule turned to point up (180 deg about X), wider at the shoulders, flattened front-back
        part(tag + "_chestM", capsule_mesh("chest", 0.115, 0.165, 0.17), chest, COL["body"],
             (0, 0, 0.10), (math.pi, 0, 0), rig=tag, tag="body").scale = (1.0, 0.62, 1.0)
        neck = empty(tag + "_neck", chest, (0, 0.0, 0.43))
        J["neck"] = neck
        part(tag + "_neckM", capsule_mesh("neck", 0.045, 0.047, 0.07), neck, COL["body"],
             (0, 0, 0.07), rig=tag, tag="body")
        head = empty(tag + "_head", neck, (0, 0.01, 0.07))
        J["head"] = head
        part(tag + "_headM", egg_mesh("head", 0.088 * hs, 0.105 * hs, 0.135 * hs, 0.115 * hs), head,
             COL["body"], (0, 0.0, head_off), rig=tag, tag="body")
        # face-direction cue: nose bump and two small eyes (scaled with the head about its centre)
        hc = head_off

        def fz(z):
            return hc + (z - 0.115) * hs
        part(tag + "_nose", ellipsoid_mesh("nose", 0.017 * hs, 0.03 * hs, 0.024 * hs), head, COL["nose"],
             (0, 0.098 * hs, fz(0.088)), (math.radians(-10), 0, 0), rig=tag, tag="face")
        for sx in (-1, 1):
            part(tag + "_eye%d" % sx, ellipsoid_mesh("eye", 0.012 * hs, 0.008 * hs, 0.012 * hs), head,
                 COL["eye"], (sx * 0.036 * hs, 0.093 * hs, fz(0.125)), rig=tag, tag="face")
        for side, sx in (("R", 1), ("L", -1)):
            colour = COL["dark"] if side == "R" else COL["light"]
            # leg
            hip = empty(tag + "_hip" + side, pelvis, (sx * 0.088, 0, -0.03))
            part(tag + "_thigh" + side, capsule_mesh("thigh", 0.074, 0.054, THIGH), hip, colour,
                 rig=tag, tag="leg" + side)
            knee = empty(tag + "_knee" + side, hip, (0, 0, -THIGH))
            part(tag + "_shin" + side, capsule_mesh("shin", 0.049, 0.04, SHIN), knee, colour,
                 rig=tag, tag="leg" + side)
            ankle = empty(tag + "_ankle" + side, knee, (0, 0, -SHIN))
            foot = part(tag + "_foot" + side, capsule_mesh("foot", 0.037, 0.036, 0.20), ankle, colour,
                        (0, -0.045, -0.042), (math.pi / 2, 0, 0), rig=tag, tag="foot" + side)
            foot.scale = (1.0, 0.82, 1.0)   # local Y = world up after the 90 deg turn: flatten the foot
            if side == "R":
                part(tag + "_toecap", ellipsoid_mesh("toe", 0.041, 0.038, 0.034), ankle, COL["toe"],
                     (0, 0.158, -0.042), rig=tag, tag="foot" + side)
            J["hip" + side], J["knee" + side], J["ankle" + side] = hip, knee, ankle
            # arm
            sh = empty(tag + "_shoulder" + side, chest, (sx * 0.19, 0, 0.405))
            part(tag + "_upper" + side, capsule_mesh("upper", 0.05, 0.04, UPPER), sh, colour,
                 rig=tag, tag="arm" + side)
            el = empty(tag + "_elbow" + side, sh, (0, 0, -UPPER))
            part(tag + "_fore" + side, capsule_mesh("fore", 0.036, 0.031, FORE), el, colour,
                 rig=tag, tag="arm" + side)
            wr = empty(tag + "_wrist" + side, el, (0, 0, -FORE))
            part(tag + "_hand" + side, ellipsoid_mesh("hand", 0.024, 0.042, 0.082), wr, colour,
                 (0, 0.004, -0.075), rig=tag, tag="arm" + side)
            J["shoulder" + side], J["elbow" + side], J["wrist" + side] = sh, el, wr
        return J

    R = math.radians

    def pose_rig(J, p, yaw):
        J["root"].location = (0, 0, 0)
        J["root"].rotation_euler = (0, 0, R(yaw))
        # v3 extras (all default to the v2 behaviour): pelvis height, head/neck pitch (+ = up), head yaw
        J["pelvis"].location = (0, 0, p.get("pelvis_z", HIP_H + 0.03))
        leg_abd = p.get("leg_abd", LEG_ABD)
        arm_abd = p.get("arm_abd", ARM_ABD)
        J["pelvis"].rotation_euler = (0, 0, R(p["pelvis"]))
        J["spine"].rotation_euler = (R(-p["lean"]), 0, R(-p["pelvis"] * 0.5))
        J["chest"].rotation_euler = (0, 0, R(p["chest"]))
        J["neck"].rotation_euler = (R(p["lean"] * 0.6 + p.get("neck_pitch", 0)), 0, R(-p["chest"] * 0.6))
        J["head"].rotation_euler = (R(p["lean"] * 0.4 + p.get("head_pitch", 0)), 0, R(p.get("head_yaw", 0)))
        for side, key, akey, sgn in (("L", "left", "arm_left", 1), ("R", "right", "arm_right", -1)):
            hip, knee, ank = p[key]
            J["hip" + side].rotation_euler = (R(hip), R(sgn * leg_abd), 0)
            J["knee" + side].rotation_euler = (R(-knee), 0, 0)
            J["ankle" + side].rotation_euler = (R(ank if ank is not None else 0), R(-sgn * leg_abd), 0)
            sh, el = p.get(akey, (2, 10))
            J["shoulder" + side].rotation_mode = "XYZ"
            J["shoulder" + side].rotation_euler = (R(sh), R(sgn * arm_abd), 0)
            J["elbow" + side].rotation_euler = (R(el), 0, 0)
            J["wrist" + side].rotation_euler = (R(-4), 0, 0)
        bpy.context.view_layer.update()

    def world_pts(tag, which):
        pts = []
        for o, t in rig_meshes[tag]:
            if which is None or t in which:
                mw = o.matrix_world
                pts.extend(mw @ v.co for v in o.data.vertices)
        return pts

    def minz(tag, which):
        return min(v.z for v in world_pts(tag, which))

    def solve_trailing_ankle(tag, J, trail_side, lead_side):
        """Set the trailing ankle so its toe touches the same ground as the lead foot.
        The foot's lowest point is not monotonic in the ankle angle (toe down lifts the heel), so scan from
        toe-down (-60) toward toe-up and take the first angle where the foot is no longer below the ground
        (= toe contact). If it never reaches the ground, take the angle that gets closest."""
        best, best_d = None, None
        a = -60.0
        prev_below = None
        while a <= 30.0:
            J["ankle" + trail_side].rotation_euler.x = R(a)
            bpy.context.view_layer.update()
            d = minz(tag, {"foot" + trail_side}) - minz(tag, {"foot" + lead_side})
            if prev_below and d >= 0:
                return a
            prev_below = d < 0
            if best_d is None or abs(d) < best_d:
                best, best_d = a, abs(d)
            a += 0.5
        J["ankle" + trail_side].rotation_euler.x = R(best)
        bpy.context.view_layer.update()
        return best

    def ground_and_place(tag, J, box_x_world, seated=False):
        bpy.context.view_layer.update()
        J["root"].location.z -= minz(tag, None)
        bpy.context.view_layer.update()
        if cam_state["elev"] > 0:
            # tilted camera: slide the figure in depth so the floor point under the pelvis sits on the
            # ground line (y = 0). The forward foot then lands a little below the line and the back foot a
            # little above it, and the head bob still reads (down lowest, passing highest) in every view.
            # Seated: there is no weight over the pelvis, so the feet (mid-point of the ankles) go on the line.
            if seated:
                ref_y = 0.5 * (J["ankleL"].matrix_world.translation.y + J["ankleR"].matrix_world.translation.y)
            else:
                ref_y = J["pelvis"].matrix_world.translation.y
            J["root"].location.y -= ref_y
            bpy.context.view_layer.update()
        pts = world_pts(tag, None)
        xmin, xmax = min(v.x for v in pts), max(v.x for v in pts)
        J["root"].location.x += box_x_world - 0.5 * (xmin + xmax)
        bpy.context.view_layer.update()

    # ---------------------------------------------------------- scene
    V3 = MODE == "v3"
    if V3:
        rigs = [build_rig("m%d" % i, HEAD_V3, HEAD_OFF_V3) for i in range(3)]
    else:
        rigs = [build_rig("m%d" % i) for i in range(3)]
    tags = ["m0", "m1", "m2"]
    PPM_USE = PPM_V3 if V3 else PPM

    cam_d = bpy.data.cameras.new("cam")
    cam_d.type = "ORTHO"
    cam_d.sensor_fit = "HORIZONTAL"
    cam_d.ortho_scale = W / PPM_USE
    cam_d.clip_end = 100
    cam = bpy.data.objects.new("cam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam_state = {"elev": 0.0}

    def set_camera(elev_deg):
        """Orthographic camera looking along +Y, tilted down by elev_deg. World origin lands on the
        template ground line at the image centre column."""
        e = R(elev_deg)
        d = Vector((0, math.cos(e), -math.sin(e)))    # view direction
        u = Vector((0, math.sin(e), math.cos(e)))     # screen up
        cam.rotation_euler = (math.pi / 2 - e, 0, 0)
        cam.location = -20 * d + u * ((GROUND_PY - H / 2.0) / PPM_USE)
        cam_state["elev"] = elev_deg
        cam_state["u"] = u

    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light = "FLAT"
    sh.color_type = "OBJECT"
    sh.show_shadows = False
    sh.show_cavity = False
    sh.show_specular_highlight = False
    sh.show_object_outline = True
    sh.object_outline_color = lin(OUTLINE)
    scene.display.render_aa = "32"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.render.dither_intensity = 0.0
    # Workbench never renders its background as exact #00FF00 (comes out ~(8,255,8)), so render with a
    # transparent film and composite onto pure green ourselves (write_green_png).
    scene.render.film_transparent = True
    scene.render.resolution_x = W
    scene.render.resolution_y = H
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"

    def write_green_png(src, dst):
        """Alpha-composite the RGBA render over pure #00FF00 and write an 8-bit RGB PNG."""
        import numpy as np
        import zlib
        import struct
        srcs = [src] if isinstance(src, str) else list(src)
        a = col = None
        for s in srcs:   # v3 renders each slot separately: keep, per pixel, the slot with the most alpha
            img = bpy.data.images.load(s)
            w, h = img.size
            px = np.array(img.pixels[:], dtype=np.float64).reshape(h, w, 4)[::-1]   # stored bytes / 255
            bpy.data.images.remove(img)
            if a is None:
                a, col = px[:, :, 3:4].copy(), px[:, :, :3].copy()
            else:
                m = px[:, :, 3:4] > a
                a = np.where(m, px[:, :, 3:4], a)
                col = np.where(m, px[:, :, :3], col)
        # Workbench leaves alpha at ~1/255 in the empty background and ~254/255 inside solid areas: snap both
        a = np.where(a < 3.0 / 255.0, 0.0, np.where(a > 252.0 / 255.0, 1.0, a))
        rgb = col * a + np.array([0.0, 1.0, 0.0]) * (1.0 - a)   # PNG alpha is straight
        out = np.clip(np.round(rgb * 255.0), 0, 255).astype(np.uint8)
        raw = b"".join(b"\x00" + out[y].tobytes() for y in range(h))

        def chunk(t, d):
            c = struct.pack(">I", len(d)) + t + d
            return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
        with open(dst, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n")
            f.write(chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)))
            f.write(chunk(b"IDAT", zlib.compress(raw, 9)))
            f.write(chunk(b"IEND", b""))

    box_x_world = [(cx - W / 2.0) / PPM_USE for cx in BOX_CX]
    os.makedirs(OUT_DIR, exist_ok=True)
    log = []

    def forward_of(J, yaw):
        """Signed distance (m) the right ankle is ahead of the left ankle along the walking direction."""
        fwd = Vector((-math.sin(R(yaw)), math.cos(R(yaw)), 0))
        r = J["ankleR"].matrix_world.translation
        l = J["ankleL"].matrix_world.translation
        return (r - l).dot(fwd)

    def render(name, items, elev):
        """items: 3 x (pose dict, yaw, walk frame index or None); elev = camera tilt (deg)."""
        set_camera(elev)
        for i, (p, yaw, fi) in enumerate(items):
            J, tag = rigs[i], tags[i]
            pose_rig(J, p, yaw)
            if fi is not None and p["left"][2] is None:
                log.append("  %s f%d left ankle solved %.1f" % (name, fi + 1, solve_trailing_ankle(tag, J, "L", "R")))
            if fi is not None and p["right"][2] is None:
                log.append("  %s f%d right ankle solved %.1f" % (name, fi + 1, solve_trailing_ankle(tag, J, "R", "L")))
            ground_and_place(tag, J, box_x_world[i], p.get("seated", False))
            pts = world_pts(tag, None)
            head_top = max(v.z for v in world_pts(tag, {"body"}))
            xmin, xmax = min(v.x for v in pts), max(v.x for v in pts)
            msg = "%s box%d: head top %.3f m (%.0f px), width %.0f px" % (
                name, i + 1, head_top, head_top * PPM, (xmax - xmin) * PPM)
            if fi is not None:
                msg += ", frame %d R-ankle ahead of L by %+.3f m, foot lows L %.3f R %.3f" % (
                    fi + 1, forward_of(J, yaw), minz(tag, {"footL"}), minz(tag, {"footR"}))
            log.append(msg)
        tmp = os.path.join(OUT_DIR, "_pg_tmp.png")
        scene.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        write_green_png(tmp, os.path.join(OUT_DIR, name + ".png"))
        os.remove(tmp)

    def render_v2():
        for view in ("front", "q_front", "profile", "q_back", "back"):
            yaw = VIEW_YAW[view]
            elev = WALK_ELEV[view]
            render("PG_%s_a" % view, [(walk_frame(i), yaw, i) for i in (0, 1, 2)], elev)
            render("PG_%s_b" % view, [(walk_frame(i), yaw, i) for i in (3, 4, 5)], elev)
        render("PG_TURN_a", [(STAND, VIEW_YAW[v], None) for v in ("front", "q_front", "profile")], 0.0)
        render("PG_TURN_b", [(STAND, VIEW_YAW[v], None) for v in ("q_back", "back", "q_front_left")], 0.0)
        render("PG_SIT_a", [(SIT, VIEW_YAW[v], None) for v in ("q_back", "profile", "back")], SIT_ELEV)


    if not V3:
        render_v2()
        print("\n".join(["POSE_GUIDES LOG"] + log))
        return

    # =============================================================== v3: facing-v3 guide library
    from mathutils import Matrix
    HAND_OFF = 0.075     # hand centre beyond the wrist, along the forearm

    def arm_ik(J, side, spec):
        """Two-bone IK in root space: put the hand CENTRE at spec['p'], elbow toward spec['pole'].
        Returns the miss distance (m) when the target is out of reach."""
        root_mw = J["root"].matrix_world
        target = root_mw @ Vector(spec["p"])
        pole = (root_mw.to_3x3() @ Vector(spec.get("pole", (0, -1, -0.3)))).normalized()
        sh = J["shoulder" + side]
        S = sh.matrix_world.translation.copy()
        hand_dir = (target - S).normalized()
        E = Wp = pp = None
        for _ in range(10):
            v = (target - hand_dir * HAND_OFF) - S
            d = max(min(v.length, (UPPER + FORE) * 0.999), abs(UPPER - FORE) + 0.01)
            dv = v.normalized()
            a = (UPPER ** 2 - FORE ** 2 + d * d) / (2 * d)
            h = math.sqrt(max(UPPER ** 2 - a * a, 0.0))
            pp = pole - dv * pole.dot(dv)
            if pp.length < 1e-6:
                pp = Vector((0, 0, -1)) - dv * (-dv.z)
            pp.normalize()
            E = S + dv * a + pp * h
            Wp = S + dv * d
            hand_dir = (Wp - E).normalized()
        bone = (E - S).normalized()
        fw = Wp - E
        yp = fw - bone * fw.dot(bone)
        if yp.length < 1e-5:
            yp = -pp
        zb, yb = -bone, yp.normalized()
        xb = yb.cross(zb)
        Rw = Matrix((xb, yb, zb)).transposed()
        Rp = sh.parent.matrix_world.to_3x3().normalized()
        sh.rotation_mode = "QUATERNION"
        sh.rotation_quaternion = (Rp.inverted() @ Rw).to_quaternion()
        J["elbow" + side].rotation_euler = (bone.angle(fw.normalized()), 0, 0)
        J["wrist" + side].rotation_euler = (R(spec.get("flex", 0)), 0, R(spec.get("roll", 0)))
        bpy.context.view_layer.update()
        wm = J["wrist" + side].matrix_world
        hand_c = wm.translation - wm.to_3x3().col[2].normalized() * HAND_OFF
        return (hand_c - target).length

    def add_obj(tag, J, name, me, loc, quat=None, colour=None):
        o = bpy.data.objects.new(name, me)
        scene.collection.objects.link(o)
        o.parent = J["root"]
        o.location = loc
        if quat is not None:
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = quat
        o.color = lin(colour or COL_PROP) + (1.0,)
        rig_meshes[tag].append((o, "prop"))
        return o

    def box_me(sx, sy, sz):
        me = bpy.data.meshes.new("box")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        bm.to_mesh(me)
        bm.free()
        return me

    def cyl_me(r, length, seg=24):
        me = bpy.data.meshes.new("cyl")
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=length)
        bm.to_mesh(me)
        bm.free()
        return me

    def along(a, b):
        return Vector((0, 0, 1)).rotation_difference(Vector(b) - Vector(a))

    def euler_q(rot):
        from mathutils import Euler
        return Euler(tuple(R(x) for x in rot), "XYZ").to_quaternion()

    def add_props(tag, J, props, body_min):
        for k, pr in enumerate(props):
            kind = pr[0]
            nm = "%s_prop%d" % (tag, k)
            if kind == "box":
                _, size, c, rot = pr
                add_obj(tag, J, nm, box_me(*size), c, euler_q(rot))
            elif kind == "ell":
                _, semi, c, rot = pr
                add_obj(tag, J, nm, ellipsoid_mesh("ell", *semi), c, euler_q(rot))
            elif kind == "cyl":
                _, r, a, b = pr
                a, b = Vector(a), Vector(b)
                add_obj(tag, J, nm, cyl_me(r, (b - a).length), (a + b) / 2, along(a, b))
            elif kind == "hat":     # brim disc + crown, axis tilted outward by tilt degrees about Y
                _, c, tilt = pr
                ax = Vector((math.sin(R(tilt)), 0, math.cos(R(tilt))))
                q = Vector((0, 0, 1)).rotation_difference(ax)
                add_obj(tag, J, nm + "b", cyl_me(0.17, 0.02, 40), Vector(c), q)
                add_obj(tag, J, nm + "c", cyl_me(0.095, 0.11, 32), Vector(c) + ax * 0.065, q)
            elif kind == "rifle":   # butt a, muzzle b; ground=True puts the butt on the floor
                _, a, b, ground = pr
                a, b = Vector(a), Vector(b)
                if ground:
                    dz = body_min - a.z
                    a, b = a + Vector((0, 0, dz)), b + Vector((0, 0, dz))
                u = (b - a).normalized()
                q = along(a, b)
                add_obj(tag, J, nm + "s", cyl_me(0.019, (b - a).length), (a + b) / 2, q)
                add_obj(tag, J, nm + "k", box_me(0.05, 0.11, 0.34), a + u * 0.17, q)
            elif kind == "shovel":  # handle top a, blade end b
                _, a, b = pr
                a, b = Vector(a), Vector(b)
                u = (b - a).normalized()
                q = along(a, b)
                add_obj(tag, J, nm + "h", cyl_me(0.018, (b - a).length), (a + b) / 2, q)
                add_obj(tag, J, nm + "g", box_me(0.12, 0.03, 0.03), a, q)
                add_obj(tag, J, nm + "bl", box_me(0.24, 0.025, 0.30), b + u * 0.15, q)
            elif kind == "seat":    # box seat: top under the pelvis, bottom on the floor
                _, sx, sy, cy = pr
                top = J["pelvis"].matrix_world.translation.z - 0.105
                hgt = top - body_min
                add_obj(tag, J, nm, box_me(sx, sy, hgt), (0, cy, body_min + hgt / 2))
        bpy.context.view_layer.update()

    def clear_props():
        for t in tags:
            keep = []
            for o, kind in rig_meshes[t]:
                if kind == "prop":
                    bpy.data.objects.remove(o, do_unlink=True)
                else:
                    keep.append((o, kind))
            rig_meshes[t] = keep

    def ground_v3(tag, J, bx, walk):
        bpy.context.view_layer.update()
        J["root"].location.z -= minz(tag, None)
        bpy.context.view_layer.update()
        if cam_state["elev"] > 0:
            if walk:
                ref_y = J["pelvis"].matrix_world.translation.y
            else:   # middle of whatever touches the floor (feet, knee, seat, rifle butt)
                pts = world_pts(tag, None)
                z0 = min(v.z for v in pts)
                c = [v.y for v in pts if v.z < z0 + 0.03]
                ref_y = 0.5 * (min(c) + max(c))
            J["root"].location.y -= ref_y
            bpy.context.view_layer.update()
        pts = world_pts(tag, None)
        xmin, xmax = min(v.x for v in pts), max(v.x for v in pts)
        J["root"].location.x += bx - 0.5 * (xmin + xmax)
        bpy.context.view_layer.update()

    def render_v3(name, items):
        """items: 3 x (pose dict, bearing deg, walk frame index or None). Bearing 0 faces the camera,
        90 = profile facing image-right, 180 = back. Each slot renders on its own camera tilt
        (10 deg down, level for the strict profile) and the three are composited."""
        srcs = []
        for i, (p, bearing, fi) in enumerate(items):
            yaw = bearing - 180.0
            set_camera(0.0 if abs(bearing - 90.0) < 1e-6 else ELEV_V3)
            J, tag = rigs[i], tags[i]
            pose_rig(J, p, yaw)
            if fi is not None and p["left"][2] is None:
                solve_trailing_ankle(tag, J, "L", "R")
            if fi is not None and p["right"][2] is None:
                solve_trailing_ankle(tag, J, "R", "L")
            for side in ("R", "L"):
                if p.get("hand" + side):
                    miss = arm_ik(J, side, p["hand" + side])
                    if miss > 0.015:
                        log.append("  %s box%d: %s hand misses its target by %.3f m" % (name, i + 1, side, miss))
            add_props(tag, J, p.get("props", ()), minz(tag, None))
            ground_v3(tag, J, box_x_world[i], fi is not None)
            pts = world_pts(tag, None)
            top = max(v.z for v in pts)
            xmin, xmax = min(v.x for v in pts), max(v.x for v in pts)
            log.append("%s box%d bearing %.1f: top %.3f m (%.0f px of %.0f), width %.0f px" % (
                name, i + 1, bearing, top, top * PPM_USE, GROUND_PY - BOX_TOP_PY, (xmax - xmin) * PPM_USE))
            for j, t in enumerate(tags):
                for o, _k in rig_meshes[t]:
                    o.hide_render = (j != i)
            scene.render.use_border = True
            scene.render.use_crop_to_border = False
            scene.render.border_min_x = max(0.0, (BOX_CX[i] - 205) / W)
            scene.render.border_max_x = min(1.0, (BOX_CX[i] + 205) / W)
            scene.render.border_min_y, scene.render.border_max_y = 0.0, 1.0
            tmp = os.path.join(OUT_DIR, "_pg_tmp%d.png" % i)
            scene.render.filepath = tmp
            bpy.ops.render.render(write_still=True)
            srcs.append(tmp)
        write_green_png(srcs, os.path.join(OUT_DIR, name + ".png"))
        for s in srcs:
            os.remove(s)
        clear_props()

    # head ratio check on a standing figure
    set_camera(0.0)
    pose_rig(rigs[0], STAND, 180.0)
    ground_v3("m0", rigs[0], 0.0, False)
    hv = [rigs[0]["head"].matrix_world.translation]
    hm = [o for o, k in rig_meshes["m0"] if o.name.endswith("_headM")][0]
    hz = [(hm.matrix_world @ v.co).z for v in hm.data.vertices]
    tall = max(v.z for v in world_pts("m0", None))
    log.append("HEAD RATIO: height %.3f m, head crown-chin %.3f m -> %.2f heads; to the neck's narrowest "
               "(~2 cm under the chin) %.2f heads" % (tall, max(hz) - min(hz), tall / (max(hz) - min(hz)),
                                                    tall / (max(hz) - min(hz) + 0.02)))
    for job_name, items in v3_jobs():
        if ONLY and not any(job_name.startswith(o) for o in ONLY):
            continue
        render_v3(job_name, items)
    print("\n".join(["POSE_GUIDES LOG"] + log))


def v3_jobs():
    jobs = []
    for n, bs in (("PG_T1", (0, 22.5, 45)), ("PG_T2", (67.5, 90, 112.5)), ("PG_T3", (135, 157.5, 180))):
        jobs.append((n, [(STAND, b, None) for b in bs]))
    for pose in POSE_ORDER:
        p = POSES_V3[pose]
        jobs.append(("PG_P_%s_a" % pose, [(p, b, None) for b in (0, 45, 90)]))
        jobs.append(("PG_P_%s_b" % pose, [(p, b, None) for b in (135, 180, 22.5)]))
    for b in (22.5, 67.5, 112.5, 157.5):
        jobs.append(("PG_W%d_a" % int(b), [(walk_frame(i), b, i) for i in (0, 1, 2)]))
    return jobs




# =================================================================== Pillow side
def sheet_main():
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    if MODE == "v3":
        names = [n for n, _items in v3_jobs()]
        if ONLY:
            names = [n for n in names if any(n.startswith(o) for o in ONLY)]
        contact = "_contact_v3.jpg"
    else:
        names = ["PG_%s_%s" % (v, ab) for v in ("front", "q_front", "profile", "q_back", "back") for ab in "ab"]
        names += ["PG_TURN_a", "PG_TURN_b", "PG_SIT_a"]
        contact = "_contact.jpg"
    tpl = np.array(Image.open(TEMPLATE).convert("RGB").resize((W, H), Image.LANCZOS)).astype(int)
    tpl_lines = ~((tpl[:, :, 1] > 200) & (tpl[:, :, 0] < 60) & (tpl[:, :, 2] < 60))
    chk_dir = os.path.join(os.environ.get("POSE_CHECK_DIR", OUT_DIR), "_check")
    os.makedirs(chk_dir, exist_ok=True)
    tw, th = 458, 256
    cols = 3
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 26)), (30, 30, 30))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for k, n in enumerate(names):
        im = Image.open(os.path.join(OUT_DIR, n + ".png")).convert("RGB")
        a = np.array(im).astype(int)
        green = (a[:, :, 0] == 0) & (a[:, :, 1] == 255) & (a[:, :, 2] == 0)
        rep = []
        for b, cx in enumerate(BOX_CX):
            x0, x1 = max(0, int(cx - 228)), min(W, int(cx + 228))   # half-way to the next box
            ys, xs = np.where(~green[:, x0:x1])
            xs = xs + x0
            rep.append("box%d x %d-%d y %d-%d" % (b + 1, xs.min(), xs.max(), ys.min(), ys.max()))
            # template box: x cx +-194, y BOX_TOP_PY..; feet may sit up to ~40 px under the line (tilted views)
            if xs.min() < cx - 194 or xs.max() > cx + 194 or ys.min() < BOX_TOP_PY or ys.max() > GROUND_PY + 40:
                rep.append("**OUTSIDE box%d**" % (b + 1))
        print(n, "|", "; ".join(rep), "| pure-green bg %.1f%%" % (100 * green.mean()))
        ov = a.copy()
        ov[tpl_lines] = [255, 0, 255]
        Image.fromarray(ov.astype("uint8")).save(os.path.join(chk_dir, n + "_overlay.png"))
        r, c = divmod(k, cols)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (c * tw, r * (th + 26)))
        d.text((c * tw + 8, r * (th + 26) + th + 3), n, fill=(230, 230, 230), font=font)
    sheet.save(os.path.join(OUT_DIR, contact), quality=90)
    print("contact sheet written")


if __name__ == "__main__":
    if "--sheet" in sys.argv:
        sheet_main()
    else:
        blender_main()
