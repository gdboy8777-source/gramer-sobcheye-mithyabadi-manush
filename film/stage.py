"""The stage: the camera, items, figures and the frame renderer.

Shared by the key-scene board (scripts/make_keyscene_board.py) and the film renderer (film/render.py), so that an
approved panel and the film's frame of the same picture are composed by the same code.
"""
import sys
from copy import deepcopy
from functools import lru_cache
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from film import cast as K  # noqa: E402
from film import places as PL  # noqa: E402
import cairosvg  # noqa: E402
from PIL import Image  # noqa: E402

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
    def __init__(self, layer, svg, board=False):
        self.layer, self.svg = layer, svg
        self.board = board      # a board annotation (a dashed end-frame rectangle), never drawn in the film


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


@lru_cache(maxsize=None)
def _place_layers(pid, args):
    L = PL.PLACES[pid]["build"](*args)
    return L.get("background", ""), L.get("midground", ""), L.get("foreground", "")


def place_layers(place):
    """The built place as (background, midground, foreground) SVG strings. ``place`` is an id or ``(id, *args)``."""
    pid, args = (place, ()) if isinstance(place, str) else (place[0], tuple(place[1:]))
    return _place_layers(pid, args)


def frame_svg(place, items=(), camera=(960, 540, 1.0), inside=None, window=False):
    """The SVG of one frame. ``inside`` is drawn inside the window view of ``school_window``."""
    bg, mid, fg = place_layers(place)
    if window:
        # after the closing tag of the scaled view, before the closing tag of the clip group: stage coordinates, clipped
        j = bg.rindex("</g></g>", 0, bg.index('fill="none" stroke="#7a5636"')) + 4
        bg = bg[:j] + (inside or "") + bg[j:]
    parts = dict(bg=bg, back="", mid=mid, mid2="", fg=fg, front="", over="")
    for it in items:
        parts[it.layer] += it.svg
    cx, cy, z = clamp_cam(camera)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">'
            f'<g transform="translate({960 - cx * z:.2f} {540 - cy * z:.2f}) scale({z})">' + "".join(parts[k] for k in ORDER) + "</g></svg>")


def render_frame(place, items=(), camera=(960, 540, 1.0), size=(1920, 1080), inside=None, window=False):
    """One frame as an RGB image: the place, the items and the camera, rendered at 1920x1080 and resized to ``size``."""
    png = cairosvg.svg2png(bytestring=frame_svg(place, items, camera, inside, window).encode())
    im = Image.open(BytesIO(png)).convert("RGB")
    return im if tuple(size) == im.size else im.resize(size, Image.LANCZOS)
