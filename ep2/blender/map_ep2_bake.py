# The relief for the Ep 2 3D map swings (map_ep2.py): the Caribbean to the Philippines in one piece, in the look of Ep 1's
# Pacific relief (ep1/blender/mapshots.py: smooth vertex-coloured terrain, slate-teal sea floor under a translucent water
# block, a model on the dark desk). Run with plain Python (numpy, OpenCV, Pillow), not Blender:
#   python ep2/blender/map_ep2_bake.py [out_dir]
# Coastline: Natural Earth 1:50m land (public domain, ep1/assets/geo/ne_50m_land.geojson), longitudes 0..360.
# HEIGHTS ARE DRAWN, NOT MEASURED: no elevation tiles are cached on this machine and fetching them needs Ellis's say-so,
# so land rises from the coast by distance, the main ranges are laid in by hand as ridges (Luzon's Sierra Madre,
# Cordillera, Zambales and Bataan; Cuba's Sierra Maestra; Hispaniola; Hawaii; Taiwan...), and the sea floor deepens
# from the shore with the Philippine, Mariana and Puerto Rico trenches marked. Good at map scale; not a survey.
# Two grids: the whole sheet at 0.12 deg, and Luzon at 0.012 deg (the dive to Manila Bay), the sheet sunk under the
# Luzon tile so the tile shows, their edges matched. Outputs <out>/ep2map_{verts,quads,cols,cols2}.f32/.i32 and
# _mesh.json, and the same with _luzon.
# Map units as Ep 1: 1 unit = 10 km (x at latitude 18 N), true km in y; origin lon 200 E, lat 15 N.
import json, math, os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = 'C:/15minhistorystyle/projects/American_Imperialism'
OUTD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MAIN, 'ep2', 'build', 'maps3d')
GEO = os.path.join(MAIN, 'ep1', 'assets', 'geo', 'ne_50m_land.geojson')
if not os.path.exists(GEO):
    GEO = os.path.join(HERE, '..', '..', 'ep1', 'assets', 'geo', 'ne_50m_land.geojson')
os.makedirs(OUTD, exist_ok=True)

LON0, LON1, LAT0, LAT1, STEP = 105.0, 295.08, -21.96, 49.92, 0.12     # the sheet (lon 0..360)
LUZ = (116.04, 127.08, 9.0, 19.08, 0.006)            # 0.67 km cells (was 0.015)
CUBA_T = (273.96, 286.92, 18.96, 27.0, 0.015)                     # Cuba and Florida's tip, the opening shot                          # the Luzon tile, on the sheet's grid lines
LONC, LATC = 200.0, 15.0
KX = 111.32 * math.cos(math.radians(18.0)) / 10
KY = 110.95 / 10
EXAG, SEA_MAX = 12.0, 6500.0
BASE = -SEA_MAX * EXAG / 10000.0 - 0.6


def rings360():
    L = json.load(open(GEO))
    for f in L['features']:
        g = f['geometry']
        for p in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
            r = p[0]
            lons = [x for x, _ in r]
            shift = 360 if max(lons) <= 0 else 0
            yield [(x + shift, y) for x, y in r]


RINGS = list(rings360())
CUBA_HULL = [(274.8, 21.7), (275.5, 22.8), (277.5, 23.4), (279.5, 23.4), (282.0, 22.8), (284.0, 21.6), (286.0, 20.6),
             (286.0, 19.7), (282.2, 19.6), (280.5, 20.5), (278.5, 21.3), (276.5, 21.1)]
PHIL_BOX = (116.5, 4.4, 127.2, 21.3)


