# Contact sheet for a round of review stills (plain Python + Pillow, no Blender):
#   python ep3/blender/contact.py <out.jpg> <cols> <img1> <img2> ...   (each tile labelled with its file name)
import os, sys
from PIL import Image, ImageDraw, ImageFont


def sheet(out, cols, paths, tile_w=640):
    ims = [Image.open(p).convert('RGB') for p in paths]
    th = int(tile_w * ims[0].height / ims[0].width)
    rows = (len(ims) + cols - 1) // cols
    pad, lab = 8, 22
    W = cols * (tile_w + pad) + pad
    H = rows * (th + lab + pad) + pad
    sh = Image.new('RGB', (W, H), (34, 32, 30))
    d = ImageDraw.Draw(sh)
    try:
        font = ImageFont.truetype('arial.ttf', 15)
    except Exception:
        font = ImageFont.load_default()
    for i, (im, p) in enumerate(zip(ims, paths)):
        r, c = divmod(i, cols)
        x, y = pad + c * (tile_w + pad), pad + r * (th + lab + pad)
        sh.paste(im.resize((tile_w, th), Image.LANCZOS), (x, y + lab))
        d.text((x + 2, y + 3), os.path.splitext(os.path.basename(p))[0], fill=(230, 222, 200), font=font)
    sh.save(out, quality=90)
    print('SHEET', out, len(ims), 'tiles')


if __name__ == '__main__':
    sheet(sys.argv[1], int(sys.argv[2]), sys.argv[3:])
