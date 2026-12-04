# Ep 3 ch 15 opener (Dec 3, 2026): Balangiga, Dec 2018, evening. Exec'd by balangiga.py (CH15=1, ERA=2018, CAM=ch15,
# LOOK=evening) at the ch 10 point (just before the camera keys), in its namespace.
# The "after" of the cold open's 2018 homecoming: the same covered court, the crowd gone, rows of empty monobloc chairs,
# the three returned bells hanging still in matching hardwood frames under the court roof (the smallest, the one rung,
# in the cold open's frame in the middle), the rebuilt church facade beyond catching the last low sun. One woman lingers,
# reaching out to touch the oldest bell (FACTS B5: residents tried to touch the bells). A tricycle passes on the road.
# Staging note: in Dec 2018 the bells were displayed in the church compound, not rehung in the tower (B5): they stay
# under the court roof here, the tower beyond stands empty.
#   CH15=1 ERA=2018 CAM=ch15 LOOK=evening CARDS=1 LOOK_V2=all blender -b --python render/utf8.py --python ep3/blender/look_v2.py
#     --python render/cards_hook.py --python ep3/blender/balangiga.py -- <out> 50 move
# 7.0 s = 168 frames (0.3 s head before the 6.4 s slate, the rest tail). No swing (the bells are still).
R15 = random.Random(1512)
GAP15 = float(os.environ.get('CH15_GAP', '2.4'))               # frame spacing across the aisle (y)
YAW15 = float(os.environ.get('CH15_YAW', '90'))                # display: every frame turned to face the aisle (beam along y)


def rotz_about(ob, c, deg):
    """turn an object (built in world coordinates) about the vertical through c"""
    M = Matrix.Translation(Vector((c[0], c[1], 0))) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Translation(Vector((-c[0], -c[1], 0)))
    ob.matrix_world = M @ ob.matrix_world


# the cold open's frame (one bell, rung from the side) turned to face the aisle like the other two: after the ceremony the
# three stand in a row for people to see (the lever now points away from the lens, its rope hangs behind)
rotz_about(bpy.data.objects['bell_frame'], (FRX, FRY), YAW15)
HEAD['S'].rotation_euler.z = math.radians(YAW15)


# ---- the other two bells, each in a frame matching the cold open's (two posts, feet, braces, the crossbeam)
def frame15(name, x0, y0):
    fr = MB()
    for s_ in (-1, 1):
        x = x0 + s_ * 0.85
        fr.box(x - 0.09, y0 - 0.09, 0.12, x + 0.09, y0 + 0.09, FRZ + 0.25, HARDWOOD)
        fr.box(x - 0.11, y0 - 0.6, 0.12, x + 0.11, y0 + 0.6, 0.3, HARDWOOD)
        for t in (-1, 1):
            fr.cyl((x, y0 + t * 0.55, 0.3), (x, y0 + t * 0.07, 0.95), 0.05, 0.05, HARDWOOD, n=4)
    fr.box(x0 - 1.0, y0 - 0.11, FRZ + 0.15, x0 + 1.0, y0 + 0.11, FRZ + 0.38, HARDWOOD)
    fr.build(name)


BELLS15 = {}
for key, dy in (('b1853', GAP15), ('b1889', -GAP15)):          # the oldest (largest) frame left, 1889 right, 1895 centre
    frame15(f'frame15_{key}', FRX, FRY + dy)
    rotz_about(bpy.data.objects[f'frame15_{key}'], (FRX, FRY + dy), YAW15)
    hs_, info_ = headstock(f'head15_{key}', (FRX, FRY + dy, FRZ), YAW15, 1.6, key, lever=False, wood_col=HARDWOOD)
    BELLS15[key] = (hs_, info_)
    # a still clapper with the faintest settle (nobody has rung it): no keys, at rest

# ---- the hero's rope: let go, hanging slack from the lever, its tail looped on the floor by the near post
_tip = hs_matrix(HEAD['S'], 0.0) @ Vector((1.6 * 0.36, -BEAM_W / 2 - 0.4, 0.0))
_foot = hs_matrix(HEAD['S'], 0.0) @ Vector((0.7, -1.25, 0.0))
_foot.z = 0.16
soft_rope('rope15', lambda f: (_tip, _foot), ROPE18_R if 'ROPE18_R' in globals() else 0.022, ROPE, n=9, sag=0.05,
          sway=lambda f: Vector((0.012 * math.sin(2 * math.pi * f / FPS / 4.3), 0.008 * math.sin(2 * math.pi * f / FPS / 6.1 + 1.0), 0)),
          length=(_tip - _foot).length * 1.07, hz=0.9, zeta=0.25)
for k in range(3):                                             # the coiled tail on the concrete
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17 - 0.025 * k, minor_radius=0.021, major_segments=20, minor_segments=6,
                                     location=(_foot.x + 0.1 + 0.015 * k, _foot.y - 0.12 - 0.01 * k, 0.142 + 0.03 * k))
    co_ = bpy.context.active_object
    co_.name = f'rope15_coil{k}'
    co_.rotation_euler = (math.radians(4 * (k - 1)), math.radians(3 * k), R15.uniform(0, 6.28))
    co_.data.materials.append(mat(ROPE))

# ---- the afternoon's leftovers: a few chairs pulled out of the rows and askew near the bells, one stack, programs and a
#      water bottle on the floor
CH15C = MB()


