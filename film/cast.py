"""This film's cast: the pinned baseline characters plus the variants this story needs.

Every figure is drawn by the pinned library runtime (vendor/library/src, or FILM_LIBRARY_DIR/src).
A variant is a baseline "template" costume drawn with its own manifest entry (colours, hair,
face flags, body scale) plus optional beard and tupi. The baseline is never edited.

Variant ids are the `character` ids used in scene plans.
"""
import math
import os
import inspect
import re
import sys
import xml.etree.ElementTree as ET
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = Path(os.environ.get("FILM_LIBRARY_DIR", ROOT / "vendor" / "library"))
sys.path.insert(0, str(LIB / "src"))

import models as M  # noqa: E402
import animation as A  # noqa: E402
import hair_construction_v4 as H  # noqa: E402

INK = M.INK
# The film has one narrator and no lip-sync, so only closed-mouth expressions may be used in scenes.
# These thirteen library expressions draw an open mouth or teeth and are excluded from the film's set.
OPEN_MOUTH = ("surprise", "afraid", "shocked", "panic", "confused", "joy", "laugh", "crying", "sobbing", "pleading",
              "angry", "grin", "sleepy")
STORY_EXPRESSIONS = ("neutral", "smile", "affection", "shy", "relief", "touched", "proud", "sad", "held_tears", "worried",
                     "guilty", "hurt", "tired", "annoyed", "bored", "determined", "suspicious", "disbelief", "disgust",
                     "awkward", "embarrassed", "thinking", "curious")


def closed_mouth(e):
    """True when the expression may be used in a scene (the storyboard asks for closed mouths)."""
    return e not in OPEN_MOUTH


CAST = {}
SHORT = {"kuddus": "Kuddus — present", "kuddus_past": "Kuddus — flashback", "rashed_teen": "Rashed at 17", "rashed": "Rashed at 32",
         "rahima": "Rahima", "babu": "Babu, class 7", "halima": "Halima Khala", "jalil": "Jalil", "head_sir": "Head Sir",
         "head_sir_old": "Head Sir, present", "imam": "Imam", "elder_a": "Elder A", "elder_b": "Elder B", "nurse": "Nurse",
         "tailor": "Tailor", "buyer": "Land buyer", "neighbour": "Neighbour", "teacher_f": "Teacher", "villager_f": "Village woman",
         "babu_adult": "Babu, adult", "neighbour_b": "Neighbour B", "neighbour_c": "Neighbour C", "relative_a": "Relative A",
         "relative_b": "Relative B", "relative_c": "Relative C"}


def add(vid, tpl, dn, en, **kw):
    """A cast entry: the template's manifest entry with this film's overrides."""
    e = dict(M.C[tpl])
    e.pop("pants", None)          # the manifest's `pants` is not the costume colour; only an explicit override counts
    e.update(tpl=tpl, dn=dn, en=en, vid=vid, short=SHORT.get(vid, en))
    e["variant"] = bool(set(kw) - {"cm", "group", "note"})
    e.update(kw)
    CAST[vid] = e
    return e


# ---------------------------------------------------------------- principal cast
add("kuddus", "karim", "কুদ্দুস চাচা", "Kuddus Chacha — present", cm=153, group="principal",
    note="Karim baseline, unchanged (storyboard casting).")
add("kuddus_past", "anwar", "কুদ্দুস চাচা (আগে)", "Kuddus — flashback, about 45", cm=153, group="principal",
    skin="#c99068", hair="#55545a", head="tall", style="receding", glass=True, old=True, mou=False,
    cloth="#8a9a6a", collar="#a3ad86", leg="#5b5148", lungi_fold="#6f665c",
    note="Karim's face on the shirt-and-lungi template: darker hair, no panjabi, so the flashback reads as a different time.")
add("rashed_teen", "rakib", "রাশেদ (১৭)", "Rashed at 17 — school", cm=160, group="principal",
    cloth="#f1ede2", collar="#d9d3c5", leg="#2f3b55", pants="#2f3b55",
    note="Rakib's face in a school uniform: white shirt, navy trousers.")
