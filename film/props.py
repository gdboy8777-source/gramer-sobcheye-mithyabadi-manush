"""This film's props, drawn with the library's primitives (flat colour, library ink, no texture).

Each function returns an SVG fragment. ``(x, y)`` is the prop's anchor; the anchor is named in each docstring.
Props that are held are placed at a wrist position (see ``hand_at`` in scripts/make_keyscene_board.py) and the
holding hand is drawn over them, so nothing floats.
"""
import math

import environments as V
import models as M
import stage_primitives as E

I = V.I
p, r, e, l, poly, g, text, named = V.p, V.r, V.e, V.l, V.poly, V.g, V.text, V.named


def at(s, x, y, k=1.0, ang=0):
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang}) scale({k})">{s}</g>'


def panjabi(x, y, w=160, h=300, col="#efe6d0", trim="#c9b98f"):
    """A new panjabi on a wooden hanger. Anchor: the hanger hook; the hem corners are at (x +- 0.4w, y + 46 + h)."""
    s = l(x, y, x, y + 30, "#6f6a5c", 4) + p(f"M{x - w * .42} {y + 56}Q{x} {y + 24} {x + w * .42} {y + 56}", "none", "#8a6238", 9)
    t = y + 46
    s += p(f"M{x - w * .30} {t}L{x + w * .30} {t}L{x + w * .42} {t + h * .16}L{x + w * .52} {t + h * .62}L{x + w * .40} {t + h * .64}"
           f"L{x + w * .36} {t + h * .24}L{x + w * .40} {t + h}L{x - w * .40} {t + h}L{x - w * .36} {t + h * .24}"
           f"L{x - w * .40} {t + h * .64}L{x - w * .52} {t + h * .62}L{x - w * .42} {t + h * .16}Z", col)
    s += poly([(x - w * .13, t), (x, t + 36), (x + w * .13, t)], trim) + l(x, t + 36, x, t + h * .56, trim, 3)
    for i in range(4):
        s += e(x, t + 56 + i * (h * .11), 3, 3, I, "none")
    s += r(x + w * .13, t + h * .22, w * .17, h * .13, "none", 3, trim, 2)
    return named("panjabi", s)


def key(x, y, k=1.0, ang=0):
    """An iron drawer key. Anchor: the ring; the shaft runs toward +x before rotation."""
    s = (e(0, 0, 11, 11, "none", "#5d6b67", 5) + l(11, 0, 52, 0, "#5d6b67", 5) + l(40, 0, 40, 11, "#5d6b67", 5)
         + l(49, 0, 49, 9, "#5d6b67", 5))
    return named("drawer-key", at(s, x, y, k, ang))


def notes(x, y, k=1.0, ang=0):
    """A bundle of taka notes under a paper band. Anchor: the centre."""
    s = ""
    for i, col in enumerate(("#7a6aa8", "#6f9a78", "#c9a24a")):
        s += r(-46 + i * 4, -21 + i * 4, 92, 42, col, 3)
    s += r(-12, -26, 24, 56, "#efe6d0", 2) + l(-6, -9, 6, -9, "#b9ad8a", 2) + l(-6, 5, 6, 5, "#b9ad8a", 2)
    return named("taka-notes", at(s, x, y, k, ang))


def folded_money(x, y, k=1.0, ang=0):
    """Folded notes held in the fingers. Anchor: the centre."""
    s = r(-24, -10, 48, 20, "#7a6aa8", 3) + l(-24, 0, 24, 0, "#5f4f8a", 2)
    return named("folded-money", at(s, x, y, k, ang))


def prescription(x, y, k=1.0, ang=0):
    """A doctor's prescription slip. Anchor: the centre."""
    s = r(-45, -60, 90, 120, "#fbf8ee", 3) + l(-33, -44, 20, -44, "#3d5a6b", 4)
    s += e(29, -38, 8, 8, "none", "#aa3d32", 3) + l(29, -46, 29, -30, "#aa3d32", 3)
    for i, w in enumerate((60, 52, 64, 40)):
        s += l(-33, -16 + i * 14, -33 + w, -16 + i * 14, "#9f9b7b", 2)
    s += p("M-30 46q8 -12 14 0t14 -4q8 6 16 -2", "none", "#3d5a6b", 2)
    return named("prescription", at(s, x, y, k, ang))


def medicine_bottle(x, y, k=1.0):
    """A small medicine bottle. Anchor: the bottom centre."""
    s = (r(-13, -54, 26, 14, "#f1eee2", 3) + r(-18, -42, 36, 42, "#8a5a36", 5) + r(-18, -30, 36, 17, "#fbf8ee", 0, "none")
         + l(-10, -21, 10, -21, "#aa3d32", 3))
    return named("medicine-bottle", at(s, x, y, k))


