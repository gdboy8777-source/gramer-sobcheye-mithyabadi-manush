# Supplied inputs — provenance

All inputs were supplied by the owner for this production and are backed up here unchanged.

| File | Origin | Drive file id | Notes |
|---|---|---|---|
| `script.txt` | Google Doc export (`text/plain`, UTF-8, BOM removed) | `1TG2vKPb7DgHEyxiiPqHoWtfC2SBhEq3fKIKGDdLcBlA` | Story text, single narrator (Rashed). |
| `storyboard.txt` | Google Doc export (`text/plain`, UTF-8, BOM removed) | `1pv_32fJrxzXW7ZHkMABBgUF3cEGUkKzmP-SSyKIzLjk` | 7 chapters, 70 shots, performance/environment/animation bibles. |
| `SKILL_FINAL_GITHUB_AUTOMATION.md` | Owner-supplied skill document | — | GitHub-first, audio-first production rules. |
| `NARRATION.wav` | Google Drive binary, unchanged | `1z9LbQMLKAF_fpt2XAL9bFLZDBED11ZTU` | 46,395,404 bytes, 24 kHz mono PCM16, sha256 `b18392f4e1335ce019c6a7e3437b6a751e0a92b34ef8742820bdc76eb020c0ac`. |

Drive folder: <https://drive.google.com/drive/folders/1lYCGhAmnqdy3fOz6zWoqVPI2hXBCuXxR>

## Where the WAV lives

The GitHub Contents and Git-Data APIs both reject a 46 MB payload, so the original WAV is stored as a
**Release asset** (durable, not an expiring Actions artifact):

- Release: <https://github.com/gdboy8777-source/gramer-sobcheye-mithyabadi-manush/releases/tag/inputs-v1>
- Direct download: <https://github.com/gdboy8777-source/gramer-sobcheye-mithyabadi-manush/releases/download/inputs-v1/NARRATION.wav>

Every workflow downloads it from that URL and verifies the sha256 before use. It is never split, re-encoded
or replaced by a derivative.
