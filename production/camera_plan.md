# Camera plan — গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ

Stage 6 deliverable ("Camera and cinematography"). One block per shot, in timeline order, with the nine fields the skill
requires: time and frames, location and screen geography, size / angle / composition, focal subject, camera path, layers,
eyelines and movement paths, the audio that motivates the move, and the transitions in and out.

**Authorities, in this order:** the narration timing (`production/shot_timing.json`, 71 timeline entries, 23,198 frames at
24 fps); the approved key-scene board (`approvals/key_scenes/key_scenes.json`, 28 panels, approved 2026-12-03); the
storyboard (`inputs/storyboard.txt` → `production/storyboard_blocks.json`); the approved environment pack
(`approvals/environment_designs/`, `film/places.py`); the approved cast (`film/cast.py`). Where the storyboard and an
approved panel disagree, the panel wins and the shot says so.

## Conventions

- **Stage and camera tuple.** The stage is 1920 × 1080. A camera is `(cx, cy, zoom)`: the frame centre on the place plate
  and the zoom. The visible rectangle is `(cx − 960/z, cy − 540/z)` to `(cx + 960/z, cy + 540/z)`, clamped to the plate
  exactly as `make_keyscene_board.clamp_cam` does, and rendered with `translate(960 − cx·z, 540 − cy·z) scale(z)`. When a
  tuple is clamped the clamped value is given.
- **Static / move.** "Fixed" means the tuple is constant for the whole sub-shot. A move is written `start → end`; unless
  the shot says otherwise it is a cubic ease-in-out over the frames given and settles on the end tuple. No linear moves,
  no overshoot, no camera shake anywhere. The only full-frame effect in the film is the flat night tint of 44b.
- **Sub-shots.** A shot with cuts inside it is split into `a`, `b`, `c`. Frames are absolute. Cuts that are not in
  `shot_timing.json` are proposals, derived from sentence or word boundaries by the same rule (middle of the pause,
  quantised to 24 fps) and marked "proposal".
- **Framing rule.** Every head box (hair, ears, glasses, neck) stays inside the frame with a 12 px margin at the start and
  at the end of every move. Deliberate exits are listed in Appendix B.
- **Gaze.** The rig has no eye-direction parameter (tested: `look` −3, 0 and 3 render identically). Eyelines are planned
  with view (front, three-quarter, profile — all facing screen-right — and back), head `nod`, body `lean` and position.
- **Mouths.** The narration is one voice. Every mouth is closed in every shot (the 24 `STORY_EXPRESSIONS` are
  closed-mouth). Dialogue is carried by gesture and reaction; there is no lip-sync.
- **Bodies.** Lying figures use `bed_form`; there is no lying pose. Floor sitting is replaced by a low stool or the edge
  of a bed or cot. The back-view walk is not solved (23, 24b, 44a, 70b): see Appendix D.
- **Cast by time.** The first chapter and the flashback (01–47) use `rashed_teen`, `kuddus_past` and `head_sir`; the
  present (48–70) uses `rashed`, `kuddus` and `head_sir_old`. This follows the approved board (13a, 13b, 24b, 25b, 31,
  36b, 37 use the first set; 48, 49, 56, 58, 63–66, 70 the second). The pack's sample views mix them in two places
  (the tailor views draw `kuddus_past`, the yard view draws `kuddus` and `rashed`); the board wins.
- **Places.** `film.places.PLACES` has 20 places. `kuddus_front` (shot 70) came with the Stage 6 board and is not in the
  approved environment pack. The `shots` lists in `approvals/environment_designs/places.json` are wrong for interiors;
  the approved panels and this plan decide.

## Decisions that shape the plan (owner, Stage 6 gate)

- All 28 panels approved as proposed: 01 title over the cemetery wide for 2.75 s; 05 one slow push-in, no cut inside the
  hold; 13 = 13a (S026–S031) → 13b; 24 = 24a (S073–S075) → 24b; 25 = 25a → 25b (the pharmacy meeting, still two-shot);
  36 = 36a (interior glimpse) → 36b; 48 = S186–S187 on the veranda two-shot of panel 49, then the bus stand; 59 = S244
  bridged (3.46 s); 66 = 66a → 66b.
- Approved panel cameras are the builder's tuples: the approved sheets are pixel-identical to fresh renders at
  13a/65 `(1209, 640, 1.35)` and 24b `(960, 500, 1.25)` (checked 2026-12-03). The zooms 1.4 and 1.2 noted earlier are not
  what the sheets show.
- Long holds (s): 05 18.38 · 13 20.00 · 25 15.33 · 26 17.00 and 18.17 · 29 19.42 · 37 16.75 · 49 16.12 · 63 19.33 ·
  64 15.08. A hold is never broken by a cut; it is either locked off or carried by one slow move.
- Camera moves: 25 of the 71 timeline entries carry a move; the other 46 are locked off (counted by
  `scripts/check_camera_plan.py`, which also rebuilds Appendix A).

## Shots

### 01 · কবরস্থান — The cemetery
- **Time:** 0.00–6.38 s · f0–153 (153 f) · S001
- **Location:** `cemetery`. Geography: the fresh grave (1060, 985) low and right of centre; the heap of dug soil
  (1330–1496, 906–1000) with its clods; older mounds with bamboo markers to the left and behind; the bamboo fence along
  y 630; a mango tree at the right, a banana clump at the left; two tin roofs far away; open sky above y 440.
- **Size / angle / composition:** wide, slightly high, static (approved panel 01). The empty ground between the grave and
  the people is the composition.
- **Focal subject:** the gap between the grave and the eleven.
- **Camera:** fixed `(960, 540, 1.0)` for all 153 frames. No move: the title needs a still sky.
- **Layers:** FG the grave, the soil heap, Rashed (x 300). MG the ten others (x 620–1720). BG fence, trees, roofs, sky.
- **Eyelines / movement:** eleven at the approved positions, nobody in a line, nobody hidden. All look at the grave or
  down; Rashed stands apart, three-quarter toward the grave. Only two heads lower slowly.
- **Audio:** the spoken title (0.00–2.12 s) plays over the sky; S001 "কুদ্দুস চাচার জানাজায় মানুষ হইছিল এগারো জন।"
  (3.37–5.90 s).
- **Transition in → out:** fade from black over f0–12, the title already audible → cut at f153, in the 1.25 s pause.
- **Notes:** the title sits in the sky band y 60–400; the highest head top is y 443, so the title never crosses a face.

### 02 · মানুষ গোনা — Counting the people
- **Time:** 6.38–17.67 s · f153–424 (271 f) · S002–S003
- **Location:** `cemetery`. 02a is Rashed's point of view from his 01 position toward the ten others; 02b is Rashed himself.
- **Size / angle / composition:** 02a medium-wide POV, eye level, the group countable across the frame. 02b close-up,
  profile (screen-right), Rashed's head in the left half.
- **Focal subject:** 02a the ten mourners; 02b Rashed's eyes.
- **Camera:** 02a `(1150, 690, 1.3)` → `(1150, 690, 1.45)`, slow push-in over f153–365 (212 f), settles at f365.
  02b fixed `(330, 610, 2.6)`, clamped to `(369, 610, 2.6)`, f365–424. Motivation: the count narrows the group, so the
  frame tightens with it. The pack view for shot 02 is `(1130, 690, 1.5)`; the plan ends at 1.45 so the rightmost
  neighbour's head (x 1653–1787) stays inside the frame.
- **Layers:** 02a FG relative_b (620) and relative_c (1600); MG the other eight; BG fence, trees. 02b FG Rashed's head;
  BG banana clump, fence, mounds (the grave is off-screen right).
- **Eyelines / movement:** 02a no head is fully behind another and all ten heads are inside the frame at both ends.
  02b Rashed faces screen-right, toward the grave; no head movement beyond a slight lowering.
- **Audio:** S002 "আমি নিজে গুনছিলাম।" (6.86–8.75 s); S003, the count (8.75–17.10 s). The cut to 02b falls on "আর"
  (15.22 s), inside speech, as timed.
- **Transition in → out:** cut from 01 at f153 → 02a/02b cut at f365 (word boundary) → cut at f424.

### 03 · জানাজার পর মানুষের আলোচনা — Talk after the janaza
- **Time:** 17.67–23.12 s · f424–555 (131 f) · S004
- **Location:** `cemetery`, the right side of the grave. Two speakers stand in front; the grave and the others are behind.
- **Size / angle / composition:** medium two-shot in the foreground right, eye level; the grave sits left of centre.
- **Focal subject:** the two men talking as if it were any day.
- **Camera:** fixed `(1280, 720, 1.5)` (clamped from cx 1280, the right edge of the plate), 131 f.
- **Layers:** FG relative_a (1340, ground 1040, scale 1.1, three-quarter) and relative_c (1600, 1050, 1.1, front). MG the
  grave, the soil heap. BG the other nine at their 01 positions, the fence, the trees.
- **Eyelines / movement:** relative_a leans toward relative_c (lean 6°) and talks with a small hand movement;
  relative_c holds a closed smile. Nobody looks at the grave.
- **Audio:** S004 "জানাজা শেষে মানুষজন কবরস্থানের পাশেই দাঁড়াইয়া কথা কইতেছিল।" (18.26–22.51 s).
- **Transition in → out:** cut from 02 at f424 → cut at f555.

### 04 · পোলার দুবাই যাওয়া — The son in Dubai
- **Time:** 23.12–37.75 s · f555–906 (351 f) · S005–S008
- **Location:** `cemetery`, a group at the left of the grave. Geography: first speaker front left, two men behind him,
  Jalil to the right beside the soil heap.
- **Size / angle / composition:** 04a medium group shot, eye level. 04b a tighter group shot that keeps the first
  speaker in frame with the two men behind him and Jalil. 04c medium close-up of Jalil.
- **Focal subject:** 04a the first speaker's open palm; 04b the second speaker's question, the first speaker's palm
  still up beside him; 04c Jalil's closed smile.
- **Camera:** 04a fixed `(800, 720, 1.45)` (cy clamped to 708), f555–741. 04b fixed `(874, 700, 1.95)`, f741–839.
  04c fixed `(1240, 620, 2.4)`, f839–906. No moves: the three beats are three sizes.
- **Layers:** FG neighbour (520, 1060, 1.3, three-quarter, palm up), relative_b (760, 960, 1.0), neighbour_b
  (940, 950, 0.95), Jalil (1240, 1000, 1.1). MG the grave and the soil heap. BG fence, trees.
- **Eyelines / movement:** the first speaker turns his palm up on S005; relative_b gives a short closed laugh on S006;
  neighbour_b puts his cup down and gestures on S007; Jalil only smiles and lowers his eyes on S008.
- **Audio:** S005–S006 the first speaker (23.71–30.32 s); S007 "পোলা থাকলে বাপের জানাজায় আইত না?" (31.40–34.40 s);
  S008 "কথাটা শুনে জলিল মিয়া হাসছিল।" (35.50–37.18 s).
- **Transition in → out:** cut from 03 at f555 → cuts at f741 and f839 (both in pauses) → cut at f906.

### 05 · রাশেদের নীরবতা — Rashed's silence
- **Time:** 37.75–68.83 s · f906–1652 (746 f) · S009–S014
- **Location:** `cemetery`. Geography: Rashed's back fills the left third; the grave is right of centre in the middle
  ground; the ten others stay at the grave behind it.
- **Size / angle / composition:** over-the-shoulder medium, slightly high (approved panel 05).
- **Focal subject:** the back of Rashed's head against the open grave.
- **Camera:** 05a `(700, 720, 1.5)` → `(930, 834, 2.2)`: fixed for f906–1155 (S009–S012), then the approved push-in over
  f1155–1596 (441 f, 18.4 s), cubic ease-in-out, settling at f1596. 05b fixed `(1514, 1006, 9.45)` for f1596–1652, the
  soil clod centred. No cut inside the hold. The pack's insert view is `(1400, 930, 2.6)`; the plan centres the clod so
  that the match cut to the cup rim is a true graphic match.
- **Layers:** FG Rashed (250, ground 1160, scale 1.6, back view). MG the grave (1060, 985) and the soil heap. BG the
  mourners, the fence, the trees.
- **Eyelines / movement:** Rashed lowers his head on S009–S010; his right hand closes slowly (the `hold` hand kind is
  the nearest thing to a fist in the rig) on S011 and relaxes on S012; no crying.
- **Audio:** S009–S012 (38.33–47.59 s) over the still frame; the push runs under S013–S014 (48.69–68.11 s), "…সেই মানুষটা
  একসময় আমার জন্য নিজের শেষ সম্বলটুকুও বিক্রি কইরা দিছিলেন"; the insert falls on "টাকাটা" (66.50 s), inside speech, as timed.
- **Transition in → out:** cut from 04 at f906 → cut to the insert at f1596 → match cut to the cup rim at f1652.
- **Notes:** at the start frame four mourners on the right (x 1360–1720) are outside the frame, as in the approved
  panel. At the end of the push Rashed's head has left the frame on the left and the mourners' heads are above the top
  edge: the push is designed to end in the cut to the insert, not to settle on a held composition (Appendix B).

### 06 · বাজার প্রতিষ্ঠা — The bazaar
- **Time:** 68.83–72.67 s · f1652–1744 (92 f) · S015
- **Location:** `bazaar`. Geography: the cloth shop on the left (x 0–636), the market road in the middle, the tea stall
  on the right (x 1323–1920) with its low wooden counter (1349–1894, top y 695) and two benches in front (1284–1574 and
  1604–1884, seat y 873). The stall is the storyboard's new build on the E21-bazaar base: a small bamboo-and-wood tea
  stall with a low wooden counter, a place for the kettle, tea cups, a small pan-cigarette shelf behind, two benches in
  front and a signboard — not big or modern.
- **Size / angle / composition:** 06a extreme close-up of a tea cup on the counter, top-down enough to read the rim as
  an ellipse. 06b establishing wide, eye level, the stall on the right two thirds and the road on the left.
- **Focal subject:** 06a the cup rim; 06b Kuddus on the bench.
- **Camera:** 06a fixed `(1653, 668, 5.5)`, f1652–1670 (18 f; proposal). 06b `(960, 540, 1.0)` → `(1120, 600, 1.18)`
  (clamped cx 1106), slow reframing toward Kuddus over f1670–1744 (74 f), settling at f1744. Motivation: S015 names
  Kuddus ("কুদ্দুস চাচারে চিনত না…"), so the wide drifts toward him before the cut to the two-shot.
- **Layers:** 06a FG the cup (1653, 689; rim centre 1653, 658) and the second cup; BG the counter top and the stove.
  06b FG the empty road at the left; MG Kuddus on the front bench, the two customers on the other bench, the counter;
  BG Jalil, the stall wall and the shelf.
- **Eyelines / movement:** Kuddus seated at 1420 (three-quarter, open hands); Jalil behind the counter (1560, 832, 0.85);
  the two customers on the other bench (neighbour_c 1650 and elder_a 1820, seat 873, scale 1.0, front view, leaning 5°
  toward Kuddus — the rig has no left-facing view). Nobody speaks.
- **Audio:** S015 "কুদ্দুস চাচারে চিনত না, এমন মানুষ আমাগো গ্রামে আছিল না।" (69.55–72.31 s).
- **Transition in → out:** match cut from the soil clod (05b) at f1652 → cut at f1670 (proposal) to the wide → cut at f1744.
- **Notes:** the clod at 9.45× is 208 px wide on screen; the cup rim at 5.5× is 208 px wide. Both are centred.
  The customers are not drawn in the top-down insert (06a): seen from above the counter, the bench sitters are below
  the frame. The storyboard seats the two customers on the other bench and the approved pack view for shots 06 and 54
  stands two figures on the lane; the plan follows the storyboard (Appendix C). The pack's stall is the stand-in at
  these coordinates until Stage 7 rebuilds it to the storyboard's description without moving the counter top, the
  bench seats, the kettle place or the cups.

### 07 · এক কাপ চা, দশ কাপ গল্প — One cup of tea, ten cups of stories
- **Time:** 72.67–79.12 s · f1744–1899 (155 f) · S016–S018
- **Location:** `bazaar`, at the counter. Geography: Kuddus on the front bench in front of the counter, Jalil behind it,
  the kettle on the stove at the right end (1780, 633).
- **Size / angle / composition:** medium two-shot, eye level, Kuddus left of centre and Jalil behind the counter at the
  right.
- **Focal subject:** the cup between them.
- **Camera:** `(1400, 650, 1.7)` (clamped cx 1355) → `(1420, 640, 1.85)` (clamped cx 1401), slow push-in over
  f1744–1899 (155 f), settling at f1899. Motivation: S017 ("এক কাপ চা খাইতেন") and S018 ("আর গল্প করতেন") bring the
  action to the cup and then to his hand.
- **Layers:** FG Kuddus (1420, seat 873, scale 1.15). MG the counter, the cup at (1545, 689), the kettle. BG Jalil
  (1560, 832, 0.85), the stall wall, the shelves.
- **Eyelines / movement:** Jalil lifts the kettle (the place's built-in kettle must be hidden; a mirrored, tilted copy
  is the moving prop) and pours with the spout 6 px above the cup; the cup does not move on the counter; kettle and
  hand move as one. Kuddus holds the cup in his right hand, the other hand on his knee, sips, puts it down, and on
  S018 raises the hand in a small story gesture. No steam beyond a thin line.
- **Audio:** S016–S017 (73.03–77.57 s); S018 (77.99–78.80 s).
- **Transition in → out:** cut from 06 at f1744 → cut at f1899.

### 08 · মন্ত্রীর সঙ্গে বন্ধুত্ব — Friends with a minister
- **Time:** 79.12–85.00 s · f1899–2040 (141 f) · S019
- **Location:** `bazaar`, the bench in front of the counter. Geography: Kuddus on the bench, the two listeners on the
  lane to his left, Jalil behind the counter to his right.
