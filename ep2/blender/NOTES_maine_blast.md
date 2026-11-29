# USS Maine blast and sinking (ep2/blender/maine_blast_ep2.py): progress log

Replaces Ep 1's `renders_cut/maine_blast.mp4`, which was two stills cut together (calm, then the full burst; 3.5 s at
30 fps, the cut at 1.20 s). The new sequence is full motion, 24 fps, four shots on one event timeline.

## How it's built
- `havana.py` (Ep 1) is executed up to its finishing pass with the source unchanged (one string patch adds this
  script's cameras to its CAMS so the lamps and water glints are laid out for the right eye), then the ship, the event,
  then havana's own finishing pass, then the transparent effects. `maine_ship.py` comes in through havana.
- Ship: `M['root']` keyed for the jolt, the settle (z 0 -> -6.3 m), a 7.5 degree list and a 2 degree bow-down trim;
  `M['fwd']` (the forward third) heaves up and then drops nose-first about the break, gone by 4.4 s after the flash.
  Everything on the forward third, and the bridge/conning tower just aft of the break, is hidden at the flash; a heap
  of dark and scorched plates and bent beams appears there (hung on the after body, so it sinks with it). The fore
  mast leans 16 degrees forward, the forward funnel topples aft, the after funnel tilts a little.
- Explosion: Ep 1's cut-paper spike burst (0.4 s), a fireball of emissive puffs cooling white -> yellow -> orange ->
  red, each burning out into a smoke puff that keeps rising; three secondary blasts at +0.62, +1.42, +2.67 s; a warm
  point light (4e7 W at the flash, decaying) plus a view-exposure kick and the overcast banks brightening; 56 debris
  pieces on ballistic arcs, each with a splash where it lands; a shock ring racing over the water; a spray skirt;
  a Wave-modifier swell (62 m/s) that the other ships roll and heave on as it reaches them.
- Burning: 10 fires on the wreck (3-layer flickering flame tongues) that gutter out as the water reaches them, 5
  floating fires, three flickering fire lights, a smoke column of ~90 puffs lit warm from below (fx.soft_mat), 70
  embers, flickering firelight wedges on the water.
- Calm: deck lamps flicker (they go out at the flash), the water heaves (havana's drift), glints shimmer, the Morro
  light sweeps (9 s per turn) and flares as it passes the lens, the moored ships roll gently.
- People (CARDS=1, Ellis Nov 28): Ep 1 sprite cards, kept small. Calm: two seamen at the starboard rail, the marine
  sentry on the quarterdeck, the officer of the deck on the after bridge, standing, breathing, a slight sway; all
  keyed out at the flash frame (no figures after it). Sink: each rescue boat rows with four c_seaman cards in the
  rowing drawing (pa1) and a c_lieutenant at the tiller (pa1, seated), dim and lantern-lit. Card emission is turned
  down from the hook's 0.45 (night) and their hashed shadows are off.
- Effects are keyed on twos (12 fps); cameras, the blast light, the exposure and the shock ring run at 24.

## Shots (global frame g, 24 fps; g 0 = "Six days after", ch 5 77.02 s)
| shot | g | length | cut position | camera |
|---|---|---|---|---|
| calm | 0-105 | 4.42 s | ch 5 77.02 -> 81.24 (chapter end) + 0.18 s | low on the starboard quarter, slow push; city lights, the Morro beam |
| blast | 101-249 | 6.21 s | ch 6 0.00 -> 6.21 | starboard side at 210 m, shake at each blast |
| burn | 250-350 | 4.21 s | ch 6 6.25 -> 10.42 | low off the wrecked bow, push in |
| sink | 351-485 | 5.63 s | ch 6 10.46 -> 16.08 ("Nobody knew what" = 14.70 s = sink frame 102) | port quarter, slow pull back, boats rowing in |

**Flash frame:** global 130 = blast-shot frame 29 = **1.208 s into the blast clip** = ch 6 1.208 s. The old clip's
hit was at 1.20 s, so `harbor_maine_blast_spot.wav` lines up as it was (+8 ms).

## History notes / staged choices
- Sigsbee: "a dark, overcast night": no moon is drawn (the brief asked for moonlit water). The shimmer is the
  overcast and the town's lamps.
- The sinking is compressed into ~10 s across cuts (in life, minutes). The list, the mast's lean, the funnel and the
  heap's shape are illustrative; the wreck photographs show the twisted forward superstructure and the masts above water.
- The Morro light is drawn as a sweeping beam (readable), not as its actual flashing character.
- No bodies, no figures after the flash except the rowers in the distant boats.

## Log
- Nov 28 11:10 first stills: fireball too small at 360 m, glare from point-light speculars on the glossy water -> camera
  in to 210 m, fireball and column scaled up, light speculars 0.03-0.04.
- 11:20 firelight wedges toned down; spray skirt lower and fainter; sink camera in to ~110 m; boats moved in front of it;
  lantern lights 220 W.
- 11:25 cards added (Ellis). Ship went dark in the new calm framing: the 40 degree soft night sun, aimed down that lens,
  was shadowed by havana's faceted overcast banks 9 km out (EEVEE legacy ignores visible_shadow). All emissive
  materials now cast no shadow.
- 11:29-12:26 full render at 50% (960x540, ~4-8 s a frame), frames in D:/15minhistory_renders/projects/American_Imperialism/ep2/motion_frames/maine_blast/<shot>/.; previews and contact sheet in tests/ep2_preview/maine_blast/.

## Render
    blender -b --python render/utf8.py --python render/cards_hook.py --python ep2/blender/maine_blast_ep2.py -- <out> 50 <shot>
    (CARDS=1; ~3-6 s a frame at 50%; FRAMES / STEP / FORCE / STILLS as in the header)

## Water flicker fix (Nov 28, afternoon; burn and sink re-rendered)
- Main cause: the swell's Wave modifier is cyclic by default, so 1.3 m ripples kept racing through the 4.4 m facets
  for the rest of the sequence. It is now one ring (no cycling, lifetime 5 s).
- The Morro beam swept over the camera at sink frames 121-123 and washed the water in a wedge. The beam is now drawn
  short while it points at the lens.
- Also: the water's heave is continuous and 5x slower with broader swells; fire and lantern lights flicker smoothly
  (no per-key random); flames and firelight are interpolated; burn and sink hold the camera still and move by zoom;
  water roughness is 0.16 in those two shots; 32 samples.
- Mean frame-to-frame change in the water band at the end of sink went from about 6 (spikes up to 16) to 0.06-0.8.
