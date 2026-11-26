# The j08 easel board: our own flat vector world map of the empires around 1890, drawn to the board's 16:9 canvas
# (1920x1080) in the wall map's palette (pitch_map.png: sea teal, paper cream), Pacific-centred so the push to the wall
# map's Pacific reads as one move. Coastlines are Natural Earth 50m land (ep1/assets/geo/ne_50m_land.geojson); the
# empires are hand-drawn lon/lat shapes clipped to that land, so only their inland borders are approximate. Borders are
# simplified to poster scale.
#   python ep1/tools/empire_map.py            -> ep1/build/pitchroom/board_empires.svg + .png (PNG via headless Edge/Chrome)
import json, math, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.abspath(os.path.join(HERE, '..'))
OUT_DIR = os.path.join(EP, 'build', 'pitchroom')
W, H = 1920, 1080

# palette: the wall map's sea and land, the channel ink, and spot colours for the four powers
PAPER, SEA, SEA_DK, LAND, INK = '#eadcb9', '#79a19e', '#5f8784', '#eadcb9', '#2f2a26'
POWERS = [  # key, label, colour
    ('britain', 'BRITAIN', '#d48f86'),
    ('france', 'FRANCE', '#6f86ad'),
    ('germany', 'GERMANY', '#4d4a48'),
    ('us', 'UNITED STATES', '#d9733a'),
]

# ---------------------------------------------------------------- projection (Miller cylindrical, Pacific-centred)
LON0 = -28.0                      # the map's left edge: the cut runs down the open Atlantic
LAT_N, LAT_S = 79.0, -56.0
MX0, MX1 = 60, 1860               # the map's box on the canvas
MY0 = 128


def miller(lat):
    lat = max(-89.0, min(89.0, lat))
    return 1.25 * math.log(math.tan(math.pi / 4 + 0.4 * math.radians(lat)))


SCALE = (MX1 - MX0) / (2 * math.pi)
YN = miller(LAT_N)
MY1 = MY0 + (YN - miller(LAT_S)) * SCALE


def xy(lon, lat, off=0.0):
    return MX0 + math.radians(lon - LON0 + off) * SCALE, MY0 + (YN - miller(lat)) * SCALE


def path(rings, off):
    out = []
    for r in rings:
        pts = [xy(lo, la, off) for lo, la in r]
        out.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z')
    return ''.join(out)


def wrapped(rings):
    """a ring set drawn twice (as is, and 360 deg east) so anything west of LON0 lands at the right-hand side"""
    return path(rings, 0.0) + path(rings, 360.0)


