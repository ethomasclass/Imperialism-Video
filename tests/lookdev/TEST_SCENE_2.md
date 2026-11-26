# Test scene 2: the landing (January 16, 1893)

Why this one: it stresses everything the Queen's room didn't. Many figures at once (a column of Marines), identical
sprites repeated, cards at several depths in the big palace set, figures seen from a high angle, and the Queen as a
small figure at her window above them. If cards hold up here, they hold up anywhere in the series.

## The shot plan (three stills, one clip)

1. **The column.** Golden hour, the palace facade (the hero set) behind. A column of Marines marches along the drive
   from right to left, rifles shouldered, an officer at the head, two sailors with a Gatling at the rear. Camera low on
   the lawn, 35 mm, the column passing close, the palace towers above. Tests: repeated walk cards in a column, cards
   overlapping, long shadows from cards.
2. **From her window.** The same column from the upstairs corner window, high and small on the drive, the palms
   between. Tests: cards at distance under a wide set; the 2.5D layers beyond the lawn.
3. **The Queen watching.** Back on the lanai: her card at the balustrade, three-quarter back, the column below.
   Tests: two sprite sheets in one frame at different scales.
4. **Clip (6 s).** The column marching, camera tracking with it, the drum cadence from the SFX plan.

Set pieces reused: the palace (built), the drive, the flagpole, the lawn and shrubs. New set work: none.

## Sprite sheets needed

Three sheets, same template (`assets/sprites/TEMPLATE_sprite_sheet.png`), same style paragraph as the Queen's:

**A. U.S. Marine, 1893 landing party.** From the photographs of the *Boston*'s men ashore: dark blue undress blouse,
light blue trousers with a stripe, white summer helmet, leggings, a Springfield rifle at the shoulder, a cartridge
belt. Rows: turnaround; walk cycle *marching* (the rifle on the right shoulder, left arm swinging, a measured
cadence); poses: at attention, at ease, port arms, kneeling, running, saluting; details: head front, head profile,
helmet, the rifle, the belt, boots.

**B. Sailor, 1893 (the *Boston*'s bluejackets).** White summer uniform with a blue collar, flat cap, leggings,
rifle. Same rows; poses: hauling a line, pushing the Gatling carriage, standing guard, cheering, seated on a crate,
carrying a crate.

**C. Naval officer (Lt. Cdr. Swinburne, the landing force's commander).** Dark blue frock coat, cap, sword at the hip,
white gloves. Same rows; poses: pointing ahead, reading orders, saluting, hand on sword, standing with hands behind
back, walking toward the viewer. Face simplified, no likeness.

Later sheets on the same template: John L. Stevens (frock coat, white beard, top hat), Sanford Dole (tall, the long
beard), the Committee of Safety as a group sheet, Hawaiian men and women of Honolulu (for the petition scenes), a
planter in a white suit, Kalākaua (Ep 1 flashback, ceremonial), McKinley and Cleveland (the Washington scenes).

## Prompt for sheet A (paste whole; attach the template, the style reference, the Queen's finished sheet)

```
You are a character animator making a 2D sprite sheet for a history documentary. Use the attached template image for the LAYOUT ONLY: the same 4 rows of 6 cells on a flat pure green background (#00FF00), the same cell sizes, a figure standing on the same ground line in each cell of rows 1 to 3. Do not draw the template's labels, boxes or lines. Nothing overlaps a cell border, nothing is cut off, no text, no shadows on the ground, no gradients.

THE CHARACTER, identical in every cell: a United States Marine of the landing party from the USS Boston in Honolulu, January 1893. A young man, average build, upright military bearing. Dark blue wool undress blouse buttoned to the collar, light blue trousers with a narrow red stripe, canvas leggings over black shoes, a white summer helmet, a leather cartridge belt, a long bolt-action rifle with a brown wooden stock carried on his right shoulder. Face simplified: two small dark eyes and a straight mouth, a short moustache, no other features. Not a specific real person.

STYLE, identical in every cell, matching the attached Queen sheet exactly: a stylised low-poly 3D character built from flat faceted planes like folded paper, each plane one flat colour, lit from the upper left. Matte, clean, no outlines, no texture, no gradients, no background objects. Palette: skin warm tan #B98A66, blouse #26324A, trousers #8FA3B8, stripe #8F3B2E, helmet #ECE4D0, leather #5A4130, rifle wood #8A5A35, metal #666D74.

THE 24 CELLS, left to right, top to bottom:
Row 1, TURNAROUND, standing at attention with the rifle at his right side: (1) front, (2) three-quarter front from his left, (3) left side, (4) three-quarter back from his left, (5) back, (6) three-quarter front from his right.
Row 2, MARCH CYCLE from his left side, six frames of one full cycle in order: contact, down, passing, up, contact on the other foot, down; the rifle steady on the right shoulder, the left arm swinging, a measured parade cadence, feet on the ground line.
Row 3, POSES, three-quarter front: (13) at attention, (14) at ease with the rifle butt on the ground, (15) port arms (rifle held diagonally across the chest), (16) kneeling on one knee with the rifle, (17) running with the rifle, (18) saluting with the rifle at his side.
Row 4, DETAILS, large and centred: (19) the head with helmet, front, (20) the head, left profile, (21) the helmet alone, (22) the rifle alone, horizontal, (23) the cartridge belt and buckle, (24) the boots and leggings.

Keep him the same height in all standing cells and the heads the same size in the detail cells. Keep the palette, the facet style and the lighting direction identical across all 24 cells.
```

For sheets B and C, swap the CHARACTER paragraph and rows 3 and 4 as listed above; keep everything else word for word.

## What the kit needs for this scene (mine, after the sheets arrive)

- `cut_sprites.py` promoted into the kit, with the template's fixed grid so cells cut by position, not by guessing.
- A `column()` helper: N cards on a path, each offset in the cycle so the ranks step together, all facing the camera.
- Angle swapping: pick the turnaround cell nearest the camera's bearing, per card, per frame.
- Rifle and helmet details are only references; cards carry them already.
