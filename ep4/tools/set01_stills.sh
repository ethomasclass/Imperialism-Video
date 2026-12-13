#!/bin/sh
# round of stills: first and last body frames of every shot at 50 %, 32 samples, then the contact sheet
cd "$(dirname "$0")/../.."
OUTD=${OUTD:-tests/ep4_preview/set01/stills}
export OUTD SAMPLES=${SAMPLES:-32}
for c in ${SHOTS:-s01_01 s01_02 s01_03 s01_04}; do
  sh ep4/tools/set01.sh $c still 50
done
python ep4/tools/set01_contact.py $OUTD ${CONTACT:-C:/15minhistory_renders/ep4/previews/set01/set01_contact_r1.jpg} "${ROUND:-r1}"
