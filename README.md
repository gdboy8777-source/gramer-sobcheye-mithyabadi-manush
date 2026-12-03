# গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ — new film production

Audio-first 2D film in the owner's original flat-SVG Bangladesh cartoon style.

| Item | Value |
|---|---|
| Story | গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ (supplied script + storyboard, single narrator) |
| Picture | 1920×1080, 16:9, 24 fps, H.264 + AAC |
| Style source | [assets-library-and-reference-style](https://github.com/gdboy8777-source/assets-library-and-reference-style) pinned at `f18932276c54f8bb309ad5c3da8f4ca8572ce236` (`v1.1.0-production-pack`) |
| Engine | The library's Python/SVG/CairoSVG + FFmpeg rig, rendered on GitHub Actions |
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
inputs/        supplied script, storyboard, skill; SOURCE.md records provenance
production/    audio analysis, transcript, sentence/shot timing, camera plan, QA report
research/      visual research notes and reference source log (URLs only, no third-party photos)
approvals/     character, environment and key-scene design packs
vendor/library pinned copy of the library subset used by the film
film/          new production code (runtime, environments, timeline, renderer)
scripts/       analysis, preview, render, verification tools
.github/       remote workflows (analysis, preview, segmented render, final render)
```

## Reproduce

```bash
# remote (preferred): run the workflows from the Actions tab
# local equivalent (needs libcairo + ffmpeg):
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
mkdir -p inputs && curl -fsSL -o inputs/NARRATION.wav \
  https://github.com/gdboy8777-source/gramer-sobcheye-mithyabadi-manush/releases/download/inputs-v1/NARRATION.wav
python scripts/render_film.py --stills --times 5,30,60 --out local/stills
```

## Status

See `production/quality_report.md` and `BACKUP_MANIFEST.md`. Technical checks never stand in for an
artistic or listening review; those flags stay false until the review actually happens.
