# SET 7: Corinto, August-September 1912 (and the landing kit shared by SETs 7, 8, 10)

Files: `set07_corinto.py`, `set07_edit.py`; shared `landing_kit.py` (light, sky, sea, smoke, camera), `landing_build.py`
(boats, ships, houses, cargo, trees), `landing_people.py` (the men, columns, birds, flags). Runner `ep4/tools/landing.sh`,
sheet + value check `landing_contact.py`, strips `landing_strip.py`, animatic `landing_animatic.sh`, finals `set07_final.sh`.
Sprites: cut by `cut_cards_ep4.py`, then `landing_sprites.py` (run on a fresh cut only).

**Colour script:** wet-season noon: jade water, khaki and timber, a cream cumulus wall over a green cone; train red is the accent.

## Decisions and departures from the spec
- Sun az 212 el 38 (spec az 80 el 40): the lens looks north-east in all three shots, so a south-west key lights the men and
  the pier's near faces. Same sun in all three.
- The volcano's bearing is cheated per shot (71 / 1.5 / 6) so it stands in every frame.
- The train stands at y -35 in s07_02 and -25.2 in s07_03.
- The USS Annapolis is the vehicle kit's grey Nashville, far off and hazed. The collier Justin is modelled
  (`landing_build.collier`) but not placed.
- No rifle is handed up into the boxcar: no drawing holds one out. The climbers wear slung rifles.
- Clip plane 0.25-24000 m: cloud cards are bent round the lens and stand 7 % apart, because at 9 km the depth buffer tore them.

## Fixed in the rounds
Cloud cards cutting through each other; smoke cards masking each other (`show_transparent_back` must be True); sky showing
through the boxcar; two waiting Marines standing on the same spot (the "split man" in s07_03 f024); the marching-away
drawings' near-black far leg and arm lifted to the uniform's shade tone in all three khaki variants.

## Pre-flight (Dec 12, 50 %, 24 samples)
| check | s07_01 | s07_02 | s07_03 |
|---|---|---|---|
| A nearest thing to the lens | 2.7 m ok | 4.6 m ok | 4.6 m ok |
| D range (0.55 or more) | 0.76-0.77 | 0.73-0.74 | 0.81-0.82 |
| D median / P98 | 0.53 / 0.94 | 0.56 / 0.94 | 0.36 / 0.93 |
| F largest flat fill | 3-7 % | 4-5 % | 4 % |
| mp4 frames (wanted) | 154 (154) | 139 (139) | 192 (192) |
| change per frame, median / max (0-255) | 3.9 / 5.8 | 2.2 / 3.0 | 1.8 / 4.0 |

C heads: Marine 7.37 ok; bluejacket 7.93 front (over 7.8), 7.27 back; townspeople not measurable under hats.

## Still open
- FAIL: the climbers' two fists span 0.5 m across the grab iron (car x -1.63 to -1.10); one hand of each drawing misses it.
- The townspeople and dock workers stand still apart from breathing.
- s07_03's lower third sits beside an anonymous Marine's back: check in the cut that he is not read as Butler.
- 1080p finals not run. Lens preview only at 50 %.
