# QA pass on the Queen's room stage: builds the set (no light, no figures) and runs qa_set.qa on it.
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python qa_room.py -- <out_dir>
import bpy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_QA = sys.argv[sys.argv.index('--') + 1:][0]
MARK = '# ---------------------------------------------------------------- light: morning sun through the window'
sys.argv = sys.argv[:sys.argv.index('--') + 1] + [OUT_QA, '25']
exec(compile(open(os.path.join(HERE, 'stage_queens_room.py'), encoding='utf-8').read().split(MARK)[0], 'stage_queens_room.py(set)', 'exec'))
exec(compile(open(os.path.join(HERE, 'qa_set.py'), encoding='utf-8').read(), 'qa_set.py', 'exec'))
qa(OUT_QA,
   ignore=('floor', 'ceiling', 'wall_', 'sky', 'hills', 'sea', 'haze', 'lanai', 'lcol', 'lrail', 'lbal', 'lceil', 'lpalm', 'contact'),
   allow=(('plank', 'floor'), ('rug', 'plank'), ('rb_', 'rug'), ('rug_', 'rug'), ('rug_', 'rb_'), ('rb_', 'rb_'), ('candle', 'candlebase')),
   assemblies=('win_', 'xwin_', 'pic_king', 'pic_wailuku', 'frame', ('door', 'doorf', 'panel', 'knob'), ('trunk',), ('chleg', 'slat', 'seat', 'chtop'),
               ('sk_', 'dado', 'wains'), ('post', 'knobb', 'brail', 'blow', 'spindle', 'bside', 'bbase'), ('wardrobe',), ('clock',), ('qframe', 'qtrestle', 'qback'),
               ('mattress', 'sheet', 'pillow', 'bbase'), ('lampbase', 'chimney'), ('desk',), ('nightstand',), ('fern',), ('rod', 'rodbr', 'curt_')))
