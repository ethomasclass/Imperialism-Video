# Two things render/cards_hook.py cannot do on its own, added from the scene's side without touching the hook:
#   walk_phase   every walker in a crowd steps on the same drawing in the hook (the cell is picked from the frame number
#                alone), so a column marches in lock step. A root with root['walk_phase'] = n has its walk drawing moved
#                n cells along the same cycle.
#   pose_cell    the drawn poses (pa1, pa2, ...) are only reached through the hook's 'gesture' rule. A root with
#                root['pose_cell'] = 'pa3' shows that drawing instead of the standing turn. It is drawn facing image-right;
#                root['pose_at'] = (x, y, z) mirrors it when that point is on the camera's left; root['pose_flip'] forces it.
# It wraps the hook's per-frame _update (reached through the hook's own globals, from its bpy.ops wrapper class), so it
# runs every time the hook has placed and sized its cards for a frame, and re-sizes the card for the new drawing the same way the hook does (0.93 x the figure's height x the cell's
# height over the standing cell's). Sprite cards also get smooth (cubic) texture filtering here: the hook picks
# 'Closest' from its first placeholder image, which shimmers when a 300 px drawing is shown at 100 px.
#   exec this file, then call install()
import bpy, os, json
from mathutils import Vector

K_KIT = 1.7 / 5.55
HOLD = 5                                          # (the hook's frames per walk drawing)
_SETS = {}


def _set_for(img):
    p = bpy.path.abspath(img.filepath) if (img is not None and img.filepath) else ''
    d = os.path.dirname(p)
    if not d or not os.path.exists(os.path.join(d, 'set.json')):
        return None, None
    if d not in _SETS:
        cells = {c['name']: c for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
        st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
        _SETS[d] = (d, cells, st)
    return _SETS[d], os.path.splitext(os.path.basename(p))[0]


def fix(scene):
    cam = scene.camera
    if cam is None:
        return
    right = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
    n = 0
    for card in scene.objects:
        if card.type != 'MESH' or not card.name.startswith('card_') or not card.data.materials:
            continue
        root = bpy.data.objects.get(card.name[5:])
        mt = card.data.materials[0]
        node = mt.node_tree.nodes.get('sprite') if (mt and mt.use_nodes) else None
        if root is None or node is None:
            continue
        S, cell = _set_for(node.image)
        if S is None:
            continue
        node.interpolation = 'Cubic'
        d, cells, st = S
        new, flip = cell, None
        pc = root.get('pose_cell')
        if pc and pc in cells:
            new = pc
            tgt = root.get('pose_at')
            if tgt is not None:
                flip = (Vector(tuple(tgt)) - root.matrix_world.translation).dot(right) < 0
                if st.get('faces', {}).get(pc) == 'left':                 # drawn looking image-left (set.json 'faces')
                    flip = not flip
            else:
                flip = bool(root.get('pose_flip', False))
        else:
            # Walk drawings are driven by the distance walked, not the clock (Ellis, Nov 28: "many are gliding"): each
            # drawing of the kit covers its own stretch of ground (_kit_adv, measured from the drawings), so the cadence
            # follows the walker's speed, his pauses and drift. The card is held still while a drawing is up and steps
            # on to where the walker is when the next drawing comes in: the planted foot stays put on the ground.
            # Walkers without a keyed track keep the old clock (root['walk_rate'] / ['walk_phase'], ping-pong for 3).
            for key in ('walk_side', 'walk_away', 'walk', 'walk_toward', 'walk_away34'):
                seq = st.get(key) or []
                if cell in seq and len(seq) > 1:
                    tr = _track(root, scene)
                    if tr is not None:
                        new, pos = _stepped(root, tr, d, cells, st, key, seq, scene, card)
                        if pos is not None:
                            card.location = pos
                        if os.environ.get('CE_TRACE') == root.name:
                            print('CE_TRACE', scene.frame_current, new, tuple(round(v, 3) for v in card.location), flush=True)
                        break
                    order = list(range(len(seq))) if len(seq) != 3 else [0, 1, 2, 1]
                    k = int(scene.frame_current * float(root.get('walk_rate', 1.0)) / HOLD + float(root.get('walk_phase', 0)))
                    new = seq[order[k % len(order)]]
                    break
            else:
                tr = _track(root, scene)
                _SEEN.setdefault(root.name, scene.frame_current)
                if tr is not None and not root.get('pose_cell') and not root.get('riding') and _moving(tr, scene.frame_current) \
                        and scene.frame_current - _SEEN[root.name] > 10 and root.name not in _NOKIT:   # (the hook needs a few frames to see a walk)
                    _NOKIT.add(root.name)
                    print('CARD_EXTRAS no walk kit (bob fallback):', root.name, cell, 'frame', scene.frame_current, flush=True)
        if new == cell and flip is None:
            continue
        img = bpy.data.images.load(os.path.join(d, new + '.png'), check_existing=True)
        node.image = img
        height = 1.7 * root.matrix_world.to_scale().z / K_KIT
        h = height * 0.93 * cells[new]['h'] / cells[st['stand']]['h']
        w = h * img.size[0] / img.size[1]
        for v, (x, z) in zip(card.data.vertices, ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))):
            v.co = (x, 0, z)
        if flip is not None:
            card.scale = (-1 if flip else 1, 1, 1)
        n += 1
    if n and not _SETS.get('_said'):
        _SETS['_said'] = True
        print('CARD_EXTRAS adjusted', n, 'cards', flush=True)


# ---------------------------------------------------------------- distance-driven walks (no gliding)
_TR, _ADV, _NOKIT, _SEEN = {}, {}, set(), {}
FOOT = 0.14                                       # a foot's length as a fraction of the figure's height