def medicine_box(x, y, k=1.0):
    """A small medicine box. Anchor: the bottom centre."""
    s = r(-30, -36, 60, 36, "#fbf8ee", 3) + r(-30, -28, 60, 9, "#4f7f9a", 0, "none") + l(-18, -11, 18, -11, "#9f9b7b", 2)
    return named("medicine-box", at(s, x, y, k))


def wooden_box(x, y, w=230, h=110, open_=False):
    """A wooden storage box (not the library's steel trunk). Anchor: the bottom centre."""
    x0 = x - w / 2
    s = ""
    if open_:
        s += poly([(x0 - 8, y - h - 14), (x0 + w + 8, y - h - 14), (x0 + w + 34, y - h - 124), (x0 + 18, y - h - 124)], "#7d5632")
        s += l(x0 + 40, y - h - 96, x0 + w - 10, y - h - 96, "#6f4a2c", 3)
    s += r(x0, y - h, w, h, "#9a6b3f", 4)
    for xx in range(int(x0 + w / 6), int(x0 + w - 10), int(w / 6)):
        s += l(xx, y - h + 6, xx, y - 6, "#7d5632", 2)
    if open_:
        s += r(x0 + 6, y - h - 2, w - 12, 20, "#4a3524", 2)
        s += r(x0 + 20, y - h - 30, 100, 30, "#4f78a8", 4) + l(x0 + 28, y - h - 15, x0 + 112, y - h - 15, "#3f648f", 2)
        s += r(x0 + 104, y - h - 40, 104, 40, "#e9dfc8", 3) + l(x0 + 156, y - h - 40, x0 + 156, y - h, "#b9ad8a", 2)
    else:
        s += r(x0 - 8, y - h - 16, w + 16, 20, "#8a5a36", 4)
    s += r(x - 14, y - h + 2, 28, 22, "#c1b78a", 3) + e(x, y - h + 13, 4, 4, I, "none")
    return named("wooden-box", s)


def notebook(x, y, w=320, k=1.0, ang=0, entries=("স্কুলের বেতন", "পরীক্ষার ফি", "জামার টাকা"),
             amounts=("৫০০", "১২০", "৩৫০"), heading="বাবুর হিসাব"):
    """An open account notebook: a heading and three entries on the left page, an empty right page.
    The amounts are placeholders; the narration gives no figures. Anchor: the centre."""
    h = w * .68
    s = r(-w / 2, -h / 2, w, h, "#e9dfc8", 4) + l(0, -h / 2, 0, h / 2, "#b9ad8a", 3)
    top = -h / 2 + h * .09
    step = (h * .91 - 20) / 7
    for i in range(7):
        yy = top + i * step
        s += l(-w / 2 + 12, yy, -8, yy, "#b9b39c", 1.5) + l(8, yy, w / 2 - 12, yy, "#b9b39c", 1.5)
    s += l(-w / 2 + w * .045, -h / 2 + 6, -w / 2 + w * .045, h / 2 - 6, "#c9684a", 1.5) + l(-w * .15, -h / 2 + 6, -w * .15, h / 2 - 6, "#b9b39c", 1.5)
    fs = w * .045
    if heading:
        s += text(heading, -w / 2 + w * .06, top - fs * .15, fs, "#8e3b2f")
    for i, (t, a) in enumerate(zip(entries, amounts)):
        yy = top + (i + (1 if heading else 0)) * step - fs * .15
        s += text(t, -w / 2 + w * .06, yy, fs, "#3d5a6b") + text(a, -w * .085, yy, fs, "#3d5a6b", True)
    return named("notebook", at(s, x, y, k, ang))


def notebook_flat(x, y, w=120):
    """A notebook lying on a table, seen edge-on. Anchor: the centre of its lower edge."""
    return named("notebook-flat", r(x - w / 2, y - 12, w, 12, "#e9dfc8", 3) + l(x, y - 12, x, y, "#b9ad8a", 2))


