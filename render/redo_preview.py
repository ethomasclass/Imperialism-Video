# The redo pass, step 1: every Ep 1 shot with its people swapped for 2D cards (render/cards_hook.py), one low-res
# frame each, plus the set QA on every scene script. Plain Python (no Blender needed to start it):
#   python render/redo_preview.py <blender.exe> <out_dir> [shot or script names ...]
# Writes <out_dir>/<shot>/*.png, <out_dir>/qa/<script>/qa_report.md, and <out_dir>/index.md.
import json, os, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
BLENDER, OUT = sys.argv[1], os.path.abspath(sys.argv[2])
want = set(sys.argv[3:])
SHOTS = json.load(open(os.path.join(ROOT, 'render', 'shots.json'), encoding='utf-8'))['shots']
SKIP_SCRIPTS = {'mapshots.py'}                     # maps: no people, no set to QA
os.makedirs(OUT, exist_ok=True)


def run(s, env_extra, out, tag):
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ)
    env.update({k: str(v) for k, v in s.get('env', {}).items()})
    env.update(env_extra)
    args = [BLENDER, '-b', '--python-exit-code', '1', '--python', os.path.join(ROOT, 'render', 'utf8.py'),
            '--python', os.path.join(ROOT, 'render', 'cards_hook.py'),
            '--python', os.path.join(ROOT, 'ep1', 'blender', s['script']), '--', out] + [str(a) for a in s.get('args', [])]
    t = time.time()
    log = os.path.join(OUT, 'logs', f'{tag}.log')
    os.makedirs(os.path.dirname(log), exist_ok=True)
    with open(log, 'w', encoding='utf-8') as lf:
        rc = subprocess.call(args, env=env, stdout=lf, stderr=subprocess.STDOUT, cwd=os.path.join(ROOT, 'ep1', 'blender'), timeout=1800)
    txt = open(log, encoding='utf-8', errors='replace').read()
    cards = next((l for l in txt.splitlines() if l.startswith('CARDS swapped')), 'CARDS none')
    err = next((l for l in txt.splitlines() if 'Error' in l), '')
    print(f'{tag:28s} exit {rc}  {time.time() - t:5.0f}s  {cards}  {err[:120]}', flush=True)
    return rc, cards, err


rows = []
qa_done = set()
for s in SHOTS:
    if s['script'] in SKIP_SCRIPTS:
        continue
    if want and s['name'] not in want and s['script'] not in want:
        continue
    if s['script'] not in qa_done:                 # the set QA, once per script
        qa_done.add(s['script'])
        q = os.path.join(OUT, 'qa', s['script'][:-3])
        run(s, {'QA_OUT': q, 'CARDS': '1'}, os.path.join(OUT, '_qa_frames'), 'qa_' + s['script'][:-3])
    rc, cards, err = run(s, {'CARDS': '1', 'MAX_RENDERS': '1', 'SCALE_PCT': '35'}, os.path.join(OUT, s['name']), s['name'])
    rows.append((s['name'], s['script'], rc, cards, err))
with open(os.path.join(OUT, 'index.md'), 'w', encoding='utf-8') as f:
    f.write('| shot | script | exit | people | first error |\n|---|---|---|---|---|\n')
    for r in rows:
        f.write('| ' + ' | '.join(str(v).replace('|', '/') for v in r) + ' |\n')
print('done', flush=True)