# ---------------------------------------------------------------- territories, about 1890 (lon, lat)
# Shapes run out into the sea on their coastal sides; the land clip makes the coastline. Drawn in order, so a later
# shape covers an earlier one (that is how enclaves and neighbours are cut out: NEUTRAL shapes paint plain land back).
T = {
    'britain': [
        # the United Kingdom (with Ireland)
        [(-11, 51.2), (-8.5, 49.6), (2.2, 50.6), (2.2, 61), (-11, 61)],
        # Canada and Newfoundland
        [(-141, 72), (-141, 60.3), (-136.5, 59.4), (-133.5, 57.7), (-130.6, 56.0), (-130, 54.7), (-123.3, 49), (-95, 49), (-89, 48), (-83, 46), (-82.5, 42),
         (-79, 43), (-76, 44.5), (-74.7, 45), (-71.5, 45), (-70, 46.5), (-67.8, 47.1), (-67, 45), (-62, 42), (-50, 45),
         (-50, 54), (-60, 61), (-60, 66), (-68, 74), (-74.5, 78), (-70, 80), (-64, 82), (-62, 84), (-141, 84)],
        # British Guiana
        [(-61, 8.6), (-56.5, 6), (-56.5, 3.5), (-57.5, 1.4), (-59.8, 1.2), (-60.4, 4), (-61.4, 5.5), (-62, 9), (-58, 9)],
        # India, Burma and Ceylon (Nepal and Bhutan painted back below)
        [(61, 25), (62, 29.5), (66, 30), (69.5, 33.5), (71, 36.5), (74.5, 37.2), (77, 35.6), (79, 34.5), (79, 31),
         (81, 30.2), (84, 28.5), (88, 27.5), (92, 27.6), (96, 28.8), (97.5, 28), (98.5, 25), (98, 24), (99.2, 22),
         (100.5, 20.4), (98.5, 16.5), (98.6, 10.5), (97, 8), (80, 4), (70, 8), (60, 22)],
        # Malaya and the Straits
        [(100.2, 6.5), (101.5, 5.8), (102.2, 6.2), (105, 3), (105, 0.8), (103, 0.8), (99.5, 3.5)],
        # North Borneo, Sarawak and Brunei
        [(109.4, 1.6), (111, 1), (114, 4), (115.5, 4.3), (117, 4.2), (118.5, 4.3), (120, 5), (117.5, 8.5), (110, 3)],
        # British New Guinea
        [(141, -9.3), (141, -6.3), (147.5, -7.7), (150.2, -8.4), (152.5, -10), (152, -12), (146, -12), (141, -10)],
        # Australia and Tasmania
        [(112, -12), (128, -12), (136, -11), (140, -10.3), (146, -10.3), (155, -12), (155, -45), (112, -45)],
        # New Zealand
        [(165, -33), (180, -33), (180, -48), (165, -48)],
        # Fiji
        [(176.5, -15.5), (180, -15.5), (180, -19.5), (176.5, -19.5)],
        [(-180, -15.5), (-178.5, -15.5), (-178.5, -19.5), (-180, -19.5)],
        # the Cape, Natal, Bechuanaland and the Company's lands to the Zambezi (the Boer republics painted back below)
        [(16.5, -28.6), (20, -28.4), (20, -22), (21, -18.3), (25, -17.8), (28, -16.4), (30.4, -15.6), (32.9, -16.7),
         (32.7, -18.8), (33, -19.9), (32.5, -21.3), (31.3, -22.4), (31.9, -24.5), (32.1, -26.8), (32.9, -26.9),
         (34, -30), (28, -36), (18, -36), (15, -29)],
        # the Gambia, Sierra Leone, the Gold Coast, Lagos and the Niger
        [(-17.2, 13.65), (-13.8, 13.65), (-13.8, 13.1), (-17.2, 13.1)],
        [(-13.4, 9.2), (-12.5, 10), (-11, 10), (-10.3, 8.5), (-11.5, 6.9), (-14.5, 6), (-14.5, 9)],
        [(-3.2, 3), (-3.2, 5.1), (-2.6, 8), (-2.8, 11), (-0.1, 11), (0.5, 8.5), (0.6, 7), (1.2, 6.1), (1.2, 3)],
        [(2.7, 6.3), (2.7, 9.5), (3.6, 11.7), (3.7, 13.6), (6, 13.6), (9, 12.8), (13.6, 13.6), (14, 12.9), (12.5, 9.2),
         (11, 6.9), (8.6, 4.6), (5, 2), (2.7, 2)],
        # British East Africa and Uganda
        [(39.2, -4.7), (37.6, -3), (34, -1), (29.7, -1.2), (29.8, 1), (31, 3.7), (34, 4.6), (36, 4.5), (41.9, 4),
         (41, -1.7), (42, -3), (40, -6)],
        # British Somaliland and Aden
        [(43.2, 11.4), (44, 9), (47, 8), (49, 9.5), (51, 11.5), (51, 12.5), (43, 12.2)],
        [(44.3, 12.6), (45.6, 12.6), (45.6, 13.3), (44.3, 13.3)],
    ],
    'france': [
        # France (Alsace-Lorraine is German until 1918) and Corsica
        [(-5.5, 48.6), (-1.8, 49.9), (1.5, 51.2), (2.6, 51.1), (4.2, 49.9), (5.9, 49.5), (5.95, 49.1), (6.4, 48.8),
         (7.0, 48.3), (7.1, 47.6), (6.1, 46.2), (7, 45.9), (6.7, 45), (7.6, 43.8), (9.7, 43.1), (9.7, 41.35),
         (7.5, 41.35), (3.2, 42.4), (-1.8, 43.4), (-3, 44), (-6, 47)],
        # Algeria and Tunisia
        [(-2, 35.1), (-1.7, 34), (-1.2, 32.5), (-1.5, 30), (10, 30), (9.5, 32), (11.5, 33.1), (12, 38), (-2, 38)],
        # Senegal, the French Sudan, Guinea and the Ivory Coast
        [(-17.6, 16.6), (-12, 15), (-11.3, 15.6), (-5, 15.6), (-4.5, 11), (-2.6, 11), (-2.6, 3), (-8, 3), (-18, 10),
         (-18, 16.6)],
        # Porto-Novo (Dahomey coast)
        [(1.7, 6.2), (2.7, 6.3), (2.7, 9), (1.7, 9), (1.7, 3), (2.7, 3)],
        # the French Congo and Gabon
        [(9.5, 2.2), (16, 2.2), (16.2, 3.6), (18.6, 3.5), (17.8, -1), (16.2, -2.1), (15.3, -4.3), (12.6, -4.4),
         (11, -4.7), (8, -3), (8, 2.2)],
        # Madagascar, Indochina, New Caledonia, Tahiti, French Guiana, Obock
        [(42, -11), (52, -11), (52, -27), (42, -27)],
        [(102.2, 22.4), (104, 22.8), (106.7, 22.8), (108, 21.6), (110, 21), (110, 8), (104.5, 8.5), (102.3, 12),
         (102.5, 13.6), (104, 14.4), (105.5, 14.3), (106, 13.9), (107.5, 14.6), (107.5, 15), (107, 16.3),
         (105.5, 18.2), (104, 19.5), (104.5, 20.5), (103, 20.8)],
        [(163, -19), (169, -19), (169, -23), (163, -23)],
        [(-152, -16), (-149, -16), (-149, -18.5), (-152, -18.5)],
        [(-54.5, 5.8), (-51.6, 4.2), (-52, 2.2), (-54.2, 2.2), (-55, 6)],
        [(42.4, 11.0), (43.6, 11.0), (43.6, 12.7), (42.4, 12.7)],
    ],
    'germany': [
        # the German Empire (with Alsace-Lorraine)
        [(7.0, 53.4), (7.1, 52.2), (6.0, 51.8), (6.1, 50.7), (6.4, 50.3), (6.5, 49.5), (5.9, 49.5), (5.95, 49.1),
         (6.4, 48.8), (7.0, 48.3), (7.1, 47.6), (7.6, 47.6), (9, 47.7), (10, 47.5), (13, 47.5), (13.8, 48.6),
         (12.5, 49.7), (12.1, 50.3), (13, 50.6), (14.3, 51), (15, 51), (16.3, 50.6), (16.6, 50.2), (17.7, 50.3),
         (18.8, 50), (18.6, 51.2), (18.0, 51.6), (18.5, 52.5), (19.2, 53), (20, 53.2), (22.8, 54.3), (22.9, 54.4),
         (22.7, 55.0), (21.2, 55.3), (21.2, 56), (14, 55), (10.5, 55), (9.7, 55.4), (8.6, 55.45), (8, 55.5),
         (6.5, 54)],
        # Togo, Kamerun, South West Africa, East Africa
        [(-0.1, 11), (0.9, 11), (1.6, 9), (1.7, 6.2), (1.7, 3), (1.2, 3), (1.2, 6.1), (0.6, 7), (0.5, 8.5)],
        [(8.6, 4.6), (12.5, 9.2), (14.2, 12.8), (15.1, 10.5), (15.5, 7.5), (16.2, 3.6), (16, 2.2), (9.6, 2.2), (8, 4)],
        [(11.7, -17.2), (13.5, -17.4), (18.5, -17.4), (23.3, -17.9), (25, -17.8), (24.2, -18.1), (21, -18.3),
         (20, -22), (20, -28.4), (16.5, -28.6), (10, -28), (10, -17)],
        [(39.2, -4.7), (37.6, -3), (34, -1), (30.7, -1), (29, -1.5), (29.3, -4.5), (30.5, -8.2), (32.9, -9.4),
         (34.5, -11.5), (40.4, -10.4), (42, -10), (42, -5)],
        # German New Guinea, the Bismarck Archipelago, the northern Solomons, the Marshalls
        [(141, -2), (141, -6.3), (147.5, -7.7), (150.2, -8.4), (152, -7), (156, -7), (156, -1), (146, -1)],
        [(160, 4), (173, 4), (173, 15), (160, 15)],
    ],
    'us': [
        # the United States (Hawaiʻi is still a kingdom: not coloured)
        [(-124.8, 49), (-95, 49), (-89, 48), (-83, 46), (-82.5, 42), (-79, 43), (-76, 44.5), (-74.7, 45), (-71.5, 45),
         (-70, 46.5), (-67.8, 47.1), (-67, 45), (-66, 44), (-75, 30), (-80, 24), (-90, 26), (-97.1, 25.9),
         (-99.5, 27.5), (-101.4, 29.8), (-104.5, 29.6), (-106.5, 31.8), (-108.2, 31.8), (-111, 31.3), (-114.8, 32.5),
         (-117.1, 32.5), (-125, 32), (-126, 49)],
        # Alaska and the Aleutians
        [(-141, 72), (-141, 60.3), (-136.5, 59.4), (-133.5, 57.7), (-130.6, 56.0), (-130, 54.7), (-140, 50), (-180, 50), (-180, 54), (-175, 62.5),
         (-170, 64.2), (-168.8, 65.5), (-168.8, 72)],
        [(172, 50), (180, 50), (180, 56), (172, 56)],
    ],
}
NEUTRAL = [  # plain land painted back over a neighbour's shape
    [(80, 30.5), (80, 28.8), (84, 27.4), (88, 26.4), (88.2, 27.9), (86, 28.2), (84, 29.2), (81.2, 30.4)],   # Nepal
    [(88.8, 26.8), (92.1, 26.8), (92.1, 28.3), (89.5, 28.3)],                                               # Bhutan
    [(25.3, -25.7), (27, -23.5), (29.3, -22.2), (31.3, -22.4), (31.9, -24.5), (31.9, -25.8), (31, -25.9),
     (30.8, -27.4), (29.8, -27.3), (29.3, -27.2), (28.7, -28.6), (27.3, -29.6), (27, -30.4), (25, -29.8),
     (24.6, -28.5), (24.7, -27)],                                                                           # Transvaal, Orange Free State
    [(31, -25.9), (31.9, -25.8), (32.1, -26.8), (31, -27.3)],                                               # Swaziland
    [(-11.5, 6.9), (-10.3, 8.5), (-9.5, 8.5), (-8.5, 7.5), (-7.5, 4.4), (-7.5, 3), (-12, 3)],               # Liberia
    [(-16.8, 12.35), (-13.7, 12.65), (-13.7, 12.0), (-15, 10.8), (-17.5, 11), (-17.5, 12.35)],             # Portuguese Guinea
    [(9.3, 1), (11.3, 1), (11.3, 2.2), (9.8, 2.3), (9, 2)],                                                 # Río Muni (Spain)
    [(12.2, -4.4), (13.1, -4.6), (12.9, -5.9), (12.2, -6), (11.5, -5)],                                     # Cabinda (Portugal)
]


