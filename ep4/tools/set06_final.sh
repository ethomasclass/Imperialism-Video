#!/bin/sh
# SET 6 finals: every shot, every frame, 1920x1080, 24 fps (32 samples; 48 on swap frames) ->
# C:/15minhistory_renders/ep4/finals/set06_<shot>_1080.mp4 (H.264 crf 15, yuv420p). Each clip carries its 1 s head and tail
# handles (body in/out: P/ep4/build/clips3d.md). Resumable: a clip whose mp4 already has the right frame count is skipped,
# and a half-rendered frame folder is continued (the scene skips frames that exist). One clip's frames on disk at a time:
# deleted once ffprobe confirms the mp4 (only the literal folders named in clean() below). The Blender lock is taken per
# shot (inside set06.sh). Stops under 9 GB free on C:.
#   sh ep4/tools/set06_final.sh              SHOTS="s06_02 s06_03" for a subset
cd "$(dirname "$0")/../.."
OUTD=tests/ep4_final/set06
DST=C:/15minhistory_renders/ep4/finals
export OUTD SAMPLES=${SAMPLES:-32}
mkdir -p "$DST" "$OUTD"

clean() {      # the frame folder of one finished clip; literal paths only
  case $1 in
    s06_01) rm -rf tests/ep4_final/set06/s06_01 ;;
    s06_02) rm -rf tests/ep4_final/set06/s06_02 ;;
    s06_03) rm -rf tests/ep4_final/set06/s06_03 ;;
    s06_04) rm -rf tests/ep4_final/set06/s06_04 ;;
    s06_05) rm -rf tests/ep4_final/set06/s06_05 ;;
    s06_06) rm -rf tests/ep4_final/set06/s06_06 ;;
    s06_07) rm -rf tests/ep4_final/set06/s06_07 ;;
  esac
}

count() { ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$1" | tr -d '\r'; }

for c in ${SHOTS:-s06_01 s06_02 s06_04 s06_03 s06_05 s06_06 s06_07}; do
  want=$(python -c "d={}; exec(open('ep4/blender/set06_edit.py', encoding='utf-8').read(), d); print(d['SHOTS']['$c'])" | tr -d '\r')
  out=$DST/set06_${c}_1080.mp4
  if [ -f "$out" ] && [ "$(count "$out")" = "$want" ]; then echo "$c done already ($want frames)"; continue; fi
  free=$(df -k /c | tail -1 | awk '{print int($4/1048576)}')
  if [ "$free" -lt 9 ]; then echo "STOP: only $free GB free on C:"; exit 1; fi
  sh ep4/tools/set06.sh $c move 100
  have=$(ls $OUTD/$c/*.png 2>/dev/null | wc -l | tr -d ' ')
  if [ "$have" != "$want" ]; then echo "$c: $have of $want frames rendered; run again to continue"; exit 1; fi
  ffmpeg -loglevel error -y -framerate 24 -i $OUTD/$c/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 15 -r 24 "$out"
  n=$(count "$out")
  echo "$c mp4 frames $n / $want"
  if [ "$n" = "$want" ]; then clean $c; else echo "$c: encode short, frames kept"; exit 1; fi
done
