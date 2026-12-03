# Stage 5 approval — environment design

**Approved by the owner on 2026-12-03** (pack commit `34ccbde6beb7447964389f51c968085907a4303f`).

The owner approved the whole pack as proposed, with these answers:

| Question | Answer |
|---|---|
| The pack (19 places, 35 views, 9 sheets) | Approve all as proposed |
| Signboards | Keep both: tea stall "জলিল টি স্টল", school "আদর্শ উচ্চ বিদ্যালয়" |
| Hospital (shots 25-26) | Keep the bed in the corridor |
| Seated pose and night/dusk palette | Approve both |

Scope: all 19 places in `film/places.py`, every shot from 1 to 70.

- **New sets (11):** cemetery; bazaar with the cloth shop and Jalil's tea stall; school office; school exterior; window on
  the back lane; Kuddus's yard; doorway to the yard; a relative's yard; bus stand; workshop; city room; doctor's desk.
- **Library stages, neutralised (3):** E21 bazaar (both old shopfronts replaced), E04 veranda (portrait and cracked cup
  removed; cot, wall hook and wooden box added; chair redrawn at adult size), E05 room (toy cart removed).
- **Library stages, unchanged (4):** E03 homestead, E15 lane, E16 sewing room (with a cutting table in front), E09
  hospital (with bed, curtain and counter added).
- **Rig and palette:** the front-seated pose in `film/cast.py` (`seated()`, seat top 121 units above the floor at scale 1)
  and the night and dusk palettes in `film/places.py`.

Research status as approved (nothing below is presented as researched when it is not):

| Status | Places |
|---|---|
| Design assumption, not researched | cemetery, tailor, doctor's desk, Kuddus's yard, doorway, relative's yard, workshop, city room |
| Researched, partly | bus stand |
| Researched, usable | bazaar and tea stall, school office, school exterior, window on the back lane |
| Library stage | Rahima's yard, Rahima's room, hospital, Kuddus's veranda, lane, lane at night |

The sheet images and the README carry the word "proposal" because they were rendered before the decision; they are the
approved images and are not re-rendered. If a place changes later, the pack is re-rendered and approved again.

Limits carried into the next stages (not solved by this approval):

- Floor sitting and lying in bed are not runtime poses (shots 15, 16, 21, 22, 25, 26).
- A back-view walk is not solved (shots 23, 44, 70); the static back view exists.
- The lungi does not follow the legs when a figure walks (Jalil, Kuddus in the flashback).
- Sari and pallu adjustment is not solved (Rahima, Halima).
- Scenes use only the 23 closed-mouth expressions.
- Props are not designed: prescription, pen, notes and coins, blue shirt, notebook, water glass, medicine bottle, key,
  cloth bag, tin box, wooden box, folded money.
- `production/camera_plan.md` is not written; the cameras shown on the sheets are starting framings.

The machine-readable record is `approvals/approvals.json`.
