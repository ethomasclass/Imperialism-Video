#!/bin/sh
# set06b runner: one Blender at a time through the shared lock C:/15minhistory_renders/ep4/BLENDER.lock (atomic noclobber
# create, holds "<set> pid <PID>"; waits while another agent holds it, then for any stray blender.exe); the lock is
# released on every exit path (trap). Hold it per shot / per stills batch only.
#   sh ep4/tools/set06b.sh <cam> [still|move] [scale]   env passes through (OUTD, LOOK_V2, NOVOL, GREY, FRAMES, RANGE, SAMPLES, TOP, SIL ...)
cd "$(dirname "$0")/../.."
B=${BLENDER:-C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe}
LOCK=C:/15minhistory_renders/ep4/BLENDER.lock
until (set -o noclobber; echo "set06b pid $$" > "$LOCK") 2>/dev/null; do sleep 20; done
trap 'rm -f "$LOCK"' EXIT INT TERM
while powershell -NoProfile -Command "if (Get-CimInstance Win32_Process -Filter \"Name='blender.exe'\") { exit 0 } else { exit 1 }"; do sleep 20; done
export CAM=$1 MODE=${2:-still} LOOK_V2=${LOOK_V2-all}
OUTD=${OUTD:-tests/ep4_preview/set06b}
mkdir -p "$OUTD/logs"
"$B" -b --factory-startup --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
  --python ${SCENE:-ep4/blender/set06b_fleet.py} -- "$OUTD" ${3:-50} > "$OUTD/logs/$1_$MODE.log" 2>&1
grep -E "SET06B|SET09|Error|Traceback|error:" "$OUTD/logs/$1_$MODE.log" | head -${GREPN:-24}
