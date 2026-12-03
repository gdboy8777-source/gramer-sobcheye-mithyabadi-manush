#!/usr/bin/env python3
"""Render the Stage 4 character design pack into approvals/character_designs/.

Every figure is drawn by the pinned library runtime through film/cast.py (baseline characters
unchanged, variants as costume templates with their own manifest entries). The pack is a
proposal for the character gate; nothing in it is approved until the owner says so.

Usage: FILM_LIBRARY_DIR=/path/to/library python scripts/make_character_pack.py
"""
import json
import sys
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from film import cast as K  # noqa: E402
import cairosvg  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import presentation as P  # noqa: E402
from audited_face_v4 import EXPRESSIONS  # noqa: E402

assert len(EXPRESSIONS) == 36 and len(K.STORY_EXPRESSIONS) + len(K.OPEN_MOUTH) == 36
assert not set(K.STORY_EXPRESSIONS) & set(K.OPEN_MOUTH)

OUT = ROOT / "approvals" / "character_designs"
W, H = 1920, 1080
EXPR = dict(EXPRESSIONS)
VIEWS = [("front", "সামনে", "front"), ("threequarter", "তিন-চতুর্থাংশ", "three-quarter"),
         ("profile", "পাশ", "profile"), ("back", "পেছনে", "back")]
REF_CM = 160.0                       # the adult model height, in centimetres, used as the scale reference
UNITS_PER_CM = 461 / REF_CM          # head top (about y=100) to sole (y=561) in model units
FIG_VB = "0 0 440 640"
FIG_CROP = (0, 80, 440, 580)         # the model box that contains every figure
HEAD_VB = "120 70 200 226"
FOOT = ("Stage 4 character design pack · proposal for approval · flat SVG, 2.5-unit ink outline, no texture or gradient · "
        "library pinned at f18932276c54f8bb309ad5c3da8f4ca8572ce236")


def rel(vid):
    """Relative scene scale that gives this figure its nominal height next to a 160 cm adult."""
    e = K.CAST[vid]
    return e["cm"] / (REF_CM * e.get("body_scale", (1, 1))[1])


