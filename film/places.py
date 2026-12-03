"""This film's places.

Three kinds of place are defined here:

* library stages used unchanged (``E03`` homestead, ``E15`` village lane, ``E09`` hospital as a base);
* library stages neutralised for this film (the old film's portrait, cup, toy cart and shop signs are removed);
* new sets drawn with the library's own primitives so the line, flat colour and ink weight stay the same.

Every builder returns ``background`` / ``midground`` / ``foreground`` layer strings, like ``environments.BUILD``.
``midground`` holds furniture that stands between two groups of actors (a counter, a table, a bed): actors in the
``back`` group are drawn before it, actors in the ``mid`` group after it, and ``front`` actors after the foreground.

Research status is carried on every place: ``usable``, ``partial`` or ``assumption`` (see research/visual_research.md).
"""
import re

import environments as V
import stage_primitives as E

I, WOOD, SHADOW = V.I, V.WOOD, V.SHADOW
RED, GREEN = V.RED, V.GREEN
p, r, e, l, poly, g, text, named = V.p, V.r, V.e, V.l, V.poly, V.g, V.text, V.named
fence, tree, palm, banana, bush = V.fence, V.tree, V.palm, V.banana, V.bush
room, window, door, vent, chair, quilt, trunk, alna, mat, woven = (V.room, V.window, V.door, V.vent, V.chair, V.quilt,
                                                                V.trunk, V.alna, V.mat, V.woven)
NIGHT = V.nightify


def _dim(s, k, lift):
    """A night or dusk palette for any flat colour: the library's own material map first, then one fixed darkening
    for the colours the library never mapped (the lane and the new sets). Colours stay solid; nothing is overlaid."""
    def f(m):
        h = m.group()
        t = NIGHT(h)
        if t != h:
            return t
        v = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
        return "#%02x%02x%02x" % tuple(min(255, round(c * kk + ll)) for c, kk, ll in zip(v, k, lift))
    return re.sub(r"#[0-9a-fA-F]{6}", f, s)


def night(s):
    return _dim(s, (0.40, 0.48, 0.66), (8, 14, 30))


def dusk(s):
    return _dim(s, (0.66, 0.68, 0.80), (10, 12, 24))


def _cut(bg, old, new=""):
    """Remove or replace one deterministic library fragment; fail loudly if the library changed."""
    assert bg.count(old) == 1, old[:60]
    return bg.replace(old, new)


def layers(bg, mid="", fg=""):
    return {"background": bg, "midground": mid, "foreground": fg}


# ------------------------------------------------------------------ shared furniture
def _bench(x, y, w=300, h=180, col="#9a6b3f", back=False, name="wooden-bench"):
    """A plain wooden bench; ``y`` is the floor line and ``y - h`` the seat top."""
    s = r(x, y - h, w, 20, col, 4)
    s += l(x + 26, y - h + 18, x + 16, y, SHADOW, 12) + l(x + w - 26, y - h + 18, x + w - 16, y, SHADOW, 12)
    s += l(x + 22, y - h * .42, x + w - 22, y - h * .42, "#7d5632", 8)
    if back:
        s += l(x + 18, y - h, x + 18, y - h - 118, SHADOW, 10) + l(x + w - 18, y - h, x + w - 18, y - h - 118, SHADOW, 10)
        s += r(x + 4, y - h - 122, w - 8, 18, col, 4) + r(x + 4, y - h - 74, w - 8, 16, col, 4)
    return named(name, s)


def _cot(x, y, w=520, name="wooden-cot"):
    """A wooden cot with a mattress, a pillow at the left end and a folded quilt at the foot."""
    s = l(x + 16, y - 168, x + 16, y, WOOD, 14) + l(x + w - 16, y - 140, x + w - 16, y, WOOD, 14)
    s += r(x, y - 122, w, 26, "#9a6b3f", 4)
    for xx in range(int(x + 36), int(x + w - 20), 44):
        s += l(xx, y - 119, xx, y - 99, "#7d5632", 3)
    s += r(x + 8, y - 148, w - 16, 28, "#d9cdb0", 8)
    s += r(x + 20, y - 180, 132, 40, "#efe6cc", 12) + p(f"M{x + 22} {y - 152}q66 14 130 0", "none", "#c9bd9c", 3)
    s += quilt(x + w - 196, y - 182, 176, 36, "#8d4a61")
    return named(name, s)


def _door_day(x, y, w=230, h=533, name="door"):
    """An open door with daylight outside (the library door opens onto a dark room)."""
    s = r(x - 18, y - 18, w + 36, h + 30, "#6f4930", 4)
    clip = f"door-view-{x}-{y}-{w}-{h}"
    s += (f'<defs><clipPath id="{clip}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs>'
          f'<g clip-path="url(#{clip})">')
    s += r(x, y, w, h, "#cfe3e4", 0, "none")
    s += p(f"M{x} {y + h * .60}Q{x + w * .3} {y + h * .48} {x + w * .6} {y + h * .58}Q{x + w * .85} {y + h * .5} {x + w} "
           f"{y + h * .58}V{y + h}H{x}Z", "#8fb07a", "none")
    s += r(x, y + h * .74, w, h * .26, "#d2b47e", 0, "none")
    s += "</g>"
    s += poly([(x + 3, y + 4), (x + w * .42, y + 32), (x + w * .42, y + h - 14), (x + 3, y + h)], "#9e6339")
    for yy in (y + 45, y + h * .54):
        s += poly([(x + 14, yy), (x + w * .35, yy + 17), (x + w * .35, yy + h * .30), (x + 14, yy + h * .30 - 8)], "#895030")
    s += l(x + w * .36, y + h * .46, x + w * .36, y + h * .55, "#d5b16b", 5) + r(x - 28, y + h, w + 56, 22, "#bc9a68", 3)
    return named(name, s)


def _haystack(x, y, k=1.0):
    s = p("M-140 0Q-150-230 0-290Q150-230 140 0Z", "#d6b866")
    for xx, yy in ((-70, -40), (-20, -120), (40, -60), (80, -150), (-90, -150), (10, -200)):
        s += l(xx, yy, xx + 26, yy + 18, "#b99a4a", 3)
    s += p("M-78-214Q0-330 78-214Q0-250-78-214Z", "#b99a4a") + l(0, -290, 0, -340, "#8e794b", 6)
    return named("haystack", g(s, x, y, k))


