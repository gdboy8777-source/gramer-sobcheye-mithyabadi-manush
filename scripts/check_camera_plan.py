"""Check production/camera_plan.md against the rig and the timing file, and rebuild Appendix A.

Run from the repository root (the pinned library is vendor/library, or FILM_LIBRARY_DIR):

    python3 scripts/check_camera_plan.py

What it does
  1. Reads every camera tuple of the plan from the `**Camera:**` line of each block
     (`LABEL (cx, cy, z)` or `LABEL fixed (cx, cy, z)`, a move as `start -> end`).
  2. Checks the framing rule: every head box (hair, ears, glasses, neck) of the figures the plan states (film/plan.py,
     FIGS) stays inside the frame with a 12 px margin at the start and at the end of every move. Exits listed in
     DELIBERATE are printed as DELIBERATE; anything else is a failure (exit code 1).
  3. Checks that the `**Time:**` line of every block matches production/shot_timing.json.
  4. Rewrites Appendix A (the camera table) between its markers and prints how many of the 71 timeline entries
     carry a move.
"""
import json
import re
import sys
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import film.cast as K  # noqa: E402  (importing film makes the pinned library, vendor/library, importable)
from film.plan import DELIBERATE, FIGS, parse_plan  # noqa: E402
import cairosvg  # noqa: E402
from PIL import Image  # noqa: E402

PLAN = ROOT / "production" / "camera_plan.md"

TIMING = ROOT / "production" / "shot_timing.json"

MARGIN = 12

def _head_fragment(body):
    t = re.search(r'<g transform="(translate\(0 [^"]*\) rotate\([^"]* 220 \d+\))">', body)
    assert t, body[:300]
    torso = t.group(1)
    m = re.search(r'<g transform="rotate\([^"]* 220 [\d.]+\)">', body[t.end():])
    assert m, body[t.end():t.end() + 300]
    start = t.end() + m.end()
    depth, i = 1, start
    while depth and i < len(body):
        a, b = body.find("<g", i), body.find("</g>", i)
        if b < 0:
            break
        if 0 <= a < b:
            depth += 1
            i = a + 2
        else:
            depth -= 1
            i = b + 4
    return torso, body[start:i - 4]

_cache = {}