def blue_shirt(x, y, k=1.0, folded=False):
    """Babu's old blue shirt with a button missing at the chest. Anchor: the hook point, or the bottom centre if folded."""
    if folded:
        s = r(-54, -36, 108, 36, "#4f78a8", 5) + l(-54, -18, 54, -18, "#3f648f", 2) + poly([(-16, -36), (0, -24), (16, -36)], "#6f93bf")
        return named("blue-shirt-folded", at(s, x, y, k))
    s = p("M-18 6L18 6L58 34L74 150L50 156L40 70L44 230H-44L-40 70L-50 156L-74 150L-58 34Z", "#4f78a8")
    s += poly([(-18, 6), (0, 34), (18, 6), (10, 0), (-10, 0)], "#6f93bf") + l(0, 34, 0, 230, "#3f648f", 2)
    for yy in (52, 82, 112, 172, 202):
        s += e(0, yy, 3.5, 3.5, I, "none")
    s += e(0, 142, 6, 6, "#4f78a8", "#3f648f") + l(-4, 142, 4, 142, "#3f648f", 1.5)      # the missing button
    s += r(14, 150, 26, 30, "none", 3, "#3f648f", 2)
    return named("blue-shirt", at(s, x, y, k))


def water_glass(x, y, k=1.0):
    """A glass of water. Anchor: the bottom centre."""
    s = poly([(-16, -52), (16, -52), (13, 0), (-13, 0)], "#dfe9e6") + poly([(-15, -36), (15, -36), (13, 0), (-13, 0)], "#a9c4cf")
    s += l(-16, -52, 16, -52, I, 2)
    return named("water-glass", at(s, x, y, k))


def cloth_bag(x, y, k=1.0):
    """A small cloth bag. Anchor: the bottom centre; the handle reaches 70 units above it."""
    s = p("M-30 0Q-38 -46 0 -52Q38 -46 30 0Z", "#b9a98a") + p("M-9 -50Q0 -74 9 -50", "none", I, 3) + l(-30, -9, 30, -9, "#8f8166", 2)
    return named("cloth-bag", at(s, x, y, k))


def deed(x, y, k=1.0, ang=0):
    """A land deed with a stamp and a signature. Anchor: the centre."""
    s = r(-60, -80, 120, 160, "#f3ecd6", 3) + text("দলিল", 0, -52, 22, "#3d5a45", True)
    for i, w in enumerate((92, 84, 96, 70, 88)):
        s += l(-46, -30 + i * 15, -46 + w, -30 + i * 15, "#9f9b7b", 2)
    s += e(32, 56, 15, 15, "none", "#aa3d32", 3) + e(32, 56, 8, 8, "none", "#aa3d32", 2)
    s += p("M-46 62q10 -14 18 0t18 -5q10 8 20 -2", "none", "#3d5a6b", 2)
    return named("deed", at(s, x, y, k, ang))


def basket(x, y, k=1.0):
    """A wicker basket with folded clothes. Anchor: the bottom centre."""
    s = r(-56, -84, 52, 34, "#8d4a61", 5) + r(-10, -96, 60, 46, "#e9e2cf", 5) + l(-2, -72, 42, -72, "#c9bfa3", 2)
    s += poly([(-74, -52), (74, -52), (56, 0), (-56, 0)], "#b79a5a")
    for xx in range(-56, 70, 22):
        s += l(xx, -48, xx * .78, -4, "#8e794b", 2)
    s += l(-70, -30, 70, -30, "#8e794b", 2)
    return named("clothes-basket", at(s, x, y, k))


def folded_cloth(x, y, k=1.0):
    """A folded cloth held in both hands. Anchor: the centre."""
    s = r(-42, -13, 84, 26, "#8d4a61", 5) + l(-42, 0, 42, 0, "#6f3648", 2)
    return named("folded-cloth", at(s, x, y, k))


def open_drawer(x, y, w=150, h=50, slot=24):
    """The top drawer of the iron unit, pulled out. Anchor: the top-left corner; the slot is ``slot`` deep."""
    s = r(x, y, w, h, "#93a39d", 4) + r(x + 6, y + 5, w - 12, slot, "#3d4a44", 2)
    s += l(x + w / 2 - 20, y + slot + 11, x + w / 2 + 20, y + slot + 11, "#5d6b67", 5)
    return named("open-drawer", s)


def hanger(x, y, w=150):
    """An empty wooden hanger. Anchor: the hook."""
    s = l(x, y, x, y + 30, "#6f6a5c", 4) + p(f"M{x - w * .42} {y + 56}Q{x} {y + 24} {x + w * .42} {y + 56}", "none", "#8a6238", 9)
    return named("hanger", s)


