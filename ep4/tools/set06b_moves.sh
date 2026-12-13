#!/bin/sh
# Motion previews (SET 6b / SET 9): every frame of each shot at 50 %, 24 fps (24 samples; 48 on swap frames), encoded to
# C:/15minhistory_renders/ep4/previews/<set>/<set>_<shot>.mp4, ffprobe-checked, then the frame folder is deleted (one
# clip's frames on disk at a time). The lock is taken per shot.   SET=set09 SHOTS="s09_01" SUF=_r2 sh ep4/tools/set06b_moves.sh
cd "$(dirname "$0")/../.."
S=${SET:-set06b}
OUTD=${OUTD:-tests/ep4_preview/$S}
DST=C:/15minhistory_renders/ep4/previews/$S
export OUTD SAMPLES=${SAMPLES:-24}
mkdir -p $DST
if [ "$S" = set09 ]; then DEF="s09_01 s09_02 s09_03 s09_04"; else DEF="s6b_01 s6b_02 s6b_03 s6b_04"; fi
for c in ${SHOTS:-$DEF}; do
  free=$(df -k /c | tail -1 | awk '{print int($4/1048576)}')
  if [ "$free" -lt 9 ]; then echo "STOP: only $free GB free on C:"; exit 1; fi
  sh ep4/tools/$S.sh $c move 50
  ffmpeg -loglevel error -y -framerate 24 -i $OUTD/$c/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 19 $DST/${S}_$c${SUF}.mp4
  n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $DST/${S}_$c${SUF}.mp4)
  want=$(ls $OUTD/$c/*.png | wc -l)
  echo "$c mp4 frames $n / pngs $want"
  if [ "$n" = "$want" ] && [ "$n" -gt 0 ]; then rm -rf "${OUTD:?}"/"${c:?}"; fi
done