# ---------------------------------------------------------------- the illustrations (flat vector, poster style)
# Steamships, the steamer routes and the coaling stations that Mahan's argument turns on, a compass rose, a title
# ribbon and two medallions (a steamer, a lighthouse). No people: the figures round the old imperial maps were
# stereotypes, and our people are the Flow cut-outs.
CREAM2, RED, MUSTARD, SUN, ROCK = '#f4ead2', '#a8473a', '#c9a24a', '#f3c95a', '#6b625a'
RIB, RIB_DK, RIB_FOLD = '#f4ead2', '#cdb98f', '#9e8c66'
FONT = "Rockwell, Georgia, serif"

ROUTES = [  # (lon, lat) waypoints; drawn as smooth dashed lines
    [(-5, 49.5), (-10, 44), (-9.8, 38), (-5.6, 35.95), (0, 37), (14.5, 35.6), (28, 33.6), (32.4, 31.4), (32.6, 29.5),
     (34.5, 26), (38, 20), (42.5, 13.5), (45, 12.4)],                                           # London - Suez - Aden
    [(45, 12.4), (55, 13.5), (65, 16), (72.6, 18.8)],                                           # Aden - Bombay
    [(45, 12.4), (55, 10), (68, 7.5), (79.7, 6.7), (90, 5.6), (96, 5.8), (100, 3), (103.8, 1.2), (106, 4), (110, 10),
     (114.2, 22.1)],                                                                             # Aden - Ceylon - Singapore - Hong Kong
    [(79.7, 6.7), (92, -12), (108, -30), (115, -35.6), (125, -35.5), (135, -36), (144.6, -39.2), (150.5, -37.5),
     (151.4, -33.9)],                                                                            # Ceylon - Australia
    [(-5, 49.5), (-12, 40), (-19, 28), (-19.5, 15), (-14, 0), (-5.7, -15.9), (8, -27), (18.3, -34)],   # London - the Cape
    [(-6, 51), (-11, 51), (-25, 50), (-45, 45), (-60, 41.5), (-73.8, 40.4)],                     # Liverpool - New York
    [(-122.6, 37.7), (-135, 31), (-150, 24), (-157.9, 21.2), (-170, 27), (175, 32), (155, 34), (139.8, 35.2)],  # San Francisco - Honolulu - Yokohama
    [(-157.9, 21.2), (-165, 5), (-171.8, -13.6), (-178, -25), (175, -34.5), (170, -36), (160, -35.5), (151.4, -33.9)],  # Honolulu - Samoa - Sydney
]
COALING = [(-5.35, 36.1), (14.5, 35.9), (32.3, 31.3), (45, 12.8), (72.8, 18.9), (79.85, 6.93), (103.85, 1.29),
           (114.17, 22.3), (151.2, -33.9), (18.4, -33.9), (-5.7, -15.95), (-63.6, 44.6), (-123.4, 48.4), (178.4, -18.1),
           (-157.86, 21.3)]