def chair15(x, y, yaw, col, z=0.12):
    Rm = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    T = lambda px, py, pz: tuple(Vector((x, y, z)) + Rm @ Vector((px, py, pz)))
    CH15C.obox(T(0, 0, 0.44), (0.22, 0.21, 0.025), yaw, col)
    CH15C.obox(T(0, 0.2, 0.68), (0.21, 0.025, 0.22), yaw, col, rx=-8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            CH15C.cyl(T(sx * 0.2, sy * 0.19, 0.0), T(sx * 0.18, sy * 0.17, 0.43), 0.025, 0.02, col, n=4)


for x, y, yaw, col in ((-3.75, 1.55, 58.0, '#2f4f9a'), (-4.05, -1.75, 128.0, '#b43a33'), (-3.35, 4.25, 20.0, '#3a5aa8'),
                       (-3.7, -4.35, 160.0, '#a8322e')):
    chair15(x, y, yaw, col)
for k in range(5):                                             # a stack by the right-hand frame
    chair15(-3.2, -5.6, 92.0 + R15.uniform(-3, 3), '#2f4f9a' if k % 2 else '#3a5aa8', z=0.12 + 0.075 * k)
CH15C.build('chairs15')
LIT = MB()
for k in range(9):                                             # folded paper programs, dropped
    x, y = R15.uniform(-9.5, -3.2), R15.choice((-1, 1)) * R15.uniform(0.95, 4.6)
    LIT.obox((x, y, 0.123), (0.1, 0.075, 0.002), R15.uniform(0, 180), R15.choice(('#efece4', '#e8e4d8', '#f2eee6')))
LIT.cyl((-4.6, -0.55, 0.16), (-4.45, -0.7, 0.16), 0.033, 0.033, '#b9d3dc', n=8)                    # a water bottle on its side
LIT.cyl((-4.45, -0.7, 0.16), (-4.41, -0.74, 0.16), 0.014, 0.014, '#2f5fa8', n=6)
LIT.build('litter15')

# ---- r2: the court's lamps on at dusk: enamel dome pendants on cords from the trusses' lower chords, warm bulbs. Three
#      hang low over the bells (in frame at the top, each a warm spot pool on its bell; the middle one strongest so the
#      smallest bell, in the roof's shade against the dark church door, reads as well as the sunlit two); four more over
#      the chair blocks (seen high in the wide start).
def arcz15(y):
    return 6.5 + 3.4 * math.sin(math.pi * (y + 12.0) / 24.0)


def emis_mat(name, col, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col
    b.inputs['Emission Color'].default_value = col
    b.inputs['Emission Strength'].default_value = strength
    return m


BULB15 = emis_mat('bulb15', (1.0, 0.72, 0.42, 1.0), float(os.environ.get('BULB_E', '40')))
DOME15 = mat('#3f5a4c')                                        # green enamel shade (outside), white enamel inside
DOMEIN = mat('#e8e2d2')
LAMPS15 = []


def pendant(name, x, y, z, energy, spot=62.0):
    zt = arcz15(y) - 0.6
    mb = MB()
    mb.cyl((x, y, zt), (x, y, z + 0.16), 0.006, 0.006, '#1e1c1a', n=4, caps=False)            # the cord
    mb.cyl((x, y, z + 0.16), (x, y, z + 0.1), 0.03, 0.03, '#2a2724', n=8)                     # the socket
    n_ = 16
    top = [(x + 0.05 * math.cos(6.283 * k / n_), y + 0.05 * math.sin(6.283 * k / n_), z + 0.11) for k in range(n_)]
    rim = [(x + 0.24 * math.cos(6.283 * k / n_), y + 0.24 * math.sin(6.283 * k / n_), z - 0.02) for k in range(n_)]
    mb.poly(top + rim, [(k, (k + 1) % n_, n_ + (k + 1) % n_, n_ + k) for k in range(n_)], DOME15)
    mb.poly([(x + 0.048 * math.cos(6.283 * k / n_), y + 0.048 * math.sin(6.283 * k / n_), z + 0.105) for k in range(n_)] +
            [(x + 0.235 * math.cos(6.283 * k / n_), y + 0.235 * math.sin(6.283 * k / n_), z - 0.015) for k in range(n_)],
            [(n_ + k, n_ + (k + 1) % n_, (k + 1) % n_, k) for k in range(n_)], DOMEIN)
    mb.build(name)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, segments=12, ring_count=8, location=(x, y, z + 0.03))
    bu = bpy.context.active_object
    bu.name = name + '_bulb'
    bu.data.materials.append(BULB15)
    ld = bpy.data.lights.new(name + '_l', 'SPOT')
    ld.energy, ld.color = energy, (1.0, 0.74, 0.47)
    ld.spot_size, ld.spot_blend, ld.shadow_soft_size = math.radians(spot), 0.7, 0.06
    ld.use_contact_shadow, ld.contact_shadow_distance, ld.contact_shadow_thickness = True, 0.25, 0.15
    lo = bpy.data.objects.new(name + '_l', ld)
    sc.collection.objects.link(lo)
    lo.location = (x, y, z - 0.03)
    lo.rotation_euler = (0, 0, 0)                              # spot faces -Z: down
    LAMPS15.append(lo)
    return lo


PEND_Z = float(os.environ.get('PEND_Z', '3.95'))
_PE = float(os.environ.get('PEND_W', '260'))
for k, dy in enumerate((GAP15, 0.0, -GAP15)):
    pendant(f'pend15_{k}', FRX - 0.35, FRY + dy, PEND_Z, _PE * (1.45 if dy == 0 else 1.0))
for x in (-11.0, -6.0):
    for y in (-4.2, 4.2):
        pendant(f'pendc15_{x}_{y}', x, y, 6.0, _PE * 1.4, spot=95.0)

# ---- the day lights re-tuned for the low sun
if 'bell_rim' in bpy.data.objects:                             # the warm rim off the sunlit court: weaker, warmer
    bpy.data.objects['bell_rim'].data.energy = 8
    bpy.data.objects['bell_rim'].data.color = (1.0, 0.78, 0.55)
if 'court_bounce' in bpy.data.objects:
    bpy.data.objects['court_bounce'].data.energy = 14                # (r2: the lamp pools' bounce off the concrete)
    bpy.data.objects['court_bounce'].data.color = (1.0, 0.78, 0.55)
    bpy.data.objects['court_bounce'].data.size = 7.5
sun.data.shadow_cascade_max_distance = 90

# the cold open's parked tricycle (x 14.5, y 8) sat exactly behind the oldest bell's lip as a red stripe: it has gone home
_tw = bpy.data.objects.get('town_2018')
if _tw:
    import bmesh as _bm
    _b_ = _bm.new()
    _b_.from_mesh(_tw.data)
    _gone = [v for v in _b_.verts if 13.8 < v.co.x < 16.0 and 6.8 < v.co.y < 9.2 and v.co.z < 1.5]
    _bm.ops.delete(_b_, geom=_gone, context='VERTS')
    _b_.to_mesh(_tw.data)
    _b_.free()

# ---- a tricycle on the road beyond (x 13-17), headlamp on. r2: it pulls away off frame left in the first ~2.5 s, always
#      left of the oldest bell's frame (road y > 11: clear of the left frame's outer post for the whole push)
TRI = MB()
TRI.obox((0, 0, 0.55), (0.18, 0.75, 0.22), 0, '#2f5f8a')
TRI.obox((0, 0.2, 0.85), (0.14, 0.3, 0.06), 0, '#2a2622')
TRI.cyl((0, 0.75, 0.3), (0.0, 0.76, 0.31), 0.3, 0.3, '#222222', n=10)
TRI.obox((0.9, 0, 0.75), (0.55, 0.9, 0.45), 0, '#d8c86a')
TRI.obox((0.9, 0, 1.35), (0.62, 1.0, 0.05), 0, '#c9c4b6')
for p in ((0, -0.7), (1.3, -0.5), (1.3, 0.5)):
    TRI.cyl((p[0] - 0.05, p[1], 0.3), (p[0] + 0.05, p[1], 0.3), 0.3, 0.3, '#222222', n=10)
tri = TRI.build('tricycle15')
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, segments=10, ring_count=6, location=(0, -0.95, 0.8))
hl_ = bpy.context.active_object
hl_.name = 'tricycle15_lamp'
_hm = bpy.data.materials.new('lamp15')
_hm.use_nodes = True
_hb = _hm.node_tree.nodes['Principled BSDF']
_hb.inputs['Emission Color'].default_value = (1.0, 0.92, 0.75, 1.0)
_hb.inputs['Emission Strength'].default_value = 30.0
hl_.data.materials.append(_hm)
hl_.parent = tri
tri.rotation_euler = (0, 0, math.radians(180))                 # heading +y (its nose was -y)
_TRI0, _TRI1, _TRIT = float(os.environ.get('TRI_Y0', '12.5')), float(os.environ.get('TRI_Y1', '36')), (-0.6, 3.4)
for f in range(NK):
    t_ = f / FPS
    u_ = min(1.0, max(0.0, (t_ - _TRIT[0]) / (_TRIT[1] - _TRIT[0])))
    u_ = u_ * u_ * 0.35 + u_ * 0.65                            # (pulling away: speeding up a little)
    tri.location = (14.2, _TRI0 + (_TRI1 - _TRI0) * u_, 0.0 + 0.008 * math.sin(f * 1.7))
    tri.keyframe_insert('location', frame=f)

