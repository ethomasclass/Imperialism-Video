# The redo pass for the old Ep 1 scenes: the decided look is the soft-lit 3D sets with FLAT 2D cut-out people standing
# in them as cards (tests/lookdev/LOOK_BIBLE.md section 8, CARD_CAMERA_RULES.md). This hook runs BEFORE a scene script
# and changes nothing in it: when the scene first calls bpy.ops.render.render, every person the people kit built
# (tests/blender_church/people_samples.py person(), which tags its root) is swapped for a card that faces the camera,
# walks or stands as the 3D figure did, and casts the figure's outline as its shadow.
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep1/blender/<scene>.py -- <out> <scene args>
# Environment:
#   CARDS=1          swap people for cards (a costume with a cut sprite set uses it; the rest get a flat placeholder
#                    silhouette in the costume's colours, to be replaced when its Flow sprites are drawn)
#   QA_OUT=<dir>     build the scene, swap the cards, run the set QA (tests/lookdev/qa_set.py) and quit without rendering
#   MAX_RENDERS=n    stop after n render calls (a cheap preview); SCALE_PCT=p overrides the resolution percentage
import bpy, math, os, sys
from mathutils import Vector

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
_LOOKDEV = os.path.join(_ROOT, 'tests', 'lookdev')
NO_CARD = {'kamehameha', 'statue'}               # bronze statues built with the people kit stay solid 3D
# costume -> cut sprite set in tests/lookdev/assets/sprites (Flow v3 sheets cut by tests/lookdev/cut_sets.py)
SPRITE_SETS = {
    'queen': 'queen3',
    'businessman': 'c_businessman', 'captain': 'c_admiral', 'minister': 'c_preacher', 'lecturer': 'c_scientist',
    'guard': 'c_guard', 'patrol': 'c_guard',
    'marine': 'c_marine', 'seaman': 'c_seaman', 'sailor': 'c_seaman', 'colour': 'c_seaman',
    'lieutenant': 'c_lieutenant', 'officer': 'c_lieutenant',
    'dock0': 'c_dock', 'dock3': 'c_dock', 'dock4': 'c_dock', 'dock5': 'c_dock', 'dock1': 'c_dock2', 'dock2': 'c_dock2',
    'clerk': 'c_clerk', 'gentleman': 'c_gentleman', 'worker': 'c_townsman',
    'holoku': 'c_holoku', 'missionary': 'c_missionary', 'white_dress': 'c_white_dress',
    'field_cn': 'c_field_cn', 'field_cn2': 'c_field_cn', 'pine_cn': 'c_field_cn',
    'field_jp': 'c_field_jp', 'field_jp2': 'c_field_jp', 'pine_jp': 'c_field_jp', 'pine_jp2': 'c_field_jp',
    'field_pt': 'c_field_pt', 'field_hw': 'c_field_hw', 'pine_hw': 'c_field_hw', 'luna': 'c_luna',
}
# the pitchers are characters: outside their own scenes a 'businessman' in a crowd is an ordinary gentleman
_SCENE = next((os.path.basename(a) for a in sys.argv if a.endswith('.py') and 'cards_hook' not in a and 'utf8' not in a), '')
if _SCENE not in ('pitchroom.py', 'lecture.py', 'docks.py'):
    SPRITE_SETS['businessman'] = 'c_gentleman'
K_KIT = 1.7 / 5.55                                # the people kit's root scale (raw units -> metres)
HOLD = 5                                          # scene frames per walk drawing (the motion tests' timing)
WIN, HOLDW = 6, 4                                 # walk test window, and frames a walk lingers after the feet stop
_state = dict(done=False, renders=0, cards=[])
_real_ops = bpy.ops


