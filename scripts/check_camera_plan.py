#!/usr/bin/env python3
"""Check production/camera_plan.md against the rig and the timing file, and rebuild Appendix A.

Run from the repository root, the same way the board scripts are run:

    FILM_LIBRARY_DIR=... PYTHONPATH=<library shim>:<library src> python3 scripts/check_camera_plan.py

What it does
  1. Reads every camera tuple of the plan from the `**Camera:**` line of each block
     (`LABEL (cx, cy, z)` or `LABEL fixed (cx, cy, z)`, a move as `start -> end`).
  2. Checks the framing rule: every head box (hair, ears, glasses, neck) of the figures listed in FIGS stays
     inside the frame with a 12 px margin at the start and at the end of every move. Exits listed in DELIBERATE
     are printed as DELIBERATE; anything else is a failure (exit code 1).
  3. Checks that the `**Time:**` line of every block matches production/shot_timing.json.
  4. Rewrites Appendix A (the camera table) between its markers and prints how many of the 71 timeline entries
     carry a move.

FIGS holds the figure positions the plan text states, per sub-shot label. A figure is
    (cast_id, x, ground_or_seat, scale, flags)            flags: s seated, p profile, b back, q three-quarter
    (cast_id, x0, g0, scale, flags, x1, g1)               the same figure at its end position (for the end rect)
    ("box", x0, y0, x1, y1)                               a head that is not a rig figure (the lying form)
"""
import json
import re
import sys
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import cairosvg  # noqa: E402
from PIL import Image  # noqa: E402

import film.cast as K  # noqa: E402

PLAN = ROOT / "production" / "camera_plan.md"
TIMING = ROOT / "production" / "shot_timing.json"
MARGIN = 12


# ------------------------------------------------------------------ head boxes, measured from the rendered head group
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


# ------------------------------------------------------------------ the figures the plan states, per sub-shot label
J = [("neighbour", 760, 830, .8, ""), ("imam", 1000, 838, .8, ""), ("elder_a", 1240, 830, .8, "q"),
     ("elder_b", 1480, 842, .8, "q"), ("neighbour_c", 1720, 852, .8, "q"), ("neighbour_b", 880, 915, .9, ""),
     ("jalil", 1120, 925, .9, ""), ("relative_a", 1360, 918, .9, "q"), ("relative_b", 620, 1000, 1.0, ""),
     ("relative_c", 1600, 1010, 1.0, "")]
J11 = J + [("rashed_teen", 300, 1040, 1.1, "q")]
JALIL = ("jalil", 1560, 832, .85, "")
STALL = [JALIL, ("kuddus_past", 1420, 873, 1.15, "s"), ("neighbour", 1150, 1000, 1.1, ""), ("neighbour_b", 1010, 1020, 1.12, "")]
KP = "kuddus_past"
KUDDUS_HEAD_58 = ("box", 221, 650, 301, 704)      # Kuddus's head on the pillow in the lying form of panel 58
RASHED_58 = ("rashed", 960, 1000, 1.1, "")
STALL_63 = [("neighbour", 950, 1000, 1.05, "q"), ("neighbour_c", 805, 1010, 1.05, ""),
            ("rashed", 1250, 873, 1.15, "s"), ("rashed", 1250, 1030, 1.15, ""), JALIL, ("head_sir_old", 1740, 873, 1.15, "s")]
STALL_65 = [("neighbour", 640, 1010, 1.1, "b"), ("neighbour_c", 860, 1000, 1.1, ""), ("rashed", 1250, 1030, 1.15, ""),
            JALIL, ("head_sir_old", 1740, 873, 1.15, "s")]
YARD_53 = [(KP, 820, 1000, 1.0, ""), ("rashed", 1100, 1000, 1.0, "")]