add("rashed", "rakib", "রাশেদ (৩২)", "Rashed at 32 — present", cm=162, group="principal",
    note="Rakib baseline, unchanged (storyboard casting).")
add("rahima", "amena", "রহিমা", "Rahima — Rashed's mother", cm=149, group="principal")
add("babu", "rakib", "বাবু (ক্লাস সেভেন)", "Babu — class 7, about 13", cm=142, group="principal",
    skin="#c48a62", head="square", style="crop", cloth="#3f78a8", collar="#5f8fb5", leg="#3b4250", pants="#3b4250",
    body_scale=(0.92, 0.88), head_scale=0.95,
    note="New adolescent variant: the rakib_child baseline reads as a small child, so Babu is built on a 0.88 body with a square head. "
         "He wears the blue shirt that Kuddus later keeps.")
add("halima", "amena", "হালিমা খালা", "Halima Khala — elderly neighbour", cm=148, group="principal",
    skin="#b07a58", hair="#8d8a86", cloth="#cfc7b6", trim="#7d4038", blouse="#7a5a52", pleat="#a79f8e",
    old=True, stud=False,
    note="New elderly female variant on the Amena costume: grey hair under the veil, off-white sari, maroon border. "
         "Shiuli is not used (the storyboard needs costume and role approval first).")
add("jalil", "anwar", "জলিল", "Jalil — tea-shop keeper", cm=166, group="principal")

# ---------------------------------------------------------------- supporting cast
add("head_sir", "mahbub", "হেড স্যার", "Head Sir — school years", cm=163, group="supporting",
    hair="#2f2b2c", glass=True, old=False, cloth="#e6e8e3", collar="#c9cecc", cuff="#cdd2cf", leg="#3c4650", pants="#3c4650",
    note="Mahbub costume: white rolled-sleeve shirt, dark trousers, glasses.")
add("head_sir_old", "mahbub", "হেড স্যার (এখন)", "Head Sir — present", cm=163, group="supporting",
    hair="#77767a", glass=True, old=True, cloth="#e6e8e3", collar="#c9cecc", cuff="#cdd2cf", leg="#3c4650", pants="#3c4650",
    note="The same man fifteen years later: grey hair, age lines.")
add("imam", "karim", "ইমাম", "Imam", cm=160, group="supporting",
    skin="#b9805a", hair="#8a8884", glass=False, old=True, beard="#d8d5cd", tupi="#f3f0e8",
    cloth="#e9e4d6", trim="#b9b29f", pants="#e5dcc5",
    note="Karim costume: white tupi, white beard, plain panjabi.")
add("elder_a", "karim", "মুরুব্বি ১", "Mosque elder A", cm=158, group="supporting",
    skin="#b9805a", hair="#6f6d6c", glass=True, old=True, beard="#bdb9b0", tupi="#e9e4d6",
    cloth="#cfd6d2", trim="#9aa7a0", pants="#e5dcc5")
add("elder_b", "karim", "মুরুব্বি ২", "Mosque elder B", cm=162, group="supporting",
    skin="#a8704c", hair="#3a3536", glass=False, old=True, beard="#4a4445", mou=True,
    cloth="#d9cfb9", trim="#a8997a", pants="#e5dcc5")
add("nurse", "amena", "নার্স", "Nurse", cm=150, group="supporting",
    hair="#26211e", cloth="#f1efe8", trim="#a9c0cc", blouse="#e9e6dd", pleat="#c9c5ba", stud=False,
    note="Amena costume in white with a pale blue border.")
add("tailor", "mahbub", "দর্জি", "Tailor", cm=163, group="supporting",
    hair="#2b2728", mou=True, cloth="#6f7f6a", collar="#87957f", cuff="#86937f", leg="#4a4f55", pants="#4a4f55")
add("buyer", "rakib", "জমি ক্রেতা", "Land buyer", cm=162, group="supporting",
    hair="#2b2728", mou=True, head="wide", style="waves", cloth="#b9b0a0", collar="#c9c1b2", leg="#3f4a44", pants="#3f4a44")
