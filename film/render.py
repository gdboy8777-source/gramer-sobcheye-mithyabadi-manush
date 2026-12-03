"""The film's frames: each frame of the timeline as a 1920x1080 RGB image.

A frame is the scene of its sub-shot (`film.shots.build`) rendered by the pinned runtime (`film.stage.frame_svg`).
The plan's two kinds of transition are applied here: the fade from black over f0-12 and the three 12-frame
cross-dissolves. Identical pictures are rasterised once and reused, so a locked-off shot costs one render.
"""
import hashlib
from collections import OrderedDict
from io import BytesIO

import cairosvg
from PIL import Image

from film import timeline as T
from film.shots import build
from film.stage import frame_svg

_CACHE = OrderedDict()
_CACHE_SIZE = 6


def _rgb(svg):
    """The SVG rasterised to RGB bytes (1920x1080x3), cached by the SVG's own hash."""
    key = hashlib.sha1(svg.encode()).hexdigest()
    data = _CACHE.get(key)
    if data is None:
        png = cairosvg.svg2png(bytestring=svg.encode())
        data = Image.open(BytesIO(png)).convert("RGB").tobytes()
        _CACHE[key] = data
        if len(_CACHE) > _CACHE_SIZE:
            _CACHE.popitem(last=False)
    else:
        _CACHE.move_to_end(key)
    return data


def _image(svg):
    return Image.frombytes("RGB", (T.WIDTH, T.HEIGHT), _rgb(svg))


def scene_svg(sub, frame):
    """The SVG of one sub-shot at one frame (no transition applied)."""
    return frame_svg(**build(sub, frame))


def frame_image(frame, tl=None):
    """Frame `frame` of the film as an RGB image, transitions included."""
    tl = tl or T.load()
    assert 0 <= frame < tl.frames, frame
    d = tl.dissolve_at(frame)
    if d:
        out, inc, alpha = d
        im = Image.blend(_image(scene_svg(out, frame)), _image(scene_svg(inc, frame)), alpha)
    else:
        im = _image(scene_svg(tl.subshot_at(frame), frame))
    k = tl.fade_at(frame)
    if k < 1.0:
        im = Image.blend(Image.new("RGB", im.size), im, k)
    return im


def frame_bytes(frame, tl=None):
    """Frame `frame` as raw RGB24 bytes, ready for an ffmpeg rawvideo pipe."""
    return frame_image(frame, tl).tobytes()
