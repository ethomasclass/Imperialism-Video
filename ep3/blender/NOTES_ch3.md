# Ep 3 ch 3: Hong Kong harbour (HK1) and Manila from outside (M1-M5): build log (resume from here)

Spec: `C:\15minhistorystyle\projects\American_Imperialism\ep3\scenes\ch3_SHOTS.md` (+ `ch3_LOG.md`, `research_v2/FACTS_ch3.md`,
plates `flow/in/ch3/`). Nothing committed. Dec 1, 2026.

## Files
- `ep3/blender/ch3.py`: both sets, people, light, cameras, render (layout and run line in its header).
- `ep3/blender/ch3_edit.py`: VO timing (178 wpm + holds, 1 s handles). Frames: hk1 136, m1 251, m2 367, m3 189, m4 130, m5 209.
- `ep3/blender/animatic_ch3.py`: encodes `ch3_<cam>.mp4` + `ch3_animatic.mp4` (handles trimmed) to
  `C:\15minhistory_renders\ep3\previews\ch3\`, ffprobe-checked.
- `tests/ep3_preview/ch3/run_moves.sh`: renders every shot (MODE=move, 50 %, 24 samples) one after another; `times.txt`.

```
CARDS=1 CAM=hk1|m1|m2|m3|m4|m5 FRAME=0|last blender -b --python render/utf8.py --python render/cards_hook.py --python ep3/blender/ch3.py -- tests/ep3_preview/ch3/stills 50 still
```

## Choices (accuracy and staging)
- **The McCulloch**: three masts (fore with three furled square yards, main and mizzen gaff-rigged), one buff-grey funnel,
  war-grey hull and bulwarks, teak deck. The detail sheet's two masts are ignored. Paint is unconfirmed (FACTS H2).
- **HK1**: the harbour is one parented group ('harbour') turned 66 deg so the Praya faces the camera; it slides 1.6 m/s and
  turns 0.9 deg over the shot (getting under way) while the camera tracks 0.8 m left past the mizzen shrouds. Sun from
  the right (WSW, true for a ship heading east out of the harbour, and as the plates light the Peak), not the plan's
  "from the left". The waterfront is set 245 m off (brought in 95 m so it reads). Aguinaldo is `aguinaldo98v2` s150 (back,
  a little turned to the shore); a seaman coils a line (c_seaman pa3) at frame left; no rail-hand pose exists.
- **Manila compression**: city centre 1.9 km west of M1's camera (the real trenches were 3-5 km out); walls 13 m (real ~8)
  so they read at 85 mm. M1's breastwork stands on a 2.5 m levee (so the long lens sees over the paddies). The Filipino
  ring of breastworks ~1.8-1.9 km round the city, with cooking-smoke threads.
- **M2** is on the south-west bastion (its point toward Malate): land and the Filipino line south/left, the bay and two
  American ships south-west/right; the pan is ~70 deg (yaw/pitch eased like kawit K4), the camera arcs 15 deg right.
  Sentry B and the flagpole land in the end frame on "honor".
- **M3**: three firing ships NNW of the fort (in the frame), flashes, 22 m smoke puffs, dust on the parapet 1-3 s later,
  the fort's one little puff on "fired back"; birds lift. Nobody near the fort.
- **M4**: M1's line of sight from 650 m (not M1's spot: from 1.9 km the flag is a few pixels); 135 mm locked; the white
  flag (8 x 5.5 m) runs up its staff on the east bastion over 1.6 s from "raised".
- **M5**: 40 mm, not the plan's 50 (the column on the road at right and the walls at left both in frame); 15 rows of
  `c_us_inf` in twos walking away up the causeway (back / 3-4 back walk kits); `phsol98` (s150/s180) in the foreground;
  focus racks column -> soldier on "stay out". The road bends toward the camera at x -560..-700.

## Rounds
1. HK1: shrouds too hard (f/2.2 now, thinner), canvas gun read as a boulder (box cover now), junks and landmarks off
   frame (moved into the canonical frame's view: City Hall x 60, clock tower -20), waterfront small (moved in).
2. Manila: ground plane was never built (cream void) -> built; z-fighting at 0.05 clip -> 0.15/40 km clip; paddies a
   stadium grid -> rotated 13 deg, sizes grow with distance; near parapet rebuilt as levee terrain; M2 moved to the SW
   bastion and re-staged; M4 house in the sightline (suburbs keep 60-100 m off the M1/M4 line); M5 column was out of frame.
3. Motion round: M3 dust was behind the fort's front wall (moved to the south face), the ground plane covered the bay
   (land now ends at the shore), firing ships moved in to 1.2-1.8 km, puffs 30 m.

## Renders (Dec 1, 50 %, 24 fps, 24 samples; ~0.4-0.5 s a frame)
mp4s (ffprobe-checked) in `C:\15minhistory_renders\ep3\previews\ch3\`: ch3_hk1/m1/m2/m3/m4/m5.mp4 (whole clips with
handles), `ch3_animatic.mp4` (994 f, 41.4 s, handles trimmed, no desk beats), `ch3_contact.jpg` (also in
tests/ep3_preview/ch3/, first/last of every shot + M3 mid). Times incl. build: hk1 55 s, m1 121, m2 135, m3 65, m4 46,
m5 111. Frame folders deleted after verification; `bash tests/ep3_preview/ch3/run_moves.sh` (CAMS="...") re-renders.

## Still weak / next
- M1: the walls are a thin band at 85 mm (long-lens honest); the levee bank is big and plain at the start.
- M2: the Filipino line on the land side doesn't read (smoke threads only); the flag's stripe edges are grainy (blend + blur).
- M3: the ships are small; the palm frond is a sliver at the right edge.
- M4: from 650 m the east bastion's block dominates; the white flag is small (~25 px at 50 %).
- M5: the column walks away (back/3-4 back kits), not in profile; the causeway top reads green-grey.
- HK1: the funnel smoke stays out of frame; no wake. No sound anywhere.

## Round 2 polish (Dec 1 evening, finished Dec 2)
Started by an agent cut off at a usage limit (round 1 code backed up in `ch3_r1_backup.py.txt`); finished by a second.
- **What the first agent did:** moved Manila into its own file, `ep3/blender/ch3_manila.py` (exec'd by `ch3.py`), and
  rebuilt it. Intramuros is now a compact stage city (~400 x 300 m, walls 13 m, tall churches; centre (-1350, -100), M1's
  knoll 1.35 km east) so the domes and towers read; ramparts in stone courses with moss, streaks, a cordon, embrasures,
  garitas; the Filipino line 250 m out with figures, flags, cooking smoke, shelters, carts, fires; paddies, huts, palms,
  carabao, egrets. M2 re-staged on the SW bastion (sentries, guns, shot pile, paving; ships readable). M3 on the wet
  flats (pools, banca, stones, leaning palms foreground, wavelets). M4 now 165 m off the east bastion from a forward sap;
  white flag run up in seven pulls. M5 at 40 mm: `us_vol99` column in twos with alternating-leg walks, US sentries, ~28
  Filipino soldiers held back along the verge and across the road. HK1: funnel smoke blown across the top, a bow wake.
  `ch3.py`: material indices set before `validate()` (it was shifting face colours).
- **Second agent:** `look_v2.py` added to `stills.sh` and `run_moves.sh` (`LOOK_V2=all`). Fix round from the contact sheet:
  M2's near merlons were flat grey slabs: fine edges now five courses of small stones over a dark mortar core, each set
  proud/back a few cm, moss and damp stones, coping in slabs. Church fronts had a bare cream pediment that read as white
  tents in M4: now plaster with cornices, an oculus and pilasters. M1's near crest got clods and short grass. M3's dust
  puff paler and thinner (it read as a boulder). `animatic_ch3.py` writes `_r2` names (`CH3_SFX`).
- **Renders** (50 %, 24 fps, 24 samples, look v2; build included): hk1 73 s, m1 206, m2 284, m3 103, m4 83, m5 352.
  `C:\15minhistory_renders\ep3\previews\ch3\ch3_<cam>_r2.mp4`, `ch3_animatic_r2.mp4` (994 f), `ch3_contact_r2.jpg`.
  Stills in `tests/ep3_preview/ch3/stills/`; frame folders deleted after ffprobe.

### Still weak / next (round 2)
- M3: the firing ships are still tiny on the horizon and their puffs barely read; the fort's answering puff is small.
- M1 first frames: the breastwork crest under the lens is still a big soft tan mass.
- M2: the far half of the pan (f170-200) is mostly empty sea; the end flag is very large and cropped at the top early.
- M4: the Filipino flag in the near sap competes with the white flag; a pale cloud disc sits behind the flags.
- M5: the gabions read as wooden crates; foot slide not checked closely at 50 %.
- No sound anywhere; the desk beats are not in the animatic.