add("neighbour", "anwar", "প্রতিবেশী", "Neighbour at the door", cm=165, group="supporting",
    hair="#2b2728", cloth="#8c6f5a", collar="#a08572", leg="#3f5560", lungi_fold="#566a75")
add("teacher_f", "mitu", "শিক্ষিকা", "Female teacher", cm=152, group="supporting",
    cloth="#4f6f8f", trim="#d9d2c0", dupatta="#d9d2c0")
add("villager_f", "shiuli", "গ্রামের মেয়ে", "Village woman", cm=154, group="supporting",
    cloth="#6f7f9a", trim="#e6dcc6", blouse="#4a5568", pleat="#5c6a80")
add("babu_adult", "rakib", "বাবু (বড়)", "Babu as an adult — back view only", cm=165, group="supporting",
    skin="#c48a62", head="square", style="crop", cloth="#8a9a7a", collar="#9dab8e", leg="#3f4650", pants="#3f4650",
    note="Seen only from behind at the bus stand; the face is never shown.")

# ---------------------------------------------------------------- the eleven at the janaza (shots 1 and 61)
add("neighbour_b", "anwar", "প্রতিবেশী ২", "Neighbour B", cm=164, group="crowd",
    skin="#a8704c", hair="#3a3536", mou=False, cloth="#9a8f6a", collar="#aea484", leg="#5a4a52", lungi_fold="#6e5f66")
add("neighbour_c", "mahbub", "প্রতিবেশী ৩", "Neighbour C", cm=160, group="crowd",
    skin="#c08a62", hair="#4a4546", mou=True, cloth="#8f7f6f", collar="#a39383", cuff="#a39383", leg="#3f4a44", pants="#3f4a44")
add("relative_a", "rakib", "আত্মীয় ১", "Relative A", cm=158, group="crowd",
    skin="#b5773f", hair="#26211e", head="square", style="sweep", cloth="#7f8f6f", collar="#95a386", leg="#454f60", pants="#454f60")
add("relative_b", "anwar", "আত্মীয় ২", "Relative B", cm=168, group="crowd",
    skin="#c48a62", hair="#3a3536", cloth="#a37f6a", collar="#b79582", leg="#4f5d49")
add("relative_c", "mahbub", "আত্মীয় ৩", "Relative C", cm=161, group="crowd",
    skin="#b9805a", hair="#26211e", cloth="#7a7f8c", collar="#8e93a0", cuff="#8e93a0", leg="#4d5c54", pants="#4d5c54")

JANAZA = ["rashed", "jalil", "imam", "elder_a", "elder_b", "neighbour", "neighbour_b", "neighbour_c",
          "relative_a", "relative_b", "relative_c"]

# Hard-coded template colours that a variant may override (key -> {template: colour}).
_TPL_COLOURS = {
    "collar": {"rakib": "#8ea9ad", "anwar": "#7393a1", "mahbub": "#c29b6b"},
    "blouse": {"amena": "#48563e", "shiuli": "#7f3f37"},
    "pleat": {"amena": "#344633", "shiuli": "#8b483a"},
    "cuff": {"mahbub": "#c39d6e"},
    "pants": {"karim": "#e5dcc5", "mitu": "#d9cfb9"},
    "lungi_border": {"anwar": "#c2b795"},
    "lungi_fold": {"anwar": "#859176"},
    "dupatta": {"mitu": "#d5b98d"},
}


def _recolour(frag, e):
    for key, table in _TPL_COLOURS.items():
        want = e.get(key)
        have = table.get(e["tpl"])
        if want and have and want != have:
            frag = frag.replace(have, want)
    return frag


@contextmanager
def _remap(tpl, entry):
    """Let the template's costume code read this variant's manifest entry."""
    saved = M.C.get(tpl)
    M.C[tpl] = entry
    try:
        yield
    finally:
        if saved is None:
            M.C.pop(tpl, None)
        else:
            M.C[tpl] = saved


