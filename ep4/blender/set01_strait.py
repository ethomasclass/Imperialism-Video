# Ep 4 SET 1 module: the Strait of Magellan (terrain, designed sky, sea, weather, soft cards, birds). exec'd into a
# scene's globals AFTER set11_kit.py and after the camera exists (expects sc, FPS, N, cam, link, srgb, bake, bake_vec,
# _n, _mix, _ramp, emat). SET 6b's last shot calls the same functions:
#     ST = strait(SNOW='summer')            # terrain only (the walls, islets, glacier)
#     storm_sky(...) / summer use: storm_sky(calm=True)
#     SEA = Sea(centre=(x, y), state='calm')
# Geography (hand-sculpted from the feature lists below, never elevation data): the channel runs west-east along
# y = chan_cy(x), 1.5-2.4 km wide, with one dog-leg bend to the north-east at x +2500. North wall 300-900 m with three
# side valleys (a glacier tongue in the first, x -1900); south wall lower and broken, with islets at x -600..+300.
# Metres, +x east, +y north, mean sea level z 0.
import numpy as np

NOVOL = bool(os.environ.get('NOVOL'))
FRAME_FNS = globals().get('FRAME_FNS', [])            # callables fn(f) run before every rendered frame (mesh deforms)


# ------------------------------------------------------------------ small numpy helpers
def _hash(i, j, seed):
    return np.modf(np.abs(np.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453))[0]


def vnoise(x, y, seed=0.0):
    """smooth value noise 0..1 (numpy arrays)"""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    i, j = np.floor(x), np.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a, b = _hash(i, j, seed), _hash(i + 1, j, seed)
    c, d = _hash(i, j + 1, seed), _hash(i + 1, j + 1, seed)
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v


def _g(x, c, w):
    return np.exp(-((x - c) / w) ** 2)


def _ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the channel (hand-placed)
def chan_cy(x):
    """the channel's centreline: straight to x 2000, then the dog-leg to the north-east"""
    x = np.asarray(x, dtype=float)
    return 0.62 * (np.logaddexp(0.0, (x - 2500.0) / 260.0) * 260.0)


def chan_hw(x):
    """half width: 760-1150 m (narrowest where the ship is)"""
    x = np.asarray(x, dtype=float)
    return 800.0 + 160.0 * np.sin(x / 1150.0 + 2.2) + 190.0 * _g(x, -3200.0, 1200.0) + 140.0 * _g(x, 4200.0, 1400.0) - 60.0 * _g(x, 300.0, 700.0)


# (x, half width, depth 0..1): side valleys
VALLEYS_N = [(-1900, 270, 0.93), (1150, 220, 0.86), (3350, 300, 0.9)]
VALLEYS_S = [(-2300, 240, 0.9), (350, 420, 0.82), (2500, 260, 0.85)]
# (x, width, +1 a buttress pushed toward the water / -1 a gully cut back): three scales, placed by hand
BUTT_N = [(-4900, 160, 1), (-4550, 90, -1), (-4250, 120, 1), (-3950, 70, -0.8), (-3700, 110, 0.9), (-3420, 60, -1),
          (-3180, 130, 1), (-2880, 70, -0.9), (-2640, 100, 1), (-2380, 60, -0.7), (-1480, 90, 1), (-1260, 55, -1),
          (-1060, 110, 0.8), (-830, 50, -0.9), (-640, 120, 1), (-400, 60, -1), (-210, 90, 0.7), (-30, 45, -0.8),
          (160, 110, 1), (390, 60, -1), (560, 80, 0.9), (740, 40, -0.7), (1560, 100, 1), (1760, 55, -1), (1960, 120, 0.9),
          (2230, 70, -0.8), (2480, 130, 1), (2800, 80, -1), (3850, 140, 1), (4150, 80, -0.9), (4450, 150, 1), (4800, 90, -1),
          (5200, 170, 0.9), (5700, 100, -0.8)]
BUTT_S = [(-4700, 200, 0.8), (-4300, 110, -1), (-3900, 160, 1), (-3500, 90, -0.8), (-3150, 140, 0.9), (-2800, 80, -1),
          (-1850, 120, 1), (-1550, 70, -0.9), (-1250, 130, 0.8), (-950, 60, -1), (-700, 100, 0.9), (-380, 70, -0.6),
          (880, 110, 1), (1120, 60, -1), (1380, 120, 0.8), (1700, 80, -0.9), (2050, 140, 1), (2950, 90, -1), (3300, 150, 0.9),
          (3700, 80, -0.8), (4100, 160, 1), (4600, 100, -1), (5100, 170, 0.8)]
# islets and skerries off the south shore (x, y, radius, height)
ISLETS = [(-620, -430, 95, 34), (-470, -520, 60, 22), (-300, -360, 40, 9), (-180, -470, 120, 46), (-20, -390, 35, 7),
          (90, -540, 80, 28), (240, -450, 50, 13), (300, -330, 22, 5), (-520, -300, 18, 4), (-90, -300, 15, 3.5)]


# ---- r4 (Dec 12): the shore from above was a row of even scallops. COAST_R4 (set by set01_magellan.py for s01_04 only;
# the Fleet's calm strait and s01_01 / s01_03 keep the r3 shore) re-spaces the headlands by hand: uneven gaps, three
# widths, straight stretches, and broad capes and bays (COAST_*: x, width, metres pushed into the water) under them.
COAST_R4 = globals().get('COAST_R4', False)
RIBS2 = globals().get('RIBS2', False)                    # a second, smaller rib scale on the near walls (s01_01)
COAST_N = [(-3650, 520, 130), (-2750, 380, -90), (-1020, 430, 150), (-330, 260, -70), (260, 300, 120), (1050, 420, -60),
           (1900, 520, 170), (2800, 330, -90), (4300, 700, 110)]
COAST_S = [(-3900, 480, -100), (-2950, 420, 140), (-1500, 560, -120), (-520, 300, 60), (350, 380, -80), (1380, 460, 160),
           (2150, 300, -100), (3350, 600, 130)]
if COAST_R4:
    BUTT_N = [(-4900, 160, 1), (-4550, 90, -1), (-4180, 140, 0.9), (-3640, 220, 0.7), (-3300, 60, -1), (-3120, 90, 1),
              (-2700, 240, 0.55), (-2400, 70, -0.8), (-1500, 70, 1), (-1330, 50, -0.9), (-1010, 260, 0.8), (-610, 60, -0.6),
              (-480, 80, 1), (-170, 150, -0.9), (110, 60, 0.6), (330, 190, 1), (660, 90, -1), (800, 45, 0.8),
              (1520, 110, 0.6), (1850, 300, 0.9), (2330, 70, -1), (2470, 60, 1), (2760, 150, -0.6), (3800, 90, 1),
              (4050, 60, -0.9), (4400, 280, 0.8), (4850, 90, -1), (5200, 170, 0.9), (5700, 100, -0.8)]
    BUTT_S = [(-4700, 200, 0.8), (-4300, 110, -1), (-3850, 260, 1), (-3400, 70, -0.8), (-3210, 60, 0.9), (-2850, 130, -1),
              (-1850, 90, 1), (-1640, 50, -0.9), (-1330, 210, 0.7), (-900, 80, -1), (-760, 50, 0.9), (-420, 160, -0.5),
              (820, 70, 1), (1010, 60, -1), (1420, 250, 0.8), (1780, 60, -0.9), (1960, 90, 1), (2950, 90, -1),
              (3350, 220, 0.9), (3700, 80, -0.8), (4020, 70, 1), (4600, 180, -0.7), (5100, 170, 0.8)]


def _hw(x, north=True):
    """the half width to one shore's base line: chan_hw less that side's capes (r4)"""
    x = np.asarray(x, dtype=float)
    h = chan_hw(x)
    if COAST_R4:
        for c, w, m in (COAST_N if north else COAST_S):
            h = h - m * _g(x, c, w)
    return h


def _feat(x, lst):
    out = np.zeros_like(x)
    for c, w, s in lst:
        out += s * _g(x, c, w)
    return np.clip(out, -1.0, 1.0)


# ---- r3: the walls are sculpted from hand-placed ridge lines (never elevation data, never free noise).
# Wall space: x along the channel, d metres inland from the base shore line, h metres. A front range stands 400-700 m
# back from the water, a higher back range 1.7-3.1 km back, saddle ridges link them; every +1 entry of BUTT_* is a
# buttress spur running from the front crest down to a toe in the water, and ribs branch from all of them.
CREST_N = [[(-5200, 700, 520), (-4600, 620, 660), (-4000, 560, 470), (-3400, 520, 580), (-2950, 480, 700), (-2600, 430, 830), (-2330, 380, 560)],
           [(-1500, 420, 520), (-1250, 460, 690), (-950, 520, 560), (-600, 500, 870), (-250, 560, 600), (150, 520, 600), (500, 480, 720),
            (700, 450, 790), (900, 400, 520)],
           [(1450, 450, 560), (1750, 520, 910), (2100, 560, 640), (2500, 600, 650), (2900, 560, 520), (3100, 500, 430)],
           [(3650, 520, 560), (4200, 620, 890), (4900, 700, 640), (5600, 760, 690), (6400, 800, 560)]]
