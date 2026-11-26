# Set QA: finds the things that look wrong in a built set, before anything is rendered.
#   interpenetration  two solid objects passing through each other (a shawl through a chair slat, a post through a mattress)
#   floating          an object whose underside rests on nothing (a jug hovering over a table)
#   z-fighting        two surfaces sharing the same plane and overlapping (they flicker in animation)
# exec after a set is built:   exec(open('qa_set.py').read());  report = qa(OUT_DIR, ignore=(...), allow=(...))
# Writes qa_report.json and qa_report.md; prints a one-line summary per finding.
import bpy, bmesh, json, math, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _world_bvh(ob, dg):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(ob.matrix_world)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    t = BVHTree.FromBMesh(bm)
    verts = [v.co.copy() for v in bm.verts]
    faces = [(f.normal.copy(), f.calc_center_median().copy(), f.calc_area()) for f in bm.faces]
    bm.free()
    ev.to_mesh_clear()
    return t, verts, faces


def _bounds(verts):
    lo = Vector((min(v.x for v in verts), min(v.y for v in verts), min(v.z for v in verts)))
    hi = Vector((max(v.x for v in verts), max(v.y for v in verts), max(v.z for v in verts)))
    return lo, hi


def _prefix(name):
    """objects built in families (plank3, spindle-0.6...) are grouped by their leading letters for the report"""
    out = ''
    for ch in name:
        if ch.isdigit() or ch in '-.':
            break
        out += ch
    return out.rstrip('_') or name