# ---- the one who lingers: a woman reaching out to touch the oldest bell (ph18_woman pc3: arm out, screen right), and a
#      man far off by the church steps, his back to us
# (r3: the woman is a locked Fig card built after the camera below: her palms on the bronze)
stander('linger_m', 'ph18_man', float(os.environ.get('LM_X', '2.2')), float(os.environ.get('LM_Y', '-5.4')), 80.0, k=1.0, z=0.0, size=1.0)
life('linger_m', roll=(0.3, 7.0, 1.0))
POSE['linger_m'].update(cell='tb2', flip=False)


# ---- pigeons: three back on the truss chords above the bells (perched, idle), two flying home across the sky
def ch15_pigeons(Pigeon, through_):
    out = []
    for k, (x, y, yaw) in enumerate(((-1.0, 3.6, 80.0), (-1.0, 4.3, -100.0), (-6.0, -3.1, 95.0))):
        out.append(Pigeon(f'roost15_{k}', perch=Vector((x + R15.uniform(-0.03, 0.03), y, arcz15(y) - 0.6 + 0.05)), yaw=yaw))
    for k, (y, yaw) in enumerate(((-GAP15 - 0.55, -60.0), (0.62, 200.0))):       # on the frames' crossbeams
        out.append(Pigeon(f'beam15_{k}', perch=Vector((FRX + 0.02, FRY + y, FRZ + 0.38)), yaw=yaw))
    for k in range(2):
        a_ = Vector((40.0, 30.0 + 3 * k, 21.0 + 1.5 * k))
        b_ = Vector((46.0, -40.0 + 4 * k, 24.0 + k))
        out.append(Pigeon(f'home15_{k}', fly_t0=12 + 14 * k, path=through_(a_, a_.lerp(b_, 0.5) + Vector((0, 0, 1.2)), b_),
                          dur=(a_ - b_).length / 7.0))
    return out


