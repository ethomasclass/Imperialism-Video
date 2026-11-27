# USS Maine (the second-class battleship of 1895) as she lay at Havana in February 1898, for the world sets: Ep 1's
# closing tease and Ep 2 (the arrival, the night of February 15, the wreck). Built after the photograph
# ep2/img/archival/ch05_maine_at_anchor_1898book.jpg and the Flow plates ep1/flow/in/maine/m4, m5 (which get the two
# turrets wrong: they were at opposite corners, forward to starboard, aft to port).
#   - white hull with a ram bow, a red-brown boot at the waterline, rows of portholes
#   - three deckhouses (forward, midship, after) with the two turrets between them, en echelon and overhanging the sides
#   - two tall plain buff funnels close together amidships, cowl ventilators, six boats on curved davits
#   - two military masts, each with a round fighting top and a light yard; bridge and conning tower forward
# Local frame: bow toward +x, port side +y, z = 0 at the waterline, the origin amidships. About 99 m long, 17.4 m beam.
# Use: exec this file with box, cyl, ico, mesh_from, empty, mat, lin in its globals, then
#   M = build_maine('maine', night=False)   ->  {'root', 'fwd', 'aft', 'lamps': [(local xyz, kind)], 'L', 'fx', 'ZD'}
# Everything forward of FWD_F (the part destroyed by the explosion) hangs from M['fwd'], the rest from M['aft'], so the
# forward third can be hidden, shaken or swapped for the wreck. Lamp points are returned, not made: the scene decides
# (night scenes put small emissive lamps there; day scenes ignore them).
import bpy, bmesh, math, random
from mathutils import Vector

M_HULL, M_HULL_SH, M_BOOT, M_DECK = '#ece4d0', '#d6cfbc', '#8a3f30', '#b9a987'
M_BUFF, M_BUFF_DK, M_SPAR, M_RIG, M_GUN, M_PORT = '#c9a66b', '#a58450', '#b8975e', '#3e3832', '#4a4b48', '#34332f'
M_BOAT, M_TOP = '#f2ecdc', '#8f8a7c'
FWD_F = 0.66                                                 # forward of this (0 stern .. 1 bow) is the destroyed part


