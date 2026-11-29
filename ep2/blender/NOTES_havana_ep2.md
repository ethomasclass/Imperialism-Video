# Havana by day: two Ep 2 motion clips (ep2/blender/havana_ep2.py)

Both clips use the Ep 1 harbor (`ep1/blender/havana.py`, day look). As in `maine_blast_ep2.py`, it is executed up to its
finishing pass, the shot is added, then havana's own pass runs, then the effects (built after the pass so it leaves them alone).

| clip | frames | slot (+1 s handles) | file |
|---|---|---|---|
| arrival | 107 (4.46 s) | ch 5 57.01 -> 59.47 ("The battleship was the USS Maine."); clip t 0 = ch 5 56.01 | tests/ep2_preview/havana/maine_arrival.mp4 |
| morro | 416 (17.33 s) | ch 9 12.07 -> end + 0.6 s tail; clip t 0 = ch 9 11.07 | tests/ep2_preview/havana/morro_flags.mp4 |

Run: `python ep2/blender/havana_run.py [arrival] [morro]` (waits for any other blender.exe; CARDS=1; 960x540, 24 fps).
Frames: D:/15minhistory_renders/projects/American_Imperialism/ep2/motion_frames/havana/<shot>/.

## arrival
- The Maine steams in at 2.4 m/s along the channel (havana's channel from the mouth to the inner harbor). The camera is
  low on the water ahead of her and off her port bow, with the Morro, its lighthouse and Spain's flag on the right.
  It makes a slow eased drift and lens creep.
- Life: smoke from both funnels and the pilot launch (puffs are born where the stack was, so there are no pops). Also a
  bow wave and side wash, a wake laid on the water that spreads and fades, and an ensign, the Spanish courtesy flag and
  a pennant. The pilot launch (a lieutenant card stands in for the pilot, because c_port_off has no turn table and
  crashes the hook), two rowed bumboats with oars sweeping, a sailing lighter and 9 gulls. Water shimmer comes from
  slivers that fade in and out, not ones that blink.
- Crew: 11 seamen, 3 marines and 3 officers, plus the pilot on the bridge, as `riding` cards (so the hook doesn't read
  them as walking). They are on the port side, because the lens sees her port bow 26 degrees off the bow. At 240 m
  they are only specks.
- Flags fly to the apparent wind: the trade wind from the ENE plus her own way gives a wind from the east. The first pass
  had them streaming straight aft, edge-on to the lens and invisible.
- havana's day sun is in the north, which is wrong for Cuba in January. It is re-aimed (arrival: azimuth 158, elevation
  41; morro: 118 / 27).

## morro
- This is a new upper battery on havana's big Morro block (the two small upper blocks are hidden). It has paving
  joints, a parapet with embrasures, garitas, four old guns, a gate house with an arch and a 15 m flagstaff.
- Beats (clip t): Spain's flag is hauled down 3.7-5.7 ("Spain's flag came down" is at 3.87-5.43). The US flag goes up
  6.1-8.5, reaching the top as "American" is said at 8.5. The US line (2 x 16 plus the officer) presents arms (c_us_inf
  pa1) from 6.15 to 9.7.
- The Spanish (a rank of 6, the sergeant and the officer) face right at 5.2 s and file off. The rank becomes the column,
  turns the corner and goes in through the arch; the last man enters at the end of the clip. The first pass had two
  files converging on the arch, and they bunched up. They use profile then back walks,
  distance-driven by card_extras with life.pace drift, and are hidden inside the arch. Three US walkers, 7 gulls, a launch
  crossing below, and drifting clouds add life.

## Gotchas
- Water: the heave is continuous (LINEAR), slow and broad (noise 40, strength 0.45), and the water roughness is 0.18,
  following the Maine notes.
- Every emissive or effect material casts no shadow (setmat / fxmat).
- Stills rendered as separate frames show walkers standing, because the hook judges walking from frame history. Render
  consecutive frames to check walks.
