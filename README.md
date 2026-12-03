# গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ — new film production

Audio-first 2D film in the owner's original flat-SVG Bangladesh cartoon style.

| Item | Value |
|---|---|
| Story | গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ (supplied script + storyboard, single narrator) |
| Picture | 1920×1080, 16:9, 24 fps, H.264 + AAC, 23,198 frames (16:06.58) |
| Style source | [assets-library-and-reference-style](https://github.com/gdboy8777-source/assets-library-and-reference-style) pinned at `f18932276c54f8bb309ad5c3da8f4ca8572ce236` (`v1.1.0-production-pack`) |
| Engine | The library's Python/SVG runtime. SVG is rasterised with **resvg** (`vendor/library/shim/cairosvg.py` routes the library's `cairosvg` calls to the `resvg-py` wheel, the rasteriser the approved sheets were made with) and encoded with **FFmpeg 8.1.4** (pinned static build, sha256-checked, `libx264` + AAC) |
| Where it renders | GitHub Actions runners (`ubuntu-24.04`, Python 3.13, hash-pinned `requirements.lock`, pinned FFmpeg build; all set up by `.github/actions/setup`) |
| Narration | Supplied `NARRATION.wav`, unchanged, muxed once across the final film |
| Backup home | This repository (public) |

The previous film is a **style reference and case study only**. None of its story, timestamps, dialogue cues
or known mistakes are reused here.

## Owner decisions (2026-12-03)

| Decision | Choice | Note |
|---|---|---|
| Engine | Python SVG runtime | The supplied skill doc says "Remotion". The library's Remotion files are assembly scaffold only, so the audited V4 character/pose runtime is used instead. |
| Frame rate | 24 fps | The skill doc says 30 fps; the library's production rules and renderer say 24 fps. 24 fps was chosen. |
| Backup | This dedicated repo | Matches the library's rule that a new production lives in its own repo. |
| Visual research gaps | Proceed with labelled assumptions | Cemetery, tailor shop, tin box and small workshop are design assumptions, not researched facts (see `research/visual_research.md`). |

## Layout

```text
inputs/        supplied script, storyboard; SOURCE.md records provenance
production/    audio analysis, transcript, sentence/shot timing, camera plan, render report, QA report
research/      visual research notes and reference source log (URLs only, no third-party photos)
approvals/     character, environment and key-scene design packs
vendor/library pinned copy of the library subset used by the film, with SHA256SUMS and SOURCE.md
film/          production code
  cast.py        the cast (approved baseline characters and this film's variants)
  places.py      the 20 approved places
  props.py       this film's props
  stage.py       camera, items, figures and the frame renderer (shared by the board and the film)
  panels.py      the 28 approved key-scene compositions
  plan.py        the camera plan as data: cameras, blocking figures, places, lying forms
  timeline.py    23,198 frames cut into the 126 sub-shots of the plan; cameras, moves, dissolves, fade
  shots.py       the scene of a sub-shot at a frame (approved panel picture, or the plan's blocking)
  render.py      a frame of the film as an image (transitions included)
scripts/       analysis, board, checks, render and verification tools
.github/       remote workflows and the shared setup action
```

## Remote workflows

| Workflow | When | What it does |
|---|---|---|
| `validate` | every push to `main`, pull requests, manual | Checks `vendor/library` hashes, the camera plan against the rig and the timing file, the timeline against the plan, and that the 28 approved panels are reproduced pixel for pixel; prints runner capacity; renders the contact sheet of all 126 sub-shots and uploads it (`subshot-sheet`). |
| `preview` | manual (`start`, `frames`, `workers`) | Renders a short segment, verifies it, adds the narration of the same range for a preview, then renders 12 representative stills at full size. Uploads `preview` and `stills`. |
| `render-segments` | manual (`segment_frames`, `workers`, `only`) | Renders the film as deterministic frame ranges in a matrix of runners (at most 8 at a time), verifies each segment and uploads it as `segment-N`. |
| `final-render` | manual | Renders the segments (or reuses those of a `render-segments` run), joins them without re-encoding, muxes the narration once, verifies the final file, uploads `final-film` and commits the render report. |

A segment is a pure function of its frame range, so a segment can be re-rendered on any runner without changing
the film. MP4s, frames and caches are never committed.

## Reproduce

```bash
# remote (preferred): Actions tab -> validate / preview / render-segments / final-render

# local equivalent (Python 3.13 and any ffmpeg/ffprobe on PATH; no system Cairo library is needed)
python -m venv .venv && source .venv/bin/activate
pip install --require-hashes -r requirements.lock
python scripts/check_vendor.py
python scripts/check_camera_plan.py
python scripts/check_shot_list.py
python scripts/check_panels.py
python scripts/render_film.py info
python scripts/render_film.py sheet --out local/subshots_sheet.jpg        # one thumbnail per sub-shot
python scripts/render_film.py stills --labels 01,13a,24b,66b --out local/stills
python scripts/render_film.py segment --start 0 --end 240 --out local/preview.mp4
```

The narration is a Release asset (`inputs-v1`, sha256 `b18392f4…`); the workflows download and check it.
`FILM_LIBRARY_DIR` overrides the vendored library for experiments; the film itself uses `vendor/library`.

## Status

Stage 7 (remote production setup) is in place and has run end to end on GitHub Actions: `validate`, `preview`,
`render-segments` (24 segments) and `final-render` (join, narration muxed once, verification). The run ids and the
verification figures are in `BACKUP_MANIFEST.md`. What the renderer shows today is the **layout pass**: the approved
panel picture for 41 sub-shots and the plan's blocking in a neutral pose for the other 85. Acting (poses,
expressions, hands, props in motion) is Stage 8.

Open items for the owner are listed in `BACKUP_MANIFEST.md` (Open gate). Technical checks never stand in for an
artistic or listening review; those flags stay false until the review actually happens. See
`production/quality_report.md` after the first final render.
