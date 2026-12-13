"""Ep 4 opposite-leg walk frames for ep3/tools/leg_guide.py (same format as ep3/tools/leg_guide_jobs.py; installed in
its place by ep4/tools/cut_cards_ep4.py after every cut)."""


def k3(kit, **kw):
    d = dict(src=[f'{kit}1', f'{kit}2', f'{kit}3'], out=[f'{kit}4', f'{kit}5', f'{kit}6'])
    d.update(kw)
    return d


def six(kit):
    return [f'{kit}{i}' for i in range(1, 7)]


JOBS = {
    # ep4_officer ha: tried, rejected (blotchy trouser recolour, the grip hand turned dark): walk_away34 is 1-2-3-2
    'ep4_gendarme': {'ea': k3('ea'), 'wa': k3('wa')},
    'ep4_lawmaker_a': {'wa': k3('wa')},
    'ep4_lawmaker_b': {'wa': k3('wa')},   # (ha tried: blotchy, rejected; walk_away34 1-2-3-2)
    'ep4_canal_worker': {'ea': k3('ea')},
    'ep4_canal_worker_b': {'wa': k3('wa')},
    'ep4_marine1912': {'ea': k3('ea'), 'wa': k3('wa')},
    'ep4_colombian_soldier': {'ea': k3('ea')},
}

WALKS = {
    'ep4_marine1912': {'walk_side': six('ea'), 'walk': six('wa')},

    'ep4_gendarme': {'walk_side': six('ea'), 'walk': six('wa')},
    'ep4_lawmaker_a': {'walk': six('wa')},
    'ep4_canal_worker': {'walk_side': six('ea')},
    'ep4_canal_worker_b': {'walk': six('wa')},
    'ep4_lawmaker_b': {'walk': six('wa'), 'walk_away34': ['ha1', 'ha2', 'ha3', 'ha2']},
    'ep4_colombian_soldier': {'walk_side': six('ea')},
}