FIGS = {
    # first chapter
    "01": J11, "02a": J, "02b": [("rashed_teen", 300, 1040, 1.1, "p")],
    "03": J[:8] + [("relative_a", 1340, 1040, 1.1, "q"), ("relative_c", 1600, 1050, 1.1, "")],
    "04a": [("neighbour", 520, 1060, 1.3, "q"), ("relative_b", 760, 960, 1.0, ""), ("neighbour_b", 940, 950, .95, ""),
            ("jalil", 1240, 1000, 1.1, "")],
    "04b": [("neighbour", 520, 1060, 1.3, "q"), ("relative_b", 760, 960, 1.0, ""), ("neighbour_b", 940, 950, .95, ""),
            ("jalil", 1240, 1000, 1.1, "")],
    "04c": [("neighbour_b", 940, 950, .95, ""), ("jalil", 1240, 1000, 1.1, "")],
    "05a": [("rashed_teen", 250, 1160, 1.6, "b")] + J, "05b": [],
    "06a": [], "06b": [JALIL, (KP, 1420, 873, 1.15, "s"), ("neighbour_c", 1650, 873, 1.0, "s"),
                     ("elder_a", 1820, 873, 1.0, "s")],
    "07": [JALIL, (KP, 1420, 873, 1.15, "s")],
    "08": [JALIL, (KP, 1420, 873, 1.15, "s"), ("neighbour", 1150, 1000, 1.1, "q"), ("neighbour_b", 1010, 1020, 1.12, "q")],
    "09": [(KP, 1420, 873, 1.15, "sb"), JALIL], "10": [(KP, 1420, 873, 1.15, "s"), JALIL],
    "11": [(KP, 1420, 873, 1.15, "sb"), JALIL], "12": STALL,
    "13a": [JALIL, (KP, 1420, 873, 1.15, "sq"), ("neighbour", 1000, 1000, 1.1, "q"), ("neighbour_b", 760, 1010, 1.1, "q")],
    "13b": [(KP, 400, 1000, 1.2, ""), ("neighbour_b", 740, 990, 1.1, "q")],
    "14": [JALIL, (KP, 1340, 873, 1.15, "s"), ("neighbour", 700, 1000, 1.1, "q"), ("neighbour_b", 540, 1010, 1.1, "q")],
    "15": [("rahima", 700, 985, 1.1, ""), ("rashed_teen", 1225, 747.1, .55, "s")],
    "16a": [("rahima", 290, 686, .95, "s"), ("rashed_teen", 480, 686, .95, "s")],
    "16b": [("rahima", 290, 686, .95, "s"), ("rashed_teen", 480, 686, .95, "s")],
    "17a": [("rahima", 420, 686, 1.0, "sp")], "17b": [],
    "17c": [("rashed_teen", 300, 985, 1.1, "q"), ("rahima", 500, 686, 1.0, "s")],
    "18a": [], "18b": [("rashed_teen", 900, 782.4, 1.1, "")],
    "19a": [], "19b": [("rashed_teen", 900, 782.4, 1.1, "")],
    "20": [("rashed_teen", 1215, 783.46, 1.0, "s"), ("head_sir", 1690, 985, 1.0, "")],
    "21a": [("rashed_teen", 1280, 891, 1.1, "s")],
    "21b": [("rashed_teen", 1180, 1000, 1.1, "", 640, 1000), ("rahima", 300, 686, 1.0, "s")],
    "21c": [("rashed_teen", 290, 686, 1.1, "sq"), ("rahima", 500, 686, 1.0, "s")],
    "22a": [], "22b": [("rashed_teen", 660, 891, 1.1, "s")],
    "23": [("rashed_teen", 900, 1000, 1.15, "b")],
    "24a": [], "24b": [("rashed_teen", 1225, 838, .95, "b"), (KP, 536, 593, .45, "sq")],
    "25a": [("rashed_teen", 1150, 1010, 1.1, "q")],
    "25b": [("rashed_teen", 1180, 1000, 1.1, ""), (KP, 1520, 1000, 1.1, ""), ("nurse", 1770, 960, .95, "")],
    "26a": [("rashed_teen", 1090, 879.2, 1.1, "s"), ("nurse", 600, 1000, .95, "")],
    "26b": [("rashed_teen", 1090, 879.2, 1.1, "s")],
    "27a": [("head_sir", 1460, 1000, 1.1, ""), ("rashed_teen", 900, 1000, 1.1, "")],
    "27b": [("head_sir", 1460, 1000, 1.1, ""), ("rashed_teen", 900, 1000, 1.1, "")],
    "28": [("rashed_teen", 900, 1000, 1.1, "q"), ("head_sir", 1700, 1000, 1.1, "")],
    "29": [("relative_a", 160, 1420, 1.6, "b"), ("relative_c", 1760, 1420, 1.6, "b"), ("rashed_teen", 900, 1000, 1.1, ""),
           ("neighbour", 540, 1420, 1.4, ""), ("neighbour_b", 1220, 1420, 1.4, "")],
    "30a": [(KP, 965, 935, 1.05, ""), ("rashed_teen", 560, 1000, 1.1, "q"), ("head_sir", 1700, 1000, 1.1, "")],
    "30b": [(KP, 965, 935, 1.05, ""), ("rashed_teen", 560, 1000, 1.1, "q")],
    "31": [(KP, 965, 935, 1.05, "q")],
    "32a": [(KP, 965, 935, 1.05, "q"), ("head_sir", 1500, 1000, 1.1, "")],
    "32b": [(KP, 965, 935, 1.05, "q"), ("head_sir", 1500, 1000, 1.1, "")],
    "33a": [], "33b": [(KP, 965, 935, 1.05, "q")],
    "34a": [(KP, 700, 980, 1.1, "q"), ("buyer", 980, 985, 1.1, "")], "34b": [],
    "34c": [(KP, 700, 980, 1.1, "q"), ("buyer", 980, 985, 1.1, "")],
    "34d": [(KP, 1000, 1000, 1.1, ""), ("head_sir", 1215, 783.46, 1.0, "s")],
    "35a": [JALIL, (KP, 1420, 873, 1.15, "s"), ("neighbour", 700, 1000, 1.1, "q"), ("neighbour_b", 540, 1010, 1.1, "q")],
    "35b": [(KP, 1420, 873, 1.15, "sp"), JALIL],
    "36a": [], "36b": [(KP, 840, 676.15, .38, "sq"), ("rashed_teen", 1288, 728, .38, "")],
    "37": [(KP, 840, 676.15, .38, "s"), ("rashed_teen", 1130, 760, .40, "")],
    "38": [("rashed_teen", 1130, 760, .40, "")],
    # flashback
    "39a": [(KP, 840, 676.15, .38, "s")],
    "39b": [("babu", 1130, 760, .40, ""), (KP, 840, 676.15, .38, "s")],
    "40a": [], "40b": [("babu", 1130, 760, .40, ""), (KP, 840, 722, .38, "")],
    "41a": [("babu", 760, 1000, 1.12, "p")], "41b": [(KP, 1010, 1000, 1.1, "")],
    "42a": [(KP, 1255, 863.46, 1.0, "sq"), ("babu", 760, 940, .9, "")],
    "42b": [(KP, 1255, 863.46, 1.0, "sq"), ("babu", 760, 940, .9, "")],
    "43a": [(KP, 1010, 1000, 1.1, "p"), ("babu", 1250, 1000, 1.12, "")],
    "43b": [(KP, 1010, 1000, 1.1, "p"), ("babu", 1300, 1040, 1.3, "b")],
    "44": [(KP, 380, 1050, 1.4, "q"), ("babu", 960, 852, 1.2, "b")],
    "45a": [(KP, 400, 1000, 1.2, ""), ("neighbour_b", 740, 990, 1.1, "")],
    "45b": [(KP, 800, 1000, 1.0, ""), ("neighbour_c", 980, 720, .36, "")],
    "45c": [(KP, 300, 1050, 1.3, "b"), ("babu_adult", 1500, 800, .42, "b"), ("neighbour", 1380, 792, .42, ""),
            ("relative_b", 1620, 812, .42, ""), ("neighbour_b", 1730, 790, .42, "")],
    "46a": [(KP, 1420, 1000, 1.05, "")], "46b": [(KP, 1420, 1000, 1.05, "")],
    "47a": [(KP, 600, 704, 1.0, "s")], "47b": [(KP, 600, 704, 1.0, "s")], "47c": [(KP, 600, 704, 1.0, "s")],
    # present
    "48a": [("kuddus", 1255, 863.46, 1.0, "s"), ("rashed", 820, 1000, 1.1, "q")],
    "48b": [("kuddus", 300, 1050, 1.35, "b"), ("babu_adult", 1500, 800, .42, "b"), ("neighbour", 1380, 792, .42, ""),
            ("relative_b", 1620, 812, .42, ""), ("neighbour_b", 1730, 790, .42, "")],
    "49a": [("kuddus", 1255, 863.46, 1.0, "s"), ("rashed", 820, 1000, 1.1, "q")],
    "49b": [("kuddus", 1255, 863.46, 1.0, "s"), ("rashed", 820, 1000, 1.1, "q")],
    "50a": [("kuddus", 1255, 863.46, 1.0, "s"), ("rashed", 820, 880.1, 1.1, "s")],
    "50b": [("kuddus", 1255, 863.46, 1.0, "s"), ("rashed", 820, 880.1, 1.1, "s")],
    "51a": [("rashed", 420, 1000, 1.15, "q", 1500, 1000)], "51b": [("rashed", 700, 1000, 1.15, "")],
    "51c": [("rashed", 900, 752, 1.1, "s")], "52": [("rashed", 900, 1000, 1.1, "")],
    "53a": YARD_53, "53b": YARD_53, "53c": YARD_53,
    "54": [JALIL, ("kuddus", 1420, 873, 1.15, "s")],
    "55a": [("kuddus", 640, 1045, 1.2, ""), ("tailor", 1010, 1000, 1.1, "")],
    "55b": [("kuddus", 640, 1045, 1.2, "")],
    "55c": [("kuddus", 640, 1045, 1.2, ""), ("tailor", 1010, 1000, 1.1, "")],
    "56": [("kuddus", 640, 1045, 1.2, ""), ("tailor", 1010, 1000, 1.1, "")],
    "57a": [RASHED_58, KUDDUS_HEAD_58], "57b": [RASHED_58, KUDDUS_HEAD_58],
    "58a": [RASHED_58, KUDDUS_HEAD_58], "58b": [RASHED_58, KUDDUS_HEAD_58],
    "59": [("neighbour", 1180, 772, .42, "q")], "60": [], "61": J11,
    "62": [("neighbour_b", 640, 1000, 1.1, ""), ("neighbour_c", 805, 1010, 1.05, ""), ("neighbour", 950, 1000, 1.05, "q"),
           ("rashed", 1250, 873, 1.15, "s"), JALIL, ("head_sir_old", 1740, 873, 1.15, "s")],
    "63a": STALL_63, "63b": STALL_63, "63c": STALL_63,
    "64a": [("rashed", 1250, 1030, 1.15, ""), JALIL], "64b": [("rashed", 1250, 1030, 1.15, ""), JALIL],
    "64c": [JALIL], "65a": STALL_65, "65b": [JALIL, ("head_sir_old", 1740, 873, 1.15, "s")], "65c": STALL_65,
    "66a": [("halima", 840, 676.2, .38, "sq"), ("rashed", 1230, 760, .40, "")],
    "66b": [("rashed", 1480, 859, 1.25, "s")], "67": [], "68a": [],
    "68b": [("rashed", 1480, 859, 1.25, "sp")],
    "69a": [("halima", 900, 850, 1.1, ""), ("rashed", 1480, 859, 1.25, "s")],
    "69b": [("halima", 900, 850, 1.1, ""), ("rashed", 1480, 859, 1.25, "s")],
    "70": [("rashed", 1390, 800, 1.1, "")],
}