SHIPS = [(-47, 33, -1), (63, 1.5, 1), (-12, -22, 1), (-141, 27.5, -1), (165, 25, -1), (-168, -38, 1), (60, -19, -1)]
SEA_LABELS = [('PACIFIC  OCEAN', -128, 9, 34), ('INDIAN  OCEAN', 74, -33, 30), ('ATLANTIC', -46, 22, 22)]
COMPASS = (-118, -34)


def norm_lon(lon):
    while lon < LON0:
        lon += 360
    while lon >= LON0 + 360:
        lon -= 360
    return lon


def pxy(lon, lat):
    return xy(norm_lon(lon), lat)


def smooth(pts):
    """Catmull-Rom through the points, as cubic Beziers"""
    d = f'M{pts[0][0]:.1f},{pts[0][1]:.1f}'
    for i in range(len(pts) - 1):
        p0, p1, p2 = pts[max(i - 1, 0)], pts[i], pts[i + 1]
        p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f'C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}'
    return d


def route_d(rt):
    lons = [norm_lon(rt[0][0])]
    for lo, _ in rt[1:]:                                       # unwrap so the line never jumps across the map
        d = (lo - lons[-1] + 180) % 360 - 180
        lons.append(lons[-1] + d)
    return ''.join(smooth([xy(lo, la, off) for lo, (_, la) in zip(lons, rt)]) for off in (0, 360, -360))


