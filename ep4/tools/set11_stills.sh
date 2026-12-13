#!/bin/sh
# round of stills: first and last body frames of every shot at 50 %, 32 samples, then the contact sheet
cd "$(dirname "$0")/../.."
OUTD=${OUTD:-tests/ep4_preview/set11/stills}
export OUTD SAMPLES=${SAMPLES:-32}
for c in ${SHOTS:-s11_01 s11_02 s11_03b s11_03 s11_04 s11_05 s11_06 s11_07 s11_08 s11_10 s11_11 s11_12 s11_13 s11_16}; do
  sh ep4/tools/set11.sh $c still 50
done
python ep4/tools/set11_contact.py $OUTD ${CONTACT:-C:/15minhistory_renders/ep4/previews/set11/set11_contact_r1.jpg} "${ROUND:-r1}"
