#!/bin/sh
# SET 3 finals: every shot at 1920x1080 -> C:/15minhistory_renders/ep4/finals/<clip>_1080.mp4 (H.264 crf 15, yuv420p, 24 fps).
# DO NOT RUN before main approves the cut. Resumable (clips with the right frame count are skipped, frames on disk are kept);
# one clip at a time, lock per shot. Nothing is deleted: the folder that can go is printed (about 0.5 GB a clip).
cd "$(dirname "$0")/../.." || exit 1
free=$(df -k /c | awk 'NR==2{print int($4/1048576)}')
if [ "$free" -lt 10 ]; then echo "STOP: $free GB free on C:"; exit 1; fi
python ep4/tools/set23_run.py final set03 ${SHOTS:-s03_01,s03_02,s03_03}