def head_local(vid, seated=False, nod=0, lean=0, view="front"):
    key = (vid, seated, nod, lean, view)
    if key in _cache:
        return _cache[key]
    body, _arm = K.actor_parts(vid, 1000, 1000, 1.0, emotion="neutral", view=view, nod=nod, lean=lean, seated=seated)
    torso, frag = _head_fragment(body)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="1200" viewBox="0 0 1500 1200">'
           '<g transform="translate(780 431)"><g transform="%s">%s</g></g></svg>' % (torso, frag))
    im = Image.open(BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert("RGBA")
    bb = im.getchannel("A").getbbox()
    out = (bb[0] - 780, bb[1] - 431, bb[2] - 780, bb[3] - 431)  # relative to (220, 569) of a figure at x=1000, ground=1000
    _cache[key] = out
    return out

def head_box(vid, x, ground, scale, seated=False, view="front"):
    l = head_local(vid, seated, view=view)
    return (x + (l[0] - 220) * scale, ground + (l[1] - 569) * scale, x + (l[2] - 220) * scale, ground + (l[3] - 569) * scale)

def rect(cam):
    cx, cy, z = cam
    cw, ch = 1920 / z, 1080 / z
    cx = max(cw / 2, min(1920 - cw / 2, cx))
    cy = max(ch / 2, min(1080 - ch / 2, cy))
    return (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)

def inside(box, r, m=MARGIN):
    return box[0] >= r[0] + m and box[1] >= r[1] + m and box[2] <= r[2] - m and box[3] <= r[3] - m

def figure_box(fig, end=False):
    if fig[0] == "box":
        return fig[1:], "box"
    vid, x, g, s, fl = fig[:5]
    if end and len(fig) == 7:
        x, g = fig[5], fig[6]
    seated = "s" in fl
    ground = g + (121 * s if seated else 0)
    view = "profile" if "p" in fl else "back" if "b" in fl else "threequarter" if "q" in fl else "front"
    return head_box(vid, x, ground, s, seated, view), vid

def fmt(cam):
    return "(%d, %d, %s)" % (cam[0], cam[1], ("%g" % cam[2]))

def main():
    text = PLAN.read_text(encoding="utf-8")
    plan = parse_plan(text)
    timing = json.loads(TIMING.read_text(encoding="utf-8"))
    tkey = {}
    for s in timing["shots"]:
        k = "41a" if s["shot"] == 41 and s["start_frame"] == 12961 else "41b" if s["shot"] == 41 else "%02d" % s["shot"]
        tkey[k] = s

    problems = []
    # 1. time lines
    for entry, _shots in plan:
        m = re.search(r"### " + entry + r" ·.*?\n- \*\*Time:\*\*[^\n]*?f(\d+)–(\d+) \((\d+) f\)", text, re.S)
        if not m:
            problems.append(f"{entry}: no Time line")
            continue
        s = tkey.get(entry)
        if not s or (int(m.group(1)), int(m.group(2)), int(m.group(3))) != (s["start_frame"], s["end_frame"], s["frames"]):
            problems.append(f"{entry}: Time line does not match shot_timing.json")
    if len(plan) != 71:
        problems.append(f"{len(plan)} blocks, expected 71")

    # 2. framing
    seen = set()
    fails = 0
    for entry, shots in plan:
        for label, c0, c1 in shots:
            if label in seen:
                problems.append(f"{label}: duplicate sub-shot label")
            seen.add(label)
            if label not in FIGS:
                problems.append(f"{label}: no FIGS entry")
                continue
            notes = []
            for cam, tag in ((c0, "start"), (c1, "end")):
                if cam is None:
                    continue
                r = rect(cam)
                for fig in FIGS[label]:
                    hb, vid = figure_box(fig, end=(tag == "end"))
                    if inside(hb, r):
                        continue
                    over = (round(r[0] - hb[0], 1), round(r[1] - hb[1], 1), round(hb[2] - r[2], 1), round(hb[3] - r[3], 1))
                    msg = (f"{vid} {tag} rect=({r[0]:.0f},{r[1]:.0f})-({r[2]:.0f},{r[3]:.0f}) "
                           f"head=({hb[0]:.0f},{hb[1]:.0f})-({hb[2]:.0f},{hb[3]:.0f}) over L/T/R/B={over}")
                    if (label, vid, tag) in DELIBERATE or (label, "*", tag) in DELIBERATE:
                        notes.append("DELIBERATE " + msg)
                    else:
                        notes.append("OUT " + msg)
                        fails += 1
            print(f"{label:5s} " + ("OK" if not notes else " | ".join(notes)))
    for label in FIGS:
        if label not in seen:
            problems.append(f"{label}: in FIGS but not in the plan")

    # 3. Appendix A
    rows = ["| Entry | Sub-shot | Start | End | Type |", "|---|---|---|---|---|"]
    moving = 0
    for entry, shots in plan:
        if any(e is not None for _l, _s, e in shots):
            moving += 1
        for label, s, e in shots:
            rows.append(f"| {entry} | {label} | {fmt(s)} | {fmt(e) if e else '—'} | {'move' if e else 'fixed'} |")
    table = "\n".join(rows)
    new = re.sub(r"(<!-- APPENDIX_A_BEGIN -->\n).*?(<!-- APPENDIX_A_END -->)", lambda m: m.group(1) + table + "\n" + m.group(2),
                 text, flags=re.S)
    if new != text:
        PLAN.write_text(new, encoding="utf-8")
    print(f"\nentries with a move: {moving} of {len(plan)}; locked off: {len(plan) - moving}")
    print(f"sub-shots checked: {len(seen)}; framing failures: {fails}; other problems: {len(problems)}")
    for p in problems:
        print("PROBLEM", p)
    return 1 if (fails or problems) else 0
if __name__ == "__main__":
    sys.exit(main())
