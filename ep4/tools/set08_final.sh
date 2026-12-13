#!/bin/sh
# SET 8 finals: 1920x1080, H.264 crf 15, yuv420p, 24 fps -> C:/15minhistory_renders/ep4/finals/<clip>_1080.mp4
# Resumable (a finished mp4 is skipped; FORCE=1 redoes it), one clip's frames at a time, shared lock held per shot.
#   sh ep4/tools/set08_final.sh            SHOTS="s08_01" for a subset
cd "$(dirname "$0")/../.."
OUTD=C:/15minhistory_renders/ep4/frames_set08 SAMPLES=${SAMPLES:-64} CRF=15 SUFFIX=_1080 \
  MP4=C:/15minhistory_renders/ep4/finals sh ep4/tools/landing.sh set08 "${SHOTS:-s08_01 s08_02 s08_03}" move 100
