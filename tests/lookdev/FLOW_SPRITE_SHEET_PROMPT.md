# Google Flow prompt: a sprite sheet of the Queen

Attach `flow/refs/1_style_reference.jpg` (the channel style) and, if you have one, the best still of her from the
3D build, so the sheet matches. Ask for the sheet twice; keep the one whose frames are most consistent with each other.

## Prompt (paste whole)

```
You are a character animator making a 2D sprite sheet for a history documentary. Create ONE image in 16:9 landscape at the highest resolution available: a sprite sheet of a single character drawn 24 times in a clean grid of 4 rows and 6 columns, every cell the same size, on a completely flat pure green background (#00FF00). Nothing overlaps a cell border, nothing is cut off, no text, no labels, no numbers, no frame lines, no shadows on the ground, no gradients.

THE CHARACTER, identical in every cell: Queen Liliʻuokalani of Hawaiʻi in 1893, about 55 years old. Stout and broad through the shoulders and hips, upright, dignified, about six heads tall. Dark hair going grey, worn up in a low chignon at the back. A near-black plum gown (#2B2630) with a high standing white lace collar, leg-of-mutton sleeves puffed at the shoulder and tight to the wrist, narrow white lace cuffs, a floor-length bell skirt with a short train, and one small gold star brooch at the throat. No feathers, no tiara, no sash, no jewellery beyond the brooch. Her face is simplified: two small dark eyes and a calm straight mouth, no other features. Not realistic, not a caricature, not a likeness of a specific person.

STYLE, identical in every cell: a stylised low-poly 3D character built from flat faceted planes like folded paper, each plane one flat colour, lit from the upper left so the lit planes are lighter and the shade planes darker. Matte, clean, no outlines, no texture, no gradients, no background objects. Colours from this palette only: skin warm brown #8A6143, gown #2B2630, lace #EBE4D3, hair #36302C, brooch gold #DFB43A.

THE 24 CELLS, left to right, top to bottom:
Row 1, TURNAROUND, standing with hands clasped at the waist, feet together: (1) front view, (2) three-quarter front from her left, (3) left side view, (4) three-quarter back from her left, (5) back view, (6) three-quarter front from her right.
Row 2, WALK CYCLE seen from her left side, eight frames of one full step cycle in order, as (7) to (12) plus continue the cycle: contact, down, passing, up, contact on the other foot, down; arms swinging gently; the skirt hem swinging with the stride; feet never leaving a common ground line.
Row 3, POSES, three-quarter front view: (13) standing at a window with her left hand resting forward on a sill at waist height, (14) seated upright on a plain chair writing at a small table, (15) standing with one hand raised in a calm gesture of refusal, (16) standing with head bowed, hands clasped, (17) turning to look over her right shoulder, (18) walking toward the viewer, front view, mid-step.
Row 4, DETAILS, each large and centred: (19) the head alone, front, (20) the head alone, left profile, (21) the head alone, three-quarter, (22) her two hands clasped, (23) the gold brooch on the lace collar, (24) the chignon from behind.

Keep her the same height in all standing cells and the heads the same size in the detail cells. Keep the palette, the facet style and the lighting direction identical across all 24 cells.
```

## After it comes back

- Save as `flow/in/s5_queen_sprites.jpg`. Lift the cells off the green with `tools/flow_prep.py` (it already keys
  `#00FF00`), one PNG per cell.
- Rows 1 and 4 are **reference** for the 3D build (proportions, hair, collar). Row 2 is a **2D cut-out walk** usable
  directly in a set as a billboard figure. Row 3 gives the poses the series needs most.
- If a sheet comes back with inconsistent cells, ask for the row alone ("Create ONE image ... a strip of 6 cells
  in one row ...") with the same character and style paragraphs; strips are more consistent than grids.
