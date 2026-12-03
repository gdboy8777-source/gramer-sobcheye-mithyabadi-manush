# গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ — new film production

Audio-first 2D film in the owner's original flat-SVG Bangladesh cartoon style.

| Item | Value |
|---|---|
| Story | গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ (supplied script + storyboard, single narrator) |
| Picture | 1920×1080, 16:9, 24 fps, H.264 + AAC (the established style default from the library's `docs/PRODUCTION_RULES.md`) |
| Style source | [assets-library-and-reference-style](https://github.com/gdboy8777-source/assets-library-and-reference-style) pinned at `f18932276c54f8bb309ad5c3da8f4ca8572ce236` (`v1.1.0-production-pack`) |
| Engine | The library's Python/SVG/CairoSVG + FFmpeg rig (vendored, unmodified). The library's Remotion scaffold is assembly-only and is not used as a character rig. |
| Narration | Supplied `NARRATION.wav`, unchanged, muxed once across the final film |

The previous film is a **style reference and case study only**. None of its story, timestamps, dialogue cues
or known mistakes are reused here.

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
