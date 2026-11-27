# Havana Harbor, February 1898, with USS Maine at her buoy: the world set for Ep 1's closing tease ("a ship that blew up
# in Havana, Cuba") and for Ep 2 (the arrival, the night of February 15, the morning after). Built in the diorama style
# after the Flow plates ep1/flow/in/maine/m1..m6 and the 1898 photographs in ep2/img/archival (ch05_maine_at_anchor,
# ch05_morro_castle_havana); the ship is maine_ship.py.
# What the record gives (Sigsbee, The "Maine", 1899; research/sources/ep2_ia_sigsbee_the_maine_1899.txt):
#   moored to a buoy in the inner harbor, heading north-west toward the Machina (the naval sheers) on the city side;
#   "a dark, overcast night", hot, no wind; the Ward Line steamer City of Washington a short way astern; the Spanish
#   cruiser Alfonso XII to starboard; taps at 9:10, the explosion at 9:40 p.m., in the forward part of the ship.
# Layout (metres, the Maine amidships at the origin, +y north): Old Havana's waterfront down the west side (x ~ -400),
# the channel running out to the north-west between La Punta (west) and the Morro with its lighthouse (east), the
# Cabana ridge and Casablanca to the north, the open bay and Regla's low shore to the east and south.
#   blender -b --python havana.py -- <out_dir> [scale%] [mode]
#   mode: still (default)  one frame from camera $CAM (wide | quarter | bow | city | side | top), look $LOOK (day | night),
#                          $FLASH=0..1 puts the explosion at that stage (0.35 is the full burst)
#         plates           the six reference views (day wide, day side, night wide, night bow, night flash, night city)
#   $NO_MAINE=1 leaves the ship out (the city plate); $WRECK is reserved for Ep 2.
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp/havana'
SCALE = int(argv[1]) if len(argv) > 1 else 100
MODE = argv[2] if len(argv) > 2 else 'still'
LOOK_ = os.environ.get('LOOK', 'night')
CAMN = os.environ.get('CAM', 'wide')
FLASH = float(os.environ.get('FLASH', '-1'))
KIT = os.path.join(HERE, '..', '..', 'tests', 'blender_church')

# ---- the kit: helpers, light, sky and compositor from the church scene
saved = sys.argv
sys.argv = [sys.argv[0], '--', '/tmp/unused', 'lib']
PG = {'__file__': os.path.join(KIT, 'people_samples.py'), '__name__': 'people'}
try:
    exec(compile(open(PG['__file__'], encoding='utf-8').read(), PG['__file__'], 'exec'), PG)
except Exception as e:
    if type(e).__name__ != 'LibDone':
        raise
sys.argv = saved
CG = PG['G']
box, prism, mesh_from, ico, cyl, empty, mat, lin = (CG[k] for k in ('box', 'prism', 'mesh_from', 'ico', 'cyl', 'empty', 'mat', 'lin'))
sc = bpy.context.scene
KEEP = {'sun', 'cam', 'target', 'Human Armature', 'Human_Mesh'}
for ob in list(bpy.data.objects):
    if ob.name not in KEEP:
        bpy.data.objects.remove(ob, do_unlink=True)
CG['MOVERS'].clear()
FPS = 30
rnd = random.Random(1898)
NIGHT = LOOK_ == 'night'

# ---- palette (from the Flow plates): the same paint day and night; the night comes from the light
WATER, GLINT, GLINT_DK = ('#2c464c' if NIGHT else '#5f8e93'), '#dfe2d4', '#46717a'   # (the night water is painted darker: flat, unlit)
ROCK, ROCK_DK, STONE, STONE_DK = '#8f8a74', '#6f6b5c', '#cfc4ab', '#a79c86'
LAND, LAND_DK, HILL, HILL_FAR = '#7f8a4c', '#6c733c', '#7a9259', '#8c9a86'
WALLS = ['#e9dbb8', '#f2e6c6', '#d9b98a', '#d98b8c', '#c9bfa4', '#b9c4b4', '#e2c98f', '#cfc4ab']
ROOFS = ['#a79c86', '#8f3b2e', '#a85a44', '#8d8b84']
WIN, WOOD, WOOD_DK, IRON = '#3a3934', '#8a5a35', '#5a4130', '#2f2e2b'
DARK_HULL, STEAM_BUFF = '#3f454c', '#b69a66'
CLOUD = '#ece1c6'

_EM = {}


def emis(hexcol, strength):
    """a flat light: a lamp, a lit window, the burst"""
    k = (hexcol, strength)
    if k not in _EM:
        m = bpy.data.materials.new(f'em_{hexcol}_{strength}')
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        e = nt.nodes.new('ShaderNodeEmission')
        e.inputs['Color'].default_value = lin(hexcol)
        e.inputs['Strength'].default_value = strength
        o = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(e.outputs[0], o.inputs['Surface'])
        _EM[k] = m
    return _EM[k]


def glow(ob, hexcol, strength):
    ob.data.materials.clear()
    ob.data.materials.append(emis(hexcol, strength))
    ob.visible_shadow = False
    return ob


