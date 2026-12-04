# Brief: Ep 3 cold open sets and the hero bell (Balangiga, 1901 and 2018)

Nov 29, 2026. Written for the Opus set agent. Work in this worktree
(`C:\Imperialism-Video\.claude\worktrees\american-imperialism-ep3-plan-068eb9`, branch
`claude/american-imperialism-ep3-plan-068eb9`, which carries the whole Ep 2 kit). Keep a progress log in
`ep3/blender/NOTES_balangiga.md` as you go so a stop can be resumed.

## What the shots are (script: `C:\15minhistorystyle\projects\American_Imperialism\ep3\script\SCRIPT.md`, ch 1)

About 45 s, no music, the bell is the score. Present tense in the scenes.

1. **2018, the bell close:** the smallest bronze bell, low in a hardwood frame under a big open-sided covered court,
   swinging on a pulled rope; pigeons go up. (In 2018 the bells were NOT rehung in the tower: research B5.)
2. **2018, the crowd:** low, from among the crowd, looking at the bell and the frame; the rebuilt church and tower beyond.
3. **The time slip:** close on the bell again; on one swing it wipes across the frame, and the same bell is swinging in a
   stone belfry at dawn in 1901. The camera pulls back out of the tower in one continuous move to reveal the square.
   The two eras must be renderable **from the same camera move** so the wipe lines up (render the close twice: 2018 frame
   and 1901 belfry; the bell itself is identical).
4. **1901, breakfast:** eye level across the square: soldiers at mess tables under/beside two raised nipa houses and a mess
   tent, seen far and mostly from behind; one lowers his cup and looks up at the tower. Hard cut to black on a ring.
5. **The empty belfry:** the same belfry, the bells gone, cut ropes hanging, scorch marks, ash, grey light, smoke beyond.
6. (ch 10 return) the breakfast shot again in afternoon light, and the bells being lowered on ropes (later, not now).

## References (look at all of them first)