def _ship():
    win = ''.join(f'<circle cx="{x}" cy="-16" r="1.7"/>' for x in (-24, -16, -8, 0, 8, 14))
    return (f'<g id="ship">'
            f'<g fill="{CREAM2}" stroke="{INK}" stroke-width="1"><circle cx="-36" cy="-68" r="11"/><circle cx="-19" cy="-62" r="9"/>'
            f'<circle cx="-6" cy="-53" r="7"/></g>'
            f'<g stroke="{INK}" stroke-linecap="round"><line x1="-38" y1="-10" x2="-38" y2="-54" stroke-width="2.6"/>'
            f'<line x1="32" y1="-10" x2="32" y2="-50" stroke-width="2.6"/>'
            f'<path d="M-38,-54 L-56,-10 M-38,-54 L32,-50 M32,-50 L58,-10" stroke-width="0.9" fill="none"/></g>'
            f'<rect x="-9" y="-46" width="15" height="26" fill="{MUSTARD}" stroke="{INK}" stroke-width="1.6"/>'
            f'<rect x="-9" y="-46" width="15" height="6" fill="{INK}"/>'
            f'<rect x="-32" y="-23" width="52" height="13" fill="{CREAM2}" stroke="{INK}" stroke-width="1.6"/>'
            f'<g fill="{INK}">{win}</g>'
            f'<path d="M-55,-10 L60,-10 L47,10 L-47,10 Z" fill="{INK}"/>'
            f'<path d="M-50,4 L51,4 L47,10 L-47,10 Z" fill="{RED}"/>'
            f'<path d="M-66,15 q8,-5 16,0 t16,0 t16,0 t16,0 t16,0 t16,0 t16,0 t16,0" stroke="{CREAM2}" stroke-width="1.8" '
            f'fill="none" stroke-linecap="round"/></g>')


def _compass(R=90):
    s = [f'<g id="compass">',
         f'<circle r="{R * 0.72:.0f}" fill="{CREAM2}" fill-opacity="0.18" stroke="{INK}" stroke-width="1.6"/>',
         f'<circle r="{R * 0.64:.0f}" fill="none" stroke="{INK}" stroke-width="0.8"/>']
    for k in range(72):                                        # ticks between the rings
        a_ = math.radians(k * 5)
        r0 = R * (0.64 if k % 2 == 0 else 0.68)
        s.append(f'<line x1="{r0 * math.sin(a_):.1f}" y1="{-r0 * math.cos(a_):.1f}" x2="{R * 0.72 * math.sin(a_):.1f}" '
                 f'y2="{-R * 0.72 * math.cos(a_):.1f}" stroke="{INK}" stroke-width="0.8"/>')
    for k in (1, 3, 5, 7, 0, 2, 4, 6):                         # short points under the long ones
        L = R if k % 2 == 0 else R * 0.58
        w = L * (0.17 if k % 2 == 0 else 0.2)
        a_ = math.radians(k * 45)
        tip = (L * math.sin(a_), -L * math.cos(a_))
        sl = (w * math.sin(a_ - math.pi / 2), -w * math.cos(a_ - math.pi / 2))
        sr = (-sl[0], -sl[1])
        s.append(f'<path d="M0,0 L{tip[0]:.1f},{tip[1]:.1f} L{sl[0]:.1f},{sl[1]:.1f} Z" fill="{INK}" stroke="{INK}" stroke-width="1"/>')
        s.append(f'<path d="M0,0 L{tip[0]:.1f},{tip[1]:.1f} L{sr[0]:.1f},{sr[1]:.1f} Z" fill="{CREAM2}" stroke="{INK}" stroke-width="1"/>')
    s.append(f'<circle r="6" fill="{RED}" stroke="{INK}" stroke-width="1.4"/>')
    s.append(f'<text y="{-R - 10}" text-anchor="middle" font-family="{FONT}" font-weight="bold" font-size="26" fill="{INK}">N</text>')
    s.append('</g>')
    return ''.join(s)


