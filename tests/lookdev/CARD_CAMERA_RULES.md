# Staging and camera rules for 2D card characters in 3D sets

Cards look wrong in a few specific situations. Stage and shoot around those and they read as a deliberate style
(Paper Mario, toy theatre) instead of a shortcut.

## Camera

1. **Keep the camera near eye level.** Height 1.2 to 1.7 m, tilt within about 15 degrees of level. From high above,
   a card is visibly a flat sheet with a sliver of a shadow. For high wide shots (the palace crane, the view from the
   window), figures must be small in frame: under about 1/8 of frame height, where flatness can't be read.
2. **Move the camera along or toward the stage, never around a figure.** Good: slow push-ins, pull-backs, lateral
   tracking (a dolly move alongside a walk). Bad: orbits and arcs past a close figure, which force angle swaps mid-shot.
3. **No more than about 30 degrees of bearing change on a close figure within one shot.** That is one turnaround
   cell. If a shot needs more, cut, or keep the figure small.
4. **Cut instead of turning.** A figure changes facing on a cut or in a 3-frame snap (as in the clip), never a slow
   swivel. Snaps on twos read as animation style; slow swaps read as a glitch.
5. **Long lenses for figures, wide for sets.** 40 to 70 mm for shots that feature a card (less perspective, so the
   flatness hides); 24 to 35 mm for establishing shots where figures are small.
6. **Shallow focus is a friend.** Focus on the card, let the set fall soft behind: it glues the two together.

## Staging (sets)

7. **Build sets like stages.** Each set has one or two "fronts": the directions it's shot from. Action runs across
   the frame (side-on walk cells) or straight toward/away from camera (front and back cells). Diagonal walks use the
   three-quarter cells and are held short.
8. **Walk paths are straight lines on flat floor.** Stairs, slopes and curved paths need cells we don't have. If a
   figure must climb the palace steps, do it in a wide shot or cut around it.
9. **Feet need ground contact.** Every card gets a soft contact shadow under the feet in addition to its cast
   shadow, and walks are stepped at 10 to 12 poses a second with the body moving at the feet's speed, so feet don't
   slide (the kit already works this way).
10. **Give cards something to stand behind and in front of.** A chair, a balustrade, a table edge overlapping the
    card sells depth more than any lighting trick. Sets get foreground pieces on purpose.
11. **Hands on things are cheated.** A card can't grip a real 3D object. Either the object is drawn into the sprite
    (the window pose cell has her sill), or the 3D object sits just in front of the card and the contact is hidden.
12. **Crowds are rows of cards at different depths,** offset in their cycle, slightly varied in scale and tint.
    Never two identical cards side by side in the same frame of the cycle.

## Light

13. **Key light from the camera's side of the card.** Front or three-quarter front light keeps the drawing readable.
    Fully backlit shots (the window) work as near-silhouettes; add a thin rim card or raise the card's own-colour mix.
14. **The sprite's drawn light is upper left.** Keep each set's sun broadly on that side for shots featuring a card,
    or flip the sprite (and note that flipping swaps left and right details, like a rifle shoulder).
15. **Shadows carry the 3D.** Always keep the cast shadow on; it's what makes the figure belong to the room.

## What this changes in the plan

- The cold open's drift toward the Queen: fine (a push-in from behind).
- The crane out of her window to the whole palace: fine (she becomes small as the camera rises).
- The hallway guard: fine (static figure, push-in).
- The Marines' column: shoot side-on with a tracking camera, or high and wide. Not a low orbit.
- The pitch room: seated and standing figures facing the "front" of the set; the camera cuts between the four
  pitchers instead of panning across them close up.
- Anything on stairs or a gangway: wide, or cut.

## The facing kit, and designing shots around it (Nov 25 review)

Ellis's review of the first motion tests: facings read wrong, the Businessman's walk flickered between profile and
looking at camera, the pitchers pointed away from the board, and the marching column looked like it was dancing
toward us while moving away. The causes, and the rules that follow:

16. **Every moving card has exactly three walks, each drawn at ONE fixed angle:** profile walk (`ea1-3`, pure side,
    heading image-right; flipped for image-left), back walk (`fa1-3`, straight away from camera) and the
    three-quarter front walk (`wa/wb`, toward camera). The v3 "side walk" sheets mixed angles frame to frame and are
    retired wherever `ea` exists. Cycles run contact, passing, contact, passing.
17. **A shot uses one walk per figure.** Choose the camera so the path is either across frame (profile walk) or
    straight down the lens (back walk away, front walk toward). The hook picks the walk from the path's bearing to
    camera; a path that sits near a boundary (about 25 degrees off the lens axis, or 23 degrees off square-on)
    flickers between two walks, so stage paths clear of those angles.
18. **Columns, processions and anyone walking away are seen from behind.** If the story needs their faces, shoot
    side-on (a lateral tracking camera) instead, never from in front of a column that's moving away.
19. **Every gesture has a target, and the target sits on the side the hand reaches toward.** A scene sets
    `root['point_at']` (the board, the map, the ship); the hook flips the gesture drawing to reach that way. Stage the
    presenter beside the target, never between the target and the camera, and keep the target in frame.
20. **Facing changes are snaps on a beat, not turns.** Walk in on profile, stop, snap to front (or 3/4 toward the
    target) on a word of the narration. The 3D figure may turn as slowly as it likes; the hook holds the last cell
    until a new one is clearly better (12-degree hysteresis), so there's no ping-pong.
21. **Walking is judged over a 6-frame window and lingers 4 frames,** so the kit's stepped root motion never drops a
    walker into a standing cell mid-stride.
22. **Design the set from the camera's two fronts outward.** Place the walk lanes first (across, and down-the-lens),
    then the targets beside the lanes, then dress the set around them. A lane that the camera sees at 45 degrees is
    a bug in the set, not in the sprite.
