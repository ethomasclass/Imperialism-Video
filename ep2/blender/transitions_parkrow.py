# Ep 2 transitions on the Park Row set (ep2/blender/parkrow.py is executed up to its render section, unchanged, then
# this script adds what the transition needs and renders its own camera):
#   wire_exit    3.7, the end of the wire ride (dawn): the camera bursts out of the cable's end where it comes through the
#                cable office wall; the sounder on the desk clicks, the clerk's hand writes the message; the camera pulls
#                back over the desk and out through the window to the street, the cable's swag and the pole, ending on
#                the 'cable' framing (then the cut to the dome, ch 4).
#   press_sheet  6.1, the end of the blast-to-newsprint: a blank sheet of newsprint lying on the second press's delivery
#                table, seen from straight above (filling the frame, so the white flash's paper grain can dissolve into
#                it); the camera rises and pulls back over the running press.
#   fp_journal   6.2, the front page: the newsboy's page (pa3) repainted with the Journal page (transitions_cut.py
#                'page' makes it: neutral headline bars, the engraving of the mine picture); the camera starts close on
#                the engraving, pulls out to the page in his hands, then the frontpage pull-back to the boy in the crowd.
#
#   CARDS=1 blender -b --python render/utf8.py --python render/cards_hook.py --python ep2/blender/transitions_parkrow.py -- <out_dir> [scale%] <shot>
#   frames to <out_dir>/<shot>/NNNN.png; FRAMES / STEP / FORCE as in parkrow.py
# Invented story dressing (say so if used): the office interior (desk, sounder, battery jars, forms with bars only),
# the clerk at a standing desk, the Journal page's layout (no readable words).
import bpy, bmesh, math, os, sys, json, time
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else 'D:/15minhistory_renders/projects/American_Imperialism/ep2/motion_frames/transitions')
SCALE = int(argv[1]) if len(argv) > 1 else 50
SHOT = argv[2] if len(argv) > 2 else 'wire_exit'
FPS = 24
LEN = {'wire_exit': 96, 'press_sheet': 150, 'fp_journal': 180}[SHOT]
CAMSRC = {'wire_exit': 'cable', 'press_sheet': 'row', 'fp_journal': 'frontpage'}[SHOT]
TEXDIR = os.path.join(REPO, 'tests', 'ep2_preview', 'transitions', '_tex')

FR_ENV = os.environ.pop('FRAMES', None)                        # parkrow keys its dressing on every frame of the clip
os.environ['CAM'] = CAMSRC
os.environ['SEC'] = str(LEN / FPS)
os.environ.pop('LOOK', None)
src = open(os.path.join(HERE, 'parkrow.py'), encoding='utf-8').read()
part = src[:src.index('# ================================================================ render')]
H = {'__file__': os.path.join(HERE, 'parkrow.py'), '__name__': 'parkrow'}
saved = sys.argv
sys.argv = [sys.argv[0], '--', OUT, str(SCALE), 'anim']
exec(compile(part, H['__file__'], 'exec'), H)
sys.argv = saved
sc, cam, tgt, MB, mat, emit, lin, PC = H['sc'], H['cam'], H['tgt'], H['MB'], H['mat'], H['emit'], H['lin'], H['PC']
N = H['N']
assert N == LEN, (N, LEN)
CAM_PRE = H['CAM_PRE']
if CAMSRC in CAM_PRE:
    CAM_PRE[CAMSRC](CAMSRC)
cam.data.clip_start, cam.data.clip_end = 0.01, 6000
cam.data.dof.use_dof = True
sc.render.resolution_percentage = SCALE
for ob in (cam, tgt, cam.data):
    ob.animation_data_clear()
KEYS = []                                                      # (frame, lens, eye, look-at, focus point, fstop)


def kill_faces(pred, names):
    """delete faces of the objects whose name starts with one of `names` when pred(face centre, all vertices) holds"""
    n = 0
    for ob in list(bpy.data.objects):
        if ob.type != 'MESH' or not any(ob.name.startswith(p) for p in names):
            continue
        mw = ob.matrix_world
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        dead = [f for f in bm.faces if pred([mw @ v.co for v in f.verts])]
        if dead:
            bmesh.ops.delete(bm, geom=dead, context='FACES')
            bm.to_mesh(ob.data)
            n += len(dead)
        bm.free()
    return n


def cutter(name, x0, y0, z0, x1, y1, z1, target):
    c = H['box'](name, x0, y0, z0, x1, y1, z1, '#ff00ff')
    c.hide_render = True
    c.display_type = 'WIRE'
    md = target.modifiers.new(name, 'BOOLEAN')
    md.operation, md.object, md.solver = 'DIFFERENCE', c, 'EXACT'
    target.modifiers.move(len(target.modifiers) - 1, 0)
    return c