# (label, cast id or "*", "start" | "end") — exits the plan states on purpose (Appendix B)
DELIBERATE = {
    ("05a", "*", "end"), ("05a", "relative_a", "start"), ("05a", "elder_b", "start"),
    ("05a", "relative_c", "start"), ("05a", "neighbour_c", "start"), ("12", "neighbour", "start"),
    ("12", "neighbour_b", "start"), ("16b", "rahima", "start"), ("16b", "rashed_teen", "start"),
    ("21b", "rahima", "start"), ("39b", KP, "start"), ("42b", "babu", "end"), ("46a", KP, "start"), ("50a", "rashed", "start"),
    ("50a", "rashed", "end"), ("53a", KP, "start"), ("53c", "rashed", "start"), ("55b", "kuddus", "start"),
    ("55c", "tailor", "end"), ("58b", "box", "end"), ("63b", "neighbour", "end"), ("63b", "neighbour_c", "end"),
    ("63c", "neighbour", "start"), ("63c", "neighbour_c", "start"), ("64c", "jalil", "start"), ("69b", "rashed", "start"),
}

TUP = r"`\((\d+),\s*(\d+),\s*([\d.]+)\)`"
LABELLED = re.compile(r"(?<![\w.])(\d{2}[a-e]?)(?:/(\d{2}[a-e]?))?\s+(?:fixed\s+)?" + TUP
                      + r"(?:\s*(?:→|->)\s*" + TUP + r")?")
