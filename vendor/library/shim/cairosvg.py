"""Render with resvg (the `resvg-py` wheel) instead of CairoSVG.

The approved character, environment and key-scene sheets were rendered with resvg, so the film's frames are rendered
with the same rasteriser on the local machine and on the remote runners: a frame of an approved picture is then the
approved picture, pixel for pixel. `svg2png(bytestring=...)` keeps the CairoSVG call signature the scripts use.
"""
import resvg_py


def svg2png(bytestring=None, **kw):
    return resvg_py.svg_to_bytes(svg_string=bytestring.decode("utf-8"))
