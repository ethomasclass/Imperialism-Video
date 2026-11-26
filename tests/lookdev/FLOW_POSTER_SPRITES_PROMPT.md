# Google Flow agent prompt: the Queen's full sprite set, travel-poster style (the chosen style)

Attach to the request:
1. `refs/5_poster_queen_strip.jpg` (the style-test strip: THE character and style reference)
2. `refs/6_poster_room_plate.jpg` (the style-test room: the world she must sit in)
3. `refs/TEMPLATE_v2_strip_figures.png` and `refs/TEMPLATE_v2_strip_details.png` (layout only)

```
You are a character animator making 2D cut-out sprites for a history documentary. Make FIVE separate images, each in 16:9 landscape at the highest resolution available: strips A, B, B2, C and D below. Do not combine strips in one image.

REFERENCES: the first attached image is the approved character sheet. Match it EXACTLY: the same woman, the same build, face, hair, gown, colours and drawing style. The second attached image is a scene from the same production; the sprites must look like they belong in it. The green template images show the layout only.

LAYOUT, every strip: one row of six equal cells on a completely flat, pure green background (#00FF00, no paper grain or texture on the green). One sprite centred in each cell, filling about 85 percent of the cell's height. In strips A, B, B2 and C, every figure stands on the same ground line and is drawn at exactly the same scale, so her head is at the same height in every standing cell. Clear green space between neighbours: nothing touches or overlaps the next sprite, and nothing is cut off by the image edge. Do NOT draw the template's boxes or line. No text, no numbers, no ground shadows, no green anywhere inside a sprite.

THE CHARACTER, identical in every cell of every strip: Queen Liliʻuokalani of Hawaiʻi in 1893, about 55 years old, exactly as on the attached character sheet. Short and stout, about five and a half heads tall, broad and rounded through the shoulders, bust and hips, upright and dignified. Grey hair parted in the centre and worn up in a low chignon. A deep plum gown with large leg-of-mutton sleeves puffed at the shoulder and tight to the wrist, a darker plum bodice panel, a high collar with a dusty-blue band, a white lace yoke with a scalloped edge, narrow white lace cuffs, a small gold star brooch at the throat, a floor-length bell skirt with a short train, and the toes of black shoes just showing. A calm, serious face drawn with a few flat shapes. Dignified and respectful: never a caricature, never comic.

STYLE, identical everywhere: a mid-century travel-poster screen print. Flat shapes of solid colour with crisp edges, two or three flat tones per colour for light and shade (light from the upper left), bold simplified forms, a faint aged-paper grain inside the shapes only. No outlines, no gradients, no airbrushing, no 3D render look, no photographic detail. Limited palette taken from the character sheet: deep plum and darker plum, cream-white lace, dusty blue, warm brown skin with one shadow tone, greys for the hair, gold for the brooch, koa brown for furniture, black for shoes.

STRIP A, TURNAROUND: standing still in the same pose in every cell, hands clasped in front at the waist, arms otherwise at rest. (1) front view; (2) three-quarter front, body turned to face image-right; (3) pure side view facing image-right; (4) three-quarter back, turned away toward image-right; (5) back view; (6) three-quarter front, body turned to face image-left. Only the viewing angle changes.

STRIP B, THREE-QUARTER WALK: a walk cycle in three-quarter front view, walking toward image-right. Six evenly spaced frames of ONE complete stride cycle that loops back to frame 1: (1) contact: one shoe forward under the hem, the opposite arm forward; (2) down: weight sinking onto the front foot; (3) passing: upright, feet together under her; (4) up: rising, pushing off; (5) contact on the other foot, arms swapped; (6) passing on the other foot. A slow, dignified walk: small steps, arms swinging only slightly, the skirt swinging and the train trailing behind. Her head stays at almost the same height in every frame, and she is drawn at the same place in each cell so the frames can be played in place.

STRIP B2, SIDE WALK: the same six-frame looping walk cycle in PURE SIDE VIEW (profile), walking toward image-right: we see one eye, the chignon at the back of her head, the train trailing to image-left.

STRIP C, POSES, each in three-quarter front view: (1) standing with one hand resting forward on a short piece of windowsill at waist height (draw only her and the piece of sill); (2) seated upright on a plain koa-wood chair, writing with a pen at a small koa-wood table, as on the character sheet; (3) standing, one hand raised palm-out at shoulder height in a calm gesture of refusal; (4) standing with head bowed and hands clasped; (5) standing, looking back over her shoulder; (6) standing, reading a sheet of paper held in both hands.

STRIP D, DETAILS (each view large, centred in its cell, with clear green between cells): (1) head and collar, front; (2) head and collar, profile facing image-right; (3) head and collar, three-quarter; (4) her two hands clasped, with the lace cuffs; (5) the gold star brooch on the lace yoke and blue collar band; (6) the back of her head showing the chignon.

Before finishing, check every strip against the character sheet: same proportions, same colours, same face. Redo any cell where she has become taller, slimmer or younger, where the figures differ in scale, or where two sprites touch.
```

## If something comes back off
- **Sprites touching or overlapping** (the style test's figures did): add "Leave a gap of clear green at least one tenth of a cell wide between every two sprites" as the first line of LAYOUT.
- **Paper grain on the green:** add "The green background is a single flat digital colour with no noise."
- **A strip drifts from the sheet:** resend just that strip with the best strip so far attached and "match this exactly."

Save as `flow/in/poster_queen_A.jpg`, `_B.jpg`, `_B2.jpg`, `_C.jpg`, `_D.jpg`.
