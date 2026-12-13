#!/bin/sh
# round of stills: first and last body frames of every shot at 50 %, 32 samples, then the contact sheet
cd "$(dirname "$0")/../.."
OUTD=${OUTD:-tests/ep4_preview/set04/stills}
export OUTD SAMPLES=${SAMPLES:-32}
for c in ${SHOTS:-s04_01 s04_02 s04_03 s04_04 s04_05 s05_01 s05_02 s05_03}; do
  sh ep4/tools/set04.sh $c still 50
done
python ep4/tools/set04_contact.py $OUTD ${CONTACT:-C:/15minhistory_renders/ep4/previews/set04/set04_contact_r1.jpg} "${ROUND:-r1}"