def bake(idb, path, frames, vals, interp='CONSTANT'):
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(idb.name + '_act')
    vals = [tuple(v) if hasattr(v, '__len__') else (v,) for v in vals]
    for i in range(len(vals[0])):
        fc = ad.action.fcurves.find(path, index=i) or ad.action.fcurves.new(path, index=i)
        kp = fc.keyframe_points
        n0 = len(kp)
        kp.add(len(frames))
        for j, (f, v) in enumerate(zip(frames, vals)):
            kp[n0 + j].co = (f, float(v[i]))
            kp[n0 + j].interpolation = interp
        fc.update()


def tex_mat(name, path, strength=0.35, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(path, check_existing=True)
    t.interpolation = 'Cubic'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.05
    b.inputs['Emission Color'].default_value = (1, 1, 1, 1)
    nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = strength
    return m


TQ = lambda f: math.floor(f / FPS * 12) / 12

# ================================================================================================ wire_exit
if SHOT == 'wire_exit':
    SX0, CAB_U, SZ0, SFH = -20.0, 0.6 + 3.5 * 2.8, 4.4, 3.35
    WX = SX0 + CAB_U                                            # -9.6, the window's centre line
    WZ0, WZ1 = SZ0 + 0.95, SZ0 + SFH - 0.6                      # 5.35 .. 7.15
    TUBE = Vector((SX0 + CAB_U + 0.55, 0.0, SZ0 + 2.3))         # where the cable comes through the wall
    # open the window: no lit pane, no glazing bars, no operator silhouette (the room is real now)
    inside = lambda vs: all(WX - 1.08 <= v.x <= WX + 1.08 and WZ0 - 0.02 <= v.z <= WZ1 + 0.02 and -0.24 <= v.y <= 0.02 for v in vs)
    print('WIRE_EXIT removed', kill_faces(inside, ('sun_', 'cable_office_')), 'faces from the window')
    sb = bpy.data.objects['sun_body']
    RX0, RX1, RY0, RY1, RZ0, RZ1 = WX - 3.6, WX + 3.4, 0.28, 5.2, SZ0, SZ0 + SFH - 0.12
    cutter('cut_window', WX - 1.05, -0.5, WZ0, WX + 1.05, RY0 + 0.05, WZ1, sb)
    cutter('cut_room', RX0, RY0, RZ0, RX1, RY1, RZ1, sb)
    PLASTER, WAIN, FLOOR, CEIL, DESKW, BRASS = '#cfc0a0', '#5a3a28', '#6b4a34', '#d9cdb2', '#6f4a31', '#c99a4a'
    g = MB()
    g.box(RX0, RY0, RZ0 - 0.1, RX1, RY1, RZ0, FLOOR)
    g.box(RX0, RY0, RZ1, RX1, RY1, RZ1 + 0.1, CEIL)
    g.box(RX0, RY1 - 0.1, RZ0, RX1, RY1, RZ1, PLASTER)
    g.box(RX0, RY0, RZ0, RX0 + 0.1, RY1, RZ1, PLASTER)
    g.box(RX1 - 0.1, RY0, RZ0, RX1, RY1, RZ1, PLASTER)
    for (x0, x1, z0, z1) in ((RX0, WX - 1.05, RZ0, RZ1), (WX + 1.05, RX1, RZ0, RZ1), (WX - 1.05, WX + 1.05, RZ0, WZ0), (WX - 1.05, WX + 1.05, WZ1, RZ1)):
        g.box(x0, RY0, z0, x1, RY0 + 0.06, z1, PLASTER)          # the front wall's inside face round the window
    for (x0, y0, x1, y1) in ((RX0 + 0.1, RY1 - 0.14, RX1 - 0.1, RY1 - 0.1), (RX0 + 0.1, RY0, RX0 + 0.14, RY1), (RX1 - 0.14, RY0, RX1 - 0.1, RY1)):
        g.box(x0, y0, RZ0, x1, y1, RZ0 + 1.0, WAIN)             # wainscot
    g.box(WX - 1.12, RY0 - 0.02, WZ0 - 0.08, WX + 1.12, RY0 + 0.2, WZ0, '#bdb092')        # the inner sill
    # telegraph batteries on a shelf along the left wall (rows of glass jars), forms pinned on a board, a wall clock
    g.box(RX0 + 0.14, 1.2, RZ0 + 1.25, RX0 + 0.55, 4.6, RZ0 + 1.29, WAIN)
    for k in range(12):
        y = 1.35 + k * 0.27
        g.cyl((RX0 + 0.34, y, RZ0 + 1.29), (RX0 + 0.34, y, RZ0 + 1.5), 0.08, 0.08, '#5f8f86', n=8)
        g.cyl((RX0 + 0.34, y, RZ0 + 1.5), (RX0 + 0.34, y, RZ0 + 1.53), 0.05, 0.05, '#2a2622', n=6)
    g.box(WX - 2.6, RY1 - 0.16, RZ0 + 1.4, WX - 1.0, RY1 - 0.14, RZ0 + 2.4, '#4a3426')
    for k in range(6):
        x = WX - 2.5 + (k % 3) * 0.5
        z = RZ0 + 1.5 + (k // 3) * 0.45
        g.box(x, RY1 - 0.17, z, x + 0.36, RY1 - 0.16, z + 0.36, '#eee4cc')
        for r_ in range(5):
            g.box(x + 0.04, RY1 - 0.172, z + 0.28 - r_ * 0.05, x + 0.04 + (0.28 if r_ % 3 else 0.16), RY1 - 0.171, z + 0.3 - r_ * 0.05, '#7a7062')
    g.cyl((WX + 1.6, RY1 - 0.12, RZ0 + 2.35), (WX + 1.6, RY1 - 0.16, RZ0 + 2.35), 0.24, 0.24, '#4a3426', n=14)
    g.cyl((WX + 1.6, RY1 - 0.16, RZ0 + 2.35), (WX + 1.6, RY1 - 0.17, RZ0 + 2.35), 0.2, 0.2, '#efe7d4', n=14)
    # the standing desk (front panel toward the window), a stool, a pigeonhole rack on the right wall
    DY0, DY1, DZ = 1.25, 1.95, SZ0 + 1.06
    g.box(WX - 1.3, DY0, DZ - 0.05, WX + 1.1, DY1, DZ, DESKW)
    g.box(WX - 1.3, DY0, RZ0, WX + 1.1, DY0 + 0.05, DZ - 0.05, '#5a3b27')
    g.box(WX - 1.3, DY0, RZ0, WX - 1.25, DY1, DZ - 0.05, '#5a3b27')
    g.box(WX + 1.05, DY0, RZ0, WX + 1.1, DY1, DZ - 0.05, '#5a3b27')
    g.box(RX1 - 0.5, 1.5, RZ0 + 0.9, RX1 - 0.14, 3.8, RZ0 + 2.2, '#4a3426')
    for i in range(6):
        for j in range(4):
            g.box(RX1 - 0.51, 1.6 + i * 0.36, RZ0 + 1.0 + j * 0.29, RX1 - 0.5, 1.88 + i * 0.36, RZ0 + 1.22 + j * 0.29, '#241912')
    # on the desk: the sounder (base, two coils, the brass armature, the resonator box), a relay, the form pad, an
    # inkstand, a spike of slips, the green-shaded lamp
    SNX, SNY = WX - 0.55, 1.5
    g.box(SNX - 0.2, SNY - 0.14, DZ, SNX + 0.2, SNY + 0.14, DZ + 0.16, '#5e3b25')          # resonator
    g.box(SNX - 0.17, SNY - 0.11, DZ + 0.02, SNX + 0.17, SNY + 0.11, DZ + 0.165, '#2d1c12')
    g.box(SNX - 0.12, SNY - 0.08, DZ + 0.16, SNX + 0.12, SNY + 0.08, DZ + 0.19, '#3b2418')
    for dx in (-0.035, 0.035):
        g.cyl((SNX + dx, SNY + 0.02, DZ + 0.19), (SNX + dx, SNY + 0.02, DZ + 0.27), 0.026, 0.026, '#3a1f14', n=10)
        g.cyl((SNX + dx, SNY + 0.02, DZ + 0.27), (SNX + dx, SNY + 0.02, DZ + 0.28), 0.03, 0.03, BRASS, n=10)
    g.box(SNX - 0.012, SNY + 0.06, DZ + 0.19, SNX + 0.012, SNY + 0.08, DZ + 0.33, BRASS)    # the armature post
    g.box(SNX + 0.18, SNY - 0.02, DZ, SNX + 0.36, SNY + 0.12, DZ + 0.03, '#3b2418')        # the relay
    g.cyl((SNX + 0.24, SNY + 0.05, DZ + 0.03), (SNX + 0.24, SNY + 0.05, DZ + 0.09), 0.018, 0.018, '#3a1f14', n=8)
    g.cyl((SNX + 0.3, SNY + 0.05, DZ + 0.03), (SNX + 0.3, SNY + 0.05, DZ + 0.09), 0.018, 0.018, '#3a1f14', n=8)
    g.box(WX + 0.55, 1.42, DZ, WX + 0.75, 1.55, DZ + 0.05, '#2b2b2b')                     # inkstand
    g.cyl((WX + 0.62, 1.48, DZ + 0.05), (WX + 0.7, 1.58, DZ + 0.2), 0.004, 0.003, '#2a2622', n=4)
    g.cyl((WX + 0.9, 1.75, DZ), (WX + 0.9, 1.75, DZ + 0.16), 0.003, 0.002, '#999999', n=4)
    for k in range(9):
        g.box(WX + 0.84, 1.69, DZ + 0.01 + k * 0.006, WX + 0.96, 1.81, DZ + 0.013 + k * 0.006, '#e9dcc0')
    PADX, PADY = WX - 0.05, 1.62
    LPX = WX + 0.55
    g.cyl((LPX, 1.8, DZ), (LPX, 1.8, DZ + 0.02), 0.08, 0.08, BRASS, n=10)
    g.cyl((LPX, 1.8, DZ + 0.02), (LPX, 1.8, DZ + 0.38), 0.012, 0.012, BRASS, n=6)
    g.cyl((LPX, 1.72, DZ + 0.42), (LPX, 1.72, DZ + 0.36), 0.16, 0.06, '#2f6b4a', n=12)
    g.cyl((LPX, 1.72, DZ + 0.36), (LPX, 1.72, DZ + 0.33), 0.03, 0.03, H['LAMP_GLOW'], n=8)
    # the cable inside: it ends in a porcelain bush through the wall (the camera comes out of its mouth) at a brass
    # terminal block; a thin office line runs up the wall, along under the ceiling and down to the sounder
    g.cyl((TUBE.x, RY0 - 0.05, TUBE.z), (TUBE.x, RY0 + 0.12, TUBE.z), 0.13, 0.11, '#e9e4d6', n=12, caps=False)
    g.cyl((TUBE.x, RY0 - 0.05, TUBE.z), (TUBE.x, RY0 + 0.1, TUBE.z), 0.075, 0.075, '#1a1614', n=12, caps=False)
    g.box(TUBE.x + 0.12, RY0, TUBE.z - 0.24, TUBE.x + 0.26, RY0 + 0.05, TUBE.z - 0.08, '#3b2418')
    g.box(TUBE.x + 0.14, RY0 + 0.05, TUBE.z - 0.2, TUBE.x + 0.24, RY0 + 0.07, TUBE.z - 0.12, BRASS)
    path = [Vector((TUBE.x + 0.19, RY0 + 0.06, TUBE.z - 0.12)), Vector((TUBE.x + 0.19, RY0 + 0.06, RZ1 - 0.08)), Vector((SNX + 0.05, RY0 + 0.06, RZ1 - 0.08)),
            Vector((SNX + 0.05, 1.55, RZ1 - 0.08)), Vector((SNX + 0.05, 1.55, DZ + 0.35)), Vector((SNX + 0.1, SNY + 0.1, DZ + 0.2))]
    for a, b in zip(path[:-1], path[1:]):
        g.cyl(a, b, 0.008, 0.008, '#3a2418', n=5)
    g.build('cab_room')
    # (the thick cable's own last swag ends at the brass collar outside; inside it thins to the office line)
    arm = H['box']('sounder_arm', -0.012, -0.13, -0.006, 0.012, 0.0, 0.006, BRASS)
    arm.location = (SNX, SNY + 0.07, DZ + 0.31)
    # the sounder clicks the message (down on each mark, up between), per frame
    rhythm = [1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 0, 1, 1, 1, 0, 0, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 0, 0]
    bake(arm, 'rotation_euler', list(range(N)), [((math.radians(-4.0) if rhythm[(f // 2) % len(rhythm)] else 0.0), 0, 0) for f in range(N)])
    # the message form (Flow tex_telegraph_form, cropped to the form) flat on the desk, seen straight down; the clerk's
    # hand (c_hand_write pa1-3 with the pad cut away, transitions_cut.py tex) writes across its ruled lines and the ink
    # appears under the pencil's tip (wavy word strokes, no letters), advancing on the sounder's clicks
    FW = 0.24
    FH = FW * 705 / 1218
    FX, FY = WX - 0.02, 1.58                                    # the form's centre
    fm = tex_mat('form', os.path.join(TEXDIR, 'telegraph_form.jpg'), 0.05)
    me = bpy.data.meshes.new('form')
    me.from_pydata([(-FW / 2, -FH / 2, 0), (FW / 2, -FH / 2, 0), (FW / 2, FH / 2, 0), (-FW / 2, FH / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='uv')
    for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = co
    me.materials.append(fm)
    form = bpy.data.objects.new('form', me)
    sc.collection.objects.link(form)
    form.location = (FX, FY, DZ + 0.001)
    PXS = FW / 1218.0
    fpt = lambda px, py: Vector((FX - FW / 2 + px * PXS, FY + FH / 2 - py * PXS, DZ + 0.0016))
    LINES = [(314 - 8, 90, 1135), (353 - 8, 90, 620)]   # (form px y of the writing, x from, x to)
    # the writing: the head moves only on the sounder's click frames, pauses between words, returns for a new line
    clicks = [f for f in range(4, 54) if rhythm[(f // 2) % len(rhythm)]]
    total_px = sum(x1 - x0 for _, x0, x1 in LINES)
    head = {}                                                   # frame -> (line, x px)
    adv = total_px / max(1, len(clicks))
    pos = 0.0
    for f in range(N):
        if f in clicks:
            pos += adv
        acc, li = 0.0, 0
        for k, (y_, x0, x1) in enumerate(LINES):
            if pos <= acc + (x1 - x0) or k == len(LINES) - 1:
                li = k
                break
            acc += x1 - x0
        head[f] = (li, min(LINES[li][1] + (pos - acc), LINES[li][2]))
    # the ink: one wavy stroke ribbon per line, revealed left to right by a keyed threshold on its x
    import random as _r
    rr_ = _r.Random(12)
    for k, (y_, x0, x1) in enumerate(LINES):
        V, Fc = [], []
        x = x0
        while x < x1 - 12:
            wlen = rr_.uniform(40, 120)
            xs_ = [x + q * 3.0 for q in range(int(wlen / 3))]
            fr_, ph_ = rr_.uniform(0.35, 0.6), rr_.uniform(0, 6)
            for xa, xb in zip(xs_[:-1], xs_[1:]):
                ya = y_ + 7.0 * math.sin(xa * fr_ + ph_) * (0.6 + 0.4 * math.sin(xa * 0.11))
                yb = y_ + 7.0 * math.sin(xb * fr_ + ph_) * (0.6 + 0.4 * math.sin(xb * 0.11))
                i0 = len(V)
                pa, pb = fpt(xa, ya), fpt(xb, yb)
                V += [pa + Vector((0, -0.00045, 0)), pb + Vector((0, -0.00045, 0)), pb + Vector((0, 0.00045, 0)), pa + Vector((0, 0.00045, 0))]
                Fc.append((i0, i0 + 1, i0 + 2, i0 + 3))
            x += wlen + rr_.uniform(14, 26)
        me = bpy.data.meshes.new(f'ink{k}')
        me.from_pydata([tuple(v) for v in V], [], Fc)
        m = bpy.data.materials.new(f'ink{k}')
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes['Principled BSDF']
        bsdf.inputs['Base Color'].default_value = (0.012, 0.014, 0.03, 1)
        bsdf.inputs['Roughness'].default_value = 0.4
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        val = nt.nodes.new('ShaderNodeValue')
        val.name = 'Reveal'
        lt = nt.nodes.new('ShaderNodeMath')
        lt.operation = 'LESS_THAN'
        nt.links.new(geo.outputs['Position'], sep.inputs[0])
        nt.links.new(sep.outputs['X'], lt.inputs[0])
        nt.links.new(val.outputs[0], lt.inputs[1])
        nt.links.new(lt.outputs[0], bsdf.inputs['Alpha'])
        m.blend_method, m.shadow_method = 'CLIP', 'NONE'
        me.materials.append(m)
        ob = bpy.data.objects.new(f'ink{k}', me)
        sc.collection.objects.link(ob)
        xs_w = []
        for f in range(N):
            l_, xp = head[f]
            xs_w.append(fpt(xp, 0).x if l_ == k else (fpt(x1 + 50, 0).x if l_ > k else fpt(x0 - 50, 0).x))
        bake(m.node_tree, 'nodes["Reveal"].outputs[0].default_value', list(range(N)), xs_w, 'CONSTANT')
    # the hand: three cut-out cells lying flat, the pencil tip kept on the ink head; a soft shadow plane under it
    tips = json.load(open(os.path.join(TEXDIR, 'hand_write_tips.json'), encoding='utf-8'))
    HW = 0.19

    def flat_card(name, path, w, emis):
        img = bpy.data.images.load(path, check_existing=True)
        h_ = w * img.size[1] / img.size[0]
        m = tex_mat(name, path, emis)
        nt = m.node_tree
        nt.links.new(nt.nodes['Image Texture'].outputs['Alpha'], nt.nodes['Principled BSDF'].inputs['Alpha'])
        m.blend_method, m.shadow_method = 'BLEND', 'NONE'
        me = bpy.data.meshes.new(name)
        me.from_pydata([(0, 0, 0), (w, 0, 0), (w, h_, 0), (0, h_, 0)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name='uv')
        for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i].uv = co
        me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        return ob, img.size
    CYC = ['pa1', 'pa2', 'pa3', 'pa2']

    def wcell(f):
        return CYC[(f // 2) % 4] if (f in clicks or (f - 1) in clicks) else 'pa1'
    for c in ('pa1', 'pa2', 'pa3'):
        ob, (iw, ih) = flat_card('hw_' + c, os.path.join(TEXDIR, f'hand_write_{c}_cut.png'), HW, 0.12)
        sh, _ = flat_card('hws_' + c, os.path.join(TEXDIR, f'hand_write_{c}_shadow.png'), HW, 0.0)
        tx, ty = tips[c]
        k_ = HW / iw
        tip_local = Vector((tx * k_, (ih - ty) * k_, 0))
        locs, slocs, scl = [], [], []
        for f in range(N):
            l_, xp = head[f]
            p_ = fpt(xp, LINES[l_][0])
            lift = 0.0 if (f in clicks or (f - 1) in clicks) else 0.0025          # the pencil lifts a touch in the pauses
            breath = Vector((0.0006 * math.sin(f * 0.31), 0.0005 * math.sin(f * 0.23), 0))
            base = p_ - tip_local + breath + Vector((0, 0, 0.0035 + lift))
            locs.append(tuple(base))
            slocs.append(tuple(base + Vector((-0.006 - lift * 2, -0.008 - lift * 2, -0.0018 - lift))))
            scl.append((1, 1, 1) if wcell(f) == c else (1e-4, 1e-4, 1e-4))
        bake(ob, 'location', list(range(N)), locs)
        bake(sh, 'location', list(range(N)), slocs)
        bake(ob, 'scale', list(range(N)), scl)
        bake(sh, 'scale', list(range(N)), scl)
    K2 = list(range(0, N, 2))
    # light: the green lamp, a cool fill from the window, a warm bounce off the desk
    for nm, kind, en, col, loc in (('cab_lamp', 'POINT', 38, (1.0, 0.78, 0.5), (LPX, 1.72, DZ + 0.3)), ('cab_fill', 'AREA', 60, (0.7, 0.8, 1.0), (WX, 0.5, WZ1 - 0.3)),
                                   ('cab_bounce', 'POINT', 12, (1.0, 0.7, 0.45), (WX - 0.3, 1.3, DZ + 0.5))):
        L = bpy.data.lights.new(nm, kind)
        L.energy, L.color = en, col
        if kind == 'AREA':
            L.size = 1.6
        lo = bpy.data.objects.new(nm, L)
        sc.collection.objects.link(lo)
        lo.location = loc
        if kind == 'AREA':
            lo.rotation_euler = (math.radians(-80), 0, 0)
    bake(bpy.data.lights['cab_lamp'], 'energy', K2, [38 * (1 + 0.04 * math.sin(f * 0.8)) for f in K2], 'LINEAR')
    # dust in the window light
    import random
    rr = random.Random(4)
    for k in range(30):
        p0 = Vector((WX + rr.uniform(-1, 1), rr.uniform(0.4, 1.6), rr.uniform(WZ0, WZ1)))
        d = H['ico'](f'dust{k}', (0, 0, 0), 0.004, '#fff3d8')
        d.data.materials[0] = emit('dust', '#fff1d0', 2.0)
        bake(d, 'location', K2, [tuple(p0 + Vector((0.02 * math.sin(f * 0.1 + k), 0.01 * f / 2 * 0.1, 0.03 * math.sin(f * 0.07 + k * 0.5)))) for f in K2])
    # the camera: out of the bush (the cable's end) into the room, down over the desk, then back out of the window to
    # the street, ending on the 'cable' framing
    CPX, CPY = H['POLES'][3]
    ck = H['CAMS']['cable']['keys'][0]
    look_desk = Vector((FX, FY + 0.05, DZ + 0.02))
    top = Vector((FX + 0.01, FY - 0.005, DZ + 0.255))
    down = Vector((FX + 0.01, FY + 0.0006, DZ))                 # (a hair toward +y: the form's top is up in frame)
    KEYS += [(0, 35, top, down, down, 8.0),
             (50, 35, top + Vector((0.018, 0.004, 0.012)), down + Vector((0.018, 0.0046, 0)), down, 8.0),
             (64, 24, Vector((FX - 0.1, 0.95, DZ + 0.55)), look_desk, look_desk, 5.6),
             (75, 22, Vector((WX - 0.1, -0.25, WZ0 + 0.85)), Vector((WX - 0.2, 2.2, DZ + 0.2)), look_desk, 5.6),
             (86, ck[1] * 1.04, Vector(ck[2]) + Vector((0.4, 3.2, 0.25)), Vector(ck[3]) + Vector((0.0, 0.0, 0.5)), Vector(H['CABLE_END']), 5.6),
             (N - 1, ck[1], Vector(ck[2]), Vector(ck[3]), Vector(H['CABLE_END']), 5.6)]

# ================================================================================================ press_sheet
elif SHOT == 'press_sheet':
    SHX, SHY, SHZ = 3.3, 0.35, 0.925
    tb = MB()                                                   # a make-up table in the aisle by the second press
    tb.box(SHX - 0.75, SHY - 0.5, 0.86, SHX + 0.75, SHY + 0.5, 0.92, '#6f4a31')
    for dx in (-0.68, 0.68):
        for dy in (-0.43, 0.43):
            tb.box(SHX + dx - 0.04, SHY + dy - 0.04, 0.0, SHX + dx + 0.04, SHY + dy + 0.04, 0.86, '#4a3022')
    for k in range(5):
        tb.box(SHX - 0.62 + k * 0.005, SHY - 0.42, 0.92 + k * 0.004, SHX - 0.18, SHY - 0.1, 0.924 + k * 0.004, '#e8dfc8')
    tb.build('makeup_table')
    SW, SL = 0.9, 0.9 * 768 / 1376                                # the sheet: the texture's own aspect (= the frame's)
    tex = os.path.join(TEXDIR, 'newsprint_sheet.jpg')
    m = tex_mat('sheet', tex, 0.06)
    me = bpy.data.meshes.new('sheet')
    nx_ = 12
    V, F, UV = [], [], []
    for i in range(nx_ + 1):
        for j in range(2):
            u = i / nx_
            V.append((-SW / 2 + SW * u, -SL / 2 + SL * j, 0.004 * math.sin(u * math.pi * 2)))
    for i in range(nx_):
        F.append((i * 2, (i + 1) * 2, (i + 1) * 2 + 1, i * 2 + 1))
    me.from_pydata(V, [], F)
    uv = me.uv_layers.new(name='uv')
    for p in me.polygons:
        for li in p.loop_indices:
            v = V[me.loops[li].vertex_index]
            uv.data[li].uv = ((v[0] + SW / 2) / SW, (v[1] + SL / 2) / SL)
    me.materials.append(m)
    sheet = bpy.data.objects.new('sheet', me)
    sc.collection.objects.link(sheet)
    sheet.location = (SHX, SHY, SHZ)
    sheet.rotation_euler = (0, 0, math.radians(90))               # its long side across the table (along y)
    # it settles: the last few millimetres down and a slight drift and turn, easing to rest over the first 1.5 s
    def es(x):
        x = min(1.0, max(0.0, x))
        return 1 - (1 - x) ** 3
    fr_ = list(range(0, 40))
    bake(sheet, 'location', fr_, [(SHX + 0.018 * (1 - es(f / 39)), SHY - 0.012 * (1 - es(f / 39)), SHZ + 0.012 * (1 - es(f / 39))) for f in fr_], 'LINEAR')
    bake(sheet, 'rotation_euler', fr_, [(0, 0, math.radians(90 + 2.0 * (1 - es(f / 39)))) for f in fr_], 'LINEAR')
    # camera: straight down on the sheet (filling the frame), a slow drift while it settles, then ONE eased move
    # (smootherstep, slow in and out) up and back over the running press to the aisle view, then a gentle hold
    h = SW * 35 / 36 * 1.0
    top = Vector((SHX, SHY, SHZ + h))
    lo = Vector((SHX, SHY, SHZ)) + Vector((-0.0005, 0.0, 0))
    end_eye, end_at = Vector((SHX + 3.4, SHY + 1.5, 2.25)), Vector((SHX - 12.0, SHY - 1.6, 1.25))
    def ss(x):
        x = min(1.0, max(0.0, x))
        return x * x * x * (x * (6 * x - 15) + 10)
    F0, F1 = 30, 126
    for f in range(0, N, 2):
        if f <= F0:
            k = 0.0
            eye = top + Vector((0, 0, 0.02 * f / F0))
        else:
            k = ss((f - F0) / (F1 - F0))
            eye = (top + Vector((0, 0, 0.02))).lerp(end_eye, k)
        if f > F1:
            eye = end_eye + Vector((0.12, 0.05, 0.02)) * ((f - F1) / (N - 1 - F1))
        kl = ss(((f - F0) / (F1 - F0)) / 0.8) if f > F0 else 0.0      # the eye turns up a little ahead of the travel
        at = lo.lerp(end_at, kl)
        lens = 35 + (24 - 35) * k
        KEYS.append((f, lens, eye, at, Vector((SHX, SHY, SHZ)).lerp(Vector((SHX - 1.0, SHY - 0.6, 1.0)), k), 8.0 + (5.6 - 8.0) * k))

# ================================================================================================ fp_journal
elif SHOT == 'fp_journal':
    card = bpy.data.objects['pcard_fp_boy']
    tex = os.path.join(TEXDIR, 'pa3_journal.png')
    info = json.load(open(os.path.join(TEXDIR, 'pa3_journal.json'), encoding='utf-8'))
    img = bpy.data.images.load(tex, check_existing=True)
    card.data.materials[0].node_tree.nodes['Image Texture'].image = img
    xs = [v.co.x for v in card.data.vertices]
    zs = [v.co.z for v in card.data.vertices]
    x0, w, hh = min(xs), max(xs) - min(xs), max(zs)
    W, Hh = info['size']
    def card_pt(px, py):
        return Vector((card.location.x + x0 + w * px / W, card.location.y, card.location.z + hh * (1 - py / Hh)))
    E = info['engraving']                                        # TL, TR, BR, BL of the picture (sprite px, y down)
    # the drawing holds the page tilted (its right side higher): the boy's card is rolled level for the close-up and
    # swings back as the camera pulls out
    ROLL0 = (math.atan2(E[0][1] - E[1][1], E[1][0] - E[0][0]) + math.atan2(E[3][1] - E[2][1], E[2][0] - E[3][0])) / 2
    def roll(f):
        x = min(1.0, max(0.0, (f - 6) / 24.0))
        return ROLL0 * (1 - x * x * (3 - 2 * x))
    org = card.location.copy()
    def rolled(p, a):
        d = p - org
        return org + Vector((d.x * math.cos(a) + d.z * math.sin(a), d.y, -d.x * math.sin(a) + d.z * math.cos(a)))
    q = [rolled(card_pt(*c), ROLL0) for c in E]
    ec = sum(q, Vector()) / 4
    ew = ((q[1] - q[0]).length + (q[2] - q[3]).length) / 2
    d_close = ew / 2 * 40 / 18 * 1.02
    pc = card_pt(*info['page_centre'])
    ks = H['CAMS']['frontpage']['keys']                           # authored on a 120-frame clip: 0, 14 hold; 110, 119 hold
    k0, k2 = ks[0], ks[2]
    fx_, fy_, _ = H['FP_BOY']
    close_eye = Vector((ec.x, ec.y - d_close, ec.z))
    KEYS += [(0, 40, close_eye, Vector((ec.x, 0.0, ec.z)), ec, 4.0),
             (6, 40, close_eye + Vector((0, -0.004, 0)), Vector((ec.x, 0.0, ec.z)), ec, 4.0),
             (30, k0[1], Vector(k0[2]), Vector(k0[3]), Vector((fx_, fy_, 0.7)), 4.0),
             (44, k0[1], Vector(k0[2]) + Vector((0, -0.01, 0)), Vector(k0[3]), Vector((fx_, fy_, 0.7)), 4.0),
             (160, k2[1], Vector(k2[2]), Vector(k2[3]), Vector((fx_, fy_, 0.8)), 4.0),
             (N - 1, k2[1], Vector(k2[2]) + Vector((0.0, -0.05, 0.0)), Vector(k2[3]), Vector((fx_, fy_, 0.8)), 4.0)]
    _aim0 = PC['aim']
    def _aim(cpos):                                            # (posecards' frame handler calls this too, on render)
        _aim0(Vector((fx_, Vector(cpos).y, Vector(cpos).z)))
        card.rotation_euler[1] = roll(sc.frame_current)
    PC['aim'] = _aim
    print('FP_JOURNAL roll', round(math.degrees(ROLL0), 1), 'deg; engraving centre', tuple(round(v, 3) for v in ec), 'width', round(ew, 3), 'close distance', round(d_close, 3))

# ---------------------------------------------------------------- camera keys: eased (auto-clamped Bezier) between keys
for f, lens, eye, at, foc, fst in KEYS:
    cam.location, tgt.location = eye, at
    cam.data.lens = lens
    cam.data.dof.focus_distance = (foc - eye).length
    cam.data.dof.aperture_fstop = fst
    cam.keyframe_insert('location', frame=f)
    tgt.keyframe_insert('location', frame=f)
    cam.data.keyframe_insert('lens', frame=f)
    cam.data.keyframe_insert('dof.focus_distance', frame=f)
    cam.data.keyframe_insert('dof.aperture_fstop', frame=f)
for ob in (cam, tgt, cam.data):
    for fc in ob.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
            kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
        fc.update()

fs = list(range(N)) if not FR_ENV or FR_ENV == 'all' else [int(v) for v in FR_ENV.split(',') if v]
fs = fs[::int(os.environ.get('STEP', '1'))]
os.makedirs(os.path.join(OUT, SHOT), exist_ok=True)
for f in fs:
    path = os.path.join(OUT, SHOT, f'{f:04d}.png')
    if os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(f)
    PC['aim'](cam.matrix_world.translation)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', SHOT, f, round(time.time() - t, 2), 's', flush=True)