def inside(x, y, poly):
    c = False
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[i - 1]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def masks(lons, lats, ss=4, keep_hi=False):
    """fractional land, and Cuba / the Philippines masks, rasterised ss times finer and averaged"""
    W, H = len(lons), len(lats)
    st = lons[1] - lons[0]
    ims = {k: Image.new('L', (W * ss, H * ss), 0) for k in ('land', 'cuba', 'phil')}
    drs = {k: ImageDraw.Draw(v) for k, v in ims.items()}
    for r in RINGS:
        lo = [a for a, _ in r]
        la = [b for _, b in r]
        if max(lo) < lons[0] - 1 or min(lo) > lons[-1] + 1 or max(la) < lats[-1] - 1 or min(la) > lats[0] + 1:
            continue
        pts = [((a - lons[0]) / st * ss + ss / 2, (lats[0] - b) / st * ss + ss / 2) for a, b in r]
        if len(pts) < 3:
            continue
        drs['land'].polygon(pts, fill=255)
        cx, cy = sum(lo) / len(lo), sum(la) / len(la)
        if inside(cx, cy, CUBA_HULL):
            drs['cuba'].polygon(pts, fill=255)
        if PHIL_BOX[0] < cx < PHIL_BOX[2] and PHIL_BOX[1] < cy < PHIL_BOX[3] and not (cx < 119.5 and cy < 7.3):
            drs['phil'].polygon(pts, fill=255)
    out = {k: np.asarray(v.resize((W, H), Image.BOX), np.float32) / 255 for k, v in ims.items()}
    if keep_hi:                                          # the land at ss x the grid, for a sub-cell distance to the coast
        out['_hi'] = (np.asarray(ims['land'], np.uint8) > 127).astype(np.uint8)
        out['_ss'] = ss
    return out


# ---- smooth, grid-independent noise (sums of sines in lon/lat), so the two grids agree at their seam
_rng = np.random.default_rng(11)
WAVES = [(_rng.uniform(0, 2 * np.pi), f * _rng.uniform(0.8, 1.25), _rng.uniform(0, 2 * np.pi), 1 / f ** 0.9)
         for f in (0.35, 0.7, 1.4, 2.8, 5.6, 11.0) for _ in range(3)]
FINE = [(_rng.uniform(0, 2 * np.pi), f * _rng.uniform(0.8, 1.25), _rng.uniform(0, 2 * np.pi), 1 / f ** 0.9)
        for f in (22.0, 44.0, 88.0) for _ in range(3)]


def noise(LO, LA, waves=WAVES):
    n = np.zeros_like(LO)
    tot = 0
    for ang, f, ph, a in waves:
        n += a * np.sin(f * (LO * np.cos(ang) + LA * np.sin(ang)) + ph)
        tot += a
    return n / tot * 2.2


# ---- the hand-laid ranges: (lon, lat, height m, sigma along deg, sigma across deg, angle of the long axis deg from east)
RIDGES = [
    # Luzon
    (121.85, 16.7, 1500, 1.35, 0.17, 78), (121.45, 15.2, 1000, 0.45, 0.13, 70), (120.95, 17.05, 2400, 0.85, 0.22, 85),
    (121.05, 16.05, 1200, 0.3, 0.16, 25), (120.15, 15.35, 1500, 0.62, 0.13, 78), (120.47, 14.52, 1300, 0.06, 0.06, 0),
    (120.40, 14.71, 1200, 0.07, 0.06, 0), (121.49, 14.07, 1100, 0.12, 0.12, 0), (121.21, 14.14, 550, 0.08, 0.08, 0),
    (120.95, 14.0, 450, 0.2, 0.12, 0), (123.69, 13.26, 2400, 0.06, 0.06, 0), (123.3, 13.6, 600, 0.5, 0.13, 40),
    (122.6, 14.0, 500, 0.3, 0.12, 30),
    # the other islands of the Philippines
    (121.0, 12.95, 2400, 0.35, 0.15, 60), (122.5, 11.2, 1800, 0.4, 0.15, 60), (123.13, 10.41, 2400, 0.08, 0.08, 0),
    (123.0, 10.0, 1400, 0.6, 0.12, 80), (123.9, 10.3, 900, 0.5, 0.1, 65), (125.0, 11.0, 1000, 0.6, 0.15, 70),
    (125.27, 7.0, 2900, 0.12, 0.12, 0), (124.8, 8.0, 2400, 0.7, 0.25, 70), (126.0, 8.0, 1500, 1.0, 0.18, 85),
    (118.8, 9.7, 1600, 0.7, 0.1, 50),
    # Taiwan, Japan, Borneo's Kinabalu
    (121.0, 23.7, 3500, 1.05, 0.22, 75), (137.8, 35.9, 2800, 0.9, 0.35, 35), (139.5, 37.5, 1800, 1.4, 0.3, 75),
    (116.55, 6.08, 3800, 0.15, 0.15, 0),
    # Hawaii
    (204.53, 19.72, 4100, 0.3, 0.26, 20), (204.4, 19.47, 3800, 0.2, 0.2, 0), (203.75, 20.71, 3000, 0.12, 0.12, 0),
    (201.95, 21.45, 1000, 0.15, 0.06, 45), (200.48, 22.07, 1500, 0.11, 0.11, 0),
    # Cuba, Hispaniola, Jamaica, Puerto Rico
    (283.4, 20.03, 1900, 0.75, 0.11, 0), (279.9, 21.95, 1000, 0.25, 0.14, 10), (276.4, 22.62, 650, 0.55, 0.1, 22),
    (284.9, 20.45, 900, 0.5, 0.15, 30), (289.2, 19.0, 2900, 1.3, 0.22, -8), (288.0, 18.4, 1800, 1.0, 0.12, 0),
    (283.4, 18.05, 2000, 0.25, 0.08, 0), (282.8, 18.2, 900, 0.6, 0.12, 0), (293.4, 18.18, 1200, 0.55, 0.09, 0),
    # Mexico and the American West (broad)
    (254.5, 25.5, 1700, 6.0, 1.6, 115), (260.0, 23.5, 1400, 4.5, 1.3, 110), (261.5, 19.3, 1700, 3.5, 1.0, 0),
    (252.0, 38.5, 2100, 7.0, 2.6, 100), (240.8, 37.5, 1800, 3.0, 0.8, 120),
]
PLAINS = [(120.75, 15.35, 0.55, 0.33, 0)]           # Luzon's central plain stays low
TRENCHES = [(126.6, 9.5, 2500, 3.2, 0.6, 80), (147.0, 15.5, 2500, 5.0, 0.7, 70), (293.5, 19.85, 2000, 3.0, 0.5, 0),
            (142.6, 11.4, 2500, 2.0, 0.6, 15)]