# ------------------------------------------------------------------ 1. cemetery (new)
def _mound(x, y, w, h=34, col="#a9844f", marker=True):
    s = p(f"M{x - w / 2} {y}Q{x - w / 4} {y - h * 1.5} {x} {y - h}Q{x + w / 4} {y - h * 1.4} {x + w / 2} {y}Z", col)
    if marker:
        s += l(x - w / 2 + 28, y - 8, x - w / 2 + 28, y - 84, "#9a8a52", 7) + l(x - w / 2 + 21, y - 64, x - w / 2 + 35, y - 64, I, 2)
    return s


def cemetery():
    """Open village burial ground: earthen mounds, a bamboo fence, a fresh grave with its soil heap, far roofs."""
    bg = r(0, 0, 1920, 1080, "#c3d9da", 0, "none")
    bg += p("M0 452Q210 398 430 440Q700 372 980 436Q1260 384 1540 430Q1760 396 1920 420V560H0Z", "#93b184", "none")
    for xx in (150, 470, 1210, 1470, 1760):
        bg += bush(xx, 512, 1.0 + (xx % 3) * .14, "#7fa06c")
    bg += poly([(690, 456), (800, 456), (776, 420), (716, 420)], "#7f969a") + r(704, 456, 82, 36, "#c9b78a", 0)
    bg += poly([(1010, 462), (1090, 462), (1072, 434), (1028, 434)], "#8a8f86") + r(1020, 462, 60, 30, "#c2ad80", 0)
    bg += r(0, 520, 1920, 560, "#c4a56f", 0, "none")
    bg += p("M0 648Q480 604 960 646Q1440 690 1920 634V1080H0Z", "#d0b27c", "none")
    bg += fence(0, 630, 1920, 104)
    for xx in (90, 610, 1180, 1700):
        bg += l(xx, 640, xx - 9, 612, "#6f8f58", 4) + l(xx + 12, 640, xx + 16, 606, "#6f8f58", 4) + l(xx + 24, 640, xx + 33, 616, "#6f8f58", 4)
    bg += tree(1800, 720, .95, "#4f7d47") + banana(110, 700, .8)
    bg += _mound(1850, 770, 180)
    for x, y, w in ((150, 728, 200), (400, 704, 180), (240, 812, 220), (470, 800, 190), (90, 890, 200)):
        bg += _mound(x, y, w)
    # the fresh grave in the foreground centre and the heap of dug soil beside it
    bg += _mound(1060, 985, 440, 48, "#8f6c45", marker=False)
    bg += p("M1330 996Q1352 918 1412 906Q1476 898 1496 960Q1508 996 1488 1000Z", "#7d5c3a")
    for xx, yy, rr in ((1304, 1002, 13), (1514, 1006, 11), (1450, 880, 9), (1376, 896, 8)):
        bg += e(xx, yy, rr, rr * .6, "#7d5c3a", "none")
    bg += l(1430, 934, 1460, 970, "#664a2e", 3) + l(1390, 926, 1418, 974, "#664a2e", 3)
    return layers(bg, "", leaf_fg())


def leaf_fg():
    return V.leaf(30, 1080, -35, 2.3, "#315b35") + V.leaf(1890, 1080, 45, 2.2, "#315b35")


# ------------------------------------------------------------------ 2. bazaar: cloth shop (left) and tea stall (right)
def _cloth_shop(w=636, h=581):
    s = r(0, 0, w, h, "#b78d53", 0) + r(18, 98, w - 36, h - 110, "#3e6254", 0) + r(12, 8, w - 24, 74, "#3f6b55", 3)
    s += text("কাপড়ের দোকান", w / 2, 58, 34, "#f0d7a2", True)
    s += poly([(-18, 90), (w + 18, 90), (w + 58, 157), (-44, 157)], "#547d75")
    for xx in range(-22, int(w + 23), 45):
        s += l(xx, 100, xx + 22, 151, "#b1b48b", 3)
    s += l(40, 176, w - 40, 176, "#8a6a42", 6)
    for j, col in enumerate(("#e9e2cf", "#4f7f9a", "#b95643", "#c9a24a", "#6b8f5a", "#d8cdb4")):
        xx = 66 + j * 96
        s += p(f"M{xx} 180h52l14 22-10 10-8-8v84h-44v-84l-8 8-10-10z", col) + l(xx + 26, 180, xx + 26, 212, I, 2)
    for yy in (350, 440):
        s += r(35, yy, w - 70, 12, "#ad864a", 2)
        for j in range(6):
            xx = 48 + j * (w - 110) / 6
            for k in range(4):
                s += r(xx, yy - 12 - k * 13, 74, 12, ("#d5c29b", "#a0533d", "#4d8081", "#c0a64f", "#7a5a8c", "#e9e2cf")[(j + k) % 6], 3)
    s += r(22, h - 80, w - 44, 69, "#855936", 3) + text("শার্ট · পাঞ্জাবি · সুতি", w / 2, h - 39, 23, "#e8d0a0", True)
    for xx in (0, w - 19):
        s += r(xx, 155, 19, h - 156, "#276f6b", 0)
    return named("cloth-shop", s)


def _tea_stall(w=597, h=581):
    s = r(18, 98, w - 36, h - 110, "#434a3b", 0)
    s += woven(70, 128, w - 140, 196, "#a88d58")
    s += V.shelf(96, 262, 300)
    for j in range(6):
        s += r(108 + j * 38, 224, 26, 36, ("#b95643", "#d8cfae", "#4e7f8a")[j % 3], 2) + r(108 + j * 38, 236, 26, 9, "#f1e6c4", 0, "none")
    s += r(346, 228, 78, 32, "#b9c2c0", 4) + l(346, 240, 424, 240, "#8d9996", 3)
    s += l(60, 172, w - 60, 172, "#6e6947", 3)
    for j in range(7):
        s += r(78 + j * 64, 174, 30, 42, ("#c0a64f", "#b65a42", "#487c8a", "#68864f")[j % 4], 3) + r(84 + j * 64, 184, 18, 12, "#f0d7a2", 1, "none")
    for xx in (22, w - 22):
        s += l(xx, 150, xx, h, "#b79a5a", 13)
        for yy in range(190, h, 78):
            s += l(xx - 7, yy, xx + 7, yy, "#8e794b", 3)
    s += poly([(-18, 90), (w + 18, 90), (w + 58, 157), (-44, 157)], "#8f8a76")
    for xx in range(-22, int(w + 23), 45):
        s += l(xx, 100, xx + 22, 151, "#b3ad98", 3)
    s += r(12, 8, w - 24, 74, "#a74533", 3) + text("জলিল টি স্টল", w / 2, 58, 34, "#f0d7a2", True)
    return named("tea-stall", s)