def _track(root, scene):
    """(frames, positions, distance walked) for a root keyed along a path, or None for one that stands"""
    if root.name in _TR:
        return _TR[root.name]
    tr = None
    ad = root.animation_data
    if root.parent is None and ad and ad.action:
        fc = {c.array_index: c for c in ad.action.fcurves if c.data_path == 'location'}
        if 0 in fc or 1 in fc:
            P, S_, s = [], [], 0.0
            for f in range(scene.frame_start, scene.frame_end + 1):
                p = Vector([fc[i].evaluate(f) if i in fc else root.location[i] for i in range(3)])
                if P:
                    s += (p - P[-1]).to_2d().length
                P.append(p)
                S_.append(s)
            if s > 0.3:
                tr = (scene.frame_start, P, S_)
    _TR[root.name] = tr
    return tr


def _moving(tr, f):
    f0, P, S_ = tr
    i = max(0, min(len(S_) - 1, f - f0))
    return S_[i] - S_[max(0, i - 6)] > 0.05


def _at_s(tr, s):
    """the track's position at distance s"""
    import bisect
    f0, P, S_ = tr
    i = bisect.bisect_left(S_, s)
    if i <= 0:
        return P[0].copy()
    if i >= len(S_):
        return P[-1].copy()
    a, b = S_[i - 1], S_[i]
    return P[i - 1].lerp(P[i], 0.0 if b - a < 1e-9 else (s - a) / (b - a))


def _feet(d, cell):
    """(rear foot, front foot) x relative to the torso, and the step's spread, in figure heights (image row 0 = bottom)"""
    import numpy as np
    img = bpy.data.images.load(os.path.join(d, cell + '.png'), check_existing=True)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    A = a.reshape(h, w, 4)[:, :, 3] > 0.5
    rows = np.where(A.any(1))[0]
    yb, yt = int(rows[0]), int(rows[-1])
    fh = max(1, yt - yb)
    xs = np.where(A[int(yb + 0.6 * fh):int(yb + 0.8 * fh)])[1]
    ref = xs.mean() if len(xs) else w / 2
    fx = np.where(A[yb:int(yb + 0.045 * fh) + 1].any(0))[0]
    return (fx[0] - ref) / fh, (fx[-1] - ref) / fh


def _kit_adv(d, key, seq):
    """the ground each drawing of a walk kit covers, as fractions of the figure's height. Flow's kits are one step
    each (the near leg leads in every drawing), so a pass through the kit covers one step: the widest spread of the
    feet less a foot's length. It is shared out 60/40 between how far the planted foot slides back in the drawings
    (measured against the torso) and evenly, so no drawing lurches."""
    k_ = (d, key)
    if k_ not in _ADV:
        n = len(seq)
        try:
            F = [_feet(d, c) for c in seq]
            step = min(0.36, max(0.2, max(b - a for a, b in F) - FOOT))
            if key in ('walk_away', 'walk_toward'):               # (no stride to read from the front or back)
                m = [1.0] * n
                step = 0.27
            else:
                m = [max(F[i][0] - F[(i + 1) % n][0], F[i][1] - F[(i + 1) % n][1], 0.0) for i in range(n)]
            tm = sum(m) or 1.0
            adv = [step * (0.6 * m[i] / tm + 0.4 / n) for i in range(n)]
        except Exception as e:
            print('CARD_EXTRAS kit measure failed', d, key, e, flush=True)
            adv = [0.27 / n] * n
        _ADV[k_] = adv
        print('CARD_EXTRAS kit', os.path.basename(d), key, 'step', round(sum(adv), 3), 'fh', [round(x, 3) for x in adv], flush=True)
    return _ADV[k_]


def _stepped(root, tr, d, cells, st, key, seq, scene, card):
    """the walk drawing for the distance walked so far, and the card's held position (where that drawing began)"""
    import bisect, math
    f = scene.frame_current
    f0, P, S_ = tr
    i = max(0, min(len(S_) - 1, f - f0))
    s = S_[i]
    fh = 1.7 * root.matrix_world.to_scale().z / K_KIT * 0.93
    sinb = 1.0
    if key not in ('walk_away', 'walk_toward'):                    # on screen the feet show the walk's sideways part
        j = min(len(P) - 1, i + 2)
        mv = (P[j] - P[max(0, i - 2)]).to_2d()
        cc = (scene.camera.matrix_world.translation - P[i]).to_2d()
        if mv.length > 1e-4 and cc.length > 1e-4:
            mv.normalize()
            cc.normalize()
            sinb = max(0.5, abs(mv.x * cc.y - mv.y * cc.x))
    adv = [a * fh / sinb for a in _kit_adv(d, key, seq)]
    cum = [0.0]
    for a in adv:
        cum.append(cum[-1] + a)
    C = cum[-1]
    u = (s + float(root.get('walk_phase', 0)) * C / len(seq)) % C
    k = min(len(seq) - 1, max(0, bisect.bisect_right(cum, u) - 1))
    pos = _at_s(tr, s - (u - cum[k]))
    return seq[k], pos


def install():
    """wrap cards_hook's _update (a render_pre handler is too late: the frame is already synced for the render)"""
    fn = getattr(type(bpy.ops), '__getattr__', None)
    G = getattr(fn, '__globals__', {})
    if '_update' not in G:
        print('CARD_EXTRAS: cards_hook not found; nothing to do', flush=True)
        return
    orig = G['_update']

    def _update(frame):
        orig(frame)
        fix(bpy.context.scene)
    G['_update'] = _update
