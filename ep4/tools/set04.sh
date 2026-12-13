#!/bin/sh
# SET 4/5 runner: one Blender on the machine at a time. Takes the shared lock C:/15minhistory_renders/ep4/BLENDER.lock
# with an atomic create (noclobber) and waits while it exists or any blender.exe runs; the lock is removed the moment
# the render ends (also on interrupt).
#   sh ep4/tools/set04.sh <cam> [still|move] [scale]    env passes through (LOOK_V2, NOVOL, LIFE, FRAMES, SAMPLES ...)
cd "$(dirname "$0")/../.."
B=${BLENDER:-C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe}
LOCK=C:/15minhistory_renders/ep4/BLENDER.lock
while :; do
  if ! powershell -NoProfile -Command "if (Get-Process blender -ErrorAction SilentlyContinue) { exit 0 } else { exit 1 }" && (set -o noclobber; echo "set04 $1 $$" > "$LOCK") 2>/dev/null; then
    break
  fi
  sleep 20
done
trap 'rm -f "$LOCK"' EXIT INT TERM
export CAM=$1 MODE=${2:-still} LOOK_V2=${LOOK_V2-all}
OUTD=${OUTD:-tests/ep4_preview/set04}
mkdir -p "$OUTD/logs"
"$B" -b --factory-startup --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
  --python ep4/blender/set04_culebra.py -- "$OUTD" ${3:-50} > "$OUTD/logs/$1_$MODE.log" 2>&1
rm -f "$LOCK"
grep -E "SET04|Error|Traceback|error:" "$OUTD/logs/$1_$MODE.log" | head -20
