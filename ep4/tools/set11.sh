#!/bin/sh
# SET 11 runner: one Blender at a time (waits for any running blender.exe first).
#   sh ep4/tools/set11.sh <cam> [still|move] [scale]    env passes through (LOOK_V2, NOVOL, LIFE, FRAMES, SAMPLES ...)
cd "$(dirname "$0")/../.."
B=${BLENDER:-C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe}
while tasklist | grep -qi blender.exe; do sleep 20; done
export CAM=$1 MODE=${2:-still} LOOK_V2=${LOOK_V2-all}
OUTD=${OUTD:-tests/ep4_preview/set11}
mkdir -p "$OUTD/logs"
"$B" -b --factory-startup --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
  --python ep4/blender/set11_haiti.py -- "$OUTD" ${3:-50} > "$OUTD/logs/$1_$MODE.log" 2>&1
grep -E "SET11|Error|Traceback|error:" "$OUTD/logs/$1_$MODE.log" | head -20
