# Countryside set (ep2/blender/countryside.py): progress log

## Pass of Nov 27 (evening), the lead's review of the first stills
State at start: the previous agent had stopped mid-edit (20:32). The script ran; tent lighting, the `close` camera and
the candle move had been started; `surround` was named in CAM_AREA but not built.

Done:
- **Cards**: real Ep 2 sprites everywhere except Marti. Camp people now use the farm_w / farm_m sets (were placeholders).
  Poses pinned through the shared `ep2/blender/card_poses.py` (owned with the Santiago set; API `POSE[root name] =
  dict(cell, flip)`): tower sentry `pa1` in profile; burning-farm soldiers `pa1`/`pa3`/`tb2`; camp people `tb2`/`tb1`/
  `ta3` only (never facing out); Garcia `tb2`; ring soldiers `pa2` bayonet advance mirrored toward Garcia, `pa1`, `ta1`.
  `put(..., pose=, face_to=)` turns the figure to the point and mirrors the drawing to match.
- **farm wide**: foreground crop rows (hilled rows, greens, young tobacco) left of the path behind a rail fence; banana
  patch and fence on the right; four nearer mogotes (300 to 400 m) in the view.
- **burning road**: the pale palm stub at frame left moved out of shot; flames about 1.6x taller; house and shed smoke
  darker (#7d726a / #1c1817) and taller (rise 125 m).
- **town high**: camera re-aimed after plate S4 (tower left third, ditch and wire diagonal across the foreground,
  church top right, more sky); huts denser, old grey-brown thatch; 34 charred trunks on the burned land west of the
  wire; overcast: darker sky, low cloud banks, harder light (sun 2.9, angle 9); cooking smoke thin and grey. `wire`
  is the eye-level view from outside the wire (unchanged camera).
- **tent**: desk camera moved so Marti sits at the desk's west end, seen from behind and to his right, the candle and
  pages past his shoulder, hammock right, flap and night with palms at right (plate S12). Hammock lighter plus a warm
  fill under it (it follows the candle in the move). Placeholder: ears removed, rim light on the candle side.
  Bug fixed: the candle flame's origin sat at the world origin, so during the match it drew a second flame off to
  the right. `close`/`candle` start over his shoulder on the candle.
- **surround (shot 3.2)**, new: dusk clearing in the manigua, scrub clumps, cane and royal palms beyond, a dead tree;
  low sun ahead (backlight), long shadows toward the lens. `ring` still and `closing` (6 s push toward Garcia's back).

Renders (50%, CARDS=1): all stills, move key frames (walk, push, candle 0/24/60/120/179, closing 0/179), contact sheet
`tests/ep2_preview/countryside/_contact_countryside.jpg`. A still takes about 2 to 4 s of render.

Open:
- Marti has no sprite; the placeholder is crude, and is in the foreground of `close` / the start of `candle`.
- Garcia's sprite is the 1898 general (white hair shows from behind). Needs a younger 1874 back view.
- The farm_w sprites all carry the head bundle and pot, so the camp reads as people just arrived. No child cards
  (scaled adult cards looked wrong, so children were dropped from the camp).
- The full moves (walk, push, candle, closing) are only checked at key frames.

## Follow-up, Nov 27 (late): new sprites c_marti, c_garcia1874, c_child
- **Marti**: `marti_back` now draws from c_marti, pinned to `pa2` (full back, seated at the crate desk; pa1 shows his
  profile, so it is not used). The card carries the desk, seat and candle, so with the sprite present the 3D `desk`
  object (box, pages, ink, bottle) hides and the card stands at the desk's place (MX, MY = -0.72, 0.95; drawing height
  1.42 m, head about 1.3 m). The 3D flame and halo sit on the drawn wick (u 0.856, v 0.835) and follow the card as it
  turns with the camera (a wrapper on the hook's `_update`); the candle's light sits 14 cm behind the card, where the
  real candle would be. Without CARDS the 3D desk and candle are as before.
- `desk` camera moved in (0.4, -2.8, 1.4); `close` and the start of `candle` are over his shoulder onto the drawn candle.
- **Garcia 1874** (`garcia1874`, tb2) replaces the 1898 card in `ring` / `closing`: dark hair, hat on.
- **Children** (`farm_child`, c_child, 1.2 m): two girls walk on the road on their mothers' left (fa1-fa3, raised right
  hand toward the mother); the old shrunken-adult "children" in the column were removed. Two girls in the camp (tb2,
  tb1) beside women at the wire.
- `far`: the near palm (was at -56, -93.5) moved behind the camera.
- Re-rendered: tent desk, close, candle 0/24/60/120/179, ring, closing 0/179, road, far, high, walk 0/239; contact
  sheet rebuilt.
- Open: the close-up is a 2D drawing seen large (fine at 50%, soft at 100%); the drawn flame is lit from the first
  frame under the 3D flame (hidden by the black and the match in the move).

## Life pass and motion clips, Nov 28 (Ellis: plenty of life in every 3D scene; no stills in the video)
Run: `CARDS=1 CAM=<cam> SEC=<seconds> blender ... countryside.py -- <frames_dir> 50` -> 24 fps frames in
`<frames_dir>/<cam>/`; queue + encode + contact sheet with the runner (one Blender at a time). Frames live on
`D:/15minhistory_renders/projects/American_Imperialism/ep2/motion_frames/countryside/`; clips and contact sheets in
`tests/ep2_preview/countryside/motion/`. Shared helpers in `ep2/blender/life.py` (the Santiago techniques lifted out).
- Camera: `MOTION_CAMS` (a gentle eased drift per shot, already moving on the first and last frames).
- Every card lives: breath and a small sway about the feet (card_poses), staggered turns in the camp crowd, the tower
  sentry's one glance (ta2), walkers on the hook's facing-v2 kits.
- ring: the soldiers close in by short advances: the men at the sides march on the hook's profile kit (c_spanish
  ea1-4), the men straight ahead (ta1) keep a bayonet advance with a step bob (no toward walk is drawn), pauses in pa1;
  Garcia breathes, sways, turns his head once (tb1). Grass/cane wind, scrub stirring (Displace), hawks, a crossing bird.
  The "bubbling black blobs" were the scrub clumps: rocked with a rotation about their origins, which sit at the world
  origin, so they bobbed up and down; now a Displace.
- tent: uneven candle flicker every frame (slow breath + waver + random gutters) on the candle, bounce and hammock
  lights, the flame scales/leans, the halo pulses; moths about the flame; fireflies on lines of sight through the flap
  (desk only: the close-up sees no outside). Marti breathes.
- burning: embers, cane/tobacco/palm wind, cloud shadows, dust gusts on the road, hens running across the road, a dog
  with the families, hawks; the near palm crowns by the lens are left out of the wind (one flicked into frame).
- town: a line of new arrivals walking in along the inside of the wire with two Spanish escorts (the old ta2->fa2
  swap is gone; facing v2 picks the kit), hens pecking, a dog, vultures (two over the tower for `tower`), the sentry's
  glance, wind in the palms; `tower` re-aimed so the flag is in frame.
- Cells wanted (Flow): c_spanish toward walk (ring men straight ahead); c_farm_w profile walk (crossers use her 3/4
  walk wa1-4).
- `DIAG=u,v` prints the meshes covering that point of the frame (a probe for stray shapes).