# ---------------------------------------------------------------- head: beard and tupi
def _jaw(c):
    """(left x, right x, chin y) of the front skull for this head type."""
    return {"square": (150, 290, 266), "tall": (158, 282, 274), "wide": (146, 294, 264)}.get(c["head"], (150, 290, 264))


def _beard(c, view):
    col = c.get("beard")
    if not col:
        return ""
    l, r, chin = _jaw(c)
    f = f' fill="{col}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"'
    if view in ("front", "threequarter"):
        d = 12 if view == "threequarter" else 0          # the three-quarter face sits a little to the right
        return (f'<path d="M{l + d} 206 Q{l + 4 + d} {chin - 6} {220 + d} {chin + 20} Q{r - 4 + d} {chin - 6} {r + d} 206 '
                f'Q{r - 10 + d} 236 {r - 30 + d} 247 Q{220 + d} 256 {l + 30 + d} 247 Q{l + 10 + d} 236 {l + d} 206Z"{f}/>')
    if view == "profile":
        # The profile face looks right: the beard runs from the ear along the jaw to the chin and under the mouth.
        return (f'<path d="M{ l + 14 } 208 Q{ l + 20 } {chin - 14} {220 - 12} {chin + 12} Q{ r - 20 } {chin + 14} {r - 6} {chin - 8} '
                f'Q{r - 2} {chin - 20} {r - 10} 247 Q{r - 34} 254 {r - 46} 244 Q{r - 58} 232 {l + 40} 214Z"{f}/>')
    return ""


def _tupi(c, view):
    col = c.get("tupi")
    if not col:
        return ""
    tall = c["head"] == "tall"
    rx = 69 if tall else (83 if c["head"] == "wide" else 78)
    top = 94 if tall else (103 if c["head"] == "wide" else 100)
    l, r = 220 - rx, 220 + rx
    f = f' fill="{col}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"'
    if view == "profile":
        return (f'<path d="M{l + 4} {top + 44} Q{l - 2} {top - 6} 220 {top - 8} Q{r - 14} {top - 6} {r - 14} {top + 38} '
                f'Q{220 + 10} {top + 50} {l + 4} {top + 44}Z"{f}/>')
    return (f'<path d="M{l + 1} {top + 44} Q{l - 4} {top - 6} 220 {top - 8} Q{r + 4} {top - 6} {r - 1} {top + 44} '
            f'Q220 {top + 54} {l + 1} {top + 44}Z"{f}/>')


def head_v(c, angle=0, view="front"):
    """The library head for this entry, with the beard under the face and the tupi over the hair."""
    if view == "front":
        p = H.hair(c, "front", M.el, M.rr, M.ln)
        p += M.skull(c, c["skin"]) if c["head"] != "square" else M.rr(146, 110, 148, 154, 34, c["skin"])
        p += _beard(c, "front")
        p += H.cap(c, "front", M.el, M.rr, M.ln)
        p += _tupi(c, "front")
        for x in (149, 291):
            p += M.el(x, 199, 10, 16, c["skin"]) + f'<path d="M{x - 2} 193 Q{x + 5} 197 {x - 1} 204" fill="none" stroke-width="1.5"/>'
        p += M.face(c, "front", M.el, M.rr, M.ln)
        h = f'<g transform="rotate({angle} 220 254)">{p}</g>'
        if c.get("veil"):
            h = h.replace(H.hair(c, "front", M.el, M.rr, M.ln), "", 1)
        return h
    return _angle_head_v(c, view)