- **Size / angle / composition:** medium shot, eye level, Kuddus right of centre in three-quarter view, the two
  listeners at the left edge. He is never fully frontal for long (storyboard).
- **Focal subject:** Kuddus's raised index finger.
- **Camera:** `(1320, 632, 1.9)` → `(1340, 620, 2.1)`, slow push-in over f1899–2040 (141 f), settling at f2040.
  Motivation: the claim is named ("এক মন্ত্রীর লগে তাঁর খুব খাতির আছিল"), so the frame moves toward the man who makes it.
- **Layers:** FG the listeners (1150, 1000, 1.1 and 1010, 1020, 1.12, both three-quarter). MG Kuddus (1420, seat 873,
  1.15, three-quarter, leaning forward). BG Jalil (1560, 832, 0.85), the counter, the stall wall.
- **Eyelines / movement:** Kuddus's right hand rises a little, index finger up, eyes on the listeners; the listeners
  look at him without moving.
- **Audio:** S019 (79.47–84.61 s).
- **Transition in → out:** cut from 07 at f1899 → cut at f2040.

### 09 · জলিলের প্রশ্ন — Jalil's question
- **Time:** 85.00–87.54 s · f2040–2101 (61 f) · S020
- **Location:** `bazaar`, reverse angle on the counter. Geography: the back of Kuddus's head at the left, Jalil behind
  the counter in the centre, the kettle at the right.
- **Size / angle / composition:** medium close-up over Kuddus's shoulder, eye level.
- **Focal subject:** Jalil's suppressed smile.
- **Camera:** fixed `(1540, 560, 2.6)` (clamped cx 1551), 61 f.
- **Layers:** FG Kuddus (1420, seat 873, 1.15, back view). MG the counter. BG Jalil (1560, 832, 0.85), shelves, kettle.
- **Eyelines / movement:** Jalil tilts his head, lays one hand on the counter, smiles with closed lips; reaction only,
  no lip movement (storyboard). Kuddus does not move.
- **Audio:** S020 "জলিল জিগাইল, 'কী খাতির চাচা?'" (85.36–87.25 s).
- **Transition in → out:** cut from 08 at f2040 → cut at f2101.
- **Notes:** the back of Kuddus's head overlaps Jalil's left ear by about 20 px. His face stays clear.

### 10 · মন্ত্রীর ফোন — The minister's phone call
- **Time:** 87.54–96.29 s · f2101–2311 (210 f) · S021
- **Location:** `bazaar`, the bench. Geography: Kuddus left of centre, Jalil behind the counter at the right, one
  listener at the left edge.
- **Size / angle / composition:** medium shot of Kuddus's upper body, eye level, three-quarter.
- **Focal subject:** the hand that points at his own chest and then reaches forward.
- **Camera:** `(1480, 640, 2.2)` (clamped cx 1484) → `(1440, 620, 2.4)`, slow push-in over f2101–2311 (210 f), settling
  at f2311. Motivation: the punchline ("আপনারে ছাড়া আমার চলে না") is the end of the lie, so the frame closes on him.
- **Layers:** FG the listener (1150). MG Kuddus (1420, seat 873, 1.15, three-quarter, one shoulder leaning). BG Jalil,
  the counter, the kettle.
- **Eyelines / movement:** he points to his chest, then extends the hand toward Jalil; the gesture is natural and a
  little funny, never cartoonish.
- **Audio:** S021 (87.87–95.79 s).
- **Transition in → out:** cut from 09 at f2101 → cut at f2311.

### 11 · জলিলের ঠাট্টা — Jalil's joke
- **Time:** 96.29–100.08 s · f2311–2402 (91 f) · S022
- **Location:** `bazaar`, the counter. Geography: Kuddus's back in the foreground left, Jalil leaning over the counter.
- **Size / angle / composition:** medium shot, eye level, wider than 09 so that the counter and the gesture are visible.
- **Focal subject:** Jalil's hand sweeping toward the shop.
- **Camera:** fixed `(1470, 640, 1.9)` (clamped cx 1415), 91 f.
- **Layers:** FG Kuddus (1420, seat 873, 1.15, back view). MG the counter. BG Jalil (1560, 832, 0.85, leaning forward),
  the stall wall, the shelves.
- **Eyelines / movement:** Jalil leans over the counter and points at the shop; a short pause before Kuddus reacts.
- **Audio:** S022 "জলিল কইল, 'মন্ত্রী সাহেবরে একদিন চা খাওয়াইতে নিয়া আইয়েন।'" (96.83–99.71 s).
- **Transition in → out:** cut from 10 at f2311 → cut at f2402.

### 12 · দোকান নিয়ে কুদ্দুসের উত্তর — Kuddus's reply about the shop
- **Time:** 100.08–106.75 s · f2402–2562 (160 f) · S023–S025
- **Location:** `bazaar`, the bench. Geography: Kuddus in the left third, Jalil behind the counter in the middle, the
  kettle and the stove at the right.
- **Size / angle / composition:** medium close-up, eye level, Kuddus in three-quarter view with Jalil behind him
  (storyboard).
- **Focal subject:** the smile at one corner of Kuddus's mouth.
- **Camera:** fixed `(1600, 585, 3.0)`, 160 f. No move: the joke lands in a still frame, and the next shot opens out.
- **Layers:** FG Kuddus (1420, seat 873, 1.15, three-quarter). MG the counter and the cup at (1545, 689). BG Jalil
  (1560, 832, 0.85), the kettle, the stall wall.
- **Eyelines / movement:** Kuddus puts the cup down, one eyebrow up, a one-sided smile; on S024 Jalil behind him laughs
  lightly (shoulders, closed mouth); on S025 Kuddus laughs too. The two listeners are off-screen left; their laughter is
  heard, not seen.
- **Audio:** S023 (100.46–103.49 s); S024 "সবাই হাসল।" (104.31–104.98 s); S025 "চাচাও হাসলেন।" (105.70–106.41 s).
- **Transition in → out:** cut from 11 at f2402 → 12-frame cross-dissolve centred on f2562 into 13a, inside the 0.69 s
  pause after S025 (the storyboard: from the end of this laughter to a quiet bazaar picture).
- **Notes:** the storyboard's "quiet bazaar picture" after the laughter is the opening of 13a: the dissolve runs
  f2556–f2568 and S026 starts at f2570, so the still wide of the stall is silent for 2 frames before the narration
  resumes. Only 8 frames are left in this shot after the laugh ends (f2554).