def panjabi_folded(x, y, w=170, h=170, col="#efe6d0", trim="#c9b98f"):
    """A panjabi folded in half and held against the chest. Anchor: the centre."""
    x0, y0 = x - w / 2, y - h / 2
    s = r(x0, y0, w, h, col, 6) + poly([(x - w * .16, y0), (x, y0 + w * .24), (x + w * .16, y0)], trim)
    s += l(x, y0 + w * .24, x, y0 + h * .78, trim, 3)
    for i in range(3):
        s += e(x, y0 + w * .34 + i * h * .13, 3, 3, I, "none")
    s += r(x + w * .16, y0 + h * .34, w * .2, h * .2, "none", 3, trim, 2) + l(x0 + 6, y0 + h - 10, x0 + w - 6, y0 + h - 10, trim, 2)
    return named("panjabi-folded", s)


def school_shirt(x, y, k=1.0):
    """Rashed's white school shirt, washed and folded. Anchor: the centre. (Not Babu's blue shirt.)"""
    s = r(-56, -24, 112, 48, "#fbfaf4", 6) + l(-56, 24, 56, 24, "#d9d6cc", 2)
    s += poly([(-24, -24), (-3, -5), (0, -24)], "#e6e3d8") + poly([(24, -24), (3, -5), (0, -24)], "#e6e3d8")      # the collar
    s += l(0, -5, 0, 24, "#b9b6aa", 2)                                                                              # the placket
    for yy in (3, 12, 21):
        s += e(0, yy, 2.2, 2.2, "#8f8c80", "none")
    s += r(20, 1, 22, 16, "none", 2, "#b9b6aa", 2)                                                                   # the pocket
    return named("school-shirt", at(s, x, y, k))


def side_table(x, y, w=120, h=150):
    """A small wooden table. Anchor: the bottom centre; the top is at ``y - h``."""
    s = (l(x - w * .36, y - h + 10, x - w * .4, y, "#6f4a2c", 9) + l(x + w * .36, y - h + 10, x + w * .4, y, "#6f4a2c", 9)
         + r(x - w / 2, y - h, w, 16, "#9a6b3f", 4) + l(x - w * .34, y - h * .45, x + w * .34, y - h * .45, "#7d5632", 5))
    return named("side-table", s)


def pen(x, y, ang=-60, ln=44, col="#2f4a5a"):
    """A pen. Anchor: the tip; the barrel runs up from it at ``ang`` degrees from vertical."""
    a = math.radians(ang)
    return named("pen", l(x, y, x + math.sin(a) * ln, y - math.cos(a) * ln, col, 5))


def low_stool(x, y, k=1.0):
    """A low wooden stool. Anchor: the bottom centre; the seat top is about ``109 * k`` above ``y``."""
    s = (e(0, -90, 68, 19, "#b7936a") + l(-43, -77, -53, 0, "#8b7158", 10) + l(43, -77, 53, 0, "#8b7158", 10)
         + l(-43, -25, 43, -25, "#8b7158", 6))
    return named("low-stool", at(s, x, y, k))


def bed_form(x, y, w=430, col="#a9c4cf", veil="#5d7a5a", skin="#c48a62", hair="#77767a", awake=False):
    """A patient lying under a quilt, seen from the side: the head on the pillow, one hand on the quilt.
    ``veil`` is the head colour for a woman; ``veil=None`` draws a man's head with ``hair``.
    Anchor: the centre of the mattress top line. This stands in for the lying pose, which the runtime does not have."""
    hx = x - w / 2 + 46
    if veil:
        s = e(hx - 8, y - 24, 44, 30, veil) + e(hx + 20, y - 23, 27, 22, skin) + poly([(hx + 18, y - 43), (hx + 34, y - 41), (hx + 28, y - 52)], skin)
        s += p(f"M{hx + 4} {y - 47}Q{hx - 4} {y - 24} {hx + 8} {y - 2}", "none", "#3f5640", 3)
        s += e(hx + 24, y - 31, 8, 5.5, "#fbf8ee", I, 2) + e(hx + 26, y - 31, 3.2, 3.8, I, "none") if awake else p(f"M{hx + 17} {y - 30}q7 4 14 0", "none", I, 2)
        s += l(hx + 34, y - 18, hx + 43, y - 20, I, 2)
    else:
        s = (e(hx, y - 22, 40, 26, skin) + poly([(hx + 14, y - 46), (hx + 30, y - 43), (hx + 25, y - 54)], skin)
             + p(f"M{hx - 40} {y - 22}Q{hx - 42} {y - 52} {hx - 4} {y - 50}Q{hx + 14} {y - 50} {hx + 20} {y - 44}"
               f"Q{hx} {y - 40} {hx - 22} {y - 30}Q{hx - 30} {y - 18} {hx - 40} {y - 22}Z", hair)
             + p(f"M{hx + 10} {y - 30}q8 2 12 6", "none", I, 2) + p(f"M{hx + 38} {y - 26}q9 -3 10 5", "none", I, 2)
             + l(hx + 12, y - 12, hx + 26, y - 12, I, 2))
    s += p(f"M{x - w / 2 + 78} {y}Q{x - w / 2 + 96} {y - 58} {x - w * .12} {y - 50}Q{x + w * .26} {y - 40} {x + w / 2 - 6} {y - 8}"
           f"L{x + w / 2} {y}Z", col)
    s += l(x - w * .22, y - 26, x + w * .3, y - 18, "#8fb0bd", 3)
    s += e(x + w * .16, y - 30, 17, 10, skin) + l(x + w * .08, y - 28, x - w * .02, y - 22, skin, 8)
    return named("bed-form", s)