def _tea_counter(w=597, h=581):
    top = h - 150
    s = r(40, top + 14, w - 80, h - top - 14, "#8a5f3a", 3)
    for xx in range(90, int(w - 60), 62):
        s += l(xx, top + 20, xx, h - 6, "#6f4a2c", 3)
    s += r(26, top, w - 52, 20, "#a87446", 4)
    s += poly([(w - 196, top), (w - 84, top), (w - 98, top - 52), (w - 182, top - 52)], "#b5713f")
    s += p(f"M{w - 166} {top - 6}Q{w - 140} {top - 40} {w - 114} {top - 6}Z", "#3a2c22") + e(w - 140, top - 14, 9, 12, "#e8a13a", "none")
    s += E.kettle(w - 140, top - 62, .8)
    s += r(96, top - 8, 190, 8, "#9aa7a3", 3)
    for j in range(3):
        s += r(110 + j * 34, top - 40, 20, 32, "#cfe0dc", 3) + r(113 + j * 34, top - 28, 14, 17, "#b9773f", 0, "none")
    s += E.cup(330, top - 6, .7) + E.cup(372, top - 6, .7)
    return named("tea-counter", s)


def bazaar(avoid_blue=False):
    """E21 with both of the old film's shopfronts removed: a cloth shop on the left, Jalil's tea stall on the right.

    ``avoid_blue`` recolours the one blue shirt hanging in the cloth shop to purple, so that it cannot be mistaken for
    Babu's blue shirt in the shots that show the panjabi (the storyboard's continuity rule). The default is the
    approved Stage 5 place, unchanged."""
    L = V.BUILD["E21"]()
    bg = L["background"]
    for old in (V.shopfront(0, 264, 636, 581, "stationery"), V.shopfront(1323, 264, 597, 581, "frame"),
                r(1500, 918, 196, 102, "#997746", 4)):
        bg = _cut(bg, old)
    for xx in range(1520, 1680, 42):
        bg = _cut(bg, e(xx, 918, 23, 23, "#749043"))
    shop = _cloth_shop()
    if avoid_blue:
        assert shop.count('fill="#4f7f9a"') == 1
        shop = shop.replace('fill="#4f7f9a"', 'fill="#8a6f9a"')
    bg += g(shop, 0, 264) + g(_tea_stall(), 1323, 264)
    mid = g(_tea_counter(), 1323, 264) + _bench(1284, 1012, 290, 139) + _bench(1604, 1012, 280, 139)
    return layers(bg, mid, L["foreground"])


# ------------------------------------------------------------------ 3. tailor (E16 + a cutting table in the foreground)
def tailor():
    L = V.BUILD["E16"]()
    mid = E.table(960, 1062, 1120, 196, "#8a5a36")
    mid += r(640, 846, 150, 22, "#4f7f9a", 5) + l(650, 857, 780, 857, "#d8cdb4", 2)          # folded cloth
    mid += r(1190, 852, 44, 8, "#d3b065", 2) + e(1204, 846, 9, 5, "none", I, 3) + e(1222, 846, 9, 5, "none", I, 3) + l(1214, 842, 1244, 818, I, 4)
    return layers(L["background"], mid, L["foreground"])


# ------------------------------------------------------------------ 4. Rahima's home (E03 yard, E05 room)
def rahima_yard():
    return V.BUILD["E03"]()


def _e05():
    L = V.BUILD["E05"]()
    toy = (r(512, 907, 69, 48, "#9c563c", 5) + e(512, 957, 10, 10, "#63583e") + e(579, 957, 10, 10, "#63583e")
           + p("M534 923Q560 891 571 920", "none", "#d5ad68", 3))
    return _cut(L["background"], toy)


def rahima_room(dark=False):
    bg = _e05()
    return layers(night(bg) if dark else bg)


# ------------------------------------------------------------------ 5. school (new): office, exterior, window on the back lane
def school_office(dark=False):
    bg = room("#dcd6b4", "#9c7f5c", True)
    bg += r(155, 566, 1630, 246, "#9db5a0", 0, "none") + l(155, 566, 1785, 566, "#6f8f7c", 5)
    bg += vent(420, 178, 230, 62) + vent(1240, 178, 230, 62)
    bg += r(236, 270, 520, 262, "#8a6a42", 4) + r(252, 286, 488, 222, "#3d4a44", 2) + r(236, 524, 520, 18, "#a87942", 3)
    bg += text("অফিস", 496, 372, 46, "#e9e4cf", True)
    for yy in (412, 442):
        bg += l(330, yy, 660, yy, "#cfd2c0", 2)
    bg += r(600, 520, 46, 8, "#f1ecd8", 2)
    bg += _door_day(850, 279, 240, 533)
    bg += window(1340, 300, 270, 270, False)
    for j, col in enumerate(("#4f7f9a", "#e9e2cf", "#b95643")):
        bg += r(1362 + j * 6, 556 - j * 13, 96, 12, col, 2)
    bg += r(1500, 548, 84, 22, "#f1ecd8", 2) + l(1542, 548, 1542, 570, I, 2)
    bg += chair(1215, 905, 1.03)
    bg += _bench(250, 900, 400, 120) + _bench(205, 1012, 440, 139)
    mid = E.table(1330, 960, 560, 200, "#8a5a36")
    mid += r(1390, 797, 150, 120, "#7f8f8a", 4) + r(1400, 807, 130, 44, "#93a39d", 3) + r(1400, 861, 130, 44, "#93a39d", 3)
    mid += l(1445, 829, 1485, 829, "#5d6b67", 5) + l(1445, 883, 1485, 883, "#5d6b67", 5)
    if dark:
        bg, mid = night(bg), night(mid)
    return layers(bg, mid)