def gauss(LO, LA, items):
    out = np.zeros_like(LO)
    for (x, y, h, sa, sc, ang) in items:
        a = math.radians(ang)
        dx, dy = LO - x, LA - y
        u = dx * math.cos(a) + dy * math.sin(a)
        v = -dx * math.sin(a) + dy * math.cos(a)
        out += h * np.exp(-0.5 * ((u / sa) ** 2 + (v / sc) ** 2))
    return out


# ---- Luzon, sculpted by hand for the close dive (Nov 28): crisp ranges along drawn spines, ridged gullies, a few clear
# peaks (cones), a steep coast. Still drawn, not measured: the spines and peaks below are placed by eye on the map.
# Spines: [(lon, lat, crest height m), ...], half-width km. Peaks: (lon, lat, height m, radius km).
SPINES = [
    ([(120.62, 18.45, 900), (120.80, 17.80, 1800), (120.90, 17.15, 2300), (120.90, 16.70, 2600), (120.80, 16.30, 2000),
      (120.68, 16.02, 1200)], 24),                                                                       # Cordillera Central
    ([(122.15, 18.40, 900), (122.18, 17.70, 1500), (122.02, 16.95, 1800), (121.62, 16.30, 1600), (121.36, 15.75, 1500),
      (121.27, 15.15, 1000), (121.30, 14.72, 550)], 21),                                                  # Sierra Madre
    ([(120.85, 16.10, 1000), (121.05, 16.18, 1200), (121.25, 16.12, 1100), (121.45, 16.22, 1200)], 11),  # Caraballo
    ([(119.94, 16.20, 600), (120.08, 15.78, 1500), (120.13, 15.48, 1900), (120.28, 15.12, 1400),
      (120.36, 14.88, 800)], 17),                                                                         # Zambales
    ([(120.43, 14.84, 600), (120.41, 14.71, 1000), (120.47, 14.55, 1100)], 8),                            # Bataan
    ([(120.82, 14.13, 550), (121.05, 14.16, 500)], 6),                                                    # Tagaytay ridge
    ([(121.55, 14.45, 450), (121.95, 14.20, 600), (122.40, 14.00, 650)], 10),                             # Tayabas hills
    ([(122.55, 14.05, 500), (123.00, 13.80, 700), (123.30, 13.62, 900)], 12),                             # Bicol
    ([(123.75, 13.05, 600), (124.05, 12.75, 900)], 10),                                                   # Sorsogon
    ([(120.88, 13.28, 1300), (121.05, 12.95, 2300), (121.22, 12.55, 1700), (121.30, 12.30, 900)], 20),   # Mindoro
]
PEAKS = [
    (120.89, 16.60, 2900, 9), (120.83, 17.05, 2200, 7), (120.74, 15.20, 850, 5.5),                     # Pulag, Data, Arayat
    (120.35, 15.14, 1500, 6), (120.12, 15.47, 2000, 6),                                                  # Pinatubo, Tapulao
    (120.40, 14.72, 1250, 5), (120.48, 14.52, 1400, 5.5),                                                # Natib, Mariveles
    (121.20, 14.13, 1100, 4.5), (121.49, 14.07, 2150, 7), (120.99, 14.00, 350, 2.5),                     # Makiling, Banahaw, Taal
    (123.685, 13.257, 2450, 8), (123.35, 13.66, 1950, 6), (123.45, 13.46, 1150, 4), (124.05, 12.77, 1550, 5),  # Mayon...
    (121.05, 12.97, 2550, 6), (122.05, 16.75, 1800, 6),                                                  # Halcon, Sierra Madre
]
LUZ_PLAINS = [(120.75, 15.35, 0.55, 0.33, 0), (121.68, 17.2, 0.95, 0.28, 80), (121.0, 14.62, 0.12, 0.1, 0)]


