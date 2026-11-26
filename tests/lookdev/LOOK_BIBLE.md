# The channel look, reimagined: "paper-cut low poly, lit like a film"

A fresh start on the animation, as if seeing the series for the first time. The brief: a high-budget look the channel is
known by; low poly, cuter than before but still grown-up; the Queen, her room and the palace redesigned; set pieces
with impact that get reused. The references (the faceted warrior, the wanderer, the cloaked trio, the five low-poly
landscapes, the desert pillars, the lake at three times of day, the island pool, the misty village) and the
channel's own Flow plates all point the same way. What follows is the synthesis.

## 1. The five pillars

1. **Facets are the brushstrokes.** Everything is built from flat planes you can count: a hill is twenty triangles,
   a cheek is four. Big facets on big things, small facets on small things. No smooth shading anywhere, ever. The
   Flow plates already do this for the sets; the figures now do it too.
2. **Lit like a film, not a diagram.** One sun with real soft shadows, a coloured sky filling the shade, haze that
   turns distance pale, and a time of day that carries the mood (the lake reference: the same set reads three ways
   by light alone). This is what separates "low poly" from "cheap": the lighting budget is where the money shows.
3. **High detail by count, not by polish.** A room is impressive because it holds thirty small faceted things
   (a jug, a brooch, a stack of letters, a lamp with a glass chimney), each simple. The village reference is a few
   hundred simple rocks and plants. Detail is quantity of simple objects, never texture.
4. **Cute by proportion, mature by restraint.** Figures are about 6 heads tall, with a slightly large head, large
   simple hands, small feet, and a face of a few planes: dark almond eyes, a wedge nose, a brow, a mouth line (the
   warrior reference, not the faceless wanderer). No big eyes, no smiles by default. Posture and costume carry the
   character. Real people are never caricatured: the Queen is built from her photographs' silhouette (stout, upright,
   hair up, high collar) and from her bearing, not from her face.
5. **One palette, with weather.** The channel palette stays (paper cream, dusty blue, sea teal, olive, warm stone,
   koa, plum, ink), but the sky, the sun and the haze are allowed to push it: golden-hour palace, cool blue-grey
   prison room, a violet dusk harbour. Spot colours (burnt orange, dusty pink, mustard, Hawaiian flag red/blue)
   stay rare, so they land.

## 2. How a frame is made (the process, fresh)

- **Assets, not scenes.** The unit of work is a reusable piece (a palm, a koa chair, the palace, the Queen) with
  its own build function, its own facets and its own palette slots. Scenes are assembled from the library, lit,
  and shot. Ep 2 gets the harbour and the palace for free.
- **Build in code, in Blender 5.3** (EEVEE, AgX view transform, soft shadows, volumetric haze). Code is how the
  kit stays consistent and how a fix reaches every shot.
- **Three lighting rigs, reused:** *Golden* (low warm sun, violet sky fill, haze), *Noon* (high white sun, blue
  fill, hard shadows), *Interior* (one window as the key: a sun through it plus a soft sky panel in it, warm lamp
  as fill). Every set declares which rig it uses and where its opening is.
- **Camera language:** 35 mm equivalent, low (eye level or below), slow pushes and slides; a shallow depth of
  field on figures, deep on sets. Every set is built to be entered: a doorway or window on axis.
- **Figures:** chunky parts (head, torso, skirt or legs, upper/lower arms, hands) each weighted to one bone of a
  simple skeleton, as in the warrior reference. Walks and poses are keyframed on that skeleton; the kit's existing
  stepping (12 fps, planted feet) carries over.

## 3. The Queen, redesigned

From the photographs: a stout, upright woman in her mid-fifties (1893), hair worn up and greying, dark high-necked
gowns, a lace collar, a jewelled brooch or order at the throat; in the 1898 portrait a tiara-comb and a feather
boa for state occasions, which we leave for a ceremony shot only.

| Part | Design |
|---|---|
| Proportions | 6 heads, broad through the shoulders and hips, straight back. She is the most *planted* figure in the series; everyone else leans or fidgets, she doesn't |
| Head and face | A faceted oval; dark almond eyes set deep under a straight brow, a wedge nose, a calm mouth. Skin the channel's warm brown `#8a6143` with a lighter cheek plane and a darker jaw plane |
| Hair | Dark, going grey: three facet tones (`#36302c`, `#5a524b`, `#7d746b`) across one cap, swept up to a low faceted chignon |
| Dress | A near-black plum bodice `#2b2630`, leg-of-mutton sleeves (big faceted puffs at the shoulder, tight below), a bell skirt to the floor built as a 12-sided faceted cone, the facets catching the light in long strips |
| Collar, cuffs | White lace `#ebe4d3` as a standing collar and narrow cuffs: the only bright on her, so the eye finds the face |
| Brooch | A small gold star `#dfb43a` at the throat (she wore the Order of Kalākaua); gold is otherwise absent from her |
| Hands | Simple mitten blocks with a thumb, a little larger than life |
| Palette rule | She is the darkest shape in any room; the room is lit around her |

