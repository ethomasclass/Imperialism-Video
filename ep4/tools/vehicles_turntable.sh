#!/bin/sh
# Vehicle kit turntable: every model in neutral three-quarter light (look_v2 grade + key) at 50 %, three views each
# (3/4, side, close detail) plus a black side silhouette, then the contact sheet with the 120 px silhouette test.
#   sh ep4/tools/vehicles_turntable.sh [models|all] [scale]      e.g.  sh ep4/tools/vehicles_turntable.sh loco,shovel
#   env: SAMPLES (16), VK_VIEWS (34,side,detail,sil), NOWAIT=1 (fail instead of waiting for the lock), KEEP=1 (keep the PNGs)
# One Blender at a time: takes C:/15minhistory_renders/ep4/BLENDER.lock (atomically, "vehicles") and always removes it.
cd "$(dirname "$0")/../.."
B=${BLENDER:-C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe}
LOCK=C:/15minhistory_renders/ep4/BLENDER.lock
OUTD=tests/ep4_preview/vehicles
DEST=C:/15minhistory_renders/ep4/previews/vehicles
mkdir -p "$OUTD/logs" "$DEST"
while ! ( set -o noclobber; echo vehicles > "$LOCK" ) 2>/dev/null; do
  [ -n "$NOWAIT" ] && { echo "lock held by $(cat $LOCK)"; exit 3; }
  sleep 15
done
trap 'rm -f "$LOCK"' EXIT INT TERM
export VK_TURNTABLE=1 VK_MODELS=${1:-all} LOOK_V2=${LOOK_V2-grade,key} SAMPLES=${SAMPLES:-16}
"$B" -b --factory-startup --python render/utf8.py --python ep3/blender/look_v2.py --python ep4/blender/vehicles_kit.py \
  -- "$OUTD" ${2:-50} > "$OUTD/logs/turntable.log" 2>&1
rm -f "$LOCK"
trap - EXIT INT TERM
grep -E "VK |Error|Traceback|error:" "$OUTD/logs/turntable.log" | head -40
python - "$OUTD" "$DEST" <<'EOF'
import sys, os, glob
from PIL import Image, ImageDraw
src, dst = sys.argv[1], sys.argv[2]
names = sorted({os.path.basename(p).rsplit('_', 1)[0] for p in glob.glob(os.path.join(src, '*_side.png'))})
W, H = 480, 270
rows = []
for n in names:
    tiles = []
    for v in ('34', 'side', 'detail'):
        p = os.path.join(src, '%s_%s.png' % (n, v))
        if os.path.exists(p):
            im = Image.open(p).convert('RGB')
            im.save(os.path.join(dst, '%s_%s.jpg' % (n, v)), quality=90)
            tiles.append(im.resize((W, H), Image.LANCZOS))
        else:
            tiles.append(Image.new('RGB', (W, H), '#888'))
    # the 120 px silhouette test: the black side view, cropped to the machine, 120 px wide on paper
    sil = Image.new('RGB', (160, H), '#e9e4d6')
    p = os.path.join(src, '%s_sil.png' % n)
    if os.path.exists(p):
        a = Image.open(p).convert('RGBA').split()[3]
        bb = a.getbbox()
        if bb:
            a = a.crop(bb)
            h = max(1, round(a.size[1] * 120 / a.size[0]))
            a = a.resize((120, h), Image.LANCZOS)
            if h > H - 10:
                a = a.resize((round(120 * (H - 10) / h), H - 10), Image.LANCZOS)
            blk = Image.new('RGB', a.size, '#151515')
            sil.paste(blk, ((160 - a.size[0]) // 2, (H - a.size[1]) // 2), a)
            big = Image.new('RGB', a.size, '#e9e4d6')
            big.paste(blk, (0, 0), a)
            big.save(os.path.join(dst, '%s_sil120.png' % n))
    row = Image.new('RGB', (W * 3 + 160, H + 18), '#222')
    for i, t in enumerate(tiles):
        row.paste(t, (i * W, 18))
    row.paste(sil, (W * 3, 18))
    ImageDraw.Draw(row).text((6, 3), n + '   3/4 | side | detail | 120 px silhouette', fill='#eee')
    rows.append(row)
if rows:
    sheet = Image.new('RGB', (rows[0].size[0], sum(r.size[1] for r in rows)), '#222')
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.size[1]
    sheet.save(os.path.join(dst, 'vehicles_contact.jpg'), quality=88)
    sheet.save(os.path.join(src, 'vehicles_contact.jpg'), quality=88)
    print('contact sheet', sheet.size, len(rows), 'models')
EOF
[ -z "$KEEP" ] && rm -f "$OUTD"/*.png
exit 0