# ================================================================ the water: big flat facets, light and dark slivers
def facets(name, x0, x1, y0, y1, nx, ny, amp, col, seed, z=0.0):
    rr = random.Random(seed)
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            jx = rr.uniform(-0.35, 0.35) * (x1 - x0) / nx if 0 < i < nx else 0.0
            jy = rr.uniform(-0.35, 0.35) * (y1 - y0) / ny if 0 < j < ny else 0.0
            verts.append((x0 + (x1 - x0) * i / nx + jx, y0 + (y1 - y0) * j / ny + jy, z + rr.uniform(-amp, amp)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            if (i + j) % 2:
                faces += [(a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1)]
            else:
                faces += [(a, a + 1, a + nx + 1), (a + 1, a + nx + 2, a + nx + 1)]
    return mesh_from(name, verts, faces, col)


facets('water', -1400, 1400, -1400, 1400, 120, 120, 0.05 if NIGHT else 0.14, WATER, 1, z=-0.12)   # a windless night: nearly flat
facets('water_far', -16000, 16000, -16000, 16000, 48, 48, 0.4, WATER, 2, z=-0.6)
NEAR = facets('water_near', -330, 330, -330, 330, 150, 150, 0.0, WATER, 9, z=0.03)   # 4.4 m facets where the eye is
NFR = int(os.environ.get('N', '1'))                             # frames on the timeline (the water moves at 12 fps)
FRAME = int(os.environ.get('FRAME', '0'))
sc.frame_start, sc.frame_end = 0, max(1, NFR) - 1
drift = empty('water_drift', (0, 0, 0))
tex = bpy.data.textures.new('swell', 'CLOUDS')
tex.noise_scale, tex.noise_depth = (26.0 if NIGHT else 18.0), 1
dm = NEAR.modifiers.new('swell', 'DISPLACE')
dm.texture, dm.texture_coords, dm.texture_coords_object = tex, 'OBJECT', drift
dm.direction, dm.mid_level = 'Z', 0.5
dm.strength = 0.8 if NIGHT else 1.3                             # a windless night: a slow, oily heave
for f in range(max(1, NFR)):
    tq = math.floor(f / FPS * 12) / 12
    drift.location = (1.2 * tq, 0.5 * tq, 4.0 * tq)             # moving through the noise changes the pattern
    drift.keyframe_insert('location', frame=f)
if drift.animation_data:
    for fc in drift.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'


def slivers(name, n, col, seed, x0, x1, y0, y1, eye, kd=0.5, z=0.16):
    """long thin wedges on the water, like the plates' highlights, lying across the eye's line of sight"""
    rr = random.Random(seed)
    verts, faces = [], []
    for k in range(n):
        x, y = rr.uniform(x0, x1), rr.uniform(y0, y1)
        dv = Vector((x - eye[0], y - eye[1], 0))
        d = dv.length * kd + 6
        t = Vector((-dv.y, dv.x, 0)).normalized()               # across the view
        r = dv.normalized()
        Lg, w = rr.uniform(0.02, 0.05) * d, rr.uniform(0.004, 0.01) * d
        p = Vector((x, y, z))
        a = len(verts)
        verts += [tuple(p - t * Lg / 2), tuple(p + t * Lg / 2 + r * w * 0.2), tuple(p + t * Lg * 0.1 + r * w)]
        faces.append((a, a + 1, a + 2))
    return mesh_from(name, verts, faces, col)


# ================================================================ the land
def blob(name, loc, r, sq, col, seed, sub=2):
    return ico(name, loc, r, col, sub, sq, seed=seed)


# far hills round the bay (east and south), low and faceted
for k, (x, y, r, h) in enumerate(((2600, 900, 900, 0.16), (3100, -400, 1100, 0.13), (2300, -1900, 1000, 0.12), (900, -2900, 1200, 0.1),
                                  (-900, -3000, 1100, 0.11), (-2600, -1800, 1000, 0.13), (-3000, 200, 900, 0.12), (1700, 2300, 900, 0.14))):
    blob(f'hill{k}', (x, y, -20), r, (1.25, 1.0, h), HILL_FAR if k % 2 else HILL, 40 + k, sub=2)
# Regla's low shore across the bay to the south-east, and the bay's south shore
for k, (x, y, rx, ry) in enumerate(((1250, -700, 500, 260), (700, -1500, 700, 240), (-300, -1700, 700, 220), (1500, 300, 400, 300))):
    blob(f'shore{k}', (x, y, -3), 1.0, (rx, ry, 9), LAND, 60 + k, sub=2)
# the city's ground: a low shelf along the west side, rising a little inland
blob('city_ground', (-1250, -150, -14), 1.0, (880, 1500, 22), LAND_DK, 70, sub=3)
box('quay', -470, -900, -1.0, -392, 620, 2.2, STONE)
box('quay_face', -393, -900, -1.0, -390, 620, 2.25, STONE_DK)
# the channel's west bank up to La Punta, and its east bank: the Cabana ridge running out to the Morro
CH_W = [(-400, 620), (-560, 900), (-800, 1220), (-1050, 1480), (-1250, 1640)]
CH_E = [(60, 760), (-200, 1020), (-470, 1320), (-720, 1600), (-900, 1800)]
for k in range(len(CH_W) - 1):
    (x0, y0), (x1, y1) = CH_W[k], CH_W[k + 1]
    blob(f'wbank{k}', ((x0 + x1) / 2 - 120, (y0 + y1) / 2 + 20, -6), 1.0, (240, 230, 9), LAND_DK, 80 + k)
for k in range(len(CH_E) - 1):
    (x0, y0), (x1, y1) = CH_E[k], CH_E[k + 1]
    blob(f'cabana_ridge{k}', ((x0 + x1) / 2 + 150, (y0 + y1) / 2 + 150, -8), 1.0, (300, 260, 52), HILL, 90 + k, sub=3)
    blob(f'cabana_rock{k}', ((x0 + x1) / 2 + 40, (y0 + y1) / 2 + 40, -4), 1.0, (190, 150, 22), ROCK, 95 + k)
blob('casablanca_hill', (420, 980, -10), 1.0, (420, 330, 60), HILL, 99, sub=3)
blob('east_shore', (760, 520, -4), 1.0, (380, 300, 14), LAND, 100)


def oriented_box(name, p0, p1, w, z0, z1, col):
    """a wall or block from p0 to p1 (xy), w thick"""
    p0, p1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
    d = p1 - p0
    ob = box(name, 0, -w / 2, z0, d.length, w / 2, z1, col)
    ob.location = p0
    ob.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    return ob


LAMPS = []                                                      # (world xyz, kind): made into small lights at night

# the Cabana fortress: a long stone wall along the ridge top, with bastions
for k in range(len(CH_E) - 1):
    (x0, y0), (x1, y1) = CH_E[k], CH_E[k + 1]
    a, b = (x0 + 120, y0 + 130), (x1 + 120, y1 + 130)
    oriented_box(f'cabana_wall{k}', a, b, 16, 30, 44, STONE)
    oriented_box(f'cabana_scarp{k}', (a[0] - 8, a[1] - 9), (b[0] - 8, b[1] - 9), 10, 20, 36, STONE_DK)
    if k % 2 == 0:
        LAMPS.append(((a[0] - 9, a[1] - 10, 45), 'far'))
# Casablanca: a few houses at the water's edge under the ridge
for k in range(9):
    x, y = 150 + k * 34 + rnd.uniform(-6, 6), 705 + rnd.uniform(-10, 14)
    h = rnd.uniform(5, 9)
    box(f'casab{k}', x - 9, y - 7, 0.5, x + 9, y + 7, h, rnd.choice(WALLS))
    box(f'casabr{k}', x - 9.5, y - 7.5, h, x + 9.5, y + 7.5, h + 0.6, rnd.choice(ROOFS))
    if k % 2:
        LAMPS.append(((x, y - 7.4, 3.0), 'win'))
# the Morro: a rocky headland at the mouth, the castle's sloping walls, the tall round lighthouse at its tip
MX, MY = -930, 1850
blob('morro_rock', (MX + 40, MY - 20, -6), 1.0, (190, 150, 30), ROCK, 110, sub=3)
blob('morro_rock2', (MX - 60, MY + 30, -4), 1.0, (90, 80, 16), ROCK_DK, 111)
for k, (dx, dy, w, d, z0, z1) in enumerate(((60, -10, 150, 90, 14, 34), (20, 10, 90, 70, 30, 42), (110, -30, 60, 60, 20, 38))):
    box(f'morro_wall{k}', MX + dx - w / 2, MY + dy - d / 2, z0, MX + dx + w / 2, MY + dy + d / 2, z1, STONE if k != 1 else STONE_DK)
cyl('morro_light', (MX - 40, MY + 10, 16), (MX - 40, MY + 10, 52), 5.2, 3.6, STONE, n=14)
cyl('morro_gallery', (MX - 40, MY + 10, 52), (MX - 40, MY + 10, 53.2), 5.0, 5.0, STONE_DK, n=14)
cyl('morro_lantern', (MX - 40, MY + 10, 53.2), (MX - 40, MY + 10, 57.5), 2.6, 2.6, WIN, n=10)
cyl('morro_cap', (MX - 40, MY + 10, 57.5), (MX - 40, MY + 10, 60.0), 2.9, 0.4, IRON, n=10)
LAMPS.append(((MX - 40, MY + 10, 55.3), 'beacon'))
# La Punta: the low fort on the west side of the mouth
box('punta', -1330, 1640, 0, -1250, 1710, 11, STONE)
box('punta2', -1310, 1655, 11, -1270, 1695, 15, STONE_DK)

# ---- Old Havana: two- and three-storey stone blocks with flat roofs along the quay, taller ones behind, domes and
# bell towers on the skyline, sheds and the Machina (the naval sheers) on the waterfront
TRIM = '#f2e6c6'


def block(name, x0, y0, w, d, h, wall, roof, detail=True):
    """a Havana block, its front facing +x toward the harbor: a ground-floor arcade (portales), tall shuttered windows,
    cornice lines, an iron balcony, and either a flat roof behind a parapet or a low tiled one"""
    box(name, x0, y0, 0.0, x0 + w, y0 + d, h, wall)
    floors = max(1, int(h // 4.2))
    fh = h / floors
    xf = x0 + w
    if detail and rnd.random() < 0.3:
        prism(name + '_tiles', [(x0 - 0.5, h), (x0 + w / 2, h + 2.4), (x0 + w + 0.5, h)], y0 - 0.4, y0 + d + 0.4, rnd.choice(('#8f3b2e', '#a85a44')))
    else:
        box(name + '_par', x0 - 0.3, y0 - 0.3, h, x0 + w + 0.3, y0 + d + 0.3, h + 0.9, roof)
        if detail:
            box(name + '_cor', xf, y0 - 0.3, h - 0.25, xf + 0.5, y0 + d + 0.3, h + 0.15, TRIM)
    n = max(2, int(d // 4.5))
    arcade = detail and floors > 1 and rnd.random() < 0.65
    for fl in range(floors):
        z0 = fl * fh
        if detail and fl:
            box(f'{name}_band{fl}', xf, y0, z0 - 0.12, xf + 0.22, y0 + d, z0 + 0.12, TRIM)
        for k in range(n):
            y = y0 + (k + 0.5) * d / n
            if fl == 0 and arcade:                               # an arch: a tall dark opening with a narrower head
                hw_ = d / n * 0.34
                box(f'{name}_a{k}', xf - 0.05, y - hw_, 0.2, xf + 0.07, y + hw_, fh * 0.66, WIN)
                box(f'{name}_ah{k}', xf - 0.05, y - hw_ * 0.62, fh * 0.66, xf + 0.07, y + hw_ * 0.62, fh * 0.82, WIN)
                if rnd.random() < 0.3:
                    LAMPS.append(((xf + 0.14, y, fh * 0.4), 'win'))
                continue
            box(f'{name}_w{fl}{k}', xf - 0.05, y - 0.62, z0 + fh * 0.22, xf + 0.06, y + 0.62, z0 + fh * 0.8, WIN)
            if detail and rnd.random() < 0.5:                    # a shutter standing open
                box(f'{name}_sh{fl}{k}', xf + 0.02, y + 0.62, z0 + fh * 0.22, xf + 0.1, y + 1.05, z0 + fh * 0.8, rnd.choice(('#6c733c', '#4f7b7d', '#8a5a35')))
            if rnd.random() < 0.2:
                LAMPS.append(((xf + 0.14, y, z0 + fh * 0.5), 'win'))
        if detail and fl == 1 and rnd.random() < 0.6:            # the long iron balcony of the first floor
            box(f'{name}_bal', xf, y0 + 0.6, z0 + fh * 0.1, xf + 1.1, y0 + d - 0.6, z0 + fh * 0.16, STONE_DK)
            box(f'{name}_balr', xf + 1.03, y0 + 0.6, z0 + fh * 0.16, xf + 1.09, y0 + d - 0.6, z0 + fh * 0.16 + 0.95, IRON)
            for q in range(int(d // 1.4)):
                box(f'{name}_balp{q}', xf + 1.03, y0 + 0.7 + q * 1.4, z0 + fh * 0.16, xf + 1.08, y0 + 0.76 + q * 1.4, z0 + fh * 0.16 + 0.95, IRON)


y = -880.0
k = 0
while y < 600:
    d, w, h = rnd.uniform(16, 34), rnd.uniform(18, 30), rnd.choice((8.5, 9.5, 12.5, 13.5, 13.5, 17.0))
    block(f'front{k}', -470 - w, y, w, d, h, rnd.choice(WALLS), rnd.choice(ROOFS))
    y += d + rnd.choice((0.0, 0.0, 2.5, 7.0))
    k += 1
for row, (xr, hb) in enumerate(((-540, 15), (-610, 19), (-700, 22))):
    y = -900.0
    k = 0
    while y < 640:
        d, w, h = rnd.uniform(20, 42), rnd.uniform(24, 40), hb + rnd.uniform(-3, 5)
        block(f'back{row}_{k}', xr - w, y, w, d, h, rnd.choice(WALLS), rnd.choice(ROOFS), detail=(row == 0))
        y += d + rnd.choice((0.0, 3.0, 9.0))
        k += 1
# domes and bell towers (the cathedral's two towers, San Francisco's tall tower, church domes)
for k, (x, y, kind, h) in enumerate(((-560, 330, 'tower', 40), (-575, 300, 'tower', 34), (-520, -40, 'tower', 44), (-640, 120, 'dome', 30),
                                    (-600, -330, 'dome', 28), (-690, -560, 'tower', 36), (-560, -700, 'dome', 26), (-720, 480, 'tower', 32))):
    if kind == 'tower':
        box(f'tower{k}', x - 5, y - 5, 0, x + 5, y + 5, h, STONE)
        box(f'tower{k}_belfry', x - 4, y - 4, h, x + 4, y + 4, h + 6, STONE_DK)
        box(f'tower{k}_bell', x + 3.9, y - 1.5, h + 1.2, x + 4.1, y + 1.5, h + 4.6, WIN)
        cyl(f'tower{k}_cap', (x, y, h + 6), (x, y, h + 11), 4.6, 0.3, ROOFS[1], n=4)
    else:
        box(f'dome{k}_drum', x - 9, y - 9, 0, x + 9, y + 9, h * 0.62, STONE)
        cyl(f'dome{k}_ring', (x, y, h * 0.62), (x, y, h * 0.75), 8.0, 8.0, STONE_DK, n=12)
        ob = blob(f'dome{k}', (x, y, h * 0.75), 1.0, (8.0, 8.0, 8.5), ROOFS[0], 130 + k)
        cyl(f'dome{k}_lantern', (x, y, h * 0.75 + 7.5), (x, y, h * 0.75 + 11.5), 1.3, 1.0, STONE, n=8)
# wharf sheds along the quay, and the Machina: tall sheer-legs for masting ships, the landmark the Maine headed toward
for k, y in enumerate((-640, -470, -250, -60, 330, 480)):
    box(f'shed{k}', -462, y, 2.2, -404, y + 70, 9.5, WALLS[7])
    prism(f'shed{k}_roof', [(-464, 9.5), (-433, 14.5), (-402, 9.5)], y - 1, y + 71, ROOFS[3])
    LAMPS.append(((-401.5, y + 35, 6.0), 'quay'))
MAC = Vector((-396, 150, 2.2))
for s in (-1, 1):
    cyl(f'machina_leg{s}', (MAC.x - 8, MAC.y + s * 11, 2.2), (MAC.x + 9, MAC.y, 44), 0.9, 0.6, WOOD, n=6)
cyl('machina_back', (MAC.x - 34, MAC.y, 2.2), (MAC.x + 9, MAC.y, 44), 0.6, 0.45, WOOD_DK, n=6)
cyl('machina_fall', (MAC.x + 9, MAC.y, 44), (MAC.x + 9, MAC.y, 20), 0.12, 0.12, IRON, n=4)
box('machina_base', MAC.x - 40, MAC.y - 16, 0, MAC.x + 2, MAC.y + 16, 2.3, STONE_DK)
for k in range(26):                                             # quay lamps
    LAMPS.append(((-394, -860 + k * 57 + rnd.uniform(-8, 8), 5.2), 'quay'))
# the Castillo de la Real Fuerza at the north end of the quay: a low square star fort with a round watchtower
FX0, FY0 = -462.0, 545.0
box('fuerza', FX0, FY0, 2.2, FX0 + 46, FY0 + 46, 10.5, STONE)
box('fuerza_par', FX0 - 0.5, FY0 - 0.5, 10.5, FX0 + 46.5, FY0 + 46.5, 11.6, STONE_DK)
for k, (cx, cy) in enumerate(((FX0, FY0), (FX0 + 46, FY0), (FX0, FY0 + 46), (FX0 + 46, FY0 + 46))):
    ob = box(f'fuerza_bastion{k}', -9, -9, 2.2, 9, 9, 9.6, STONE_DK)
    ob.location = (cx, cy, 0); ob.rotation_euler = (0, 0, math.pi / 4)
cyl('fuerza_tower', (FX0 + 40, FY0 + 6, 10.5), (FX0 + 40, FY0 + 6, 24), 3.4, 3.0, STONE, n=12)
cyl('fuerza_tower_cap', (FX0 + 40, FY0 + 6, 24), (FX0 + 40, FY0 + 6, 27.5), 3.3, 0.4, ROOFS[1], n=12)
cyl('fuerza_vane', (FX0 + 40, FY0 + 6, 27.5), (FX0 + 40, FY0 + 6, 30.0), 0.18, 0.12, IRON, n=4)
LAMPS.append(((FX0 + 46.6, FY0 + 23, 6.0), 'quay'))
# the wharves: timber piers running out from the quay, a shed on each, piles under them
PIERS = []
for k, (y, Lp) in enumerate(((-600, 85), (-410, 70), (-205, 95), (15, 75), (245, 60), (415, 80))):
    box(f'pier{k}', -392, y, 1.5, -392 + Lp, y + 14, 2.2, WOOD)
    for q in range(int(Lp // 9) + 1):
        for sy in (0.6, 13.4):
            cyl(f'pier{k}pile{q}{sy}', (-392 + q * 9, y + sy, -1.5), (-392 + q * 9, y + sy, 1.6), 0.35, 0.35, WOOD_DK, n=5)
    box(f'pier{k}shed', -386, y + 2.5, 2.2, -392 + Lp * 0.6, y + 11.5, 6.6, WALLS[7])
    prism(f'pier{k}roof', [(0, 6.6), (4.5, 9.0), (9, 6.6)], 0, Lp * 0.6 - 6, ROOFS[3]).location = (0, 0, 0)
    ob = bpy.data.objects[f'pier{k}roof']
    ob.rotation_euler = (0, 0, -math.pi / 2); ob.location = (-386, y + 11.5, 0)
    LAMPS.append(((-392 + Lp - 1.0, y + 7, 5.0), 'quay'))
    PIERS.append((y, Lp))
# palms on the quay and the Prado end
for k in range(16):
    x, y = -400 - rnd.uniform(0, 8), -800 + k * 88 + rnd.uniform(-20, 20)
    cyl(f'palm{k}', (x, y, 2.2), (x + rnd.uniform(-1, 1), y, 13), 0.35, 0.25, WOOD_DK, n=5)
    blob(f'palmtop{k}', (x, y, 13.5), 1.0, (4.2, 4.2, 1.8), LAND_DK, 160 + k, sub=1)


# ================================================================ shipping
def steamer(name, Ls, Bs, loc, rz, hull=DARK_HULL, upper=WALLS[1], funnels=1, masts=2, fcol=STEAM_BUFF, lamp=True):
    """a plain steamer or cruiser as a background shape: hull, deckhouse, funnel(s), pole masts; bow toward local +x"""
    root = empty(name, (0, 0, 0))
    secs = []
    for f in (0.0, 0.03, 0.1, 0.25, 0.5, 0.75, 0.9, 0.97, 1.0):
        x = -Ls / 2 + f * Ls
        h = Bs / 2 * (math.sqrt(max(0.0, 1 - ((0.25 - f) / 0.26) ** 2)) if f < 0.25 else 1.0 if f < 0.7 else max(0.08, 1 - ((f - 0.7) / 0.3) ** 1.8))
        zd = 4.2 + 1.2 * max(0.0, (f - 0.75) / 0.25) ** 2
        secs.append([(x, -h, zd), (x, -h * 0.95, 0.0), (x, 0, -3.0), (x, h * 0.95, 0.0), (x, h, zd)])
    n = 5
    verts = [v for s in secs for v in s]
    faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(secs) - 1) for i in range(n - 1)]
    mesh_from(name + '_hull', verts, faces, hull, parent=root)
    mesh_from(name + '_deck', [p for s in secs for p in (s[0], s[-1])], [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(len(secs) - 1)],
              '#9c8f73', parent=root)
    box(name + '_house', -Ls * 0.22, -Bs * 0.32, 4.2, Ls * 0.2, Bs * 0.32, 7.4, upper, parent=root)
    box(name + '_bridge', Ls * 0.1, -Bs * 0.4, 7.4, Ls * 0.17, Bs * 0.4, 9.8, upper, parent=root)
    for k in range(funnels):
        x = -Ls * 0.04 + (k - (funnels - 1) / 2) * Ls * 0.1
        cyl(f'{name}_funnel{k}', (x, 0, 7.4), (x - 0.8, 0, 7.4 + Ls * 0.13), Ls * 0.017, Ls * 0.017, fcol, n=10, parent=root)
        cyl(f'{name}_ftop{k}', (x - 0.8, 0, 7.4 + Ls * 0.13), (x - 0.88, 0, 7.4 + Ls * 0.145), Ls * 0.0175, Ls * 0.0175, IRON, n=10, parent=root)
    tops = []
    for k in range(masts):
        x = -Ls * 0.36 + k * (Ls * 0.72 / max(1, masts - 1))
        cyl(f'{name}_mast{k}', (x, 0, 4.2), (x - 1.2, 0, 4.2 + Ls * 0.27), 0.3, 0.14, WOOD, n=5, parent=root)
        cyl(f'{name}_yard{k}', (x - 0.6, -Bs * 0.45, 4.2 + Ls * 0.17), (x - 0.6, Bs * 0.45, 4.2 + Ls * 0.17), 0.1, 0.1, WOOD, n=4, parent=root)
        tops.append(Vector((x - 0.9, 0, 4.2 + Ls * 0.2)))
    root.location = loc
    root.rotation_euler = (0, 0, rz)
    bpy.context.view_layer.update()
    if lamp:
        LAMPS.append((tuple(root.matrix_world @ tops[0]), 'mast'))
        for k in range(5):
            LAMPS.append((tuple(root.matrix_world @ Vector((-Ls * 0.18 + k * Ls * 0.085, Bs * 0.33 * (1 if k % 2 else -1), 6.0))), 'win'))
    return root


HEAD = math.radians(135.0)                                      # the Maine's heading that night: north-west, toward the Machina
BOW = Vector((math.cos(HEAD), math.sin(HEAD), 0))
STBD = Vector((math.sin(HEAD), -math.cos(HEAD), 0))             # her starboard side faces north-east
# the City of Washington (Ward Line), "a short distance astern, or nearly astern"; the Alfonso XII to starboard
steamer('city_of_washington', 96, 11.6, tuple(-BOW * 215 + STBD * 28), HEAD + math.radians(8), hull=DARK_HULL, funnels=1, masts=2)
steamer('alfonso_xii', 85, 13.2, tuple(STBD * 235 + BOW * 60), HEAD - math.radians(20), hull='#e9e4d6', upper='#e9e4d6', funnels=2, masts=3)
steamer('legazpi', 60, 9.0, tuple(STBD * 330 - BOW * 90), HEAD + math.radians(30), hull=DARK_HULL, funnels=1, masts=2)
for k, (x, y, rz) in enumerate(((-300, -420, 1.4), (-330, 420, 1.7), (520, -260, 0.3), (380, 430, 2.4), (-250, -780, 1.5))):
    steamer(f'coaster{k}', rnd.uniform(34, 52), 7.5, (x, y, 0), rz, funnels=1, masts=2)

for k, (y, Lp) in enumerate(PIERS):                             # schooners and lighters lying at the wharves
    if k % 2 == 0:
        steamer(f'schooner{k}', rnd.uniform(26, 34), 6.4, (-392 + Lp * 0.55, y - 9, 0), math.pi + rnd.uniform(-0.05, 0.05), hull=rnd.choice((DARK_HULL, '#5a4130', '#e9e4d6')),
                upper='#b9a987', funnels=0, masts=2, lamp=False)
    box(f'lighter{k}', -392 + Lp * 0.2, y + 15.5, -0.4, -392 + Lp * 0.2 + 20, y + 21.5, 1.3, rnd.choice(('#5a4130', DARK_HULL)))
    box(f'lighter{k}_load', -392 + Lp * 0.2 + 3, y + 16.5, 1.3, -392 + Lp * 0.2 + 15, y + 20.5, 2.6, rnd.choice(('#cbb98c', '#8a5a35')))
MS = {'__name__': 'maine_ship', 'box': box, 'cyl': cyl, 'ico': ico, 'mesh_from': mesh_from, 'empty': empty, 'mat': mat, 'lin': lin}
exec(compile(open(os.path.join(HERE, 'maine_ship.py'), encoding='utf-8').read(), os.path.join(HERE, 'maine_ship.py'), 'exec'), MS)
M = None
if not os.environ.get('NO_MAINE'):
    M = MS['build_maine']('maine', night=NIGHT)
    M['root'].rotation_euler = (0, 0, HEAD)
    bpy.context.view_layer.update()
    MW = M['root'].matrix_world.copy()
    for p, kind in M['lamps']:
        LAMPS.append((tuple(MW @ Vector(p)), 'ship_' + kind))
    # the mooring buoy ahead of the bow, and the chain from the starboard hawse down to it
    BUOY = BOW * (M['L'] / 2 + 20) + STBD * 3
    cyl('buoy', (BUOY.x, BUOY.y, -0.6), (BUOY.x, BUOY.y, 1.0), 1.7, 1.7, IRON, n=12)
    cyl('buoy_top', (BUOY.x, BUOY.y, 1.0), (BUOY.x, BUOY.y, 1.6), 1.7, 0.5, '#55534c', n=12)
    hawse = MW @ M['hawse']
    pts = [hawse.lerp(Vector((BUOY.x, BUOY.y, 1.6)), u) + Vector((0, 0, -1.2 * math.sin(math.pi * u))) for u in [i / 14 for i in range(15)]]
    for k in range(14):
        cyl(f'chain{k}', pts[k], pts[k + 1], 0.05, 0.05, IRON, n=4)

# ================================================================ cameras (presets; Ep 2 adds its own)
cam, tgt = sc.camera, bpy.data.objects['target']
for ob in (cam, tgt):
    ob.animation_data_clear()
cam.data.clip_start, cam.data.clip_end = 0.3, 40000
cam.data.dof.use_dof = False
CAMS = {   # name: (position, look-at, lens)
    'wide': (BOW * 135 + STBD * 105 + Vector((0, 0, 4.0)), BOW * 4 + Vector((0, 0, 11.5)), 45),       # off the starboard bow (m1, m5)
    'quarter': (-BOW * 190 + STBD * 120 + Vector((0, 0, 7.0)), BOW * 40 + Vector((0, 0, 12.0)), 35),  # from astern: the city and the Morro light beyond
    'bow': (BOW * 82 + STBD * 20 + Vector((0, 0, 1.3)), BOW * 22 + Vector((0, 0, 13.0)), 24),         # low under the bow (m3)
    'side': (STBD * 200 + Vector((0, 0, 9.0)), Vector((0, 0, 12.0)), 55),                              # square on the starboard side (m4)
    'city': (Vector((330, -250, 6.0)), Vector((-520, 420, 14.0)), 35),                                  # the waterfront and the Morro (m6)
    'quay': (Vector((-235, 40, 4.0)), Vector((-470, 190, 11.0)), 32),                                   # close on the wharves and the Machina
    'top': (Vector((0, 200, 2600)), Vector((0, 200, 0)), 28),                                          # the layout from above
}


def set_cam(name):
    pos, look, lens = CAMS[name]
    cam.location, tgt.location, cam.data.lens = pos, look, lens
    return pos


EYE = set_cam(CAMN)

# ================================================================ light: day, or the dark overcast night of February 15
so = bpy.data.objects['sun']
w = sc.world.node_tree
rmp = [n for n in w.nodes if n.type == 'VALTORGB'][0]
if NIGHT:
    _d = (CAMS[CAMN][1] - EYE); _d.z = 0; _d.normalize()         # the overcast's glow falls on the side the eye sees
    so.rotation_euler = Vector((_d.x, _d.y, -0.5)).normalized().to_track_quat('-Z', 'Y').to_euler()
    so.data.energy = 1.9                                       # no moon: only the glow of the overcast, from above
    so.data.color = (0.55, 0.72, 0.8)
    so.data.angle = math.radians(40)
    rmp.color_ramp.elements[0].color = lin('#1f3038')
    rmp.color_ramp.elements[1].color = lin('#2e4046')
    # the overcast: long faceted banks in two darks with paler rifts low down, and the town's glow under them
    rs = random.Random(215)
    for k in range(22):
        an = k * 2 * math.pi / 22 + rs.uniform(-0.12, 0.12)
        tier = k % 3
        dist = 9000 + rs.uniform(-800, 800)
        z = (700, 1900, 3400)[tier] + rs.uniform(-200, 300)
        ob = ico(f'ncloud{k}', (0, 0, 0), 1.0, '#000000', 2, ((2600, 3400, 4200)[tier] * rs.uniform(0.8, 1.2), 500, (260, 420, 620)[tier] * rs.uniform(0.8, 1.25)), seed=300 + k)
        ob.location = (dist * math.cos(an), dist * math.sin(an), z)
        ob.rotation_euler = (0, 0, an + math.pi / 2)
        glow(ob, ('#33484d', '#1a2a31', '#16242b')[tier] if k % 5 else '#3d5357', 1.0)
    for k, (cx, cy, wd) in enumerate(((-2600, 300, 2600), (-1800, -1500, 1800))):   # lamplight caught on the low cloud over the city
        ob = ico(f'cityglow{k}', (0, 0, 0), 1.0, '#000000', 2, (wd, 500, 150), seed=340 + k)
        ob.location = (cx * 3.2, cy * 3.2, 620)
        ob.rotation_euler = (0, 0, math.atan2(cy, cx) + math.pi / 2)
        glow(ob, '#4a5248', 1.0)
else:
    so.rotation_euler = Vector((0.15, -0.7, -0.62)).normalized().to_track_quat('-Z', 'Y').to_euler()
    so.data.energy = 5.2
    so.data.color = (1.0, 0.93, 0.8)
    FX = {'sc': sc, 'lin': lin, '__name__': 'fx'}
    exec(compile(open(os.path.join(HERE, 'fx.py'), encoding='utf-8').read(), os.path.join(HERE, 'fx.py'), 'exec'), FX)
    CM = FX['soft_mat']('cloud', '#f6efdc', '#aab4b0', lo=0.15, hi=1.25, feather=0.6, shadows=False)
    for ci, (cx, cy, cz, cw) in enumerate(((-2600, 2200, 700, 420), (900, 3400, 900, 520), (3400, 1200, 760, 460), (2600, -2600, 820, 500),
                                           (-600, -3600, 880, 520), (-3600, -600, 760, 440))):
        FX['bank'](f'cl{ci}', (cx, cy, cz), cw * 2.0, CM, seed=ci + 21, n=3, height=cw * 0.42)

# water highlights, laid out for the eye that looks at them
if NIGHT:
    glow(slivers('glints_dk', 200, '#3c5c60', 6, -500, 500, -500, 500, EYE), '#2f4a50', 0.5)
    glow(slivers('glints_lt', 120, '#3c5c60', 7, -500, 500, -500, 500, EYE), '#3c5c60', 0.7)
else:
    slivers('glints', 300, GLINT, 3, -600, 600, -600, 600, EYE)
    slivers('glints_dk', 240, GLINT_DK, 4, -600, 600, -600, 600, EYE)

# ---- the night's lamps: small flat lights, each with a long quiet reflection drawn toward the eye
LAMP_SPEC = {'ship_port': ('#dfb43a', 5, 0.17, 26), 'ship_deck': ('#f2e6c6', 4, 0.2, 22), 'ship_mast': ('#f6f0dc', 8, 0.26, 0),
             'mast': ('#f2e6c6', 9, 0.4, 0), 'win': ('#dfb43a', 6, 0.55, 0), 'quay': ('#dfb43a', 7, 0.7, 60), 'far': ('#dfb43a', 5, 1.4, 0),
             'beacon': ('#f6f0dc', 14, 1.1, 240)}
if NIGHT:
    verts = {}
    for i, (p, kind) in enumerate(LAMPS):
        if kind == 'ship_port' and rnd.random() < 0.55:          # most of the ship is dark after taps
            continue
        colr, st, r, refl = LAMP_SPEC[kind]
        p = Vector(p)
        d = (p - EYE).length
        rr_ = r * max(1.0, d / 260.0)                           # far lamps are drawn a little larger so they still read
        glow(ico(f'lamp{i}', tuple(p), rr_, colr, 1), colr, st)
        if refl and os.environ.get('DRAWN_REFL') and rnd.random() < (1.0 if kind != 'ship_port' else 0.7):
            v = (Vector((EYE.x, EYE.y, 0)) - Vector((p.x, p.y, 0)))
            dist = v.length
            v.normalize()
            t = Vector((-v.y, v.x, 0))
            foot = Vector((p.x, p.y, 0.2)) + v * (1.5 + p.z * 0.9)
            Lr, wr = refl * (0.6 + 0.4 * rnd.random()), 0.3 * min(2.5, max(0.5, dist / 170.0))
            key = (colr, kind)
            vs = verts.setdefault(key, [])
            for a_, b_ in ((0.0, 0.42), (0.5, 0.74), (0.8, 1.0)):   # broken into dashes, like the plates
                q0, q1 = foot + v * Lr * a_, foot + v * Lr * b_
                vs.append([q0 - t * wr, q0 + t * wr, q1 + t * wr * 0.7, q1 - t * wr * 0.7])
    for k, ((colr, kind), quads) in enumerate(verts.items()):
        vv = [tuple(p) for q in quads for p in q]
        ob = mesh_from(f'refl{k}', vv, [(4 * j, 4 * j + 1, 4 * j + 2, 4 * j + 3) for j in range(len(quads))], colr)
        glow(ob, colr, min(1.6, LAMP_SPEC[kind][1] * 0.3))

# ================================================================ the explosion (FLASH = its stage, 0 to 1; 0.35 is the full burst)
if FLASH >= 0 and M:
    C = MW @ Vector((M['fx'](0.82), 0.0, 6.0))                  # in the forward third, where the magazines were
    u = min(1.0, FLASH / 0.35)
    R = 2.5 + 10.5 * (1 - (1 - u) ** 2.2)
    TO_EYE = (EYE - C).normalized()
    rr = random.Random(15)

    def burst(name, r, col, st, seed, spike, push=0.0):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        r2 = random.Random(seed)
        for v in bm.verts:
            k = 0.72 + (spike * (0.35 + r2.random()) if r2.random() < 0.34 else -0.1 * r2.random())
            v.co = Vector((v.co.x * k, v.co.y * k, (v.co.z * 0.5 + 0.5) * k * 1.5 - 0.15)) * r
        ob = CG['obj_from_bm'](name, bm, col)
        ob.location = C + TO_EYE * push
        return glow(ob, col, st)
    burst('burst_o', R, '#d4732c', 1.5, 1, 1.0)                # layered toward the eye, like cut paper
    burst('burst_m', R * 0.7, '#dfb43a', 2.0, 2, 0.9, push=R * 1.3)
    burst('burst_c', R * 0.42, '#f2e6c6', 3.0, 3, 0.8, push=R * 2.4)
    for k in range(26):                                         # fragments: small angular shapes thrown out and up
        a, el = rr.uniform(0, 2 * math.pi), rr.uniform(0.25, 1.35)
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))) * R * rr.uniform(1.05, 1.9)
        glow(ico(f'frag{k}', tuple(C + d), rr.uniform(0.5, 1.5), '#d4732c', 1, (1.6, 0.6, 0.9), seed=k), '#dfb43a' if k % 3 else '#d4732c', 2.0)
    for k in range(7):                                          # dark angular smoke heaping above
        a = rr.uniform(0, 2 * math.pi)
        p = C - TO_EYE * R * 1.2 + Vector((math.cos(a) * R * 0.8, math.sin(a) * R * 0.8, R * rr.uniform(1.0, 1.9)))
        ico(f'smoke{k}', tuple(p), R * rr.uniform(0.45, 0.75), '#2b2630', 1, (1.2, 1.2, 0.9), seed=30 + k)
    ld = bpy.data.lights.new('flash', 'POINT')
    ld.energy, ld.color, ld.shadow_soft_size = 1.0e6 * u, (1.0, 0.72, 0.38), 6.0
    lo = bpy.data.objects.new('flash', ld)
    sc.collection.objects.link(lo)
    lo.location = C + Vector((0, 0, 14))
    lo.data.use_custom_distance = False
    ld.specular_factor = 0.12                                  # (the mirror water would throw back a white glare)
    # the burst on the water: broken warm wedges toward the eye
    v = (Vector((EYE.x, EYE.y, 0)) - Vector((C.x, C.y, 0))).normalized()
    t = Vector((-v.y, v.x, 0))
    quads = []
    for k in range(22):
        q = Vector((C.x, C.y, 0.22)) + v * (8 + rr.uniform(0, 1) ** 1.3 * 85) + t * rr.uniform(-1, 1) * 22
        Lw, ww = rr.uniform(6, 22), rr.uniform(0.5, 1.6)
        quads.append(([q - t * Lw / 2, q + t * Lw / 2, q + t * Lw * 0.15 + v * ww * 2], '#f2e6c6' if k % 4 == 0 else '#dfb43a' if k % 2 else '#d4732c'))
    for colr in ('#f2e6c6', '#dfb43a', '#d4732c'):
        tri = [q for q, c in quads if c == colr]
        ob = mesh_from('flash_water' + colr, [tuple(p) for q in tri for p in q], [(3 * j, 3 * j + 1, 3 * j + 2) for j in range(len(tri))], colr)
        glow(ob, colr, 1.8 * u)

# ================================================================ the finishing pass
LK = {'__name__': 'look'}
exec(compile(open(os.path.join(HERE, 'look.py'), encoding='utf-8').read(), os.path.join(HERE, 'look.py'), 'exec'), LK)
LK['finish'](sc, fill_strength=0.16 if NIGHT else 0.42, shadow_fill='#2c4a55' if NIGHT else '#9db1b8',
             haze=(200.0, 5200.0, 0.5) if NIGHT else (250.0, 6000.0, 0.35), rules={
    WATER: (0.03, 0.02, None, 1.0), HILL: (0.2, 0.004, None, 1.0), HILL_FAR: (0.1, 0.002, None, 1.0), LAND: (0.12, 0.01, None, 1.0),
    LAND_DK: (0.12, 0.01, None, 1.0), CLOUD: (0.05, 0.015, None, 1.0)})
mixc = [n for n in sc.node_tree.nodes if n.type == 'MIX_RGB']
if mixc:
    mixc[0].inputs[2].default_value = lin('#22343b' if NIGHT else '#d9dccd')
wm = mat(WATER)                                               # the water mirrors the ship, the lamps and the sky in facets
wb = wm.node_tree.nodes.get('Principled BSDF')
for nm_, v_ in (('Roughness', 0.08), ('Specular IOR Level', 0.9)):
    for l_ in list(wb.inputs[nm_].links):
        wm.node_tree.links.remove(l_)
    wb.inputs[nm_].default_value = v_
ee = sc.eevee
ee.use_ssr, ee.use_ssr_halfres, ee.ssr_quality, ee.ssr_max_roughness, ee.ssr_thickness, ee.ssr_border_fade = True, False, 0.7, 0.5, 3.0, 0.08
ee.use_bloom, ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = True, 1.0, (0.12 if NIGHT else 0.04), 5.5
if NIGHT:
    sc.view_settings.exposure = 0.0

sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
import time
base = os.environ.get('NAME') or f'havana_{CAMN}_{LOOK_}' + (f'_flash{int(FLASH * 100):03d}' if FLASH >= 0 else '')
FRS = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else [FRAME]
for f in FRS:
    sc.frame_set(f)
    name = base + (f'_f{f:03d}' if (f or len(FRS) > 1) else '')
    sc.render.filepath = os.path.join(OUT, name + '.png')
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print('HAVANA', name, round(time.time() - t0, 1), 's', len(LAMPS), 'lamps', flush=True)
