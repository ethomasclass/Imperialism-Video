# Ep 2: named poses for the sprite cards, without touching render/cards_hook.py.
# The hook (run before the scene with CARDS=1) picks a turnaround cell for each person from the camera's bearing. This
# helper wraps the hook's _update so that, after it has picked, a scene can say for a given person:
#   swap  {cell: cell}   use another drawing in place of one the hook picked (e.g. Garcia's 'ta3' profile -> 'pa1',
#                        hat held to his chest; a sentry's square-on 'ta1' -> 'pa2', glancing sideways). View-dependent:
#                        from another side the hook's own pick stands.
#   cell  name           always this drawing (a seated or kneeling pose, which the hook would draw as a placeholder)
#   flip  None | 'face' | True | False   keep the hook's mirror; mirror so a drawing that faces image-right faces the
#                        way the figure faces; or force it
#   dz    metres         lift the card's foot (a man sitting on a bank)
#   beats [(f0, f1, {..}), ...]  for frames f0 <= f < f1 these keys override the rule (a turn, a glance on cue)
#   breath (amp, period_s, phase)  the card's height breathes by +-amp (feet fixed); roll (deg, period_s, phase) sways
#                        it in its own plane about the feet. Both stepped at 12 fps.
#   exec(open('ep2/blender/card_poses.py').read(), CP); CP['POSE'][root.name] = dict(...); CP['install']()
import bpy, os

POSE = {}


def _hook():
    """the cards hook's module globals, or None when it isn't installed or CARDS is off"""
    try:
        if type(bpy.ops).__name__ != '_Ops' or not os.environ.get('CARDS'):
            return None
        return type(bpy.ops).__getattr__.__globals__
    except Exception:
        return None


def has_sprite(costume):
    """True when CARDS=1 and this costume will be drawn from a cut sprite set (so the sprite already carries its props)"""
    G = _hook()
    return bool(G and G['_sprite_set'](costume))


def _apply(G, frame):
    import math
    cpos = bpy.context.scene.camera.matrix_world.translation
    right = bpy.context.scene.camera.matrix_world.to_3x3().col[0]
    t = frame / bpy.context.scene.render.fps
    for c in G['_state']['cards']:
        base = POSE.get(c['root'].name)
        ss = c['ss']
        if not base or not ss:
            continue
        rule = dict(base)
        for f0, f1, over in base.get('beats', ()):         # a change of drawing for a while (a turn, a glance)
            if f0 <= frame < f1:
                rule.update(over)
        root, card = c['root'], c['card']
        node = card.data.materials[0].node_tree.nodes['sprite']
        cur = os.path.splitext(os.path.basename(node.image.filepath))[0] if node.image and node.image.filepath else ''
        cell = rule.get('cell') or rule.get('swap', {}).get(cur)
        if cell and cell in ss['cells']:
            img = bpy.data.images.load(os.path.join(ss['dir'], cell + '.png'), check_existing=True)
            node.image = img
            height = 1.7 * root.matrix_world.to_scale().z / G['K_KIT']
            h = height * 0.93 * ss['cells'][cell]['h'] / ss['cells'][ss['set']['stand']]['h'] * rule.get('size', 1.0)
            w = h * img.size[0] / img.size[1]
            for v, (x, z) in zip(card.data.vertices, ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))):
                v.co = (x, 0, z)
            fl = rule.get('flip')
            if fl == 'face':
                fl = G['_facing'](root).dot(right) < 0
                if ss['set'].get('faces', {}).get(cell) == 'left':   # (Flow drew this one looking image-left;
                    fl = not fl                                       #  set.json 'faces', facing audit Nov 28)
            if fl is not None:
                card.scale = (-1 if fl else 1, 1, 1)
        card.location.z += rule.get('dz', 0.0)            # (on top of where the hook and card_extras put the feet)
        tq = math.floor(t * 12) / 12                          # (life on twos, like the rest of the set)
        if rule.get('breath'):                                # a slow rise and fall of the shoulders: the card's height, feet fixed
            amp, per, ph = rule['breath']
            card.scale.z = 1.0 + amp * math.sin(2 * math.pi * tq / per + ph)
        if rule.get('roll'):                                  # a sway in the card's own plane about the feet (degrees)
            deg, per, ph = rule['roll']
            card.rotation_euler[1] = math.radians(deg * math.sin(2 * math.pi * tq / per + ph))


def install():
    G = _hook()
    if not G or G.get('_ep2_poses'):
        return
    orig = G['_update']

    def _update(frame):
        orig(frame)
        _apply(G, frame)
    G['_update'] = _update                    # the hook looks _update up by name on every frame change and render
    G['_ep2_poses'] = True
