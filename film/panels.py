"""The 28 approved key-scene compositions.

Each builder returns the scene of one approved panel: dict(place, camera, items, inside, window) — the same structure
`film.stage.render_frame` takes. `scripts/make_keyscene_board.py` renders them into the approved sheets and
`film.shots` uses them as the film's composition for those sub-shots, so a film frame of an approved picture is the
approved picture (see `scripts/check_panels.py`).

`inset()` draws the dashed "end frame" rectangle the board shows for a camera move. It is a board annotation: its item
is tagged `board=True` and the film renderer leaves it out.
"""
from film import cast as K
from film import props as PR  # noqa: E402
from film.stage import (BENCH_TOP, BOX_STOOL_K, KUDDUS_HAIR, KUDDUS_SKIN, SCHOOL_CHAIR_TOP, SLAB_TOP, STOOL_TOP,  # noqa: E402
                        VERANDA_CHAIR_TOP, YARD_CHAIR_TOP, Item, clamp_cam, fig, prop)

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
    return [Item("over", s + PR.text(label, x0 + 4 / vz, y0 - 12 / vz, 30 / vz, "#8e3b2f"), board=True)]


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


def _bedside():
    return (prop(PR.side_table(300, 1010, 120, 180) + PR.water_glass(300, 830, .9))
            + prop(PR.bed_form(633, 830, 430, veil="#657653", skin=K.CAST["rahima"]["skin"]) + PR.sheet_drape(556, 830, 434, 100))
            + prop(PR.cloth_bag(478, 852, .8)))


def p01():
    title = PR.text("গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ", 960, 214, 86, "#332f30", True)
    return dict(place="cemetery", camera=(960, 540, 1.0), items=janaza() + prop(title, "over"))


def p05():
    cam, end = (700, 720, 1.5), (930, 834, 2.2)
    return dict(place="cemetery", camera=cam, items=janaza(skip=("rashed",)) + fig("rashed", 250, 1160, 1.6, emotion="sad", view="back")
                + inset(cam, end))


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
    return dict(place=("kuddus_doorway", True), camera=cam, items=inset(cam, end, "end of pan"))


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


def p58(rashed=True, body=True):
    """Approved panel 58. `rashed=False, body=False` is the empty room of shot 60 (the glass and the shirt stay)."""
    cam, end = (700, 640, 1.4), (1080, 600, 1.7)
    items = []
    if body:
        items += prop(PR.bed_form(430, 704, 430, col="#8d4a61", veil=None, skin=KUDDUS_SKIN, hair=KUDDUS_HAIR))
    items += prop(PR.side_table(790, 1000, 130, 170) + PR.water_glass(760, 830, .9) + PR.blue_shirt(815, 830, .55, True))
    if rashed:
        items += fig("rashed", 960, 1000, 1.1, emotion="worried", nod=6, lean=-6)
    return dict(place="kuddus_veranda", camera=cam, items=items + inset(cam, end, "reframe to the door"))

def p59():
    return dict(place="kuddus_yard", camera=(1290, 610, 3.0),
                items=fig("neighbour", 1180, 772, .42, emotion="curious", view="threequarter", reach={1: (1238, 650)}, kinds=("rest", "hold")))


def p63(rashed="stand"):
    cam, end = (1300, 660, 1.6), (1467, 640, 2.1)
    if rashed == "seated":
        # 63a, before he stands: the same picture with Rashed on the bench and his hand on it (the plan's 63a)
        him = fig("rashed", 1250, seat=BENCH_TOP, scale=1.15, emotion="determined", reach={1: (1300, 868)},
                  kinds=("rest", "hold"))
    else:
        him = fig("rashed", 1250, 1030, 1.15, emotion="determined", reach={1: (1300, 868)}, kinds=("rest", "hold"))
    return dict(place=("bazaar", True), camera=cam,
                items=fig("jalil", 1560, 832, .85, emotion="neutral", layer="back")
                + fig("neighbour", 950, 1000, 1.05, emotion="sad", view="threequarter")
                + fig("neighbour_c", 805, 1010, 1.05, emotion="neutral")
                + fig("head_sir_old", 1740, seat=BENCH_TOP, scale=1.15, emotion="sad", reach={0: (1712, 890), 1: (1768, 890)})
                + him
                + inset(cam, end))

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


def p66b(view="front"):
    """Approved panel 66b. Shot 68b is the same picture in profile (the plan's 68b)."""
    return dict(place=("kuddus_doorway", True), camera=(1500, 780, 1.8),
                items=prop(PR.low_stool(1480, 1010, BOX_STOOL_K))
                + fig("rashed", 1480, seat=1010 - 109 * BOX_STOOL_K, scale=1.25, emotion="held_tears", nod=12, arms="mid2",
                      reach={0: (1440, 772), 1: (1520, 772)}, view=view)
                + prop(PR.wooden_box(1480, 1010, 260, 120, True)))

def p67():
    return dict(place="doctor_desk", camera=(960, 540, 1.0),
                items=prop(PR.notebook(880, 560, 1180) + PR.pointing_hand(900, 312, 1.0, ang=-53)))


def p70():
    return dict(place="kuddus_front", camera=(960, 540, 1.0),
                items=fig("rashed", 1390, 800, 1.1, emotion="held_tears", reach={0: (1322, 560)}, kinds=("hold", "rest")))


PANEL_BUILDS = {"01": p01, "05": p05, "13a": p13a, "13b": p13b, "20": p20, "24a": p24a, "24b": p24b, "25a": p25a, "25b": p25b, "26a": p26a, "26b": p26b, "29": p29, "31": p31, "36a": p36a, "36b": p36b, "37": p37, "48": p48, "49": p49, "56": p56, "58": p58, "59": p59, "63": p63, "64": p64, "65": p65, "66a": p66a, "66b": p66b, "67": p67, "70": p70}
