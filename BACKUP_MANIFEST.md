# BACKUP_MANIFEST

Every supplied input, generated deliverable and where it is stored. A file counts as backed up only after
the remote upload has been verified.

## Supplied inputs

| Path | Storage | Verified |
|---|---|---|
| `inputs/script.txt` | Git history | yes |
| `inputs/storyboard.txt` | Git history | yes |
| `inputs/SKILL_FINAL_GITHUB_AUTOMATION.md` | Git history | yes |
| `inputs/NARRATION.wav` (46,395,404 bytes, sha256 `b18392f4e1335ce019c6a7e3437b6a751e0a92b34ef8742820bdc76eb020c0ac`) | Release `inputs-v1` asset (Contents/Git-Data APIs reject this size) | yes — asset size 46,395,404, state `uploaded` |

## Pinned style library

| Path | Storage | Verified |
|---|---|---|
| `vendor/library/` (13 files: 7 library modules, 2 fonts with their licence texts, the cast manifest, the resvg shim; plus `SHA256SUMS` and `SOURCE.md`) | Git history (subset of `assets-library-and-reference-style` @ `f18932276c54f8bb309ad5c3da8f4ca8572ce236`; upstream blob ids recorded in `SOURCE.md`) | yes — pushed in commit `3323f5427d81a45803cce325dcb1ad0d8b7410d3`; `scripts/check_vendor.py` passed in every `validate` run. The library's `backgrounds_manifest.json` is not vendored: no module of the subset and no film module reads it |

## Project documents

| Path | Storage | Verified |
|---|---|---|
| `PROJECT_BRIEF.md` (Stage 1 brief) | Git history (commit `21937591623f8ab93d50e0b5e800b222d370075a`) | yes |
| `README.md` | Git history | yes |

## Production data and code

