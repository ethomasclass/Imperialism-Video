# Look-dev log (look_v2.py)

Audit: `ep3/LOOKDEV_AUDIT.md` in the style repo. Sheets: `tests/ep3_preview/lookdev/ab_<shot>.jpg`, copied to
`C:\15minhistory_renders\ep3\previews\lookdev\`.

## Dec 1, 2026
- **Module:** `ep3/blender/look_v2.py`. Loaded with `--python` BEFORE `render/cards_hook.py`; it wraps
  `bpy.ops.render.render` inside the hook's wrapper, so it runs after the cards are swapped in. With `LOOK_V2` unset the
  render call passes straight through. No shared file was edited (`cards_hook.py`, `look.py` and the scene scripts are
  untouched).
- **Switches:** `cardlight, levels, rim, contact, fgdark, key, grade, paper`. `LOOK_V2=all` is the adopted set:
  `cardlight, levels, rim, contact, grade`.
- **A/B runner:** `tests/ep3_preview/lookdev/ab.sh <scene> <cam> <frame> <shot> [variants]`, then
  `sheet.py <shot dir> <out.jpg> <title>` (`CROP=x,y,w,h` adds the detail row). `LOOK_V2_AB=1` renders the untouched
  base first, then installs the nodes and renders each switch alone and the adopted set.
- **Shots:** Kawit K2 f66, ch 4-5 CS2 f148, Faneuil B1 f104, Santa Mesa N1 f120 (N1 in place of N4: bigger cards).

### How the card material works
- The v2 nodes are added to the hook's own material (and to scene-built copies with a `sprite` node). The old shader is
  read back through Shader to RGB, so each switch can be shown alone.
- All settings live in one node group, `lv2_globals`; changing a switch sets values, never rebuilds shaders.
- The output is an emission-only Principled, not an Emission node: ch45/ch67 `_dim_cards` sets every Emission's strength.
- Card nodes are only installed when a card switch is on (they cost render time; see the audit's table).

### Tuning rounds
1. **cardlight thresholds:** first pass (0.30 / 0.55 of the sun) put CS2's hero in shade. A card edge-on to the sun
   half-shadows itself in the soft shadow map. Lowered to 0.14 / 0.32 and added a facing test (a card whose visible side
   faces away from the key is in shade).
2. **rim:** 0.012 wide at 0.85 read as a white sticker outline on K2 and CS2. Now 0.008 wide, 35% toward cream, strength
   0.35 by day and 0.6 for interior and night.
3. **key:** ambient saturation 0.42 turned CS2's hull lavender. Reduced to 0.27, hue 0.605; still a taste change, so it
   is out of the default set.
4. **levels / grade ink:** 0.085 made B1's audience slate-blue and milky. Now 0.06.
5. **night:** the first shade tone (0.26, full ambient hue) made N1's sentries pale blue ghosts. Now 0.13 at 70% hue,
   thresholds 0.02 / 0.35, and lamps may sit almost behind a card before it goes to shade. Grade ink x0.45 at night.

### Known gaps
- The rim-alone and key-alone tiles for K2 and CS2 were rendered before the last rim-strength change (0.6, not 0.35).
  The AFTER tiles use the final values.
- `contact` sits flat at the card's foot: wrong on slopes.
- The rim ignores the cross-fade's previous drawing.
- Crowd cost (+2 s per frame on K2 at 50%) is not profiled.
- Interior and night thresholds are absolute light levels tuned on B1 and N1; other interiors may need
  `LOOK_V2_PARAMS='{"thr_interior": [a, b]}'`.
- Nothing was tested in motion.
