#!/bin/sh
# SET 6 motion previews: every frame of each shot at 50 %, 24 fps (SAMPLES 24; 48 on swap frames), encode to
# C:/15minhistory_renders/ep4/previews/set06/set06_<shot>.mp4, ffprobe-check, then delete the frame folder.
cd "$(dirname "$0")/../.."
OUTD=${OUTD:-tests/ep4_preview/set06}
DST=C:/15minhistory_renders/ep4/previews/set06
export OUTD SAMPLES=${SAMPLES:-24}
mkdir -p $DST
for c in ${SHOTS:-s06_01 s06_02 s06_03 s06_04 s06_05 s06_06 s06_07}; do
  sh ep4/tools/set06.sh $c move 50
  ffmpeg -loglevel error -y -framerate 24 -i $OUTD/$c/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 19 $DST/set06_${c}${SUF}.mp4
  n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $DST/set06_${c}${SUF}.mp4)
  want=$(ls $OUTD/$c/*.png | wc -l)
  echo "$c mp4 frames $n / pngs $want"
  if [ "$n" = "$want" ] && [ "$n" -gt 0 ]; then
    rm -rf $OUTD/$c
  fi
done