def doctor_arm(x, y, k=1.0, skin="#c48a62", sleeve="#fbfaf4"):
    """The doctor's forearm and open hand reaching in from the right edge; the doctor is never shown.
    Anchor: the palm centre. The hand uses the library's own hand drawing, enlarged."""
    s = (l(x + 300 * k, y - 34 * k, x + 16 * k, y, I, 40 * k) + l(x + 300 * k, y - 34 * k, x + 16 * k, y, skin, 34 * k)
         + l(x + 900 * k, y - 130 * k, x + 250 * k, y - 28 * k, I, 66 * k) + l(x + 900 * k, y - 130 * k, x + 250 * k, y - 28 * k, sleeve, 60 * k)
         + l(x + 250 * k, y - 60 * k, x + 258 * k, y + 4 * k, "#d9d6cc", 4 * k))
    s += f'<g transform="translate({x:.1f} {y:.1f}) rotate(-82) scale({3.2 * k:.2f})">{M.hand(0, 0, dict(skin=skin), "open", 0)}</g>'
    return named("doctor-arm", s)


def pointing_hand(x, y, k=1.0, skin="#be855e", sleeve="#62858a", ang=-96, shadow="#7d5a38", ln=900):
    """A forearm and pointing hand for an insert, with a flat shadow under it. Anchor: the fingertip.
    The hand uses the library's own pointing hand, enlarged."""
    a = math.radians(ang + 90)                      # the direction the finger points, as a unit vector turned back
    dx, dy = -math.sin(math.radians(ang + 90)), -math.cos(math.radians(ang + 90))
    # the hand's own axis: at ang = 0 the finger points up, so the arm trails opposite to it
    ax, ay = -dx, -dy
    px, py = x + ax * 105 * k, y + ay * 105 * k          # palm centre (the middle of the fingertip is 105 px from it at k = 1)
    ex, ey = px + ax * ln * k, py + ay * ln * k          # far end of the arm
    s = ""
    if shadow:
        qx, qy = ay * 15 * k, -ax * 15 * k                   # the shadow lies beside the arm, not under it
        s += (l(px + qx, py + qy, ex + qx, ey + qy, shadow, 58 * k)
              + f'<g transform="translate({px + qx:.1f} {py + qy:.1f}) rotate({ang}) scale({5 * k:.2f})">{M.hand(0, 0, dict(skin=shadow), "point", 0)}</g>')
    s += l(px, py, ex, ey, I, 60 * k) + l(px, py, ex, ey, skin, 54 * k)
    s += l(px + ax * 210 * k, py + ay * 210 * k, ex, ey, I, 92 * k) + l(px + ax * 210 * k, py + ay * 210 * k, ex, ey, sleeve, 86 * k)
    s += f'<g transform="translate({px:.1f} {py:.1f}) rotate({ang}) scale({5 * k:.2f})">{M.hand(0, 0, dict(skin=skin), "point", 0)}</g>'
    return named("pointing-hand", s)


def sheet_drape(x, y, w, h=100, col="#cfe0e6"):
    """The bed sheet hanging over the side of the mattress. Anchor: the top-left corner."""
    s = r(x, y, w, h, col, 3) + l(x + 8, y + h * .55, x + w - 8, y + h * .55, "#a9c4cf", 3)
    for xx in range(int(x + 40), int(x + w - 20), 70):
        s += l(xx, y + 6, xx - 6, y + h - 6, "#b7d0d8", 2)
    return named("sheet-drape", s)


def file(x, y, w=70, h=90):
    """A closed file of papers held in the hand. Anchor: the bottom centre."""
    s = r(x - w / 2, y - h, w, h, "#e9dfc8", 4) + l(x - w / 2 + 10, y - h + 4, x - w / 2 + 10, y - 4, "#b9ad8a", 3)
    s += r(x - w / 2 + 20, y - h + 16, w - 32, 16, "#fbf8ee", 2, "#b9ad8a", 2)
    return named("file", s)
