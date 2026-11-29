# Ep 2, chapters 4 to 6: NEWSPAPER ROW (Park Row at City Hall Park), New York, 1897 to 1898, and a basement PRESS ROOM.
# Two areas in one file, built in code with the Ep 1 kit (tests/blender_church/people_samples.py in 'lib' mode) and
# finished with ep1/blender/look.py; clouds and smoke from ep1/blender/fx.py. Reference paintings (mood, palette and
# layout only): tests/ep2_preview/flow_in/plate_S5_park_row.png (street, dawn) and plate_S6_press_room.png (press room).
#
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep2/blender/parkrow.py -- <out_dir> [scale%] [mode]
#   (Blender 4.1, EEVEE legacy; set CARDS=1 for the 2D card people)
#   mode: still (default)  one png per camera in $CAM: <out_dir>/parkrow_<cam>.png (an animated camera gives its middle
#                          frame, or frame $STILL_F)
#         anim             the frames of each camera in $CAM into <out_dir>/<cam>/NNNN.png; $FRAMES = all (default) or a
#                          comma list; $STEP = every n-th frame; finished frames are kept unless $FORCE=1
# Environment:
#   AREA   street | press        (default: whichever area the first camera in $CAM belongs to)
#   CAM    one camera or several, comma-separated (all from one area)
#            street: wide, dome (HERO), bundles, bulletin, cable (stills); tiltdown (6 s), run (5 s) (animated)
#            rally:  rally (still, 6.3), frontpage (4 s pull-back off the front page, 6.2) -- a run of their own
#            press:  row, roller, sheet (stills); running (5 s) (animated)
#   LOOK   dawn | day            street only (default: the first camera's own look: dawn, except bulletin, rally and
#                                frontpage = day)
#   CROWD  1 | 0                 the crowd at the bulletin board (default: on in the day look, off at dawn and in the rally)
#   RALLY  1 | 0                 the flag crowd fills the street (default: on when the first camera is rally or frontpage)
#   STILL_F n                    the frame a still of an animated camera renders (default: its middle frame)
#
# Layout, street (metres; +x is south down Park Row, the building line is y = 0, the buildings stand in y > 0, the
# street is y -24 to -5.5, City Hall Park is y < -28; so from the park the row reads left to right = north to south):
#   x -118        the elevated railway crossing far down the street, with a stopped steam train
#   x -100..-66   a brownstone block (filler)
#   x  -56..-20   the WORLD (Pulitzer) Building: stone, a gilded copper dome and lantern on a drum
#   x  -20..-2    the SUN: small, old, five storeys, mansard, a roof sign; the CABLE OFFICE is on its ground floor
#   x   -2..26    the TRIBUNE: red brick, the tall clock tower; the BULLETIN BOARD is on its front (x 14..24)
#   x   26..38    a side street (Spruce Street)
#   x   38..64    the TIMES: pale stone, round-arched arcades
#   x   64..96    a brick and iron block (filler, loosely the Potter Building); x 100..150 another filler
# Layout, press room: a basement 40 m long (x), the three presses in a row along x on the -y side, the aisle down the
# middle, a bay of brick arches behind a row of columns on the +y side.
#
# SOURCES AND ASSUMPTIONS (say these plainly when the shots are used):
#   * None of the buildings is a survey model. They are low-poly masses "in the manner of" the 1890s buildings, sized so
#     the row fits a lens: the World stands about 78 m to its finial here (the real one was about 94 m), the Tribune
#     tower about 66 m (real: about 79 m). Storey counts: World 14 below the dome plus the drum and dome ("about 20");
#     Sun 5; Tribune 9 plus tower; Times 13. Window counts, ornaments, cornices and entrances are invented.
#   * The World is built in a warm grey stone after the plate; the real building was red sandstone, brick and terracotta.
#   * The Times-manner building carries a small corner clock turret because the plate shows two clock towers. The real
#     1889 Times Building had no clock tower: this is invented and should not be called out in narration.
#   * The painted sign on the World's bare south wall, every sign board, awning, shopfront and the roof sign on the Sun
#     are invented dressing. No sign carries lettering: plain bars only.
#   * The bulletin board is placed on the Tribune front because Hearst's Journal rented offices in the Tribune Building in
#     1898 and the papers posted bulletins on their fronts; its size and position are invented.
#   * The cable office (a window on the Sun's first floor, a thick cable down a pole and in) is a story device for the
#     "ride the cable" transition, not a documented office at this address.
#   * DAWN LIGHT IS CHEATED. These fronts face north-west, so a real February sunrise would light their backs. Here a low
#     gold sun comes from behind the camera and off-screen blocks behind the camera (standing in for the buildings west
#     of the park) throw the street into shadow, so only the tops and the dome catch the light, as in the plate.
#   * Streetcar tracks, snow at the kerbs, the fountain basin's shape, the newsstand, wagons, horse, pigeons, chimney
#     smoke, the Brooklyn Bridge tower in the haze and the stopped el train are plausible period dressing, not documented.
#   * Trees are bare (February 1898); the plate paints them in leaf.
#   * The presses are generic 1890s rotary web perfecting presses "after Hoe": two printing couples, two paper rolls, a
#     folder and delivery. The web path is drawn to read clearly, not to engineering accuracy. The press room is not a
#     model of any one paper's basement.
#   * People: with CARDS=1 the newsboys and pressmen are the Ep 2 Flow sprite cards (render/cards_hook.py SPRITE_SETS);
#     poses the hook cannot pick (the newsboy's front page held open pa3 and handing a paper pa4, the pressman lifting a
#     bundle pa2 and pulling a lever pa3, and the pressman's sheet pa1) are pose cards from ep2/blender/posecards.py.
#     Flow lettered "NO ... NO" on the pressman's sheet: two paper-coloured patches cover it. 'teamster' (and _b, _flag)
#     keep this file's own drawn placeholder (the kit's 'worker' card is the Ep 1 Hawaiian townsman, wrong for New York).
#   * The rally (6.3): the crowd, the hand flags, the big flags on poles, the bunting and the window flags are plausible
#     dressing for the days after the Maine, not a documented photograph. Hand flags are 3D sticks set just behind a
#     card (the card hides the hand).
import bpy, bmesh, math, os, sys, random, time
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else '/tmp/parkrow')   # (Blender reads a relative render path from the drive root)
SCALE = int(argv[1]) if len(argv) > 1 else 100
MODE = argv[2] if len(argv) > 2 else 'still'
STREET_CAMS = ('wide', 'dome', 'bundles', 'bulletin', 'cable', 'frontpage', 'rally', 'tiltdown', 'run')
PRESS_CAMS = ('row', 'roller', 'sheet', 'running')
CAMN = [c for c in os.environ.get('CAM', 'wide').split(',') if c]
AREA = os.environ.get('AREA') or ('press' if CAMN[0] in PRESS_CAMS else 'street')
if os.environ.get('CAM') is None and AREA == 'press':
    CAMN = ['row']
for c in CAMN:
    if c not in (STREET_CAMS if AREA == 'street' else PRESS_CAMS):
        raise SystemExit(f'camera {c} is not in area {AREA}')
LOOKN = os.environ.get('LOOK') or ('day' if CAMN[0] in ('bulletin', 'rally', 'frontpage') else 'dawn')
DAWN = LOOKN == 'dawn'
RALLY = os.environ.get('RALLY', '1' if CAMN[0] in ('rally', 'frontpage') else '0') == '1'     # the flag crowd of Feb 1898 (6.3)
if RALLY and any(c not in ('rally', 'frontpage') for c in CAMN):
    raise SystemExit('render the rally and frontpage cameras in a run of their own (the crowd fills the street)')
CROWD_ON = os.environ.get('CROWD', '0' if (DAWN or RALLY) else '1') == '1'
# SEC=<seconds> renders the camera(s) in $CAM as motion clips for the cut: 24 fps, every camera moving gently (the stills
# get a slow push or drift, the moves are re-timed to SEC), and the life pass (walkers, a horse van, newsboys calling,
# pigeons, breathing crowds; see 'life' below). Frames to <out_dir>/<cam>/NNNN.png
MOT_SEC = float(os.environ.get('SEC', '0') or 0)
if MOT_SEC:
    MODE = 'anim'
ANIM = MODE == 'anim'
KIT = os.path.join(HERE, '..', '..', 'tests', 'blender_church')
EP1 = os.path.join(HERE, '..', '..', 'ep1', 'blender')

# ---- the kit: helpers, light, sky and compositor from the church scene, and the people library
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
person, stand, bake, WALK = PG['person'], PG['stand'], PG['bake'], PG['WALK']
sc = bpy.context.scene
KEEP = {'sun', 'cam', 'target', 'Human Armature', 'Human_Mesh'}
for ob in list(bpy.data.objects):
    if ob.name not in KEEP:
        bpy.data.objects.remove(ob, do_unlink=True)
CG['MOVERS'].clear()
FPS = 24 if MOT_SEC else 30
N = int(round(MOT_SEC * FPS)) if MOT_SEC else (180 if AREA == 'street' else 150)
sc.frame_start, sc.frame_end = 0, N - 1
TQ = [math.floor(f / FPS * 12) / 12 for f in range(N)]       # scene time on twos (12 poses a second), per frame
R = random.Random(1898)


# ================================================================ builders
def emit(name, hexcol, strength=1.0):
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
    return m


BOXF = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