LEADING = re.compile(r"^(?:fixed\s+)?" + TUP + r"(?:\s*(?:→|->)\s*" + TUP + r")?")


def parse_plan(text):
    """-> [(entry, [(label, start, end_or_None), ...]), ...] in document order."""
    out = []
    for block in re.split(r"(?=^### )", text, flags=re.M):
        m = re.match(r"### (\d{2}[ab]?) ", block)
        if not m:
            continue
        entry = m.group(1)
        cam = re.search(r"- \*\*Camera:\*\*\s*(.*?)(?=\n- \*\*|\n\n|\n### |\Z)", block, re.S)
        body = " ".join(cam.group(1).split()) if cam else ""
        shots = []
        lead = LEADING.match(body)
        pos = 0
        if lead:
            s = tuple(float(v) for v in lead.groups()[:3])
            e = tuple(float(v) for v in lead.groups()[3:]) if lead.group(4) else None
            shots.append((entry, s, e))
            pos = lead.end()
        for mm in LABELLED.finditer(body, pos):
            s = tuple(float(v) for v in mm.groups()[2:5])
            e = tuple(float(v) for v in mm.groups()[5:8]) if mm.group(6) else None
            shots.append((mm.group(1), s, e))
            if mm.group(2):
                shots.append((mm.group(2), s, e))
        out.append((entry, shots))
    return out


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
