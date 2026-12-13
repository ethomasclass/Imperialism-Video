#!/bin/sh
# SET 6b stills round: first and last body frame of every shot at 50 %, 32 samples (the lock is taken per shot), then
# the contact sheet and the value check.   ROUND=r1 SHOTS="s6b_01 ..." GREY=1 sh ep4/tools/set06b_stills.sh
cd "$(dirname "$0")/../.."
S=${SET:-set06b}
OUTD=${OUTD:-tests/ep4_preview/$S/stills}
export OUTD SAMPLES=${SAMPLES:-32}
for c in ${SHOTS:-s6b_01 s6b_02 s6b_03 s6b_04}; do
  sh ep4/tools/$S.sh $c still 50
done
mkdir -p C:/15minhistory_renders/ep4/previews/$S
python ep4/tools/set06b_contact.py $S $OUTD ${CONTACT:-C:/15minhistory_renders/ep4/previews/$S/${S}_contact_${ROUND:-r1}.jpg} "${ROUND:-r1}"
python ep4/tools/set01_values.py $OUTD/${S}_*.png