def school_exterior():
    bg = r(0, 0, 1920, 1080, "#bcd9de", 0, "none")
    bg += p("M0 340Q280 262 600 322Q980 236 1340 318Q1660 258 1920 312V640H0Z", "#8fb277", "none")
    for xx in (110, 420, 1570, 1810):
        bg += bush(xx, 566, 1.3, "#7fa06c")
    bg += r(0, 600, 1920, 480, "#bfa26b", 0, "none") + p("M0 724Q480 680 960 720Q1460 760 1920 708V1080H0Z", "#cdb17a", "none")
    bg += r(300, 404, 1320, 40, "#b5563f", 3) + r(318, 444, 1284, 286, "#e6d9b4", 0)
    bg += r(318, 640, 1284, 90, "#c9b88a", 0) + r(318, 444, 1284, 26, "#8f6f4a", 0)
    for xx in (318, 640, 960, 1280, 1580):
        bg += r(xx, 444, 22, 286, "#b5563f", 2)
    bg += r(288, 730, 1344, 34, "#b29569", 3) + r(470, 764, 980, 26, "#c8af82", 3)
    bg += r(900, 500, 150, 230, "#6f4930", 4) + r(912, 512, 126, 218, "#434b38", 1)
    for xx in (390, 700, 1120, 1420):
        bg += r(xx, 500, 150, 150, "#805336", 3) + r(xx + 10, 510, 130, 130, "#8ecedd", 1) + l(xx + 75, 510, xx + 75, 640, "#456f66", 4)
        bg += r(xx - 46, 500, 46, 150, "#d9b64a", 3) + r(xx + 150, 500, 46, 150, "#d9b64a", 3)
        for yy in range(522, 640, 30):
            bg += l(xx - 40, yy, xx - 6, yy, "#a98a2f", 3) + l(xx + 156, yy, xx + 190, yy, "#a98a2f", 3)
    bg += r(690, 338, 540, 66, "#f1e6c4", 4) + text("আদর্শ উচ্চ বিদ্যালয়", 960, 386, 38, "#3d5a45", True)
    bg += l(730, 404, 730, 432, I, 5) + l(1190, 404, 1190, 432, I, 5)
    bg += l(210, 240, 210, 800, "#8f8f84", 8) + r(212, 250, 112, 68, "#3f7a4a", 2) + e(268, 284, 22, 22, "#b23a32", "none")
    bg += V.pump(120, 940, .7) + V.bucket(250, 990, .6)
    bg += tree(1770, 810, 1.2) + banana(1650, 790, .9)
    bg += _bench(1150, 730, 300, 96)
    return layers(bg)


def school_window():
    """From inside the office through the window: the back lane at dusk (shot 24)."""
    out = dusk(V.BUILD["E15"]()["background"])
    out += r(640, 770, 200, 40, "#b9a98a", 3) + l(640, 782, 840, 782, "#8f8166", 3)      # a low slab by the road
    ox, oy, ow, oh = 430, 150, 1060, 700
    bg = r(0, 0, 1920, 1080, "#6b6250", 0, "none") + p("M0 1080L0 930L1920 930V1080Z", "#5a4a38", "none")
    bg += (f'<defs><clipPath id="school-window-view"><rect x="{ox}" y="{oy}" width="{ow}" height="{oh}"/></clipPath></defs>'
           f'<g clip-path="url(#school-window-view)"><g transform="translate({ox - 560} {oy - 250}) scale(0.9)">{out}</g></g>')
    bg += r(ox - 26, oy - 26, ow + 52, oh + 52, "none", 4, "#7a5636", 22)
    for xx in range(ox + 177, ox + ow, 177):
        bg += l(xx, oy, xx, oy + oh, "#7a5636", 9)
    bg += l(ox, oy + oh * .42, ox + ow, oy + oh * .42, "#7a5636", 9)
    bg += r(ox - 60, oy + oh + 20, ow + 120, 26, "#8a6238", 4)
    bg += r(300, 900, 420, 180, "#5f4a35", 0) + r(280, 884, 460, 22, "#6f563c", 4)
    return layers(bg)


# ------------------------------------------------------------------ 6. hospital (E09 + bed, curtain, counter)
def _hospital_bed(x, y, w=600):
    s = l(x + 14, y - 262, x + 14, y, "#9aa7a3", 12) + l(x + w - 14, y - 196, x + w - 14, y, "#9aa7a3", 12)
    s += r(x + 2, y - 250, 24, 110, "none", 4, "#9aa7a3", 6) + r(x + w - 26, y - 186, 24, 70, "none", 4, "#9aa7a3", 6)
    s += r(x, y - 152, w, 22, "#b9c4c0", 4) + l(x + 40, y - 62, x + w - 40, y - 62, "#9aa7a3", 6)
    s += r(x + 6, y - 180, w - 12, 30, "#f1eee2", 8) + r(x + 22, y - 208, 124, 38, "#fbf8ee", 10)
    s += p(f"M{x + 176} {y - 180}H{x + w - 10}V{y - 142}H{x + 176}Z", "#a9c4cf") + l(x + 176, y - 166, x + w - 10, y - 166, "#8fb0bd", 3)
    return named("hospital-bed", s)


def hospital():
    L = V.BUILD["E09"]()
    bg = L["background"]
    bg += l(350, 452, 1070, 452, "#8f8f84", 6) + r(372, 452, 340, 404, "#7fae9a", 6)
    for xx in range(394, 706, 36):
        bg += l(xx, 462, xx, 846, "#6a9885", 3)
    for xx in range(722, 1060, 34):
        bg += l(xx, 452, xx, 478, "#8f8f84", 3)
    mid = _hospital_bed(380, 1010, 620) + E.stool(1090, 1010, 1.2)
    mid += r(1270, 812, 560, 210, "#8a6a48", 4) + r(1250, 794, 600, 22, "#a98458", 4)
    for xx in range(1330, 1810, 80):
        mid += l(xx, 822, xx, 1014, "#6f5336", 3)
    mid += r(1330, 772, 120, 22, "#f4f0e0", 2) + l(1342, 780, 1438, 780, "#9f9b7b", 2) + l(1342, 788, 1410, 788, "#9f9b7b", 2)
    mid += l(1480, 790, 1530, 776, "#3d5a6b", 5) + r(1600, 764, 70, 30, "#c9b78a", 3) + r(1608, 754, 54, 12, "#a54b37", 2)
    return layers(bg, mid)


