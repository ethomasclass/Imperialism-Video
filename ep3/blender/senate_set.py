# Ep 3 ch 6-7: the U.S. Senate chamber, copied from Ep 1 (ep1/blender/senate.py, Dec 1, 2026; the Ep 1 file is untouched).
# The room only: the floor, walls, the gallery with five bench rows on all four sides, the skylight, the dais and the
# curved desk rows. Ep 1's petition stack, its light, cameras and render are left out (ch67.py lights and shoots it).
# Changes from Ep 1: assets from ep3/blender/assets; the dais flags are the 45-star flag (Utah, 1896); DESKS keeps
# (root, x, y, z, yaw, row) so ch67.py can seat senators; the gallery doors are kept (S3 shuts them).
# exec'd by ch67.py into a namespace that provides bpy, bmesh, math, os, random, Vector, Matrix, box, prism, mesh_from,
# ico, cyl, empty, mat, lin, CG, sc and HERE (ep3/blender).
# ---- palette (from the plate)
WALL, WALL_LT, PANEL, PANEL_DK = '#cdbb92', '#ddd0ae', '#6c7f96', '#56677c'
PILA, DOOR, DOOR_DK = '#bfa97c', '#5a3a24', '#432a1a'
DESK, DESK_DK, CHAIR, LEATHER = '#5a3320', '#45261a', '#4a2a1a', '#3e2a22'
PARA, PARA_DK, GBENCH = '#e3d7b8', '#c9bb98', '#6a4a30'
CEIL, CEIL_DK, COFF = '#c8b48a', '#9c8a66', '#6e7c8a'
IRON, DRAPE, GOLD = '#2e2a26', '#344a72', '#b8954e'
PAPER, PAPER2 = '#e6decb', '#d9cfb8'


def emit(name, hexcol, strength=1.0, shadow=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = lin(hexcol)
    e.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(e.outputs[0], o.inputs['Surface'])
    if not shadow:
        m.shadow_method = 'NONE'
    return m


def recolor(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)


def arc_block(bm, c, r0, r1, a0, a1, z0, z1, n=None):
    """an annular sector (degrees; 0 = toward -y from the centre c, positive toward +x), from z0 to z1"""
    n = n or max(3, int(abs(a1 - a0) / 6))
    rings = []
    for (r, z) in ((r0, z0), (r1, z0), (r1, z1), (r0, z1)):
        rings.append([bm.verts.new((c[0] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)),
                                    c[1] - r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), z)) for k in range(n + 1)])
    for i in range(4):
        A, B = rings[i], rings[(i + 1) % 4]
        for k in range(n):
            bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
    bm.faces.new([rings[i][0] for i in range(4)])
    bm.faces.new([rings[i][n] for i in range(4)][::-1])


# the carpet: an image tile every 2 m, in world coordinates
carpet = bpy.data.materials.new('carpet')
carpet.use_nodes = True
cn = carpet.node_tree
ctc = cn.nodes.new('ShaderNodeTexCoord')
cmp_ = cn.nodes.new('ShaderNodeMapping')
cmp_.inputs['Scale'].default_value = (0.5, 0.5, 0.5)
cti = cn.nodes.new('ShaderNodeTexImage')
cti.image = bpy.data.images.load(os.path.join(HERE, 'assets', 'senate_carpet.png'))
cn.links.new(ctc.outputs['Object'], cmp_.inputs['Vector'])
cn.links.new(cmp_.outputs['Vector'], cti.inputs['Vector'])
cn.links.new(cti.outputs['Color'], cn.nodes['Principled BSDF'].inputs['Base Color'])
cn.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1.0
cn.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.05

