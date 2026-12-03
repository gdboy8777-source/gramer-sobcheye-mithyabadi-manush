"""The camera plan as data: the cameras, the blocking figures and the places the plan states.

`production/camera_plan.md` is the authority. This module reads its `**Camera:**` lines (one tuple per sub-shot label,
a move as `start -> end`) and holds the figure positions and places the plan's text states, so that the checker
(scripts/check_camera_plan.py) and the film renderer (film/shots.py) use one table.

A figure is
    (cast_id, x, ground_or_seat, scale, flags)            flags: s seated, p profile, b back, q three-quarter,
                                                                  B drawn behind the place's furniture
    (cast_id, x0, g0, scale, flags, x1, g1)               the same figure at its end position (it walks)
    ("box", x0, y0, x1, y1)                               a head that is not a rig figure (the lying form)
"""
import re

J = [("neighbour", 760, 830, .8, ""), ("imam", 1000, 838, .8, ""), ("elder_a", 1240, 830, .8, "q"),
     ("elder_b", 1480, 842, .8, "q"), ("neighbour_c", 1720, 852, .8, "q"), ("neighbour_b", 880, 915, .9, ""),
     ("jalil", 1120, 925, .9, ""), ("relative_a", 1360, 918, .9, "q"), ("relative_b", 620, 1000, 1.0, ""),
     ("relative_c", 1600, 1010, 1.0, "")]


J11 = J + [("rashed", 300, 1040, 1.1, "q")]      # the janaza of shots 01-05 and 61: Rashed at 32 (approved panels 01, 05)


JALIL = ("jalil", 1560, 832, .85, "B")


STALL = [JALIL, ("kuddus_past", 1420, 873, 1.15, "s"), ("neighbour", 1150, 1000, 1.1, ""), ("neighbour_b", 1010, 1020, 1.12, "")]


KP = "kuddus_past"


KUDDUS_HEAD_58 = ("box", 221, 650, 301, 704)


RASHED_58 = ("rashed", 960, 1000, 1.1, "")


STALL_63 = [("neighbour", 950, 1000, 1.05, "q"), ("neighbour_c", 805, 1010, 1.05, ""),
            ("rashed", 1250, 873, 1.15, "s"), ("rashed", 1250, 1030, 1.15, ""), JALIL, ("head_sir_old", 1740, 873, 1.15, "s")]


STALL_65 = [("neighbour", 640, 1010, 1.1, "b"), ("neighbour_c", 860, 1000, 1.1, ""), ("rashed", 1250, 1030, 1.15, ""),
            JALIL, ("head_sir_old", 1740, 873, 1.15, "s")]


YARD_53 = [(KP, 820, 1000, 1.0, ""), ("rashed", 1100, 1000, 1.0, "")]


