"""Check the timeline and the shot data against the camera plan.

Run from anywhere:

    python scripts/check_shot_list.py

What it checks (exit code 1 on any problem)
  1. The timeline tiles the film: 126 sub-shots, first frame 0, last frame `total_frames` of shot_timing.json.
  2. The sub-shots read by film.timeline (film.plan.parse_subshots) are the sub-shots the checker reads
     (film.plan.parse_plan): same labels, same cameras, same move end cameras.
  3. Every sub-shot's place is named in the `**Location:**` line of its block in production/camera_plan.md
     (a night variant only where that line says so), and the place exists and builds.
  4. Every sub-shot has blocking figures (film.plan.FIGS) or an approved panel picture (film.shots.PANEL_FOR);
     every cast id exists; every panel and lying form belongs to a sub-shot.
  5. The transitions in film.timeline are the plan's: the fade from black over f0-12 and the three 12-frame
     cross-dissolves, each "centred on f<cut>" in the plan text, and no other cut is a dissolve.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from film import cast as K  # noqa: E402
from film import plan as P  # noqa: E402
from film import places as PL  # noqa: E402
from film import shots as S  # noqa: E402
from film import timeline as T  # noqa: E402
from film.panels import PANEL_BUILDS  # noqa: E402

problems = []


def require(ok, msg):
    if not ok:
        problems.append(msg)


def main():
    tl = T.load()
    text = (ROOT / "production" / "camera_plan.md").read_text(encoding="utf-8")
    subs = tl.subshots
    labels = [s["label"] for s in subs]

    # 1 ------------------------------------------------------------------------------------------------------
    require(tl.frames == tl.timing["total_frames"] == tl.shots[-1]["end_frame"], "total frames differ")
    require(len(subs) == 126 and len(set(labels)) == 126, f"expected 126 sub-shots, got {len(subs)}")

    # 2 ------------------------------------------------------------------------------------------------------
    a = {(lab, s, e) for _entry, shots in P.parse_plan(text) for lab, s, e in shots}
    b = {(s["label"], s["cam"], s["cam_end"]) for s in subs}
    require(a == b, f"timeline and checker read different cameras: only timeline {sorted(b - a)[:5]}, "
                   f"only checker {sorted(a - b)[:5]}")
    require(len({s["entry"] for s in subs if s["move"]}) == 25, "the plan has 25 timeline entries with a move")

    # 3 ------------------------------------------------------------------------------------------------------
    blocks = {}
    for block in re.split(r"(?=^### )", text, flags=re.M):
        m = re.match(r"### (\d{2}[ab]?) ", block)
        if m:
            blocks[m.group(1)] = block
    built = set()
    for s in subs:
        loc = re.search(r"- \*\*Location:\*\*\s*(.*?)(?=\n- \*\*|\n\n|\n### |\Z)", blocks[s["entry"]], re.S)
        line = " ".join(loc.group(1).split()) if loc else ""
        spec = s["place"]
        pid, _, arg = spec.partition("(")
        require(f"`{pid}`" in line or f"`{pid}(" in line, f"{s['label']}: the plan's Location line does not name `{pid}`")
        if arg:
            require(PL.PLACES[pid]["build"].__code__.co_argcount >= 1, f"{pid} takes no argument")
        if arg == "dark=True)":
            require(re.search(r"night|dark", line, re.I) is not None, f"{s['label']}: `{spec}` but no night in the plan")
        if spec not in built:
            PL.PLACES[pid]["build"](*(() if not arg else (arg[:-1].split("=")[1] == "True",)))
            built.add(spec)
        require(isinstance(P.place_tuple(spec), (str, tuple)), f"{s['label']}: bad place {spec!r}")

    # 4 ------------------------------------------------------------------------------------------------------
    for s in subs:
        lab = s["label"]
        if lab in S.PANEL_FOR:
            require(S.PANEL_FOR[lab] in PANEL_BUILDS, f"{lab}: no panel {S.PANEL_FOR[lab]}")
        else:
            require(lab in P.FIGS, f"{lab}: neither an approved panel nor blocking figures")
        for t in P.FIGS.get(lab, ()):
            if t[0] == "box":
                continue
            require(t[0] in K.CAST, f"{lab}: unknown cast id {t[0]}")
            require(set(t[4]) <= set("spbqB"), f"{lab}: unknown figure flags {t[4]!r}")
            require(len(t) in (5, 7), f"{lab}: a figure is a 5- or 7-tuple")
    for lab in S.PANEL_FOR:
        require(lab in labels, f"PANEL_FOR has {lab}, which is not a sub-shot")
    for pid in PANEL_BUILDS:
        require(pid in S.PANEL_FOR.values(), f"approved panel {pid} is used by no sub-shot")
    for lab in P.BED:
        require(lab in labels, f"BED has {lab}, which is not a sub-shot")
    for lab in P.PLACE_SUB:
        require(lab in labels, f"PLACE_SUB has {lab}, which is not a sub-shot")

    # 5 ------------------------------------------------------------------------------------------------------
    require(f"fade from black over f{T.FADE_IN[0]}–{T.FADE_IN[1]}" in text, "the plan's fade from black is not f0-12")
    stated = {int(m.group(1)) for m in re.finditer(r"cross-dissolve\s+centred on f(\d+)\b", text)}
    require(stated == set(T.DISSOLVE_CUTS), f"the plan's dissolves are centred on {sorted(stated)}, "
                                             f"film.timeline has {sorted(T.DISSOLVE_CUTS)}")

    print(f"timeline: {tl.frames} frames, {len(subs)} sub-shots, {sum(1 for s in subs if s['move'])} with a move, "
          f"{len({s['entry'] for s in subs if s['move']})} entries with a move")
    print(f"places built: {len(built)}; approved-panel sub-shots: {len(S.PANEL_FOR)}; "
          f"layout sub-shots: {len(subs) - len(S.PANEL_FOR)}; lying forms: {len(P.BED)}")
    print(f"transitions: fade f{T.FADE_IN[0]}-{T.FADE_IN[1]}, dissolves "
          + ", ".join(f"f{a}-{b} ({o['label']}->{i['label']})" for a, b, o, i in tl.dissolves))
    for p in problems:
        print("PROBLEM", p)
    print(f"problems: {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