def _angle_head_v(c, v):
    """models.angle_head with the beard/tupi hooks; geometry is otherwise identical."""
    back, q = v == "back", v == "threequarter"
    hv = "front" if q else v
    p = "" if c.get("veil") else H.hair(c, hv, M.el, M.rr, M.ln)
    p += M.profile_skull(c) if v == "profile" else M.skull(c, c["hair"] if back else c["skin"])
    if back and not c.get("veil"):
        rx = 69 if c["head"] == "tall" else (83 if c["head"] == "wide" else 78)
        top = 86 if c["head"] == "tall" else 95
        bottom = 264 if c["head"] == "square" else (272 if c["head"] == "tall" else 262)
        ll, rrr = 220 - rx, 220 + rx
        if c["head"] == "square":
            p += M.path(f'M{ll} 163 Q{ll} {top} 220 {top} Q{rrr} {top} {rrr} 163 L{rrr} 226 Q{rrr} {bottom} {rrr - 34} {bottom} '
                        f'L{ll + 34} {bottom} Q{ll} {bottom} {ll} 226Z', c["hair"])
        else:
            p += M.path(f'M{ll} 173 C{ll} {top + 20} {ll + 22} {top} 220 {top} C{rrr - 22} {top} {rrr} {top + 20} {rrr} 173 '
                        f'Q{rrr} {bottom} 220 {bottom} Q{ll} {bottom} {ll} 173Z', c["hair"])
        p += H.hair(c, "back", M.el, M.rr, M.ln)
        p += _tupi(c, "back")
    else:
        p += _beard(c, v)
        p += H.cap(c, hv, M.el, M.rr, M.ln)
        p += _tupi(c, v)
    if back:
        if c.get("veil"):
            p += M.path('M143 171 C145 120 178 94 220 94 C262 94 295 120 297 171 L290 278 Q220 294 148 278Z', c["cloth"])
            p += f'<path d="M149 173 Q148 111 220 101 Q292 112 291 173" fill="none" stroke="{c["trim"]}" stroke-width="3"/>'
        else:
            for x in (149, 291):
                p += M.el(x, 199, 7, 12, c["skin"])
                if c["lashes"]:
                    p += M.el(x, 216, 4, 5, "#c9a65d")
        return p
    for x in ([165] if not q else [158]):
        p += M.el(x, 199, 10, 16, c["skin"]) + f'<path d="M{x - 2} 193 Q{x + 5} 197 {x - 1} 204" fill="none" stroke-width="1.5"/>'
    p += M.face(c, "threequarter" if q else "profile", M.el, M.rr, M.ln)
    return p


def _scale(e):
    sx, sy = e.get("body_scale", (1, 1))
    return sx, sy, 220 * (1 - sx), 561 * (1 - sy)


def _head_xform(e):
    """Head transform for a scaled body: the head keeps its size (times head_scale) and sits on the scaled shoulders."""
    sx, sy, tx, ty = _scale(e)
    hs = e.get("head_scale", 1)
    dy = ty + sy * 254 - 254
    if (sx, sy) == (1, 1) and hs == 1:
        return ""
    return f'translate(0 {dy:.2f}) translate(220 258) scale({hs}) translate(-220 -258)'


# ---------------------------------------------------------------- bodies
def body(vid, view="front"):
    """The unscaled body fragment (no head) for a cast id in one of the four native views."""
    e = CAST[vid]
    tpl = e["tpl"]
    with _remap(tpl, e):
        if view == "front":
            frag = M.costume(tpl)
            hh = M.head(dict(e, expression="smile"), 0)
            assert frag.endswith(hh)
            frag = frag[: -len(hh)]
        else:
            frag = M.turned_body(tpl, view)
    return _recolour(frag, e)


def _wrap(frag, e):
    sx, sy, tx, ty = _scale(e)
    if (sx, sy) == (1, 1):
        return frag
    return f'<g transform="translate({tx:.2f} {ty:.2f}) scale({sx} {sy})">{frag}</g>'


def figure(vid, view="front", emotion="neutral"):
    """A static full figure (body + head) in a native view."""
    e = CAST[vid]
    return _wrap(body(vid, view), e) + f'<g transform="{_head_xform(e)}">{head_v(dict(e, expression=emotion), 0, view)}</g>'


def _torso(vid):
    e = CAST[vid]
    tpl = e["tpl"]
    root = ET.fromstring("<g>" + body(vid, "front") + "</g>")
    if e.get("child"):
        root = root[0]
    fem = e["lashes"]
    rolled = tpl == "mahbub"
    tail = 2 * (3 + int(bool(fem)) + int(rolled))
    prefix = {"mitu": 11, "karim": 11, "rakib": 5, "mahbub": 9, "amena": 10, "shiuli": 10, "anwar": 10}.get(tpl, 6)
    out = "".join(ET.tostring(x, encoding="unicode") for x in list(root)[prefix:-tail])
    assert out
    return out


