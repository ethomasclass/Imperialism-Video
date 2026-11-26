# The shared look for the reimagined series (see LOOK_BIBLE.md): faceted flat-colour materials with a per-face tint,
# bevelled blocks, three lighting rigs, haze, AgX, soft shadows. Blender 5.3. Exec this file, then build with its helpers.
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix

sc = bpy.context.scene
R = random.Random(7)

PAL = dict(cream='#E9DBB8', cream2='#F2E6C6', sky='#A7B9B6', sea='#6F9997', sea2='#4F7B7D', olive='#A3A45A', moss='#6C733C',
           dark_green='#3F4527', stone='#CFC4AB', stone2='#A79C86', slate='#666D74', slate2='#3F454C', koa='#8A5A35', walnut='#5A4130',
           room_green='#2A3A33', plum='#2B2630', white='#ECE4D0', brick='#8F3B2E', ink='#3A3934', orange='#D4732C', pink='#D98B8C',
           mustard='#DFB43A', skin='#8a6143', lace='#ebe4d3', hair='#36302c', gold='#dfb43a', flag_red='#b3282d', flag_blue='#1d3a6e')


def srgb(hexcol):
    h = hexcol.lstrip('#')
    col = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in col) + (1,)


_MATS = {}
POSTER = globals().get('POSTER', False)                    # set True before exec for the travel-poster look
POSTER_TONES = globals().get('POSTER_TONES', [(0.0, (0.36, 0.40, 0.55)), (0.10, (0.72, 0.74, 0.80)), (0.50, (1.0, 0.96, 0.86))])   # shadow (cool), half-tone, lit (warm)
GRAIN, GRAIN_SCALE, WEAR, WEAR_DIST = 0.035, 60.0, 0.35, 0.5   # set per scene before making materials


