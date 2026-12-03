#!/usr/bin/env python3
"""Render the Stage 6 key-scene board into approvals/key_scenes/.

Every panel is a real frame: an approved place (film/places.py), approved cast figures posed by the pinned library
runtime (film/cast.py) and this film's props (film/props.py), seen through the camera the shot would use. Nothing is
sketched or generated. The board is a proposal for the key-scene gate; it is not approved until the owner says so.

Usage: FILM_LIBRARY_DIR=/path/to/library python scripts/make_keyscene_board.py [panel id ...]
"""
import json
import sys
from copy import deepcopy
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from film import cast as K  # noqa: E402
from film import places as PL  # noqa: E402
from film import props as PR  # noqa: E402
import cairosvg  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import presentation as P  # noqa: E402
from make_character_pack import Page, W, H  # noqa: E402

OUT = ROOT / "approvals" / "key_scenes"
PW, PH = 880, 495
FOOT = ("Stage 6 key-scene board · proposal for approval · approved places and cast, flat SVG, library ink, no texture or gradient · "
        "library pinned at f18932276c54f8bb309ad5c3da8f4ca8572ce236")
ORDER = ("bg", "back", "mid", "mid2", "fg", "front", "over")
WARN = []

BENCH_TOP = 1012 - 139                 # bazaar benches
SCHOOL_CHAIR_TOP = 905 - 118 * 1.03    # office chair
VERANDA_CHAIR_TOP = 985 - 118 * 1.03   # veranda chair
STOOL_TOP = 1010 - 109 * 1.2           # hospital stool
SLAB_TOP = -100 + 0.9 * 770            # roadside slab seen through the school window
YARD_CHAIR_TOP = 720 - 116 * .27 * 1.4  # the chair on the veranda of the yard house (drawn 1.4x)
BOX_STOOL_K = 1.385                    # low stool: seat top 151 px above the floor, for a seated figure at scale 1.25
KUDDUS_SKIN, KUDDUS_HAIR = K.CAST["kuddus"]["skin"], K.CAST["kuddus"]["hair"]


class Item:
    def __init__(self, layer, svg):
        self.layer, self.svg = layer, svg


def prop(svg, layer="mid2"):
    return [Item(layer, svg)]


def fig(vid, x, ground=1000, scale=1.1, pose="rest", emotion="neutral", view="front", layer="mid2", nod=0, lean=0,
        seat=None, hold=None, reach=None, kinds=("hold", "hold"), angs=(0, 0), bend=((26, 18), (26, 18)),
        arms=None, ident=""):
    """A cast figure. ``seat`` is the seat-top height (a seated figure); ``reach`` maps an arm (0 = screen-left,
    1 = screen-right) to a world point for the hand; ``hold`` is drawn between the body and the hands."""
    assert K.closed_mouth(emotion), emotion
    seated = seat is not None
    if seated:
        ground = round(seat + K.SEAT_UNITS * scale, 1)
    if reach:
        inv = K.inv_hand_seated if seated else K.inv_hand
        poses = []
        for j in (0, 1):
            a = (166 if j == 0 else 276, 280)
            if j in reach:
                w = inv(vid, reach[j][0], reach[j][1], x, ground, scale, lean)
                k = ((a[0] + w[0]) / 2 + (-1 if j == 0 else 1) * bend[j][0], (a[1] + w[1]) / 2 + bend[j][1])
                poses.append((k, w, kinds[j], angs[j]))
            else:
                poses.append(deepcopy(K.A.REST[j]))
    else:
        poses = deepcopy(K.A.POSES[pose]) if isinstance(pose, str) else pose
    body, arm = K.actor_parts(vid, x, ground, scale, poses=poses, emotion=emotion, view=view, nod=nod, lean=lean,
                              seated=seated, ident=ident)
    out = [Item(layer, body)]
    if hold:
        out.append(Item(layer, hold))
    out.append(Item(arms or layer, arm))
    return out


def clamp_cam(camera):
    cx, cy, z = camera
    cw, ch = 1920 / z, 1080 / z
    return max(cw / 2, min(1920 - cw / 2, cx)), max(ch / 2, min(1080 - ch / 2, cy)), z