### 13 · পোলার জন্য পাঞ্জাবি — The panjabi for the son
- **Time:** 106.75–133.92 s · f2562–3214 (652 f) · S026–S033
- **Location:** `bazaar(avoid_blue=True)` (the one blue shirt in the cloth shop is recoloured so it cannot be mistaken
  for Babu's shirt). 13a: the tea stall, the lane on the left. 13b: in front of the cloth shop.
- **Size / angle / composition:** 13a medium-wide, eye level, the stall on the right two thirds (approved panel 13a).
  13b medium, eye level, Kuddus in front of the shop (approved panel 13b).
- **Focal subject:** 13a Kuddus's open hands against the listeners' folded arms; 13b the panjabi against his chest.
- **Camera:** 13a fixed `(1209, 640, 1.35)` (clamped cx 1209) for f2562–3042, the 20 s hold. 13b `(640, 600, 1.5)` →
  `(646, 604, 1.56)`, the approved 4 % push over f3042–3214 (172 f), settling at f3214.
- **Layers:** 13a FG the listeners (1000 and 760); MG Kuddus on the bench (1420), the counter; BG the stall wall. 13b FG
  Kuddus (400, 1000, 1.2) and the folded panjabi (400, 762); MG the neighbour (740, 990, 1.1), the shop front; BG the
  shop's dark interior, the lane.
- **Eyelines / movement:** 13a Kuddus tells the story with open hands; the listeners do not believe him and do not
  interrupt. 13b he holds the panjabi to his chest, looks at it, then at the neighbour; the empty hanger stays on the
  rail at (575, 468).
- **Audio:** 13a S026–S031 (107.10–126.15 s), "তবু তিনি একই কথা কইতেন"; 13b S032–S033 (127.34–133.33 s).
- **Transition in → out:** dissolve from 12 at f2562 → cut at f3042 (in the 1.19 s pause before S032) → cut at f3214.

### 14 · হাসির মাঝখানে একা — Alone in the laughter
- **Time:** 133.92–151.00 s · f3214–3624 (410 f) · S034–S037
- **Location:** `bazaar`, the same stall. Geography: Kuddus at the left end of the front bench (x 1340); the two
  listeners far left on the lane (700 and 540); the empty bench between them; Jalil behind the counter.
- **Size / angle / composition:** static medium-wide, eye level, with a large empty middle (storyboard).
- **Focal subject:** Kuddus alone with his cup.
- **Camera:** fixed `(1150, 640, 1.32)`, 410 f. The pack view for shot 14 is `(1209, 640, 1.35)`; the plan shifts 59 px
  left so the left listener's head (x 450–630) is inside the frame.
- **Layers:** FG the listeners (700, 1000, 1.1 and 540, 1010, 1.1). MG the empty bench, Kuddus (1340, seat 873, 1.15).
  BG Jalil (1560, 832, 0.85), the counter.
- **Eyelines / movement:** Kuddus looks at his cup, raises his face once, looks back at the tea. The listeners talk
  among themselves and laugh on S037; nobody looks at him.
- **Audio:** S034–S036 (134.54–147.28 s); S037 "এই কথা শুনেও মানুষ হাসছিল।" (148.53–150.45 s).
- **Transition in → out:** cut from 13 at f3214 → cut at f3624.

### 15 · রহিমার সংসার — Rahima's household
- **Time:** 151.00–161.33 s · f3624–3872 (248 f) · S038–S040
- **Location:** `rahima_yard`. Geography: the house across the middle with its window (575–1146) and door (1325–1571);
  the veranda chair at 1225; the tubewell and the bamboo fence at the far left; the pot at the far right.
- **Size / angle / composition:** wide, eye level, the mother working in the foreground yard, the son on the veranda.
- **Focal subject:** the mother at her work.
- **Camera:** `(960, 540, 1.0)` → `(880, 600, 1.2)`, slow push-in over f3624–3872 (248 f), settling at f3872.
  Motivation: S040 ("মা মানুষের বাড়িতে কাজ কইরা আমারে বড় করছিল") names her, so the frame moves toward her.
- **Layers:** FG Rahima (700, 985, 1.1) with the cloth bag and folded clothes beside her. MG the yard. BG the house,
  Rashed seated on the veranda chair (1225, seat 747, scale 0.55) with a school notebook on his lap.
- **Eyelines / movement:** Rahima tidies the folded work clothes beside her small cloth bag, looks at her son once,
  returns to work; Rashed looks up from the
  notebook toward her. He sits on the chair because the rig has no floor-sitting pose (the pack view shows him standing).
- **Audio:** S038–S040 (151.51–160.71 s).
- **Transition in → out:** cut from 14 at f3624 → cut at f3872.

### 16 · মা ও ছেলের খাবার — Mother and son at the meal
- **Time:** 161.33–178.71 s · f3872–4289 (417 f) · S041–S045
- **Location:** `rahima_room`. Geography: the bed at the left under the window (177–576, mattress top y 686); a small
  table in front of it; the floor mat to the right; the door at the far right.
- **Size / angle / composition:** 16a medium two-shot, eye level, both seated on the edge of the bed, the bowl between
  them. 16b close insert of the bowl and their hands, then a tilt up to a closer two-shot.
- **Focal subject:** the one bowl.
- **Camera:** 16a fixed `(600, 660, 1.75)`, f3872–4145. 16b `(385, 700, 3.2)` → `(450, 500, 2.5)`: fixed for
  f4145–4200, then a tilt up and slight pull-back over f4200–4260 (60 f), holding to f4289. Motivation: the bowl is pushed to the
  son, and his look goes from the food to his mother, so the frame follows his look up.
- **Layers:** FG the small table (385, top y 720) and the bowl. MG Rahima (290, seat 686, scale 0.95) and Rashed (480,
  seat 686, 0.95). BG the window and its curtains, the wall.
- **Eyelines / movement:** Rahima pushes the bowl toward him and watches him eat; she has no bowl of her own. Rashed
  looks at the food, then at her.
- **Audio:** 16a S041–S043 (161.93–172.09 s); 16b S044–S045 (173.34–177.93 s), "যদিও অনেক দিন দুপুরে কিছু খাওয়া হইত না".
- **Transition in → out:** cut from 15 at f3872 → cut at f4145 (in the 1.25 s pause) → cut at f4289.
- **Notes:** the storyboard has them on a floor mat; the rig has no floor-sitting pose, so they sit on the edge of the
  bed with the bowl on a small table at lap height (the approved pack view shows them standing).

### 17 · কাশি — The cough
- **Time:** 178.71–195.92 s · f4289–4702 (413 f) · S046–S051
- **Location:** `rahima_room`. Geography: 17a/17b at the bed under the window: Rahima on the bed's edge, a small table
  at the bed's end with a glass of water and a cloth. 17c: the same bed, Rashed standing at its left.
- **Size / angle / composition:** 17a profile medium shot, eye level. 17b hand insert on the cloth. 17c medium two-shot.
- **Focal subject:** 17a the cough; 17b the small red stain; 17c the mother's refusal.
- **Camera:** 17a fixed `(520, 600, 2.0)`, f4289–4394. 17b fixed `(665, 705, 4.0)`, f4394–4480. 17c fixed
  `(505, 610, 1.9)` (clamped cx 505), f4480–4702. No moves: the storyboard asks for a restrained, real scene.
- **Layers:** 17a FG the table with the glass (620, 720) and the cloth (665, 720). MG Rahima (420, seat 686, 1.0,
  profile). BG the window, the wall. 17b FG the cloth and her hand. 17c FG Rashed (300, 985, 1.1, three-quarter); MG
  Rahima (500, seat 686, 1.0, front); BG the window.
- **Eyelines / movement:** 17a the shoulders rise, she leans forward, the hand comes to her mouth. 17b the cloth shows
  a small red stain. 17c Rashed stands over her; she looks up at him and shakes her head; no lip movement.
- **Audio:** 17a S046–S047 (179.50–182.76 s); 17b S048 "পরে কাশির লগে মাঝে মাঝে রক্তও বাইর হইত।" (183.40–186.13 s);
  17c S049–S051 (187.17–195.38 s).
- **Transition in → out:** cut from 16 at f4289 → cuts at f4394 and f4480 (in pauses) → cut at f4702.

### 18 · ডাক্তারের কাগজ — The doctor's paper
- **Time:** 195.92–202.83 s · f4702–4868 (166 f) · S052–S053
- **Location:** 18a `doctor_desk` (the wooden surface, seen from above). 18b `rahima_room`, the plain wall between the
  window and the shelf — the visit is staged in the family's room (assumption; see Appendix C).
- **Size / angle / composition:** 18a top-down insert. 18b close-up of Rashed's face, eyes down.
- **Focal subject:** the prescription passing from one hand to the other.
- **Camera:** 18a fixed `(960, 540, 1.0)`, f4702–4822. 18b fixed `(900, 330, 2.6)`, f4822–4868. The cut at f4822 is a
  proposal (middle of the 0.65 s pause between S052 and S053).
- **Layers:** 18a FG the doctor's forearm and hand from the right with the slip; MG Rashed's hand from the lower left;
  BG the boards. 18b FG Rashed's head and shoulders (900, ground 782, 1.1); BG the wall, the shelf at the right.
- **Eyelines / movement:** the doctor's hand gives the slip, Rashed's hand takes it; he looks down at it; the worry
  changes his face. The doctor's face is never shown.
- **Audio:** S052 (196.43–200.58 s); S053 "পরীক্ষা করানো দরকার।" (201.23–202.34 s).
- **Transition in → out:** cut from 17 at f4702 → cut at f4822 (proposal) → cut at f4868.

### 19 · টাকা নেই — No money
- **Time:** 202.83–205.00 s · f4868–4920 (52 f) · S054
- **Location:** `rahima_room`. 19a the floor at the near edge of the mat (the mat is 555–1320 × 859–1014; the notes
  and coins lie on the earthen floor just below its near edge, y 1020–1060). 19b the same wall as 18b.
- **Size / angle / composition:** 19a close insert of two hands over the mat. 19b extreme close-up on the eyes.
- **Focal subject:** the few notes and coins.
- **Camera:** 19a fixed `(940, 900, 3.0)` (clamped cy 900), f4868–4900. 19b fixed `(900, 345, 3.6)`, f4900–4920. Both
  cuts are proposals (the shot is only 52 f).
- **Layers:** 19a FG the hands, the notes, the coins; BG the mat. 19b FG Rashed's eyes; BG the wall.
- **Eyelines / movement:** he counts the notes twice and closes his hand over them; his eyes go down. No melodrama.
- **Audio:** S054 "আমার কাছে টাকা আছিল না।" (203.31–204.62 s).
- **Transition in → out:** cut from 18 at f4868 → cut at f4900 (proposal) → cut at f4920.

### 20 · স্কুলের তহবিল — The school fund
- **Time:** 205.00–228.54 s · f4920–5485 (565 f) · S055–S061
- **Location:** `school_office`. Geography: the blackboard at the left (236–756), the open door (822–1118), the table
  (1050–1610, top y 760) with the iron drawer unit under it, the window at the right (1180–1776), the key on a nail in
  the wall at (1212, 306).
- **Size / angle / composition:** medium-wide, eye level, the table and the drawer right of centre (approved panel 20).
- **Focal subject:** the open drawer with the notes, and the pen above it.
- **Camera:** `(1060, 590, 1.3)` → `(1270, 630, 1.5)`: fixed for f4920–5235 (S055–S058), then the panel's optional push toward the drawer over f5235–5485 (250 f), settling at f5485. The end frame keeps the key on
  the wall (y 306) and both heads inside.
- **Layers:** FG the table, the open drawer (1396–1534, 800–850) and the notes (1465, 813). MG Rashed (1215, seat 783,
  1.0) writing. BG the blackboard, the door, Head Sir (1690, 985, 1.0) with a file.
- **Eyelines / movement:** Rashed writes, pen tip on the page (1256, 774), head tilted to it; Head Sir reads his file.
  On S061 Rashed's eyes go to the key on the wall.
- **Audio:** S055–S058 (205.40–217.60 s) over the still frame; the push runs under S059–S061 (218.63–228.01 s),
  "টাকাটা রাখা থাকত হেড স্যারের টেবিলের ড্রয়ারে। ড্রয়ারের চাবি কোথায় থাকে, আমি জানতাম।"
- **Transition in → out:** cut from 19 at f4920 → cut at f5485.
- **Notes:** S060 has low-confidence timing (interpolated); the push is tied to S060–S061 and must be re-checked if the
  timing is revised.

### 21 · রাতের মা — The mother at night
- **Time:** 228.54–244.50 s · f5485–5868 (383 f) · S062–S067
- **Location:** `rahima_room` (flat night palette, no gradient). Geography: the bed at the left under the window, the low stool by the
  door (1280), the hanging hurricane lantern (975, 540) as the light source, the small table at the bed's end.
- **Size / angle / composition:** 21a wide, eye level. 21b a pan from the door to the bed following the son. 21c medium
  two-shot on the edge of the bed.
- **Focal subject:** 21a the cough in the dark room; 21b the glass of water; 21c the mother sitting beside him.
- **Camera:** 21a fixed `(960, 540, 1.0)`, f5485–5553. 21b `(1250, 600, 1.4)` (clamped cx 1234) → `(640, 640, 1.5)`
  (clamped cx 640), pan left over f5553–5653 (100 f), settling at f5653. 21c fixed `(505, 590, 1.9)`, f5653–5868.
  Motivation: he gets up and carries the glass to her, so the frame goes with him.
- **Layers:** 21a FG the stool and Rashed (1280, seat 891, 1.1); MG the room; BG the bed with Rahima (lying form), the
  window. 21b FG Rashed carrying the glass; MG the table; BG Rahima sitting up on the bed (300, seat 686, 1.0). 21c FG
  Rashed (290, seat 686, 1.1, three-quarter) and Rahima (500, seat 686, 1.0, front) on the bed's edge; BG the window.
- **Eyelines / movement:** 21a the mother's cough; 21b Rashed stands, takes the glass, gives it to her; she drinks and
  lies down. 21c she asks, he answers with a small shake of the head, and she stays beside him.
- **Audio:** 21a S062 (229.06–230.89 s); 21b S063–S064 (231.88–235.20 s); 21c S065–S067 (235.91–244.16 s).
- **Transition in → out:** cut from 20 at f5485 → cuts at f5553 and f5653 (in pauses) → cut at f5868.
- **Notes:** the storyboard has Rashed on the floor by the door and S063 says he sat in the courtyard; the plan keeps
  him inside on a low stool, as the approved pack view does.

### 22 · শেষবার মায়ের কথা — The mother's last words
- **Time:** 244.50–254.29 s · f5868–6103 (235 f) · S068–S070
- **Location:** `rahima_room`. Geography: the bed under the window; Rahima lying with her head on the pillow at the left;
  Rashed on a low stool at the bed's end (660).
- **Size / angle / composition:** 22a close-up of the two hands on the quilt. 22b medium two-shot: her profile on the
  pillow, his face toward the camera and lowered (the rig has no left-facing profile).
- **Focal subject:** her fingers resting on his hand.
- **Camera:** 22a fixed `(560, 650, 3.4)`, f5868–5950. 22b fixed `(533, 600, 1.8)` (clamped cx 533), f5950–6103. The cut
  at f5950 is a proposal (S068 ends at 249.36 s; the pause before S069 is 0.63 s).
- **Layers:** 22a FG her hand (499, 674) and his hand (520, 664); BG the quilt. 22b FG Rashed (660, seat 891, 1.1); MG
  the bed; BG Rahima's head on the pillow, the window.
- **Eyelines / movement:** she holds his hand; he wants to say something and does not; her fingers settle on his hand.
  No crying, no heavy music.
- **Audio:** S068–S069 (244.83–251.21 s); S070 "আমি কোনো উত্তর দিলাম না।" (252.70–253.86 s).
- **Transition in → out:** cut from 21 at f5868 → cut at f5950 (proposal) → cut at f6103.
- **Notes:** the approved pack view for shot 22 shows both standing at `(565, 700, 1.7)`; the plan follows the
  storyboard (she lies, he sits low).

### 23 · স্কুলের দিকে যাত্রা — The walk to school
- **Time:** 254.29–261.04 s · f6103–6265 (162 f) · S071–S072
- **Location:** `lane_night`. Geography: the lane runs to the small house at the centre (910–1193, 653–808); a
  tin-roofed house with a teal door on the left (door 231–401, 670–926); a dark house wall and a brown door on the
  right; bamboo fences at both front corners; the tubewell at the far right.
- **Size / angle / composition:** wide, eye level, Rashed seen from behind in the middle of the lane.
- **Focal subject:** the small key in his hand.
- **Camera:** fixed `(960, 540, 1.0)`, 162 f. No move: he walks away from the camera, and the frame stays where he left.
- **Layers:** FG the fences and the pot at the left, the tubewell at the right. MG Rashed (900, 1000, 1.15, back view).
  BG the lane, the small house, the trees.
- **Eyelines / movement:** he looks back once toward his house (the head turns from back to three-quarter and back),
  then walks up the lane toward the school, away from the camera. The back-view walk is not solved in the rig
  (Appendix D).
- **Audio:** S071 "রাত একটু গভীর হইলে স্কুলের দিকে গেলাম।" (254.69–257.09 s); S072 "পেছনের জানালাটা আগে থেকেই একটু ভাঙা
  আছিল।" (258.25–260.64 s) — the broken window is shown at the head of shot 24.
- **Transition in → out:** cut from 22 at f6103 → cut at f6265.

### 24 · কুদ্দুসের চোখে পড়া — Seen by Kuddus
- **Time:** 261.04–280.75 s · f6265–6738 (473 f) · S073–S079
- **Location:** 24a `school_office` (night palette), the table and the drawer. 24b `school_window`: from inside the
  office through the window to the back lane at dusk.
- **Size / angle / composition:** 24a medium insert, eye level, the open drawer in the centre (approved panel 24a).
  24b medium-wide from inside, the window frame filling the picture (approved panel 24b).
- **Focal subject:** 24a the notes in the hand above the empty drawer; 24b the distance between the seated man and the
  boy walking away.
- **Camera:** 24a fixed `(1300, 700, 1.9)` (clamped cx 1295), f6265–6438. 24b fixed `(960, 500, 1.25)` (clamped cy 508),
  f6438–6738. No cut between Kuddus's look and Rashed's walk.
- **Layers:** 24a FG the table, the open drawer; MG Rashed's hands and the notes (1238, 742); BG the dark wall and
  window. 24b FG the window frame and the desk corner; MG Rashed's back (1225, 838, 0.95); BG the lane, Kuddus on the
  slab (536, seat 593, 0.45), the dusk.
- **Eyelines / movement:** 24a Rashed's right hand is in the drawer, the left holds the bundle; no one else is in the
  room. 24b Kuddus looks up; Rashed does not stop and walks on quickly. Kuddus says nothing.
- **Audio:** 24a S073–S075 (261.46–267.69 s); 24b S076–S079 (268.83–280.25 s).
- **Transition in → out:** cut from 23 at f6265 → cut at f6438 (in the 1.14 s pause before S076) → cut at f6738.
- **Notes:** S073 has medium timing confidence.

### 25 · হাসপাতালে মাকে নিয়ে যাওয়া — Taking mother to the hospital
- **Time:** 280.75–311.83 s · f6738–7484 (746 f) · S080–S090
- **Location:** `hospital`. Geography: the bed across the left two thirds (380–1000, mattress top y 830) under the
  privacy curtain; the corridor wall and the treatment-room door behind; the medicine counter at the right
  (1250–1850, top y 794).
- **Size / angle / composition:** 25a bed-side medium, eye level (approved panel 25a). 25b medium two-shot at the
  medicine counter (approved panel 25b).
- **Focal subject:** 25a the slip passing from the doctor's hand to the son's; 25b the slip between Rashed and Kuddus.
- **Camera:** 25a fixed `(900, 700, 1.5)` (clamped cy 720), f6738–7116. 25b fixed `(1320, 640, 1.6)` (clamped cx 1320),
  f7116–7484, the 15.3 s hold: the stillness is the point.
- **Layers:** 25a FG the doctor's sleeve and the slip (1372, 618); MG Rashed (1150, 1010, 1.1) and the bed with Rahima;
  BG the curtain and the wall. 25b FG Rashed (1180, 1000, 1.1) and Kuddus (1520, 1000, 1.1); MG the counter and the
  nurse (1770, 960, 0.95); BG the corridor wall.
- **Eyelines / movement:** 25a the doctor's forearm enters from the right edge; the doctor's face is never shown.
  25b Kuddus looks at Rashed, then at the slip in his hand, and says nothing; Rashed gives salam and turns away on S090.
- **Audio:** 25a S080–S085 (281.28–296.02 s); 25b S086–S090 (296.95–311.17 s).
- **Transition in → out:** cut from 24 at f6738 → cut at f7116 (in the 0.93 s pause before S086) → cut at f7484.

### 26 · মায়ের মৃত্যু — The mother's death
- **Time:** 311.83–355.58 s · f7484–8534 (1050 f) · S091–S105
- **Location:** `hospital`, the same bed. Geography: the head of the bed at the left; the small table with the water
  glass (300, 830); the cloth bag beside the pillow (478, 852); the stool at 1090.
- **Size / angle / composition:** 26a bed-side medium from the foot of the bed (approved panel 26a). 26b closer medium
  on Rashed with the bag in the left of the frame (approved panel 26b).
- **Focal subject:** 26a the hand on the quilt and the son's face; 26b the white school shirt in his hands.
- **Camera:** 26a fixed `(700, 680, 1.6)`, f7484–8098 (the 15.8 s hold). 26b fixed `(820, 770, 1.9)`, f8098–8534 (the
  17.0 s hold). No push: the stillness is the scene.
- **Layers:** 26a FG the bed, the glass, Rashed on the stool (1090, seat 879, 1.1); MG the nurse behind the bed (600,
  1000, 0.95); BG the curtain, the wall. 26b FG Rashed and the shirt (1090, 822); MG the bed, the bag; BG the curtain.
- **Eyelines / movement:** 26a Rahima lies still, one hand outside the quilt; the nurse straightens the sheet; Rashed
  calls; no answer; the nurse looks at him; he still does not understand. 26b he opens the bag and finds his own washed
  school shirt; the nurse has gone.
- **Audio:** 26a S091–S099 (312.47–336.85 s); 26b S100–S105 (338.00–355.01 s).
- **Transition in → out:** cut from 25 at f7484 → cut at f8098 (in the 1.15 s pause before S100) → cut at f8534.
- **Notes:** no graphic death; the mother's hand, the shirt and the son's reaction carry it.

### 27 · হারানো টাকা — The missing money
- **Time:** 355.58–370.42 s · f8534–8890 (356 f) · S106–S110
- **Location:** `school_office`, the day after the burial. Geography: Head Sir at the drawer unit (1370–1540) on the
  right, Rashed standing left of the table, the account book on the table (1225, 778), the key on the wall (1212, 306).
- **Size / angle / composition:** 27a medium two-shot at the drawer. 27b medium two-shot that pushes toward Rashed.
- **Focal subject:** the empty drawer, then Rashed's lowered head.
- **Camera:** 27a fixed `(1200, 640, 1.5)`, f8534–8677. 27b `(1180, 640, 1.45)` → `(1040, 630, 1.7)`, slow push-in over
  f8677–8890 (213 f), settling at f8890. Motivation: S110 ("আমি মাথা নিচু কইরা দাঁড়াইয়া রইলাম") is the boy's answer, so
  the frame moves from the drawer to him.
- **Layers:** FG the table and the open drawer. MG Head Sir (1460, 1000, 1.1) and Rashed (900, 1000, 1.1). BG the
  blackboard, the door, the window.
- **Eyelines / movement:** Head Sir opens the drawer, searches, stops; his eyes go to the account book; he turns to
  Rashed and asks; Rashed lowers his head.
- **Audio:** 27a S106–S107 (356.13–361.03 s); 27b S108–S110 (362.03–370.21 s).
- **Transition in → out:** cut from 26 at f8534 → cut at f8677 (in the 1.0 s pause) → cut at f8890.

### 28 · সন্দেহ — Suspicion
- **Time:** 370.42–376.25 s · f8890–9030 (140 f) · S111–S112
- **Location:** `school_office`. Geography: Rashed left of the table, the table between them, Head Sir at the right in
  front of the window.
- **Size / angle / composition:** medium two-shot, eye level, the table as the dividing line.
- **Focal subject:** the papers in Head Sir's hand and Rashed's silence.
- **Camera:** fixed `(1300, 640, 1.5)` (clamped cx 1280), 140 f.
- **Layers:** FG Rashed (900, 1000, 1.1, three-quarter) and Head Sir (1700, 1000, 1.1, front). MG the table and the
  drawer unit. BG the door, the window.
- **Eyelines / movement:** Head Sir asks with the papers in his hand; Rashed looks at him, then lowers his eyes; his
  hands stay at his sides.
- **Audio:** S111 "স্যার আবার জিগাইলেন, 'তুই নিছস?'" (370.66–373.53 s); S112 "আমি কিছু কইলাম না।" (374.64–375.65 s).
- **Transition in → out:** cut from 27 at f8890 → cut at f9030.

### 29 · মানুষের বিচার — The village's judgment
- **Time:** 376.25–395.67 s · f9030–9496 (466 f) · S113–S116
- **Location:** `school_office`. Geography: Rashed in the middle with the open door directly behind him; a neighbour at
  his left; a neighbour and a teacher whispering at his right; two backs at the frame edges.
- **Size / angle / composition:** medium, eye level, seen through the gap between two shoulders (approved panel 29).
- **Focal subject:** the boy alone in the gap.
- **Camera:** fixed `(960, 540, 1.0)` for the 466 f hold. The frame does not move; the pressure comes from the
  foreground.
- **Layers:** FG two backs (160 and 1760, ground 1420, scale 1.6). MG Rashed (900, 1000, 1.1) between the watchers
  (540, 1220, 1420). BG the door, the table, the blackboard.
- **Eyelines / movement:** one man whispers behind his hand; another looks at Rashed with suspicion; Rashed does not
  react.
- **Audio:** S113–S116 (376.89–395.15 s). S115 has medium timing confidence.
- **Transition in → out:** cut from 28 at f9030 → cut at f9496.

### 30 · কুদ্দুসের প্রবেশ — Kuddus enters
- **Time:** 395.67–400.33 s · f9496–9608 (112 f) · S117
- **Location:** `school_office`. Geography: the door in the middle of the wall (822–1118); Kuddus on the threshold;
  Rashed to the left of the door; Head Sir at the right.
- **Size / angle / composition:** 30a interior wide, eye level, the doorway empty except for Kuddus. 30b doorway
  medium, eye level.
- **Focal subject:** Kuddus in the doorway.
- **Camera:** 30a fixed `(960, 540, 1.0)`, f9496–9540. 30b fixed `(960, 600, 1.6)`, f9540–9608. The cut at f9540 is a
  proposal (S117 runs 396.22–399.77 s; the cut is placed 1.7 s into the sentence, on "স্কুলের বারান্দায়").
- **Layers:** FG Rashed (560, 1000, 1.1, three-quarter) and Head Sir (1700, 1000, 1.1). MG the room. BG Kuddus
  (965, 935, 1.05) in the door frame, the daylight of the yard behind him.
- **Eyelines / movement:** he looks inside; his head turns slightly to Rashed, then to Head Sir (front view with a
  small lean, then three-quarter). Nobody speaks.
- **Audio:** S117 "ঠিক তখন কুদ্দুস চাচা স্কুলের বারান্দায় আইসা দাঁড়াইলেন।" (396.22–399.77 s).
- **Transition in → out:** cut from 29 at f9496, leaving the space behind the door empty (storyboard) → cut at f9540
  (proposal) → cut at f9608.

### 31 · টাকাটা আমি নিয়েছি — "I took the money"
- **Time:** 400.33–410.79 s · f9608–9859 (251 f) · S118–S120
- **Location:** `school_office`, the doorway. Geography: the door frame behind him, daylight behind his head.
- **Size / angle / composition:** medium close-up, eye level, static three-quarter (approved panel 31).
- **Focal subject:** his eyes going from Head Sir to the floor.
- **Camera:** fixed `(965, 560, 3.2)` (clamped cx 960, cy 541), 251 f. No push, no shake.
- **Layers:** FG Kuddus (965, 935, 1.05, three-quarter). BG the door frame and the yard.
- **Eyelines / movement:** he stands straight, shoulders low, hands at his sides; he says the line, closes his mouth and
  looks down. No hero pose.
- **Audio:** S118 "কইলেন, 'টাকাডা আমি নিছি।'" (400.88–403.69 s); S119 "হেড স্যার অবাক হইয়া জিগাইলেন, 'আপনি?'"
  (404.81–406.96 s); S120 "চাচা কইলেন, 'হ।'" (407.28–410.11 s).
- **Transition in → out:** cut from 30 at f9608 → cut at f9859.

### 32 · হেডস্যারের প্রশ্ন — The Head Sir's questions
- **Time:** 410.79–424.04 s · f9859–10177 (318 f) · S121–S125
- **Location:** `school_office`. Geography: Kuddus at the door (965), Head Sir at the right end of the table (1500) with
  his hand on it.
- **Size / angle / composition:** medium two-shot, eye level, Kuddus left, Head Sir right. The storyboard puts Head
  Sir on the left third; the approved panel 31 has Kuddus facing right toward him, and the rig has no left-facing
  three-quarter view, so the sides stay as in panel 31 (Appendix C).
- **Focal subject:** the silence between the two men.
- **Camera:** 32a fixed `(1240, 620, 1.7)` (clamped cx 1215), f9859–10027. 32b `(1240, 620, 1.7)` → `(1100, 610, 1.9)`,
  slow push-in over f10027–10177 (150 f), settling at f10177. Motivation: S124 ("কুদ্দুস চাচা মাথা নিচু কইরা রইলেন")
  turns the question onto him.
- **Layers:** FG Kuddus (965, 935, 1.05, three-quarter) and Head Sir (1500, 1000, 1.1). MG the table. BG the window,
  the door.
- **Eyelines / movement:** Head Sir's hand rests on the table; Kuddus does not move his hands; they look at each other;
  Kuddus lowers his head on S124.
- **Audio:** 32a S121–S123 (411.49–417.31 s); 32b S124–S125 (418.31–423.59 s). S121 has medium and S123 low timing
  confidence.
- **Transition in → out:** cut from 31 at f9859 → cut at f10027 (in the 1.0 s pause) → cut at f10177.

### 33 · সাত দিন — Seven days
- **Time:** 424.04–428.92 s · f10177–10294 (117 f) · S126–S127
- **Location:** `school_office`, the doorway. Geography: Kuddus at 965; his right hand hangs at his side in front of the
  lower door frame.
- **Size / angle / composition:** 33a close-up of the hand. 33b close-up of the face.
- **Focal subject:** the hand that rises a little and goes back down.
- **Camera:** 33a fixed `(1040, 760, 3.4)`, f10177–10250. 33b fixed `(980, 570, 3.0)`, f10250–10294. The cut at f10250
  is a proposal (middle of the 0.81 s pause between S126 and S127).
- **Layers:** 33a FG the hand (1035, 785 → 1040, 742); BG the lower door frame and the floor. 33b FG Kuddus's head; BG
  the door frame.
- **Eyelines / movement:** the hand rises slightly, does not plead, and lowers; his face is still, eyes down.
- **Audio:** S126 "চাচা কইলেন, 'সাত দিন সময় দেন।" (424.52–426.73 s); S127 "টাকাডা ফেরত দিমু।'" (427.54–428.42 s).
- **Transition in → out:** cut from 32 at f10177 → cut at f10250 (proposal) → cut at f10294.

### 34 · শেষ জমি বিক্রি — Selling the last land
- **Time:** 428.92–440.12 s · f10294–10563 (269 f) · S128–S130
- **Location:** 34a/34c `lane` (day): the open ground between the left house and the path is the small plot behind the
  house. 34b `doctor_desk` (the wooden surface, seen from above) for the signature. 34d `school_office`.
- **Size / angle / composition:** 34a medium two-shot at the plot. 34b top-down insert of the deed and the pen.
  34c closer two-shot on the deed in the buyer's hand. 34d medium shot at the school table.
- **Focal subject:** 34a–34c the signature and the deed; 34d the notes going onto the table without hesitation.
- **Camera:** 34a fixed `(840, 680, 1.5)`, f10294–10370. 34b fixed `(960, 540, 2.2)`, f10370–10450. 34c fixed
  `(980, 700, 2.0)`, f10450–10502. 34d fixed `(1120, 640, 1.7)`, f10502–10563. The cuts at f10370 and f10450 are
  proposals inside the beat.
- **Layers:** 34a FG Kuddus (700, 980, 1.1, three-quarter) and the buyer (980, 985, 1.1); BG the plot, the houses.
  34b FG the deed, the pen and Kuddus's hand; BG the boards. 34c the same two figures, the deed at (930, 760).
  34d FG Kuddus (1000, 1000, 1.1) and the notes on the table (1150, 770); MG Head Sir seated (1215, seat 783, 1.0);
  BG the window, the door.
- **Eyelines / movement:** 34a Kuddus stands at the boundary with a hand in his pocket. 34b he signs. 34c the buyer
  holds the deed. 34d his hand puts the notes down without a pause; the bundle stays in his hand until it touches the
  table.
- **Audio:** 34a–34c S128–S129 (429.41–437.08 s); 34d S130 "জমিটাই ছিল তাঁর শেষ সম্বল।" (438.12–439.73 s). S128 has
  medium timing confidence.
- **Transition in → out:** cut from 33 at f10294 → cuts at f10370 and f10450 (proposals) → cut at f10502 → cut at f10563.

### 35 · গ্রামের অপমান — The village's insult
- **Time:** 440.12–459.38 s · f10563–11025 (462 f) · S131–S135
- **Location:** `bazaar`. Geography: the two customers on the lane at the far left (700 and 540), Kuddus alone on the
  bench at 1420, Jalil behind the counter.
- **Size / angle / composition:** 35a wide group, eye level, the same framing as 14. 35b isolated profile of Kuddus,
  eye level, medium close-up.
- **Focal subject:** 35a the customer who puts his cup down and gestures; 35b Kuddus's cup.
- **Camera:** 35a fixed `(1150, 640, 1.32)`, f10563–10845. 35b `(1420, 620, 2.4)` → `(1430, 615, 2.6)`, slow push-in
  over f10845–11025 (180 f), settling at f11025. Motivation: S134–S135 ("কিছু কইলেন না। শুধু চায়ের কাপটা নামাইয়া রাখলেন")
  are the only things he does, so the frame closes on the cup.
- **Layers:** 35a FG the customers; MG Kuddus (1420, seat 873, 1.15); BG Jalil, the counter. 35b FG Kuddus in profile;
  MG the counter and the cup (1545, 689); BG Jalil (1560, 832, 0.85), the kettle.
- **Eyelines / movement:** 35a one customer puts his cup down and gestures at Kuddus; 35b Kuddus looks toward them
  once, then at his cup, says nothing, and puts the cup down. No smile.
- **Audio:** 35a S131–S132 (440.49–451.32 s); 35b S133–S135 (452.43–458.74 s).
- **Transition in → out:** cut from 34 at f10563 → cut at f10845 (in the 1.11 s pause) → cut at f11025.

### 36 · কুদ্দুসের বাড়িতে — At Kuddus's house
- **Time:** 459.38–480.46 s · f11025–11531 (506 f) · S136–S143
- **Location:** 36a `kuddus_doorway(furnished=True)`: the room seen from inside, the open door (690–1230, 150–850) in the
  middle, the wooden cot at the left (110–630), the old almirah at the right (1440–1770). 36b `kuddus_yard`: the veranda
  of the house seen from the yard.
- **Size / angle / composition:** 36a wide interior, eye level, no figure (approved panel 36a). 36b medium-wide on the
  veranda, eye level (approved panel 36b).
- **Focal subject:** 36a the empty bed; 36b Kuddus's open hand and the door behind the boy.
- **Camera:** 36a `(960, 540, 1.0)` → `(1280, 640, 1.5)` (clamped cx 1280, cy 640), slow pan from the cot to the
  almirah over f11025–11221 (196 f), settling at f11221. 36b fixed `(1040, 640, 2.5)`, f11221–11531.
- **Layers:** 36a FG the cot; MG the door; BG the yard, the haystack, the sky. 36b FG the yard; MG Kuddus on the
  veranda chair (840, seat 676, 0.38) and Rashed in the doorway (1288, 728, 0.38); BG the house wall, the awning.
- **Eyelines / movement:** 36a nobody. 36b Kuddus looks up; Rashed gives salam with his right hand to his chest and
  looks at the ground; Kuddus gestures to sit.
- **Audio:** 36a S136–S138 (460.03–467.02 s), "ঘরের মধ্যে একটা কাঠের খাট। দেয়ালের পাশে পুরান একটা আলমারি।"; 36b S139–S143
  (468.10–479.94 s).
- **Transition in → out:** cut from 35 at f11025 → cut at f11221 (in the 1.08 s pause) → cut at f11531.

### 37 · প্রশ্ন — The question
- **Time:** 480.46–504.25 s · f11531–12102 (571 f) · S144–S150
- **Location:** `kuddus_yard`, the veranda. Geography: Kuddus seated at the left, the veranda step between them, Rashed
  standing at the right in front of the door.
- **Size / angle / composition:** two-shot, eye level, closer than 36b (approved panel 37).
- **Focal subject:** Kuddus's eyes on Rashed.
- **Camera:** fixed `(990, 610, 3.4)` (clamped cy 611) for the 571 f. No cut to either face: the question is asked and
  heard in one frame.
- **Layers:** FG the yard. MG Kuddus (840, seat 676, 0.38) and Rashed (1130, 760, 0.40). BG the house wall, the door.
- **Eyelines / movement:** Kuddus's face is turned straight at Rashed; Rashed stiffens and shifts his weight from one
  foot to the other; he stays silent.
- **Audio:** S144–S150 (480.98–503.80 s).
- **Transition in → out:** cut from 36 at f11531 → cut at f12102.

### 38 · আট হাজার টাকার স্বীকারোক্তি — "Eight thousand"
- **Time:** 504.25–511.67 s · f12102–12280 (178 f) · S151–S153
- **Location:** `kuddus_yard`, the same veranda. Geography: Rashed in front of the open door.
- **Size / angle / composition:** half-body close-up of Rashed, eye level, the dark doorway behind his head.
- **Focal subject:** his face as he answers.
- **Camera:** `(1130, 615, 4.6)` → `(1130, 610, 5.2)`, slow push-in over f12102–12280 (178 f), settling at f12280.
  Motivation: S151 ("আট হাজার") is the number he has carried for fifteen years.
- **Layers:** FG Rashed (1130, 760, 0.40). BG the house wall and the open door (1152–1288).
- **Eyelines / movement:** he raises his face to answer, then lowers his eyes; one hand at his side, the other slightly
  bent near the knee. Kuddus's question (S152) is heard off-screen.
- **Audio:** S151 (504.72–506.65 s); S152 "কী করলি টাকাডা?" (507.83–508.69 s); S153 "মায়ের চিকিৎসা করাইছি।"
  (509.92–511.02 s).
- **Transition in → out:** cut from 37 at f12102 → cut at f12280.
- **Notes:** the storyboard asks for Kuddus's shoulder behind Rashed. On the approved yard geography (Kuddus at x 840,
  Rashed at x 1130) a half-body close-up of Rashed cannot contain Kuddus, so the shot is a single (Appendix C).