BACK_N = [[(-5200, 2300, 900), (-4300, 2100, 1150), (-3300, 2400, 980), (-2500, 2700, 1350), (-1900, 3100, 1120), (-1100, 2500, 1260),
           (-300, 2200, 1050), (600, 2600, 1400), (1500, 2300, 1100), (2400, 2600, 1300), (3400, 2900, 1000), (4400, 2500, 1250),
           (5400, 2700, 1050), (6400, 2600, 1150)]]
LINK_N = [[(-4600, 620, 650), (-4450, 1350, 560), (-4300, 2100, 1140)], [(-2600, 430, 820), (-2720, 1500, 640), (-2500, 2700, 1340)],
          [(-600, 500, 860), (-800, 1400, 620), (-1100, 2500, 1250)], [(700, 450, 780), (640, 1500, 700), (600, 2600, 1390)],
          [(1750, 520, 900), (1650, 1400, 660), (1500, 2300, 1090)], [(4200, 620, 880), (4320, 1500, 700), (4400, 2500, 1240)]]
CREST_S = [[(-5200, 500, 300), (-4300, 460, 390), (-3600, 420, 280), (-2900, 440, 440), (-2600, 400, 300)],
           [(-1900, 420, 340), (-1700, 450, 300), (-1100, 480, 250), (-300, 460, 215), (-100, 430, 170)],
           [(900, 440, 390), (1400, 470, 300), (1900, 450, 350), (2200, 430, 260)],
           [(2900, 460, 400), (3100, 480, 480), (3800, 520, 330), (4700, 560, 410), (5600, 600, 340), (6400, 600, 380)]]
BACK_S = [[(-5200, 1900, 560), (-4000, 1700, 700), (-2800, 2000, 620), (-1500, 1800, 760), (-400, 2100, 600), (800, 1800, 820),
           (2000, 2100, 680), (3200, 1900, 860), (4600, 2100, 700), (6400, 2000, 760)]]
LINK_S = [[(-2900, 440, 430), (-2850, 1200, 400), (-2800, 2000, 610)], [(-1700, 450, 295), (-1600, 1100, 380), (-1500, 1800, 750)],
          [(900, 440, 380), (850, 1100, 430), (800, 1800, 810)], [(3100, 480, 470), (3150, 1200, 520), (3200, 1900, 850)]]
_SEGS = {}


def _segs(north):
    """every ridge segment of a wall: (ax, ad, ah, bx, bd, bh, slope, arete height, arete width)"""
    if north in _SEGS:
        return _SEGS[north]
    crest, back, links, butt = (CREST_N, BACK_N, LINK_N, BUTT_N) if north else (CREST_S, BACK_S, LINK_S, BUTT_S)
    k = 1.0 if north else 0.6
    rr = np.random.RandomState(31 if north else 32)
    out, lines = [], []
    for grp, prof in ((crest, (0.62, 70.0 * k, 40.0)), (back, (0.6, 110.0 * k, 60.0)), (links, (0.66, 45.0 * k, 35.0))):
        for pl in grp:
            lines.append((pl, prof, 330.0 if grp is back else 230.0))
    cp = np.array(sorted(p for pl in crest for p in pl))
    for j, (c, w, s) in enumerate(butt):
        if s <= 0:
            continue
        lean = (90.0 if j % 4 < 2 else -70.0) * (0.6 + w / 200.0)
        rx = c + lean
        rd_, rh = float(np.interp(rx, cp[:, 0], cp[:, 1])), float(np.interp(rx, cp[:, 0], cp[:, 2]))
        toe = (c, -15.0 - 115.0 * s + 55.0, (55.0 + 0.45 * w) * (1.0 if north else 0.7))
        sh = (c + 0.45 * lean + (0.14 * w if j % 2 else -0.14 * w), toe[1] + 0.42 * (rd_ - toe[1]), toe[2] + 0.64 * (rh - toe[2]))
        lines.append(([toe, sh, (rx, rd_, rh - 8.0)], (0.72, 30.0 * k, 30.0), 170.0))
    for pl, prof, gap in lines:
        for (a, b) in zip(pl[:-1], pl[1:]):
            out.append(a + b + prof)
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            ux, ud = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
            nrib = int(ln / gap)
            for i in range(nrib):                              # ribs: alternate sides, falling away at 0.5 m per m
                t = (i + 0.15 + 0.7 * rr.rand()) / nrib
                side = 1.0 if rr.rand() < 0.5 else -1.0
                px, pd, ph = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), a[2] + t * (b[2] - a[2])
                L = gap * (0.7 + 1.5 * rr.rand() ** 2)
                ang = rr.uniform(-0.6, 0.6)                    # no two ribs leave at the same angle
                dx, dd = -ud * side, ux * side
                dx, dd = dx * math.cos(ang) - dd * math.sin(ang), dx * math.sin(ang) + dd * math.cos(ang)
                if abs(ud) > abs(ux):                          # a spur's ribs lean downhill, toward the water
                    dd -= 0.6
                n_ = math.hypot(dx, dd)
                eh = ph - 12.0 - (0.36 + 0.2 * rr.rand()) * L
                if eh > 12.0:
                    out.append((px, pd, ph - 12.0, px + dx / n_ * L, pd + dd / n_ * L, eh, 0.8, 10.0 * k, 18.0))
                    if RIBS2 and -3000.0 < px < 1200.0 and pd < 900.0:
                        # r4: a second scale, 2-4 short ribs off each rib of the near walls (they were flat planes)
                        for q in range(2 + int(rr.rand() * 3)):
                            tq = (q + 0.2 + 0.6 * rr.rand()) / 4.0
                            qx, qd, qh = px + dx / n_ * L * tq, pd + dd / n_ * L * tq, ph - 12.0 + (eh - ph + 12.0) * tq
                            s2 = 1.0 if (q + i) % 2 else -1.0
                            a2 = rr.uniform(0.7, 1.25) * s2
                            ex, ed = (dx * math.cos(a2) - dd * math.sin(a2)) / n_, (dx * math.sin(a2) + dd * math.cos(a2)) / n_
                            L2 = L * (0.22 + 0.3 * rr.rand())
                            e2 = qh - 5.0 - (0.5 + 0.25 * rr.rand()) * L2
                            if e2 > 8.0 and L2 > 30.0:
                                out.append((qx, qd, qh - 5.0, qx + ex * L2, qd + ed * L2, e2, 1.0, 5.0 * k, 9.0))
    _SEGS[north] = out
    return out


def _flute(x, d, sd):
    """r4, the second rib scale: ridged flutes running down the slope (60-70 m apart, 16 m deep) with a finer set on them"""
    f1 = 1.0 - np.abs(2.0 * vnoise(x / 64.0 + 0.004 * d, d / 170.0, sd + 8) - 1.0)
    f2 = 1.0 - np.abs(2.0 * vnoise(x / 26.0 - 0.006 * d, d / 75.0, sd + 9) - 1.0)
    return 20.0 * (f1 - 0.55) + 7.0 * (f2 - 0.5)


def wall_field(x, d, north=True):
    """-> (height, buttress field, valley field, distance to the ridge that owns the point)"""
    x, d = np.asarray(x, dtype=float), np.asarray(d, dtype=float)
    valleys, butt = (VALLEYS_N, BUTT_N) if north else (VALLEYS_S, BUTT_S)
    sd = 17.0 if north else 5.0
    B = _feat(x, butt)
    V = np.zeros_like(x)
    for c, w, dep in valleys:
        V = np.maximum(V, dep * _g(x, c, w))
    sp = np.maximum(d - (55.0 - 115.0 * B), 0.0)
    V = V * (1.0 - _ss(sp, 1500.0, 2300.0))                  # the valleys end in a headwall under the back range
    # bend the ruler-straight ridge lines a little (one slow warp, not free noise)
    xw = x + 42.0 * (vnoise(x / 210.0, d / 210.0, sd + 1) - 0.5)
    dw = d + 42.0 * (vnoise(x / 210.0, d / 210.0, sd + 2) - 0.5)
    h = np.full(x.shape, -1e9)
    rd = np.zeros(x.shape)
    for (ax, ad, ah, bx, bd, bh, a, c, L) in _segs(north):
        vx, vd = bx - ax, bd - ad
        t = np.clip(((xw - ax) * vx + (dw - ad) * vd) / (vx * vx + vd * vd), 0.0, 1.0)
        dist = np.hypot(xw - ax - t * vx, dw - ad - t * vd)
        hh = ah + t * (bh - ah) - a * dist - c * (1.0 - np.exp(-dist / L))
        m = hh > h
        h = np.where(m, hh, h)
        rd = np.where(m, dist, rd)
    base = 30.0 + 0.10 * sp + 50.0 * (vnoise(x / 700.0, d / 700.0, sd + 3) - 0.5)
    rd = np.where(h > base, rd, 300.0)
    h = np.maximum(h, base)
    h = h + 8.0 * (vnoise(x / 45.0, d / 45.0, sd + 5) - 0.5) * _ss(h, 10.0, 80.0)
    if RIBS2:                                                # r4: flutes down the near faces (they were flat planes at 92 mm)
        h = h + _flute(x, d, sd) * _ss(h, 25.0, 160.0) * (1.0 - _ss(d, 900.0, 1500.0))
    # the foot: buttresses plunge as cliffs, gullies end in scree fans
    kk = 0.45 + 2.3 * _ss(B, -0.3, 0.6)
    h = np.minimum(h, kk * sp + 1.5 + 3000.0 * _ss(sp, 110.0, 420.0))
    floor = 3.0 + 0.11 * sp + 14.0 * (vnoise(x / 150.0, d / 150.0, sd + 6) - 0.5) * _ss(sp, 40.0, 300.0)
    h = h * (1.0 - V) + np.minimum(floor, h) * V
    s = d - (55.0 - 115.0 * B)
    return np.where(s < 0.0, np.maximum(s * 0.16, -8.0), h), B, V, rd