class MB:
    """a mesh batch: many boxes, cylinders, prisms and lathes gathered into ONE object per colour (cheap for EEVEE)"""

    def __init__(s):
        s.d = {}

    def add(s, col, verts, faces):
        V, F = s.d.setdefault(col, ([], []))
        n = len(V)
        V.extend(tuple(v) for v in verts)
        F.extend(tuple(i + n for i in f) for f in faces)

    def box(s, x0, y0, z0, x1, y1, z1, col):
        s.add(col, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], BOXF)

    def obox(s, c, size, col, rz=0.0, rx=0.0, ry=0.0):
        """a box of `size` centred at c, turned about z (then x, y in its own frame)"""
        M = Matrix.Rotation(rz, 3, 'Z') @ Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rx, 3, 'X')
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        c = Vector(c)
        vs = [c + M @ Vector(p) for p in ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz))]
        s.add(col, vs, BOXF)

    def cyl(s, p0, p1, r0, r1, col, n=6, caps=True):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        if d.length < 1e-6:
            return
        rot = d.to_track_quat('Z', 'Y').to_matrix()
        vs = [p0 + rot @ Vector((r0 * math.cos(2 * math.pi * k / n), r0 * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
        vs += [p1 + rot @ Vector((r1 * math.cos(2 * math.pi * k / n), r1 * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
        fs = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        if caps:
            fs += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        s.add(col, vs, fs)

    def poly(s, pts3a, pts3b, col):
        """a prism between two matching polygons (lists of 3D points)"""
        n = len(pts3a)
        fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        s.add(col, list(pts3a) + list(pts3b), fs)

    def xz(s, pts, y0, y1, col):
        s.poly([(x, y0, z) for x, z in pts], [(x, y1, z) for x, z in pts], col)

    def yz(s, pts, x0, x1, col):
        s.poly([(x0, y, z) for y, z in pts], [(x1, y, z) for y, z in pts], col)

    def lathe(s, cx, cy, prof, col, n=16, axis='z', c2=0.0, ring=False):
        """profile [(r, h)] spun about a vertical axis at (cx, cy); axis 'y' spins about a horizontal axis through
        (x = cx, z = cy), h then runs along y from c2; ring=True closes the profile on itself (a hoop: no end caps)"""
        vs, fs = [], []
        for r, h in prof:
            for k in range(n):
                a = 2 * math.pi * k / n
                vs.append((cx + r * math.cos(a), cy + r * math.sin(a), h) if axis == 'z' else (cx + r * math.cos(a), c2 + h, cy + r * math.sin(a)))
        for j in range(len(prof) - 1):
            for k in range(n):
                fs.append((j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k))
        if ring:
            j = len(prof) - 1
            fs += [(j * n + k, j * n + (k + 1) % n, (k + 1) % n, k) for k in range(n)]
        else:
            fs += [tuple(range(n))[::-1], tuple(range((len(prof) - 1) * n, len(prof) * n))]
        s.add(col, vs, fs)

    def ico(s, c, r, col, sq=(1, 1, 1), sub=1, jit=0.0, seed=0):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        rr = random.Random(seed)
        vs = [(c[0] + v.co.x * sq[0] * (1 + rr.uniform(-jit, jit)), c[1] + v.co.y * sq[1] * (1 + rr.uniform(-jit, jit)), c[2] + v.co.z * sq[2] * (1 + rr.uniform(-jit, jit))) for v in bm.verts]
        fs = [tuple(v.index for v in f.verts) for f in bm.faces]
        bm.free()
        s.add(col, vs, fs)

    def build(s, name, origin=None, smooth=()):
        obs = []
        for i, (col, (V, F)) in enumerate(s.d.items()):
            if origin is not None:
                V = [(x - origin[0], y - origin[1], z - origin[2]) for x, y, z in V]
            bm = bmesh.new()
            vs = [bm.verts.new(v) for v in V]
            for f in F:
                try:
                    bm.faces.new([vs[j] for j in f])
                except ValueError:
                    pass
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            me = bpy.data.meshes.new(f'{name}_{i}')
            bm.to_mesh(me)
            bm.free()
            sm = col in smooth
            for p in me.polygons:
                p.use_smooth = sm
            ob = bpy.data.objects.new(f'{name}_{i}', me)
            sc.collection.objects.link(ob)
            me.materials.append(col if isinstance(col, bpy.types.Material) else mat(col))
            if origin is not None:
                ob.location = origin
            obs.append(ob)
        s.d = {}
        return obs


def assemble(name, mb, loc=(0, 0, 0), rz=0.0):
    """build a batch made around the origin and stand it at loc, turned rz"""
    e = empty(name, loc)
    for ob in mb.build(name):
        ob.parent = e
    e.rotation_euler[2] = rz
    return e


def clone(e, name, loc, rz=0.0, scale=1.0):
    e2 = empty(name, loc)
    e2.rotation_euler[2] = rz
    e2.scale = (scale, scale, scale)
    for ch in e.children:
        c2 = ch.copy()                                       # shares the mesh
        sc.collection.objects.link(c2)
        c2.parent = e2
    return e2


class Fac:
    """a building front as a drawing board: u runs along the wall, d is the distance out from it, z is up"""

    def __init__(s, mb, ox, oy, ux, uy):
        s.mb, s.o, s.u, s.n = mb, (ox, oy), (ux, uy), (uy, -ux)

    def pt(s, u, d, z):
        return (s.o[0] + s.u[0] * u + s.n[0] * d, s.o[1] + s.u[1] * u + s.n[1] * d, z)

    def box(s, u0, u1, d0, d1, z0, z1, col):
        a, b = s.pt(u0, d0, z0), s.pt(u1, d1, z1)
        s.mb.box(min(a[0], b[0]), min(a[1], b[1]), z0, max(a[0], b[0]), max(a[1], b[1]), z1, col)

    def poly(s, pts, d0, d1, col):
        s.mb.poly([s.pt(u, d0, z) for u, z in pts], [s.pt(u, d1, z) for u, z in pts], col)

    def arch(s, u0, u1, z0, zs, d0, d1, col, n=8):
        """a filled round-headed shape: straight sides from z0 to the spring line zs, a half circle over it"""
        r, cu = (u1 - u0) / 2, (u0 + u1) / 2
        pts = [(u1, z0), (u1, zs)] + [(cu + r * math.cos(math.pi * k / n), zs + r * math.sin(math.pi * k / n)) for k in range(1, n)] + [(u0, zs), (u0, z0)]
        s.poly(pts, d0, d1, col)

    def disc(s, u, z, r, d0, d1, col, n=14):
        s.poly([(u + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)], d0, d1, col)


# ---- shared palette
GLASS = ['#27323c', '#2f3b46', '#3a4046', '#222a33']
FRAME, IRON, BRASS, GILT = '#2b2927', '#2a2a2c', '#b98a3a', '#d9a53c'
PAPER, PAPER_SH, STRING = '#ece7d8', '#d6d0bf', '#5a4a36'
WOOD, WOOD_DK, WOOD_LT = '#6e4f35', '#4b3626', '#8d6a48'
WIN_LIT = emit('win_lit', '#ffc070', 2.6)
LAMP_GLOW = emit('lamp_glow', '#ffcf86', 9.0 if (DAWN or AREA == 'press') else 0.7)


def bays(F, u0, u1, z0, nfl, fh, nb, wall, trim, d=0.0, arch=(), band=(), pier=0.55, pd=0.3, ww=0.62, lit=0.0, rr=R, mull=True):
    """nfl floors of nb window bays between piers: glass set back between the piers, sills, lintels or round heads,
    belt courses at the `band` floors. Everything stands OUT from the wall plane, so the low sun rakes across it."""
    bw = (u1 - u0) / nb
    for k in range(nb + 1):
        u = u0 + k * bw
        F.box(u - pier / 2, u + pier / 2, d, d + pd, z0, z0 + nfl * fh, wall)
    for f in range(nfl):
        zf = z0 + f * fh
        if f in band:
            F.box(u0 - pier / 2 - 0.1, u1 + pier / 2 + 0.1, d, d + pd + 0.18, zf - 0.3, zf + 0.12, trim)
        for k in range(nb):
            uc = u0 + (k + 0.5) * bw
            w = (bw - pier) * ww
            g = WIN_LIT if rr.random() < lit else rr.choice(GLASS)
            wz0, wz1 = zf + 0.95, zf + fh - 0.6
            if f in arch:
                zs = wz1 - w / 2 + 0.25
                F.arch(uc - w / 2 - 0.14, uc + w / 2 + 0.14, wz0, zs, d, d + 0.14, trim)
                F.arch(uc - w / 2, uc + w / 2, wz0, zs, d + 0.14, d + 0.18, g)
                top = zs
            else:
                F.box(uc - w / 2 - 0.14, uc + w / 2 + 0.14, d, d + 0.2, wz1, wz1 + 0.3, trim)
                F.box(uc - w / 2, uc + w / 2, d, d + 0.07, wz0, wz1, g)
                top = wz1
            F.box(uc - w / 2 - 0.18, uc + w / 2 + 0.18, d, d + 0.26, wz0 - 0.16, wz0, trim)
            if mull:
                F.box(uc - 0.04, uc + 0.04, d + 0.05, d + 0.2, wz0, top, FRAME)
                F.box(uc - w / 2, uc + w / 2, d + 0.05, d + 0.2, (wz0 + top) / 2 - 0.04, (wz0 + top) / 2 + 0.04, FRAME)


def cornice(F, u0, u1, z, trim, d=0.0, out=1.0, h=0.55, dent=0.9):
    F.box(u0 - 0.3, u1 + 0.3, d, d + out * 0.55, z - h * 0.8, z, trim)
    F.box(u0 - out * 0.6, u1 + out * 0.6, d, d + out, z, z + h, trim)
    k = 0
    u = u0
    while u < u1:
        F.box(u, u + dent * 0.45, d, d + out * 0.8, z - h * 0.45, z, trim)
        u += dent


def signboard(F, u0, u1, z0, z1, d, bg, bar, rows=2, frame=FRAME, rr=R):
    """a painted sign with NO lettering: rows of plain bars"""
    F.box(u0, u1, d, d + 0.08, z0, z1, bg)
    for a, b, c, e in ((u0 - 0.1, u1 + 0.1, z0 - 0.1, z0), (u0 - 0.1, u1 + 0.1, z1, z1 + 0.1), (u0 - 0.1, u0, z0, z1), (u1, u1 + 0.1, z0, z1)):
        F.box(a, b, d, d + 0.14, c, e, frame)
    rh = (z1 - z0) / rows
    for r_ in range(rows):
        zc = z0 + (r_ + 0.5) * rh
        h = rh * (0.5 if r_ == 0 else 0.3)
        u = u0 + (u1 - u0) * (0.08 if r_ == 0 else rr.uniform(0.1, 0.2))
        end = u1 - (u1 - u0) * (0.08 if r_ == 0 else rr.uniform(0.1, 0.2))
        while u < end - 0.2:
            L = min(end - u, rr.uniform(0.5, 1.6) * (z1 - z0) * (1.2 if r_ == 0 else 0.8))
            F.box(u, u + L, d + 0.08, d + 0.1, zc - h / 2, zc + h / 2, bar)
            u += L + rh * 0.22


def awning(F, u0, u1, z, out, cols, drop=0.9):
    n = max(2, int((u1 - u0) / 0.5))
    for k in range(n):
        a, b = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
        c = cols[k % len(cols)]
        F.mb.poly([F.pt(a, 0.05, z), F.pt(b, 0.05, z), F.pt(b, out, z - drop), F.pt(a, out, z - drop)],
                  [F.pt(a, 0.05, z + 0.05), F.pt(b, 0.05, z + 0.05), F.pt(b, out, z - drop + 0.05), F.pt(a, out, z - drop + 0.05)], c)
        F.box(a, b, out - 0.03, out, z - drop - 0.25, z - drop, c)
    for u in (u0 + 0.05, u1 - 0.05):
        F.mb.cyl(F.pt(u, 0.1, z - drop - 0.9), F.pt(u, out - 0.05, z - drop), 0.02, 0.02, IRON, n=4)


def shopfront(F, u0, u1, z0, h, nb, trim, wood, door_bays=(), awn=None, lit=0.0, rr=R):
    """a ground floor: plinth, big panes in wooden frames, doors, a fascia band over them"""
    bw = (u1 - u0) / nb
    F.box(u0, u1, 0, 0.3, z0, z0 + 0.5, trim)
    F.box(u0, u1, 0, 0.42, z0 + h - 0.75, z0 + h, trim)
    for k in range(nb + 1):
        u = u0 + k * bw
        F.box(u - 0.3, u + 0.3, 0, 0.36, z0, z0 + h - 0.75, trim)
        F.box(u - 0.38, u + 0.38, 0, 0.42, z0, z0 + 0.7, trim)
    for k in range(nb):
        a, b = u0 + k * bw + 0.3, u0 + (k + 1) * bw - 0.3
        g = WIN_LIT if rr.random() < lit else rr.choice(GLASS)
        if k in door_bays:
            F.box(a, b, 0, 0.06, z0, z0 + h - 0.75, '#1c1a19')
            m = (a + b) / 2
            for s0, s1 in ((m - 0.95, m - 0.03), (m + 0.03, m + 0.95)):
                F.box(s0, s1, 0.06, 0.14, z0 + 0.1, z0 + 2.5, wood)
                F.box(s0 + 0.15, s1 - 0.15, 0.14, 0.16, z0 + 1.2, z0 + 2.3, g)
            F.box(m - 1.0, m + 1.0, 0.06, 0.12, z0 + 2.6, z0 + h - 0.95, g)
            F.box(m - 1.1, m + 1.1, 0.0, 0.6, z0 - 0.15, z0 + 0.02, trim)
        else:
            F.box(a, b, 0, 0.1, z0 + 0.5, z0 + 1.0, wood)
            F.box(a + 0.08, b - 0.08, 0.02, 0.07, z0 + 1.0, z0 + h - 0.9, g)
            F.box(a, b, 0.05, 0.14, z0 + h - 1.5, z0 + h - 1.42, wood)
            F.box((a + b) / 2 - 0.04, (a + b) / 2 + 0.04, 0.05, 0.14, z0 + 1.0, z0 + h - 0.9, wood)
        if awn and k not in door_bays and k % 2 == 0:
            awning(F, a - 0.1, b + 0.1, z0 + h - 0.85, 1.9, awn)


def flag(name, pos, w=3.2, h=1.9, kind='us', rz=0.0, seed=0):
    """a small flag on its staff, waving (a Wave modifier, so it moves on every frame)"""
    nx, ny = 10, 13
    vs = [(w * i / nx, 0.0, h * j / ny) for j in range(ny + 1) for i in range(nx + 1)]
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    cols = ['#a8323a', '#ece6d6', '#27365a'] if kind == 'us' else [kind, kind, kind]
    for c in cols:
        me.materials.append(mat(c))
    for p in me.polygons:
        j, i = divmod(p.index, nx)
        p.material_index = 2 if (i < nx * 0.42 and j >= ny - 7) else ((ny - 1 - j) % 2)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.location = pos
    ob.rotation_euler[2] = rz
    vg = ob.vertex_groups.new(name='w')
    for i_, v in enumerate(vs):
        vg.add([i_], min(1.0, v[0] / w * 1.6), 'REPLACE')
    md = ob.modifiers.new('wave', 'WAVE')
    md.use_normal, md.use_x, md.use_y = True, True, False
    md.height, md.width, md.narrowness, md.speed = 0.22 * h / 1.9, w * 0.55, 1.4 / w * 3.2, 0.09
    md.time_offset = -200 - seed * 17
    md.vertex_group = 'w'
    return ob


def keys_const(ob):
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


# ---- the frames this run renders (animated dressing is keyed only on these, so stills build fast)
CAM_N = {'tiltdown': 180, 'run': 150, 'running': 150, 'frontpage': 120}
CAM_PRE = {}                                                  # per-camera set-up run before its frames (sky, sun, what shows)
CAM_N0 = dict(CAM_N)
if MOT_SEC:
    for c_ in CAMN:
        CAM_N[c_] = N


def cam_frames(cn):
    n = CAM_N.get(cn, 1)
    if not ANIM:
        return [int(os.environ.get('STILL_F', n // 2 if n > 1 else 0))]
    fr = os.environ.get('FRAMES', 'all')
    fs = list(range(n)) if fr == 'all' else [int(v) for v in fr.split(',') if v]
    return fs[::int(os.environ.get('STEP', '1'))]


RENDER_F = sorted({f for cn in CAMN for f in cam_frames(cn)})

# ---- costumes that live in other Ep 1 scripts (copied so the real sprite cards appear), and the two new ones
C = PG['COSTUMES']
capped, scaled, disc_, R0, C0 = PG['capped'], PG['scaled'], PG['disc'], PG['R0'], PG['C0']
C['clerk'] = dict(coat='#2e2b28', skin='#d9b38f', hair='#5b4330', legs='#3a3631', shoes='#1d1b18',
                  parts=[('tails', 'Hips', lambda: PG['tails'](1.6, 0.75), '#2e2b28'), ('collar', 'Spine2', lambda: PG['collar'](0.16), '#efe9dc'),
                         ('hat', 'Head', lambda: capped([R0, scaled(R0, 1.03, C0, 0.3), scaled(R0, 0.75, C0, 0.42)]), '#1f1d1a'),
                         ('brim', 'Head', lambda: disc_(scaled(R0, 0.98, C0), scaled(R0, 1.3, C0, 0.0, 1.2), curl=0.05), '#1f1d1a')])
C['white_dress'] = dict(C['missionary'], coat='#ece6d8', legs='#ece6d8',
                        parts=[('dress', 'Hips', lambda: PG['skirt'](0.42, 1.04), '#ece6d8'),
                               ('waist', 'Hips', lambda: PG['band'](PG['ZW'], 0.1), '#d8d0bf'),
                               ('collar', 'Spine2', lambda: PG['collar'](0.17), '#f4f0e6'),
                               ('crown', 'Head', PG['boater'], '#d9c79a'), ('brim', 'Head', PG['boater_brim'], '#d9c79a')])
# newsboy: grey cap, brown jacket, dark knee trousers (the cap's grey is the placeholder card's "hair")
C['newsboy'] = dict(coat='#4d3828', skin='#e0b08e', hair='#7d7f80', legs='#26282a', shoes='#6b4530',
                    parts=[('cap', 'Head', PG['flat_cap'], '#7d7f80'), ('peak', 'Head', PG['visor'], '#66686a'),
                           ('collar', 'Spine2', lambda: PG['collar'](0.12), '#efe6cf'),
                           ('belt', 'Hips', lambda: PG['band'](PG['ZW'], 0.08), '#3a2c22')])


def _apron():
    r0, c = PG['ring'](PG['ZC'], PG['TORSO'], 0.05)
    r1, _ = PG['ring'](PG['ZW'], PG['TORSO'], 0.06, *c)
    return PG['loft']([r0, r1, PG['circle'](1.3, 0.72, c[0], c[1])], front_only=80)


# pressman: striped shirt, dark apron, a square paper hat (hat = the placeholder's "hair", apron = its "legs")
C['pressman'] = dict(coat='#b9cbdc', skin='#c98f65', hair='#d9d6cc', legs='#4a4a45', shoes='#1a1a1a',
                     parts=[('apron', 'Hips', _apron, '#4a4a45'),
                            ('stripe1', 'Spine1', lambda: PG['band'](PG['ZC'] - 0.1, 0.05, off=0.047), '#8fa6bd'),
                            ('stripe2', 'Spine1', lambda: PG['band'](PG['ZC'] + 0.12, 0.05, off=0.047), '#8fa6bd'),
                            ('stripe3', 'Spine2', lambda: PG['band'](PG['ZC'] + 0.34, 0.05, off=0.047), '#8fa6bd'),
                            ('hat', 'Head', lambda: capped([scaled(R0, 1.04, C0), scaled(R0, 1.08, C0, 0.34)]), '#d9d6cc')])
# teamster: a New York working man in winter (wagon drivers, porters, men in the crowds). The kit's 'worker' card is the
# Ep 1 Hawaiian townsman (straw hat, red sash), wrong for Park Row in February, so this placeholder replaces it here
C['teamster'] = dict(coat='#3b3a40', skin='#d2a07c', hair='#2a2622', legs='#3a3631', shoes='#1a1a1a',
                     parts=[('cap', 'Head', PG['flat_cap'], '#2a2622'), ('peak', 'Head', PG['visor'], '#2a2622'),
                            ('collar', 'Spine2', lambda: PG['collar'](0.14), '#8a3a30')])
CARDS_ON = bool(os.environ.get('CARDS'))


class Paint:
    """a small painter for placeholder cards: flat shapes with an ink outline. Units are fractions of the figure's
    height, x from 0 to 0.5. render/cards_hook.py uses an image named ph_<costume>_<k> if one already exists
    (k: 0 stand, 1 and 2 the walk, 3 seated, 4 from behind), so these stand in for its plain paper dolls."""
    W, H = 200, 400

    def __init__(s, k=1.0):
        s.fill, s.k = {}, k

    def _p(s, x, y):
        return ((x - 0.25) * s.k + 0.25) * s.H, y * s.k * s.H

    def poly(s, pts, col):
        c = tuple(int(col.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4))
        P = [s._p(x, y) for x, y in pts]
        y0, y1 = int(min(p[1] for p in P)), int(max(p[1] for p in P)) + 1
        for y in range(max(0, y0), min(s.H, y1)):
            yc = y + 0.5
            xs = []
            for (xa, ya), (xb, yb) in zip(P, P[1:] + P[:1]):
                if (ya <= yc < yb) or (yb <= yc < ya):
                    xs.append(xa + (xb - xa) * (yc - ya) / (yb - ya))
            if len(xs) >= 2:
                for x in range(max(0, int(min(xs) + 0.5)), min(s.W, int(max(xs) + 0.5))):
                    s.fill[(x, y)] = c

    def rect(s, x0, y0, x1, y1, col):
        s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col)

    def ell(s, cx, cy, rx, ry, col, n=20):
        s.poly([(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)], col)

    def image(s, name):
        W, H = s.W, s.H
        px = [0.0] * (W * H * 4)
        ink = (0.09, 0.08, 0.08)
        f = s.fill
        for (x, y) in list(f):
            if (x - 1, y) in f and (x + 1, y) in f and (x, y - 1) in f and (x, y + 1) in f:
                continue
            for dx in (-2, -1, 0, 1, 2):
                for dy in (-2, -1, 0, 1, 2):
                    q = (x + dx, y + dy)
                    if q not in f and 0 <= q[0] < W and 0 <= q[1] < H:
                        i = (q[1] * W + q[0]) * 4
                        px[i:i + 4] = [*ink, 1.0]
        for (x, y), c in f.items():
            i = (y * W + x) * 4
            px[i:i + 4] = [*c, 1.0]
        img = bpy.data.images.new(name, W, H, alpha=True)
        img.alpha_mode = 'STRAIGHT'
        img.pixels = px
        img.update()
        img.pack()
        return img


def paper_art(P, x0, y0, x1, y1):
    """a newspaper or printed sheet: a dark heading bar and grey blocks of type (no lettering)"""
    w, h = x1 - x0, y1 - y0
    P.rect(x0, y0, x1, y1, '#efe9d8')
    P.rect(x0 + w * 0.1, y0 + h * 0.74, x1 - w * 0.1, y0 + h * 0.88, '#3c3a38')
    P.rect(x0 + w * 0.1, y0 + h * 0.1, x0 + w * 0.46, y0 + h * 0.64, '#aaa69a')
    P.rect(x0 + w * 0.54, y0 + h * 0.36, x1 - w * 0.1, y0 + h * 0.64, '#aaa69a')
    P.rect(x0 + w * 0.54, y0 + h * 0.1, x1 - w * 0.1, y0 + h * 0.28, '#6e6b64')


def draw_newsboy(k, call=False):
    """after tests/ep2_preview/flow_in/concept_newsboy.png: grey flat cap, brown jacket over a cream shirt, dark knee
    trousers and stockings, brown boots, papers under one arm; `call` adds an arm thrust up with a paper"""
    P = Paint(0.8 if call else 1.0)
    JK, SH, KN, ST, BT, SK, HR, CAP = '#4d3828', '#efe6cf', '#2b2d30', '#1b1c1e', '#6b4530', '#e0b08e', '#7a4a2c', '#7d7f80'
    back = k == 4
    sw = (0.0, 0.035, -0.035, 0.0, 0.0)[k]
    for side, s_ in ((-1, sw), (1, -sw)):
        cx = 0.25 + side * 0.045 + s_
        P.rect(cx - 0.027, 0.06, cx + 0.027, 0.27, ST)
        P.poly([(cx - 0.034, 0.0), (cx + 0.05 if not back else cx + 0.034, 0.0), (cx + 0.034, 0.075), (cx - 0.034, 0.075)], BT)
        P.poly([(cx - 0.045, 0.25), (cx + 0.045, 0.25), (cx + 0.05, 0.36), (cx + 0.04, 0.46), (cx - 0.04, 0.46), (cx - 0.05, 0.36)], KN)
    P.poly([(0.158, 0.4), (0.342, 0.4), (0.352, 0.7), (0.31, 0.735), (0.19, 0.735), (0.148, 0.7)], JK)
    if not back:
        P.poly([(0.228, 0.44), (0.272, 0.44), (0.285, 0.735), (0.215, 0.735)], SH)
    # the papers under his arm, then the arm over them
    paper_art(P, 0.3, 0.36, 0.45, 0.55)
    P.poly([(0.335, 0.47), (0.385, 0.47), (0.378, 0.71), (0.33, 0.72)], JK)
    P.ell(0.372, 0.45, 0.021, 0.021, SK)
    if call:                                                     # the other arm thrust up, a paper in the fist
        P.poly([(0.15, 0.66), (0.19, 0.72), (0.115, 0.98), (0.07, 0.95)], JK)
        paper_art(P, 0.0, 1.03, 0.16, 1.22)
        P.ell(0.085, 1.0, 0.024, 0.024, SK)
    else:
        P.poly([(0.115, 0.44), (0.165, 0.44), (0.17, 0.72), (0.122, 0.71)], JK)
        P.ell(0.14, 0.42, 0.021, 0.021, SK)
    P.rect(0.228, 0.72, 0.272, 0.77, SK)
    P.ell(0.25, 0.835, 0.074, 0.078, HR)
    if not back:
        P.ell(0.25, 0.815, 0.058, 0.064, SK)
    P.poly([(0.168, 0.875), (0.332, 0.875), (0.325, 0.915), (0.27, 0.94), (0.2, 0.935), (0.172, 0.905)], CAP)
    if not back:
        P.ell(0.25, 0.872, 0.07, 0.013, '#66686a')
    return P


def draw_pressman(k, sheet=False):
    """after concept_pressman.png: a square folded-newsprint hat, pale blue striped shirt with the sleeves rolled, a
    long charcoal apron with ink stains, dark trousers and boots; `sheet` has him holding a printed sheet up"""
    P = Paint()
    SHT, STR, AP, TR, BT, SK, HR, HAT = '#b9cbdc', '#8fa6bd', '#4a4a45', '#34342f', '#1a1a1a', '#c98f65', '#2a2420', '#d9d6cc'
    back = k == 4
    sw = (0.0, 0.03, -0.03, 0.0, 0.0)[k]
    for side, s_ in ((-1, sw), (1, -sw)):
        cx = 0.25 + side * 0.048 + s_
        P.rect(cx - 0.034, 0.07, cx + 0.034, 0.3 if not back else 0.5, TR)
        P.poly([(cx - 0.038, 0.0), (cx + 0.055 if not back else cx + 0.038, 0.0), (cx + 0.038, 0.085), (cx - 0.038, 0.085)], BT)
    P.poly([(0.165, 0.46), (0.335, 0.46), (0.352, 0.74), (0.31, 0.785), (0.19, 0.785), (0.148, 0.74)], SHT)
    for x in (0.165, 0.2, 0.3, 0.335) + ((0.235, 0.265) if back else ()):
        P.rect(x - 0.004, 0.5, x + 0.004, 0.76, STR)
    if back:
        P.rect(0.165, 0.53, 0.335, 0.55, AP)                     # the apron's ties
        P.poly([(0.175, 0.72), (0.185, 0.72), (0.255, 0.78), (0.245, 0.78)], AP)
        P.poly([(0.325, 0.72), (0.315, 0.72), (0.245, 0.78), (0.255, 0.78)], AP)
    else:
        P.poly([(0.15, 0.18), (0.35, 0.18), (0.33, 0.56), (0.3, 0.6), (0.3, 0.73), (0.2, 0.73), (0.2, 0.6), (0.17, 0.56)], AP)
        for x in (0.205, 0.295):
            P.poly([(x - 0.006, 0.72), (x + 0.006, 0.72), (x + (0.03 if x > 0.25 else -0.03) + 0.006, 0.785), (x + (0.03 if x > 0.25 else -0.03) - 0.006, 0.785)], AP)
        for cx, cy, rx, ry in ((0.225, 0.33, 0.02, 0.026), (0.21, 0.29, 0.011, 0.012), (0.29, 0.42, 0.014, 0.02), (0.3, 0.385, 0.008, 0.009), (0.26, 0.24, 0.012, 0.01)):
            P.ell(cx, cy, rx, ry, '#151517')
    for side in (-1, 1):
        if sheet and side == 1 and not back:
            continue
        ax = 0.25 + side * 0.125
        P.poly([(ax - 0.03, 0.56), (ax + 0.03, 0.56), (ax + 0.028 - side * 0.01, 0.77), (ax - 0.028 - side * 0.01, 0.77)], SHT)
        P.rect(ax - 0.005, 0.57, ax + 0.005, 0.76, STR)
        P.rect(ax - 0.026, 0.45, ax + 0.026, 0.57, SK)
        P.ell(ax, 0.435, 0.024, 0.026, SK)
    if sheet and not back:                                       # the sheet held up at arm's length, the arm reaching to it
        paper_art(P, 0.335, 0.56, 0.5, 0.92)
        P.poly([(0.33, 0.76), (0.36, 0.72), (0.39, 0.62), (0.35, 0.6)], SHT)
        P.poly([(0.35, 0.6), (0.39, 0.62), (0.4, 0.69), (0.365, 0.7)], SK)
    P.rect(0.228, 0.77, 0.272, 0.81, SK)
    P.ell(0.25, 0.86, 0.057, 0.064, HR if back else SK)
    if not back:
        P.poly([(0.193, 0.86), (0.205, 0.86), (0.205, 0.9), (0.193, 0.9)], HR)
        P.poly([(0.295, 0.86), (0.307, 0.86), (0.307, 0.9), (0.295, 0.9)], HR)
        P.rect(0.228, 0.826, 0.272, 0.836, HR)
    P.poly([(0.182, 0.895), (0.318, 0.895), (0.31, 0.935), (0.19, 0.935)], HAT)
    P.poly([(0.195, 0.935), (0.305, 0.935), (0.25, 0.998)], '#c9c6bc')
    P.rect(0.2, 0.905, 0.24, 0.925, '#9a978e')
    P.rect(0.255, 0.905, 0.3, 0.925, '#9a978e')
    return P


def draw_teamster(k, bowler=False, flag_up=False):
    """a working man in winter: a dark overcoat to the knee, a red muffler, a flat cap (or a bowler), dark trousers and
    boots; `flag_up` has one arm raised (a small flag on a stick is a separate 3D prop over the fist; the drawing is
    scaled to 0.92 to fit the fist, so give that figure size / 0.92)"""
    P = Paint(0.92 if flag_up else 1.0)
    COAT, SEAM, TR, BT, SK, HR, HAT, MUF = ('#3b3a40', '#26252a', '#3a3631', '#1a1a1a', '#d2a07c', '#4a3626',
                                            '#2a2622', '#8a3a30')
    if bowler:
        COAT, MUF = '#4a3f36', '#3c4a5a'
    back = k == 4
    sw = (0.0, 0.03, -0.03, 0.0, 0.0)[k]
    for side, s_ in ((-1, sw), (1, -sw)):
        cx = 0.25 + side * 0.046 + s_
        P.rect(cx - 0.033, 0.07, cx + 0.033, 0.34, TR)
        P.poly([(cx - 0.037, 0.0), (cx + 0.052 if not back else cx + 0.037, 0.0), (cx + 0.037, 0.085), (cx - 0.037, 0.085)], BT)
    P.poly([(0.14, 0.27), (0.36, 0.27), (0.35, 0.74), (0.31, 0.785), (0.19, 0.785), (0.15, 0.74)], COAT)
    if not back:
        P.rect(0.247, 0.28, 0.255, 0.74, SEAM)
        for y in (0.68, 0.6, 0.52, 0.44):
            P.ell(0.27, y, 0.008, 0.008, SEAM)
        P.poly([(0.22, 0.78), (0.25, 0.7), (0.28, 0.78)], SEAM)                  # the lapels' V
    else:
        P.rect(0.247, 0.27, 0.253, 0.42, SEAM)                                    # the back vent
    for side in (-1, 1):
        ax = 0.25 + side * 0.118
        if flag_up and side == 1:
            P.poly([(0.33, 0.74), (0.37, 0.76), (0.43, 1.0), (0.395, 1.01)], COAT)
            P.ell(0.415, 1.02, 0.024, 0.026, SK)
            continue
        P.poly([(ax - 0.032, 0.76), (ax + 0.032, 0.76), (ax + 0.03 - side * 0.01, 0.47), (ax - 0.03 - side * 0.01, 0.47)], COAT)
        P.ell(ax - side * 0.01, 0.45, 0.023, 0.025, SK)
    P.rect(0.205, 0.765, 0.295, 0.805, MUF)
    if not back:
        P.poly([(0.27, 0.78), (0.295, 0.78), (0.3, 0.63), (0.278, 0.63)], MUF)
    P.ell(0.25, 0.86, 0.057, 0.064, HR if back else SK)
    if not back:
        P.rect(0.228, 0.835, 0.272, 0.845, HR)                                    # a moustache
        P.ell(0.198, 0.865, 0.01, 0.016, SK)
        P.ell(0.302, 0.865, 0.01, 0.016, SK)
    if bowler:
        P.ell(0.25, 0.905, 0.056, 0.05, HAT)
        P.rect(0.18, 0.895, 0.32, 0.91, HAT)
    else:
        P.poly([(0.188, 0.89), (0.312, 0.89), (0.305, 0.93), (0.26, 0.952), (0.2, 0.945), (0.19, 0.92)], HAT)
        if not back:
            P.ell(0.25, 0.888, 0.068, 0.012, '#1a1714')
    return P


C['newsboy_call'] = dict(C['newsboy'])
C['pressman_sheet'] = dict(C['pressman'])
C['teamster_b'] = dict(C['teamster'], coat='#4a3f36')
# the Park Row street cast (Flow, Nov 28: real walk kits, facing v2): kit bodies borrowed for the 3D preview, the cards
# come from cards_hook SPRITE_SETS (nyc_gent -> c_nyc_gent, nyc_clerk -> c_nyc_clerk, nyc_woman -> c_nyc_woman)
C['nyc_gent'] = dict(C['gentleman'])
C['nyc_clerk'] = dict(C['clerk'])
C['nyc_woman'] = dict(C['missionary'])
C['teamster_flag'] = dict(C['teamster'])
if CARDS_ON:
    for k_ in range(5):
        draw_newsboy(k_).image(f'ph_newsboy_{k_}')
        draw_newsboy(k_, call=True).image(f'ph_newsboy_call_{k_}')
        draw_pressman(k_).image(f'ph_pressman_{k_}')
        draw_pressman(k_, sheet=True).image(f'ph_pressman_sheet_{k_}')
        draw_teamster(k_).image(f'ph_teamster_{k_}')
        draw_teamster(k_, bowler=True).image(f'ph_teamster_b_{k_}')
        draw_teamster(k_, flag_up=True).image(f'ph_teamster_flag_{k_}')
KBOY = 0.68                                                   # a newsboy is about two thirds of an adult's height
PEOPLE = []


def figure(name, costume, loc, heading, pose=None, k=None, size=1.0):
    root, arm = person(name, costume, loc, heading)
    if size != 1.0:
        root.scale = tuple(v * size for v in root.scale)
    stand(arm, N, pose=pose, k=R.uniform(0, 6) if k is None else k)
    PEOPLE.append(root)
    return root, arm


def runner(name, costume, start, heading, speed_k, size=1.0, t0=0.0, phase=0.0):
    """walks from start along heading; the walk cycle is sped up speed_k times and the body keeps pace with its feet"""
    x, y, z = start
    root, arm = person(name, costume, (x, y, z), heading)
    root.scale = tuple(v * size for v in root.scale)
    v = PG['V'] * size * speed_k
    a = math.radians(heading)
    TT = [max(0.0, tq - t0) for tq in TQ]
    for f, tt in enumerate(TT):
        root.location = (x - math.sin(a) * v * tt, y + math.cos(a) * v * tt, z)
        root.keyframe_insert('location', frame=f)
    keys_const(root)
    bake(arm, WALK, TT, PG['RATE'] * speed_k, phase=phase)
    PEOPLE.append(root)
    return root, arm, v


def attach(ob, root):
    """a 3D prop that travels with a person and stays when the person becomes a card"""
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    ob.parent = root
    ob.matrix_parent_inverse = root.matrix_world.inverted()
    ob.matrix_world = mw
    ob['keep_with_card'] = True


def paper_bundle_src(name='src_bundle'):
    """a tied bundle of newspapers, about 0.46 x 0.34 x 0.26 m, with its string"""
    mb = MB()
    for k in range(5):
        j = 0.012 * ((k * 7) % 3 - 1)
        mb.box(-0.23 + j, -0.17 - j, k * 0.052, 0.23 + j, 0.17 - j, k * 0.052 + 0.048, PAPER if k % 2 else PAPER_SH)
    mb.box(-0.012, -0.18, -0.004, 0.012, 0.18, 0.268, STRING)
    mb.box(-0.24, -0.012, -0.004, 0.24, 0.012, 0.268, STRING)
    e = assemble(name, mb, (0, 0, -30))
    return e


def paper_src(name='src_paper'):
    """one folded newspaper (no lettering: grey bars)"""
    mb = MB()
    mb.box(-0.16, -0.005, 0, 0.16, 0.005, 0.44, PAPER)
    for z0, z1, a, b in ((0.36, 0.41, -0.13, 0.13), (0.29, 0.33, -0.13, 0.05), (0.06, 0.26, -0.13, -0.02), (0.06, 0.26, 0.01, 0.13)):
        mb.box(a, -0.007, z0, b, 0.007, z1, '#55524c' if z0 > 0.3 else '#a9a69c')
    return assemble(name, mb, (0, 0, -30))


PC = {'__file__': os.path.join(HERE, 'posecards.py')}                                                     # pose cards (ep2/blender/posecards.py): sprite cells the hook can't pick
exec(compile(open(os.path.join(HERE, 'posecards.py'), encoding='utf-8').read(), os.path.join(HERE, 'posecards.py'), 'exec'), PC)
if CARDS_ON:
    PC['aim_handler']()


def pose_or_figure(name, costume, sprite, cell, loc, heading, height=1.7, flip=False, pose=None):
    """a pose card with CARDS=1; the 3D kit figure otherwise (so the 3D preview still has someone there)"""
    if CARDS_ON:
        return PC['pose_card'](name, sprite, cell, loc, height, flip=flip)
    return figure(name, costume, loc, heading, pose=pose, size=height / 1.7)


FX = {'sc': sc, 'lin': lin}
exec(compile(open(os.path.join(EP1, 'fx.py'), encoding='utf-8').read(), os.path.join(EP1, 'fx.py'), 'exec'), FX)
cam, tgt = sc.camera, bpy.data.objects['target']
for ob in (cam, tgt):
    ob.animation_data_clear()
so = bpy.data.objects['sun']
RULES = {}
CAMS = {}
BUNDLE, NEWSPAPER = paper_bundle_src(), paper_src()

if AREA == 'street':
    # ================================================================ THE STREET
    COBBLE, PAVE, KERB, RAIL_ST = '#6d6a6c', '#9b968f', '#b0aba2', '#4c4d52'
    LAWN, PATHC, SNOW = '#7f8268', '#a99f8a', '#e6ebf0'
    W_STONE, W_TRIM, W_BASE = '#a2948a', '#bdb0a2', '#857a76'
    S_WALL, S_TRIM = '#c7b99a', '#ddd2b8'
    T_BRICK, T_TRIM, T_DK = '#8c4f40', '#c9bca6', '#5d3a33'
    N_STONE, N_TRIM, N_BASE = '#cfc5ad', '#e0d8c4', '#b3a88f'
    P_BRICK, P_TRIM = '#7b4034', '#a98a70'
    F1_ST, F1_TR, F2_ST, F2_TR = '#8f7a63', '#a8947a', '#8b8a86', '#a5a49c'
    SLATE, COPPER = '#4f5560', '#6f9a8a'
    RULES.update({COBBLE: (0.2, 7.0, None, 1.0), PAVE: (0.1, 1.1, None, 1.0), LAWN: (0.14, 0.2, None, 1.0), PATHC: (0.08, 2.0, None, 1.0),
                  W_STONE: (0.07, 0.3, 1.15, 0.9), W_BASE: (0.08, 0.3, 0.75, 0.86), S_WALL: (0.07, 0.4, None, 1.0),
                  T_BRICK: (0.1, 0.6, None, 1.0), N_STONE: (0.06, 0.3, 1.13, 0.92), N_BASE: (0.07, 0.3, 0.75, 0.88),
                  P_BRICK: (0.1, 0.6, None, 1.0), F1_ST: (0.08, 0.4, 1.2, 0.92), F2_ST: (0.08, 0.4, None, 1.0),
                  SLATE: (0.1, 0.8, 0.5, 0.88), GILT: (0.1, 0.5, None, 1.0), SNOW: (0.03, 1.0, None, 1.0), WOOD: (0.1, 2.0, None, 1.0)})
    # ---- ground
    box('street', -280, -24, -0.4, 280, -5.5, 0.0, COBBLE)
    box('pave_e', -280, -5.5, -0.4, 280, 30, 0.15, PAVE)
    box('pave_w', -280, -28, -0.4, 280, -24, 0.15, PAVE)
    box('park', -280, -170, -0.4, 280, -28, 0.1, LAWN)
    box('sidest', 26, -5.6, -0.3, 38, 140, 0.02, COBBLE)        # Spruce Street
    box('sidest2', -66, -5.6, -0.3, -56, 140, 0.02, COBBLE)     # Frankfort Street
    g = MB()
    g.box(-280, -5.75, 0.0, 280, -5.5, 0.16, KERB)
    g.box(-280, -24, 0.0, 280, -23.75, 0.16, KERB)
    for y in (-11.2, -12.64, -16.4, -17.84):                  # streetcar tracks (assumed)
        g.box(-280, y - 0.04, 0.0, 280, y + 0.04, 0.025, RAIL_ST)
    x = -150.0
    while x < 150:                                            # paving joints across the pavements
        g.box(x, -5.45, 0.15, x + 0.04, 0.0, 0.156, '#7d7973')
        g.box(x + 0.9, -27.95, 0.15, x + 0.94, -24.05, 0.156, '#7d7973')
        x += 1.8
    rr = random.Random(5)
    for i in range(26):                                       # dirty snow along the kerbs and on the lawn (assumed: February)
        x = rr.uniform(-120, 120)
        y = rr.choice((-6.1, -23.3)) + rr.uniform(-0.15, 0.15)
        g.ico((x, y, 0.02), rr.uniform(0.4, 0.9), SNOW, sq=(1.8, 0.45, 0.22), jit=0.15, seed=i)
    for i in range(34):
        g.ico((rr.uniform(-140, 140), rr.uniform(-120, -31), 0.1), rr.uniform(1.5, 4.5), SNOW, sq=(1.5, 1.0, 0.03), jit=0.2, seed=50 + i)
    # park paths, the fountain basin, benches
    g.box(-280, -50, 0.1, 280, -45.5, 0.12, PATHC)
    g.box(60.0, -64.0, 0.1, 160.0, -28.0, 0.15, PAVE)             # the paved plaza at the park's south tip
    for xg in (-38.0, 20.0):
        g.box(xg - 4, -46, 0.1, xg + 4, -28, 0.12, PATHC)
    FNX, FNY = 20.0, -62.0
    g.lathe(FNX, FNY, [(9.5, 0.1), (9.5, 0.12), (0.1, 0.12)], PATHC, n=20)
    g.lathe(FNX, FNY, [(6.2, 0.1), (6.4, 0.75), (6.0, 0.8), (5.8, 0.5), (0.2, 0.5)], '#9c968a', n=20)
    g.lathe(FNX, FNY, [(5.8, 0.55), (0.1, 0.55)], '#4e6470', n=20)
    g.lathe(FNX, FNY, [(0.7, 0.5), (0.5, 1.7), (1.8, 2.3), (1.9, 2.45), (0.4, 2.4), (0.3, 3.2), (0.9, 3.5), (0.1, 3.6)], '#8d877b', n=10)
    for bx in (6.0, 34.0, -22.0, 60.0):
        g.box(bx - 0.9, -44.9, 0.42, bx + 0.9, -44.4, 0.48, WOOD)
        g.box(bx - 0.9, -44.45, 0.5, bx + 0.9, -44.4, 0.95, WOOD)
        for s_ in (-0.8, 0.8):
            g.box(bx + s_ - 0.04, -44.9, 0.1, bx + s_ + 0.04, -44.4, 0.95, IRON)
    g.build('ground')
    # ---- the park railing (gates at the three paths), stone gate piers
    g = MB()
    GATES = [(-42.0, -34.0), (16.0, 24.0)]
    REND = 60.0                                                 # the railing ends here: south of it the park's tip is an open paved plaza
    x = -150.0
    while x < REND:
        if not any(a - 0.05 <= x <= b for a, b in GATES):
            g.box(x - 0.014, -28.014, 0.3, x + 0.014, -27.986, 1.42, IRON)
            g.poly([(x - 0.035, -28.03, 1.42), (x + 0.035, -28.03, 1.42), (x + 0.035, -27.97, 1.42), (x - 0.035, -27.97, 1.42)],
                   [(x - 0.004, -28.004, 1.58), (x + 0.004, -28.004, 1.58), (x + 0.004, -27.996, 1.58), (x - 0.004, -27.996, 1.58)], IRON)
            if abs((x + 150) % 3.0) < 0.075:
                g.box(x - 0.05, -28.05, 0.3, x + 0.05, -27.95, 1.6, IRON)
                g.ico((x, -28.0, 1.67), 0.075, IRON)
        x += 0.15
    segs = [(-150.0, GATES[0][0]), (GATES[0][1], GATES[1][0]), (GATES[1][1], REND)]
    for a, b in segs:
        g.box(a, -28.12, 0.1, b, -27.88, 0.3, '#8f8a80')
        for z in (0.42, 1.3):
            g.box(a, -28.02, z, b, -27.98, z + 0.045, IRON)
    for a, b in GATES + [(REND, REND)]:
        for xg in (a, b):
            g.box(xg - 0.35, -28.35, 0.1, xg + 0.35, -27.65, 2.1, '#99938a')
            g.box(xg - 0.45, -28.45, 2.1, xg + 0.45, -27.55, 2.3, '#aaa59b')
            g.ico((xg, -28.0, 2.55), 0.28, '#aaa59b')
    g.build('railing')

    # ---- bare trees
    def tree(mb, x, y, h, seed, col='#3a332f'):
        rr = random.Random(seed)

        def br(p, d, L, r, depth):
            q = p + d * L
            mb.cyl(p, q, r, r * 0.68, col, n=6 if depth < 2 else (4 if depth < 4 else 3), caps=False)
            if depth >= 5:
                return
            for i in range(3 if depth == 0 else 2):
                nd = d + Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-0.25, 0.5))) * (0.75 if depth else 0.55)
                nd.normalize()
                nd.z = max(nd.z, 0.12)
                br(q, nd.normalized(), L * rr.uniform(0.62, 0.78), r * 0.62, depth + 1)
        br(Vector((x, y, 0.0)), Vector((rr.uniform(-0.06, 0.06), rr.uniform(-0.06, 0.06), 1)).normalized(), h * 0.36, h * 0.022, 0)

    g = MB()
    TREES = [(-70, -36, 13), (-52, -33.5, 11), (-24, -34, 14), (-6, -39, 12), (8, -33, 13), (33, -34, 12), (48, -39, 15),
             (70.3, -45.9, 11), (100, -47, 13), (118, -38, 15), (-90, -40, 15), (-10, -58, 16), (44, -60, 17), (70, -56, 15), (-44, -62, 17),
             (96, -62, 16), (-78, -66, 18), (4, -84, 18), (60, -88, 19), (-30, -92, 18), (108, -78, 17), (132, -40, 14)]
    for i, (x, y, h) in enumerate(TREES):
        tree(g, x, y, h, 300 + i)
    for ob in g.build('trees'):
        pass

    # ---- gas lamps (lit at dawn), telegraph poles with their wires
    def lamp_src():
        mb = MB()
        mb.lathe(0, 0, [(0.16, 0.0), (0.16, 0.25), (0.09, 0.4), (0.07, 0.9), (0.085, 1.0), (0.055, 1.1), (0.045, 2.7), (0.075, 2.78), (0.03, 2.85)], IRON, n=8)
        mb.box(-0.3, -0.02, 2.5, 0.3, 0.02, 2.54, IRON)        # the ladder bar
        mb.lathe(0, 0, [(0.1, 2.85), (0.2, 3.3), (0.22, 3.34), (0.05, 3.5), (0.03, 3.62)], IRON, n=4)
        mb.lathe(0, 0, [(0.105, 2.87), (0.19, 3.29)], LAMP_GLOW, n=4)
        mb.ico((0, 0, 3.66), 0.045, IRON)
        return mb
    LAMP = assemble('lamp0', lamp_src(), (0, 0, -40))
    LAMPS = [(72.3, -43.4), (64.5, -34.0), (93.0, -38.0)] + [(x, -24.55) for x in (-140, -112, -84, -56, -28, 0, 28, 56, 84, 112, 140)] + [(x, -5.0) for x in (-126, -98, -70, -44, -16, 5, 31, 59, 87, 115)]
    for i, (x, y) in enumerate(LAMPS):
        clone(LAMP, f'lamp{i + 1}', (x, y, 0.15), rz=0.785)
        if DAWN and -80 < x < 120:
            L = bpy.data.lights.new(f'lampl{i}', 'POINT')
            L.energy, L.color, L.shadow_soft_size, L.use_shadow = 260, (1.0, 0.72, 0.4), 0.2, False
            lo = bpy.data.objects.new(f'lampl{i}', L)
            sc.collection.objects.link(lo)
            lo.location = (x, y, 3.25)
    POLE_C = '#4a3a2e'
    POLES = [(-134, -4.6), (-92, -4.6), (-48, -4.6), (-12.0, -4.7), (30, -4.6), (70, -4.6), (112, -4.6), (150, -4.6)]
    POLES_W = [(-105, -24.9), (-60, -24.9), (-20, -24.9), (20, -24.9), (62, -24.9), (104, -24.9), (146, -24.9)]
    ARMS = [(11.6, 1.5), (10.9, 1.5), (10.2, 1.3), (9.5, 1.3), (8.8, 1.1)]
    g = MB()

    def pole(x, y, arms=ARMS, h=12.4):
        g.cyl((x, y, 0.1), (x, y, h), 0.16, 0.11, POLE_C, n=7)
        for z, hw in arms:
            g.box(x - 0.06, y - hw, z - 0.06, x + 0.06, y + hw, z + 0.06, POLE_C)
            g.cyl((x, y - hw * 0.55, z - 0.5), (x, y, z - 0.9), 0.02, 0.02, IRON, n=3, caps=False)
            g.cyl((x, y + hw * 0.55, z - 0.5), (x, y, z - 0.9), 0.02, 0.02, IRON, n=3, caps=False)
            for k in range(6):
                yy = y - hw + 0.12 + k * (2 * hw - 0.24) / 5
                g.cyl((x, yy, z + 0.06), (x, yy, z + 0.2), 0.035, 0.02, '#7fa39a', n=4)

    def wires(pa, pb, arms=ARMS, sag=0.55, col='#1e1d1f', r=0.016):
        for z, hw in arms:
            for k in range(6):
                off = -hw + 0.12 + k * (2 * hw - 0.24) / 5
                prev = None
                for j in range(7):
                    u = j / 6
                    p = (pa[0] + (pb[0] - pa[0]) * u, pa[1] + (pb[1] - pa[1]) * u + off, z + 0.2 - sag * 4 * u * (1 - u) * (1 + 0.15 * ((k * 3 + int(z * 10)) % 3)))
                    if prev:
                        g.cyl(prev, p, r, r, col, n=3, caps=False)
                    prev = p
    for pl in (POLES, POLES_W):
        arms = ARMS if pl is POLES else ARMS[:3]
        for i, (x, y) in enumerate(pl):
            pole(x, y, arms)
            if i:
                wires(pl[i - 1], (x, y), arms)
    for (x, y), (x2, y2) in ((POLES[4], POLES_W[3]), (POLES[1], POLES_W[0])):      # two crossings over the street
        for k in range(4):
            g.cyl((x, y, 11.8 - k * 0.7), ((x + x2) / 2, (y + y2) / 2, 11.0 - k * 0.6), 0.016, 0.016, '#1e1d1f', n=3, caps=False)
            g.cyl(((x + x2) / 2, (y + y2) / 2, 11.0 - k * 0.6), (x2, y2, 11.6 - k * 0.7), 0.016, 0.016, '#1e1d1f', n=3, caps=False)
    g.build('poles')

    # ================================================================ the buildings
    LIT = 0.07 if DAWN else 0.0
    B = MB()

    def mass(name, x0, x1, z1, col, y1=28.0, z0=0.0, y0=0.0):
        return box(name, x0, y0, z0, x1, y1, z1, col)

    def roofsign(F, u0, u1, z, h, bg, bar):
        for u in (u0 + 0.5, (u0 + u1) / 2, u1 - 0.5):
            F.mb.cyl(F.pt(u, -0.6, z - 0.3), F.pt(u, -0.6, z + h), 0.06, 0.06, IRON, n=4)
            F.mb.cyl(F.pt(u, -0.6, z + h * 0.8), F.pt(u, -2.6, z - 0.3), 0.04, 0.04, IRON, n=4)
        signboard(F, u0, u1, z + 0.4, z + h, -0.55, bg, bar, rows=2)

    def flagpole(mb, x, y, z, h, kind='us', w=3.2, seed=0):
        mb.cyl((x, y, z), (x, y, z + h), 0.07, 0.035, '#d8d2c2', n=5)
        mb.ico((x, y, z + h + 0.08), 0.1, GILT)
        flag(f'flag_{x:.0f}_{z:.0f}', (x, y, z + h - w * 0.62), w=w, h=w * 0.6, kind=kind, rz=math.radians(18 + seed * 9), seed=seed)

    # ---------------- the WORLD (Pulitzer) Building
    WX0, WX1, WD = -56.0, -20.0, 30.0
    WZ1, WFH, WNF = 10.4, 3.45, 11                              # top of the three-storey base, storey height, upper storeys
    WZ2 = WZ1 + WFH * WNF                                       # 48.35: the main cornice
    mass('world_base', WX0, WX1, WZ1, W_BASE, y1=WD)
    mass('world_body', WX0 + 0.15, WX1 - 0.15, WZ2, W_STONE, y1=WD, z0=WZ1, y0=0.15)
    mass('world_attic', WX0 + 0.8, WX1 - 0.8, WZ2 + 3.2, W_STONE, y1=WD - 0.8, z0=WZ2, y0=0.8)
    F = Fac(B, WX0, 0.0, 1, 0)
    WL = WX1 - WX0
    # the base: a giant round-arched entrance through three storeys, flanked by three storeys of windows
    F.arch(12.2, 23.8, 0.15, 5.6, 0.0, 0.75, W_TRIM, n=12)
    F.arch(13.3, 22.7, 0.15, 5.6, 0.75, 0.8, '#17161a', n=12)
    for u in (12.2, 22.6):
        F.mb.cyl(F.pt(u + 0.6, 1.05, 0.15), F.pt(u + 0.6, 1.05, 5.4), 0.42, 0.36, '#7c5f58', n=10)
        F.box(u, u + 1.2, 0.3, 1.6, 5.4, 6.0, W_TRIM)
        F.box(u + 0.05, u + 1.15, 0.3, 1.5, 0.15, 0.7, W_TRIM)
    F.box(13.6, 22.4, 0.8, 0.9, 0.15, 3.3, '#3a2a22')
    for u in (14.2, 16.4, 18.6, 20.8):
        F.box(u - 0.9, u + 0.9, 0.9, 0.96, 0.5, 3.0, GLASS[1] if not DAWN else WIN_LIT)
    F.box(13.4, 22.6, 0.8, 1.0, 3.3, 3.6, BRASS)
    F.box(12.0, 24.0, 0.0, 2.2, 0.0, 0.16, W_TRIM)
    F.box(12.6, 23.4, 0.0, 1.7, 0.16, 0.3, W_TRIM)
    bays(F, 0.6, 11.6, 3.9, 2, 3.25, 4, W_BASE, W_TRIM, arch=(1,), lit=LIT, pier=0.8, pd=0.4)
    bays(F, 24.4, 35.4, 3.9, 2, 3.25, 4, W_BASE, W_TRIM, arch=(1,), lit=LIT, pier=0.8, pd=0.4)
    shopfront(F, 0.6, 11.6, 0.15, 3.9, 4, W_TRIM, '#3b2e27', door_bays=(1,), lit=LIT * 3)
    shopfront(F, 24.4, 35.4, 0.15, 3.9, 4, W_TRIM, '#3b2e27', door_bays=(2,), lit=LIT * 3)
    cornice(F, 0, WL, WZ1, W_TRIM, out=0.7, h=0.45)
    # the body: wings of four bays either side of a centre that steps forward, round heads every fourth storey
    bays(F, 0.5, 11.5, WZ1, WNF, WFH, 4, W_STONE, W_TRIM, arch=(3, 7, 10), band=(4, 8), lit=LIT, pd=0.32)
    bays(F, 24.5, 35.5, WZ1, WNF, WFH, 4, W_STONE, W_TRIM, arch=(3, 7, 10), band=(4, 8), lit=LIT, pd=0.32)
    F.box(11.8, 24.2, 0, 0.9, WZ1, WZ2 + 1.2, W_STONE)
    bays(F, 12.4, 23.6, WZ1, WNF, WFH, 5, W_STONE, W_TRIM, d=0.9, arch=(3, 7, 10), band=(0, 4, 8), lit=LIT, pier=0.5, pd=0.34, ww=0.7)
    cornice(F, 0, WL, WZ2, W_TRIM, out=1.2, h=0.6)
    F.poly([(11.4, WZ2 + 1.2), (24.6, WZ2 + 1.2), (18.0, WZ2 + 5.0)], 0.2, 1.1, W_TRIM)      # the pediment over the centre
    F.poly([(13.0, WZ2 + 1.5), (23.0, WZ2 + 1.5), (18.0, WZ2 + 4.3)], 1.1, 1.16, W_STONE)
    F.disc(18.0, WZ2 + 2.6, 0.75, 1.16, 1.22, GLASS[0])
    bays(F, 1.2, 10.8, WZ2 + 0.3, 1, 2.9, 4, W_STONE, W_TRIM, d=-0.8, pd=0.25, lit=LIT)
    bays(F, 25.2, 34.8, WZ2 + 0.3, 1, 2.9, 4, W_STONE, W_TRIM, d=-0.8, pd=0.25, lit=LIT)
    for u in (0.5, 11.5, 24.5, 35.5):                           # urns on the attic corners
        B.lathe(WX0 + u, 0.6, [(0.35, WZ2 + 0.6), (0.2, WZ2 + 1.0), (0.42, WZ2 + 1.5), (0.1, WZ2 + 2.0)], W_TRIM, n=6)
    # the bare south wall above the Sun building: a few windows and a big painted sign (invented; no lettering)
    FS = Fac(B, WX1, 0.0, 0, 1)
    signboard(FS, 4.0, 26.0, 30.0, 41.0, 0.0, '#3d4660', '#d9d0b6', rows=3)
    bays(FS, 3.0, 27.0, 22.0, 2, 3.45, 6, W_STONE, W_TRIM, pd=0.2, lit=LIT)
    bays(FS, 3.0, 27.0, WZ2 - 2 * WFH, 2, WFH, 6, W_STONE, W_TRIM, pd=0.2, arch=(1,), lit=LIT)
    cornice(FS, 0, WD, WZ2, W_TRIM, out=1.2, h=0.6)
    FN = Fac(B, WX0, WD, 0, -1)                                  # the north side, on Frankfort Street
    bays(FN, 1.0, WD - 1.0, WZ1, WNF, WFH, 8, W_STONE, W_TRIM, arch=(3, 7, 10), band=(4, 8), lit=LIT, pd=0.3)
    bays(FN, 1.0, WD - 1.0, 3.9, 2, 3.25, 8, W_BASE, W_TRIM, arch=(1,), lit=LIT, pier=0.8, pd=0.4)
    cornice(FN, 0, WD, WZ2, W_TRIM, out=1.2, h=0.6)
    cornice(FN, 0, WD, WZ1, W_TRIM, out=0.7, h=0.45)
    # the drum, the gilded dome and the lantern
    DCX, DCY = (WX0 + WX1) / 2, 12.5
    DZ0 = WZ2 + 3.2
    B.lathe(DCX, DCY, [(10.2, DZ0), (10.2, DZ0 + 1.6), (9.6, DZ0 + 1.6), (9.6, DZ0 + 2.2)], W_TRIM, n=16)
    DZ1 = DZ0 + 2.2
    DRH = 7.4
    B.lathe(DCX, DCY, [(8.3, DZ1), (8.3, DZ1 + DRH)], W_STONE, n=16)
    for k in range(16):
        a = 2 * math.pi * (k + 0.5) / 16
        ca, sa = math.cos(a), math.sin(a)
        B.cyl((DCX + 9.0 * ca, DCY + 9.0 * sa, DZ1), (DCX + 9.0 * ca, DCY + 9.0 * sa, DZ1 + DRH - 0.5), 0.36, 0.3, W_TRIM, n=7)
        B.obox((DCX + 9.0 * ca, DCY + 9.0 * sa, DZ1 + DRH - 0.25), (0.95, 0.95, 0.5), W_TRIM, rz=a)
        a2 = 2 * math.pi * k / 16
        c2, s2 = math.cos(a2), math.sin(a2)
        B.obox((DCX + 8.2 * c2, DCY + 8.2 * s2, DZ1 + 3.4), (0.35, 1.5, 4.6), WIN_LIT if (DAWN and k % 5 == 0) else GLASS[k % 4], rz=a2)
        B.obox((DCX + 8.3 * c2, DCY + 8.3 * s2, DZ1 + 5.95), (0.5, 1.9, 0.4), W_TRIM, rz=a2)
        B.obox((DCX + 8.3 * c2, DCY + 8.3 * s2, DZ1 + 0.85), (0.5, 1.9, 0.3), W_TRIM, rz=a2)
    DZ2 = DZ1 + DRH
    B.lathe(DCX, DCY, [(9.7, DZ2), (9.9, DZ2 + 0.5), (9.2, DZ2 + 0.5), (9.2, DZ2 + 1.1), (8.6, DZ2 + 1.1)], W_TRIM, n=16)
    DZ3 = DZ2 + 1.1
    DR, DH = 8.5, 10.6
    prof = [(DR * math.cos(math.radians(t)) ** 0.85, DZ3 + DH * math.sin(math.radians(t))) for t in range(0, 81, 10)]
    DOME_M = mat(GILT)
    B.lathe(DCX, DCY, prof, GILT, n=16)
    GILT_LT = '#f0c458'
    for k in range(16):                                         # the ribs
        a = 2 * math.pi * (k + 0.5) / 16
        prev = None
        for r_, z_ in prof:
            p = (DCX + (r_ + 0.1) * math.cos(a), DCY + (r_ + 0.1) * math.sin(a), z_ + 0.05)
            if prev:
                B.cyl(prev, p, 0.2, 0.17, GILT_LT, n=4, caps=False)
            prev = p
        a2 = 2 * math.pi * k / 16                               # a ring of round windows low on the dome
        r_, z_ = prof[2]
        B.cyl((DCX + (r_ - 0.25) * math.cos(a2), DCY + (r_ - 0.25) * math.sin(a2), z_ - 0.2), (DCX + (r_ + 0.22) * math.cos(a2), DCY + (r_ + 0.22) * math.sin(a2), z_ + 0.05), 0.62, 0.62, GLASS[0], n=8)
        B.cyl((DCX + (r_ - 0.25) * math.cos(a2), DCY + (r_ - 0.25) * math.sin(a2), z_ - 0.2), (DCX + (r_ + 0.16) * math.cos(a2), DCY + (r_ + 0.16) * math.sin(a2), z_ + 0.02), 0.8, 0.8, GILT_LT, n=8)
    LZ = prof[-1][1]
    LR = prof[-1][0]
    B.lathe(DCX, DCY, [(LR + 0.5, LZ - 0.2), (LR + 0.6, LZ + 0.35), (LR + 0.1, LZ + 0.35)], GILT_LT, n=12)
    B.lathe(DCX, DCY, [(LR - 0.5, LZ + 0.3), (LR - 0.5, LZ + 4.0)], WIN_LIT if DAWN else GLASS[2], n=8)
    for k in range(8):
        a = 2 * math.pi * k / 8
        B.cyl((DCX + LR * math.cos(a), DCY + LR * math.sin(a), LZ + 0.35), (DCX + LR * math.cos(a), DCY + LR * math.sin(a), LZ + 4.0), 0.16, 0.14, GILT_LT, n=5)
    B.lathe(DCX, DCY, [(LR + 0.45, LZ + 4.0), (LR + 0.5, LZ + 4.35), (LR * 0.9, LZ + 4.5), (LR * 0.6, LZ + 5.6), (0.25, LZ + 6.4), (0.12, LZ + 7.6)], GILT, n=12)
    B.ico((DCX, DCY, LZ + 7.9), 0.36, GILT_LT)
    DOME_TOP = LZ + 8.2
    flagpole(B, DCX, DCY, DOME_TOP - 0.2, 6.0, w=3.6, seed=1)
    B.build('world')

    # ---------------- the SUN: old, five storeys, mansard, a sign on the roof; the cable office on the ground floor
    SX0, SX1 = -20.0, -2.0
    SZ0, SFH = 4.4, 3.35
    SZ1 = SZ0 + 4 * SFH
    mass('sun_body', SX0, SX1, SZ1, S_WALL, y1=24.0)
    F = Fac(B, SX0, 0.0, 1, 0)
    bays(F, 0.6, 17.4, SZ0, 4, SFH, 6, S_WALL, S_TRIM, band=(0,), pd=0.22, lit=LIT, ww=0.55)
    for f in range(4):                                          # shutters
        for k in range(6):
            uc = 0.6 + (k + 0.5) * 2.8
            for s_ in (-1, 1):
                F.box(uc + s_ * 0.9 - 0.2, uc + s_ * 0.9 + 0.2, 0.0, 0.06, SZ0 + f * SFH + 0.95, SZ0 + (f + 1) * SFH - 0.6, '#4d5a4a')
    shopfront(F, 0.4, 17.6, 0.15, SZ0 - 0.15, 5, S_TRIM, '#3d4a3c', door_bays=(1, 4), awn=('#8a3c34', '#e2d9c2'), lit=LIT * 4)
    signboard(F, 1.0, 17.0, SZ0 - 0.72, SZ0 - 0.1, 0.42, '#2f3b33', '#d8cfb4', rows=1)
    cornice(F, 0, 18, SZ1, S_TRIM, out=0.8, h=0.45)
    B.poly([(SX0, 0.2, SZ1 + 0.45), (SX1, 0.2, SZ1 + 0.45), (SX1, 24, SZ1 + 0.45), (SX0, 24, SZ1 + 0.45)],
           [(SX0 + 0.3, 2.2, SZ1 + 3.2), (SX1 - 0.3, 2.2, SZ1 + 3.2), (SX1 - 0.3, 22, SZ1 + 3.2), (SX0 + 0.3, 22, SZ1 + 3.2)], SLATE)
    for k in range(5):                                          # dormers
        u = 2.2 + k * 3.4
        F.box(u - 0.7, u + 0.7, -1.4, 0.05, SZ1 + 0.6, SZ1 + 2.3, S_TRIM)
        F.box(u - 0.45, u + 0.45, 0.05, 0.1, SZ1 + 0.8, SZ1 + 2.0, GLASS[k % 4])
        F.poly([(u - 0.85, SZ1 + 2.3), (u + 0.85, SZ1 + 2.3), (u, SZ1 + 2.95)], -1.4, 0.15, SLATE)
    roofsign(F, 2.0, 16.0, SZ1 + 3.2, 3.4, '#27303a', '#e3d9bd')
    for u, y in ((3.0, 16.0), (14.5, 12.0)):                    # chimneys
        B.box(SX0 + u - 0.6, y - 0.5, SZ1 + 3.0, SX0 + u + 0.6, y + 0.5, SZ1 + 5.6, '#8a5a48')
        B.box(SX0 + u - 0.7, y - 0.6, SZ1 + 5.6, SX0 + u + 0.7, y + 0.6, SZ1 + 5.85, '#6d4638')
    SUN_CHIM = (SX0 + 3.0, 16.0, SZ1 + 5.9)
    # the cable office: the first-floor window (bay 3) with a porcelain entry tube, a board beside it, a lit shop below
    CAB_U = 0.6 + 3.5 * 2.8                                      # the centre of bay 3
    CAB_WIN = (SX0 + CAB_U, 0.0, SZ0 + 2.1)
    F.box(CAB_U - 1.05, CAB_U + 1.05, 0.0, 0.1, SZ0 + 0.95, SZ0 + SFH - 0.6, WIN_LIT)
    F.box(CAB_U - 0.04, CAB_U + 0.04, 0.1, 0.2, SZ0 + 0.95, SZ0 + SFH - 0.6, FRAME)
    F.box(CAB_U - 1.05, CAB_U + 1.05, 0.1, 0.2, SZ0 + 1.8, SZ0 + 1.88, FRAME)
    B.cyl(F.pt(CAB_U + 0.55, 0.05, SZ0 + 2.3), F.pt(CAB_U + 0.55, 0.5, SZ0 + 2.3), 0.13, 0.1, '#e9e4d6', n=8)
    B.cyl(F.pt(CAB_U + 0.55, 0.0, SZ0 + 2.3), F.pt(CAB_U + 0.55, 0.3, SZ0 + 2.3), 0.2, 0.2, BRASS, n=8)
    F.box(CAB_U - 1.2, CAB_U + 1.2, 0.0, 0.5, SZ0 + 0.7, SZ0 + 0.8, IRON)                    # an iron shelf of insulators under the window
    for k in range(5):
        B.cyl(F.pt(CAB_U - 0.9 + k * 0.45, 0.35, SZ0 + 0.8), F.pt(CAB_U - 0.9 + k * 0.45, 0.35, SZ0 + 0.95), 0.045, 0.03, '#7fa39a', n=5)
    B.build('sun')

    # ---------------- the TRIBUNE: red brick, stone bands, a mansard, the tall clock tower; the bulletin board
    TX0, TX1 = -2.0, 26.0
    TZ0, TFH, TNF = 5.2, 3.5, 8
    TZ1 = TZ0 + TFH * TNF                                       # 33.2
    mass('trib_body', TX0, TX1, TZ1, T_BRICK, y1=28.0)
    F = Fac(B, TX0, 0.0, 1, 0)
    TL = TX1 - TX0
    TU0, TU1 = 9.5, 18.5                                        # the tower, standing forward of the front
    TWC = TX0 + (TU0 + TU1) / 2
    bays(F, 0.5, TU0 - 0.3, TZ0, TNF, TFH, 3, T_BRICK, T_TRIM, arch=(2, 5), band=(0, 3, 6), lit=LIT, pd=0.3)
    bays(F, TU1 + 0.3, TL - 0.5, TZ0, TNF, TFH, 3, T_BRICK, T_TRIM, arch=(2, 5), band=(0, 3, 6), lit=LIT, pd=0.3)
    for f in range(TNF):                                        # bands of dark brick at each floor
        for a, b in ((0.5, TU0 - 0.3), (TU1 + 0.3, TL - 0.5)):
            F.box(a, b, 0, 0.05, TZ0 + f * TFH + 0.45, TZ0 + f * TFH + 0.62, T_DK)
    shopfront(F, 0.4, TU0 - 0.2, 0.15, TZ0 - 0.15, 3, T_TRIM, '#33291f', door_bays=(), awn=('#30463f', '#d9d0b6'), lit=LIT * 4)
    shopfront(F, TU1 + 0.2, TL - 0.4, 0.15, TZ0 - 0.15, 3, T_TRIM, '#33291f', door_bays=(), lit=LIT * 4)
    cornice(F, 0, TL, TZ1, T_TRIM, out=0.9, h=0.5)
    B.poly([(TX0, 0.2, TZ1 + 0.5), (TX1, 0.2, TZ1 + 0.5), (TX1, 28, TZ1 + 0.5), (TX0, 28, TZ1 + 0.5)],
           [(TX0 + 0.5, 2.6, TZ1 + 4.6), (TX1 - 0.5, 2.6, TZ1 + 4.6), (TX1 - 0.5, 25.4, TZ1 + 4.6), (TX0 + 0.5, 25.4, TZ1 + 4.6)], SLATE)
    for u in (2.0, 5.0, 8.0, 20.0, 23.0, 26.0):
        F.box(u - 0.75, u + 0.75, -1.9, 0.05, TZ1 + 0.7, TZ1 + 2.9, T_BRICK)
        F.box(u - 0.45, u + 0.45, 0.05, 0.1, TZ1 + 1.0, TZ1 + 2.5, GLASS[int(u) % 4])
        F.poly([(u - 0.95, TZ1 + 2.9), (u + 0.95, TZ1 + 2.9), (u, TZ1 + 4.2)], -1.9, 0.2, SLATE)
    # the tower
    TTZ = 47.0                                                  # top of the shaft, under the clock stage
    B.box(TX0 + TU0, -0.8, 0.0, TX0 + TU1, 8.2, TTZ, T_BRICK)
    FT = Fac(B, TX0 + TU0, -0.8, 1, 0)
    FTS = Fac(B, TX0 + TU1, -0.8, 0, 1)
    FTN = Fac(B, TX0 + TU0, 8.2, 0, -1)
    TWW = TU1 - TU0
    FT.arch(1.6, TWW - 1.6, 0.15, 3.3, 0.0, 0.5, T_TRIM, n=10)                    # the entrance
    FT.arch(2.2, TWW - 2.2, 0.15, 3.3, 0.5, 0.55, '#17161a', n=10)
    FT.box(2.4, TWW - 2.4, 0.55, 0.62, 0.15, 2.9, '#3a2a22')
    FT.box(1.2, TWW - 1.2, 0.0, 1.5, 0.0, 0.16, T_TRIM)
    bays(FT, 0.6, TWW - 0.6, TZ0 + 0.6, 2, 3.5, 3, T_BRICK, T_TRIM, arch=(1,), lit=LIT, pd=0.3)
    bays(FT, 0.6, TWW - 0.6, TZ0 + 7.6, 9, 3.5, 3, T_BRICK, T_TRIM, arch=(2, 5, 8), band=(0, 3, 6), lit=LIT, pd=0.3)
    for FF in (FTS, FTN):
        bays(FF, 0.6, 8.4, TZ1 + 1.0, 3, 3.5, 3, T_BRICK, T_TRIM, arch=(2,), band=(0,), lit=LIT, pd=0.3)
    for FF in (FT, FTS, FTN):                                   # the clock stage: corbels, the faces, a gallery
        cornice(FF, 0, TWW, TTZ, T_TRIM, out=0.7, h=0.5, dent=0.7)
    CKZ = TTZ + 3.6
    B.box(TX0 + TU0 - 0.2, -1.0, TTZ + 0.5, TX0 + TU1 + 0.2, 8.4, TTZ + 7.0, T_BRICK)
    CLOCK = emit('clock_face', '#f3e6c4', 1.6 if DAWN else 0.9)
    for FF, uu in ((Fac(B, TX0 + TU0 - 0.2, -1.0, 1, 0), TWW / 2 + 0.2), (Fac(B, TX0 + TU1 + 0.2, -1.0, 0, 1), 4.7), (Fac(B, TX0 + TU0 - 0.2, 8.4, 0, -1), 4.7)):
        FF.disc(uu, CKZ, 2.75, 0.0, 0.2, T_TRIM, n=20)
        FF.disc(uu, CKZ, 2.35, 0.2, 0.26, CLOCK, n=20)
        for k in range(12):
            a = 2 * math.pi * k / 12
            FF.box(uu + 2.0 * math.cos(a) - 0.09, uu + 2.0 * math.cos(a) + 0.09, 0.26, 0.3, CKZ + 2.0 * math.sin(a) - 0.09, CKZ + 2.0 * math.sin(a) + 0.09, '#2a2420')
        FF.poly([(uu - 0.09, CKZ), (uu + 0.09, CKZ), (uu + 0.75, CKZ + 1.25), (uu + 0.6, CKZ + 1.32)], 0.27, 0.32, '#2a2420')     # the hands: ten to seven
        FF.poly([(uu - 0.07, CKZ - 0.05), (uu + 0.07, CKZ + 0.05), (uu - 1.55, CKZ + 1.0), (uu - 1.62, CKZ + 0.9)], 0.27, 0.32, '#2a2420')
        cornice(FF, -0.0, TWW + 0.4, TTZ + 7.0, T_TRIM, out=0.8, h=0.45, dent=0.7)
    SPZ = TTZ + 7.45
    cx_, cy_ = TWC, 3.7
    hw_ = TWW / 2 + 0.2
    B.poly([(cx_ - hw_, cy_ - 4.7, SPZ), (cx_ + hw_, cy_ - 4.7, SPZ), (cx_ + hw_, cy_ + 4.7, SPZ), (cx_ - hw_, cy_ + 4.7, SPZ)],
           [(cx_ - 0.5, cy_ - 0.5, SPZ + 10.5), (cx_ + 0.5, cy_ - 0.5, SPZ + 10.5), (cx_ + 0.5, cy_ + 0.5, SPZ + 10.5), (cx_ - 0.5, cy_ + 0.5, SPZ + 10.5)], SLATE)
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):                                     # corner pinnacles
            B.lathe(cx_ + sx_ * (hw_ - 0.5), cy_ + sy_ * 4.2, [(0.55, SPZ), (0.55, SPZ + 1.6), (0.75, SPZ + 1.7), (0.05, SPZ + 4.0)], T_TRIM, n=6)
    for k, zz in enumerate((SPZ + 2.2, SPZ + 5.0)):             # spire lights
        w_ = 0.9 - k * 0.25
        B.poly([(cx_ - w_, cy_ - 4.7 + (zz - SPZ) * 0.4 - 1.2, zz), (cx_ + w_, cy_ - 4.7 + (zz - SPZ) * 0.4 - 1.2, zz), (cx_ + w_, cy_ - 4.7 + (zz - SPZ) * 0.4 + 0.3, zz), (cx_ - w_, cy_ - 4.7 + (zz - SPZ) * 0.4 + 0.3, zz)],
               [(cx_ - w_, cy_ - 4.7 + (zz - SPZ) * 0.4 - 1.2, zz + 1.2), (cx_ + w_, cy_ - 4.7 + (zz - SPZ) * 0.4 - 1.2, zz + 1.2), (cx_, cy_ - 4.7 + (zz - SPZ) * 0.4 + 0.9, zz + 1.9), (cx_, cy_ - 4.7 + (zz - SPZ) * 0.4 + 0.9, zz + 1.9)], SLATE)
    B.lathe(cx_, cy_, [(0.7, SPZ + 10.5), (0.3, SPZ + 11.2), (0.5, SPZ + 11.6), (0.08, SPZ + 12.6)], COPPER, n=6)
    TRIB_TOP = SPZ + 12.6
    flagpole(B, cx_, cy_, TRIB_TOP - 0.2, 5.0, w=3.0, seed=2)
    # the south side on Spruce Street
    FS = Fac(B, TX1, 0.0, 0, 1)
    bays(FS, 0.6, 27.4, TZ0, TNF, TFH, 7, T_BRICK, T_TRIM, arch=(2, 5), band=(0, 3, 6), lit=LIT, pd=0.3)
    shopfront(FS, 0.4, 27.6, 0.15, TZ0 - 0.15, 7, T_TRIM, '#33291f', door_bays=(3,), lit=LIT * 3)
    cornice(FS, 0, 28, TZ1, T_TRIM, out=0.9, h=0.5)
    # the bulletin board: a big dark board on an iron frame over the shop windows, sheets of bulletins pinned to it
    BB0, BB1, BBZ0, BBZ1 = TU1 + 1.0, TL - 0.9, 2.55, 5.9       # u range on the Tribune front; x = TX0 + u
    F.box(BB0, BB1, 0.42, 0.56, BBZ0, BBZ1, '#23262b')
    for a, b, c, e in ((BB0 - 0.12, BB1 + 0.12, BBZ0 - 0.12, BBZ0), (BB0 - 0.12, BB1 + 0.12, BBZ1, BBZ1 + 0.16), (BB0 - 0.12, BB0, BBZ0, BBZ1), (BB1, BB1 + 0.12, BBZ0, BBZ1)):
        F.box(a, b, 0.42, 0.66, c, e, WOOD_DK)
    rr = random.Random(77)
    F.box(BB0 + 0.3, BB1 - 0.3, 0.56, 0.6, BBZ1 - 0.75, BBZ1 - 0.25, PAPER)                 # the heading strip: one long bar
    F.box(BB0 + 0.6, BB1 - 0.6, 0.6, 0.62, BBZ1 - 0.62, BBZ1 - 0.38, '#2b2b31')
    u = BB0 + 0.3
    k = 0
    while u < BB1 - 1.2:                                        # the bulletins: sheets with bars for lines
        w_ = rr.uniform(1.0, 1.5)
        zt = BBZ1 - 0.95 - rr.uniform(0, 0.08)
        zb = BBZ0 + rr.uniform(0.15, 0.9)
        F.box(u, u + w_, 0.56, 0.585 + 0.004 * (k % 3), zb, zt, PAPER if k % 3 else '#e2d8b8')
        z = zt - 0.2
        first = True
        while z > zb + 0.15:
            h_ = 0.16 if first else 0.055
            F.box(u + 0.1, u + w_ - rr.uniform(0.1, 0.45 if not first else 0.12), 0.59, 0.6, z - h_, z, '#26262c' if first else '#5b5a5e')
            z -= h_ + (0.12 if first else 0.075)
            first = False
        u += w_ + rr.uniform(0.05, 0.14)
        k += 1
    for u_ in (BB0 + 0.4, (BB0 + BB1) / 2, BB1 - 0.4):          # two gas brackets over the board
        B.cyl(F.pt(u_, 0.5, BBZ1 + 0.2), F.pt(u_, 1.3, BBZ1 + 0.75), 0.03, 0.03, IRON, n=4)
        B.ico(F.pt(u_, 1.3, BBZ1 + 0.62), 0.13, LAMP_GLOW)
    BOARD_X0, BOARD_X1 = TX0 + BB0, TX0 + BB1
    B.build('tribune')

    # ---------------- the TIMES: pale stone, tall round-arched arcades, a steep roof with gabled dormers
    NX0, NX1 = 38.0, 64.0
    NZ0, NFH, NNF = 6.0, 3.4, 12
    NZ1 = NZ0 + NFH * NNF                                       # 46.8
    mass('times_base', NX0, NX1, NZ0, N_BASE, y1=27.0)
    mass('times_body', NX0 + 0.1, NX1 - 0.1, NZ1, N_STONE, y1=27.0, z0=NZ0, y0=0.1)
    F = Fac(B, NX0, 0.0, 1, 0)
    NL = NX1 - NX0
    for k in range(5):                                          # the ground floor: five big arches
        a = 0.8 + k * 4.9
        F.arch(a, a + 4.5, 0.15, 3.3, 0.0, 0.5, N_TRIM, n=10)
        F.arch(a + 0.55, a + 3.95, 0.15, 3.3, 0.5, 0.56, GLASS[k % 4] if (k != 2) else '#17161a', n=10)
        F.box(a + 0.55, a + 3.95, 0.56, 0.64, 2.9, 3.05, '#33291f')
        if k == 2:
            F.box(a + 0.9, a + 3.6, 0.56, 0.62, 0.15, 2.9, '#3a2a22')
            F.box(a + 0.2, a + 4.3, 0.0, 1.4, 0.0, 0.16, N_TRIM)
        else:
            F.box(a + 0.55, a + 3.95, 0.5, 0.7, 0.15, 0.9, N_BASE)
    cornice(F, 0, NL, NZ0, N_TRIM, out=0.6, h=0.4)
    bays(F, 0.6, NL - 0.6, NZ0, NNF, NFH, 7, N_STONE, N_TRIM, arch=(2, 5, 8, 11), band=(3, 6, 9), lit=LIT, pier=0.7, pd=0.42, ww=0.66)
    cornice(F, 0, NL, NZ1, N_TRIM, out=1.1, h=0.6)
    FS = Fac(B, NX1, 0.0, 0, 1)
    bays(FS, 0.6, 26.4, NZ1 - 3 * NFH, 3, NFH, 7, N_STONE, N_TRIM, arch=(2,), lit=LIT, pd=0.3)
    FN = Fac(B, NX0, 27.0, 0, -1)                                # the north side, on Spruce Street
    bays(FN, 0.6, 26.4, NZ0, NNF, NFH, 7, N_STONE, N_TRIM, arch=(2, 5, 8, 11), band=(3, 6, 9), lit=LIT, pier=0.7, pd=0.42, ww=0.66)
    cornice(FN, 0, 27, NZ1, N_TRIM, out=1.1, h=0.6)
    cornice(FN, 0, 27, NZ0, N_TRIM, out=0.6, h=0.4)
    B.poly([(NX0, 0.2, NZ1 + 0.6), (NX1, 0.2, NZ1 + 0.6), (NX1, 27, NZ1 + 0.6), (NX0, 27, NZ1 + 0.6)],
           [(NX0 + 1.5, 6.0, NZ1 + 6.2), (NX1 - 1.5, 6.0, NZ1 + 6.2), (NX1 - 1.5, 21, NZ1 + 6.2), (NX0 + 1.5, 21, NZ1 + 6.2)], SLATE)
    for u in (9.5, 14.5, 19.5):                                 # gabled dormers
        F.box(u - 1.2, u + 1.2, -2.4, 0.1, NZ1 + 0.6, NZ1 + 3.4, N_STONE)
        F.poly([(u - 1.5, NZ1 + 3.4), (u + 1.5, NZ1 + 3.4), (u, NZ1 + 5.4)], -2.4, 0.25, N_TRIM)
        F.arch(u - 0.6, u + 0.6, NZ1 + 1.0, NZ1 + 2.3, 0.1, 0.16, GLASS[1], n=6)
    # the corner clock turret (INVENTED, after the plate's second clock tower)
    QX0, QX1 = NX0, NX0 + 6.0
    B.box(QX0 - 0.3, -0.3, 0.0, QX1, 5.7, NZ1 + 8.0, N_STONE)
    FQ = Fac(B, QX0 - 0.3, -0.3, 1, 0)
    FQN = Fac(B, QX0 - 0.3, 5.7, 0, -1)
    bays(FQ, 0.5, 5.8, NZ0, NNF, NFH, 2, N_STONE, N_TRIM, arch=(2, 5, 8, 11), band=(0, 3, 6, 9), lit=LIT, pd=0.3)
    FQ.arch(1.2, 5.1, 0.15, 3.0, 0.0, 0.4, N_TRIM, n=10)
    FQ.arch(1.7, 4.6, 0.15, 3.0, 0.4, 0.46, GLASS[2], n=10)
    for FF, uu in ((FQ, 3.15), (FQN, 3.0)):
        cornice(FF, 0, 6.3 if FF is FQ else 6.0, NZ1 + 1.0, N_TRIM, out=0.6, h=0.4, dent=0.6)
        FF.disc(uu, NZ1 + 4.6, 2.2, 0.0, 0.18, N_TRIM, n=18)
        FF.disc(uu, NZ1 + 4.6, 1.85, 0.18, 0.24, CLOCK, n=18)
        for k in range(12):
            a = 2 * math.pi * k / 12
            FF.box(uu + 1.55 * math.cos(a) - 0.07, uu + 1.55 * math.cos(a) + 0.07, 0.24, 0.28, NZ1 + 4.6 + 1.55 * math.sin(a) - 0.07, NZ1 + 4.6 + 1.55 * math.sin(a) + 0.07, '#2a2420')
        FF.poly([(uu - 0.07, NZ1 + 4.6), (uu + 0.07, NZ1 + 4.6), (uu + 0.6, NZ1 + 5.6), (uu + 0.47, NZ1 + 5.66)], 0.25, 0.3, '#2a2420')
        FF.poly([(uu - 0.06, NZ1 + 4.55), (uu + 0.06, NZ1 + 4.65), (uu - 1.2, NZ1 + 5.4), (uu - 1.27, NZ1 + 5.3)], 0.25, 0.3, '#2a2420')
        cornice(FF, 0, 6.3 if FF is FQ else 6.0, NZ1 + 8.0, N_TRIM, out=0.7, h=0.4, dent=0.6)
    qx, qy = (QX0 - 0.3 + QX1) / 2, 2.7
    B.poly([(QX0 - 0.6, -0.6, NZ1 + 8.4), (QX1 + 0.3, -0.6, NZ1 + 8.4), (QX1 + 0.3, 6.0, NZ1 + 8.4), (QX0 - 0.6, 6.0, NZ1 + 8.4)],
           [(qx - 0.3, qy - 0.3, NZ1 + 15.5), (qx + 0.3, qy - 0.3, NZ1 + 15.5), (qx + 0.3, qy + 0.3, NZ1 + 15.5), (qx - 0.3, qy + 0.3, NZ1 + 15.5)], SLATE)
    B.lathe(qx, qy, [(0.4, NZ1 + 15.5), (0.15, NZ1 + 16.0), (0.3, NZ1 + 16.3), (0.05, NZ1 + 17.2)], COPPER, n=6)
    flagpole(B, NX1 - 6.0, 8.0, NZ1 + 6.0, 6.5, w=3.4, seed=3)
    B.build('times')

    # ---------------- fillers: brick and iron (loosely the Potter Building), blocks north and south, the far city
    PX0, PX1 = 64.0, 96.0
    PZ0, PFH, PNF = 5.6, 3.4, 10
    PZ1 = PZ0 + PFH * PNF
    mass('potter', PX0, PX1, PZ1, P_BRICK, y1=28.0)
    F = Fac(B, PX0, 0.0, 1, 0)
    bays(F, 0.8, 31.2, PZ0, PNF, PFH, 8, P_BRICK, P_TRIM, arch=(3, 7, 9), band=(0, 4, 8), lit=LIT, pier=0.9, pd=0.5, ww=0.7)
    shopfront(F, 0.6, 31.4, 0.15, PZ0 - 0.15, 8, P_TRIM, '#2f2a26', door_bays=(2, 6), awn=('#7a5a2e', '#d9d0b6'), lit=LIT * 4)
    signboard(F, 9.0, 23.0, PZ0 - 0.72, PZ0 - 0.1, 0.42, '#1f2a36', '#d8c58a', rows=1)
    cornice(F, 0, 32, PZ1, P_TRIM, out=1.0, h=0.6)
    for k in range(9):
        u = 0.8 + k * 3.8
        B.lathe(PX0 + u, 0.35, [(0.5, PZ1 + 0.6), (0.5, PZ1 + 1.6), (0.7, PZ1 + 1.7), (0.05, PZ1 + 3.2)], P_TRIM, n=4)
    FN = Fac(B, PX0, 28.0, 0, -1)
    signboard(FN, 4.0, 24.0, NZ1 - 12.0, NZ1 - 4.0, 0.0, '#5a2f2a', '#e0d4b4', rows=2)
    B.build('potter')
    FILL = [(-100.0, -66.0, 26.0, F1_ST, F1_TR, 7, 9), (100.0, 150.0, 34.0, F2_ST, F2_TR, 9, 12), (154.0, 200.0, 26.0, F1_ST, F1_TR, 7, 11),
            (-170.0, -124.0, 30.0, F2_ST, F2_TR, 8, 11), (-220.0, -174.0, 22.0, F1_ST, F1_TR, 6, 11)]
    for i, (x0, x1, h, wc, tc_, nf, nb) in enumerate(FILL):
        mass(f'fill{i}', x0, x1, h, wc)
        F = Fac(B, x0, 0.0, 1, 0)
        fh = (h - 5.0) / nf
        bays(F, 0.6, x1 - x0 - 0.6, 5.0, nf, fh, nb, wc, tc_, arch=(nf - 1,), band=(0, nf // 2), lit=LIT, pd=0.35, mull=abs(x0) < 110)
        shopfront(F, 0.5, x1 - x0 - 0.5, 0.15, 4.85, nb, tc_, '#33291f', door_bays=(2, nb - 3), awn=('#8a3c34', '#e2d9c2') if i == 0 else None, lit=LIT * 3)
        cornice(F, 0, x1 - x0, h, tc_, out=0.9, h=0.5)
        for FF, L in ((Fac(B, x1, 0.0, 0, 1), 28.0), (Fac(B, x0, 28.0, 0, -1), 28.0)):
            bays(FF, 0.6, L - 0.6, 5.0, nf, fh, 7, wc, tc_, lit=LIT, pd=0.3, mull=False)
            cornice(FF, 0, L, h, tc_, out=0.9, h=0.5)
        if i == 0:
            signboard(Fac(B, x1, 0.0, 0, 1), 3.0, 25.0, h - 9.0, h - 3.0, 0.3, '#d8cdb0', '#3a2e2a', rows=2)
        B.box(x0 + 5, 10, h, x0 + 9, 14, h + 3.0, '#5d4a40')           # a roof house and a water tank
        B.lathe(x1 - 8, 16, [(1.6, h + 1.2), (1.7, h + 4.2), (0.1, h + 5.2)], WOOD_DK, n=8)
        for s_ in (-1, 1):
            B.cyl((x1 - 8 + s_, 16 + s_, h), (x1 - 8 + s_, 16 + s_, h + 1.2), 0.08, 0.08, IRON, n=4)
    B.build('fillers')
    rr = random.Random(9)
    FAR = MB()
    FARC = ['#8d8a90', '#9a8f8a', '#857f88', '#a09a94', '#7f7a80']
    for i in range(46):                                         # the city behind the row and down the side streets
        x = rr.uniform(-260, 240)
        y = rr.uniform(40, 150)
        if (26 - 3 < x < 38 + 3 or -66 - 3 < x < -56 + 3) and y < 110:
            continue
        w, d, h = rr.uniform(16, 34), rr.uniform(14, 26), rr.uniform(16, 40)
        c = rr.choice(FARC)
        FAR.box(x - w / 2, y, 0, x + w / 2, y + d, h, c)
        for FF in (Fac(FAR, x - w / 2, y, 1, 0), Fac(FAR, x + w / 2, y, 0, 1)):
            L = w if FF.u[0] else d
            nb_ = max(3, int(L / 3.4))
            for f in range(int((h - 4) / 3.6)):
                for k in range(nb_):
                    FF.box(0.8 + k * (L - 1.6) / nb_ + 0.5, 0.8 + (k + 1) * (L - 1.6) / nb_ - 0.5, 0.0, 0.06, 4.5 + f * 3.6, 6.6 + f * 3.6, WIN_LIT if rr.random() < LIT else GLASS[(k + f) % 4])
        FAR.box(x - w / 2 - 0.4, y - 0.4, h, x + w / 2 + 0.4, y + d + 0.4, h + 0.5, c)
        if rr.random() < 0.5:
            FAR.lathe(x + rr.uniform(-4, 4), y + d / 2, [(1.5, h + 1.5), (1.6, h + 4.2), (0.1, h + 5.0)], WOOD_DK, n=6)
    for xs in (32.0, -61.0):                                    # what closes the two side streets
        FAR.box(xs - 14, 150, 0, xs + 14, 170, 30, FARC[1])
    FAR.build('farcity')
    # the Brooklyn Bridge's Manhattan tower, far off in the haze behind the row (a hint, not a model)
    g = MB()
    BT = '#9a958c'
    for a, b in ((-17, -11.5), (-3, 3), (11.5, 17)):
        g.box(a, -6, 0, b, 6, 84, BT)
    g.box(-17, -6, 66, 17, 6, 84, BT)
    for a, b in ((-11.5, -3), (3, 11.5)):
        m_ = (a + b) / 2
        g.xz([(a, 50), (m_, 63), (m_, 66), (a, 66)], -6, 6, BT)
        g.xz([(b, 50), (b, 66), (m_, 66), (m_, 63)], -6, 6, BT)
    g.box(-18, -7, 84, 18, 7, 86, '#aaa59b')
    for xc in (-13, -4, 4, 13):
        prev = None
        for j in range(13):
            u = j / 12
            p = (xc, -6 - 260 * u, 84 - 62 * (1 - (1 - u) ** 2))
            if prev:
                g.cyl(prev, p, 0.35, 0.35, '#5a5a5e', n=4, caps=False)
            prev = p
    assemble('bridge_tower', g, (-175.0, 330.0, 0.0), rz=math.radians(-28))

    # ---- the elevated railway across the far end of the street, a stopped train, a station shed
    g = MB()
    EX = -118.0
    ELC = '#3b3a3e'
    g.box(EX - 4.2, -60, 6.4, EX + 4.2, 120, 6.9, ELC)
    for s_ in (-4.2, 4.2):
        g.box(EX + s_ - 0.15, -60, 6.9, EX + s_ + 0.15, 120, 7.1, ELC)
        g.box(EX + s_ - 0.15, -60, 8.2, EX + s_ + 0.15, 120, 8.4, ELC)
        y = -60.0
        while y < 120:
            g.cyl((EX + s_, y, 7.1), (EX + s_, y + 2.0, 8.2), 0.06, 0.06, ELC, n=3, caps=False)
            g.cyl((EX + s_, y + 2.0, 8.2), (EX + s_, y + 4.0, 7.1), 0.06, 0.06, ELC, n=3, caps=False)
            y += 4.0
    y = -56.0
    while y < 120:
        for s_ in (-3.6, 3.6):
            g.box(EX + s_ - 0.22, y - 0.22, 0.0, EX + s_ + 0.22, y + 0.22, 6.4, ELC)
            g.cyl((EX + s_, y, 4.6), (EX + s_ * 0.45, y, 6.4), 0.1, 0.1, ELC, n=4)
        g.box(EX - 3.8, y - 0.25, 5.9, EX + 3.8, y + 0.25, 6.4, ELC)
        y += 9.5 if not (-24 < y + 9.5 < -5.5) else 9.5
    g.box(EX - 6.5, 0.5, 6.9, EX - 4.2, 26, 7.1, WOOD_DK)                               # the station platform and shed
    g.box(EX - 6.6, 2, 7.1, EX - 4.4, 24, 10.0, '#6a5a48')
    g.poly([(EX - 7.2, 0.5, 10.0), (EX - 3.6, 0.5, 10.0), (EX - 3.6, 26, 10.0), (EX - 7.2, 26, 10.0)],
           [(EX - 5.4, 0.5, 11.2), (EX - 5.35, 0.5, 11.2), (EX - 5.35, 26, 11.2), (EX - 5.4, 26, 11.2)], '#4a5046')
    for k in range(6):
        g.box(EX - 4.42, 3.5 + k * 3.5, 8.0, EX - 4.38, 5.5 + k * 3.5, 9.3, WIN_LIT if DAWN else GLASS[k % 4])
    ty = -44.0                                                  # the train: a small tank engine and three cars
    g.cyl((EX + 1.6, ty, 8.6), (EX + 1.6, ty + 4.2, 8.6), 0.95, 0.95, '#232326', n=10)
    g.box(EX + 0.5, ty + 4.2, 7.3, EX + 2.7, ty + 6.6, 10.0, '#2b2b2e')
    g.box(EX + 0.4, ty + 4.0, 10.0, EX + 2.8, ty + 6.8, 10.15, '#1d1d20')
    g.box(EX + 0.6, ty - 0.2, 7.1, EX + 2.6, ty + 6.6, 7.7, '#1d1d20')
    g.cyl((EX + 1.6, ty + 0.7, 9.4), (EX + 1.6, ty + 0.7, 10.6), 0.24, 0.32, '#1d1d20', n=8)
    g.ico((EX + 1.6, ty + 2.6, 9.6), 0.4, BRASS)
    EL_STACK = (EX + 1.6, ty + 0.7, 10.7)
    for k in range(3):
        y0 = ty + 7.4 + k * 13.4
        g.box(EX + 0.35, y0, 7.3, EX + 2.85, y0 + 12.8, 9.9, '#5a3a30')
        g.box(EX + 0.2, y0 - 0.2, 9.9, EX + 3.0, y0 + 13.0, 10.1, '#2c2c30')
        g.box(EX + 0.6, y0 + 0.4, 10.1, EX + 2.6, y0 + 12.4, 10.35, '#3a3a3e')
        g.box(EX + 2.85, y0 + 0.6, 8.5, EX + 2.9, y0 + 12.2, 9.4, WIN_LIT if DAWN else GLASS[1])
        for j in range(9):
            g.box(EX + 2.85, y0 + 0.5 + j * 1.45, 8.4, EX + 2.93, y0 + 0.62 + j * 1.45, 9.5, '#5a3a30')
    g.build('el')

    # ---- street dressing: wagons, a horse, the newsstand, bundles, hydrants, barrels
    def wheel(mb, c, r, axis_y=True, col='#6a2f28', n=14, spokes=12):
        cx, cy, cz = c
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            mb.cyl((cx + r * math.cos(a0), cy, cz + r * math.sin(a0)), (cx + r * math.cos(a1), cy, cz + r * math.sin(a1)), 0.035, 0.035, '#2a2623', n=4, caps=False)
        for k in range(spokes):
            a = 2 * math.pi * k / spokes
            mb.cyl((cx, cy, cz), (cx + r * math.cos(a), cy, cz + r * math.sin(a)), 0.022, 0.018, col, n=4, caps=False)
        mb.cyl((cx, cy - 0.09, cz), (cx, cy + 0.09, cz), 0.085, 0.085, col, n=8)

    def wagon(kind='van', body='#3f4a3a', trim='#6a2f28', shafts='down'):
        """a delivery wagon built around the origin, its length along x, the back at -x; 'van' is closed, 'flat' open"""
        mb = MB()
        for sy in (-0.82, 0.82):
            wheel(mb, (-0.95, sy, 0.62), 0.62, col=trim)
            wheel(mb, (1.15, sy, 0.47), 0.47, col=trim, n=12, spokes=10)
        mb.cyl((-0.95, -0.82, 0.62), (-0.95, 0.82, 0.62), 0.04, 0.04, IRON, n=5)
        mb.cyl((1.15, -0.82, 0.47), (1.15, 0.82, 0.47), 0.04, 0.04, IRON, n=5)
        mb.box(-1.75, -0.62, 0.92, 1.55, 0.62, 1.02, WOOD_DK)                 # the bed
        for sy in (-0.5, 0.5):
            mb.box(-1.6, sy - 0.05, 0.72, 1.4, sy + 0.05, 0.92, WOOD_DK)
        if kind == 'van':
            mb.box(-1.75, -0.66, 1.02, 0.75, -0.6, 2.25, body)
            mb.box(-1.75, 0.6, 1.02, 0.75, 0.66, 2.25, body)
            mb.box(0.69, -0.66, 1.02, 0.75, 0.66, 2.25, body)
            mb.box(-1.85, -0.72, 2.25, 0.95, 0.72, 2.33, '#2a2623')
            for sy in (-0.67, 0.67):                                         # a painted panel on each side: bars, no lettering
                mb.box(-1.5, sy - 0.012, 1.35, 0.5, sy + 0.012, 1.95, '#d9cfb2')
                mb.box(-1.35, sy - 0.02, 1.7, 0.35, sy + 0.02, 1.86, trim)
                mb.box(-1.2, sy - 0.02, 1.46, 0.0, sy + 0.02, 1.56, '#3a3a3e')
            mb.box(-1.78, -0.6, 1.02, -1.74, 0.6, 1.25, body)                # the tailboard, up
        else:
            for sy in (-0.63, 0.63):
                mb.box(-1.75, sy - 0.03, 1.02, 1.0, sy + 0.03, 1.36, body)
                for xx in (-1.6, -0.8, 0.0, 0.8):
                    mb.box(xx - 0.03, sy - 0.05, 1.02, xx + 0.03, sy + 0.05, 1.45, WOOD_DK)
            mb.box(0.97, -0.63, 1.02, 1.03, 0.63, 1.36, body)
            mb.poly([(-1.75, -0.6, 1.0), (-1.75, 0.6, 1.0), (-1.75, 0.6, 1.04), (-1.75, -0.6, 1.04)],                # the tailboard, down on its chains
                    [(-2.07, -0.6, 0.82), (-2.07, 0.6, 0.82), (-2.05, 0.6, 0.86), (-2.05, -0.6, 0.86)], body)
            for sy in (-0.6, 0.6):
                mb.cyl((-1.75, sy, 1.36), (-2.05, sy, 0.86), 0.008, 0.008, IRON, n=3)
        mb.box(0.75, -0.6, 1.02, 1.55, 0.6, 1.1, WOOD)                       # the footboard and the seat
        mb.box(0.85, -0.58, 1.45, 1.3, 0.58, 1.53, WOOD)
        mb.box(0.85, -0.58, 1.1, 0.92, 0.58, 1.45, WOOD_DK)
        mb.box(1.5, -0.6, 1.02, 1.56, 0.6, 1.5, body)
        tip = 0.08 if shafts == 'down' else 1.02
        for sy in (-0.42, 0.42):
            mb.cyl((1.5, sy, 0.75), (4.1, sy, tip), 0.035, 0.028, WOOD_LT, n=5)
        if shafts == 'down':
            mb.box(1.6, -0.5, 0.45, 1.7, 0.5, 0.5, WOOD_DK)
        return mb

    def horse(col='#5b3d2b', dark='#2a211c'):
        """a simple low-poly draught horse around the origin, facing +x, with a collar and a blanket"""
        mb = MB()
        mb.ico((0, 0, 1.22), 0.5, col, sq=(1.75, 0.62, 0.78), sub=2)
        mb.cyl((0.62, 0, 1.38), (1.12, 0, 1.92), 0.27, 0.17, col, n=7)
        mb.cyl((1.05, 0, 1.95), (1.52, 0, 1.68), 0.17, 0.1, col, n=6)
        mb.cyl((1.5, 0, 1.69), (1.6, 0, 1.63), 0.1, 0.085, dark, n=6)
        for sy in (-0.07, 0.07):
            mb.cyl((1.02, sy, 2.03), (0.98, sy * 1.3, 2.2), 0.035, 0.01, col, n=4)
        mb.poly([(0.66, -0.02, 1.55), (1.08, -0.02, 2.02), (1.08, 0.02, 2.02), (0.66, 0.02, 1.55)],
                [(0.5, -0.02, 1.62), (0.95, -0.02, 2.1), (0.95, 0.02, 2.1), (0.5, 0.02, 1.62)], dark)
        for sx, sy, ph in ((0.6, -0.18, 0.05), (0.6, 0.18, -0.05), (-0.62, -0.18, -0.06), (-0.62, 0.18, 0.06)):
            mb.cyl((sx, sy, 1.05), (sx + ph, sy, 0.55), 0.105, 0.07, col, n=6)
            mb.cyl((sx + ph, sy, 0.55), (sx + ph * 0.5, sy, 0.1), 0.065, 0.055, col, n=6)
            mb.cyl((sx + ph * 0.5, sy, 0.1), (sx + ph * 0.5 + 0.02, sy, 0.0), 0.075, 0.085, dark, n=6)
        mb.cyl((-0.85, 0, 1.4), (-1.05, 0, 0.75), 0.07, 0.035, dark, n=5)
        mb.lathe(0.62, 1.42, [(0.36, -0.07), (0.4, 0.0), (0.36, 0.07)], dark, n=10, axis='y', c2=0.0, ring=True)       # the collar (a ring across the shoulders)
        mb.ico((-0.1, 0, 1.36), 0.5, '#5a6a78', sq=(1.2, 0.66, 0.6), sub=1)                                  # a blanket against the cold
        return mb

    WAGONS = {}
    WAGONS['bund'] = assemble('wagon_bund', wagon('flat', '#4a5a48', '#7a2f28', shafts='up'), (50.2, -7.25, 0.0), rz=math.pi)   # the tail faces +x
    HORSE = assemble('horse1', horse(), (46.0, -7.25, 0.0), rz=math.pi)
    WAGONS['world'] = assemble('wagon_world', wagon('van', '#3b3f52', '#7a2f28', shafts='up'), (-33.0, -7.2, 0.0), rz=math.pi)
    assemble('horse2', horse('#8f8a84', '#3b3936'), (-37.2, -7.2, 0.0), rz=math.pi)
    assemble('wagon_p1', wagon('van', '#54402e', '#6a2f28'), (64.5, -22.4, 0.0), rz=math.radians(14))            # shafts down, as in the plate
    assemble('wagon_p2', wagon('van', '#2f4040', '#6a2f28'), (22.0, -7.4, 0.0), rz=math.radians(184)) if not (CROWD_ON or RALLY) else None
    assemble('wagon_p3', wagon('flat', '#5a4a3a', '#6a2f28'), (50.0, -19.5, 0.0), rz=math.radians(172))
    if not RALLY:
        assemble('wagon_p6', wagon('flat', '#4a4f44', '#6a2f28'), (11.5, -16.9, 0.0), rz=math.radians(4))
    assemble('wagon_p4', wagon('van', '#4a3a36', '#6a2f28'), (-66.0, -8.0, 0.0), rz=math.radians(5))
    assemble('wagon_p5', wagon('van', '#3f4a3a', '#6a2f28'), (108.0, -7.5, 0.0), rz=math.radians(182))

    def bundle(name, loc, rz=0.0, rx=0.0, ry=0.0):
        e = clone(BUNDLE, name, loc, rz)
        e.rotation_euler = (rx, ry, rz)
        return e
    rr = random.Random(21)

    def stack(tag, x, y, z, cols, rows, high, jit=0.05):
        k = 0
        for i in range(cols):
            for j in range(rows):
                for h in range(high if (i + j) % 2 == 0 else max(1, high - 1)):
                    bundle(f'bd_{tag}_{k}', (x + i * 0.52 + rr.uniform(-jit, jit), y + j * 0.4 + rr.uniform(-jit, jit), z + h * 0.27), rz=rr.uniform(-0.12, 0.12) + (math.pi / 2 if h % 2 else 0) * 0)
                    k += 1
    stack('wb', 50.6, -7.75, 1.02, 3, 3, 3, jit=0.02)             # on the wagon's bed
    stack('pv1', 53.6, -4.9, 0.15, 3, 2, 3)                      # on the pavement by the wagon
    stack('pk', 71.8, -41.9, 0.15, 3, 2, 2)                      # on the plaza paving (the plate's foreground)
    stack('pk2', 73.6, -40.3, 0.15, 2, 1, 2)
    stack('ns', 29.0, -3.6, 0.15, 2, 2, 2)
    stack('wd', -30.6, -4.9, 0.15, 3, 2, 2)
    stack('sn', -14.5, -1.6, 0.15, 2, 1, 2)
    # bundles in the air off the tailboard and on the cobbles where they land
    bundle('bd_air1', (52.75, -7.3, 1.12), rz=0.3, ry=-0.5)
    bundle('bd_air2', (53.45, -7.0, 0.62), rz=-0.4, ry=-0.95, rx=0.2)
    bundle('bd_gr1', (54.0, -7.5, 0.0), rz=0.5)
    bundle('bd_gr2', (54.35, -6.75, 0.0), rz=-0.25)
    bundle('bd_gr3', (54.1, -7.2, 0.27), rz=1.2, rx=0.12)
    bundle('bd_gr4', (53.4, -8.2, 0.0), rz=2.0)
    # the newsstand: a wooden kiosk on the pavement at the corner of the side street
    g = MB()
    NSC = '#39503f'
    g.box(-1.5, -0.9, 0.0, 1.5, 0.9, 0.1, WOOD_DK)
    g.box(-1.5, 0.82, 0.1, 1.5, 0.9, 2.5, NSC)
    for sx in (-1.5, 1.42):
        g.box(sx, -0.9, 0.1, sx + 0.08, 0.9, 2.5, NSC)
    g.box(-1.5, -0.9, 0.1, 1.5, -0.8, 1.0, NSC)
    g.box(-1.6, -1.15, 1.0, 1.6, -0.75, 1.06, WOOD_LT)           # the counter
    g.poly([(-1.75, -1.5, 2.45), (1.75, -1.5, 2.45), (1.75, 1.05, 2.6), (-1.75, 1.05, 2.6)], [(-1.75, -1.5, 2.5), (1.75, -1.5, 2.5), (1.75, 1.05, 2.9), (-1.75, 1.05, 2.9)], '#2c3a30')
    g.box(-1.3, -1.52, 2.5, 1.3, -1.46, 2.95, '#d9cfb2')         # the sign over the counter: bars only
    g.box(-1.1, -1.54, 2.62, 1.1, -1.5, 2.82, '#7a2f28')
    for k in range(5):                                           # papers on the counter and pegged along a line
        g.box(-1.4 + k * 0.58, -1.1, 1.06, -0.98 + k * 0.58, -0.8, 1.1 + 0.03 * (k % 3), PAPER)
        g.box(-1.36 + k * 0.58, -1.08, 1.1 + 0.03 * (k % 3), -1.02 + k * 0.58, -1.0, 1.104 + 0.03 * (k % 3), '#4a4a4e')
    g.cyl((-1.45, -0.86, 2.2), (1.45, -0.86, 2.2), 0.008, 0.008, STRING, n=3)
    for k in range(7):
        x = -1.25 + k * 0.42
        g.box(x - 0.16, -0.875, 1.72, x + 0.16, -0.865, 2.2, PAPER if k % 2 else '#e2d8b8')
        g.box(x - 0.12, -0.885, 2.06, x + 0.12, -0.874, 2.14, '#3a3a3e')
        g.box(x - 0.12, -0.885, 1.8, x + 0.02, -0.874, 2.0, '#8a8880')
    g.cyl((0.9, 0.2, 2.6), (0.9, 0.2, 3.4), 0.07, 0.06, IRON, n=6)                    # a stove pipe
    assemble('newsstand', g, (31.5, -2.2, 0.15), rz=0.0)
    NS_PIPE = (32.4, -2.0, 3.6)
    g = MB()
    for x, y in ((-46.5, -5.1), (12.0, -24.5), (66.0, -5.1), (96.0, -24.5)):          # hydrants
        g.lathe(x, y, [(0.13, 0.15), (0.13, 0.2), (0.1, 0.22), (0.1, 0.7), (0.13, 0.72), (0.1, 0.85), (0.02, 0.92)], '#7a2f28', n=7)
        g.cyl((x - 0.18, y, 0.55), (x + 0.18, y, 0.55), 0.045, 0.045, '#7a2f28', n=5)
    for x, y in ((27.6, -1.0), (28.5, -0.8), (-22.5, -0.9), (61.0, -0.9), (61.9, -1.2)):      # barrels and ash cans by the walls
        g.lathe(x, y, [(0.27, 0.15), (0.34, 0.5), (0.34, 0.75), (0.27, 1.1), (0.02, 1.1)], WOOD, n=10)
        for z in (0.3, 0.95):
            g.lathe(x, y, [(0.31, z), (0.31, z + 0.05)], IRON, n=10)
    for x, y, s_ in ((60.0, -1.4, 0.7), (-23.6, -1.2, 0.9), (33.8, -0.9, 0.6)):               # crates
        g.box(x - s_ / 2, y - s_ / 2, 0.15, x + s_ / 2, y + s_ / 2, 0.15 + s_ * 0.8, WOOD_LT)
        g.box(x - s_ / 2 - 0.02, y - s_ / 2 - 0.02, 0.15 + s_ * 0.36, x + s_ / 2 + 0.02, y + s_ / 2 + 0.02, 0.15 + s_ * 0.44, WOOD_DK)
    g.build('dressing')

    # ---- the cable: one thick line in from the south high over the roofs, down the pole, across to the window
    CPX, CPY = POLES[3]
    CAB = '#141416'
    g = MB()
    path = [(60.0, -4.9, 16.5), (30.0, -4.75, 13.6), (8.0, -4.72, 12.75), (CPX + 0.2, CPY - 0.02, 12.45), (CPX + 0.19, CPY - 0.16, 12.0)]
    path += [(CPX + 0.02, CPY - 0.2, z) for z in (11.0, 9.6, 8.6)]
    wx, wy, wz = SX0 + CAB_U + 0.55, -0.5, SZ0 + 2.3
    for j in range(1, 9):                                        # the swag from the pole to the window, with a drip loop
        u = j / 8
        path.append((CPX + (wx - CPX) * u, CPY - 0.2 * (1 - u) + (wy - CPY) * u, 8.6 + (wz - 8.6) * u - 1.5 * math.sin(math.pi * u) * (1 - 0.3 * u)))
    for a, b in zip(path[:-1], path[1:]):
        g.cyl(a, b, 0.115, 0.115, CAB, n=7)                      # thicker than any wire on the poles: the one to follow
        g.ico(b, 0.118, CAB)
    for z in (11.6, 10.3, 9.0):                                  # the staples holding it to the pole
        g.box(CPX - 0.1, CPY - 0.32, z, CPX + 0.16, CPY - 0.1, z + 0.07, BRASS)
    g.build('cable')
    CABLE_END = (wx, wy, wz)
    # the operator inside the lit window, as a silhouette against the lamp (head and shoulders, a green-shaded lamp, the
    # desk edge), and a small sign board on the iron shelf under it (bars, no lettering). Invented story dressing.
    g = MB()
    F = Fac(g, SX0, 0.0, 1, 0)
    OPC = emit('operator_sil', '#2a201c', 1.0)                   # unlit by the spill, so it stays a silhouette
    F.box(CAB_U - 1.05, CAB_U + 1.05, 0.105, 0.115, SZ0 + 0.95, SZ0 + 1.22, OPC)                   # the desk edge
    F.poly([(CAB_U - 0.75, SZ0 + 1.22), (CAB_U - 0.05, SZ0 + 1.22), (CAB_U - 0.12, SZ0 + 1.62), (CAB_U - 0.3, SZ0 + 1.72),
            (CAB_U - 0.52, SZ0 + 1.72), (CAB_U - 0.68, SZ0 + 1.62)], 0.105, 0.115, OPC)            # his shoulders, bent to the key
    F.disc(CAB_U - 0.41, SZ0 + 1.9, 0.17, 0.105, 0.115, OPC, n=12)
    F.box(CAB_U - 0.6, CAB_U - 0.22, 0.105, 0.115, SZ0 + 2.03, SZ0 + 2.07, OPC)                    # an eyeshade brim
    F.box(CAB_U + 0.28, CAB_U + 0.33, 0.105, 0.115, SZ0 + 1.22, SZ0 + 1.62, OPC)                   # the lamp stem and shade
    F.poly([(CAB_U + 0.08, SZ0 + 1.6), (CAB_U + 0.53, SZ0 + 1.6), (CAB_U + 0.42, SZ0 + 1.78), (CAB_U + 0.19, SZ0 + 1.78)],
           0.105, 0.118, emit('green_shade', '#3f9a62', 2.2))
    signboard(F, CAB_U - 1.15, CAB_U + 1.15, SZ0 + 0.18, SZ0 + 0.66, 0.42, '#23303a', '#e6dcc0', rows=1)
    g.build('cable_office')
    if DAWN:                                                     # the lamp in the office spills out over the sill and the cable
        L = bpy.data.lights.new('cab_spill', 'POINT')
        L.energy, L.color, L.shadow_soft_size = 320, (1.0, 0.74, 0.42), 0.4
        lo = bpy.data.objects.new('cab_spill', L)
        sc.collection.objects.link(lo)
        lo.location = (SX0 + CAB_U, -0.9, SZ0 + 1.9)

    # ---- cable cars on the tracks. ASSUMED from general knowledge, not checked against a source: the Third Avenue
    # Railroad's cable line ran down the Bowery and Park Row to City Hall from about 1893 until it was electrified around
    # 1899, so a closed cable car (no horses: the grip runs in a slot between the rails) is the right vehicle. The car is
    # generic: dark red, a cream letter board with no lettering, a clerestory roof, open platforms.
    def cablecar(lit):
        mb = MB()
        CR, CREAM, ROOF = '#6e2a24', '#ddd0ac', '#3b3c40'
        mb.box(-4.6, -1.05, 0.72, 4.6, 1.05, 0.85, WOOD_DK)                       # the floor and the platforms
        mb.box(-3.6, -1.1, 0.85, 3.6, 1.1, 1.75, CR)
        mb.box(-3.6, -1.04, 1.75, 3.6, 1.04, 2.72, WIN_LIT if lit else GLASS[0])
        for k in range(9):                                                         # window posts
            x = -3.6 + k * 0.9
            mb.box(x - 0.07, -1.1, 1.75, x + 0.07, 1.1, 2.72, CR)
        mb.box(-3.6, -1.1, 2.72, 3.6, 1.1, 3.0, CREAM)                           # the letter board (bars only)
        for sy in (-1.11, 1.11):
            mb.box(-2.4, sy - 0.01, 2.8, 2.4, sy + 0.01, 2.92, '#5a3a2a')
            mb.box(-3.4, sy - 0.01, 1.0, 3.4, sy + 0.01, 1.08, CREAM)               # a cream stripe low on the panels
        mb.box(-4.55, -1.2, 3.0, 4.55, 1.2, 3.1, ROOF)
        mb.box(-3.3, -0.62, 3.1, 3.3, 0.62, 3.42, ROOF)                            # the clerestory
        mb.box(-3.2, -0.64, 3.16, 3.2, 0.64, 3.34, WIN_LIT if lit else GLASS[2])
        mb.box(-3.3, -0.7, 3.42, 3.3, 0.7, 3.48, ROOF)
        for s_ in (-1, 1):
            mb.box(s_ * 4.6 - 0.05, -1.0, 0.85, s_ * 4.6 + 0.05, 1.0, 1.85, CR)     # the dash panels
            mb.box(s_ * 3.6 - 0.04, -1.0, 1.75, s_ * 3.6 + 0.04, 1.0, 2.72, GLASS[1])
            for sy in (-0.98, 0.98):
                mb.cyl((s_ * 4.55, sy, 1.85), (s_ * 4.55, sy, 3.0), 0.03, 0.03, IRON, n=4)
            mb.box(s_ * 4.66 - 0.08, -0.14, 1.55, s_ * 4.66 + 0.08, 0.14, 1.78, LAMP_GLOW if lit else BRASS)
            for sy in (-0.72, 0.72):
                wheel(mb, (s_ * 2.3, sy, 0.38), 0.38, col='#2a2623', n=10, spokes=6)
            mb.box(s_ * 2.3 - 0.9, -0.85, 0.42, s_ * 2.3 + 0.9, 0.85, 0.72, '#232326')  # the trucks
        return mb
    CARS = []
    for i, (x0, y, sgn) in enumerate(((24.0, -11.92, -1), (-70.0, -17.12, 1))):   # northbound by the buildings, southbound by the park
        e = assemble(f'cablecar{i}', cablecar(DAWN), (x0, y, 0.0), rz=0.0)
        CARS.append([e, x0, y, sgn])
    CAR_V = 3.2                                                   # m/s, about 7 mph

    def cars_for(cn, x0s=None):
        """key the cars along their tracks on this camera's frames; x0s overrides where each starts"""
        for k, (e, x0, y, sgn) in enumerate(CARS):
            e.animation_data_clear()
            x0 = (x0s or {}).get(k, x0)
            for ob in [e] + list(e.children):                   # (the empty alone hides nothing)
                ob.hide_render = x0 is None
            if x0 is None:
                continue
            for f in cam_frames(cn):
                e.location = (x0 + sgn * CAR_V * TQ[f % N], y, 0.0)
                e.keyframe_insert('location', frame=f)
            keys_const(e)

    # ---- signs that hang out over the pavements on iron brackets (bars, no lettering; invented dressing), so the
    # shop fronts have something in depth when the street is seen along its length
    g = MB()
    rr = random.Random(41)
    SIGNC = [('#1f2a36', '#d8c58a'), ('#5a2f2a', '#e0d4b4'), ('#d8cdb0', '#3a2e2a'), ('#2f3b33', '#d8cfb4'), ('#6a5a2e', '#efe4c6')]
    for x, z in ((-90.0, 4.2), (-74.0, 4.0), (-17.5, 3.6), (-5.0, 3.7), (3.2, 4.4), (44.5, 5.0), (57.5, 5.0),
                 (71.0, 4.6), (78.0, 4.7), (91.0, 4.6), (104.0, 4.2), (121.0, 4.3), (140.0, 4.2)):
        bg_, bar_ = rr.choice(SIGNC)
        w_, h_ = rr.uniform(0.9, 1.3), rr.uniform(0.9, 1.5)
        g.box(x - 0.04, -1.9, z + h_ + 0.12, x + 0.04, 0.0, z + h_ + 0.2, IRON)          # the bracket
        g.cyl((x, -0.05, z + h_ - 0.4), (x, -1.2, z + h_ + 0.12), 0.025, 0.025, IRON, n=4)
        for yy in (-0.5, -1.7):
            g.cyl((x, yy, z + h_ + 0.12), (x, yy, z + h_), 0.012, 0.012, IRON, n=3)
        g.box(x - 0.04, -1.9, z, x + 0.04, -1.9 + w_ + 0.15, z + h_, bg_)
        for sx in (-0.05, 0.05):
            for r_ in range(2):
                zc = z + h_ * (0.68 if r_ == 0 else 0.32)
                hh = h_ * (0.2 if r_ == 0 else 0.1)
                g.box(x + sx - 0.006, -1.9 + 0.15, zc - hh / 2, x + sx + 0.006, -1.9 + w_ - 0.05 * r_, zc + hh / 2, bar_)
    g.build('hang_signs')

    # ---- steam from a street grate up Spruce Street and from a manhole in Park Row (plausible: lower Manhattan had
    # street steam mains from the 1880s; not documented at these spots)
    STEAM_M = FX['soft_mat']('steam', '#f6f1e8', '#8e96aa' if DAWN else '#a4aab2', lo=0.1, hi=1.2, feather=0.55, alpha=0.6, shadows=False)
    g = MB()
    for x, y in ((31.0, 9.0), (2.2, -14.3), (42.0, -13.0)):
        g.lathe(x, y, [(0.45, 0.0), (0.45, 0.035), (0.05, 0.035)], '#2c2b2d', n=10)
    g.build('grates')
    STEAMS = [FX['Plume']('stm_spruce', (31.0, 9.0, 0.0), STEAM_M, n=10, r0=0.35, r1=2.4, rise=5.0, drift=(-2.5, 1.0, 0.0), life=4.5, seed=11),
              FX['Plume']('stm_row', (2.2, -14.3, 0.0), STEAM_M, n=8, r0=0.2, r1=0.9, rise=2.6, drift=(-2.0, 0.8, 0.0), life=4.0, seed=12),
              FX['Plume']('stm_row2', (42.0, -13.0, 0.0), STEAM_M, n=10, r0=0.3, r1=2.0, rise=4.0, drift=(-2.0, 0.8, 0.0), life=4.0, seed=13)]
    for pl in STEAMS:
        pl.key(RENDER_F, [20.0 + TQ[f % N] for f in RENDER_F])

    # ---- the rally (6.3: a street crowd with flags, February 1898): bunting over the shop fronts, flags on short
    # staffs out of the windows. Plausible dressing for the days after the Maine, not a documented photograph.
    if RALLY:
        BLUE, WHITE, RED = '#27365a', '#ece6d6', '#a8323a'

        def bunting(F, u0, u1, z, n, sag=0.75, d=0.5):
            for k in range(n):
                a, b = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
                for j in range(10):
                    ua, ub = a + (b - a) * j / 10, a + (b - a) * (j + 1) / 10
                    za, zb = z - sag * math.sin(math.pi * j / 10), z - sag * math.sin(math.pi * (j + 1) / 10)
                    for i, c in enumerate((BLUE, WHITE, RED)):
                        hb = 0.17 * (1 + 0.6 * math.sin(math.pi * (j + 0.5) / 10))
                        F.poly([(ua, za - i * hb), (ub, zb - i * hb), (ub, zb - (i + 1) * hb), (ua, za - (i + 1) * hb)], d, d + 0.03, c)
                F.disc(a, z + 0.05, 0.22, d + 0.03, d + 0.07, WHITE, n=10)
                F.disc(a, z + 0.05, 0.12, d + 0.07, d + 0.09, BLUE, n=10)
        g = MB()
        bunting(Fac(g, SX0, 0.0, 1, 0), 0.6, 17.4, SZ0 - 0.05, 4, d=0.45)
        bunting(Fac(g, TX0, 0.0, 1, 0), 0.4, TU0 - 0.2, TZ0 + 1.4, 3, d=0.35)
        bunting(Fac(g, TX0, 0.0, 1, 0), TU1 + 0.2, TL - 0.4, TZ0 + 2.6, 3, d=0.35)
        bunting(Fac(g, NX0, 0.0, 1, 0), 0.8, NL - 0.8, NZ0 + 1.0, 5, d=0.5)
        bunting(Fac(g, PX0, 0.0, 1, 0), 0.6, 31.4, PZ0 + 0.9, 6, d=0.5)
        bunting(Fac(g, WX0, 0.0, 1, 0), 0.6, 11.4, WZ1 + 0.4, 2, d=0.75)
        bunting(Fac(g, WX0, 0.0, 1, 0), 24.6, 35.4, WZ1 + 0.4, 2, d=0.75)
        for i, (x, z) in enumerate(((-15.0, 11.2), (-6.0, 14.6), (1.5, 15.0), (7.0, 22.0), (23.0, 15.0), (24.5, 22.0), (42.0, 13.5),
                                    (52.0, 20.0), (60.0, 13.5), (70.0, 12.5), (86.0, 16.0), (-45.0, 17.5), (-30.0, 17.5))):
            g.cyl((x, 0.3, z), (x, -1.5, z + 1.2), 0.04, 0.03, '#d8d2c2', n=5)
            g.ico((x, -1.52, z + 1.22), 0.06, GILT)
            flag(f'winflag{i}', (x, -1.45, z + 1.18 - 1.15), w=1.9, h=1.15, rz=math.radians(-90 + R.uniform(-25, 25)), seed=10 + i)
        g.build('rally_dress')

    # ---- pigeons: a few on the ground, a flock wheeling by the dome
    def pigeon_src(flying):
        mb = MB()
        pc = '#7d828c'
        mb.cyl((-0.13, 0, 0.09), (0.1, 0, 0.12), 0.035, 0.07, pc, n=5)
        mb.ico((0.13, 0, 0.17), 0.045, '#5d6470')
        if flying:
            for s_ in (-1, 1):
                mb.add(pc, [(0.08, 0, 0.12), (-0.1, 0, 0.11), (-0.04, s_ * 0.36, 0.2)], [(0, 1, 2)])
        else:
            mb.cyl((0.0, 0, 0.0), (0.0, 0, 0.07), 0.01, 0.01, '#a8574a', n=3)
        return mb
    PIG_G = assemble('pigeon_g', pigeon_src(False), (0, 0, -40))
    PIG_F = assemble('pigeon_f', pigeon_src(True), (0, 0, -40))
    rr = random.Random(31)
    for i, (x, y) in enumerate(((75.2, -42.3), (75.9, -41.6), (72.9, -39.9), (56.5, -9.4), (57.3, -10.2), (-36.0, -12.0), (-35.2, -12.6), (14.0, -13.0), (3.0, -20.5), (3.8, -21.1))):
        clone(PIG_G, f'pig{i}', (x, y, 0.15 if y < -24 else 0.0), rz=rr.uniform(0, 6.28))
    FLOCK = []
    for i in range(16):
        e = clone(PIG_F, f'bird{i}', (0, 0, 0), scale=1.6)
        FLOCK.append((e, rr.uniform(0, 6.28), rr.uniform(0.75, 1.25), Vector((rr.uniform(-5, 5), rr.uniform(-4, 4), rr.uniform(-2.5, 2.5)))))

    def flock_at(f):
        t = TQ[f % N]
        for e, ph, sp, off in FLOCK:
            a = 0.35 * t * sp + 2.2 + 0.08 * math.sin(ph)
            c = Vector((DCX + 4.0 + 17.0 * math.cos(a), DCY - 12.0 + 9.0 * math.sin(a), DZ3 + 4.0 + 2.0 * math.sin(a * 2 + ph)))
            e.location = c + off
            e.rotation_euler[2] = a + math.pi / 2
            e.scale = (1.6, 1.6 * (1.0 if int(t * 12 + ph * 3) % 2 else 0.55), 1.6)
            e.keyframe_insert('location', frame=f)
            e.keyframe_insert('rotation_euler', frame=f)
            e.keyframe_insert('scale', frame=f)
    for f in RENDER_F:
        flock_at(f)
    for e, *_ in FLOCK:
        keys_const(e)

    # ---- clouds and smoke
    CLOUD_M = FX['soft_mat']('cloud', '#ffe2b0' if DAWN else '#f4f1e6', '#7d86a6' if DAWN else '#aab4bc', lo=0.1, hi=1.3, feather=0.6, shadows=False)
    rr = random.Random(8)
    for ci in range(15):                                         # banks of cloud low round the north and west sky (clear overhead for titles)
        a = math.radians(70 + ci * 155 / 14 + rr.uniform(-4, 4))    # the bearing, from +y round to -x and a little past
        d = rr.uniform(700, 900)
        cz = rr.choice((55, 90, 140, 200, 250)) + rr.uniform(-10, 10)
        cw = rr.uniform(150, 260)
        ce = empty(f'cloud{ci}', (d * math.cos(a), d * math.sin(a), 0))
        ce.rotation_euler[2] = a - math.pi / 2
        for ob in FX['bank'](f'cl{ci}', (0, 0, cz), cw * 1.5, CLOUD_M, seed=ci + 5, n=3, height=cw * 0.22):
            ob.parent = ce
    SMOKE_M = FX['soft_mat']('smoke', '#f3d9b6' if DAWN else '#e9e6dc', '#6f7590' if DAWN else '#8f949c', lo=0.1, hi=1.2, feather=0.5, alpha=0.75, shadows=False)
    PLUMES = [FX['Plume']('smk_sun', SUN_CHIM, SMOKE_M, n=16, r0=0.45, r1=3.6, rise=13.0, drift=(-16.0, 5.0, 0.0), life=9.0, seed=1),
              FX['Plume']('smk_el', EL_STACK, SMOKE_M, n=14, r0=0.5, r1=4.0, rise=11.0, drift=(-10.0, 8.0, 0.0), life=7.0, seed=2),
              FX['Plume']('smk_far', (-80.0, 14.0, 29.0), SMOKE_M, n=14, r0=0.6, r1=4.5, rise=16.0, drift=(-20.0, 6.0, 0.0), life=10.0, seed=3),
              FX['Plume']('smk_pot', (88.0, 16.0, PZ1 + 2.0), SMOKE_M, n=14, r0=0.5, r1=4.0, rise=14.0, drift=(-18.0, 6.0, 0.0), life=9.0, seed=4),
              FX['Plume']('smk_ns', NS_PIPE, SMOKE_M, n=10, r0=0.12, r1=0.9, rise=3.2, drift=(-2.2, 0.6, 0.0), life=5.0, seed=5)]
    for pl in PLUMES:
        pl.key(RENDER_F, [40.0 + TQ[f % N] for f in RENDER_F])

    # ================================================================ people
    BOY_STAND = {'RightArm': (-40, 0, -30), 'RightForeArm': (0, 0, -30)}          # an arm up, holding a paper high
    BOYS = [  # name, (x, y), heading, raised arm
        ('nb_call', (57.6, -11.2, 0.0), 250, True),              # by the bundles wagon, calling down the street
        ('nb_wait1', (55.4, -5.0, 0.15), 120, False),            # waiting for bundles on the pavement
        ('nb_wait2', (56.3, -4.3, 0.15), 150, False),
        ('nb_world', (-29.5, -6.6, 0.0), 200, True),             # by the World's wagon
        ('nb_w2', (-27.8, -5.0, 0.15), 100, False),
        ('nb_stand', (33.0, -4.4, 0.15), 180, False),            # at the newsstand
        ('nb_park', (70.4, -40.2, 0.15), 300, False),
        ('nb_b1', (48.6, -10.6, 0.0), 265, False),               # beyond the wagon, coming for their bundles
        ('nb_b2', (46.4, -12.2, 0.0), 280, True),
        ('nb_b3', (44.0, -9.8, 0.0), 270, False),            # counting his bundles on the park side
    ]
    for name, loc, hd, up in BOYS:
        root, arm = figure(name, 'newsboy_call' if up else 'newsboy', loc, hd, pose=BOY_STAND if up else None, size=KBOY * (1.15 if (up and CARDS_ON) else 1.0))   # pa1's raised paper adds 15% over the cap
        if CARDS_ON:                                             # the papers are drawn on the placeholder card
            continue
        if up:                                                   # the paper held high, just on the camera side of the card
            p = clone(NEWSPAPER, name + '_paper', (loc[0] + 0.2, loc[1] - 0.06, loc[2] + 1.02), rz=0.2)
            p.rotation_euler = (0.0, 0.25, 0.2)
        else:                                                    # papers under the arm
            p = clone(NEWSPAPER, name + '_paper', (loc[0] - 0.17, loc[1] - 0.06, loc[2] + 0.42), rz=0.1, scale=0.8)
            p.rotation_euler = (0.0, 1.35, 0.1)
    # two running with papers (toward the south end of the street), and the hero of the 'run' camera, side-on along x
    RUN_SPEED = 2.5
    HERO_Y = -14.6                                               # the hero runs down the middle strip, between the two tracks
    RUNNERS = []
    for name, start, hd, t0, ph in (('nb_run1', (38.0, -14.2, 0.0), 270, 0.0, 0.0), ('nb_run2', (-20.0, -10.0, 0.0), 270, 0.4, 9.0),
                                    ('nb_hero', (-3.3, HERO_Y, 0.0), 270, 0.0, 4.0)):
        root, arm, v = runner(name, 'newsboy', start, hd, RUN_SPEED, size=KBOY, t0=t0, phase=ph)
        if not CARDS_ON:
            sc.frame_set(0)
            p = clone(NEWSPAPER, name + '_paper', (start[0] + 0.12, start[1] - 0.07, start[2] + 0.46), scale=0.85)
            p.rotation_euler = (0.0, 1.3, 0.0)
            for ch in list(p.children):
                attach(ch, root)
        RUNNERS.append((root, v))
        root.hide_render = RALLY                                 # the rally fills the street: nobody runs through it
    V_HERO = RUNNERS[2][1]
    print('V_HERO', round(V_HERO, 2), 'm/s')
    # outside the cable office: a newsboy handing a paper (pa4, reaching image-left) to a gentleman on his left (seen from
    # the cable camera; the run sees them across the street)
    if not RALLY:
        pose_or_figure('nb_hand', 'newsboy', 'c_newsboy', 'pa4', (-7.6, -2.9, 0.15), 180, height=1.7 * KBOY)
        figure('gent_buy', 'nyc_gent', (-8.75, -2.45, 0.15), -95)
        figure('walker_run1', 'nyc_clerk', (1.5, -3.4, 0.15), -90)
        figure('walker_run2', 'nyc_woman', (6.2, -2.6, 0.15), 160)
        figure('nb_door', 'newsboy_call', (11.0, -4.2, 0.15), 200, pose=BOY_STAND, size=KBOY * (1.15 if CARDS_ON else 1.0))
    # the wagon men: one on the bed throwing bundles off the tail, one at the head of the World's team
    # the man on the bed lifting bundles off the tail: the pressman's pa2 drawing (bent over a tied bundle), a mailer in
    # his ink apron; with CARDS=1 a pose card, without it the 3D teamster as before
    pose_or_figure('wagon_man1', 'teamster', 'c_pressman', 'pa2', (51.75, -7.25, 1.02), 270, pose={'RightArm': (30, 0, -40), 'LeftArm': (30, 0, 40)})
    figure('wagon_man2', 'teamster_b', (-38.6, -6.3, 0.0), 160)
    figure('stand_keeper', 'nyc_clerk', (31.5, -2.0, 0.25), 180)
    # early walkers on the pavements (a few, so the dawn street is not empty)
    for i, (cst, x, y, hd) in enumerate((('nyc_gent', 44.0, -2.6, 100), ('nyc_clerk', 9.0, -3.2, 260), ('nyc_clerk', -25.0, -2.0, 180), ('nyc_gent', 68.0, -26.0, 290),
                                         ('nyc_woman', 2.5, -3.6, 80), ('teamster', 62.5, -3.0, 240))):
        if RALLY and -5.5 > y > -24:
            continue
        figure(f'walker{i}', cst, (x, y, 0.15), hd)
    # the crowd reading the bulletin board, seen from behind (every one faces +y, within a few degrees)
    if CROWD_ON:
        CC = ['nyc_gent', 'nyc_clerk', 'teamster', 'businessman', 'nyc_woman', 'nyc_clerk', 'teamster_b', 'nyc_gent', 'nyc_clerk', 'nyc_woman', 'teamster', 'businessman', 'nyc_clerk']
        rc = random.Random(11)
        pts = []
        bx = (BOARD_X0 + BOARD_X1) / 2
        rows = [(-1.5, 7), (-2.75, 7), (-4.1, 6), (-6.6, 5), (-8.2, 4), (-10.2, 2)]
        for ri, (y, n_) in enumerate(rows):
            span = 9.6 + ri * 0.6
            for k in range(n_):
                x = bx - span / 2 + (k + 0.5) * span / n_ + rc.uniform(-0.3, 0.3) + (0.35 if ri % 2 else 0.0)
                pts.append((x, y + rc.uniform(-0.3, 0.3)))
        for i, (x, y) in enumerate(pts):
            boy = i in (2, 9, 17, 24, 29)
            z = 0.15 if y > -5.5 else 0.0
            hd = math.degrees(math.atan2(-(bx - x), 12.0)) * 0.5 + rc.uniform(-5, 5)
            figure(f'crowd{i}', 'newsboy' if boy else CC[i % len(CC)], (x, y, z), hd, size=KBOY if boy else rc.uniform(0.95, 1.04))
        print('CROWD', len(pts))

    # the rally (6.3, February 1898, days after the Maine): the street in front of the Sun and the Tribune packed from
    # kerb to kerb, every one turned toward the bulletin board, small flags on sticks held up over the heads (a stick
    # stands just behind a card so the card hides the hand: hands-on-objects cheated), a few big flags on poles.
    # Plausible, not a documented photograph.
    RALLY_FLAGS = []
    if RALLY:
        rc = random.Random(1898)
        tx, ty = (BOARD_X0 + BOARD_X1) / 2, 0.0                   # what they face: the board on the Tribune
        CR = ['nyc_gent', 'nyc_clerk', 'teamster', 'businessman', 'teamster_b', 'nyc_clerk', 'nyc_woman', 'nyc_gent', 'teamster', 'nyc_clerk', 'businessman', 'nyc_woman']
        pts = []
        y = -6.4
        while y > -20.6:
            x = -26.0 + rc.uniform(0, 0.9)
            while x < 32.0:
                pts.append((x + rc.uniform(-0.25, 0.25), y + rc.uniform(-0.3, 0.3)))
                x += rc.uniform(1.05, 1.5)
            y -= rc.uniform(1.15, 1.5)
        for i, (x, y) in enumerate(pts):
            boy = rc.random() < 0.1
            hd = math.degrees(math.atan2(-(tx - x), ty - y)) + rc.uniform(-8, 8)
            cst = 'newsboy' if boy else CR[i % len(CR)]
            sz = KBOY if boy else rc.uniform(0.95, 1.04)
            figure(f'rally{i}', cst, (x, y, 0.0), hd, size=sz)
            if rc.random() < 0.3:                                # a hand flag held up: the stick 0.12 m behind the card
                hgt = 1.7 * sz
                fx, fy = x + rc.uniform(-0.18, 0.18), y + 0.12
                z0, z1 = hgt * 0.72, hgt + rc.uniform(0.35, 0.75)
                g_ = MB()
                g_.cyl((fx, fy, z0), (fx, fy, z1), 0.012, 0.01, '#d8d2c2', n=4)
                g_.build(f'rally_stick{i}')
                RALLY_FLAGS.append(flag(f'rally_flag{i}', (fx, fy, z1 - 0.36), w=0.58, h=0.36, rz=math.radians(rc.uniform(-40, 40)), seed=40 + i))
        for i, (x, y, h_) in enumerate(((-12.0, -12.5, 4.2), (3.5, -9.0, 4.6), (16.5, -14.5, 4.4), (27.0, -8.5, 4.0))):   # big flags on poles
            g_ = MB()
            g_.cyl((x, y, 0.9), (x, y, h_ + 1.5), 0.03, 0.025, '#5a4632', n=5)
            g_.ico((x, y, h_ + 1.55), 0.06, GILT)
            g_.build(f'rally_pole{i}')
            RALLY_FLAGS.append(flag(f'rally_big{i}', (x, y, h_ + 1.5 - 1.15), w=1.9, h=1.15, rz=math.radians(rc.uniform(-30, 30)), seed=90 + i))
        print('RALLY', len(pts))
        # the newsboy of the front-page pull-back: at the back of the crowd, facing the lens, the Journal held open (pa3)
        FP_BOY = (4.0, -22.2, 0.0)
        pose_or_figure('fp_boy', 'newsboy', 'c_newsboy', 'pa3', FP_BOY, 180, height=1.7 * KBOY)

    # ================================================================ life (motion clips, SEC set): Ellis's rule, plenty
    # of visible life in every 3D shot (the Santiago set's techniques, ep2/blender/life.py)
    if MOT_SEC:
        LF = {'__name__': 'life'}
        exec(compile(open(os.path.join(HERE, 'life.py'), encoding='utf-8').read(), os.path.join(HERE, 'life.py'), 'exec'), LF)
        PAVE = lambda x, y: 0.15 if (y > -5.5 or y < -24.0) else 0.0
        LF['setup'](sc, FPS, N, empty, ico, cyl, mesh_from, ground=PAVE)
        CX_ = {'__name__': 'card_extras'}                     # walk phases (no lock step), smooth filtering of the drawings
        exec(compile(open(os.path.join(HERE, 'card_extras.py'), encoding='utf-8').read(), os.path.join(HERE, 'card_extras.py'), 'exec'), CX_)
        CX_['install']()
        CP = {'__name__': 'card_poses'}
        exec(compile(open(os.path.join(HERE, 'card_poses.py'), encoding='utf-8').read(), os.path.join(HERE, 'card_poses.py'), 'exec'), CP)
        POSE = CP['POSE']
        rl = random.Random(97)
        T_END = N / FPS

        def breathe(nm, amp=(0.012, 0.02)):
            r = POSE.setdefault(nm, {})
            r['breath'] = (rl.uniform(*amp), rl.uniform(3.4, 5.2), rl.uniform(0, 6.28))
            r.setdefault('roll', (rl.uniform(0.5, 1.0) * rl.choice((-1, 1)), rl.uniform(4.5, 7.5), rl.uniform(0, 6.28)))

        CAMX = {'tiltdown': -54.0, 'wide': 80.0, 'bundles': 57.4, 'dome': -4.0}     # cameras that look along the street
        NW = [0]

        def stroll(root, d_heading, speed, t0=0.0):
            """a figure on the pavement walks on, a real walk cycle (the Park Row cast's facing-v2 kits, walk phases
            staggered by card_extras). Lanes: along the street. Where the lens looks along the street the walker goes
            AWAY from it (the back walk); where it looks across the street he crosses the frame (the profile walk)"""
            p0 = root.location.copy()
            if CAMN[0] in CAMX:
                d_heading = 270 if p0.x > CAMX[CAMN[0]] else 90
            a = math.radians(d_heading)
            d = Vector((-math.sin(a), math.cos(a), 0.0))
            root['walk_phase'] = NW[0] % 4
            NW[0] += 1
            LF['trot'](root, ((p0.x, p0.y), (p0.x + d.x * speed * 60, p0.y + d.y * speed * 60)), t0, speed, hop=0.0, rate=1.9, face=False, vary=700 + NW[0])

        for k_, nm in enumerate(('nb_run1', 'nb_run2')):         # the two runners: their own pace (no pauses: they run)
            if nm in bpy.data.objects:
                LF['revary'](bpy.data.objects[nm], 800 + k_, pauses=0.0)
        # the newsboys calling: the paper up (pa1), down (pa2) and up again, waving it, each on his own beat
        for nm in ('nb_call', 'nb_world', 'nb_door', 'nb_b2'):
            if nm in bpy.data.objects:
                beats, t = [], rl.uniform(0.3, 1.6)
                while t < T_END - 0.5:
                    d_ = rl.uniform(0.7, 1.3)
                    beats.append((int(t * FPS), int((t + d_) * FPS), dict(cell='pa2')))
                    t += d_ + rl.uniform(1.6, 3.0)
                POSE[nm] = dict(roll=(3.0, 1.3, rl.uniform(0, 6.28)), breath=(0.01, 1.3, 0.0), beats=beats)
        for ob in list(PEOPLE):
            if ob.name.startswith(('crowd', 'nb_wait', 'nb_w2', 'nb_stand', 'nb_park', 'stand_keeper', 'gent_buy', 'wagon_man2', 'rally')):
                if rl.random() < 0.6:
                    breathe(ob.name)
        # the crowd at the board: now and then a man turns to his neighbour (the full back to the 3/4 back)
        for ob in list(PEOPLE):
            if ob.name.startswith('crowd') and rl.random() < 0.3:
                beats, t = [], rl.uniform(0.5, 4.0)
                while t < T_END - 1.0:
                    d_ = rl.uniform(1.6, 3.0)
                    beats.append((int(t * FPS), int((t + d_) * FPS), dict(cell='tb1', flip=rl.random() < 0.5)))
                    t += d_ + rl.uniform(5.0, 9.0)
                POSE.setdefault(ob.name, {})['beats'] = beats
        # the rally: a ripple of small bounces and cheers through the crowd, the hand flags going with them
        if RALLY:
            for ob in list(bpy.data.objects):
                if ob.name.startswith('rally') and ob.name[5:].isdigit() and rl.random() < 0.22:
                    i_ = ob.name[5:]
                    t0_, per_ = rl.uniform(0.0, T_END), rl.uniform(0.45, 0.6)
                    hops = rl.randint(2, 4)
                    movers = [ob] + [bpy.data.objects[n_] for n_ in (f'rally_stick{i_}', f'rally_flag{i_}') if n_ in bpy.data.objects]
                    base = [m_.location.copy() for m_ in movers]
                    for f in LF['S']['kf']:
                        t = LF['S']['tq'][f]
                        tt = (t - t0_) % (T_END * 0.6 + 2.0)
                        z = 0.09 * abs(math.sin(math.pi * tt / per_)) if tt < hops * per_ else 0.0
                        for m_, b_ in zip(movers, base):
                            m_.location = b_ + Vector((0, 0, z))
                            m_.keyframe_insert('location', index=2, frame=f)
                    for m_ in movers:
                        LF['const'](m_)
        else:
            # walkers on the pavements walk on (the clerks and gentlemen have one walking drawing: they glide, with a step's bob)
            for nm, hd_, sp, t0 in (('walker0', 100, 1.15, 0.0), ('walker1', 260, 1.2, 0.0), ('walker2', 180, 1.1, 0.5), ('walker3', 290, 1.2, 0.0),
                                    ('walker4', 80, 1.1, 0.0), ('walker5', 240, 1.15, 0.0), ('walker_run1', -90, 1.2, 0.0), ('walker_run2', 160, 1.0, 1.0)):
                ob = bpy.data.objects.get(nm)
                if ob is not None:
                    stroll(ob, hd_ if nm != 'walker2' else 270, sp, t0)
            # more people along the row: a pair and singles on the building side, some along the park railings
            WCOST = ['nyc_gent', 'nyc_clerk', 'nyc_woman', 'nyc_clerk', 'nyc_gent', 'teamster', 'nyc_gent', 'nyc_clerk', 'nyc_woman', 'teamster_b']
            for i, (x, y, hd_, sp) in enumerate(((-70.0, -2.8, 270, 1.2), (-66.0, -3.4, 90, 1.1), (-48.0, -2.6, 270, 1.25), (-12.0, -3.0, 90, 1.15),
                                                  (20.0, -2.6, 270, 1.2), (21.2, -3.3, 270, 1.2), (70.0, -2.8, 90, 1.1), (-60.0, -25.8, 270, 1.2),
                                                  (-30.0, -26.2, 90, 1.15), (10.0, -25.6, 270, 1.2), (40.0, -26.0, 90, 1.1), (-90.0, -26.0, 270, 1.2))):
                r_, a_ = figure(f'stroll{i}', WCOST[i % len(WCOST)], (x, y, PAVE(x, y)), hd_)
                stroll(r_, hd_, sp, 0.0)
            # a horse van coming down the street on the park side, at a walk (not in 'run': its lane runs through that lens)
            if CAMN[0] != 'run':
                VAN = assemble('van_mv', wagon('van', '#5a3a2c', '#2f4a3a', shafts='down'), (0, 0, 0.0))
                HRS = assemble('horse_mv', horse('#4a3326', '#211a15'), (0, 0, 0.0))
                VX0 = {'tiltdown': -62.0, 'dome': -50.0, 'bulletin': -8.0}.get(CAMN[0], -40.0)
                for f in range(N):
                    tq = TQ[f]
                    x_ = VX0 + 1.5 * f / FPS
                    VAN.location = (x_, -21.2, 0.02 * abs(math.sin(tq * math.pi * 2.0)))
                    HRS.location = (x_ + 4.2, -21.2, 0.035 * abs(math.sin(tq * math.pi * 2.0 + 0.6)))
                    VAN.keyframe_insert('location', frame=f)
                    HRS.keyframe_insert('location', frame=f)
            # the pigeons on the ground peck and shuffle
            for i in range(10):
                pg_ = bpy.data.objects.get(f'pig{i}')
                if pg_ is None:
                    continue
                r0_ = pg_.rotation_euler[2]
                ph_ = rl.uniform(0, 6)
                for f in LF['S']['kf']:
                    t = LF['S']['tq'][f]
                    pg_.rotation_euler[1] = 0.45 if (int(t * 3 + ph_) % 3 == 0) else 0.0
                    pg_.rotation_euler[2] = r0_ + 0.5 * math.sin(t * 0.7 + ph_)
                    pg_.keyframe_insert('rotation_euler', frame=f)
                LF['const'](pg_)
        # a second flock crossing the sky in the views that look up
        for k in range(9):
            LF['flyer'](f'pigeon_x{k}', (-120.0 + rl.uniform(-6, 6), -40.0 + rl.uniform(-5, 5), 46.0 + rl.uniform(-3, 3)),
                        (40.0 + rl.uniform(-6, 6), 30.0 + rl.uniform(-5, 5), 58.0 + rl.uniform(-3, 3)), 0.8 + k * 0.08, 7.5 + k * 0.08,
                        col='#5d6470', span=0.45, rate=4.5)
        # the cloud banks drift
        for ci in range(15):
            ce = bpy.data.objects.get(f'cloud{ci}')
            if ce is not None:
                p0_ = ce.location.copy()
                for f in (0, N - 1):
                    ce.location = p0_ + Vector((6.0, 2.0, 0.0)) * (f / FPS)
                    ce.keyframe_insert('location', frame=f)
                LF['const'](ce, 'LINEAR')
        # every card lives (Ellis, Nov 28): whoever has nothing else breathes and sways; the pose cards breathe
        for ob in list(PEOPLE):
            if ob.name not in POSE or 'breath' not in POSE[ob.name]:
                breathe(ob.name)
        for pc_ in PC.get('POSE_CARDS', []):
            sz0, ph_, per_ = pc_.scale.z, rl.uniform(0, 6.28), rl.uniform(3.2, 4.6)
            for f in LF['S']['kf']:
                pc_.scale.z = sz0 * (1.0 + 0.015 * math.sin(2 * math.pi * LF['S']['tq'][f] / per_ + ph_))
                pc_.keyframe_insert('scale', index=2, frame=f)
            LF['const'](pc_)
        CP['install']()
        print('PARKROW life pass (street)', flush=True)

    # ================================================================ light and sky
    w = sc.world.node_tree
    tcn = [n for n in w.nodes if n.type == 'TEX_COORD'][0]
    sep = [n for n in w.nodes if n.type == 'SEPXYZ'][0]
    inv = [n for n in w.nodes if n.type == 'MATH'][0]
    rmp = [n for n in w.nodes if n.type == 'VALTORGB'][0]
    nrm = w.nodes.new('ShaderNodeVectorMath')                    # a real sky: the gradient follows the view direction, so a tilt
    nrm.operation = 'NORMALIZE'                                 # moves through it (the kit's is fixed to the frame)
    w.links.new(tcn.outputs['Generated'], nrm.inputs[0])
    w.links.new(nrm.outputs['Vector'], sep.inputs[0])
    w.links.new(sep.outputs['Z'], inv.inputs[1])
    el = rmp.color_ramp.elements
    while len(el) < 3:
        el.new(0.5)
    if DAWN:
        SDIR = Vector((-0.52, 0.80, -0.235)).normalized()       # travelling north and into the fronts, about 14 degrees up (CHEATED, see the header)
        so.data.energy, so.data.color, so.data.angle = 7.0, (1.0, 0.66, 0.36), math.radians(1.2)
        el[0].position, el[0].color = 0.0, lin('#3f5d8c')
        el[1].position, el[1].color = 0.62, lin('#7f97b8')
        el[2].position, el[2].color = 0.96, lin('#f7cf98')
        FILLC, FILLS, HAZE, HAZEC = '#6f86b4', 0.85, (70.0, 480.0, 0.5), '#c9bcc0'
        # the buildings west of the park, behind every camera: they keep the street in shadow so only the tops are lit
        rr = random.Random(3)
        x = -300.0
        while x < 320:
            wd = rr.uniform(18, 40)
            oh = rr.uniform(46.0, 62.0)
            box(f'occl{x:.0f}', x, -128, 0, x + wd, -100, oh, rr.choice(FARC))
            FO = Fac(FAR, x, -100.0, 1, 0)
            FO.n = (0, 1)
            for f_ in range(int((oh - 5) / 3.8)):
                for k_ in range(int(wd / 3.2)):
                    FO.box(0.9 + k_ * 3.2, 2.7 + k_ * 3.2, 0.0, 0.06, 5.0 + f_ * 3.8, 7.2 + f_ * 3.8, GLASS[(k_ + f_) % 4])
            x += wd + rr.choice((0, 0, 2.0))
        FAR.build('occl_windows')
    else:
        SDIR = Vector((0.56, 0.6, -0.36)).normalized()          # a winter afternoon, from the upper left of the park-side views
        so.data.energy, so.data.color, so.data.angle = 4.6, (1.0, 0.9, 0.76), math.radians(1.0)
        el[0].position, el[0].color = 0.0, lin('#6f97bb')
        el[1].position, el[1].color = 0.6, lin('#a9c0cf')
        el[2].position, el[2].color = 0.97, lin('#e6e2d2')
        FILLC, FILLS, HAZE, HAZEC = '#8fa3bf', 0.7, (70.0, 480.0, 0.45), '#d6d8d4'
    so.rotation_euler = SDIR.to_track_quat('-Z', 'Y').to_euler()
    so.data.shadow_cascade_max_distance = 320
    so.data.shadow_cascade_count = 1                            # one map over the whole view, so the far blocks behind the camera still cast
    so.data.shadow_cascade_exponent = 0.85
    LK = {'__name__': 'look'}
    exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LK)
    LK['finish'](sc, fill_strength=FILLS, shadow_fill=FILLC, haze=HAZE, rules=RULES)
    [n for n in sc.node_tree.nodes if n.type == 'MIX_RGB'][0].inputs[2].default_value = lin(HAZEC)
    ct = sc.node_tree                                            # haze on the city, not on the sky and the far clouds behind it
    mixn = [n for n in ct.nodes if n.type == 'MIX_RGB'][0]
    rln = [n for n in ct.nodes if n.type == 'R_LAYERS'][0]
    lt = ct.nodes.new('CompositorNodeMath')
    lt.operation, lt.inputs[1].default_value = 'LESS_THAN', 0.995
    ct.links.new(rln.outputs['Mist'], lt.inputs[0])
    mm = ct.nodes.new('CompositorNodeMath')
    mm.operation = 'MULTIPLY'
    ct.links.new(mixn.inputs['Fac'].links[0].from_socket, mm.inputs[0])
    ct.links.new(lt.outputs[0], mm.inputs[1])
    ct.links.new(mm.outputs[0], mixn.inputs['Fac'])
    b_ = mat(GILT).node_tree.nodes['Principled BSDF']             # the dome: gilded copper catches the light
    b_.inputs['Metallic'].default_value, b_.inputs['Roughness'].default_value = 0.55, 0.42
    b_ = mat(GILT_LT).node_tree.nodes['Principled BSDF']
    b_.inputs['Metallic'].default_value, b_.inputs['Roughness'].default_value = 0.6, 0.36
    sc.eevee.use_soft_shadows = True
    sc.eevee.shadow_cascade_size = '4096'
    sc.eevee.use_bloom, sc.eevee.bloom_threshold, sc.eevee.bloom_intensity, sc.eevee.bloom_radius = True, 1.0, 0.05 if DAWN else 0.02, 5.5

    # ================================================================ cameras
    # key = (frame, lens, position, look-at, shift_y); a level camera with the lens shifted up keeps verticals upright
    # and the cards square (the view-camera look of the period photographs)
    HX0 = -3.3
    hero_x = lambda f: HX0 + V_HERO * TQ[f]
    CAMS = {
        # eye level on the park-side pavement at the south end, looking up the row to the dome (the plate's view)
        'wide': dict(keys=[(0, 20, (80.0, -44.0, 1.62), (-8.3, 3.0, 1.62), 0.17)], focus=(45.0, -14.0, 2.0), fstop=4.0),
        # HERO: from high across the park (a roof on the far side), the gilded dome and the Tribune's clock tower side by
        # side in the first sun, the flag, the pigeons wheeling, the dawn banks behind; open sky above for the title
        'dome': dict(keys=[(0, 42, (-4.0, -97.0, 31.0), (-12.0, 12.0, 62.0), 0.0)], focus=(DCX, DCY, DOME_TOP - 8), fstop=8.0),
        # low at the wagon's tail: bundles hitting the cobbles, the street and the newsboys beyond
        'bundles': dict(keys=[(0, 32, (57.4, -9.0, 0.5), (40.0, -6.6, 0.5), 0.19)], focus=(53.6, -7.2, 0.5), fstop=2.8),
        # behind the crowd at the bulletin board
        'bulletin': dict(keys=[(0, 35, ((BOARD_X0 + BOARD_X1) / 2 + 1.2, -15.6, 1.66), ((BOARD_X0 + BOARD_X1) / 2 + 0.2, 0.0, 1.66), 0.075)], focus=(19.5, -4.0, 1.7), fstop=3.2),
        # the end of the wire ride: just past the pole, the camera looks down the cable's last swag into the lit office
        # window, the pavement and the newsboy below
        'cable': dict(keys=[(0, 22, (CPX + 3.0, CPY - 8.6, 6.0), (CPX + 2.2, CPY + 2.0, 4.6), 0.0)],
                      focus=CABLE_END, fstop=5.6),
        # 6 s: from the sky over the dome down the World's front to the street (from the park-side pavement in front of
        # the World's north half, so the row recedes to the right; the wires cross the sky on the way down)
        'tiltdown': dict(keys=[(0, 30, (-54.0, -26.6, 1.64), (-39.0, 12.5, 88.0), 0.0), (24, 30, (-54.0, -26.6, 1.64), (-39.0, 12.5, 88.0), 0.0),
                               (156, 30, (-53.7, -26.4, 1.64), (-33.0, -5.0, 4.2), 0.0), (179, 30, (-53.7, -26.4, 1.64), (-33.0, -5.0, 4.2), 0.0)],
                         focus=(-34.0, -6.0, 3.0), fstop=5.6, anim=True),
        # 5 s: a newsboy runs straight across, side-on, through the steam of a manhole; a cable car goes the other way
        # behind him, the pavement with its walkers and the shop fronts beyond; the camera trucks at under half his pace
        'run': dict(keys=[(0, 40, (hero_x(0) + 2.4, -20.8, 1.0), (hero_x(0) + 2.4, 0.0, 1.0), 0.04),
                          (149, 40, (hero_x(0) + 2.4 + 0.42 * V_HERO * 5.0, -20.8, 1.0), (hero_x(0) + 2.4 + 0.42 * V_HERO * 5.0, 0.0, 1.0), 0.04)],
                    focus=(0.0, HERO_Y, 1.0), fstop=4.0, anim=True, linear=True),
    }
    if RALLY:
        fx_, fy_, _ = FP_BOY
        CAMS.update({
            # 6.3: from the park's low wall behind the crowd, a little over the heads: a sea of hats and flags, the Tribune
            # hung with bunting and its bulletin board, the big flags on poles; the bunting line is clear for REMEMBER THE MAINE
            'rally': dict(keys=[(0, 22, (12.0, -27.0, 2.7), (14.0, 0.0, 4.6), 0.0)], focus=(13.0, -14.0, 2.0), fstop=5.6),
            # 4 s: the pull-back. From the front page held open in a newsboy's hands (the Journal's drawing goes on it in
            # the edit) straight back to the boy at the crowd's edge, the flags behind him
            'frontpage': dict(keys=[(0, 40, (fx_ - 0.03, fy_ - 0.62, 0.70), (fx_ - 0.03, 0.0, 0.70), 0.0), (14, 40, (fx_ - 0.03, fy_ - 0.62, 0.70), (fx_ - 0.03, 0.0, 0.70), 0.0),
                                    (110, 40, (fx_ + 0.2, fy_ - 5.4, 1.25), (fx_ + 0.6, 0.0, 1.6), 0.0), (119, 40, (fx_ + 0.2, fy_ - 5.4, 1.25), (fx_ + 0.6, 0.0, 1.6), 0.0)],
                              focus=(fx_, fy_, 0.7), fstop=4.0, anim=True, focus_end=(fx_, fy_, 0.8)),
        })

    # ---- per-camera set-up: the sky colour, the high clouds, the cable cars
    EL0 = [(e_.position, tuple(e_.color)) for e_ in el]
    HIGH = []
    if DAWN:                                                     # dawn banks high over the dome, for the shots that look up
        rr = random.Random(77)
        for ci, (bx_, by_, bz_, bw_) in enumerate(((-150, 520, 330, 260), (60, 640, 420, 300), (-330, 430, 250, 220), (-60, 380, 560, 240),
                                                   (180, 520, 260, 220), (-240, 300, 520, 200))):
            for ob in FX['bank'](f'hcl{ci}', (bx_, by_, bz_), bw_, CLOUD_M, seed=60 + ci, n=3, height=bw_ * 0.2):
                HIGH.append(ob)

    def sky(rose):
        """the dawn gradient; `rose` adds a rose band in the middle sky for the shots that look up (else it stays blue)"""
        while len(el) > 3:
            el.remove(el[-1])
        for e_, (pos, col) in zip(el, EL0):
            e_.position, e_.color = pos, col
        if rose and DAWN:
            el[0].color = lin('#4a5f8f')
            el[1].position, el[1].color = 0.42, lin('#9c9cc0')
            e_ = el.new(0.74)
            e_.color = lin('#e9b9a6')
            el[-1].position = 0.96

    def pre(cn):
        sky(cn in ('dome', 'tiltdown'))
        for ob in HIGH:
            ob.hide_render = cn not in ('dome', 'tiltdown')
        if cn == 'run':                                          # the northbound car passes behind the boy mid-shot
            cars_for(cn, {0: hero_x(0) + 2.4, 1: None})          # the car is passing as the shot opens and clears by 2 s (a wipe)
        elif cn == 'bulletin':                                   # (at x 24 the northbound car stands right across this lens)
            cars_for(cn, {0: -60.0, 1: None})
        elif cn == 'tiltdown':                                   # one car crossing the end of the tilt, clear of the World's wagon
            cars_for(cn, {0: 10.0, 1: None})
        elif cn in ('rally', 'frontpage'):
            cars_for(cn, {0: None, 1: None})
        else:
            cars_for(cn)
    for cn in STREET_CAMS:
        CAM_PRE[cn] = pre
else:
    # ================================================================ THE PRESS ROOM
    BRICK, BRICK_DK, FLOORC, CEIL = '#7c4838', '#5a3429', '#5b4238', '#2b2522'
    PIRON, PSTEEL, PIRON_LT = '#17171a', '#4a4c52', '#26262b'
    RULES.update({BRICK: (0.14, 3.0, 0.28, 0.82), BRICK_DK: (0.12, 3.0, 0.28, 0.82), FLOORC: (0.22, 4.5, None, 1.0), CEIL: (0.08, 1.0, None, 1.0),
                  WOOD: (0.12, 2.5, None, 1.0), WOOD_LT: (0.12, 2.5, None, 1.0), PAPER: (0.03, 1.0, None, 1.0), PIRON: (0.1, 3.0, None, 1.0)})
    RX0, RX1, RY0, RY1, RH = -20.0, 20.0, -6.2, 8.4, 4.5
    box('floor', RX0 - 1, RY0 - 1, -0.3, RX1 + 1, RY1 + 1, 0.0, FLOORC)
    box('ceil', RX0 - 1, RY0 - 1, RH, RX1 + 1, RY1 + 1, RH + 0.3, CEIL)
    box('wall_s', RX0 - 1, RY0 - 0.5, 0, RX1 + 1, RY0, RH, BRICK)
    box('wall_w', RX0 - 0.5, RY0, 0, RX0, RY1, RH, BRICK)
    g = MB()
    # floor: brick courses as shallow joints, a drain, dark oil patches
    x = RX0
    while x < RX1:
        g.box(x, RY0, 0.0, x + 0.02, RY1, 0.004, '#3a2a24')
        x += 0.46
    y = RY0
    while y < RY1:
        g.box(RX0, y, 0.0, RX1, y + 0.015, 0.004, '#3a2a24')
        y += 0.23
    rr = random.Random(4)
    for i in range(22):
        g.ico((rr.uniform(RX0 + 1, RX1 - 1), rr.uniform(-1.0, 2.6), 0.0), rr.uniform(0.15, 0.45), '#2c2320', sq=(1.4, 1.0, 0.012), sub=2, jit=0.25, seed=i)
    # the far (east) wall with a wide doorway to a lit stair, the north bay behind the columns: brick arches
    g.box(RX1, RY0, 0, RX1 + 0.5, -1.0, RH, BRICK)
    g.box(RX1, 2.2, 0, RX1 + 0.5, RY1, RH, BRICK)
    g.box(RX1, -1.0, 3.0, RX1 + 0.5, 2.2, RH, BRICK)
    g.box(RX1 + 0.5, -2.5, 0, RX1 + 5.0, -2.2, RH, BRICK_DK)
    g.box(RX1 + 0.5, 3.4, 0, RX1 + 5.0, 3.7, RH, BRICK_DK)
    g.box(RX1 + 5.0, -2.5, 0, RX1 + 5.3, 3.7, RH, '#8b5a44')
    for k in range(7):                                           # the stair up to the street
        g.box(RX1 + 1.2 + k * 0.42, -2.2, 0, RX1 + 5.0, 3.4, 0.2 + k * 0.2, '#6a5a50')
    FN_ = Fac(g, RX0, RY1, 1, 0)                                 # the north wall: a blind arcade in brick (the wall faces -y)
    g.box(RX0, RY1, 0, RX1, RY1 + 0.5, RH, BRICK_DK)
    for k in range(8):
        u = 0.6 + k * 4.9
        FN_.box(u - 0.5, u + 0.1, 0.0, 0.45, 0.0, RH, BRICK)
        if k < 8 and u + 4.5 < 40:
            pts = [(u + 0.1, 2.3)] + [(u + 2.3 - 2.2 * math.cos(math.pi * j / 10), 2.3 + 1.5 * math.sin(math.pi * j / 10)) for j in range(1, 10)] + [(u + 4.5, 2.3), (u + 4.5, RH), (u + 0.1, RH)]
            for j in range(len(pts) - 4):                        # the spandrel over each arch, as fans of quads
                FN_.poly([pts[j], pts[j + 1], (pts[j + 1][0], RH), (pts[j][0], RH)], 0.0, 0.45, BRICK)
    # small windows high in the south wall, at pavement level: cold daylight coming down in the areaway
    WINC = emit('areaway', '#a9c4e6', 2.2)
    for k in range(5):
        x = -15.0 + k * 7.5
        g.box(x - 0.9, RY0 - 0.02, 3.2, x + 0.9, RY0 + 0.04, 4.0, WINC)
        g.box(x - 1.0, RY0, 3.1, x + 1.0, RY0 + 0.12, 3.2, '#8a6a58')
        for j in range(5):
            g.box(x - 0.9 + j * 0.45 - 0.015, RY0 + 0.03, 3.2, x - 0.9 + j * 0.45 + 0.015, RY0 + 0.07, 4.0, IRON)
    # the iron frame: cast columns in two rows, girders along the rows, beams across, plank ceiling between
    COLS_Y = (3.4, -1.15)
    COL_X = [-17.0, -12.8, -8.5, -4.25, 0.0, 4.25, 8.5, 12.8, 17.0]
    for cy in COLS_Y:
        g.box(RX0, cy - 0.16, RH - 0.5, RX1, cy + 0.16, RH - 0.42, PIRON_LT)
        g.box(RX0, cy - 0.04, RH - 0.42, RX1, cy + 0.04, RH - 0.06, PIRON_LT)
        g.box(RX0, cy - 0.16, RH - 0.06, RX1, cy + 0.16, RH, PIRON_LT)
    for cx in COL_X:
        if True:
            cy = COLS_Y[0]
            g.lathe(cx, cy, [(0.26, 0.0), (0.26, 0.12), (0.17, 0.3), (0.13, 0.5), (0.115, RH - 1.0), (0.15, RH - 0.9), (0.13, RH - 0.8), (0.3, RH - 0.52), (0.3, RH - 0.5)], PIRON_LT, n=10)
            for s_ in (-1, 1):
                g.poly([(cx + s_ * 0.12, cy - 0.03, RH - 1.0), (cx + s_ * 0.12, cy + 0.03, RH - 1.0), (cx + s_ * 0.12, cy + 0.03, RH - 0.5), (cx + s_ * 0.12, cy - 0.03, RH - 0.5)],
                       [(cx + s_ * 0.14, cy - 0.03, RH - 0.56), (cx + s_ * 0.14, cy + 0.03, RH - 0.56), (cx + s_ * 0.75, cy + 0.03, RH - 0.5), (cx + s_ * 0.75, cy - 0.03, RH - 0.5)], PIRON_LT)
    x = RX0 + 0.9
    while x < RX1:
        g.box(x - 0.11, RY0, RH - 0.36, x + 0.11, RY1, RH - 0.3, PIRON)
        g.box(x - 0.03, RY0, RH - 0.3, x + 0.03, RY1, RH - 0.04, PIRON)
        g.box(x - 0.11, RY0, RH - 0.04, x + 0.11, RY1, RH, PIRON)
        x += 2.12
    y = RY0 + 0.1
    while y < RY1:                                               # ceiling planks between the beams
        g.box(RX0, y, RH - 0.03, RX1, y + 0.02, RH, '#17130f')
        y += 0.3
    # pipes along the south wall, a gas main with drops to the lamps
    g.cyl((RX0, RY0 + 0.25, 3.55), (RX1, RY0 + 0.25, 3.55), 0.07, 0.07, '#3a3632', n=6)
    g.cyl((RX0, RY0 + 0.2, 2.6), (RX1, RY0 + 0.2, 2.6), 0.04, 0.04, BRASS, n=5)
    g.cyl((RX0, 1.0, RH - 0.55), (RX1, 1.0, RH - 0.55), 0.03, 0.03, '#3a3632', n=5)
    g.build('room')

    # ---- gas lamps in wire cages, hung from the gas main
    def caged_lamp(mb, x, y, z):
        mb.cyl((x, y, RH - 0.55), (x, y, z + 0.3), 0.015, 0.015, '#3a3632', n=4)
        mb.lathe(x, y, [(0.02, z + 0.3), (0.17, z + 0.24), (0.19, z + 0.2), (0.05, z + 0.2)], BRASS, n=8)
        mb.lathe(x, y, [(0.07, z + 0.2), (0.11, z + 0.08), (0.11, z - 0.06), (0.06, z - 0.14), (0.01, z - 0.15)], LAMP_GLOW, n=8)
        for k in range(8):
            a = 2 * math.pi * k / 8
            prev = None
            for r_, dz in ((0.18, 0.2), (0.2, 0.05), (0.17, -0.12), (0.06, -0.24)):
                p = (x + r_ * math.cos(a), y + r_ * math.sin(a), z + dz)
                if prev:
                    mb.cyl(prev, p, 0.006, 0.006, '#56524c', n=3, caps=False)
                prev = p
        for r_, dz in ((0.2, 0.05), (0.17, -0.12)):
            mb.lathe(x, y, [(r_ - 0.006, z + dz - 0.006), (r_ + 0.006, z + dz - 0.006), (r_ + 0.006, z + dz + 0.006), (r_ - 0.006, z + dz + 0.006)], '#56524c', n=8, ring=True)
    g = MB()
    LAMPS = [(-16.5, 1.0), (-10.5, 1.0), (-4.5, 1.0), (1.5, 1.0), (7.5, 1.0), (13.5, 1.0), (18.5, 1.0)]
    LAMPL = []
    for i, (x, y) in enumerate(LAMPS):
        caged_lamp(g, x, y, 3.25)
        L = bpy.data.lights.new(f'gas{i}', 'POINT')
        L.energy, L.color, L.shadow_soft_size = 420, (1.0, 0.66, 0.34), 0.12
        L.use_shadow = True
        lo = bpy.data.objects.new(f'gas{i}', L)
        sc.collection.objects.link(lo)
        lo.location = (x, y, 3.05)
        LAMPL.append(L)
    for i, (x, y) in enumerate(((-13.5, 5.9), (-3.5, 5.9), (6.5, 5.9), (16.0, 5.9))):     # dimmer lamps in the north bay
        caged_lamp(g, x, y, 3.3)
        L = bpy.data.lights.new(f'bay{i}', 'POINT')
        L.energy, L.color, L.shadow_soft_size, L.use_shadow = 150, (1.0, 0.62, 0.3), 0.12, False
        lo = bpy.data.objects.new(f'bay{i}', L)
        sc.collection.objects.link(lo)
        lo.location = (x, y, 3.1)
    g.build('lamps', smooth=())
    stairL = bpy.data.lights.new('stair', 'AREA')                # daylight down the stair at the far end: the depth accent
    stairL.energy, stairL.size, stairL.color = 900, 2.5, (0.75, 0.86, 1.0)
    slo = bpy.data.objects.new('stair', stairL)
    sc.collection.objects.link(slo)
    slo.location = (RX1 + 4.0, 0.6, 4.0)
    slo.rotation_euler = (0, math.radians(-55), 0)
    for k in range(5):                                           # and a little of it from each areaway window
        wl = bpy.data.lights.new(f'area{k}', 'AREA')
        wl.energy, wl.size, wl.color, wl.use_shadow = 45, 1.4, (0.7, 0.82, 1.0), False
        wo = bpy.data.objects.new(f'area{k}', wl)
        sc.collection.objects.link(wo)
        wo.location = (-15.0 + k * 7.5, RY0 + 0.3, 3.6)
        wo.rotation_euler = (math.radians(60), 0, 0)

    # ---- the paper web's material: page blocks of grey type that scroll along the ribbon
    def web_mat(printed):
        m = bpy.data.materials.new('web_printed' if printed else 'web_white')
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        b.inputs['Roughness'].default_value = 0.9
        b.inputs['Specular IOR Level'].default_value = 0.1
        uvn = nt.nodes.new('ShaderNodeUVMap')
        sp = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(uvn.outputs['UV'], sp.inputs[0])
        scr = nt.nodes.new('ShaderNodeValue')
        scr.name = 'scroll'

        def M(op, a, b_=None, v=None):
            n = nt.nodes.new('ShaderNodeMath')
            n.operation = op
            for i, s_ in enumerate((a, b_)):
                if s_ is None:
                    continue
                if isinstance(s_, (int, float)):
                    n.inputs[i].default_value = s_
                else:
                    nt.links.new(s_, n.inputs[i])
            return n.outputs[0]
        u = M('FRACT', M('MULTIPLY', M('SUBTRACT', sp.outputs['X'], scr.outputs[0]), 1 / 0.62))
        v = M('FRACT', M('MULTIPLY', sp.outputs['Y'], 4.0))
        if printed:
            ink = M('MULTIPLY', M('MULTIPLY', M('GREATER_THAN', u, 0.07), M('LESS_THAN', u, 0.93)), M('MULTIPLY', M('GREATER_THAN', v, 0.07), M('LESS_THAN', v, 0.93)))
            head = M('MULTIPLY', ink, M('LESS_THAN', u, 0.2))
            colm = M('GREATER_THAN', M('FRACT', M('MULTIPLY', v, 5.0)), 0.14)            # column rules
            ink2 = M('MULTIPLY', ink, colm)
        else:                                                    # the white web: a faint seam once a page, so its travel reads
            ink2 = M('MULTIPLY', M('LESS_THAN', u, 0.03), 0.5)
            head = M('MULTIPLY', ink2, 0.0)
        m1 = nt.nodes.new('ShaderNodeMixRGB')
        m1.inputs[1].default_value, m1.inputs[2].default_value = lin('#efeadb'), lin('#a5a297')
        nt.links.new(ink2, m1.inputs[0])
        m2 = nt.nodes.new('ShaderNodeMixRGB')
        m2.inputs[2].default_value = lin('#4a4844')
        nt.links.new(head, m2.inputs[0])
        nt.links.new(m1.outputs[0], m2.inputs[1])
        nt.links.new(m2.outputs[0], b.inputs['Base Color'])
        em = nt.nodes.new('ShaderNodeEmission')                  # paper keeps a little of its own white in the gloom
        em.inputs['Strength'].default_value = 0.1
        nt.links.new(m2.outputs[0], em.inputs['Color'])
        add = nt.nodes.new('ShaderNodeAddShader')
        nt.links.new(b.outputs[0], add.inputs[0])
        nt.links.new(em.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs['Surface'])
        m.use_backface_culling = False
        return m
    WEB_W, WEB_P = web_mat(False), web_mat(True)
    WEB_V = 1.3                                                  # metres a second (slowed from a real press so it reads on screen)
    for m in (WEB_W, WEB_P):
        v_ = m.node_tree.nodes['scroll'].outputs[0]
        v_.default_value = 0.0
        v_.keyframe_insert('default_value', frame=0)
        v_.default_value = WEB_V * (N - 1) / FPS
        v_.keyframe_insert('default_value', frame=N - 1)
        for fc in m.node_tree.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

    def ribbon(name, pts, y0, y1, m, u0=0.0):
        """a strip of paper through the points [(x, z)], y0 to y1 wide; u runs along it in metres (for the scroll)"""
        vs, uv, fs = [], [], []
        u = u0
        for i, (x, z) in enumerate(pts):
            if i:
                u += math.hypot(x - pts[i - 1][0], z - pts[i - 1][1])
            vs += [(x, y0, z), (x, y1, z)]
            uv += [(u, 0.0), (u, 1.0)]
        fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)]
        me = bpy.data.meshes.new(name)
        me.from_pydata(vs, [], fs)
        lay = me.uv_layers.new(name='uv')
        for p in me.polygons:
            for li, vi in zip(p.loop_indices, p.vertices):
                lay.data[li].uv = uv[vi]
        me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        return ob, u

    def wrap(c, r, a0, a1, n=8):
        """points round a roller from angle a0 to a1 (degrees, anticlockwise positive)"""
        return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]

    SPIN = []                                                    # (object, radius, direction): everything that turns with the web

    def spinner(mb, name, cx, cz, r, sense, parent):
        obs = mb.build(name, origin=(cx, 0.0, cz))
        for ob in obs:
            ob.location = (cx, 0.0, cz)
            ob.parent = parent
            SPIN.append((ob, r, sense))
        return obs

    def press(name, px, py):
        """one rotary web press: its length along x (the low roll and the rising web at the -x end, the high roll and
        the folder at the +x end), 2.3 m wide, the aisle on its +y side. Built round the origin, then moved."""
        root = empty(name, (px, py, 0.0))
        g = MB()
        YA, YB = 1.22, -1.22                                     # the two side frames (aisle side, wall side)
        WY0, WY1 = -0.95, 0.95                                   # the web's width
        # --- roller centres (x, z) and radii
        ROLL_LO, R_LO = (-3.25, 1.0), 0.66
        ROLL_HI, R_HI = (3.05, 2.95), 0.78
        GA, GB, GC = (-1.75, 3.25), (0.05, 3.2), (1.55, 3.45)    # guide rollers
        C1I, C1P = (-1.0, 1.25), (-1.0, 2.13)                    # couple 1: impression (r 0.46) under plate (r 0.4)
        C2I, C2P = (0.85, 1.25), (0.85, 2.13)
        RI, RP, RG = 0.46, 0.40, 0.11
        NIP = 1.25 + RI + 0.012
        # --- the bed and the two side frames, built of cast members so the cylinders and the web show between them
        g.box(-3.9, YB - 0.14, 0.0, 3.9, YA + 0.14, 0.14, PIRON)
        g.box(-3.7, YB - 0.05, 0.14, 3.7, YB + 0.07, 0.34, PIRON)
        g.box(-3.7, YA - 0.07, 0.14, 3.7, YA + 0.05, 0.34, PIRON)
        for yf, s_ in ((YA, 1), (YB, -1)):
            y0, y1 = yf - 0.06, yf + 0.06
            # the main standards either side of each couple, arched over the top
            for cx_ in (C1I[0], C2I[0]):
                for dx in (-0.62, 0.62):
                    g.xz([(cx_ + dx - 0.16, 0.3), (cx_ + dx + 0.16, 0.3), (cx_ + dx + 0.1, 2.75), (cx_ + dx - 0.1, 2.75)], y0, y1, PIRON)
                pts = [(cx_ - 0.74, 2.7)] + [(cx_ - 0.74 * math.cos(math.pi * j / 8), 2.7 + 0.42 * math.sin(math.pi * j / 8)) for j in range(1, 8)] + [(cx_ + 0.74, 2.7)]
                for j in range(len(pts) - 1):
                    g.xz([pts[j], pts[j + 1], (pts[j + 1][0] * 0.82 + cx_ * 0.18, pts[j + 1][1] - 0.2), (pts[j][0] * 0.82 + cx_ * 0.18, pts[j][1] - 0.2)], y0, y1, PIRON)
                for cz_, rr_ in ((C1I[1], RI), (C1P[1], RP)):    # bearing housings: an iron ring with a brass cap and bolts
                    g.lathe(cx_, cz_, [(rr_ * 0.5, -0.07), (rr_ * 0.62, -0.07), (rr_ * 0.62, 0.07), (rr_ * 0.5, 0.07)], PIRON_LT, n=14, axis='y', c2=yf, ring=True)
                    g.box(cx_ - 0.62, y0, cz_ - 0.07, cx_ + 0.62, y1, cz_ + 0.07, PIRON)
                    for k in range(6):
                        a = 2 * math.pi * k / 6
                        g.cyl((cx_ + rr_ * 0.56 * math.cos(a), yf + s_ * 0.06, cz_ + rr_ * 0.56 * math.sin(a)), (cx_ + rr_ * 0.56 * math.cos(a), yf + s_ * 0.1, cz_ + rr_ * 0.56 * math.sin(a)), 0.022, 0.022, BRASS, n=5)
            # the long rails tying the frame together, a diagonal brace to each end
            g.box(-3.6, y0, 2.7, 3.3, y1, 2.84, PIRON)
            g.box(-2.6, y0, 0.95, 2.4, y1, 1.05, PIRON)
            for a, b in (((-3.55, 0.3), (-1.75, 2.75)), ((3.25, 0.3), (1.6, 2.75)), ((-0.3, 0.3), (-0.3, 2.75)), ((0.2, 0.3), (0.2, 2.75))):
                g.cyl((a[0], yf, a[1]), (b[0], yf, b[1]), 0.07, 0.06, PIRON, n=6)
            # the low roll's stand and the high roll's bracket
            g.xz([(ROLL_LO[0] - 0.45, 0.14), (ROLL_LO[0] + 0.45, 0.14), (ROLL_LO[0] + 0.14, ROLL_LO[1] + 0.12), (ROLL_LO[0] - 0.14, ROLL_LO[1] + 0.12)], y0, y1, PIRON)
            g.xz([(2.55, 0.14), (3.55, 0.14), (ROLL_HI[0] + 0.16, ROLL_HI[1] + 0.14), (ROLL_HI[0] - 0.16, ROLL_HI[1] + 0.14)], y0, y1, PIRON)
            for c_ in (ROLL_LO, ROLL_HI):
                g.cyl((c_[0], yf - s_ * 0.1, c_[1]), (c_[0], yf + s_ * 0.16, c_[1]), 0.1, 0.1, BRASS, n=10)
                g.cyl((c_[0], yf + s_ * 0.16, c_[1]), (c_[0], yf + s_ * 0.2, c_[1]), 0.05, 0.05, PSTEEL, n=6)
            for c_ in (GA, GB, GC):                              # guide roller brackets rising off the top rail
                g.cyl((c_[0], yf, 2.84), (c_[0], yf, c_[1]), 0.05, 0.04, PIRON, n=5)
                g.cyl((c_[0], yf - 0.07, c_[1]), (c_[0], yf + 0.07, c_[1]), 0.07, 0.07, BRASS, n=8)
        # --- ink: a fountain trough, small rollers over each plate cylinder, brass hand wheels on the aisle side
        for cx_ in (C1P[0], C2P[0]):
            g.box(cx_ + 0.42, YB + 0.1, 2.45, cx_ + 0.78, YA - 0.1, 2.62, PIRON_LT)
            for dx, dz in ((0.36, 0.3), (0.12, 0.47), (-0.2, 0.44)):
                g.cyl((cx_ + dx, YB + 0.08, C1P[1] + dz), (cx_ + dx, YA - 0.08, C1P[1] + dz), 0.075, 0.075, '#0e0e10', n=8)
            g.cyl((cx_ + 0.6, YA + 0.06, 2.54), (cx_ + 0.6, YA + 0.3, 2.54), 0.02, 0.02, PSTEEL, n=5)
            g.lathe(cx_ + 0.6, 2.54, [(0.12, 0.0), (0.14, 0.02), (0.12, 0.04)], BRASS, n=10, axis='y', c2=YA + 0.28)
        # --- the folder at the +x end under the high roll: the former (a steel triangle the web folds over), the
        #     folding box, the delivery table with papers coming off in a stack
        g.poly([(1.45, -0.9, 1.9), (1.45, 0.9, 1.9), (1.45, 0.9, 1.86), (1.45, -0.9, 1.86)], [(2.45, -0.06, 1.2), (2.45, 0.06, 1.2), (2.45, 0.06, 1.16), (2.45, -0.06, 1.16)], PSTEEL)
        g.box(2.2, -0.55, 0.34, 3.0, 0.55, 1.22, PIRON)
        g.box(2.25, 0.55, 0.5, 2.95, 0.6, 1.1, PIRON_LT)
        g.box(2.35, 0.6, 0.62, 2.85, 0.615, 0.98, BRASS)        # a maker's plate (blank)
        g.cyl((2.6, -0.62, 1.0), (2.6, 0.7, 1.0), 0.05, 0.05, PSTEEL, n=6)
        g.lathe(2.6, 1.0, [(0.2, 0.0), (0.23, 0.025), (0.2, 0.05)], BRASS, n=12, axis='y', c2=0.68)
        g.box(2.3, 0.55, 0.62, 3.75, 1.9, 0.7, PIRON_LT)        # the delivery table, out on the aisle side
        for xx, yy in ((2.4, 1.8), (3.65, 1.8), (3.65, 0.65)):
            g.cyl((xx, yy, 0.0), (xx, yy, 0.62), 0.04, 0.04, PIRON, n=5)
        for k in range(9):                                       # the delivered papers, folded, stepping down the table
            g.box(2.5 + (k % 3) * 0.4, 0.75 + (k // 3) * 0.36, 0.7, 2.86 + (k % 3) * 0.4, 1.05 + (k // 3) * 0.36, 0.72 + 0.035 * (3 + (k * 5) % 6), PAPER if k % 2 else PAPER_SH)
        # --- brass: a rail along the top on the aisle side, oil cups, a lever
        g.cyl((-2.4, YA + 0.02, 3.02), (1.3, YA + 0.02, 3.02), 0.022, 0.022, BRASS, n=6)
        for xx in (-2.4, -1.0, 0.2, 1.3):
            g.cyl((xx, YA + 0.02, 2.84), (xx, YA + 0.02, 3.02), 0.018, 0.018, BRASS, n=5)
            g.ico((xx, YA + 0.02, 3.04), 0.035, BRASS)
        for xx, zz in ((-1.62, 1.72), (-0.38, 1.72), (0.23, 1.72), (1.47, 1.72), (-1.62, 0.7), (1.47, 0.7)):
            g.cyl((xx, YA + 0.06, zz), (xx, YA + 0.12, zz + 0.1), 0.03, 0.035, BRASS, n=6)
        g.cyl((-0.05, YA + 0.1, 0.5), (0.25, YA + 0.22, 1.5), 0.025, 0.02, PSTEEL, n=5)
        g.ico((0.25, YA + 0.22, 1.54), 0.05, BRASS)
        g.box(-2.3, YA + 0.07, 0.0, 2.0, YA + 0.75, 0.2, WOOD_DK)             # the pressman's step along the aisle side
        for ob in g.build(name):
            ob.parent = root
        # --- the turning parts (each its own object, turning about its own axis)
        for nm, c_, r_, sense, colr in (('imp1', C1I, RI, -1, PSTEEL), ('plate1', C1P, RP, 1, '#34353a'), ('imp2', C2I, RI, -1, PSTEEL), ('plate2', C2P, RP, 1, '#34353a')):
            mb = MB()
            mb.cyl((c_[0], YB + 0.08, c_[1]), (c_[0], YA - 0.08, c_[1]), r_, r_, colr, n=20)
            mb.obox((c_[0] + r_ - 0.01, 0.0, c_[1]), (0.04, 2.1, 0.07), '#0c0c0e')        # the plate clamp (so the turning reads)
            mb.obox((c_[0] - r_ + 0.01, 0.0, c_[1]), (0.04, 2.1, 0.05), '#6a6c72')
            for yy, s_ in ((YA, 1), (YB, -1)):                   # journals through the frames, a brass end cap with bolts
                mb.cyl((c_[0], yy - s_ * 0.08, c_[1]), (c_[0], yy + s_ * 0.13, c_[1]), r_ * 0.5, r_ * 0.5, PSTEEL, n=14)
                mb.cyl((c_[0], yy + s_ * 0.13, c_[1]), (c_[0], yy + s_ * 0.17, c_[1]), r_ * 0.36, r_ * 0.3, BRASS, n=12)
                for k in range(4):
                    a = 2 * math.pi * k / 4
                    mb.cyl((c_[0] + r_ * 0.2 * math.cos(a), yy + s_ * 0.17, c_[1] + r_ * 0.2 * math.sin(a)), (c_[0] + r_ * 0.2 * math.cos(a), yy + s_ * 0.19, c_[1] + r_ * 0.2 * math.sin(a)), 0.02, 0.02, PSTEEL, n=5)
            spinner(mb, f'{name}_{nm}', c_[0], c_[1], r_, sense, root)
        for nm, c_ in (('ga', GA), ('gb', GB), ('gc', GC)):
            mb = MB()
            mb.cyl((c_[0], YB + 0.08, c_[1]), (c_[0], YA - 0.08, c_[1]), RG, RG, PSTEEL, n=12)
            mb.obox((c_[0] + RG, 0.0, c_[1]), (0.012, 2.2, 0.03), '#1c1c1e')
            spinner(mb, f'{name}_{nm}', c_[0], c_[1], RG, 1, root)
        for nm, c_, r_, sense in (('roll_lo', ROLL_LO, R_LO, 1), ('roll_hi', ROLL_HI, R_HI, -1)):       # the paper rolls
            mb = MB()
            mb.cyl((c_[0], WY0, c_[1]), (c_[0], WY1, c_[1]), r_, r_, PAPER, n=24)
            for yy in (WY0 - 0.004, WY1 + 0.004):               # the end: rings of paper round a wooden core
                for k, rr_ in enumerate((r_ * 0.78, r_ * 0.56, r_ * 0.34)):
                    mb.lathe(c_[0], c_[1], [(rr_ - 0.012, -0.002), (rr_, -0.002), (rr_, 0.002), (rr_ - 0.012, 0.002)], PAPER_SH, n=24, axis='y', c2=yy, ring=True)
                mb.cyl((c_[0], yy - 0.01, c_[1]), (c_[0], yy + 0.01, c_[1]), 0.16, 0.16, WOOD, n=12)
                mb.obox((c_[0] + r_ * 0.55, yy, c_[1]), (r_ * 0.7, 0.01, 0.02), PAPER_SH)
            mb.cyl((c_[0], YB - 0.1, c_[1]), (c_[0], YA + 0.1, c_[1]), 0.06, 0.06, PSTEEL, n=8)
            spinner(mb, f'{name}_{nm}', c_[0], c_[1], r_, sense, root)
        # the big spoked flywheel and the drive pulley on the aisle side, a pinion gear above it (the plate's big wheel)
        FWC, FWR = (-0.05, 1.38), 0.95
        mb = MB()
        yy = YA + 0.42
        mb.lathe(FWC[0], FWC[1], [(FWR - 0.1, -0.07), (FWR, -0.07), (FWR, 0.07), (FWR - 0.1, 0.07)], PIRON, n=28, axis='y', c2=yy, ring=True)
        mb.lathe(FWC[0], FWC[1], [(FWR - 0.015, 0.07), (FWR, 0.075), (FWR - 0.09, 0.075), (FWR - 0.1, 0.07)], PIRON_LT, n=28, axis='y', c2=yy, ring=True)
        for k in range(6):
            a = 2 * math.pi * k / 6
            p0 = (FWC[0] + 0.13 * math.cos(a), yy, FWC[1] + 0.13 * math.sin(a))
            pm = (FWC[0] + 0.5 * math.cos(a + 0.22), yy, FWC[1] + 0.5 * math.sin(a + 0.22))
            p1 = (FWC[0] + (FWR - 0.08) * math.cos(a + 0.3), yy, FWC[1] + (FWR - 0.08) * math.sin(a + 0.3))
            mb.cyl(p0, pm, 0.07, 0.055, PIRON, n=6)
            mb.cyl(pm, p1, 0.055, 0.045, PIRON, n=6)
        mb.cyl((FWC[0], YA - 0.1, FWC[1]), (FWC[0], yy + 0.13, FWC[1]), 0.07, 0.07, PSTEEL, n=8)
        mb.cyl((FWC[0], yy - 0.1, FWC[1]), (FWC[0], yy + 0.11, FWC[1]), 0.17, 0.15, PIRON_LT, n=12)
        mb.cyl((FWC[0], yy + 0.11, FWC[1]), (FWC[0], yy + 0.15, FWC[1]), 0.09, 0.08, BRASS, n=10)
        spinner(mb, f'{name}_fly', FWC[0], FWC[1], FWR * 1.6, 1, root)
        mb = MB()                                                # the pinion: a toothed wheel
        GC_, GR = (0.86, 2.13), 0.36
        yy = YA + 0.3
        mb.cyl((GC_[0], yy - 0.05, GC_[1]), (GC_[0], yy + 0.05, GC_[1]), GR, GR, PIRON_LT, n=18)
        for k in range(18):
            a = 2 * math.pi * k / 18
            mb.obox((GC_[0] + (GR + 0.025) * math.cos(a), yy, GC_[1] + (GR + 0.025) * math.sin(a)), (0.07, 0.1, 0.05), PIRON_LT, ry=-a)
        mb.cyl((GC_[0], yy + 0.05, GC_[1]), (GC_[0], yy + 0.09, GC_[1]), 0.1, 0.09, BRASS, n=10)
        spinner(mb, f'{name}_gear', GC_[0], GC_[1], GR, -1, root)
        # --- the web. White from the low roll up the long rise to guide A and down into the first couple; printed from
        # there: up over guide B, down through the second couple, on to the former. A second white web comes off the
        # high roll over guide C and joins at the second couple.
        a_lo = 115
        p_lo = (ROLL_LO[0] + R_LO * math.cos(math.radians(a_lo)), ROLL_LO[1] + R_LO * math.sin(math.radians(a_lo)))
        w1 = [p_lo] + wrap(GA, RG + 0.005, 150, 20, 5) + [(C1I[0] - 0.35, NIP + 0.3), (C1I[0] - 0.12, NIP + 0.02), (C1I[0], NIP)]
        ob, u1 = ribbon(f'{name}_web1', w1, WY0, WY1, WEB_W)
        ob.parent = root
        w2 = [(C1I[0], NIP), (C1I[0] + 0.14, NIP + 0.02), (C1I[0] + 0.4, NIP + 0.3)] + wrap(GB, RG + 0.005, 160, 20, 5) + [(C2I[0] - 0.35, NIP + 0.3), (C2I[0] - 0.12, NIP + 0.02), (C2I[0], NIP),
              (C2I[0] + 0.25, NIP + 0.1), (1.45, 1.92)]
        ob, u2 = ribbon(f'{name}_web2', w2, WY0, WY1, WEB_P, u0=u1)
        ob.parent = root
        # the folded web running down the former into the folder (narrowing)
        me = bpy.data.meshes.new(f'{name}_former')
        me.from_pydata([(1.45, WY0, 1.925), (1.45, WY1, 1.925), (2.44, 0.07, 1.225), (2.44, -0.07, 1.225)], [], [(0, 1, 2, 3)])
        lay = me.uv_layers.new(name='uv')
        for li, uvv in zip(me.polygons[0].loop_indices, ((u2, 0), (u2, 1), (u2 + 1.2, 0.55), (u2 + 1.2, 0.45))):
            lay.data[li].uv = uvv
        me.materials.append(WEB_P)
        fo = bpy.data.objects.new(f'{name}_former', me)
        sc.collection.objects.link(fo)
        fo.parent = root
        a_hi = 200
        p_hi = (ROLL_HI[0] + R_HI * math.cos(math.radians(a_hi)), ROLL_HI[1] + R_HI * math.sin(math.radians(a_hi)))
        w3 = [(ROLL_HI[0] + R_HI * math.cos(math.radians(120)), ROLL_HI[1] + R_HI * math.sin(math.radians(120)))] + wrap(GC, RG + 0.005, 60, 200, 5) + [(C2P[0] + 0.3, C2P[1] + 0.62), (C2P[0] + RP + 0.03, C2P[1] + 0.1), (C2P[0] + RP + 0.02, NIP + 0.25)]
        ob, _ = ribbon(f'{name}_web3', w3, WY0, WY1, WEB_W)
        ob.parent = root
        return root, dict(fly=(px + FWC[0], py + YA + 0.42, FWC[1]), roll=(px + ROLL_LO[0], py + WY1, ROLL_LO[1]), imp=(px + C1I[0], py + YA, C1I[1]), top=3.6)

    PRESS_Y = -3.35
    PRESSES = [press(f'press{i}', px, PRESS_Y) for i, px in enumerate((-10.2, -0.6, 9.0))]
    for ob, r_, sense in SPIN:                                   # turn at the web's speed
        ob.rotation_mode = 'XYZ'
        ob.rotation_euler[1] = 0.0
        ob.keyframe_insert('rotation_euler', index=1, frame=0)
        ob.rotation_euler[1] = -sense * WEB_V / r_ * (N - 1) / FPS
        ob.keyframe_insert('rotation_euler', index=1, frame=N - 1)
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

    # ---- the line shaft under the ceiling behind the presses, with a pulley and a belt down to each
    g = MB()
    SHY, SHZ = PRESS_Y - 1.9, RH - 0.85
    g.cyl((RX0, SHY, SHZ), (RX1, SHY, SHZ), 0.055, 0.055, PSTEEL, n=8)
    for cx in COL_X:
        g.box(cx - 0.05, SHY - 0.05, SHZ + 0.05, cx + 0.05, SHY + 0.05, RH - 0.36, PIRON)
        g.box(cx - 0.12, SHY - 0.1, SHZ - 0.1, cx + 0.12, SHY + 0.1, SHZ + 0.1, PIRON_LT)
    for i, px in enumerate((-10.2, -0.6, 9.0)):
        g.cyl((px + 0.4, SHY, SHZ), (px + 0.72, SHY, SHZ), 0.42, 0.42, WOOD_DK, n=16)
        g.cyl((px + 0.4, PRESS_Y - 1.5, 1.0), (px + 0.72, PRESS_Y - 1.5, 1.0), 0.34, 0.34, PIRON_LT, n=14)
        g.cyl((px + 0.56, PRESS_Y - 1.5, 1.0), (px + 0.56, PRESS_Y - 1.2, 1.0), 0.06, 0.06, PSTEEL, n=6)
        for s_ in (-1, 1):                                       # the two runs of the leather belt
            g.poly([(px + 0.43, SHY + s_ * 0.42, SHZ), (px + 0.69, SHY + s_ * 0.42, SHZ), (px + 0.69, SHY + s_ * 0.42 + 0.012, SHZ), (px + 0.43, SHY + s_ * 0.42 + 0.012, SHZ)],
                   [(px + 0.43, PRESS_Y - 1.5 + s_ * 0.34, 1.0), (px + 0.69, PRESS_Y - 1.5 + s_ * 0.34, 1.0), (px + 0.69, PRESS_Y - 1.5 + s_ * 0.34 + 0.012, 1.0), (px + 0.43, PRESS_Y - 1.5 + s_ * 0.34 + 0.012, 1.0)], '#6a4a30')
    g.build('shaft')

    # ---- trolleys of printed sheets, spare rolls, ink barrels, a bench with tools
    def trolley(sheets=0.5, handle=True):
        mb = MB()
        mb.box(-0.95, -0.6, 0.3, 0.95, 0.6, 0.38, WOOD)
        for k in range(5):
            mb.box(-0.95 + k * 0.385, -0.6, 0.38, -0.95 + k * 0.385 + 0.36, 0.6, 0.4, WOOD_LT)
        for sx in (-0.75, 0.75):
            mb.box(sx - 0.05, -0.55, 0.2, sx + 0.05, 0.55, 0.3, WOOD_DK)
            for sy in (-0.5, 0.5):
                mb.cyl((sx, sy - 0.04, 0.13), (sx, sy + 0.04, 0.13), 0.13, 0.13, PIRON, n=10)
        if handle:
            for sy in (-0.5, 0.5):
                mb.cyl((0.93, sy, 0.38), (1.05, sy, 1.05), 0.025, 0.025, PIRON, n=5)
            mb.cyl((1.05, -0.5, 1.05), (1.05, 0.5, 1.05), 0.03, 0.03, WOOD_LT, n=6)
        if sheets:
            n_ = int(sheets / 0.045)
            for k in range(n_):
                j = 0.01 * ((k * 5) % 3 - 1)
                mb.box(-0.72 + j, -0.5 - j, 0.4 + k * 0.045, 0.72 + j, 0.5 - j, 0.4 + k * 0.045 + 0.042, PAPER if k % 3 else PAPER_SH)
            zt = 0.4 + n_ * 0.045
            mb.box(-0.62, -0.42, zt, 0.62, -0.3, zt + 0.003, '#4a4844')           # the top sheet: a heading bar and blocks of type (no lettering)
            for a, b in ((-0.62, -0.05), (0.03, 0.62)):
                mb.box(a, -0.24, zt, b, 0.42, zt + 0.003, '#b3b0a6')
        return mb
    assemble('trolley1', trolley(0.72), (-15.4, 2.1, 0.0), rz=math.radians(4))
    assemble('trolley2', trolley(0.45), (-7.4, 2.35, 0.0), rz=math.radians(-6))
    assemble('trolley3', trolley(0.27), (-9.5, 2.5, 0.0), rz=math.radians(2))
    assemble('trolley4', trolley(0.6), (4.5, 2.3, 0.0), rz=math.radians(3))
    assemble('trolley5', trolley(0.0), (12.5, 2.0, 0.0), rz=math.radians(170))
    assemble('trolley6', trolley(0.5), (15.5, -0.2, 0.0), rz=math.radians(85))
    g = MB()

    def barrel(x, y, col='#3b332d', r=0.36, h=1.0):
        g.lathe(x, y, [(r * 0.8, 0.0), (r, h * 0.35), (r, h * 0.65), (r * 0.8, h), (r * 0.74, h), (r * 0.74, h - 0.04), (0.02, h - 0.04)], col, n=12)
        for z in (h * 0.12, h * 0.36, h * 0.64, h * 0.88):
            rr_ = r * (0.86 if z < h * 0.2 or z > h * 0.8 else 1.0) + 0.008
            g.lathe(x, y, [(rr_, z - 0.025), (rr_, z + 0.025)], PIRON_LT, n=12)
    for x, y in ((-18.6, 2.9), (-17.7, 2.6), (-18.3, 1.9), (-12.0, 2.95), (-2.0, 2.9), (10.3, 2.9), (11.1, 2.7), (-19.0, -0.4), (5.3, -0.9)):
        barrel(x, y)
    barrel(-17.4, -1.2, col='#4a3a2c', r=0.4, h=1.05)
    g.ico((-18.3, 1.9, 0.99), 0.22, '#0c0c0e', sq=(1.0, 1.0, 0.05))               # ink standing in an open barrel, a ladle
    g.cyl((-18.2, 1.9, 1.0), (-17.95, 2.1, 1.35), 0.015, 0.015, PSTEEL, n=4)
    for x, y, rz_ in ((14.0, 5.6, 0.0), (15.6, 5.75, 0.0), (14.8, 5.7, 0.0), (-9.5, 6.2, 0.0), (18.2, -1.9, 1.57)):        # spare rolls of newsprint lying in the bay
        g.cyl((x - (0.0 if rz_ else 1.0), y - (1.0 if rz_ else 0.0), 0.62), (x + (0.0 if rz_ else 1.0), y + (1.0 if rz_ else 0.0), 0.62), 0.62, 0.62, PAPER, n=20)
        for s_ in (-1, 1):
            c_ = (x + (0.0 if rz_ else s_ * 1.0), y + (s_ * 1.0 if rz_ else 0.0), 0.62)
            d_ = (0.0 if rz_ else s_ * 0.012, s_ * 0.012 if rz_ else 0.0, 0.0)
            g.cyl(c_, (c_[0] + d_[0], c_[1] + d_[1], c_[2]), 0.15, 0.15, WOOD, n=10)
    g.cyl((13.8, 5.68, 1.7), (15.8, 5.68, 1.7), 0.62, 0.62, PAPER_SH, n=20)                                                 # one stacked on two
    # the bench against the south wall between the windows: tools, an oil can, a stack of plates
    g.box(-3.2, RY0 + 0.05, 0.86, 0.4, RY0 + 0.8, 0.92, WOOD)
    for x in (-3.1, 0.3):
        g.box(x - 0.05, RY0 + 0.1, 0.0, x + 0.05, RY0 + 0.75, 0.86, WOOD_DK)
    g.lathe(-2.6, RY0 + 0.45, [(0.07, 0.92), (0.07, 1.04), (0.02, 1.1), (0.012, 1.24)], BRASS, n=8)
    g.obox((-1.9, RY0 + 0.4, 0.94), (0.45, 0.05, 0.02), PSTEEL, rz=0.5)
    g.obox((-1.3, RY0 + 0.5, 0.94), (0.3, 0.04, 0.02), PSTEEL, rz=-0.3)
    for k in range(4):
        g.box(-0.7, RY0 + 0.2, 0.92 + k * 0.03, -0.1, RY0 + 0.65, 0.945 + k * 0.03, '#6a6c72')
    # a board on the south wall with pinned sheets (bars, no lettering), a wall clock
    FS_ = Fac(g, RX0, RY0, 1, 0)
    FS_.n = (0, 1)                                               # this wall faces +y, into the room
    signboard(FS_, 22.0, 25.0, 1.5, 2.9, 0.0, '#3a2e26', PAPER, rows=3)
    FS_.disc(27.5, 2.5, 0.3, 0.0, 0.08, WOOD_DK, n=14)
    FS_.disc(27.5, 2.5, 0.25, 0.08, 0.1, '#e8dfc8', n=14)
    FS_.poly([(27.49, 2.5), (27.51, 2.5), (27.51, 2.7), (27.49, 2.7)], 0.1, 0.11, '#1c1a19')
    FS_.poly([(27.5, 2.49), (27.5, 2.51), (27.36, 2.57), (27.36, 2.55)], 0.1, 0.11, '#1c1a19')
    g.build('pressdress')

    # ---- the pressmen
    SHEET_X, SHEET_Y = -3.2, 0.2
    # facing -x, holding a sheet up to the lamp. With CARDS=1 a pose card of the pressman's pa1 (the hook would stand the
    # pressman_sheet costume in the same cell); Flow lettered "NO ... NO" in the sheet's heading, so two paper-coloured
    # patches cover the words (no lettering on anything)
    pm_ = pose_or_figure('pm_sheet', 'pressman_sheet', 'c_pressman', 'pa1', (SHEET_X, SHEET_Y, 0.0), 90, pose={'LeftArm': (-10, 0, 30), 'RightArm': (-10, 0, -30)})
    if CARDS_ON:
        PC['patch'](pm_, 178, 113, 221, 144, '#ece3cb')
        PC['patch'](pm_, 299, 116, 341, 149, '#ece3cb')
    # at the second press while it runs: one pulling the lever overhead (pa3, his back to us, facing the press), one
    # lifting a tied bundle off the floor by the delivery (pa2)
    PM_LEVER = pose_or_figure('pm_lever', 'pressman', 'c_pressman', 'pa3', (-1.3, -1.55, 0.0), 200)

    def press_pre(cn):                                           # the lever man stands across the roller close-up: out of it
        for ob in [PM_LEVER] + list(PM_LEVER.children):
            ob.hide_render = cn == 'roller'
    for cn_ in PRESS_CAMS:
        CAM_PRE[cn_] = press_pre
    pose_or_figure('pm_lift', 'pressman', 'c_pressman', 'pa2', (1.15, -1.35, 0.0), 120)
    figure('pm_oiler', 'pressman', (-8.9, -1.7, 0.2), 200)                                                                   # on the first press's step, at the cylinders
    figure('pm_roll', 'pressman', (4.4, -0.5, 0.0), 215)                                                                     # by the second press's delivery
    # the sheet he holds: a printed page set just on the camera side of his card, up and to his left
    me = bpy.data.meshes.new('held_sheet')
    hw, hh = 0.31, 0.43
    me.from_pydata([(0, -hw, -hh), (0, hw, -hh), (0, hw, hh), (0, -hw, hh)], [], [(0, 1, 2, 3)])
    lay = me.uv_layers.new(name='uv')
    for li, uvv in zip(me.polygons[0].loop_indices, ((0.02, 0.26), (0.02, 0.49), (0.6, 0.49), (0.6, 0.26))):
        lay.data[li].uv = uvv
    HS = bpy.data.materials.get('web_printed').copy()
    HS.node_tree.animation_data_clear()
    HS.node_tree.nodes['scroll'].outputs[0].default_value = 0.0
    me.materials.append(HS)
    hs = bpy.data.objects.new('held_sheet', me)
    sc.collection.objects.link(hs)
    hs.location = (SHEET_X - 0.1, SHEET_Y + 0.42, 1.52)
    hs.rotation_euler = (0.0, math.radians(-8), math.radians(-14))
    hs.hide_render = CARDS_ON                                    # with cards the sheet is drawn on his placeholder

    # ================================================================ light: warm gas lamps, deep shadow, a cold stair
    so.data.energy = 0.0
    w = sc.world.node_tree
    rmp = [n for n in w.nodes if n.type == 'VALTORGB'][0]
    for e_ in rmp.color_ramp.elements:
        e_.color = lin('#0b0806')
    LK = {'__name__': 'look'}
    exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LK)
    LK['finish'](sc, fill_strength=0.16, shadow_fill='#6a4f3c', haze=(5.0, 46.0, 0.55), rules=RULES)
    [n for n in sc.node_tree.nodes if n.type == 'MIX_RGB'][0].inputs[2].default_value = lin('#3a2416')
    for hx, mt, ro in ((BRASS, 0.85, 0.3), (PSTEEL, 0.8, 0.35), (PIRON, 0.4, 0.42), (PIRON_LT, 0.4, 0.45)):
        b_ = mat(hx).node_tree.nodes['Principled BSDF']
        b_.inputs['Metallic'].default_value, b_.inputs['Roughness'].default_value = mt, ro
        b_.inputs['Specular IOR Level'].default_value = 0.6
    sc.eevee.use_soft_shadows = True
    sc.eevee.shadow_cube_size = '1024'
    sc.eevee.use_ssr = True
    sc.eevee.use_bloom, sc.eevee.bloom_threshold, sc.eevee.bloom_intensity, sc.eevee.bloom_radius = True, 0.9, 0.09, 6.0
    sc.eevee.gtao_distance = 0.8
    for i, L in enumerate(LAMPL):                                # the gas flames breathe a little, on twos
        for f in RENDER_F:
            L.energy = 420 * (1 + 0.05 * math.sin(TQ[f % N] * 7.0 + i * 1.7) + 0.03 * math.sin(TQ[f % N] * 13.0 + i))
            L.keyframe_insert('energy', frame=f)
        if L.animation_data:
            for fc in L.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'

    # ---- life (motion clips, SEC set): the presses already run; men about them, steam off the drying web, a lamp swinging
    if MOT_SEC:
        LF = {'__name__': 'life'}
        exec(compile(open(os.path.join(HERE, 'life.py'), encoding='utf-8').read(), os.path.join(HERE, 'life.py'), 'exec'), LF)
        LF['setup'](sc, FPS, N, empty, ico, cyl, mesh_from)
        CP = {'__name__': 'card_poses'}
        exec(compile(open(os.path.join(HERE, 'card_poses.py'), encoding='utf-8').read(), os.path.join(HERE, 'card_poses.py'), 'exec'), CP)
        rl = random.Random(57)
        for nm in ('pm_oiler', 'pm_roll'):
            CP['POSE'][nm] = dict(breath=(0.008, rl.uniform(3.4, 4.6), rl.uniform(0, 6)))
        # a pressman walks away down the aisle, another comes up it from the far end (one drawing each: a glide and a bob)
        # (both walk AWAY down the aisle, the back walk; the pressmen have no walk kit, so a clerk from upstairs with copy
        # and a paper handler in his coat do the walking; the pressmen work in place)
        CX_ = {'__name__': 'card_extras'}
        exec(compile(open(os.path.join(HERE, 'card_extras.py'), encoding='utf-8').read(), os.path.join(HERE, 'card_extras.py'), 'exec'), CX_)
        CX_['install']()
        for k_, (nm, cos_, (x0, y0), hd_, sp, t0) in enumerate((('pm_walk0', 'nyc_clerk', (-15.5, 0.9), 270, 1.1, 0.0), ('pm_walk1', 'teamster', (-13.0, 1.7), 270, 1.0, 1.2))):
            r_, a_ = figure(nm, cos_, (x0, y0, 0.0), hd_)
            r_['walk_phase'] = k_ * 2
            a = math.radians(hd_)
            LF['trot'](r_, ((x0, y0), (x0 - math.sin(a) * 40, y0 + math.cos(a) * 40)), t0, sp, hop=0.0, rate=1.8, face=False)
        STM = FX['soft_mat']('press_steam', '#efe4d2', '#6a5a4c', lo=0.1, hi=1.2, feather=0.55, alpha=0.35, shadows=False)
        for k, (name_, pr) in enumerate(PRESSES):
            px_, py_ = pr.get('fly', (0, PRESS_Y, 0))[0], PRESS_Y
            pl = FX['Plume'](f'pstm{k}', (px_ + 1.5, py_, 2.6), STM, n=8, r0=0.25, r1=1.4, rise=1.6, drift=(1.0, 0.8, 0.0), life=4.5, seed=70 + k)
            pl.key(LF['S']['kf'], [20.0 + LF['S']['tq'][f] for f in LF['S']['kf']])
        # every card lives (Ellis, Nov 28): whoever has nothing else breathes and sways; the pose cards breathe
        for ob in list(PEOPLE):
            if ob.name not in CP['POSE'] or 'breath' not in CP['POSE'][ob.name]:
                CP['POSE'].setdefault(ob.name, {})['breath'] = (rl.uniform(0.012, 0.02), rl.uniform(3.4, 5.2), rl.uniform(0, 6.28))
        for pc_ in PC.get('POSE_CARDS', []):
            sz0, ph_, per_ = pc_.scale.z, rl.uniform(0, 6.28), rl.uniform(3.2, 4.6)
            for f in LF['S']['kf']:
                pc_.scale.z = sz0 * (1.0 + 0.015 * math.sin(2 * math.pi * LF['S']['tq'][f] / per_ + ph_))
                pc_.keyframe_insert('scale', index=2, frame=f)
            LF['const'](pc_)
        CP['install']()
        print('PARKROW life pass (press)', flush=True)

    P1, P2 = PRESSES[0][1], PRESSES[1][1]
    CAMS = {
        # eye level down the row from the west end: the presses on the right, the aisle, the arches on the left (the plate's view)
        'row': dict(keys=[(0, 26, (-18.6, 0.75, 1.6), (6.0, -1.9, 1.75), 0.03)], focus=(-9.0, -2.0, 1.6), fstop=4.0),
        # close on the flywheel and a cylinder end, the web rising behind: a round shape large in frame
        'roller': dict(keys=[(0, 40, (P2['fly'][0] - 0.7, P2['fly'][1] + 2.9, 1.5), (P2['fly'][0] + 0.02, P2['fly'][1], P2['fly'][2] + 0.03), 0.0)], focus=P2['fly'], fstop=2.8),
        # the pressman holding a sheet up to the lamp, the presses behind him
        'sheet': dict(keys=[(0, 45, (SHEET_X - 4.6, SHEET_Y + 0.9, 1.35), (SHEET_X + 0.25, SHEET_Y - 0.3, 0.98), 0.0)], focus=(SHEET_X, SHEET_Y, 1.4), fstop=2.8),
        # 5 s: the second press running, a slow truck along the aisle
        'running': dict(keys=[(0, 30, (-2.4, 2.9, 1.55), (0.5, PRESS_Y, 1.75), 0.02), (149, 30, (-1.5, 2.9, 1.55), (0.7, PRESS_Y, 1.75), 0.02)],
                        focus=(-0.6, PRESS_Y + 1.3, 1.6), fstop=4.0, anim=True),
    }

# ================================================================ render
cam.data.clip_start, cam.data.clip_end = 0.1, 6000
cam.data.dof.use_dof = True
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)


def set_cam(cn):
    cd = CAMS[cn]
    for ob in (cam, tgt, cam.data):
        ob.animation_data_clear()
    for f, lens, pos, look, sh in cd['keys']:
        cam.location = pos
        tgt.location = look
        cam.data.lens, cam.data.shift_y = lens, sh
        if len(cd['keys']) > 1:
            cam.keyframe_insert('location', frame=f)
            tgt.keyframe_insert('location', frame=f)
            cam.data.keyframe_insert('lens', frame=f)
            cam.data.keyframe_insert('shift_y', frame=f)
    if len(cd['keys']) > 1:
        for ob in (cam, tgt, cam.data):
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:                    # eased in and out; a truck beside a walker keeps an even pace
                    kp.interpolation = 'LINEAR' if cd.get('linear') else 'BEZIER'
                    kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
    c0 = Vector(cd['keys'][0][2])
    cam.data.dof.focus_distance = (Vector(cd['focus']) - c0).length
    cam.data.dof.aperture_fstop = cd['fstop']
    if cd.get('focus_end'):                                      # a pull-back keeps its subject sharp: focus keyed per key
        for f, lens, pos, look, sh in cd['keys']:
            cam.data.dof.focus_distance = (Vector(cd['focus_end']) - Vector(pos)).length
            cam.data.dof.keyframe_insert('focus_distance', frame=f)


# ---- the motion clips (SEC set): every camera moves. Stills get a slow push or drift to a second key (eased); the
# authored moves are re-timed onto the clip's frames
MOTION = {  # camera: (position offset, look-at offset, lens factor) at the end of the clip
    'dome': ((3.0, 4.0, 1.2), (0.0, 0.0, 1.5), 1.07),
    'wide': ((-2.0, 1.5, 0.0), (0.0, 0.0, 0.0), 1.03),
    'bulletin': ((-0.5, 1.6, 0.0), (-0.3, 0.0, 0.0), 1.0),
    'cable': ((0.0, 1.2, -0.3), (0.0, 0.0, 0.0), 1.05),
    'bundles': ((-0.8, 0.0, 0.0), (-0.8, 0.0, 0.0), 1.0),
    'rally': ((-0.8, 0.9, 0.5), (-0.4, 0.0, 0.2), 1.04),
    'row': ((1.9, -0.1, 0.0), (0.0, 0.0, 0.0), 1.0),
    'roller': ((0.15, 0.3, 0.0), (0.0, 0.0, 0.0), 0.96),
    'sheet': ((0.6, -0.2, 0.0), (0.0, 0.0, 0.0), 1.04),
}
if MOT_SEC:
    for cn in CAMN:
        cd = CAMS[cn]
        ks = cd['keys']
        if len(ks) == 1 and cn in MOTION:
            f0, lens, pos, look, sh = ks[0]
            dp, dl, zf = MOTION[cn]
            cd['keys'] = [(0, lens, pos, look, sh), (N - 1, lens * zf, tuple(Vector(pos) + Vector(dp)), tuple(Vector(look) + Vector(dl)), sh)]
        elif cn == 'frontpage':                               # hold on the page 2 s, pull back over 6, settle
            k0, k1, k2, k3 = ks
            cd['keys'] = [(0,) + k0[1:], (int(2.0 * FPS),) + k1[1:], (N - 1 - int(1.0 * FPS),) + k2[1:], (N - 1,) + k3[1:]]
        elif cn == 'run':                                     # a longer truck: the camera keeps nearer the boy's pace
            k0, k1 = ks
            kr = 1.0 - (0.58 * 5.0) / MOT_SEC
            x0 = k0[2][0]
            cd['keys'] = [k0, (N - 1, k1[1], (x0 + kr * V_HERO * MOT_SEC, k1[2][1], k1[2][2]), (x0 + kr * V_HERO * MOT_SEC, k1[3][1], k1[3][2]), k1[4])]
        else:                                                 # re-time an authored move onto the clip
            last = max(k[0] for k in ks)
            cd['keys'] = [(int(round(k[0] * (N - 1) / last)),) + tuple(k[1:]) for k in ks]

for cn in CAMN:
    if cn in CAM_PRE:
        CAM_PRE[cn](cn)
    set_cam(cn)
    for f in cam_frames(cn):
        path = os.path.join(OUT, cn, f'{f:04d}.png') if ANIM else os.path.join(OUT, f'parkrow_{cn}.png')
        if ANIM:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            if os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
                continue
        sc.frame_set(f)
        PC['aim'](cam.matrix_world.translation)
        sc.render.filepath = path
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print('FRAME', cn, f, round(time.time() - t, 2), 's', flush=True)
