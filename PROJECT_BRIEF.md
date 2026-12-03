# Project brief — গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ

Stage 1 (inspect supplied materials). Written 2026-12-03, after the Stage 2 timing maps and the Stage 3 research.
This brief records what was inspected and what was decided. It is not an approval: the character, environment
and key-scene gates (Stages 4–6) are still open.

## 1. The film

| Item | Value |
|---|---|
| Story | Rashed, 17, recalls Kuddus Chacha, the village's "biggest liar", who took the blame for a theft Rashed committed |
| Length | 16:06.58 — 966.570 s of narration = 23,198 frames at 24 fps |
| Picture | 1920×1080, 16:9, 24 fps, H.264 + AAC |
| Sound | One narrator; the supplied `NARRATION.wav`, unchanged, muxed once |
| Structure | 7 chapters, 70 storyboard shots, 71 timeline entries, 136 beats |
| Style | The owner's flat-SVG Bangladesh cartoon style; library pinned at `f18932276c54f8bb309ad5c3da8f4ca8572ce236` (`v1.1.0-production-pack`) |
| Engine | The library's Python/SVG runtime, rendered on GitHub Actions |

The story in short: Kuddus Chacha boasts that his son sends money from Dubai. Rashed's mother falls ill; he steals
the school's 8,000-taka poor-student exam fund for her treatment and she dies. Kuddus confesses to the theft
himself and sells his last land to repay it. His own son Babu had already left home after being shamed for taking
200 taka for his mother's medicine. Fifteen years later, after Kuddus's janaza, Rashed confesses at the tea shop.
The film ends on Babu's blue shirt and a door left open.

## 2. Supplied materials (all inspected)

| File | What it is | Size |
|---|---|---|
| `inputs/NARRATION.wav` | PCM mono, 24 kHz, 16-bit, 966.570 s; sha256 `b18392f4e1335ce019c6a7e3437b6a751e0a92b34ef8742820bdc76eb020c0ac` | 46,395,404 B |
| `inputs/script.txt` | 305 sentences, 8,756 characters | 30,030 B |
| `inputs/storyboard.txt` | 7 chapters, 70 shots, each with a narration cue | 84,492 B |
| `inputs/SKILL_FINAL_GITHUB_AUTOMATION.md` | the production skill | 46,716 B |
| `assets-library-and-reference-style` | style source: 10 characters, 768 model SVGs, 80 poses, 27 stages, 33 props | pinned |

All 70 storyboard shots and all 305 script sentences were read in full.

## 3. Audio inspection

- One file with no separate dialogue or effects track, so there is nothing to synchronise against.
- 417 speech spans and 417 pauses (0.21–1.64 s, median 0.79 s); peak −11.96 dBFS, noise floor −78.06 dBFS.
- The narrator says the film title in 0.00–2.12 s; it is not a script sentence. The first sentence starts at
  3.37 s; the last ends at 966.36 s, and the final 0.21 s is silence.
- 2.52 s of measured speech (0.4 % of 629.85 s) lies outside every sentence: the title, 285.34–285.42 s and
  406.96–407.28 s.

## 4. Script reading

- A single narrator voices the whole film. 91 sentences quote a character; there is no direct-dialogue track.
  Every mouth stays closed, no speech bubble is drawn and no lip-sync is planned.
- People: Kuddus Chacha; Rashed (17, then 32); Rahima, his mother; Jalil, the tea-shop keeper; the Head Sir;
  Babu, Kuddus's son (class 7 at the time); Halima Khala, a neighbour; Kuddus's wife (shown only as a hand);
  a nurse; a doctor (hands only); a tailor; a land buyer; teachers and villagers; bus passengers; the eleven
  at the janaza.
- Casting proposed from the library, to be confirmed at the character gate: Kuddus = Karim, Rashed = Rakib,
  Rahima = Amena. Babu = `rakib_child` only if it reads as a class-7 boy, otherwise a new adolescent variant
  (the storyboard requires this test). Halima Khala = `shiuli` only after a costume and role check, otherwise
  a new elderly female variant.

## 5. Storyboard against script and audio

- 54 of the 70 cues are exact quotes of the script; 16 are not (shots 14, 26, 35, 37, 39, 41, 42, 43, 44, 47,
  48, 56, 60, 61, 66, 67). In every one of those the audio speaks the script, not the cue
  (`production/cue_audit.md`).
- Owner decisions of 2026-12-03: the spoken script text is the narration text of record; the order follows the
  audio (41a → 43 → 41b → 42 → 44); all 70 shots are kept, with shot 60 as a 1.83 s silent insert.
- The storyboard has no picture for six spoken passages (shots 13, 24, 25, 36, 48, 66), and nine questions are
  open for the key-scene gate. Both lists are at the end of `production/shot_timing.md`.

## 6. Audio-led sequence outline

