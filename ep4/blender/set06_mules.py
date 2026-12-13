# SET 6 r2: the towing locomotives, rebuilt from photographs (sources in NOTES_set06.md, round r2). exec'd by set06_r2.py.
# A mule's forward is local +x; place_mule() turns it to face down-canal (-y).
MNO = [0]
WHEELS = []                                                        # (wheel empty, mule root name, radius): turned by place_mule


def letters(nm, body, loc, rot, size, m, parent=None):
    cu = bpy.data.curves.new(nm, 'FONT')
    cu.body, cu.size, cu.align_x, cu.align_y = body, size, 'CENTER', 'CENTER'
    cu.space_line = 0.85
    cu.offset = 0.012
    cu.materials.append(m)
    ob = link(bpy.data.objects.new(nm, cu))
    ob.location, ob.rotation_euler, ob.parent = loc, rot, parent
    return ob


def wheel(nm, x, y, r, root, spokes=6):
    e = link(bpy.data.objects.new(nm, None))
    e.parent, e.location = root, (x, y, r + 0.02)
    rx = Matrix.Rotation(PI / 2, 4, 'X')
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r, radius2=r, depth=0.12, matrix=rx)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.13, radius2=0.13, depth=0.26, matrix=rx)
    o = bm_ob(nm + '_w', bm, M['iron'])
    o.parent = e
    bm = bmesh.new()
    for k in range(spokes):
        a = k * 2 * PI / spokes
        bm_box(bm, (math.cos(a) * r * 0.5, 0, math.sin(a) * r * 0.5), (r * 0.8, 0.17, 0.07), Matrix.Rotation(-a, 4, 'Y'))
    o = bm_ob(nm + '_s', bm, M['rail'])
    o.parent = e
    WHEELS.append((e, root.name, r))


