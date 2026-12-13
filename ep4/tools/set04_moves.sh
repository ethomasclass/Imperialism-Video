#!/bin/sh
# SET 4/5 motion previews: every frame of each shot at 50 %, 24 fps (SAMPLES 24; 48 on swap frames), encode to
# C:/15minhistory_renders/ep4/previews/set04/set04_<shot>$SUF.mp4, ffprobe-check, then delete the frame folder.
#   SUF=_r5 SHOTS="s04_04" sh ep4/tools/set04_moves.sh
cd "$(dirname "$0")/../.." || exit 1
OUTD=${OUTD:-tests/ep4_preview/set04}
DST=C:/15minhistory_renders/ep4/previews/set04
SUF=${SUF-_r5}
export OUTD SAMPLES=${SAMPLES:-24}
mkdir -p $DST
for c in ${SHOTS:-s04_01 s04_02 s04_03 s04_04 s04_05 s05_01 s05_02 s05_03}; do
  free=$(df -k /c | awk 'NR==2{print int($4/1048576)}')
  if [ "$free" -lt 8 ]; then echo "STOP: $free GB free"; exit 1; fi
  want=$(python -c "d={};exec(open('ep4/blender/set04_edit.py',encoding='utf-8').read(),d);print(d['SHOTS']['$c'])" | tr -d '\r')
  sh ep4/tools/set04.sh $c move 50
  got=$(ls $OUTD/$c/*.png | wc -l | tr -d ' ')
  if [ "$got" != "$want" ]; then echo "$c has $got of $want frames: not encoded"; continue; fi
  ffmpeg -loglevel error -y -framerate 24 -i $OUTD/$c/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 19 $DST/set04_$c$SUF.mp4
  n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $DST/set04_$c$SUF.mp4 | tr -d '\r,')
  echo "$c mp4 frames $n / pngs $got / edit $want"
  if [ "$n" = "$want" ]; then rm -rf "${OUTD:?}"/"${c:?}"; fi
done