TORSOS = {vid: _torso(vid) for vid in CAST}


# ---------------------------------------------------------------- posed actors (mirrors animation.actor)
def actor(vid, x, ground=890, scale=1.32, poses=None, emotion="neutral", lean=0, nod=0, bodydy=0, feet=None,
          view="front", isblink=False, look=0, kneebend=0, rootlift=0, ident=""):
    e = CAST[vid]
    tpl = e["tpl"]
    c = dict(e, expression=emotion, blink=isblink, look=look)
    sx, sy, tx, ty = _scale(e)
    if poses is None:
        poses = deepcopy(A.REST)
    with _remap(tpl, e):
        arms = "".join(A.arm_svg(c, j, p, False) for j, p in enumerate(poses))
        leg = A.legs_svg(tpl, feet or [(199, 561), (241, 561)], bodydy, kneebend)
    body = _wrap(_recolour(TORSOS[vid] + arms, e), e)
    leg = _wrap(_recolour(leg, e), e)
    neck = ty + sy * 254
    hd = f'<g transform="rotate({nod} 220 {neck:.2f})"><g transform="{_head_xform(e)}">{head_v(c, 0, view)}</g></g>'
    upper = f'<g transform="translate(0 {bodydy}) rotate({lean} 220 430)">{body + hd}</g>'
    content = leg + upper
    ns = vid + ident
    content = re.sub(r'id="([^"]+)"', lambda m: 'id="' + ns + "-" + m.group(1) + '"', content)
    content = re.sub(r"url\(#([^\)]+)\)", lambda m: "url(#" + ns + "-" + m.group(1) + ")", content)
    return f'<g transform="translate({x - 220 * scale} {ground - 569 * scale - rootlift}) scale({scale})">{content}</g>'


# The library's seated legs are its standing legs with a higher knee (dialogue_runtime does the same patch).
_seat_src = inspect.getsource(A.legs_svg).replace("def legs_svg(", "def seated_legs_svg(").replace("489+bodydy*.45", "444+bodydy*.45")
exec(_seat_src, A.__dict__)


SEAT_DROP = 34      # a seated body is lowered by this much, so the hip rests 121 units above the sole
SEAT_UNITS = 121    # seat-top height above the floor for a seated figure at scale 1 (hip 443 + 5)


# The anwar costume's lungi reaches the ankles. Seated, it is cut at the knee so the shins show and the figure reads
# as sitting. The path data are the template's; the fill colours are recoloured afterwards as usual.
_SEATED_LUNGI = (
    ('d="M167 378 Q220 367 276 380 L282 539 Q220 549 158 539Z"', 'd="M167 378 Q220 367 276 380 L281 452 Q220 462 159 452Z"'),
    ('d="M159 530 Q220 537 281 530 L282 539 Q220 549 158 539Z"', 'd="M160 443 Q220 450 280 443 L281 452 Q220 462 159 452Z"'),
    ('d="M229 390 Q220 451 232 524"', 'd="M229 390 Q220 418 232 442"'),
)


def seated_lungi(torso):
    for old, new in _SEATED_LUNGI:
        assert torso.count(old) == 1, old
        torso = torso.replace(old, new)
    return torso


