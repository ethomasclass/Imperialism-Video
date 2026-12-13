#!/bin/sh
# quick test stills of several SET 6 shots, the lock taken per shot:  OUTD=... SAMPLES=8 sh ep4/tools/set06_batch.sh 35 s06_01 s06_02
cd "$(dirname "$0")/../.."
sc=$1; shift
for c in "$@"; do sh ep4/tools/set06.sh $c still $sc; done
