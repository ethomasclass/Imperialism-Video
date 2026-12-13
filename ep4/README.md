# Ep 4 "America's Backyard": the Blender code

The 3D sets of Ep 4, the series finale. Blender 4.1, EEVEE legacy. Every scene loads in this order:
`render/utf8.py`, `ep3/blender/look_v2.py`, `render/cards_hook.py`, then the scene file. The runners do this for you.

- Project docs (specs, status, the cut): `C:\15minhistorystyle\projects\American_Imperialism\ep4\` (P). Each set has
  `P\ep4\scenes\<set>_BUILDSPEC.md` and `<set>_STATUS.md`; its build log is `ep4/blender/NOTES_<set>.md` here.
- Lessons and rules: `P\ep4\LESSONS_EP4.md`, `P\PRODUCTION_PLAYBOOK.md`. Reusable kits: `P\ep4\SERIES_WRAP.md`.

## Rules
- **One Blender at a time.** The runners take `C:\15minhistory_renders\ep4\BLENDER.lock` with an atomic create, hold
  it for one shot, and remove it on exit. If you start Blender any other way, take the lock first. Never delete another
  agent's lock unless its PID is dead and no `blender.exe` runs. (`set11.sh` is older: it only waits for blender.exe;
  `set11_final.sh` takes the lock itself.)
- **Outputs never go in git, and never on D:.**
  - Frames: `tests/ep4_preview/<set>/` (previews) and `tests/ep4_final/<set>/` (finals), deleted once ffprobe confirms
    the mp4. Not committed.
  - Previews and contact sheets: `C:\15minhistory_renders\ep4\previews\<set>\`.
  - Finals: `C:\15minhistory_renders\ep4\finals\<clip>_1080.mp4` (logs `finals\*_final.log`, `finals_all.log`).
  - The master: `C:\15minhistory_renders\ep4\master\` (built in P by `draft_cut4.py`, `sfx_bed4.py`, `mix4.py`).
- Do not edit the shared kits (`render/cards_hook.py`, `ep3/blender/look_v2.py`, `ep4/blender/set11_kit.py`,
  `ep4/blender/vehicles_kit.py`, `landing_kit.py`): copy what you need into your own file.
- The runners stop under about 8-9 GB free on C:.

## Preview a set
| Sets | Preview one shot | Rounds |
|---|---|---|
| 1, 4/5, 6, 11 | `sh ep4/tools/set01.sh <cam> still\|move [scale]` (same for `set04.sh`, `set06.sh`, `set11.sh`) | `set01_stills.sh` (stills + contact sheet), `set01_moves.sh` (50 % mp4s); same names for 04, 06, 11 |
| 2, 3 | `sh ep4/tools/set02.sh <cam> still\|move 50` (and `set03.sh`) | `python ep4/tools/set23_run.py stills set02 [round] [shots]`, `... moves set02 [shots]` |
| 6b, 9 | `sh ep4/tools/set06b.sh <cam> ...` (and `set09.sh`) | `SET=set09 SHOTS="s09_01 ..." sh ep4/tools/set06b_stills.sh`, `SET=set09 sh ep4/tools/set06b_moves.sh` |
| 7, 8, 10 | `sh ep4/tools/landing.sh set07 "s07_01 s07_02" still\|move [scale]` | `landing_contact.py` (sheet + values), `landing_strip.py` (frame strips) |

Stills are the first and last body frame of each shot at 50 %, 32 samples. Motion previews are 50 %, 24 fps.

## Render finals
- Only after the cut is approved. `sh ep4/tools/finals_all.sh` runs set11, set01, set02, set03, set04, set06, set06b,
  set07, set08, set10 one after another (resumable: run it again if it stops). SET 9: `sh ep4/tools/set09_final.sh`.
- One set: `sh ep4/tools/<set>_final.sh`; a subset: `SHOTS="s06_02 s06_03" sh ep4/tools/set06_final.sh`.
- Each writes 1920x1080, 24 fps, H.264 crf 15, yuv420p, with 1 s handles; skips clips whose mp4 has the right frame
  count; keeps one clip's frames on disk at a time.
- Body in/out of every clip, the words under it and the holds it needs: `P\ep4\build\clips3d.md`.

## Set files (`ep4/blender/`)
| File | What it is |
|---|---|
| `set01_magellan.py` | SET 1: USS *Oregon* in the Strait of Magellan, April 1898 (bow, stokehold, lookout); log `NOTES_set01.md` |
| `set01_ship.py` | SET 1 module: the *Oregon* in white and buff |
| `set01_strait.py` | SET 1 module: the Strait's terrain, designed sky, sea, weather; SET 6b's last shot reuses it |
| `set01_edit.py` | SET 1 timings |
| `set02_havana.py` | SET 2: Havana, May 20, 1902, the flags change over the plaza; log `NOTES_set02.md` |
| `set02_edit.py` | SET 2 timings from the recorded narration |
| `set03_colon.py` | SET 3: Colón, night of Nov 3, 1903, the searchlight; log `NOTES_set03.md` |
| `set03_edit.py` | SET 3 timings |
| `set23_base.py`, `set23_kit.py` | Shared base and kit for SETs 2 and 3 (scene, camera, sky, clouds, cloth, people, render loop) |
| `set04_culebra.py` | SET 4/5: the Culebra Cut, the pay car and the two towns; log `NOTES_set04.md` |
| `set04_r4.py`, `set04_r5.py` | SET 4/5 round 4 and 5 overrides (exec'd after the base) |
| `set04_edit.py` | SET 4/5 timings |
| `set06_locks.py` | SET 6: Miraflores Locks, 1914 and 1999; log `NOTES_set06.md` (`R1=1` renders round 1) |
| `set06_r2.py`, `set06_shots2.py`, `set06_mules.py`, `set06_kit.py` | SET 6 round 2: overrides, the restaged shots, mules rebuilt from photos, kit functions copied from the landing kit |
| `set06_edit.py` | SET 6 timings |
| `set06b_fleet.py` | SET 6b: the Great White Fleet, Hampton Roads 1907 and the Strait 1908; log `NOTES_set06b.md` |
| `set06b_edit.py` | SET 6b timings |
| `set07_corinto.py` | SET 7: Corinto, Nicaragua, 1912; log `NOTES_set07.md` (also documents the landing kit) |
| `set08_veracruz.py` | SET 8: Veracruz, April 21, 1914; log `NOTES_set08.md` |
| `set10_bizoton.py` | SET 10: Bizoton, Haiti, July 28, 1915, pink dusk; log `NOTES_set10.md` |
| `set07_edit.py`, `set08_edit.py`, `set10_edit.py` | Timings for the landing sets |
| `landing_kit.py`, `landing_build.py`, `landing_people.py` | The landing kit (SETs 7, 8, 10): sky and cumulus, sea, smoke, camera; land, palms, houses, boats, warships; Marines and bluejackets as cards, render settings |
| `set09_desert.py` | SET 9: the Chihuahua desert, 1916, Pershing's column and the JN-3; log `NOTES_set09.md` |
| `set09_edit.py` | SET 9 timings |
| `set11_haiti.py` | SET 11: Haiti's legislative chamber, June 19, 1917 (cold open and ch 10); log `NOTES_set11.md` |
| `set11_kit.py` | Shared helpers: cards (static, swapping, walking), fcurve baking, the `surf` shader, the decree prop |
| `set11_edit.py` | SET 11 timings |
| `vehicles_kit.py` | Period ships, trains, shovel, mules, truck, biplane, launch; log `NOTES_vehicles.md` |
| `preflight_cam.py` | Pre-flight camera clearance: ray-cast from the lens at the first and last body frame |
| `animatic_set01.py`, `animatic_set04.py`, `animatic_set06.py`, `animatic_set06b.py` (6b and 9), `animatic_set11.py`, `animatic_set23.py` (2 and 3) | Rough animatics: preview mp4s with handles trimmed, in edit order, slugs for missing shots |

## Tools (`ep4/tools/`)
| File | What it is |
|---|---|
| `set01.sh`, `set02.sh`, `set03.sh`, `set04.sh`, `set06.sh`, `set06b.sh`, `set09.sh`, `set11.sh` | Per-set runners: one shot, still or move, at a scale |
| `landing.sh` | Runner for SETs 7, 8, 10 (lock per shot; with `MP4=` it encodes, checks and deletes frames) |
| `set01_stills.sh`, `set04_stills.sh`, `set06_stills.sh`, `set11_stills.sh`, `set06b_stills.sh` | Stills rounds and contact sheets |
| `set01_moves.sh`, `set04_moves.sh`, `set06_moves.sh`, `set11_moves.sh`, `set06b_moves.sh` | Motion previews: encode, ffprobe, delete frames |
| `set06_batch.sh` | Quick test stills of several SET 6 shots |
| `set23_run.py` | SETs 2 and 3: stills, moves and finals batches |
| `set01_final.sh` ... `set11_final.sh`, `set06b_final.sh` (6b and 9) | Finals per set (see above) |
| `finals_all.sh` | All approved sets' finals in a row |
| `landing_animatic.sh` | Animatic for SETs 7, 8, 10 over the narration |
| `set01_contact.py`, `set04_contact.py`, `set06_contact.py`, `set06b_contact.py`, `set11_contact.py`, `landing_contact.py`, `set23_grid.py` | Contact sheets |
| `set01_values.py`, `set04_values.py` | Value check (P2, median, P98, range) |
| `set11_strip.py`, `set23_strip.py`, `landing_strip.py` | Frame strips from an mp4 (walks, motion checks) |
| `set06b_nframes.py`, `set11_nframes.py` | Frame count of a shot from its edit file |
| `vehicles_turntable.sh` | Vehicle kit turntable and the 120 px silhouette sheet |
| `cut_cards_ep4.py`, `cards_spec_ep4.py`, `leg_guide_jobs_ep4.py` | Cut the Flow sprite sheets (Ep 3 cutter) into `tests/lookdev/assets/sprites/c_<id>/` |
| `set11_anchors.py`, `set06_anchors.py`, `set23_anchors.py`, `landing_sprites.py` | Sprite data after a cut: centroid anchors, fist and grip points |
| `officer_grips.py`, `cut_inserts_set11.py`, `cut_inserts_r3.py`, `pen_layers_r3.py` | SET 11 inserts: grips, insert cards, the pen layers |
| `worker_variants.py`, `set09_horses.py`, `set06b_blues.py` | Recoloured sprite variants (shirts, horse coats, winter blues) |
| `set23_flinch.py` | SET 3 flinch cells (so nobody seems to salute) |
| `set09_clean_sheets.py` | SET 9: paint out stray figures on the cavalry sheets before cutting |
| `set02_textures.py`, `set06_textures.py`, `set11_textures.py`, `landing_textures.py` | Textures drawn with Pillow (flags, hulls, tiles, cloud and smoke cards) |
