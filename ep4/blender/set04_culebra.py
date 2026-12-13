# Ep 4 SET 4/5: the Culebra Cut, about 1912, and the pay car and the two towns (spec:
# <P>/ep4/scenes/set04_culebra_BUILDSPEC.md; log ep4/blender/NOTES_set04.md). Ch 5 "The Ditch".
#
#   blender -b --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
#           --python ep4/blender/set04_culebra.py -- <out_dir> [scale%]
#   (Blender 4.1, EEVEE legacy; LOOK_V2=all; every person is a set11_kit.Card.)
# Environment: CAM=s04_01..s05_03, MODE=still|move, FRAMES=a,b, NOVOL=1, LIFE=0, SAMPLES, NOMB=1, FORCE=1
# Layout (metres, +x east, +y north, z up):
#   'cut': the Cut runs north along y, centreline x = xc(y); floor half-width 16 m at z 0; six steps each side (3 m
#          riser, 7 m berm, 9 m high), rim at 76 m / z 54, jungle beyond. Slide on the east wall y 60-115.
#   'pay': the pay car on a siding along x at y 0 (windows on its south face, GOLD x -3, SILVER x +3); silver-roll
#          barracks on the hill north-west, gold-roll bungalows north-east.
import bpy, bmesh, math, os, sys, random, json, time
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep4_preview', 'set04'))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE', 'still')
CAMN = os.environ.get('CAM', 's04_01')
LIFE = os.environ.get('LIFE', '1') != '0'
NOVOL = bool(os.environ.get('NOVOL'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
ED = {}
exec(compile(open(os.path.join(HERE, 'set04_edit.py'), encoding='utf-8').read(), 'set04_edit.py', 'exec'), ED)
FPS = 24
N = ED['SHOTS'][CAMN]
NK = N
KF = list(range(0, N, 2))
HH = ED['H']
SPACE = 'cut' if CAMN.startswith('s04') else 'pay'

sc = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, N - 1
exec(compile(open(os.path.join(HERE, 'set11_kit.py'), encoding='utf-8').read(), 'set11_kit.py', 'exec'), globals())
HAT.update({'ep4_canal_worker': 1.05, 'ep4_goldroll_k': 1.04, 'ep4_goldroll_f': 1.05})
WK, GK, GF = 'ep4_canal_worker', 'ep4_goldroll_k', 'ep4_goldroll_f'
WKS = [WK] + [WK + '_v%d' % i for i in range(1, 8)]      # shirt / hat variants (ep4/tools/worker_variants.py)
for _w in WKS:
    HAT[_w] = 1.05


def wv(seed):
    return WKS[seed % len(WKS)]
random.seed(1912)
R = random.Random(412)
F_ = lambda t: int(round(t * FPS)) + HH          # body seconds -> local frame
SWAPS = set()
LOG = []


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_io(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def lerp(a, b, t):
    return a + (b - a) * t


# ================================================================== materials (the plates' palette)
M = {}
M['red'] = surf('cu_red', '#a9553a', blot=0.14, facet=0.12, streak=0.25, joints={'axis': 'z', 'every': 1.1})
M['red2'] = surf('cu_red2', '#8e4431', blot=0.14, facet=0.12, streak=0.22, joints={'axis': 'z', 'every': 0.8})
M['ochre'] = surf('cu_ochre', '#b9824a', blot=0.12, facet=0.12, streak=0.2, joints={'axis': 'z', 'every': 1.4})
M['grey'] = surf('cu_grey', '#9c948c', blot=0.12, facet=0.14, streak=0.25, joints={'axis': 'z', 'every': 0.6})
M['violet'] = surf('cu_violet', '#6f6070', blot=0.10, facet=0.14, streak=0.2, joints={'axis': 'z', 'every': 0.9})
M['berm'] = surf('cu_berm', '#d4a87a', blot=0.10, facet=0.06, dust_top=0.08)
M['berm2'] = surf('cu_berm2', '#b47a58', blot=0.12, facet=0.08)
M['berm3'] = surf('cu_berm3', '#a8805e', blot=0.12, facet=0.08)
M['floor'] = surf('cu_floor', '#c49165', blot=0.12, facet=0.05, worn_path=(-6, 6, 0.1))
M['slide'] = surf('cu_slide', '#9a4a32', blot=0.16, facet=0.16)
M['jungle'] = surf('cu_jungle', '#46613a', blot=0.14, facet=0.12)
M['jungle2'] = surf('cu_jungle2', '#5d7a45', blot=0.12, facet=0.12)
M['leaf'] = surf('cu_leaf', '#3f6a3a', blot=0.12, facet=0.06)
M['leafd'] = surf('cu_leafd', '#26402a', blot=0.10, facet=0.06)
M['trunk'] = surf('cu_trunk', '#7d6a55', blot=0.1, joints={'axis': 'z', 'every': 0.35})
M['iron'] = surf('cu_iron', '#2b2a2a', rough=0.5, blot=0.14, spec=0.3, facet=0.05)
M['iron2'] = surf('cu_iron2', '#3d3b39', rough=0.5, blot=0.12, spec=0.25)
M['rust'] = surf('cu_rust', '#7a3a24', rough=0.6, blot=0.15, streak=0.12)
M['cabred'] = surf('cu_cabred', '#8a3f2a', rough=0.6, blot=0.12, joints={'axis': 'x', 'every': 0.16})
M['cabgrey'] = surf('cu_cabgrey', '#5c605f', rough=0.6, blot=0.12, joints={'axis': 'x', 'every': 0.16})
M['wood'] = surf('cu_wood', '#5a3f2b', blot=0.12, grain='y', joints={'axis': 'x', 'every': 0.3}, grime=0.2, grime_h=1.2)
M['plank'] = surf('cu_plank', '#62452e', blot=0.14, grain='z', joints={'axis': 'y', 'every': 0.32}, streak=0.2, grime=0.3, grime_h=1.6)
M['lawn'] = surf('pc_lawn', '#7fa052', blot=0.08, facet=0.05)
M['mud'] = surf('pc_mud', '#6e5339', rough=0.5, blot=0.18, facet=0.06, spec=0.2)
M['puddle'] = surf('pc_puddle', '#59605e', rough=0.08, blot=0.04, facet=0.0, spec=0.9)
M['ember'] = emat('pc_ember', '#ff8a3a', 6.0)
M['tank'] = surf('pc_tank', '#4d4a45', rough=0.5, blot=0.14, streak=0.3, joints={'axis': 'z', 'every': 0.5})
M['tie'] = surf('cu_tie', '#4a3528', blot=0.14, grain='x')
M['rail'] = surf('cu_rail', '#5b5752', rough=0.35, spec=0.5, blot=0.05)
M['ballast'] = surf('cu_ballast', '#8b7865', blot=0.14, facet=0.1)
M['earth'] = surf('cu_earth', '#9a5236', blot=0.16, facet=0.16)
def pmat(name, hexc, alpha, emit=0.15):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(hexc) + (1,)
    b.inputs['Roughness'].default_value = 1.0
    b.inputs['Alpha'].default_value = alpha
    for k in ('Emission Color', 'Emission'):
        if k in b.inputs:
            b.inputs[k].default_value = srgb(hexc) + (1,)
    if 'Emission Strength' in b.inputs:
        b.inputs['Emission Strength'].default_value = emit
    m.blend_method = 'BLEND'
    m.shadow_method = 'NONE'
    m.show_transparent_back = False
    return m


M['smoke'] = pmat('cu_smoke', '#45403c', 0.8)
M['steam'] = pmat('cu_steam', '#e2d9cc', 0.6, 0.3)
M['dust'] = pmat('cu_dust', '#d0a47e', 0.55, 0.25)
M['dustd'] = pmat('cu_dustd', '#a5694a', 0.6, 0.15)
M['haze_lo'] = pmat('cu_hazelo', '#d6ae88', 0.22, 0.3)
M['smoke_lo'] = pmat('cu_smokelo', '#6b625a', 0.25, 0.1)
M['brass'] = surf('cu_brass', '#a8853c', rough=0.3, spec=0.6, blot=0.05)
M['glass'] = emat('cu_glow', '#f3e6c8', 1.2)
M['flash'] = emat('cu_flash', '#fff2c8', 25.0)
M['dark'] = surf('cu_dark', '#1c1a19', blot=0.0)
# SET 5
M['grass'] = surf('pc_grass', '#6f8a4c', blot=0.14, facet=0.10)
M['grass2'] = surf('pc_grass2', '#879a5a', blot=0.12, facet=0.08)
M['road'] = surf('pc_road', '#c2a67e', blot=0.12, facet=0.05, worn_path=(-2, 2, 0.1))
M['car'] = surf('pc_car', '#5b3a26', blot=0.10, joints={'axis': 'x', 'every': 0.14}, grime=0.25, grime_h=0.6, streak=0.12)
M['cartrim'] = surf('pc_cartrim', '#3a2519', blot=0.08)
M['carroof'] = surf('pc_carroof', '#2e2723', blot=0.10, dust_top=0.1)
M['board'] = surf('pc_board', '#2a2420', blot=0.06)
M['gold'] = surf('pc_gold', '#d9b25a', rough=0.4, spec=0.3, blot=0.04)
M['silver'] = surf('pc_silver', '#d8d6cf', rough=0.4, spec=0.3, blot=0.04)
M['inside'] = surf('pc_inside', '#3b2a1f', blot=0.08, grain='z')
M['barr'] = surf('pc_barr', '#7d705f', blot=0.14, joints={'axis': 'z', 'every': 0.26}, grime=0.3, grime_h=0.7, streak=0.18)
M['barr2'] = surf('pc_barr2', '#6b6253', blot=0.14, joints={'axis': 'z', 'every': 0.26}, grime=0.3, grime_h=0.7, streak=0.2)
M['tin'] = surf('pc_tin', '#6e7276', rough=0.45, spec=0.35, blot=0.18, streak=0.22, joints={'axis': 'x', 'every': 0.6})
M['tin2'] = surf('pc_tin2', '#5d5f63', rough=0.45, spec=0.35, blot=0.2, streak=0.25, joints={'axis': 'y', 'every': 0.6})
M['win'] = surf('pc_win', '#232326', blot=0.0)
M['white'] = surf('pc_white', '#e9e4d6', blot=0.06, joints={'axis': 'z', 'every': 0.2}, grime=0.12, grime_h=0.4)
M['whitetrim'] = surf('pc_whitetrim', '#f1ede2', blot=0.04)
M['roofl'] = surf('pc_roofl', '#a9a69c', rough=0.5, blot=0.08, joints={'axis': 'x', 'every': 0.5})
M['screen'] = surf('pc_screen', '#2f3638', rough=0.6, blot=0.04)
M['post'] = surf('pc_post', '#4b3a2c', blot=0.1, grain='z')
M['cloth'] = [surf('pc_cl%d' % i, h, blot=0.04) for i, h in enumerate(['#e8e1d0', '#b84a3a', '#d8c27a', '#7da0b8', '#efe9dc', '#9a6a8a'])]

# ================================================================== light rig ('sun' for look_v2) and the world
sun = link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')))
sun.data.angle = math.radians(0.6)
sun.data.use_contact_shadow = True
sun.data.contact_shadow_distance = 0.3
sun.data.shadow_cascade_max_distance = 260
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.8


def aim_sun(elev, az, energy, col):
    d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(elev)),
                math.cos(math.radians(az)) * math.cos(math.radians(elev)), math.sin(math.radians(elev))))
    sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sun.data.energy = energy
    sun.data.color = col
    return d


world = bpy.data.worlds.new('w04')
sc.world = world
world.use_nodes = True