def _medallion_art():
    sky = f'<rect x="-50" y="-50" width="100" height="100" fill="#efe0bb"/>'
    sea = lambda y: (f'<rect x="-50" y="{y}" width="100" height="{50 - y}" fill="{SEA}"/>'
                     f'<path d="M-50,{y + 9} q6,-4 12,0 t12,0 t12,0 t12,0 t12,0 t12,0 t12,0 t12,0 t12,0" stroke="{CREAM2}" '
                     f'stroke-width="1.4" fill="none" opacity="0.8"/>')
    ship = (f'<g id="m_ship">{sky}<circle cx="20" cy="-14" r="13" fill="{SUN}"/>{sea(12)}'
            f'<use href="#ship" transform="translate(-3,14) scale(0.56)"/></g>')
    light = (f'<g id="m_light">{sky}'
             f'<path d="M0,-27 L-50,-44 L-50,-12 Z M0,-27 L50,-44 L50,-12 Z" fill="{SUN}" opacity="0.55"/>'
             f'{sea(22)}'
             f'<path d="M-30,50 L-24,30 L-12,22 L14,22 L24,30 L32,50 Z" fill="{ROCK}" stroke="{INK}" stroke-width="1.4"/>'
             f'<path d="M-9,23 L9,23 L6,-18 L-6,-18 Z" fill="{CREAM2}" stroke="{INK}" stroke-width="1.6"/>'
             f'<path d="M-7.9,8 L7.9,8 L7.3,0 L-7.3,0 Z M-6.8,-8 L6.8,-8 L6.4,-14 L-6.4,-14 Z" fill="{RED}"/>'
             f'<rect x="-10" y="-21" width="20" height="3.5" fill="{INK}"/>'
             f'<rect x="-5.5" y="-31" width="11" height="10" fill="{SUN}" stroke="{INK}" stroke-width="1.4"/>'
             f'<path d="M-8,-31 L8,-31 L0,-39 Z" fill="{INK}"/></g>')
    return ship + light


ART_DEFS = (_ship() + _compass() + _medallion_art() +
            f'<g id="coal"><circle r="10.5" fill="{CREAM2}" stroke="{INK}" stroke-width="1.8"/>'
            f'<g stroke="{INK}" stroke-width="1.7" fill="none" stroke-linecap="round"><circle cx="0" cy="-5" r="2"/>'
            f'<path d="M0,-3 V6.5 M-4,-0.5 H4 M-5.8,2.5 Q-5,7 0,7 Q5,7 5.8,2.5"/></g></g>'
            f'<path id="wave" d="M-10,0 q5,-5 10,0 t10,0"/>'
            '<clipPath id="medclip"><circle r="44"/></clipPath>')


def waves(rings):
    """little wave strokes scattered over open sea (kept off land and away from the other art)"""
    import random
    rnd = random.Random(7)
    boxes = []
    for r in rings:
        xs, ys = [p[0] for p in r], [p[1] for p in r]
        boxes.append((min(xs), min(ys), max(xs), max(ys), r))

    def inside(lon, lat):
        lon = (lon + 180) % 360 - 180
        for x0, y0, x1, y1, r in boxes:
            if x0 <= lon <= x1 and y0 <= lat <= y1:
                c = False
                j = len(r) - 1
                for i in range(len(r)):
                    xi, yi = r[i]
                    xj, yj = r[j]
                    if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
                        c = not c
                    j = i
                if c:
                    return True
        return False

    keep_off = [pxy(lo, la) for lo, la, _ in SHIPS] + [pxy(*COMPASS)] + [pxy(lo, la) for _, lo, la, _ in SEA_LABELS]
    out = []
    lat = -50.0
    row = 0
    while lat < 74:
        lon = LON0 + (row % 2) * 5.5
        while lon < LON0 + 360:
            lo, la = lon + rnd.uniform(-2.5, 2.5), lat + rnd.uniform(-2, 2)
            x, y = xy(lo, la)
            far = all(math.hypot(x - kx, y - ky) > 95 for kx, ky in keep_off)
            if far and not any(inside(lo + dx, la + dy) for dx, dy in ((0, 0), (2.5, 0), (-2.5, 0), (0, 2), (0, -2))):
                out.append(f'<use href="#wave" x="{x:.0f}" y="{y:.0f}"/>')
            lon += 11
        lat += 8
        row += 1
    return f'<g stroke="#ffffff" stroke-opacity="0.32" stroke-width="1.6" fill="none" stroke-linecap="round">{"".join(out)}</g>'


def sea_art():
    s = [f'<path d="{"".join(route_d(r) for r in ROUTES)}" fill="none" stroke="{INK}" stroke-opacity="0.6" '
         f'stroke-width="2" stroke-dasharray="8 6" stroke-linecap="round"/>']
    for lo, la in COALING:
        x, y = pxy(lo, la)
        s.append(f'<use href="#coal" transform="translate({x:.1f},{y:.1f})"/>')
    for text, lo, la, size in SEA_LABELS:
        x, y = pxy(lo, la)
        s.append(f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="middle" font-family="Georgia, serif" font-style="italic" '
                 f'font-size="{size}" letter-spacing="{size * 0.35:.0f}" fill="{CREAM2}" fill-opacity="0.9">{text}</text>')
    x, y = pxy(*COMPASS)
    s.append(f'<use href="#compass" transform="translate({x:.0f},{y:.0f})"/>')
    for lo, la, d in SHIPS:
        x, y = pxy(lo, la)
        s.append(f'<use href="#ship" transform="translate({x:.0f},{y:.0f}) scale({0.62 * d},0.62)"/>')
    return ''.join(s)