# ---- the room. The floor between the walls x = +-XF, y = YS (south) to YN (the dais wall, north); the floor walls rise to
# the gallery's parapet at ZG; the galleries step up behind to the outer walls; the ceiling at ZC with the skylight
XF, YS, YN, ZG = 10.0, -8.0, 8.0, 5.2
XO, YSO, YNO, ZGT, ZC = 14.5, -12.5, 12.5, 8.2, 12.0
fl = box('floor', -XF - 0.5, YS - 0.5, -0.05, XF + 0.5, YN + 0.5, 0.0, '#7a2c27')
recolor(fl, carpet)
# the floor walls: pilasters, blue-grey panels, doors; a cornice under the parapet
for side, (x0, y0, x1, y1, axis) in {'N': (-XF, YN, XF, YN + 0.4, 'x'), 'S': (-XF, YS - 0.4, XF, YS, 'x'),
                                     'W': (-XF - 0.4, YS, -XF, YN, 'y'), 'E': (XF, YS, XF + 0.4, YN, 'y')}.items():
    box('fw' + side, x0, y0, 0, x1, y1, ZG, WALL)
    L0, L1 = (x0, x1) if axis == 'x' else (y0, y1)
    nb = int((L1 - L0) / 2.6)
    step = (L1 - L0) / nb
    inward = {'N': (0, -1), 'S': (0, 1), 'W': (1, 0), 'E': (-1, 0)}[side]
    face = {'N': YN, 'S': YS, 'W': -XF, 'E': XF}[side]
    for k in range(nb + 1):                                  # pilasters
        u = L0 + k * step
        if axis == 'x':
            box(f'pil{side}{k}', u - 0.18, face + inward[1] * 0.12 if inward[1] < 0 else face, 0, u + 0.18, face if inward[1] < 0 else face + 0.12, ZG - 0.4, PILA)
        else:
            box(f'pil{side}{k}', face if inward[0] > 0 else face - 0.12, u - 0.18, 0, face + 0.12 if inward[0] > 0 else face, u + 0.18, ZG - 0.4, PILA)
    for k in range(nb):                                      # in each bay: a door at floor level, or a panel; a panel above
        u0, u1 = L0 + k * step + 0.4, L0 + (k + 1) * step - 0.4
        is_door = (k % 2 == 1) and not (side == 'N' and abs((u0 + u1) / 2) < 4)
        items = []
        if is_door:
            items.append(((u0 + 0.25, u1 - 0.25, 0.0, 2.7), DOOR, 0.05))
            items.append(((u0 + 0.4, u1 - 0.4, 0.2, 1.2), DOOR_DK, 0.06))
            items.append(((u0 + 0.4, u1 - 0.4, 1.4, 2.5), DOOR_DK, 0.06))
        else:
            items.append(((u0, u1, 0.9, 2.9), PANEL, 0.03))
            items.append(((u0 + 0.12, u1 - 0.12, 1.02, 2.78), PANEL_DK, 0.04))
        items.append(((u0, u1, 3.2, 4.6), PANEL, 0.03))
        for (a, b, z0, z1), col, dep in items:
            if axis == 'x':
                ya, yb = (face - dep, face) if inward[1] < 0 else (face, face + dep)
                box(f'pn{side}{k}{z0}', a, ya, z0, b, yb, z1, col)
            else:
                xa, xb = (face, face + dep) if inward[0] > 0 else (face - dep, face)
                box(f'pn{side}{k}{z0}', xa, a, z0, xb, b, z1, col)
    if axis == 'x':
        ya, yb = (face - 0.25, face) if inward[1] < 0 else (face, face + 0.25)
        box('corn' + side, x0, ya, ZG - 0.4, x1, yb, ZG - 0.1, WALL_LT)
    else:
        xa, xb = (face, face + 0.25) if inward[0] > 0 else (face - 0.25, face)
        box('corn' + side, xa, y0, ZG - 0.4, xb, y1, ZG - 0.1, WALL_LT)
# the gallery: a parapet round the floor, then five rows of benches stepping up to the outer walls
box('paraN', -XF - 0.4, YN, ZG, XF + 0.4, YN + 0.35, ZG + 0.95, PARA)
box('paraS', -XF - 0.4, YS - 0.35, ZG, XF + 0.4, YS, ZG + 0.95, PARA)
box('paraW', -XF - 0.35, YS, ZG, -XF, YN, ZG + 0.95, PARA)
box('paraE', XF, YS, ZG, XF + 0.35, YN, ZG + 0.95, PARA)
for nm_, (x0, y0, x1, y1) in {'N': (-XF - 0.45, YN - 0.05, XF + 0.45, YN + 0.4), 'S': (-XF - 0.45, YS - 0.4, XF + 0.45, YS + 0.05),
                              'W': (-XF - 0.4, YS, -XF + 0.05, YN), 'E': (XF - 0.05, YS, XF + 0.4, YN)}.items():
    box('pcap' + nm_, x0, y0, ZG + 0.95, x1, y1, ZG + 1.05, PARA_DK)
