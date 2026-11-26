# Ep 1: every 3D shot redesigned for cards and continuous-camera transitions

The look is fixed (LOOK_BIBLE §8): soft-lit faceted low-poly sets with texture, haze and AO, and flat travel-poster
people standing in them as camera-facing cards. This file redesigns **every 3D camera angle, move and join** in Ep 1
around those cards (CARD_CAMERA_RULES.md, cited below as R1–R15) and a Magnates-style transition toolkit. Nothing from
the old cameras is kept by default. Each shot below is marked **NEW** (redesigned) or **KEPT+** (kept and refined), with what
changed and why.

Inputs: EP1_REDO_PLAN.md (cast, QA, hook limits), `render/cards_hook.py`, `stage_queens_room.py` (the model scene),
`render/shots.json`, the old renders (frame strips in the scratchpad), `SCENE_PLAN.md` (the Nov 23 transition map),
`SCRIPT.md` draft 4, `EDL.json` (shot timings). `edit/RECUT_PLAN.md` and `edit/EDL.recut.json` did not exist when this file
was written. §5 lists where the two plans have to be reconciled.

---

> **Nov 25 revision (card-first).** Every shot below must also pass `CARD_CAMERA_RULES.md` rules 16–22: each walking
> figure's path runs straight across frame (profile walk `ea`) or straight down the lens (back walk `fa` away, front
> walk toward); columns are seen from behind; every gesture has a `point_at` target beside the presenter; facings snap.
> Done so far: the pitch room J05/J06 (side-on crossings, gestures toward the board), the docks push (now a lateral truck
> across the wharf with the carriers in profile), the landing march (backs to camera).

## 0. Camera language (the whole episode, one system)

Every scene uses these defaults, so the episode feels like one camera crew. Depart from them only where a shot says why.

| Setting | Default | Range / note |
|---|---|---|
| **Camera height, card shots** | 1.50 m standing eye (just under the cards' 1.58–1.70 m eye line, so figures feel present) | 1.2–1.7 m (R1). Seated sets (pitch room "investor's chair", church pew): 1.20 m |
| **Height, set-only shots** | free | High (> 3 m) only when every figure is under 1/8 of frame height (R1). Low (0.4–0.8 m) for water, furrows, desk tops |
| **Tilt** | within ±8° | ±15° maximum while a featured card is in frame (R1). `stage_camera()` warns past 15°; treat the warning as an error |
| **Lenses** | **50 mm** is the card shot | 28 mm establishing (figures ≤ 1/8 frame); 35 mm stage wides (figures ≤ 1/4 frame); 50 mm medium; 65 mm singles and over-the-shoulder; 85 mm only for one close detail per scene. 24 mm only in portal flights, where the faster parallax sells the crossing (R5) |
| **Aperture** | f/4 card shots, f/2.8 singles, f/8 wides | Focus on the card's face plane, set falls soft (R6). Focus pulls take ≥ 18 frames, smoothstep |
| **DRIFT speed** (the resting state) | push 0.12 m/s, or lateral 0.10 m/s | 0.08–0.20 m/s. On screen, about 1.5–3 % frame growth per second |
| **PUSH speed** (purposeful) | 0.35 m/s | 0.3–0.5 m/s |
| **Portal approach** | accelerates to 1.5–3 m/s at contact | the only fast camera moves apart from whips |
| **Crane** | 0.6 m/s | 0.4–1.0 m/s, set shots only, or with figures shrinking (R1) |
| **Whip** | 60–90° of yaw in 8–10 frames | peak 400–600°/s; used only for time jumps (see WHIP) |
| **Easing** | Moves start eased (smoothstep, or cubic ease-in) and are **cut while still moving**. Only joke frames lock off | Velocity continuity: a join's outgoing screen velocity (scale rate or pan rate) matches the incoming one within ±20 % |
| **Card timing** | cards step at 12 fps (on twos/threes); the camera is smooth at 30 fps | R9. Facing changes only on a cut or a 3-frame snap (R4) |
| **Card bearing** | at shot start and end, each featured card's camera bearing sits within ±22° of a drawn turnaround cell (0/45/90/135/180°) | at most 30° of bearing change within one shot (R3). A card leaving the frame edge on a push must leave before it passes 30° |
| **Layers** | every card shot has a foreground occluder 0.5–2 m from the lens (chair back, post, crate, pew), soft | R10. This is the parallax layer that makes a 2.5D drift read as depth |
| **Light** | key from the camera's side of the card, sun upper left in frame | R13, R14. Flip the sprite only where noted |
| **Shot length** | 3–8 s | Held joke frames: 1–2 s (HUMOR.md) |
| **Screen direction** | Ch 6, the American force moves **left → right** (Boston → cutters → street → Government Building). The Queen and Hawaiian figures face camera or screen-left. In the pitch room, the pitch comes **toward the lens** (the camera is the investor) | Keeps the whips, wipes and match cuts honest |

Implementation: put the table in one module, `ep1/blender/camlang.py` (new), exec'd by every scene after `look.py`. It holds
`ease(u, kind)` (smoothstep, ease-in cubic, ease-out cubic, expo-in for portals), `drift(cam, start, dir, speed)`,
`portal_path(cam, board, n_frames)`, `whip(cam, yaw_deg, n=9)`, a `check_cards(cam, cards)` that prints each card's bearing
and flags R1/R3/R5 breaks per frame (extending `stage_camera()`), and `velocity(cam, f)` so a join can be matched across scenes.

---

## 1. Transition toolkit

**Research summary.** No first-party breakdown of Magnates Media's process exists online. What is out there is
third-party After Effects tutorials and digests imitating it, plus Johnny Harris's own "How I Make My Maps". They agree
on a small grammar:
- **2.5D layers at different depths, shot by one camera** parented to a null, with eased keyframes and motion blur
  on. The "3D camera edit" is just this camera moving through layers.
- **Nested-camera transitions.** A finished scene becomes one flat layer inside the next scene, and a second camera
  moves through it. This is the push-into-a-picture or screen portal.
- **Matte wipes,** where something passing in front of the lens carries the cut.
- **Subjects cut out of flat images and stood in depth.** This is exactly our cards in sets.
- **Maps** (Harris and RealLifeLore use GEOlayers in After Effects): the camera keyframed across the map and smoothed in
  the graph editor. The map tilts and extrudes, then hands off to "ground level".
- **Whip pans** hide the cut inside the motion blur. Both halves must match in direction, speed and brightness; cut
  where the blur peaks, or soften with a few frames of dissolve.
- Restraint: glow and grade stay subtle, and the effects serve the story.

Kraut's long video essays use the same 2.5D layering, with slow drifts over archival layers and map pushes. No
specific breakdown was found, so treat that as observed style, not documented method. Sources are at the end of this
section.

The grammar maps directly onto this project. The six moves already named in SCENE_PLAN (THROUGH, PULL, MATCH, RISE,
CARRY, WIPE) are kept as the family. WHIP and DRIFT are added, and HARD CUT is defined. Every join in §3 is one of these
nine.

### DRIFT (the resting state, not a join)
- **What:** a slow push or lateral truck that never stops inside a shot. The 2.5D parallax comes from the foreground
  occluder, the card and the set at three depths, plus the haze.
- **Rules:** use the DRIFT speeds in §0. Ease in over 12 frames. Do not ease out: the shot is cut while still moving, and
  the next shot starts at a matching speed. A lateral truck past a card moves ≤ 0.5 × its distance (atan 0.5 = 27°, within
  R3).
- **Build:** per-frame camera positions in Python, as `stage_queens_room.py`'s motion test already does. Haze via
  `haze()`; foreground pieces placed deliberately, at least one per card shot.
- **Respects:** R2 (along or toward, never around), R3, R6, R10.

### THROUGH: the portal push (a picture, board, window or door becomes the next scene)
- **What:** the camera pushes into an opening (the easel board, a window, a door panel, a framed print on the desk) and
  comes out in the next scene. It is the signature move: the pitch-room easel uses it five times.
- **Motivation:** the narration names the thing inside the picture ("The Businessman."), or the camera's attention is
  already on it.
- **Duration:** 18–30 frames from "picture clearly framed" to "picture fills the frame". The inside scene then continues
  the push for another 8–15 frames, easing out into its own DRIFT.
- **Easing:** expo or cubic ease-in on the approach, so the camera accelerates into the board. Peak speed at contact.
  Ease-out on the far side. Screen-scale velocity is continuous across the cut.
- **Build (Blender 4.1 legacy EEVEE):**
  - The board face is an emission plane showing the inside scene's frame 0, ungraded (already how `pitchroom.py`
    handles handoffs). Upgrade it to a **live board**: an image-sequence texture (`image.source='SEQUENCE'`,
    `image_user.frame_duration/offset`, `use_auto_refresh=True`) of the inside scene's first ~1 s. The world in the
    picture is already moving as we approach, and keeps moving when we pull out.
  - Render the inside scene first. Its camera path starts with the board's screen rectangle exactly filling the frame.
  - Cut on the frame where the board's edges pass 102 % of the frame. Optionally lay a 3-frame `xfade=fade` over the cut
    to hide any grade step.
  - A window or door crossing uses the same rule, with glass or panel filling the frame for 2–4 frames. A light bloom
    (compositor glare plus +0.5 EV for 3 frames) covers a night/day change.