def doctor_desk():
    """Top-down insert surface for the prescription hand-off (shot 18)."""
    bg = r(0, 0, 1920, 1080, "#a67c52", 0, "none")
    for yy in (190, 420, 650, 880):
        bg += l(0, yy, 1920, yy, "#8e6741", 3)
    bg += r(0, 0, 1920, 70, "#7d5a38", 0, "none")
    return layers(bg)


# ------------------------------------------------------------------ 7. Kuddus's home: veranda, yard, doorway
def kuddus_veranda():
    """E04 without the old film's portrait and cracked cup, with a cot, a wall hook and an old wooden box."""
    L = V.BUILD["E04"]()
    bg = L["background"]
    bg = _cut(bg, named("P03-anwar-portrait", E.photo(1118, 288, 176, 222)))
    bg = _cut(bg, V.hero_shelf(1088, 571, 290, True), V.hero_shelf(1088, 571, 290, False))
    bg = _cut(bg, woven(164, 665, 171, 100))
    bg = _cut(bg, l(236, 646, 236, 664, I, 3))
    bg = _cut(bg, r(176, 788, 330, 88, "#956239", 5) + quilt(176, 772, 330, 40, "#875468"))
    bg = _cut(bg, chair(1255, 985, .9), chair(1255, 985, 1.03))
    bg += _cot(168, 852, 520)
    bg += e(1752, 372, 8, 8, "#6f6a5c", "none") + p("M1752 372q0 28 20 28q13 0 13-13", "none", "#6f6a5c", 5)
    bg += r(1150, 519, 150, 50, "#8a6238", 4) + l(1150, 536, 1300, 536, "#6f4a2c", 3) + r(1216, 530, 18, 16, "#c1b78a", 3)
    return layers(bg, "", L["foreground"])


def _yard(roof="#8d8478", roof2="#9a9184", wall="#cdb384", hay=True, mango=True):
    """A yard with the house on the far side. The house is drawn 1.4x so that an adult standing at the veranda is
    about scale 0.35, while adults in the foreground are drawn at scale 1.0 to 1.15."""
    bg = r(0, 0, 1920, 1080, "#bcd8dc", 0, "none")
    bg += p("M0 318Q240 262 470 316Q760 228 1040 304Q1340 226 1640 306Q1800 262 1920 290V640H0Z", "#8cae73", "none")
    bg += r(0, 610, 1920, 470, "#c3a069", 0, "none") + p("M0 762Q420 702 900 762Q1400 822 1920 744V1080H0Z", "#d2b47e", "none")
    h = poly([(560, 470), (700, 356), (1380, 356), (1520, 470)], roof)
    for xx in range(700, 1380, 52):
        h += l(xx, 366, xx + 60, 458, "#b0a797", 3)
    h += l(694, 350, 1386, 350, "#6b6256", 10) + r(590, 470, 900, 250, wall, 0)
    for xx in range(600, 1480, 26):
        h += l(xx, 478, xx, 716, "#b79c6c", 2)
    h += poly([(540, 520), (1560, 520), (1600, 582), (500, 582)], roof2)
    for xx in range(548, 1556, 57):
        h += l(xx, 530, xx + 22, 574, "#bdb5a4", 3)
    h += r(560, 582, 960, 138, "#bfa474", 0) + window(700, 606, 130, 90, False) + door(1180, 586, 80, 134)
    for xx in (560, 1060, 1560):
        h += r(xx, 582, 16, 138, "#855c37", 3)
    h += r(520, 720, 1060, 30, "#b29569", 3) + r(500, 750, 1100, 26, "#c8af82", 3)
    h += chair(900, 720, .27) + V.pot(1470, 716, .45, plant=True) + V.pitcher(1512, 718, .4)
    bg += g(h, 1050 - 1050 * 1.4, 720 - 720 * 1.4, 1.4)
    if hay:
        bg += _haystack(1730, 850, 1.05)
    if mango:
        bg += tree(170, 810, 1.25) + banana(330, 790, 1.0)
    else:
        bg += palm(180, 820, 1.1) + banana(330, 790, .9)
    bg += fence(40, 905, 420, 150) + fence(1500, 960, 400, 150)
    return layers(bg, "", leaf_fg())


def kuddus_yard():
    return _yard()


def relative_yard():
    return _yard(roof="#7f979c", roof2="#8fa6a8", wall="#d6c59a", hay=False, mango=False)


def _almirah(x, y, w=330, h=540):
    """An old wooden almirah. Anchor: the top-left corner."""
    s = r(x - 12, y - 22, w + 24, 26, "#6f4a2c", 4) + r(x, y, w, h, "#8a5f3a", 4) + l(x + w / 2, y + 8, x + w / 2, y + h - 8, "#6f4a2c", 3)
    for xx in (x + w * .27, x + w * .73):
        s += r(xx - w * .16, y + 40, w * .32, h * .38, "none", 3, "#6f4a2c", 2)
        s += r(xx - w * .16, y + h * .52, w * .32, h * .36, "none", 3, "#6f4a2c", 2)
    s += e(x + w / 2 - 14, y + h * .47, 5, 9, "#c1b78a", "none") + e(x + w / 2 + 14, y + h * .47, 5, 9, "#c1b78a", "none")
    s += r(x + 8, y + h - 22, w - 16, 22, "#6f4a2c", 0, "none")
    return named("almirah", s)


def kuddus_doorway(furnished=False):
    """From inside Kuddus's room through the open door: the yard, the haystack and the way out (shot 44).
    ``furnished`` adds the wooden bed and the old almirah that the narration names in shot 36."""
    out = _yard()["background"]
    ox, oy, ow, oh = 690, 150, 540, 700
    bg = r(0, 0, 1920, 1080, "#5b4630", 0, "none") + p("M0 850H1920V1080H0Z", "#7a5a3c", "none")
    bg += (f'<defs><clipPath id="kuddus-door-view"><rect x="{ox}" y="{oy}" width="{ow}" height="{oh}"/></clipPath></defs>'
           f'<g clip-path="url(#kuddus-door-view)"><g transform="translate({ox - 1290} {oy - 400})">{out}</g></g>')
    bg += r(ox - 30, oy - 30, ow + 60, oh + 30, "none", 4, "#6f4930", 26)
    bg += poly([(ox + 3, oy + 4), (ox + 150, oy + 40), (ox + 150, oy + oh - 14), (ox + 3, oy + oh)], "#9e6339")
    for yy in (oy + 70, oy + oh * .54):
        bg += poly([(ox + 16, yy), (ox + 128, yy + 18), (ox + 128, yy + 150), (ox + 16, yy + 138)], "#895030")
    bg += r(ox - 60, oy + oh, ow + 120, 24, "#bc9a68", 3)
    if furnished:
        bg += dusk(_cot(110, 1010, 520) + _almirah(1440, 310))
    return layers(bg)


