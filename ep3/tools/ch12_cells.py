# Ep 3 ch 12: local copies of the cells allentown.py uses (set.json / the set dirs untouched).
#   hand_pa3n   c_pa77_hand pa3n with the drawn rope stub above the forward fist erased (x >= 236, y <= 123)
#   elder_pa2   c_pa77_elder pa2 with the stray second lantern at the left edge masked, and a short dark bail drawn from
#               his fist to the lantern's ring (the drawing leaves a gap: the lantern read as floating)
#   farmer_pa3n copied as is (rope already erased above the fist)
import os, shutil
from PIL import Image, ImageDraw
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
S = os.path.join(R, 'tests', 'lookdev', 'assets', 'sprites')
D = os.path.join(R, 'ep3', 'blender', 'assets', 'ch12_cells')
os.makedirs(D, exist_ok=True)
im = Image.open(os.path.join(S, 'c_pa77_hand', 'pa3n.png')).convert('RGBA')
px = im.load()
for y in range(0, 124):
    for x in range(236, im.width):
        px[x, y] = (0, 0, 0, 0)
im.save(os.path.join(D, 'hand_pa3n.png'))
im = Image.open(os.path.join(S, 'c_pa77_elder', 'pa2.png')).convert('RGBA')
px = im.load()
for y in range(0, 362):
    for x in range(0, 52):
        px[x, y] = (0, 0, 0, 0)
d = ImageDraw.Draw(im)
d.line([(396, 268), (395, 296)], fill=(40, 34, 30, 255), width=3)
im.save(os.path.join(D, 'elder_pa2.png'))
shutil.copy2(os.path.join(S, 'c_pa77_farmer', 'pa3n.png'), os.path.join(D, 'farmer_pa3n.png'))
print('cells ->', D)