# ---- the camera: low in the aisle between the empty chair blocks, a slow push and a gentle rise toward the three bells
#      (the smallest, centre, at the end of the aisle; the lit facade beyond), easing to a settle at the end
C15_0 = Vector(eval(os.environ.get('C15_0', '(-15.0, 0.0, 1.35)')))
C15_1 = Vector(eval(os.environ.get('C15_1', '(-9.7, 0.0, 1.6)')))
A15_0 = Vector(eval(os.environ.get('A15_0', '(-2.0, 0.0, 2.25)')))
A15_1 = Vector(eval(os.environ.get('A15_1', '(-2.0, 0.0, 2.15)')))
L15 = (float(os.environ.get('L15_0', '30')), float(os.environ.get('L15_1', '33')))
SHOTS['ch15'] = []
for f in range(NK):
    t = f / max(1, NK - 1)
    u = 0.55 * t + 0.45 * (1 - (1 - t) ** 2)                   # already moving at the head, settling at the tail
    SHOTS['ch15'].append((f / FPS, tuple(C15_0.lerp(C15_1, u)), tuple(A15_0.lerp(A15_1, u)), L15[0] + (L15[1] - L15[0]) * u))
cam.data.dof.aperture_fstop = float(os.environ.get('FSTOP', '4.5'))
cam.data.dof.focus_object = aim
MISSING += ['ph18_lola / a vendor packing up (ch 15: more "after" life by the court)']
print('BALANGIGA ch15: bells', list(BELLS15), flush=True)


