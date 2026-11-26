# Google Flow sprite prompt, version 2: four strips per character, on the template

The first sheet (24 cells on one image) proved the idea but each figure came back only about 160 px tall. Version 2
asks for **four images per character, one strip each**, drawn onto a strip template. Figures come back about four
times larger, and cells land on a fixed grid so they cut cleanly.

## What to attach to every request

1. The strip template for that request (`flow/refs/TEMPLATE_strip_A_turnaround.png`, `..._B_walk.png`,
   `..._C_poses.png`, `..._D_details.png`).
2. `flow/refs/1_style_reference.jpg` (the channel style).
3. The Queen's first sheet, `flow/in/s5_queen_sprites.jpg`, as the character and style match. For later characters,
   attach the Queen's finished strip A too, so the whole cast shares one look.

## The master prompt (send four times, changing only the STRIP paragraph)

```
You are a character animator making 2D sprites for a history documentary. Create ONE image in 16:9 landscape at the highest resolution available.

LAYOUT: copy the attached green template exactly. It shows one row of six equal cells on a flat pure green background (#00FF00). Draw one sprite centred in each cell, filling about 85 percent of the cell's height. In strips with a ground line, every figure's feet stand on that line. Do NOT draw the template's labels, boxes, ground line or grey placeholder shapes: the final image is only the six sprites on flat pure green. Nothing overlaps into a neighbouring cell, nothing is cut off, no text, no numbers, no shadows on the ground, no gradients, no green anywhere inside the sprites.

THE CHARACTER, identical in every cell and matching the attached character sheet: [CHARACTER PARAGRAPH]

STYLE, identical in every cell and matching the attached references: a stylised low-poly character built from flat faceted planes like folded paper, each plane one flat colour, lit from the upper left so lit planes are lighter and shaded planes darker. Matte and clean: no outlines, no texture, no gradients, no background objects. Use only the palette given in the character paragraph. Keep the character exactly the same height, proportions, colours and level of detail in all six cells.

THIS STRIP: [STRIP PARAGRAPH]
```

## The Queen: character paragraph

```
Queen Liliʻuokalani of Hawaiʻi in 1893, about 55 years old. Stout and broad through the shoulders and hips, upright and dignified, about six heads tall. Dark hair going grey, parted in the centre and worn up in a low chignon at the back of the head. A near-black plum gown (#2B2630) with a high standing white lace collar, leg-of-mutton sleeves puffed at the shoulder and tight from elbow to wrist, narrow white lace cuffs, a floor-length bell skirt with a short train that hides her feet, and one small gold star brooch at the throat. No feathers, tiara, sash or other jewellery. Her face is simplified: two small dark eyes, a simple nose plane and a calm straight mouth. Not realistic, not a caricature, not a likeness of a specific person. Palette: skin warm brown #8A6143, gown #2B2630, lace #EBE4D3, hair #36302C, brooch gold #DFB43A.
```

## The four strip paragraphs

**Strip A, turnaround** (attach `TEMPLATE_strip_A_turnaround.png`):
```
A turnaround of the character standing still in the same neutral pose in every cell: upright, hands clasped in front at the waist. Six views in this order, left to right: (1) front view; (2) three-quarter front view, her body turned to face image-right; (3) pure side view, facing image-right; (4) three-quarter back view, turned away toward image-right; (5) back view; (6) three-quarter front view, her body turned to face image-left. Only the viewing angle changes between cells.
```

**Strip B, walk cycle** (attach `TEMPLATE_strip_B_walk.png`):
```
A walk cycle seen from the side, the character walking toward image-right, six evenly spaced frames of ONE complete stride cycle that loops (frame 6 leads back into frame 1): (1) contact: front foot's hem forward, back hem trailing, arms opposite; (2) down: weight sinking onto the front foot; (3) passing: body upright, legs together under her; (4) up: rising and pushing off; (5) contact on the other foot, arms swapped; (6) passing on the other foot. A slow, dignified walk: small steps, arms swinging only slightly, the long skirt swinging with each step and its train trailing. Her head stays at almost the same height in every frame. Same size and same position in each cell so the frames can be played in place.
```

