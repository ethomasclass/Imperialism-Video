# Ep 1 redo plan: every 3D scene in the decided look

The look (LOOK_BIBLE.md §8): the soft-lit faceted low-poly 3D sets stay, with surface texture, haze and occlusion.
The people become flat 2D travel-poster cut-outs drawn in Google Flow and stood in the sets as cards, staged by
CARD_CAMERA_RULES.md. Every set gets a QA pass before it renders.

## What is set up now

| Piece | File | What it does |
|---|---|---|
| Card swap | `render/cards_hook.py` | Runs before any `ep1/blender` scene and leaves the scene's code untouched. On the scene's first render, each person the people kit built becomes a camera-facing card that keeps the 3D figure's path, heading, walk or stand, seat and visibility keys. A costume with a cut sprite set uses it (today only `queen` → `queen3`). Every other costume gets a flat placeholder silhouette in its own colours (front, back, two walk drawings, seated) until its Flow sheet exists. The bronze statues (`kamehameha`, `statue`) stay 3D. |
| Tags | `tests/blender_church/people_samples.py` `person()` | Every root now carries `figure` (the costume), its flat colours and `skirt`. Nothing else changed. |
| Preview + QA run | `render/redo_preview.py` | `python render/redo_preview.py <blender 4.1> <out> [shots or scripts]` renders one 35% frame per shot with cards and runs the set QA once per script. |
| Set QA | `tests/lookdev/qa_set.py` | Checks for interpenetration, z-fighting and floating objects. The floating check now counts overlap or near contact against every object, which removed the false positives. `auto_family=True` treats a numbered family (plank3, plank4…) as one built piece. |
| Bedroom | `tests/lookdev/qa_room.py` | The Queen's room passes with 0 problems. |

To render a real shot with cards, add `--python render/cards_hook.py` after `utf8.py` with `CARDS=1`. `run_all.py` doesn't do this yet: it's a one-line change, to make once the sprites are in.

First full run (all 48 shots and 12 scripts): every shot rendered, 0 errors, 236 people swapped (79 in the harbor wipe). Contact sheets and the per-scene QA reports are in `tests/lookdev/redo_preview/`.

## Scene by scene