def build_maine(name='maine', night=False):
    L, B, ZD, SH = 98.9, 17.4, 3.5, 2.6                       # length, beam, main deck above water, deckhouse height
    root = empty(name, (0, 0, 0))
    fwd = empty(name + '_fwd', (0, 0, 0), parent=root)
    aft = empty(name + '_aft', (0, 0, 0), parent=root)
    lamps = []
    made = []

    def keep(ob, x=None):
        """hang the part from the forward or after group by where it sits"""
        if x is None:
            x = sum((Vector(c) for c in ob.bound_box), Vector()).x / 8
        ob.parent = fwd if x > fx(FWD_F) else aft
        made.append(ob)
        return ob

    def fx(f):
        return -L / 2 + f * L

    def hw(f):
        """half-breadth at the deck: a full, rounded stern, a long parallel middle, a fine bow"""
        if f < 0.16:
            return B / 2 * math.sqrt(max(0.0, 1 - ((0.16 - f) / 0.17) ** 2)) * 0.96
        if f < 0.72:
            return B / 2
        return max(0.12, B / 2 * (1 - ((f - 0.72) / 0.28) ** 1.9))

    def hwl(f):
        return hw(f) * (0.9 if f < 0.16 else 0.97)

    def loft(nm, sections, col, cap=True):
        n = len(sections[0])
        verts = [v for s in sections for v in s]
        faces = []
        for j in range(len(sections) - 1):
            for i in range(n - 1):
                a = j * n + i
                faces.append((a, a + 1, a + n + 1, a + n))
        if cap:
            faces.append(tuple(range(n))[::-1])
            faces.append(tuple(range((len(sections) - 1) * n, len(sections) * n)))
        return mesh_from(nm, verts, faces, col)

    def line(nm, p0, p1, r=0.045, col=M_RIG):
        return cyl(nm, p0, p1, r, r, col, n=4)

    # ---- the hull, in two lofts that meet at FWD_F; the ram: below the water the stem runs out ahead of the deck
    def section(f):
        x, h, hl = fx(f), hw(f), hwl(f)
        ram = 3.2 * max(0.0, (f - 0.9) / 0.1) ** 1.5         # the forefoot reaches forward under water
        sx = 2.2 * max(0.0, (0.06 - f) / 0.06)               # the counter: the lower hull starts further forward
        return [(x, -h, ZD), (x, -h * 1.0, ZD * 0.5), (x + sx * 0.6 + ram * 0.35, -hl, 0.0), (x + sx + ram, -hl * 0.62, -3.4),
                (x + sx + ram, 0.0, -6.4), (x + sx + ram, hl * 0.62, -3.4), (x + sx * 0.6 + ram * 0.35, hl, 0.0),
                (x, h * 1.0, ZD * 0.5), (x, h, ZD)]
    ST = [0.0, 0.012, 0.03, 0.055, 0.085, 0.12, 0.16, 0.24, 0.34, 0.46, 0.58, FWD_F, 0.72, 0.79, 0.85, 0.9, 0.94, 0.975, 1.0]
    ia = ST.index(FWD_F)
    for nm, part, grp in (('hull_aft', ST[:ia + 1], aft), ('hull_fwd', ST[ia:], fwd)):
        secs = [section(f) for f in part]
        h = loft(f'{name}_{nm}', secs, M_HULL)
        h.parent = grp
        d = mesh_from(f'{name}_{nm}_deck', [p for s in secs for p in (s[0], s[-1])],
                      [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(len(secs) - 1)], M_DECK)
        d.parent = grp
        boot = []
        for f in part:
            s = section(f)
            (x0, y0, _), (x1, y1, _) = s[2], s[1]
            k = 0.45 / (ZD * 0.5)
            boot.append([(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k - 0.04, 0.45), (x0, y0 - 0.04, -0.35), (x0, -y0 + 0.04, -0.35),
                         (x0 + (x1 - x0) * k, -(y0 + (y1 - y0) * k) + 0.04, 0.45)])
        bt = loft(f'{name}_{nm}_boot', boot, M_BOOT, cap=False)
        bt.parent = grp
    # portholes: one row along the hull, a second along the deckhouses (below); every third is a lamp point at night
    for side in (-1, 1):
        for k in range(44):
            f = 0.04 + k * 0.0215
            x, y = fx(f), side * (hw(f) + 0.03)
            keep(box(f'{name}_port{side}{k}', x - 0.16, y - 0.03, 1.95, x + 0.16, y + 0.03, 2.27, M_PORT), x)
            if k % 3 == 1:
                lamps.append(((x, side * (hw(f) + 0.09), 2.11), 'port'))
    # the deck edge rail where there is no deckhouse
    for side in (-1, 1):
        for (fa, fb) in ((0.2, 0.34), (0.68, 0.8)):
            pts = [Vector((fx(fa + (fb - fa) * k / 6), side * (hw(fa + (fb - fa) * k / 6) - 0.12), ZD)) for k in range(7)]
            for k in range(6):
                keep(line(f'{name}_rail{side}{fa}{k}', pts[k] + Vector((0, 0, 1.0)), pts[k + 1] + Vector((0, 0, 1.0)), 0.035, M_HULL))
                keep(line(f'{name}_stan{side}{fa}{k}', pts[k], pts[k] + Vector((0, 0, 1.0)), 0.03, M_HULL))

    # ---- the three deckhouses: forward and after ones follow the hull's plan (inset), the midship one is a long box
    def house(nm, fa, fb, inset, n=7):
        rows = []
        for k in range(n + 1):
            f = fa + (fb - fa) * k / n
            x, h = fx(f), max(0.15, hw(f) - inset)
            rows.append([(x, -h, ZD), (x, -h, ZD + SH), (x, h, ZD + SH), (x, h, ZD)])
        ob = loft(f'{name}_{nm}', rows, M_HULL)
        keep(ob, fx((fa + fb) / 2))
        top = mesh_from(f'{name}_{nm}_top', [p for r in rows for p in ((r[1][0], r[1][1] - 0.25, ZD + SH + 0.14), (r[2][0], r[2][1] + 0.25, ZD + SH + 0.14))],
                        [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(n)], M_DECK)
        keep(top, fx((fa + fb) / 2))
        for side in (-1, 1):
            for k in range(n * 2):
                f = fa + (fb - fa) * (k + 0.5) / (n * 2)
                x, y = fx(f), side * (max(0.15, hw(f) - inset) + 0.03)
                keep(box(f'{name}_{nm}w{side}{k}', x - 0.2, y - 0.03, ZD + 1.2, x + 0.2, y + 0.03, ZD + 1.6, M_PORT), x)
                if k % 2 == 0:
                    lamps.append(((x, y + side * 0.06, ZD + 1.4), 'port'))
            for k in range(n + 1):                             # the rail round the house top
                f = fa + (fb - fa) * k / n
                p = Vector((fx(f), side * max(0.15, hw(f) - inset), ZD + SH + 0.14))
                keep(line(f'{name}_{nm}st{side}{k}', p, p + Vector((0, 0, 0.95)), 0.03, M_HULL), p.x)
                if k < n:
                    f1 = fa + (fb - fa) * (k + 1) / n
                    q = Vector((fx(f1), side * max(0.15, hw(f1) - inset), ZD + SH + 0.14))
                    keep(line(f'{name}_{nm}rl{side}{k}', p + Vector((0, 0, 0.95)), q + Vector((0, 0, 0.95)), 0.035, M_HULL), (p.x + q.x) / 2)
    house('house_f', 0.8, 0.985, 0.0)                          # the forecastle house runs out to the hull side
    house('house_m', 0.38, 0.64, 2.2)
    house('house_a', 0.02, 0.19, 0.3)
    HD = ZD + SH + 0.14                                        # the house tops (the "superstructure deck")

    # ---- the turrets, en echelon: forward one to starboard (-y), after one to port (+y), each overhanging the side on
    # a sponson, with two 10-inch guns; they train fore and aft at anchor
    for nm, f, side, d in (('turret_f', 0.725, -1, 1), ('turret_a', 0.285, 1, -1)):
        x, y = fx(f), side * 4.9
        keep(cyl(f'{name}_{nm}_spon', (x, y, 0.9), (x, y, ZD), 4.3, 4.6, M_HULL, n=18), x)
        keep(cyl(f'{name}_{nm}_barb', (x, y, ZD), (x, y, ZD + 0.9), 4.6, 4.6, M_HULL_SH, n=18), x)
        keep(cyl(f'{name}_{nm}', (x, y, ZD + 0.9), (x, y, ZD + 3.1), 4.0, 3.8, M_HULL, n=18), x)
        keep(cyl(f'{name}_{nm}_roof', (x, y, ZD + 3.1), (x, y, ZD + 3.3), 3.8, 3.3, M_HULL_SH, n=18), x)
        keep(cyl(f'{name}_{nm}_hood', (x - d * 1.2, y, ZD + 3.3), (x - d * 1.2, y, ZD + 3.8), 0.7, 0.6, M_HULL_SH, n=8), x)
        for g in (-1, 1):
            keep(cyl(f'{name}_{nm}_gun{g}', (x + d * 3.2, y + g * 1.15, ZD + 2.0), (x + d * 10.6, y + g * 1.15, ZD + 2.15), 0.42, 0.3, M_GUN, n=10), x + d * 6)

    # ---- funnels: two tall plain buff stacks close together, with a darker cap band; steam pipes; casings
    for k, f in enumerate((0.47, 0.555)):
        x = fx(f)
        keep(box(f'{name}_casing{k}', x - 2.6, -2.6, HD, x + 2.6, 2.6, HD + 1.5, M_HULL), x)
        keep(cyl(f'{name}_funnel{k}', (x, 0, HD + 1.5), (x, 0, HD + 16.0), 1.75, 1.75, M_BUFF, n=14), x)
        keep(cyl(f'{name}_fband{k}', (x, 0, HD + 15.2), (x, 0, HD + 16.2), 1.8, 1.8, M_BUFF_DK, n=14), x)
        keep(cyl(f'{name}_fpipe{k}', (x - 2.0, 0.7, HD), (x - 2.0, 0.7, HD + 16.4), 0.16, 0.16, M_BUFF, n=6), x)
    # cowl ventilators round the funnels
    for k, (f, y, h) in enumerate(((0.43, 3.2, 3.4), (0.43, -3.2, 3.4), (0.513, 4.0, 4.2), (0.513, -4.0, 4.2), (0.6, 3.2, 3.4), (0.6, -3.2, 3.4),
                                    (0.4, 0.0, 2.6))):
        x = fx(f)
        keep(cyl(f'{name}_vent{k}', (x, y, HD), (x, y, HD + h), 0.42, 0.42, M_BUFF, n=8), x)
        keep(cyl(f'{name}_cowl{k}', (x - 0.25, y, HD + h - 0.25), (x + 0.6, y, HD + h + 0.3), 0.6, 0.8, M_BUFF, n=10), x)
        keep(cyl(f'{name}_cowlm{k}', (x + 0.62, y, HD + h + 0.32), (x + 0.66, y, HD + h + 0.35), 0.66, 0.66, M_PORT, n=10), x)

    # ---- the bridge and conning tower at the fore end of the midship house, the after bridge at its after end
    xb = fx(0.625)
    keep(cyl(f'{name}_conning', (xb, 0, HD), (xb, 0, HD + 2.2), 1.5, 1.5, M_HULL_SH, n=12), xb)
    keep(box(f'{name}_pilot', xb - 1.5, -1.9, HD + 2.2, xb + 1.5, 1.9, HD + 4.5, M_BUFF), xb)
    keep(box(f'{name}_bridge', xb - 1.8, -7.6, HD + 2.2, xb + 1.8, 7.6, HD + 2.4, M_DECK), xb)
    for side in (-1, 1):
        keep(box(f'{name}_bwing{side}', xb - 1.8, side * 7.6 - 0.05, HD + 2.4, xb + 1.8, side * 7.6 + 0.05, HD + 3.3, M_HULL), xb)
        keep(line(f'{name}_bpost{side}', (xb, side * 6.6, HD), (xb, side * 6.6, HD + 2.2), 0.09, M_HULL), xb)
        lamps.append(((xb, side * 1.95, HD + 3.4), 'port'))
    keep(box(f'{name}_bscreen', xb + 1.75, -7.6, HD + 2.4, xb + 1.85, 7.6, HD + 3.3, M_HULL), xb)
    xa = fx(0.4)
    keep(box(f'{name}_abridge', xa - 1.3, -6.0, HD + 2.0, xa + 1.3, 6.0, HD + 2.2, M_DECK), xa)
    for side in (-1, 1):
        keep(line(f'{name}_abpost{side}', (xa, side * 5.2, HD), (xa, side * 5.2, HD + 2.0), 0.09, M_HULL), xa)
    # searchlights on the house tops
    for k, (f, y) in enumerate(((0.9, 0.0), (0.1, 0.0))):
        x = fx(f)
        keep(cyl(f'{name}_slp{k}', (x, y, HD), (x, y, HD + 2.4), 0.5, 0.35, M_HULL_SH, n=8), x)
        keep(cyl(f'{name}_sl{k}', (x - 0.45, y, HD + 2.9), (x + 0.45, y, HD + 2.9), 0.55, 0.55, M_TOP, n=10), x)

    # ---- the military masts: a stout lower mast, a round fighting top like a drum, a pole topmast with a light yard
    MASTS = (('fore', 0.645, 0.0), ('main', 0.365, -1.0))
    for nm, f, dh in MASTS:
        x = fx(f)
        keep(cyl(f'{name}_mast_{nm}', (x, 0, HD), (x, 0, 22.5 + dh), 0.62, 0.5, M_BUFF, n=10), x)
        keep(cyl(f'{name}_top_{nm}', (x, 0, 16.6 + dh), (x, 0, 18.6 + dh), 2.5, 2.7, M_BUFF, n=14), x)
        keep(cyl(f'{name}_topb_{nm}', (x, 0, 18.5 + dh), (x, 0, 18.8 + dh), 2.78, 2.78, M_BUFF_DK, n=14), x)
        keep(cyl(f'{name}_top2_{nm}', (x, 0, 22.2 + dh), (x, 0, 23.2 + dh), 1.3, 1.4, M_BUFF, n=12), x)
        keep(cyl(f'{name}_tmast_{nm}', (x, 0, 23.0 + dh), (x, 0, 36.5 + dh), 0.3, 0.16, M_SPAR, n=6), x)
        keep(cyl(f'{name}_yard_{nm}', (x + 0.4, -6.2, 27.0 + dh), (x + 0.4, 6.2, 27.0 + dh), 0.13, 0.13, M_SPAR, n=6), x)
        keep(cyl(f'{name}_gaff_{nm}', (x - 0.4, 0, 23.4 + dh), (x - 6.5, 0, 26.6 + dh), 0.11, 0.09, M_SPAR, n=6), x)
        lamps.append(((x + 0.75, 0, 19.6 + dh), 'mast'))
        for side in (-1, 1):
            for k, dx in enumerate((-1.8, 0.0, 1.8)):
                keep(line(f'{name}_shroud_{nm}{side}{k}', (x + dx * 0.25, side * 2.4, 16.8 + dh), (x + dx - 1.2, side * (B / 2 - 2.4), HD + 0.2), 0.04), x)
            keep(line(f'{name}_tstay_{nm}{side}', (x, 0, 34.0 + dh), (x - 9.0, side * 5.5, HD + 0.3), 0.035), x - 3)
    keep(line(f'{name}_forestay', (fx(0.645), 0, 22.0), (fx(0.99), 0, HD + 0.6), 0.05), fx(0.8))
    keep(line(f'{name}_triatic', (fx(0.645), 0, 35.5), (fx(0.365), 0, 34.5), 0.03), fx(0.5))
    keep(line(f'{name}_mainstay', (fx(0.365), 0, 21.0), (fx(0.02), 0, HD + 0.6), 0.05), fx(0.2))

    # ---- boats on curved davits along the midship house, three a side
    def boat(nm, x, y, z, Lb=8.6, Bb=2.3, Hb=1.0):
        rows = []
        for k in range(9):
            u = k / 8
            w = Bb / 2 * math.sin(math.pi * (0.08 + 0.84 * u)) ** 0.7
            xx = x - Lb / 2 + Lb * u
            rows.append([(xx, y - w, z + Hb), (xx, y - w * 0.7, z + 0.25), (xx, y, z), (xx, y + w * 0.7, z + 0.25), (xx, y + w, z + Hb)])
        keep(loft(nm, rows, M_BOAT), x)
        keep(box(nm + '_cov', x - Lb * 0.44, y - Bb * 0.36, z + Hb - 0.04, x + Lb * 0.44, y + Bb * 0.36, z + Hb + 0.1, M_HULL_SH), x)
    for side in (-1, 1):
        for k, f in enumerate((0.425, 0.512, 0.6)):
            x, y, z = fx(f), side * (B / 2 - 1.0), HD + 2.6
            boat(f'{name}_boat{side}{k}', x, y, z)
            for dx in (-3.0, 3.0):
                p0 = Vector((x + dx, side * (B / 2 - 2.4), HD))
                p1, p2 = p0 + Vector((0, 0, 3.6)), Vector((x + dx, y, z + 2.3))
                keep(line(f'{name}_dav{side}{k}{dx}a', p0, p1, 0.11, M_HULL), x)
                keep(line(f'{name}_dav{side}{k}{dx}b', p1, p1.lerp(p2, 0.6) + Vector((0, 0, 0.55)), 0.1, M_HULL), x)
                keep(line(f'{name}_dav{side}{k}{dx}c', p1.lerp(p2, 0.6) + Vector((0, 0, 0.55)), p2, 0.09, M_HULL), x)
                keep(line(f'{name}_fall{side}{k}{dx}', p2, Vector((x + dx, y, z + 1.0)), 0.03), x)

    # ---- staffs, the anchor and hawse, awning stanchions aft (lamps hang under the quarterdeck awning at night)
    keep(line(f'{name}_jackstaff', (fx(0.985), 0, HD), (fx(0.985), 0, HD + 4.2), 0.06, M_SPAR), fx(0.985))
    keep(line(f'{name}_ensignstaff', (fx(0.012), 0, HD), (fx(0.0) - 0.8, 0, HD + 6.2), 0.07, M_SPAR), fx(0.01))
    for side in (-1, 1):
        x = fx(0.955)
        keep(cyl(f'{name}_hawse{side}', (x, side * (hw(0.955) - 0.1), 2.6), (x, side * (hw(0.955) + 0.25), 2.5), 0.42, 0.42, M_PORT, n=10), x)
        for k in range(4):
            lamps.append(((fx(0.04 + k * 0.045), side * 3.0, HD + 2.1), 'deck'))
    lamps.append(((fx(0.99), 0, HD + 3.0), 'mast'))
    return {'root': root, 'fwd': fwd, 'aft': aft, 'lamps': lamps, 'L': L, 'B': B, 'ZD': ZD, 'HD': HD, 'fx': fx, 'hw': hw,
            'hawse': Vector((fx(0.955), -(hw(0.955) + 0.25), 2.5))}