def _hexrgb(h):
    h = h.lstrip('#')
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def _placeholder(name, cols, skirt, step):
    """a flat paper-doll silhouette in the costume's colours: head, hair, coat, legs or skirt, a dark outline.
       step 0 stands, 1 and 2 are the two walk drawings, 4 stands seen from behind, 3 sits (seen from the front: head, body, lap, shins)"""
    W, H = 96, 256
    img = bpy.data.images.get(name)
    if img:
        return img
    px = [0.0] * (W * H * 4)
    fill = {}

    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            fill[(x, y)] = c

    def rect(x0, y0, x1, y1, c):
        for y in range(int(y0 * H), int(y1 * H)):
            for x in range(int(x0 * W), int(x1 * W)):
                put(x, y, c)

    def trap(y0, y1, w0, w1, c, cx=0.5):
        for y in range(int(y0 * H), int(y1 * H)):
            u = (y / H - y0) / max(1e-6, y1 - y0)
            hw = (w0 + (w1 - w0) * u) / 2
            for x in range(int((cx - hw) * W), int((cx + hw) * W)):
                put(x, y, c)

    def disc(cx, cy, r, c, top_only=False):
        for y in range(int((cy - r) * H) - 1, int((cy + r) * H) + 2):
            for x in range(int((cx - r * H / W) * W) - 1, int((cx + r * H / W) * W) + 2):
                if ((x / H - cx * W / H) ** 2 + (y / H - cy) ** 2) <= r * r and (not top_only or y / H > cy - r * 0.1):
                    put(x, y, c)
    coat, skin, hair, legs, shoes = (_hexrgb(cols[k]) for k in ('coat', 'skin', 'hair', 'legs', 'shoes'))
    sw = (0.0, 0.05, -0.05, 0.0, 0.0)[step]            # stride: how far the feet are apart in this drawing
    if step == 3:                                 # seated: everything above the lap as standing, drawn into a shorter box
        H2 = H
        trap(0.0, 0.30, 0.42, 0.42, legs if not skirt else coat)       # shins
        rect(0.36, 0.0, 0.64, 0.03, shoes)
        trap(0.28, 0.42, 0.62, 0.58, coat)                             # lap, toward us
        trap(0.42, 0.72, 0.44, 0.50, coat)
        for side in (-1, 1):
            ax = 0.5 + side * 0.27
            rect(ax - 0.06, 0.40, ax + 0.06, 0.70, coat)
            disc(ax - side * 0.05, 0.40, 0.025, skin)
        rect(0.45, 0.71, 0.55, 0.76, skin)
        disc(0.5, 0.83, 0.075, skin)
        disc(0.5, 0.855, 0.073, hair, top_only=True)
    elif skirt:
        trap(0.0, 0.56, 0.78 + abs(sw), 0.34, coat)
        rect(0.40 - sw, 0.0, 0.47 - sw, 0.025, shoes)
    else:
        for side, s in ((-1, sw), (1, -sw)):
            cx = 0.5 + side * 0.09 + s
            rect(cx - 0.075, 0.03, cx + 0.075, 0.48, legs)
            rect(cx - 0.085, 0.0, cx + 0.095, 0.035, shoes)
        trap(0.36, 0.56, 0.46, 0.40, coat)
    if step != 3:
        trap(0.55, 0.79, 0.40, 0.48, coat)                               # torso
        for side in (-1, 1):                                             # arms
            ax = 0.5 + side * 0.27
            rect(ax - 0.055, 0.44 + abs(sw) * 0.3, ax + 0.055, 0.78, coat)
            disc(ax, 0.43 + abs(sw) * 0.3, 0.022, skin)
        rect(0.45, 0.78, 0.55, 0.83, skin)                               # neck
        disc(0.5, 0.885, 0.06, skin)                                     # head
        disc(0.5, 0.905, 0.058, hair, top_only=True)
        if step == 4:                                                    # from behind: all hair, no face
            disc(0.5, 0.89, 0.063, hair)
    # outline: dark ring two pixels wide around the filled shape
    ink = (0.08, 0.07, 0.07)
    edge = set()
    for (x, y) in fill:
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-2, -1, 0, 1, 2):
                if (x + dx, y + dy) not in fill:
                    edge.add((x + dx, y + dy))
    for (x, y) in edge:
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 4
            px[i:i + 4] = [*ink, 1.0]
    for (x, y), c in fill.items():
        i = (y * W + x) * 4
        px[i:i + 4] = [*c, 1.0]
    img = bpy.data.images.new(name, W, H, alpha=True)
    img.alpha_mode = 'STRAIGHT'
    img.pixels = px
    img.update()
    return img


