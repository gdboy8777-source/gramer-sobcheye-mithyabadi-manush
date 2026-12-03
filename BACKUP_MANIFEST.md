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
| `vendor/library/` | Git history (subset of `assets-library-and-reference-style` @ `f18932276c54f8bb309ad5c3da8f4ca8572ce236`) | pending |

## Production data and code

| Path | Storage | Verified |
|---|---|---|
| `production/audio_analysis.md`, `transcript.md`, `sentence_times.json`, `asr_words.json`, `silence.json` | Git history (written by the `analyze-audio` workflow) | pending |
| `production/shot_timing.json`, `camera_plan.md`, `dialogue_map.json` | Git history | pending |
| `research/visual_research.md`, `research/reference_sources.md` | Git history | pending |
| `approvals/**` | Git history | pending |
| `film/**`, `scripts/**`, `.github/workflows/**` | Git history | pending |

## Deliverables

| Path | Storage | Verified |
|---|---|---|
| Final MP4 (1920×1080, 24 fps) | GitHub Release asset | pending |
| Contact sheets / review clips | Actions artifacts (temporary) | pending |

No credential, token, `.env` or `.git/config` is stored in this repository.