def mat(hexcol, rough=0.85, spec=0.2, facet=0.07, name=None):
    """flat colour, matte; each face is tinted a little differently (attribute 'tint', set by facet_tint())"""
    key = (hexcol, rough, spec, facet)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name or hexcol)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    rgb = nt.nodes.new('ShaderNodeRGB')
    rgb.outputs[0].default_value = srgb(hexcol)
    att = nt.nodes.new('ShaderNodeAttribute')
    att.attribute_name = 'tint'
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = 1 - facet
    mr.inputs['To Max'].default_value = 1 + facet
    nt.links.new(att.outputs['Fac'], mr.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMixRGB')
    mul.blend_type, mul.inputs['Fac'].default_value = 'MULTIPLY', 1.0
    nt.links.new(rgb.outputs[0], mul.inputs['Color1'])
    nt.links.new(mr.outputs['Result'], mul.inputs['Color2'])
    # a fine grain (stone pitting, weave, wood) at a scale you only see up close
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = GRAIN_SCALE
    nz.inputs['Detail'].default_value = 3.0
    nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
    gm = nt.nodes.new('ShaderNodeMapRange')
    gm.inputs['To Min'].default_value, gm.inputs['To Max'].default_value = 1 - GRAIN, 1 + GRAIN
    nt.links.new(nz.outputs['Fac'], gm.inputs['Value'])
    mul2 = nt.nodes.new('ShaderNodeMixRGB')
    mul2.blend_type, mul2.inputs['Fac'].default_value = 'MULTIPLY', 1.0
    nt.links.new(mul.outputs['Color'], mul2.inputs['Color1'])
    nt.links.new(gm.outputs['Result'], mul2.inputs['Color2'])
    # wear: crevices and the foot of every wall go darker (ambient occlusion in the shader)
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value = WEAR_DIST
    ao.samples = 8
    am = nt.nodes.new('ShaderNodeMapRange')
    am.inputs['To Min'].default_value, am.inputs['To Max'].default_value = 1 - WEAR, 1.0
    nt.links.new(ao.outputs['AO'], am.inputs['Value'])
    mul3 = nt.nodes.new('ShaderNodeMixRGB')
    mul3.blend_type, mul3.inputs['Fac'].default_value = 'MULTIPLY', 1.0
    nt.links.new(mul2.outputs['Color'], mul3.inputs['Color1'])
    nt.links.new(am.outputs['Result'], mul3.inputs['Color2'])
    nt.links.new(mul3.outputs['Color'], b.inputs['Base Color'])
    if POSTER:                                               # screen-print shading: the light falls into three flat tones with hard edges
        d = nt.nodes.new('ShaderNodeBsdfDiffuse')
        d.inputs['Color'].default_value = (1, 1, 1, 1)
        s2 = nt.nodes.new('ShaderNodeShaderToRGB')
        nt.links.new(d.outputs['BSDF'], s2.inputs['Shader'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.interpolation = 'CONSTANT'
        els = ramp.color_ramp.elements
        while len(els) < len(POSTER_TONES):
            els.new(0.5)
        for e, (pos, col) in zip(els, POSTER_TONES):
            e.position, e.color = pos, tuple(col) + (1,)
        nt.links.new(s2.outputs['Color'], ramp.inputs['Fac'])
        pm = nt.nodes.new('ShaderNodeMixRGB')
        pm.blend_type, pm.inputs['Fac'].default_value = 'MULTIPLY', 1.0
        nt.links.new(mul3.outputs['Color'], pm.inputs['Color1'])
        nt.links.new(ramp.outputs['Color'], pm.inputs['Color2'])
        em = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(pm.outputs['Color'], em.inputs['Color'])
        out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
        nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    _MATS[key] = m
    return m


def glass(hexcol='#c8d6d6', alpha=0.18):
    """window glass: a faint tinted sheet that lets the sun through"""
    m = bpy.data.materials.new('glass')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(hexcol)
    b.inputs['Roughness'].default_value = 0.1
    b.inputs['Specular IOR Level'].default_value = 0.9
    b.inputs['Alpha'].default_value = alpha
    m.surface_render_method = 'BLENDED'
    return m


def emit(hexcol, strength=1.0):
    """an unlit painted layer (sky, sea, distant hills seen through a window)"""
    m = bpy.data.materials.new('emit_' + hexcol)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = srgb(hexcol)
    e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs['Emission'], out.inputs['Surface'])
    return m


def card_figure(png, foot, height, face_at, name='card', unlit=0.45, frames=None):
    """a 2D cut-out standing in the 3D set: a plane with the keyed sprite, turned to face `face_at` (the camera),
       lit by the scene with `unlit` of its own colour mixed in so it never goes black, casting a dithered shadow.
       frames: optional list of pngs; the plane keys through them one per scene frame (a walk cycle)"""
    img = bpy.data.images.load(png, check_existing=True)
    w, h = img.size
    width = height * w / h
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-width / 2, 0, 0), (width / 2, 0, 0), (width / 2, 0, height), (-width / 2, 0, height)], [], [(0, 1, 2, 3)])
    me.update()
    uv = me.uv_layers.new(name='uv')
    for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = co
    ob = bpy.data.objects.new(name, me)
    link(ob)
    ob.location = foot
    d = Vector(face_at) - Vector(foot)
    ob.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2)   # the plane's -y side faces the camera
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    t.interpolation = 'Cubic'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = 0.9
    b.inputs['Specular IOR Level'].default_value = 0.0
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(t.outputs['Color'], em.inputs['Color'])
    em.inputs['Strength'].default_value = unlit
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
    m.surface_render_method = 'DITHERED'                    # hashed alpha: the shadow has the figure's outline
    m.use_backface_culling = False
    ob.data.materials.append(m)
    ob['tex'] = t.name
    ob['mat'] = m.name
    return ob


def card_set_image(ob, png):
    """swap the card's sprite (for a walk cycle or an angle change), keeping its height"""
    m = bpy.data.materials[ob['mat']]
    t = m.node_tree.nodes[ob['tex']]
    img = bpy.data.images.get(os.path.basename(png)) or bpy.data.images.load(png)
    t.image = img
    w, h = img.size
    height = max(v.co.z for v in ob.data.vertices)
    width = height * w / h
    for v, (x, z) in zip(ob.data.vertices, ((-width / 2, 0), (width / 2, 0), (width / 2, height), (-width / 2, height))):
        v.co = (x, 0, z)


def card_face(ob, at):
    d = Vector(at) - ob.location
    ob.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2)