def wall_h(x, d, north=True):
    return wall_field(x, d, north)[:3]


def shore_d0(x, north=True):
    """d of the waterline (h = 0) from the base line"""
    B = _feat(np.asarray(x, dtype=float), BUTT_N if north else BUTT_S)
    return 55.0 - 115.0 * B


def shore_xy(xs, north=True):
    xs = np.asarray(xs, dtype=float)
    sg = 1.0 if north else -1.0
    return xs, chan_cy(xs) + sg * (_hw(xs, north) + shore_d0(xs, north))


def _lines(x0, x1, fine0, fine1, dfine, dcoarse):
    out, x = [], x0
    while x < x1:
        out.append(x)
        x += dfine if fine0 <= x <= fine1 else dcoarse
    out.append(x1)
    return np.array(out)


ROCK = dict(low=srgb('#3a2f36'), mid=srgb('#454451'), high=srgb('#5b5f6a'), wet=srgb('#16181d'), snow=srgb('#e9eef0'),
            scrub=srgb('#1d2a22'), lichen=srgb('#7c7240'), lichen2=srgb('#6f8468'), scree=srgb('#6a6468'), surf=srgb('#c9d2cf'),
            ice=srgb('#cfe4ea'), ice2=srgb('#9cc4d2'))


def _tri_mesh(name, V, quads_shape, flipseed=3):
    """a (ni, nj) grid of vertices -> triangles. flipseed None: each quad is split along its shorter 3D diagonal (clean
    facets that follow the form); a number: random diagonals (paper facets for the sea). Returns (object, tris array)"""
    ni, nj = quads_shape
    idx = np.arange(ni * nj).reshape(ni, nj)
    a, b, c, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
    if flipseed is None:
        flip = np.linalg.norm(V[b] - V[d], axis=1) < np.linalg.norm(V[a] - V[c], axis=1)
    else:
        flip = np.random.RandomState(flipseed).rand(len(a)) < 0.5
    t1 = np.where(flip[:, None], np.stack([a, b, d], 1), np.stack([a, b, c], 1))
    t2 = np.where(flip[:, None], np.stack([b, c, d], 1), np.stack([a, c, d], 1))
    tris = np.concatenate([t1, t2])
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    me.loops.add(len(tris) * 3)
    me.loops.foreach_set('vertex_index', tris.astype(np.int32).ravel())
    me.polygons.add(len(tris))
    me.polygons.foreach_set('loop_start', np.arange(0, len(tris) * 3, 3, dtype=np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(tris), 3, dtype=np.int32))
    me.update(calc_edges=True)
    me.validate()
    return link(bpy.data.objects.new(name, me)), tris


def _face_cols(me, tris, cols):
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    rgba = np.concatenate([cols, np.ones((len(cols), 1))], 1)
    ca.data.foreach_set('color', np.repeat(rgba, 3, axis=0).astype(np.float32).ravel())


def rock_mat(name='st_rock'):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.92
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = 0.05
    vc = _n(nt, 'ShaderNodeVertexColor', layer_name='Col')
    geo = _n(nt, 'ShaderNodeNewGeometry')
    out = vc.outputs['Color']
    # strata joints: thin dark lines every ~26 m, tilted and broken by noise
    no = _n(nt, 'ShaderNodeTexNoise')
    no.inputs['Scale'].default_value = 0.004
    nt.links.new(geo.outputs['Position'], no.inputs['Vector'])
    sep = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep.inputs[0])
    ma = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD')
    nt.links.new(no.outputs['Fac'], ma.inputs[0])
    ma.inputs[1].default_value = 90.0
    nt.links.new(sep.outputs['Z'], ma.inputs[2])
    wr = _n(nt, 'ShaderNodeMath', operation='WRAP')
    nt.links.new(ma.outputs[0], wr.inputs[0])
    wr.inputs[1].default_value, wr.inputs[2].default_value = 0.0, 26.0
    out = _mix(nt, out, _ramp(nt, wr.outputs[0], [(0.0, (0.72,) * 3), (0.06, (1.0,) * 3)]))
    # blotches at two scales
    for sc_, amt in ((0.012, 0.16), (0.07, 0.10)):
        n2 = _n(nt, 'ShaderNodeTexNoise')
        n2.inputs['Scale'].default_value = sc_
        n2.inputs['Detail'].default_value = 3.0
        nt.links.new(geo.outputs['Position'], n2.inputs['Vector'])
        out = _mix(nt, out, _ramp(nt, n2.outputs['Fac'], [(0.35, (1 - amt,) * 3), (0.65, (1 + amt * 0.6,) * 3)]))
    sa = _n(nt, 'ShaderNodeAttribute', attribute_name='Snow')
    ss_ = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(sa.outputs['Color'], ss_.inputs[0])
    mask = _ramp(nt, ss_.outputs['X'], [(0.46, (0.0,) * 3), (0.54, (1.0,) * 3)])
    scol = _mix(nt, _mix(nt, ROCK['snow'], srgb('#8fa3b8'), _m(nt, 'SUBTRACT', 1.0, ss_.outputs['Y']), 'MIX'), srgb('#8a97a3'), ss_.outputs['Z'], 'MIX')
    out = _mix(nt, out, scol, mask, 'MIX')
    nt.links.new(out, b.inputs['Base Color'])
    return m


