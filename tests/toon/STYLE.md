# A fresh look: cel-shaded 2.5D

A new start, built from nothing in `queen_room_toon.py` (Blender 5.3). Not a retrofit of the low-poly kit: new shader,
new lines, new way of building the world. The figure is the game-style Queen from `tests/blender_church`, re-skinned.

## The rules

1. **Three tones per colour, no gradients.** Every material is one flat colour shown in shadow (50%), half-tone (74%)
   or lit (100%), chosen by how much sun hits it. One hard sun, a little cool sky fill. That's the whole lighting model,
   so nothing can look "wrong in a realistic way": there is no realism to miss.
2. **Ink lines.** A dark line (`#17120f`, about 2 px at 1080p) on every silhouette, crease and colour boundary.
   Lines are what make flat colour read as drawing rather than as unfinished 3D.
3. **2.5D: the world is layers.** The room is real geometry because the camera moves through it. Everything beyond
   the window is flat cut-outs at different depths (sea, hills, sky, a palm), unlit, so they parallax like a
   multiplane camera and never pick up shading. Sets are built the same way: the space the camera is in is 3D; the
   view out of it is painted layers.
4. **People:** correct anatomy from MakeHuman, decimated, no textures, simple dark eyes, the same three tones and the
   same ink as the set. They look drawn because the set looks drawn.
5. **Colour:** warm cream walls, dark wood, deep green curtains, muted sea and hills. Shadow and light come from the
   tone steps, so colours stay clean (no muddy ambient).

## What it buys

- The standard for a figure drops to "good drawing": proportions and a clear silhouette. No likeness, no skin, no
  cloth sim.
- Sets get faster: boxes and flat shapes with an outline read as finished. Detail is a line, not a model.
- The style is a statement (an illustrated history book) and consistent with the desk and card pieces, which are
  already flat graphics.

## What it costs

- Every set needs the same light rule: one low sun through one opening for the lit tone, and a small hard area
  light in that opening for the half-tone on whatever faces it; sky fill kept low so everything else sits in the
  shadow tone. The first renders looked like a colouring book because the fill was doing all the lighting and the
  sun's patch was hidden behind the bed. Soft lights are out: a penumbra turns the flat tones back into a gradient.
- Freestyle lines add a few seconds a frame and can flicker on tiny geometry; keep small detail out of the models.
- The cold-open palace exterior, the harbour and the landing need rebuilding in layers, not just re-shading.