### 39 · কুদ্দুসের নিজের পোলা — Kuddus's own son
- **Time:** 511.67–526.42 s · f12280–12634 (354 f) · S154–S158
- **Location:** 39a `kuddus_yard`, the veranda chair. 39b `kuddus_yard`, the old yard: Kuddus on the veranda beside the
  tin box, Babu a few steps away.
- **Size / angle / composition:** 39a close-up of Kuddus, eye level. 39b starts as a close-up of Babu's face and pulls
  back to a medium two-shot.
- **Focal subject:** 39a Kuddus's eyes; 39b the boy.
- **Camera:** 39a `(840, 600, 4.5)` → `(840, 590, 6.0)`, slow push-in over f12280–12473 (193 f), settling on his eyes at
  f12473. 39b `(1130, 625, 5.0)` → `(1000, 640, 2.6)`: fixed for f12473–12520, then a pull-back over f12520–12600
  (80 f), holding to f12634. Motivation: "আমারও একটা পোলা আছিল" ends on his eyes, and the memory opens out from the
  boy's face to the yard.
- **Layers:** 39a FG Kuddus (840, seat 676, 0.38). BG the wall. 39b FG Babu (1130, 760, 0.40) with a notebook; MG the
  tin box on the veranda (930, 722); BG Kuddus (840, seat 676, 0.38), the wall, the door.
- **Eyelines / movement:** 39a he says nothing more, then looks toward the yard (toward the camera). 39b Babu reads
  his notebook; Kuddus watches him.
- **Audio:** 39a S154–S155 (512.35–519.06 s); 39b S156–S158 (520.34–525.69 s), "নাম বাবু। তখন ক্লাস সেভেনে পড়ে।"
- **Transition in → out:** cut from 38 at f12280 → 12-frame cross-dissolve centred on f12473 into the flashback → cut
  at f12634.
- **Notes:** the flashback runs from here to the end of shot 47.

### 40 · দুইশো টাকা — Two hundred taka
- **Time:** 526.42–540.04 s · f12634–12961 (327 f) · S159–S161
- **Location:** 40a `doctor_desk` (the wooden surface, seen from above) for the open tin box. 40b `kuddus_yard`, the
  veranda.
- **Size / angle / composition:** 40a top-down insert. 40b medium two-shot, eye level.
- **Focal subject:** the empty place where the money was.
- **Camera:** 40a fixed `(960, 540, 1.0)`, f12634–12841. 40b fixed `(1000, 640, 2.6)`, f12841–12961.
- **Layers:** 40a FG the open tin box with a few papers, a folded cloth and the place where the money was kept (an
  empty fold in the cloth: the notes are gone), Kuddus's hand searching; BG the boards. 40b FG Babu (1130, 760, 0.40);
  MG the tin box (930, 722); BG Kuddus standing over it (840, 722, 0.38), the wall.
- **Eyelines / movement:** 40a the hand moves the papers aside twice. 40b Kuddus thinks he misplaced the money; Babu
  stands a few steps away.
- **Audio:** 40a S159–S160 (527.17–534.38 s); 40b S161 (535.70–539.44 s).
- **Transition in → out:** cut from 39 at f12634 → cut at f12841 (in the 1.32 s pause) → cut at f12961.
- **Notes:** Babu is not in the insert; he enters with the medium. The storyboard's "place for keeping money" is
  drawn empty, because the narration says the two hundred taka are gone (S160); if the owner wants notes visible in the
  box it is a one-line change (Appendix C). The tin box has no builder in `film/props.py`: it is a new prop for Stage 7.

### 41a · বাবুর সত্যি কথা — Babu denies it
- **Time:** 540.04–544.96 s · f12961–13079 (118 f) · S162–S163
- **Location:** `kuddus_veranda`. Geography: Babu at the left in front of the window, Kuddus on the chair at the right
  (1255) — the approved pack view for the Babu scenes.
- **Size / angle / composition:** profile close-up of Babu, eye level (storyboard).
- **Focal subject:** the hand on his chest.
- **Camera:** fixed `(790, 560, 2.6)`, f12961–13079.
- **Layers:** FG Babu (760, 1000, 1.12, profile). BG the window and its curtains.
- **Eyelines / movement:** he puts a hand to his chest and the other slightly forward; his eyes are wet but his face
  does not break.
- **Audio:** S162–S163 "পরে বাবুরে জিগাইলেন। বাবু প্রথমে অস্বীকার করছিল।" (540.62–544.37 s).
- **Transition in → out:** cut from 40 at f12961 → cut at f13079.

### 43 · দুইটা থাপ্পড় — Two slaps
- **Time:** 544.96–548.71 s · f13079–13169 (90 f) · S164
- **Location:** `kuddus_veranda`. Geography: Kuddus standing at 1010 facing right, Babu at 1250; in 43b Babu's back is
  in the foreground.
- **Size / angle / composition:** 43a side view, both bodies fully visible. 43b a new angle from behind Babu.
- **Focal subject:** the hand and the cheek.
- **Camera:** 43a fixed `(1130, 640, 1.4)`, f13079–13124. 43b fixed `(1150, 620, 1.9)`, f13124–13169. The cut at f13124
  is a proposal (the middle of S164, 545.54–548.03 s).
- **Layers:** 43a FG Kuddus (1010, 1000, 1.1, profile) and Babu (1250, 1000, 1.12, front); BG the veranda wall, the
  shelf. 43b FG Babu's back (1300, 1040, 1.3); MG Kuddus; BG the wall.
- **Eyelines / movement:** 43a the shoulder goes back, the hand rises, contact on Babu's cheek, the hand returns to
  rest. 43b the second blow: the hand arrives from the left; Babu's head turns slightly; he keeps his weight on his
  feet. No extra arms, no fall.
- **Audio:** S164 "চাচা রাগ কইরা দুইটা থাপ্পড় মারছিলেন।" (545.54–548.03 s). One low-impact contact sound, no punch effect.
- **Transition in → out:** cut from 41a at f13079 → cut at f13124 (proposal) → cut at f13169.

### 41b · বাবুর সত্যি কথা — Kuddus's eyes
- **Time:** 548.71–553.92 s · f13169–13294 (125 f) · S165
- **Location:** `kuddus_veranda`, Kuddus standing where 43 left him (1010, ground 1000, scale 1.1), front view.
- **Size / angle / composition:** extreme close-up on Kuddus's eyes, eye level.
- **Focal subject:** his eyes as the confession reaches him.
- **Camera:** fixed `(1010, 568, 4.4)`, f13169–13294. No move: the eyes do not move and neither does the frame.
- **Layers:** FG Kuddus's eyes and brow. BG the veranda wall.
- **Eyelines / movement:** he stands still and looks ahead (`hurt`); on the last words of S165 the face changes to
  `suspicious` (the eyes narrow, the brow tightens); the mouth stays closed. Babu is off-screen: his crying and his
  words are heard.
- **Audio:** S165 "পরে বাবু কান্দতে কান্দতে কইছিল, মায়ের ওষুধ কিনতে টাকা নিছে।" (549.35–553.35 s).
- **Transition in → out:** cut from 43 at f13169 → cut at f13294.
- **Notes:** the storyboard's shot 41 is "Babu's profile close-up, then a cut to Kuddus's eyes". The timing file puts
  the slaps (43) between the two halves, so the eyes are 41b and Babu's confession is carried by the sound.