def _wall(name, north, SNOW, mat):
    xs = _lines(-5200.0, 6400.0, -3300.0, 3300.0, 16.0, 46.0)
    dl, st = [-50.0], 14.0
    while dl[-1] < 3600.0:
        dl.append(dl[-1] + st)
        if dl[-1] > 420.0:
            st *= 1.035
    ds = np.array(dl)
    r = np.random.RandomState(11 if north else 12)
    X, Dd = np.meshgrid(xs, ds, indexing='ij')
    X = X + r.uniform(-0.22, 0.22, X.shape) * np.gradient(xs)[:, None]
    Dd = Dd + r.uniform(-0.22, 0.22, Dd.shape) * np.gradient(ds)[None, :]
    H, B, V, _ = wall_field(X, Dd, north)
    sg = 1.0 if north else -1.0
    Y = chan_cy(X) + sg * (_hw(X, north) + Dd)
    P = np.stack([X.ravel(), Y.ravel(), H.ravel()], 1)
    ob, tris = _tri_mesh(name, P, X.shape, flipseed=None)
    # ---- colour by bed, slope and place (per facet)
    A, Bv, C = P[tris[:, 0]], P[tris[:, 1]], P[tris[:, 2]]
    cen = (A + Bv + C) / 3.0
    nrm = np.cross(Bv - A, C - A)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1), 1e-6)[:, None]
    nz = np.abs(nrm[:, 2])
    h, x = cen[:, 2], cen[:, 0]
    d = sg * (cen[:, 1] - chan_cy(x)) - _hw(x, north)
    _, Bf, Vf, rd = wall_field(x, d, north)
    t = _ss(h, 20.0, 520.0)[:, None]
    t0 = _ss(h, 4.0, 160.0)[:, None]
    col = np.array(ROCK['low'])[None] * (1 - t0) + (np.array(ROCK['mid'])[None] * (1 - t) + np.array(ROCK['high'])[None] * t) * t0
    bed = np.floor((h + 30.0 * vnoise(x / 400.0, d / 400.0, 31)) / 36.0)
    col = col * (1.0 + (0.15 if RIBS2 else 0.085) * (np.mod(bed, 2) * 2 - 1))[:, None]
    col = col * (1.0 - 0.30 * _ss(rd, 30.0, 240.0))[:, None]          # gullies and basins sit darker than the ribs
    if RIBS2:                                                         # the flutes' crests catch the light, their beds sit dark
        col = col * (1.0 + 0.022 * np.clip(_flute(x, d, 17.0 if north else 5.0), -12.0, 12.0) * (1.0 - _ss(d, 900.0, 1500.0)))[:, None]
    li = (vnoise(x / 60.0, d / 60.0, 41) > 0.66) & (h < 140) & (h > 6) & (nz > 0.6)
    col = np.where(li[:, None], col * 0.62 + np.array(ROCK['lichen'])[None] * 0.38, col)
    li2 = (vnoise(x / 45.0, d / 45.0, 43) > 0.74) & (h < 220) & (h > 10) & (nz > 0.6)
    col = np.where(li2[:, None], col * 0.7 + np.array(ROCK['lichen2'])[None] * 0.3, col)
    scrub = (nz > 0.72) & (h > 7) & (h < 200) & (vnoise(x / 90.0, d / 90.0, 45) > 0.40)
    col = np.where(scrub[:, None], np.array(ROCK['scrub'])[None] * (0.8 + 0.4 * vnoise(x / 20.0, d / 20.0, 46))[:, None], col)
    scree = (Bf < -0.2) & (h < 75) & (h > 2) & (nz > 0.5)
    col = np.where(scree[:, None], np.array(ROCK['scree'])[None] * (0.85 + 0.3 * vnoise(x / 15.0, d / 15.0, 47))[:, None], col)
    ws = (vnoise(x / 11.0, d / 900.0, 51) > 2.0) & (nz < 0.5) & (h > 12)       # (r3: off, the streak facets read as shards)
    col = np.where(ws[:, None], col * 0.78 + 0.22 * np.array(ROCK['snow'])[None], col)
    # snow follows the forms: fields on the benches and in the basins, tongues down the gullies, bare rock on the aretes
    # and cliffs (too steep to hold it), everything white on the high tops
    line = 250.0 if SNOW == 'storm' else 400.0
    steep = 1.0 - _ss(nz, 0.50, 0.78)
    sn = (h - line) + 0.55 * np.minimum(rd, 260.0) - 330.0 * steep + 0.22 * np.maximum(h - line - 250.0, 0.0) \
        + 70.0 * (vnoise(x / 260.0, d / 260.0, 63) - 0.5) + 110.0 * Vf
    snow = sn > 0                                                     # (per facet: only used to keep the tide line dark)
    # r3: the snow itself is a per-VERTEX field (Snow.r), cut at 0.5 in the shader: its edge is a clean contour that
    # crosses the facets, not a sawtooth of white triangles. Snow.g = shade (basins bluer), Snow.b = aerial haze
    gx_ = np.gradient(H, axis=0) / np.maximum(np.gradient(X, axis=0), 1.0)
    gd_ = np.gradient(H, axis=1) / np.maximum(np.gradient(Dd, axis=1), 1.0)
    nzv = (1.0 / np.sqrt(1.0 + gx_ ** 2 + gd_ ** 2)).ravel()
    xv, dv, hv = X.ravel(), Dd.ravel(), H.ravel()
    _, _, Vv, rdv = wall_field(xv, dv, north)
    snv = (hv - line) + 0.55 * np.minimum(rdv, 260.0) - 330.0 * (1.0 - _ss(nzv, 0.50, 0.78)) + 0.22 * np.maximum(hv - line - 250.0, 0.0)         + 70.0 * (vnoise(xv / 260.0, dv / 260.0, 63) - 0.5) + 110.0 * Vv
    if RIBS2:                                                         # r4: snow lies in the flutes' beds (couloirs down the dark faces)
        snv = snv + 300.0 * _ss(-_flute(xv, dv, 17.0 if north else 5.0), 3.0, 10.0) * _ss(hv, 50.0, 130.0) * (1.0 - _ss(dv, 900.0, 1500.0))
    sa = ob.data.color_attributes.new('Snow', 'FLOAT_COLOR', 'POINT')
    sv = np.stack([_ss(snv, -40.0, 40.0), 1.0 - 0.18 * _ss(rdv, 40.0, 240.0), 0.62 * _ss(dv, 450.0, 3300.0), np.ones_like(hv)], 1)
    sa.data.foreach_set('color', sv.astype(np.float32).ravel())
    wet = (h < 7.0) & ~snow
    col = np.where(wet[:, None], np.array(ROCK['wet'])[None] * (0.8 + 0.5 * vnoise(x / 25.0, d / 25.0, 71))[:, None], col)
    zmin, zmax = np.minimum(np.minimum(A[:, 2], Bv[:, 2]), C[:, 2]), np.maximum(np.maximum(A[:, 2], Bv[:, 2]), C[:, 2])
    surf_ = (zmin < 0.4) & (zmax > -1.2) & (zmax < 9.0)
    col = np.where(surf_[:, None], np.array(ROCK['surf'])[None] * (0.75 + 0.3 * vnoise(x / 18.0, d / 18.0, 72))[:, None], col)
    # aerial perspective baked in: each range further back pales toward the weather
    k = (0.62 * _ss(d, 450.0, 3300.0))[:, None]
    col = col * (1 - k) + np.array(srgb('#8a97a3'))[None] * k
    _face_cols(ob.data, tris, col)
    ob.data.materials.append(mat)
    return ob


def _islets(mat, SNOW):
    Ps, Ts, Cs, off = [], [], [], 0
    r = np.random.RandomState(4)
    for k, (cx, cy, rad, hh) in enumerate(ISLETS):
        nr, na = 7, 18
        rr = np.linspace(0.0, 1.25, nr)
        aa = np.linspace(0, 2 * np.pi, na, endpoint=False)
        Rr, Aa = np.meshgrid(rr, aa, indexing='ij')
        lump = 0.75 + 0.5 * vnoise(np.cos(Aa) * 1.7 + k, np.sin(Aa) * 1.7 + 3 * k, 80 + k)
        x = cx + Rr * rad * lump * np.cos(Aa) * 1.3
        y = cy + Rr * rad * lump * np.sin(Aa) * 0.8
        z = hh * np.clip(1.0 - Rr ** 1.6, -0.3, 1) * (0.7 + 0.6 * vnoise(x / 30.0, y / 30.0, 90 + k)) - 1.5 * (Rr > 1.0)
        P = np.stack([x.ravel(), y.ravel(), z.ravel()], 1)
        idx = np.arange(nr * na).reshape(nr, na)
        for i in range(nr - 1):
            for j in range(na):
                a, b, c, d = idx[i, j], idx[i + 1, j], idx[i + 1, (j + 1) % na], idx[i, (j + 1) % na]
                Ts += [(off + a, off + b, off + c), (off + a, off + c, off + d)]
        Ps.append(P)
        off += len(P)
    P = np.concatenate(Ps)
    tris = np.array(Ts)
    me = bpy.data.meshes.new('st_islets')
    me.from_pydata(P.tolist(), [], tris.tolist())
    me.update()
    cen = (P[tris[:, 0]] + P[tris[:, 1]] + P[tris[:, 2]]) / 3
    h = cen[:, 2]
    col = np.tile(np.array(ROCK['low'])[None], (len(tris), 1)) * (0.8 + 0.5 * vnoise(cen[:, 0] / 20, cen[:, 1] / 20, 7))[:, None]
    col = np.where((h > 14)[:, None] & (vnoise(cen[:, 0] / 25, cen[:, 1] / 25, 8) > 0.4)[:, None], np.array(ROCK['scrub'])[None], col)
    col = np.where((h < 5)[:, None], np.array(ROCK['wet'])[None], col)
    col = np.where((h < 1.4)[:, None], np.array(ROCK['surf'])[None] * 0.9, col)
    _face_cols(me, tris, col)
    me.materials.append(mat)
    return link(bpy.data.objects.new('st_islets', me))


