# #16, the end of ch 11: "Within three years, families there were being ordered out of the countryside and into guarded
# camps. This time, the soldiers at the gate were American." The countryside set's guarded town (countryside.py, AREA
# town), unchanged, run from here with two swaps: the flag on the tower is the American flag of 1901 (45 stars,
# ep1/blender/assets/us_flag_45.png) and the sentry at the rail is the American infantry card (c_us_inf) instead of the
# Spanish one. Two shots: 'high' (plate S4's view) with a slow push, then 'tower', the flag and the sentry, cut on
# "American". countryside.py is read and run in this process, its own render loop left off; it is not edited.
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep2/blender/map_ep2_town.py -- <out_dir> [scale%]
#   (CARDS=1)   frames: <out_dir>/NNNN.png, frame 0 = ch 11 time T0 in shot.json
import bpy, json, math, os, sys, time
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = 'C:/15minhistorystyle/projects/American_Imperialism'
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(MAIN, 'ep2', 'build', 'ex_philippines', 'town'))
SCALE = int(argv[1]) if len(argv) > 1 else 50

ws = json.load(open(os.path.join(MAIN, 'ep2', 'public', 'audio', 'ch11_back_to_the_question.words.json'), encoding='utf-8'))['words']


def wt(phrase, end=False):
    nm = lambda w: ''.join(ch for ch in w.lower() if ch.isalnum())
    p = [nm(x) for x in phrase.split()]
    for i in range(len(ws) - len(p) + 1):
        if [nm(w['w']) for w in ws[i:i + len(p)]] == p:
            return ws[i + len(p) - 1]['e'] if end else ws[i]['s']
    raise KeyError(phrase)


T0 = wt('Within three years') - 0.05
T_CUT = wt('This time') - 0.25                        # to the tower
END = wt('were American', end=True) + 0.45
FPS = 30
N = int(round((END - T0) * FPS))
NA = int(round((T_CUT - T0) * FPS))

# ---- run the countryside set (town, the 8 s push as its move so the palms and smoke are keyed) without its render loop
os.environ['AREA'], os.environ['CAM'] = 'town', 'push'
src_path = os.path.join(HERE, 'countryside.py')
src = open(src_path, encoding='utf-8').read()
cut = src.index("W_, H_ = (int(v) for v in os.environ.get('PX'")
src = src[:cut]
src = src.replace("MOVES = {'walk': 8.0, 'push': 8.0,", "MOVES = {'walk': 8.0, 'push': %.3f," % (N / FPS + 0.2))
src = src.replace("put('sentry', 'spanish', TX + 0.35,", "put('sentry', 'us_infantry98', TX + 0.35,")
src = src.replace("PH = {'farm_w': 1.92,", "PH = {'us_infantry98': 1.82, 'farm_w': 1.92,")
src = src.replace("C['marti_back'] = dict(", "C['us_infantry98'] = dict(C['spanish'], coat='#4d5f80', legs='#8f7f5c')\nC['marti_back'] = dict(")
sys.argv = [sys.argv[0], '--', OUT, str(SCALE)]
G = {'__file__': src_path, '__name__': '__main__'}
exec(compile(src, src_path, 'exec'), G)
sc = bpy.context.scene

# ---- the American flag of 1901 on the tower's pole (same cloth, same wave)
FLAG = G['FLAG']
me = FLAG.data
xs = [v.co.x for v in me.vertices]
zs = [v.co.z for v in me.vertices]
x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
uv = me.uv_layers.new(name='UVMap')
for lp in me.loops:
    co = me.vertices[lp.vertex_index].co
    uv.data[lp.index].uv = ((co.x - x0) / (x1 - x0), (co.z - z0) / (z1 - z0))
fm = bpy.data.materials.new('us_flag_1901')
fm.use_nodes = True
nt = fm.node_tree
bs = nt.nodes['Principled BSDF']
tx = nt.nodes.new('ShaderNodeTexImage')
tx.image = bpy.data.images.load(os.path.join(HERE, '..', '..', 'ep1', 'blender', 'assets', 'us_flag_45.png'))
nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value = 0.85
me.materials.clear()
me.materials.append(fm)
for p in me.polygons:
    p.material_index = 0
# the Spanish cloth is 1.4 x 0.9 m; the American flag is 10:19, 1.4 x 0.737 m: shorter, still hung from the pole top
FLAG.scale = (1.0, 1.0, 0.737 / 0.9)
FLAG.location.z += 0.9 - 0.737

# ---- the cameras: 'high' pushing in slowly, then 'tower'
cam, tgt = sc.camera, bpy.data.objects['target']
for ob in (cam, tgt):
    ob.animation_data_clear()
ee = sc.eevee
TOWER = Vector((G['TX'], G['TY'], G['TP'] + 2.0))
SHOTS = {
    'high': (((30.0, -9.0, 10.5), (-6.0, 22.0, 3.0)), ((25.0, -6.5, 9.6), (-7.5, 21.0, 3.4)), 26, (4.0, 10.0, 0.0), 8.0),
    'tower': (((-6.6, -9.6, 1.5), (-11.3, 3.0, 6.9)), ((-7.1, -8.7, 1.55), (-11.3, 3.0, 7.1)), 30, (-11.6, 3.2, 6.5), 5.6),   # the platform, the sentry and the flag
}


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def set_cam(f):
    if f < NA:
        (p0, l0), (p1, l1), lens, foc, fst = SHOTS['high']
        u = f / max(1, NA - 1)
    else:
        (p0, l0), (p1, l1), lens, foc, fst = SHOTS['tower']
        u = (f - NA) / max(1, N - NA - 1)
    e = 0.15 * u + 0.85 * ease(u)                      # a slow push that never quite stops
    p = Vector(p0).lerp(Vector(p1), e)
    cam.location = p
    tgt.location = Vector(l0).lerp(Vector(l1), e)
    cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(foc) - p).length
    cam.data.dof.aperture_fstop = fst


W_, H_ = 1920, 1080
sc.render.resolution_x, sc.render.resolution_y = W_, H_
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
json.dump(dict(n=N, na=NA, fps=FPS, t0=T0, t_cut=T_CUT, end=END), open(os.path.join(OUT, 'shot.json'), 'w'))
spec = os.environ.get('FRAMES', '')
FR = [int(v) for v in spec.split(',')] if spec else list(range(N))
for f in FR:
    path = os.path.join(OUT, f'{f:04d}.png')
    if os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(min(f, sc.frame_end))
    set_cam(f)
    sc.render.filepath = path
    t_ = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME town', f, round(time.time() - t_, 1), 's', flush=True)
