#!/bin/sh
# SET 6b / SET 9 finals: every shot, every frame, 1920x1080, 24 fps (32 samples; 48 on swap frames) ->
# C:/15minhistory_renders/ep4/finals/<set>_<shot>_1080.mp4 (H.264 crf 15, yuv420p). Each clip carries its 1 s head and
# tail handles (body in/out: P/ep4/build/clips3d.md). Resumable: a clip whose mp4 already has the right frame count is
# skipped, and a half-rendered frame folder is continued (the scene skips frames that exist). One clip's frames on disk
# at a time: they are deleted once ffprobe confirms the mp4 (only the literal folders named in clean() below).
# The Blender lock is taken per shot (inside <set>.sh). Stops under 9 GB free on C:.
#   sh ep4/tools/set06b_final.sh              SHOTS="s6b_02 s6b_03" for a subset      (set09_final.sh calls this with SET=set09)
cd "$(dirname "$0")/../.."
S=${SET:-set06b}
case $S in
  set06b) DEF="s6b_01 s6b_02 s6b_03 s6b_04" ;;
  set09) DEF="s09_01 s09_02 s09_03 s09_04" ;;
  *) echo "unknown set $S"; exit 1 ;;
esac
OUTD=tests/ep4_final/$S
DST=C:/15minhistory_renders/ep4/finals
export OUTD SAMPLES=${SAMPLES:-32}
mkdir -p "$DST" "$OUTD"

clean() {      # the frame folder of one finished clip; literal paths only
  case $1 in
    s6b_01) rm -rf tests/ep4_final/set06b/s6b_01 ;;
    s6b_02) rm -rf tests/ep4_final/set06b/s6b_02 ;;
    s6b_03) rm -rf tests/ep4_final/set06b/s6b_03 ;;
    s6b_04) rm -rf tests/ep4_final/set06b/s6b_04 ;;
    s09_01) rm -rf tests/ep4_final/set09/s09_01 ;;
    s09_02) rm -rf tests/ep4_final/set09/s09_02 ;;
    s09_03) rm -rf tests/ep4_final/set09/s09_03 ;;
    s09_04) rm -rf tests/ep4_final/set09/s09_04 ;;
  esac
}

count() { ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$1"; }

for c in ${SHOTS:-$DEF}; do
  want=$(python ep4/tools/set06b_nframes.py $S $c)
  out=$DST/${S}_${c}_1080.mp4
  if [ -f "$out" ] && [ "$(count "$out")" = "$want" ]; then echo "$c done already ($want frames)"; continue; fi
  free=$(df -k /c | tail -1 | awk '{print int($4/1048576)}')
  if [ "$free" -lt 9 ]; then echo "STOP: only $free GB free on C:"; exit 1; fi
  sh ep4/tools/$S.sh $c move 100
  have=$(ls $OUTD/$c/*.png 2>/dev/null | wc -l)
  if [ "$have" != "$want" ]; then echo "$c: $have of $want frames rendered; run again to continue"; exit 1; fi
  ffmpeg -loglevel error -y -framerate 24 -i $OUTD/$c/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 15 -r 24 "$out"
  n=$(count "$out")
  echo "$c mp4 frames $n / $want"
  if [ "$n" = "$want" ]; then clean $c; else echo "$c: encode short, frames kept"; exit 1; fi
done
