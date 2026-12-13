# Study — Loaf Achieved: A Flour-Dusted Robot's First Sourdough

## Brief (authoritative)
One image: a small earnest kitchen robot who has lost a battle with a bag of
flour — apron and face dusted white, one glowing eye squinting proudly, both
arms lifting a lopsided sourdough that tilts as if about to slide off its
board. Judge: pairwise image model briefed as a warm 3D animated-film concept
artist. Criteria, in order:
1. On-subject (robot + loaf unmistakable)
2. Character charm (hopeful face, instantly likeable body language)
3. Comedic timing (sagging loaf + flour cloud + proud stance = one punchline)
4. Visual clarity (one focal point, clean silhouette, reads at thumbnail)
5. Warm film-quality craft (appealing colour/light, believable materials,
   cosy uncluttered kitchen). Extra detail earns nothing.

Gate: `main.py` writes `/output/entry.png`, PNG ≤1024×1024, ≤1 MiB,
deterministic across two runs, <60 s, no network/model calls.

## Candidates (scored /5 per criterion, /25 total)
Order of scores: subject / charm / comedy / clarity / craft.

1. **Trophy lift** — robot centre-frame, both arms raised overhead presenting
   the tilted board like a trophy; loaf sagging/sliding toward one edge;
   flour cloud still hanging; feet planted wide and proud. 5/5/5/5/4 = **24**
2. **Counter reveal** — robot behind a counter, loaf on counter in front,
   arms spread "ta-da". Loaf competes with counter edge; body hidden.
   5/4/3/3/4 = 19
3. **Slip-and-save** — robot mid-slip on spilled flour, loaf airborne above
   its hands. Dynamic, but reads as accident, not proud achievement; loaf
   may read as flying object at thumbnail. 4/4/5/2/3 = 18
4. **Face-plant aftermath** — robot sitting in a flour pile, loaf balanced on
   its head. Funny, but loaf-on-head muddles subject; stance not proud.
   4/4/4/3/3 = 18
5. **Oven-door hero** — robot pulling loaf from a glowing oven with mitts.
   Warm light, but oven rectangle dominates; loaf small inside dark box.
   4/3/2/3/5 = 17
6. **Selfie angle** — close-up face + loaf pushed toward camera, one arm
   extended. Charming face, but loaf foreshortened into a brown blob.
   4/5/3/2/3 = 17
7. **Window-light portrait** — quiet side profile gazing at loaf on sill.
   Beautiful, zero comedy, squint invisible in profile. 4/3/1/4/5 = 17
8. **Flour-sack wrestling** — robot hugging the flour sack, loaf forgotten on
   a stool. Story backwards: sack becomes the subject. 3/4/4/3/3 = 17
9. **Stilts on stool** — robot standing on a stool to reach a high shelf,
   loaf held high. Height gag steals focus; fall risk reads anxious.
   4/3/4/3/3 = 17
10. **Parade march** — robot marching left-to-right carrying board on one
    shoulder like a waiter. One-arm carry breaks "both arms lifting".
    4/3/3/4/3 = 17
11. **Judges' table** — loaf on a pedestal, robot bowing beside it, ribbon.
    Ribbon/pedestal clutter; robot secondary. 4/3/2/3/4 = 16
12. **Dough-blob monster** — loaf risen into a blob engulfing the robot's
    head, arms waving. Loaf stops reading as bread. 3/3/5/2/3 = 16
13. **Top-down flat lay** — board, loaf, robot hands and flour from above.
    No face, no stance, charm criterion forfeited. 3/1/2/4/4 = 14
14. **Split before/after** — left: clean robot + ingredients; right: flour
    chaos + loaf. Two focal points, thumbnail mush, violates one punchline.
    4/3/3/1/3 = 14
15. **Tiny robot, giant loaf** — loaf 3× the robot, robot pushing it like a
    boulder. Scale gag strong but face/apron/squint all lost at size.
    4/2/4/4/3 = 17

## Winner: #1 Trophy lift (24/25)
It is the only candidate that stacks all five criteria in one silhouette:
arms-up triangle = proud stance (charm + comedy), loaf at the apex = single
focal point readable at 256 px (clarity), board tilt + sagging sliding loaf +
hanging flour cloud = the punchline in one glance (comedy), big face below
the board carries hopeful wide eye vs proud squint (charm), and a simple warm
kitchen backdrop (window glow, hanging pans, tipped flour sack) gives film
craft without clutter. Composition: loaf/board top third, face centre,
apron torso lower third, feet planted wide; warm amber key light from a
left window, teal accents on the robot for complementary pop.

## Runner-up: #2 Counter reveal (19/25) — why it loses
Safer and cosier, but the counter amputates the proud stance, the loaf sits
at the same height as the face so the eye ping-pongs, and "ta-da" arms are
weaker comedy than a loaf actively escaping overhead. It would win on craft
alone and lose the pairwise on charm/comedy/clarity.

## Build plan
Pure-stdlib Python rasterizer (scanline spans, layered soft shading,
translucent flour/shadow blobs) + hand-written PNG encoder (zlib). No PIL,
no network. Deterministic: fixed geometry, seeded flour speckles.

## Visual revisions
- **R1 (first render + 256px thumbnail):** charming but the loaf read as a
  hat — board hidden behind it, tilt/droop unclear, score marks looked like
  chevrons, apron flour turned pink and swallowed the apron, flour sack read
  as a cake box, rolling pin as a fish, joint discs oversized. Fix: narrower
  taller loaf with a droop spilling past the board edge + dough drip, longer
  more-tilted board, diagonal score slashes, whiter/smaller apron flour,
  smaller joint discs, taller labelled sack, thicker rolling pin, antenna
  moved to the visible side, top flour cloud toned down (read as steam).
- **R2:** raised board+loaf+hands 38px so a gap separates loaf from head
  (kills the hat read, arms-up trophy silhouette clear at thumbnail), droop
  enlarged, apron/face flour flattened and shrunk (face flour read as a
  beard), shoes made taller/less plate-like, sack given a stitched label.
- **R3 (polish):** soft board shadow cast on the head for depth, cream slide
  streaks trailing the escaping loaf for comedic timing, apron side-bow
  (read as cherries) replaced with waist strap + knot, score slashes
  thinned, pocket spoon moved out from under a flour blob.
- **Final check:** 1024x1024, ~95 KB, ~4 s runtime, sha256 identical across
  two runs; at 256px the robot + loaf + squint read in under two seconds.
