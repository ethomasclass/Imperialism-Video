# Queen Liliʻuokalani: a game-style character for the Ep 1 world

The brief: a figure built and rigged the way a game team would, stylised rather than realistic, and respectful of a
real head of state. The kit's other figures will follow the same recipe, so the choices below are the series' rules,
not one costume.

## 1. Silhouette and proportions

- **Base:** the MakeHuman body (MPFB2, CC0), shaped for a woman of 55 with a stout, upright build, then **decimated to
  about 3,500 triangles** and flat-shaded. The anatomy stays right (shoulders, neck, hands, stance); the detail goes.
- **Stylisation, kept subtle:** the head about 8% larger than life, the neck a little shorter, the hands a little
  larger. Nothing cartoonish: no big eyes, no small body. She should read as a dignified adult at every distance.
- **No skin texture.** Flat palette colours, the same as the rest of the kit: skin `#8a6143` (a warm medium brown,
  after her photographs), lips a shade darker, hair `#36302c` (dark, going grey).
- **Face:** a modelled face with simple features. The eyes are one dark colour (no whites, no iris: the stylised
  games convention, which also keeps her from looking like a wax portrait). Brows are a small dark mesh. No
  expression animation; the camera never comes closer than a medium shot.

## 2. Costume (1893, from the photographs)

| Piece | Design | Build |
|---|---|---|
| Dress | High-necked, fitted bodice, **leg-of-mutton sleeves** (the puff at the shoulder, tight below the elbow), a bell skirt to the floor with a short train. Dark: `#29242b`, near-black with a little blue, as she wore from Kalākaua's mourning on | Bodice and sleeves from the MakeHuman "tights" helper, skirt from the "skirt" helper, both skinned to the rig |
| Collar and cuffs | White lace, standing collar, narrow cuffs: `#ebe4d3` | Material split on the dress faces |
| Brooch | A small star at the collar, the only ornament. Gold `#c9a648` | A low-poly disc, parented to the neck |
| Hair | Worn up: a smooth cap and a chignon low at the back | The scalp region of the body is hair-coloured; the chignon is a flattened sphere on the head bone |
| Shoes | Not seen under the skirt | none |

What's deliberately *not* here: the feather lei and the royal orders from the formal portraits (they read as costume
at this scale), and anything that puts her in a "native" dress she didn't wear.

## 3. Rig and structure

- **Skeleton:** MPFB's `cmu_mb` rig: 31 bones with CMU/Mixamo names (`Hips`, `Spine`, `Spine1`, `LeftArm`,
  `LeftForeArm`, `LeftUpLeg`...). Those are the names the kit already animates by, so `stand()`, `drive()` and
  `bake()` keep working. It's a plain FK game skeleton; no face bones, no fingers beyond a thumb and one finger.
- **Skinning:** the body carries MakeHuman's weights. The dress copies them from the body (nearest face), the
  chignon and brooch are weighted to `Head` and `Neck`.
- **Animation:** the kit's walk and idle (Quaternius' CC0 clips) are **retargeted** onto this skeleton bone by bone,
  by world-space rotation delta, so the planted-foot stepping the kit already does carries over.
- **Deliverables:** `queen_rig.glb` (skinned, with `Walk`, `Idle` and `Stand`) for the kit to append, and a static
  `queen_window.glb` in the cold-open pose for the room shot.
- **Budget:** about 3,500 tris body, 2,500 dress, 300 hair and brooch. One material per colour, no textures.

## 4. Applying it to the rest of the cast

The same body with different macro settings (gender, age, weight, height) and the same helper-built clothes gives
the guard, the planters, the Marines and the crowd. Each costume is a function of the body, as now. The faces stay
simple and the same for everyone: the rule from SERIES.md holds, real faces come only from the photographs.