def sky(stops, strength=1.0):
    """a designed banded sky: horizon -> zenith ramp on the view direction's z (constant interpolation = bands)"""
    nt = world.node_tree
    bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    rp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    nt.links.new(sp.outputs['Z'], rp.inputs['Fac'])
    rp.color_ramp.interpolation = 'CONSTANT'
    els = rp.color_ramp.elements
    els[0].position, els[0].color = 0.0, srgb(stops[0][1]) + (1,)
    els[1].position, els[1].color = stops[1][0], srgb(stops[1][1]) + (1,)
    for p, h in stops[2:]:
        e = els.new(p)
        e.color = srgb(h) + (1,)
    nt.links.new(rp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength


def haze(name, lo, hi, dens, aniso=0.3, col=(1.0, 0.85, 0.70)):
    if NOVOL:
        return None
    c = [(a + b) / 2 for a, b in zip(lo, hi)]
    s = [b - a for a, b in zip(lo, hi)]
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=c)
    hz = bpy.context.active_object
    hz.name = name
    hz.scale = s
    vm = bpy.data.materials.new(name)
    vm.use_nodes = True
    vt = vm.node_tree
    for n_ in list(vt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            vt.nodes.remove(n_)
    pv = vt.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value = dens
    pv.inputs['Anisotropy'].default_value = aniso
    pv.inputs['Color'].default_value = col + (1.0,)
    vt.links.new(pv.outputs['Volume'], vt.nodes['Material Output'].inputs['Volume'])
    hz.data.materials.append(vm)
    hz.visible_shadow = False
    return hz


def ico(name, c, r, m, sub=1, sq=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    rr = random.Random(hash(name) & 0xffff)
    for v in bm.verts:
        v.co *= rr.uniform(0.82, 1.12)
    ob = bm_ob(name, bm, m)
    ob.location = c
    ob.scale = sq
    return ob


def empty(name, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None))
    e.location, e.rotation_euler = loc, rot
    return e


def parent(ch, p):
    ch.parent = p
    ch.matrix_parent_inverse = Matrix.Identity(4)
    return ch


def cloud(name, c, s, rp, m):
    for k in range(6):
        o = cyl(f'{name}_{k}', (c[0] + rp.uniform(-s, s) * 0.9, c[1] + rp.uniform(-2, 2), c[2] + rp.uniform(-0.15, 0.3) * s),
                s * rp.uniform(0.28, 0.5), 0.5, m, n=9)
        o.rotation_euler = (math.pi / 2, 0, math.atan2(c[0], c[1]) * 0)
        o.scale = (1.0, 0.55, 1.0)
        o.visible_shadow = False


FRONDS = []


def palm(name, xy, z0, h, lean, rp, dark=False):
    x, y = xy
    seg = 6
    bm = bmesh.new()
    for i in range(seg):
        za, zb = h * i / seg, h * (i + 1) / seg
        da, db = lean * za * za / h, lean * zb * zb / h
        r = 0.26 - 0.09 * i / seg
        bm_box(bm, (x + (da + db) / 2, y, z0 + (za + zb) / 2), (r, r, zb - za + 0.05))
    bm_ob(name + '_t', bm, M['trunk'])
    tx = x + lean * h
    hub = empty(name + '_hub', (tx, y, z0 + h - 0.3))
    n = 9
    for k in range(n):
        a = k * 2 * math.pi / n + rp.uniform(0, 0.4)
        L = rp.uniform(2.8, 3.8)
        ob = box(f'{name}_f{k}', (L / 2 * 0.9, 0, 0), (L, 0.55, 0.04), M['leafd' if dark else 'leaf'])
        pv = empty(f'{name}_p{k}', (0, 0, 0), (0, math.radians(rp.uniform(18, 38)), a))
        parent(pv, hub)
        parent(ob, pv)
        FRONDS.append((pv, rp.uniform(0, 6.28)))
    return hub


def sway_fronds(amp=4.0):
    if not LIFE:
        return
    fr = list(range(0, N, 4)) + [N - 1]
    for pv, ph in FRONDS:
        y0 = pv.rotation_euler.y
        bake(pv, 'rotation_euler', 1, fr, [y0 + math.radians(amp) * math.sin(f / FPS * 1.3 + ph) for f in fr], 'LINEAR')


# ------------------------------------------------------------------ puffs: smoke, steam, dust (faceted, the plate's look)
def puff_stream(name, origin_fn, frames, n=8, period=60, rise=7.0, drift=(1.5, 0.6), r0=0.35, r1=1.6, m=None, phase=0.0):
    """a looping stream of puffs from origin_fn(f): each puff is born, rises, drifts and swells, then shrinks away"""
    if not LIFE:
        n = max(3, n // 2)
    fr = list(range(0, N, 2)) + [N - 1]
    for i in range(n):
        ob = ico(f'{name}_{i}', (0, 0, 0), 1.0, m or M['smoke'])
        ob.visible_shadow = False
        locs, scl = [], []
        for f in fr:
            t = ((f / period) + i / n + phase) % 1.0
            o = Vector(origin_fn(f))
            p = o + Vector((drift[0] * t * t * 2, drift[1] * t * 2, rise * (1 - (1 - t) ** 1.6)))
            r = (r0 + (r1 - r0) * t ** 0.7) * (1.0 if t < 0.8 else max(0.0, (1 - t) / 0.2))
            locs.append(tuple(p))
            scl.append((r, r, r * 0.85))
        bake_vec(ob, 'location', fr, locs, interp='LINEAR')
        bake_vec(ob, 'scale', fr, scl, interp='LINEAR')


def burst(name, c, f0, n=14, up=16.0, spread=7.0, wind=(5.0, 2.0), r1=4.5, m=None, seed=3, fall=False, floor_z=0.0):
    """a one-off plume from c at frame f0: puffs fly out, rise, swell and lean downwind, then hang (no shrink)"""
    rp = random.Random(seed)
    fr = list(range(0, N, 2)) + [N - 1]
    obs = []
    for i in range(n):
        ob = ico(f'{name}_{i}', c, 1.0, m or M['dust'])
        ob.visible_shadow = False
        dirv = Vector((rp.uniform(-1, 1), rp.uniform(-1, 1), rp.uniform(0.2, 1.0))).normalized()
        hgt = rp.uniform(0.3, 1.0)
        delay = rp.uniform(0, 10)
        rr = rp.uniform(0.5, 1.0) * r1
        locs, scl = [], []
        for f in fr:
            t = (f - f0 - delay) / FPS
            if t <= 0:
                locs.append(tuple(c))
                scl.append((0.001,) * 3)
                continue
            k = 1 - math.exp(-t * 2.2)
            p = Vector(c) + dirv * spread * k + Vector((wind[0] * t * 0.25, wind[1] * t * 0.25, up * hgt * (1 - math.exp(-t * 0.9))))
            if fall:
                p.z = max(floor_z, c[2] + (up * hgt * k) - 2.5 * t * t)
            r = rr * (0.25 + 0.75 * (1 - math.exp(-t * 1.6)))
            locs.append(tuple(p))
            scl.append((r, r, r * 0.8))
        bake_vec(ob, 'location', fr, locs, interp='LINEAR')
        bake_vec(ob, 'scale', fr, scl, interp='LINEAR')
        obs.append(ob)
    return obs


def birds(n, c, rad, z, seed=1):
    if not LIFE:
        return
    rp = random.Random(seed)
    m = surf('bird', '#2a2522', blot=0.0)
    fr = list(range(0, N, 2)) + [N - 1]
    for i in range(n):
        e = empty(f'bird{i}')
        for s_ in (-1, 1):
            w = box(f'bird{i}_{s_}', (s_ * 0.35, 0, 0), (0.7, 0.18, 0.03), m)
            pv = parent(empty(f'bird{i}_p{s_}'), e)
            parent(w, pv)
            ph = rp.uniform(0, 6.28)
            bake(pv, 'rotation_euler', 1, fr, [s_ * math.radians(25 * math.sin(f * 0.9 + ph)) for f in fr], 'LINEAR')
        a0, sp, rr = rp.uniform(0, 6.28), rp.uniform(0.25, 0.4) * rp.choice([-1, 1]), rad * rp.uniform(0.6, 1.0)
        zz = z + rp.uniform(-6, 6)
        locs = [(c[0] + rr * math.cos(a0 + sp * f / FPS), c[1] + rr * math.sin(a0 + sp * f / FPS), zz + math.sin(f / 30 + i)) for f in fr]
        rots = [(0, 0, a0 + sp * f / FPS + (math.pi if sp > 0 else 0)) for f in fr]
        bake_vec(e, 'location', fr, locs, interp='LINEAR')
        bake_vec(e, 'rotation_euler', fr, rots, interp='LINEAR')
        e.scale = (2.2, 2.2, 2.2)


# ================================================================== the Cut
FLOOR, STEP_H, RISER, BERM, NSTEP = 16.0, 9.0, 3.0, 7.0, 6
RIM_D, RIM_Z = FLOOR + NSTEP * (RISER + BERM), NSTEP * STEP_H


def xc(y):
    return 30.0 * math.sin(y / 140.0)


def dxc(y):
    return 30.0 / 140.0 * math.cos(y / 140.0)


def terr_z(d):
    """terrace height at distance d from the centreline (either side)"""
    d = abs(d)
    if d <= FLOOR:
        return 0.0
    k = int((d - FLOOR) // (RISER + BERM))
    u = d - FLOOR - k * (RISER + BERM)
    if k >= NSTEP:
        return RIM_Z + (d - RIM_D) * 0.12
    return k * STEP_H + (STEP_H * u / RISER if u < RISER else STEP_H)


RISER_MATS = ['violet', 'grey', 'ochre', 'red', 'red2', 'red']


def cut_side(sign, y0=-240, y1=600, dy=7.0):
    rp = random.Random(77 + sign)
    mats = ['berm', 'jungle', 'jungle2', 'berm2', 'berm3'] + RISER_MATS
    mi = {k: i for i, k in enumerate(mats)}
    ys = [y0 + dy * i for i in range(int((y1 - y0) / dy) + 1)]
    verts, faces, fm = [], [], []
    prof = []                      # (d, z, kind of the face that STARTS here)
    for k in range(NSTEP):
        d0 = FLOOR + k * (RISER + BERM)
        prof += [(d0, k * STEP_H, 'r%d' % k, 'jit0'), (d0 + RISER * 0.3, k * STEP_H + STEP_H * 0.33, 'r%d' % k, 'jit'),
                 (d0 + RISER * 0.65, k * STEP_H + STEP_H * 0.68, 'r%d' % k, 'jit'), (d0 + RISER, (k + 1) * STEP_H, 'berm', 'jit1')]
    prof += [(RIM_D, RIM_Z, 'jungle', 'rim'), (RIM_D + 18, RIM_Z + 3, 'jungle2', 'j'), (RIM_D + 50, RIM_Z + 9, 'jungle', 'j'),
             (RIM_D + 110, RIM_Z + 18, 'jungle2', 'j'), (RIM_D + 230, RIM_Z + 30, 'jungle', 'j')]
    P = len(prof)
    for y in ys:
        for d, z, kind, jt in prof:
            dd, zz = d, z
            if jt == 'jit':
                dd += rp.uniform(-1.3, 1.3)
                zz += rp.uniform(-1.6, 1.6)
            elif jt == 'jit1':
                dd += rp.uniform(-0.6, 0.9)
                zz += rp.uniform(-0.6, 0.3)
            elif jt == 'jit0':
                dd += rp.uniform(-0.3, 0.2)
            elif jt == 'j':
                zz += rp.uniform(-4, 6) * (d - RIM_D) / 120
            verts.append((xc(y) + sign * dd, y + (rp.uniform(-1.5, 1.5) if jt in ('jit', 'j') else 0), zz))
    for i in range(len(ys) - 1):
        blk = rp.random()
        for j in range(P - 1):
            a, b = i * P + j, (i + 1) * P + j
            f = (a, a + 1, b + 1, b) if sign > 0 else (a, b, b + 1, a + 1)
            faces.append(f)
            kind = prof[j][2]
            if kind.startswith('r'):
                k = int(kind[1:])
                kk = min(NSTEP - 1, max(0, k + (1 if blk > 0.8 else -1 if blk < 0.15 else 0)))
                fm.append(mi[RISER_MATS[kk]])
            elif kind == 'berm':
                r_ = rp.random()
                fm.append(mi['berm'] if r_ < 0.45 else mi['berm2'] if r_ < 0.8 else mi['berm3'])
            else:
                fm.append(mi[kind])
    me = bpy.data.meshes.new('cut_%+d' % sign)
    me.from_pydata(verts, [], faces)
    for k in mats:
        me.materials.append(M[k])
    for p, m in zip(me.polygons, fm):
        p.material_index = m
    return link(bpy.data.objects.new('cut_%+d' % sign, me))


def cut_floor(y0=-240, y1=600):
    rp = random.Random(5)
    ys = [y0 + 8 * i for i in range(int((y1 - y0) / 8) + 1)]
    ds = [-FLOOR - 0.5 + 33 * j / 8 for j in range(9)]
    verts = [(xc(y) + d, y, rp.uniform(-0.15, 0.25) if abs(d) < 15 else 0.0) for y in ys for d in ds]
    faces = [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(len(ys) - 1) for j in range(8)]
    return mesh_ob('cut_floor', verts, faces, M['floor'])


TRACKS = {          # name: (x offset from xc, z, y0, y1)
    'floor': (-4.6, 0.0, -200, 520), 'floor2': (9.0, 0.0, -200, 520),
    'w1': (-(FLOOR + 16.5), 18.0, -200, 520), 'e0': (FLOOR + 6.5, 9.0, -200, 520),
    'e2': (FLOOR + 26.5, 27.0, -200, 520), 'w3': (-(FLOOR + 36.5), 36.0, -200, 520),
}


def tpath(tr, y):
    o, z, _, _ = TRACKS[tr]
    return Vector((xc(y) + o, y, z))


def tyaw(y):
    return -math.atan(dxc(y))


def build_track(tr, y0=None, y1=None):
    o, z, a, b = TRACKS[tr]
    y0, y1 = y0 if y0 is not None else a, y1 if y1 is not None else b
    rp = random.Random(hash(tr) & 0xffff)
    bt, br, bb = bmesh.new(), bmesh.new(), bmesh.new()
    y = y0
    while y < y1:
        p = tpath(tr, y)
        Rz = Matrix.Rotation(tyaw(y) + rp.uniform(-0.03, 0.03), 4, 'Z')
        bm_box(bt, (p.x, p.y, p.z + 0.2), (2.4, 0.22, 0.12), Rz)
        y += 0.95
    y = y0
    while y < y1:
        p, q = tpath(tr, y), tpath(tr, y + 6)
        Rz = Matrix.Rotation(tyaw(y + 3), 4, 'Z')
        mid = (p + q) / 2
        for s in (-0.72, 0.72):
            off = Rz @ Vector((s, 0, 0))
            bm_box(br, (mid.x + off.x, mid.y + off.y, mid.z + 0.32), (0.08, 6.05, 0.13), Rz)
        bm_box(bb, (mid.x, mid.y, mid.z + 0.06), (3.3, 6.1, 0.18), Rz)
        y += 6
    bm_ob(f'tr_{tr}_ties', bt, M['tie'])
    bm_ob(f'tr_{tr}_rails', br, M['rail'])
    bm_ob(f'tr_{tr}_ballast', bb, M['ballast'])


# ------------------------------------------------------------------ rolling stock (local +y forward, origin at rail top)
def wheels(name, par, ys, r=0.45, gauge=0.72):
    for i, y in enumerate(ys):
        for s in (-1, 1):
            w = cyl(f'{name}_w{i}{s}', (0, 0, 0), r, 0.12, M['iron'], n=10)
            w.location = (s * gauge, y, r + 0.32)
            w.rotation_euler = (0, math.pi / 2, 0)
            parent(w, par)


def loco(name):
    e = empty(name)
    for nm, c, s, m in [('frame', (0, 0, 1.15), (2.4, 8.0, 0.35), 'iron'), ('cab', (0, -2.6, 2.45), (2.7, 2.4, 2.3), 'cabred'),
                        ('cabroof', (0, -2.6, 3.7), (3.0, 2.8, 0.14), 'iron'), ('tank', (0, -4.4, 1.85), (2.4, 1.6, 1.1), 'iron2'),
                        ('pilot', (0, 4.15, 0.75), (2.0, 0.5, 0.5), 'rust'), ('win', (0, -1.38, 2.8), (2.0, 0.05, 0.6), 'dark')]:
        parent(box(f'{name}_{nm}', c, s, M[m]), e)
    b = cyl(f'{name}_boiler', (0, 0, 0), 0.78, 5.4, M['iron'], n=14)
    b.location, b.rotation_euler = (0, 1.3, 2.15), (math.pi / 2, 0, 0)
    parent(b, e)
    parent(cyl(f'{name}_stack', (0, 3.4, 2.7), 0.22, 1.3, M['iron'], n=10, r2=0.34), e)
    parent(cyl(f'{name}_dome', (0, 1.2, 2.8), 0.3, 0.55, M['brass'], n=10, r2=0.22), e)
    parent(cyl(f'{name}_lamp', (0, 3.9, 2.6), 0.18, 0.35, M['glass'], n=8), e)
    wheels(name, e, [-1.6, 0.0, 1.6, 3.2], r=0.55)
    parent(cyl(f'{name}_sand', (0, 2.2, 2.8), 0.26, 0.45, M['iron'], n=10, r2=0.2), e)
    parent(cyl(f'{name}_bell', (0, 0.3, 2.85), 0.18, 0.32, M['brass'], n=10, r2=0.08), e)
    for s_ in (-1, 1):
        parent(box(f'{name}_cw{s_}', (s_ * 1.36, -2.3, 2.9), (0.05, 0.9, 0.6), M['dark']), e)
        parent(box(f'{name}_rod{s_}', (s_ * 0.95, 0.8, 0.85), (0.06, 3.4, 0.12), M['rail']), e)
        parent(box(f'{name}_rail{s_}', (s_ * 0.85, 1.3, 2.75), (0.04, 4.8, 0.04), M['brass']), e)
        for k in range(14):
            parent(box(f'{name}_rv{s_}{k}', (s_ * 1.21, -3.7 + 0.55 * k, 1.28), (0.03, 0.06, 0.06), M['rail']), e)
    for k in range(4):
        b_ = cyl(f'{name}_band{k}', (0, 0, 0), 0.8, 0.07, M['brass' if k == 0 else 'iron2'], n=14)
        b_.location, b_.rotation_euler = (0, -1.2 + 1.5 * k, 2.15), (math.pi / 2, 0, 0)
        parent(b_, e)
    e['stack'] = (0, 3.4, 4.0)
    return e


def dirt_car(name, load=1.0, rp=None):
    rp = rp or R
    e = empty(name)
    parent(box(f'{name}_deck', (0, 0, 1.25), (2.9, 9.6, 0.28), M['wood']), e)
    parent(box(f'{name}_side', (1.38, 0, 1.95), (0.14, 9.6, 1.15), M['plank']), e)      # one high side (Lidgerwood flat)
    parent(box(f'{name}_lip', (-1.4, 0, 1.5), (0.12, 9.6, 0.25), M['wood']), e)
    for k in range(5):
        parent(box(f'{name}_st{k}', (1.48, -4.0 + 2 * k, 1.9), (0.1, 0.16, 1.3), M['iron2']), e)
    wheels(name, e, [-3.6, -2.4, 2.4, 3.6], r=0.42)
    # the load: a faceted ridge of red earth, its own object so it can grow
    bm = bmesh.new()
    xs = [-1.3, -0.5, 0.3, 1.25]
    rows = []
    for j in range(7):
        y = -4.5 + 1.5 * j
        rows.append([bm.verts.new((x, y, (0.15 if x in (-1.3, 1.25) else rp.uniform(0.9, 1.5) * (1 - abs(x) * 0.25))
                                   * (0.25 if j in (0, 6) else 1))) for x in xs])
    for j in range(6):
        for i in range(3):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    ld = bm_ob(f'{name}_load', bm, M['earth'])
    ld.location = (0, 0, 1.38)
    ld.scale = (1, 1, max(0.02, load))
    parent(ld, e)
    e['load'] = ld.name
    return e


def place_on(e, tr, y):
    p = tpath(tr, y)
    e.location = p
    e.rotation_euler = (0, 0, tyaw(y))


def train(name, tr, y_head, ncars, loads=None, rp=None):
    rp = rp or random.Random(hash(name) & 0xffff)
    lo = loco(name + '_loco')
    cars = []
    for i in range(ncars):
        cars.append(dirt_car(f'{name}_c{i}', (loads[i] if loads else rp.uniform(0.7, 1.0)), rp))
    T = {'tr': tr, 'loco': lo, 'cars': cars}
    move_train(T, lambda f: y_head)
    return T


def move_train(T, yfn, frames=None):
    """y of the loco's centre per frame; cars behind it (spacing 10.6 m), baked on ones"""
    T['yfn'] = yfn
    units = [(T['loco'], 0.0)] + [(c, -(4.6 + 5.0 + 10.6 * i)) for i, c in enumerate(T['cars'])]
    fr = frames or [0]
    for u, off in units:
        if len(fr) == 1:
            place_on(u, T['tr'], yfn(0) + off)
            continue
        locs = [tuple(tpath(T['tr'], yfn(f) + off)) for f in fr]
        rots = [(0, 0, tyaw(yfn(f) + off)) for f in fr]
        bake_vec(u, 'location', fr, locs, interp='LINEAR')
        bake_vec(u, 'rotation_euler', fr, rots, interp='LINEAR')


def stack_world(e, f):
    """world point of a loco's stack top at frame f"""
    sc.frame_set(f)
    return tuple(e.matrix_world @ Vector(e['stack']))


# ------------------------------------------------------------------ the steam shovel (Bucyrus type, ~95 t)
SH_SHAFT = Vector((0, 5.24, 5.04))      # shipper shaft on the turntable (local), the stick hangs from it
SH_STICK = 7.0
SH_TT = 1.5                             # turntable height above the rail top


def shovel(name, loc, yaw_deg, cab='cabred'):
    base = empty(name, loc, (0, 0, math.radians(yaw_deg)))
    for nm, c, s, m in [('car', (0, -0.5, 1.1), (3.0, 11.5, 0.5), 'iron'), ('truckA', (0, -4.2, 0.55), (2.4, 2.4, 0.6), 'iron2'),
                        ('truckB', (0, 3.2, 0.55), (2.4, 2.4, 0.6), 'iron2'), ('jackL', (-2.3, 3.6, 0.7), (1.6, 0.4, 0.3), 'iron'),
                        ('jackR', (2.3, 3.6, 0.7), (1.6, 0.4, 0.3), 'iron'), ('block', (-3.0, 3.6, 0.25), (0.8, 1.0, 0.5), 'tie'),
                        ('block2', (3.0, 3.6, 0.25), (0.8, 1.0, 0.5), 'tie')]:
        parent(box(f'{name}_{nm}', c, s, M[m]), base)
    wheels(name, base, [-4.7, -3.7, 2.7, 3.7], r=0.42)
    tt = parent(empty(name + '_tt', (0, 0, SH_TT)), base)
    for nm, c, s, m in [('house', (0, -3.6, 1.75), (3.3, 7.6, 3.5), cab), ('roof', (0, -3.6, 3.6), (3.7, 8.0, 0.2), 'iron'),
                        ('coal', (0, -7.1, 1.0), (3.0, 1.0, 2.0), 'iron2'), ('front', (0, 0.6, 1.0), (2.6, 1.2, 2.0), 'iron'),
                        ('door', (1.66, -2.4, 1.3), (0.05, 1.0, 2.0), 'dark'), ('winL', (-1.66, -4.8, 2.4), (0.05, 1.6, 0.8), 'dark'),
                        ('winR', (1.66, -4.8, 2.4), (0.05, 1.6, 0.8), 'dark')]:
        parent(box(f'{name}_{nm}', c, s, M[m]), tt)
    parent(cyl(f'{name}_stack', (0, -5.6, 3.6), 0.3, 2.8, M['iron'], n=10), tt)
    parent(cyl(f'{name}_boil', (0, -5.6, 3.5), 0.95, 0.6, M['iron2'], n=14, r2=0.6), tt)
    parent(cyl(f'{name}_whis', (0.5, -4.6, 3.6), 0.07, 0.6, M['brass'], n=6), tt)
    for k in range(12):
        parent(box(f'{name}_rv{k}', (1.67, -7.0 + 0.6 * k, 0.15), (0.03, 0.07, 0.07), M['rail']), tt)
    parent(box(f'{name}_plate', (1.68, -3.6, 0.9), (0.03, 2.2, 0.5), M['brass']), tt)
    # boom: 12 m at 45 degrees from the foot (0, 1, 0.8), A-frame and the hoist lines
    foot = Vector((0, 1.0, 0.8))
    dirb = Vector((0, math.cos(math.radians(45)), math.sin(math.radians(45))))
    for s in (-1, 1):
        bm_ = box(f'{name}_boom{s}', (0, 0, 0), (0.22, 12.4, 0.55), M['iron'])
        bm_.location = foot + dirb * 6.0 + Vector((s * 0.42, 0, 0))
        bm_.rotation_euler = (math.radians(45), 0, 0)
        parent(bm_, tt)
    tip = foot + dirb * 12.0
    parent(cyl(f'{name}_sheave', (0, 0, 0), 0.6, 0.3, M['iron2'], n=12), tt).location = tip
    bpy.data.objects[f'{name}_sheave'].rotation_euler = (0, math.pi / 2, 0)
    aft = Vector((0, -2.0, 4.4))
    for s in (-1, 1):
        leg = Vector((s * 1.3, 0.2, 3.4))
        v = aft - leg
        a = box(f'{name}_afr{s}', (0, 0, 0), (0.18, 0.18, v.length), M['iron'])
        a.location = (aft + leg) / 2
        a.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
        parent(a, tt)
    v = tip - aft
    ln = box(f'{name}_line', (0, 0, 0), (0.06, 0.06, v.length), M['iron'])
    ln.location = (tip + aft) / 2
    ln.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
    parent(ln, tt)
    # stick + dipper
    st = parent(empty(name + '_st', SH_SHAFT), tt)
    for s in (-1, 1):
        parent(box(f'{name}_stick{s}', (s * 0.3, 0, -SH_STICK / 2), (0.16, 0.3, SH_STICK + 0.6), M['iron2']), st)
    dp = parent(empty(name + '_dp', (0, 0, -SH_STICK)), st)
    for nm, c, s in [('back', (0, -0.05, 0.1), (1.7, 0.14, 1.7)), ('l', (-0.8, 0.7, 0.1), (0.1, 1.5, 1.7)),
                     ('r', (0.8, 0.7, 0.1), (0.1, 1.5, 1.7)), ('lip', (0, 1.42, -0.62), (1.6, 0.16, 0.22))]:
        parent(box(f'{name}_dip_{nm}', c, s, M['rust'] if nm != 'teeth' else M['iron']), dp)
    for k in range(5):
        parent(box(f'{name}_tooth{k}', (-0.64 + 0.32 * k, 1.62, -0.66), (0.12, 0.35, 0.12), M['iron']), dp)
    dh = parent(empty(name + '_dh', (0, 0.0, -0.75)), dp)            # the drop door hinged at the back bottom
    parent(box(f'{name}_dip_door', (0, 0.72, 0), (1.62, 1.45, 0.1), M['rust']), dh)
    lump = parent(ico(f'{name}_lump', (0, 0.7, 0.6), 0.95, M['earth'], sq=(1.0, 0.9, 0.7)), dp)
    # the line down from the sheave to the dipper is drawn per frame (a stretched box)
    hl = box(f'{name}_hoist', (0, 0, 0), (0.05, 0.05, 1.0), M['iron'])
    S = {'base': base, 'tt': tt, 'st': st, 'dp': dp, 'dh': dh, 'lump': lump, 'hoist': hl, 'tip': tip}
    shovel_pose(S, 0, 20, 0, 1)
    return S


def shovel_local_dipper(swing, a):
    p = SH_SHAFT + Vector((0, SH_STICK * math.sin(math.radians(a)), -SH_STICK * math.cos(math.radians(a))))
    return Matrix.Translation((0, 0, SH_TT)) @ Matrix.Rotation(math.radians(swing), 4, 'Z') @ p


def shovel_pose(S, swing, a, door, lump, frames=None):
    """static pose (frames None) or keyed sequences (lists per frame)"""
    tt, st, dh = S['tt'], S['st'], S['dh']
    if frames is None:
        tt.rotation_euler.z = math.radians(swing)
        st.rotation_euler.x = math.radians(a)
        S['dp'].rotation_euler.x = -math.radians(a) * 0.6
        dh.rotation_euler.x = math.radians(door)
        S['lump'].scale = (lump,) * 3 if lump else (0.001,) * 3
        _hoist(S, [0], [swing], [a])
        return
    bake(tt, 'rotation_euler', 2, frames, [math.radians(v) for v in swing], 'LINEAR')
    bake(st, 'rotation_euler', 0, frames, [math.radians(v) for v in a], 'LINEAR')
    bake(S['dp'], 'rotation_euler', 0, frames, [-math.radians(v) * 0.6 for v in a], 'LINEAR')
    bake(dh, 'rotation_euler', 0, frames, [math.radians(v) for v in door], 'LINEAR')
    bake_vec(S['lump'], 'scale', frames, [((v,) * 3 if v > 0.01 else (0.001,) * 3) for v in lump], interp='CONSTANT')
    _hoist(S, frames, swing, a)


def _hoist(S, frames, swing, a):
    mw = S['base'].matrix_world if False else (Matrix.Translation(S['base'].location) @ S['base'].rotation_euler.to_matrix().to_4x4())
    locs, rots, scl = [], [], []
    for sw, aa in zip(swing, a):
        T = mw @ Matrix.Translation((0, 0, SH_TT)) @ Matrix.Rotation(math.radians(sw), 4, 'Z')
        tip = T @ S['tip']
        dpp = mw @ shovel_local_dipper(sw, aa) + Vector((0, 0, 0.9))
        v = tip - dpp
        locs.append(tuple((tip + dpp) / 2))
        rots.append(tuple(v.to_track_quat('Z', 'Y').to_euler()))
        scl.append((1, 1, v.length))
    if len(frames) == 1:
        S['hoist'].location, S['hoist'].rotation_euler, S['hoist'].scale = locs[0], rots[0], scl[0]
        return
    bake_vec(S['hoist'], 'location', frames, locs, interp='LINEAR')
    bake_vec(S['hoist'], 'rotation_euler', frames, rots, interp='LINEAR')
    bake_vec(S['hoist'], 'scale', frames, scl, interp='LINEAR')


def shovel_world_dipper(S, swing, a):
    mw = Matrix.Translation(S['base'].location) @ S['base'].rotation_euler.to_matrix().to_4x4()
    return mw @ shovel_local_dipper(swing, a)


def shovel_cycle(S, keys, frames):
    """keys: [(frame, swing, a, door, lump)], eased between keys"""
    sw, aa, dr, lp = [], [], [], []
    for f in frames:
        k0 = max([k for k in keys if k[0] <= f], key=lambda k: k[0], default=keys[0])
        k1 = min([k for k in keys if k[0] > f], key=lambda k: k[0], default=keys[-1])
        t = 0 if k1[0] == k0[0] else ease_io((f - k0[0]) / (k1[0] - k0[0]))
        sw.append(lerp(k0[1], k1[1], t))
        aa.append(lerp(k0[2], k1[2], t))
        dr.append(lerp(k0[3], k1[3], t))
        lp.append(k0[4])
    shovel_pose(S, sw, aa, dr, lp, frames)


def tripod_drill(name, c, rp):
    e = empty(name, c, (0, 0, rp.uniform(0, 6.28)))
    for k in range(3):
        a = k * 2.094
        top = Vector((0, 0, 3.4))
        ft = Vector((1.4 * math.cos(a), 1.4 * math.sin(a), 0))
        v = top - ft
        lg = box(f'{name}_l{k}', (0, 0, 0), (0.1, 0.1, v.length), M['wood'])
        lg.location, lg.rotation_euler = (top + ft) / 2, v.to_track_quat('Z', 'Y').to_euler()
        parent(lg, e)
    parent(box(f'{name}_rod', (0, 0, 1.6), (0.07, 0.07, 3.4), M['iron']), e)
    parent(box(f'{name}_eng', (0, 0, 2.3), (0.35, 0.35, 0.7), M['iron2']), e)
    return e


def jungle(sign, y0=-200, y1=600, n=170, seed=9):
    rp = random.Random(seed + sign)
    y = y0
    while y < y1:                                  # a dense tree edge right at the rim (blobs + palms)
        d = RIM_D + rp.uniform(2, 9)
        r = rp.uniform(3, 6)
        ico(f'je{sign}_{int(y)}', (xc(y) + sign * d, y, terr_z(d) + r * 0.5), r, M['leaf' if rp.random() < 0.5 else 'jungle'],
            sq=(1, 1, rp.uniform(0.8, 1.3)))
        if rp.random() < 0.4:
            palm(f'pe{sign}_{int(y)}', (xc(y) + sign * (d + 2), y + 2), terr_z(d), rp.uniform(10, 16), rp.uniform(-0.15, 0.15), rp)
        y += rp.uniform(5, 9)
    for i in range(n):
        y = rp.uniform(y0, y1)
        d = rp.uniform(RIM_D + 2, RIM_D + 120)
        z = terr_z(d) + 1.0
        r = rp.uniform(3.5, 8)
        ob = ico(f'jg{sign}_{i}', (xc(y) + sign * d, y, z + r * 0.4), r, M['jungle' if rp.random() < 0.6 else 'jungle2'],
                 sq=(1, 1, rp.uniform(0.6, 1.0)))
    for i in range(int(n * 0.35)):
        y = rp.uniform(y0, y1)
        d = rp.uniform(RIM_D + 1, RIM_D + 40)
        palm(f'pj{sign}_{i}', (xc(y) + sign * d, y), terr_z(d) + 0.5, rp.uniform(9, 15), rp.uniform(-0.12, 0.12), rp)


def build_cut():
    cut_side(1)
    cut_side(-1)
    cut_floor()
    for tr in TRACKS:
        build_track(tr)
    jungle(1)
    jungle(-1)
    # far hills down the Cut (the Continental Divide beyond), hazed colours
    for i, (dist, h, hexc) in enumerate([(560, 70, '#8e7b62'), (680, 110, '#a7927a')]):
        ridge_far(f'far{i}', dist, h, hexc, 30 + i)
    # dirt heaps on the floor, boulders, spoil on berms
    rp = random.Random(31)
    for i in range(40):
        y = rp.uniform(-120, 480)
        d = rp.choice([-1, 1]) * rp.uniform(0, 14)
        ico(f'heap{i}', (xc(y) + d, y, 0.0), rp.uniform(0.8, 2.4), M['earth' if rp.random() < 0.6 else 'grey'], sq=(1.4, 1.0, 0.45))
    for i in range(260):
        y = rp.uniform(-120, 480)
        k = rp.randrange(NSTEP)
        s = rp.choice([-1, 1])
        d = FLOOR + k * (RISER + BERM) + RISER + rp.uniform(0.5, 1.5)
        d = FLOOR + k * (RISER + BERM) + (RISER + rp.uniform(0.3, 1.4) if rp.random() < 0.5 else rp.uniform(-0.3, 0.8))
        zz = terr_z(d) if d > FLOOR else 0.0
        ico(f'rock{i}', (xc(y) + s * d, y, zz), rp.uniform(0.3, 1.1), M['grey' if rp.random() < 0.5 else 'red2'],
            sq=(1.2, 1.0, 0.6))
    # clouds and sky
    cm = emat('cu_cloud', '#f1e0c6', 1.05)
    rc = random.Random(4)
    for i, c in enumerate([(-160, 700, 170), (60, 760, 210), (260, 700, 160), (-320, 640, 230), (420, 620, 250)]):
        cloud(f'cl{i}', c, rc.uniform(40, 70), rc, cm)
    sky([(0.0, '#d9b796'), (0.04, '#e6caa6'), (0.12, '#dcbc9c'), (0.25, '#cfac92'), (0.5, '#c39c88')], 0.9)


def ridge_far(name, dist, hmax, hexc, seed):
    r = random.Random(seed)
    xs = [-500 + 15 * i for i in range(68)]
    ph = [r.uniform(0, 6.28) for _ in range(3)]
    def hgt(x):
        v = 0.55 + 0.25 * math.sin(x / 61 + ph[0]) + 0.15 * math.sin(x / 23 + ph[1]) + 0.08 * math.sin(x / 9.1 + ph[2])
        return max(0.1, v) * hmax
    bm = bmesh.new()
    front = [bm.verts.new((x, dist, 0)) for x in xs]
    crest = [bm.verts.new((x + r.uniform(-3, 3), dist + 25, hgt(x) + r.uniform(-3, 3))) for x in xs]
    for i in range(len(xs) - 1):
        bm.faces.new((front[i], front[i + 1], crest[i + 1], crest[i]))
    ob = bm_ob(name, bm, surf(name + '_m', hexc, blot=0.08, facet=0.14))
    return ob


# ================================================================== SET 5: the pay car and the two towns
HILLS = [(-48, 78, 46, 13.0), (-95, 60, 40, 18.0), (45, 70, 42, 4.5), (95, 95, 50, 16.0), (0, 170, 90, 30.0),
         (-160, 140, 80, 40.0), (170, 150, 80, 36.0), (-20, 105, 30, 6.0)]   # hand-placed bumps (x, y, radius, height)


def H5(x, y):
    h = 0.0
    for cx, cy, r, hh in HILLS:
        d2 = ((x - cx) ** 2 + (y - cy) ** 2) / (r * r)
        h += hh * math.exp(-d2 * 1.6)
    if y < 25:
        h *= max(0.0, (y + 10) / 35) if y > -10 else 0.0
    return h


def build_ground5():
    rp = random.Random(8)
    xs = [-220 + 8 * i for i in range(56)]
    ys = [-80 + 8 * j for j in range(50)]
    verts, faces, fm = [], [], []
    for y in ys:
        for x in xs:
            verts.append((x + rp.uniform(-1, 1), y + rp.uniform(-1, 1), H5(x, y) + rp.uniform(-0.15, 0.25)))
    nx = len(xs)
    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            faces.append((j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i))
            fm.append(0 if rp.random() < 0.6 else 1)
    me = bpy.data.meshes.new('ground5')
    me.from_pydata(verts, [], faces)
    me.materials.append(M['grass'])
    me.materials.append(M['grass2'])
    for p, m in zip(me.polygons, fm):
        p.material_index = m
    link(bpy.data.objects.new('ground5', me))
    # the siding (track along x at y 0), a dirt apron and the road north between the towns
    bt, br = bmesh.new(), bmesh.new()
    x = -120.0
    while x < 120:
        bm_box(bt, (x, 0, 0.12), (0.22, 2.4, 0.12))
        x += 0.95
    for s in (-0.72, 0.72):
        bm_box(br, (0, s, 0.25), (240, 0.08, 0.13))
    bm_ob('p_ties', bt, M['tie'])
    bm_ob('p_rails', br, M['rail'])
    box('p_ballast', (0, 0, 0.0), (240, 3.4, 0.14), M['ballast'])
    box('p_apron', (0, -12, -0.02), (60, 26, 0.1), M['road'])
    bmr = bmesh.new()
    for j in range(30):
        y = 4 + 5 * j
        xr = 2.0 * math.sin(y / 30.0)
        bm_box(bmr, (xr, y + 2.5, H5(xr, y + 2.5) + 0.06), (5.0, 5.4, 0.12))
    bm_ob('p_road', bmr, M['road'])
    # the yard: a plank platform, a water tower, sheds, puddles, red spoil from the Cut, a handcar on the rails
    box('plat', (-14, -2.6, 0.18), (9, 3.2, 0.36), M['plank'])
    for k in range(10):
        box(f'plat_e{k}', (-18.4 + k, -4.2, 0.18), (0.12, 0.12, 0.36), M['post'])
    e = empty('wtower', (-27, 9, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parent(box(f'wt_leg{sx}{sy}', (sx * 1.8, sy * 1.8, 3.5), (0.3, 0.3, 7.0), M['post']), e)
    parent(cyl('wt_tank', (0, 0, 7.0), 2.6, 3.4, M['tank'], n=16), e)
    parent(cyl('wt_roof', (0, 0, 10.4), 2.8, 1.2, M['tin'], n=16, r2=0.2), e)
    sp = parent(box('wt_spout', (0, -3.2, 7.4), (0.3, 2.6, 0.3), M['iron']), e)
    sp.rotation_euler = (math.radians(-25), 0, 0)
    for i, (x, y, w_, d_) in enumerate([(18, 9, 6, 4), (27, 7, 4, 3.5), (-36, -6, 5, 4)]):
        box(f'shed5_{i}', (x, y, 1.4), (w_, d_, 2.8), M['barr2'])
        r = box(f'shed5r_{i}', (x, y, 3.0), (w_ + 0.6, d_ + 0.8, 0.1), M['tin'])
        r.rotation_euler = (math.radians(8), 0, 0)
        box(f'shed5d_{i}', (x, y - d_ / 2 - 0.02, 1.0), (0.9, 0.05, 2.0), M['post'])
    rp_ = random.Random(23)
    for i in range(12):
        x, y = rp_.uniform(-22, 22), rp_.uniform(-20, -3)
        o = cyl(f'puddle{i}', (x, y, 0.03), rp_.uniform(0.5, 1.6), 0.02, M['puddle'], n=10)
        o.scale = (1.0, rp_.uniform(0.4, 0.8), 1.0)
        o.rotation_euler.z = rp_.uniform(0, 3)
    for i in range(14):
        x, y = rp_.uniform(14, 40), rp_.uniform(-30, -10)
        ico(f'spoil{i}', (x, y, 0), rp_.uniform(1.2, 3.5), M['earth' if i % 3 else 'red'], sq=(1.5, 1.1, 0.5))
    box('redbank', (42, -22, 0.4), (30, 18, 0.8), M['earth'])
    for i in range(30):
        x, y = rp_.uniform(-30, 30), rp_.uniform(-24, -2)
        box(f'rut{i}', (x, y, 0.035), (rp_.uniform(1.5, 4), 0.18, 0.02), M['mud'], rot=rp_.uniform(-0.4, 0.4))
    birds(6, (0, 60, 0), 60, 30, seed=8)
    for i, (dist, h, hexc) in enumerate([(150, 34, '#5f7d52'), (230, 60, '#6e8a62'), (300, 95, '#86a07c'), (380, 120, '#a3b59a')]):
        ridge_far(f'r5_{i}', dist, h, hexc, 50 + i)
    cm = emat('pc_cloud', '#f4ead2', 1.15)
    rc = random.Random(6)
    for i, c in enumerate([(-200, 420, 150), (-40, 460, 190), (150, 420, 140), (320, 380, 200), (-360, 380, 210)]):
        cloud(f'cl5_{i}', c, rc.uniform(45, 75), rc, cm)
    sky([(0.0, '#e9dfc6'), (0.05, '#e3dcc4'), (0.14, '#cdd6c6'), (0.3, '#b9cdc6'), (0.55, '#a9c2c0')], 1.0)


def text_ob(name, body, loc, size, m, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    cu.size = size
    cu.extrude = 0.008
    fnt = 'C:/Windows/Fonts/georiab.ttf'
    if os.path.exists(fnt):
        cu.font = bpy.data.fonts.load(fnt, check_existing=True)
    ob = link(bpy.data.objects.new(name, cu))
    ob.data.materials.append(m)
    ob.location, ob.rotation_euler = loc, rot
    return ob


WIN = {'GOLD': -3.0, 'SILVER': 3.0}
CAR_Y = -1.5           # the south face of the car body


def build_paycar():
    # body 15 x 3 m, floor 1.3, eaves 4.1, clerestory; the south wall is built around two window openings
    zf, ze = 1.3, 4.1
    box('car_frame', (0, 0, 1.1), (15.4, 2.8, 0.35), M['cartrim'])
    box('car_north', (0, 1.45, (zf + ze) / 2), (15, 0.1, ze - zf), M['car'])
    for sx in (-1, 1):
        box(f'car_end{sx}', (sx * 7.5, 0, (zf + ze) / 2), (0.1, 3.0, ze - zf), M['car'])
        box(f'car_plat{sx}', (sx * 8.1, 0, 1.25), (1.2, 2.8, 0.12), M['cartrim'])
        for s in (-1, 1):
            box(f'car_rail{sx}{s}', (sx * 8.6, s * 1.3, 1.85), (0.05, 0.05, 1.1), M['iron'])
        box(f'car_step{sx}', (sx * 8.4, -1.55, 0.75), (0.5, 0.35, 0.06), M['iron'])
    wz0, wz1, ww = 1.7, 2.8, 1.25
    segs = [(-7.5, WIN['GOLD'] - ww / 2), (WIN['GOLD'] + ww / 2, WIN['SILVER'] - ww / 2), (WIN['SILVER'] + ww / 2, 7.5)]
    for i, (a, b) in enumerate(segs):
        box(f'car_s{i}', ((a + b) / 2, CAR_Y + 0.05, (zf + ze) / 2), (b - a, 0.1, ze - zf), M['car'])
    for nm, x in WIN.items():
        box(f'car_lo_{nm}', (x, CAR_Y + 0.05, (zf + wz0) / 2), (ww, 0.1, wz0 - zf), M['car'])
        box(f'car_hi_{nm}', (x, CAR_Y + 0.05, (wz1 + ze) / 2), (ww, 0.1, ze - wz1), M['car'])
        for s in (-1, 1):
            box(f'car_jamb_{nm}{s}', (x + s * (ww / 2 + 0.05), CAR_Y - 0.02, (wz0 + wz1) / 2), (0.1, 0.12, wz1 - wz0 + 0.2), M['cartrim'])
        box(f'car_head_{nm}', (x, CAR_Y - 0.03, wz1 + 0.06), (ww + 0.3, 0.14, 0.12), M['cartrim'])
        box(f'car_shelf_{nm}', (x, CAR_Y - 0.22, wz0 - 0.03), (ww + 0.3, 0.5, 0.07), M['cartrim'])
        for s in (-1, 1):
            br = box(f'car_brk_{nm}{s}', (x + s * 0.6, CAR_Y - 0.15, wz0 - 0.25), (0.06, 0.3, 0.4), M['iron'])
        for k in range(3):
            box(f'car_bar_{nm}{k}', (x - 0.3 + 0.3 * k, CAR_Y + 0.02, (wz0 + wz1) / 2 + 0.25), (0.025, 0.025, 0.55), M['iron'])
        # the sign board above the window: painted letters, GOLD in gold, SILVER in silver
        box(f'sign_{nm}', (x, CAR_Y - 0.08, 3.4), (1.75, 0.06, 0.46), M['board'])
        text_ob(f'txt_{nm}', nm, (x, CAR_Y - 0.12, 3.38), 0.34, M['gold' if nm == 'GOLD' else 'silver'])
    # inside: a counter, a back partition, a warm lamp
    box('car_in_back', (0, 0.6, 2.7), (14.8, 0.08, 2.8), M['inside'])
    box('car_in_floor', (0, -0.4, zf + 0.02), (14.8, 2.0, 0.04), M['inside'])
    for nm, x in WIN.items():
        box(f'car_counter_{nm}', (x, CAR_Y + 0.42, 1.62), (1.6, 0.55, 0.08), M['wood'])
        box(f'car_till_{nm}', (x + 0.45, CAR_Y + 0.5, 1.77), (0.45, 0.35, 0.22), M['iron2'])
    L = bpy.data.lights.new('car_lamp', 'POINT')
    L.energy, L.color, L.shadow_soft_size = 120, (1.0, 0.82, 0.55), 0.2
    link(bpy.data.objects.new('car_lamp', L)).location = (0, -0.4, 3.7)
    # roof and clerestory
    box('car_roof', (0, 0, ze + 0.12), (15.6, 3.5, 0.16), M['carroof'])
    box('car_clere', (0, 0, ze + 0.45), (12.5, 1.5, 0.5), M['car'])
    box('car_clroof', (0, 0, ze + 0.74), (13.0, 1.9, 0.1), M['carroof'])
    for k in range(5):
        box(f'car_clwin{k}', (-5 + 2.5 * k, -0.76, ze + 0.45), (0.6, 0.04, 0.26), M['win'])
    for sx in (-1, 1):
        for s in (-1, 1):
            parent_box = empty(f'car_truck{sx}{s}', (sx * 5.0, 0, 0))
        wheels(f'car_tk{sx}', empty(f'car_tke{sx}', (sx * 5.0, 0, 0)), [-0.9, 0.9], r=0.45)
        box(f'car_tkf{sx}', (sx * 5.0, 0, 0.75), (2.2, 2.3, 0.4), M['iron2'])
    text_ob('car_icc', 'ISTHMIAN CANAL COMMISSION', (0, CAR_Y - 0.06, 3.86), 0.22, M['gold'])
    box('car_letterboard', (0, CAR_Y - 0.02, 3.86), (13.5, 0.04, 0.34), M['cartrim'])
    for k in range(24):
        box(f'car_rv{k}', (-7.2 + 0.62 * k, CAR_Y - 0.03, 1.38), (0.06, 0.03, 0.06), M['iron'])
    # a padlocked strongbox on the platform, the guard's stool, a water barrel: dressing
    box('car_strong', (-8.1, -0.6, 1.55), (0.7, 0.5, 0.45), M['iron2'])
    cyl('car_barrel', (8.1, 0.6, 1.31), 0.32, 0.8, M['wood'], n=10)


def barracks(name, c, yaw, rp, L=26.0, W=8.5, storeys=2):
    e = empty(name, c, (0, 0, yaw))
    hgt = 3.1 * storeys + 1.0
    m = M['barr' if rp.random() < 0.5 else 'barr2']
    parent(box(f'{name}_body', (0, 0, 1.0 + hgt / 2 - 0.5), (L, W, hgt - 1.0), m), e)
    for s in (-1, 1):
        for k in range(int(L / 2.2)):
            x = -L / 2 + 1.3 + 2.2 * k
            for st in range(storeys):
                z = 1.0 + 1.0 + 3.1 * st + 0.4
                if rp.random() < 0.08:
                    continue
                parent(box(f'{name}_w{s}{k}{st}', (x, s * (W / 2 + 0.03), z), (0.8, 0.08, 1.1), M['win']), e)
                if rp.random() < 0.5:
                    parent(box(f'{name}_sh{s}{k}{st}', (x + 0.6, s * (W / 2 + 0.06), z), (0.42, 0.05, 1.15), M['post']), e)
        # an upper gallery with posts along the long sides (Zone barracks had verandas)
        parent(box(f'{name}_gal{s}', (0, s * (W / 2 + 1.0), 4.1), (L, 2.0, 0.15), M['post']), e)
        for k in range(int(L / 3.2) + 1):
            parent(box(f'{name}_gp{s}{k}', (-L / 2 + 3.2 * k, s * (W / 2 + 1.9), 2.6), (0.18, 0.18, 5.6), M['post']), e)
        parent(box(f'{name}_rail{s}', (0, s * (W / 2 + 1.9), 4.7), (L, 0.06, 0.08), M['post']), e)
    for k in range(int(L / 2.6) + 1):
        parent(box(f'{name}_stilt{k}', (-L / 2 + 2.6 * k, 0, 0.5), (0.3, W - 0.4, 1.0), M['post']), e)
    # tin gable roof
    zr = 1.0 + hgt - 0.5
    for s in (-1, 1):
        r = box(f'{name}_roof{s}', (0, s * (W / 4 + 0.75), zr + 0.9), (L + 0.8, W / 2 + 1.9, 0.08), M['tin' if s > 0 else 'tin2'])
        r.rotation_euler = (-s * math.radians(20), 0, 0)
        parent(r, e)
    return e


def laundry(name, a, b, rp):
    a, b = Vector(a), Vector(b)
    v = b - a
    ln = box(f'{name}_ln', (0, 0, 0), (0.02, 0.02, v.length), M['post'])
    ln.location, ln.rotation_euler = (a + b) / 2, v.to_track_quat('Z', 'Y').to_euler()
    n = int(v.length / 0.9)
    out = []
    for k in range(1, n):
        if rp.random() < 0.25:
            continue
        p = a.lerp(b, k / n) - Vector((0, 0, 0.12 * math.sin(math.pi * k / n)))
        cl = box(f'{name}_c{k}', (0, 0, -0.32), (0.55, 0.02, 0.6), rp.choice(M['cloth']))
        pv = empty(f'{name}_p{k}', p, (0, 0, math.atan2(v.y, v.x)))
        parent(cl, pv)
        out.append((pv, rp.uniform(0, 6.28)))
    for pv, ph in out:
        if LIFE:
            fr = list(range(0, N, 4)) + [N - 1]
            bake(pv, 'rotation_euler', 0, fr, [math.radians(10 + 8 * math.sin(f / FPS * 2.1 + ph)) for f in fr], 'LINEAR')


def bungalow(name, c, yaw, rp):
    e = empty(name, c, (0, 0, yaw))
    zb = 1.4
    parent(box(f'{name}_body', (0, 1.5, zb + 1.6), (11.0, 8.0, 3.2), M['white']), e)
    for k in range(int(12 / 2.4) + 1):
        for j in range(5):
            parent(box(f'{name}_post{k}{j}', (-5.8 + 2.4 * k, -4.0 + 2.6 * j, zb / 2), (0.25, 0.25, zb), M['post']), e)
    parent(box(f'{name}_floor', (0, 0, zb), (12.4, 11.4, 0.2), M['whitetrim']), e)
    # the screened porch along the front (-y) and the sides: posts, a railing, dark screen panels to the eave
    for k in range(7):
        x = -6.0 + 2.0 * k
        parent(box(f'{name}_pp{k}', (x, -5.6, zb + 1.6), (0.16, 0.16, 3.2), M['whitetrim']), e)
        if k < 6:
            parent(box(f'{name}_scr{k}', (x + 1.0, -5.6, zb + 2.0), (1.82, 0.03, 2.0), M['screen']), e)
            parent(box(f'{name}_bal{k}', (x + 1.0, -5.6, zb + 0.5), (1.82, 0.06, 0.9), M['whitetrim']), e)
    for s in (-1, 1):
        parent(box(f'{name}_scrs{s}', (s * 6.0, -3.6, zb + 2.0), (0.03, 4.0, 2.0), M['screen']), e)
        parent(box(f'{name}_bals{s}', (s * 6.0, -3.6, zb + 0.5), (0.06, 4.0, 0.9), M['whitetrim']), e)
    parent(box(f'{name}_door', (0, -2.48, zb + 1.1), (1.0, 0.05, 2.1), M['post']), e)
    for k in range(4):
        parent(box(f'{name}_win{k}', (-4.2 + 2.8 * k, -2.48, zb + 1.6), (0.9, 0.05, 1.3), M['win']), e)
    parent(box(f'{name}_steps', (0, -6.6, zb / 2), (1.6, 1.6, zb), M['whitetrim']), e)
    # hip-ish roof: two slopes + gable ends, a ventilator
    zr = zb + 3.2
    for s in (-1, 1):
        r = box(f'{name}_roof{s}', (0, s * 3.1, zr + 1.05), (13.4, 7.0, 0.1), M['roofl'])
        r.rotation_euler = (-s * math.radians(22), 0, 0)
        parent(r, e)
    parent(box(f'{name}_vent', (0, 0, zr + 2.5), (1.2, 1.2, 0.7), M['whitetrim']), e)
    return e


def build_towns():
    rp = random.Random(1912)
    # silver-roll town: close-packed barracks on the hill north-west, roughly along the contour
    spots = [(-62, 52, 0.18), (-34, 50, 0.12), (-74, 70, 0.22), (-46, 68, 0.15), (-20, 66, 0.08), (-60, 88, 0.2),
             (-33, 86, 0.1), (-86, 92, 0.25), (-48, 104, 0.12), (-74, 110, 0.2)]
    for i, (x, y, yaw) in enumerate(spots):
        barracks(f'bk{i}', (x, y, H5(x, y) - 0.2), yaw + rp.uniform(-0.05, 0.05), rp, L=rp.uniform(22, 28))
    for i in range(9):
        a = spots[i]
        x, y = a[0] + rp.uniform(-4, 4), a[1] - 8.5
        z = H5(x, y)
        laundry(f'ldy{i}', (x - 6, y, z + 2.4), (x + 6, y + rp.uniform(-1, 1), z + 2.3), rp)
        cyl(f'pole{i}a', (x - 6, y, z), 0.06, 2.5, M['post'], n=6)
        cyl(f'pole{i}b', (x + 6, y, z), 0.06, 2.5, M['post'], n=6)
    # privies, water tanks, cook fires' smoke
    for i in range(6):
        x, y = rp.uniform(-80, -20), rp.uniform(45, 100)
        box(f'shed{i}', (x, y, H5(x, y) + 1.1), (2.0, 2.0, 2.2), M['barr2'], rot=rp.uniform(0, 1))
    for i, (x, y) in enumerate([(-40, 58), (-68, 80)]):
        z = H5(x, y)
        puff_stream(f'cook{i}', lambda f, x=x, y=y, z=z: (x, y, z + 0.5), None, n=6, period=90, rise=9, drift=(2.0, 1.0),
                    r0=0.3, r1=1.4, m=M['steam'])
    for i, (x, y, yaw) in enumerate(spots):          # mud yards between the barracks
        for k in range(3):
            mx, my = x + rp.uniform(-12, 12), y - rp.uniform(5, 9)
            o = cyl(f'mud{i}_{k}', (mx, my, H5(mx, my) + 0.03), rp.uniform(2, 4), 0.06, M['mud'], n=9)
            o.scale = (1.6, 0.8, 1.0)
    for i, (x, y) in enumerate([(-40, 58), (-68, 80), (-28, 76)]):    # cook fires: embers, a pot on three stones
        z = H5(x, y)
        ico(f'ember{i}', (x, y, z + 0.1), 0.35, M['ember'], sq=(1, 1, 0.4))
        cyl(f'pot{i}', (x, y, z + 0.25), 0.3, 0.4, M['iron'], n=10)
        L = bpy.data.lights.new(f'fire{i}', 'POINT')
        L.energy, L.color = 60, (1.0, 0.55, 0.25)
        link(bpy.data.objects.new(f'fire{i}', L)).location = (x, y, z + 0.6)
    # gold-roll town: four bungalows well spaced on the knoll north-east, lawns, palms, a walk to each porch
    bsp = [(22, 46, -0.05), (44, 52, 0.04), (28, 72, 0.0), (56, 78, 0.06)]
    for i, (x, y, yaw) in enumerate(bsp):
        bungalow(f'bg{i}', (x, y, H5(x, y) - 0.1), yaw, rp)
        box(f'walk{i}', (x, y - 10, H5(x, y - 10) + 0.05), (1.4, 8.0, 0.08), M['road'], rot=yaw)
        box(f'lawn{i}', (x, y - 4, H5(x, y - 4) + 0.03), (20, 22, 0.06), M['lawn'], rot=yaw)
        for k in range(26):                         # a white picket edge along the front of the lawn
            px = x - 10 + 0.8 * k
            if abs(px - x) < 1.0:
                continue
            box(f'pk{i}_{k}', (px, y - 14.8, H5(px, y - 14.8) + 0.5), (0.08, 0.05, 1.0), M['whitetrim'])
        box(f'pkr{i}', (x, y - 14.8, H5(x, y - 14.8) + 0.75), (20, 0.05, 0.07), M['whitetrim'])
        for k in range(6):
            hx, hy = x - 6 + 2.4 * k, y - 7.5
            ico(f'hedge{i}_{k}', (hx, hy, H5(hx, hy) + 0.5), 0.8, M['leaf'], sq=(1.4, 1.0, 0.8))
    for i, (x, y) in enumerate([(12, 40), (35, 40), (64, 60), (16, 62), (40, 86), (70, 90), (-8, 42), (-15, 30), (-88, 46)]):
        palm(f'pm{i}', (x, y), H5(x, y), rp.uniform(9, 14), rp.uniform(-0.12, 0.12), rp)
    for i in range(50):
        x, y = rp.uniform(-140, 140), rp.uniform(95, 200)
        if -95 < x < -15 and y < 115:
            continue
        ico(f'tr5_{i}', (x, y, H5(x, y) + 1.5), rp.uniform(3, 6), M['jungle' if rp.random() < 0.5 else 'jungle2'], sq=(1, 1, 0.8))


# ================================================================== the camera
camd = bpy.data.cameras.new('cam')
cam = link(bpy.data.objects.new('cam', camd))
sc.camera = cam
camd.sensor_width = 36.0
camd.clip_start = 0.1
camd.clip_end = 2000
camd.dof.use_dof = True


def look_rot(pos, tgt, roll=0.0):
    e = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    if roll:
        e.rotate_axis('Z', roll)
    return e


CAMP = {}


def bake_camera(fn):
    frames = list(range(N))
    locs, rots, lens, foc = [], [], [], []
    prev = None
    fs = 8
    for f in frames:
        p, t, L, fd, fs = fn(f)
        e = look_rot(p, t)
        if prev is not None:
            e.make_compatible(prev)
        prev = e
        locs.append(tuple(p))
        rots.append(tuple(e))
        lens.append(L)
        foc.append(fd)
        CAMP[f] = Vector(p)
        CAMT[f] = Vector(t)
    camd.dof.aperture_fstop = fs
    bake_vec(cam, 'location', frames, locs, interp='LINEAR')
    bake_vec(cam, 'rotation_euler', frames, rots, interp='LINEAR')
    bake(camd, 'lens', 0, frames, lens, interp='LINEAR')
    bake(camd, 'dof.focus_distance', 0, frames, foc, interp='LINEAR')


CAMT = {}


def drift(f, amp=0.02, seed=1.0):
    t = f / FPS
    return Vector((amp * math.sin(t * 0.9 + seed), amp * math.sin(t * 0.7 + 2 * seed), amp * 0.6 * math.sin(t * 1.1 + seed)))


def cam_at(f):
    return CAMP[min(max(f, 0), N - 1)]


def cam_right(f):
    d = (CAMT[f] - CAMP[f])
    return Vector((d.y, -d.x, 0)).normalized()


def body_t(f):
    """0..1 across the body (handles clamp)"""
    return max(0.0, min(1.0, (f - HH) / max(1, N - 2 * HH - 1)))


# ================================================================== people
def tintv(rp):
    k = rp.uniform(0.9, 1.04)
    return (k * rp.uniform(0.95, 1.05), k * rp.uniform(0.94, 1.02), k * rp.uniform(0.92, 1.03))


def stander(nm, name, foot, facing, frames=None, group=None, tint=(1, 1, 1), seed=0, fixed=None, height=1.70, alt=None):
    """alt = (group2, facing2, f_switch): a man who turns to talk / looks round at his own moment (never in sync)"""
    if name == WK:
        name = wv(seed)
    c = Card(nm, height=height, tint=tint, seed=seed)
    for f in (frames or range(N)):
        if fixed:
            cell, fl = fixed
        else:
            g, fc = (alt[0], alt[1]) if alt and twos(f) >= alt[2] else (group, facing)
            cell, fl, _ = pick(name, fc, foot, cam_at(twos(f)), g)
        c.set(f, name, cell, fl, foot)
    return c


LOOPS = {'dig': [('pa1', 12), ('pa2', 10), ('pa3', 12), ('pa2', 6)], 'pick': [('pb1', 12), ('pb2', 2), ('pb3', 14), ('pb2', 4)]}


def worker_loop(nm, foot, facing, kind='dig', seed=0, tint=None, frames=None, speed=1.0):
    """a digging / pick-swinging man, his own phase and pace, cells on twos; flip from the camera side"""
    rp = random.Random(seed)
    wn = wv(seed)
    c = Card(nm, height=1.70, tint=tint or tintv(rp), seed=seed, breath=(0.0, 1.0))
    seq = [(cl, max(2, int(round(h * speed * rp.uniform(0.85, 1.2) / 2)) * 2)) for cl, h in LOOPS[kind]]
    tot = sum(h for _, h in seq)
    ph = rp.randrange(0, tot, 2)
    grp = 'pa' if kind == 'dig' else 'pb'
    for f in (frames or range(N)):
        _, fl, _ = pick(wn, facing, foot, cam_at(twos(f)), grp)
        u = (twos(f) + ph) % tot
        for cl, h in seq:
            if u < h:
                break
            u -= h
        c.set(f, wn, cl, fl, foot)
    return c


def walker(nm, p0, p1, f0, f1, seed=0, tint=None, phase=0, name=WK, frames=None):
    rp = random.Random(seed)
    if name == WK:
        name = wv(seed)
    c = Card(nm, height=1.70, tint=tint or tintv(rp), seed=seed, breath=(0.0, 1.0))
    v = Vector(p1) - Vector(p0)
    fl = v.dot(cam_right((f0 + f1) // 2)) < 0           # E1 drawn walking toward screen right
    st = sset(name)[1]
    cyc = st.get('walk_side') or ['ea1', 'ea2', 'ea3', 'ea4', 'ea5', 'ea6']
    walk_states(c, name, cyc, p0, p1, f0, f1, 0.27, frames or range(N), phase=phase, flip=fl, ones=True)
    return c


def crew_on(sign, k, y, n, seed, kinds=('dig', 'dig', 'pick'), drill=True):
    """n men on berm k (k = -1: the floor) working the toe of the riser above them"""
    rp = random.Random(seed)
    face = 90 if sign > 0 else 270
    for i in range(n):
        if k < 0:
            d = FLOOR - rp.uniform(0.8, 2.5)
            z = 0.0
        else:
            d = FLOOR + k * (RISER + BERM) + RISER + BERM - rp.uniform(0.8, 3.0)
            z = (k + 1) * STEP_H
        yy = y + i * rp.uniform(1.4, 2.4)
        foot = (xc(yy) + sign * d, yy, z)
        worker_loop(f'cr{sign}{k}_{int(y)}_{i}', foot, face + rp.uniform(-25, 25), rp.choice(kinds), seed=seed * 31 + i)
    if drill:
        d = FLOOR + k * (RISER + BERM) + RISER + 2.0 if k >= 0 else FLOOR - 4
        yy = y - 3
        tripod_drill(f'dr{sign}{k}_{int(y)}', (xc(yy) + sign * d, yy, max(0, (k + 1) * STEP_H if k >= 0 else 0)), rp)


# ================================================================== shots
def setup_cut():
    aim_sun(42, 235, 4.4, (1.0, 0.86, 0.66))
    build_cut()
    rp = random.Random(17)
    for i in range(9):                              # a drifting dust and smoke layer along the floor and lower benches
        y = -60 + 60 * i + rp.uniform(-15, 15)
        o = (xc(y) + rp.uniform(-12, 12), y, rp.choice([0.5, 0.5, 9.5]))
        puff_stream(f'drift{i}', lambda f, o=o: o, None, n=8, period=150, rise=4, drift=(10, 4), r0=1.2, r1=4.0,
                    m=M['haze_lo'] if i % 3 else M['smoke_lo'], phase=rp.random())
    birds(7, (xc(60), 60, 0), 50, 70, seed=4)
    haze('cut_haze', (-160, -150, -2), (160, 640, 95), 0.0045, col=(1.0, 0.80, 0.64))
    haze('floor_dust', (-40, -150, -1), (40, 640, 10), 0.006, col=(1.0, 0.78, 0.6))
    ee.volumetric_end = 700.0


def shovels_cut(anim=None):
    S1 = shovel('sh1', (xc(30) + 6.0, 30, 0), -math.degrees(tyaw(30)) * 0 + math.degrees(tyaw(30)))
    S2 = shovel('sh2', (xc(150) - 6.0, 150, 0), math.degrees(tyaw(150)), cab='cabgrey')
    S3 = shovel('sh3', (xc(262) + 5.0, 262, 0), math.degrees(tyaw(262)) + 6)
    # the dig faces ahead of each shovel (a bank of earth across its front)
    for nm, S, sgn in (('f1', S1, 1), ('f2', S2, -1), ('f3', S3, 1)):
        p = S['base'].location
        for k in range(5):
            ico(f'face_{nm}{k}', (p.x + R.uniform(-5, 5), p.y + 14 + R.uniform(-1, 2), R.uniform(0.5, 2.0)), R.uniform(3, 5),
                M['earth' if k % 2 else 'red'], sq=(1.4, 1.0, 0.75))
    S4 = shovel('sh4', tuple(tpath('e0', 178) + Vector((0, 0, 0.3))), math.degrees(tyaw(178)) + 180, cab='cabgrey')
    S5 = shovel('sh5', tuple(tpath('w1', 236) + Vector((0, 0, 0.3))), math.degrees(tyaw(236)))
    shovel_pose(S4, -80, 40, 0, 1)
    shovel_pose(S5, 75, 20, 0, 1)
    shovel_pose(S2, -70, 45, 0, 1)
    shovel_pose(S3, 10, 5, 0, 1)
    for S, f0 in ((S1, 0), (S2, 30), (S3, 60)):
        if LIFE:
            mw = Matrix.Translation(S['base'].location) @ S['base'].rotation_euler.to_matrix().to_4x4()
            org = tuple(mw @ Vector((0, -5.6, SH_TT + 6.6)))
            puff_stream(S['base'].name + '_sm', lambda f, o=org: o, None, n=7, period=70, rise=9, drift=(3.0, 1.2), r0=0.4, r1=1.9,
                        phase=f0 / 70)
    return S1, S2, S3


def trains_cut(moving_w1=None):
    TA = train('ta', 'floor', 61, 5, loads=[0.0, 0.0, 1.0, 1.0, 1.0])
    TB = train('tb', 'w1', 60, 7)
    TC = train('tc', 'e2', 210, 6)
    TD = train('td', 'e0', 330, 5, loads=[0.0] * 5)
    TE = train('te', 'w3', 140, 6)
    return TA, TB, TC, TD


def sm_loco(T, period=40, phase=0.0, n=7):
    lo = T['loco']
    if not LIFE:
        n = 3
    def org(f, T=T):
        y = T['yfn'](f)
        return tuple(tpath(T['tr'], y) + Matrix.Rotation(tyaw(y), 4, 'Z') @ Vector((0, 3.4, 4.0)))
    puff_stream(lo.name + '_sm', org, None, n=n, period=period,
                rise=6, drift=(2.0, 1.0), r0=0.35, r1=1.5, phase=phase)


def blast(c, f0, seed=3, big=1.0):
    """dynamite: a flash (emissive ball + point light, 3 frames) then a dust plume that rises and leans downwind"""
    fl = ico('flash', c, 1.0, M['flash'], sub=2)
    fl.visible_shadow = False
    fr = [0, f0 - 1, f0, f0 + 2, f0 + 5, f0 + 6, N - 1]
    bake_vec(fl, 'scale', fr, [(0.001,) * 3, (0.001,) * 3, (2.5 * big,) * 3, (3.5 * big,) * 3, (1.0 * big,) * 3, (0.001,) * 3,
                               (0.001,) * 3], interp='LINEAR')
    L = bpy.data.lights.new('blast_l', 'POINT')
    L.color, L.shadow_soft_size = (1.0, 0.85, 0.6), 2.0
    lo = link(bpy.data.objects.new('blast_l', L))
    lo.location = Vector(c) + Vector((0, 0, 3))
    bake(L, 'energy', 0, fr, [0, 0, 3e6 * big, 1.5e6 * big, 2e5, 0, 0], 'LINEAR')
    burst('plume', c, f0, n=26, up=22 * big, spread=6 * big, wind=(6, 3), r1=4.2 * big, m=M['dust'], seed=seed)
    burst('plume_dk', c, f0 + 2, n=10, up=12 * big, spread=4 * big, wind=(5, 2), r1=3.2 * big, m=M['dustd'], seed=seed + 1)
    burst('debris', c, f0, n=14, up=10 * big, spread=9 * big, wind=(0, 0), r1=0.5 * big, m=M['iron2'], seed=seed + 2, fall=True)
    haze('blast_dust', (c[0] - 25, c[1] - 25, c[2]), (c[0] + 35, c[1] + 35, c[2] + 40), 0.012, col=(1.0, 0.8, 0.6))


def slide_mass(sign=1, y0=60, y1=115, moving=None):
    """the slide: a red scar from near the rim to the floor (static), and a debris tongue that slumps down it"""
    rp = random.Random(11)
    def surf_pts(ys, ds, lift):
        verts = []
        for y in ys:
            for d in ds:
                w = 1.0
                zs = sum(terr_z(d + e) for e in (-6, -3, 0, 3, 6)) / 5
                z = max(terr_z(d) + 0.6, zs + lift + 2.0 * math.sin(y / 11 + d / 9)) + rp.uniform(-0.7, 0.7)
                verts.append((xc(y) + sign * (d + rp.uniform(-0.8, 0.8)), y + rp.uniform(-1.5, 1.5), max(0.0, z)))
        return verts
    ys = [y0 + (y1 - y0) * i / 10 for i in range(11)]
    ds = [6 + 4 * j for j in range(16)]
    v = surf_pts(ys, ds, 1.5)
    nd = len(ds)
    faces = []
    for i in range(len(ys) - 1):
        for j in range(nd - 1):
            a, b = i * nd + j, (i + 1) * nd + j
            faces.append((a, b, b + 1, a + 1) if sign > 0 else (a, a + 1, b + 1, b))
    scar = mesh_ob('slide_scar', v, faces, M['slide'])
    scar.modifiers.new('sd', 'SUBSURF').levels = 1
    # the moving tongue (lower half), its own mesh, slumps down-slope by (-sign*9, 0, -8)
    ys2 = [y0 + 6 + (y1 - y0 - 12) * i / 8 for i in range(9)]
    ds2 = [14 + 4 * j for j in range(7)]
    v2 = surf_pts(ys2, ds2, 3.5)
    nd2 = len(ds2)
    f2 = []
    for i in range(len(ys2) - 1):
        for j in range(nd2 - 1):
            a, b = i * nd2 + j, (i + 1) * nd2 + j
            f2.append((a, b, b + 1, a + 1) if sign > 0 else (a, a + 1, b + 1, b))
    tg = mesh_ob('slide_tongue', v2, f2, M['earth'])
    tg.modifiers.new('sd', 'SUBSURF').levels = 1
    rocks = []
    for i in range(16):
        y = rp.uniform(y0 + 6, y1 - 6)
        d = rp.uniform(24, 48)
        rk = ico(f'srock{i}', (xc(y) + sign * d, y, terr_z(d) + 3), rp.uniform(0.6, 1.6), M['grey' if i % 3 else 'red2'])
        rocks.append((rk, y, d))
    if moving:
        f0, f1 = moving
        fr = list(range(N))
        off = [Vector((-sign * 12, 0, -10)) * ease_io((f - f0) / (f1 - f0)) for f in fr]
        bake_vec(tg, 'location', fr, [tuple(o) for o in off], interp='LINEAR')
        for i, (rk, y, d) in enumerate(rocks):
            dl = rp.uniform(0, 30)
            dur = rp.uniform(50, 80)
            d_end = rp.uniform(2, 13)
            locs, rots = [], []
            for f in fr:
                t = max(0.0, min(1.0, (f - f0 - dl) / dur))
                tt = t * t
                dd = lerp(d, d_end, tt)
                z = max(0.6, sum(terr_z(dd + e) for e in (-6, -3, 0, 3, 6)) / 5 + 2.5) if dd > 14 else 0.6
                bounce = abs(math.sin(tt * 9)) * 1.2 * (1 - t)
                locs.append((xc(y) + sign * dd, y + rp.uniform(-0.02, 0.02), z + bounce))
                rots.append((tt * 9, tt * 4, 0))
            bake_vec(rk, 'location', fr, locs, interp='LINEAR')
            bake_vec(rk, 'rotation_euler', fr, rots, interp='LINEAR')
        mid = (xc((y0 + y1) / 2) + sign * 10, (y0 + y1) / 2, 2.0)
        burst('slide_dust', mid, f0 + 20, n=22, up=8, spread=16, wind=(4, 2), r1=3.6, m=M['dust'], seed=21)
        haze('slide_haze', (mid[0] - 30, mid[1] - 40, 0), (mid[0] + 30, mid[1] + 40, 25), 0.01, col=(1.0, 0.78, 0.6))
    return scar, tg


def floor_crowd(seed=5, ys=(-40, 300), n=26):
    """men on the floor and berms: crews at the toes, a few standing (s cells), scattered so no two neighbours match"""
    rp = random.Random(seed)
    for i in range(n):
        y = rp.uniform(*ys)
        sign = rp.choice([-1, 1])
        k = rp.choice([-1, -1, 0, 0, 1, 2, 3])
        crew_on(sign, k, y, rp.randint(2, 4), seed * 100 + i, drill=rp.random() < 0.4)


def shot_s04_01():
    setup_cut()
    def fn(f):
        u = ease_io(body_t(f))
        p = Vector((xc(-70) - 6 + lerp(0, 3, u), lerp(-74, -58, u), lerp(38, 33, u))) + drift(f, 0.04)
        t = Vector((xc(110) + lerp(4, 2, u), lerp(115, 110, u), lerp(10, 6, u)))
        return p, t, 26, (t - p).length, 11
    bake_camera(fn)
    S1, S2, S3 = shovels_cut()
    shovel_cycle(S1, [(0, 0, -8, 0, 1), (60, 0, 62, 0, 1), (110, 92, 55, 0, 1), (122, 92, 55, 75, 0), (170, 0, -8, 0, 0),
                      (230, 0, 62, 0, 1), (264, 92, 55, 0, 1)], list(range(N)))
    TA, TB, TC, TD = trains_cut()
    fr = list(range(N))
    move_train(TB, lambda f: 40 + 2.2 * f / FPS * 1.0 + 0.0, fr)            # a loaded train crawls north along W1
    move_train(TC, lambda f: 200 - 1.6 * f / FPS, fr)
    for T, ph in ((TA, 0.1), (TB, 0.4), (TC, 0.7), (TD, 0.2)):
        sm_loco(T, phase=ph)
    floor_crowd()
    slide_mass(1)
    blast((xc(420) + FLOOR + 6.5, 420, 9.5), F_(5.8), seed=7, big=1.3)
    # foreground fronds on the west rim (the plate's dark foliage), the camera looks down past them
    rp = random.Random(2)
    for i in range(7):
        y = -84 + rp.uniform(-4, 14)
        p = palm(f'fgp{i}', (xc(y) - RIM_D + rp.uniform(-2, 6), y), RIM_Z, rp.uniform(4, 7), 0.05, rp, dark=True)


def shot_s04_02():
    setup_cut()
    S1, S2, S3 = shovels_cut()
    p = S1['base'].location
    # dig at the face ahead, swing 90 degrees left over the car, drop the door, swing back
    K = [(0, 0, -10, 0, 0), (HH + 6, 0, -10, 0, 0), (HH + 46, 0, 60, 0, 1), (HH + 88, 90, 52, 0, 1),
         (HH + 94, 90, 52, 80, 0), (HH + 104, 90, 52, 80, 0), (HH + 140, 10, -4, 0, 0), (N, 0, -10, 0, 0)]
    shovel_cycle(S1, K, list(range(N)))
    dz = shovel_world_dipper(S1, 90, 52)
    TA = train('ta', 'floor', dz.y + 4.6 + 5.0 + 10.6 * 2, 5, loads=[0.0, 0.0, 0.05, 1.0, 1.0])
    # the car under the dipper: its load grows as the earth lands (HH+96 .. HH+112)
    car = TA['cars'][2]
    ld = bpy.data.objects[car['load']]
    fr = [0, HH + 95, HH + 100, HH + 112, N - 1]
    bake_vec(ld, 'scale', fr, [(1, 1, 0.05), (1, 1, 0.05), (1, 1, 0.45), (1, 1, 0.85), (1, 1, 0.85)], interp='LINEAR')
    burst('dropped', (dz.x, dz.y + 0.6, dz.z - 0.6), HH + 95, n=10, up=-1.0, spread=1.6, wind=(0, 0), r1=0.6, m=M['earth'],
          seed=4, fall=True, floor_z=2.2)
    burst('dump_dust', (dz.x, dz.y, 2.6), HH + 99, n=12, up=4, spread=3.0, wind=(2.5, 1.0), r1=1.2, m=M['dust'], seed=5)
    burst('dig_dust', (p.x + 0.3, p.y + 9.5, 0.6), HH + 20, n=6, up=2.5, spread=2.5, wind=(1.5, 0.5), r1=1.4, m=M['dust'], seed=6)
    sm_loco(TA, phase=0.3)
    TB = train('tb', 'w1', 60, 7)
    sm_loco(TB, phase=0.6, n=4)
    # the foreman points at the bank; two men walk the floor across the foreground
    cp = Vector((p.x - 17, p.y - 13, 3.6))
    bake_camera(lambda f: (cp + Vector((0, lerp(0, 1.5, ease_io(body_t(f))), 0)) + drift(f, 0.015),
                           Vector((p.x - 3, p.y + 6, 5.2)), 26, 22, 9))
    floor_crowd(n=10, ys=(60, 260))
    stander('pitman', WK, tuple(Matrix.Translation(p) @ S1['base'].rotation_euler.to_matrix().to_4x4() @ Vector((1.6, 4.6, 1.36))),
            200, seed=91)
    stander('fireman', WK, tuple(Matrix.Translation(p) @ S1['base'].rotation_euler.to_matrix().to_4x4() @ Vector((2.6, -6.5, 0.0))),
            250, seed=94, group='pd')
    walker('w1', (p.x - 16, p.y - 4, 0.05), (p.x - 4, p.y - 10, 0.05), 0, N - 1, seed=3)
    walker('w2', (p.x - 2, p.y - 6, 0.05), (p.x - 13, p.y - 1, 0.05), 0, N - 1, seed=4, phase=2)
    stander('fm', GF, (p.x - 14.5, p.y + 7.0, 0.0), 60, group='pb', seed=9, height=1.76)
    worker_loop('dg1', (p.x - 8.0, p.y + 11.5, 0.0), 40, 'dig', seed=12)
    worker_loop('dg2', (p.x - 6.5, p.y + 13.0, 0.0), 30, 'dig', seed=13)
    for i in range(5):
        ico(f'fg_rock{i}', (cp.x + 5 + i * 0.9, cp.y - 2.5 + i * 1.6, 0), R.uniform(0.3, 0.7), M['grey'], sq=(1.3, 1, 0.6))


def shot_s04_03():
    setup_cut()
    k = 0
    zc = (k + 1) * STEP_H
    y0 = 40
    dfar = FLOOR + RISER + BERM - 1.5                      # the toe of riser 1, west side
    cp = Vector((xc(y0) - (FLOOR + RISER + 1.2), y0 - 2, zc + 1.7))
    tgt = Vector((xc(300) + 8, 300, 8))
    bake_camera(lambda f: (cp + Vector((0, lerp(0, 1.0, ease_io(body_t(f))), 0)) + drift(f, 0.012),
                           tgt + Vector((0, 0, lerp(0, 3, ease_io(body_t(f))))), 45, 14, 11))
    shovels_cut()
    TA, TB, TC, TD = trains_cut()
    sm_loco(TB, phase=0.2)
    sm_loco(TC, phase=0.5)
    floor_crowd(n=14, ys=(120, 330))
    # the drill crew on the berm, the riser toe at frame left: diggers and a pick man, staggered
    rp = random.Random(3)
    men = [(-6.0, 10, 'dig'), (-5.2, 14, 'pick'), (-6.3, 19, 'dig'), (-4.8, 24, 'pick'), (-6.0, 30, 'dig')]
    for i, (dd, yy, kind) in enumerate(men):
        foot = (xc(y0) - dfar + (FLOOR + RISER + BERM - abs(dd)) * 0 - dd * 0 + (dfar - (FLOOR + RISER + BERM) + abs(dd)) * -1 + 0,
                y0 + yy, zc)
        foot = (xc(y0 + yy) - (FLOOR + RISER + BERM) + abs(dd) * 0.4 + 0.8, y0 + yy, zc)
        worker_loop(f'dc{i}', foot, 270 + rp.uniform(-20, 20), kind, seed=40 + i)
    tripod_drill('dr_fg', (xc(y0 + 16) - (FLOOR + RISER + 4.5), y0 + 16, zc), rp)
    stander('fmn', GF, (xc(y0 + 21) - (FLOOR + RISER + 2.6), y0 + 21, zc), 20, group='pb', seed=7, height=1.76)
    blast((xc(330) + FLOOR + 6.5, 330, 9.5), F_(2.5), seed=9, big=1.2)
    # a dark foreground lip (the berm's edge) along the bottom of frame
    for i in range(6):
        ico(f'lip{i}', (cp.x + 3.2 + i * 0.3, cp.y + 3 + i * 1.2, zc - 0.4), R.uniform(0.6, 1.1), M['red2'], sq=(1.3, 1, 0.5))


def shot_s04_04():
    setup_cut()
    yc = 88
    cp = Vector((xc(yc - 48) - 8, yc - 48, 4.5))
    tgt = Vector((xc(yc) + 14, yc, 10))
    shake = lambda f: Vector((0, 0, 0.10 * math.sin(f * 0.9) * (1 if F_(1.0) < f < F_(3.6) else 0)))
    bake_camera(lambda f: (cp + drift(f, 0.03) + shake(f), tgt, 28, (tgt - cp).length, 11))
    S1, S2, S3 = shovels_cut()
    TA, TB, TC, TD = trains_cut()
    sm_loco(TA, phase=0.1)
    # a work train standing on floor2 under the east wall: the slide buries car 1-2
    TS = train('ts', 'floor2', 112, 4, loads=[1.0, 0.6, 0.3, 1.0])
    sm_loco(TS, phase=0.5)
    scar, tg = slide_mass(1, moving=(F_(0.6), F_(4.6)))
    for i, c in enumerate(TS['cars'][1:3]):         # the buried cars tilt and sink a little as the mass hits
        fr = [0, F_(2.6) + 8 * i, F_(4.4), N - 1]
        r0 = c.rotation_euler.copy()
        bake_vec(c, 'rotation_euler', fr, [tuple(r0), tuple(r0), (math.radians(-9), math.radians(4), r0.z), (math.radians(-9), math.radians(4), r0.z)])
    # men on the floor near the toe look up, then back away across the frame (side walks, staggered)
    for i, (y, d) in enumerate([(70, 4.0), (76, 3.5), (83, 2.0), (95, 5.0), (101, 3.0), (108, 4.5)]):
        p0 = (xc(y) + d, y, 0.02)
        f0 = F_(1.4) + i * 5
        if i % 2 == 0:
            stander(f'lk{i}', WK, p0, 90, frames=range(0, f0), seed=60 + i, tint=tintv(random.Random(i)))
            walker(f'run{i}', p0, (xc(y) - 12 - i, y - 5, 0.02), f0, f0 + 72, seed=60 + i, phase=i, frames=range(f0, N))
            # (the card for frames before f0 comes from the stander; walker covers f0..)
        else:
            worker_loop(f'lkw{i}', p0, 90, 'dig', seed=70 + i, frames=range(0, f0))
            walker(f'run{i}', p0, (xc(y) - 11 - i, y - 4, 0.02), f0, f0 + 72, seed=70 + i, phase=i + 2, frames=range(f0, N))
    floor_crowd(n=8, ys=(140, 300))


def shot_s04_05():
    setup_cut()
    shovels_cut()
    TA, TB, TC, TD = trains_cut()
    fr = list(range(N))
    y0 = 40
    move_train(TB, lambda f: y0 + 6.0 * ease_io(f / (N - 1)) * 1.0 + 2.6 * f / FPS, fr)
    sm_loco(TB, period=26, phase=0.0, n=9)
    sm_loco(TC, phase=0.4, n=4)
    o, z, _, _ = TRACKS['w1']
    def fn(f):
        yh = y0 + 2.6 * f / FPS - 10
        p = Vector((xc(yh) + o + 24, yh - 16, z + 22.0)) + drift(f, 0.02)
        t = Vector((xc(yh + 4) + o - 1, yh + 4, z - 0.5))
        return p, t, 40, (t - p).length, 9
    bake_camera(fn)
    # two men walk the berm beside the train (outer side), a third stands by the track
    walker('bw1', (xc(y0 - 26) + o + 2.4, y0 - 26, z), (xc(y0 - 8) + o + 2.4, y0 - 8, z), 0, N - 1, seed=81)
    walker('bw2', (xc(y0 - 31) + o + 3.0, y0 - 31, z), (xc(y0 - 14) + o + 3.0, y0 - 14, z), 0, N - 1, seed=82, phase=3)
    stander('bs', WK, (xc(y0 + 30) + o + 2.6, y0 + 30, z), 200, seed=83)
    crew_on(-1, 1, y0 - 34, 3, 84, drill=False)
    crew_on(-1, 1, y0 + 34, 3, 85, drill=True)
    walker('bw3', (xc(y0 + 20) + o + 2.8, y0 + 20, z), (xc(y0 + 4) + o + 2.8, y0 + 4, z), 0, N - 1, seed=86, phase=1)
    stander('bf', GF, (xc(y0 + 26) + o + 2.2, y0 + 26, z), 160, group='pb', seed=87, height=1.76)
    floor_crowd(n=10, ys=(80, 260))


# ------------------------------------------------------------------ SET 5
def setup_pay():
    aim_sun(16, 262, 3.6, (1.0, 0.80, 0.58))
    build_ground5()
    build_paycar()
    build_towns()
    haze('pay_haze', (-260, 60, -2), (260, 420, 120), 0.0022, col=(0.95, 0.92, 0.85))
    ee.volumetric_end = 500.0


def pay_lines(full=True):
    """GOLD: three gold-roll men; SILVER: a long line of West Indian workers that turns east along the car and runs on"""
    rp = random.Random(55)
    gx = WIN['GOLD']
    gold = [(GF, (gx, -2.15, 0.0), 0, 'f0'), (GK, (gx + 0.1, -2.95, 0.0), 0, 'k1'), (GF, (gx - 0.15, -3.75, 0.0), 0, 'f2')]
    for nm, foot, face, key in gold:
        stander(f'g_{key}', nm, foot, face + rp.uniform(-8, 8), seed=hash(key) & 0xff, height=1.76 if nm == GF else 1.75,
                tint=(1.0, 1.0, 1.0) if key != 'f2' else (0.95, 0.95, 0.92))
    sx = WIN['SILVER']
    pts = []
    for i in range(22 if full else 12):
        if i < 11:
            pts.append((sx + rp.uniform(-0.15, 0.15), -2.15 - 0.74 * i))
        else:
            pts.append((sx + 0.75 * (i - 10), -9.55 + rp.uniform(-0.15, 0.15) - 0.02 * (i - 10)))
    prev_cell = None
    for i, (x, y) in enumerate(pts):
        nxt = pts[i - 1] if i else (sx, 0.0)
        face = math.degrees(math.atan2(nxt[0] - x, nxt[1] - y))
        foot = (x, y, 0.0)
        tint = tintv(random.Random(100 + i))
        if i == 0:
            continue                                     # the man at the window: per shot
        grp = None
        r = rp.random()
        if r < 0.18:
            grp = 'pc'
        elif r < 0.3:
            grp = 'pd'
        alt = None
        if rp.random() < 0.45:              # turns to his neighbour, or looks round, at his own moment
            alt = (rp.choice(['pd', None, 'pc']), face + rp.choice([-70, 60, 110, -120]), rp.randrange(HH, N - HH, 2))
        c = stander(f's_{i}', WK, foot, face + rp.uniform(-10, 10), group=grp, tint=tint, seed=200 + i, alt=alt)
    return pts


def clerks():
    for nm, x in WIN.items():
        stander(f'clerk_{nm}', GK, (x + (0.1 if nm == 'GOLD' else -0.1), CAR_Y + 0.75, 1.0), 180, group='pa', seed=7 + len(nm),
                height=1.75)


def coins(nm, x, f0, f1):
    """a stack of silver coins pushed across the shelf from the clerk toward the man, then taken"""
    e = empty(f'coins_{nm}', (x, CAR_Y + 0.2, 1.71))
    for k in range(6):
        parent(cyl(f'coin_{nm}{k}', (0.03 * (k % 2), 0, 0.012 * k), 0.035, 0.011, M['silver' if nm == 'SILVER' else 'gold'], n=10), e)
    fr = [0, f0, f1, f1 + 6, f1 + 7, N - 1]
    bake_vec(e, 'location', fr, [(x, CAR_Y + 0.2, 1.71), (x, CAR_Y + 0.2, 1.71), (x + 0.05, CAR_Y - 0.36, 1.71),
                                 (x + 0.05, CAR_Y - 0.36, 1.71), (x + 0.05, CAR_Y - 0.36, -5), (x + 0.05, CAR_Y - 0.36, -5)])
    return e


def shot_s05_01():
    setup_pay()
    def fn(f):
        u = ease_io(body_t(f))
        p = Vector((lerp(-13.5, -10.0, u), lerp(-19.5, -15.5, u), 2.1)) + drift(f, 0.01)
        t = Vector((lerp(2.0, 2.4, u), -3.6, 2.2))
        return p, t, 32, (t - p).length, 8
    bake_camera(fn)
    pts = pay_lines()
    clerks()
    stander('s_0', WK, (pts[0][0], pts[0][1], 0.0), 0, group='pc', seed=300)
    for i in range(4):
        ico(f'fg_tuft{i}', (-9 + i * 1.3, -15 - i * 0.8, 0), 0.5, M['leaf'], sq=(1.2, 1, 1.4))


def shot_s05_02():
    setup_pay()
    def fn(f):
        u = ease_io(body_t(f))
        p = Vector((lerp(10.0, 8.8, u), lerp(-7.2, -6.6, u), 2.2)) + drift(f, 0.006)
        t = Vector((lerp(0.4, 1.0, u), CAR_Y - 0.4, 2.2))
        return p, t, 38, (Vector((3.0, -2.15, 1.2)) - p).length, 5.6
    bake_camera(fn)
    pay_lines(full=False)
    clerks()
    sx = WIN['SILVER']
    foot = (sx, -2.15, 0.0)
    fc, fg = F_(2.2), F_(3.0)
    c = Card('s_0', height=1.70, tint=(1, 1, 1), seed=300)
    for f in range(N):
        if f < fg:
            cell, fl, _ = pick(WK, 0, foot, cam_at(twos(f)), 'pc')
        else:
            cell, fl, _ = pick(WK, 0, foot, cam_at(twos(f)), 'pd')      # the open hand reaches for the coins
        c.set(f, WK, cell, fl, foot)
    coins('SILVER', sx, fc, fg)


def shot_s05_03():
    setup_pay()
    rp = random.Random(9)
    def fn(f):
        u = ease_io(body_t(f))
        p = Vector((-4, 8, 4.2)) + drift(f, 0.02)
        t = Vector((lerp(-46, 38, u), lerp(64, 58, u), lerp(11, 7, u)))
        return p, t, 32, (t - p).length, 11
    bake_camera(fn)
    # people in the silver-roll town: standing, talking, walking the lanes; one gold-roll man on a bungalow porch
    for i in range(16):
        x, y = rp.uniform(-75, -22), rp.uniform(42, 62)
        z = H5(x, y)
        if i % 4 == 0:
            walker(f'tw{i}', (x, y, z), (x + rp.choice([-1, 1]) * 8, y, H5(x + 8, y)), 0, N - 1, seed=500 + i, phase=i)
        else:
            stander(f'ts{i}', WK, (x, y, z), rp.uniform(0, 360), group=rp.choice([None, None, 'pd', 'pc']),
                    tint=tintv(rp), seed=500 + i)
    for i, (x, y, yaw) in enumerate([(-62, 52, 0.18), (-34, 50, 0.12), (-46, 68, 0.15), (-20, 66, 0.08)]):
        for k in range(2):                          # people on the galleries (the south side, toward the camera)
            lx = rp.uniform(-9, 9)
            ly = -(8.5 / 2 + 1.0)
            wx = x + lx * math.cos(yaw) - ly * math.sin(yaw)
            wy = y + lx * math.sin(yaw) + ly * math.cos(yaw)
            stander(f'gal{i}_{k}', WK, (wx, wy, H5(x, y) - 0.2 + 4.18), rp.uniform(150, 210), group=rp.choice([None, 'pd']),
                    tint=tintv(rp), seed=800 + 2 * i + k)
    worker_loop('gardener', (44.0, 41.0, H5(44, 41) + 0.05), 90, 'dig', seed=901)
    for i, (x, y) in enumerate([(22, 40.6), (45.5, 46.6)]):
        stander(f'porch{i}', GK if i == 0 else GF, (x + 1.5, y - 4.0, H5(x, y) + 1.5), 180, seed=600 + i,
                height=1.75)
    for i in range(3):
        x, y = rp.uniform(-12, 8), rp.uniform(18, 36)
        stander(f'road{i}', WK, (x, y, H5(x, y)), rp.uniform(0, 360), tint=tintv(rp), seed=700 + i)
    for i in range(3):
        palm(f'fgpalm{i}', (-14 + i * 22, 12 + i * 2), 0, 9 + i, 0.08, rp, dark=True)


# round 4 overrides (machines, light, soft dust, cameras): ep4/blender/set04_r4.py
exec(compile(open(os.path.join(HERE, 'set04_r4.py'), encoding='utf-8').read(), 'set04_r4.py', 'exec'), globals())
# round 5 overrides (the slide, bedded rock faces, dust, puddles, towns): ep4/blender/set04_r5.py
exec(compile(open(os.path.join(HERE, 'set04_r5.py'), encoding='utf-8').read(), 'set04_r5.py', 'exec'), globals())


# ================================================================== build + run
ee = sc.eevee
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
ee.taa_render_samples = int(os.environ.get('SAMPLES', '24'))
ee.use_gtao = True
ee.gtao_distance, ee.gtao_factor = 2.5, 1.2
ee.use_soft_shadows = True
ee.shadow_cube_size = '1024'
ee.shadow_cascade_size = '4096'
ee.use_shadow_high_bitdepth = True
ee.use_bloom = True
ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = 0.9, 0.05, 5.0
ee.use_volumetric_lights = True
ee.use_volumetric_shadows = False
ee.volumetric_tile_size = '8'
ee.volumetric_samples = 32
ee.volumetric_start = 1.0
sc.render.use_motion_blur = not os.environ.get('NOMB')
ee.motion_blur_shutter = 0.5
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = SCALE
sc.render.film_transparent = False

globals()['shot_' + CAMN]()
sway_fronds()
realise_all = lambda: [c.realise(cam_at) for c in CARDS]
realise_all()


def keyed_swaps(card):
    prev = None
    for f in sorted(card.fr):
        k = tuple(s[0] for s in card.fr[f])
        if prev is not None and k != prev:
            SWAPS.add(f)
            SWAPS.add(f + 1)
        prev = k


if MODE == 'move':
    for c in CARDS:
        keyed_swaps(c)
print('SET04', CAMN, 'frames', N, 'cards', len(CARDS), 'objects', len(bpy.data.objects), flush=True)
for l in LOG:
    print('SET04 LOG', l, flush=True)

lv = bpy.app.driver_namespace.get('look_v2')
if lv and os.environ.get('LOOK_V2'):
    sw = ['cardlight', 'levels', 'rim', 'contact', 'grade', 'key']
    if CAMN in ('s04_03',):
        sw.append('fgdark')
    try:
        lv['enable'](sw, mood='day')
    except Exception as e:
        print('look_v2 enable failed', e, flush=True)

TAG, PF_FRAMES = 'SET04', [HH, N - HH - 1]
exec(compile(open(os.path.join(HERE, 'preflight_cam.py'), encoding='utf-8').read(), 'preflight_cam.py', 'exec'), globals())
os.makedirs(OUT, exist_ok=True)
base_samples = ee.taa_render_samples


def render_frame(f, path):
    sc.frame_set(f)
    ee.taa_render_samples = 48 if (MODE == 'move' and f in SWAPS) else base_samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


if os.environ.get('PROFILE'):
    profile()
elif MODE == 'still':
    fr = os.environ.get('FRAMES')
    fl = [int(x) for x in fr.split(',')] if fr else [HH, N - HH - 1]
    for f in fl:
        render_frame(f, os.path.join(OUT, f'set04_{CAMN}_f{f:03d}.png'))
else:
    d = os.path.join(OUT, CAMN)
    os.makedirs(d, exist_ok=True)
    step = int(os.environ.get('STEP', '1'))
    t0 = time.time()
    for f in range(0, N, step):
        p = os.path.join(d, f'{f:04d}.png')
        if os.path.exists(p) and not os.environ.get('FORCE'):
            continue
        render_frame(f, p)
    print('SET04 move done', CAMN, round(time.time() - t0), 's', flush=True)
