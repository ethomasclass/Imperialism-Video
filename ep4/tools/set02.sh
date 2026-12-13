#!/bin/sh
# SET 2 runner: one Blender at a time. Takes the shared lock C:/15minhistory_renders/ep4/BLENDER.lock atomically
# (noclobber; waits while another agent holds it), then also waits for any blender.exe still running without the lock;
# the lock is removed the moment Blender exits (trap).
#   sh ep4/tools/set02.sh <cam> [still|move] [scale]    env passes through (DIR, LOOK_V2, NOVOL, LIFE, FRAMES, SAMPLES ...)
cd "$(dirname "$0")/../.."
B=${BLENDER:-C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe}
LOCK=C:/15minhistory_renders/ep4/BLENDER.lock
until (set -o noclobber; echo "set02 $$" > "$LOCK") 2>/dev/null; do sleep 20; done
trap 'rm -f "$LOCK"' EXIT INT TERM
while powershell -NoProfile -Command "if (Get-Process blender -ErrorAction SilentlyContinue) { exit 0 } else { exit 1 }"; do sleep 20; done
export CAM=$1 MODE=${2:-still} LOOK_V2=${LOOK_V2-all}
OUTD=${OUTD:-tests/ep4_preview/set02}
mkdir -p "$OUTD/logs"
"$B" -b --factory-startup --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
  --python ep4/blender/set02_havana.py -- "$OUTD" ${3:-50} > "$OUTD/logs/$1_$MODE.log" 2>&1
grep -E "SET02|Error|Traceback|error:" "$OUTD/logs/$1_$MODE.log" | head -20
