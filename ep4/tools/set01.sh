#!/bin/sh
# SET 1 runner: one Blender at a time. Takes the shared lock C:/15minhistory_renders/ep4/BLENDER.lock atomically
# (noclobber), waits while it exists, and removes it the moment the render ends.
#   sh ep4/tools/set01.sh <cam> [still|move] [scale]    env passes through (LOOK_V2, NOVOL, GREY, SIL, FRAMES, SAMPLES ...)
cd "$(dirname "$0")/../.."
B=${BLENDER:-C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe}
LOCK=C:/15minhistory_renders/ep4/BLENDER.lock
# (the lock alone decides: `tasklist` hung for minutes on Dec 7 and stalled the runner)
# LOCKHELD=1: the caller already holds the lock for a short batch (it releases it).
if [ -z "$LOCKHELD" ]; then
  while ! ( set -o noclobber; echo "set01 $1 $$" > "$LOCK" ) 2>/dev/null; do
    sleep 0.3
  done
  trap 'rm -f "$LOCK"' EXIT INT TERM
fi
export CAM=$1 MODE=${2:-still} LOOK_V2=${LOOK_V2-all}
OUTD=${OUTD:-tests/ep4_preview/set01}
mkdir -p "$OUTD/logs"
"$B" -b --factory-startup --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
  --python ep4/blender/set01_magellan.py -- "$OUTD" ${3:-50} > "$OUTD/logs/$1_$MODE.log" 2>&1
grep -E "SET01|Error|Traceback|error:" "$OUTD/logs/$1_$MODE.log" | head -20
if [ -z "$LOCKHELD" ]; then rm -f "$LOCK"; trap - EXIT INT TERM; fi
