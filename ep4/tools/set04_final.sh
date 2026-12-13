#!/bin/sh
# SET 4/5 finals: every shot at 1920x1080 -> C:/15minhistory_renders/ep4/finals/<clip>_1080.mp4 (H.264 crf 15, yuv420p,
# 24 fps). DO NOT RUN before the cut is approved.
#   sh ep4/tools/set04_final.sh            all eight shots        SHOTS="s04_04" sh ep4/tools/set04_final.sh   one
# Resumable: a clip whose mp4 has the right frame count is skipped; frames already on disk are skipped by the scene
# script (zero-byte ones, from a killed render, are deleted first). One clip's frames on disk at a time. set04.sh takes
# the shared Blender lock for each shot and releases it. Stops under 8 GB free.
cd "$(dirname "$0")/../.." || exit 1
OUTD=tests/ep4_preview/set04_final
DST=C:/15minhistory_renders/ep4/finals
export OUTD SAMPLES=${SAMPLES:-48}
mkdir -p "$OUTD" "$DST"
count() { ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$1" 2>/dev/null | tr -d '\r,'; }
for c in ${SHOTS:-s04_01 s04_03 s04_02 s04_04 s04_05 s05_01 s05_02 s05_03}; do
  mp4=$DST/${c}_1080.mp4
  want=$(python -c "d={};exec(open('ep4/blender/set04_edit.py',encoding='utf-8').read(),d);print(d['SHOTS']['$c'])" | tr -d '\r')
  if [ -f "$mp4" ] && [ "$(count "$mp4")" = "$want" ]; then echo "$c done already ($want frames)"; continue; fi
  free=$(df -k /c | awk 'NR==2{print int($4/1048576)}')
  if [ "$free" -lt 8 ]; then echo "STOP: $free GB free on C:"; exit 1; fi
  mkdir -p "$OUTD/$c"
  find "$OUTD/$c" -name '*.png' -size 0 -delete
  sh ep4/tools/set04.sh "$c" move 100
  got=$(ls "$OUTD/$c"/*.png 2>/dev/null | wc -l | tr -d ' ')
  if [ "$got" != "$want" ]; then echo "$c FAILED: $got of $want frames (run again to resume)"; exit 1; fi
  ffmpeg -loglevel error -y -framerate 24 -i "$OUTD/$c/%04d.png" -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -r 24 "$DST/${c}_part.mp4"
  n=$(count "$DST/${c}_part.mp4")
  if [ "$n" != "$want" ]; then echo "$c BAD ENCODE: $n of $want frames (frames kept)"; exit 1; fi
  mv -f "$DST/${c}_part.mp4" "$mp4"
  rm -rf "${OUTD:?}"/"${c:?}"
  echo "$c ok: $n frames -> $mp4"
done