GROWS = 5
for k in range(GROWS):
    z = ZG + k * (ZGT - ZG) / GROWS
    d0 = 0.4 + k * 0.8
    for nm_, (x0, y0, x1, y1) in {'N': (-XO, YN + d0, XO, YN + d0 + 0.8), 'S': (-XO, YS - d0 - 0.8, XO, YS - d0),
                                  'W': (-XF - d0 - 0.8, YS - d0, -XF - d0, YN + d0), 'E': (XF + d0, YS - d0, XF + d0 + 0.8, YN + d0)}.items():
        box(f'gstep{nm_}{k}', x0, y0, ZG - 0.2, x1, y1, z + 0.02, PARA_DK)
        # the bench on this step
        if nm_ in 'NS':
            yy0, yy1 = (y0 + 0.3, y0 + 0.65) if nm_ == 'N' else (y1 - 0.65, y1 - 0.3)
            box(f'gb{nm_}{k}', x0 + 0.3, yy0, z, x1 - 0.3, yy1, z + 0.45, GBENCH)
            box(f'gbb{nm_}{k}', x0 + 0.3, yy1 - 0.08 if nm_ == 'N' else yy0, z + 0.45, x1 - 0.3, yy1 if nm_ == 'N' else yy0 + 0.08, z + 0.95, GBENCH)
        else:
            xx0, xx1 = (x1 - 0.65, x1 - 0.3) if nm_ == 'W' else (x0 + 0.3, x0 + 0.65)
            box(f'gb{nm_}{k}', xx0, y0 + 0.3, z, xx1, y1 - 0.3, z + 0.45, GBENCH)
            box(f'gbb{nm_}{k}', xx0 if nm_ == 'W' else xx1 - 0.08, y0 + 0.3, z + 0.45, xx0 + 0.08 if nm_ == 'W' else xx1, y1 - 0.3, z + 0.95, GBENCH)
for nm_, (x0, y0, x1, y1) in {'N': (-XO, YNO, XO, YNO + 0.4), 'S': (-XO, YSO - 0.4, XO, YSO), 'W': (-XO - 0.4, YSO - 0.4, -XO, YNO + 0.4), 'E': (XO, YSO - 0.4, XO + 0.4, YNO + 0.4)}.items():
    box('ow' + nm_, x0, y0, ZG - 0.2, x1, y1, ZC, WALL)
    n_ = 7 if nm_ in 'NS' else 9
    for k in range(n_):                                       # the gallery's doors and panels on the outer walls
        if nm_ in 'NS':
            u = -XO + (k + 0.5) * 2 * XO / n_
            yy = (y0 - 0.04, y0) if nm_ == 'N' else (y1, y1 + 0.04)
            box(f'og{nm_}{k}', u - 0.7, yy[0], ZGT + 0.6, u + 0.7, yy[1], ZGT + 3.0, PANEL if k % 2 else DOOR)
        else:
            u = YSO + (k + 0.5) * (YNO - YSO) / n_
            xx = (x1, x1 + 0.04) if nm_ == 'W' else (x0 - 0.04, x0)
            box(f'og{nm_}{k}', xx[0], u - 0.7, ZGT + 0.6, xx[1], u + 0.7, ZGT + 3.0, PANEL if k % 2 else DOOR)
# the ceiling: a flat coffered border round the skylight; the skylight a grid of glass panes on iron bars, glowing
SKX, SKY = 7.5, 5.5
for (x0, y0, x1, y1) in ((-XO - 0.4, -YNO - 0.4, XO + 0.4, -SKY), (-XO - 0.4, SKY, XO + 0.4, YNO + 0.4), (-XO - 0.4, -SKY, -SKX, SKY), (SKX, -SKY, XO + 0.4, SKY)):
    box(f'ceil{x0:.0f}{y0:.0f}', x0, y0, ZC, x1, y1, ZC + 0.3, CEIL)
