# Option 4: draw her first, then generate the mesh

The figure comes from a drawing you approve, the way a studio briefs a character. Steps, with what each needs from you.

## 1. The character sheet (Google Flow)

Attach `flow/refs/1_style_reference.jpg` and the palace plate as usual, then:

```
A character turnaround sheet for a 3D model: ONE woman shown four times in a row on a flat pure green background (#00FF00), front view, three-quarter view, side view, back view, all the same height, feet on the same line, arms held slightly away from the body (an A-pose), no overlap, nothing cut off, no text.

She is a Hawaiian queen in 1893, about 55 years old: stout and broad through the shoulders and hips, upright, dignified. Her hair is dark going grey, worn up in a low chignon. She wears a near-black plum gown with a high standing white lace collar, leg-of-mutton sleeves puffed at the shoulder and tight to the wrist, narrow white lace cuffs, a floor-length bell skirt with a short train, and one small gold star brooch at the throat. No feathers, no tiara, no sash.

STYLE: a stylised low-poly 3D character, built from flat faceted planes like folded paper, each plane one flat colour, lit from the upper left. Simple face: no features except two small dark eyes; no mouth, no nose detail. Not realistic, not a caricature, not a specific real person. Clean, matte, no outlines, no texture, no gradients, no background objects.
```

Ask for it twice and keep the sheet whose silhouette you like. Save it as `flow/in/s4_queen_sheet.jpg`.

## 2. The mesh (an image-to-3D service: Meshy or Tripo, free tiers)

Upload the **front view** (crop it from the sheet). Settings worth choosing where offered: "low poly" or "stylised" style, symmetry on, no texture needed (we colour it ourselves). Export **GLB**. Both services need an account; check their licence page for commercial use before this goes into a published episode.

## 3. The rig (Mixamo, free, Adobe account)

Upload the GLB, place the markers (chin, wrists, elbows, knees, groin), download as FBX with the T-pose and, if you like, their walk. Mixamo's bone names are `mixamorig:Hips`, `mixamorig:Spine`... which map one-to-one onto the names the kit animates by.

## 4. Into the look (mine)

Put the FBX in `tests/lookdev/assets/incoming/` and run `build_queen_import.py` (to be written once there's a file to test on): it decimates to the facet look, recolours to the palette, builds the collar, cuffs and brooch, retargets the kit's walk, and exports the same two GLBs the sets use.
