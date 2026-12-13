#!/bin/sh
# SET 7 finals: 1920x1080, H.264 crf 15, yuv420p, 24 fps -> C:/15minhistory_renders/ep4/finals/<clip>_1080.mp4
# Resumable (a finished mp4 is skipped; FORCE=1 redoes it), one clip's frames at a time, shared lock held per shot.
#   sh ep4/tools/set07_final.sh            SHOTS="s07_01" for a subset
cd "$(dirname "$0")/../.."
OUTD=C:/15minhistory_renders/ep4/frames_set07 SAMPLES=${SAMPLES:-64} CRF=15 SUFFIX=_1080 \
  MP4=C:/15minhistory_renders/ep4/finals sh ep4/tools/landing.sh set07 "${SHOTS:-s07_01 s07_02 s07_03}" move 100
