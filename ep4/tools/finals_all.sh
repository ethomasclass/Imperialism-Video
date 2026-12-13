#!/bin/sh
# Run every approved set's finals one after another (each script is resumable and takes the Blender lock per shot).
cd "$(dirname "$0")/../.."
LOG=C:/15minhistory_renders/ep4/finals/finals_all.log
for s in set11 set01 set02 set03 set04 set06 set06b set07 set08 set10; do
  free=$(df -k /c | awk 'NR==2{print int($4/1048576)}')
  if [ "$free" -lt 9 ]; then echo "$(date +%F' '%T) STOP: only ${free} GB free" >> $LOG; exit 1; fi
  echo "$(date +%F' '%T) start $s (free ${free} GB)" >> $LOG
  sh ep4/tools/${s}_final.sh >> C:/15minhistory_renders/ep4/finals/${s}_final.log 2>&1
  echo "$(date +%F' '%T) end $s rc=$?" >> $LOG
done
echo "$(date +%F' '%T) ALL DONE" >> $LOG