def kuddus_front():
    """The room's front seen from the yard: the open door on the right, the old hook beside it, a corner of the
    empty bed inside, the empty courtyard on the left and the village beyond (shot 70)."""
    bg = r(0, 0, 1920, 1080, "#bcd8dc", 0, "none")
    bg += p("M0 330Q300 250 620 320Q900 262 1180 318V660H0Z", "#8cae73", "none")
    for xx in (120, 520, 860):
        bg += bush(xx, 600, 1.2, "#7fa06c")
    bg += tree(230, 640, .95, "#4f7d47") + banana(520, 630, .75) + palm(820, 610, .7)
    bg += r(0, 640, 1920, 440, "#c3a069", 0, "none") + p("M0 790Q480 740 960 800Q1400 850 1920 780V1080H0Z", "#d2b47e", "none")
    bg += fence(0, 700, 1060, 120)
    bg += poly([(1040, 200), (1920, 200), (1920, 70), (1110, 70)], "#8d8478")
    for xx in range(1100, 1920, 52):
        bg += l(xx, 78, xx - 40, 192, "#b0a797", 3)
    bg += r(1060, 200, 860, 600, "#cdb384", 0)
    for xx in range(1076, 1920, 26):
        bg += l(xx, 208, xx, 796, "#b79c6c", 2)
    bg += r(1030, 800, 890, 40, "#b29569", 3) + r(1000, 840, 920, 26, "#c8af82", 3)
    bg += r(1100, 420, 130, 150, "#6f4930", 4) + r(1110, 430, 110, 130, "#3f6b55", 2) + l(1165, 430, 1165, 560, "#276f6b", 3)
    for yy in range(446, 560, 22):
        bg += l(1116, yy, 1214, yy, "#276f6b", 2)
    ox, oy, ow, oh = 1420, 270, 240, 530
    bg += r(ox - 18, oy - 18, ow + 36, oh + 18, "#6f4930", 4) + r(ox, oy, ow, oh, "#4a3a2a", 0, "none")
    bg += (r(ox + 40, oy + oh - 90, 200, 24, "#8a6238", 3) + r(ox + 44, oy + oh - 114, 196, 26, "#d9cdb0", 6)
           + l(ox + 52, oy + oh - 66, ox + 52, oy + oh, "#7d5632", 9) + l(ox + 228, oy + oh - 66, ox + 228, oy + oh, "#7d5632", 9))
    bg += poly([(ox, oy), (ox - 150, oy + 26), (ox - 150, oy + oh - 8), (ox, oy + oh)], "#9e6339")
    for yy in (oy + 50, oy + oh * .54):
        bg += poly([(ox - 12, yy), (ox - 130, yy + 18), (ox - 130, yy + 150), (ox - 12, yy + 138)], "#895030")
    bg += e(1760, 400, 8, 8, "#6f6a5c", "none") + p("M1760 400q0 28 20 28q13 0 13-13", "none", "#6f6a5c", 5)
    return layers(bg, "", leaf_fg())


# ------------------------------------------------------------------ 8. lane, bus stand, workshop, city room
def lane(dark=False):
    L = V.BUILD["E15"]()
    return layers(night(L["background"]) if dark else L["background"], "", night(L["foreground"]) if dark else L["foreground"])


def bus_stand():
    bg = r(0, 0, 1920, 1080, "#c5d6d6", 0, "none")
    bg += p("M0 366Q300 296 600 352Q1000 276 1400 350Q1700 304 1920 334V600H0Z", "#93ad86", "none")
    for xx, ww, hh, col in ((60, 260, 150, "#c9b78a"), (350, 210, 120, "#bfae86"), (980, 240, 140, "#d0bf95"), (1250, 200, 118, "#c2b088")):
        bg += r(xx, 590 - hh, ww, hh, col, 0) + r(xx - 10, 578 - hh, ww + 20, 16, "#8a8f86", 2)
        for j in range(1, 3):
            bg += r(xx + j * ww / 3 - 26, 590 - hh + 34, 52, hh - 34, "#6f7f74", 2)
    bg += r(0, 590, 1920, 490, "#b9a37c", 0, "none")
    bg += p("M0 800L1920 740V1080H0Z", "#a39c90", "none") + p("M0 930L1920 884V1080H0Z", "#968f83", "none")
    for xx in range(120, 1900, 260):
        bg += l(xx, 962, xx + 110, 958, "#d9d2bd", 5)
    # waiting shed with the stand sign
    bg += poly([(250, 470), (930, 470), (990, 540), (200, 540)], "#8f8a76")
    for xx in range(270, 930, 60):
        bg += l(xx, 480, xx + 22, 532, "#b3ad98", 3)
    for xx in (262, 590, 918):
        bg += l(xx, 540, xx, 880, "#756547", 12)
    bg += r(450, 400, 400, 70, "#f1e6c4", 4) + text("বাস স্ট্যান্ড", 650, 450, 40, "#3d5a45", True)
    bg += l(490, 470, 490, 500, I, 5) + l(810, 470, 810, 500, I, 5)
    bg += _bench(330, 880, 520, 130, back=True)
    # the bus, parked on the right
    bg += r(1090, 420, 900, 330, "#e9e6da", 26) + r(1090, 600, 900, 30, "#b0473a", 0)
    bg += r(1120, 456, 800, 118, "#3f4f55", 10) + r(1120, 456, 150, 118, "#566a70", 10)
    for xx in range(1300, 1900, 112):
        bg += l(xx, 456, xx, 574, "#e9e6da", 8)
    bg += r(1140, 640, 90, 100, "#566a70", 6) + l(1185, 640, 1185, 740, "#e9e6da", 5)
    for xx in (1290, 1790):
        bg += e(xx, 760, 56, 56, "#3b3a36") + e(xx, 760, 26, 26, "#9a9a92")
    bg += l(1760, 150, 1760, 880, "#756547", 11) + p("M0 250Q900 420 1760 230Q1860 250 1920 240", "none", "#535c4a", 3)
    bg += r(1740, 240, 44, 66, "#b8ad7d", 3)
    bg += tree(70, 700, 1.0, "#4f7d47")
    return layers(bg)