### 42 · বাবাকে অবিশ্বাস — He does not believe his son
- **Time:** 553.92–570.33 s · f13294–13688 (394 f) · S166–S169
- **Location:** `kuddus_veranda`. Geography: Kuddus on the chair in the foreground right, Babu standing back at the
  left near the window.
- **Size / angle / composition:** medium two-shot, eye level, Kuddus in three-quarter view in the foreground.
- **Focal subject:** Kuddus's tightening brow.
- **Camera:** 42a fixed `(1100, 610, 2.0)`, f13294–13487. 42b `(1100, 610, 2.0)` → `(1230, 610, 2.8)`, slow push-in
  over f13487–13688 (201 f), settling on Kuddus at f13688. Motivation: S168–S169 are his own words, so the frame leaves
  Babu and stays on the father.
- **Layers:** FG Kuddus (1255, seat 863, 1.0, three-quarter). MG the shelf. BG Babu (760, 940, 0.9), the window.
- **Eyelines / movement:** the brow tightens, the eyes narrow, the fingers clench; Babu slowly lowers his hand.
- **Audio:** 42a S166–S167 (554.48–561.36 s); 42b S168–S169 (562.52–569.72 s), "আমি ওরে সবার সামনে চোর কইছিলাম।"
- **Transition in → out:** cut from 41b at f13294 → cut at f13487 (in the 1.16 s pause) → cut at f13688.
- **Notes:** at the end of the push Babu has left the frame on the left (deliberate).

### 44 · বাড়ি ছেড়ে যাওয়া — Leaving home
- **Time:** 570.33–582.17 s · f13688–13972 (284 f) · S170–S172
- **Location:** `kuddus_doorway`: the room seen from inside; the open door (690–1230, 150–850) shows the yard, the
  haystack and the way out.
- **Size / angle / composition:** locked wide, eye level; Babu's back in the doorway, Kuddus inside at the left.
- **Focal subject:** the open door after the boy has gone.
- **Camera:** fixed `(960, 540, 1.0)` for all 284 f (44a f13688–13775, 44b f13775–13972). The camera does not move;
  the night passing is a flat tint.
- **Layers:** FG Kuddus (380, 1050, 1.4, three-quarter). MG the door frame. BG Babu (960, 852, 1.2, back view), the
  yard, the haystack.
- **Eyelines / movement:** 44a Babu pauses at the threshold with a small cloth bag in his hand and nothing else;
  Kuddus's hand rises a little and does not stop him; Babu walks out into the yard (back-view walk, Appendix D). 44b Kuddus stands alone; a flat night tint (one rectangle,
  opacity 0 → 0.35, no gradient) comes over the frame over f13860–13940.
- **Audio:** 44a S170 (570.92–573.33 s); 44b S171–S172 (574.57–581.92 s), "কিন্তু রাত পার হইয়া গেল, বাবু ফিরল না।"
- **Transition in → out:** cut from 42 at f13688 → (no cut at f13775; the same locked frame) → cut at f13972.

### 45 · বাবুকে খোঁজা — Searching for Babu
- **Time:** 582.17–589.33 s · f13972–14144 (172 f) · S173–S175
- **Location:** 45a `bazaar(avoid_blue=True)`, the cloth shop (the seller is the approved crowd figure neighbour_b).
  45b `relative_yard`, the door of the relative's house. 45c `bus_stand`.
- **Size / angle / composition:** 45a medium two-shot at the shop. 45b medium-wide at the door. 45c wide at the bus
  stand, Kuddus's back in the foreground.
- **Focal subject:** 45a the seller's shake of the head; 45b the same at the relative's door; 45c the small back view
  by the bus.
- **Camera:** 45a fixed `(640, 600, 1.5)`, f13972–14031. 45b fixed `(900, 640, 1.5)`, f14031–14064. 45c fixed
  `(960, 540, 1.0)`, f14064–14144. The cuts at f14031 and f14064 are proposals on the word boundaries of S174
  ("বাজারে" ends 584.57 s, "আত্মীয়ের" starts 584.71 s, "বাসস্ট্যান্ডে" starts 586.03 s): each place is shown as it is
  named.
- **Layers:** 45a FG Kuddus (400, 1000, 1.2); MG the seller (740, 990, 1.1); BG the shop. 45b FG Kuddus (800, 1000,
  1.0); BG the relative at the door (980, 720, 0.36), the house. 45c FG Kuddus (300, 1050, 1.3, back view); MG the
  shed and the bench; BG the crowd at the bus door (1380–1730, 0.42) with a boy's back view at 1500.
- **Eyelines / movement:** at each place Kuddus asks, gets no answer and turns away; at the bus stand he starts forward
  and stops. The boy's face is never shown.
- **Audio:** S173–S174 (582.39–586.91 s); S175 "কোথাও পাইলেন না।" (587.99–588.89 s).
- **Transition in → out:** cut from 44 at f13972 → cuts at f14031 and f14064 (proposals, inside speech) → cut at f14144.

### 46 · বাবুর মা — Babu's mother
- **Time:** 589.33–599.00 s · f14144–14376 (232 f) · S176–S178
- **Location:** `kuddus_veranda`. Geography: the cot at the left (168–688, mattress top y 704) with the pillow at its
  head; a small table with the medicine bottle at the far left (90, 704); the open door at the right (1452–1746).
- **Size / angle / composition:** 46a a slow track from the bed along the cot to the door. 46b medium shot of Kuddus
  at the door.
- **Focal subject:** 46a the hand that comes to rest on the sheet; 46b Kuddus waiting.
- **Camera:** 46a `(470, 620, 1.5)` → `(1150, 620, 1.5)`, track right over f14144–14276 (132 f), settling at f14276.
  46b fixed `(1420, 620, 2.0)`, f14276–14376. Motivation: the narration follows her gaze from the bed to the door
  ("বাবুর মা প্রতিদিন দরজার দিকে চাইয়া থাকত").
- **Layers:** 46a FG the cot, the pillow, the bottle, the wife's veiled head on the pillow and her hand on the quilt
  (499, 674); MG the tea table, the chair; BG the door and Kuddus (1420, 1000, 1.05), revealed by the move. 46b FG
  Kuddus; BG the door, the hook (1752, 372).
- **Eyelines / movement:** 46a the hand settles on the sheet; Kuddus stands near the door. 46b he looks at her, then at
  the door. She is never shown as a full character: a veiled head on the pillow and one hand.
- **Audio:** 46a S176–S177 (589.78–594.47 s); 46b S178 (595.19–598.52 s). S179 (next shot) has medium timing confidence.
- **Transition in → out:** cut from 45 at f14144 → cut at f14276 (in the 0.72 s pause) → cut at f14376.

### 47 · স্ত্রীর শেষ প্রশ্ন — The wife's last question
- **Time:** 599.00–616.38 s · f14376–14793 (417 f) · S179–S185
- **Location:** `kuddus_veranda`, the cot. Geography: the wife lying with her head at the left; Kuddus seated on the
  edge of the cot at 600.
- **Size / angle / composition:** 47a medium two-shot of the bed. 47b closer two-shot: Kuddus and her hand, her head
  outside the frame. 47c close-up of Kuddus alone.
- **Focal subject:** her hand on his.
- **Camera:** 47a fixed `(520, 620, 1.5)`, f14376–14462. 47b fixed `(760, 600, 2.2)`, f14462–14661. 47c fixed
  `(640, 470, 3.4)`, f14661–14793. No moves: the pauses are the scene.
- **Layers:** 47a FG Kuddus (600, seat 704, 1.0); MG the cot; BG the pillow and her veiled head. 47b FG Kuddus's hand
  and hers on the quilt (540, 700); MG Kuddus; BG the wall. 47c FG Kuddus's head; BG the wall.
- **Eyelines / movement:** 47a she lies still. 47b her hand rests on his; a pause before he answers; he lowers his head.
  47c he stays lowered; nothing of her is in the frame.
- **Audio:** 47a S179–S180 (599.51–602.13 s); 47b S181–S183 (603.02–610.46 s), "পোলাডা কি আইল?" … "আইতেছে। খবর দিছে।";
  47c S184–S185 (611.25–615.90 s), "এইটাও ছিল একটা মিথ্যা।"
- **Transition in → out:** cut from 46 at f14376 → cuts at f14462 and f14661 (in pauses) → 12-frame cross-dissolve
  centred on f14793 into the present (the veranda, fifteen years later).

### 48 · বাসস্ট্যান্ডে দেখা — The bus stand
- **Time:** 616.38–629.08 s · f14793–15098 (305 f) · S186–S190
- **Location:** 48a `kuddus_veranda`, the present-day two-shot of panel 49. 48b `bus_stand`.
- **Size / angle / composition:** 48a two-shot on the veranda, eye level (approved panel 49). 48b long shot over
  Kuddus's shoulder, eye level (approved panel 48).
- **Focal subject:** 48a Kuddus's shake of the head; 48b the small back view by the bus.
- **Camera:** 48a fixed `(1040, 640, 1.5)`, f14793–14907. 48b fixed `(960, 540, 1.0)`, f14907–15098. The hand rises and
  lowers inside 48b; no cut.
- **Layers:** 48a FG Rashed (820, 1000, 1.1, three-quarter); MG Kuddus on the chair (1255, seat 863, 1.0); BG the
  veranda wall, the shelf, the door. 48b FG Kuddus's back (300, 1050, 1.35); MG the shed (450–850) and the bench; BG
  the young man from behind (1500, 800, 0.42) among three others, the bus (1090–1990).
- **Eyelines / movement:** 48a Rashed asks; Kuddus shakes his head. 48b Kuddus's right hand half rises and falls; the
  young man is lost among the passengers. His face is never shown.
- **Audio:** 48a S186–S187 (616.89–620.84 s); 48b S188–S190 (621.43–628.69 s). S190 has medium timing confidence.
- **Transition in → out:** dissolve from 47 at f14793 → cut at f14907 (in the 0.59 s pause) → cut at f15098.

### 49 · রাশেদকে বোঝানো — Kuddus explains
- **Time:** 629.08–653.92 s · f15098–15694 (596 f) · S191–S198
- **Location:** `kuddus_veranda`. Geography: Kuddus seated at the right, Rashed standing at the left, the cot behind
  Rashed, the wooden box on the shelf behind Kuddus, the door at the far right.
- **Size / angle / composition:** two-shot, eye level (approved panel 49), then a closer two-shot on Kuddus.
- **Focal subject:** Kuddus's open hand.
- **Camera:** 49a fixed `(1040, 640, 1.5)` for f15098–15307 (S191–S194). 49b `(1040, 640, 1.5)` → `(1210, 630, 1.9)`,
  slow push-in over f15307–15694 (387 f, the 16.1 s hold), settling at f15694. The end frame keeps Rashed's head
  (x 730–910) inside the left edge, so the push is a two-shot that leans toward Kuddus, not a single.
- **Layers:** FG Rashed. MG Kuddus, the chair. BG the wall, the shelf with the box (1150–1300, 519–569), the door.
- **Eyelines / movement:** Kuddus explains with a small hand gesture, looks at Rashed, then down; Rashed listens
  without a word.
- **Audio:** 49a S191–S194 (629.51–637.42 s); 49b S195–S198 (638.18–653.45 s), "তোরে আমি নির্দোষ কইতেছি না রাশেদ…"
- **Transition in → out:** cut from 48 at f15098 → (no cut at f15307; the push begins) → cut at f15694.

### 50 · বাবুকে হারানোর অনুশোচনা — The regret
- **Time:** 653.92–677.00 s · f15694–16248 (554 f) · S199–S205
- **Location:** `kuddus_veranda`. Geography: Kuddus on the chair, the wooden box on the shelf behind his head, Rashed
  seated on a low stool at the left.
- **Size / angle / composition:** 50a close single on Kuddus, eye level, the box in the background. 50b wide of the
  veranda with both seated.
- **Focal subject:** Kuddus's eyes closing for a moment.
- **Camera:** 50a `(1290, 600, 2.6)` → `(1300, 605, 2.9)`, slow push-in over f15694–15928 (234 f), settling at f15928.
  50b `(960, 580, 1.25)` → `(960, 560, 1.15)`, very slow pull-back over f15928–16248 (320 f), settling at f16248.
  Motivation: 50a is his sentence ("আমার পোলারে আমি দ্বিতীয়বার সুযোগ দিতে পারি নাই"); 50b is the long sitting, so the
  frame opens to the whole veranda.
- **Layers:** 50a FG Kuddus (1255, seat 863, 1.0); BG the shelf and the box, the wall. 50b FG Rashed (820, seat 880,
  1.1) on the stool; MG Kuddus; BG the cot, the window, the shelf, the door.
- **Eyelines / movement:** 50a his hands rest on his knees; at the end of the sentence his eyes close slightly and
  open again; he does not cry. 50b Rashed sits with his head down; Kuddus looks at the yard.
- **Audio:** 50a S199–S201 (654.37–663.21 s); 50b S202–S205 (664.14–676.68 s). S204 has medium timing confidence.
- **Transition in → out:** cut from 49 at f15694 → cut at f15928 (in the 0.93 s pause) → cut at f16248.

### 51 · শহরে যাওয়া — Leaving for the city
- **Time:** 677.00–683.42 s · f16248–16402 (154 f) · S206–S208
- **Location:** 51a `lane` (day): the lane between the tin-roofed house with the teal door on the left (door 231–401 ×
  670–926) and the dark house wall on the right, the small house at the end of the lane (910–1193 × 653–808), bamboo
  fences at both front corners, the tubewell at the far right. 51b `workshop`: the long bench (180–1080, top y 700) with
  the red toolbox on it (700–820 × 664–700), parts boxes on the shelf (1320–1672 × 336–398). 51c `city_room` (night):
  the cot (820–1380, mattress top y 752), the table with the hurricane lantern (1214–1286 × 699–807), the window at the
  left, the door at the right.
- **Size / angle / composition:** 51a wide, eye level. 51b medium, eye level. 51c medium, eye level, the lamp at the
  right. Three places, three still frames of 2.0–2.5 s each.
- **Focal subject:** 51a the small bag on his shoulder; 51b the part in one hand and the tool in the other; 51c the open
  book under the lamp.
- **Camera:** 51a fixed `(960, 540, 1.0)`, f16248–16308. 51b fixed `(760, 640, 1.5)`, f16308–16356. 51c fixed
  `(1000, 640, 1.4)`, f16356–16402. No moves: the three cuts at the timed beat boundaries are the rhythm.
- **Layers:** 51a FG Rashed (ground 1000, scale 1.15, three-quarter) with the cloth bag on his shoulder; BG the lane,
  the houses, the fences. 51b FG Rashed (700, 1000, 1.15, front), the part at (640, 760) in one hand and the spanner at
  (760, 760) in the other; MG the bench and the toolbox; BG the wall and the shelf. 51c FG Rashed seated on the cot's
  edge (900, seat 752, 1.1), the open book at (900, 800); MG the table and the lantern; BG the window, the door.
- **Eyelines / movement:** 51a he walks from x 420 to x 1500, left to right, planted walk (footcycle, period 0.86 s),
  eyes ahead, no look back. 51b two hands, two jobs: one hand holds the part, the other turns the spanner on it; both
  props are attached to the hands, nothing floats; his eyes are on the part. 51c eyes on the book (nod 10), one hand
  holds the page still; no lip movement.
- **Audio:** 51a S206 "আমি গ্রাম ছাইড়া শহরে চইলা গেলাম।" (677.36–679.22 s); 51b S207 "একটা ওয়ার্কশপে কাজ নিলাম।"
  (679.79–681.19 s); 51c S208 "রাতে পড়াশোনা করতাম।" (681.82–682.99 s).
- **Transition in → out:** cut from 50 at f16248 → cuts at f16308 and f16356 (both in pauses) → cut at f16402.
- **Notes:** the approved pack views for shot 51 put Rashed at x 960 in the lane, at 700 in the workshop and at 900 in
  the city room; 51a walks him through the pack's lane position. The cloth bag exists (`props.cloth_bag`); the
  mechanical part and the spanner are two new small props for Stage 7.

### 52 · চাকরি পাওয়া — The job
- **Time:** 683.42–686.71 s · f16402–16481 (79 f) · S209
- **Location:** `school_office`, the corner by the door: Rashed stands in front of the open door (822–1118), the
  blackboard at the left (236–756), the table and the chair at the right (1050–1610, top y 760).
- **Size / angle / composition:** medium, eye level, closing to a close view of the paper.
- **Focal subject:** the appointment paper in his hands.
- **Camera:** `(960, 620, 1.6)` → `(960, 690, 2.2)`, slow push-in over f16402–16481 (79 f), settling at f16481.
  Motivation: S209 names the job; the frame closes on the paper that proves it, and the paper's white becomes the cut
  to the yard door.
- **Layers:** FG Rashed (900, 1000, 1.1, front) and the paper at (960, 690); MG the table and the chair; BG the door
  frame and the blackboard.
- **Eyelines / movement:** he looks down at the paper (nod 8) with a slight closed smile; both hands hold the paper at
  chest height. No celebration, no raised arms.
- **Audio:** S209 "বছর কয়েক পরে স্কুলে চাকরি পাইলাম।" (683.86–686.10 s).
- **Transition in → out:** cut from 51c at f16402 → match cut at f16481: the white paper at the frame centre is replaced
  by the dark doorway of Kuddus's yard at the same place (same shape, inverted tone).
- **Notes:** the appointment paper is a new prop (white, 96 × 136). The pack's office view has Head Sir seated at the
  table; he is not in this shot — Rashed is alone with the letter.

