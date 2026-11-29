# Pose cards: one fixed Flow sprite cell (pa2, pa3, pa4 ...) stood in a scene as a card that turns to face the camera.
# render/cards_hook.py picks a person's cell from its walk and turn tables only (a "_call"/"_sheet" costume stands in pa1),
# so a pose like the newsboy's front page held open (pa3) or the pressman lifting a bundle (pa2) has no route through the
# kit. These cards are not people-kit figures, so the hook leaves them alone. They follow the hook's own rules: the card
# stands on its foot point, faces the lens (never edge-on), and is sized like the hook sizes cells
# (height * 0.93 * cell height / stand-cell height); it casts a hashed-alpha shadow. Built only with CARDS=1.
#   exec this file into a dict, then:  pose_card(name, 'c_newsboy', 'pa3', (x, y, z), height_m, flip=False)
#   aim(cam_location) on every frame (aim_handler() registers it on frame changes)
import bpy, os, json, math
from mathutils import Vector

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SPR = os.path.join(_ROOT, 'tests', 'lookdev', 'assets', 'sprites')
POSE_CARDS = []


def _mat(name, img):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    t.interpolation = 'Cubic'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = 0.0
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(t.outputs['Color'], em.inputs['Color'])
    em.inputs['Strength'].default_value = 0.45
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
    m.blend_method = 'HASHED'
    m.shadow_method = 'HASHED'
    m.use_backface_culling = False
    return m


def pose_card(name, sprite, cell, loc, height, flip=False, x_off=0.0):
    """stand `cell` of sprite set `sprite` at loc (its feet), for a figure `height` metres tall standing.
    x_off shifts the drawing sideways (in card widths) when the cell's feet are not at its centre."""
    d = os.path.join(SPR, sprite)
    cells = {c['name']: c for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
    st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
    img = bpy.data.images.load(os.path.join(d, cell + '.png'), check_existing=True)
    h = height * 0.93 * cells[cell]['h'] / cells[st['stand']]['h']
    w = h * img.size[0] / img.size[1]
    me = bpy.data.meshes.new('pcard_' + name)
    x0 = -w / 2 + x_off * w
    me.from_pydata([(x0, 0, 0), (x0 + w, 0, 0), (x0 + w, 0, h), (x0, 0, h)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='uv')
    for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = co
    me.materials.append(_mat('pcard_' + name, img))
    ob = bpy.data.objects.new('pcard_' + name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.scale = (-1 if flip else 1, 1, 1)
    ob['pose_card'] = True
    POSE_CARDS.append(ob)
    return ob


def patch(card, px0, py0, px1, py1, col, z_off=0.004):
    """paint over a rectangle of the card's drawing (pixels of its cell png, y down) with a flat colour, just on the
    lens side of the card: for a stray word Flow lettered on a prop (the rule is no lettering on anything)"""
    me0 = card.data
    img = me0.materials[0].node_tree.nodes['Image Texture'].image
    W, H = img.size
    xs = [v.co.x for v in me0.vertices]
    zs = [v.co.z for v in me0.vertices]
    x0, w, h = min(xs), max(xs) - min(xs), max(zs)
    ax, bx = x0 + w * px0 / W, x0 + w * px1 / W
    az, bz = h * (1 - py1 / H), h * (1 - py0 / H)
    me = bpy.data.meshes.new(card.name + '_patch')
    me.from_pydata([(ax, -z_off, az), (bx, -z_off, az), (bx, -z_off, bz), (ax, -z_off, bz)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new(card.name + '_patch')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    c = tuple(((int(col[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5)) + (1.0,)
    b.inputs['Base Color'].default_value = c
    b.inputs['Roughness'].default_value = 0.9
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = 0.0
    if 'Emission Color' in b.inputs:
        b.inputs['Emission Color'].default_value = c
        b.inputs['Emission Strength'].default_value = 0.45
    me.materials.append(m)
    ob = bpy.data.objects.new(card.name + '_patch', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = card
    ob.visible_shadow = False
    return ob


def aim(cpos):
    cpos = Vector(cpos)
    for ob in POSE_CARDS:
        to = cpos - ob.matrix_world.translation
        ob.rotation_euler = (0, 0, math.atan2(to.y, to.x) + math.pi / 2)


def aim_handler():
    def _h(scene, *a):
        if scene.camera:
            aim(scene.camera.matrix_world.translation)
    bpy.app.handlers.frame_change_post.append(_h)