def workshop():
    """A small repair workshop corner: a bench, a vise, a tool board, parts boxes and two tyres. No heavy machinery."""
    bg = room("#c9c7ad", "#8f8a7c")
    bg += r(300, 250, 640, 270, "#b9a77c", 4)
    bg += l(380, 300, 380, 440, "#6f6a5c", 9) + e(380, 290, 20, 20, "none", "#6f6a5c", 7)                      # spanner
    bg += l(470, 300, 470, 380, "#8a6238", 10) + r(440, 380, 60, 34, "#6f6a5c", 5)                              # hammer
    bg += l(580, 310, 640, 420, "#6f6a5c", 8) + l(600, 300, 660, 410, "#6f6a5c", 8)                              # pliers
    bg += e(760, 350, 46, 46, "none", "#6f6a5c", 9) + l(760, 396, 760, 450, "#6f6a5c", 9)                        # ring spanner
    bg += r(180, 700, 900, 40, "#8a6238", 4) + r(200, 740, 860, 150, "#7a5632", 4) + r(200, 880, 860, 22, "#8a6238", 4)
    bg += r(250, 740, 26, 140, "#6f4a2c", 0) + r(984, 740, 26, 140, "#6f4a2c", 0)
    bg += poly([(300, 700), (420, 700), (410, 640), (310, 640)], "#7f8f8a") + r(330, 610, 60, 34, "#93a39d", 4) + l(300, 628, 262, 628, "#7f8f8a", 9)
    bg += r(700, 664, 120, 36, "#b95643", 4) + r(720, 650, 80, 16, "#8a6a42", 3)
    bg += V.shelf(1300, 400, 400)
    for j, col in enumerate(("#4f7f9a", "#c0a64f", "#68864f", "#b65a42")):
        bg += r(1320 + j * 92, 336, 76, 62, col, 4) + r(1330 + j * 92, 350, 56, 18, "#f1e6c4", 1, "none")
    bg += e(1500, 600, 78, 78, "none", "#3b3a36", 22) + e(1500, 600, 36, 36, "none", "#8f8f84", 8)
    bg += e(1640, 640, 70, 70, "none", "#3b3a36", 20) + e(1640, 640, 32, 32, "none", "#8f8f84", 8)
    bg += E.stool(1180, 1000, .8) + V.jar(520, 876, .6)
    return layers(bg)


def city_room():
    """Rashed's rented room at night: a cot, a small table and a hurricane lantern (shot 51, third part)."""
    bg = room("#d9c79a", "#a8875f", True)
    bg += window(260, 320, 250, 260, True, True) + door(1480, 279, 230, 533)
    bg += _cot(820, 900, 560) + E.table(1250, 990, 360, 190, "#8a5a36")
    bg += V.hurricane(1250, 800, .8)
    bg = night(bg)
    bg += e(1250, 766, 10, 26, "#f5c65e", "none") + e(1250, 766, 60, 60, "#f5c65e", "none").replace("/>", ' fill-opacity="0.16"/>')
    return layers(bg)


# ------------------------------------------------------------------ registry
def _shots(*a):
    return list(a)