cof = []
for i in range(-7, 7):
    for j in range(-6, 6):
        x, y = i * 2.0 + 1.0, j * 2.0 + 1.0
        if abs(x) < SKX + 0.6 and abs(y) < SKY + 0.6:
            continue
        cof.append((x - 0.7, y - 0.7, ZC - 0.02, x + 0.7, y + 0.7, ZC))
bm = bmesh.new()
for (x0, y0, z0, x1, y1, z1) in cof:
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.LocRotScale(Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), None, Vector((x1 - x0, y1 - y0, z1 - z0))))
CG['obj_from_bm']('coffers', bm, COFF)
for (x0, y0, x1, y1) in ((-SKX - 0.6, -SKY - 0.6, SKX + 0.6, -SKY), (-SKX - 0.6, SKY, SKX + 0.6, SKY + 0.6), (-SKX - 0.6, -SKY, -SKX, SKY), (SKX, -SKY, SKX + 0.6, SKY)):
    box(f'skframe{x0:.0f}{y0:.0f}', x0, y0, ZC - 0.35, x1, y1, ZC, CEIL_DK)
SKM = emit('skylight', '#d9b878', 0.32)                    # (the glass's base tone, kept for the chapter 8 light switch)
gl = box('skyglass', -SKX, -SKY, ZC + 0.3, SKX, SKY, ZC + 0.32, '#ffffff')
recolor(gl, SKM)
# the skylight as the 1890s chamber had it: a field of small panes of painted glass in iron, lighter toward the middle,
# a border of deeper amber panes, and a pale medallion at the centre; each pane its own tone, so the glass reads as glass
SKP = [emit(f'skypane{i}', c, st) for i, (c, st) in enumerate((('#e4c98e', 0.42), ('#d8b672', 0.36), ('#c99a55', 0.30), ('#efe0b8', 0.5), ('#b98a4c', 0.26)))]
rrp = random.Random(7)
bm = bmesh.new()
pane_mat = []
nx_, ny_ = 30, 22
for i in range(nx_):
    for j in range(ny_):
        x0_, x1_ = -SKX + 2 * SKX * i / nx_, -SKX + 2 * SKX * (i + 1) / nx_
        y0_, y1_ = -SKY + 2 * SKY * j / ny_, -SKY + 2 * SKY * (j + 1) / ny_
        cx_, cy_ = (x0_ + x1_) / 2, (y0_ + y1_) / 2
        rad = math.hypot(cx_ / SKX, cy_ / SKY)
        if i in (0, nx_ - 1) or j in (0, ny_ - 1):
            k_ = 4
        elif rad < 0.22:
            k_ = 3
        elif min(i, j, nx_ - 1 - i, ny_ - 1 - j) in (2,):
            k_ = 2
        else:
            k_ = 0 if rrp.random() < 0.6 - 0.3 * rad else 1
        vs_ = [bm.verts.new((x, y, ZC + 0.26)) for x, y in ((x0_ + 0.015, y0_ + 0.015), (x1_ - 0.015, y0_ + 0.015), (x1_ - 0.015, y1_ - 0.015), (x0_ + 0.015, y1_ - 0.015))]
        bm.faces.new(vs_)
        pane_mat.append(k_)
me_ = bpy.data.meshes.new('skypanes')
bm.to_mesh(me_); bm.free()
for m_ in SKP:
    me_.materials.append(m_)
for p_, k_ in zip(me_.polygons, pane_mat):
    p_.material_index = k_
pobj = bpy.data.objects.new('skypanes', me_)
sc.collection.objects.link(pobj)
bars = []
for k in range(-7, 8):
    bars.append((k * SKX / 7.5 - 0.04, -SKY, ZC + 0.1, k * SKX / 7.5 + 0.04, SKY, ZC + 0.24))
for k in range(-5, 6):
    bars.append((-SKX, k * SKY / 5.5 - 0.04, ZC + 0.1, SKX, k * SKY / 5.5 + 0.04, ZC + 0.24))
