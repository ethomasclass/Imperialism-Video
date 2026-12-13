#!/bin/sh
# SET 11 (Haiti chamber, approved r3) finals: every shot, every frame, 1920x1080, 24 fps (32 samples; 48 on swap frames)
# -> C:/15minhistory_renders/ep4/finals/set11_<shot>_1080.mp4 (H.264 crf 15, yuv420p). The scene, lights and timings
# are the approved r3 ones: this script only changes the scale (100) and the sample count. Each clip carries its 1 s
# head and tail handles (body in/out: P/ep4/build/clips3d.md).
# Resumable: a clip whose mp4 already has the right frame count is skipped; a half-rendered frame folder is continued
# (the scene skips frames that exist). One clip's frames on disk at a time: deleted once ffprobe confirms the mp4.
# The Blender lock (C:/15minhistory_renders/ep4/BLENDER.lock, atomic create) is taken per shot HERE, because
# set11.sh predates the lock and waits on tasklist. Stops under 9 GB free on C:.
#   sh ep4/tools/set11_final.sh               SHOTS="s11_07 s11_13" for a subset
cd "$(dirname "$0")/../.."
B=${BLENDER:-C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe}
LOCK=C:/15minhistory_renders/ep4/BLENDER.lock
OUTD=tests/ep4_final/set11
DST=C:/15minhistory_renders/ep4/finals
export SAMPLES=${SAMPLES:-32} MODE=move LOOK_V2=${LOOK_V2-all}
mkdir -p "$DST" "$OUTD/logs"

clean() {      # the frame folder of one finished clip; literal paths only
  case $1 in
    s11_01) rm -rf tests/ep4_final/set11/s11_01 ;;
    s11_02) rm -rf tests/ep4_final/set11/s11_02 ;;
    s11_03b) rm -rf tests/ep4_final/set11/s11_03b ;;
    s11_03) rm -rf tests/ep4_final/set11/s11_03 ;;
    s11_04) rm -rf tests/ep4_final/set11/s11_04 ;;
    s11_05) rm -rf tests/ep4_final/set11/s11_05 ;;
    s11_06) rm -rf tests/ep4_final/set11/s11_06 ;;
    s11_07) rm -rf tests/ep4_final/set11/s11_07 ;;
    s11_08) rm -rf tests/ep4_final/set11/s11_08 ;;
    s11_10) rm -rf tests/ep4_final/set11/s11_10 ;;
    s11_11) rm -rf tests/ep4_final/set11/s11_11 ;;
    s11_12) rm -rf tests/ep4_final/set11/s11_12 ;;
    s11_13) rm -rf tests/ep4_final/set11/s11_13 ;;
    s11_16) rm -rf tests/ep4_final/set11/s11_16 ;;
  esac
}

count() { ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$1"; }

for c in ${SHOTS:-s11_01 s11_02 s11_03b s11_03 s11_04 s11_05 s11_06 s11_07 s11_08 s11_10 s11_11 s11_12 s11_13 s11_16}; do
  want=$(python ep4/tools/set11_nframes.py $c)
  out=$DST/set11_${c}_1080.mp4
  if [ -f "$out" ] && [ "$(count "$out")" = "$want" ]; then echo "$c done already ($want frames)"; continue; fi
  free=$(df -k /c | tail -1 | awk '{print int($4/1048576)}')
  if [ "$free" -lt 9 ]; then echo "STOP: only $free GB free on C:"; exit 1; fi
  while ! ( set -o noclobber; echo "set11 final $c $$" > "$LOCK" ) 2>/dev/null; do sleep 0.5; done
  trap 'rm -f "$LOCK"' EXIT INT TERM
  CAM=$c "$B" -b --factory-startup --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
    --python ep4/blender/set11_haiti.py -- "$OUTD" 100 > "$OUTD/logs/${c}_final.log" 2>&1
  rm -f "$LOCK"; trap - EXIT INT TERM
  grep -E "Error|Traceback|error:" "$OUTD/logs/${c}_final.log" | head -5
  have=$(ls $OUTD/$c/*.png 2>/dev/null | wc -l)
  if [ "$have" != "$want" ]; then echo "$c: $have of $want frames rendered; run again to continue"; exit 1; fi
  ffmpeg -loglevel error -y -framerate 24 -i $OUTD/$c/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 15 -r 24 "$out"
  n=$(count "$out")
  echo "$c mp4 frames $n / $want"
  if [ "$n" = "$want" ]; then clean $c; else echo "$c: encode short, frames kept"; exit 1; fi
done