PLACES = {
    "cemetery": dict(bn="কবরস্থান", en="Village cemetery", base="new", research="assumption", build=cemetery,
                     shots=_shots(1, 2, 3, 4, 5, 61), ground=900,
                     notes=["Open ground, low earthen mounds with a plain bamboo marker, a fresh grave with its heap of dug "
                            "soil, a bamboo fence, far trees and two tin roofs. No masonry, marble, dome or Arabic ornament.",
                            "The composition keeps a large empty area: open sky above, open ground on both sides of the grave.",
                            "Design assumption: no rural Bangladeshi earthen-grave reference was found (research/visual_research.md)."]),
    "bazaar": dict(bn="বাজার ও চায়ের দোকান", en="Bazaar and Jalil's tea stall", base="E21 (neutralised)", research="usable",
                   build=bazaar, shots=_shots(6, 7, 8, 9, 10, 11, 12, 13, 14, 35, 45, 54, 58, 62, 63, 64, 65), ground=1000,
                   notes=["Both of the old film's shopfronts are removed. The left becomes an ordinary cloth shop (shot 13); "
                          "the right becomes the tea stall: bamboo posts, weathered tin awning, woven back wall, a low wooden "
                          "counter, a kettle on a clay stove, tumblers in a tray, cups, a paan-and-cigarette shelf, hanging "
                          "snack packets, a signboard and two benches in front.",
                          "In the tea-stall framings the camera sits on the right two thirds, so the lane fills the left of the "
                          "frame and the stall the right, as the storyboard asks.",
                          "The sign reads 'জলিল টি স্টল'. Change the wording if you prefer a plain 'চা' board."]),
    "tailor": dict(bn="দর্জির দোকান", en="Tailor's workspace", base="E16 + cutting table", research="assumption", build=tailor,
                   shots=_shots(55, 56), ground=1000,
                   notes=["The library's sewing room with a cutting table added in the foreground; the sewing machine stays "
                          "behind it. The table is a midground layer, so the tailor stands behind it and customers in front.",
                          "Not researched: the base is the library's film-used E16."]),
    "rahima_yard": dict(bn="রহিমার উঠান", en="Rahima's yard", base="E03 (unchanged)", research="library", build=rahima_yard,
                        shots=_shots(15), ground=960,
                        notes=["The library homestead, unchanged: tin roof, veranda, bamboo fence, tube well, clothesline."]),
    "rahima_room": dict(bn="রহিমার ঘর", en="Rahima's room", base="E05 (toy cart removed)", research="library", build=rahima_room,
                        shots=_shots(16, 17, 19, 21, 22), ground=985,
                        notes=["The library room with the toy cart removed: the room belongs to a seventeen-year-old son, and the "
                               "cart belonged to the old film's child. The low quilted cot, trunk, shelf and mat stay.",
                               "A night version is produced with the night palette (shot 21)."]),
    "school_office": dict(bn="স্কুল অফিস", en="School office", base="new", research="usable", build=school_office,
                          shots=_shots(20, 27, 28, 29, 30, 31, 32, 33, 34, 52), ground=985,
                          notes=["Old wooden table with a two-drawer iron unit, a blackboard on the wall, two wooden benches, "
                                 "notebooks on the window sill and a plain open door with daylight outside, in the middle of "
                                 "the wall so shot 30 can centre it. The table is a midground layer: the Head Sir sits "
                                 "behind it, students stand in front of it.",
                                 "The school name on the exterior sign is a placeholder."]),
    "school_exterior": dict(bn="স্কুলের বাইরে", en="School exterior", base="new", research="usable", build=school_exterior,
                            shots=_shots(23, 24), ground=960,
                            notes=["Single-storey building, red roof band and pillars, veranda, yellow shutters, a Bengali "
                                   "signboard on the roof, a flagpole, a tube well and a field.",
                                   "The sign reads 'আদর্শ উচ্চ বিদ্যালয়' as a placeholder name."]),
    "school_window": dict(bn="পেছনের গলি (জানালা)", en="Window on the back lane", base="new (E15 inside)", research="usable",
                          build=school_window, shots=_shots(24), ground=900,
                          notes=["The office window in the foreground; the library lane at dusk inside the frame, where Kuddus "
                                 "sits on a low slab by the road (floor sitting is not a runtime pose)."]),
    "hospital": dict(bn="হাসপাতাল", en="District hospital", base="E09 + bed, curtain, counter", research="library", build=hospital,
                     shots=_shots(25, 26), ground=1000,
                     notes=["The library corridor with a hospital bed, a half-drawn privacy curtain on a rail, a stool and a "
                            "counter with a prescription pad, pen and medicine box.",
                            "The bed stands in the corridor, which is how overcrowded district hospitals work; say if you want "
                            "a separate ward view instead."]),
    "doctor_desk": dict(bn="ডাক্তারের টেবিল", en="Village doctor's desk (insert)", base="new", research="assumption",
                        build=doctor_desk, shots=_shots(18), ground=1000,
                        notes=["A plain wooden surface seen from above for the prescription hand-off; the prescription, pen and "
                               "medicine slip are props added at the key-scene stage."]),
    "kuddus_veranda": dict(bn="কুদ্দুসের বারান্দা", en="Kuddus's veranda", base="E04 (neutralised)", research="library",
                           build=kuddus_veranda, shots=_shots(36, 37, 38, 39, 40, 41, 42, 43, 46, 47, 49, 50, 57, 60, 66, 67, 68, 70),
                           ground=985,
                           notes=["The old film's portrait and cracked cup are removed. Chair, door, alna, lantern, shelf and mat "
                                  "stay. Added: a wooden cot with pillow and quilt (shots 46-47), an iron hook beside the door "
                                  "(shot 70) and an old wooden box on the shelf (shot 50). The chair is redrawn at the size "
                                  "of a 160 cm adult drawn at scale 1.0.",
                                  "The door is on the right, as shot 70 asks."]),
    "kuddus_yard": dict(bn="কুদ্দুসের উঠান", en="Kuddus's yard", base="new", research="assumption", build=kuddus_yard,
                        shots=_shots(36, 39, 53, 59, 66, 69), ground=960,
                        notes=["A smaller, older house than Rahima's: a rust-brown tin roof, mud-coloured walls, a haystack and "
                               "a mango tree, no tube well. It must not be confused with E03."]),
    "kuddus_doorway": dict(bn="দরজা দিয়ে বাইরের উঠান", en="Doorway to the yard", base="new", research="assumption",
                           build=kuddus_doorway, shots=_shots(44), ground=850,
                           notes=["Seen from inside the room: the open door, the yard and the haystack beyond. Babu stands in "
                                  "the doorway with his back to the camera.",
                                  "A furnished variant adds the wooden bed and the old almirah (proposed with the Stage 6 board)."]),
    "kuddus_front": dict(bn="ঘরের সামনে (উঠান থেকে)", en="The room's front from the yard", base="new", research="assumption",
                         build=kuddus_front, shots=_shots(70), ground=880,
                         notes=["The open door on the right, the old hook beside it, a corner of the empty bed inside, the "
                                "empty courtyard on the left, the bamboo fence and the village beyond. The storyboard asks for "
                                "this composition in the final shot; the Stage 5 pack showed shot 70 on the veranda instead.",
                                "Proposed with the Stage 6 board; not part of the approved Stage 5 pack."]),
    "relative_yard": dict(bn="আত্মীয়ের উঠান", en="A relative's yard", base="new", research="assumption", build=relative_yard,
                          shots=_shots(45), ground=960,
                          notes=["The same house type as Kuddus's with a blue-grey roof, a palm instead of a mango tree and no "
                                 "haystack."]),
    "lane": dict(bn="গ্রামের গলি", en="Village lane", base="E15 (unchanged)", research="library", build=lane,
                  shots=_shots(51), ground=1000, notes=["The library lane, unchanged (Rashed leaving for the city)."]),
    "lane_night": dict(bn="গলি (রাত)", en="Village lane at night", base="E15 + night palette", research="library",
                       build=lambda: lane(True), shots=_shots(23), ground=1000,
                       notes=["The same lane in the night palette (shot 23). The library's night map does not cover the "
                              "lane's colours, so film/places.py adds one fixed darkening for every unmapped colour."]),
    "bus_stand": dict(bn="বাসস্ট্যান্ড", en="Bus stand", base="new", research="partial", build=bus_stand,
                      shots=_shots(45, 48), ground=1000,
                      notes=["Open ground, a tin-roofed waiting shed with a bench and a sign, a plain district bus on the right, "
                             "shops across the road and a street lamp.",
                             "Research was partial (one Bangladesh roadside photo, one rural West Bengal stand)."]),
    "workshop": dict(bn="ওয়ার্কশপ", en="City workshop", base="new", research="assumption", build=workshop,
                     shots=_shots(51), ground=1000,
                     notes=["A small modular corner: a workbench with a vise, a tool board, parts boxes, two tyres and a stool. "
                            "No heavy machinery, as the storyboard asks. Not researched."]),
    "city_room": dict(bn="শহরের ঘর (রাত)", en="Rented room in the city at night", base="new", research="assumption",
                      build=city_room, shots=_shots(51), ground=990,
                      notes=["A small room with a cot, a table and a hurricane lantern, in the night palette."]),
}