def mule1914(nm):
    """the 1914 General Electric towing locomotive (Schenectady, 40 built): 9.8 x 2.44 x 3.05 m, a 5 ft track. One long
    riveted steel box whose underside rises toward both ends (it has to clear the inclines), a plain flat-roofed cab at each
    extreme end with two square windows a side, a round-topped hood inboard of each cab, and the windlass lying flat (a
    vertical-axis drum) at the top centre; four wheels almost hidden; U.S. and the number in white."""
    root = link(bpy.data.objects.new(nm, None))
    MNO[0] += 1
    no = {'muleWf': '640', 'muleCf': '662', 'muleWa': '651', 'muleCa': '648'}.get(nm, str(640 + MNO[0]))
    W = 2.44
    B = Batch(nm + '_b', 3, 0.05)
    gy = S('mu2_gy', '#4d585e', rough=0.55, blot=0.10, streak=0.22, spec=0.25)
    gd = S('mu2_gd', '#3c4549', rough=0.6, spec=0.2)
    dk, fr, ir = S('mu2_dk', '#333a3d', spec=0.2), S('mu2_fr', '#cfc8b3'), S('mu2_ir', '#23211f', spec=0.3)
    out = [(-4.9, 0.98), (-2.35, 0.52), (2.35, 0.52), (4.9, 0.98), (4.9, 1.95), (-4.9, 1.95)]
    n = len(out)
    B.faces([(x, -W / 2, z) for x, z in out] + [(x, W / 2, z) for x, z in out],
            [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], gy, tone=1.0)
    for sy in (-1, 1):
        y = sy * (W / 2 + 0.015)
        B.box((0, y, 1.93), (9.82, 0.05, 0.08), dk)
        for x in (-3.42, -2.3, -0.95, 0.95, 2.3, 3.42):             # plate joints
            z0 = 0.54 if abs(x) < 2.35 else 0.54 + (abs(x) - 2.35) * 0.18
            B.box((x, y, (z0 + 1.9) / 2), (0.05, 0.03, 1.9 - z0), dk)
            for k in range(9):                                     # rivets beside them
                B.box((x + 0.09, y, z0 + 0.1 + k * (1.8 - z0) / 8.5), (0.035, 0.05, 0.035), gd)
        for x in (-2.85, 2.85):
            B.box((x, y, 1.62), (0.9, 0.04, 0.05), dk)
        for x in (-1.62, 1.62):                                   # the brake and sand blocks over the rail
            B.box((x, sy * (W / 2 + 0.06), 0.62), (0.42, 0.16, 0.5), dk)
            B.box((x, sy * (W / 2 + 0.08), 0.33), (0.6, 0.2, 0.14), ir)
        for s in (-1, 1):                                          # steps and grab irons at the cab
            for z in (0.95, 0.62):
                B.box((s * 4.2, sy * (W / 2 + 0.14), z), (0.5, 0.26, 0.05), ir)
            for dx in (-0.25, 0.25):
                B.rod((s * 4.2 + dx, sy * (W / 2 + 0.24), 0.6), (s * 4.2 + dx, sy * (W / 2 + 0.04), 1.2), 0.02, ir, n=5)
            B.rod((s * 3.36, sy * (W / 2 + 0.09), 1.2), (s * 3.36, sy * (W / 2 + 0.09), 2.5), 0.024, fr, n=5)
    for s in (1, -1):
        x0, x1 = s * 3.47, s * 4.86
        xm, hw = (x0 + x1) / 2, 1.16
        for x in (x0, x1):                                         # the cab ends: sill, header, corner and middle posts
            B.box((x, 0, 2.02), (0.08, 2 * hw, 0.16), gy)
            B.box((x, 0, 2.83), (0.08, 2 * hw, 0.14), gy)
            for y in (-hw, 0, hw):
                B.box((x, y, 2.42), (0.1, 0.16, 0.9), gy)
            for y in (-hw / 2, hw / 2):                            # the pale sash round each square window
                for dz in (-0.31, 0.31):
                    B.box((x, y, 2.42 + dz), (0.11, 0.98, 0.055), fr)
                for dy in (-0.46, 0.46):
                    B.box((x, y + dy, 2.42), (0.11, 0.055, 0.66), fr)
        for y in (-hw, hw):
            B.box((xm, y, 2.02), (1.43, 0.08, 0.16), gy)
            B.box((xm, y, 2.83), (1.43, 0.08, 0.14), gy)
            B.box((xm, y, 2.42), (0.14, 0.1, 0.9), gy)
            for dx in (-0.35, 0.35):
                for dz in (-0.31, 0.31):
                    B.box((xm + dx, y, 2.42 + dz), (0.6, 0.11, 0.055), fr)
                for d2 in (-0.28, 0.28):
                    B.box((xm + dx + d2, y, 2.42), (0.05, 0.11, 0.66), fr)
        B.box((xm, 0, 1.97), (1.4, 2.2, 0.04), ir)                 # the floor, the controller stand
        B.box((xm + s * 0.45, 0.5, 2.2), (0.3, 0.4, 0.5), ir)
        # the roof: flat, a little higher toward the middle of the machine, a short overhang
        a, c = s * 3.28, s * 5.04
        B.faces([(a, -1.32, 2.98), (c, -1.32, 2.90), (c, 1.32, 2.90), (a, 1.32, 2.98), (a, -1.32, 3.07), (c, -1.32, 2.98), (c, 1.32, 2.98), (a, 1.32, 3.07)],
                [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], gd)
        # the round-topped hood
        k = 9
        pr = [(math.cos(PI * i / k) * 1.0, 1.95 + 0.42 * math.sin(PI * i / k)) for i in range(k + 1)]
        xa, xb = s * 2.05, s * 3.40
        B.faces([(xa, y, z) for y, z in pr] + [(xb, y, z) for y, z in pr],
                [(i, i + 1, k + 2 + i, k + 1 + i) for i in range(k)] + [tuple(range(k + 1)), tuple(range(k + 1, 2 * k + 2))], gd, tone=1.1)
        B.box((s * 4.97, 0, 1.2), (0.16, 0.7, 0.3), ir)             # the coupler block, the lamp
        B.rod((s * 4.9, 0.0, 1.72), (s * 5.06, 0.0, 1.72), 0.13, fr, n=12)
    # the windlass: the round housing, the drum with its wraps of cable, the gear cases, the cable guides
    B.rod((0, 0, 1.95), (0, 0, 2.1), 1.08, dk, n=24)
    B.rod((0, 0, 2.1), (0, 0, 2.34), 0.86, S('mu2_cable', '#8d8371', rough=0.6), n=24)
    B.rod((0, 0, 2.34), (0, 0, 2.42), 1.02, gd, n=24)
    B.rod((0, 0, 2.42), (0, 0, 2.56), 0.36, dk, n=12)
    B.box((1.35, 0.35, 2.12), (0.8, 0.9, 0.36), gd)
    B.box((-1.35, -0.35, 2.12), (0.8, 0.9, 0.36), gd)
    for x in (-0.28, 0.28):
        for sy in (-1, 1):
            B.rod((x, sy * 1.12, 1.95), (x, sy * 1.12, 2.42), 0.07, ir, n=8)
    B.done(parent=root)
    for sy, rz in ((1, PI), (-1, 0.0)):
        letters(nm + f'_t{sy}', 'U.S.\n' + no, (0.0, sy * (W / 2 + 0.035), 1.30), (PI / 2, 0, rz), 0.46, S('mu2_fr', '#cfc8b3'), root)
    for x in (-1.83, 1.83):
        for y in (-0.76, 0.76):
            wheel(f'{nm}_wh{x}{y}', x, y, 0.40, root)
    return root, Vector((0, 0, 2.24))


