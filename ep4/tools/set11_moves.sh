#!/bin/sh
# SET 11 motion previews: every frame of each shot at 50 %, 24 fps (SAMPLES 24; 48 on swap frames), encode to
# C:/15minhistory_renders/ep4/previews/set11/set11_<shot>.mp4, ffprobe-check, then delete the frame folder.
cd "$(dirname "$0")/../.."
OUTD=${OUTD:-tests/ep4_preview/set11}
DST=C:/15minhistory_renders/ep4/previews/set11
export OUTD SAMPLES=${SAMPLES:-24}
mkdir -p $DST
for c in ${SHOTS:-s11_01 s11_02 s11_03b s11_03 s11_04 s11_05 s11_06 s11_07 s11_08 s11_10 s11_11 s11_12 s11_13 s11_16}; do
  sh ep4/tools/set11.sh $c move 50
  ffmpeg -loglevel error -y -framerate 24 -i $OUTD/$c/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 19 $DST/set11_$c.mp4
  n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $DST/set11_$c.mp4)
  want=$(ls $OUTD/$c/*.png | wc -l)
  echo "$c mp4 frames $n / pngs $want"
  if [ "$n" = "$want" ] && [ "$n" -gt 0 ]; then
    mkdir -p $OUTD/_check; cp $OUTD/$c/0024.png $OUTD/_check/${c}_0024.png 2>/dev/null
    rm -rf $OUTD/$c
  fi
done
