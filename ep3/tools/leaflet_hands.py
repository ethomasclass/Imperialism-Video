# Ep 3 ch67 round 2: the drawn hand points of the seated leaflet cells (pr hold, po offer, pt take, ps knee hand), in
# pixels of each cell (x right, y down), measured on the cells (skin blobs for the gent, by eye at 3x for the gloved
# woman). Writes them into each set.json as "hand": {cell: [[x, y], ...]} plus "chair_x" (the chair's pixel x, the
# anchor that keeps a person's cells on one seat). Proof sheet: tests/ep3_preview/sprite_test/leaflet_hands.png
#   python ep3/tools/leaflet_hands.py [--write]
import json, os, sys
from PIL import Image, ImageDraw
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
HANDS = {
    'nyc_gent_sit': {'ps1': [[233, 285]], 'ps2': [[176, 285]], 'pr1': [[179, 151], [230, 166]], 'po1': [[309, 141]],
                     'pt1': [[272, 206]], 'po2': [[288, 121]], 'pt2': [[26, 226]], 'pr2': [[21, 154], [181, 153]]},
    'nyc_woman_sit': {'pr1': [[196, 131], [235, 153]], 'po1': [[305, 106]], 'pt1': [[283, 188]]},
}


def chair_x(path):
    a = np.array(Image.open(path).convert('RGBA')).astype(int)
    H, W = a.shape[:2]
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    m = (al > 200) & (r > 70) & (r < 200) & (r > g + 15) & (g > b + 5) & (r - b > 40)
    m[:int(H * 0.6)] = False
    return float(np.where(m)[1].mean())


if __name__ == '__main__':
    tiles = []
    for s, hd in HANDS.items():
        d = os.path.join(SPR, 'c_' + s)
        st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
        cx = {}
        for c in sorted(set(list(hd) + ['ps1', 'ps2', 'ps3', 'pr1', 'po1', 'pt1'])):
            p = os.path.join(d, c + '.png')
            if not os.path.exists(p):
                continue
            cx[c] = round(chair_x(p), 1)
            im = Image.open(p).convert('RGBA')
            bg = Image.new('RGBA', im.size, (150, 175, 150, 255))
            bg.alpha_composite(im)
            dr = ImageDraw.Draw(bg)
            for x, y in hd.get(c, []):
                dr.ellipse((x - 4, y - 4, x + 4, y + 4), outline=(255, 0, 0), width=2)
            dr.line((cx[c], im.size[1] - 30, cx[c], im.size[1]), fill=(0, 0, 255), width=2)
            dr.text((4, 4), s[4:8] + ' ' + c, fill=(255, 255, 0))
            tiles.append(bg)
        if '--write' in sys.argv:
            st['hand'] = hd
            st['chair_x'] = cx
            json.dump(st, open(os.path.join(d, 'set.json'), 'w', encoding='utf-8'), indent=1)
            print('wrote', s)
        print(s, cx)
    W = sum(t.size[0] + 4 for t in tiles)
    sh = Image.new('RGB', (W, max(t.size[1] for t in tiles)), (0, 0, 0))
    x = 0
    for t in tiles:
        sh.paste(t, (x, 0))
        x += t.size[0] + 4
    sh.save(os.path.join(ROOT, 'tests', 'ep3_preview', 'sprite_test', 'leaflet_hands.png'))