def neatline():
    """the degree band round the map: alternating ink and paper blocks every 15 degrees"""
    b = 10
    s = [f'<rect x="{MX0 - b}" y="{MY0 - b}" width="{MX1 - MX0 + 2 * b}" height="{MY1 - MY0 + 2 * b:.1f}" fill="none" '
         f'stroke="{INK}" stroke-width="2"/>']
    seg = (MX1 - MX0) / 24
    for k in range(0, 24, 2):
        for y in (MY0 - b, MY1):
            s.append(f'<rect x="{MX0 + k * seg:.1f}" y="{y:.1f}" width="{seg:.1f}" height="{b}" fill="{INK}"/>')
    edges = [LAT_S] + list(range(-45, 76, 15)) + [LAT_N]
    for i in range(0, len(edges) - 1, 2):
        y0, y1 = xy(0, edges[i + 1])[1], xy(0, edges[i])[1]
        for x in (MX0 - b, MX1):
            s.append(f'<rect x="{x}" y="{y0:.1f}" width="{b}" height="{y1 - y0:.1f}" fill="{INK}"/>')
    s.append(f'<rect x="{MX0}" y="{MY0}" width="{MX1 - MX0}" height="{MY1 - MY0:.1f}" fill="none" stroke="{INK}" stroke-width="2"/>')
    return ''.join(s)


def ribbon(cx, cy, w, text, h=62):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    t, dy = 78, 12                                             # tail length, how far the tails hang below
    s = []
    for sx, xe in ((-1, x0), (1, x1)):
        xi = xe - sx * 26                                      # the tail starts under the band
        xo = xe + sx * t
        s.append(f'<path d="M{xi},{y0 + dy} L{xo},{y0 + dy} L{xo - sx * 22},{cy + dy} L{xo},{y1 + dy} L{xi},{y1 + dy} Z" '
                 f'fill="{RIB_DK}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>')
        s.append(f'<path d="M{xe},{y1} L{xe - sx * 26},{y1 + dy} L{xe - sx * 26},{y1} Z" fill="{RIB_FOLD}" stroke="{INK}" '
                 f'stroke-width="2" stroke-linejoin="round"/>')
    s.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{RIB}" stroke="{INK}" stroke-width="2.6"/>')
    s.append(f'<rect x="{x0 + 7}" y="{y0 + 7}" width="{w - 14}" height="{h - 14}" fill="none" stroke="{INK}" stroke-width="0.9"/>')
    s.append(f'<text x="{cx}" y="{cy + 17}" text-anchor="middle" font-family="{FONT}" font-weight="bold" font-size="46" '
             f'letter-spacing="9" fill="{INK}">{text}</text>')
    return ''.join(s)


def medallion(cx, cy, art):
    return (f'<g transform="translate({cx},{cy})"><circle r="50" fill="{CREAM2}" stroke="{INK}" stroke-width="1.2"/>'
            f'<g clip-path="url(#medclip)"><use href="#{art}"/></g>'
            f'<circle r="44" fill="none" stroke="{INK}" stroke-width="2.6"/></g>')


def legend(ly):
    items = [('chip', col, lbl) for _, lbl, col in POWERS] + [('route', None, 'STEAMER ROUTE'), ('coal', None, 'COALING STATION')]
    fs, gap = 26, 40
    widths = [len(lbl) * fs * 0.74 + (70 if kind == 'route' else 46) for kind, _, lbl in items]
    x = W / 2 - (sum(widths) + gap * (len(items) - 1)) / 2
    s = []
    for (kind, col, lbl), wd in zip(items, widths):
        if kind == 'chip':
            s.append(f'<rect x="{x:.0f}" y="{ly - 26:.0f}" width="32" height="32" fill="{col}" stroke="{INK}" stroke-width="2"/>')
            tx = x + 44
        elif kind == 'route':
            s.append(f'<line x1="{x:.0f}" y1="{ly - 10:.0f}" x2="{x + 56:.0f}" y2="{ly - 10:.0f}" stroke="{INK}" stroke-opacity="0.7" '
                     f'stroke-width="2.4" stroke-dasharray="8 6" stroke-linecap="round"/>')
            tx = x + 68
        else:
            s.append(f'<use href="#coal" transform="translate({x + 14:.0f},{ly - 10:.0f}) scale(1.3)"/>')
            tx = x + 44
        s.append(f'<text x="{tx:.0f}" y="{ly:.0f}" font-family="{FONT}" font-weight="bold" font-size="{fs}" letter-spacing="2" '
                 f'fill="{INK}">{lbl}</text>')
        x += wd + gap
    return ''.join(s)


