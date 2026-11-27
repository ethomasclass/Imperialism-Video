# The "beam in": a column of warm light rises off the floor, and the thing inside it builds up from the bottom while a
# bright line rides up its edge; then the light fades. Used for the four pitchers arriving in the pitch room (cards_hook:
# a person whose root has beam = [first frame, frames] materialises) and the rifles on the committee table (committee.py).
# The light is in the series' palette (cream into mustard), flat and transparent, so it reads as a poster effect, not a
# sci-fi glow. Everything is driven per frame by envelope() and set(); no keyframes, so it works under the frame handler.
import bpy, math

CORE = (1.0, 0.93, 0.78)          # cream #F2E6C6-ish in linear light, pushed bright
RIM = (1.0, 0.72, 0.22)           # mustard #DFB43A


def _math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def material(name, col=CORE, power=5.0, falloff=True, stripes=True):
    """transparent emission whose opacity is the node 'amt' times a soft column shape"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['UV'], sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]
    # across: soft sides, 1 - |2u-1|^2.5
    side = _math(nt, 'SUBTRACT', 1.0, _math(nt, 'POWER', _math(nt, 'ABSOLUTE', _math(nt, 'SUBTRACT', _math(nt, 'MULTIPLY', u, 2.0), 1.0)), 2.5), clamp=True)
    shape = side
    if falloff:                                       # up: strongest at the floor, gone at the top
        shape = _math(nt, 'MULTIPLY', shape, _math(nt, 'POWER', _math(nt, 'SUBTRACT', 1.0, v, clamp=True), 1.4))
    if stripes:                                       # a few flat vertical bands, poster-like
        band = _math(nt, 'ADD', 0.78, _math(nt, 'MULTIPLY', _math(nt, 'SINE', _math(nt, 'MULTIPLY', u, 2 * math.pi * 5)), 0.22))
        shape = _math(nt, 'MULTIPLY', shape, band)
    amt = nt.nodes.new('ShaderNodeValue')
    amt.name = 'amt'
    amt.outputs[0].default_value = 0.0
    alpha = _math(nt, 'MULTIPLY', shape, amt.outputs[0], clamp=True)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*col, 1.0)
    em.inputs['Strength'].default_value = power
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(alpha, mix.inputs['Fac'])
    nt.links.new(tr.outputs['BSDF'], mix.inputs[1])
    nt.links.new(em.outputs['Emission'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    if hasattr(m, 'blend_method'):
        m.blend_method = 'BLEND'
    if hasattr(m, 'shadow_method'):
        m.shadow_method = 'NONE'
    if hasattr(m, 'surface_render_method'):
        m.surface_render_method = 'BLENDED'
    m.use_backface_culling = False
    return m


def plane(name, mat):
    """a unit plane in x (centred) by z (0 to 1), facing -y, with UVs; scale it to size"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-0.5, 0, 0), (0.5, 0, 0), (0.5, 0, 1), (-0.5, 0, 1)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='uv')
    for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = co
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    if hasattr(ob, 'visible_shadow'):
        ob.visible_shadow = False
    return ob


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def envelope(u, pre=0.35, post=0.45):
    """(reveal 0..1, column light 0..1, edge line 0..1) at u = (frame - start) / frames"""
    reveal = smooth(u)
    if u < -pre:
        light = 0.0
    elif u < 0:
        light = smooth((u + pre) / pre)
    elif u <= 1:
        light = 1.0
    else:
        light = 1.0 - smooth((u - 1) / post)
    edge = 1.0 if 0.0 < u < 1.0 else (max(0.0, 1 - (u - 1) / 0.25) if u >= 1 else 0.0)
    return reveal, light, edge


class Beam:
    """a column, its rising edge line and a warm point light, placed and set each frame"""

    def __init__(self, name, light_w=60.0):
        self.col = plane(name + '_col', material(name + '_colm', CORE, 4.0))
        self.edge = plane(name + '_edge', material(name + '_edgem', RIM, 9.0, falloff=False, stripes=False))
        ld = bpy.data.lights.new(name + '_lt', 'POINT')
        ld.color, ld.shadow_soft_size = RIM, 0.3
        self.lt = bpy.data.objects.new(name + '_lt', ld)
        bpy.context.scene.collection.objects.link(self.lt)
        self.light_w = light_w

    @staticmethod
    def _amt(ob, v):
        ob.data.materials[0].node_tree.nodes['amt'].outputs[0].default_value = v

    def set(self, base, yaw, width, height, u, toward=None, visible=True, gain=1.0):
        """base: the floor point (Vector); yaw: the plane's z rotation (facing the camera); width, height: the thing
        inside; toward: an offset AWAY from the camera, so the column stands behind the thing (the edge line and the
        light sit in front of it)"""
        reveal, light, edge = envelope(u)
        on = visible and light > 0.001
        off = toward if toward is not None else 0 * base
        self.col.location = base + off
        self.col.rotation_euler = (0, 0, yaw)
        self.col.scale = (width * 1.5, 1, height * 1.35)
        self._amt(self.col, 0.62 * light * gain)
        self.col.hide_render = not on
        self.edge.location = base - off * 1.5 + type(base)((0, 0, height * reveal - height * 0.012))
        self.edge.rotation_euler = (0, 0, yaw)
        self.edge.scale = (width * 1.25, 1, height * 0.024)
        self._amt(self.edge, edge * min(1.0, gain * 2))
        self.edge.hide_render = not (visible and edge > 0.001)
        self.lt.location = base - off * 4 + type(base)((0, 0, height * 0.45))
        self.lt.data.energy = self.light_w * light * gain
        self.lt.hide_render = not on
        return reveal
