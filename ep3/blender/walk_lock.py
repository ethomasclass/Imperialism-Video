# Ep 3 (Dec 2, FIXES_V2 #15/#16): stride-locked walk cycles for named card walkers, from the scene's side (the hook,
# card_extras.py and card_poses.py are shared Ep 1/Ep 2 kit files and stay untouched).
# Why: the hook steps every walker through its kit on the clock (5 frames a drawing, every walker on the same drawing:
# a column marches in lock step at a rate that has nothing to do with its speed), card_extras.py treats a whole kit as
# ONE step (Flow's 6-cell ph99_sol kits and the 4-cell fa1 fa2 fa3 fa2 ping-pongs are TWO steps, so the feet ran twice
# as fast as the ground) and re-sizes by the stand cell's px height instead of the set's stand_h (c_ph_flee_pair: a 16 %
# size pop every time its pick and the hook's agreed). This wrapper runs after all of them and, for each root listed in
# LOCK, sets the drawing, its size, its mirror and the card's held position itself:
#   LOCK[root_name] = dict(
#       seq   [cells]   the cycle in order (only kits whose legs alternate: two steps per pass)
#       cyc   metres    ground covered by one pass of seq (= two steps: stride)
#       phase 0..1      where in the cycle the walker starts (no two walkers in step)
#       flip  None | bool   None: mirror a drawing that heads image-right when the walker moves image-left
#       par   0 | 1     on twos: the drawing and the card move on even (0) or odd (1) frames
#       bob   {cell: f} lift the card by f x its height on that drawing (the passing position rides high)
#       size  1.0       extra scale on the card height
#   )
# The card is held where the current drawing began (its planted foot stays on the ground) and steps on when the walk
# has covered that drawing's share of the stride: the cadence follows the walker's actual speed.
#   exec this file into a dict W, fill W['LOCK'], then call W['install']() LAST (after card_extras and card_poses).
import bpy, os, json, bisect
from mathutils import Vector

LOCK = {}
_TR, _SETS = {}, {}
K_KIT = 1.7 / 5.55


def _set(d):
    if d not in _SETS:
        cells = {c['name']: c for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
        st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
        _SETS[d] = (cells, st)
    return _SETS[d]


def _track(root, scene):
    """(first frame, positions, cumulative ground distance) from the root's keyed location"""
    if root.name in _TR:
        return _TR[root.name]
    tr = None
    ad = root.animation_data
    if ad and ad.action:
        fc = {c.array_index: c for c in ad.action.fcurves if c.data_path == 'location'}
        P, S_, s = [], [], 0.0
        f0 = min(scene.frame_start, 0)
        for f in range(f0, scene.frame_end + 2):
            p = Vector([fc[i].evaluate(f) if i in fc else root.location[i] for i in range(3)])
            if P:
                s += (p - P[-1]).to_2d().length
            P.append(p)
            S_.append(s)
        tr = (f0, P, S_)
    _TR[root.name] = tr
    return tr


def _at(tr, s):
    f0, P, S_ = tr
    i = bisect.bisect_left(S_, s)
    if i <= 0:
        return P[0].copy()
    if i >= len(S_):
        return P[-1].copy()
    a, b = S_[i - 1], S_[i]
    return P[i - 1].lerp(P[i], 0.0 if b - a < 1e-9 else (s - a) / (b - a))


def state(name, frame, scene=None):
    """(cell, held position, cycle index k) for a locked walker at a frame (for checks and logs)"""
    scene = scene or bpy.context.scene
    L = LOCK[name]
    root = bpy.data.objects[name]
    tr = _track(root, scene)
    f0, P, S_ = tr
    fq = frame - ((frame - L.get('par', 0)) % 2) if L.get('twos', True) else frame
    i = max(0, min(len(S_) - 1, fq - f0))
    s = S_[i]
    seq, C = L['seq'], float(L['cyc'])
    w = L.get('w') or [1.0] * len(seq)
    cum = [0.0]
    for x in w:
        cum.append(cum[-1] + C * x / sum(w))
    u = (s + L.get('phase', 0.0) * C) % C
    k = min(len(seq) - 1, max(0, bisect.bisect_right(cum, u) - 1))
    pos = _at(tr, s - (u - cum[k]))
    j = min(len(P) - 1, i + 3)
    mv = (P[j] - P[max(0, i - 3)]).to_2d()
    return seq[k], pos, k, mv


def _apply(G, frame):
    scene = bpy.context.scene
    cam = scene.camera
    if cam is None:
        return
    right = cam.matrix_world.to_3x3().col[0]
    for c in G['_state']['cards']:
        root = c['root']
        L = LOCK.get(root.name)
        if not L or not c.get('ss'):
            continue
        d = L.get('dir') or c['ss']['dir']
        cells, st = _set(d)
        cell, pos, k, mv = state(root.name, frame, scene)
        card = c['card']
        node = card.data.materials[0].node_tree.nodes['sprite']
        img = bpy.data.images.load(os.path.join(d, cell + '.png'), check_existing=True)
        node.image = img
        height = 1.7 * root.matrix_world.to_scale().z / K_KIT
        stand_h = st.get('stand_h', cells[st['stand']]['h'])
        h = height * 0.93 * cells[cell]['h'] / stand_h * L.get('size', 1.0)
        w = h * img.size[0] / img.size[1]
        for v, (x, z) in zip(card.data.vertices, ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))):
            v.co = (x, 0, z)
        fl = L.get('flip')
        if fl is None:
            fl = mv.length > 1e-5 and mv.dot(right.to_2d()) < 0
        card.scale = (-1 if fl else 1, 1, card.scale.z)
        card.location = pos
        card.location.z += h * L.get('bob', {}).get(cell, 0.0)
        if os.environ.get('WL_TRACE') == root.name:
            print('WL_TRACE', frame, cell, int(fl), tuple(round(x, 3) for x in pos), round(h, 3), flush=True)


def install():
    fn = getattr(type(bpy.ops), '__getattr__', None)
    G = getattr(fn, '__globals__', {})
    if '_update' not in G or G.get('_ep3_walklock'):
        return
    orig = G['_update']

    def _update(frame):
        orig(frame)
        _apply(G, frame)
    G['_update'] = _update
    G['_ep3_walklock'] = True
    print('WALK_LOCK installed for', sorted(LOCK), flush=True)