**Strip C, poses** (attach `TEMPLATE_strip_C_poses.png`):
```
Six acting poses, each in three-quarter front view: (1) standing with her left hand resting forward on a windowsill at waist height (draw only her, not the window); (2) seated upright on a plain wooden chair, writing with a pen at a small wooden table (draw the chair and table); (3) standing, one hand raised palm-out at shoulder height in a calm gesture of refusal; (4) standing with her head bowed and hands clasped; (5) standing, turning to look back over her right shoulder; (6) standing and holding a single sheet of paper in both hands, reading it.
```

**Strip D, details** (attach `TEMPLATE_strip_D_details.png`):
```
Six large detail views, each centred in its cell and filling about 75 percent of the cell: (1) her head and collar, front view; (2) her head and collar, pure profile facing image-right; (3) her head and collar, three-quarter view; (4) her two hands clasped, with the lace cuffs; (5) the gold star brooch on the lace collar; (6) the back of her head showing the chignon.
```

## If a strip comes back wrong

- **Cells inconsistent with each other:** send the same request again with "Match the attached strip exactly" and
  attach the best strip so far.
- **Labels or boxes drawn in:** repeat with the line "The final image contains only six sprites on flat green" moved
  to the very top.
- **Walk frames not a loop:** ask for strip B again and add "Frames 1 and 5 are mirror images of each other in leg
  and arm position; frames 3 and 6 likewise."
- **Too small in the cell:** add "Each sprite is about 900 pixels tall."

## Where they go

Save as `flow/in/queen_A.png`, `queen_B.png`, `queen_C.png`, `queen_D.png`. The cutter slices each strip into six
equal cells by position and trims to the figure. Strip A drives the angle swaps, B the walk, C the acting, D is
reference for close shots.

## Next characters (same master prompt, new character paragraph, their own strip C poses)

The Marine, the sailor and the naval officer for the landing scene: paragraphs and poses are in `TEST_SCENE_2.md`.

---

# Update after the first strips came back (read this first)

**What happened.** The pose strip and the walk strip came back as the same woman: short, stout, grey-haired, which
matches her photographs. The turnaround came back tall and lean with dark hair, because it copied the tall grey
silhouette on the old template, and it kept the template's labels. So: **the pose-sheet design is the Queen.** The
templates are replaced by `TEMPLATE_v2_strip_figures.png` and `TEMPLATE_v2_strip_details.png`: boxes and a ground
line only, no silhouettes, no text.

**Two strips to redo**, each with: the v2 figures template, the style reference, and `queen_C_poses.jpg` as the
character reference (do not attach the tall turnaround).

Add this sentence to the CHARACTER paragraph for both:

```
Match the attached pose sheet exactly: she is short and stout, about five and a half heads tall, broad and rounded through the shoulders, bust and hips, with grey hair darker at the back. Do not make her taller or slimmer than on the pose sheet.
```

**Strip A again, turnaround:** the strip A paragraph as written above, plus:

```
The template's boxes only mark the six cells; they say nothing about her proportions. She fills about 85 percent of the cell height and is much wider than a third of the cell.
```

**Strip B2, a pure side-view walk** (the first walk strip is a good three-quarter walk and is kept; this adds the
side-on one the marching lanes need):

```
A walk cycle in PURE SIDE VIEW (profile), the character walking toward image-right, six evenly spaced frames of one complete stride cycle that loops: (1) contact, (2) down, (3) passing, (4) up, (5) contact on the other foot, (6) passing on the other foot. We see only her right side: one eye, the chignon at the back of her head on the left. A slow, dignified walk, the skirt swinging and its short train trailing behind her (to image-left). Her head stays at almost the same height in every frame.
```

Save as `flow/in/queen_A2.jpg` and `queen_B2.jpg`.