### 53 · কুদ্দুসকে টাকা দেওয়া — Offering money to Kuddus
- **Time:** 686.71–711.08 s · f16481–17066 (585 f) · S210–S219
- **Location:** `kuddus_yard`: the house across the middle (wall 406–1666 × 370–720, awning to y 527), the open door
  (1232–1344 × 532–720), the veranda chair at 840, the step (308–1792 × 720–798), the pot and the pitcher at the right
  (1638, 1697), the haystack at the far right, the mango tree and the banana clump at the left, the bamboo fences at
  both front corners. Kuddus at 820 and Rashed at 1100 on the yard ground (ground 1000), as in the approved pack view.
- **Size / angle / composition:** 53a a medium on the door that opens to a medium-wide two-shot; 53b medium two-shot;
  53c medium close-up of Kuddus.
- **Focal subject:** 53a the open door; 53b the folded money between the two hands; 53c Kuddus's face as he refuses.
- **Camera:** 53a `(1288, 626, 2.2)` → `(960, 620, 1.45)`, pan left with a pull-back over f16481–16583 (102 f), settling
  at f16583. 53b `(960, 660, 2.0)` → `(960, 670, 2.2)`, slow push-in over f16583–16864 (281 f), settling at f16864.
  53c fixed `(820, 590, 3.0)`, f16864–17066. Motivation: S210–S211 go from "returning to the village" (the door) to
  "meeting Kuddus" (the two men); S212–S215 are the offer and the refusal, so the frame closes on the hands; S216–S219
  are Kuddus's words, so the frame stays on him.
- **Layers:** 53a FG the yard; MG Rashed (1100, 1000, 1.0, front) in front of the door and Kuddus (820, 1000, 1.0,
  front) at the left; BG the house wall, the awning, the haystack. 53b FG the two men; MG the veranda step; BG the
  wall and the door. 53c FG Kuddus; BG the wall and the window (560–742 × 560–686).
- **Eyelines / movement:** 53a Rashed has just come through the door; Kuddus turns his head toward him (at the start
  Kuddus is outside the left edge; the pan reveals him). 53b Rashed's right hand (screen-left) holds out the folded
  money at (950, 720); Kuddus's left hand (screen-right) comes to (890, 720), stops short of the notes and goes back;
  Rashed brings the money back to his side and lowers the hand. The notes never leave Rashed's fingers. Both faces
  are front views with a small lean toward each other — the rig has no left-facing three-quarter. 53c Kuddus speaks
  with a small head movement and no gesture; Rashed is outside the right edge.
- **Audio:** 53a S210–S211 (687.31–690.54 s); 53b S212–S215 (691.37–702.24 s), "তিনি নিলেন না। … আমার দেনা তুই শোধ
  করবি কেমনে?"; 53c S216–S219 (703.06–710.64 s), "জমি গেছে। আবার জমি হইব। তোর জীবনটা আগে ঠিক কর।"
- **Transition in → out:** match cut from the paper at f16481 → cut at f16583 (in the 0.83 s pause) → cut at f16864
  (in the 0.92 s pause) → cut at f17066.
- **Notes:** the storyboard's hand-contact rule is absolute here: the money stays in Rashed's hand for the whole shot.

### 54 · গল্প বলা বন্ধ — The stories stop
- **Time:** 711.08–719.96 s · f17066–17279 (213 f) · S220–S222
- **Location:** `bazaar`, the same stall as 06–14. Kuddus on the front bench at 1420 (seat 873); the second bench
  (1604–1884) empty; the lane at the left, where the listeners used to stand, empty; the cloth shop at the far left.
- **Size / angle / composition:** wide, eye level, static — the pack's wide for shots 06 and 54.
- **Focal subject:** Kuddus, small, with the empty bench and the empty lane around him.
- **Camera:** fixed `(960, 540, 1.0)`, 213 f. No move: the emptiness is the picture.
- **Layers:** FG the empty lane; MG Kuddus (1420, seat 873, 1.15), the benches, the counter; BG Jalil (1560, 832,
  0.85) and the stall wall.
- **Eyelines / movement:** Kuddus sits with his hands on his knees and makes no gesture; on S221 he puts his cup down
  in front of him. Jalil looks at him once on S220, then turns to the kettle. Nobody comes to the bench.
- **Audio:** S220–S221 (711.55–716.89 s) "বয়স বাড়ার লগে লগে কুদ্দুস চাচার গল্প করাও কমে গেল। চায়ের দোকানে আগের মতো
  বসতেন না।"; S222 "তবে ঈদের আগে একবার বাজারে যাইতেন।" (717.57–719.60 s).
- **Transition in → out:** cut from 53c at f17066 → cut at f17279.
- **Notes:** the beat boundary at f17214 (between S221 and S222) is not a cut.

### 55 · নীল শার্ট — The blue shirt
- **Time:** 719.96–735.29 s · f17279–17647 (368 f) · S223–S227
- **Location:** `tailor`: the cutting table across the foreground (400–1520, top y 866), the sewing machine behind it
  (912–1452 × 665–735), the window at the left (93–704 × 277–678), the door at the right (1466–1748), the alna at the
  far right. Kuddus at 640 (ground 1045, scale 1.2) in front of the table's left end; the tailor at 1010 (ground 1000,
  scale 1.1) behind the table — the positions of approved panel 56.
- **Size / angle / composition:** 55a wide of the workspace, eye level, the table in the foreground (the pack's view
  for shot 55); 55b close insert of the shirt; 55c medium close two-shot that leans to Kuddus's face.
- **Focal subject:** 55a the shirt in Kuddus's hands; 55b the gap where the button is; 55c Kuddus's face.
- **Camera:** 55a `(960, 540, 1.0)` → `(860, 620, 1.3)`, slow push-in over f17279–17396 (117 f), settling at f17396.
  55b fixed `(640, 850, 3.6)`, f17396–17445. 55c `(760, 640, 2.0)` → `(680, 600, 2.6)`, slow push-in over
  f17445–17647 (202 f), settling at f17647. Motivation: S223 names the shirt, S224 the button, S225–S227 the question
  and the answer.
- **Layers:** 55a FG the table; MG Kuddus and the shirt; BG the tailor and the sewing machine. 55b FG the shirt (hook
  point (640, 690), 133 × 207) and Kuddus's pointing hand at (700, 818); BG the table edge. 55c FG Kuddus; MG the
  shirt; BG the tailor.
- **Eyelines / movement:** 55a Kuddus holds the shirt up by the collar with one hand and shows the empty button place
  with the other; the tailor looks at it. 55b the pointing finger stops 10 px from the button hole at (640, 818).
  55c Kuddus nods once on S226 ("হ"), eyes on the shirt; the tailor's hand comes over the table to the sleeve at
  (770, 780) and stops — Kuddus does not let go. Rashed's lines (S225, S227) are heard; Rashed is not in the frame.
- **Audio:** 55a S223 "একদিন দেখি, একটা পুরান নীল শার্ট হাতে নিয়া দর্জির দোকানে দাঁড়াইয়া আছেন।" (720.30–724.50 s);
  55b S224 "শার্টটার একটা বোতাম ছেঁড়া।" (725.13–726.52 s); 55c S225–S227 (727.22–734.98 s).
- **Transition in → out:** cut from 54 at f17279 → cut at f17396 (proposal: the middle of the 0.63 s pause between
  S223 and S224) → cut at f17445 (in the 0.70 s pause) → cut at f17647.
- **Notes:** the pack's tailor views draw `kuddus_past`; the present-day Kuddus (`kuddus`, as in approved panel 56) is
  used here. In 55b the shirt is held 50 px higher than in panel 56 so the button hole is clear of the table edge. The
  storyboard has the tailor take the shirt in 55; approved panel 56 has Kuddus still holding it 5 s later, so the
  taking is not shown (Appendix C).

### 56 · এইটা বাবুর শার্ট — "This is Babu's shirt"
- **Time:** 735.29–740.00 s · f17647–17760 (113 f) · S228–S229
- **Location:** `tailor`, the positions of 55.
- **Size / angle / composition:** medium, eye level, across the cutting table; the sewing machine behind (approved
  panel 56).
- **Focal subject:** the gap where the button is.
- **Camera:** fixed `(800, 700, 1.5)`, 113 f. No move, no dissolve.
- **Layers:** FG Kuddus (640, 1045, 1.2) and the shirt held open in both hands at (640, 740); MG the table; BG the
  tailor (1010, 1000, 1.1) and the sewing machine.
- **Eyelines / movement:** his eyes go down to the shirt (nod 8); on S229 he smiles very slightly; the tailor looks at
  the shirt. No flashback image: the memory stays in the present.
- **Audio:** S228 "তিনি কইলেন, 'এইটা বাবুর শার্ট।'" (735.59–737.79 s); S229 "আমি আর কিছু জিগাইলাম না।" (738.50–739.63 s).
- **Transition in → out:** cut from 55c at f17647 → cut at f17760.

### 57 · শেষ অসুস্থতা — The last illness
- **Time:** 740.00–756.21 s · f17760–18149 (389 f) · S230–S236
- **Location:** `kuddus_veranda` (the pack's view for shot 57): the cot at the left (168–688, mattress top y 704) with
  the pillow at its head; Kuddus lying on it under the quilt (`bed_form`, head on the pillow at 261); the small table
  beside the cot (725–855, top y 830) with the water glass (760, 830) and the folded blue shirt (815, 830); Rashed
  standing at 960; the shelf with the wooden box (1150–1300 × 519–569); the open door at the right (1452–1746).
- **Size / angle / composition:** 57a medium-wide, eye level; 57b medium two-shot, eye level.
- **Focal subject:** 57a the folded blue shirt beside the glass; 57b Rashed's question.
- **Camera:** 57a fixed `(800, 620, 1.3)`, f17760–17978. 57b fixed `(760, 660, 1.7)`, f17978–18149. No moves.
- **Layers:** 57a FG the small table with the glass and the shirt; MG Kuddus on the cot and Rashed (960, 1000, 1.1);
  BG the wall, the shelf, the door. 57b the same, closer.
- **Eyelines / movement:** 57a Rashed stands still and looks at the cot; Kuddus lies still (no breathing loop).
  57b Rashed leans in (lean −6°, nod 6°) to ask; Kuddus's answer is one small lift of the hand on the quilt (499, 674)
  on S234 and again on S236 — the lying form has a fixed face with closed eyes and cannot nod (Appendix D).
- **Audio:** 57a S230–S232 (740.36–748.74 s; S231 and S232 have low timing confidence); 57b S233–S236 (749.44–755.84 s).
- **Transition in → out:** cut from 56 at f17760 → cut at f17978 (in the 0.70 s pause) → cut at f18149.
- **Notes:** S236 "হ।" is 0.10 s long (f18138–18140) and S235 ends on the same frame; the cut at f18149 is placed
  after both, as timed.

### 58 · স্কুলের গরিব ছাত্র — The poor student
- **Time:** 756.21–776.83 s · f18149–18644 (495 f) · S237–S243
- **Location:** `kuddus_veranda`, the positions of 57 (approved panel 58).
- **Size / angle / composition:** medium-wide two-shot, eye level; then a reframing toward the door.
- **Focal subject:** the folded blue shirt beside the glass; then the open door.
- **Camera:** 58a fixed `(700, 640, 1.4)`, f18149–18436. 58b `(700, 640, 1.4)` → `(1080, 600, 1.7)`, the approved
  reframing along the eyeline to the door, over f18436–18501 (65 f), holding to f18644. Motivation: S241 "তিনি একটু
  চুপ কইরা থাকলেন" — the silence is his look toward the door, and the frame goes with it.
- **Layers:** 58a FG the small table with the glass and the shirt; MG Kuddus on the cot and Rashed; BG the wall and
  the shelf. 58b FG Rashed; BG the door (1452–1746) and the lantern beside it.
- **Eyelines / movement:** Rashed nods on S238 and S240; Kuddus's look to the door is carried by the reframe (the
  lying form cannot move its eyes, Appendix D). At the end of the reframe Kuddus's head on the pillow has left the
  frame on the left (deliberate, Appendix B).
- **Audio:** 58a S237–S240 (756.58–767.81 s); 58b S241–S243 (768.51–776.38 s), "একদিন তোর স্কুলে যামু। … শরীর ভালো
  হইলে যাইয়েন।"
- **Transition in → out:** cut from 57b at f18149 → (no cut at f18436; the reframe begins) → cut at f18644.
- **Notes:** this is the second time the waiting motif appears (46, 70).

### 59 · খবর — The news
- **Time:** 776.83–780.29 s · f18644–18727 (83 f) · S244–S245 (S244 bridged, then the first words of S245)
- **Location:** `kuddus_yard`: the open door of the house (1232–1344 × 532–720), the veranda step (y 720–798), the pot
  and the pitcher at the right. The neighbour stands at the door (approved panel 59).
- **Size / angle / composition:** medium on the open door from the yard, eye level (approved panel 59).
- **Focal subject:** the hand on the door leaf.
- **Camera:** fixed `(1290, 610, 3.0)`, 83 f. No move.
- **Layers:** FG the yard; MG the neighbour (1180, ground 772, scale 0.42, three-quarter) and the door; BG the dark
  room.
- **Eyelines / movement:** he pushes the leaf a little with his hand at (1238, 650) and looks in; then he turns his
  head toward the next house (three-quarter → front). No running, no shouting, nobody else.
- **Audio:** S244 "তিনি আর কোনো কথা কইলেন না।" (777.28–778.46 s), bridged over the cut as the gate decided, and the
  first words of S245, "এর কয়েক দিন পরই" (779.25–780.29 s), up to the cut.
- **Transition in → out:** cut from 58b at f18644 → cut at f18727, inside S245 (no pause), on the words that name the
  death.

### 60 · খালি ঘর — The empty room
- **Time:** 780.29–782.12 s · f18727–18771 (44 f) · S245 (the rest of S245; silent insert)
- **Location:** `kuddus_veranda`, no figure: the end of the cot at the left (to x 688), the small table (725–855) with
  the water glass (760, 830) and the folded blue shirt (815, 830), the tea table (785–1115) with its cup, the wooden
  chair (1173–1337), the shelf with the wooden box (1150–1300 × 519–569), the open door (1452–1746), the alna with
  clothes (1730–1878 × 644–855).
- **Size / angle / composition:** wide insert, eye level, static.
- **Focal subject:** the glass and the folded shirt on the table.
- **Camera:** fixed `(1180, 665, 1.3)`, 44 f. No move, no animation.
- **Layers:** FG the table with the glass and the shirt; MG the chair; BG the shelf, the door, the alna.
- **Eyelines / movement:** none. The room is the character.
- **Audio:** the rest of S245, "কুদ্দুস চাচা মারা গেলেন।" (to 781.76 s), over the empty room. No music cue.
- **Transition in → out:** cut from 59 at f18727 → cut at f18771.
- **Notes:** the pack's view for shot 60 is tighter on the table ((950, 760, 1.9)); the plan widens it so the alna's
  clothes, which the storyboard asks for, are in the frame. The glass and the shirt are where 57 and 58 left them.

### 61 · জানাজায় ফিরে আসা — The janaza again
- **Time:** 782.12–786.96 s · f18771–18887 (116 f) · S246–S247
- **Location:** `cemetery`, the master composition of shot 01: the fresh grave (1060, 985), the soil heap (1330–1496 ×
  906–1000), the fence along y 630, the eleven at their 01 positions.
- **Size / angle / composition:** wide, slightly high, static — the same angle and the same geography as 01
  (storyboard).
- **Focal subject:** the empty ground between the grave and the people.
- **Camera:** fixed `(960, 540, 1.0)` for all 116 f. No move: the same frame as 01, now that the viewer knows the man.
- **Layers:** FG the grave, the soil heap, Rashed (300); MG the ten others (620–1720); BG the fence, the trees, the
  roofs, the sky.
- **Eyelines / movement:** 61a (f18771–18834) the eleven stand as in 01, heads lowered. 61b (f18834–18887) they turn
  from the grave and begin to walk to the right, away from it (three-quarter, planted walk); Rashed stays at the left,
  looking at the grave. The frame is not emptied: the cut comes before anyone reaches the edge.
- **Audio:** 61a S246 "জানাজায় এগারো জন মানুষ হইছিল।" (782.49–784.51 s); 61b S247 "কবর দিয়া সবাই বাড়ি ফিরতেছিল।"
  (785.00–786.62 s).
- **Transition in → out:** cut from 60 at f18771 → (no cut at f18834) → cut at f18887.
- **Notes:** eleven, not ten: the count is the point of the film.

### 62 · শেষবারের মতো মিথ্যাবাদী — The liar, one last time
- **Time:** 786.96–796.58 s · f18887–19118 (231 f) · S248–S249
- **Location:** `bazaar`, Jalil's stall. Three men on the lane (640, 805, 950); Rashed seated at the left end of the
  front bench (1250, seat 873); Jalil behind the counter (1560, 832, 0.85); Head Sir seated on the second bench (1740,
  seat 873, 1.15).
- **Size / angle / composition:** medium-wide group, eye level, the stall filling the right two thirds — the framing
  of 13a.
- **Focal subject:** the man who asks the question; Jalil's face without its smile.
- **Camera:** fixed `(1209, 640, 1.35)`, 231 f. No move: the cut to 63a is the cut-in.
- **Layers:** FG the three men on the lane (neighbour_b 640, 1000, 1.1; neighbour_c 805, 1010, 1.05; neighbour 950,
  1000, 1.05, three-quarter, the tea cup in his hand); MG Rashed on the bench, the benches, the counter; BG Jalil and
  the stall wall.
- **Eyelines / movement:** the man at 950 asks, cup in hand, looking toward the stall; the man at 805 nods; the third
  listens. Jalil's smile is gone (neutral, eyes down). Rashed sits still and looks at the ground. Nobody looks at
  Rashed yet.