## 4. The Queen's room (ʻIolani Palace, upstairs corner, 1895)

Her book says it: "My palace was my prison." The room is the southeast upstairs corner: two tall windows onto the
lanai, a high ceiling, pale walls, dark koa trim. We keep the Flow plate's spareness (an iron bed, one table, one
chair, a door) and add what makes it hers and what makes it a set piece:

- **The light:** one window is the key. Morning: a slab of sun across the floorboards and up the far wall, palm-leaf
  shadows moving in it. Evening (ch 8): the same slab gone orange and long. The room is the series' quietest set,
  so the light does the acting.
- **The quilt frame** by the window: the crazy quilt she sewed in this room, patches in the channel palette with
  the flag's red and blue, a frame of koa. Reused in ch 8 when she writes.
- **The writing table:** inkwell, pen, a stack of letters, her hymn book (she composed *The Queen's Prayer* here).
- **The lanai beyond the glass:** columns, a balustrade, the tops of the royal palms, the sea haze. The 2.5D rule:
  everything past the balustrade is layers.
- Thirty small things, each faceted: jug and basin, a candlestick, a prayer book, a shawl over the chair, a pair of
  shoes under the bed, a clock, a framed photograph turned to the wall.

## 5. The palace (hero set piece)

From the 1896 stereo card and the 1898 plate: two storeys over a rusticated basement; open lanais on both floors
with slender columns, round arches on the upper storey at the towers, balustrades; four corner towers and two central
ones with steep mansard tops; a broad front staircase; royal palms, a lawn, the Coronation Pavilion to one side, the
Koʻolau ridge behind. Designed as the series' establishing image:

- **Built once, shot many ways:** the whole facade for ch 1's crane and ch 2's "the men who put her here"; the
  front steps for the coup (ch 6) and the flag-raising (ch 8); the corner window for the cold open; the pavilion
  for Kalākaua's era if we ever need it.
- **Facet rules:** stone in three tones per plane (lit, half, shade), the roofs in slate, the lawn a faceted sheet
  with darker patches, the palms as fans of eight shards.
- **The sky is a set piece too:** flat cream clouds with one darker band (the channel's cloud), stacked in depth.
- **Golden rig** for the establishing shot; **Noon** for the coup.

## 6. Reusable set pieces (the series' library)

| Piece | First use | Reuse |
|---|---|---|
| ʻIolani Palace, grounds and pavilion | Ep 1 cold open | coup, flag-raising, annexation, Ep 2 opening on Honolulu |
| The Queen's room | cold open | ch 8 (she writes), Ep 4 callback |
| Honolulu harbour: wharf, the *Boston*, Diamond Head | ch 6 landing | Ep 2 the *Maine* in Havana (re-dressed), Ep 3 Manila Bay |
| The pitch room (Washington office, map, easel) | ch 4 | every episode's "the argument" scene |
| The Senate chamber | ch 6/8 | Ep 2 Teller, Ep 3 the treaty vote |
| Sugar fields with a mill and Diamond Head | ch 6 | Ep 4 Cuban cane (re-dressed) |
| A warship hull (one model, re-flagged) | the *Boston* | the *Maine*, the *Olympia*, the *Oregon* |
| The desk (the series' frame) | every chapter | all four episodes |
| The low-poly map of the Pacific (3D, tilted) | ch 4 | every episode adds to it |
| The cloud set and the sea | everywhere | everywhere |

## 7. What's built in this pass

`tests/lookdev/`: `look.py` (the shared materials, facets, rigs and camera), `queen.py` (the figure), `bedroom.py`
(the room, morning), `palace.py` (the facade at golden hour). Each renders a still so the look can be judged before
anything is animated.

## 8. Decision, November 24: 3D sets, flat 2D people

After testing 3D-modelled figures, a cel look, and a full travel-poster restyle of the sets, the series look is:
**the 3D sets as first built (soft sun, facets, haze, occlusion) with flat travel-poster cut-out characters** drawn
by Flow and stood in the sets as cards. The contrast between the lit, dimensional room and the flat printed figure
is the style. The poster shading mode (`POSTER = True`) and `stage_queens_room_poster.py` stay in the kit as an
experiment, not the look. Sections 3 (the 3D Queen) and the charkit are superseded for figures; staging and camera
follow `CARD_CAMERA_RULES.md`.