def import_figure(glb, loc, yaw=0.0, name='figure'):
    """a static figure GLB (from build_queen_c.py), its materials remade in the scene's look"""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name + '_root', None)
    link(root)
    root.location = loc
    root.rotation_euler = (0, 0, yaw)
    for o in new:
        if o.parent is None or o.parent not in new:
            o.parent = root
        if o.type == 'MESH':
            for slot in o.material_slots:
                m = slot.material
                b = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
                col = tuple(b.inputs['Base Color'].default_value)[:3] if b else (0.5, 0.5, 0.5)
                hexcol = '#%02x%02x%02x' % tuple(max(0, min(255, int(round(255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055))))) for c in col)
                slot.material = mat(hexcol, facet=0.04)
            facet_tint(o)
            for p in o.data.polygons:
                p.use_smooth = False
    return root


def add_texture(m, kind, strength=1.0, scale=1.0):
    """a surface pattern multiplied into a material's colour, with a little relief: 'wood' (grain along x), 'wood_z'
       (upright grain), 'plaster' (mottling), 'weave' (cloth), 'stripes' (wallpaper)"""
    if m is None or not m.use_nodes or m.get('tex_' + kind):
        return
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None or not b.inputs['Base Color'].is_linked:
        return
    src = b.inputs['Base Color'].links[0].from_socket
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
    if kind in ('wood', 'wood_y', 'wood_z'):
        long_axis = {'wood': 0, 'wood_y': 1, 'wood_z': 2}[kind]
        sc_ = [26 * scale] * 3
        sc_[long_axis] = 1.6 * scale
        mp.inputs['Scale'].default_value = sc_
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = 6.0
        n.inputs['Detail'].default_value = 6.0
        n.inputs['Roughness'].default_value = 0.65
        nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
        val, lo, hi, bump = n.outputs['Fac'], 1 - 0.42 * strength, 1 + 0.12 * strength, 0.25
    elif kind == 'plaster':
        mp.inputs['Scale'].default_value = (1.3 * scale,) * 3
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = 2.2
        n.inputs['Detail'].default_value = 9.0
        n.inputs['Roughness'].default_value = 0.7
        nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
        val, lo, hi, bump = n.outputs['Fac'], 1 - 0.16 * strength, 1 + 0.07 * strength, 0.12
    elif kind == 'weave':
        waves = []
        for d in ('X', 'Y', 'Z'):
            wv = nt.nodes.new('ShaderNodeTexWave')
            wv.wave_type, wv.bands_direction, wv.wave_profile = 'BANDS', d, 'SIN'
            wv.inputs['Scale'].default_value = 55.0 * scale
            wv.inputs['Distortion'].default_value = 0.6
            nt.links.new(mp.outputs['Vector'], wv.inputs['Vector'])
            waves.append(wv.outputs['Fac'])
        m1 = nt.nodes.new('ShaderNodeMath')
        m1.operation = 'MULTIPLY'
        nt.links.new(waves[0], m1.inputs[0])
        nt.links.new(waves[1], m1.inputs[1])
        m2 = nt.nodes.new('ShaderNodeMath')
        m2.operation = 'MAXIMUM'
        nt.links.new(m1.outputs[0], m2.inputs[0])
        nt.links.new(waves[2], m2.inputs[1])
        val, lo, hi, bump = m2.outputs[0], 1 - 0.30 * strength, 1.0, 0.3
    else:                                                    # stripes: a vertical wallpaper stripe
        wv = nt.nodes.new('ShaderNodeTexWave')
        wv.wave_type, wv.bands_direction, wv.wave_profile = 'BANDS', 'DIAGONAL', 'SIN'
        mp.inputs['Scale'].default_value = (1.0, 1.0, 0.0)
        wv.inputs['Scale'].default_value = 3.4 * scale
        nt.links.new(mp.outputs['Vector'], wv.inputs['Vector'])
        cr = nt.nodes.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = 0.45, 0.55
        nt.links.new(wv.outputs['Fac'], cr.inputs['Fac'])
        val, lo, hi, bump = cr.outputs['Color'], 1 - 0.09 * strength, 1.0, 0.0
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = lo, hi
    nt.links.new(val, mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMixRGB')
    mx.blend_type, mx.inputs['Fac'].default_value = 'MULTIPLY', 1.0
    nt.links.new(src, mx.inputs['Color1'])
    nt.links.new(mr.outputs['Result'], mx.inputs['Color2'])
    nt.links.new(mx.outputs['Color'], b.inputs['Base Color'])
    if bump and not b.inputs['Normal'].is_linked:
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump * strength
        bp.inputs['Distance'].default_value = 0.01
        nt.links.new(val, bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    m['tex_' + kind] = True


def picture(name, image_path, centre, width, facing=(0, -1), frame_hex='#b08a3a', mount_hex='#e9dfc4', frame_w=0.05, mount_w=0.05, tint=(1.0, 0.93, 0.80)):
    """a framed picture on a wall: a real image (a public-domain photograph or print) behind a mount, in a moulded frame.
       centre is the picture's centre on the wall face; facing is the horizontal direction the picture looks toward"""
    img = bpy.data.images.load(image_path, check_existing=True)
    iw, ih = img.size
    height = width * ih / iw
    f = Vector((facing[0], facing[1], 0)).normalized()
    side = Vector((-f.y, f.x, 0))                             # along the wall
    c = Vector(centre)

    def quad(nm, w, h, depth, material):
        hw, hh = w / 2, h / 2
        vs = [c + side * sx * hw + Vector((0, 0, sz * hh)) + f * depth for sx, sz in ((1, -1), (-1, -1), (-1, 1), (1, 1))]
        ob = mesh_from(nm, [tuple(v) for v in vs], [(0, 1, 2, 3)], material)
        return ob
    fw, fh = width + 2 * (mount_w + frame_w), height + 2 * (mount_w + frame_w)
    fm = mat(frame_hex, rough=0.4, spec=0.7, facet=0.03)
    # the frame: four mitred bars standing proud of the wall
    for nm, (sx0, sx1, sz0, sz1) in {'t': (-1, 1, 1 - 2 * frame_w / fh, 1), 'b': (-1, 1, -1, -1 + 2 * frame_w / fh),
                                      'l': (-1, -1 + 2 * frame_w / fw, -1, 1), 'r': (1 - 2 * frame_w / fw, 1, -1, 1)}.items():
        p0 = c + side * sx0 * fw / 2 + Vector((0, 0, sz0 * fh / 2))
        p1 = c + side * sx1 * fw / 2 + Vector((0, 0, sz1 * fh / 2)) + f * 0.035
        lo = Vector((min(p0.x, p1.x), min(p0.y, p1.y), min(p0.z, p1.z)))
        hi = Vector((max(p0.x, p1.x), max(p0.y, p1.y), max(p0.z, p1.z)))
        box(f'{name}_frame_{nm}', lo.x, lo.y, lo.z, hi.x, hi.y, hi.z, fm, bevel=0.008)
    quad(name + '_mount', width + 2 * mount_w, height + 2 * mount_w, 0.008, mat(mount_hex, facet=0.02))
    m = bpy.data.materials.new(name + '_img')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    mx = nt.nodes.new('ShaderNodeMixRGB')
    mx.blend_type, mx.inputs['Fac'].default_value = 'MULTIPLY', 1.0
    mx.inputs['Color2'].default_value = tuple(tint) + (1,)
    nt.links.new(t.outputs['Color'], mx.inputs['Color1'])
    nt.links.new(mx.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.6
    b.inputs['Specular IOR Level'].default_value = 0.2
    ob = quad(name + '_picture', width, height, 0.012, m)
    uv = ob.data.uv_layers.new(name='uv')
    for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = co
    return ob


def facet_tint(ob, seed=None):
    """a random tint per face, so flat planes read as paper facets even where the light is even"""
    me = ob.data
    if me.attributes.get('tint') is None:
        me.attributes.new('tint', 'FLOAT', 'FACE')
    rr = random.Random(seed if seed is not None else hash(ob.name) & 0xffff)
    vals = [rr.random() for _ in me.polygons]
    me.attributes['tint'].data.foreach_set('value', vals)


def finish_mesh(ob, flat=True, bevel=0.0, seed=None):
    for p in ob.data.polygons:
        p.use_smooth = not flat
    if bevel:
        md = ob.modifiers.new('bevel', 'BEVEL')
        md.width, md.segments, md.limit_method = bevel, 1, 'ANGLE'
        md.angle_limit = math.radians(50)
    facet_tint(ob, seed)
    return ob


def link(ob):
    sc.collection.objects.link(ob)
    return ob


def mesh_from(name, verts, faces, m, flat=True, bevel=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    link(ob)
    ob.data.materials.append(m)
    return finish_mesh(ob, flat, bevel)


def box(name, x0, y0, z0, x1, y1, z1, m, bevel=0.012):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh_from(name, v, f, m, bevel=bevel)


def loft(name, rings, m, cap_bottom=True, cap_top=True, bevel=0.0):
    """rings: list of lists of 3D points, same count each; faceted skin between them"""
    n = len(rings[0])
    verts = [p for r in rings for p in r]
    faces = []
    for k in range(len(rings) - 1):
        for i in range(n):
            a, b_ = k * n + i, k * n + (i + 1) % n
            faces.append((a, b_, b_ + n, a + n))
    if cap_bottom:
        faces.append(tuple(range(n))[::-1])
    if cap_top:
        faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    return mesh_from(name, verts, faces, m, bevel=bevel)


def ring(cx, cy, z, r, n=8, rot=0.0, sx=1.0, sy=1.0):
    return [(cx + math.cos(rot + 2 * math.pi * i / n) * r * sx, cy + math.sin(rot + 2 * math.pi * i / n) * r * sy, z) for i in range(n)]


def cyl(name, p0, p1, r, m, n=8, r1=None, bevel=0.0):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    q = d.to_track_quat('Z', 'Y')
    rings = []
    for z, rr in ((0.0, r), (d.length, r if r1 is None else r1)):
        rings.append([tuple(p0 + q @ Vector((math.cos(2 * math.pi * i / n) * rr, math.sin(2 * math.pi * i / n) * rr, z))) for i in range(n)])
    return loft(name, rings, m, bevel=bevel)


def rock(name, c, r, m, seed=0, n=1, squash=(1, 1, 0.7)):
    """a faceted lump: an icosphere with jittered vertices"""
    rr = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * squash[0], v.co.y * squash[1], v.co.z * squash[2])) * r * (1 + rr.uniform(-0.18, 0.18))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    link(ob)
    ob.location = c
    ob.data.materials.append(m)
    return finish_mesh(ob, seed=seed)


def plane_grid(name, x0, y0, x1, y1, nx, ny, m, height=lambda x, y: 0.0, jitter=0.0, seed=0):
    rr = random.Random(seed)
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx + (rr.uniform(-jitter, jitter) if 0 < i < nx else 0)
            y = y0 + (y1 - y0) * j / ny + (rr.uniform(-jitter, jitter) if 0 < j < ny else 0)
            verts.append((x, y, height(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            if (i + j) % 2:
                faces += [(a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1)]
            else:
                faces += [(a, a + 1, a + nx + 1), (a + 1, a + nx + 2, a + nx + 1)]
    return mesh_from(name, verts, faces, m)


def palm(name, base, h, m_trunk, m_leaf, seed=0, lean=(0.0, 0.0), fronds=9, span=2.6):
    rr = random.Random(seed)
    bx, by, bz = base
    top = Vector((bx + lean[0], by + lean[1], bz + h))
    segs = 6
    rings = []
    for k in range(segs + 1):
        t = k / segs
        p = Vector(base) * (1 - t) + top * t
        p.x += math.sin(t * 3.0) * 0.08 * lean[0] if lean[0] else 0
        rings.append(ring(p.x, p.y, p.z, 0.16 * (1 - 0.45 * t) + 0.02, n=6, rot=t * 0.4))
    loft(name + '_trunk', rings, m_trunk)
    for k in range(fronds):
        a = 2 * math.pi * k / fronds + rr.uniform(-0.2, 0.2)
        L = span * rr.uniform(0.8, 1.1)
        droop = rr.uniform(0.9, 1.5)
        pts = []
        for s in (0.0, 0.3, 0.65, 1.0):
            w = 0.34 * math.sin(math.pi * min(1.0, s + 0.12)) + 0.02
            x = top.x + math.cos(a) * L * s
            y = top.y + math.sin(a) * L * s
            z = top.z + 0.25 * math.sin(math.pi * s * 0.9) - droop * s * s
            pts.append((Vector((x, y, z)), w))
        verts, faces = [], []
        for i, (p, w) in enumerate(pts):
            side = Vector((-math.sin(a), math.cos(a), 0)) * w
            verts += [tuple(p + side), tuple(p - side), tuple(p + Vector((0, 0, -0.06)) * (1 if 0 < i < 3 else 0.2))]
        for i in range(3):
            o = i * 3
            faces += [(o, o + 1, o + 4, o + 3), (o, o + 3, o + 5, o + 2), (o + 1, o + 2, o + 5, o + 4)]
        mesh_from(f'{name}_frond{k}', verts, faces, m_leaf)


def cloud(name, c, size, m, seed=0, n=5):
    rr = random.Random(seed)
    for k in range(n):
        off = Vector((rr.uniform(-1, 1) * size * 0.8, rr.uniform(-0.3, 0.3) * size, rr.uniform(-0.05, 0.3) * size))
        rock(f'{name}_{k}', Vector(c) + off, size * rr.uniform(0.45, 0.7), m, seed=seed * 10 + k, n=1, squash=(1.3, 1.0, 0.72))


# ---------------------------------------------------------------- lighting rigs
def world(sky_hex, strength=0.6, horizon_hex=None):
    w = sc.world or bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    if horizon_hex:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(mp.outputs['Vector'], sep.inputs['Vector'])
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -0.05, 0.45
        nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
        mix = nt.nodes.new('ShaderNodeMixRGB')
        mix.inputs['Color1'].default_value = srgb(horizon_hex)
        mix.inputs['Color2'].default_value = srgb(sky_hex)
        nt.links.new(mr.outputs['Result'], mix.inputs['Fac'])
        nt.links.new(mix.outputs['Color'], bg.inputs['Color'])
    else:
        bg.inputs['Color'].default_value = srgb(sky_hex)
    bg.inputs['Strength'].default_value = strength
    return w


def sun(direction, energy=4.0, color=(1.0, 0.95, 0.85), angle=2.0, name='sun'):
    lt = bpy.data.lights.new(name, 'SUN')
    lt.energy, lt.color, lt.angle = energy, color, math.radians(angle)
    ob = bpy.data.objects.new(name, lt)
    link(ob)
    ob.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()
    return ob


def area(loc, aim, size, energy, color=(1, 1, 1), name='area'):
    lt = bpy.data.lights.new(name, 'AREA')
    lt.energy, lt.size, lt.color = energy, size, color
    ob = bpy.data.objects.new(name, lt)
    link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def rig_golden():
    world('#3f6b94', 0.5, horizon_hex='#f0cf9c')
    sun((-0.60, 0.55, -0.32), energy=6.0, color=(1.0, 0.72, 0.48), angle=1.5)
    area((0, -60, 40), (0, 0, 5), 80, 500, color=(0.72, 0.78, 0.95), name='skyfill')


def rig_noon():
    world('#a7b9b6', 0.8, horizon_hex='#e9dbb8')
    sun((0.3, 0.4, -0.85), energy=4.5, color=(1.0, 0.97, 0.9), angle=1.0)


def rig_interior(window_center, window_normal_in, sun_dir, size=(1.6, 2.2), sun_energy=5.0, sky_energy=250):
    """the window as the key: a sun through it, and a soft cool panel in the opening"""
    world('#9fb0b8', 0.25)
    sun(sun_dir, energy=sun_energy, color=(1.0, 0.9, 0.72), angle=1.2)
    c = Vector(window_center)
    nrm = Vector(window_normal_in).normalized()
    lt = bpy.data.lights.new('window', 'AREA')
    lt.shape, lt.size, lt.size_y, lt.energy, lt.color = 'RECTANGLE', size[0], size[1], sky_energy, (0.80, 0.90, 1.0)
    ob = bpy.data.objects.new('window', lt)
    link(ob)
    ob.location = c - nrm * 0.1
    ob.rotation_euler = nrm.to_track_quat('-Z', 'Y').to_euler()
    return ob


def haze(density=0.02, color='#c9c2b0', anisotropy=0.3):
    import os
    if os.environ.get('NOHAZE'):
        return
    size = globals().get('HAZE_SIZE', (400, 400, 150))      # a box of thin fog around the set
    m = bpy.data.materials.new('haze')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Density'].default_value = density
    vol.inputs['Color'].default_value = srgb(color)
    vol.inputs['Anisotropy'].default_value = anisotropy
    nt.links.new(vol.outputs['Volume'], out.inputs['Volume'])
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, size[2] / 2 - 1))
    ob = bpy.context.active_object
    ob.name = 'haze'
    ob.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    ob.data.materials.append(m)
    ob.visible_shadow = False
    ob.display_type = 'WIRE'


def camera(pos, at, lens=35, fstop=None, focus=None):
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    link(cam)
    sc.camera = cam
    cam.data.lens = lens
    cam.location = pos
    cam.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    if fstop:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = fstop
        cam.data.dof.focus_distance = (Vector(focus or at) - Vector(pos)).length
    return cam


def render_settings(scale=67, samples=48):
    sc.render.engine = 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = samples
    for attr, val in (('use_raytracing', True), ('ray_tracing_method', 'SCREEN'), ('use_fast_gi', True), ('fast_gi_method', 'GLOBAL_ILLUMINATION'),
                      ('horizon_resolution', '1'), ('shadow_ray_count', 2), ('shadow_step_count', 6), ('use_shadow_jitter_viewport', True)):
        try:
            setattr(sc.eevee, attr, val)
        except Exception as e:
            print('eevee setting skipped', attr, e)
    try:
        sc.eevee.ray_tracing_options.resolution_scale = '1'
        sc.eevee.ray_tracing_options.trace_max_roughness = 1.0
    except Exception as e:
        print('raytrace options skipped', e)
    sc.eevee.use_shadows = True
    sc.eevee.use_volumetric_shadows = True                  # fine with a haze *box*; a world volume would swallow the sun
    sc.eevee.volumetric_tile_size = '4'
    sc.eevee.volumetric_end = 120.0
    sc.eevee.volumetric_samples = 96
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.resolution_percentage = scale
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.film_transparent = False


def film(grain=0.035, vignette=0.35):
    """a paper grain and a soft vignette in the compositor, so every frame sits on the same stock"""
    try:
        ng = bpy.data.node_groups.new('film', 'CompositorNodeTree')
        ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        nt = ng
        out = nt.nodes.new('NodeGroupOutput')
        rl = nt.nodes.new('CompositorNodeRLayers')
        tn = nt.nodes.new('ShaderNodeTexNoise')
        tn.inputs['Scale'].default_value = 900.0
        tn.inputs['Detail'].default_value = 0.0
        gm = nt.nodes.new('ShaderNodeMix')
        gm.data_type, gm.blend_type = 'RGBA', 'SOFT_LIGHT'
        gm.inputs['Factor'].default_value = grain
        nt.links.new(rl.outputs['Image'], gm.inputs[6])
        nt.links.new(tn.outputs['Color'], gm.inputs[7])
        el = nt.nodes.new('CompositorNodeEllipseMask')
        el.width, el.height = 1.25, 1.1
        bl = nt.nodes.new('CompositorNodeBlur')
        for k, v in (('filter_type', 'FAST_GAUSS'), ('size_x', 420), ('size_y', 420), ('use_relative', False)):
            try:
                setattr(bl, k, v)
            except Exception:
                pass
        nt.links.new(el.outputs['Mask'], bl.inputs['Image'])
        vm = nt.nodes.new('ShaderNodeMapRange')
        vm.inputs['To Min'].default_value, vm.inputs['To Max'].default_value = 1 - vignette, 1.0
        nt.links.new(bl.outputs['Image'], vm.inputs['Value'])
        vmix = nt.nodes.new('ShaderNodeMix')
        vmix.data_type, vmix.blend_type = 'RGBA', 'MULTIPLY'
        vmix.inputs['Factor'].default_value = 1.0
        nt.links.new(gm.outputs[2], vmix.inputs[6])
        nt.links.new(vm.outputs['Result'], vmix.inputs[7])
        nt.links.new(gm.outputs[2], out.inputs[0])              # grain only: the vignette's blur has no size in Blender 5 yet
        sc.compositing_node_group = ng
        print('FILM: grain and vignette on', flush=True)
    except Exception as e:
        print('FILM skipped:', e, flush=True)
        try:
            sc.compositing_node_group = None
        except Exception:
            pass


def shoot(path):
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('RENDERED', path, flush=True)


def clear():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for t in list(bpy.data.textures):
        bpy.data.textures.remove(t)
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)
    _MATS.clear()