def render(frag, w, h, vb):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb}">'
           f'<g stroke="{K.INK}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">{frag}</g></svg>')
    return Image.open(BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert("RGBA")


class Page:
    def __init__(self, title, meta):
        self.im = Image.new("RGB", (W, H), P.CREAM)
        self.d = ImageDraw.Draw(self.im)
        P.chrome(self.d, title, meta, FOOT)

    def text(self, x, y, s, size=18, bold=False, col=P.INK, latin=False, anchor="la"):
        self.d.text((x, y), s, font=P.L(size) if latin else P.B(size, bold), fill=col, anchor=anchor)

    def width(self, s, size=18, bold=False, latin=False):
        return self.d.textlength(s, font=P.L(size) if latin else P.B(size, bold))

    def section(self, x, y, title, note=""):
        self.text(x, y, title, 22, True)
        w = self.width(title, 22, True)
        self.d.line((x + w + 14, y + 16, W - 40, y + 16), fill=P.META, width=2)
        if note:
            self.text(W - 40, y + 2, note, 15, col=P.GREY, anchor="ra")

    def figure(self, vid, cx, ground, view="front", emotion="neutral", px_per_cm=2.45):
        k = px_per_cm / UNITS_PER_CM
        im = render(K.figure(vid, view, emotion), round(440 * k), round(640 * k), FIG_VB).crop(
            tuple(round(v * k) for v in FIG_CROP))
        self.im.paste(im, (round(cx - 220 * k), round(ground - 19 * k - im.height)), im)

    def actor(self, vid, cx, ground, pose="rest", emotion="neutral", view="front", px_per_cm=2.45, look=0, nod=0):
        k = px_per_cm / UNITS_PER_CM
        frag = K.actor(vid, 220, ground=569, scale=1.0, poses=K.A.POSES[pose], emotion=emotion, view=view, look=look, nod=nod)
        im = render(frag, round(440 * k), round(640 * k), FIG_VB).crop(tuple(round(v * k) for v in FIG_CROP))
        self.im.paste(im, (round(cx - 220 * k), round(ground - 19 * k - im.height)), im)

    def head(self, vid, x, y, view="front", emotion="neutral", s=0.72):
        im = render(K.head_only(vid, view, emotion), round(200 * s), round(226 * s), HEAD_VB)
        self.im.paste(im, (round(x), round(y)), im)
        return im.size

    def notes(self, x, y, w, lines, title="Design notes", size=16, lead=26):
        h = 44 + sum(lead * len(P.wrap(self.d, t, P.B(size), w - 36)) + 6 for t in lines)
        self.d.rounded_rectangle((x, y, x + w, y + h), 14, fill=P.CREAM2, outline=P.META, width=2)
        self.text(x + 18, y + 12, title, 19, True)
        yy = y + 46
        for t in lines:
            for ln in P.wrap(self.d, t, P.B(size), w - 36):
                self.text(x + 18, yy, ln, size)
                yy += lead
            yy += 6
        return h

    def palette(self, x, y, vid, cols=2):
        for i, (name, hexv) in enumerate(K.palette(vid)):
            cx, cy = x + (i % cols) * 158, y + (i // cols) * 54
            self.d.rounded_rectangle((cx, cy, cx + 42, cy + 42), 8, fill=hexv, outline=P.INK, width=2)
            self.text(cx + 52, cy + 1, name, 14, col=P.GREY)
            self.text(cx + 52, cy + 20, hexv, 14, latin=True)

    def save(self, name):
        OUT.mkdir(parents=True, exist_ok=True)
        self.im.save(OUT / name, optimize=True)
        return name


def turnaround(pg, vids, x, y, cell, px_per_cm, ground):
    """One row: for each figure its four native views, with the view names under the first figure."""
    for f, vid in enumerate(vids):
        for i, (view, bn, en) in enumerate(VIEWS):
            cx = x + (f * 4 + i + 0.5) * cell
            pg.figure(vid, cx, ground, view, "neutral", px_per_cm)
            if f == 0:
                pg.text(cx, ground + 8, bn, 15, anchor="ma")
                pg.text(cx, ground + 28, en, 12, col=P.GREY, latin=True, anchor="ma")
        if len(vids) > 1:
            pg.text(x + f * 4 * cell + 6, y, K.CAST[vid]["dn"], 18, True)


def expressions(pg, vid, ids, x, y, cell=150, s=0.68):
    assert all(K.closed_mouth(e) for e in ids), [e for e in ids if not K.closed_mouth(e)]
    for i, e in enumerate(ids):
        cx = x + i * cell
        pg.head(vid, cx, y, "front", e, s)
        pg.text(cx + cell / 2, y + 226 * s + 2, EXPR[e], 14, anchor="ma")
        pg.text(cx + cell / 2, y + 226 * s + 22, e, 12, col=P.GREY, latin=True, anchor="ma")


def poses(pg, items, x, y, cell, px_per_cm, ground):
    assert all(K.closed_mouth(it[2]) for it in items), [it[2] for it in items if not K.closed_mouth(it[2])]
    for i, it in enumerate(items):
        vid, pose, emo, view, cap = it[:5]
        cx = x + (i + 0.5) * cell
        if pose == "static":
            pg.figure(vid, cx, ground, view, emo, px_per_cm)
        else:
            pg.actor(vid, cx, ground, pose, emo, view, px_per_cm)
        pg.text(cx, ground + 8, cap, 15, anchor="ma")
        pg.text(cx, ground + 30, f"{pose} · {emo} · {view}", 12, col=P.GREY, latin=True, anchor="ma")


SHEETS = [
    dict(file="01_kuddus.png", title="কুদ্দুস চাচা — Kuddus Chacha", figs=["kuddus", "kuddus_past"], px=2.05, cell=196,
         expr=("kuddus", ["neutral", "smile", "proud", "thinking", "sad", "held_tears", "guilty", "tired", "relief",
                          "worried", "determined", "hurt"]),
         poses=[("kuddus", "rest", "neutral", "front", "একা — চোখ নিচে, হাত স্থির"),
                ("kuddus", "point", "smile", "threequarter", "গল্প বলা — তর্জনীর ইশারা"),
                ("kuddus", "open", "proud", "front", "মিথ্যা বলা — আত্মবিশ্বাস"),
                ("kuddus", "think", "sad", "threequarter", "বাবুর স্মৃতি — দৃষ্টি দূরে"),
                ("kuddus", "heart", "tired", "front", "শেষ বয়স — কম gesture"),
                ("kuddus_past", "cross", "annoyed", "front", "থাপ্পড়ের আগে — রাগ"),
                ("kuddus_past", "apology", "guilty", "threequarter", "বাবুকে ফেরানোর চেষ্টা")],
         extra=["The flashback (about fifteen years earlier, with Babu) uses the same face, glasses and hairline with darker hair "
                "on the shirt-and-lungi template, so the two times cannot be confused.",
                "Kuddus's shirt in the flashback is olive, never blue: blue is reserved for Babu's shirt."]),
    dict(file="02_rashed.png", title="রাশেদ — Rashed", figs=["rashed_teen", "rashed"], px=2.05, cell=196,
         expr=("rashed", ["neutral", "worried", "guilty", "held_tears", "sad", "thinking", "determined", "shy",
                          "relief", "touched", "hurt", "embarrassed"]),
         poses=[("rashed_teen", "rest", "worried", "front", "চোখ নিচে, হাত শরীরের কাছে"),
                ("rashed_teen", "think", "guilty", "threequarter", "অপরাধের আগে hesitation"),
                ("rashed_teen", "heart", "held_tears", "front", "মায়ের হাতের দিকে"),
                ("rashed_teen", "apology", "sad", "threequarter", "স্বীকারোক্তি — আট হাজার"),
                ("rashed", "rest", "neutral", "front", "স্থির দৃষ্টি, কম gesture"),
                ("rashed", "heart", "touched", "front", "ঋণবোধ — চোখ নামানো"),
                ("rashed", "open", "determined", "threequarter", "দাঁড়িয়ে স্বীকার")],
         extra=["At 17 he is the same face in a school uniform (white shirt, navy trousers). The washed school shirt seen in "
                "shot 26 is this white shirt.",
                "He and Babu both wear a school-age look; they are told apart by head shape, skin, height and the blue shirt."]),
    dict(file="03_rahima.png", title="রহিমা — Rahima", figs=["rahima"], px=2.45, cell=246,
         expr=("rahima", ["neutral", "affection", "smile", "worried", "tired", "sad", "held_tears", "relief", "touched",
                          "guilty", "shy", "hurt"]),
         poses=[("rahima", "rest", "affection", "front", "ছেলের দিকে তাকানো"),
                ("rahima", "heart", "smile", "front", "খাবার এগিয়ে দেওয়া"),
                ("rahima", "apology", "worried", "front", "অসুস্থতা লুকানো"),
                ("rahima", "think", "tired", "threequarter", "ক্লান্তি"),
                ("rahima", "heart", "relief", "threequarter", "স্বস্তি")],
         extra=["Floor sitting is supported for Amena only, which suits the mat scenes (shots 15–16).",
                "Lying in bed is not one of the runtime's poses: shots 21, 22, 25 and 26 need a propped-up bed pose or a hand-only "
                "framing. This is a runtime limit to settle at the key-scene gate."]),
    dict(file="04_babu.png", title="বাবু — Babu", figs=["babu", "babu_adult"], px=2.05, cell=196,
         expr=("babu", ["neutral", "worried", "held_tears", "hurt", "sad", "determined", "shy", "guilty", "embarrassed",
                        "touched", "relief", "thinking"]),
         poses=[("babu", "rest", "neutral", "front", "খাতা নিয়ে বসা"),
                ("babu", "startle", "worried", "front", "থাপ্পড়ের পর"),
                ("babu", "apology", "guilty", "threequarter", "সত্য বলার চেষ্টা"),
                ("babu", "cross", "hurt", "front", "অপমানের পর নীরবতা"),
                ("babu", "static", "determined", "back", "বাড়ি ছাড়া — পেছন থেকে"),
                ("babu_adult", "static", "neutral", "back", "বাসস্ট্যান্ডে — মুখ দেখা যাবে না")],
         extra=["The storyboard allows rakib_child only if it reads as a class-7 boy. It reads as a small child, so Babu is a "
                "new adolescent variant: a 0.88 body with a slightly smaller head, square face, short hair.",
                "He wears the blue shirt Kuddus keeps for him. The shirt prop must use the same blue (#3f78a8)."]),
    dict(file="05_halima.png", title="হালিমা খালা — Halima Khala", figs=["halima"], px=2.45, cell=246,
         expr=("halima", ["neutral", "sad", "worried", "affection", "tired", "relief", "touched", "thinking", "shy", "smile",
                          "guilty", "hurt"]),
         poses=[("halima", "rest", "neutral", "front", "উঠানে দাঁড়ানো"),
                ("halima", "heart", "worried", "front", "রাশেদের দিকে তাকানো"),
                ("halima", "think", "sad", "threequarter", "কুদ্দুসের কথা মনে"),
                ("halima", "open", "affection", "front", "সান্ত্বনা"),
                ("halima", "rest", "tired", "profile", "বয়সের ভার")],
         extra=["Grey hair under the veil, an off-white sari with a maroon border and a muted brown blouse set her apart from "
                "Rahima (green sari).",
                "Change request: if you prefer Shiuli in this role, say so and the pack will show that option."]),
    dict(file="06_jalil.png", title="জলিল — Jalil", figs=["jalil"], px=2.45, cell=246,
         expr=("jalil", ["neutral", "smile", "curious", "suspicious", "annoyed", "worried", "sad", "disbelief", "thinking",
                         "proud", "embarrassed", "relief"]),
         poses=[("jalil", "rest", "smile", "front", "কাউন্টারের পেছনে"),
                ("jalil", "open", "proud", "threequarter", "ঠাট্টা"),
                ("jalil", "think", "curious", "front", "প্রশ্ন"),
                ("jalil", "cross", "suspicious", "front", "সন্দেহ"),
                ("jalil", "rest", "sad", "threequarter", "শেষ দৃশ্য — হাসি নেই")],
         extra=["He is the only other man in a lungi besides Kuddus's flashback look, and the two differ in face, glasses and colour.",
                "The lungi does not move with the legs when he walks; keep him behind the counter or seated."]),
    dict(file="07_head_sir.png", title="হেড স্যার — Head Sir", figs=["head_sir", "head_sir_old"], px=2.05, cell=196,
         expr=("head_sir", ["neutral", "suspicious", "disbelief", "annoyed", "thinking", "worried", "sad", "tired", "relief",
                            "determined", "guilty", "hurt"]),
         poses=[("head_sir", "rest", "neutral", "front", "অফিসে"),
                ("head_sir", "point", "suspicious", "threequarter", "প্রশ্ন"),
                ("head_sir", "open", "disbelief", "front", "আপনি?"),
                ("head_sir", "think", "thinking", "front", "খাতার দিকে তাকানো"),
                ("head_sir_old", "rest", "sad", "front", "চায়ের দোকানে — মাথা নিচু")],
         extra=["He appears in the school years and, fifteen years later, on the bench at the tea shop; the later figure has "
                "grey hair and age lines.",
                "Change request: if you want him in a panjabi, the pack will show that option."]),
]


def sheet(spec):
    pg = Page(spec["title"], "Stage 4 · character gate · proposal")
    vids = spec["figs"]
    px, cell = (1.7, 172) if len(vids) > 1 else (1.9, 236)
    y = 78
    pg.section(40, y, "Turnaround — সামনে / তিন-চতুর্থাংশ / পাশ / পেছনে", "native static angles; no body rotation is implied")
    ground = y + 56 + 166 * px + 8
    turnaround(pg, vids, 40, y + 28, cell, px, ground)
    nx = 40 + 4 * len(vids) * cell + 20
    nw = W - 40 - nx
    base = [K.CAST[v]["vid"] for v in vids if not K.CAST[v]["variant"]]
    lines = [f"Template: {', '.join(sorted({K.CAST[v]['tpl'] for v in vids}))} baseline costume(s) from the pinned library"
             + (f"; {', '.join(base)} {'is' if len(base) == 1 else 'are'} the baseline itself, unchanged." if base else ".")]
    lines += [K.CAST[v]["note"] for v in vids if K.CAST[v].get("note") and K.CAST[v]["variant"]]
    lines += spec["extra"]
    lines.append("Height: " + ", ".join(f"{K.CAST[v]['dn']} {K.CAST[v]['cm']} cm" for v in vids) +
                 f" (scene scale ×{', '.join(f'{rel(v):.3f}' for v in vids)} against a {REF_CM:.0f} cm adult).")
    pg.notes(nx, y + 26, nw, lines, size=14 if len(vids) > 1 else 16, lead=20 if len(vids) > 1 else 25)
    y1 = ground + 52
    pg.section(40, y1, "Expressions — front (the 23 closed-mouth library expressions used in the film)")
    expressions(pg, spec["expr"][0], spec["expr"][1], 40, y1 + 30, 150, 0.62)
    two = len(vids) > 1
    ppx = 1.45 if two else 1.36
    y2 = y1 + 30 + 226 * 0.62 + (48 if two else 44)
    pg.section(40, y2, "Poses — acting intentions (runtime arm poses; frontal body, native head view)")
    n = len(spec["poses"])
    pcell = min(250, (W - 80 - 330) / n)
    poses(pg, spec["poses"], 40, y2 + 26, pcell, ppx, y2 + 30 + 166 * ppx + 8)
    pg.palette(W - 40 - 316, y2 + 40, vids[0])
    return pg.save(spec["file"])


def overview():
    pg = Page("কাস্ট পরিচিতি — Cast overview", "Stage 4 · character gate · proposal · 25 figures")
    pg.section(40, 82, "Principal cast", "heights are the library's nominal centimetres, drawn to one scale")
    ids = [v for v in K.CAST if K.CAST[v]["group"] == "principal"]
    cell, g = (W - 80) / len(ids), 470
    for i, vid in enumerate(ids):
        cx = 40 + (i + 0.5) * cell
        pg.figure(vid, cx, g, "front", "neutral", 1.95)
        e = K.CAST[vid]
        pg.text(cx, g + 10, e["dn"], 19, True, anchor="ma")
        pg.text(cx, g + 38, e["short"], 14, col=P.GREY, latin=True, anchor="ma")
        tag = "variant" if e["variant"] else "baseline"
        pg.text(cx, g + 58, f"{vid} · {e['cm']} cm · {tag}", 12, col=P.RED if e["variant"] else P.GREY, latin=True, anchor="ma")
    pg.section(40, 566, "Supporting cast and the crowd", "same scale, smaller")
    ids = [v for v in K.CAST if K.CAST[v]["group"] != "principal"]
    cell, g = (W - 80) / len(ids), 800
    for i, vid in enumerate(ids):
        cx = 40 + (i + 0.5) * cell
        pg.figure(vid, cx, g, "front", "neutral", 1.15)
        e = K.CAST[vid]
        pg.text(cx, g + 8, e["dn"], 14, True, anchor="ma")
        pg.text(cx, g + 28, e["short"], 11, col=P.GREY, latin=True, anchor="ma")
        pg.text(cx, g + 44, vid, 11, col=P.RED, latin=True, anchor="ma")
    pg.text(40, 872, "Red id = new variant for this film (a baseline costume template with its own colours, hair, face flags or "
                     "body scale). Grey id = the baseline character, unchanged.", 16, col=P.GREY)
    pg.text(40, 902, "Baselines used unchanged: করিম (Kuddus), রাকিব (Rashed), আমেনা (Rahima), আনোয়ার (Jalil). "
                     "Baselines not used: মিতু, শিউলি, পিউ, ছোট মিতু, ছোট রাকিব.", 16, col=P.GREY)
    pg.text(40, 932, "The baseline library is locked; every variant lives in this production (film/cast.py) and is drawn by the "
                     "pinned runtime.", 16, col=P.GREY)
    pg.text(40, 962, "Scene scale: each figure is drawn at its nominal height by a per-character scale in the scene plan "
                     "(the factor is listed on every sheet and in cast.json).", 16, col=P.GREY)
    return pg.save("00_cast_overview.png")


def janaza():
    pg = Page("জানাজায় এগারো জন — The eleven at the janaza", "Stage 4 · character gate · proposal · shots 1 and 61")
    pg.section(40, 82, "Exactly eleven attendees, each a different figure", "Rashed is one of the four relatives; he stands a little apart")
    back = ["imam", "elder_a", "elder_b", "neighbour", "neighbour_b", "neighbour_c"]
    front = ["relative_a", "relative_b", "relative_c", "jalil", "rashed"]
    for row, (ids, g, x0, dx) in enumerate(((back, 372, 330, 210), (front, 660, 360, 230))):
        for i, vid in enumerate(ids):
            cx = x0 + i * dx + (34 if row and vid == "rashed" else 0)
            pg.figure(vid, cx, g, "front", "sad" if vid != "rashed" else "held_tears", 1.45)
            e = K.CAST[vid]
            pg.text(cx, g + 10, e["dn"], 18, True, anchor="ma")
            pg.text(cx, g + 36, e["short"], 13, col=P.GREY, latin=True, anchor="ma")
            pg.text(cx, g + 54, vid, 12, col=P.RED, latin=True, anchor="ma")
    pg.notes(40, 748, W - 80, [
        "The narration counts them: one imam, three neighbours, two mosque elders, Jalil the tea-shop keeper, and four relatives "
        "(S003). The storyboard asks for exactly eleven in both cemetery shots, each in a separate position and never in one line.",
        "Continuity: shots 1 and 61 use the same eleven figures in the same positions; shot 61 leaves more empty ground. "
        "This sheet lines them up only so each one can be identified.",
        "The crowd figures are recolours of the baseline costumes (shirt, lungi or trousers) with different skin, hair and "
        "moustache. They are not seen closer than a medium shot."], "Continuity notes")
    return pg.save("08_crowd_janaza.png")


def supporting():
    pg = Page("সহযোগী চরিত্র — Supporting cast", "Stage 4 · character gate · proposal")
    pg.section(40, 82, "Front and profile", "each figure is a baseline costume template with this film's colours and face flags")
    ids = ["imam", "elder_a", "elder_b", "nurse", "tailor", "buyer", "neighbour", "teacher_f", "villager_f"]
    cell, g = (W - 80) / len(ids), 560
    for i, vid in enumerate(ids):
        cx = 40 + (i + 0.5) * cell
        pg.figure(vid, cx - 48, g, "front", "neutral", 2.2)
        pg.figure(vid, cx + 52, g, "profile", "neutral", 2.2)
        e = K.CAST[vid]
        pg.text(cx, g + 10, e["dn"], 18, True, anchor="ma")
        pg.text(cx, g + 36, e["short"], 13, col=P.GREY, latin=True, anchor="ma")
        pg.text(cx, g + 54, f"{vid} · {e['tpl']} costume", 12, col=P.RED, latin=True, anchor="ma")
    pg.notes(40, 660, W - 80, [
        "New drawing code in this production: a beard (front, three-quarter, profile) and a tupi (all four views). Everything "
        "else is the library's own head, hair and costume geometry.",
        "The imam and the two mosque elders are the only bearded figures. The nurse is the only figure in white.",
        "The doctor appears as hands only (shots 18 and 25) and Kuddus's wife as a hand on the sheet (shots 46 and 47); "
        "neither is a full character.",
        "The tailor, the land buyer and the neighbour at the door each appear in one shot."], "Notes")
    return pg.save("09_supporting.png")


def heights():
    pg = Page("উচ্চতার তুলনা — Height comparison", "Stage 4 · character gate · proposal")
    pg.section(40, 82, "Characters against a centimetre scale", "scene scale = the factor under each figure × the shot's base scale")
    ids = ["kuddus", "kuddus_past", "rashed_teen", "rashed", "rahima", "babu", "halima", "jalil", "head_sir", "imam", "nurse"]
    ppc, g, x0 = 2.25, 800, 150
    for cm in range(100, 181, 10):
        y = g - cm * ppc
        pg.d.line((x0 - 30, y, W - 240, y), fill=P.META if cm % 50 else P.GREY, width=1 if cm % 50 else 2)
        pg.text(x0 - 40, y, f"{cm}", 14, col=P.GREY, latin=True, anchor="rm")
    pg.text(x0 - 40, g - 190 * ppc, "cm", 14, col=P.GREY, latin=True, anchor="rm")
    cell = (W - 40 - 200 - x0) / len(ids)
    for i, vid in enumerate(ids):
        cx = x0 + (i + 0.5) * cell
        pg.figure(vid, cx, g, "front", "neutral", ppc)
        e = K.CAST[vid]
        pg.text(cx, g + 10, e["dn"], 16, True, anchor="ma")
        pg.text(cx, g + 32, f"{e['cm']} cm · ×{rel(vid):.3f}", 12, col=P.GREY, latin=True, anchor="ma")
    # the library's own prop drawings at the same centimetre scale, in a side column (cup about 8 cm, kettle about 20 cm)
    try:
        import stage_primitives as E
        x = W - 40 - 150
        pg.text(x, 150, "Props at this scale", 18, True, anchor="ma")
        pg.text(x, 176, "library cup and kettle;", 13, col=P.GREY, anchor="ma")
        pg.text(x, 196, "others are set per shot", 13, col=P.GREY, anchor="ma")
        for j, (frag, cm, name) in enumerate(((E.kettle(0, 0), 20, "কেটলি"), (E.cup(0, 0), 8, "চায়ের কাপ"))):
            s = cm * ppc / (50 if j == 0 else 56)
            im = render(frag, 200, 200, "-100 -100 200 200").resize((round(200 * s), round(200 * s)), Image.LANCZOS)
            yb = 380 + j * 190
            pg.im.paste(im, (round(x - 100 * s), round(yb - 100 * s)), im)
            pg.text(x, yb + 62, f"{name} ~{cm} cm", 15, True, anchor="ma")
            pg.text(x, yb + 84, "(proposed)", 12, col=P.GREY, latin=True, anchor="ma")
    except Exception as exc:  # props are optional: the module needs the library's shaping dependencies
        pg.text(x0, g + 60, f"Props not drawn ({type(exc).__name__}); prop scale is set per shot at the key-scene gate.", 14, col=P.RED)
    pg.notes(40, 926, W - 80, [
        "The library draws every adult at one model height; the centimetres are its manifest values. This film realises them "
        "with a per-character scene scale (the factor under each figure), so Kuddus is shorter than Jalil and Babu is clearly a boy.",
        "Babu's shortness is built into his model (0.88 body, slightly smaller head), so his factor is about 1.0."], "How to read this")
    return pg.save("10_height_chart.png")


def readme(files):
    rows = []
    for vid, e in K.CAST.items():
        status = f"variant on `{e['tpl']}`" if e["variant"] else "baseline, unchanged"
        rows.append(f"| `{vid}` | {e['dn']} | {e['en']} | {e['cm']} | {status} | {e.get('note', '')} |")
    md = f"""# Character design pack — Stage 4 gate

Generated by `scripts/make_character_pack.py` from `film/cast.py` and the pinned library runtime
(`f18932276c54f8bb309ad5c3da8f4ca8572ce236`). **Proposal for approval — not approved.**

## Sheets

| File | What it shows |
|---|---|
{chr(10).join(f"| `{f}` | " + d for f, d in files)}

## Casting

| id | নাম | Role | cm | Source | Note |
|---|---|---|---|---|---|
{chr(10).join(rows)}

## Decisions this pack asks for

1. **Kuddus** — the storyboard casts him on the Karim baseline (grey hair, glasses, cream panjabi). The flashback figure
   (`kuddus_past`) keeps the face, glasses and hairline with darker hair on the shirt-and-lungi template. Approve, or keep
   one look for both times?
2. **Rashed** — Rakib baseline at 32; the same face in a school uniform at 17 (`rashed_teen`). Approve?
3. **Babu** — `rakib_child` reads as a small child, so the storyboard's test sends him to a new adolescent variant
   (`babu`). He wears the blue shirt Kuddus later keeps. Approve?
4. **Halima Khala** — a new elderly variant (`halima`) is proposed instead of Shiuli, who reads as a young woman and needs
   costume and role approval first. Approve, or show Shiuli in the role?
5. **Head Sir** — not cast by the storyboard; proposed on the Mahbub costume with glasses, in a school-years and a
   present-day look. Approve, or a panjabi?
6. **Jalil** — the Anwar baseline, unchanged. Approve?
7. **The eleven at the janaza** — eleven distinct figures, Rashed among the relatives. Approve?

## What is not solved here

- Lying in bed is not a runtime pose (Rahima in shots 21, 22, 25, 26).
- Walking away from the camera is not solved by the runtime (shots 23, 44, 70); the static back view exists, a back-view
  walk does not.
- The lungi does not follow the legs when a figure walks (Jalil, Kuddus in the flashback).
- Sari and pallu adjustment is not solved (Rahima, Halima).
- Prop scale is proposed on the height sheet and is set per shot at the key-scene gate.

## Rules kept

- The baseline library is not edited. Variants are costume templates with their own manifest entries, plus beard and tupi
  drawing code in `film/cast.py`.
- Flat colours, black pupils only, skin-colour eyelids, no neck, no iris or highlight, no texture, gradient or boiling.
- Every mouth is closed: the film has one narrator and no lip-sync. The film's set is the {len(K.STORY_EXPRESSIONS)} closed-mouth
  library expressions: {", ".join(f"`{e}`" for e in K.STORY_EXPRESSIONS)}.
  Excluded because they draw an open mouth or teeth: {", ".join(f"`{e}`" for e in K.OPEN_MOUTH)}.
"""
    (OUT / "README.md").write_text(md, encoding="utf-8")
    data = {vid: dict(dn=e["dn"], en=e["en"], template=e["tpl"], cm=e["cm"], scene_scale=round(rel(vid), 4),
                      group=e["group"], note=e.get("note", ""), palette=K.palette(vid)) for vid, e in K.CAST.items()}
    (OUT / "cast.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    files = [("00_cast_overview.png", "all 25 figures at one scale, with baseline/variant tags"),
             ("01_kuddus.png", "Kuddus: present and flashback turnarounds, story expressions, poses"),
             ("02_rashed.png", "Rashed at 17 and at 32"),
             ("03_rahima.png", "Rahima (Amena baseline)"),
             ("04_babu.png", "Babu as a class-7 boy, and his adult back view"),
             ("05_halima.png", "Halima Khala, proposed elderly variant"),
             ("06_jalil.png", "Jalil (Anwar baseline)"),
             ("07_head_sir.png", "Head Sir: school years and present"),
             ("08_crowd_janaza.png", "the eleven attendees of shots 1 and 61"),
             ("09_supporting.png", "imam, mosque elders, nurse, tailor, buyer, neighbour, teacher, village woman"),
             ("10_height_chart.png", "heights against a centimetre scale, with cup and kettle")]
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()
    made = [overview()] + [sheet(s) for s in SHEETS] + [janaza(), supporting(), heights()]
    readme(files)
    print("character pack:", len(made), "sheets ->", OUT)
    for f in sorted(OUT.iterdir()):
        print(f"  {f.name:28s} {f.stat().st_size:>8d} B")


if __name__ == "__main__":
    main()
