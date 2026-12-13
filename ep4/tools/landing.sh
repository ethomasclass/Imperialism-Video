#!/bin/sh
# SETs 7, 8, 10 runner: one Blender at a time through the shared lock (atomic; held for one shot, released on every exit).
#   sh ep4/tools/landing.sh <set07|set08|set10> "<cam> [cam ...]" [still|move] [scale]
# env passes through (OUTD, FRAMES, SAMPLES, NOVOL, LIFE, GREY, LOOK_V2, STEP, FORCE). MP4=<dir>: after a move, encode
# <dir>/<cam>SUFFIX.mp4 (CRF, default 19), ffprobe-check the count and delete that clip's frames.
cd "$(dirname "$0")/../.."
B=${BLENDER:-C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe}
LOCK=C:/15minhistory_renders/ep4/BLENDER.lock
SET=$1; CAMS=$2; export MODE=${3:-still} LOOK_V2=${LOOK_V2-all}; SC=${4:-50}
case $SET in set07) SRC=set07_corinto;; set08) SRC=set08_veracruz;; set10) SRC=set10_bizoton;; *) echo "which set?"; exit 2;; esac
OUTD=${OUTD:-tests/ep4_preview/$SET}
mkdir -p "$OUTD/logs"
GOT=0
trap '[ $GOT = 1 ] && rm -f C:/15minhistory_renders/ep4/BLENDER.lock' EXIT
trap 'exit 130' INT TERM
for CAM in $CAMS; do
  export CAM
  if [ -n "$MP4" ] && [ -z "$FORCE" ] && [ -s "$MP4/$CAM$SUFFIX.mp4" ]; then echo "$CAM mp4 exists: skipped"; continue; fi
  free=$(df -m /c | tail -1 | awk '{print $4}')
  if [ "$free" -lt 8000 ]; then echo "STOP: $free MB free on C:"; exit 3; fi
  until (set -o noclobber; echo "$SET $$" > "$LOCK") 2>/dev/null; do sleep 15; done
  GOT=1
  while powershell -NoProfile -Command "if (Get-CimInstance Win32_Process -Filter \"Name='blender.exe'\") { exit 0 } else { exit 1 }"; do sleep 10; done
  "$B" -b --factory-startup --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
    --python ep4/blender/$SRC.py -- "$OUTD" $SC > "$OUTD/logs/${CAM}_$MODE.log" 2>&1
  rm -f C:/15minhistory_renders/ep4/BLENDER.lock; GOT=0
  grep -E "^SET[01]|Error|Traceback|error:|line [0-9]+, in" "$OUTD/logs/${CAM}_$MODE.log" | head -30
  if [ "$MODE" = move ] && [ -n "$MP4" ]; then
    mkdir -p "$MP4"
    want=$(ls "$OUTD/$CAM" 2>/dev/null | grep -c png)
    need=$(python -c "import sys; sys.path.insert(0,'ep4/blender'); sys.dont_write_bytecode=True; print(__import__('${SET}_edit').SHOTS['$CAM'])")
    if [ "$want" != "$need" ]; then echo "$CAM only $want of $need frames: not encoded"; continue; fi
    ffmpeg -loglevel error -y -framerate 24 -i "$OUTD/$CAM/%04d.png" -c:v libx264 -pix_fmt yuv420p -crf ${CRF:-19} "$MP4/$CAM$SUFFIX.mp4"
    n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$MP4/$CAM$SUFFIX.mp4")
    echo "$CAM mp4 frames $n / pngs $want"
    if [ "$n" = "$want" ]; then rm -rf "${OUTD:?}/${CAM:?}"; fi
  fi
done