# ================================================================ r2: surface passes (on per-object copies, so the cold
# open's shared materials are untouched): plaster variation, water streaks and ground grime on the church, tower and
# convent; scuffs and stains on the court slab; wood grain on the frames and headstocks; monobloc plastic with variation,
# a sheen and dust (and less saturation) on the chairs. Each layer goes in front of look.py's facets (Base Color chain).
def _nt_new(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k.startswith('in_'):
            n.inputs[k[3:].replace('_', ' ')].default_value = v
        else:
            setattr(n, k, v)
    return n


def _scaled_noise(nt, pos, sx, sy, sz, scale, detail=4.0, rough=0.55):
    mp = _nt_new(nt, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (sx, sy, sz)
    nt.links.new(pos, mp.inputs['Vector'])
    nz = _nt_new(nt, 'ShaderNodeTexNoise', in_Scale=scale, in_Detail=detail, in_Roughness=rough)
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    return nz.outputs['Fac']


def _ramp(nt, fac, a, b, p0, p1, ca=(0, 0, 0, 1), cb=(1, 1, 1, 1)):
    r = _nt_new(nt, 'ShaderNodeValToRGB')
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = p0, ca
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = p1, cb
    nt.links.new(fac, r.inputs['Fac'])
    return r.outputs['Color']


def _mixc(nt, fac, a, b, blend='MIX'):
    m = _nt_new(nt, 'ShaderNodeMixRGB', blend_type=blend)
    if isinstance(fac, float):
        m.inputs['Fac'].default_value = fac
    else:
        nt.links.new(fac, m.inputs['Fac'])
    for i, v in ((1, a), (2, b)):
        if isinstance(v, tuple):
            m.inputs[i].default_value = v
        else:
            nt.links.new(v, m.inputs[i])
    return m.outputs['Color']


def _base(nt):
    b = nt.nodes['Principled BSDF']
    if b.inputs['Base Color'].is_linked:
        return b, b.inputs['Base Color'].links[0].from_socket
    rgb = _nt_new(nt, 'ShaderNodeRGB')
    rgb.outputs[0].default_value = tuple(b.inputs['Base Color'].default_value)
    return b, rgb.outputs[0]


def _copy_on(ob, names, fn, tag):
    """give ob its own copies of the materials named in names, with fn(material) applied"""
    if ob is None:
        return 0
    n = 0
    for sl in ob.material_slots:
        if sl.material and sl.material.name in names:
            key = sl.material.name + '_' + tag
            m = bpy.data.materials.get(key)
            if m is None:
                m = sl.material.copy()
                m.name = key
                fn(m)
            sl.link, sl.material = 'OBJECT', m
            n += 1
    return n


def plaster15(m, grime=0.2):
    nt = m.node_tree
    b, src = _base(nt)
    geo = _nt_new(nt, 'ShaderNodeNewGeometry')
    pos = geo.outputs['Position']
    blot = _ramp(nt, _scaled_noise(nt, pos, 1, 1, 1, 0.45, 5.0, 0.6), None, None, 0.3, 0.72, (0.9, 0.89, 0.87, 1), (1.04, 1.03, 1.01, 1))
    out = _mixc(nt, 1.0, src, blot, 'MULTIPLY')
    # vertical water streaks (stretched noise), strongest high on the wall under the cornices
    st = _ramp(nt, _scaled_noise(nt, pos, 1.6, 1.6, 0.14, 0.9, 3.0, 0.5), None, None, 0.56, 0.72, (1, 1, 1, 1), (0.9, 0.88, 0.86, 1))
    out = _mixc(nt, 0.7, out, st, 'MULTIPLY')
    # ground grime: the bottom metre and a half darker and browner (splash-back, damp)
    sep = _nt_new(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(pos, sep.inputs[0])
    gz = _nt_new(nt, 'ShaderNodeMapRange', in_From_Min=1.7, in_From_Max=0.0, in_To_Min=0.0, in_To_Max=1.0)
    nt.links.new(sep.outputs['Z'], gz.inputs['Value'])
    gn = _scaled_noise(nt, pos, 1, 1, 2.0, 2.2, 3.0, 0.6)
    gm = _nt_new(nt, 'ShaderNodeMath', operation='MULTIPLY')
    nt.links.new(gz.outputs['Result'], gm.inputs[0])
    nt.links.new(gn, gm.inputs[1])
    gm2 = _nt_new(nt, 'ShaderNodeMath', operation='MULTIPLY', in_Value=grime * 2.2)
    gm2.inputs[1].default_value = grime * 2.2
    nt.links.new(gm.outputs[0], gm2.inputs[0])
    out = _mixc(nt, gm2.outputs[0], out, (0.36, 0.3, 0.24, 1.0), 'MULTIPLY')
    nt.links.new(out, b.inputs['Base Color'])


def concrete15(m):
    nt = m.node_tree
    b, src = _base(nt)
    geo = _nt_new(nt, 'ShaderNodeNewGeometry')
    pos = geo.outputs['Position']
    blot = _ramp(nt, _scaled_noise(nt, pos, 1, 1, 1, 0.6, 6.0, 0.65), None, None, 0.3, 0.75, (0.86, 0.85, 0.84, 1), (1.04, 1.04, 1.03, 1))
    out = _mixc(nt, 1.0, src, blot, 'MULTIPLY')
    sc_ = _ramp(nt, _scaled_noise(nt, pos, 1, 7.0, 1, 3.5, 2.0, 0.5), None, None, 0.6, 0.68, (1, 1, 1, 1), (0.9, 0.89, 0.88, 1))   # scuffs along the aisle
    out = _mixc(nt, 0.8, out, sc_, 'MULTIPLY')
    nt.links.new(out, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85


def wood15(m, along='z'):
    """grain: noise stretched along the member (z for posts/feet split by height, y for beams / headstocks)"""
    nt = m.node_tree
    b, src = _base(nt)
    geo = _nt_new(nt, 'ShaderNodeNewGeometry')
    pos = geo.outputs['Position']
    gz = _scaled_noise(nt, pos, 22, 22, 0.5, 3.0, 6.0, 0.62)
    gy = _scaled_noise(nt, pos, 22, 0.5, 22, 3.0, 6.0, 0.62)
    if along == 'y':
        g = gy
    else:                                                      # posts vertical; beam (z > 2.28), feet (z < 0.32) along y
        sep = _nt_new(nt, 'ShaderNodeSeparateXYZ')
        nt.links.new(pos, sep.inputs[0])
        hi = _nt_new(nt, 'ShaderNodeMath', operation='GREATER_THAN')
        nt.links.new(sep.outputs['Z'], hi.inputs[0]); hi.inputs[1].default_value = 2.28
        lo = _nt_new(nt, 'ShaderNodeMath', operation='LESS_THAN')
        nt.links.new(sep.outputs['Z'], lo.inputs[0]); lo.inputs[1].default_value = 0.32
        mx = _nt_new(nt, 'ShaderNodeMath', operation='MAXIMUM')
        nt.links.new(hi.outputs[0], mx.inputs[0]); nt.links.new(lo.outputs[0], mx.inputs[1])
        mf = _nt_new(nt, 'ShaderNodeMix', data_type='FLOAT')
        nt.links.new(mx.outputs[0], mf.inputs['Factor'])
        nt.links.new(gz, mf.inputs['A']); nt.links.new(gy, mf.inputs['B'])
        g = mf.outputs['Result']
    gr = _ramp(nt, g, None, None, 0.35, 0.68, (0.74, 0.7, 0.68, 1), (1.12, 1.08, 1.02, 1))
    out = _mixc(nt, 1.0, src, gr, 'MULTIPLY')
    # handled edges: a lighter worn sheen where hands touched (low on the posts) is too fine at this size: a satin finish
    nt.links.new(out, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.62
    b.inputs['Specular IOR Level'].default_value = 0.3


def plastic15(m):
    nt = m.node_tree
    b, src = _base(nt)
    c = tuple(b.inputs['Base Color'].default_value) if not b.inputs['Base Color'].is_linked else None
    geo = _nt_new(nt, 'ShaderNodeNewGeometry')
    pos = geo.outputs['Position']
    hs = _nt_new(nt, 'ShaderNodeHueSaturation', in_Saturation=float(os.environ.get('CHAIR_SAT', '0.72')), in_Value=0.92)
    nt.links.new(src, hs.inputs['Color'])
    out = hs.outputs['Color']
    var = _ramp(nt, _scaled_noise(nt, pos, 1, 1, 1, 0.9, 2.0, 0.5), None, None, 0.3, 0.7, (0.88, 0.88, 0.9, 1), (1.06, 1.05, 1.02, 1))   # sun-faded / newer chairs
    out = _mixc(nt, 1.0, out, var, 'MULTIPLY')
    # dust on the upward faces (seats), patchy
    nz = _nt_new(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Normal'], nz.inputs[0])
    up = _nt_new(nt, 'ShaderNodeMapRange', in_From_Min=0.55, in_From_Max=0.95, in_To_Min=0.0, in_To_Max=1.0)
    nt.links.new(nz.outputs['Z'], up.inputs['Value'])
    dn = _ramp(nt, _scaled_noise(nt, pos, 1, 1, 1, 4.0, 4.0, 0.6), None, None, 0.4, 0.75, (0.1, 0.1, 0.1, 1), (0.5, 0.5, 0.5, 1))
    dm = _nt_new(nt, 'ShaderNodeMath', operation='MULTIPLY')
    nt.links.new(up.outputs['Result'], dm.inputs[0])
    bw = _nt_new(nt, 'ShaderNodeRGBToBW')
    nt.links.new(dn, bw.inputs[0])
    nt.links.new(bw.outputs[0], dm.inputs[1])
    out = _mixc(nt, dm.outputs[0], out, (0.6, 0.55, 0.47, 1.0), 'MIX')
    nt.links.new(out, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.4
    b.inputs['Specular IOR Level'].default_value = 0.45


OB = bpy.data.objects.get
_n = 0
_n += _copy_on(OB('church_1920s'), {'#e3dccb', '#aaa69c', '#b9b6ae'}, plaster15, 'pl15')
_n += _copy_on(OB('belfry'), {'#d9cfb8'}, plaster15, 'pl15')
_n += _copy_on(OB('church'), {'#d9cfb8', '#b9b09d', '#a69c8a'}, plaster15, 'pl15')
_n += _copy_on(OB('convent'), {'#d8d0be'}, plaster15, 'pl15')
_n += _copy_on(OB('court'), {'#b9b6ae', '#9a978f'}, concrete15, 'cn15')
for nm_ in ('bell_frame', 'frame15_b1853', 'frame15_b1889'):
    _n += _copy_on(OB(nm_), {HARDWOOD}, wood15, 'wd15')
for nm_ in ('head_2018_beam', 'head15_b1853_beam', 'head15_b1889_beam'):
    _n += _copy_on(OB(nm_), {HARDWOOD}, lambda m: wood15(m, 'y'), 'wdy15')
for nm_ in ('chairs', 'chairs15'):
    _n += _copy_on(OB(nm_), {'#2f4f9a', '#b43a33', '#3a5aa8', '#a8322e'}, plastic15, 'pp15')
print('BALANGIGA ch15 surface passes on', _n, 'material slots', flush=True)

# ================================================================ r2: dusk air under the roof: a thin local haze (EEVEE
# volumetrics, a box under the court roof only, so the town is not fogged) so the lamp cones and the low sun read; bloom on
# the bulbs. (The cold open's belfry uses the same local-volume approach: belfry_volume / shaft_volume.)
if not os.environ.get('NOVOL'):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-5.0, 0.0, 4.2))
    hz_ = bpy.context.active_object
    hz_.name = 'court_haze15'
    hz_.scale = (22.0, 23.0, 8.2)
    vm = bpy.data.materials.new('court_haze15')
    vm.use_nodes = True
    vt = vm.node_tree
    for n_ in list(vt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            vt.nodes.remove(n_)
    pv = vt.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value = float(os.environ.get('HAZE15', '0.018'))
    pv.inputs['Anisotropy'].default_value = 0.45
    pv.inputs['Color'].default_value = (1.0, 0.9, 0.8, 1.0)
    vt.links.new(pv.outputs['Volume'], vt.nodes['Material Output'].inputs['Volume'])
    hz_.data.materials.append(vm)
    hz_.visible_shadow = False
    ee.volumetric_tile_size = '4'
    ee.volumetric_samples = 48
    ee.volumetric_end = 60.0
    sun.data.volume_factor = 0.6
    for lo in LAMPS15:
        lo.data.volume_factor = 1.6
ee.use_bloom = True
ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = 0.9, 0.06, 5.0


# ================================================================ r3: the woman's true touch (Flow T1_r8: c_ph18_woman pt1
# right palm flat out, upright; pt2 both palms flat, leaning in, head bowed). A LOCKED Fig card (ch1011_kit: the
# hook's card material with the 'sprite' node, so look_v2's card nodes install; fixed yaw, so a world point on the card
# stays put), mirrored (she reaches screen-left, standing on the aisle side of the oldest bell, as in r2).
# Solve: the contact point C = the bronze surface (ray cast from the mid-push camera) at the height where pt2's palms land
# with her soles on the court slab; the card's yaw is square to the mid-push view; her feet are placed so pt2's palm
# midpoint sits CONTACT_OFF in front of C along the surface normal. Both palms, and pt1's palm, are then checked against
# the bronze from the camera on every frame (the gap along each camera ray, printed): on, never floating, never sunk.
exec(compile(open(os.path.join(HERE, 'ch1011_kit.py'), encoding='utf-8').read(), os.path.join(HERE, 'ch1011_kit.py'), 'exec'), globals())
SET_H['ph18_woman'] = PH['ph18_woman']
CAMK15 = [(Vector(p), Vector(a)) for t, p, a, l in SHOTS['ch15']]


def CARD_CAM(f):
    f = max(0, min(len(CAMK15) - 1, f))
    p, a = CAMK15[f]
    fw = (a - p).normalized()
    rt = fw.cross(Vector((0, 0, 1))).normalized()
    return p, fw, rt, rt.cross(fw)


_ST = kset('ph18_woman')[1]
PALM = _ST['palm']
_bell = BELLS15['b1853'][1]['body']
bpy.context.view_layer.update()
_dg = bpy.context.evaluated_depsgraph_get()


def bronze_hit(o, d):
    """first hit of the ray o + t d on the oldest bell's body (world): (point, normal, t) or None"""
    Mi = _bell.matrix_world.inverted()
    ev = _bell.evaluated_get(_dg)
    ok, loc, nor, idx = ev.ray_cast(Mi @ o, (Mi.to_3x3() @ d).normalized())
    if not ok:
        return None
    pw = _bell.matrix_world @ loc
    nw = (_bell.matrix_world.to_3x3().inverted().transposed() @ nor).normalized()
    return pw, nw, (pw - o).length


_mid = NK // 2
_pm, _fwm, _, _ = CARD_CAM(_mid)
_tmp = kcard_mesh('ph18_woman', 'pt2')
_W2, _H2, _w2, _h2 = _tmp['W'], _tmp['H'], _tmp['w'], _tmp['h']


def card_local(cell, px, py, mirror=True):
    me = kcard_mesh('ph18_woman', cell)
    W, H, w, h = me['W'], me['H'], me['w'], me['h']
    lx = (px - W / 2) * w / W
    return Vector((-lx if mirror else lx, 0.0, (H - py) * h / H))


_mid_px = [(PALM['pt2'][0][0] + PALM['pt2'][1][0]) / 2, (PALM['pt2'][0][1] + PALM['pt2'][1][1]) / 2]
_loc_mid = card_local('pt2', *_mid_px)
CONTACT_OFF = float(os.environ.get('CONTACT_OFF', '0.006'))
_cz = 0.12 + _loc_mid.z                                          # palms' height with the soles on the slab
_bc = Vector((FRX, FRY + GAP15, _cz))                            # the bell's axis at that height
_side = float(os.environ.get('TOUCH_SIDE', '-0.2'))             # where on the face (- = toward the aisle)
_tgt = _bc + Vector((0, _side, 0))
_hit = bronze_hit(_pm, (_tgt - _pm).normalized())
assert _hit, 'no bronze at the touch height'
C15, N15 = _hit[0], _hit[1]
# (t7: the card faced the lens axis while the bronze there faced the lens itself: 6 cm between the two palms in depth.
#  Now the locked card faces the mid-push lens FROM the contact point, i.e. tangent to the bronze at C)
# (t8: square on the bell's face her back hid most of it. Now on the aisle-side flank, the card locked TANGENT to the
#  bronze at C (it faces the surface normal: seen ~40 deg off square, a little narrower), so both palms lie on the
#  surface; she stands beside the bell, leaning in. TOUCH_YAW=lens gives the t8 card that faces the lens)
_toc = (_pm - C15).to_2d() if os.environ.get('TOUCH_YAW') == 'lens' else N15.to_2d()
YAW_W = math.atan2(_toc.y, _toc.x) + math.pi / 2
R_W = Matrix.Rotation(YAW_W, 4, 'Z')
_foot = C15 + N15 * CONTACT_OFF - (R_W @ _loc_mid)
_foot.z = 0.12
# (t9: on the flank the far palm sat 3.5-4 cm off the curving bronze.) Solve side + yaw so BOTH pt2 palms sit GAP_T in
# front of the bronze along the mid-push camera's rays (grid search, worst palm error minimised); pt1 is checked below.
GAP_T = float(os.environ.get('GAP_T', '0.008'))
_l0, _l1 = card_local('pt2', *PALM['pt2'][0]), card_local('pt2', *PALM['pt2'][1])


def _solve(side, dyaw):
    h = bronze_hit(_pm, ((_bc + Vector((0, side, 0))) - _pm).normalized())
    if not h:
        return None
    C, Nn = h[0], h[1]
    yw = math.atan2(Nn.y, Nn.x) + math.pi / 2 + math.radians(dyaw)
    R = Matrix.Rotation(yw, 4, 'Z')
    ft = C + Nn * CONTACT_OFF - (R @ _loc_mid)
    ft.z = 0.12
    err = 0.0
    for l_ in (_l0, _l1):
        P = Matrix.Translation(ft) @ R @ l_
        hh = bronze_hit(_pm, (P - _pm).normalized())
        if not hh:
            return None
        err = max(err, abs((hh[2] - (P - _pm).length) - GAP_T))
    return err, C, Nn, yw, ft


if os.environ.get('TOUCH_YAW') != 'lens':
    _best = None
    for _sd in [-0.26 + 0.02 * i for i in range(12)]:
        for _dy in range(-30, 31, 3):
            r_ = _solve(_sd, _dy)
            if r_ and (_best is None or r_[0] < _best[0][0]):
                _best = (r_, _sd, _dy)
    (_e, C15, N15, YAW_W, _foot), _sd, _dy = _best
    R_W = Matrix.Rotation(YAW_W, 4, 'Z')
    print('BALANGIGA ch15 touch solve: side', round(_sd, 2), 'dyaw', _dy, 'worst palm error m', round(_e, 4), flush=True)
# (t10: the card cut through the bell's flared sound bow and lip below her palms, so the bronze was drawn over her arms
#  and shoulders. The card is moved out along the normal until it clears the widest bronze below the palms: the palms then
#  stand PROUD of the waist by that much in 3D, but they are drawn on the bronze and, from this camera path, slide < 1 px
#  against it over the push (the screen-slide check below), so they read on the surface, never sunk)
_ax = Vector((FRX, FRY + GAP15))
_n2 = N15.to_2d().normalized()
_rc = (C15.to_2d() - _ax).length
_rmax = 0.0
for _k in range(25):
    _z = C15.z - 0.45 + 0.45 * _k / 24
    _o = (_ax + _n2 * 1.5).to_3d(); _o.z = _z
    _h = bronze_hit(_o, Vector((-_n2.x, -_n2.y, 0.0)))
    if _h:
        _rmax = max(_rmax, (_h[0].to_2d() - _ax).length)
_extra = max(0.0, _rmax - _rc) + float(os.environ.get('LIP_CLEAR', '0.012'))
_foot = _foot + Vector((_n2.x, _n2.y, 0.0)) * _extra
print('BALANGIGA ch15 touch: radius at the palms', round(_rc, 3), 'widest below', round(_rmax, 3), '-> card out by', round(_extra, 3), flush=True)
# the soles sit on the slab: re-solve the height so the palms still meet the surface (the bell narrows upward)
print('BALANGIGA ch15 touch: contact', tuple(round(v, 3) for v in C15), 'normal', tuple(round(v, 2) for v in N15),
      'feet', tuple(round(v, 3) for v in _foot), 'yaw', round(math.degrees(YAW_W), 1), flush=True)
T_LEAN = int(os.environ.get('T_LEAN', '62'))                     # pt1 -> pt2 (2-frame cross-fade) at ~2.6 s, between VO phrases
_beats = [(-10, 'pt1', True), (T_LEAN, 'pt2', True)] if os.environ.get('TOUCH_PT1', '1') == '1' else [(-10, 'pt2', True)]
_wfoot = _foot.copy()
WOMAN = Fig('linger_w', 'ph18_woman', k_steps(_beats, xf=2), lambda f: _wfoot, yaw=YAW_W, sz=k_breath('linger_w', 0.0015))

# the contact check: each palm's world point vs the bronze along the camera ray through it (gap > 0: in front of the
# surface; the card is drawn over the bell there, so the palm reads ON it when 0 < gap < ~3 cm; < 0 would be sunk)
_rep = []
for f in range(NK):
    p_ = CARD_CAM(f)[0]
    for c, mi, a in WOMAN.show[f]:
        for k, q in enumerate(PALM[c]):
            if not q:
                continue
            P = WOMAN.world(f, c, q[0], q[1])
            h = bronze_hit(p_, (P - p_).normalized())
            gap = (h[2] - (P - p_).length) if h else None
            _rep.append((f, c, k, None if gap is None else round(gap, 4)))
# screen slide: each palm's pixel position minus the pixel position of the bronze point behind it (the hit along the
# mid-push ray), over the frames it shows: the drift of that difference is how much the hand slides on the bell
_sl = {}
_wpx = 1920 * SCALE / 100


def _px(P, f):
    p, fw, rt, up = CARD_CAM(f)
    v = P - p
    z = max(1e-4, v.dot(fw))
    ln = SHOTS['ch15'][f][3]
    return Vector((ln / 36.0 * _wpx * v.dot(rt) / z, ln / 36.0 * _wpx * v.dot(up) / z))


for f in range(NK):
    for c, mi, a in WOMAN.show[f]:
        for k, q in enumerate(PALM[c]):
            if not q:
                continue
            P = WOMAN.world(f, c, q[0], q[1])
            h = bronze_hit(_pm, (P - _pm).normalized())
            if h:
                _sl.setdefault((c, k), []).append(_px(P, f) - _px(h[0], f))
for _key, _v in sorted(_sl.items()):
    _d = max((a - b).length for a in _v for b in _v)
    print('BALANGIGA ch15 touch slide', _key, 'frames', len(_v), 'palm-vs-bronze drift px (at render size)', round(_d, 2), flush=True)
_gaps = [g for f, c, k, g in _rep if g is not None]
_miss = [(f, c, k) for f, c, k, g in _rep if g is None]
print('BALANGIGA ch15 touch check: palms on bronze', len(_gaps), 'of', len(_rep), '; gap min/max m',
      (round(min(_gaps), 4), round(max(_gaps), 4)) if _gaps else None, '; off the bell', _miss[:6], flush=True)
for _key in sorted({(c, k) for f, c, k, g in _rep}):
    _g = [g for f, c, k, g in _rep if (c, k) == _key and g is not None]
    if _g:
        print('BALANGIGA ch15 touch check', _key, 'frames', len(_g), 'gap min/max m', round(min(_g), 4), round(max(_g), 4), flush=True)

# a soft darkening on the bronze around the palms (the hand's shadow from the lamp above, and the touch): two small soft
# dark discs lying on the surface just behind each palm, a little low
_shm = bpy.data.materials.new('touch_shadow15')
_shm.use_nodes = True
_nt = _shm.node_tree
for n_ in list(_nt.nodes):
    if n_.type != 'OUTPUT_MATERIAL':
        _nt.remove(n_) if False else _nt.nodes.remove(n_)
_tc = _nt.nodes.new('ShaderNodeTexCoord')
_gr = _nt.nodes.new('ShaderNodeTexGradient'); _gr.gradient_type = 'SPHERICAL'
_mp = _nt.nodes.new('ShaderNodeMapping'); _mp.inputs['Location'].default_value = (0, 0, 0); _mp.inputs['Scale'].default_value = (2.0, 2.0, 2.0)
_nt.links.new(_tc.outputs['Object'], _mp.inputs['Vector']); _nt.links.new(_mp.outputs['Vector'], _gr.inputs['Vector'])
_pw = _nt.nodes.new('ShaderNodeMath'); _pw.operation = 'POWER'; _pw.inputs[1].default_value = 1.6
_nt.links.new(_gr.outputs['Fac'], _pw.inputs[0])
_ml = _nt.nodes.new('ShaderNodeMath'); _ml.operation = 'MULTIPLY'; _ml.inputs[1].default_value = float(os.environ.get('TOUCH_SH', '0.55'))
_nt.links.new(_pw.outputs[0], _ml.inputs[0])
_tr = _nt.nodes.new('ShaderNodeBsdfTransparent')
_df = _nt.nodes.new('ShaderNodeBsdfDiffuse'); _df.inputs['Color'].default_value = (0.02, 0.015, 0.01, 1)
_mx = _nt.nodes.new('ShaderNodeMixShader')
_nt.links.new(_ml.outputs[0], _mx.inputs['Fac']); _nt.links.new(_tr.outputs['BSDF'], _mx.inputs[1]); _nt.links.new(_df.outputs['BSDF'], _mx.inputs[2])
_nt.links.new(_mx.outputs['Shader'], _nt.nodes['Material Output'].inputs['Surface'])
_shm.blend_method, _shm.shadow_method = 'BLEND', 'NONE'
_shm.show_transparent_back = False


def touch_shadow(name, cell, k, alpha_fn):
    q = PALM[cell][k]
    P = WOMAN.world(_mid, cell, q[0], q[1])
    h = bronze_hit(P + N15 * 0.3, -N15)
    if not h:
        return
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=h[0] + h[1] * 0.002 + Vector((0, 0, -0.012)))
    o = bpy.context.active_object
    o.name = name
    o.scale = (0.085, 0.1, 1.0)
    o.rotation_euler = h[1].to_track_quat('Z', 'Y').to_euler()
    o.data.materials.append(_shm)
    o.visible_shadow = False
    vals = [alpha_fn(f) for f in range(NK)]
    for f in range(NK):
        o.scale = (0.085 * vals[f] + 1e-4, 0.1 * vals[f] + 1e-4, 1.0)
        o.keyframe_insert('scale', frame=f)


_on1 = lambda f: 1.0 if f < T_LEAN + 1 else 0.0
_on2 = lambda f: 1.0 if f >= T_LEAN else 0.0
if os.environ.get('TOUCH_PT1', '1') == '1':
    touch_shadow('touch_sh_pt1', 'pt1', 0, _on1)
else:
    _on2 = lambda f: 1.0
touch_shadow('touch_sh_pt2a', 'pt2', 0, _on2)
touch_shadow('touch_sh_pt2b', 'pt2', 1, _on2)