def seated(vid, x, ground=890, scale=1.32, poses=None, emotion="neutral", lean=0, nod=0, view="front", look=0, ident="",
           drop=SEAT_DROP, kneebend=6):
    """An actor sitting on a chair, bench, stool or cot edge, seen from the front.

    The library's own seated variant (dialogue_runtime) puts the feet far to one side and leaves the hip at standing
    height, which reads as sitting sideways. Here the feet stay under the hips and the body is lowered by ``drop``
    units, so the thigh is foreshortened and the seat top is ``SEAT_UNITS * scale`` above ``ground``.
    """
    e = CAST[vid]
    tpl = e["tpl"]
    c = dict(e, expression=emotion, blink=False, look=look)
    poses = poses or deepcopy(A.POSES["rest"])
    feet = [(199, 553), (241, 553)]
    torso = TORSOS[vid]
    if tpl == "anwar":
        torso = seated_lungi(torso)
    if tpl == "amena":
        torso = torso.replace("M171 320 Q222 306 271 320 L284 538 Q220 550 156 538Z",
                              "M171 320 Q222 306 271 320 Q277 365 315 415 Q324 443 310 462 L302 526 Q242 536 192 528 L176 456 Q142 417 157 381Z")
        torso = torso.replace("M158 526 Q220 536 282 526 L284 538 Q220 550 156 538Z", "M192 516 Q247 525 303 514 L302 526 Q242 536 192 528Z")
    with _remap(tpl, e):
        leg = A.seated_legs_svg(tpl, feet, drop, kneebend)
        arms = "".join(A.arm_svg(c, j, p, False) for j, p in enumerate(poses))
    sx, sy, tx, ty = _scale(e)
    body = _wrap(_recolour(torso + arms, e), e)
    leg = _wrap(_recolour(leg, e), e)
    neck = ty + sy * 254
    hd = f'<g transform="rotate({nod} 220 {neck:.2f})"><g transform="{_head_xform(e)}">{head_v(c, 0, view)}</g></g>'
    content = leg + f'<g transform="translate(0 {drop}) rotate({lean} 220 409)">{body}{hd}</g>'
    ns = vid + "seated" + ident
    content = re.sub(r'id="([^"]+)"', lambda m: 'id="' + ns + "-" + m.group(1) + '"', content)
    content = re.sub(r"url\(#([^\)]+)\)", lambda m: "url(#" + ns + "-" + m.group(1) + ")", content)
    return f'<g transform="translate({x - 220 * scale} {ground - 569 * scale}) scale({scale})">{content}</g>'


def _seated_torso(vid):
    """The torso as seated() draws it: the anwar lungi cut at the knee, the amena sari folded over the lap."""
    tpl = CAST[vid]["tpl"]
    torso = TORSOS[vid]
    if tpl == "anwar":
        torso = seated_lungi(torso)
    if tpl == "amena":
        torso = torso.replace("M171 320 Q222 306 271 320 L284 538 Q220 550 156 538Z",
                              "M171 320 Q222 306 271 320 Q277 365 315 415 Q324 443 310 462 L302 526 Q242 536 192 528 L176 456 Q142 417 157 381Z")
        torso = torso.replace("M158 526 Q220 536 282 526 L284 538 Q220 550 156 538Z", "M192 516 Q247 525 303 514 L302 526 Q242 536 192 528Z")
    return torso


def actor_parts(vid, x, ground=890, scale=1.32, poses=None, emotion="neutral", lean=0, nod=0, bodydy=0, feet=None,
                view="front", isblink=False, look=0, kneebend=0, rootlift=0, ident="", seated=False, drop=SEAT_DROP):
    """The same figure as actor() or seated(), returned as ``(body, arms)``.

    ``body`` is the figure without its arms; ``arms`` is its two arms and hands in the same transform. Draw ``body``,
    then whatever the hands hold, then ``arms``: the hand then lies over the prop instead of behind it, and a prop
    held against the chest is not covered by the torso. Nothing else about the figure changes.
    """
    e = CAST[vid]
    tpl = e["tpl"]
    c = dict(e, expression=emotion, blink=isblink, look=look)
    sx, sy, tx, ty = _scale(e)
    if poses is None:
        poses = deepcopy(A.REST)
    torso = _seated_torso(vid) if seated else TORSOS[vid]
    with _remap(tpl, e):
        arms = "".join(A.arm_svg(c, j, p, False) for j, p in enumerate(poses))
        if seated:
            leg = A.seated_legs_svg(tpl, feet or [(199, 553), (241, 553)], drop, kneebend)
        else:
            leg = A.legs_svg(tpl, feet or [(199, 561), (241, 561)], bodydy, kneebend)
    body = _wrap(_recolour(torso, e), e)
    arms = _wrap(_recolour(arms, e), e)
    leg = _wrap(_recolour(leg, e), e)
    neck = ty + sy * 254
    hd = f'<g transform="rotate({nod} 220 {neck:.2f})"><g transform="{_head_xform(e)}">{head_v(c, 0, view)}</g></g>'
    if seated:
        upper = f'<g transform="translate(0 {drop}) rotate({lean} 220 409)">'
        outer = f'<g transform="translate({x - 220 * scale} {ground - 569 * scale}) scale({scale})">'
    else:
        upper = f'<g transform="translate(0 {bodydy}) rotate({lean} 220 430)">'
        outer = f'<g transform="translate({x - 220 * scale} {ground - 569 * scale - rootlift}) scale({scale})">'

    def isolate(frag, tag):
        ns = vid + tag + ident
        frag = re.sub(r'id="([^"]+)"', lambda m: 'id="' + ns + "-" + m.group(1) + '"', frag)
        return re.sub(r"url\(#([^\)]+)\)", lambda m: "url(#" + ns + "-" + m.group(1) + ")", frag)

    return (isolate(outer + leg + upper + body + hd + "</g></g>", "body"),
            isolate(outer + upper + arms + "</g></g>", "arms"))