- **ffmpeg:** two clips concatenated on the cut frame; `xfade=transition=fade:duration=0.1` only if the grade differs.
- **Respects:** R2 (push toward the stage). Cards beside the board leave the frame before passing 30° of bearing (R3).
  The presenting card is never passed close: the push goes past his shoulder, and he leaves the frame edge on the side
  he stands.

### PULL: the reverse portal ("it was a picture all along")
- **What:** the scene shrinks into a picture inside another scene: the board in the room, a print on the desk, the wall
  map. The inside scene keeps moving in the picture (live board).
- **Duration:** 20–36 frames to reveal the frame of the picture, then DRIFT.
- **Easing:** the outer camera starts at the inner camera's speed (fast) and eases out (cubic) into a slow drift.
- **Build:** the outer scene's frame 0 is framed so the board fills the frame exactly, showing the inside scene's
  last frame; the image sequence plays on. For 3D → 2D desk prints, Blender renders the set's last frame as a PNG for
  the desk builder (as `board_docks_out.png` is today).
- **Respects:** R2. The receiving room's cards are already placed and facing the lens when the pull reveals them; nobody
  turns.

### MATCH: shape, colour or motion match cut
- **What:** a shape, colour or movement in one shot lines up with the same thing in the next, and the scene changes
  under it. Examples: flag stripes → parchment lines, the window frame inside → the same window outside, the pin
  tablet's orange → the quote card's ground, the gate horizon → the field horizon.
- **Rules:** the matched shape sits within 2 % of the same screen position and size on both sides. Any motion continues
  in the same direction at the same speed. Cut on the frame where the match is cleanest. A 4–8 frame dissolve is
  allowed only when the textures differ (3D → vector).
- **Build:** the 2D side gives the target rectangle in pixels. The Blender shot solves its camera so the 3D shape lands
  there on the handoff frame (as `sugar.py` does for y = 648). Print the handoff frame number into `shot_times.json`.
- **ffmpeg:** a plain concat on the frame, or `xfade=fade:duration=0.2`.
- **Respects:** R4. A cut is where a card's facing is allowed to change, so a reverse-angle MATCH (front ↔ back of the
  Queen at the window) is the card-safe way to "turn around".

### RISE: the map tilt-up, and its reverse
- **What:** the flat vector map tilts back, the relief rises out of it, and the camera dives toward the place: the
  map becomes the world. The reverse sinks the relief flat. It also covers "rise into haze": a camera climbing into
  smoke or haze until the frame is flat bone `#EDE7DC`, with the next scene emerging from the same haze.
- **Duration:** 2.5–4 s. The extrusion steps at 12 fps (6–8 steps); the camera moves smoothly at 30 fps.
- **Easing:** the tilt eases in and out. The dive is ease-in, with an ease-out only at the end set.
- **Build:** `mapshots.py`'s existing terrain (stay with the continuous `terrain3d` look; `map3d.py`'s paper sheets are
  only a fallback). The extrusion is the displacement scale keyed in steps (constant interpolation). The camera goes
  from top-down (orthographic-looking, 85 mm far away) to 35° down at 35 mm. The handoff to a set is the set's horizon
  and heading matched (MATCH), with a 10–15 frame haze pass (fx.py heaps) laid over the cut.
- **Respects:** no cards in map shots. A set entered from a RISE starts high and wide, with figures under 1/8 of frame
  (R1).

### CARRY: one object crosses the join and changes language
- **What:** an object fills the frame in one medium and lands in the other: the sugar sack (3D wharf → vector tariff
  gate), the pineapple (3D wagon → drawn fruit cup).
- **Rules:** on the handoff frame the object is upright and centred, at the size the 2D side asks for. Its motion settles
  (ease-out) before the swap. The swap is a 6-frame dissolve object-to-object, with the backgrounds swapped under it.
- **Build:** render the object again on transparent film (`film_transparent`, the other objects as holdout) for an
  alpha matte, so the 2D builder can overlay the vector object on the 3D frame for the dissolve.
- **Respects:** no featured cards near the object. Background cards stay soft (R6).