FIGS = {
    # first chapter
    "01": J11, "02a": J, "02b": [("rashed", 300, 1040, 1.1, "p")],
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
    "17a": [("rahima", 420, 686, 1.0, "sp")], "17b": [("rahima", 420, 686, 1.0, "sp")],
    "17c": [("rashed_teen", 300, 985, 1.1, "q"), ("rahima", 500, 686, 1.0, "s")],
    "18a": [], "18b": [("rashed_teen", 900, 782.4, 1.1, "")],
    "19a": [], "19b": [("rashed_teen", 900, 782.4, 1.1, "")],
    "20": [("rashed_teen", 1215, 783.46, 1.0, "sB"), ("head_sir", 1690, 985, 1.0, "B")],
    "21a": [("rashed_teen", 1280, 891, 1.1, "s")],
    "21b": [("rashed_teen", 1180, 1000, 1.1, "", 640, 1000), ("rahima", 300, 686, 1.0, "s")],
    "21c": [("rashed_teen", 290, 686, 1.1, "sq"), ("rahima", 500, 686, 1.0, "s")],
    "22a": [("rashed_teen", 660, 891, 1.1, "s")], "22b": [("rashed_teen", 660, 891, 1.1, "s")],
    "23": [("rashed_teen", 900, 1000, 1.15, "b")],
    "24a": [("rashed_teen", 1300, 985, 1.05, "B")], "24b": [("rashed_teen", 1225, 838, .95, "b"), (KP, 536, 593, .45, "sq")],
    "25a": [("rashed_teen", 1150, 1010, 1.1, "q")],
    "25b": [("rashed_teen", 1180, 1000, 1.1, ""), (KP, 1520, 1000, 1.1, ""), ("nurse", 1770, 960, .95, "B")],
    "26a": [("rashed_teen", 1090, 879.2, 1.1, "s"), ("nurse", 600, 1000, .95, "B")],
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
    "33a": [(KP, 965, 935, 1.05, "q")], "33b": [(KP, 965, 935, 1.05, "q")],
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
    "55a": [("kuddus", 640, 1045, 1.2, ""), ("tailor", 1010, 1000, 1.1, "B")],
    "55b": [("kuddus", 640, 1045, 1.2, "")],
    "55c": [("kuddus", 640, 1045, 1.2, ""), ("tailor", 1010, 1000, 1.1, "B")],
    "56": [("kuddus", 640, 1045, 1.2, ""), ("tailor", 1010, 1000, 1.1, "B")],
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


DELIBERATE = {
    ("05a", "*", "end"), ("05a", "relative_a", "start"), ("05a", "elder_b", "start"),
    ("05a", "relative_c", "start"), ("05a", "neighbour_c", "start"), ("12", "neighbour", "start"),
    ("12", "neighbour_b", "start"), ("16b", "rahima", "start"), ("16b", "rashed_teen", "start"),
    ("17b", "rahima", "start"), ("21b", "rahima", "start"), ("33a", KP, "start"), ("39b", KP, "start"), ("42b", "babu", "end"), ("46a", KP, "start"), ("50a", "rashed", "start"),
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


# ---------------------------------------------------------------- the place of every sub-shot
# The plan's `**Location:**` line names the place of each timeline entry; PLACE_SUB overrides it for a sub-shot that
# uses another place. `scripts/build_shot_list.py` checks every name against the plan text.
PLACE = {
    "01": "cemetery", "02": "cemetery", "03": "cemetery", "04": "cemetery", "05": "cemetery",
    "06": "bazaar", "07": "bazaar", "08": "bazaar", "09": "bazaar", "10": "bazaar", "11": "bazaar", "12": "bazaar",
    "13": "bazaar(avoid_blue=True)", "14": "bazaar", "15": "rahima_yard", "16": "rahima_room", "17": "rahima_room",
    "18": "rahima_room", "19": "rahima_room", "20": "school_office", "21": "rahima_room(dark=True)", "22": "rahima_room",
    "23": "lane_night", "24": "school_office(dark=True)", "25": "hospital", "26": "hospital", "27": "school_office",
    "28": "school_office", "29": "school_office", "30": "school_office", "31": "school_office", "32": "school_office",
    "33": "school_office", "34": "lane", "35": "bazaar", "36": "kuddus_yard", "37": "kuddus_yard", "38": "kuddus_yard",
    "39": "kuddus_yard", "40": "kuddus_yard", "41a": "kuddus_veranda", "41b": "kuddus_veranda", "42": "kuddus_veranda",
    "43": "kuddus_veranda", "44": "kuddus_doorway", "45": "bus_stand", "46": "kuddus_veranda", "47": "kuddus_veranda",
    "48": "kuddus_veranda", "49": "kuddus_veranda", "50": "kuddus_veranda", "51": "lane", "52": "school_office",
    "53": "kuddus_yard", "54": "bazaar", "55": "tailor", "56": "tailor", "57": "kuddus_veranda", "58": "kuddus_veranda",
    "59": "kuddus_yard", "60": "kuddus_veranda", "61": "cemetery", "62": "bazaar", "63": "bazaar", "64": "bazaar",
    "65": "bazaar", "66": "kuddus_yard", "67": "doctor_desk", "68": "doctor_desk",
    "69": "kuddus_doorway(furnished=True)", "70": "kuddus_front",
}
PLACE_SUB = {
    "18a": "doctor_desk", "24b": "school_window", "34b": "doctor_desk", "34d": "school_office",
    "36a": "kuddus_doorway(furnished=True)", "40a": "doctor_desk", "45a": "bazaar(avoid_blue=True)",
    "45b": "relative_yard", "48b": "bus_stand", "51b": "workshop", "51c": "city_room",
    "66b": "kuddus_doorway(furnished=True)", "68b": "kuddus_doorway(furnished=True)",
}
WINDOW = {"24b"}   # the figures are drawn inside the window view of `school_window` (as in approved panel 24b)

# The lying form (`props.bed_form`) of the sub-shots whose plan has a figure lying down. `skin` and `hair` are cast
# ids; the renderer resolves them to the approved colours.
BED = {
    # Rahima on the bed of `rahima_room` (the bed is drawn 177-576, its top at y 686; the room's quilt is #aa5460)
    "21a": dict(x=376, y=686, w=400, col="#aa5460", veil="#657653", skin="rahima"),
    "22a": dict(x=376, y=686, w=400, col="#aa5460", veil="#657653", skin="rahima"),
    "22b": dict(x=376, y=686, w=400, col="#aa5460", veil="#657653", skin="rahima"),
    # Rahima on the hospital bed (as in approved panels 25a, 26a, 26b)
    "26a": dict(x=633, y=830, w=430, veil="#657653", skin="rahima", awake=True),
    "26b": dict(x=633, y=830, w=430, veil="#657653", skin="rahima"),
    # the wife on the veranda cot (168-688, top y 704), the form of approved panel 58 with her veil
    "46a": dict(x=430, y=704, w=430, col="#8d4a61", veil="#657653", skin="rahima"),
    "46b": dict(x=430, y=704, w=430, col="#8d4a61", veil="#657653", skin="rahima"),
    "47a": dict(x=430, y=704, w=430, col="#8d4a61", veil="#657653", skin="rahima"),
    "47b": dict(x=430, y=704, w=430, col="#8d4a61", veil="#657653", skin="rahima"),
    "47c": dict(x=430, y=704, w=430, col="#8d4a61", veil="#657653", skin="rahima"),
    # Kuddus on the same cot (approved panel 58)
    "57a": dict(x=430, y=704, w=430, col="#8d4a61", veil=None, skin="kuddus", hair="kuddus"),
    "57b": dict(x=430, y=704, w=430, col="#8d4a61", veil=None, skin="kuddus", hair="kuddus"),
    "58a": dict(x=430, y=704, w=430, col="#8d4a61", veil=None, skin="kuddus", hair="kuddus"),
    "58b": dict(x=430, y=704, w=430, col="#8d4a61", veil=None, skin="kuddus", hair="kuddus"),
}


def place_tuple(spec):
    """`"bazaar(avoid_blue=True)"` -> `("bazaar", True)`; `"cemetery"` -> `"cemetery"` (what film.stage expects)."""
    m = re.fullmatch(r"([a-z_]+)\((\w+)=(True|False)\)", spec)
    if not m:
        assert re.fullmatch(r"[a-z_]+", spec), spec
        return spec
    return (m.group(1), m.group(3) == "True")


def entry_key(shot):
    """The timeline entry's label: `41a` and `41b` are the two halves of shot 41."""
    if shot["shot"] == 41:
        return "41a" if shot["start_frame"] == 12961 else "41b"
    return "%02d" % shot["shot"]


def parse_subshots(text, timing):
    """Every sub-shot of the plan with its frames and camera, in timeline order.

    A sub-shot starts at the first frame number in its clause of the `**Camera:**` line and ends where the next
    sub-shot starts (the entry's end for the last one). A move runs over the `over fA-B` range of its clause (the
    camera reaches the end tuple on frame B), or over the whole sub-shot when the clause gives no range (it reaches
    the end tuple on the sub-shot's last frame). A clause that carries two labels (`64a/64b`) is one take: each label
    gets its own dict with the same frames and camera.

    Each dict: entry, label, labels (the labels of its clause), start, end, cam, cam_end (or None), move (start, end)
    or None.
    """
    T = {entry_key(s): s for s in timing["shots"]}
    out = []
    for block in re.split(r"(?=^### )", text, flags=re.M):
        m = re.match(r"### (\d{2}[ab]?) ", block)
        if not m:
            continue
        entry = m.group(1)
        cam = re.search(r"- \*\*Camera:\*\*\s*(.*?)(?=\n- \*\*|\n\n|\n### |\Z)", block, re.S)
        body = " ".join(cam.group(1).split())
        clauses = []
        lead = LEADING.match(body)
        pos = 0
        if lead:
            clauses.append(([entry], tuple(float(v) for v in lead.groups()[:3]),
                            tuple(float(v) for v in lead.groups()[3:]) if lead.group(4) else None, body[lead.end():]))
            pos = lead.end()
        for mm in LABELLED.finditer(body, pos):
            nxt = LABELLED.search(body, mm.end())
            labels = [mm.group(1)] + ([mm.group(2)] if mm.group(2) else [])
            clauses.append((labels, tuple(float(v) for v in mm.groups()[2:5]),
                            tuple(float(v) for v in mm.groups()[5:8]) if mm.group(6) else None,
                            body[mm.end(): nxt.start() if nxt else len(body)]))
        e0, e1 = T[entry]["start_frame"], T[entry]["end_frame"]
        starts = []
        for i, (_labels, _s, _e, clause) in enumerate(clauses):
            f = re.search(r"f(\d+)", clause)
            starts.append(int(f.group(1)) if f else (e0 if i == 0 else None))
        for i, (labels, s, e, clause) in enumerate(clauses):
            if starts[i] is None or (i == 0 and starts[i] != e0) or (i and starts[i] <= starts[i - 1]):
                raise ValueError(f"{labels[0]}: cannot read the sub-shot's start frame from the plan")
            end = starts[i + 1] if i + 1 < len(clauses) else e1
            move = None
            if e is not None:
                over = re.search(r"\bover f(\d+)–(\d+)", clause)
                move = (int(over.group(1)), int(over.group(2))) if over else (starts[i], max(starts[i] + 1, end - 1))
                if not (starts[i] <= move[0] < move[1] <= end):
                    raise ValueError(f"{labels[0]}: the move {move} is outside the sub-shot {starts[i]}-{end}")
            for label in labels:
                out.append(dict(entry=entry, label=label, labels=labels, start=starts[i], end=end, cam=s, cam_end=e,
                                move=move))
    out.sort(key=lambda s: (s["start"], s["label"]))
    return out