def qa(out_dir, ignore=(), allow=(), assemblies=(), floor_cover=('rug', 'rb_', 'plank', 'floor'), floor_layer=0.04, depth_tol=0.004, float_tol=0.012, min_hits=2, auto_family=False):
    """ignore: name prefixes left out of every check (walls, floor, haze, cards...)
       allow: pairs of name prefixes whose contact is intended, e.g. ('post', 'mattress')"""
    dg = bpy.context.evaluated_depsgraph_get()
    every = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and len(o.data.polygons) > 0 and not o.name.startswith(('haze', 'sky', 'hills', 'sea', 'contact'))]
    obs = [o for o in every if o.visible_camera and not o.name.startswith(tuple(ignore))]
    sup = {}
    for o in every:
        if o not in obs:
            try:
                sup[o.name] = _world_bvh(o, dg)
            except Exception:
                pass
    data = {}
    for o in obs:
        try:
            data[o.name] = _world_bvh(o, dg)
        except Exception as e:
            print('QA skip', o.name, e)
    names = list(data)
    bnd = {n: _bounds(data[n][1]) for n in names if data[n][1]}

    def allowed(a, b):
        for p, q in allow:
            if (a.startswith(p) and b.startswith(q)) or (a.startswith(q) and b.startswith(p)):
                return True
        return False
    findings = []
    # ---- interpenetration and z-fighting: triangle-triangle overlaps between objects whose boxes meet
    for i, a in enumerate(names):
        la, ha = bnd.get(a, (None, None))
        if la is None:
            continue
        for b in names[i + 1:]:
            lb, hb = bnd.get(b, (None, None))
            if lb is None or any(ha[k] < lb[k] - 1e-4 or hb[k] < la[k] - 1e-4 for k in range(3)):
                continue
            if auto_family and _prefix(a) == _prefix(b):
                continue                                     # one family (plank3, plank4...): a built assembly
            if allowed(a, b) or any(a.startswith(g) and b.startswith(g) for g in assemblies) or any(a.startswith(tuple(g)) and b.startswith(tuple(g)) for g in assemblies if isinstance(g, tuple)):
                continue
            hits = data[a][0].overlap(data[b][0])
            if len(hits) < min_hits:
                continue
            # how deep is the overlap? the overlap box of the two bounds, in its thinnest axis
            olo = Vector((max(la.x, lb.x), max(la.y, lb.y), max(la.z, lb.z)))
            ohi = Vector((min(ha.x, hb.x), min(ha.y, hb.y), min(ha.z, hb.z)))
            depth = min(ohi[k] - olo[k] for k in range(3))
            if ohi.z < floor_layer and (a.startswith(tuple(floor_cover)) or b.startswith(tuple(floor_cover))):
                continue                                     # furniture pressing into a rug or a floorboard seam
            # coplanar contact (two boxes sitting face to face) shows as overlap with near-zero depth: z-fighting only if
            # the faces are parallel and facing the same way (otherwise it is just a clean seat)
            fa, fb = data[a][2], data[b][2]
            same_plane = 0
            for (ia, ib) in hits[:200]:
                if ia < len(fa) and ib < len(fb):
                    na, ca, _ = fa[ia]
                    nb, cb, _ = fb[ib]
                    if abs(na.dot(nb)) > 0.995 and abs((cb - ca).dot(na)) < 0.0015:
                        same_plane += 1
            kind = 'z-fighting' if same_plane > len(hits[:200]) * 0.5 and same_plane >= 2 and min(fa[0][2] if fa else 0, 1) >= 0 else ('interpenetration' if depth > depth_tol else None)
            if kind == 'z-fighting':
                # only a problem when the two coplanar faces point the same way (one paints over the other)
                same_dir = sum(1 for (ia, ib) in hits[:200] if ia < len(fa) and ib < len(fb) and fa[ia][0].dot(fb[ib][0]) > 0.995)
                if same_dir < 2:
                    kind = None
            if kind:
                c = (olo + ohi) / 2
                findings.append(dict(kind=kind, a=a, b=b, hits=len(hits), depth=round(depth, 4), at=[round(v, 3) for v in c]))
    # ---- floating: an object must touch something (rest on it, hang from it, lean on it, or sit inside it)
    allbvh = dict(sup)
    allbvh.update(data)
    allbnd = {m: _bounds(d[1]) for m, d in allbvh.items() if d[1]}
    tol = 0.01
    for n in names:
        lo, hi = bnd[n]
        if lo.z < float_tol:                                     # on the floor
            continue
        vs = data[n][1]
        pts = vs[::max(1, len(vs) // 400)] + [c for (_, c, _) in data[n][2][::max(1, len(data[n][2]) // 400)]]
        touching = False
        for m, (t, _, _) in allbvh.items():
            if m == n or m not in allbnd:
                continue
            l2, h2 = allbnd[m]
            if any(hi[k] < l2[k] - tol or h2[k] < lo[k] - tol for k in range(3)):
                continue
            if t.overlap(data[n][0]):
                touching = True
                break
            for v in pts:
                if t.find_nearest(v, tol)[0] is not None:
                    touching = True
                    break
            if touching:
                break
        if not touching:
            base = [v for v in vs if v.z < lo.z + 0.003] or vs
            probe = sum(base, Vector()) / len(base)
            findings.append(dict(kind='floating', a=n, b='', hits=0, depth=0.0, at=[round(v, 3) for v in probe]))
    # ---- report, grouped by object family so a row of 22 planks is one line
    groups = {}
    for f in findings:
        key = (f['kind'], _prefix(f['a']), _prefix(f['b']))
        g = groups.setdefault(key, dict(kind=f['kind'], a=_prefix(f['a']), b=_prefix(f['b']), count=0, worst=0.0, example=f))
        g['count'] += 1
        g['worst'] = max(g['worst'], f['depth'])
    rows = sorted(groups.values(), key=lambda g: ({'interpenetration': 0, 'floating': 1, 'z-fighting': 2}[g['kind']], -g['worst']))
    os.makedirs(out_dir, exist_ok=True)
    json.dump(dict(objects=len(names), findings=findings, groups=rows), open(os.path.join(out_dir, 'qa_report.json'), 'w'), indent=1)
    with open(os.path.join(out_dir, 'qa_report.md'), 'w', encoding='utf-8') as fh:
        fh.write(f'# Set QA\n\n{len(names)} objects checked. {len(rows)} problem groups.\n\n| Kind | Object | Against | Count | Worst depth (m) | Example at |\n|---|---|---|---|---|---|\n')
        for g in rows:
            fh.write(f"| {g['kind']} | {g['a']} | {g['b']} | {g['count']} | {g['worst']} | {g['example']['at']} |\n")
    for g in rows:
        print(f"QA {g['kind']:16s} {g['a']:>18s} x {g['b']:<18s} n={g['count']:<3d} depth={g['worst']} at={g['example']['at']}", flush=True)
    print(f'QA summary: {len(names)} objects, {len(rows)} problem groups', flush=True)
    return rows
