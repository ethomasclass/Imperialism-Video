"""Cut the Ep 4 Flow sprite sheets with the Ep 3 cutter (ep3/tools/cut_cards_ep3.py, unchanged).

The Ep 4 sheets live one folder per set: <P>/ep4/flow/in/sprites/<id>/sprite_<id>_<code>.jpg. This wrapper points the
Ep 3 module at that folder per set, swaps in cards_spec_ep4.SPEC and leg_guide_jobs_ep4 (JOBS / WALKS), and runs the
same three modes:

  python ep4/tools/cut_cards_ep4.py scan [id ...]   -> numbered contact sheets in ep4/cards_scan/_<id>.png
  python ep4/tools/cut_cards_ep4.py cut  [id ...]   -> tests/lookdev/assets/sprites/c_<id>/ (+ leg_guide 6-frame walks)
  python ep4/tools/cut_cards_ep4.py patch [id ...]

Then: python ep3/tools/sprite_tester.py c_<id> ...   (outputs in tests/ep3_preview/sprite_test/)
"""
import os, sys, types
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'ep3', 'tools'), os.path.join(ROOT, 'tests', 'lookdev')]
import cut_cards_ep3 as C            # noqa: E402

SRCROOT = 'C:/15minhistorystyle/projects/American_Imperialism/ep4/flow/in/sprites'
C.SCAN = os.path.join(ROOT, 'ep4', 'cards_scan')
IDS = ['ep4_officer', 'ep4_gendarme', 'ep4_lawmaker_a', 'ep4_lawmaker_b', 'ep4_lawmaker_c', 'ep4_lawmaker_d', 'ep4_lawmaker_e']


def for_set(cid):
    C.SRC = SRCROOT + '/' + cid


def install_jobs():
    import leg_guide_jobs as G3
    import leg_guide_jobs_ep4 as G4
    m = types.ModuleType('leg_guide_jobs')
    m.JOBS, m.WALKS, m.STALE, m.NOTE = G4.JOBS, G4.WALKS, G3.STALE, G3.NOTE
    sys.modules['leg_guide_jobs'] = m
    return m


if __name__ == '__main__':
    mode, ids = sys.argv[1], sys.argv[2:] or IDS
    if mode == 'scan':
        for cid in ids:
            for_set(cid)
            C.scan([cid])
        sys.exit()
    from cards_spec_ep4 import SPEC
    import cut_cards_ep3
    cut_cards_ep3.SPEC = SPEC
    for cid in ids:
        if cid not in SPEC:
            continue
        for_set(cid)
        sp = SPEC[cid]
        sp.setdefault('_srcdir', C.SRC)
        if mode == 'patch':
            C.patch(SPEC, [cid])
            continue
        C.cut(SPEC, [cid])
        if sp.get('_legswap'):
            import cards_spec_ep3
            cards_spec_ep3.SPEC[cid] = sp       # leg_swap.kits reads the Ep 3 spec module
            from leg_swap import kits
            kits([cid])
    if mode == 'cut':
        m = install_jobs()
        from leg_guide import kits as gkits
        todo = [i for i in ids if i in m.JOBS]
        if todo:
            gkits(todo)
