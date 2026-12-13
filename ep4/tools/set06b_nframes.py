"""Frame count of one shot from the set's edit file:  python ep4/tools/set06b_nframes.py set09 s09_02"""
import os, sys
d = {}
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender', sys.argv[1] + '_edit.py')
exec(open(p, encoding='utf-8').read(), d)
print(d['SHOTS'][sys.argv[2]])