def _glacier(vx, north=True):
    """a crevassed tongue down the floor of a side valley, reaching nearly to the water"""
    sg = 1.0 if north else -1.0
    ds = np.linspace(170.0, 2100.0, 56)
    us = np.linspace(-1.0, 1.0, 13)
    Dd, U = np.meshgrid(ds, us, indexing='ij')
    wid = 150.0 * (0.55 + 0.45 * _ss(Dd, 170.0, 900.0))
    X = vx + U * wid + 40.0 * np.sin(Dd / 500.0)
    Hf, _, _ = wall_h(np.full_like(Dd, vx), Dd, north)
    Z = Hf + (16.0 + 20.0 * _ss(Dd, 170, 700)) * (1.0 - U ** 2) ** 0.6 * _ss(Dd, 170.0, 330.0) + 5.0 * np.sin(Dd / 23.0 + 2.0 * U) * (1 - U ** 2) - 3.0 * (np.abs(U) > 0.98)
    Y = chan_cy(X) + sg * (_hw(X, north) + Dd)
    P = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    ob, tris = _tri_mesh('st_glacier', P, X.shape, flipseed=9)
    cen = (P[tris[:, 0]] + P[tris[:, 1]] + P[tris[:, 2]]) / 3
    cre = np.sin(cen[:, 2] / 3.3 + cen[:, 0] / 40.0) > 0.55
    col = np.where(cre[:, None], np.array(ROCK['ice2'])[None], np.array(ROCK['ice'])[None]) * (0.9 + 0.15 * vnoise(cen[:, 0] / 30, cen[:, 1] / 30, 5))[:, None]
    _face_cols(ob.data, tris, col)
    m = bpy.data.materials.new('st_ice')
    m.use_nodes = True
    nt = m.node_tree
    vc = _n(nt, 'ShaderNodeVertexColor', layer_name='Col')
    nt.links.new(vc.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.6
    em = [k for k in ('Emission Color', 'Emission') if k in nt.nodes['Principled BSDF'].inputs][0]
    nt.links.new(vc.outputs['Color'], nt.nodes['Principled BSDF'].inputs[em])
    if 'Emission Strength' in nt.nodes['Principled BSDF'].inputs:
        nt.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.12
    ob.data.materials.append(m)
    return ob


def strait(SNOW='storm'):
    """the two walls, the islets and the glacier. SNOW: 'storm' (snow from 250 m) or 'summer' (from 400 m)"""
    mat = rock_mat()
    n = _wall('st_north', True, SNOW, mat)
    s = _wall('st_south', False, SNOW, mat)
    isl = _islets(mat, SNOW)
    gl = _glacier(VALLEYS_N[0][0], True)
    # the waterfall on the south wall: a thin white thread (emissive enough to read in shade)
    wm = emat('st_fall', '#dfe8ea', 0.55)
    fx = 620.0
    pts = []
    for d in np.linspace(75.0, 230.0, 14):
        hh, _, _ = wall_h(np.array([fx]), np.array([d]), False)
        pts.append((fx + 3.0 * math.sin(d / 20.0), float(chan_cy(fx) - (_hw(fx, False) + d)) + 2.0, float(hh[0]) + 1.2))
    vs, fs = [], []
    for i, p in enumerate(pts):
        w = 2.2 + 0.25 * i * 0.3
        vs += [(p[0] - w, p[1], p[2]), (p[0] + w, p[1], p[2])]
        if i:
            fs.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    fall = mesh_ob('st_waterfall', vs, fs, wm)
    return dict(north=n, south=s, islets=isl, glacier=gl, fall=fall)


# ------------------------------------------------------------------ the designed sky (world shader)
def _v(nt, op, a, b=None):
    n = _n(nt, 'ShaderNodeVectorMath', operation=op)
    for i, s in enumerate((a, b)):
        if s is None:
            continue
        if isinstance(s, (tuple, list)):
            n.inputs[i].default_value = s
        elif isinstance(s, (int, float)):
            n.inputs[i].default_value = (s, s, s)
        else:
            nt.links.new(s, n.inputs[i])
    return n


def _m(nt, op, a, b=None, c=None, clamp=False):
    n = _n(nt, 'ShaderNodeMath', operation=op)
    n.use_clamp = clamp
    for i, s in enumerate((a, b, c)):
        if s is None:
            continue
        if isinstance(s, (int, float)):
            n.inputs[i].default_value = s
        else:
            nt.links.new(s, n.inputs[i])
    return n.outputs[0]


def _dirv(az, el):
    return (math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)),
            math.sin(math.radians(el)))


