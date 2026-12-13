#!/bin/sh
# SET 9 finals: the four desert shots at 1920x1080 -> C:/15minhistory_renders/ep4/finals/set09_<shot>_1080.mp4
# (see set06b_final.sh, which does the work: resumable, one clip's frames at a time, lock per shot).
#   sh ep4/tools/set09_final.sh               SHOTS="s09_02" for a subset
SET=set09 exec sh "$(dirname "$0")/set06b_final.sh"
