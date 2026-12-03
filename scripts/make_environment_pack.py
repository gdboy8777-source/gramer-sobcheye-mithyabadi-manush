#!/usr/bin/env python3
"""Render the Stage 5 environment pack into approvals/environment_designs/.

Each view is the place as the film will draw it (film/places.py) with approved cast figures placed for scale and
blocking, seen through the camera the shot would use. The pack is a proposal for the environment gate.

Usage: FILM_LIBRARY_DIR=/path/to/library python scripts/make_environment_pack.py
"""
import json
import sys
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from film import cast as K  # noqa: E402
from film import places as PL  # noqa: E402
import cairosvg  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import presentation as P  # noqa: E402
from make_character_pack import Page, W, H  # noqa: E402

OUT = ROOT / "approvals" / "environment_designs"
FOOT = ("Stage 5 environment pack · proposal for approval · flat SVG, library ink and palette, no texture or gradient · "
        "library pinned at f18932276c54f8bb309ad5c3da8f4ca8572ce236")
RESEARCH = {"usable": "researched (usable)", "partial": "researched (partial)", "assumption": "design assumption, not researched",
            "library": "library stage"}
DOT = {"assumption": P.RED, "partial": "#b9770e", "usable": P.GREY, "library": P.GREY}
WARN = []

# Seat tops in stage coordinates (the furniture is drawn by film/places.py; the figures are placed on it).
BENCH_TOP = 1012 - 139                 # bazaar benches, sized for a figure at scale 1.15
SCHOOL_CHAIR_TOP = 905 - 118 * 1.03    # library chair(1215, 905, 1.03)
VERANDA_CHAIR_TOP = 985 - 118 * 1.03   # library chair(1255, 985, 1.03)
STOOL_TOP = 1010 - 109 * 1.2           # library stool(1090, 1010, 1.2)
COT_TOP = 900 - 148                    # mattress top of the cot in the city room
SLAB_TOP = -100 + 0.9 * 770            # roadside slab seen through the school window