### WIPE: a foreground object passes the lens
- **What:** something in the scene (a cutter's bow, a wall section, cane leaves) passes across the lens, filling the
  frame, and the next scene is behind it.
- **Duration:** 8–14 frames of frame-fill. The occluder's screen speed matches the new scene's first movement.
- **Build:** render the occluder alone on transparent film as the matte (the harbor wipe's `wipemask` mode is the
  template). The incoming scene starts as the occluder clears.
- **ffmpeg:** `[old][matte]alphamerge` then `overlay` over the incoming clip. Or, simpler: the incoming clip
  `overlay`'d under the occluder render with `alphaextract`/`maskedmerge`.
- **Respects:** R2. The truck is lateral and straight. Cards in the incoming shot are already in their walk cycle, side-on
  (R7).

### WHIP: the whip pan, used for time jumps only
- **What:** a fast yaw that smears into motion blur, cut at the peak blur, landing in a different time or place
  ("A few years later…"). Limit: two or three in the episode, so it keeps meaning "time passed".
- **Duration:** 8–10 frames in total: 4–5 accelerating out of shot A, 4–5 decelerating into shot B. Cut at the
  sharpest-blur frame. Same direction (left → right in ch 6) and the same peak angular speed on both sides. Brightness
  matched at the blur frames: pick sky-into-sky or haze-into-haze.
- **Build:** in EEVEE legacy, `scene.eevee.use_motion_blur = True`, `motion_blur_shutter = 1.0`, `motion_blur_steps =
  8`, only on the whip frames (set per frame range). **Risk:** the card hook re-faces cards on frame change, and it is
  untested whether it runs on motion-blur sub-steps. Test it. Fallbacks:
  - Render the 9 whip frames at 4 sub-frames each (`scene.frame_set(f, subframe=s)`) and average with
    `ffmpeg -vf tmix=frames=4,select='not(mod(n\,4))'`.
  - Or post-blur: ffmpeg `dblur=angle=0:radius=r`, with `r` ramped 0 → 60 → 0 via `sendcmd`.
- **Respects:** a whip is a hidden cut, so R4 holds. Only the landing frame has to satisfy R3/R5. Never whip while a
  close card is centred: the whip starts after the card has left centre frame.

### HARD CUT: jokes and emphasis only
- **Allowed:**
  - The script's **CUT:** gags: the pitchers appearing, the "Safety" rifles, "It wasn't."
  - THE LINE ×3 (Declaration cuts). Where possible, the frame before is composed as a graphic match: flag stripes →
    parchment lines.
  - The Senate "stack of paper".
  - The flag swap after the [pause].
  - The ch 9 tease.
  - The brand logo snaps.
- **Rules:** a hard cut lands on a locked or near-locked frame and holds 1–2 s (HUMOR.md). No sting.

**ffmpeg assembler.** `tools/assemble.py` only butts clips today. Add one optional field per shot, `"join": "cut" |
"fade:N" | "whip:N" | "matte:<clip>"`:
- `fade:N` → `xfade=fade` over N frames.
- `whip:N` → `dblur` ramp over N frames centred on the cut.
- `matte` → `alphamerge` + `overlay` of the occluder clip.

THROUGH, PULL, MATCH and RISE are mostly frame-exact plain cuts, made in Blender, so the assembler only has to respect the
handoff frame numbers each script prints.

**Sources (research):**
- [How to Create MagnatesMedia 3D Camera Edits (Glasp digest)](https://glasp.co/youtube/puspyujjkDU)
- [How to EDIT Documentary Style Videos, After Effects (Recapio)](https://recapio.com/digest/how-to-edit-documentary-style-videos-after-effects-tutorial-by-vane-motion)
- [Editing Like MagnatesMedia Part 2: track mattes (Recapio)](https://recapio.com/digest/editing-like-magnatesmedia-after-effects-part-2-by-mrcreative)
- [How did MagnatesMedia & FiNaius create videos? (blog, low authority)](https://theworldandaro.blogspot.com/2026/01/how-did-magnatesmedia-finaius-create.html)
- [Johnny Harris, How I Make My Maps (mirror)](https://rosetta.to/u/johnnyharris/how-i-make-my-maps)
- [How Johnny Harris makes maps (aescripts)](https://aescripts.com/learn/how-johnny-harris-makes-maps)
- [No Film School, How to do a whip pan](https://nofilmschool.com/how-to-do-a-whip-pan)
- [Map zoom to sky transition (Fstoppers)](https://fstoppers.com/post-production/map-zoom-sky-effect-transition-or-how-make-drone-footage-without-one-183636)

---

## 2. Scene by scene

Lengths are from today's `EDL.json` and will move with the recut. Lens is in mm. "Bearing" means the camera's bearing
relative to the card's facing (0 = front).

**Sprite budget** (EP1_REDO_PLAN tiers):
- **Hero:** turnaround (8 bearings from 5 cells plus flips), two walk sets (3/4 and side), and about 12 poses.
- **Featured:** turnaround, two walks, 3 poses.
- **Crowd:** front, 3/4 and side, plus one 3-frame walk. No back view and no work cycles.
- **Hook limits:** rowing and work cycles show as standing cards. Props are drawn into the sprite, never held.

### 2.1 Cold open (ch 1–2, ch 8 later light and flag swap, ch 9 window): `coldopen.py` plus the Queen's room

**Purpose.** "The Queen of Hawaiʻi is a prisoner in her own palace." Quiet, close and intimate. Then the scale of the
palace and the men around it. It is the episode's bookend (ch 9 returns to the exact first frame).

**Environment redo.**
- **Replace coldopen's own room with `stage_queens_room.py`'s set** (the finished, QA-clean room; Front A for the
  window, Front B for her writing table). The old coldopen room becomes the dressing source only.
- Add a short **upstairs hall** stage with a cutaway wall between the room and the hall, one wall section deep, built as
  a stage piece so a lateral truck can pass through it: three doors, a runner, two portraits, a koa bench as the
  foreground piece.
- Palace exterior stays. Fix the QA candidates: the 14 floating lamp-post caps `lpc`, `cpole`, and the flag halyard.
- Add a foreground layer for the crane: palm fronds and the veranda balustrade.
- The `QUEEN_GLB` hook is obsolete; remove it.
- Night patrol and sentries are small cards on straight paths (R8).

**Cast and blocking.**
- **Queen** (queen3, done):
  - `sill` (pa1) at the window: back view (Front A) and front view (from outside).
  - `writing` (pa2) at her table (Front B).
  - `ta1` front at the window seen from outside.
- **Palace guard** (featured): `order arms` P1 at the hall door, facing the lens down the hall.
- **Patrol and sentries** (featured guard sheet plus the placeholder patrol): side walk cells along the straight gravel
  paths, under 1/8 of frame in the crane.

**Shot list.**

| Shot | Status | Cue | Len | Lens / height | Camera | Card check | What changed, and why |
|---|---|---|---|---|---|---|---|
| **A** | KEPT+ | "The Queen of Hawaiʻi is a prisoner…" | ~6 s | 45 / 1.55 m | Front A (`stage_queens_room` cam A, (1.9, 9.6, 1.55) → (1.2, 6.4, 1.52)), DRIFT push 0.15 m/s past the low bed foot (foreground, soft). Ends with the camera still moving | Queen `sill`, bearing 180° ± 12° (back cell) the whole shot | New room. The lens and height come from the model scene. The push is straight toward her (R2), with the bed as the R10 layer. The old shot drifted at a slight arc; now a straight line |
| **B** | NEW | "There's an armed guard outside her door" | ~3.5 s | 50 / 1.50 m | **WIPE in:** from A's end, the camera trucks right at 0.35 m/s through the cutaway wall (the plaster section fills the frame for 10 frames) into the hall. The guard stands 5 m away at her door. The truck eases into a DRIFT push down the hall | Guard bearing 15° → 5° (front cell); Queen bearing change during the truck ≤ 18° (5 m away, 1.6 m truck) | Old B was a separate shot after a cut. Now the room and hall are one dollhouse move, which also shows *where* the guard is relative to her. Side truck = R2-legal |
| **C1** | NEW | "and from her window she can see the city" | ~3 s | 65 / 1.50 m | **THROUGH the door:** B pushes into her door's panel (dark koa fills 3 frames; the guard leaves frame left at bearing 26°) and comes out inside, over her shoulder at the window: her back card soft in the left third, the city sharp beyond. Focus pull from her to the city over 24 frames | Queen bearing 170° (back cell, slightly off-axis), constant | Old C1 was a cut back into the room. The locked door is the subject, so the camera goes through it. The 65 mm OTS keeps her flat back out of focus (R6) |
| **C2** | NEW | "The men who put her here aren't a foreign army…" to "In 1776" | ~8 s | 50 → 28 / 1.6 m → 30 m | **MATCH cut** on the window frame: C1 ends with the window square-on from inside; C2 opens with the same frame, same size, from the veranda outside, and she stands in it **facing us** (`ta1`). The camera pulls straight back through the veranda arch (balustrade wipes the bottom of frame), then cranes up and back to the palace wide. The patrol walks the paths; sentries stand | Queen front cell, bearing 0° (straight pull, no change); she drops below 1/8 of frame before the crane tilts past 15°. Patrol cards are side-on, small | Old C2 pulled back out of the window with her back to us. The reverse angle on a cut is the card-safe way to see her face (R4), and she looks out at "the city", which is us. The crane is legal because she shrinks (R1) |
| **C2→Decl** | KEPT+ | "In 1776" | 1.2 s | 50 → 85 | Join 1: the crane continues to the flag and pushes until the stripes fill the frame, horizontal. MATCH into the parchment lines | no cards | Unchanged idea. The stripes now flatten to match the Declaration's ruled-line spacing exactly (2 % rule) |
| **C3** (decl_out) | KEPT+ | "The men who locked this door called…" | ~4.5 s | 85 → 35 | Join 2 reverse: parchment lines → stripes, pull back down to the palace wide, slow DRIFT. Ends framed for join 3's PULL into the desk print | patrol small | The pull now ends on the print's exact framing, so join 3 starts without a jump |
| **LL** (later_light, ch 8) | NEW | "brought here, to this room." → "signed" | ~4 s | 45, then 65 / 1.55 m | Opens on **A's exact first frame** (callback, MATCH across time) in late gold light; the room is empty. On "Eight days later", cut to Front B: she sits writing (`writing`), 65 mm, DRIFT push over the 3D desk edge (foreground). Her card leaves frame right before the camera **pedestals** down to top-down on the 3D paper (the table is 3D here, so the paper is real) | Queen `writing`, bearing 0–10°; she exits frame before the tilt passes 15° | Old: one shot tilting down from the window. The tilt is now done after she leaves the frame (R1), and the paper is the 3D desk paper, not her drawn one (R11). This frame MATCHes the abdication scan (join 21) |
| **FS** (flag_swap, ch 8) | KEPT | "On July 7th, 1898…" | ~4.7 s | C3's wide | Locked: C3's frame, the Hawaiian flag down, the U.S. flag up, stepped 12 fps. No patrol | — | A deliberate locked frame (emphasis after the [pause]). Only change: no figures, quieter haze |
| **W1** (window_push, ch 9) | NEW | "Except the asking." −2 s | ~2.1 s | 28 → 50 | Exact reverse of C2: from the palace print on the desk (THROUGH a picture) into the 3D palace, crane down, push through the veranda arch to her window, where she stands facing us (`ta1`) | as C2, mirrored | Old W1 started on the 3D wide. It now enters from the ch 2/ch 9 desk print, so it rhymes with join 3 |
| **W2** (window_room, ch 9) | NEW | "Except the asking." held | ~6.9 s | 45 / 1.55 | MATCH cut on the window frame (outside → inside), landing on **A's first frame exactly**, then held still for the last 2 s | Queen back cell, as A | The bookend is a frame-for-frame match. Old W2 was a cross-dissolve |

**Transitions.**
- In: the episode opens on A (fade from black over 12 frames).
- Out: join 1 MATCH to the Declaration.
- Ch 2: join 2 MATCH back in, join 3 PULL out to the desk.
- Ch 8: in by callback MATCH, out by MATCH (join 21). The flag swap comes in on a HARD CUT and leaves by PULL into the
  desk print (rhymes with join 3).
- Ch 9: in by THROUGH a print, out by HARD CUT to the tease.

### 2.2 Pitch room (ch 4 hub): `pitchroom.py`

**Purpose.** The format of the episode: four pitchers selling an empire to "one investor, the United States". The
room has to feel like a meeting being pitched **at the viewer**. The easel is the portal into every pitcher's world.

**Core redesign: the camera is the investor.**
- The old room was shot from the side, panning across the four men (the card-unfriendly case R7/R3 warns about).
- New Front A: the camera sits in the **empty investor's chair at the head of the table**, at seated eye height (1.20 m).
  The long table runs away to the easel and the wall map behind it. Pitchers present toward the lens, so their front
  and three-quarter cells are the natural angles.
- Front B (the reverse, from the easel looking back at the empty chair) is used once, for the "one investor" beat.

**Environment redo.**
- Fix the lampshade inner/outer overlap.
- Simplify the panelling and add pieces to stand in front of (R10):
  - the investor's chair back and the table edge, soft in the near foreground;
  - two chairs pulled out along the table;
  - a hat stand, a globe;
  - a side table with the decanter.
- Re-hang the wall map so the board, the easel and the wall map line up on the camera's axis. This makes the board →
  wall map pedestal move a straight vertical.
- The sun from the windows comes from frame left (R14).
- The board gets the live image-sequence texture.
- The j08 board shows **"THE EMPIRES · 1890"** (`ep1/build/pitchroom/board_empires*.png`, the per-empire variants for
  the inking beats).

**Cast and blocking** (hero sheets; until they arrive, the `c_*` concept stand-ins work in this scene and in `lecture.py`).
- Marks:
  - `easel_L` and `easel_R`, 1 m either side of the easel;
  - `wait_1` to `wait_4`, a row behind the table's far end, all facing the lens.
- **Format beat ("the crossing swap").** The next pitcher walks a straight side-on lane across the front of the board
  (side walk cell, R7–R8). As his card passes in front of the board, the board's content changes behind him: the card
  is the wipe. He stops on `easel_R`, snaps to front in 3 frames (R4), and gestures (P1).
- **Businessman:** presenting with an open hand; both hands opened outward ("Anywhere"); nodding.
- **Captain:** stepping forward; saluting ("The Admiral"); pointing at the map (j08).
- **Minister:** preaching with the right hand raised; holding the Bible open.
- **Lecturer:** pointing low, pointing high (the easel), turned to the board.
- **Nobody walks diagonally, sits or turns slowly.** The four stand in the `wait` row when they are not pitching.

**Shot list.**

| Shot | Status | Cue | Len | Lens / height | Camera | Card check | What changed, and why |
|---|---|---|---|---|---|---|---|
| **J04a** | KEPT+ | "So where next?" (ch 3 end, after the snap) → "a lot of powerful Americans" | ~4 s | 50 → 35 / 1.2 m | Opens on H4 (the wall map filling the frame, square-on); PULL straight back, easing out, over the easel top into the empty room | no cards | Same idea. The pull is now straight on the table axis to the investor's chair, instead of rising over the easel at an angle |
| **J04b** | NEW | "…in books, speeches and newspapers…" | ~10 s | 35 / 1.2 m | DRIFT: lateral truck 0.10 m/s along the table's left side, chair backs passing as foreground (a parallax layer), the light pooling on the table | empty room | The old 18 s single drift was too long without a beat. It is now a lateral parallax pass that ends sliding into the investor's chair position |
| **J04c** | KEPT+ | "nobody ever put them all in one room" | ~3 s | 35 / 1.2 m | Settles into the **locked investor wide** on "nobody" (ease-out to zero, the only lock) | empty | The locked frame is the joke's setup |
| **P1** (pitch) | KEPT+ | "So let's do it for them" | ~2.5 s | 35 / 1.2 m | **HARD CUT**, the same locked frame: the four stand in the `wait` row facing us. On "four pitchers", each snaps to a nod in turn, 6 frames apart (the businessman's nod cell; the others use a 3-frame pose snap) | all four front cells, bearing ±8° | Kept as the gag. Now they face the lens, not each other: front cells, no turns |
| **P2** | NEW | "one investor, the United States" | ~2 s | 50 / 1.5 m | Front B: a reverse from beside the easel down the table to the **empty investor's chair**, slow push | the pitchers' backs are out of frame (one soft shoulder in the foreground uses the back cell) | New beat. It says "the investor is you" without a word. Optional if the recut is tight |
| **P3** | KEPT+ | "What they were pitching has a name" → "A strong" | ~5 s | 50 → 24 | Back to Front A. PUSH along the table axis toward the board (the IMPERIALISM card on the live board); the `wait` row parts 2 left and 2 right and leaves the frame edges before 30°; THROUGH into the 2D card | edge cards bearing 8° → 27° at exit | The old push came from the side. On-axis is R2-legal, and the cards leave frame before they would need a new cell |
| **J05** | NEW | "The Businessman." → "farms and factories" | ~6.5 s | 50, then 65 → 24 | PULL from the 2D question card (it is the board) into the room. The businessman crosses in front of the board (crossing swap: the board becomes the live docks behind him), stops on `easel_R`, snaps front, and presents (open hand) on "Businessman". Then a 65 mm single PUSH past his left shoulder into the board → THROUGH to the docks | businessman side walk (bearing 90°), then front (0°) after a snap; he leaves frame right at 24° | Old: he stepped diagonally to the easel (needs 3/4 cells held long, R7). Now: a straight side-on cross plus a snap. The board swap is hidden behind his card |
| **J06** | KEPT+ | "new customers overseas" → "Technically" | ~5.2 s | 24 → 50 | PULL out of the live docks (the docks keep moving in the board) back to the 50 mm two-shot. The businessman on `easel_R` opens both hands on "Anywhere". On "The Admiral", the captain crosses (side walk) left → right; the businessman exits on the same lane. The captain stops, snaps front, salutes | businessman 0°; captain 90° walking, then 0° | Old: the docks froze into the board. Now the world stays alive in the picture. The captain's entrance uses the same crossing beat, so the format repeats |
| **J06→A** | NEW | "In 1890 he wrote a book…" | ~1 s | 50 → 24 | Push past the captain into the board, which shows the first frame of the 2D Admiral run → THROUGH (3D → 2D) | captain leaves frame left at 25° | New join. The Admiral's world is the 2D desk, entered the same way as the docks |
| **J08** | NEW | "Americans didn't want to be left out" → "Now look at the Pacific" | ~2.5 s | 50 → 35, then 50 | PULL from the 2D **THE EMPIRES · 1890** map (the board) to reveal the captain on `easel_L` pointing at it (P1 pointing). Then a straight **pedestal up** (no orbit) from the board to the wall map above and behind it: both are Pacific-centred in the same palette, so map lines up on map (MATCH within one move). Push square-on into the wall map's Pacific to H8 | captain bearing 10° → leaves frame bottom as the camera rises (R1 tilt stays at 0: a pedestal, not a tilt) | Old: the camera rose over the easel at an angle. A pure pedestal keeps R1 (no tilt) and makes map-to-map one graphic move. The board is the new vector map, not the 1886 scan |
| **J09** | NEW | "The Preacher." → "Strong was a" | ~2.6 s | 50 → 24 | From the oahu8 relief, **reverse RISE**: the relief sinks stepped (4 steps) into the flat wall map. Pedestal down to the board; the minister is already on `easel_R` with the hand raised (the crossing happened off-screen, so no walk is needed in 2.6 s), and the board shows the live church. Push past him → THROUGH | minister front, 0°; leaves frame right at 25° | Old: a cut back to H8 (3D → flat jump). The sinking relief makes it one continuous move |
| **J10** | NEW | "The 'Scientist.'" → "A British" | ~1.6 s (wants 3) | 24 → 50 → 24 | PULL from the 2D Strong quote card (on the board); the lecturer crosses (crossing swap: the board becomes the live lecture hall behind him), snaps front pointing high, push → THROUGH | lecturer side → front | Same format, fourth time. Needs ~3 s; see §5 |
| **SAME** | NEW | "The Preacher and the Scientist were often the same man." | ~3.4 s | 50 / 1.5 m | PULL out of the lecture's blank-chart frame (after the joke hold) to a two-shot: minister on `easel_L`, lecturer on `easel_R`. Both side-walk inward along one lane and **overlap into one silhouette** in front of the board (two cards slide to the same mark, 1 cm apart in depth). Slow DRIFT push | both side cells (90° and 270°), then front | Old: they "stepped together", reading as two men. Overlapping the flat cards is a gag only cards can do, and it is still R7/R8-legal |
| **SAME→Q** | NEW | "Josiah Strong's own book" | 1 s | 50 → 24 | Push into the board, which shows the quote card → THROUGH | they leave frame at ~22° | Joins the chapter's last 2D quote cleanly |

**Transitions.**
- In: across the logo snap, a MATCH from ch 3's vector census sea to the identical wall-map sea (H4).
- Out: THROUGH into the 2D Strong quote, then the logo snap.
- Every pitcher round trip is PULL, then a crossing swap, then THROUGH.

### 2.3 Docks (ch 4, the Businessman): `docks.py`

**Purpose.** "More than Americans could buy." Abundance tipping into glut: goods piled higher than people.

**Environment redo.**
- Fix the floating stacks: 49 `sack`s with gaps in the piles, `crateD`, `hawse`. Gulls float on purpose.
- Lower the goods piles to 2–3× human height, so a card beside a pile reads the scale.
- Add a **derrick** swinging a sling of crates: the scene's 3D motion carrier, since cards can't carry while walking.
- Add bollards and a hand-truck parked as foreground pieces. Keep the grain elevator and chimneys for depth.

**Cast and blocking** (dock worker featured, clerk crowd).
- Walkers move **empty-handed** on straight lanes along the wharf (side walk), coming back for the next load.
- Loaded workers are **posed, standing**: sack on the shoulder, crate in both arms, leaning on the hand truck.
- The clerk stands with his ledger, front.
- This avoids the "carry walk", which the sprites don't have.

| Shot | Status | Cue | Len | Lens / height | Camera | Card check | What changed, and why |
|---|---|---|---|---|---|---|---|
| **D1** | NEW | "America's farms and factories…" | ~4 s | 32 / 1.6 m | Arrives by THROUGH from the board (D1 frame 0 = the board picture). Low on the wharf, looking down the lane between towering stacks to the freighter; DRIFT push 0.2 m/s; the derrick boom swings across the top of frame | workers ≤ 1/6 frame; side walkers bearing 90° | Old: high above the goods (cards would read flat from above, R1). Now eye level with the goods towering: excess is felt, not surveyed |
| **D2** | NEW | "If you make too much of something, prices fall" | ~4 s | 50 / 1.4 m | Lateral truck left → right at 0.12 m/s along the stacks: crates pass as a soft foreground every ~1 s (parallax), the posed loaded workers in the mid-ground, the clerk front-on at the end of the move looking at his ledger | posed workers bearing 80–100° (side cells), clerk 0–15° | Old PUSH tracked away low along the stacks. A lateral pass gives the Magnates parallax, and the cards stay side-on to the move (R7) |
| **D3** | NEW | "new customers overseas" | ~1.5 s, then the board | 50 | Continues D2's truck onto the freighter's bow and open water: "overseas". This frame becomes the live board for J06's PULL | small figures on deck | New: ends looking out to sea, so the pull back into the room lands on the idea |

**Transitions.**
- In: THROUGH from J05.
- Out: PULL to J06, with the docks still moving in the board.

### 2.4 Mission church (ch 4, the Preacher): `church_interior.py`

**Purpose.** "Owed them to the world": sunlit, devout and sincere. The episode never mocks this world (HUMOR.md), so
the camera is calm and reverent.

**Environment redo.**
- The interior is fine (the QA interpenetration is the hollowed exterior).
- Add hanging lamps and hymn boards on the walls.
- Add an open Bible on the pulpit (3D, for the MATCH out).
- Make the pew ends visible at the aisle as the foreground layer.

**Cast and blocking.**
- **Minister:** hero, preaching with the right hand raised, in the pulpit, front.
- **Congregation:** crowd (holokū woman, missionary woman, gentleman, worker, businessman), seated in pews.
- **The back-view problem:** the crowd tier has no back cell. Seated behind pew backs, only the head and hat show, so
  one **back-of-head cell** per crowd costume is enough. Either the church costumes' A1 image swaps the 3/4 cell for a
  back cell, or the hook's placeholder back silhouette is used at this size. This is open question 1.

| Shot | Status | Cue | Len | Lens / height | Camera | Card check | What changed, and why |
|---|---|---|---|---|---|---|---|
| **CH1** | KEPT+ | "Josiah Strong was a Protestant minister" | ~4 s | 40 / 1.2 m (pew-seated eye) | Arrives by THROUGH (frame 0 = the board picture). DRIFT push up the aisle at 0.15 m/s between the pew ends (foreground), the minister in the pulpit front and centre, sun through the left windows | minister 0° ± 5° (straight push on axis); congregation heads back cells | Old: a standing-height push, the congregation as 3D figures. Seated eye height keeps the heads in a band below the pulpit and hides their bodies behind pews (R10) |
| **CH2** | NEW, optional | "In Hawaiʻi, missionaries… since 1820" (if the recut gives it 3D time) | ~4 s | 65 / 1.5 m | Reverse: over the minister's shoulder (his back card soft, frame left) onto the congregation facing us; slow lateral drift right, so the pew rows give parallax | crowd front cells (no back views needed); minister back cell, soft | New. A reverse on a cut (R4) shows the Hawaiian congregation's faces, front cells only |
| **CH→Q** | NEW | "Our Country" (into the quote card) | 0.8 s | 50 → 85 | Push into the open Bible on the pulpit; its page fills the frame and MATCHes the quote card's paper ground | minister leaves frame top (bearing < 20°) | New exit. The old church cut to the quote cards |

**Transitions.**
- In: THROUGH from J09.
- Out: MATCH (page → quote card paper).

### 2.5 Lecture hall (ch 4, the "Scientist"): `lecture.py`

**Purpose.** The authority of a lecture, then the deflation: "It sounded like science. It wasn't."

**Environment redo.**
- Fix the floating `lect_book` and the bench `backs`.
- The chart is a 3D panel with the stem diagram as an emission texture that **draws itself** (a mask wipe up the stem),
  so the "climb" happens in the chart, not in the arm.
- A second chart texture is blank.

**Cast and blocking.**
- **Lecturer:** hero, pointing low / pointing high / turned to the board, at the chart, three-quarter to camera.
- Optional rows of placeholder students, seen from behind as heads (same back-cell issue as the church), or an empty
  hall, which is simpler and quieter.

| Shot | Status | Cue | Len | Lens / height | Camera | Card check | What changed, and why |
|---|---|---|---|---|---|---|---|
| **L1** | KEPT+ | "The 'Scientist.'" | ~1 s (+ board) | 28 / top bench, 1.2 m above it | Arrives by THROUGH. The hall from the top tier, DRIFT push down the aisle. The lecturer is small (< 1/8 frame) at the chart | small, so the R1 high angle is legal | Same angle. Now the push continues straight into the chart (below) |
| **L1→Q** | NEW | into the "survival of the fittest" quote card | 0.8 s | 28 → 50 | Push into the chart; its paper fills the frame → MATCH to the quote card ground | lecturer leaves frame | New exit (old was a cut) |
| **L2** | NEW | "It sounded like science." | ~1.6 s | 50 / 1.35 m (front bench eye) | PULL out of the 2D quote card: it was the chart. The lecturer on the chart's right, 3/4 (bearing 40°), points low, then snaps to pointing high as the red stem draws up the chart | lecturer 40° (3/4 cell), constant | Old: the pointer "climbed" via pose blends. Two drawings plus the chart's own animation do it inside the sprite budget |
| **L3** | KEPT | "It wasn't." | ~1 s hold | same | **HARD CUT**, same frame: the chart blank, the lecturer in `turned to the board` | same bearing | The joke is unchanged |

**Transitions.**
- In: THROUGH from J10.
- Out: after the L3 hold, PULL back into the pitch room (SAME).

### 2.6 3D maps (ch 4 Pacific, ch 5–6 dive, ch 6 Pearl, ch 9 quiet): `mapshots.py` (terrain3d look)

**Purpose.** Scale and position: "right in the middle of it sat one of the best harbors anywhere". Later, the quiet
weight of Pearl Harbor's future.

**Environment redo.**
- Keep `terrain3d`'s continuous relief (coral land, teal sea).
- The Pacific bake has to match `pitch_map.png` and the new empires board palette, so the wall-map → relief RISE is
  seamless.
- Pins are teal tablets; the Pearl pin is orange.
- `map3d.py` (layered paper) is retired unless the RISE needs a stepped look.

**Cast.** None.

| Shot | Status | Cue | Len | Lens | Camera | What changed, and why |
|---|---|---|---|---|---|---|
| **M-pacific** | KEPT+ | "Now look at the Pacific" | ~3.6 s | 50 → 35 | RISE from H8: the wall map's Pacific extrudes stepped (6 steps); the camera tilts from square-on to 40° down, then pushes toward Hawaiʻi | Tilt and push now ease as one curve; the extrusion is stepped at 12 fps to match the card animation rate |
| **M-oahu8** | KEPT+ | "…one of the best harbors" → "It belonged to a queen" | ~4.6 s | 35 → 50 | Through a haze pass, Oʻahu; push to Pearl Harbor, the lochs catching light; on "queen", a slow ease-out (the only lock-ish moment) | Ends framed so J09's reverse RISE can sink it flat |
| **M-dive** | KEPT+ | ch 5 end → ch 6 "Sugar coming into…" | ~5 s + | 85 → 28 | RISE from the flat island card (join 11), dive to Honolulu, a haze pass, MATCH into the harbor set's H1 heading, and the descent continues toward the wharf (into SK) | The dive no longer stops on the harbor wide; it carries down to the derrick, so ch 6 opens on one camera |
| **M-pearl** | KEPT+ | "Pearl Harbor" (1887) | ~4.4 s | 35 → 85 | From the sugar smoke haze, the orange pin drops (stepped), push into the tablet until flat orange fills the frame → MATCH to the Kalākaua quote card ground | Unchanged idea; the velocity is matched to the sugar rise |
| **M-quiet** | KEPT+ | ch 9 "Pearl Harbor" | ~9.4 s | 50 | RISE from the ledger's "did" column on the desk: top-down, tipping slowly into a low 3/4 view, quieter light; the pin settles. Out: reverse RISE flat onto the desk beside the apology page (PULL) | The exit is new: it sinks to the desk instead of cutting |

### 2.7 Harbor (ch 6 opening wharf, and the 1893 landing): `harbor.py`, `join16.py`

**Purpose.**
- Ch 6 opening: the wharf where sugar leaves for America.
- The landing: "This one had help." The warship's arrival should feel matter-of-fact, then intrusive.

**Environment redo.**
- Fix the QA candidates:
  - 20 sacks (sack mode);
  - cutter thwarts `ct`;
  - oar `port`s;
  - landing steps `lstep`;
  - shrouds clear of the hull (bark, brig, schooner).
- **Cut H0's flight over the roofs.** The strips show the low-poly roofs filling the frame, which reads as untextured
  slabs.
- Add a foreground layer for the wide (wharf pilings, a palm), so the H1 drift has parallax.
- Cutters carry **3D animated oars** (sweeping at 12 fps). The seated rowers are cards, which can't row yet, so they stay
  small and the oars carry the motion.

**Cast and blocking.**
- **Marines:** featured, seated in the boat with the rifle upright.
- **Seamen:** featured, seated (reach and pull cells come later).
- **Lieutenant:** featured, seated at the tiller.
- **Wharf onlookers:** crowd, standing, side and front.
- **Deck sailors:** tiny.

| Shot | Status | Cue | Len | Lens / height | Camera | Card check | What changed, and why |
|---|---|---|---|---|---|---|---|
| **SK** | KEPT+ | ch 6 open → "a tax at the border" | ~2 s + the dive's tail | 50 / 1.5 m | Continuation of M-dive's descent: settles at eye level on the wharf as the derrick swings its sling of sacks toward the lens and settles centred, upright, 70 % of the frame width, harbor soft behind → CARRY to the vector gate | onlookers soft, side cells, ≤ 1/5 frame | Old: a separate shot after the dive. Now it is the end of one descending camera |
| **H0/H1** | NEW | "The help came from the American minister…" | ~2.2 + 4.4 s | 28 / 25 m, easing to 35 / 12 m | Arrives by THROUGH from the committee window (see 2.11). Outside the glass, the camera is already **high and wide over the harbor** (no roof flight), decelerating (cubic ease-out) into a lateral DRIFT left → right, pilings and palm passing in the foreground, the Boston at anchor, the cutters putting off | deck sailors and boat crews under 1/10 frame (R1) | Old: a long flight over the roofs that swung round the Boston (an orbit, and ugly roof close-ups). Now the crossing is short and the arrival is the wide |
| **H2** | NEW | "who ordered sailors and Marines ashore…" | ~3 s | 50 / 0.9 m (low on the water) | Crane down from H1 to water level (one move). Cutters pull toward camera at about 30° off bow-on, travelling left → right; oars sweep in 3D. The camera trucks right with them | seated cards bearing 25–35° (3/4 seated cell; the front seated cell is fine within ±22°); crews ≤ 1/6 frame until the wipe | Old: low water shot where the cutters row past side-on (needs rowing cells, R7). Now they come at an angle the seated cell can hold, and the oars do the rowing |
| **H2→L (wipe)** | KEPT+ | "Minister, here" | 12 frames | 50 / 0.5 m | Join 17: the nearest cutter (oars tossed) crosses close in front, bow first, **left → right**, filling the frame; behind it, the street (landing L1) with the column already marching left → right | the cutter's crew is a blur at the frame edge | Direction now matches the column's march, so the WIPE is also a motion MATCH |

### 2.8 Landing march (ch 6): `landing.py`

**Purpose.** Armed foreign troops walking up a Honolulu street toward the government: ordinary daylight, unmistakable
intrusion.

**Environment redo.**
- Fix the QA candidates: 9 banyan roots, `g_col` columns, the tower clock windows, two roof hoods, one sign.
- The far-side veranda posts become the **foreground parallax layer** for a side-on track.
- Re-use `govbuilding.py`'s Aliʻiōlani Hale model at the street's end (with the Hawaiian flag) instead of the landing
  set's own copy, so the two scenes share one building.

**Cast and blocking.**
- **Marines** (featured): march cycle, rifle at the shoulder.
- **Seamen** (featured): the colour bearer carrying the colours (P1).
- **Lieutenant:** marching, hand on the sword.
- **Watchers** (crowd): standing under the verandas, front and side, some walking away.
- The column marches **left → right, side-on to the camera**, one shared march cycle per costume, offset in phase.
  Never two identical cards side by side on the same frame (R12).

| Shot | Status | Cue | Len | Lens / height | Camera | Card check | What changed, and why |
|---|---|---|---|---|---|---|---|
| **LA1** | NEW | "Minister, here, means diplomat, not preacher." | ~3.5 s | 50 / 1.4 m | From under the far veranda (posts passing as a soft foreground every ~0.8 s), a lateral track left → right **at 80 % of the column's speed**, so the column slowly overtakes the camera: the lieutenant, the colour bearer, the Marines. Watchers stand in the mid-ground under the near veranda | marchers bearing 90° ± 10° (side cells) the whole shot | Old: low behind the column as it marched away (back walks, which don't exist). R7 and the rule's own note ask for a side-on track |
| **LA2** | NEW | "Stepping into another country's affairs…" (into the vocab card) | ~2 s | 50 → 28, crane to 9 m | The track stops and cranes up and back; the column marches on up the street toward Aliʻiōlani Hale and its Hawaiian flag, figures shrinking below 1/8 of frame. Ends on the framing of a desk print → PULL to the vocab card | the column turns into the street's depth only once it is small (R1, R8) | New: shows the destination. The PULL makes the street a print on the desk, where the vocab card sits |

**Transitions.**
- In: WIPE (cutter bow).
- Out: PULL into the desk print.

### 2.9 Government Building (ch 6, Feb 1 1893 flag, and July 4 1894 Republic): `govbuilding.py`

**Purpose.**
- G1: the American flag going up on another country's government building.
- G2: the planters' Republic declared on the Fourth of July (irony, quietly).

**Environment redo.**
- Fix `tlog_rec`.
- Add bunting and flag strings for G2.
- The Kamehameha statue stays 3D bronze.
- Add lawn palms as foreground for both shots.

**Cast and blocking.**
- **G1:** almost empty. A few small watchers on the lawn, front and side cells.
- **G2:** crowd rows (crowd tier plus the woman in white) **in profile**, facing screen-right toward the building's steps,
  at 3–4 depths with tint and scale varied (R12). Profile is used because there is no back cell.

| Shot | Status | Cue | Len | Lens / height | Camera | Card check | What changed, and why |
|---|---|---|---|---|---|---|---|
| **G1** | KEPT+ | "On February 1st…" → "flag" | ~2.1 s | 35 → 85 | Arrives by THROUGH from a desk print of the building (the 2D side's photo-like print = G1 frame 0). Tilts up from the lawn past the statue as the U.S. flag climbs (stepped), then cranes up and in, square on the flag, stripes horizontal on "flag" | watchers small; the tilt is legal with no featured cards | The THROUGH-a-print entry is new. On "flag", **HARD CUT** (the script's THE LINE 2) on a graphic match: stripes → ruled lines |
| **G2** | NEW | "On July 4th, 1894…" → "A few years later" | ~6.4 s | 50 / 1.5 m | Arrives by THROUGH from the same desk print, now dressed in bunting. A lateral truck left → right along the crowd's side, crowd in profile at 3–4 depths (the near row soft), the bunting-dressed building and the Hawaiian flag at frame right. Ends with a **WHIP** right (into the pineapple field) | crowd bearing 90° ± 12° (side cells) | Old: a wide from the street with a slow push (the crowd would need back cells). Profile plus a truck gives depth and stays within the sprite set |

### 2.10 Sugar plantation (ch 6): `sugar.py`

**Purpose.** "Plantations boomed and their owners got very rich": scale and industry. The workers are shown
respectfully, never as a gag.

**Environment redo.**
- Fix the 6 `fallow` fields floating above the plain, and `loco` on the rails.
- The cane rows nearest the camera become a foreground layer.
- The flume carries water (scrolling texture).

**Cast and blocking.**
- **Field gang** (crowd plus one P image each): distant, under 1/8 of frame, in the cutting and bending poses as static
  drawings until the work cycle exists. The 3D cane, the train, smoke and the flume carry the motion.
- **Luna:** standing, side.
- **Unloaders** at the cane shed: static carrying-bundle pose, side.

| Shot | Status | Cue | Len | Lens / height | Camera | Card check | What changed, and why |
|---|---|---|---|---|---|---|---|
| **S-WIDE** | KEPT+ | "Plantations boomed" | ~5 s | 35 / 3.5 m | Join 13: opens matched to the tariff gate's horizon at y = 648 (held 0.75 s), then a lateral crane-drift right over the near cane tops (parallax), the mill and mountains beyond | gang < 1/8 frame, so the high camera is legal (R1) | The drift is now lateral, not a push, so the near cane gives parallax |
| **S-WIPE** | NEW | "…very rich." | 10 frames | 35 | The camera sinks into the near cane: leaves fill the frame (WIPE) and clear on the mill yard | — | Replaces the cut between WIDE and MILL |
| **S-MILL** | NEW | "Many of them were the sons…" → "the right to use" | ~4.5 s | 50 / 1.5 m | A lateral track alongside the cane train rolling in to the shed, at 60 % of the train's speed (so the train slowly passes while the background slides). Unloaders and the luna at the shed in side cells | side cells ± 10° | Old: a slow creep on the mill. Tracking with the train is the Magnates parallax, with motion from 3D objects rather than card cycles |
| **S-RISE** | KEPT+ | "…a harbor called" | ~3 s | 50 → 35 | The camera rises up the chimney with the smoke into bone haze → RISE into M-pearl | — | Unchanged idea; the rise velocity is matched to M-pearl's start |

### 2.11 Committee room (ch 6, "Committee of Safety"): `committee.py`

**Purpose.** A lamp-lit room of men planning a takeover, and the deadpan "Safety" cut.

**Environment redo.** QA is clean. Add the window plate's bloom for the crossing. Keep the lamp flicker on twos. No cards
(the empty room is stronger).

| Shot | Status | Cue | Len | Lens / height | Camera | What changed, and why |
|---|---|---|---|---|---|---|
| **K1** | KEPT+ | "In January 1893, they acted" | ~4 s | 35 / 1.4 m | Arrives by a dark MATCH from the 2D desk (the desk lamp clicks off; K1 fades up from the same near-black over 8 frames). DRIFT push down the table, chair backs as the foreground | New entry; the push is unchanged |
| **K2** | KEPT | "Safety." | ~2.9 s | 28 → 50 snap in 6 frames | **HARD CUT**, same frame, rifles on the table; snap zoom; creep. Before the vocab card: tilt down to top-down on the table's green leather → MATCH to the desk surface (vocab card "coup") | The joke stays. The tilt-down exit is new |
| **K3** | NEW | "This one had help. The help came" | ~2.2 s | 35 → 24 | Back from the vocab card by tilting up off the leather; rise to the window (no cards, so the tilt is free) and push through the upper-left pane, with a 3-frame bloom covering the night → afternoon change. Outside, the camera is already at the harbor wide's height (see H0/H1) | Old: a shared flight path over the roofs (join16.py). Now a short crossing; `join16.py` is simplified to "window → H1 start" |

### 2.12 Pineapple fields (ch 6): `pineapple.py`

**Purpose.** "A few years later his cousin James…": a gentle time jump and the setup for the fruit-cup payoff.

**Environment redo.**
- Fix the `hero_pineapple` stalk and the 3 `wb`.
- Add a red-earth lane, so the wagon has a clear foreground.

**Cast.** Pickers (crowd): distant, static bending poses. Carrier: basket pose, standing.

| Shot | Status | Cue | Len | Lens / height | Camera | What changed, and why |
|---|---|---|---|---|---|---|
| **PI1** | NEW | "A few years later his cousin James arrived…" | ~3 s | 35 / 0.7 m | Lands from G2's **WHIP** (same direction, sky into sky at the blur frames) into a low push down a furrow; spiky rosettes pass close as the foreground; pickers small in the rows | Old: a cut. The whip carries the time jump |
| **PI2** | KEPT+ | "…started growing pineapples." | ~1.6 s | 35 → 65 | A straight crane up and push (no swing) to the wagon at the lane's end, ending on one pineapple, centred, 60 % of frame height → CARRY to the fruit cup | Old: swung right, then rose. A straight move keeps the pickers (cards) from being orbited (R2). The wagon is placed on the furrow's axis |

### 2.13 Senate (ch 6 "stack of paper", ch 8 reveal): `senate.py`

**Purpose.** The treaty stalls. A stack of paper is planted (ch 6) and revealed as the petition (ch 8).

**Environment redo.**
- Fix the 14 `emb` emblems and 2 `dflag`s floating off the wall.
- Add the desk rows' inkwells and lamps as foreground.
- No cards (an empty chamber reads as procedure).

| Shot | Status | Cue | Len | Lens / height | Camera | What changed, and why |
|---|---|---|---|---|---|---|
| **SE2** | KEPT+ | "But their treaty kept stalling in the Senate" | ~4 s | 35 / gallery | Arrives by MATCH from the annexation vocab card: the bone card ground matches the skylight glow; the camera tilts down from the skylight grid into the chamber, then a slow drift | The entry is new (old: a cut) |
| **SE1** | KEPT | "a stack of paper" | ~3 s | 65 / desk-top height | **HARD CUT** on "stack" (emphasis): the edge of the stack, a slow slide along it | Kept: the noun lands on the cut |
| **SE8** | KEPT+ | ch 8 "The treaty never got the votes…" | ~4.1 s | 85 → 35 | Join 20 MATCH from the petition light table's sheet edges; pull back and up to the desk in the quiet light; out by a rise into the skylight's bone haze (RISE haze) into the "Oh, honest Americans" quote | The exit is new |

---

## 3. Episode transition map

Each row is one join, in order. 3D = Blender, 2D = desk, vector or cards. The bold rows are the deliberate hard cuts.

| # | Ch | From → to (cue) | Kind | Move | Why |
|---|---|---|---|---|---|
| 1 | 1 | black → Queen's room A | — → 3D | fade 12 f | the opening |
| 2 | 1 | room A → hall B ("armed guard") | 3D→3D | WIPE (lateral truck through the cutaway wall) | shows the guard's place relative to her; one dollhouse camera |
| 3 | 1 | hall B → C1 ("from her window") | 3D→3D | THROUGH the locked door | the door is the subject |
| 4 | 1 | C1 → C2 ("The men who put her here") | 3D→3D | MATCH on the window frame, inside → outside (reverse angle) | the card-safe way to see her face |
| 5 | 1→2 | palace flag → Declaration ("In 1776") | 3D→2D | MATCH, stripes → ruled lines | join 1 |
| 6 | 2 | Declaration → palace C3 | 2D→3D | MATCH reverse | join 2 |
| 7 | 2 | palace → question card ("betraying") | 3D→2D | PULL (the palace becomes a print on the desk) | join 3; the desk print recurs in ch 8 and 9 |
| 8 | 2→3 | badges → intro, title, snap | 2D | brand cuts | channel format |
| 9 | 3 | (desk slides) | 2D | camera slides along the long desk | unchanged |
| 10 | 3→4 | census sea → logo snap → wall-map sea (J04a) | 2D→3D | MATCH across the snap, then PULL | join 4 |
| **11** | 4 | empty room → pitchers appear ("do it for them") | 3D | **HARD CUT** | the gag |
| 12 | 4 | P2 → P3 (investor reverse → Front A) | 3D→3D | cut on action (reverse angle) | optional beat |
| 13 | 4 | P3 → IMPERIALISM card ("A strong") | 3D→2D | THROUGH the board | the hub portal |
| 14 | 4 | IMPERIALISM → question card | 2D | desk slide | — |
| 15 | 4 | question card → J05 ("The Businessman") | 2D→3D | PULL (the card was on the board) + crossing swap | the format begins |
| 16 | 4 | J05 → docks ("farms and factories") | 3D→3D | THROUGH the live board | join 5 |
| 17 | 4 | docks → J06 ("new customers overseas") | 3D→3D | PULL, the docks still moving | join 6 |
| 18 | 4 | J06 → Admiral 2D run ("he wrote a book") | 3D→2D | THROUGH the board | the Admiral's world is the desk |
| 19 | 4 | 2D run → THE EMPIRES · 1890 | 2D | desk move | new vector map |
| 20 | 4 | EMPIRES map → J08 ("Now look at the Pacific") | 2D→3D | PULL to the captain pointing, then a pedestal up to the wall map (map-on-map MATCH) | join 8, part 1 |
| 21 | 4 | wall map → Pacific relief | 3D→3D | RISE | join 8, part 2 |
| 22 | 4 | Pacific → Oʻahu | 3D | haze pass inside the RISE | — |
| 23 | 4 | Oʻahu relief → J09 ("The Preacher") | 3D→3D | reverse RISE (sinks flat) + pedestal down | no flat-map jump |
| 24 | 4 | J09 → church ("Strong was a") | 3D→3D | THROUGH | join 9 |
| 25 | 4 | church → *Our Country* quote | 3D→2D | MATCH (Bible page → card paper) | motivated by the book |
| 26 | 4 | quote → J10 ("The 'Scientist'") | 2D→3D | PULL + crossing swap | format, round 4 |
| 27 | 4 | J10 → lecture L1 | 3D→3D | THROUGH | join 10 |
| 28 | 4 | L1 → "survival of the fittest" quote | 3D→2D | MATCH (chart paper → card) | — |
| 29 | 4 | quote → L2 ("It sounded like science") | 2D→3D | PULL (the card was the chart) | — |
| **30** | 4 | L2 → L3 ("It wasn't.") | 3D | **HARD CUT** | the gag |
| 31 | 4 | L3 → SAME ("often the same man") | 3D→3D | PULL out of the board | returns to the hub |
| 32 | 4 | SAME → Strong quote | 3D→2D | THROUGH | — |
| 33 | 4→5 | quote → snap → ch 5 vector | 2D | brand cut | — |
| 34 | 5→6 | island card → Oʻahu → harbor → wharf | 2D→3D | RISE + dive, one camera | join 11, no snap |
| 35 | 6 | sack → tariff gate ("a tax at the border") | 3D→2D | CARRY | join 12 |
| 36 | 6 | gate → cane fields ("Plantations boomed") | 2D→3D | MATCH horizon | join 13 |
| 37 | 6 | fields → mill | 3D→3D | WIPE (into the cane) | replaces a cut |
| 38 | 6 | mill smoke → Oʻahu pin ("Pearl Harbor") | 3D→3D | RISE (haze) | join 14 |
| 39 | 6 | pin → Kalākaua quote | 3D→2D | MATCH colour | join 15 |
| **40** | 6 | constitution → Declaration ("Bayonet Constitution") | 2D | **HARD CUT**, THE LINE 1 | script |
| 41 | 6 | 2D → committee K1 ("they acted") | 2D→3D | MATCH through dark (the lamp clicks off) | light motivates the change |
| **42** | 6 | K1 → K2 ("Safety.") | 3D | **HARD CUT** + snap zoom | the gag |
| 43 | 6 | K2 → vocab "coup" | 3D→2D | MATCH (tilt down onto the table leather → the desk) | — |
| 44 | 6 | vocab → K3 → harbor ("The help came") | 2D→3D→3D | reverse tilt, then THROUGH the window, bloom | join 16, shortened |
| 45 | 6 | H1 → H2 | 3D | crane down, one camera | — |
| 46 | 6 | H2 → landing ("Minister, here") | 3D→3D | WIPE (bow, left → right) | join 17 + motion match |
| 47 | 6 | landing → vocab "interventionism" | 3D→2D | PULL (the street becomes a print) | — |
| 48 | 6 | quote cards, Dole setup → G1 ("On February 1st") | 2D→3D | THROUGH a desk print | the photo comes alive |
| **49** | 6 | G1 flag → Declaration ("flag") | 3D→2D | **HARD CUT** on a graphic match (THE LINE 2) | script + join 18 |
| 50 | 6 | 2D (holds, "Dole refused") → G2 ("On July 4th") | 2D→3D | THROUGH the same print, now in bunting | rhymes with 48 |
| 51 | 6 | G2 → pineapple ("A few years later") | 3D→3D | WHIP left → right | the time jump |
| 52 | 6 | pineapple → Dole payoff | 3D→2D | CARRY | join 19 |
| 53 | 6 | annexation vocab → Senate SE2 | 2D→3D | MATCH (bone card → skylight) | — |
| **54** | 6 | SE2 → SE1 ("a stack of paper") | 3D | **HARD CUT** | emphasis on the noun |
| 55 | 6→7 | SE1 → subscribe, snap → ch 7 | 3D→2D | brand cut | — |
| 56 | 8 | ch 8 opening (2D) → later light ("to this room") | 2D→3D | MATCH callback (A's exact frame) | "here" = the first image |
| 57 | 8 | later light → abdication scan ("signed") | 3D→2D | MATCH (paper) | join 21 |
| 58 | 8 | petition table → Senate SE8 | 2D→3D | MATCH (sheet edges) | join 20 |
| 59 | 8 | SE8 → "Oh, honest Americans" | 3D→2D | RISE (haze) | quiet |
| **60** | 8 | quote → flag swap ("July 7th") | 2D→3D | **HARD CUT** after the [pause] | emphasis |
| 61 | 8 | flag swap → explainers | 3D→2D | PULL (print on the desk) | rhymes with join 3 |
| 62 | 9 | ledger → Oʻahu quiet ("Pearl Harbor") | 2D→3D | RISE | join 23 |
| 63 | 9 | Oʻahu → apology page | 3D→2D | reverse RISE / PULL onto the desk | — |
| 64 | 9 | question card (level) → palace print → window ("Except the asking") | 2D→3D | THROUGH the print, crane, push to the window | join 24 |
| 65 | 9 | outside window → A's first frame | 3D→3D | MATCH (window frame) | bookend |
| **66** | 9 | Queen → *Maine* tease | 3D→2D | **HARD CUT** | new thread |

Count: 10 hard cuts (all gags, THE LINE, emphasis or brand), 1 whip, and everything else motivated continuous moves.

---

## 4. Build order and effort

Estimates are focused working days with Claude scripting and Ellis reviewing, after sprites exist for the scene.

| Order | Piece | Effort | Reuses / feeds |
|---|---|---|---|
| 0 | **Toolkit infrastructure:** `camlang.py` (easing, drift, portal path, whip, card-bearing check), the live-board image-sequence texture, `assemble.py` `join` field (fade / whip / matte), CARD=1 in `run_all.py` | 2 | Everything |
| 1 | **Prototype: pitch room "Businessman round trip"** (J05 → docks D1–D3 → J06): investor camera, crossing swap, THROUGH and PULL with the live board, 2D question card in, docks with posed workers | 3 | Proves the hub pattern used 5 times, the c_* stand-ins at close range, live boards, velocity-matched joins |
| 2 | Rest of the pitch room (J04, P1–P3, J06→A, J08 with the empires board, J09, J10, SAME) | 3 | Hub pattern; the empires board PNGs |
| 3 | Church + lecture (small sets, THROUGH arrivals, MATCH exits) | 1.5 + 1.5 | Pitch-room board pipeline |
| 4 | Cold open on the Queen's room (A, B hall and wall wipe, C1 door, C2 window match and crane, C3, LL, W1, W2, FS) | 4 | `stage_queens_room.py` set; palace exterior; queen3 is done, so it can start in parallel with 1 if the guard sheet lags (use the placeholder) |
| 5 | Maps (refinements, the J09 reverse RISE, the M-dive descent into SK, the quiet exit) | 1.5 | Wall map / empires board palette; harbor H1 heading |
| 6 | Harbor (SK, H0/H1 rebuild, H2 with 3D oars, wipe) + committee K1–K3 | 3 + 1 | `join16.py` simplified; Marine/seaman sheets |
| 7 | Landing (side-on track, crane to the building) | 2 | Gov Building model from `govbuilding.py`; march cycles |
| 8 | Government Building G1/G2 (+ desk print renders) | 1.5 | Crowd profile cells |
| 9 | Sugar + pineapple (shared plants, clouds, field-hand cards) | 1.5 + 1 | fx.py heaps; field sheets |
| 10 | Senate (QA + entry/exit) | 1 | — |
| | **Total** | **~33 days** | Sprites gate the order: pitch heroes → guard/marine/seaman/lieutenant → dock worker → crowd and field |

**Recommended first prototype: the Businessman round trip (J05 → docks → J06).** It is the one place that tests
every hard thing at once:
- hero cards close up at 50–65 mm (R3/R5);
- the crossing swap (a walk plus a snap);
- the live board;
- a THROUGH and a PULL with matched velocity;
- a 2D → 3D PULL from the question card;
- a set where cards have to read in a crowd (posed workers, R12).

If it works, the pitch room's other four round trips are the same code with different boards. The `c_businessman`
stand-in exists, and the dock workers can run on placeholders for the test. The cold open is the second candidate,
since the Queen's sprites and room are finished.

---

## 5. Where this must be reconciled with RECUT_PLAN / EDL.recut

The recut files did not exist when this was written. When they land, check:
1. **J10 needs ~3 s** (today 1.6 s), and J05/J06 need ~5–6 s for the crossing swap. If the recut tightens ch 4, the
   swap can happen off-screen (as in J09), but the THROUGH push must keep ≥ 18 frames.
2. **CH2 (church reverse) and P2 (investor reverse)** are optional beats that want 3D time the current EDL gives to 2D
   cards.
3. **One music cue per chapter:** the hard cuts in §3 are where the recut's music should hit or drop out (THE LINE,
   "Safety", "It wasn't", "stack", flag swap).
4. **Handoff frames:** each THROUGH, PULL, MATCH and CARRY has an exact frame. The recut's `at` times must land the cut on
   those frames, not on the word; the scripts print them into `shot_times.json`.
5. **2D pieces must start or end on board-ready frames:** the question card, the Admiral run's first card, the EMPIRES
   map, the Strong and Spencer quotes, the vocab cards for coup and interventionism, the desk prints of the palace,
   the street and the Government Building.

---

## 6. Open questions for Ellis

1. **Back views for crowds:** add a back cell (swap out the 3/4) to the crowd A1 image for the church and lecture
   costumes, or use the placeholder back silhouettes behind pew backs?
2. **The investor's chair:** is the "camera is the United States, the pitch is aimed at you" framing right for the
   tone, and do you want the P2 reverse onto the empty chair?
3. **The same-man overlap gag** (two cards slide into one silhouette): in tone, or too cute for HUMOR.md?
4. **Room and hall:** OK to replace the cold open's room with the Queen's room set, and to build a cutaway hall for
   the wall wipe?
5. **Rowing:** ship the harbor with 3D oars and static seated cards, or wait for the reach/pull drawings?
6. **Whips:** one (G2 → pineapple) as the only "time jump" device, or allow a second (for example ch 8's "eight months
   later")?