def inset(camera, end, label="end frame"):
    """A thin dashed rectangle with corner marks where the frame ends after a camera move."""
    cx, cy, z = clamp_cam(end)
    x0, y0, w, h = cx - 960 / z, cy - 540 / z, 1920 / z, 1080 / z
    vx, vy, vz = clamp_cam(camera)
    vx0, vy0, vw, vh = vx - 960 / vz, vy - 540 / vz, 1920 / vz, 1080 / vz
    x1, y1 = min(x0 + w, vx0 + vw), min(y0 + h, vy0 + vh)
    x0, y0 = max(x0, vx0), max(y0, vy0)
    a, sw = 80 / vz, 6 / vz
    s = (f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="none" stroke="#8e3b2f" '
         f'stroke-width="{3.5 / vz:.1f}" stroke-dasharray="{16 / vz:.1f} {11 / vz:.1f}" opacity="0.6"/>')
    for (px, py, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        s += PR.l(px, py, px + sx * a, py, "#8e3b2f", sw) + PR.l(px, py, px, py + sy * a, "#8e3b2f", sw)
    return s + PR.text(label, x0 + 4 / vz, y0 - 12 / vz, 30 / vz, "#8e3b2f")


def render_frame(place, items=(), camera=(960, 540, 1.0), size=(PW, PH), inside=None, window=False):
    """``place`` is a place id or ``(id, *args)``. ``inside`` is drawn inside the window view of ``school_window``."""
    pid, args = (place, ()) if isinstance(place, str) else (place[0], place[1:])
    L = PL.PLACES[pid]["build"](*args)
    bg = L.get("background", "")
    if window:
        # after the closing tag of the scaled view, before the closing tag of the clip group: stage coordinates, clipped
        j = bg.rindex("</g></g>", 0, bg.index('fill="none" stroke="#7a5636"')) + 4
        bg = bg[:j] + (inside or "") + bg[j:]
    parts = dict(bg=bg, back="", mid=L.get("midground", ""), mid2="", fg=L.get("foreground", ""), front="", over="")
    for it in items:
        parts[it.layer] += it.svg
    cx, cy, z = clamp_cam(camera)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">'
           f'<g transform="translate({960 - cx * z:.2f} {540 - cy * z:.2f}) scale({z})">' + "".join(parts[k] for k in ORDER) + "</g></svg>")
    return Image.open(BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert("RGB").resize(size, Image.LANCZOS)


# ---------------------------------------------------------------- the eleven at the janaza
JANAZA = [dict(vid="neighbour", x=760, ground=830, scale=.8, emotion="sad"), dict(vid="imam", x=1000, ground=838, scale=.8, emotion="sad"),
          dict(vid="elder_a", x=1240, ground=830, scale=.8, emotion="sad", view="threequarter"),
          dict(vid="elder_b", x=1480, ground=842, scale=.8, emotion="sad", view="threequarter"),
          dict(vid="neighbour_c", x=1720, ground=852, scale=.8, emotion="sad", view="threequarter"),
          dict(vid="neighbour_b", x=880, ground=915, scale=.9, pose="cross", emotion="sad"), dict(vid="jalil", x=1120, ground=925, scale=.9, emotion="sad"),
          dict(vid="relative_a", x=1360, ground=918, scale=.9, emotion="sad", view="threequarter"),
          dict(vid="relative_b", x=620, ground=1000, scale=1.0, pose="cross", emotion="sad"),
          dict(vid="relative_c", x=1600, ground=1010, scale=1.0, emotion="sad"),
          dict(vid="rashed", x=300, ground=1040, scale=1.1, emotion="held_tears", view="threequarter")]


def janaza(skip=()):
    return sum((fig(**d) for d in JANAZA if d["vid"] not in skip), [])


# ---------------------------------------------------------------- panels
def p01():
    title = PR.text("গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ", 960, 214, 86, "#332f30", True)
    return dict(place="cemetery", camera=(960, 540, 1.0), items=janaza() + prop(title, "over"))


def p05():
    cam, end = (700, 720, 1.5), (930, 834, 2.2)
    return dict(place="cemetery", camera=cam, items=janaza(skip=("rashed",)) + fig("rashed", 250, 1160, 1.6, emotion="sad", view="back")
                + prop(inset(cam, end), "over"))


def p13a():
    return dict(place=("bazaar", True), camera=(1209, 640, 1.35),
                items=fig("jalil", 1560, 832, .85, emotion="smile", layer="back")
                + fig("kuddus_past", 1420, seat=BENCH_TOP, scale=1.15, pose="open", emotion="proud", view="threequarter")
                + fig("neighbour", 1000, 1000, 1.1, pose="cross", emotion="bored", view="threequarter")
                + fig("neighbour_b", 760, 1010, 1.1, emotion="disbelief", view="threequarter"))


def p13b():
    return dict(place=("bazaar", True), camera=(640, 600, 1.5),
                items=fig("kuddus_past", 400, 1000, 1.2, emotion="smile", nod=6, hold=PR.panjabi_folded(400, 762, 180, 170),
                          reach={0: (318, 770), 1: (482, 770)})
                + prop(PR.hanger(575, 468), "back")
                + fig("neighbour_b", 740, 990, 1.1, pose="open", emotion="smile", view="threequarter"))


def p20():
    return dict(place="school_office", camera=(1060, 590, 1.3),
                items=fig("head_sir", 1690, 985, 1.0, emotion="neutral", nod=8, layer="back", hold=PR.file(1650, 772, 70, 92),
                          reach={0: (1640, 758)})
                + fig("rashed_teen", 1215, seat=SCHOOL_CHAIR_TOP, scale=1.0, emotion="smile", nod=8, layer="back", arms="mid2",
                      reach={0: (1180, 772), 1: (1262, 770)})
                + prop(PR.notebook_flat(1225, 778, 130) + PR.pen(1256, 774, 24, 46) + PR.open_drawer(1396, 800, 138, 50)
                       + PR.notes(1465, 813, .42) + PR.key(1212, 306, .7, 90)))


def p24a():
    return dict(place=("school_office", True), camera=(1300, 700, 1.9),
                items=fig("rashed_teen", 1300, 985, 1.05, emotion="worried", nod=8, lean=4, layer="back", arms="mid2",
                          reach={0: (1238, 742), 1: (1440, 808)}, kinds=("hold", "hold"))
                + prop(PR.open_drawer(1396, 800, 138, 50) + PR.key(1465, 847, .5, 25) + PR.notes(1238, 742, .6, -8)))


def p24b():
    return dict(place="school_window", camera=(960, 500, 1.25), window=True,
                inside="".join(i.svg for i in fig("kuddus_past", 536, seat=SLAB_TOP, scale=.45, emotion="sad", view="threequarter")
                               + fig("rashed_teen", 1225, 838, .95, emotion="worried", view="back")))


def p25a():
    return dict(place="hospital", camera=(900, 700, 1.5),
                items=prop(PR.bed_form(633, 830, 430, veil="#657653", skin=K.CAST["rahima"]["skin"], awake=True)
                           + PR.sheet_drape(556, 830, 434, 100))
                + fig("rashed_teen", 1150, 1010, 1.1, emotion="worried", view="threequarter",
                      reach={1: (1322, 652)}, kinds=("rest", "open"))
                + prop(PR.prescription(1372, 618, .8, -10) + PR.doctor_arm(1408, 612, 1.0)))


def p25b():
    return dict(place="hospital", camera=(1320, 640, 1.6),
                items=fig("nurse", 1770, 960, .95, emotion="neutral", layer="back")
                + fig("rashed_teen", 1180, 1000, 1.1, emotion="worried", view="threequarter",
                      hold=PR.prescription(1262, 742, .75, 8), reach={1: (1262, 770)})
                + fig("kuddus_past", 1520, 1000, 1.1, emotion="neutral", hold=PR.medicine_box(1440, 824, .8), reach={0: (1440, 800)}))


def _bedside():
    return (prop(PR.side_table(300, 1010, 120, 180) + PR.water_glass(300, 830, .9))
            + prop(PR.bed_form(633, 830, 430, veil="#657653", skin=K.CAST["rahima"]["skin"]) + PR.sheet_drape(556, 830, 434, 100))
            + prop(PR.cloth_bag(478, 852, .8)))


def p26a():
    return dict(place="hospital", camera=(700, 680, 1.6),
                items=_bedside()
                + fig("nurse", 600, 1000, .95, emotion="neutral", nod=10, layer="back", arms="mid2", reach={0: (566, 800), 1: (634, 800)})
                + fig("rashed_teen", 1090, seat=STOOL_TOP, scale=1.1, emotion="held_tears", nod=8))


def p26b():
    return dict(place="hospital", camera=(820, 770, 1.9),
                items=_bedside()
                + fig("rashed_teen", 1090, seat=STOOL_TOP, scale=1.1, emotion="held_tears", nod=12,
                      hold=PR.school_shirt(1090, 822, 1.5), reach={0: (1018, 852), 1: (1162, 852)}))


def p29():
    return dict(place="school_office", camera=(960, 540, 1.0),
                items=fig("neighbour_b", 540, 950, .92, emotion="suspicious", view="threequarter")
                + fig("rashed_teen", 900, 1000, 1.1, emotion="hurt", nod=12)
                + fig("neighbour", 1220, 950, .92, emotion="curious", lean=7, reach={1: (1266, 628)}, kinds=("rest", "open"),
                      bend=((26, 18), (52, 34)))
                + fig("teacher_f", 1420, 945, .92, emotion="awkward", lean=-4)
                + fig("neighbour_c", 160, 1420, 1.6, emotion="neutral", view="back", layer="front")
                + fig("teacher_f", 1760, 1420, 1.6, emotion="neutral", view="back", layer="front", ident="2"))


def p31():
    return dict(place="school_office", camera=(965, 560, 3.2),
                items=fig("kuddus_past", 965, 935, 1.05, emotion="neutral", view="threequarter"))


def p36a():
    cam, end = (960, 540, 1.0), (1280, 640, 1.5)
    return dict(place=("kuddus_doorway", True), camera=cam, items=prop(inset(cam, end, "end of pan"), "over"))


def p36b():
    return dict(place="kuddus_yard", camera=(1040, 640, 2.5),
                items=fig("kuddus_past", 840, seat=YARD_CHAIR_TOP, scale=.38, pose="open", emotion="neutral", view="threequarter")
                + fig("rashed_teen", 1288, 728, .38, pose="heart", emotion="neutral"))


def p37():
    return dict(place="kuddus_yard", camera=(990, 610, 3.4),
                items=fig("kuddus_past", 840, seat=YARD_CHAIR_TOP, scale=.38, emotion="neutral", view="threequarter")
                + fig("rashed_teen", 1130, 760, .40, emotion="guilty"))


def p48():
    raised = [((153, 355), (166, 437), "rest", 0), ((315, 362), (338, 318), "open", 22)]
    return dict(place="bus_stand", camera=(960, 540, 1.0),
                items=fig("kuddus", 300, 1050, 1.35, pose=raised, emotion="worried", view="back")
                + fig("babu_adult", 1500, 800, .42, view="back") + fig("neighbour", 1380, 792, .42, emotion="neutral")
                + fig("relative_b", 1620, 812, .42, emotion="neutral") + fig("neighbour_b", 1730, 790, .42, emotion="neutral"))


def p49():
    return dict(place="kuddus_veranda", camera=(1040, 640, 1.5),
                items=fig("kuddus", 1255, seat=VERANDA_CHAIR_TOP, scale=1.0, pose="open", emotion="neutral")
                + fig("rashed", 820, 1000, 1.1, emotion="sad", view="threequarter"))


def p56():
    return dict(place="tailor", camera=(800, 700, 1.5),
                items=fig("tailor", 1010, 1000, 1.1, emotion="neutral", layer="back")
                + fig("kuddus", 640, 1045, 1.2, emotion="affection", nod=8, hold=PR.blue_shirt(640, 740, .9),
                      reach={0: (590, 770), 1: (690, 770)}))


def p58():
    cam, end = (700, 640, 1.4), (1080, 600, 1.7)
    return dict(place="kuddus_veranda", camera=cam,
                items=prop(PR.bed_form(430, 704, 430, col="#8d4a61", veil=None, skin=KUDDUS_SKIN, hair=KUDDUS_HAIR))
                + prop(PR.side_table(790, 1000, 130, 170) + PR.water_glass(760, 830, .9) + PR.blue_shirt(815, 830, .55, True))
                + fig("rashed", 960, 1000, 1.1, emotion="worried", nod=6, lean=-6)
                + prop(inset(cam, end, "reframe to the door"), "over"))


def p59():
    return dict(place="kuddus_yard", camera=(1290, 610, 3.0),
                items=fig("neighbour", 1180, 772, .42, emotion="curious", view="threequarter", reach={1: (1238, 650)}, kinds=("rest", "hold")))


def p63():
    cam, end = (1300, 660, 1.6), (1467, 640, 2.1)
    return dict(place=("bazaar", True), camera=cam,
                items=fig("jalil", 1560, 832, .85, emotion="neutral", layer="back")
                + fig("neighbour", 950, 1000, 1.05, emotion="sad", view="threequarter")
                + fig("neighbour_c", 805, 1010, 1.05, emotion="neutral")
                + fig("head_sir_old", 1740, seat=BENCH_TOP, scale=1.15, emotion="sad", reach={0: (1712, 890), 1: (1768, 890)})
                + fig("rashed", 1250, 1030, 1.15, emotion="determined", reach={1: (1300, 868)}, kinds=("rest", "hold"))
                + prop(inset(cam, end), "over"))


def p64():
    return dict(place=("bazaar", True), camera=(1250, 600, 2.3),
                items=fig("jalil", 1560, 832, .85, emotion="sad", layer="back")
                + fig("rashed", 1250, 1030, 1.15, emotion="determined"))


def p65():
    return dict(place=("bazaar", True), camera=(1209, 640, 1.35),
                items=fig("jalil", 1560, 832, .85, emotion="sad", nod=10, layer="back")
                + fig("head_sir_old", 1740, seat=BENCH_TOP, scale=1.15, emotion="sad", nod=14, reach={0: (1712, 890), 1: (1768, 890)})
                + fig("rashed", 1250, 1030, 1.15, emotion="guilty", nod=10)
                + fig("neighbour_c", 860, 1000, 1.1, emotion="awkward", nod=6)
                + fig("neighbour", 640, 1010, 1.1, emotion="neutral", view="back"))


def p66a():
    return dict(place="kuddus_yard", camera=(1040, 640, 2.5),
                items=fig("halima", 840, seat=YARD_CHAIR_TOP, scale=.38, emotion="neutral", view="threequarter")
                + prop(PR.basket(935, 730, .36))
                + fig("rashed", 1230, 760, .40, emotion="neutral"))


def p66b():
    return dict(place=("kuddus_doorway", True), camera=(1500, 780, 1.8),
                items=prop(PR.low_stool(1480, 1010, BOX_STOOL_K))
                + fig("rashed", 1480, seat=1010 - 109 * BOX_STOOL_K, scale=1.25, emotion="held_tears", nod=12, arms="mid2",
                      reach={0: (1440, 772), 1: (1520, 772)})
                + prop(PR.wooden_box(1480, 1010, 260, 120, True)))


def p67():
    return dict(place="doctor_desk", camera=(960, 540, 1.0),
                items=prop(PR.notebook(880, 560, 1180) + PR.pointing_hand(900, 312, 1.0, ang=-53)))


def p70():
    return dict(place="kuddus_front", camera=(960, 540, 1.0),
                items=fig("rashed", 1390, 800, 1.1, emotion="held_tears", reach={0: (1322, 560)}, kinds=("hold", "rest")))


def F(shot, size, cast, props, layers, camera, beat, cue):
    return dict(SHOT=shot, SIZE=size, CAST=cast, PROPS=props, LAYERS=layers, CAMERA=camera, BEAT=beat, CUE=cue)


PANELS = [
    dict(id="01", title="কবরস্থান — the janaza", build=p01, fields=F(
        "SHOT 01 · 0:00.00–0:06.38 · spoken title 0:00.00–0:02.12, S001 0:03.37–0:05.90",
        "Wide, slightly high, static. The grave sits low and right of centre; the sky is kept empty for the title.",
        "Exactly eleven, never in a line. Rashed apart, front left (x 300, ground 1040, scale 1.1, three-quarter, held_tears). "
        "Imam (1000), three neighbours (760, 880, 1720), two mosque elders (1240, 1480), Jalil (1120) and three relatives "
        "(1360, 620, 1600) in loose groups, scale 0.8–1.0, sad. Nobody speaks; every mouth is closed.",
        "Fresh grave (1060, 985), 440 wide, no marker. Heap of dug soil (1330–1496, 906–1000). Older mounds with bamboo markers. "
        "Bamboo fence along y 630.",
        "FG: the grave, the soil heap, Rashed. MG: the ten others. BG: fence, trees, two tin roofs, open sky.",
        "Fixed. The title sits over the sky for 2.75 s, then clears before S001 (question 1).",
        "A village buries a man it mocked. Focus: the empty ground between the grave and the people.",
        "গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ। … কুদ্দুস চাচার জানাজায় মানুষ হইছিল এগারো জন।")),
    dict(id="05", title="রাশেদের নীরবতা — Rashed's silence", build=p05, fields=F(
        "SHOT 05 · 0:37.75–1:08.83 · S009–S014; hold S013–S014 0:48.69–1:08.11 (18.4 s on one composition)",
        "Over-the-shoulder medium, slightly high. Rashed's back fills the left third; the grave is right of centre.",
        "Rashed (x 250, ground 1160, scale 1.6, back view, sad). His head lowers and his right hand closes slowly; no crying. "
        "The ten others stay at the grave in the background (scale 0.8–1.0), unchanged.",
        "Grave (1060, 985). Soil heap (1330–1496, 906–1000). The soil clod at (1514, 1006) is the match-cut point to the tea-cup rim.",
        "FG: Rashed's shoulder and head. MG: the grave and the soil heap. BG: the mourners, the fence, the trees.",
        "One slow push-in toward the grave across the 18.4 s hold (end frame dashed); no cut inside the hold (question 2).",
        "The one man who knows the truth stands silent at the liar's grave. Focus: the back of Rashed's head against the open grave.",
        "…সেই মানুষটা একসময় আমার জন্য নিজের শেষ সম্বলটুকুও বিক্রি কইরা দিছিলেন।")),
    dict(id="13a", title="গল্প বলা — the story on the bench (alternative for the hold)", build=p13a, fields=F(
        "SHOT 13 · 1:46.75–2:06.15 · hold S026–S031 (19.0 s) — alternative picture for the hold (question 3)",
        "Medium-wide, eye level, the tea stall on the right two thirds and the lane on the left, as shots 07–12.",
        "Kuddus at 45 seated on the bench (x 1420, scale 1.15, open hands, proud, three-quarter), telling the story. "
        "Jalil behind the counter (x 1560, scale 0.85). Two listeners on the lane: one with folded arms, bored (x 1000); "
        "one with a flat stare (x 760, disbelief). Nobody believes him; nobody interrupts.",
        "Tea counter with kettle, stove, tumblers and two cups (1363–1880, top y 695). Two benches (1284–1574 and 1604–1884, seat y 873). "
        "Signboard 'জলিল টি স্টল'.",
        "FG: the listeners. MG: Kuddus on the bench, the counter. BG: the stall's back wall and shelves.",
        "Static. This is the hold; cut to 13b on S032 at 2:07.34.",
        "The whole village hears the lie and nobody believes it. Focus: Kuddus's open hands against the listeners' folded arms.",
        "…তাঁর পোলা দুবাই থাকে। মাসে মাসে টাকা পাঠায়। … গ্রামের সবাই জানত, কথাগুলার কোনো সত্যতা নাই।")),
    dict(id="13b", title="পোলার জন্য পাঞ্জাবি — the panjabi", build=p13b, fields=F(
        "SHOT 13 · 2:07.34–2:13.92 · S032–S033 (6.6 s) — the storyboard picture; in the storyboard it covers the whole shot",
        "Medium, eye level, in front of the cloth shop. Static with a very slow push.",
        "Kuddus at 45 (x 400, ground 1000, scale 1.2, front, small smile), the folded panjabi held to his chest in both hands; "
        "his eyes go to the cloth, then to the neighbour. A neighbour from the lane (x 740, scale 1.1, open hands, three-quarter) watches. "
        "Narration only: no lip movement.",
        "Folded panjabi, cream with a tan collar (centre 400, 762; 180 × 170). Empty wooden hanger left on the shop rail (575, 468). "
        "The blue shirt does not appear here.",
        "FG: Kuddus and the panjabi. MG: the neighbour, the shop front and shelves. BG: the shop's dark interior, the lane.",
        "Static, with a 4 % push so the frame is not dead.",
        "A man with no son buys the shirt he says his son will wear. Focus: the panjabi against his chest.",
        "ঈদের আগে বাজারে গেলে একটা নতুন পাঞ্জাবি কিনতেন। মানুষ জিগাইলে কইতেন, পোলায় আইলে দিবেন।")),
    dict(id="20", title="স্কুলের তহবিল — the school fund", build=p20, fields=F(
        "SHOT 20 · 3:25.00–3:48.54 · S055–S061",
        "Medium-wide, eye level. The table and the drawer unit are right of centre; the open door is behind.",
        "Rashed at 17 seated at the table (x 1215, scale 1.0), writing: pen in the right hand, left hand flat on the page, head tilted to the page. "
        "Head Sir in the background at the right (x 1690, scale 1.0), reading a file of papers, busy with his own work.",
        "Notebook lying on the table (1225, 778). Pen, tip at (1256, 774). Top drawer pulled out (1396–1534, 800–850) with the bundle of notes inside (1465, 813). "
        "Drawer key on a nail in the wall (1212, 306).",
        "FG: the table, the open drawer and the notes. MG: Rashed. BG: the blackboard, the door, Head Sir at the right.",
        "Static, 23.5 s. A slow push toward the drawer on S060–S061 ('টাকাটা রাখা থাকত … ড্রয়ারে') is optional.",
        "The boy who keeps the accounts knows where the key is. Focus: the open drawer and the notes, with Rashed's pen above them.",
        "…সেই তহবিলে তখন আট হাজার টাকা জমা আছিল। টাকাটা রাখা থাকত হেড স্যারের টেবিলের ড্রয়ারে।")),
    dict(id="24a", title="ড্রয়ারের চাবি — the key and the eight thousand (insert)", build=p24a, fields=F(
        "SHOT 24 · 4:21.04–4:27.69 · S073–S075 — interior insert proposed for the theft (question 4)",
        "Medium insert, eye level, the same table as shot 20 in the night palette. The open drawer is the centre of the frame.",
        "Rashed at 17 behind the table (x 1300, scale 1.05, worried, head tilted down, leaning in). His right hand is in the open drawer; "
        "his left hand holds the bundle of notes just lifted from it. No one else is in the room.",
        "Open drawer (1396–1534, 800–850), empty. Key in the drawer lock (1465, 847). Bundle of notes in the left hand (1238, 742). "
        "Same table, drawer unit, window and blackboard edge as shot 20.",
        "FG: the table, the open drawer. MG: Rashed's hands and the notes. BG: the dark office wall and window.",
        "Static, 6.7 s. Cut to 24b at 4:27.69 on S076.",
        "The theft, shown plainly and without drama. Focus: the notes in the hand above the empty drawer.",
        "ওইখান দিয়া ভিতরে ঢুকলাম। ড্রয়ারের চাবি নিলাম। আট হাজার টাকা বাইর কইরা পকেটে রাখলাম।")),
    dict(id="24b", title="কুদ্দুসের চোখে পড়া — seen by Kuddus", build=p24b, fields=F(
        "SHOT 24 · 4:27.69–4:40.75 · S076–S079 — the storyboard picture",
        "Medium-wide from inside the office through the window: the frame fills the picture, the back lane at dusk is outside.",
        "Rashed at 17 walking away, back view (x 1225, scale 0.95), seen through the panes. Kuddus at 45 seated on the low slab by the road "
        "(x 536, scale 0.45, three-quarter toward Rashed). Kuddus looks up; Rashed does not stop.",
        "Low slab by the road (446–626, top y 593). Window frame with six panes, sill at y 870, a desk corner in the room (300–720, 884–1080).",
        "FG: the window frame and the desk. MG: Rashed's back. BG: the lane, Kuddus on the slab, the dusk.",
        "Static, 13.1 s. No cut between Kuddus's look and Rashed's walk.",
        "The one witness says nothing. Focus: the distance between the seated man and the boy walking away.",
        "বাইরে আসার সময় স্কুলের পেছনের গলিতে কুদ্দুস চাচারে দেখছিলাম। তিনি রাস্তার ধারে বসা ছিলেন।")),
    dict(id="25a", title="হাসপাতালে মা — the doctor's hand", build=p25a, fields=F(
        "SHOT 25 · 4:40.75–4:56.95 · S080–S085 — the storyboard picture (bed-side)",
        "Bed-side medium, eye level. The bed runs across the left two thirds; the doctor's arm enters from the right edge.",
        "Rahima lying on the bed, veiled head on the pillow, eyes open, one hand on the quilt. Rashed at 17 standing at the bedside "
        "(x 1150, scale 1.1, three-quarter), his right hand reaching for the prescription. The doctor is only a forearm and hand.",
        "Prescription slip in the doctor's hand (1372, 618). Hospital bed (380–1000, mattress top y 830), pillow (402–526), quilt, sheet hanging over the side. "
        "No other papers.",
        "FG: the doctor's sleeve and the slip. MG: Rashed and the bed. BG: the privacy curtain and the corridor wall.",
        "Static. Cut to 25b at 4:56.95 on S086.",
        "A long illness, caught late. Focus: the slip passing from the doctor's hand to the son's.",
        "ডাক্তার পরীক্ষা করাইলেন। কিছু ওষুধ দিলেন। কইলেন, রোগটা অনেক দিন ধইরা চলতেছে। আগে আনলে ভালো হইত।")),
    dict(id="25b", title="ওষুধের দোকানে দেখা — the pharmacy meeting", build=p25b, fields=F(
        "SHOT 25 · 4:56.95–5:11.83 · S086–S090; hold 15.3 s — new picture (question 5)",
        "Medium two-shot at the hospital's medicine counter, eye level. The counter runs behind the two figures.",
        "Rashed at 17 on the left (x 1180, scale 1.1, three-quarter toward Kuddus), the prescription in his right hand. Kuddus at 45 on the right "
        "(x 1520, scale 1.1, front, neutral), a medicine box in his left hand. He looks at Rashed, then at the slip; he says nothing. "
        "The nurse is behind the counter (x 1770). Rashed gives salam and turns away on S090.",
        "Prescription slip in Rashed's hand (1262, 742). Medicine box in Kuddus's hand (1440, 824). Counter (1250–1850, top y 794) with its pad, pen and box.",
        "FG: the two figures. MG: the counter and the nurse. BG: the corridor wall.",
        "Static for the 15.3 s hold: the stillness is the point. No cut.",
        "Two people who each know something stand on either side of a counter. Focus: the slip between them.",
        "সেইদিন হাসপাতালের ওষুধের দোকানে কুদ্দুস চাচার লগে দেখা হইল। … আমার হাতে মায়ের প্রেসক্রিপশন দেখলেন।")),
    dict(id="26a", title="মায়ের মৃত্যু — the bedside", build=p26a, fields=F(
        "SHOT 26 · 5:11.83–5:36.85 · S091–S099; hold S094–S099 5:21.03–5:36.85 (15.8 s)",
        "Bed-side medium, eye level, from the foot of the bed. The head of the bed is at the left; the whole bed and the stool are in frame.",
        "Rahima lying still, veiled head on the pillow, one hand outside the quilt. Rashed at 17 seated on the stool beside the bed "
        "(x 1090, scale 1.1, held_tears, head tilted down). The nurse behind the bed at its head (x 600), both hands on the sheet. "
        "He calls; his mother does not answer.",
        "Water glass on a small table at the head of the bed (300, 830). Cloth bag beside the pillow (478, 852). Bed (380–1000), pillow, quilt, "
        "sheet hanging over the side. Stool (1090).",
        "FG: the bed, the glass, Rashed on the stool. MG: the nurse behind the bed. BG: the curtain, the corridor wall.",
        "Static for the hold. The cut to 26b falls on S100 at 5:38.00.",
        "The call that gets no answer. Focus: the hand on the quilt and the son's face.",
        "মায়ের মুখের পাশে পানির গ্লাস। নার্স বিছানার চাদর ঠিক করতেছিল। আমি মারে ডাকলাম। মা উত্তর দিল না।")),
    dict(id="26b", title="কাপড়ের ব্যাগ — the cloth bag", build=p26b, fields=F(
        "SHOT 26 · 5:38.00–5:55.58 · S100–S105; hold 17.0 s",
        "Closer medium on Rashed, eye level. The bag beside the pillow stays in the left of the frame.",
        "Rashed at 17 seated on the stool (x 1090, scale 1.1, held_tears), the washed school shirt held up in both hands in front of his chest, head tilted down. "
        "The nurse has gone. Rahima lies unchanged in the left of the frame.",
        "White school shirt in Rashed's hands (1090, 822) — his own uniform, not Babu's blue shirt. Cloth bag beside the pillow (478, 852). "
        "Water glass on the small table (300, 830).",
        "FG: Rashed and the shirt. MG: the bed, the bag. BG: the curtain and the corridor wall.",
        "Static for the hold. No push: the stillness is the scene.",
        "A mother packed for a journey she did not make. Focus: the white shirt in the son's hands.",
        "মায়ের বালিশের পাশে একটা কাপড়ের ব্যাগ আছিল। … ব্যাগের ভিতরে আমার স্কুলের জামাটাও আছিল। মা আর বাড়ি ফিরল না।")),
    dict(id="29", title="মানুষের বিচার — the village's judgment", build=p29, fields=F(
        "SHOT 29 · 6:16.25–6:35.67 · S113–S116; hold 18.3 s",
        "Medium, eye level, seen through the gap between two shoulders in the foreground. The open door is directly behind Rashed.",
        "Rashed at 17 in the middle (x 900, scale 1.1, hurt, head tilted down, arms at his sides), silent. On his left a neighbour watches him with suspicion "
        "(x 540, three-quarter). On his right a second neighbour leans to a teacher and whispers behind his hand (x 1220 and x 1420). "
        "Two backs fill the frame edges (x 160 and x 1760, scale 1.6): a neighbour and a second teacher.",
        "None new. The open door (850–1090) is behind Rashed; the table and drawer unit (1050–1610) are behind the whisperers.",
        "FG: two backs, out of focus in the story sense only (flat style: no blur). MG: Rashed between the two watchers. BG: the door, the table, the blackboard.",
        "Static for the hold. The frame does not move; the pressure comes from the foreground.",
        "The village decides what he is before he can speak. Focus: the boy alone in the gap between other people's shoulders.",
        "একজন পিছন থেইকা কইল, “গরিবের ছেলে, সুযোগ পাইয়া হাত পরিষ্কার করছে।” … কিন্তু মায়ের দাফনের পর আরেকটা অপমান সহ্য করার শক্তি আমার আছিল না।")),
    dict(id="31", title="টাকাটা আমি নিয়েছি — the false confession", build=p31, fields=F(
        "SHOT 31 · 6:40.33–6:50.79 · S118–S120",
        "Medium close-up, eye level, static three-quarter. The door frame is behind him; daylight is behind his head.",
        "Kuddus at 45 standing straight in the doorway (x 965, ground 935, scale 1.05, three-quarter toward Head Sir at the right, neutral). "
        "Shoulders low, hands at his sides. He says the line, then closes his mouth and looks down.",
        "None. The open door (850–1090) and the wall.",
        "FG: Kuddus. BG: the door frame and the daylight of the yard.",
        "Static. No push, no shake.",
        "The lie that is also a gift. Focus: his eyes going from Head Sir to the floor.",
        "“টাকাডা আমি নিছি।” হেড স্যার অবাক হইয়া জিগাইলেন, “আপনি?” চাচা কইলেন, “হ।”")),
    dict(id="36a", title="কাঠের খাট, পুরান আলমারি — the room (interior glimpse)", build=p36a, fields=F(
        "SHOT 36 · 7:39.38–7:47.02 · S136–S138 — interior glimpse proposed (question 6)",
        "Wide interior from the room, eye level. The open door to the yard is in the middle; the bed is at the left, the almirah at the right.",
        "No figure: this is Rashed's view as he comes in.",
        "Wooden cot with pillow and folded quilt (110–630, mattress top y 862). Old almirah (1440–1770, 310–850). Open door (690–1230) "
        "with the yard and the haystack beyond.",
        "FG: the cot. MG: the door. BG: the yard, the haystack, the sky.",
        "A slow pan from the cot to the almirah across 7.6 s, following the two sentences (end of pan dashed).",
        "A house with a bed and a cupboard and no one to use them. Focus: the empty bed.",
        "একদিন বিকালে আমি তাঁর বাড়িতে গেলাম। ঘরের মধ্যে একটা কাঠের খাট। দেয়ালের পাশে পুরান একটা আলমারি।")),
    dict(id="36b", title="উঠানে বসা — Kuddus in the yard", build=p36b, fields=F(
        "SHOT 36 · 7:47.02–8:00.46 · S139–S143",
        "Medium-wide on the veranda from the yard, eye level. Kuddus sits at the left, the open door at the right.",
        "Kuddus at 45 seated on the veranda chair (x 840, scale 0.38, three-quarter, one hand open: 'sit'). Rashed at 17 in the doorway "
        "(x 1288, scale 0.38), right hand to his chest in salam. Kuddus looks at him; Rashed looks at the ground.",
        "Chair on the veranda (840). Open door (1232–1344). Clay pot and pitcher at the right end of the veranda.",
        "FG: the yard. MG: Kuddus and Rashed on the veranda. BG: the house wall and the tin awning.",
        "Static, 13.4 s.",
        "The man he robbed offers him a seat. Focus: the open hand and the door behind the boy.",
        "চাচা উঠানে বসা ছিলেন। আমারে দেইখা কইলেন, “বস।” … “তোর মা কেমন আছে?” আমি মাথা নিচু করলাম।")),
    dict(id="37", title="প্রশ্ন — the question", build=p37, fields=F(
        "SHOT 37 · 8:00.46–8:24.25 · S144–S150; hold S146–S150 8:08.10–8:23.80 (15.7 s)",
        "Two-shot, eye level, closer than 36b. Kuddus is in the left third, Rashed in the right third.",
        "Kuddus at 45 seated (x 840, scale 0.38, neutral, three-quarter: his face is turned straight at Rashed). Rashed at 17 standing "
        "(x 1130, scale 0.40, guilty), stiff, his weight on one leg. He has got up from the veranda edge.",
        "Chair (840). The veranda step (y 720–798) between them.",
        "FG: the yard. MG: the two figures. BG: the house wall, the door behind Rashed.",
        "Static for the hold. No cut to either face: the question is asked and heard in one frame.",
        "The one person who saw him asks the question. Focus: Kuddus's eyes on Rashed.",
        "“টাকাডা তুই নিছস, না?” … “সেই রাইতে স্কুলের পেছনের গলি দিয়া তোকে বের হইতে দেখছি।”")),
    dict(id="48", title="বাসস্ট্যান্ডে দেখা — the bus stand", build=p48, fields=F(
        "SHOT 48 · 10:21.43–10:29.08 · S188–S190 — the memory; S186–S187 (10:16.38–10:21.43) play on the two-shot of panel 49 (question 7)",
        "Long shot over Kuddus's shoulder, eye level. Kuddus's back fills the left edge; the bus and the crowd are far right.",
        "Kuddus, present day (x 300, ground 1050, scale 1.35, back view), his right hand half raised. Far away, a young man seen only from behind "
        "(x 1500, scale 0.42) among three others at the bus door; his face is never shown.",
        "Waiting shed with the sign 'বাস স্ট্যান্ড' (450–850). Bench (330–850). District bus (1090–1990). Street lamp (1760).",
        "FG: Kuddus's back. MG: the shed and the bench. BG: the young man, the bus, the shops across the road.",
        "Static. The hand rises and lowers inside the shot; no cut.",
        "He almost calls his son's name. Focus: the small back view by the bus.",
        "“একবার মনে হইছিল শহরের বাসস্ট্যান্ডে দেখছি। দূর থেইকা। ডাকতে গিয়া থাইমা গেছিলাম।”")),
    dict(id="49", title="রাশেদকে বোঝানো — Kuddus explains", build=p49, fields=F(
        "SHOT 49 · 10:29.08–10:53.92 · S191–S198; hold S195–S198 10:38.18–10:53.45 (15.3 s). Opens at 10:16.38 with S186–S187.",
        "Two-shot on the veranda, eye level. Kuddus seated at the right, Rashed standing at the left.",
        "Kuddus, present day, seated on the chair (x 1255, scale 1.0, one hand open, neutral), looking at Rashed and then down. "
        "Rashed, present day, standing (x 820, scale 1.1, three-quarter toward Kuddus, sad), listening without a word.",
        "Wooden cot (168–688). Wooden box on the shelf (1150–1300, 519–569). Hook beside the door (1752, 372).",
        "FG: Rashed. MG: Kuddus on the chair. BG: the veranda wall, the shelf, the door.",
        "Static two-shot for S186–S187 and S191–S194; a slow push to Kuddus's face for the hold S195–S198.",
        "The only person who could call him a thief chooses not to. Focus: Kuddus's open hand.",
        "“তোরে আমি নির্দোষ কইতেছি না রাশেদ। … কিন্তু তোরে যদি সবাই চোর কইয়া দূরে সরাইয়া দেয়, তুই আর কোনোদিন এই ভুল থেইকা বাইর হইতে পারবি না।”")),
    dict(id="56", title="এইটা বাবুর শার্ট — Babu's shirt", build=p56, fields=F(
        "SHOT 56 · 12:15.29–12:20.00 · S228–S229",
        "Medium, eye level, across the tailor's cutting table. The sewing machine is behind.",
        "Kuddus, present day (x 640, ground 1045, scale 1.2, affection, head tilted to the shirt), the blue shirt held open in both hands in front of his chest. "
        "The tailor behind the table (x 1010, scale 1.1) looks at the shirt. No flashback: the memory stays in the present.",
        "Blue shirt with one button missing at the chest, held at (640, 740), 133 × 207. Cutting table (400–1520, top y 866) with folded cloth and scissors. Sewing machine behind.",
        "FG: Kuddus and the shirt. MG: the table. BG: the tailor and the sewing machine.",
        "Static. The missing button is shown in a close insert before this frame (shot 55).",
        "He keeps a shirt for a son who will not come. Focus: the gap where the button is.",
        "“চাচা, এইটা সেলাই করাইবেন?” তিনি কইলেন, “হ।” আমি বললাম, “নতুন একটা কিনলেই তো পারেন।” তিনি কইলেন, “এইটা বাবুর শার্ট।”")),
    dict(id="58", title="স্কুলের গরিব ছাত্র — the poor student", build=p58, fields=F(
        "SHOT 58 · 12:36.21–12:56.83 · S237–S243 (S244 in question 8)",
        "Medium-wide on the veranda, eye level. The cot runs across the left half; the door is at the right.",
        "Kuddus, present day, lying on the cot under the quilt, grey head on the pillow (new lying form; see README). Rashed, present day, standing beside "
        "the cot (x 960, scale 1.1, worried, leaning in). Kuddus looks up at him, then toward the door.",
        "Water glass (760, 830) and the folded blue shirt (815, 830) on a small table beside the cot. Cot (168–688, mattress top y 704). Wooden box on the shelf (1150–1300).",
        "FG: the small table with the glass and the shirt. MG: Kuddus on the cot, Rashed. BG: the veranda wall, the shelf, the door.",
        "Static for the dialogue; one small reframing toward the door when Kuddus looks away (dashed).",
        "A dying man asks for a boy he cannot see. Focus: the folded blue shirt beside the glass.",
        "“তোর স্কুলে গরিব পোলাপান আছে?” … “একদিন তোর স্কুলে যামু।” আমি কইলাম, “শরীর ভালো হইলে যাইয়েন।”")),
    dict(id="59", title="খবর — the news", build=p59, fields=F(
        "SHOT 59 · 12:56.83–13:00.29 · S244–S245 (3.46 s) — timing in question 8",
        "Medium on the open door from the yard, eye level.",
        "The neighbour (x 1180, scale 0.42, three-quarter) stands at the open door, one hand on the leaf; he pushes it a little and looks in, "
        "then toward the next house. No commotion, no crowd.",
        "Open door (1232–1344, 532–720). The veranda step (y 720–798).",
        "FG: the yard. MG: the neighbour and the door. BG: the dark room.",
        "Static, 3.5 s. Recommendation: keep S244 bridged over this shot (option A), so the shot is not under 2 s.",
        "An empty house is found. Focus: the hand on the door leaf.",
        "তিনি আর কোনো কথা কইলেন না। এর কয়েক দিন পরই কুদ্দুস চাচা মারা গেলেন।")),
    dict(id="63", title="রাশেদের দাঁড়িয়ে যাওয়া — Rashed stands", build=p63, fields=F(
        "SHOT 63 · 13:16.58–13:50.67 · S250–S261; hold S253–S259 13:25.03–13:43.27 (18.2 s)",
        "Medium group shot, eye level, at the tea stall. Rashed stands left of centre; the stall fills the right.",
        "Rashed, present day, standing beside the bench (x 1250, scale 1.15, determined), his right hand on the bench for support. "
        "Jalil behind the counter (x 1560). Head Sir, present day, seated on the front bench (x 1740, sad, hands on his thighs). "
        "Two villagers on the lane (x 950, x 805). "
        "He speaks to the whole stall; all eyes are on him.",
        "Benches (1284–1574, 1604–1884; seat y 873). Counter (1363–1880, top y 695) with kettle, stove, cups. Signboard 'জলিল টি স্টল'.",
        "FG: the villagers. MG: Rashed, the bench, the counter. BG: Jalil and the stall's back wall.",
        "Slow push from medium to a closer frame across the hold (end frame dashed).",
        "The boy who hid for fifteen years stands up in the same stall. Focus: the hand on the bench, then his face.",
        "“তাঁর একটা পোলা আছিল। নাম বাবু। … সেই পোলা বাড়ি থেইকা চইলা গেছিল। আর কোনোদিন ফেরে নাই।”")),
    dict(id="64", title="আট হাজার টাকা আমিই নিয়েছিলাম — the confession", build=p64, fields=F(
        "SHOT 64 · 13:50.67–14:19.58 · S262–S270; hold S264–S268 13:59.56–14:13.70 (14.1 s)",
        "Medium close-up, eye level. Rashed is in the middle of the frame; Jalil is at the right edge behind the counter.",
        "Rashed, present day (x 1250, scale 1.15, determined), looking straight ahead at the stall; he does not avoid anyone's eyes; "
        "toward the end his eyes drop. Jalil behind the counter (x 1560, sad), the cup in his hand.",
        "Cup on the counter in front of Jalil (1653, 689). The counter and the kettle.",
        "FG: Rashed. MG: the counter. BG: Jalil and the stall wall.",
        "Static for the hold. Then an insert of the cup touching the counter (S270). No shake, no effect.",
        "He says the one sentence he could not say at the grave. Focus: his eyes.",
        "“কারণ, আট হাজার টাকা আমিও চুরি করছিলাম।” … “স্কুলের তহবিল থেইকা টাকা আমি নিছিলাম। মায়ের চিকিৎসার জন্য। … নিজের শেষ জমিটুকু বিক্রি কইরা টাকা ফেরত দিছিলেন।”")),
    dict(id="65", title="সবাই চুপ — everyone is silent", build=p65, fields=F(
        "SHOT 65 · 14:19.58–14:42.00 · S271–S275",
        "Wide of the stall, eye level, the same framing as the earlier tea-stall scenes. Rashed stands; everyone else is seated or turned away.",
        "Rashed, present day, standing (x 1250, guilty, head tilted down). Jalil behind the counter looks down (x 1560). Head Sir, present day, "
        "seated on the front bench (x 1740), head down, hands on his thighs. One customer has turned his back (x 640); another looks away (x 860). No one speaks.",
        "The cup Jalil has just put down (1653, 689). Benches, counter, kettle.",
        "FG: the two customers. MG: Rashed, the benches, the counter. BG: Jalil and the stall wall.",
        "Static, 22.4 s. The wide is held; no cut to faces.",
        "No one calls him a thief. Focus: Head Sir's lowered head on the bench.",
        "কেউ আমারে গালি দিল না। কেউ কিছু বললও না। শুধু হেড স্যার … মাথা নিচু কইরা রইলেন।")),
    dict(id="66a", title="হালিমা খালা — Halima Khala in the yard", build=p66a, fields=F(
        "SHOT 66 · 14:42.00–14:56.85 · S276–S281 — new picture (question 9)",
        "Medium-wide on the veranda from the yard, eye level: the same framing as 36b.",
        "Halima Khala seated on the veranda chair (x 840, scale 0.38, three-quarter toward Rashed). Rashed, present day, standing in front of the door "
        "(x 1230, scale 0.40), asking about the house. He looks at her; she answers plainly.",
        "Basket of folded clothes beside her chair (935, 730). Open door (1232–1344). Clay pot and pitcher.",
        "FG: the yard. MG: Halima, the basket, Rashed. BG: the house wall and the awning.",
        "Static, 14.9 s. Cut to 66b at 14:56.85 on S282.",
        "The house has been cleared out. Focus: the basket of clothes at her feet.",
        "ঘরের দরজা খোলা ছিল। হালিমা খালা উঠানে বসা ছিলেন। আমি জিগাইলাম, “চাচার জিনিসপত্র গুছাইছেন?” খালা কইলেন, “আর কী আছে বাবা? কয়েকটা কাপড়চোপড়।”")),
    dict(id="66b", title="কাঠের বাক্স — the wooden box", build=p66b, fields=F(
        "SHOT 66 · 14:56.85–15:00.50 · S282 (3.7 s), continuing into shot 67",
        "Medium, slightly high, inside the room. The open door is at the left, the almirah behind the box.",
        "Rashed, present day, seated low on a stool behind the box (x 1480, scale 1.25, held_tears, head tilted down), both hands on the open lid. "
        "One hand keeps the lid; the other goes to the notebook. No hand passes through the lid or the notebook.",
        "Wooden box (1350–1610, 890–1010), lid open to y 766 — not the library's steel trunk. Inside: the notebook (1450–1566) and, under it, "
        "the folded blue shirt (1370–1470). Low stool (1480). Almirah (1440–1770).",
        "FG: the box and the lid. MG: Rashed. BG: the almirah and the room wall.",
        "Static. Cut to the notebook insert (67) at 15:00.50.",
        "Everything Kuddus kept is in one box. Focus: the notebook under the lid.",
        "ঘরের ভিতরে গিয়া কাঠের বাক্সটা খুললাম।")),
    dict(id="67", title="বাবুর হিসাব — the notebook", build=p67, fields=F(
        "SHOT 67 · 15:00.50–15:13.58 · S283–S288",
        "Insert, top-down close-up of the open notebook. No figure except the hand.",
        "Rashed's right hand enters from the bottom right; the finger moves from one entry to the next. A flat shadow follows the hand.",
        "Open notebook (290–1470, 159–961). Heading 'বাবুর হিসাব'. Entries: স্কুলের বেতন ৫০০, পরীক্ষার ফি ১২০, জামার টাকা ৩৫০. "
        "The right page is empty. The amounts are placeholders (the narration gives none).",
        "FG: the hand and its shadow. BG: the notebook on the wooden surface.",
        "Static. The finger travels entry to entry; the camera does not move.",
        "A man with no son kept accounts for one. Focus: the last line, then the empty page.",
        "ভিতরে একটা পুরান খাতা। কয়েকটা হিসাব লেখা। বাবুর স্কুলের বেতন। বাবুর পরীক্ষার ফি। বাবুর জামার টাকা। শেষ পাতায় আর কোনো হিসাব নাই।")),
    dict(id="70", title="দরজাটা খোলা থাকুক — leave the door open", build=p70, fields=F(
        "SHOT 70 · 15:45.50–16:06.58 · S299–S305 (final shot)",
        "Wide, eye level, static. The house front fills the right half; the empty courtyard and the village fill the left.",
        "Rashed, present day, standing beside the doorway (x 1390, ground 800, scale 1.1, held_tears), one hand on the door leaf. "
        "He begins to close it, stops, lets go. The door stays open. He looks once into the room, then crosses the yard and leaves.",
        "Open door (1420–1660, 270–800), leaf swung to the left (1270–1420). Rusty hook beside the door (1760, 400). A corner of the empty bed "
        "inside (1460–1660, 686–800). The blue shirt is not on the hook.",
        "FG: the courtyard. MG: Rashed in the doorway, the door, the hook. BG: the bamboo fence, the trees, the village.",
        "Fixed. The camera never moves again; the open door stays in frame after Rashed has gone.",
        "The door stays open for the man who never closed it. Focus: the open door and the empty hook.",
        "দরজার পাশে একটা মরচে ধরা হুক। … ঘর থেকে বাইর হওয়ার সময় দরজাটা টান দিয়া বন্ধ করতে গিয়া থাইমা গেলাম। খোলা থাকুক। … আমি আর বন্ধ করলাম না।")),
]

SHEETS = [("01_opening.png", ("01", "05")), ("02_panjabi.png", ("13a", "13b")), ("03_school_fund.png", ("20", "24a")),
          ("04_hospital.png", ("24b", "25a")), ("05_pharmacy_death.png", ("25b", "26a")), ("06_judgment.png", ("26b", "29")),
          ("07_confession.png", ("31", "36a")), ("08_kuddus_yard.png", ("36b", "37")), ("09_present.png", ("48", "49")),
          ("10_blue_shirt.png", ("56", "58")), ("11_news.png", ("59", "63")), ("12_tea_stall.png", ("64", "65")),
          ("13_old_house.png", ("66a", "66b")), ("14_ending.png", ("67", "70"))]
LABELS = {"SHOT": "SHOT", "SIZE": "SIZE", "CAST": "CAST", "PROPS": "PROPS", "LAYERS": "LAYERS", "CAMERA": "CAMERA", "BEAT": "BEAT", "CUE": "CUE"}


class Sheet(Page):
    def __init__(self, title, meta):
        self.im = Image.new("RGB", (W, H), P.CREAM)
        self.d = ImageDraw.Draw(self.im)
        P.chrome(self.d, title, meta, FOOT)


def draw_fields(pg, x, y, fields, width, maxh):
    size, lead = 14, 19
    labw = 74

    def total(size, lead):
        n = 0
        for k, v in fields.items():
            n += len(P.wrap(pg.d, v, P.B(size), width - labw)) * lead + 3
        return n

    while total(size, lead) > maxh and size > 11:
        size, lead = size - 0.5, lead - 0.75
    if total(size, lead) > maxh:
        WARN.append(f"text overflow in panel {fields['SHOT'][:12]}")
    for k, v in fields.items():
        lines = P.wrap(pg.d, v, P.B(size), width - labw)
        pg.text(x, y, LABELS[k], size - 1, True, col=P.RED)
        for ln in lines:
            pg.text(x + labw, y, ln, size)
            y += lead
        y += 3
    return y


def panel_image(p):
    b = p["build"]()
    return render_frame(b["place"], b.get("items", ()), b["camera"], inside=b.get("inside"), window=b.get("window", False))


def sheet(name, ids, images):
    pg = Sheet(" · ".join(next(p["title"] for p in PANELS if p["id"] == i) for i in ids), "Stage 6 · key-scene gate · proposal")
    for col, pid in enumerate(ids):
        p = next(p for p in PANELS if p["id"] == pid)
        x = 40 + col * 960
        pg.text(x, 78, f"{pid}  {p['title']}", 19, True)
        pg.d.rectangle((x - 2, 112 - 2, x + PW + 2, 112 + PH + 2), outline=P.INK, width=2)
        pg.im.paste(images[pid], (x, 112))
        draw_fields(pg, x, 112 + PH + 10, p["fields"], PW, 1040 - (112 + PH + 10))
    OUT.mkdir(parents=True, exist_ok=True)
    pg.im.save(OUT / name, optimize=True)
    return name


def overview(images):
    pg = Sheet("কী-দৃশ্য বোর্ড — Key-scene board, all panels", f"Stage 6 · key-scene gate · proposal · {len(PANELS)} panels · shots 01–70")
    cols, tw, th, gx, gy = 7, 250, 141, 14, 34
    x0, y0 = (W - (cols * tw + (cols - 1) * gx)) // 2, 70 + (920 - (4 * th + 3 * gy)) // 2
    for i, p in enumerate(PANELS):
        x = x0 + (i % cols) * (tw + gx)
        y = y0 + (i // cols) * (th + gy)
        pg.d.rectangle((x - 2, y - 2, x + tw + 2, y + th + 2), outline=P.INK, width=2)
        pg.im.paste(images[p["id"]].resize((tw, th), Image.LANCZOS), (x, y))
        pg.text(x, y + th + 3, p["id"], 14, True)
        t = p["fields"]["SHOT"].split("·")[1].strip() if "·" in p["fields"]["SHOT"] else ""
        pg.text(x + tw, y + th + 5, t, 11, col=P.GREY, latin=True, anchor="ra")
    pg.text(40, 1004, "Each panel is a rendered frame from film/places.py, film/cast.py and film/props.py. "
                      "Numbers are stage coordinates (1920 × 1080). Read the sheets in order; the gate questions are in README.md.", 15, col=P.GREY)
    OUT.mkdir(parents=True, exist_ok=True)
    pg.im.save(OUT / "00_keyscene_overview.png", optimize=True)
    return "00_keyscene_overview.png"


def main():
    want = sys.argv[1:]
    ids = [p["id"] for p in PANELS]
    if want:
        bad = [w for w in want if w not in ids]
        assert not bad, bad
        ids = want
    images = {pid: panel_image(next(p for p in PANELS if p["id"] == pid)) for pid in ids}
    if want:
        for pid in ids:
            images[pid].save(OUT / f"_test_{pid}.png")
        print("test panels:", ids)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()
    made = [overview(images)] + [sheet(n, i, images) for n, i in SHEETS]
    data = [dict(id=p["id"], title=p["title"], **p["fields"]) for p in PANELS]
    (OUT / "key_scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("key-scene board:", len(made), "sheets,", len(PANELS), "panels ->", OUT)
    for w in WARN:
        print("  WARNING", w)
    for f in sorted(OUT.iterdir()):
        print(f"  {f.name:30s} {f.stat().st_size:>8d} B")


if __name__ == "__main__":
    main()