def _hash(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)).astype(np.float64) / 4294967296.0


def perlin(x, y, seed):
    """2D gradient noise in about -1..1, on an integer lattice in (x, y): the same value at a place on any grid"""
    ix, iy = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - ix, y - iy
    out = 0.0
    q = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    ux, uy = q(fx), q(fy)
    for ox, oy, wx, wy in ((0, 0, 1 - ux, 1 - uy), (1, 0, ux, 1 - uy), (0, 1, 1 - ux, uy), (1, 1, ux, uy)):
        a = _hash(ix + ox, iy + oy, seed) * 2 * np.pi
        out = out + wx * wy * (np.cos(a) * (fx - ox) + np.sin(a) * (fy - oy))
    return out * 1.41


def ridged(X, Y, base_km, octaves, seed, stretch=1.6):
    """ridged multifractal (km coordinates): sharp crests and branching gullies, 0..1"""
    tot, amp, w, s = 0.0, 1.0, 1.0, 0.0
    f = 1.0 / base_km
    for o in range(octaves):
        a = 0.61 + 1.37 * o                                # turn and shift each octave: no lattice lines
        ca, sa = math.cos(a), math.sin(a)
        u, v = X * f, Y * f / stretch
        n = perlin(u * ca - v * sa + 0.37 * o + 0.13, u * sa + v * ca + 0.71 * o + 0.29, seed + 17 * o)
        r = (1 - np.abs(n)) ** 2
        r = r * w
        w = np.clip(r * 1.8, 0, 1)
        tot = tot + r * amp
        s += amp
        amp *= 0.5
        f *= 2.03
    return tot / s


def poly_dist(LO, LA, pts, kx, ky):
    """km to a polyline, and the crest height interpolated at the nearest point"""
    X, Y = LO * kx, LA * ky
    best = np.full(LO.shape, 1e9)
    hh = np.zeros(LO.shape)
    for (a0, b0, h0), (a1, b1, h1) in zip(pts[:-1], pts[1:]):
        x0, y0, x1, y1 = a0 * kx, b0 * ky, a1 * kx, b1 * ky
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.hypot(X - x0 - t * dx, Y - y0 - t * dy)
        m = d < best
        best = np.where(m, d, best)
        hh = np.where(m, h0 + (h1 - h0) * t, hh)
    return best, hh