def mule1999(nm):
    """the Mitsubishi unit as photographed at the locks on Jan 2, 2000: ONE raised cab in the middle, long low louvred hoods
    on both sides, an end platform with rails and a red locker, grey body on a blue-grey truck frame, yellow buffers"""
    root = link(bpy.data.objects.new(nm, None))
    MNO[0] += 1
    B = Batch(nm + '_b', 4, 0.04)
    g, gd, tr = S('m9_g', '#858a7f', rough=0.5, blot=0.08, streak=0.2, spec=0.25), S('m9_gd', '#6b7068', rough=0.5), S('m9_tr', '#43586c', rough=0.5, spec=0.2)
    ye, rd, ir = S('m9_ye', '#d39f1f'), S('m9_rd', '#b33b2b'), S('m9_ir', '#282725', spec=0.2)
    gl, wh = S('m9_gl', '#1f2a2e', rough=0.15, spec=0.6), S('m9_wh', '#d4d2c6')
    L, W = 5.6, 2.9
    B.box((0, 0, 0.88), (2 * L, W, 0.5), tr)
    for s in (-1, 1):
        B.box((s * 3.3, 0, 0.5), (2.4, 2.3, 0.4), ir)
        x0, x1 = s * 1.05, s * 4.7
        xm, ln = (x0 + x1) / 2, abs(x1 - x0)
        B.box((xm, 0, 1.62), (ln, W - 0.25, 1.0), g)                # the hood, its raised lid
        B.box((xm, 0, 2.16), (ln - 0.15, W - 0.7, 0.1), gd)
        B.box((xm, 0, 1.15), (ln + 0.02, W - 0.22, 0.06), ir)
        for y in (-1, 1):
            for k in range(9):                                     # the louvre grid
                B.box((x0 + s * (0.5 + k * 0.33), y * (W / 2 - 0.115), 1.85), (0.2, 0.04, 0.3), ir)
            for k in range(4):                                     # the ladder to the hood
                B.box((s * 4.35, y * (W / 2 + 0.08), 0.55 + k * 0.38), (0.5, 0.18, 0.05), wh)
            for dx in (-0.25, 0.25):
                B.rod((s * 4.35 + dx, y * (W / 2 + 0.15), 0.45), (s * 4.35 + dx, y * (W / 2 + 0.05), 2.6), 0.022, wh, n=5)
            for k in range(4):
                B.rod((s * (2.2 + k * 1.1), y * 1.2, 2.1), (s * (2.2 + k * 1.1), y * 1.2, 2.95), 0.022, wh, n=5)
            for z in (2.95, 2.55):
                B.rod((s * 2.2, y * 1.2, z), (s * 5.5, y * 1.2, z), 0.024, wh, n=5)
            B.rod((s * L, y * 0.95, 0.95), (s * (L + 0.35), y * 0.95, 0.95), 0.17, ye, n=12)
            B.rod((s * (L + 0.35), y * 0.95, 0.95), (s * (L + 0.42), y * 0.95, 0.95), 0.26, ye, n=12)
            B.box((s * (L + 0.02), y * 0.7, 1.42), (0.06, 0.34, 0.2), wh)
        for z in (2.95, 2.55):
            B.rod((s * 5.5, -1.2, z), (s * 5.5, 1.2, z), 0.024, wh, n=5)
        B.box((s * 5.15, 0, 1.35), (0.9, W - 0.3, 0.5), g)           # the end platform, the red locker
        B.box((s * 4.2, 0.55, 2.42), (0.7, 0.6, 0.45), rd)
        B.rod((s * 1.75, 0, 2.2), (s * 1.75, 0, 2.5), 0.5, ir, n=16)  # a capstan head each side of the cab
        B.rod((s * 1.75, 0, 2.5), (s * 1.75, 0, 2.58), 0.62, ye, n=16)
    # the cab
    B.box((0, 0, 1.75), (2.0, W, 1.3), g)
    B.box((0, 0, 3.0), (1.8, W - 0.3, 1.2), gl)
    for x in (-0.95, 0.95):
        for y in (-1.33, 0, 1.33):
            B.box((x, y, 3.0), (0.14, 0.14, 1.3), g)
    for y in (-1.33, 1.33):
        B.box((0, y, 3.0), (0.14, 0.14, 1.3), g)
    B.box((0, 0, 2.42), (2.04, W - 0.1, 0.16), g)
    B.box((0, 0, 3.68), (2.5, W + 0.15, 0.16), gd)
    B.box((0.1, -0.2, 3.92), (1.1, 1.2, 0.34), wh)
    B.rod((-0.8, 0.8, 3.76), (-0.8, 0.8, 4.05), 0.1, ye, n=8)
    B.rod((0.8, 0.9, 3.76), (0.8, 0.9, 4.9), 0.02, ir, n=5)
    for y in (-1, 1):
        B.box((0, y * (W / 2 + 0.02), 2.0), (0.75, 0.04, 0.5), wh)
    B.done(parent=root)
    for sy, rz in ((1, PI), (-1, 0.0)):
        letters(nm + f'_n{sy}', str(40 + MNO[0]), (0, sy * (W / 2 + 0.05), 2.0), (PI / 2, 0, rz), 0.42, M['black'], root)
    for x in (-3.9, -2.7, 2.7, 3.9):
        for y in (-0.76, 0.76):
            wheel(f'{nm}_wh{x}{y}', x, y, 0.40, root)
    return root, Vector((1.75, 0, 2.4))


def place_mule(root, xs, ys, yaw=-math.pi / 2, frames=None):
    frames = list(range(N))
    bake_vec(root, 'location', frames, [(xs, ys(f), ZTOP + 0.28) for f in frames], interp='LINEAR')
    root.rotation_euler = (0, 0, yaw)
    for e, rn, r in WHEELS:
        if rn == root.name:
            bake(e, 'rotation_euler', 1, frames, [(ys(0) - ys(f)) / r for f in frames], 'LINEAR')      # rolls toward local +x


def mule_world(xs, y, local):
    return Vector((xs + local.y, y - local.x, ZTOP + 0.28 + local.z))