- **Audio:** S248 "জলিলের দোকানে কয়েকজন আবার কুদ্দুস চাচারে নিয়া কথা কইতেছিল।" (787.29–790.84 s); S249 "একজন কইল,
  'পোলাটা যদি সত্যিই দুবাই থাকত, খবর পাইত না?'" (791.57–796.21 s).
- **Transition in → out:** cut from 61 at f18887 → (no cut at f18989) → cut at f19118.
- **Notes:** the approved panel 63 shows two villagers (950, 805); the third man of this shot stands at 640 and is
  outside panel 63's frame. Head Sir is `head_sir_old` from here to the end.

### 63 · রাশেদের দাঁড়িয়ে যাওয়া — Rashed stands up
- **Time:** 796.58–830.67 s · f19118–19936 (818 f) · S250–S261
- **Location:** `bazaar`, the same stall. Rashed at the left end of the front bench (1250); Jalil behind the counter
  (1560); Head Sir on the second bench (1740); two villagers on the lane (950, 805) — approved panel 63.
- **Size / angle / composition:** medium group, eye level, then a closer frame on Rashed and Jalil (approved panel 63).
- **Focal subject:** the hand on the bench, then his face.
- **Camera:** 63a fixed `(1300, 660, 1.6)`, f19118–19314. 63b `(1300, 660, 1.6)` → `(1467, 640, 2.1)` (clamped cx
  1463), the approved slow push across the 19.3 s hold, over f19314–19778 (464 f), settling at f19778. 63c fixed
  `(1467, 640, 2.1)` (clamped cx 1463), f19778–19936. Motivation: S253–S259 are the story only he can tell; the frame
  closes on him as he tells it.
- **Layers:** 63a FG the villagers (neighbour 950, 1000, 1.05, three-quarter; neighbour_c 805, 1010, 1.05); MG Rashed
  (1250, seat 873 → ground 1030, 1.15), the bench, the counter; BG Jalil (1560, 832, 0.85), the stall wall, Head Sir
  (1740, seat 873, 1.15). 63b/63c FG Rashed; MG the counter; BG Jalil and Head Sir at the right edge.
- **Eyelines / movement:** 63a on S250 Rashed's right hand goes to the bench at (1300, 868); he leans forward, shifts
  his weight and stands by f19200; the hand stays on the bench through S251 and lowers on S252 as everyone turns to
  him. 63b he speaks to the whole stall, eyes ahead; one hand trembles slightly, the body does not shake. 63c Jalil
  asks; Rashed is silent for a long time, eyes down.
- **Audio:** 63a S250–S252 (796.95–804.46 s); 63b S253–S259 (805.03–823.27 s), "তাঁর একটা পোলা আছিল। নাম বাবু। … আর
  কোনোদিন ফেরে নাই।"; 63c S260–S261 (824.91–830.26 s), "তুই এসব জানলি কেমনে? আমি অনেকক্ষণ চুপ কইরা রইলাম।"
- **Transition in → out:** cut from 62 at f19118 → (no cut at f19314; the push begins) → (no cut at f19778; the push
  has settled) → cut at f19936.
- **Notes:** at the end of the push the two villagers have left the frame on the left (deliberate, Appendix B). On the
  approved sheet the label "63" overlaps the top of the panel and the subtitle strip (Appendix E).

### 64 · আট হাজার টাকা আমিও চুরি করছিলাম — "I stole the eight thousand too"
- **Time:** 830.67–859.58 s · f19936–20630 (694 f) · S262–S270
- **Location:** `bazaar`, the stall. Rashed standing at 1250; Jalil behind the counter at 1560; the cup on the counter
  at (1653, 689) — approved panel 64.
- **Size / angle / composition:** 64a/64b medium close-up, eye level, Rashed in the middle of the frame and Jalil at
  the right edge (approved panel 64); 64c close insert of the cup and the hand.
- **Focal subject:** his eyes; then the cup touching the counter.
- **Camera:** 64a/64b fixed `(1250, 600, 2.3)` for f19936–20501 (565 f, one take). 64c fixed `(1640, 665, 3.6)`,
  f20501–20630. No shake, no push, no effect.
- **Layers:** 64a/64b FG Rashed (1250, 1030, 1.15); MG the counter; BG Jalil (1560, 832, 0.85) and the stall wall.
  64c FG the cup at (1653, 689) and Jalil's hand; BG the counter top and the kettle.
- **Eyelines / movement:** he looks straight ahead at the stall and does not avoid anyone's eyes; on S268 his eyes
  drop. Jalil holds the cup in the air and does not move. 64c the hand lowers the cup onto the counter: world-space
  contact target (1653, 689); the cup stays where it is put. Jalil's head is above the top edge in the insert
  (deliberate, Appendix B).
- **Audio:** 64a S262–S263 (831.06–838.73 s), "কারণ, আট হাজার টাকা আমিও চুরি করছিলাম। দোকানের ভিতরে কেউ কথা কইল না।";
  64b S264–S268 (839.56–853.70 s); 64c S269–S270 (854.75–859.05 s), "জলিল মিয়া চায়ের কাপ হাতে নিয়া বসা ছিল। কাপটা
  নামাইয়া রাখল।"
- **Transition in → out:** cut from 63c at f19936 → (no cut at f20139) → cut at f20501 (in the 1.05 s pause) → cut
  at f20630.
- **Notes:** the storyboard forbids a dramatic shake or an explosion-like sound here; the frame does not move at all.

### 65 · সবাই চুপ — Everyone is silent
- **Time:** 859.58–882.00 s · f20630–21168 (538 f) · S271–S275
- **Location:** `bazaar`, the same stall (approved panel 65): Rashed standing at 1250; Jalil at 1560; Head Sir on the
  second bench at 1740; the two customers on the lane (860, and 640 with his back turned).
- **Size / angle / composition:** 65a wide of the stall, eye level; 65b medium on Head Sir and Jalil; 65c the wide
  again.
- **Focal subject:** Head Sir's lowered head.
- **Camera:** 65a fixed `(1209, 640, 1.35)`, f20630–20727. 65b fixed `(1740, 630, 2.4)`, f20727–20880. 65c fixed
  `(1209, 640, 1.35)`, f20880–21168.
- **Layers:** 65a FG the customers (neighbour 640, 1010, 1.1, back view; neighbour_c 860, 1000, 1.1); MG Rashed (1250,
  1030, 1.15), the benches, the counter; BG Jalil and the stall wall. 65b FG the counter and the cup (1653, 689); MG
  Head Sir seated (1740, seat 873, 1.15), hands clasped at (1712, 890) and (1768, 890); BG Jalil (1560, 832, 0.85).
  65c as 65a.
- **Eyelines / movement:** 65a nobody speaks; one customer has turned his back, the other looks away. 65b Jalil looks
  down; Head Sir keeps his head down (nod 14). 65c Rashed's head is lowered (nod 10); nobody moves. No exaggerated
  surprise.
- **Audio:** 65a S271–S272 (860.15–863.21 s), "কেউ আমারে গালি দিল না। কেউ কিছু বললও না।"; 65b S273 (864.01–869.47 s),
  "শুধু হেড স্যার, যিনি তখন দোকানের সামনের বেঞ্চে বসা ছিলেন, মাথা নিচু কইরা রইলেন।"; 65c S274–S275 (870.56–881.34 s;
  S275 has low timing confidence).
- **Transition in → out:** cut from 64c at f20630 → cut at f20727 (in the 0.84 s pause) → cut at f20880 (in the 0.85 s
  pause) → cut at f21168.
- **Notes:** the storyboard asks for three reaction compositions and the timing gives three beats. The wide (65a, 65c)
  carries the turned customer; 65b carries Jalil and Head Sir. The approved panel 65 is a single wide; 65b is a plan
  cut inside the approved composition (Appendix C).

### 66 · পুরোনো বাড়িতে ফিরে যাওয়া — Back to the old house
- **Time:** 882.00–900.50 s · f21168–21612 (444 f) · S276–S282
- **Location:** 66a `kuddus_yard`: the house with the open door (1232–1344 × 532–720); Halima Khala seated on the
  veranda chair (840, seat 676, scale 0.38) with the basket of folded clothes at her feet (935, 730); Rashed standing
  in front of the door (1230, ground 760, scale 0.40) — approved panel 66a. 66b `kuddus_doorway(furnished=True)`: the
  room from inside; the open door at the left (690–1230 × 150–850), the wooden cot (110–630), the old almirah
  (1440–1770 × 310–850); Rashed seated on a low stool (1480, seat 859, scale 1.25) behind the new wooden box
  (1350–1610 × 890–1010, lid open to y 766) — approved panel 66b.
- **Size / angle / composition:** 66a a wide of the house that moves in to the approved medium-wide two-shot; 66b
  medium, slightly high, inside the room.
- **Focal subject:** 66a the open door, then the basket of clothes at Halima's feet; 66b the notebook under the lid.
- **Camera:** 66a `(960, 540, 1.0)` → `(1040, 640, 2.5)`, slow push-in from the house to the approved panel 66a
  composition over f21168–21278 (110 f), settling at f21278, then fixed to f21537. 66b fixed `(1500, 730, 1.8)`
  (clamped cx 1386.7), f21537–21612. Motivation: S276–S277 name the house and the open door; the frame goes in to the
  two people the narration then names.
- **Layers:** 66a FG the yard; MG Halima (840, seat 676, 0.38, three-quarter), the basket (935, 730) and Rashed (1230,
  760, 0.40); BG the house wall and the awning. 66b FG the box and the lid; MG Rashed; BG the almirah and the room
  wall.
- **Eyelines / movement:** 66a Rashed looks at Halima and asks; she answers plainly, one hand on the basket. 66b
  Rashed lifts the lid with both hands (contact targets (1440, 772) and (1520, 772)); one hand keeps the lid, the
  other goes to the notebook; no hand passes through the lid or the notebook. Head tilted down (nod 12).
- **Audio:** 66a S276–S281 (882.67–896.85 s), "বাজার থেইকা কুদ্দুস চাচার বাড়িতে গেলাম। ঘরের দরজা খোলা ছিল। হালিমা খালা
  উঠানে বসা ছিলেন। …"; 66b S282 "ঘরের ভিতরে গিয়া কাঠের বাক্সটা খুললাম।" (897.91–900.03 s).
- **Transition in → out:** cut from 65c at f21168 → cut at f21537 (in the 1.06 s pause) → cut at f21612.
- **Notes:** the box is the wooden storage box (`props.wooden_box`), not the steel trunk of the tailor's shop or of the
  veranda. The approved panel 66b has Rashed's hair 32 px above the top edge; the plan raises the frame by 50 px (same
  zoom, same x) so the head is inside — the only change to an approved panel camera, for the owner's confirmation
  (Appendix B). The panel text suggests the cut at f21524 (the end of S281); the timing file's beat boundary f21537 is
  used.

### 67 · বাবুর হিসাব — Babu's accounts
- **Time:** 900.50–913.58 s · f21612–21926 (314 f) · S283–S288
- **Location:** `doctor_desk` (the wooden surface, seen from above): the open notebook (290–1470 × 159–961) with the
  heading "বাবুর হিসাব", three entries on the left page and the right page empty — approved panel 67.
- **Size / angle / composition:** top-down insert; no figure except the hand.
- **Focal subject:** the last line, then the empty page.
- **Camera:** fixed `(960, 540, 1.0)`, 314 f. No move: the finger moves, the camera does not.
- **Layers:** FG Rashed's right hand and its flat shadow; BG the notebook on the wooden surface.
- **Eyelines / movement:** the finger rests on the first entry (স্কুলের বেতন) on S285, moves to the second (পরীক্ষার
  ফি) on S286 and to the third (জামার টাকা) on S287, each move 0.5 s with the shadow following; on S288 the finger
  stops at the end of the third line and stays. The hand enters from the bottom right.
- **Audio:** S283–S284 (900.99–904.42 s); S285–S287 (905.35–910.23 s); S288 "শেষ পাতায় আর কোনো হিসাব নাই।"
  (910.23–913.06 s). The beat boundary at f21846 is inside speech (no pause) and is not a cut.
- **Transition in → out:** cut from 66b at f21612 → cut at f21926.
- **Notes:** the amounts on the page (৫০০, ১২০, ৩৫০) are placeholders; the narration gives none. The owner must approve
  the figures before the final render.

### 68 · নীল শার্ট — The blue shirt
- **Time:** 913.58–922.00 s · f21926–22128 (202 f) · S289–S291
- **Location:** 68a `doctor_desk` (the insert surface): the notebook lying over the folded blue shirt, the shirt's
  chest with the missing button showing above the notebook's top edge. 68b `kuddus_doorway(furnished=True)`: Rashed
  seated on the stool behind the open box, as in 66b.
- **Size / angle / composition:** 68a top-down close insert; 68b profile close-up of Rashed.
- **Focal subject:** 68a the hole where the button was; 68b the shirt in his hands.
- **Camera:** 68a fixed `(960, 540, 1.0)`, f21926–22073. 68b fixed `(1480, 700, 2.0)` (clamped cx 1440), f22073–22128.
- **Layers:** 68a FG the notebook (closed, 520 × 360 at (960, 700)) and Rashed's hand; MG the blue shirt (hook point
  (880, 300), k 1.4; the missing button at (880, 499)); BG the wooden surface. 68b FG Rashed (1480, seat 859, 1.25,
  profile) and the shirt held at (1440, 800); BG the almirah.
- **Eyelines / movement:** 68a the hand lifts the notebook's edge and slides it down 120 px, uncovering the chest of
  the shirt; the finger touches the empty button place once. 68b he holds the shirt in both hands and looks at it; no
  lip movement.
- **Audio:** 68a S289–S290 (914.11–919.08 s), "খাতার নিচে ভাঁজ করা নীল শার্টটা ছিল। বুকের কাছে একটা বোতাম নাই।";
  68b S291 "আমি শার্টটা হাতে নিলাম।" (920.35–921.57 s).
- **Transition in → out:** cut from 67 at f21926 → cut at f22073 (in the 0.77 s pause) → cut at f22128.

### 69 · হালিমা খালার কথা — Halima Khala's words
- **Time:** 922.00–945.50 s · f22128–22692 (564 f) · S292–S298
- **Location:** `kuddus_doorway(furnished=True)`: Halima Khala stands in the open doorway (900, ground 850, scale 1.1);
  Rashed is seated on the stool behind the box (1480, seat 859, scale 1.25), the shirt in his hands.
- **Size / angle / composition:** 69a medium two-shot, eye level, Rashed in the foreground right and the door at the
  left; 69b medium close-up of Halima in the door frame.
- **Focal subject:** 69a the shirt in Rashed's hands; 69b Halima's face as she shakes her head.
- **Camera:** 69a `(1150, 640, 1.3)` → `(1080, 580, 1.7)`, slow push toward the door over f22128–22396 (268 f),
  settling at f22396. 69b fixed `(900, 470, 2.2)`, f22396–22692. Motivation: S292–S294 are her warning and his putting
  the shirt back; the frame leans toward the door. S295–S298 are her answer; the frame stays on her.
- **Layers:** 69a FG Rashed and the shirt; MG the box (1350–1610 × 890–1010); BG Halima in the doorway and the yard
  beyond. 69b FG Halima; BG the door frame and the dark room wall.
- **Eyelines / movement:** 69a Halima speaks with a small hand gesture, standing still in the doorway. Rashed looks at
  her once (front view, lean −6° toward her — the rig has no left-facing three-quarter), then back to the shirt; on
  S294 he folds the shirt and lays it in the box. 69b she shakes her head once on S296, then stands still; no lip
  movement. Rashed is outside the right edge in 69b (deliberate, Appendix B).
- **Audio:** 69a S292–S294 (922.44–932.61 s), "ওইটা নামাইও না বাবা। কুদ্দুস কইত, বাবু আইলে শার্টডা দেখাইব। … আমি শার্টটা
  আবার ভাঁজ কইরা রাখলাম।"; 69b S295–S298 (933.76–944.97 s), "খালা, চাচা কি কোনোদিন বাবুর ঠিকানা পাইছিল? … না বাবা। শুধু
  কইত, একদিন আইব।"
- **Transition in → out:** cut from 68b at f22128 → cut at f22396 (in the 0.93 s pause) → cut at f22692.
- **Notes:** the cast uses the approved elderly variant `halima` (grey hair under the veil, off-white sari); Shiuli is
  not used, as the storyboard requires.

### 70 · দরজাটা খোলা থাকুক — Leave the door open
- **Time:** 945.50–966.58 s · f22692–23198 (506 f) · S299–S305
- **Location:** `kuddus_front`: the house front fills the right half (wall 1060–1920 × 200–800); the open door
  (1420–1660 × 270–800) with its leaf swung to the left (1270–1420); the rusty hook beside the door at (1760, 400); a
  corner of the empty bed inside (1460–1660 × 686–800); the empty courtyard at the left; the bamboo fence (0–1060 ×
  580–700), the trees and the village beyond — approved panel 70.
- **Size / angle / composition:** wide, eye level, static — the last shot of the film.
- **Focal subject:** the open door and the empty hook.
- **Camera:** fixed `(960, 540, 1.0)` for all 506 f. The camera never moves again.
- **Layers:** FG the courtyard; MG Rashed in the doorway (1390, ground 800, scale 1.1), the door, the hook; BG the
  fence, the trees, the village.
- **Eyelines / movement:** 70a (f22692–22925) Rashed stands at the door with his hand on the leaf at (1322, 560); on
  S300 he turns his head to the hook (three-quarter, toward screen-right); the hook is empty. 70b (f22925–23198) on
  S302 he pulls the leaf 40 px toward closed and stops; on S303 he lets go and the leaf returns to open; he looks once
  into the room (f23060–23080); he turns to the yard (back view) and walks out of the frame to the left over
  f23096–23170 (x 1390 → −90, scale 1.1 → 1.0, ground 800 → 792); the open door and the hook stay in the frame alone
  for the last 28 f.