def luzon_heights(lons, lats, M):
    LO, LA = np.meshgrid(lons, lats)
    st = lons[1] - lons[0]
    kx, ky = 111.32 * math.cos(math.radians(15.0)), 110.95
    cell_km = st * kx
    X, Y = (LO - 120.0) * kx, (LA - 15.0) * ky
    # a gentle warp so the ridges wander like real ones
    WX = X + 9.0 * perlin(X / 45, Y / 45, 901)
    WY = Y + 9.0 * perlin(X / 45 + 31.7, Y / 45 + 7.3, 902)
    land = M['land']
    lm = (land > 0.5).astype(np.uint8)
    # a signed distance to the coast (km, + inland), sub-cell at the shore from the fractional land, so the waterline
    # is a smooth crisp line where the terrain crosses the water, not a stair of cells
    hi, ss = M['_hi'], M['_ss']
    dl = cv2.distanceTransform(hi, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    ds = cv2.distanceTransform(1 - hi, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    sd = (np.where(hi > 0, dl - 0.5, 0.5 - ds) / ss).astype(np.float32)        # in grid cells
    sd = cv2.GaussianBlur(sd, (0, 0), ss * 0.6)                                 # sub-cell smooth, then down to the grid
    H_, W_ = LO.shape
    sd = sd[ss // 2::ss, ss // 2::ss][:H_, :W_]
    sdf = sd * cell_km
    M['sdf'] = sdf
    dpos, dneg = np.maximum(sdf, 0), np.maximum(-sdf, 0)
    d_land = np.minimum(np.maximum(cv2.GaussianBlur(dpos, (0, 0), 1.2 / cell_km), 0.7 * dpos), 2.5 * dpos)
    d_sea = np.minimum(np.maximum(cv2.GaussianBlur(dneg, (0, 0), 6.0 / cell_km), 0.7 * dneg), 2.5 * dneg)
    R1 = ridged(WX, WY, 22.0, 6, 300)                # the main ranges' spurs and gullies
    R2 = ridged(WX, WY, 11.0, 5, 400, stretch=1.0)   # low hills in the lowlands
    plain = np.clip(gauss(LO, LA, [(x, y, 1.0, a, b, g) for x, y, a, b, g in LUZ_PLAINS]), 0, 1)
    # lowland: a short climb off the shore, low rolling hills, flat where the plains lie
    base = (70 * (1 - np.exp(-d_land / 3.0)) + 200 * (1 - np.exp(-d_land / 10.0))) * (1 - 0.75 * plain)
    R3 = ridged(WX, WY, 3.5, 3, 500, stretch=1.0)    # fine creases: the close-up has edges, not blur
    hills = (140 * R2 ** 1.8 + 45 * R3 ** 2) * (1 - 0.85 * plain) * np.clip(d_land / 4.0, 0, 1)
    # the ranges: a sharp-crested envelope along each spine, carved by the ridged noise
    rng = np.zeros_like(LO)
    crest = np.zeros_like(LO)
    for pts, w in SPINES:
        d, h = poly_dist(LO + (WX - X + 3.5 * perlin(X / 14, Y / 14, 903)) / kx,
                         LA + (WY - Y + 3.5 * perlin(X / 14 + 5.1, Y / 14 + 2.3, 904)) / ky, pts, kx, ky)
        env = h * np.exp(-(d / w) ** 1.15)
        rng = np.maximum(rng, env)
        crest = np.maximum(crest, h * np.exp(-np.sqrt(d * d + (0.05 * w) ** 2) / (0.3 * w)))
    # the other islands (Visayas, Mindanao's north): the old hand-laid ridges, carved the same way
    far = [r for r in RIDGES if 116.0 < r[0] < 127.2 and 8.0 < r[1] < 12.7 and not (120.7 < r[0] < 121.4 and r[1] > 12.5)]
    rng = np.maximum(rng, gauss(LO, LA, far))
    z_rng = rng * (0.22 + 0.78 * R1 ** 1.3) + 0.22 * crest * (0.6 + 0.4 * R1)
    # the peaks: cones with a pointed top, gullied down their flanks
    pk = np.zeros_like(LO)
    for (x, y, h, r) in PEAKS:
        rr = np.hypot((LO - x) * kx, (LA - y) * ky)
        pk = np.maximum(pk, h * np.exp(-np.sqrt(rr ** 2 + (0.22 * r) ** 2) / r) / math.exp(-0.22))
    z_pk = pk * (0.82 + 0.18 * R1)
    if cell_km < 0.4:                               # the bay tile: one more octave of creases it can carry
        hills = hills + 22 * ridged(WX, WY, 1.4, 2, 600, stretch=1.0) ** 2 * (1 - 0.7 * plain) * np.clip(d_land / 2.0, 0, 1)
    keep = np.clip(d_land / 4.0, 0, 1)
    keep = keep * keep * (3 - 2 * keep)            # ranges die off only near the shore: the coast stays steep
    z_land = base + hills + np.maximum(z_rng * (1 - 0.6 * plain * (rng < 600)), z_pk) * keep
    z_sea = -(60 * (1 - np.exp(-d_sea / 2.5)) + 1500 * (1 - np.exp(-d_sea / 35.0)) +
              3800 * (1 - np.exp(-d_sea / 140.0))) * (0.93 + 0.07 * perlin(X / 60, Y / 60, 77))
    z_sea = z_sea - gauss(LO, LA, TRENCHES)
    f = np.clip((sdf + 1.0) / 0.8, 0, 1)          # land colour runs on under the shallows: the waterline itself is the edge
    f = f * f * (3 - 2 * f)
    M['f'] = f.astype(np.float32)
    z = np.where(sdf > 0, z_land, z_sea)
    w = np.exp(-(sdf / 2.0) ** 2)                   # one straight slope through the waterline (no kink to zigzag)
    z = z * (1 - w) + 70.0 * sdf * w
    z = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 0.5)
    M['cell_m'] = cell_km * 1000.0
    return np.maximum(z, -SEA_MAX), LO, LA


def heights(lons, lats, M, fine=False):
    LO, LA = np.meshgrid(lons, lats)
    st = lons[1] - lons[0]
    cell_km = st * 111.32 * np.cos(np.radians(np.clip(LA, -60, 60)))
    land = M['land']
    lm = (land > 0.5).astype(np.uint8)
    d_land = cv2.distanceTransform(lm, cv2.DIST_L2, 5) * cell_km           # km from the coast, inland
    d_sea = cv2.distanceTransform(1 - lm, cv2.DIST_L2, 5) * cell_km        # km from the coast, out to sea
    sig = 2.5 if not fine else 6.0                                           # soften the creases along the medial axes
    d_land = np.where(lm > 0, np.maximum(cv2.GaussianBlur(d_land, (0, 0), sig), 0.5 * d_land), 0)
    d_sea = np.where(lm == 0, np.maximum(cv2.GaussianBlur(d_sea, (0, 0), sig), 0.5 * d_sea), 0)
    n = noise(LO, LA)
    n_sea = n
    if fine:                                    # detail only the Luzon tile can carry, faded to nothing at its edges
        H_, W_ = LO.shape
        e = np.minimum(np.minimum(np.arange(W_)[None, :], W_ - 1 - np.arange(W_)[None, :]),
                       np.minimum(np.arange(H_)[:, None], H_ - 1 - np.arange(H_)[:, None])) / 40.0
        n = n + 0.5 * noise(LO, LA, FINE) * np.clip(e, 0, 1)
    plain = gauss(LO, LA, [(x, y, 1.0, a, b, g) for x, y, a, b, g in PLAINS])
    ramp = (40 + 650 * (1 - np.exp(-d_land / 45.0))) * (1 - 0.8 * np.clip(plain, 0, 1))
    conti = 900 * np.clip(1 - np.exp(-(d_land - 150) / 350.0), 0, 1)
    z_land = (ramp + conti) * (0.75 + 0.25 * n) + gauss(LO, LA, RIDGES) * np.clip(d_land / 12.0, 0, 1) ** 0.7 * (0.9 + 0.1 * n)
    z_sea = -(15 + 5600 * (1 - np.exp(-d_sea / 110.0))) * (0.93 + 0.07 * n_sea) - gauss(LO, LA, TRENCHES)
    if fine:                                    # ridged detail on the land, so the close-up has folds, not blobs
        rn = 1 - np.abs(noise(LO * 1.0, LA * 1.0, FINE))
        z_land = z_land + 130 * rn ** 2 * np.clip(d_land / 8.0, 0, 1) * (0.4 + np.clip(z_land / 1500.0, 0, 1))
    f = np.clip((land - 0.3) / 0.4, 0, 1) if fine else np.clip((land - 0.42) / 0.16, 0, 1)
    f = f * f * (3 - 2 * f)                     # a smooth step across the coast, so the shore is an isoline, not stairs
    M['f'] = cv2.GaussianBlur(f.astype(np.float32), (0, 0), 0.8) if fine else f.astype(np.float32)
    z = np.maximum(z_land, 10.0) * f + np.minimum(z_sea, -8.0) * (1 - f)
    z = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 0.8 if fine else 0.45)      # soften the stair-steps of the coast at close range
    return np.maximum(z, -SEA_MAX), LO, LA


def lin(hx):
    c = [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return np.array([((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c])


def ramp(v, stops):
    xs = np.array([s for s, _ in stops], dtype=np.float64)
    cs = np.array([lin(c) for _, c in stops])
    return np.stack([np.interp(v, xs, cs[:, k]) for k in range(3)], -1)


CORAL = [(0, '#b8433c'), (300, '#cf5a4f'), (1200, '#e27b6d'), (2500, '#f0a191'), (4000, '#f8c9bb')]       # Ep 1's ramps
CREAM = [(0, '#c9b78f'), (400, '#d8c7a0'), (1500, '#e6d8b5'), (3000, '#f2e8cf'), (4500, '#faf5e8')]
SEA = [(-6500, '#142426'), (-5000, '#1b2d2e'), (-3500, '#284242'), (-2000, '#3c5f5e'), (-600, '#557d7b'), (-100, '#6f9995'),
       (0, '#8fb5ae')]


def colours(z, M):
    f = M.get('f', (z >= 0).astype(np.float32))[..., None]
    cm = M.get('cell_m')
    gy, gx = np.gradient(z * EXAG, cm or 13000.0)
    slope = np.clip(np.hypot(gx, gy) / 2.5, 0, 1)[..., None]
    shade = 1 - 0.22 * slope * f
    if cm:                                      # Luzon: relief shading baked in, whatever the sun does: lit crests,
        zs = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 470.0 / cm)          # shadowed gullies, darker steep flanks
        lap = cv2.Laplacian(zs, cv2.CV_32F) / (cm / 1000.0) ** 2           # m per km^2
        cv_ = np.tanh(-lap / 60.0)[..., None]                              # + on ridges, - in valleys
        gy2, gx2 = np.gradient(z * 4.0, cm)
        sl = np.clip(np.hypot(gx2, gy2) / 1.2, 0, 1)[..., None]
        fl = np.clip(z / 60.0, 0, 1)[..., None] * f
        shade = (1 - 0.30 * sl * fl) * (1 + 0.24 * cv_ * fl)
        print('curv', np.percentile(lap[z > 50], [5, 50, 95]))
    zl_, zs_ = np.maximum(z, 0), np.minimum(z, -30)
    if cm:                                      # Luzon: no pale halo of shallows round the coast; the shore stays crisp
        zs_ = np.minimum(z * 3.0, -30)
    cream, coral, sea = ramp(zl_, CREAM), ramp(zl_, CORAL), ramp(zs_, SEA)
    cuba = (M['cuba'] > 0.5)[..., None]
    phil = (M['phil'] > 0.3)[..., None]
    land_c = np.where(cuba, coral, cream)
    base = (land_c * f + sea * (1 - f)) * shade
    lit = np.where(phil, (coral * f + sea * (1 - f)) * shade, base)       # the Philippines, lit (the alpha says where)
    return base, lit, (phil[..., 0] * (f[..., 0] > 0.02)).astype(np.float32)


def write(stem, lons, lats, z, M, sink_boxes=()):
    H, W = z.shape
    base, lit, ph = colours(z, M)
    zz = z * EXAG / 10000.0
    if not stem.startswith('ep2map_'):                 # the sheet's rim drops to the base; the tiles' edges stay put
        zz[0, :] = zz[-1, :] = zz[:, 0] = zz[:, -1] = BASE
    X, Y = np.meshgrid((lons - LONC) * KX, (lats - LATC) * KY)
    verts = np.stack([X, Y, zz], -1).reshape(-1, 3).astype(np.float32)
    ii = np.arange(H * W).reshape(H, W)
    keep = np.ones((H - 1, W - 1), bool)
    for (i0, i1, j0, j1) in sink_boxes:                  # cut a hole where a fine tile lies: the tile fills it exactly
        keep[j0:j1, i0:i1] = False
    quads = np.stack([ii[:-1, :-1], ii[1:, :-1], ii[1:, 1:], ii[:-1, 1:]], -1)[keep].reshape(-1, 4).astype(np.int32)
    c1 = np.concatenate([base.reshape(-1, 3), np.ones((H * W, 1))], 1).astype(np.float32)
    c2 = np.concatenate([lit.reshape(-1, 3), ph.reshape(-1, 1)], 1).astype(np.float32)
    p = os.path.join(OUTD, stem)
    verts.tofile(p + '_verts.f32'); quads.tofile(p + '_quads.i32'); c1.tofile(p + '_cols.f32'); c2.tofile(p + '_cols2.f32')
    hdr = dict(w=W, h=H, wu=float((lons[-1] - lons[0]) * KX), hu=float((lats[0] - lats[-1]) * KY), base=BASE, exag=EXAG,
               kx=KX, ky=KY, lonc=LONC, latc=LATC, bounds=dict(lon0=float(lons[0]), lon1=float(lons[-1]), lat0=float(lats[-1]),
                                                                lat1=float(lats[0])),
               source='coast: Natural Earth 1:50m land (public domain); heights drawn (see map_ep2_bake.py), not measured')
    json.dump(hdr, open(p + '_mesh.json', 'w'))
    print(stem, W, H, 'verts', len(verts))
    return zz


BAY = (119.94, 121.62, 13.86, 15.30, 0.002)           # Manila Bay for the last of the dive: 0.22 km cells, inside Luzon's
TILES = {'luzon': (LUZ, None), 'bay': (BAY, 'luzon'), 'cuba': (CUBA_T, None)}      # (box, parent tile; None = the sheet)
SCULPTED = ('luzon', 'bay')


if __name__ == '__main__':
    from scipy.ndimage import map_coordinates
    lons = np.round(np.arange(LON0, LON1 + 1e-6, STEP), 4)
    lats = np.round(np.arange(LAT1, LAT0 - 1e-6, -STEP), 4)
    M = masks(lons, lats)
    z, LO, LA = heights(lons, lats, M)
    G = {None: (lons, lats, z, M)}
    boxes = {}
    for name, ((l0, l1, b0, b1, st), par) in TILES.items():
        llons = np.round(np.arange(l0, l1 + 1e-6, st), 4)
        llats = np.round(np.arange(b1, b0 - 1e-6, -st), 4)
        sc_ = name in SCULPTED
        ML = masks(llons, llats, ss=3, keep_hi=sc_)
        for k_ in [k for k in ML if not k.startswith('_')]:    # a touch of blur: smooth coasts at the tile's fine grid
            ML[k_] = cv2.GaussianBlur(ML[k_], (0, 0), 0.7 if sc_ else 1.2)
        zl, _, _ = (luzon_heights(llons, llats, ML) if sc_ else heights(llons, llats, ML, fine=True))
        # fade the tile into its parent's heights toward its edges, so the two meet without a seam
        plons, plats, pz, _ = G[par]
        pst = plons[1] - plons[0]
        i0, j0 = int(round((l0 - plons[0]) / pst)), int(round((plats[0] - b1) / pst))
        kk = int(round(pst / st))
        zc = pz[j0:j0 + (len(llats) - 1) // kk + 1, i0:i0 + (len(llons) - 1) // kk + 1].astype(np.float32)
        jj_, ii_ = np.mgrid[0:len(llats), 0:len(llons)].astype(np.float32) / kk
        zci = map_coordinates(zc, [jj_, ii_], order=1, mode='nearest')
        Hh, Ww = zl.shape
        ed = np.minimum(np.minimum(np.arange(Ww)[None, :], Ww - 1 - np.arange(Ww)[None, :]),
                        np.minimum(np.arange(Hh)[:, None], Hh - 1 - np.arange(Hh)[:, None])).astype(np.float32)
        wb = np.clip((ed - 2) / {'luzon': 75.0, 'bay': 45.0}.get(name, 60.0), 0, 1)
        wb = wb * wb * (3 - 2 * wb)
        if par is not None and 'sdf' in ML:          # a nested tile keeps its parent's open sea floor (its own distances
            ws = np.clip((-ML['sdf'] - 1.5) / 2.0, 0, 1)                       # stop at its edge); its shores are its own
            zl = zl * (1 - ws) + zci * ws
        zl = zci * (1 - wb) + zl * wb
        if 'f' in ML and par is not None:            # the colour mask fades the same way (the parent's, at the edge)
            pf = G[par][3]['f'][j0:j0 + (len(llats) - 1) // kk + 1, i0:i0 + (len(llons) - 1) // kk + 1]
            ML['f'] = (map_coordinates(pf, [jj_, ii_], order=1, mode='nearest') * (1 - wb) + ML['f'] * wb).astype(np.float32)
        G[name] = (llons, llats, zl, ML)
        boxes.setdefault(par, []).append((i0, int(round((l1 - plons[0]) / pst)), j0, int(round((plats[0] - b0) / pst))))
    for name in TILES:
        llons, llats, zl, ML = G[name]
        write('ep2map_' + name, llons, llats, zl, ML, sink_boxes=boxes.get(name, ()))
        base, lit, _ = colours(zl, ML)
        Image.fromarray((np.clip(lit, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(os.path.join(OUTD, f'ep2map_{name}_preview.png'))
    write('ep2map', lons, lats, z, M, sink_boxes=boxes.get(None, ()))
    base, lit, _ = colours(z, M)
    Image.fromarray((np.clip(lit, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(os.path.join(OUTD, 'ep2map_preview.png'))
