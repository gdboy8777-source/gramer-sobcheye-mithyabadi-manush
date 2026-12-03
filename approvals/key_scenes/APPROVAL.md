# Stage 6 approval — key-scene board

**Approved by the owner on 2026-12-03** (board commit `020e5e47883570895d14b09e006d1db255f95572`).

The owner approved the whole board as proposed, with these answers:

| Question | Answer |
|---|---|
| The board (28 panels, 14 sheets and an overview) | Approve all as proposed |
| The five new or alternative pictures (13a, 24a, 25b, 36a, 66a) | Keep all five |
| Camera and timing (title over the cemetery wide, slow push-in on shot 05, S186–S187 on the veranda two-shot of panel 49, S244 bridged over shot 59) | All four as proposed |
| Smaller additions (nurse and sheet in 26a, whisper in 29, Head Sir's hands on his thighs in 63 and 65, Rashed beside the doorway in 70, purple shirt in the cloth shop, placeholder amounts in 67) | All as proposed |

Scope: 28 key frames for shots 1–70; the props in `film/props.py`; the generator `scripts/make_keyscene_board.py`;
the place variants `kuddus_doorway(furnished=True)` and `kuddus_front` in `film/places.py`; `actor_parts()` and the
seated torso in `film/cast.py`; the switch `bazaar(avoid_blue=True)` for the bazaar panels of this board.

The nine open questions in `production/shot_timing.md` are answered as the board proposes:

| # | Shot | Decision |
|---|---|---|
| 1 | 01 | The title sits over the sky of the cemetery wide for 2.75 s, then clears before S001. |
| 2 | 05 | One slow push-in toward the grave across the 18.4 s hold; no cut inside the hold. |
| 3 | 13 | 13a (Kuddus on the bench telling the story) for S026–S031, then 13b (the panjabi) on S032. |
| 4 | 24 | 24a (drawer key, eight thousand taka) for S073–S075, then 24b (the window picture). |
| 5 | 25 | 25b: the medicine counter, a still two-shot for the 15.3 s hold. |
| 6 | 36 | 36a: the interior glimpse with a slow pan, then 36b (the yard). |
| 7 | 48 | S186–S187 play on the veranda two-shot of panel 49, which opens at 10:16.38. |
| 8 | 59 | Option A: S244 stays bridged over shot 59, so the shot runs 3.46 s. |
| 9 | 66 | 66a: Halima Khala in the yard, then 66b (the box). |

The sheet images and the README carry the word "proposal" because they were rendered before the decision; they are the
approved images and are not re-rendered. If a panel changes later, the board is re-rendered and approved again.

Limits carried into the next stages (not solved by this approval):

- Gaze: the face model has no eye-direction parameter; the three-quarter head, the head tilt and the lean carry it.
- Lying in bed is not a runtime pose; `bed_form` stands in for it (25a, 26a, 26b, 58).
- Floor sitting is not a runtime pose; 66b uses a low stool.
- A back-view walk is not solved; 24b and 48 show a standing back view.
- Back-view heads are the library's plain hair shape with ears.
- The amounts in the notebook (67) are placeholders; the narration gives no figures.
- `production/camera_plan.md` is not written yet; the CAMERA field of each panel is its starting point.

The machine-readable record is `approvals/approvals.json`.