def build():
    land = json.load(open(os.path.join(EP, 'assets', 'geo', 'ne_50m_land.geojson'), encoding='utf-8'))
    rings = []
    for f in land['features']:
        g = f['geometry']
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for p in polys:
            rings += p
    land_d = wrapped(rings)

    grat = []                                                    # graticule every 15 degrees, faint, like the wall map
    for k in range(25):
        x = MX0 + math.radians(15 * k) * SCALE
        grat.append(f'M{x:.1f},{MY0}V{MY1:.1f}')
    for lat in range(-45, 76, 15):
        y = xy(0, lat)[1]
        grat.append(f'M{MX0},{y:.1f}H{MX1}')

    s = []
    a = s.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    a('<defs>')
    a(f'<clipPath id="box"><rect x="{MX0}" y="{MY0}" width="{MX1 - MX0}" height="{MY1 - MY0:.1f}"/></clipPath>')
    a(f'<path id="landp" d="{land_d}"/>')
    a('<clipPath id="land"><use href="#landp" clip-rule="evenodd"/></clipPath>')
    a('<filter id="shadow" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="2.2"/></filter>')
    a(ART_DEFS)
    a('</defs>')
    a(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
    # the map
    a('<g clip-path="url(#box)">')
    a(f'<rect x="{MX0}" y="{MY0}" width="{MX1 - MX0}" height="{MY1 - MY0:.1f}" fill="{SEA}"/>')
    a(f'<path d="{"".join(grat)}" stroke="#ffffff" stroke-opacity="0.16" stroke-width="1.2" fill="none"/>')
    a(waves(rings))
    a(f'<use href="#landp" transform="translate(3,4)" fill="{SEA_DK}" fill-rule="evenodd" opacity="0.75" filter="url(#shadow)"/>')
    a(f'<use href="#landp" fill="{LAND}" fill-rule="evenodd"/>')
    a('<g clip-path="url(#land)">')
    for key, _, col in POWERS:
        if not PLAIN and ONLY in (None, key):
            a(f'<path d="{wrapped(T[key])}" fill="{col}" stroke="{col}" stroke-width="0.6"/>')
    a(f'<path d="{wrapped(NEUTRAL)}" fill="{LAND}"/>')
    # borders between powers: the same shapes, outlined thinly in paper so neighbours read apart
    for key, _, col in POWERS:
        if not PLAIN and ONLY in (None, key):
            a(f'<path d="{wrapped(T[key])}" fill="none" stroke="{PAPER}" stroke-opacity="0.55" stroke-width="1"/>')
    a('</g>')
    a(f'<use href="#landp" fill="none" stroke="{INK}" stroke-opacity="0.35" stroke-width="0.7"/>')
    a(sea_art())
    a('</g>')
    a(neatline())
    # frame, title ribbon, the two medallions, legend
    a(f'<rect x="22" y="22" width="{W - 44}" height="{H - 44}" fill="none" stroke="{INK}" stroke-width="2.5"/>')
    a(f'<rect x="30" y="30" width="{W - 60}" height="{H - 60}" fill="none" stroke="{INK}" stroke-width="0.8"/>')
    a(ribbon(W / 2, 68, 800, 'THE EMPIRES · 1890'))
    a(medallion(W / 2 - 545, 68, 'm_ship'))
    a(medallion(W / 2 + 545, 68, 'm_light'))
    a(legend(MY1 + 50))
    a('</svg>')
    return '\n'.join(s)


def render_png(svg_path, png_path):
    html = svg_path[:-4] + '.html'
    with open(html, 'w', encoding='utf-8') as f:
        f.write('<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;padding:0;overflow:hidden}'
                'img{display:block}</style></head><body>'
                f'<img src="{os.path.basename(svg_path)}" width="{W}" height="{H}"></body></html>')
    for exe in (r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
                r'C:\Program Files\Google\Chrome\Application\chrome.exe', 'chromium', 'google-chrome'):
        try:
            prof = os.path.join(os.environ.get('TEMP', '/tmp'), 'empire_map_profile')
            subprocess.run([exe, '--headless=new', f'--user-data-dir={prof}', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                            f'--window-size={W},{H}', f'--screenshot={png_path}', 'file:///' + html.replace('\\', '/')],
                           check=True, timeout=120, capture_output=True)
            for _ in range(60):                                  # Edge can hand back before the file lands
                if os.path.exists(png_path):
                    break
                time.sleep(0.5)
            else:
                continue
            os.remove(html)
            return exe
        except (OSError, subprocess.CalledProcessError):
            continue
    sys.exit('no headless browser found to rasterise the SVG')


PLAIN = '--plain' in sys.argv             # the same map with no empire colours (the desk scene inks them in over it)
ONLY = next((a_[7:] for a_ in sys.argv if a_.startswith('--only=')), None)   # one power's colours only (an ink layer)

if __name__ == '__main__':
    os.makedirs(OUT_DIR, exist_ok=True)
    stem = 'board_empires_plain' if PLAIN else f'board_empires_{ONLY}' if ONLY else 'board_empires'
    svg = os.path.join(OUT_DIR, stem + '.svg')
    with open(svg, 'w', encoding='utf-8') as f:
        f.write(build())
    png = os.path.join(OUT_DIR, stem + '.png')
    if os.path.exists(png):
        os.remove(png)
    print('svg', svg, os.path.getsize(svg) // 1024, 'KB; png via', render_png(svg, png))