- **Audio:** 70a S299–S301 (946.00–954.73 s), "আমি ঘরের দরজার কাছে গিয়া দাঁড়াইলাম। দেখলাম, দরজার পাশে একটা মরচে ধরা
  হুক। …"; 70b S302–S305 (955.65–966.36 s), "… দরজাটা টান দিয়া বন্ধ করতে গিয়া থাইমা গেলাম। খোলা থাকুক। … আমি আর বন্ধ
  করলাম না।" Low village ambience under the whole shot; no crying, no strong music, no extra narration.
- **Transition in → out:** cut from 69b at f22692 → (no cut at f22925) → the film ends at f23198 on the open door, with
  0.22 s of ambience after the last word; no fade over the door, no card after it.
- **Notes:** the back-view walk is not solved in the rig; this is the only shot where the exit cannot be staged with
  the existing views (Appendix D). `kuddus_front` is not in the approved environment pack — it came with the Stage 6
  board.

## Appendix A — Camera table

Every camera of the plan, read from the blocks above by `scripts/check_camera_plan.py` (run it after any edit).

<!-- APPENDIX_A_BEGIN -->
| Entry | Sub-shot | Start | End | Type |
|---|---|---|---|---|
| 01 | 01 | (960, 540, 1) | — | fixed |
| 02 | 02a | (1150, 690, 1.3) | (1150, 690, 1.45) | move |
| 02 | 02b | (330, 610, 2.6) | — | fixed |
| 03 | 03 | (1280, 720, 1.5) | — | fixed |
| 04 | 04a | (800, 720, 1.45) | — | fixed |
| 04 | 04b | (874, 700, 1.95) | — | fixed |
| 04 | 04c | (1240, 620, 2.4) | — | fixed |
| 05 | 05a | (700, 720, 1.5) | (930, 834, 2.2) | move |
| 05 | 05b | (1514, 1006, 9.45) | — | fixed |
| 06 | 06a | (1653, 668, 5.5) | — | fixed |
| 06 | 06b | (960, 540, 1) | (1120, 600, 1.18) | move |
| 07 | 07 | (1400, 650, 1.7) | — | fixed |
| 08 | 08 | (1320, 632, 1.9) | (1340, 620, 2.1) | move |
| 09 | 09 | (1540, 560, 2.6) | — | fixed |
| 10 | 10 | (1480, 640, 2.2) | — | fixed |
| 11 | 11 | (1470, 640, 1.9) | — | fixed |
| 12 | 12 | (1600, 585, 3) | — | fixed |
| 13 | 13a | (1209, 640, 1.35) | — | fixed |
| 13 | 13b | (640, 600, 1.5) | (646, 604, 1.56) | move |
| 14 | 14 | (1150, 640, 1.32) | — | fixed |
| 15 | 15 | (960, 540, 1) | (880, 600, 1.2) | move |
| 16 | 16a | (600, 660, 1.75) | — | fixed |
| 16 | 16b | (385, 700, 3.2) | (450, 500, 2.5) | move |
| 17 | 17a | (520, 600, 2) | — | fixed |
| 17 | 17b | (665, 705, 4) | — | fixed |
| 17 | 17c | (505, 610, 1.9) | — | fixed |
| 18 | 18a | (960, 540, 1) | — | fixed |
| 18 | 18b | (900, 330, 2.6) | — | fixed |
| 19 | 19a | (940, 900, 3) | — | fixed |
| 19 | 19b | (900, 345, 3.6) | — | fixed |
| 20 | 20 | (1060, 590, 1.3) | (1270, 630, 1.5) | move |
| 21 | 21a | (960, 540, 1) | — | fixed |
| 21 | 21b | (1250, 600, 1.4) | — | fixed |
| 21 | 21c | (505, 590, 1.9) | — | fixed |
| 22 | 22a | (560, 650, 3.4) | — | fixed |
| 22 | 22b | (533, 600, 1.8) | — | fixed |
| 23 | 23 | (960, 540, 1) | — | fixed |
| 24 | 24a | (1300, 700, 1.9) | — | fixed |
| 24 | 24b | (960, 500, 1.25) | — | fixed |
| 25 | 25a | (900, 700, 1.5) | — | fixed |
| 25 | 25b | (1320, 640, 1.6) | — | fixed |
| 26 | 26a | (700, 680, 1.6) | — | fixed |
| 26 | 26b | (820, 770, 1.9) | — | fixed |
| 27 | 27a | (1200, 640, 1.5) | — | fixed |
| 27 | 27b | (1180, 640, 1.45) | (1040, 630, 1.7) | move |
| 28 | 28 | (1300, 640, 1.5) | — | fixed |
| 29 | 29 | (960, 540, 1) | — | fixed |
| 30 | 30a | (960, 540, 1) | — | fixed |
| 30 | 30b | (960, 600, 1.6) | — | fixed |
| 31 | 31 | (965, 560, 3.2) | — | fixed |
| 32 | 32a | (1240, 620, 1.7) | — | fixed |
| 32 | 32b | (1240, 620, 1.7) | (1100, 610, 1.9) | move |
| 33 | 33a | (1040, 760, 3.4) | — | fixed |
| 33 | 33b | (980, 570, 3) | — | fixed |
| 34 | 34a | (840, 680, 1.5) | — | fixed |
| 34 | 34b | (960, 540, 2.2) | — | fixed |
| 34 | 34c | (980, 700, 2) | — | fixed |
| 34 | 34d | (1120, 640, 1.7) | — | fixed |
| 35 | 35a | (1150, 640, 1.32) | — | fixed |
| 35 | 35b | (1420, 620, 2.4) | (1430, 615, 2.6) | move |
| 36 | 36a | (960, 540, 1) | (1280, 640, 1.5) | move |
| 36 | 36b | (1040, 640, 2.5) | — | fixed |
| 37 | 37 | (990, 610, 3.4) | — | fixed |
| 38 | 38 | (1130, 615, 4.6) | (1130, 610, 5.2) | move |
| 39 | 39a | (840, 600, 4.5) | (840, 590, 6) | move |
| 39 | 39b | (1130, 625, 5) | (1000, 640, 2.6) | move |
| 40 | 40a | (960, 540, 1) | — | fixed |
| 40 | 40b | (1000, 640, 2.6) | — | fixed |
| 41a | 41a | (790, 560, 2.6) | — | fixed |
| 43 | 43a | (1130, 640, 1.4) | — | fixed |
| 43 | 43b | (1150, 620, 1.9) | — | fixed |
| 41b | 41b | (1010, 568, 4.4) | — | fixed |
| 42 | 42a | (1100, 610, 2) | — | fixed |
| 42 | 42b | (1100, 610, 2) | (1230, 610, 2.8) | move |
| 44 | 44 | (960, 540, 1) | — | fixed |
| 45 | 45a | (640, 600, 1.5) | — | fixed |
| 45 | 45b | (900, 640, 1.5) | — | fixed |
| 45 | 45c | (960, 540, 1) | — | fixed |
| 46 | 46a | (470, 620, 1.5) | (1150, 620, 1.5) | move |
| 46 | 46b | (1420, 620, 2) | — | fixed |
| 47 | 47a | (520, 620, 1.5) | — | fixed |
| 47 | 47b | (760, 600, 2.2) | — | fixed |
| 47 | 47c | (640, 470, 3.4) | — | fixed |
| 48 | 48a | (1040, 640, 1.5) | — | fixed |
| 48 | 48b | (960, 540, 1) | — | fixed |
| 49 | 49a | (1040, 640, 1.5) | — | fixed |
| 49 | 49b | (1040, 640, 1.5) | (1210, 630, 1.9) | move |
| 50 | 50a | (1290, 600, 2.6) | (1300, 605, 2.9) | move |
| 50 | 50b | (960, 580, 1.25) | (960, 560, 1.15) | move |
| 51 | 51a | (960, 540, 1) | — | fixed |
| 51 | 51b | (760, 640, 1.5) | — | fixed |
| 51 | 51c | (1000, 640, 1.4) | — | fixed |
| 52 | 52 | (960, 620, 1.6) | (960, 690, 2.2) | move |
| 53 | 53a | (1288, 626, 2.2) | (960, 620, 1.45) | move |
| 53 | 53b | (960, 660, 2) | (960, 670, 2.2) | move |
| 53 | 53c | (820, 590, 3) | — | fixed |
| 54 | 54 | (960, 540, 1) | — | fixed |
| 55 | 55a | (960, 540, 1) | (860, 620, 1.3) | move |
| 55 | 55b | (640, 850, 3.6) | — | fixed |
| 55 | 55c | (760, 640, 2) | (680, 600, 2.6) | move |
| 56 | 56 | (800, 700, 1.5) | — | fixed |
| 57 | 57a | (800, 620, 1.3) | — | fixed |
| 57 | 57b | (760, 660, 1.7) | — | fixed |
| 58 | 58a | (700, 640, 1.4) | — | fixed |
| 58 | 58b | (700, 640, 1.4) | (1080, 600, 1.7) | move |
| 59 | 59 | (1290, 610, 3) | — | fixed |
| 60 | 60 | (1180, 665, 1.3) | — | fixed |
| 61 | 61 | (960, 540, 1) | — | fixed |
| 62 | 62 | (1209, 640, 1.35) | — | fixed |
| 63 | 63a | (1300, 660, 1.6) | — | fixed |
| 63 | 63b | (1300, 660, 1.6) | (1467, 640, 2.1) | move |
| 63 | 63c | (1467, 640, 2.1) | — | fixed |
| 64 | 64a | (1250, 600, 2.3) | — | fixed |
| 64 | 64b | (1250, 600, 2.3) | — | fixed |
| 64 | 64c | (1640, 665, 3.6) | — | fixed |
| 65 | 65a | (1209, 640, 1.35) | — | fixed |
| 65 | 65b | (1740, 630, 2.4) | — | fixed |
| 65 | 65c | (1209, 640, 1.35) | — | fixed |
| 66 | 66a | (960, 540, 1) | (1040, 640, 2.5) | move |
| 66 | 66b | (1500, 730, 1.8) | — | fixed |
| 67 | 67 | (960, 540, 1) | — | fixed |
| 68 | 68a | (960, 540, 1) | — | fixed |
| 68 | 68b | (1480, 700, 2) | — | fixed |
| 69 | 69a | (1150, 640, 1.3) | (1080, 580, 1.7) | move |
| 69 | 69b | (900, 470, 2.2) | — | fixed |
| 70 | 70 | (960, 540, 1) | — | fixed |
<!-- APPENDIX_A_END -->

## Appendix B — Deliberate exits and framing exceptions

The framing rule asks for every head to be inside the frame with a 12 px margin at the start and at the end of every
move. These are the cases where a head is outside on purpose; the checker prints them as `DELIBERATE`.

- **05** — at the start four mourners on the right are outside the frame, as in the approved panel; at the end of the
  push Rashed's head has left the frame on the left and the mourners' heads are above the top edge.
- **12** — the two listeners are off-screen left; their laughter is heard, not seen.
- **16b** — at the start of the insert the two heads are above the top edge (the frame is on the bowl and the hands); the
  tilt up brings them in.
- **21b** — at the start of the pan Rahima is outside the left edge; the pan reveals her.
- **39b** — at the start of the pull-back Kuddus is outside the left edge (the frame is on Babu's face); the pull-back
  reveals him.
- **42b** — at the end of the push Babu has left the frame on the left.
- **46a** — at the start of the track Kuddus is outside the right edge; the track reveals him at the door.
- **50a** — Rashed (x 820) is outside the left edge (single on Kuddus).
- **53a** — at the start Kuddus is outside the left edge; the pan reveals him.
- **53c** — Rashed is outside the right edge (single on Kuddus).
- **55b** — Kuddus's head is above the top edge (insert on the shirt).
- **55c** — at the end of the push the tailor's head has left the frame on the right.
- **58b** — at the end of the reframe Kuddus's head on the pillow has left the frame on the left.
- **63b, 63c** — at the end of the push the two villagers have left the frame on the left.
- **64c** — Jalil's head is above the top edge (insert on the cup and the hand).
- **66b** — the approved panel has Rashed's hair 32 px above the top edge; the plan raises the frame by 50 px. This is
  the one change to an approved panel camera and needs the owner's confirmation.
- **69b** — Rashed is outside the right edge (single on Halima).
- **70b** — Rashed walks out of the left edge; the exit is the shot.

## Appendix C — Where the plan leaves the storyboard or the pack

The approved key-scene board wins over the storyboard, and the storyboard wins over the pack's sample staging. These
are the places where the plan does not follow the lower authority, with the reason.

- **06** — the storyboard seats the two customers on the other bench; the approved pack view for shots 06 and 54
  stands two figures on the lane at 1150 and 1010. The plan follows the storyboard: the customers (`neighbour_c`,
  `elder_a`) sit on the second bench at 1650 and 1820, at scale 1.0 so that two heads fit on the 280 px bench inside
  the plate; the pack's lane figures are the listeners of 08–13a. The stall is the storyboard's new small
  bamboo-and-wood build; the pack's stall is the stand-in at the same coordinates until Stage 7 rebuilds it.
- **12** — the storyboard's "quiet bazaar picture" after the laughter is the opening of 13a: the 12-frame dissolve
  (f2556–f2568) lands on 13a's still stall frame, and S026 starts at f2570. There are only 8 frames between the end of
  S025 and the cut.
- **16** — the storyboard has mother and son on a floor mat; the rig has no floor-sitting pose, so they sit on the edge
  of the bed with the bowl on a small table at lap height.
- **18b** — the doctor's visit is staged in the family's room (`rahima_room`), not in a clinic.
- **19a** — the storyboard puts the notes on the earthen floor; the plan puts them on the floor at the near edge of the
  mat, the only bare floor inside the insert's frame.
- **21** — the storyboard has Rashed on the floor by the door; the plan keeps him inside on a low stool. The night is a
  flat palette with no gradient, as the storyboard asks.
- **32** — the storyboard puts Head Sir on the left third; the approved panel 31 has Kuddus facing right toward him and
  the rig has no left-facing three-quarter, so the sides stay as in panel 31.
- **38** — the storyboard asks for Kuddus's shoulder behind Rashed; on the approved yard geography a half-body close-up
  of Rashed cannot contain Kuddus, so the shot is a single.
- **40** — the storyboard's "place for keeping money" is drawn as an empty fold of cloth, because the narration says
  the two hundred taka are gone (S160). If the owner wants notes visible in the box, it is a one-line change.
- **41** — the storyboard's second half of shot 41 (the cut to Kuddus's eyes) falls after the slaps in the timing file,
  so 41b is Kuddus's eyes and Babu's confession is heard off-screen.
- **53** — Kuddus (820) and Rashed (1100) stand where the approved pack view puts them; the match cut from the paper
  lands on the door, which is behind Rashed's right shoulder.
- **55, 56** — the pack's tailor views draw `kuddus_past`; the plan uses the present-day `kuddus`, as in approved panel
  56. The storyboard has the tailor take the shirt in 55; panel 56 has Kuddus still holding it, so the tailor's hand
  only reaches for it and the taking happens off-screen between 56 and 57.
- **57, 58** — Kuddus lies on the cot, as in approved panel 58; the storyboard allows sitting or lying. The lying form
  cannot nod or move its eyes (Appendix D).
- **60** — the plan's frame is wider than the pack's view for shot 60 so the clothes on the alna are in the picture.
- **65** — the storyboard asks for three reaction compositions; the approved panel 65 is one wide. 65b is a plan cut
  inside that composition.
- **66** — the storyboard has Rashed crouch at the box; the approved panel 66b seats him on a low stool. The cut to 66b
  is at the timing file's f21537, not at the panel's f21524.
- **67** — the amounts in the notebook are placeholders.
- **69** — the storyboard asks for approval before Shiuli is used as Halima; the cast has the approved elderly variant
  `halima`, and the plan uses it.
- **70** — `kuddus_front` is not in the approved environment pack.

## Appendix D — Limits of the rig that shape the plan

- **No eye direction.** The `look` parameter renders identically at −3, 0 and 3. Eyelines are carried by view (front,
  three-quarter, profile — all facing screen-right — and back), head `nod`, body `lean` and position.
- **No left-facing view.** Nobody faces screen-left. A person on the right looks at a person on the left with a front
  view and a lean. This is why 32, 38, 53 and 69 are staged the way they are.
- **No lying pose.** A lying figure is `props.bed_form`: a fixed drawing. The man's form has closed eyes and cannot nod
  or look; a small lift of the hand on the quilt is the only motion the plan asks for (57, 58).
- **No floor sitting, no kneeling.** Seated figures sit on a bench, a chair, a stool, a cot or the edge of a bed.
- **Back-view walk not solved.** The foot cycle is lateral, so a figure seen from behind cannot walk away into depth.
  Shots 23, 24b, 44a and 70b need it. 70b is the only one where the exit cannot be staged another way: either Stage 8
  solves the back-view walk (a depth walk with alternating feet and a small bob), or the owner allows a mirrored
  left-facing walk for this one shot, which the storyboard's "native art only" rule would have to except.
- **Back-view heads** are plain hair with ears.
- **Mouths.** All 24 story expressions are closed-mouth; there is no lip-sync anywhere.
- **No full-body rotation, no mirrored art, no camera shake.** The only full-frame effect in the film is the flat night tint of
  44b.

## Appendix E — Known cosmetic leftovers in the approved sheets

- `approvals/key_scenes/`: the label "63" overlaps the top of its panel and the subtitle strip; the labels of 13b and
  01 overlap neighbouring elements.
- `approvals/environment_designs/README.md`: the status line is out of date.
- `approvals/environment_designs/07_kuddus_home.png` and `08_lane_bus_workshop.png`: the design notes are cut off at
  the sheet edge.

None of these affects the plan; they are listed so that they are not mistaken for new defects.
