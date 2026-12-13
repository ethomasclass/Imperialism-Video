# Ep 4 vehicle and ship kit: log

Files: `ep4/blender/vehicles_kit.py` (the kit and its own turntable), `ep4/tools/vehicles_turntable.sh` (runner, contact
sheet with the 120 px silhouette test). Nothing committed. Dec 4, 2026.

## STATE (Dec 7, 2026): the kit runs; all 12 models render; rigs checked
- `sh ep4/tools/vehicles_turntable.sh all 50` runs clean (14 rows: 12 models, the White truck, a 4-ship fleet of instances).
  Sheet: `C:/15minhistory_renders/ep4/previews/vehicles/vehicles_contact.jpg` (3/4, side, detail, 120 px silhouette);
minhistory_renders\ep4\previewsehiclesehicles_contact.jpg` (3/4, side, detail, 120 px silhouette);
  singles `<name>_34|side|detail.jpg`, `<name>_sil120.png`; rig strip `vehicles_rigs.jpg`.
- Every model reads from its 120 px silhouette (looked at all 14). Weakest: the mule (two cabs and a drum: it is what
  the thing looks like, but it is the least distinctive shape) and the dirt car on its own.
- Next: none required. Optional polish in "Still weak" below.

## Loading
The kit goes into its OWN namespace (its `box` / `cyl` names would clash with `set11_kit`):
```python
VK = {'__name__': 'vehicles_kit'}
exec(compile(open(os.path.join(HERE, 'vehicles_kit.py'), encoding='utf-8').read(), 'vehicles_kit.py', 'exec'), VK)
ship = VK['connecticut']('bb1', loc=(0, 0, 0), yaw=0.0)
```
- Metres, z up, **forward = +X**, port = +Y. Set 4 runs its trains along +Y: give the root `yaw=pi/2`.
- Every function returns one root empty. `VK['info'](root)` is a dict of handles: object names and points in the
  root's space (funnel tops, stack, bridge, seats, fairleads ...). `VK['world_pt'](root, p)` turns a point into world space.
- Materials are made per call (`vk_<name>_<key>`), so each vehicle owns its copies; `wear=0..1` scales rust, soot and
  chipped paint; `over={'hull': '#rrggbb'}` (or a dict of `vmat` arguments, or another key's name) recolours a part.
- Texture pass (`vmat`, object space, so it travels with the machine): per-face tone steps, blotches, plate seams with
  rivet dots, planks and grain, chipped paint, rust and soot streaks, a grime band. Hero machines also carry real
  rivet rows (`Part.rivets`, `ring_rivets`).
- `set_collection(c)` builds into a collection instead of the scene.

## The models
| function | what | origin | key parameters |
|---|---|---|---|
| `connecticut` | Connecticut class, Dec 1907: 139.1 x 23.4 m, white and buff, 3 funnels, pole masts, 12-inch turrets, 8-inch wing turrets, 7-inch casemates, ram bow with gilt scroll | amidships, waterline | `scheme` white/grey, `funnels` 3/2, `flags`, `jack`, `smoke`, `train=(fore, aft)`, `detail` 1/0, `dressed`, `wind` |
| `oregon` | USS Oregon 1898, Indiana class: 107 x 21.1 m, low freeboard, round 13-inch and 8-inch turrets, 2 funnels, one military mast | same | `scheme` grey / grey_buff / white, `mainmast`, `dodger` (False = open bridge rails, no canvas; SET 1's bridge-wing shot) |
| `nashville` | Gunboat, 71.2 m, two tall thin funnels, raked masts, 4-inch guns | same | `scheme` white/grey, `light` (spot watts), `beam` (visible cone length), `sl_yaw`, `sl_tilt` |
| `ancon` | SS Ancon 1902/1914: 149 x 17.7 m, black hull, white houses, one tall funnel, two masts with derricks | same | `dressed` (signal flags), `flags`, `smoke` |
| `locomotive` | ICC / Panama RR 2-6-0 Mogul and tender | middle driving axle, rail top | `number`, `road`, `gauge` (1.524), `tender`, `cab` colour, `crew`, `smoke`, `dist` |
| `dirt_car` | Lidgerwood flat, one high side | car centre, rail top | `load` 0..1, `side` +1/-1, `aprons` |
| `dirt_train` | loco + n cars on straight track | as the loco | `cars`, `loads` |
| `steam_shovel` | Bucyrus 95-ton | car centre line, rail top; swing axis at x 3.4 | `swing`, `stick`, `crowd`, `door`, `fill`, `house`, `crew`, `number` |
| `mule`, `mule_track` | GE towing locomotive 1914 and its rack track | centre, rail top | `number`, `colour`, `crew`; track `length`, `slab` |
| `jn3` | Curtiss JN-3, 1st Aero Squadron 1916 | ground under the CG (`flying=True`: the CG) | `flying`, `number`, `star`, `crew`, `prop` blades/disc/both |
| `army_truck` | Jeffery Quad or White 1.5-ton | ground, mid-wheelbase | `make`, `canvas`, `load`, `driver`, `number`, `colour` |
| `panamax` | 1990s container ship, 289.5 x 32.2 m | amidships, waterline | `flag_kind` panama/us/none, `hull`, `load`, `seed` |
| `launch` | 40-ft navy steam launch 1912 | amidships, waterline | `crew` (seated), `kind` marines/sailors, `awning` |
| `track` | a straight length of construction track | centre, rail top | `length`, `gauge` |

## Rigs
- `instance(root, 'bb2', loc, yaw, skip=('smoke',))`: a light copy sharing meshes and materials. The fleet: build
  one `connecticut` (and perhaps a `funnels=2` one), instance the other fifteen; `detail=0` for far ships.
- `roll(root, metres, frame=None)`: wheels of any wheeled model, and the loco's side rods, main rods and crossheads;
  `roll_keys(root, frames, dist_fn)` keys it. `info(root)['stack']` is where smoke starts.
- `shovel_pose(root, swing, stick, crowd, door, fill, frame=None)`: degrees; stick = degrees below horizontal (90 hangs
  down); returns the dipper mouth in root space. `shovel_cycle(root, f0, side=90)` keys a whole dig, swing, dump, return.
- `spin(info['prop'], rpm)` for the JN-3; `info['airframe']` is the empty to bank and pitch.
- Turrets are objects (`info['turrets']`, `rotation_euler.z`). Nashville's searchlight: `info['searchlight']`,
  `rotation_euler = (0, -tilt, yaw)`.
- Flags carry a Wave modifier (they move with the frame number). **Smoke and steam are soft camera-facing cards**
  (`soft_puffs`, `soft_mat`; `info['smoke']` is an empty whose children are the cards, each with `ob.color` alpha). They
  track the scene camera: **call `VK['face_camera'](cam)` after the camera exists.** Static; sets with their own puff
  streams pass `smoke=0` and start from the funnel / stack points (SET 1 does).
- `cable_between(name, mats, parent, a, b, sag)`: the mule's tow line from `info['fairlead_p']`.

## What each set should use
- **Set 1 Magellan (as built Dec 7):** `oregon('oregon', scheme='white', smoke=0, wear=0.8, train=(10, -6), wind=(-1, 0.04), dodger=...)`; the set makes its own smoke streams from `vk['funnels']` and pitches the root. Handles added for it: `top_lower`, `top_upper`, `Z1`, `Z2`.
- **Set 2 Havana (harbour reprise):** a far `oregon(scheme='white')` or `nashville`; `launch` for harbour traffic.
- **Set 3 Colon, night:** `nashville(scheme='white', light=..., beam=...)`, key `info['searchlight']`; a `locomotive`
  with a few cars on the waterfront (the train that won't carry them).
- **Set 4 Culebra:** `locomotive` / `dirt_train` (root yaw pi/2 for its +Y tracks), `dirt_car(side=...)` with the open
  side toward the dump, `steam_shovel` + `shovel_cycle`. The kit's 5 ft gauge is 1.524; set04's own track is narrower
  (half-gauge 0.72), so pass `gauge=1.44` there or rebuild the rails with `track()`.
- **Set 6 Miraflores:** `ancon(dressed=True)`, `mule` x4-6 on `mule_track`, `cable_between` for tow lines;
  1999 reprise: `panamax(flag_kind='panama')` (294 m just fits the 305 m chamber), modern mules are NOT built.
- **Set 6b the fleet:** `connecticut` + `instance` x15, 400 m apart; yacht not built (use `nashville(scheme='white')`
  as a stand-in for the Mayflower only if far).
- **Sets 7, 8, 10 (Corinto, Veracruz, Port-au-Prince):** `launch(kind='marines' | 'sailors')`, a far `connecticut`
  (`scheme='grey'` after 1909) or `nashville` as the warship offshore; Corinto's train: `locomotive(road='F. C. N.')`.
- **Set 9 the desert:** `army_truck` (mix `make`, `canvas`), `jn3(flying=True)` + `spin`.

## Accuracy sources and doubts
- Dimensions from the standard references (Conway's / DANFS figures as remembered, not re-checked online today):
  Connecticut 456 ft 4 in x 76 ft 10 in; Oregon 351 ft x 69 ft 3 in; Nashville 233 ft 8 in x 38 ft; Ancon 489 ft 6 in x
  58 ft; JN-3 span 43 ft 10 in, length 27 ft 4 in; mule 32 ft 2 in; Bucyrus 95-ton with a 5-yard dipper.
- Plates: `sv_connecticut_1907`, `sv_oregon_1898`, `sv_ancon_1914`, `sv_jn3_1916`, `sv_container_1999`,
  `c_miraflores_1914`, `c_culebra_cut_1912`. Photos: `ch01_uss_oregon_new_york_1898`, `ch04_uss_nashville_gunboat_1898book`,
  `ch04_roosevelt_at_steam_shovel_culebra_1906_stereo`, `ch07_columbus_nm_truck_train_1916`, `ch04_ss_ancon_*`.
- **Departures from the plates (on purpose):** Connecticut has the four 8-inch wing turrets the plate leaves out, and
  the citadel between them is white (the plate paints it buff: `over={'citadel': 'buff'}` gives the plate). Oregon has
  ONE military mast (the 1898 photo), not the plate's two (`mainmast=True` adds it). Freeboards and funnel / mast
  heights follow the ships, which are lower than the plates draw them.
- **Doubts:** (1) Oregon's colour in April 1898: the plate is grey; she may still have been white and buff at the
  Strait (`scheme='white'`). (2) The ICC dirt-train engine is built as a 2-6-0 Mogul with a straight stack and Stephenson
  (hidden) valve gear; set04's first engine was a 4-4-0 with a balloon stack. (3) Nashville in Nov 1903 is assumed
  white and buff; funnel proportions are from the 1898 illustration. (4) Ancon's funnel is plain black as on the plate;
  the Panama Railroad line's funnel colour is not confirmed. (5) The mule's centre section (drum and fairleads) is from
  memory of GE photos; the wheel arrangement is hidden behind the skirt. (6) Jeffery Quad right-hand drive is assumed.
  (7) JN-3 metal nose and struts are blue-grey after the plate (real struts were varnished spruce); the red rudder star
  and "S.C. 43" are from descriptions of the 1916 squadron. (8) The flag has 46 stars in 1907, 45 in 1898, 48 in
  1912-14 (drawn as dots).

## Likely faults to look for on the first contact sheet
- Face winding on open sheets (flags, canvas, strakes) is left to `recalc_face_normals`; EEVEE shades both sides.
- `vmat` rivet dots and plate seams pick their plane from the object-space normal: check curved boilers and turrets.
- Hull ends: the stem and stern close on the centre line with zero-width faces; look for cracks at the ram.
- The shovel's cable is one stretched box re-aimed by `shovel_pose`; check it meets the bail at extreme poses.
- Text (`label`) uses Georgia Bold from C:/Windows/Fonts; check the facing on both sides.
- look_v2 `grade` + `key` are on for the turntable; the silhouette pass uses a black material override on a
  transparent film (if `grade` drops the alpha, run the sil view with `LOOK_V2=`).

## Rounds
- **r1 (Dec 7), first run:** `launch,loco 50` then `all 50` ran with no errors at all. Faults seen on the sheet: smoke and
  steam were clusters of faceted balls (against the series rule, and they swamped the silhouettes); the *Oregon*'s funnels,
  fighting tops and 13-inch turrets were too small against the 1898 photo; the *Ancon*'s funnel was short against the plate.
- **r2 (Dec 7), fixes:**
  - Smoke / steam -> soft cards (`soft_mat`, `soft_puffs`, `_puff_line`, `face_camera`); `plume()` and the ships' funnel
    smoke both use them. The silhouette view hides them. Two bugs fixed on the way: a purged cached material
    (`ReferenceError` on the second model) and coplanar cards z-fighting in the exact side view (`show_transparent_back`).
  - *Oregon*: funnels to 22.4 m (r 1.9, closer together), cowls bigger, mast to 36 m with tops at 20.4 m (r 2.5) and
    26.2 m (r 2.1), 13-inch turrets 9.6 m across with 8.8 m barrels. New handles: `top_lower`, `top_upper`
    (`[x, y, floor z, radius, wall height]`), `Z1`, `Z2`.
  - *Ancon*: funnel top 31 m (was 27.5), r 2.15.
- **Rigs (Dec 7), `vehicles_rigs.jpg`:** `roll()` on the loco at six points of one wheel turn: side rods stay on the crank
  pins, the main rod angle and the crosshead travel (0.6 m = 2 x crank) follow, the two sides are quartered (90 degrees);
  `shovel_cycle()` runs dig, swing, dump, return in 110 frames and the hoist line stays on the dipper; `spin()` turns
  the JN-3 prop 300 degrees a frame at 1200 rpm (it strobes: use `prop='disc'` or `'both'` in shots).

## Still weak / not done
- People in the kit (`crew`, the launch's Marines, drivers) are blocky 3D figures. The series uses flat card people:
  pass `crew=0` / `driver=False` and stand cards in the seats (`info` has the seat points) wherever they are near the lens.
- The mule's silhouette is generic; the JN-3's wings are thin slabs with no ribs; the loco's cab is a little low.
- Motion was checked as six-pose strips, not as rendered clips.
- The turntable's own lighting is neutral; no set has used a kit model in its own light yet except SET 1 (the *Oregon*).
