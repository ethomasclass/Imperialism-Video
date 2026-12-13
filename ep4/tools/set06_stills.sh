#!/bin/sh
# round of stills: first and last body frames of every shot at 50 %, 32 samples, then the contact sheet
cd "$(dirname "$0")/../.."
OUTD=${OUTD:-tests/ep4_preview/set06/stills}
export OUTD SAMPLES=${SAMPLES:-32}
for c in ${SHOTS:-s06_01 s06_02 s06_03 s06_04 s06_05 s06_06 s06_07}; do
  sh ep4/tools/set06.sh $c still 50
done
mkdir -p C:/15minhistory_renders/ep4/previews/set06
python ep4/tools/set06_contact.py $OUTD ${CONTACT:-C:/15minhistory_renders/ep4/previews/set06/set06_contact_r1.jpg} "${ROUND:-r1}"