bm = bmesh.new()
for (x0, y0, z0, x1, y1, z1) in bars:
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.LocRotScale(Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), None, Vector((x1 - x0, y1 - y0, z1 - z0))))
CG['obj_from_bm']('skybars', bm, IRON)
EMB = emit('skyemblem', '#b88a4a', 0.5)
for i in range(-3, 4):                                       # painted emblems in the glass, one per pane row (as in the plate)
    for j in (-2, 2):
        e_ = ico(f'emb{i}{j}', (i * 2.0, j * 2.2, ZC + 0.22), 0.28, '#ffffff', 1, (1, 1, 0.1))
        recolor(e_, EMB)

# ---- the dais on the north side: two raised platforms, the clerks' long desk, the presiding officer's desk and chair, the
# blue drapery behind with a gold fringe, flags on poles either side
box('dais1', -5.0, 3.6, 0, 5.0, YN, 0.3, DESK_DK)
box('dais2', -2.6, 5.4, 0.3, 2.6, YN, 0.85, DESK_DK)
box('dais1c', -5.05, 3.55, 0.3, 5.05, YN, 0.34, DESK)
box('clerk', -3.8, 3.75, 0.3, 3.8, 4.45, 1.35, DESK)
box('clerkt', -3.9, 3.7, 1.35, 3.9, 4.5, 1.42, DESK_DK)
for k in range(7):
    x = -3.3 + k * 1.1
    box(f'clp{k}', x - 0.4, 3.72, 0.5, x + 0.4, 3.75, 1.2, DESK_DK)
box('pres', -1.6, 5.6, 0.85, 1.6, 6.3, 2.05, DESK)
box('prest', -1.7, 5.55, 2.05, 1.7, 6.35, 2.13, DESK_DK)
for k in range(3):
    x = -1.05 + k * 1.05
    box(f'prp{k}', x - 0.38, 5.57, 1.05, x + 0.38, 5.6, 1.9, DESK_DK)
box('pchair', -0.4, 6.6, 0.85, 0.4, 7.1, 1.35, '#3a2418')
box('pchairb', -0.42, 7.0, 1.35, 0.42, 7.15, 2.6, '#3a2418')
box('drape', -2.4, YN - 0.12, 1.0, 2.4, YN - 0.02, 4.7, DRAPE)
for k in range(9):                                           # folds
    x = -2.3 + k * 0.575
    box(f'fold{k}', x - 0.1, YN - 0.2, 1.0, x + 0.1, YN - 0.1, 4.7, '#2b3d60' if k % 2 else '#3e5684')
box('valance', -2.7, YN - 0.3, 4.4, 2.7, YN - 0.02, 4.9, DRAPE)
box('fringe', -2.7, YN - 0.32, 4.3, 2.7, YN - 0.28, 4.42, GOLD)
mesh_from('pediment', [(-1.2, YN - 0.1, 4.9), (1.2, YN - 0.1, 4.9), (0, YN - 0.1, 5.15), (-1.2, YN - 0.25, 4.9), (1.2, YN - 0.25, 4.9), (0, YN - 0.25, 5.15)],
          [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], GOLD)