def render_view(place, cast=(), camera=(960, 540, 1), size=(600, 338)):
    """``place`` is a place id, or ``(id, *args)`` for a variant such as the night version of a room."""
    pid, args = (place, ()) if isinstance(place, str) else (place[0], place[1:])
    L = PL.PLACES[pid]["build"](*args)

    def group(items):
        out = []
        for c in items:
            kw = dict(poses=K.A.POSES[c.get("pose", "rest")], emotion=c.get("emotion", "neutral"), view=c.get("view", "front"),
                      look=c.get("look", 0), nod=c.get("nod", 0))
            fn = K.seated if c.get("seated") else K.actor
            out.append(fn(c["vid"], c["x"], c.get("ground", 1000), c.get("scale", 1.1), **kw))
        return "".join(out)

    back = [c for c in cast if c.get("layer", "mid") == "back"]
    mid = [c for c in cast if c.get("layer", "mid") == "mid"]
    front = [c for c in cast if c.get("layer", "mid") == "front"]
    frag = L.get("background", "") + group(back) + L.get("midground", "") + group(mid) + L.get("foreground", "") + group(front)
    cx, cy, z = camera
    cw, ch = 1920 / z, 1080 / z
    cx = max(cw / 2, min(1920 - cw / 2, cx))
    cy = max(ch / 2, min(1080 - ch / 2, cy))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">'
           f'<g transform="translate({960 - cx * z:.2f} {540 - cy * z:.2f}) scale({z})">{frag}</g></svg>')
    im = Image.open(BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert("RGB")
    return im.resize(size, Image.LANCZOS)


def c(vid, x, ground=1000, scale=1.1, pose="rest", emotion="neutral", view="front", layer="mid", seated=False, **kw):
    d = dict(vid=vid, x=x, ground=ground, scale=scale, pose=pose, emotion=emotion, view=view, layer=layer, seated=seated)
    d.update(kw)
    return d


def sit(vid, x, seat_top, scale, **kw):
    """A seated figure whose hip rests on ``seat_top``."""
    return c(vid, x, round(seat_top + K.SEAT_UNITS * scale, 1), scale, seated=True, **kw)


class Sheet(Page):
    def __init__(self, title, meta):
        self.im = Image.new("RGB", (W, H), P.CREAM)
        self.d = ImageDraw.Draw(self.im)
        P.chrome(self.d, title, meta, FOOT)

    def save(self, name):
        OUT.mkdir(parents=True, exist_ok=True)
        self.im.save(OUT / name, optimize=True)
        return name

    def view(self, x, y, im, cap, sub):
        self.d.rectangle((x - 2, y - 2, x + im.width + 2, y + im.height + 2), outline=P.INK, width=2)
        self.im.paste(im, (x, y))
        if self.width(cap, 15, True) + self.width(sub, 12, latin=True) + 16 > im.width:
            WARN.append(f"caption overlap: {cap} | {sub}")
        self.text(x, y + im.height + 5, cap, 15, True)
        self.text(x + im.width, y + im.height + 6, sub, 12, col=P.GREY, latin=True, anchor="ra")

    def place_notes(self, x, y, w, pids, extra=(), title="Design notes"):
        lines = []
        for pid in pids:
            m = PL.PLACES[pid]
            lines.append(f"{m['bn']} — {m['en']} · base: {m['base']} · {RESEARCH[m['research']]} · "
                         f"shots {', '.join(str(s) for s in m['shots'])}.")
            lines += m["notes"]
        lines += list(extra)
        return self.notes(x, y, w, lines, title, size=15, lead=22)


JANAZA = [c("neighbour", 760, 830, .8, emotion="sad"), c("imam", 1000, 838, .8, emotion="sad"),
          c("elder_a", 1240, 830, .8, emotion="sad", view="threequarter"), c("elder_b", 1480, 842, .8, emotion="sad"),
          c("neighbour_c", 1720, 852, .8, emotion="sad", view="threequarter"),
          c("neighbour_b", 880, 915, .9, "cross", "sad"), c("jalil", 1120, 925, .9, emotion="sad"),
          c("relative_a", 1360, 918, .9, emotion="sad", view="threequarter"),
          c("relative_b", 620, 1000, 1.0, "cross", "sad"), c("relative_c", 1600, 1010, 1.0, emotion="sad"),
          c("rashed", 300, 1040, 1.1, emotion="held_tears", view="threequarter")]

VIEWS = {
    "cemetery": [
        dict(place="cemetery", cap="Wide — এগারো জন, আলাদা অবস্থান", sub="shots 01, 61 · camera 960,540,1.0",
             camera=(960, 540, 1), cast=JANAZA),
        dict(place="cemetery", cap="মানুষ গোনা — Rashed's count", sub="shot 02 · camera 1130,690,1.5", camera=(1130, 690, 1.5),
             cast=JANAZA[:-1]),
        dict(place="cemetery", cap="কবরের পাশে — over Rashed's shoulder", sub="shot 05 · camera 565,760,1.7",
             camera=(565, 760, 1.7), cast=JANAZA[:-1] + [c("rashed", 250, 1160, 1.6, emotion="sad", view="back")]),
        dict(place="cemetery", cap="মাটির ঢেলা — close insert", sub="shot 05 transition · camera 1400,930,2.6",
             camera=(1400, 930, 2.6)),
    ],
    "bazaar": [
        dict(place="bazaar", cap="Wide — পুরো বাজার", sub="shots 06, 54 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("jalil", 1560, 832, .85, emotion="smile", layer="back"), sit("kuddus", 1420, BENCH_TOP, 1.15, pose="open", emotion="proud"),
                   c("neighbour", 1150, 1000, 1.1, "point", "smile"), c("neighbour_b", 1010, 1020, 1.12, emotion="smile")]),
        dict(place="bazaar", cap="চায়ের দোকান — stall right, lane left", sub="shots 07-12, 35 · camera 1209,640,1.35",
             camera=(1209, 640, 1.35),
             cast=[c("jalil", 1560, 832, .85, emotion="smile", layer="back"), sit("kuddus", 1420, BENCH_TOP, 1.15, pose="point", emotion="smile"),
                   c("neighbour", 760, 1000, 1.1, emotion="smile"), c("neighbour_b", 610, 1010, 1.1, "cross", "smile")]),
        dict(place="bazaar", cap="কাউন্টার — Jalil and Kuddus", sub="shots 09-12 · camera 1415,620,1.9", camera=(1415, 620, 1.9),
             cast=[c("jalil", 1600, 832, .85, "open", "curious", layer="back"), c("kuddus", 1300, 985, 1.2, "point", "proud")]),
        dict(place="bazaar", cap="হাসির মাঝখানে একা — Kuddus alone", sub="shot 14 · camera 1209,640,1.35", camera=(1209, 640, 1.35),
             cast=[c("jalil", 1560, 832, .85, emotion="neutral", layer="back"), sit("kuddus", 1340, BENCH_TOP, 1.15, emotion="sad"),
                   c("neighbour", 700, 1000, 1.1, "open", "smile"), c("neighbour_b", 540, 1010, 1.1, emotion="smile")]),
        dict(place="bazaar", cap="স্বীকারোক্তি — Kuddus's place is empty", sub="shots 63-65 · camera 1209,640,1.35",
             camera=(1209, 640, 1.35),
             cast=[c("jalil", 1560, 832, .85, emotion="sad", layer="back"), c("rashed", 1380, 1030, 1.15, emotion="guilty"),
                   sit("head_sir_old", 1740, BENCH_TOP, 1.15, emotion="sad"), c("neighbour", 700, 1000, 1.1, emotion="sad")]),
        dict(place="bazaar", cap="কাপড়ের দোকান — the panjabi", sub="shot 13 · camera 640,600,1.5", camera=(640, 600, 1.5),
             cast=[c("kuddus_past", 420, 1000, 1.15, "point", "smile"), c("neighbour_b", 800, 990, 1.1, "open", "smile")]),
    ],
    "tailor": [
        dict(place="tailor", cap="দর্জির টেবিল foreground-এ", sub="shot 55 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("tailor", 960, 1000, 1.1, emotion="neutral", layer="back"), c("kuddus_past", 470, 1045, 1.2, "heart", "smile")]),
        dict(place="tailor", cap="সেলাই মেশিন পেছনে", sub="shot 56 · camera 960,640,1.5", camera=(960, 640, 1.5),
             cast=[c("tailor", 1010, 1000, 1.1, "open", "neutral", layer="back"), c("kuddus_past", 600, 1045, 1.2, emotion="sad")]),
    ],
    "rahima": [
        dict(place="rahima_yard", cap="উঠান — E03", sub="shot 15 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("rahima", 700, 985, 1.1, emotion="affection"), c("rashed_teen", 990, 990, 1.12, emotion="neutral")]),
        dict(place="rahima_room", cap="ঘর — E05, toy cart removed", sub="shots 16, 17, 19 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("rahima", 760, 975, 1.1, "heart", "smile"), c("rashed_teen", 1090, 985, 1.12, emotion="affection")]),
        dict(place=("rahima_room", True), cap="রাতের ঘর — night palette", sub="shot 21 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("rahima", 700, 975, 1.1, emotion="tired"), c("rashed_teen", 1090, 985, 1.12, emotion="worried")]),
        dict(place="rahima_room", cap="বিছানার পাশে", sub="shot 22 · camera 565,700,1.7", camera=(565, 700, 1.7),
             cast=[c("rahima", 700, 975, 1.1, emotion="sad"), c("rashed_teen", 960, 985, 1.12, "heart", "held_tears")]),
    ],
    "school": [
        dict(place="school_office", cap="অফিস — table, drawer, blackboard, benches", sub="shots 20, 27-34, 52 · camera 960,540,1.0",
             camera=(960, 540, 1),
             cast=[sit("head_sir", 1215, SCHOOL_CHAIR_TOP, 1.0, emotion="neutral", layer="back"),
                   c("rashed_teen", 960, 1000, 1.12, emotion="worried")]),
        dict(place="school_office", cap="কুদ্দুসের প্রবেশ — the door in the middle", sub="shot 30 · camera 960,600,1.6", camera=(960, 600, 1.6),
             cast=[sit("head_sir", 1215, SCHOOL_CHAIR_TOP, 1.0, pose="think", emotion="suspicious", layer="back"),
                   c("kuddus_past", 965, 935, 1.05, emotion="worried")]),
        dict(place="school_exterior", cap="স্কুলের বাইরে", sub="shot 23 end · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("rashed_teen", 700, 1000, 1.0, emotion="worried"), c("teacher_f", 1250, 728, .72, emotion="neutral")]),
        dict(place="school_window", cap="জানালা দিয়ে পেছনের গলি", sub="shot 24 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("rashed_teen", 1160, 838, .95, emotion="worried", view="back"),
                   sit("kuddus_past", 536, SLAB_TOP, .45, emotion="sad")]),
    ],
    "hospital": [
        dict(place="hospital", cap="হাসপাতাল — E09 with bed, curtain, counter", sub="shot 25 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("rashed_teen", 1060, 1010, 1.15, emotion="worried"), c("nurse", 1560, 945, 1.0, emotion="neutral", layer="back")]),
        dict(place="hospital", cap="বিছানার পাশে", sub="shot 26 · camera 760,700,1.6", camera=(760, 700, 1.6),
             cast=[sit("rashed_teen", 1090, STOOL_TOP, 1.1, emotion="sad")]),
        dict(place="doctor_desk", cap="ডাক্তারের টেবিল — top-down insert surface", sub="shot 18 · camera 960,540,1.0", camera=(960, 540, 1)),
    ],
    "kuddus": [
        dict(place="kuddus_veranda", cap="বারান্দা — E04 without portrait and cup", sub="shots 36-43, 49, 50, 57 · camera 960,540,1.0",
             camera=(960, 540, 1),
             cast=[sit("kuddus_past", 1255, VERANDA_CHAIR_TOP, 1.0, emotion="neutral"), c("babu", 760, 1000, 1.12, emotion="worried")]),
        dict(place="kuddus_veranda", cap="খাট, বালিশ ও খোলা দরজা", sub="shots 46, 47 · camera 900,600,1.2", camera=(900, 600, 1.2),
             cast=[c("kuddus_past", 1420, 1000, 1.05, emotion="sad")]),
        dict(place="kuddus_yard", cap="উঠান", sub="shots 36, 39, 53, 59, 66, 69 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("kuddus", 820, 1000, 1.0, emotion="neutral"), c("rashed", 1100, 1000, 1.0, "open", "worried")]),
        dict(place="kuddus_doorway", cap="দরজা দিয়ে বাইরে — Babu leaves", sub="shot 44 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("babu", 960, 852, 1.2, emotion="hurt", view="back"),
                   c("kuddus_past", 380, 1050, 1.4, emotion="sad", view="threequarter")]),
        dict(place="kuddus_veranda", cap="দরজা ও পুরোনো হুক", sub="shot 70 · camera 1355,560,1.7", camera=(1355, 560, 1.7)),
        dict(place="kuddus_veranda", cap="খালি ঘর — the table", sub="shot 60 · camera 950,760,1.9", camera=(950, 760, 1.9)),
    ],
    "road": [
        dict(place="lane", cap="গলি — Rashed leaves for the city", sub="shot 51 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("rashed", 960, 1000, 1.15, emotion="determined", view="threequarter")]),
        dict(place="lane_night", cap="রাতের গলি — E15 night", sub="shot 23 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("rashed_teen", 900, 1000, 1.15, emotion="worried")]),
        dict(place="relative_yard", cap="আত্মীয়ের উঠান", sub="shot 45 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("kuddus_past", 800, 1000, 1.0, "open", "worried"), c("neighbour_c", 980, 720, .36, emotion="sad")]),
        dict(place="bus_stand", cap="বাসস্ট্যান্ড", sub="shots 45, 48 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("kuddus", 300, 1050, 1.35, emotion="worried", view="back"), c("babu_adult", 1500, 800, .42, view="back"),
                   c("neighbour", 1380, 792, .42, emotion="neutral"), c("relative_b", 1620, 812, .42, emotion="neutral"),
                   c("neighbour_b", 1730, 790, .42, emotion="neutral")]),
        dict(place="workshop", cap="ওয়ার্কশপ", sub="shot 51 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[c("rashed", 700, 1000, 1.15, "think", "neutral")]),
        dict(place="city_room", cap="শহরের ঘর — রাত", sub="shot 51 · camera 960,540,1.0", camera=(960, 540, 1),
             cast=[sit("rashed", 900, COT_TOP, 1.1, emotion="tired")]),
    ],
}

SHEETS = [
    dict(file="01_cemetery.png", title="কবরস্থান — Village cemetery", views=VIEWS["cemetery"], places=["cemetery"],
         extra=["Shots 1 and 61 use the same eleven figures in the same positions."]),
    dict(file="02_bazaar_tea_stall.png", title="বাজার ও চায়ের দোকান — Bazaar and tea stall", views=VIEWS["bazaar"], places=["bazaar"],
         extra=["The cloth seller in shots 13 and 45 is the approved crowd figure neighbour_b; no new character is added."]),
    dict(file="03_tailor.png", title="দর্জির দোকান — Tailor's workspace", views=VIEWS["tailor"], places=["tailor"]),
    dict(file="04_rahima_home.png", title="রহিমার বাড়ি — Rahima's home", views=VIEWS["rahima"], places=["rahima_yard", "rahima_room"],
         extra=["Floor sitting (shots 15-16) and lying in bed (shots 21, 22) are not shown here; they are settled at the key-scene gate."]),
    dict(file="05_school.png", title="স্কুল — School", views=VIEWS["school"], places=["school_office", "school_exterior", "school_window"],
         extra=["The exterior and the office are designed as one place: the office door is the middle door of the building."]),
    dict(file="06_hospital.png", title="হাসপাতাল — Hospital", views=VIEWS["hospital"], places=["hospital", "doctor_desk"]),
    dict(file="07_kuddus_home.png", title="কুদ্দুসের বাড়ি — Kuddus's home", views=VIEWS["kuddus"],
         places=["kuddus_veranda", "kuddus_yard", "kuddus_doorway"],
         extra=["The water glass, the blue shirt, the notebook and the medicine bottle are props added at the key-scene stage.",
                "Shot 70 has no figure: the blue shirt that hangs on the hook beside the door is that prop."]),
    dict(file="08_lane_bus_workshop.png", title="গলি, বাসস্ট্যান্ড, ওয়ার্কশপ — Lane, bus stand, workshop", views=VIEWS["road"],
         places=["lane", "lane_night", "relative_yard", "bus_stand", "workshop", "city_room"]),
]


def sheet(spec):
    pg = Sheet(spec["title"], "Stage 5 · environment gate · proposal")
    views = spec["views"]
    n = len(views)
    if n <= 3:
        vw, vh, cols, x0, y0, gap = 600, 338, n, 40, 96, 20
        nx, ny, nw = 40, y0 + vh + 76, W - 80
    elif n == 4:
        vw, vh, cols, x0, y0, gap = 640, 360, 2, 40, 96, 20
        nx, ny, nw = 40 + 2 * vw + gap + 24, 96, W - 40 - (40 + 2 * vw + gap + 24)
    else:
        vw, vh, cols, x0, y0, gap = 600, 338, 3, 40, 96, 20
        nx, ny, nw = 40, y0 + 2 * (vh + 44) + 22, W - 80
    for i, v in enumerate(views):
        x = x0 + (i % cols) * (vw + gap)
        y = y0 + (i // cols) * (vh + 44)
        pg.view(x, y, render_view(v["place"], v.get("cast", ()), v["camera"], (vw, vh)), v["cap"], v["sub"])
    pg.place_notes(nx, ny, nw, spec["places"], spec.get("extra", ()))
    return pg.save(spec["file"])


def overview():
    pg = Sheet("স্থান পরিচিতি — Places overview", f"Stage 5 · environment gate · proposal · {len(PL.PLACES)} places")
    ids = list(PL.PLACES)
    cols, tw, th, gx, gy = 5, 350, 197, 18, 32
    x0, y0 = (W - (cols * tw + (cols - 1) * gx)) // 2, 84
    for i, pid in enumerate(ids):
        m = PL.PLACES[pid]
        x = x0 + (i % cols) * (tw + gx)
        y = y0 + (i // cols) * (th + gy)
        pg.d.rectangle((x - 2, y - 2, x + tw + 2, y + th + 2), outline=P.INK, width=2)
        pg.im.paste(render_view(pid, (), (960, 540, 1), (tw, th)), (x, y))
        pg.text(x, y + th + 4, m["bn"], 14, True)
        col = DOT[m["research"]]
        pg.d.ellipse((x + tw - 12, y + th + 8, x + tw - 2, y + th + 18), fill=col)
        pg.text(x + tw - 18, y + th + 5, pid, 11, col=col, latin=True, anchor="ra")
        if pg.width(m["bn"], 14, True) + pg.width(pid, 11, latin=True) + 24 > tw:
            WARN.append(f"overview label overlap: {pid}")
    pg.text(40, 1004, "Red dot = design assumption, not researched.  Amber = researched only partly.  Grey = a library stage, "
                      "used unchanged or neutralised, or researched and usable.", 15, col=P.GREY)
    return pg.save("00_places_overview.png")


def readme():
    rows = []
    for pid, m in PL.PLACES.items():
        rows.append(f"| `{pid}` | {m['bn']} | {m['en']} | {m['base']} | {RESEARCH[m['research']]} | "
                    f"{', '.join(str(s) for s in m['shots'])} |")
    shots = {}
    for pid, m in PL.PLACES.items():
        for s in m["shots"]:
            shots.setdefault(s, []).append(pid)
    missing = [s for s in range(1, 71) if s not in shots]
    md = f"""# Environment design pack — Stage 5 gate

Generated by `scripts/make_environment_pack.py` from `film/places.py`, `film/cast.py` and the pinned library runtime
(`f18932276c54f8bb309ad5c3da8f4ca8572ce236`). **Proposal for approval — not approved.**

## Sheets

| File | What it shows |
|---|---|
| `00_places_overview.png` | every place at full frame, with its research status |
| `01_cemetery.png` | the cemetery: wide with the eleven, the count, over Rashed's shoulder, the soil insert |
| `02_bazaar_tea_stall.png` | the bazaar: wide, the tea-stall framing, the counter, Kuddus alone, the confession, the cloth shop |
| `03_tailor.png` | the tailor's workspace with the cutting table in the foreground |
| `04_rahima_home.png` | Rahima's yard (E03) and room (E05, day and night) |
| `05_school.png` | the school office, the door framing, the exterior and the window on the back lane |
| `06_hospital.png` | the hospital corridor with bed, curtain and counter, and the doctor's desk insert |
| `07_kuddus_home.png` | Kuddus's veranda, yard and doorway, the door with the hook, the empty table |
| `08_lane_bus_workshop.png` | the lane by day and night, a relative's yard, the bus stand, the workshop, the city room |

## Places

| id | নাম | Place | Base | Research | Shots |
|---|---|---|---|---|---|
{chr(10).join(rows)}

Every shot from 1 to 70 has a place in this table{'' if not missing else ' except ' + ', '.join(map(str, missing))}.
A shot may use more than one view (for example shot 45 uses the bazaar, a relative's yard and the bus stand).

## Decisions this pack asks for

1. **Cemetery** — earthen mounds, bamboo fence, no masonry or dome. The look is a design assumption. Approve?
2. **Tea stall** — bamboo posts, tin awning, low counter, kettle on a clay stove, two benches, signboard
   "জলিল টি স্টল". Approve the stall and the sign wording?
3. **Cloth shop** — the left shopfront of the bazaar is re-lettered "কাপড়ের দোকান" for shot 13. Approve?
4. **School** — new office (table with iron drawer, blackboard, benches, open door in the middle), exterior with the
   placeholder name "আদর্শ উচ্চ বিদ্যালয়", and the window on the back lane. Approve, or change the name?
5. **Hospital** — the bed, curtain and counter are added to the library corridor. Approve, or a separate ward view?
6. **Kuddus's house** — the veranda without the old film's portrait and cup, with a cot, a hook and a wooden box; a new
   yard that differs from Rahima's E03. Approve?
7. **Bus stand, workshop, city room, relative's yard** — small new sets, all design assumptions. Approve?
8. **Night scenes** — the library's night map does not cover the lane or the new sets, so `film/places.py` adds one
   fixed darkening for every colour the library did not map. Approve this night and dusk palette?
9. **Seated figures** — `film/cast.py` gains a front-seated pose (feet under the hips, body lowered 34 units) for
   benches, chairs, stools and the cot edge. The library's own seated variant reads as sitting sideways. Approve?

## What is not solved here

- Floor sitting and lying in bed are not runtime poses; the bed scenes need a propped-up pose or a hand-only framing.
- The doctor's hands, the prescription, the blue shirt, the notebook, the water glass, the money and the other props
  are designed at the key-scene gate.
- Camera moves (pan, push, hold) are planned per shot in `production/camera_plan.md`, which is not written yet.

## Rules kept

- The baseline library is not edited. New sets are drawn with the library's primitives, ink colour and flat palette.
- No texture, gradient, photograph or third-party image; no Arabic architectural ornament in the cemetery.
- Research status is stated for every place; nothing is presented as researched when it is not.
"""
    (OUT / "README.md").write_text(md, encoding="utf-8")
    data = {pid: dict(bn=m["bn"], en=m["en"], base=m["base"], research=m["research"], shots=m["shots"], notes=m["notes"])
            for pid, m in PL.PLACES.items()}
    (OUT / "places.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return missing


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()
    made = [overview()] + [sheet(s) for s in SHEETS]
    missing = readme()
    print("environment pack:", len(made), "sheets ->", OUT, "| shots without a place:", missing)
    for w in WARN:
        print("  WARNING", w)
    for f in sorted(OUT.iterdir()):
        print(f"  {f.name:28s} {f.stat().st_size:>8d} B")


if __name__ == "__main__":
    main()