Plates made in Flow for this (Ellis asked for plates before any build), in
`C:\15minhistorystyle\projects\American_Imperialism\ep3\flow\in\`:
- `co2_balangiga_1901_square_dawn.jpg` (high 3/4 of the square: tower, church, convent, town hall, huts, tent, flagpole, sea)
- `co3_belfry_bells_1901.png` (the hero interior: three bells of different sizes on beams in three arches)
- `co4_belfry_empty_1901.jpg` (same framing, empty)
- `co5_bell_detail_sheet.jpg` (the bell in three views: 3/4, side, looking up the mouth at the clapper)
- `co6_balangiga_1901_breakfast.jpg` (eye level: mess tables, nipa house, town hall, flag, tower)
- `co1_balangiga_2018_ceremony.jpg` (the 2018 covered court with the bell in its frame, chairs, the rebuilt church)
- Notes on each: `..\FLOW_COLD_OPEN.md`.

Facts for staging: `C:\15minhistorystyle\projects\American_Imperialism\ep3\research_v2\FACTS_bells_kawit.md` B1-B5. Key
points: the church is San Lorenzo de Martir, stone, inside a walled patio; the officers were in the old **convent next to
the church with the attached bell tower**; across the square a **two-storey masonry tribunal** in poor repair (barracks
upstairs); **two raised nipa huts with mess benches underneath**; a **white mess tent behind the tribunal**; a **flagpole
in the middle of the square**; about 1,000 people, dugout outrigger canoes on the beach; dawn about 6:30 a.m. Flag in 1901:
the 45-star U.S. flag (plain stripes and canton are fine at distance).

## The hero bell (the focus: build it with real detail)

Ellis: "build the bell to be detailed because it will be the focus." It fills the frame in shots 1 and 3.

- **Three bells, three sizes** (B2): about 30 in (0.76 m) tall / 31 in mouth (the oldest, 1853 or 1863), about 27.5 in
  (0.70 m) / 28 in mouth (1889), and the smallest about 23 in (0.58 m) / 20 in mouth (1895). The **smallest is the one rung
  in 2018** and the hero of the close-ups. Build one parametric bell module (`ep3/blender/bell.py`) and make the three from
  it with different proportions and wear.
- **Profile:** a proper Spanish colonial bell section, revolved (not a cone): crown, rounded shoulder, a long, slightly
  flared waist, a thick sound bow, a flared lip. Real wall thickness (open mouth, visible inner wall and lip thickness).
- **Crown:** six cast loops (canons) around a central loop, as on the sheet, chunky and cast-looking.
- **Raised rings:** three round the shoulder, two above the sound bow, one at the lip.
- **Emblem on the waist:** the Franciscan emblem in raised relief: a Latin cross, and in front of it two crossed forearms
  (one bare, one in a sleeve), hands open. The Flow sheet drew a plain cross: do it properly. Optionally a narrow band of
  raised, unreadable "lettering" texture between the shoulder rings (real bells carry the priest's name and date; keep it
  illegible, no real text).
- **Clapper:** iron, hanging from the crown on a leather/iron strap, with a ball end; it lags the swing (simple pendulum
  offset) and strikes the sound bow on each ring (we sync the sound to those frames later: log the strike frames).
- **Hanging:** 1901: bolted with iron straps to a heavy dark hardwood beam set into the stone arch, a rope from a lever arm.
  2018: hung low in a freestanding hardwood frame, a rope pulled by hand.
- **Material:** warm bronze with a deep brown patina, green verdigris gathering in recesses (use AO / cavity to mix it in),
  worn bright edges on the lip and rings (pointiness or edge wear), slight cast pitting. It must still sit in the series
  look (soft-lit low-poly diorama, flat poster card people): smooth bevelled bronze in close-up is fine, keep the palette
  muted, no chrome shine.
- **Turntable stills of the hero bell first** (and the three side by side) before anything else, so Ellis can approve it.

## Sets

One script, `ep3/blender/balangiga.py`, with switches like `ph_town.py`:
- `ERA=1901` (default): the square and belfry at dawn. `ERA=1901_empty`: the belfry with the bells gone, scorch, ash.
  `ERA=2018`: the covered court with the bell in its frame, the rebuilt church beyond (concrete houses, power lines, a
  tricycle, plastic chairs).
- Cameras (`CAM`): `bell2018` (shot 1), `crowd2018` (2), `slip` (3: the close on the bell and the pull-back out of the
  tower; the same camera path in both eras for the first second or two), `breakfast` (4), `belfry_empty` (5), `high`
  (an establishing view like plate co2).
- Reuse the Ep 2 town kit where it fits: `ep2/blender/ph_town.py` (church, tower, nipa huts, palms, life pass), `life.py`,
  `card_extras.py`, `tests/lookdev/look.py`, `render/cards_hook.py`. Don't edit shared kit files; import or copy what you
  need into `ep3/blender/`.
- **Life:** pigeons in the belfry (they go up on the first ring in 2018), dust in the light shafts, wind in palms, cooking
  smoke at dawn, the flag moving, sea motion far off.
- **People:** soldiers are `us_infantry98` cards (`c_us_inf`), seated at the tables if poses allow, otherwise standing and
  mostly from behind (log what sprites are missing: seated soldiers, a cup-lowering look-up pose). 2018 crowd: no modern
  sprites exist yet, so use the Filipino villager cards (`c_ph_man`, `c_ph_woman`, `c_ph_child`) as stand-ins and log it.
  No violence anywhere.

## Process rules (from the project's lessons)

- Blender 4.1 at `C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe`, run as the Ep 2 sets are
  (`blender -b --python render/utf8.py --python render/cards_hook.py --python ep3/blender/balangiga.py -- <out_dir> ...`).
- **One Blender process at a time.** Chain your renders; don't poll.
- Renders go to `tests/ep3_preview/balangiga/` (git-ignored). Never commit renders. Don't commit at all.
- Stills at 50% (960x540) first, with a contact sheet per round. No motion renders until the stills are approved, except
  one short low-res bell swing test (about 3 s, 12 fps) to check the clapper lag.
- Calm cameras; check first and last frames for crops and near-lens blockers; no gray full-frame fills.
- Keep context small: you'll be retired if your context gets large, so log decisions in NOTES_balangiga.md.

## Deliver (in this order) and report

1. Hero bell turntable stills + the three bells side by side (`tests/ep3_preview/balangiga/bell/`).
2. The belfry with bells (`slip` start frame) and empty (`belfry_empty`), matching plates co3/co4.
3. The 1901 square: `high` and `breakfast`.
4. The 2018 court: `bell2018` and `crowd2018`.
5. The 3 s swing test.
Report back under 250 words: what's built, the still paths and contact sheets, missing sprites, open issues.
