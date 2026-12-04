# Ep 3 ch 4-5: the coaling station (CS1-CS2), the stokehold / coal hop (SH1), Manila Bay (MB1-MB2): build log

Spec: `C:\15minhistorystyle\projects\American_Imperialism\ep3\scenes\ch45_SHOTS.md` (+ `ch45_LOG.md`,
`research_v2/FACTS_CH45.md`, plates `flow/in/ch45/`, `TRANSITIONS.md` #2). Nothing committed. Dec 1, 2026.

## Files
- `ep3/blender/ch45.py`: all three sets (CAM picks one), the shared cruiser model, people, light, cameras, render. Layout in its header.
- `ep3/blender/ch45_edit.py`: VO timing (178 wpm + holds, 1 s handles). Frames: cs1 156, cs2 173, sh1 151, mb1 243, mb2 174.
- `ep3/blender/animatic_ch45.py`: `ch45_<cam>.mp4` + `ch45_animatic.mp4` (handles trimmed, a 2 s slug where the EXPL map goes)
  to `C:\15minhistory_renders\ep3\previews\ch45\`, ffprobe-checked.
- `ep3/blender/assets/ch45_ember_field.png`: the SH1 end frame's ember field (3072x1728, drawn by ch45.py; `REDRAW=1` redraws).
- `tests/ep3_preview/ch45/still.sh <cam> <frame|last>` (waits for a free Blender), `run_moves.sh` (all shots, `times.txt`).

```
CARDS=1 CAM=cs1|cs2|sh1|mb1|mb2 FRAME=0|last blender -b --python render/utf8.py --python render/cards_hook.py --python ep3/blender/ch45.py -- tests/ep3_preview/ch45/stills 50 still
```

## Decisions (Ellis, Dec 1) and staging choices
- Coaling = contract porters' basket chain up three hung stepped stages to a coal port (porter98_m, pa1/pa2/pa3 cells, each
  alternating to its neighbour cell every 1.6 s, staggered, so the chain "passes"). White German cruisers, grey Americans.
- **The cruiser is one model** (`cruiser()`): the station's peacetime white-and-buff ship (76 m, so island and ship share
  the frame), Olympia and Baltimore grey (twin turrets), Raleigh grey (1 funnel), Irene / Prinzess Wilhelm white (2 funnels,
  shielded guns, double tops), Kaiserin Augusta white (3 funnels, 123 m), Kaiser white ironclad (central battery). Ensigns are
  plain shapes (German: white, black cross, black-white-red canton, no eagle).
- **CS1**: camera 9.5 m up (a collier's deck), not the plan's 1.5 m: from 1.5 m the pier, lighter and chain collapsed into
  one strip on the waterline. 35 mm, truck right 1.2 m; soft foreground = the collier's bulwark and coal heap at lower left
  (f/0.9 so it goes soft while the station stays sharp). The island is compressed toward the ship (both in one frame).
  Sky upper third clear for STEPPING STONES. Sampan, gulls, funnel smoke, far steamer and junk, far islands.
- **CS2**: 50 mm from low in the lighter up the stages; crane up 0.8 m following the chain to the port; the hull in front of
  the lens is a separate plated patch (strakes, rivets, seams, streaks, portholes, rail) with a real hole for the coal port
  (the ship steps back 0.9 m in this shot only, so the sailor can stand in the bunker behind the hole). **The sailor is
  c_seaman pa1** (arms forward), shown only above the sill (his belt/leggings/rifle-era kit is hidden). He holds a 3D
  basket that tips on "1898" (`BT['tip']`, 5.67 s) - a black spill into the port, lumps down the hull, a dust puff; cut 0.55 s later.
  Foreground: a soft basket swung past the bottom of the lens 0.55-1.85 s.
- **SH1**: 35 mm from 1.1 m (not 0.8: at 0.8 the stoker's head was cut), behind the stoker (stoker98 pb1 dig -> pb2 -> pb3
  throw on "coal", 2.08 s); 26 coal lumps fly into the middle door; the push (accelerating) passes his right shoulder (soft)
  into the door, the poster flames flatten and the camera lands square on the ember sheet. Opening: coal tumbling from the
  bunker door (the spill carried over the cut). Cards dimmed (emission 0.07) so he sits in the dark room.
- **MB1**: on Olympia's starboard foredeck, 2.9 m over the deck (so the trained twin 8-inch barrels lie under the far ships),
  50 mm, f/5.6, drift left 1 m; rail and bollards along the bottom, barrels from the right; Irene, Kaiserin Augusta, Kaiser
  (left edge), Prinzess Wilhelm far, grey Baltimore at the right edge; Cavite shore, hills, cumulus, a squall SE.
- **MB2**: 100 mm, f/5.6, from a second grey ship's deck 590 m from Kaiserin Augusta; rack 2 m -> ship on "watching" (4.4-5.6 s);
  German launch crosses R-L at 78 m with smoke and wake; binocular glint twice after the rack; tiny white sailors at her rails.
  **No telescope sailor** (c_seaman has no fitting pose; "sailors far off only"): the soft foreground is the rail and a
  ventilator cowl at lower right.

## SH1 GLOW frame (the dissolve to the map): **frame 103** (4.28 s into the sh1 clip; animatic: SH1 part ends at local 127)
Full-frame warm glow on dark paper with ember points; the camera is square on the ember sheet from 4.28 s and holds (1 s +
handle). **The bright "first ember" sits at frame x 0.80, y 0.42 from the top** (the U.S. west coast on the map should be laid
out to land there). The map agent can also use `ep3/blender/assets/ch45_ember_field.png` directly as the dissolve plate (the
frame shows its central 1/1.6: image point (0.6875, 0.45) = frame point (0.80, 0.42)).

## Rounds (stills, 50 %)
1. CS1 from 1.5 m: everything a strip on the waterline -> 9.5 m, island moved in, pier brought toward the camera, foreground
   collier. CS2: a solid frame plate covered the port (now skipped in cs2), the sailor sat too low (raised 0.4 m), dark smear
   slab read as a door (removed), coal-dust streaks lightened; the foreground basket was a near-lens blocker (smaller, lower).
2. SH1: a black backdrop sat inside the fire chamber (moved behind it); the room was unlit (spill lights, fill); the ember
   sheet's edges showed (sheet 1.6x the frame, image re-laid out). MB1: camera inside the deckhouse (moved to the foredeck),
   own rigging crossed the lens (hidden), turret retrained so the barrels enter from the right. MB2: hills a pale wall
   (lowered, bluer), telescope blob replaced by a cowl.

## Renders (Dec 1, 50 %, 24 fps, 24 samples; ~0.3-0.5 s a frame)
mp4s (ffprobe-checked) in `C:minhistory_renders\ep3\previews\ch45\`: ch45_cs1/cs2/sh1/mb1/mb2.mp4 (whole clips with
handles), `ch45_animatic.mp4` (705 f, 29.4 s: CS1, CS2 to the cut, SH1 to GLOW + 1 s, 2 s map slug, MB1, MB2), `ch45_contact.jpg`
(also in tests/ep3_preview/ch45/). Times incl. build: cs1 67 s, cs2 96, sh1 76, mb1 75, mb2 53 (6.1 min total). Frame folders
deleted after verification; `bash tests/ep3_preview/ch45/run_moves.sh` (CAMS="...") re-renders, then `python ep3/blender/animatic_ch45.py`.

## Still weak / next
- **porter98_w missing** (no sheets exist): the chain is all men. seaman98 not made: c_seaman pa1 in the coal port (only
  shoulders up), no telescope sailor in MB2, deck sailors in CS1 are far c_seaman cards.
- SH1: on the throw the v3 cross-fade between pb2 and pb3 ghosts the stoker for a few frames (with motion blur); the boiler
  face reads olive-brown more than slate blue; the open doors' leaves are lit pale.
- CS2: the chain "passes" by cell swaps, not by baskets moving hand to hand; the sailor's 3D basket appears in his hands
  (not handed over). The hero spill is short (the cut comes 0.55 s after the tip).
- CS1: from 9.5 m (deviation from the plan's 1.5 m); porters are ~15 px at 50 %; the hull is still a broad white plane.
- MB1: ships small at 50 mm (honest wide); the grey Baltimore at the right edge is faint; rail and barrels sharp, not soft.
- MB2: the cowl foreground is only a corner wedge; German sailor flecks too small to read; no bugle (no sound anywhere).

## Round 2: real basket handoffs (CS2, Dec 3)
Ellis: "whole basket handoff work right now". Modelled on the ch67 B2 leaflet pass (drawn hand px in set.json, the
receiver solved onto the giver's grip, the holder switching only inside a grip window).
- **Sprites:** round 8, `c_porter98_m` ph1 RECEIVE / ph2 CARRY / ph3 PASS UP (empty hands round a rim, ~80), cut by
  `ep3/tools/porter_hands_r8.py`; set.json `hand`, `rim`, `foot_x` (see `ep3/tools/NOTES_sprites.md` Round 8).
- **Code:** `ch45.py` `CHAIN2` (cs2 only; `CHAIN1=1` brings back the round 1 cell-swap chain): `chain2_layout` (before
  the stages are built) and `chain2_build` (after the camera is keyed). The chain men are cards built in ch45.py (the
  hook's card material + an object-alpha crossfade, so look v2 treats them as cards), not kit people.
- **The chain:** five men: a loader in the lighter (pc1 > pc2 > pc3 with the drawn basket, below the frame), one man on
  the lighter floor and one on each of the three stages, then the sailor. Each man: RECEIVE (ph1 mirrored, facing down
  the chain) > grip window 0.3 s > CARRY mirrored > turn (CARRY facing up, 2-frame crossfade) > PASS UP ph3 (the next
  man's grip window) > release, back to RECEIVE. A basket enters every 1.8 s and climbs one man every 0.8 s, so 2-3
  3D baskets are in hands at once. Anticipation dips (2.2 cm, 3 frames) before every lift, a 1 cm settle on release.
- **Placement:** feet solved from the port back down (from the shot's mid camera): x so the giver's PASS rim and the
  receiver's RECEIVE rim are on one line of sight, z so they match vertically. So the stages now hang at z 1.19 / 2.05
  / 2.96 (were 1.55 / 2.4 / 3.25), each under its man, a little deeper (planks out to the man's feet + 0.3 m); the man in
  the lighter lands at z 0.33 (its floor is 0.3). The chain cards turn 20 deg from the lens toward the hull's line
  (`CH_PHI`): from the low camera the chain climbs away from the lens and without it each grip misfit ~0.18 m vertically.
- **Handoffs:** per frame, the receiver's card leans so his drawn rim lands on the giver's on the real camera's line of
  sight (eased in over 6 frames, out over 9; max lean 8.5 cm). The basket (`basket()`, r 0.19, h 0.2 = the drawn
  baskets' size) always sits on the camera ray through the holder's drawn rim, just behind the card planes, so the drawn
  hands are in front of it on the rim; at a cell change it moves with the drawing (half way on the first crossfade
  frame). The loader lets go halfway through his window (pc3 > ph1) and the 3D basket takes the drawn one's place.
- **Port:** the top man hands in with ph1 facing up the chain (his low reach is the port's height); the sailor's grip is
  the pivot start of the old tip, so the hero basket arrives from the porter's hands (window 4.4-4.7 s), the sailor holds
  it, and the tip on "1898" (5.67 s), the spill and the cut 0.55 s later play as before. The earlier baskets go into the
  port and down behind the plating. The next basket stays at the top man's chest to the end.
- Queue: loader ld0 moved into the lower left (2.05, HY-0.85, on the lighter floor, pa2 basket overhead): the chain now
  climbs from frame centre and the left half was empty hull. Camera, shot length (173 f) and timings unchanged.

```
bash tests/ep3_preview/ch45/run_cs2.sh             # (TAG=r3) whole clip (look v2, cards, 24 samples, 50 %) + mp4 + ffprobe
bash tests/ep3_preview/ch45/frames.sh cs2 48,90,110  # chosen frames into tests/ep3_preview/ch45/proof/cs2/
LOOK_V2=all CARDS=1 CAM=cs2 MODE=move SAMPLES=24 blender -b --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py --python ep3/blender/ch45.py -- <out> 50 move
```
- Render: `C:\15minhistory_renders\ep3\previews\ch45\ch45_cs2_r2.mp4` (173 f, 960x540, 24 fps, ffprobe-checked; 124 s incl.
  build), `ch45_cs2_r2_contact.jpg` (also `tests/ep3_preview/ch45/`), `ch45_cs2_r2_phone.mp4` (720 wide, f24-149 = handle
  trimmed to the cut, 126 f). Round 1 `ch45_cs2.mp4` kept. Frames deleted. **Look v2 on** (round 1 was rendered without it).
- Still weak: the turn and the release are mirror crossfades (no in-between drawing); at 24 samples the hashed
  half-alpha crossfade frames are grainy (ch67 B2 used 48); the 3D basket pops 0.2-0.4 m with the drawing at each cell
  change (it stays in the hands); the fingertips stay a little light from the key; the top man's handoff into the port
  drops from chest to the low reach in one cell change; ld0 holds his basket overhead the whole shot; CS1 still uses the
  old stage heights and spacing (not re-rendered).

## Round 3: cleanup (Dec 3, Ellis on r2: "top guy's body going through the wood deck"; clean up as much as possible)
- **Clipping:** two causes. (a) The r2 stages ran 0.75 m behind each man, so stage k+1 hung over the man below and
  through his body; (b) from the low lens a man standing 0.3 m back from the deck's front edge had his feet and shins
  behind it ("sinking"). Now each stage is only under its own man (feet -0.4 / +0.42 m), its front edge 5 cm in front of
  his feet (the men stand at HY-0.36 / -0.44 / -0.52; stages re-solved to z 1.15 / 2.05 / 3.02), no inter-stage ladders,
  the ropes at the stage ends. Dips are now a squash about the feet (never a drop), and every lean / ease is a tilt in
  the card's plane about the feet + squash / stretch + a <=7 cm slide, lifted so the lower sole stays on the plank.
  **Automatic check every build:** every opaque 8 px sample of every chain man in every frame against the stage boxes,
  the lighter's side and the hull, and every basket against the stages: none (the loader below the frame not checked).
- **Ghosting:** all chain swaps are hard cuts on the twos (no crossfade); 48 samples.
- **Basket hops:** through every pose change the basket rides an eased path (2 frames before + 2-4 after; the drop 6 + 3)
  and the drawing on screen tilts / squashes / slides (clamped) to meet it. Window rims land exactly (misfit 0.000 m).
- **Turn:** CARRY facing down the chain > **pb2** (3/4, the basket drawn at the chest, 3D basket hidden) > PASS UP. pb2's
  drawn rim (210, 125) sits where ph2's would, so the 3D basket comes back where the drawn one was. A Flow turn pose
  (CARRY at ~3/4 back) would still read better than the cut from profile-left to 3/4-right.
- **Top man's drop:** pb2 > bends (tilt + squash eased over 6 frames toward the sailor's grip) > ph1 reaching into the port.
- **Fingertips:** ph cells re-cut with a 1 px choke at the cut size, edge colours from the nearest inner pixel, despill and
  the hue fix again (`porter_hands_r8.py` `choke`); old cells untouched.
- **ld0:** waits (pa2, breathing), lowers the basket (pb3 2.3 s, pb2 3.3 s) and sets it down (pb1 4.9 s).
- Timing: a basket climbs one man every 0.9 s now (was 0.8; the hero still reaches the sailor at 4.4 s, the tip 5.67 s);
  it enters the frame from the loader at 0.9 s.
- **CS1** re-rendered on the same stages (`CH_SET`: cs1 solves the layout too; its far chain stands on them):
  `bash tests/ep3_preview/ch45/run_cs1_r2.sh` -> `ch45_cs1_r2.mp4` (156 f, 24 samples, look v2).
- Renders: `ch45_cs2_r3.mp4` (173 f, 48 samples), `ch45_cs2_r3_contact.jpg`, `ch45_cs2_r3_phone.mp4`, `ch45_cs1_r2.mp4`.