FLAG = os.path.join(HERE, 'assets', 'us_flag_45.png')
for sx in (-1, 1):
    px = sx * 3.0
    cyl(f'fpole{sx}', (px, 7.4, 0.85), (px, 7.4, 4.4), 0.03, 0.025, GOLD, n=6)
    ico(f'ffin{sx}', (px, 7.4, 4.45), 0.07, GOLD, 1)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=8, y_subdivisions=8, size=1)
    fo = bpy.context.active_object
    fo.name = f'dflag{sx}'
    fo.scale = (0.9, 1.6, 1)                                 # hanging from the pole top, the stripes vertical
    fo.rotation_euler = (math.radians(90), 0, math.radians(90 + sx * 25))
    fo.location = (px + sx * 0.03, 7.4 - 0.4, 3.55)
    fm = bpy.data.materials.new(f'dflag{sx}')
    fm.use_nodes = True
    ft = fm.node_tree.nodes.new('ShaderNodeTexImage')
    ft.image = bpy.data.images.load(FLAG)
    fm.node_tree.links.new(ft.outputs['Color'], fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1.0
    fo.data.materials.append(fm)
    for p in fo.data.polygons:
        p.use_smooth = False
    for v in fo.data.vertices:                               # soft folds
        v.co.z += 0.05 * math.sin(v.co.x * 14.0)

# ---- the desks: five curved rows round the dais, each row a little higher, with aisles; each desk the 1819 pattern
# (a mahogany box desk with a sloped lid) and a leather armchair behind it, facing the dais
C = (0.0, 4.2)
ROWS = [5.4, 6.9, 8.4, 9.9, 11.4]
bm_step = bmesh.new()
for k, r in enumerate(ROWS):
    arc_block(bm_step, C, r - 0.75, r + 0.75 if k < len(ROWS) - 1 else r + 6.0, -80, 80, 0.0, 0.1 * (k + 1), 28)
bmesh.ops.recalc_face_normals(bm_step, faces=bm_step.faces)
steps = CG['obj_from_bm']('rowsteps', bm_step, '#7a2c27')
recolor(steps, carpet)
clip = box('clip', -XF + 0.01, YS + 0.01, -1, XF - 0.01, 3.5, 2, '#ff00ff')
clip.hide_render = True
clip.display_type = 'WIRE'
md = steps.modifiers.new('clip', 'BOOLEAN')
md.operation, md.object, md.solver = 'INTERSECT', clip, 'EXACT'
bpy.context.view_layer.update()                             # bake the clip once (an exact boolean every frame costs time)
_me = bpy.data.meshes.new_from_object(steps.evaluated_get(bpy.context.evaluated_depsgraph_get()))
steps.modifiers.clear()
steps.data = _me
DESKS = []


def desk(name, x, y, z, yaw):
    root = empty(name, (0, 0, 0))
    box(name + 'body', -0.36, -0.24, 0, 0.36, 0.24, 0.68, DESK, root)
    box(name + 'kick', -0.33, -0.21, 0, 0.33, 0.21, 0.08, DESK_DK, root)
    mesh_from(name + 'lid', [(-0.38, -0.27, 0.68), (0.38, -0.27, 0.68), (0.38, 0.27, 0.68), (-0.38, 0.27, 0.68),
                             (-0.38, -0.27, 0.76), (0.38, -0.27, 0.76), (0.38, 0.27, 0.72), (-0.38, 0.27, 0.72)],
              [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], DESK_DK, root)
    box(name + 'pan', -0.28, 0.24, 0.12, 0.28, 0.255, 0.58, DESK_DK, root)
    # the chair behind (on the -y side, away from the dais)
    box(name + 'seat', -0.26, -0.82, 0.42, 0.26, -0.36, 0.52, LEATHER, root)
    box(name + 'cbase', -0.2, -0.76, 0, 0.2, -0.42, 0.42, CHAIR, root)
    box(name + 'cback', -0.27, -0.9, 0.52, 0.27, -0.8, 1.08, LEATHER, root)
    for sx in (-1, 1):
        box(f'{name}carm{sx}', sx * 0.27 - 0.03, -0.84, 0.52, sx * 0.27 + 0.03, -0.42, 0.72, CHAIR, root)
    root.location = (x, y, z)
    root.rotation_euler[2] = yaw
    return root


for k, r in enumerate(ROWS):
    z = 0.1 * (k + 1)
    span = min(70.0, math.degrees(math.asin(min(1.0, (XF - 1.2) / r))))
    nd = int(r * math.radians(span) / 1.02)
    for side in (-1, 1):
        for j in range(nd):
            a = side * (math.degrees(0.75 / r) + j * math.degrees(1.02 / r))
            if a * side > span:
                break
            if 34 < abs(a) < 34 + math.degrees(1.0 / r):       # the side aisles
                continue
            ar = math.radians(a)
            x, y = C[0] + r * math.sin(ar), C[1] - r * math.cos(ar)
            if y < YS + 1.2:
                continue
            d_ = desk(f'desk{k}_{side}_{j}', x, y, z, ar)
            DESKS.append((d_, x, y, z, ar, k))