def inv_hand_seated(vid, wx, wy, x, ground=890, scale=1.32, lean=0, drop=SEAT_DROP):
    """World point -> the body space of a seated() figure (the inverse of its transforms)."""
    e = CAST[vid]
    sx, sy, tx, ty = _scale(e)
    p = ((wx - x) / scale + 220, (wy - ground) / scale + 569 - drop)
    p = A.rot(p, -lean, (220, 409))
    return ((p[0] - tx) / sx, (p[1] - ty) / sy)


def inv_hand(vid, wx, wy, x, ground=890, scale=1.32, lean=0, bodydy=0):
    """World point -> this actor's body space (the inverse of actor()'s transforms)."""
    e = CAST[vid]
    sx, sy, tx, ty = _scale(e)
    p = ((wx - x) / scale + 220, (wy - ground) / scale + 569 - bodydy)
    p = A.rot(p, -lean, (220, 430))
    return ((p[0] - tx) / sx, (p[1] - ty) / sy)


def head_only(vid, view="front", emotion="neutral", look=0, blink=False):
    """A head fragment in its own 200x240 box, for expression sheets."""
    e = dict(CAST[vid], expression=emotion, look=look, blink=blink)
    return head_v(e, 0, view)


def palette(vid):
    """The colours that define this figure, as (label, hex) pairs."""
    e = CAST[vid]
    tpl = e["tpl"]
    out = [("skin", e["skin"]), ("hair", e["hair"])]
    if e.get("veil"):
        out += [("sari", e["cloth"]), ("border", e["trim"]), ("blouse", e.get("blouse", _TPL_COLOURS["blouse"][tpl]))]
    elif tpl in ("amena", "shiuli"):
        out += [("sari", e["cloth"]), ("border", e["trim"]), ("blouse", e.get("blouse", _TPL_COLOURS["blouse"][tpl]))]
    elif tpl == "karim":
        out += [("panjabi", e["cloth"]), ("placket", e["trim"]), ("pajama", e.get("pants", _TPL_COLOURS["pants"][tpl]))]
    elif tpl == "mitu":
        out += [("kameez", e["cloth"]), ("orna", e.get("dupatta", _TPL_COLOURS["dupatta"][tpl])), ("salwar", e.get("pants", _TPL_COLOURS["pants"][tpl]))]
    elif tpl == "anwar":
        out += [("shirt", e["cloth"]), ("lungi", e["leg"]), ("lungi border", e.get("lungi_border", _TPL_COLOURS["lungi_border"][tpl]))]
    else:
        out += [("shirt", e["cloth"]), ("trousers", e["leg"])]
    if e.get("beard"):
        out.append(("beard", e["beard"]))
    if e.get("tupi"):
        out.append(("tupi", e["tupi"]))
    return out