| Chapter | Shots | Time | Length | Sentences | Beats |
|---|---|---|---|---|---|
| 01 জানাজায় এগারো জন মানুষ | 1–5 | 0:00.00–1:08.83 | 68.83 s | 14 | 12 |
| 02 গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ | 6–14 | 1:08.83–2:31.00 | 82.17 s | 23 | 13 |
| 03 মায়ের অসুখ, ছেলের চুরি | 15–27 | 2:31.00–6:10.42 | 219.42 s | 73 | 25 |
| 04 যে অপরাধের দায় কুদ্দুস নিলেন | 28–35 | 6:10.42–7:39.38 | 88.96 s | 25 | 12 |
| 05 বাবু, দুইশো টাকা এবং একটা থাপ্পড় | 36–48 | 7:39.38–10:29.08 | 169.71 s | 55 | 26 |
| 06 একটা ভুলের দ্বিতীয় সুযোগ | 49–58 | 10:29.08–12:56.83 | 147.75 s | 53 | 20 |
| 07 যে দরজা আর বন্ধ হলো না | 59–70 | 12:56.83–16:06.58 | 189.75 s | 63 | 28 |

The sentence column sums to 306 because S245 is split between shots 59 and 60. The full outline, with every
beat's frames and a coverage proposal, is `production/shot_timing.md`.

## 7. What the timing can be trusted for

- The times come from speech recognition (faster-whisper large-v3) aligned to the script: 6,791 of 8,756
  script characters matched (77.6 %). They are proposals, not a listening review.
- Five sentences have low-confidence, interpolated timing: S060 222.28–225.85, S123 415.13–417.31,
  S231 743.38–745.47, S232 746.17–748.74, S275 874.47–881.34. S074 is flagged `fast`.
- Two speech spans have no recognised words: 743.38–745.47 s (inside S231) and 879.86–881.34 s (inside S275).
- Eight sentence boundaries have no measured pause; none of them is a shot cut.
- Cuts: 69 of the 70 shot cuts sit at the middle of a measured pause. The 70th (into shot 60, 780.31 s) is at a
  word boundary inside S245. Of the 136 beats, 62 start at a pause, 2 at a word boundary inside continuous
  speech (shot 2 at 15.21 s, shot 5 at 66.50 s) and 1 at a sentence boundary with no pause (shot 67 at
  910.25 s).
- All of this needs a listening check before the final render. It does not block the design gates.

## 8. Style and runtime limits that shape the design

- Picture rules: code/SVG art only; flat colours with no gradients, texture or boiling; black pupils only;
  skin-colour eyelids; no necks; no invented phonemes; hand props bound to the hand; restrained sound effects.
- Runtime: 24 fps, 1920×1080, scenes contiguous from frame 0, timeline within 1/24 s of the narration; 12
  poses; floor sitting is Amena-only; holding a child and sari/pallu adjustment are unsolved; side and back
  walking are not solved by switching the head view; props are a whitelist (cup, kettle, chair, stool, bowl,
  doll, bag, glasses, food, sewing workstation).
- What this means here: the nine hand-contact props the storyboard names (tea cup, kettle, prescription,
  drawer and money, tin box, Babu's shirt, folded money, wooden box, notebook and page) and the slap in shot 43
  need contact work beyond the runtime's defaults. Shots 1 and 61 need eleven distinct attendees in the same
  positions. New props and backgrounds are needed (cemetery, school, tea stall, tailor workspace, workshop,
  bus stand, and the rest listed in the environment gate).
- The previous film is a style reference only. None of its story, timestamps, cues or known mistakes are
  reused, and its approvals do not apply to this film.

## 9. Research status

- Usable references: village tea stall, rural school. Partial: bus stand.
- Not researched, and therefore labelled design assumptions: the cemetery, the tailor shop, the tin box and the
  small workshop. Image search returned irrelevant results for these four; the owner decided to proceed with
  labelled assumptions.
- Sources are logged as URLs in `research/reference_sources.md`. No third-party photograph is stored or reused.

## 10. Decisions on record

| Decision | Choice |
|---|---|
| Engine | Python SVG runtime (not Remotion) |
| Frame rate | 24 fps (not 30 fps) |
| Backup home | this repository |
| Research gaps | proceed with labelled assumptions |
| Narration text | the spoken script text; cues that differ are kept verbatim and flagged |
| Shot order | follows the audio: 41a → 43 → 41b → 42 → 44 |
| Shot count | all 70 kept; shot 60 is a silent insert |

## 11. Next: three approval gates

1. **Character design pack** (`approvals/character_designs/`): front, side and three-quarter views, expression
   sheet, palette, height comparison and a pose sheet for each recurring character.
2. **Environment pack** (`approvals/environment_designs/`): cemetery, school exterior and office, tea stall,
   tailor workspace, workshop, bus stand, night lane, house interior and yard, hospital.
3. **Key-scene board**: the major beats with camera, placement, props, and the open questions from
   `production/shot_timing.md`.

No character rigging, final background or scene animation starts before its gate is approved. After the gates
come Stage 7 (remote render workflows), Stage 8 (animation), Stage 9 (deterministic timing), Stage 10 (QA) and
Stage 11 (delivery).

## 12. Risks to keep in view

- Ten beats run longer than 15 s on one composition. The longest is 20.0 s in shot 13, which has no storyboard
  action.
- A 16-minute render has to be segmented on the Actions runner, and the library ships no render workflow, so
  one must be built.
- The narration peaks at −11.96 dBFS. Any gain at mux is a render-stage setting, never an edit to the narration.
- Technical checks are not artistic approval. The result flags `listeningReviewed`, `artisticReviewComplete`
  and `finalDeliveryReady` stay false until those reviews actually happen.