| Scene | People | Costumes | Redo notes | QA: real candidates to fix (the rest is overlapping construction that's out of sight) |
|---|---|---|---|---|
| coldopen | 8 | queen, guard, patrol | Queen already uses queen3. The `QUEEN_GLB` hook is obsolete. Guards need rifle poses (order arms, slung). | 14 lamp-post caps `lpc` float. Check `cpole` and the flag halyard. |
| church_interior | 34 | holoku, missionary, gentleman, worker, businessman, minister | Congregation seen from behind, so it needs back views. Preacher has a raised-hand pose. | None that matter: the interpenetration is the hollowed exterior. |
| lecture | 1 | lecturer | Pointer pose and a "pointer climbs" sequence (2–3 drawings). | `lect_book` floats; bench `backs`. |
| pitchroom | 4 | businessman, captain, minister, lecturer | The hero cast: walks, nods, salute, preach, point. Easel boards j06 and j10 are old renders with 3D people, so re-render docks and lecture first, then the boards. | Lampshade inner/outer overlap only. |
| docks | 15 | dock0–5, clerk | Walkers carry sacks or crates or push a hand truck: one carry pose per load. | 49 stacked `sack`s float (gaps in the piles), plus `crateD` and `hawse`. Gulls float on purpose. |
| harbor | 66 (79 wipe) | sailor, marine, officer, onlookers | Rowers are seated cards in boats and need reach and pull drawings. The 7 deck sailors are tiny. | 20 sacks (sack mode), cutter thwarts `ct`, oar `port`s, landing steps `lstep`, ship shrouds (bark, brig, schooner) clear of the hull. |
| landing | 55 | marine, seaman, lieutenant, watcher mix | Marching column: one shared march cycle per costume, rifle at the shoulder, the colour bearer. | 9 banyan roots, government-building columns `g_col`, tower clock windows, two roof hoods, one sign. |
| govbuilding | 22 | crowd mix + white_dress | Crowd is mostly distant. Two drawings per costume is enough. | `tlog_rec`. |
| sugar | 12 | field_cn/cn2/jp/jp2/pt/hw, luna | Cutting gang needs a two-drawing knife cycle, carriers a bundle pose, unloaders a two-drawing work cycle. | 6 `fallow` fields float above the plain; `loco` on the rails. |
| pineapple | 6 | pine_jp/cn/hw/jp2 | Pickers need a two-drawing bend cycle and the carrier a basket pose. All distant. | `hero_pineapple` (check its stalk meets the plant), 3 `wb`. |
| committee, senate | 0 | — | Set work only. | committee: stars are sky (fine). senate: 14 `emb` emblems and 2 `dflag`s float off the wall. |

Card behaviour to add as the sheets arrive:
- Work cycles (pick, cut, unload) and rowing currently show as standing cards. They need a `work` entry in set.json, and the hook needs to read it.
- Rifles, loads and props built as 3D shells are hidden with the person. They should be drawn into the sprite.

## The cast to draw in Flow (v3 directions, three sprites per image)

Use `FLOW_POSTER_SPRITES_PROMPT_V3.md` unchanged except two parts: swap in THE CHARACTER paragraph and the palette line below, and send only the images listed for that tier. The style, layout rules, templates and checks stay as they are.

**Tiers** (how many images each character needs):
- **Hero, 10 images:** A1 A2 B1 B2 C1 C2 P1 P2 D1 D2.
- **Featured, 5 images:** A1 A2 B1 B2 P1.
- **Crowd, 2 images:** A1 (front, three-quarter, side) and B1 (three walk frames).

| Character | Tier | Scenes | THE CHARACTER (paste in) | P1 poses |
|---|---|---|---|---|
| Queen Liliʻuokalani | hero | coldopen, room | done: queen3 | — |
| American businessman | hero | pitchroom, church | An American sugar businessman of the 1890s, about 50, portly, grey side-whiskers, dark frock coat, waistcoat with a watch chain, grey trousers, black shoes. | presenting with an open hand; both hands opened outward; nodding, hands behind back |
| Naval captain | hero | pitchroom | A US Navy captain of the 1890s, about 50, trim grey beard, dark blue double-breasted frock coat with gold buttons and shoulder straps, peaked cap, white collar. | stepping forward; saluting; pointing at a map |
| Minister | hero | pitchroom, church pulpit | A New England Protestant missionary minister of the 1880s, about 60, clean-shaven, white hair, black frock coat, white bands at the collar, a black bible. | preaching with the right hand raised; holding the bible open; nodding |
| Lecturer | hero | pitchroom, lecture | An 1880s professor, about 55, spectacles, brown beard, brown tweed suit, a long wooden pointer. | pointing low with the pointer; pointing high; turned to the board |
| Palace guard | featured | coldopen | A Royal Guard of the Hawaiian Kingdom in 1893, dark blue tunic with brass buttons, white belts, dark trousers, white peaked cap, rifle. | rifle at order arms; rifle slung, walking |
| US Marine | featured | harbor, landing | A US Marine of 1893, dark blue tunic, light blue trousers, white belt, white peaked helmet-cap, rifle. | rifle at the shoulder, marching; seated in a boat holding the rifle upright |
| US sailor (seaman) | featured | harbor, landing | A US Navy seaman of 1893, dark blue jumper with a wide sailor collar, dark trousers, white sailor hat. | rowing, reach; rowing, pull; carrying the colours |
| Naval lieutenant | featured | landing, harbor cox | A young US Navy lieutenant of 1893, dark blue frock coat, peaked cap, sword at the left hip. | marching with the left hand on the sword hilt; seated at the tiller |
| Dock worker | featured | docks | An 1890s American dock labourer, shirtsleeves rolled up, waistcoat, flat cap, work trousers and boots. | carrying a sack on the shoulder; carrying a crate in both arms; pushing a hand truck |
| Shipping clerk | crowd | docks | An 1890s shipping clerk, dark suit, bowler hat, a ledger. | — |
| Gentleman | crowd | church, crowds | An 1890s Honolulu gentleman, dark frock coat, top hat or boater. | — |
| Woman in holokū | crowd | church, crowds | A Hawaiian woman of the 1890s in a loose high-necked holokū with long sleeves, hair up. | — |
| Missionary woman | crowd | church, crowds | An American missionary wife of the 1890s, dark high-necked dress, bonnet. | — |
| Woman in white | crowd | govbuilding | A woman of the 1890s in a white high-necked summer dress and a straw hat. | — |
| Field workers (cn, jp, pt, hw) | crowd + 1 P image | sugar, pineapple | Plantation labourers of the 1890s: a Chinese worker in a dark blue jacket and wide straw hat; a Japanese worker in a light cotton jacket and headcloth; a Portuguese worker in shirt and waistcoat; a Native Hawaiian worker in shirt and light trousers. Respectful, working figures. | cutting cane with a knife (two drawings); bending to pick; carrying a bundle |
| Luna (overseer) | crowd | sugar | A plantation overseer of the 1890s, white shirt, light jacket, wide-brimmed hat, on foot. | — |

Priority order: (1) the four pitchroom heroes, because they're featured close; (2) guard, marine, seaman, lieutenant; (3) dock worker; (4) the crowd and field sheets.

Save each sheet to `tests/lookdev/assets/sprites/<character>/src/`, cut it with `cut_sprites.py`, write the `set.json`, and add a line to `SPRITE_SETS` in `render/cards_hook.py`.

## Set work per the look bible (after the cast)

1. Textures and haze. The old scenes finish through `ep1/blender/look.py` in Blender 4.1. Port the lookdev `add_texture` kinds (wood, plaster, weave, stripes) into its `finish()` with 4.1 node names, so every scene gets grain, plaster and cloth without editing each one.
2. Fix the QA candidates in the table, then re-run `redo_preview.py <script>` until each scene's floating list is clear.
3. QA tooling follow-up: filter interpenetration to what the shot's camera can see. It isn't needed for the interiors, but architecture-heavy sets (harbor, landing, coldopen) are too noisy without it.
4. Switch `run_all.py` to pass the hook with `CARDS=1`, then render for real.
