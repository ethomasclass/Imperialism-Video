"""Frame count of one SET 11 shot as the scene renders it:  python ep4/tools/set11_nframes.py s11_10"""
import os, sys
d = {}
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender', 'set11_edit.py')
exec(open(p, encoding='utf-8').read(), d)
n = d['SHOTS'][sys.argv[1]]
if sys.argv[1] == 's11_10':
    n += int(os.environ.get('S11_10_TAIL', '0'))
print(n)