| Path | Storage | Verified |
|---|---|---|
| `scripts/analyze_audio.py`, `scripts/audit_cues.py`, `scripts/build_shot_timing.py`, `.github/workflows/analyze-audio.yml` | Git history | yes |
| `production/audio_analysis.md`, `transcript.md`, `sentence_times.json`, `script_sentences.json`, `asr_words.json`, `gap_pass.json`, `silence.json`, `plan.json`, `shards/` | Git history (written by the `analyze-audio` workflow, commit `7feb2b023b81f3bcfe4c74676c81ddc5f89f8ff8`, run 47109201941; earlier runs `415793ba…`, `4c642f78…` remain in history) | yes — sizes re-read from the remote tree |
| `production/cue_audit.md`, `production/cue_audit.json` | Git history (commit `342f9f20a79c676f215ced6e1659cb65306918ac`, re-run against the `7feb2b02…` sentence times; first run `01ae4f63…`) | yes |
| `production/shot_timing.json`, `production/shot_timing.md`, `production/dialogue_map.json` | Git history (commit `480805be7cf4e5474c6c49f9aa35052df2139d39`, built from the `7feb2b02…` sentence times) | yes |
| `production/camera_plan.md` (71 blocks, Appendices A–E) | Git history (commit `e6fc7cc159910244023bc4aaa7a19236ca9a456e`) | yes — blob `f325eb90…` re-read from the remote tree; Appendix A rebuilt and the framing check run by `scripts/check_camera_plan.py` (126 sub-shots, 0 failures) |
| `production/storyboard_blocks.json` (the storyboard's 70 blocks as data, the source of the camera plan's directives) | Git history (commit `e6fc7cc159910244023bc4aaa7a19236ca9a456e`) | yes — blob `bbfd8183…` re-read from the remote tree |
| `scripts/check_camera_plan.py` (reads the plan's cameras, checks the framing rule and the time lines against `shot_timing.json`, rebuilds Appendix A) | Git history (commit `e6fc7cc159910244023bc4aaa7a19236ca9a456e`; the figure and camera tables moved to `film/plan.py` in commit `3323f542…`) | yes — blob `c30fb313…` re-read from the remote tree; rerun on the runner in `validate` run 47169645725 (126 sub-shots, 0 failures, plan file unchanged) |
| `film/cast.py` (cast and the seated pose; `actor_parts()` and the seated torso added for Stage 6), `scripts/make_character_pack.py` | Git history | yes |
| `film/places.py`, `scripts/make_environment_pack.py`, `approvals/environment_designs/` (9 PNG sheets, `README.md`, `places.json`) | Git history | yes — rendered by `scripts/make_environment_pack.py`; **approved by the owner on 2026-12-03** (pack commit `34ccbde6…`) |
| `film/props.py`, `scripts/make_keyscene_board.py`, `approvals/key_scenes/` (15 PNG sheets, `README.md`, `APPROVAL.md`, `key_scenes.json`) | Git history | yes — rendered by `scripts/make_keyscene_board.py`; **approved by the owner on 2026-12-03** (board commit `020e5e47…`; 28 panels for shots 1–70) |
| `research/visual_research.md`, `research/reference_sources.md` | Git history | yes |
| `approvals/character_designs/` (11 PNG sheets, `README.md`, `cast.json`, `APPROVAL.md`), `approvals/approvals.json` | Git history | yes — rendered by `scripts/make_character_pack.py`; **approved by the owner on 2026-12-03** (pack commit `63a276c4…`) |
| `film/__init__.py`, `film/stage.py`, `film/panels.py` (the 28 approved compositions), `film/plan.py`, `film/timeline.py`, `film/shots.py`, `film/render.py` — the Stage 7 runtime | Git history (commit `3323f5427d81a45803cce325dcb1ad0d8b7410d3`) | yes — `scripts/check_shot_list.py` and `scripts/check_panels.py` passed on the runner (`validate` run 47169645725: 23,198 frames, 126 sub-shots, 0 problems; 28 approved panels and 41 sub-shots pixel-identical) |
| `scripts/render_film.py`, `scripts/verify_render.py`, `scripts/check_shot_list.py`, `scripts/check_panels.py`, `scripts/check_vendor.py` | Git history (first pushed in commit `3323f542…`) | yes — every command the workflows call has run on a runner |
| `requirements.txt`, `requirements.lock` (sha256-pinned, Python 3.13) | Git history (commit `3323f542…`) | yes — installed with `--require-hashes` on the runner |
| `.github/actions/setup/action.yml`, `.github/workflows/validate.yml`, `preview.yml`, `render-segments.yml`, `final-render.yml` | Git history (first pushed in commit `3323f542…`; the setup action now installs the pinned FFmpeg 8.1.4 static build, sha256 `e832b456…`, after `apt-get update` stalled for 19 minutes on 3 of 24 runners) | yes — all four workflows succeeded on the runners: `validate` 47180236093, `preview` 47177626636, `render-segments` 47178013353, `final-render` 47180231992 |
| `scripts/make_keyscene_board.py` (builders now imported from `film/panels.py`; its output is unchanged) | Git history (commit `3323f542…`) | yes — all 28 panels re-rendered pixel-identical to the approved sheets on the runner |
| other `approvals/**`, other `film/**`, other `scripts/**`, other `.github/workflows/**` | Git history | yes |

## Deliverables

| Path | Storage | Verified |
|---|---|---|
| Final MP4 (1920×1080, 24 fps) | GitHub Release asset | pending |
| Layout-pass film (pipeline proof, **not** the final film): 1920×1080, 24 fps, 23,198 frames, H.264 + AAC, 93,837,998 bytes, sha256 `0bdbf6d00c969ec68eec632ecc874105de938e48152dfa7f593e00a17a4e6a89` | Actions artifact `final-film` of `final-render` run 47180231992 (kept 30 days) | yes — assembled from the 24 verified segments of `render-segments` run 47178013353 and verified in the same run |
| Contact sheets / review clips | Actions artifacts (temporary) | yes for the layout pass — `subshot-sheet` (126 sub-shots) from every `validate` run; `preview` and `stills` from `preview` run 47170113838 |

## Owner decisions recorded

- Engine: Python SVG runtime (not Remotion). Frame rate: 24 fps (not 30 fps). Backup home: this repository.
  Visual research gaps: proceed with labelled design assumptions.
- Narration text of record: the spoken script text. Storyboard cues that differ are kept verbatim and flagged (16 shots).
- Shot order follows the audio: 41a -> 43 -> 41b -> 42 -> 44. All 70 shots are kept; shot 60 is a silent insert inside S245.
- Stage 4 character design (2026-12-03): the whole pack is approved as proposed. Kuddus's flashback has a separate look
  (darker hair, olive shirt and lungi); Halima Khala is the new elderly variant, not Shiuli; the Head Sir wears the Mahbub
  costume with glasses.
- Stage 5 environment design (2026-12-03): all 19 places approved as proposed. Signboards kept ("জলিল টি স্টল",
  "আদর্শ উচ্চ বিদ্যালয়"); the hospital bed stays in the corridor; the front-seated pose and the night/dusk palette
  are approved.
- Stage 6 key-scene board (2026-12-03): all 28 panels approved as proposed. The five new or alternative pictures are
  kept (13a, 24a, 25b, 36a, 66a); title over the cemetery wide, slow push-in on shot 05, S186–S187 on the veranda
  two-shot, S244 bridged over shot 59; nurse and sheet in 26a, whisper in 29, Head Sir's hands in 63 and 65, Rashed
  beside the doorway in 70, purple shirt in the cloth shop, placeholder amounts in 67.

## Open gate

- Stage 6 (key-scene board) was approved on 2026-12-03 and `production/camera_plan.md` is written and pushed.
  Stage 7 (remote production setup) is complete: the pinned library subset, the timeline, the renderer, the checks
  and the four workflows are pushed, and the whole pipeline has run on GitHub Actions — `validate` (run 47180236093),
  `preview` (run 47177626636), `render-segments` (run 47178013353: 24 segments, 23,198 frames, every segment
  verified, no gap and no overlap) and `final-render` (run 47180231992: 23,198 frames decoded, 0 black frames,
  narration level within 0.01 dB of the source, correlation 0.9999). What that file shows is the layout pass — the
  approved panel picture for 41 sub-shots, the plan's blocking in a neutral pose for the other 85; 41.1% of frame
  pairs differ, and the 80% motion threshold of the final render was not applied to it. It is a pipeline proof, not
  the film. The animation build (Stage 8) is next; floor sitting and the back-view walk remain unsolved, lying in
  bed uses the fixed `bed_form`.
- Camera plan (2026-12-03): three items wait for the owner's confirmation before Stage 8 — the 66b frame raised 50 px so
  Rashed's head is inside, the notebook amounts in 67 (placeholders), and the exit in 70b (back-view walk or a mirrored
  walk).
- Two inconsistencies in the plan text were found while building the renderer; the renderer follows the approved
  panels, the plan text needs the owner's confirmation:
  1. "Cast by time" says shots 01–47 use `rashed_teen`. The janaza is present-day: the approved panels 01 and 05
     draw the present-day `rashed`, so sub-shots 01, 02b, 05a, 05b and 61 are rendered with `rashed` (02a, 03 and 04
     have no Rashed in frame); the line should read 06–47. `film/plan.py` still lists `rashed_teen` for the
     back-view figure of 05a, where the approved panel is what the film uses.
  2. Block 22a gives the mother's hand on the quilt at (499, 674). That is the hand position of the lying form on the
     veranda cot (46a). On the bed of `rahima_room` the form's hand is at (440, 656); the plan's point needs a
     `bed_form` hand position for the room's bed.
- Stage 8 props still to build: the tin box of 39b, the tea stall rebuilt to the storyboard description, the small
  table with the medicine bottle in 46a, the notebook over the blue shirt in 68a.

No credential, token, `.env` or `.git/config` is stored in this repository.
