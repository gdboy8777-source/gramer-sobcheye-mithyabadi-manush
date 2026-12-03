"""Check that the film renderer reproduces the 28 approved key-scene panels, pixel for pixel.

Run from anywhere:

    python scripts/check_panels.py

Two comparisons, both at the approved panel size 880x495 (the film frame is rendered at 1920x1080 and reduced the
way the board reduces it):
  1. every panel builder of film/panels.py, at the panel's own camera, against the approved sheet
     (approvals/key_scenes/*.png, read-only);
  2. the film's frame of every sub-shot that shows an approved panel picture (film.shots.PANEL_FOR), at the
     sub-shot's camera, against that same panel picture without the board's dashed end-frame annotation.

Exit code 1 if any picture differs.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import make_keyscene_board as B  # noqa: E402
from film import render as R  # noqa: E402
from film import shots as S  # noqa: E402
from film import timeline as T  # noqa: E402
from film.panels import PANEL_BUILDS  # noqa: E402
from film.stage import render_frame  # noqa: E402

PW, PH = B.PW, B.PH
OUT = ROOT / "approvals" / "key_scenes"


def approved(pid):
    """The approved picture of panel `pid`, cut from its sheet."""
    name, ids = next((n, i) for n, i in B.SHEETS if pid in i)
    x = 40 + ids.index(pid) * 960
    return Image.open(OUT / name).convert("RGB").crop((x, 112, x + PW, 112 + PH))


def diff(a, b):
    return float(np.abs(np.asarray(a, dtype=np.int16) - np.asarray(b, dtype=np.int16)).mean())


def own_frame(tl, sub):
    """The first frame of `sub` that is its own picture (not inside the fade or a dissolve); the title frame for 01."""
    if sub["label"] == "01":
        return S.TITLE_FRAMES - 1
    f = sub["start"]
    while f < sub["end"] - 1 and (tl.fade_at(f) < 1.0 or tl.dissolve_at(f)):
        f += 1
    return f


def main():
    tl = T.load()
    bad = []
    for pid in PANEL_BUILDS:
        d = diff(B.panel_image(next(p for p in B.PANELS if p["id"] == pid)), approved(pid))
        if d != 0.0:
            bad.append((pid, "builder vs approved sheet", d))
    n = 0
    for lab, pid in S.PANEL_FOR.items():
        sub = tl.subshot(lab)
        f = own_frame(tl, sub)
        b = PANEL_BUILDS[pid](**S.PANEL_ARGS.get(lab, {}))
        ref = render_frame(b["place"], [it for it in b.get("items", ()) if not it.board], tl.camera_at(sub, f),
                           size=(PW, PH), inside=b.get("inside"), window=b.get("window", False))
        d = diff(R.frame_image(f, tl).resize((PW, PH), Image.LANCZOS), ref)
        n += 1
        if d != 0.0:
            bad.append((lab, f"film frame f{f} vs panel {pid}", d))
    print(f"approved panels: {len(PANEL_BUILDS)} builders checked against the approved sheets; "
          f"{n} sub-shots checked as film frames")
    for pid, what, d in bad:
        print("DIFFERS", pid, what, f"mean abs diff {d:.4f}")
    print(f"pictures that differ: {len(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