def _sprite_set(costume):
    import json
    nm = SPRITE_SETS.get(costume)
    if not nm:
        return None
    d = os.path.join(_LOOKDEV, 'assets', 'sprites', nm)
    if not os.path.exists(os.path.join(d, 'set.json')):
        return None
    cells = {c['name']: c for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
    st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
    return dict(dir=d, cells=cells, set=st)


def _card_material(name, img):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.name = 'sprite'
    t.image = img
    t.interpolation = 'Closest' if img.size[0] < 200 else 'Cubic'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = 0.0
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(t.outputs['Color'], em.inputs['Color'])
    em.inputs['Strength'].default_value = 0.45                       # a flat card never goes black in the shade
    add = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(b.outputs['BSDF'], add.inputs[0])
    nt.links.new(em.outputs['Emission'], add.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(t.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(tr.outputs['BSDF'], mix.inputs[1])
    nt.links.new(add.outputs['Shader'], mix.inputs[2])
    out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    if bpy.app.version >= (4, 2, 0):                                 # EEVEE Next
        m.surface_render_method = 'DITHERED'
    else:                                                            # Blender 4.1 (EEVEE legacy): hashed alpha, hashed shadow
        m.blend_method = 'HASHED'
        m.shadow_method = 'HASHED'
    m.use_backface_culling = False
    return m


def _descendants(ob):
    out = []
    for c in ob.children:
        out.append(c)
        out.extend(_descendants(c))
    return out


def _convert():
    """swap every tagged person for a card (once, when the scene first renders)"""
    sc = bpy.context.scene
    for root in [o for o in bpy.data.objects if 'figure' in o.keys() and o['figure'] not in NO_CARD]:
        costume = root['figure']
        meshes = [d for d in _descendants(root) if d.type == 'MESH']
        vis0 = any(not d.hide_render for d in meshes) and not root.hide_render
        for d in _descendants(root):
            if not d.get('keep_with_card'):                  # a prop the sprite doesn't draw (the colours) stays 3D
                d.hide_render = True
        arm = next((d for d in root.children if d.type == 'ARMATURE'), None)
        ss = _sprite_set(costume)
        cols = {k: root.get('c_' + k, '#808080') for k in ('coat', 'skin', 'hair', 'legs', 'shoes')}
        imgs = [_placeholder(f'ph_{costume}_{k}', cols, bool(root.get('skirt')), k) for k in range(5)]
        first = imgs[0]
        me = bpy.data.meshes.new('card_' + root.name)
        me.from_pydata([(-0.5, 0, 0), (0.5, 0, 0), (0.5, 0, 1), (-0.5, 0, 1)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name='uv')
        for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i].uv = co
        card = bpy.data.objects.new('card_' + root.name, me)
        sc.collection.objects.link(card)
        card.data.materials.append(_card_material('card_' + root.name, first))
        mesh = next((d for d in (arm.children if arm else []) if d.type == 'MESH'), None)
        _state['cards'].append(dict(root=root, arm=arm, mesh=mesh, card=card, ss=ss, imgs=imgs, last=None,
                                    vis0=vis0, hide=[d for d in _descendants(root) if d is not card and not d.get('keep_with_card')]))
    print(f"CARDS swapped {len(_state['cards'])} people for cards", flush=True)


def _hide_curve(ob):
    ad = ob.animation_data if ob else None
    act = ad.action if ad else None
    if act is None:
        return None
    try:
        return act.fcurves.find('hide_render')
    except Exception:
        return None


def _facing(root):
    """the way the figure looks, flat on the ground (the kit's figures face their root's local -y)"""
    v = root.matrix_world.to_3x3() @ Vector((0, -1, 0))
    v.z = 0
    return v.normalized() if v.length > 1e-6 else Vector((0, -1, 0))


def _gesturing(arm, root, height):
    """an arm raised or held out from the body (present, point, preach, salute): either hand high, or well away from
    the body's vertical axis"""
    if not arm:
        return False
    foot = root.matrix_world.translation
    for side in ('Left', 'Right'):
        pb = arm.pose.bones.get(side + 'Hand')
        if pb is None:
            continue
        p = arm.matrix_world @ pb.head
        if p.z - foot.z > 0.80 * height or (p - foot).to_2d().length > 0.34 * height:
            return True
    return False


def _update(frame):
    sc = bpy.context.scene
    cam = sc.camera
    if cam is None:
        return
    cpos = cam.matrix_world.translation
    right = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
    for c in _state['cards']:
        root, card = c['root'], c['card']
        visible = not root.hide_render and c['vis0']
        for ob in (root, c['arm'], c['mesh']):                     # the scene may key a person in or out
            fc = _hide_curve(ob)
            if fc is not None:
                visible = fc.evaluate(frame) < 0.5
        for d in c['hide']:
            d.hide_render = True
        foot = root.matrix_world.translation.copy()
        height = 1.7 * root.matrix_world.to_scale().z / K_KIT
        act = c['arm'].animation_data.action if (c['arm'] and c['arm'].animation_data) else None
        walking_act = bool(act and act.name.endswith('_baked'))
        # movement since the previous FRAME (the update runs more than once per frame: on the frame change and again
        # before the render, so comparing with the last call would read a walking figure as standing)
        # Walking is judged over a window of WIN frames, and stays on for HOLDW frames after the last movement. The
        # kit's walk moves the root in steps, so a frame-to-frame test flickered between the walk cell and the
        # face-camera stand cell.
        hist = c.setdefault('hist', {})
        hist[frame] = foot.copy()
        older = [f for f in hist if frame - WIN <= f < frame]
        moved = Vector()
        if older:
            f0 = min(older)
            moved = (foot - hist[f0]) / max(1, frame - f0)
            moved.z = 0
        if walking_act or moved.length > 0.004:
            c['wk_until'] = frame + HOLDW
            if moved.length > 0.004:
                c['wdir'] = moved.normalized()
        walking = frame <= c.get('wk_until', -1) and frame >= c.get('wk_until', -1) - HOLDW - WIN
        d = c.get('wdir') if (walking and c.get('wdir') is not None) else _facing(root)
        flip = d.dot(right) < 0
        # sitting? the head is well below where a standing figure's would be
        seated = False
        if c['arm'] and 'Head' in c['arm'].pose.bones and not walking:
            top = (c['arm'].matrix_world @ c['arm'].pose.bones['Head'].tail).z - foot.z
            seated = top < 0.8 * height
            seat_h = top * 1.04
        ss = c['ss']
        if ss and seated and 'seated' in ss['set'].get('poses', {}):
            cell = ss['set']['poses']['seated']
            img = bpy.data.images.load(os.path.join(ss['dir'], cell + '.png'), check_existing=True)
            h = seat_h
        elif ss and not seated:
            st, cells = ss['set'], ss['cells']
            cc = (cpos - foot).to_2d().normalized()
            if walking:
                # pick the walk by the bearing of the movement against the camera: toward us (3/4 front walk), across
                # (side walk), away from us (3/4 back walk). Every walk is drawn heading image-right; flip for left.
                lat, toward = d.to_2d().dot(right.to_2d().normalized()), d.to_2d().dot(cc)
                if abs(lat) > 0.92 and st.get('walk_side'):
                    seq = st['walk_side']
                elif toward < -0.25:
                    seq = st.get('walk_away') or (st.get('walk_side') if abs(lat) > 0.5 else None) \
                        or ([st.get('back', 'tb2')] if st.get('back', 'tb2') in cells else st['walk'])
                    if seq is st.get('walk_away'):
                        flip = False                               # drawn straight away; a mirror swaps the rifle side
                elif toward > 0.7 and st.get('walk_toward'):
                    seq = st['walk_toward']                        # straight at the lens: the square-on front walk
                    flip = False
                else:
                    seq = st['walk']
                cell = seq[(frame // HOLD) % len(seq)]
                c['tcell'] = None
            else:
                f = _facing(root).to_2d()
                a = math.degrees(math.atan2(f.x * cc.y - f.y * cc.x, f.dot(cc)))
                err = lambda t: abs((a - t[0] + 180) % 360 - 180)
                turns = [tuple(t) for t in st['turn']]
                best = min(turns, key=err)
                prev = c.get('tcell')                              # hysteresis: no ping-pong at a boundary
                if prev in turns and err(prev) < err(best) + 12:
                    best = prev
                c['tcell'] = best
                cell, flip = best[1], best[2]
                if abs(a) >= 115 and 'tb2' in cells:            # Flow's 3/4-back drawings turn the head to profile, so a
                    cell, flip = 'tb2', False                   # crowd facing away "looked back" at us: use the full back
                if 'gesture' in st.get('poses', {}) and _gesturing(c['arm'], root, height):
                    # the pose is drawn reaching toward image-right; a scene can name what the figure points at
                    tgt = root.get('point_at')
                    side = (Vector(tgt) - foot).dot(right) if tgt is not None else -a
                    cell, flip = root.get('gesture_cell') or st['poses']['gesture'], side < 0
            img = bpy.data.images.load(os.path.join(ss['dir'], cell + '.png'), check_existing=True)
            info = cells[cell]
            h = height * 0.93 * info['h'] / cells[st['stand']]['h']
        elif seated:
            img = c['imgs'][3]
            h = seat_h
        else:
            back = _facing(root).to_2d().dot((cpos - foot).to_2d()) < 0 and not walking
            img = c['imgs'][(1 + (frame // HOLD) % 2) if walking else (4 if back else 0)]
            h = height
        card.data.materials[0].node_tree.nodes['sprite'].image = img
        w = h * img.size[0] / img.size[1]
        for v, (x, z) in zip(card.data.vertices, ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))):
            v.co = (x, 0, z)
        card.location = foot
        to_cam = cpos - foot
        card.rotation_euler = (0, 0, math.atan2(to_cam.y, to_cam.x) + math.pi / 2)
        card.scale = (-1 if flip else 1, 1, 1)
        card.hide_render = not visible
        _beam(c, root, card, foot, cpos, w, h, frame, visible)


_BFX = {}


def _beam(c, root, card, foot, cpos, w, h, frame, visible):
    """a person whose root has beam = [first frame, frames] materialises in a column of light (render/beam_fx.py):
    the card builds up from the floor, cropped at the reveal line, and is hidden before it starts"""
    bm = root.get('beam')
    if bm is None:
        return
    if not _BFX:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'beam_fx.py')
        exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), _BFX)
    if 'bfx' not in c:
        c['bfx'] = _BFX['Beam']('beam_' + root.name, light_w=float(root.get('beam_light', 60.0)))
    u = (frame - float(bm[0])) / max(1.0, float(bm[1]))
    to_cam = (cpos - foot)
    to_cam.z = 0
    toward = to_cam.normalized() * -0.08                    # the column just behind the card
    reveal = c['bfx'].set(foot, card.rotation_euler[2], w, h, u, toward=toward, visible=visible)
    for v, z in zip(card.data.vertices, (0, 0, h * reveal, h * reveal)):
        v.co.z = z
    uv = card.data.uv_layers[0].data
    for i, co in enumerate(((0, 0), (1, 0), (1, reveal), (0, reveal))):
        uv[i].uv = co
    if reveal <= 0.002:
        card.hide_render = True


def _before_render():
    sc = bpy.context.scene
    if not _state['done']:
        _state['done'] = True
        if os.environ.get('CARDS') or os.environ.get('QA_OUT'):
            _convert()
            bpy.app.handlers.frame_change_post.append(lambda s, *a: _update(s.frame_current))
        if os.environ.get('QA_OUT'):
            _update(sc.frame_current)
            g = {'__name__': 'qa_set'}
            exec(compile(open(os.path.join(_LOOKDEV, 'qa_set.py'), encoding='utf-8').read(), 'qa_set.py', 'exec'), g)
            out = os.environ['QA_OUT']
            os.makedirs(out, exist_ok=True)
            g['qa'](out, ignore=tuple(os.environ.get('QA_IGNORE', 'ground,terrain,sea,water,ocean,sky,haze,card_,contact,floor,road,grass,dust,cloud,smoke,spray,wake,foam').split(',')),
                    assemblies=(), auto_family=True)
            print('QA done; quitting without rendering', flush=True)
            sys.stdout.flush()
            os._exit(0)
    if os.environ.get('SCALE_PCT'):
        sc.render.resolution_percentage = int(os.environ['SCALE_PCT'])
    if _state['cards']:
        _update(sc.frame_current)
    _state['renders'] += 1
    mx = int(os.environ.get('MAX_RENDERS', '0'))
    if mx and _state['renders'] > mx:
        print(f'MAX_RENDERS {mx} reached; quitting', flush=True)
        sys.stdout.flush()
        os._exit(0)


class _RenderMod:
    def __getattr__(self, k):
        fn = getattr(_real_ops.render, k)
        if k != 'render':
            return fn

        def render(*a, **kw):
            _before_render()
            return fn(*a, **kw)
        return render


class _Ops:
    render = _RenderMod()

    def __getattr__(self, k):
        return getattr(_real_ops, k)


bpy.ops = _Ops()
print('CARDS hook installed:', {k: os.environ.get(k) for k in ('CARDS', 'QA_OUT', 'MAX_RENDERS', 'SCALE_PCT')}, flush=True)
