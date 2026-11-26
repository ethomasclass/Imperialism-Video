# Clothing rigging: what game teams do, and what the kit should do

Research pass, November 2026. What's wrong with the last builds, in one line: I've been growing clothes as separate
shells off body parts and giving each shell one bone, so every garment breaks at the joints and the sleeves become
blobs. Game characters are not built that way.

## How clothed game characters are actually made

1. **Fitted clothes are the body.** A shirt or bodice is not a shell over a body; the character mesh *is* the dressed
   figure (the skin under the shirt is deleted). It then shares the body's weights, which were painted once, and it
   bends exactly as the body bends. This is the single biggest fix for us: the bodice, sleeves and collar should be
   one mesh with the body, coloured by material, not shells.
2. **Loose clothes are separate meshes with *transferred* weights.** A skirt, a coat, a cape, a hat: modelled
   separately, then given the body's weights by projection. In Blender that's the Data Transfer modifier (vertex
   groups, "Nearest Face Interpolated": the nearest point on the nearest body face, blended from that face's
   vertices), followed by a smooth pass, normalise, and a limit of 2 to 4 influences per vertex
   ([Blender manual](https://docs.blender.org/manual/en/2.90/modeling/modifiers/modify/data_transfer.html);
   a [DAZ importer bug](https://bitbucket.org/Diffeomorphic/import_daz/issues/1784/transfer-vertexgroups-results-in-poor)
   shows nearest-vertex giving bad results and nearest-face-interpolated fixing it). Dedicated tools
   ([Weight Transfer](https://superhivemarket.com/products/weight-transfer-addon/docs),
   [SkinKit](https://superhivemarket.com/products/skinkit/docs)) do the same with cleanup built in; they also warn that
   Mirror or Subdivision on either mesh must be applied first, or the transfer samples a surface you don't see.
3. **Skirts and dresses get their own bones.** Nobody weights a long skirt to the legs alone; it tears or clips. The
   usual setups ([polycount thread](https://polycount.com/discussion/134601/animation-for-games-how-to-rig-a-skirt),
   [Blender Artists](https://blenderartists.org/t/skirt-rigging/437120)): four to eight bones hanging from the hips
   around the hem (front, back, sides), each copying a fraction of the nearest leg's rotation, with the skirt
   weighted to those bones; the hem can swing without the knee tearing through. Tight skirts need almost nothing;
   long full skirts need the bones. Our bell skirt is the second kind.
4. **Puffs, pauldrons, epaulettes are rigid parts on one bone.** The warrior reference's shoulder armour is a separate
   piece on the shoulder bone. A leg-of-mutton puff is the same thing in cloth: one piece, one bone, no blending.
5. **Secondary motion is faked.** Games add a couple of "wiggle" bones or a bake of a one-off cloth simulation into
   shape keys ([Blender Artists](https://blenderartists.org/t/how-do-you-rig-weight-paint-a-short-skirt-properly/1376331)):
   simulate the skirt once for a walk, store the result as the skirt bones' animation. Real-time cloth is rare in
   stylised games and we don't need it: we render offline, so a cloth sim *is* available to us for hero shots.
6. **Pose-test, then fix by hand.** Every source agrees automatic weights on a dress need cleanup
   ([Reallusion forum](https://forum.reallusion.com/PrintTopic357861.aspx)). Studios test a rig in a dozen poses
   before any animation; weights at the hips and shoulders get painted by hand.

## What this means for charkit

- **One body mesh, clothed.** Build the figure's torso, arms and neck from the primitive parts, delete nothing, but
  assign the dress material to the faces that are "clothed" and push those faces outward by a cloth thickness
  (a 1 cm displacement on the clothed vertex group). The bodice and sleeves are then the body: they share its bones
  and never split at the elbow or shoulder. Collar and cuffs: material bands on the same mesh.
- **Puffs as parts.** Each leg-of-mutton puff is one faceted ellipsoid on the Arm bone, sitting over the upper arm.
- **The skirt gets skirt bones.** Six bones from the hips to the hem (F, FL, FR, B, BL, BR); front ones copy 60% of
  the nearest leg's X rotation, sides 40%, back 20%; the skirt weighted to the six by angle around the hips, with the
  waist ring on the Hips bone. The hem then swings with the stride instead of a knee poking through.
- **Weights by transfer where a piece is separate** (coat tails, capes later): Data Transfer, nearest face
  interpolated, smooth 2 passes, limit 4 influences.
- **A pose test sheet** rendered with every build: stand, arms up, arms forward, a stride, a sit. If a pose breaks,
  the build fails, before it ever reaches a set.
- **Eyes:** keep the bundle's eyeballs in their sockets (they fit the lids by construction), scale them down to
  about 70% so they read as dark eyes rather than doe eyes, keep the lids.
- **Hair:** a volume built around the head's silhouette, not a pushed copy of it; a hairline that drops at the
  temples and nape; the parting and the chignon as their own shapes. Later styles (short men's hair, a beard) are
  the same recipe with different profiles.
- **Still open:** the walk's shoulder swing on a stout figure, and whether the whole dressed torso should be one
  mesh with the head (yes, for export simplicity) or the head separate (easier to swap faces across the cast).