def storm_sky(gaps=((255.0, 7.0, 1.0), (92.0, 5.0, 0.6)), amb=(0.30, 0.36, 0.46), amb_s=1.0, strength=1.0, calm=False,
              gapcol=(0.86, 0.90, 0.84), frames=None):
    """the world: lighting from a flat ambient colour (what look_v2 reads), the camera sees a designed sky: a slate
    gradient, three cloud decks drifting at different speeds (flat stepped shapes on a ceiling, so they crowd toward the
    horizon), and torn gaps of cold lemon-grey light (az, elev, strength). calm=True: the summer sky for SET 6b."""
    w = bpy.data.worlds.new('w01')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = _n(nt, 'ShaderNodeOutputWorld')
    mixw = _n(nt, 'ShaderNodeMixShader')
    lp = _n(nt, 'ShaderNodeLightPath')
    ambn = _n(nt, 'ShaderNodeBackground')
    ambn.inputs['Color'].default_value = tuple(amb) + (1,)
    ambn.inputs['Strength'].default_value = amb_s
    skyn = _n(nt, 'ShaderNodeBackground')
    skyn.inputs['Strength'].default_value = strength
    nt.links.new(lp.outputs['Is Camera Ray'], mixw.inputs['Fac'])
    nt.links.new(ambn.outputs[0], mixw.inputs[1])
    nt.links.new(skyn.outputs[0], mixw.inputs[2])
    nt.links.new(mixw.outputs[0], out.inputs['Surface'])
    tc = _n(nt, 'ShaderNodeTexCoord')
    d = _v(nt, 'NORMALIZE', tc.outputs['Generated']).outputs[0]
    sep = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(d, sep.inputs[0])
    if calm:
        base = _ramp(nt, sep.outputs['Z'], [(0.0, srgb('#d7dfd6')), (0.08, srgb('#b9cfd2')), (0.3, srgb('#8fb4c2')), (0.8, srgb('#6f9bb3'))])
        cl_cols = [srgb('#e9e4d2'), srgb('#f1ecdc'), srgb('#dfe0d6')]
        cl_thr = [(0.60, 0.64), (0.62, 0.66), (0.66, 0.70)]
    else:
        base = _ramp(nt, sep.outputs['Z'], [(0.0, srgb('#77848a')), (0.05, srgb('#5d6b73')), (0.2, srgb('#434f59')), (0.6, srgb('#2c3640'))])
        cl_cols = [srgb('#2a323b'), srgb('#39434d'), srgb('#515d66')]
        cl_thr = [(0.47, 0.50), (0.50, 0.53), (0.55, 0.58)]
    col = base
    # gaps of light first (behind the clouds), torn by noise
    if not calm:
        for k, (az, el, st) in enumerate(gaps):
            g = _dirv(az, el)
            df = _v(nt, 'SUBTRACT', d, g).outputs[0]
            df = _v(nt, 'MULTIPLY', df, (1.0, 1.0, 3.6)).outputs[0]
            ln = _v(nt, 'LENGTH', df).outputs['Value']
            no = _n(nt, 'ShaderNodeTexNoise')
            no.inputs['Scale'].default_value = 5.0
            no.inputs['Detail'].default_value = 3.0
            nt.links.new(d, no.inputs['Vector'])
            ln2 = _m(nt, 'MULTIPLY_ADD', no.outputs['Fac'], 0.28, ln)
            glow = _ramp(nt, ln2, [(0.12, (st, st, st)), (0.30, (st * 0.55,) * 3), (0.52, (0.0,) * 3)])
            gc = _mix(nt, glow, tuple(c * 1.15 for c in gapcol), 1.0, 'MULTIPLY')
            col = _mix(nt, col, gc, 1.0, 'SCREEN')
    # three cloud decks on a ceiling (dir.xy / dir.z), each drifting
    zc = _m(nt, 'MAXIMUM', sep.outputs['Z'], 0.035)
    pl = _n(nt, 'ShaderNodeCombineXYZ')
    nt.links.new(_m(nt, 'DIVIDE', sep.outputs['X'], zc), pl.inputs['X'])
    nt.links.new(_m(nt, 'DIVIDE', sep.outputs['Y'], zc), pl.inputs['Y'])
    fr = frames or list(range(N))
    for k, (scale, speed, ang) in enumerate(((0.55, 0.010, 250.0), (1.1, 0.018, 262.0), (2.3, 0.03, 240.0))):
        mp = _n(nt, 'ShaderNodeMapping')
        mp.name = f'cl_map{k}'
        nt.links.new(pl.outputs[0], mp.inputs['Vector'])
        mp.inputs['Scale'].default_value = (scale, scale * 1.9, 1.0)
        vx, vy = math.sin(math.radians(ang)) * speed, math.cos(math.radians(ang)) * speed
        for i, v in enumerate((vx, vy)):
            bake(nt, f'nodes["cl_map{k}"].inputs[1].default_value', i, fr, [7.3 * k + v * f / FPS * 6.0 for f in fr], 'LINEAR')
        no = _n(nt, 'ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = 1.0
        no.inputs['Detail'].default_value = 4.0
        no.inputs['Roughness'].default_value = 0.55
        nt.links.new(mp.outputs[0], no.inputs['Vector'])
        a, b = cl_thr[k]
        mask = _ramp(nt, no.outputs['Fac'], [(a, (0.0,) * 3), (b, (1.0,) * 3)])
        # no cloud shapes right at the zenith-distant horizon line (they would shimmer): fade under 1.5 degrees
        fade = _ramp(nt, sep.outputs['Z'], [(0.0, (0.0,) * 3), (0.03, (1.0,) * 3)])
        mask = _mix(nt, mask, fade, 1.0, 'MULTIPLY')
        col = _mix(nt, col, cl_cols[k], mask, 'MIX')
    # below the horizon: the sea's colour (only seen in reflections and under the far edge of the sea mesh)
    below = _ramp(nt, sep.outputs['Z'], [(-0.02, (0.0,) * 3), (0.0, (1.0,) * 3)])
    col = _mix(nt, srgb('#33474b') if not calm else srgb('#5b8a94'), col, below, 'MIX')
    nt.links.new(col, skyn.inputs['Color'])
    return w


# ------------------------------------------------------------------ the sea
# (amplitude m, wavelength m, travel direction x, y, speed m/s, phase): a head sea funnelling WEST down the channel
WAVES = {
    'storm': [(2.25, 110.0, -1.0, 0.05, 13.9, 0.0),          # the primary swell: 4.5 m crest to trough
              (0.55, 93.0, -0.97, -0.24, 12.6, 1.3), (0.45, 131.0, -0.95, 0.31, 15.0, 4.1),   # its groups
              (0.60, 67.0, -0.45, -0.89, 10.2, 2.2),         # the cross swell (1.2 m)
              (0.34, 39.0, -0.86, 0.5, 7.8, 5.0), (0.22, 23.0, -0.7, -0.7, 6.0, 0.7),
              (0.15, 13.0, -1.0, 0.2, 4.5, 3.3), (0.10, 8.5, -0.8, -0.6, 3.6, 1.9)],       # wind chop
    'calm': [(0.16, 60.0, -1.0, 0.1, 9.7, 0.0), (0.07, 21.0, -0.8, -0.6, 5.7, 1.0), (0.04, 9.0, -0.9, 0.4, 3.7, 2.0)],
}
# r4, the high view (s01_04): a short-crested sea. Three long trains on different headings (the head sea, and two 30-37
# degrees either side of it) of nearly equal height, each with its own slow phase warp: they add into humps and
# hollows, so a crest runs 100-250 m and dies, and the foam breaks in scattered islands, not in ranks. (amp, wavelength,
# dir x, dir y, speed, phase). Within ~200 m of the ship the 'storm' field is kept (her pitch is timed to its primary).
WAVES['storm_hi'] = [(1.45, 110.0, -1.0, 0.05, 13.9, 0.0), (1.25, 96.0, -0.86, -0.50, 12.8, 1.3), (1.15, 128.0, -0.80, 0.60, 14.6, 4.1),
                     (0.80, 71.0, -0.45, -0.89, 10.4, 2.2), (0.60, 52.0, -0.97, 0.26, 9.0, 5.0),
                     (0.30, 33.0, -0.7, -0.7, 7.2, 0.7), (0.16, 17.0, -1.0, 0.2, 5.2, 3.3)]
SEA_PH = [0.0]                                           # extra phase on the primary (the scene times the plunge with it)


WARP_C = [0.0, 0.0]                                      # the ship's place mid-shot: no group warp within ~200 m of it


def _groups(x, y):
    """r3: the swell comes in groups and its crests bend (a pure sine train reads as a barcode from above).
    -> (phase offset, amplitude factor); both fade to (0, 1) round WARP_C so the ship's timing is untouched"""
    r = _ss(np.hypot(x - WARP_C[0], y - WARP_C[1]), 180.0, 650.0)
    return (4.0 * (vnoise(x / 900.0, y / 420.0, 91) - 0.5) + 1.2 * (vnoise(x / 260.0, y / 170.0, 93) - 0.5)) * r, 1.0 + 1.3 * (vnoise(x / 520.0, y / 300.0, 92) - 0.5) * r


def sea_h(x, y, t, state='storm', cell=None, raw=False, ncomp=None):
    """sea height at world (x, y) at time t (numpy). cell: local grid cell size (waves shorter than ~3 cells fade out)"""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if state == 'storm_hi':
        r = _ss(np.hypot(x - WARP_C[0], y - WARP_C[1]), 180.0, 650.0)
        zs = sea_h(x, y, t, 'storm', cell, True, ncomp)
        z = np.zeros(np.broadcast(x, y).shape)
        for i, (a, lam, dx, dy, c, ph) in enumerate(WAVES[state][:ncomp]):
            n = math.hypot(dx, dy)
            th = 2 * math.pi / lam * ((x * dx + y * dy) / n - c * t) + ph + (SEA_PH[0] if i == 0 else 0.0)
            if i < 5:                                          # every long train bends and comes in its own groups
                th = th + 5.0 * (vnoise(x / (640.0 + 90.0 * i), y / (380.0 + 70.0 * i), 101 + 7 * i) - 0.5) \
                    + 1.6 * (vnoise(x / 210.0, y / 150.0, 131 + 7 * i) - 0.5)
                a = a * (0.35 + 1.3 * vnoise(x / (330.0 + 60.0 * i), y / (260.0 - 20.0 * i), 151 + 7 * i))
            w = a * np.cos(th)
            if cell is not None:
                w = w * np.clip(1.6 - 4.2 * cell / lam, 0.0, 1.0)
            z = z + w
        z = zs * (1.0 - r) + z * r
        return z if raw else z + 0.055 * z * z - 0.15
    z = np.zeros(np.broadcast(x, y).shape)
    gp, ga = _groups(x, y) if state == 'storm' else (0.0, 1.0)
    for i, (a, lam, dx, dy, c, ph) in enumerate(WAVES[state][:ncomp]):
        k = 2 * math.pi / lam
        n = math.hypot(dx, dy)
        th = k * ((x * dx + y * dy) / n - c * t) + ph + (SEA_PH[0] if i == 0 else 0.0)
        if i < 3:
            w = a * ga * np.cos(th + gp)
        else:
            w = a * np.cos(th)
        if cell is not None:
            w = w * np.clip(1.6 - 4.2 * cell / lam, 0.0, 1.0)
        z = z + w
    if raw or state != 'storm':
        return z
    return z + 0.055 * z * z - 0.15                          # peaked crests, flat troughs


def sea_foam(x, y, t, state='storm'):
    """r3 whitecaps, 0..1: where a long crest stands high enough it breaks (in patches that travel with the crest) and
    leaves a trail of foam on its back that fades over ~3 s. A pure function of place and time: no state, so any frame
    can be rendered alone."""
    foam = np.zeros(np.broadcast(x, y).shape)
    if state == 'storm_hi':
        # r4: seen from above the caps are scattered islands, not ranks: an irregular blob field (two lattices, one
        # turned 37 degrees, so no rows or columns survive) that rides west with the swell, longer along the crest than
        # across it, and only loosely tied to the height of the water (the crest lines themselves made the ranks)
        for tau in (0.0, 0.7, 1.6):
            tt = t - tau
            u, v = x + 13.9 * tt, y + 0.7 * tt
            n = 0.56 * vnoise(u / 27.0, v / 55.0, 7) + 0.44 * vnoise((0.8 * u + 0.6 * v) / 15.0, (-0.6 * u + 0.8 * v) / 26.0, 9)
            zl = sea_h(x, y, tt, 'storm_hi', raw=True, ncomp=3)
            foam = np.maximum(foam, _ss(n + 0.035 * zl, 0.635, 0.73) * math.exp(-tau / 1.3))
        return foam
    for tau in (0.0, 0.3, 0.65, 1.05, 1.5, 2.1, 2.9, 3.9):
        tt = t - tau
        zl = sea_h(x, y, tt, raw=True, ncomp=4)
        patch = _ss(vnoise((x + 13.9 * tt) / 60.0, y / 34.0, 7), 0.44, 0.68)
        foam = np.maximum(foam, _ss(zl, 1.25, 2.1) * patch * math.exp(-tau / 1.5))
    return foam


def primary_phase(x, y, t, state='storm'):
    a, lam, dx, dy, c, ph = WAVES[state][0]
    n = math.hypot(dx, dy)
    return 2 * math.pi / lam * ((x * dx + y * dy) / n - c * t) + ph + SEA_PH[0]


def sea_mat(state='storm', frames=None, wind=(-9.0, 0.6), hi=False):
    """hi=True: seen from altitude (s01_04): bigger streaks, no distance fade"""
    m = bpy.data.materials.new('st_sea')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    geo = _n(nt, 'ShaderNodeNewGeometry')
    sep = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep.inputs[0])
    if state.startswith('storm'):
        state = 'storm'
        zn = _m(nt, 'MULTIPLY_ADD', sep.outputs['Z'], 1.0 / 8.0, 0.45)       # -3.6..+4.4 m -> 0..1
        col = _ramp(nt, zn, [(0.0, srgb('#0a171b')), (0.40, srgb('#15302f')), (0.66, srgb('#234a48')), (0.86, srgb('#3d6f64')),
                             (1.0, srgb('#74a394'))])
    else:
        zn = _m(nt, 'MULTIPLY_ADD', sep.outputs['Z'], 1.0 / 1.2, 0.5)
        col = _ramp(nt, zn, [(0.0, srgb('#2f5560')), (0.5, srgb('#3f6f78')), (1.0, srgb('#6fa0a2'))])
    fr = frames or list(range(N))

    def wnoise(name, sx, sy, speed, detail=4.0, rough=0.6):
        mp = _n(nt, 'ShaderNodeMapping')
        mp.name = name
        nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
        mp.inputs['Scale'].default_value = (sx, sy, 0.0)
        for i in (0, 1):
            bake(nt, f'nodes["{name}"].inputs[1].default_value', i, fr, [-wind[i] * speed * f / FPS * (sx, sy)[i] for f in fr], 'LINEAR')
        no = _n(nt, 'ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = 1.0
        no.inputs['Detail'].default_value = detail
        no.inputs['Roughness'].default_value = rough
        nt.links.new(mp.outputs[0], no.inputs['Vector'])
        return no.outputs['Fac']
    if state == 'storm':
        k = 0.5 if hi else 1.0
        at = _n(nt, 'ShaderNodeAttribute', attribute_name='Foam')
        fo = _n(nt, 'ShaderNodeSeparateXYZ')
        nt.links.new(at.outputs['Color'], fo.inputs[0])
        # the breaking crest is solid; its trail tears into streaks lying along the wind as it fades
        tear = wnoise('foam_map', 0.05 * k, 0.33 * k, 0.5)
        if hi:                                                 # r4: near the lens (the opening) the caps are solid and the crests glow
            cdn = _n(nt, 'ShaderNodeCameraData')
            near = _ramp(nt, _m(nt, 'MULTIPLY', cdn.outputs['View Distance'], 1.0 / 1500.0), [(0.2, (1.0,) * 3), (1.0, (0.0,) * 3)])
            f1 = _m(nt, 'MULTIPLY_ADD', tear, 1.15, _m(nt, 'MULTIPLY', fo.outputs['X'], _m(nt, 'MULTIPLY_ADD', near, 0.16, 0.40)))
        else:
            f1 = _m(nt, 'MULTIPLY_ADD', tear, 1.15, _m(nt, 'MULTIPLY', fo.outputs['X'], 0.8))       # core 0.8 + 1.15 * (0.25..0.75)
        foam = _ramp(nt, f1, [(0.88, (0.0,) * 3), (1.02, (1.0,) * 3)] if hi else [(0.96, (0.0,) * 3), (1.1, (1.0,) * 3)])   # hi: flecks, not ranks
        # spume lines: long thin streaks down the wind over the whole surface, stronger on the high water
        stn = wnoise('fleck_map', 0.028 * k, 0.42 * k, 1.0, detail=2.0, rough=0.5)
        st = _ramp(nt, stn, [(0.66, (0.0,) * 3), (0.73, (0.36,) * 3)])
        hi_w = _ramp(nt, zn, [(0.25, (0.25,) * 3), (0.6, (1.0,) * 3)])
        st = _mix(nt, st, hi_w, 1.0, 'MULTIPLY')
        if not hi:                                             # thin lines shimmer far off: fade them out by 1.1 km
            cd = _n(nt, 'ShaderNodeCameraData')
            st = _mix(nt, st, _ramp(nt, _m(nt, 'MULTIPLY', cd.outputs['View Distance'], 1.0 / 1100.0), [(0.35, (1.0,) * 3), (1.0, (0.0,) * 3)]), 1.0, 'MULTIPLY')
        foam = _mix(nt, foam, st, 1.0, 'LIGHTEN')
        if hi:                                                 # from altitude: torn flecks, never solid floes
            foam = _m(nt, 'MULTIPLY', foam, 0.9)
        col = _mix(nt, col, srgb('#d9ded3'), foam, 'MIX')
        rough = _ramp(nt, foam, [(0.0, (0.55,) * 3), (1.0, (0.9,) * 3)])
        nt.links.new(rough, b.inputs['Roughness'])
        em = [k_ for k_ in ('Emission Color', 'Emission') if k_ in b.inputs][0]
        # the light comes through the thin tops of the crests (backlit green), and the foam carries its own light
        glow = _mix(nt, _ramp(nt, zn, [(0.72, (0.0,) * 3), (1.0, (0.55,) * 3)]), srgb('#2f8a70'), 1.0, 'MULTIPLY')
        if hi:
            glow = _mix(nt, glow, near, 1.0, 'MULTIPLY')
        nt.links.new(_mix(nt, glow, srgb('#cfd6cc'), foam, 'MIX'), b.inputs[em])
        if 'Emission Strength' in b.inputs:
            b.inputs['Emission Strength'].default_value = 0.42
    else:
        b.inputs['Roughness'].default_value = 0.22
    for k_ in ('Specular IOR Level', 'Specular'):
        if k_ in b.inputs:
            b.inputs[k_].default_value = 0.5 if state != 'storm' else 0.0     # (storm: a bright glancing sheen read as snow)
    nt.links.new(col, b.inputs['Base Color'])
    return m


class Sea:
    """a faceted, displaced sea: a grid that is fine round `centre` (4 m cells over +-fine metres) and grows outward to
    the walls and down the channel. update(t) sets the heights; the scene calls it before each rendered frame.
    A high view wants a bigger, coarser fine area (e.g. fine=(1500, 1000), d0=12, grow=(1.09, 1.09)): the edge of the
    fine area shows from above as a rectangle of wave ranks."""

    def __init__(self, centre=(0.0, 0.0), state='storm', fine=(240.0, 170.0), d0=4.0, t0=0.0, frames=None, grow=(1.043, 1.058), n=(170, 104), hi=False, dmax=1e9):
        self.state, self.t0 = state, t0

        def axis(nf, n, g):
            s, d, out = 0.0, d0, [0.0]
            for i in range(n):
                if i >= nf:
                    d = min(d * g, dmax)
                s += d
                out.append(s)
            a = np.array(out)
            return np.concatenate([-a[:0:-1], a])
        xs = centre[0] + axis(int(fine[0] / d0), n[0], grow[0])
        ys = centre[1] + axis(int(fine[1] / d0), n[1], grow[1])
        X, Y = np.meshgrid(xs, ys, indexing='ij')
        cell = np.maximum(np.gradient(xs)[:, None] + 0 * Y, np.gradient(ys)[None, :] + 0 * X)
        r = np.random.RandomState(2)
        X = X + r.uniform(-0.28, 0.28, X.shape) * np.gradient(xs)[:, None]
        Y = Y + r.uniform(-0.28, 0.28, Y.shape) * np.gradient(ys)[None, :]
        self.X, self.Y, self.cell = X.ravel(), Y.ravel(), cell.ravel()
        # the swell dies toward the shores
        dn = (chan_cy(self.X) + _hw(self.X, True)) - self.Y
        dsb = self.Y - (chan_cy(self.X) - _hw(self.X, False))
        self.damp = np.clip(np.minimum(dn, dsb) / 320.0, 0.12, 1.0)
        for (ix, iy, rad, hh) in ISLETS:
            self.damp = np.minimum(self.damp, np.clip(np.hypot(self.X - ix, self.Y - iy) / (rad * 2.5), 0.2, 1.0))
        self.P = np.stack([self.X, self.Y, np.zeros_like(self.X)], 1).astype(np.float32)
        self.ob, _ = _tri_mesh('st_sea', self.P, X.shape, flipseed=8)
        self.ob.data.materials.append(sea_mat(state, frames, hi=hi))
        self.foam = self.ob.data.color_attributes.new('Foam', 'FLOAT_COLOR', 'POINT') if state.startswith('storm') else None
        self.fmask = None                                  # r4: optional per-vertex foam factor (the scene thins the foam somewhere)
        self.fbuf = np.zeros((len(self.X), 4), dtype=np.float32)
        self.extra = None                                  # fn(X, Y, t) -> an added height field (the ship's bow wave)
        self.clamp = None
        self.update(0.0)

    def update(self, t):
        z = sea_h(self.X, self.Y, t + self.t0, self.state, self.cell) * self.damp
        if self.extra:
            z = z + self.extra(self.X, self.Y, t)
        if self.clamp:                                     # fn(X, Y, z, t) -> z (the scene keeps the sea out of the hull)
            z = self.clamp(self.X, self.Y, z, t)
        self.P[:, 2] = z
        if self.foam:
            self.fbuf[:, 0] = sea_foam(self.X, self.Y, t + self.t0, self.state) * _ss(self.damp, 0.3, 0.9)
            if self.fmask is not None:
                self.fbuf[:, 0] *= self.fmask
            self.ob.data.color_attributes['Foam'].data.foreach_set('color', self.fbuf.ravel())
        self.ob.data.vertices.foreach_set('co', self.P.ravel())
        self.ob.data.update()

    def h(self, x, y, t):
        """height at one point or arrays (no grid fade; shore damping ignored: use in open water)"""
        return sea_h(x, y, t + self.t0, self.state)


# ------------------------------------------------------------------ weather: volumes and soft cards
def vol_box(name, lo, hi, dens, col=(0.7, 0.76, 0.82), aniso=0.3, noise=None, grad=None, drift=None, frames=None):
    """a local volume slab. noise = (scale, threshold lo, hi): torn density; grad = 'top' (denser toward the top: a sleet
    curtain hanging from the cloud base) or 'bottom' (spray lying on the sea); drift = (vx, vy) m/s moves the box"""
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
    pv.inputs['Anisotropy'].default_value = aniso
    pv.inputs['Color'].default_value = tuple(col) + (1.0,)
    d = None
    if noise:
        tc = _n(vt, 'ShaderNodeTexCoord')
        no = _n(vt, 'ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = noise[0]
        no.inputs['Detail'].default_value = 2.0
        vt.links.new(tc.outputs['Object'], no.inputs['Vector'])
        d = _ramp(vt, no.outputs['Fac'], [(noise[1], (0.0,) * 3), (noise[2], (1.0,) * 3)])
    if grad:
        tc = _n(vt, 'ShaderNodeTexCoord')
        sp = _n(vt, 'ShaderNodeSeparateXYZ')
        vt.links.new(tc.outputs['Object'], sp.inputs[0])
        g = _ramp(vt, sp.outputs['Z'], [(-0.5, (0.12,) * 3), (0.35, (1.0,) * 3)] if grad == 'top' else [(-0.5, (1.0,) * 3), (0.3, (0.0,) * 3)])
        d = _mix(vt, d, g, 1.0, 'MULTIPLY') if d is not None else g
    if d is not None:
        vt.links.new(_m(vt, 'MULTIPLY', d, dens), pv.inputs['Density'])
    else:
        pv.inputs['Density'].default_value = dens
    vt.links.new(pv.outputs['Volume'], vt.nodes['Material Output'].inputs['Volume'])
    hz.data.materials.append(vm)
    hz.visible_shadow = False
    if drift:
        fr = frames or [0, N - 1]
        bake_vec(hz, 'location', fr, [(c[0] + drift[0] * f / FPS, c[1] + drift[1] * f / FPS, c[2]) for f in fr], interp='LINEAR')
    return hz


SOFTM = {}


def softmat(name, hexc, alpha, emit=0.25, edge=(0.26, 0.60), nscale=3.0):
    """a soft-edged card: radial alpha with a torn, noisy edge, faded by the object's colour alpha (spray, smoke,
    spindrift, cloud wisps). Never faceted balls."""
    if name in SOFTM:
        return SOFTM[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n_)
    out = [n_ for n_ in nt.nodes if n_.type == 'OUTPUT_MATERIAL'][0]
    uv = _n(nt, 'ShaderNodeTexCoord')
    ln = _v(nt, 'LENGTH', _v(nt, 'SUBTRACT', uv.outputs['UV'], (0.5, 0.5, 0.0)).outputs[0]).outputs['Value']
    oi = _n(nt, 'ShaderNodeObjectInfo')
    sr = _n(nt, 'ShaderNodeCombineXYZ')
    nt.links.new(oi.outputs['Random'], sr.inputs['X'])
    nt.links.new(_m(nt, 'MULTIPLY', oi.outputs['Random'], 7.0), sr.inputs['Y'])
    nz = _n(nt, 'ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = nscale
    nz.inputs['Detail'].default_value = 3.0
    nt.links.new(_v(nt, 'ADD', uv.outputs['UV'], sr.outputs[0]).outputs[0], nz.inputs['Vector'])
    f = _m(nt, 'MULTIPLY_ADD', nz.outputs['Fac'], 0.34, ln)
    a = _ramp(nt, f, [(edge[0], (alpha,) * 3), ((edge[0] + edge[1]) / 2, (alpha * 0.5,) * 3), (edge[1], (0.0,) * 3)])
    a = _m(nt, 'MULTIPLY', a, oi.outputs['Alpha'])
    col = srgb(hexc)
    em = _n(nt, 'ShaderNodeEmission')
    em.inputs['Color'].default_value = col + (1,)
    em.inputs['Strength'].default_value = emit
    df = _n(nt, 'ShaderNodeBsdfDiffuse')
    df.inputs['Color'].default_value = col + (1,)
    sh = _n(nt, 'ShaderNodeAddShader')
    nt.links.new(df.outputs[0], sh.inputs[0])
    nt.links.new(em.outputs[0], sh.inputs[1])
    tr = _n(nt, 'ShaderNodeBsdfTransparent')
    mxs = _n(nt, 'ShaderNodeMixShader')
    nt.links.new(a, mxs.inputs['Fac'])
    nt.links.new(tr.outputs[0], mxs.inputs[1])
    nt.links.new(sh.outputs[0], mxs.inputs[2])
    nt.links.new(mxs.outputs[0], out.inputs['Surface'])
    m.blend_method = 'BLEND'
    m.shadow_method = 'NONE'
    m.show_transparent_back = True          # sorted blending, no depth write: overlapping cards must not z-fight
    m.use_backface_culling = False
    SOFTM[name] = m
    return m


def softcard(name, m, track=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
    ul = me.uv_layers.new()
    for j, l in enumerate(me.loops):
        ul.data[j].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    me.materials.append(m)
    ob = link(bpy.data.objects.new(name, me))
    if track:
        c = ob.constraints.new('TRACK_TO')
        c.target, c.track_axis, c.up_axis = cam, 'TRACK_Z', 'UP_Y'
    ob.visible_shadow = False
    return ob


def card_stream(name, m, n, frames, origin, vel, life, r0, r1, a0=1.0, stretch=1.0, rise=0.0, seed=1, jitter=0.0, on=None, fadein=8.0):
    """n soft cards leaving origin(f) one after another and riding the wind: position = origin at birth + vel * age
    (+ rise * age ** 0.6 upward), radius r0 -> r1, alpha a0 -> 0 over `life` seconds, looping. on(f) -> 0..1 gates the
    emission (a burst). Baked on ones."""
    rr = random.Random(seed)
    for i in range(n):
        ob = softcard(f'{name}_{i}', m)
        ph = i / n + rr.uniform(-0.3, 0.3) / n
        jv = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-0.4, 0.6))) * jitter
        locs, scl, cols = [], [], []
        for f in frames:
            age = ((f / FPS) / life + ph) % 1.0
            fb = f - age * life * FPS                      # birth frame
            o = Vector(origin(max(frames[0], min(frames[-1], int(round(fb))))))
            ta = age * life
            p = o + (Vector(vel) + jv) * ta + Vector((0, 0, rise * ta ** 0.6))
            r = r0 + (r1 - r0) * age ** 0.75
            g = on(max(frames[0], int(round(fb)))) if on else 1.0
            al = a0 * g * min(1.0, age * fadein) * (1.0 - age) ** 1.3
            locs.append(tuple(p))
            scl.append((r * stretch, r, r))
            cols.append((1, 1, 1, al))
        bake_vec(ob, 'location', frames, locs, interp='LINEAR')
        bake_vec(ob, 'scale', frames, scl, interp='LINEAR')
        bake_vec(ob, 'color', frames, cols, n=4, interp='LINEAR')


def bird(name, frames, path, span=2.0, flap=0.0, col='#2a2e33', bank=None):
    """a sea bird on ones: body + two wings (a giant petrel glides: flap 0; bank(f) radians rolls it)"""
    mt = emat(name + '_m', col, 0.02)
    b = mesh_ob(name, [(0.35, 0, 0), (-0.45, 0, 0), (0, 0.07, 0.03), (0, -0.07, 0.03)], [(0, 2, 1), (0, 1, 3)], mt)
    ws = []
    for sgn in (1, -1):
        wv = [(0.14, 0, 0), (0.05, sgn * span * 0.5, 0.0), (-0.1, sgn * span * 0.48, 0), (-0.16, sgn * span * 0.2, 0), (-0.12, 0, 0)]
        w = mesh_ob(f'{name}_w{sgn}', wv, [(0, 1, 2, 3, 4)], mt)
        w.parent = b
        ws.append((w, sgn))
    locs, rots = [], []
    for f in frames:
        p, q = Vector(path(f)), Vector(path(f + 1))
        dv = q - p
        yaw = math.atan2(dv.y, dv.x)
        pit = -math.atan2(dv.z, max(1e-4, math.hypot(dv.x, dv.y)))
        locs.append(tuple(p))
        rots.append((bank(f) if bank else 0.0, pit, yaw))
    bake_vec(b, 'location', frames, locs, interp='LINEAR')
    bake_vec(b, 'rotation_euler', frames, rots, interp='LINEAR')
    for w, sgn in ws:
        bake(w, 'rotation_euler', 0, frames, [sgn * (0.18 + (0.5 * math.sin(f * flap) if flap else 0.05 * math.sin(f * 0.11))) for f in frames], 'LINEAR')
    return b
