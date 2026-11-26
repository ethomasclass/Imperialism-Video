# Google Flow agent directions, version 3: three sprites per image

Why version 3: six figures on one line left each about a sixth of the width, and a skirt train or a raised arm is
wider than that, so sprites touched. Now each image holds **three** sprites in wide boxes with empty green gaps
between them. The Queen's set is ten images instead of five.

Attach, in this order:
1. `5_poster_queen_strip.jpg` (the approved character sheet)
2. `6_poster_room_plate.jpg` (a scene from the same production)
3. `TEMPLATE_v3_three_figures.png`
4. `TEMPLATE_v3_three_details.png`

```
You are a character animator making 2D cut-out sprites for a history documentary. Follow these directions exactly.

WHAT TO MAKE
Ten separate images, each 16:9 landscape at the highest resolution available. Each image contains exactly THREE sprites. Make them one at a time, in the order listed under THE TEN IMAGES, and label each result with its code (A1, A2, B1 ...).

REFERENCES
- Attached image 1 is the approved character sheet. Every sprite must be this exact woman: same build, face, hair, gown, colours and drawing style.
- Attached image 2 is a scene from the same production. The sprites must look like they belong in it.
- Attached images 3 and 4 are layout templates.

LAYOUT RULES (the most important part)
1. Use template 3 for images A, B, C and P and template 4 for image D. Each template shows three boxes on flat green with wide empty gaps between them.
2. Draw ONE sprite in each box. The whole sprite, including the skirt's train, raised hands, a chair or a table, must fit INSIDE its box with green visible on all four sides of it.
3. The gaps between the boxes and the margins at the image edges stay completely empty green. Nothing may enter them.
4. If a sprite would not fit inside its box, draw that sprite smaller. Never let it cross the box edge.
5. In images A, B, C and P every figure stands with its feet on the short ground line in its box, and all standing figures in the whole set are drawn at the SAME scale: a standing figure is about 80 percent of the box height.
6. The finished image contains only three sprites on green. Do not draw the boxes, the ground lines, any text, any numbers, or any shadow on the ground.
7. The background is one flat digital green, #00FF00, with no paper grain, texture or shading. No green appears inside any sprite.

THE CHARACTER (identical in all thirty sprites)
Queen Liliʻuokalani of Hawaiʻi in 1893, about 55 years old, exactly as on the character sheet. Short and stout, about five and a half heads tall, broad and rounded through the shoulders, bust and hips, upright and dignified. Grey hair parted in the centre and worn up in a low chignon. A deep plum gown with large leg-of-mutton sleeves puffed at the shoulder and tight to the wrist, a darker plum bodice panel, a high collar with a dusty-blue band, a white lace yoke with a scalloped edge, narrow white lace cuffs, a small gold star brooch at the throat, a floor-length bell skirt with a short train, and the toes of black shoes just showing. A calm, serious face drawn with a few flat shapes. Dignified and respectful: never a caricature, never comic.

THE STYLE (identical in all thirty sprites)
A mid-century travel-poster screen print: flat shapes of solid colour with crisp edges; two or three flat tones per colour for light and shade, lit from the upper left; bold simplified forms; a faint aged-paper grain inside the shapes only. No outlines, no gradients, no airbrushing, no 3D render look. Palette from the character sheet: deep plum and darker plum, cream-white lace, dusty blue, warm brown skin with one shadow tone, greys for the hair, gold for the brooch, koa brown for furniture, black for shoes.

THE TEN IMAGES (left box, middle box, right box)
A1 TURNAROUND, part 1. Standing still, hands clasped in front at the waist: front view | three-quarter front view, body turned toward image-right | pure side view facing image-right.
A2 TURNAROUND, part 2. The same standing pose: three-quarter back view, turned away toward image-right | back view | three-quarter front view, body turned toward image-left.
B1 THREE-QUARTER WALK, frames 1 to 3. Walking toward image-right in three-quarter front view, a slow dignified walk with small steps: contact (one shoe forward under the hem, opposite arm slightly forward) | down (weight sinking onto the front foot) | passing (upright, feet together under her).
B2 THREE-QUARTER WALK, frames 4 to 6, continuing the same cycle so that frame 6 leads back to frame 1: up (rising, pushing off) | contact on the other foot, arms swapped | passing on the other foot.
C1 SIDE WALK, frames 1 to 3. The same walk cycle in pure side view (profile), walking toward image-right, the train trailing toward image-left: contact | down | passing.
C2 SIDE WALK, frames 4 to 6: up | contact on the other foot | passing on the other foot.
P1 POSES, part 1, three-quarter front view: standing with one hand resting forward on a short piece of windowsill at waist height | seated upright on a plain koa-wood chair, writing with a pen at a small koa-wood table | standing, one hand raised palm-out at shoulder height in a calm gesture of refusal.
P2 POSES, part 2, three-quarter front view: standing with head bowed and hands clasped | standing, looking back over her shoulder | standing, reading a sheet of paper held in both hands.
D1 DETAILS, part 1 (template 4; each view large, filling about 70 percent of its box): head and collar, front | head and collar, profile facing image-right | head and collar, three-quarter view.
D2 DETAILS, part 2 (template 4): her two hands clasped, with the lace cuffs | the gold star brooch on the lace yoke and blue collar band | the back of her head showing the chignon.

WALK CYCLE NOTES
In all walk frames her head stays at almost the same height and she is the same size. Each frame is drawn standing in place on its ground line (she does not travel across the image). The skirt swings with each step.

CHECK BEFORE YOU DELIVER EACH IMAGE
- Exactly three sprites, each fully inside its own box area, with clear green between them and around them.
- No boxes, lines, text or ground shadows in the image.
- She matches the character sheet: not taller, slimmer or younger; same colours.
- Standing figures are the same scale as in the earlier images of this set.
If any check fails, redo that image before moving on.
```

## Notes

- You already have usable poses, so if credits are short the priority order is: A1, A2 (turnaround), C1, C2 (side
  walk), B1, B2 (three-quarter walk), P1, P2, then D1, D2.
- If a whole image keeps drifting off-model, resend only that image's line with the best image so far attached and
  the words "match this exactly".
- Save as `flow/in/poster_queen_A1.jpg` ... `poster_queen_D2.jpg`. The cutter slices each image into three equal
  columns and trims to the sprite.
