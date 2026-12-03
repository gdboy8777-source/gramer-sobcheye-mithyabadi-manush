"""The scene of every sub-shot at a frame: what `film.stage.render_frame` needs (place, items, camera).

Two kinds of composition:

* the 28 approved key-scene panels (`film.panels`), for every sub-shot the plan says shows an approved panel picture.
  The film frame of such a sub-shot is the approved picture seen through the sub-shot's camera;
* a layout for every other sub-shot: the place the plan names, the figures the plan's `**Layers:**` line states
  (`film.plan.FIGS`) in a neutral pose, and the lying form where the plan has one (`film.plan.BED`).

Acting (poses, expressions, hands, props in motion) is Stage 8; it replaces the neutral layout of a sub-shot.
"""
from film import cast as K
from film import plan as P
from film import props as PR  # noqa: E402
from film.panels import PANEL_BUILDS
from film.stage import fig, prop
from film.timeline import camera_at, ease

# sub-shot label -> approved panel. A panel whose picture covers several sub-shots is used for each of them.
PANEL_FOR = {
    "01": "01", "05a": "05", "05b": "05", "13a": "13a", "13b": "13b", "20": "20", "24a": "24a", "24b": "24b",
    "25a": "25a", "25b": "25b", "26a": "26a", "26b": "26b", "29": "29", "31": "31", "36a": "36a", "36b": "36b",
    "37": "37",
    "48a": "49",   # the plan: "48a kuddus_veranda, the present-day two-shot of panel 49"
    "48b": "48", "49a": "49", "49b": "49",   # 49b is the push-in that starts on panel 49's frame
    "56": "56",
    "57a": "58", "57b": "58",   # the plan's 57: the positions of approved panel 58, "57b the same, closer"
    "58a": "58", "58b": "58",   # 58b is the reframe that starts on panel 58's frame
    "60": "58",                 # the empty room: the glass and the shirt are where 57 and 58 left them
    "59": "59", "63a": "63", "63b": "63", "63c": "63",
    "64a": "64", "64b": "64", "65a": "65", "65b": "65", "65c": "65",   # 65b is a cut inside panel 65's picture
    "66a": "66a", "66b": "66b",
    "68b": "66b",               # the plan's 68b: "Rashed seated on the stool behind the open box, as in 66b"
    "67": "67", "70": "70",
}
# a panel builder argument for a sub-shot that is not the panel's own moment
PANEL_ARGS = {"63a": dict(rashed="seated"), "60": dict(rashed=False, body=False), "68b": dict(view="profile")}
# the spoken title sits over the sky of shot 01 for 2.75 s, then clears before S001 (approved panel 01)
TITLE_FRAMES = 66

VIEW = {"p": "profile", "b": "back", "q": "threequarter"}


def _figure(t, sub, frame):
    """One entry of `film.plan.FIGS` as items. A walking figure is placed along its path at `frame`."""
    if t[0] == "box":            # a head box of the lying form, for the framing check only
        return []
    vid, x, g, scale, flags = t[:5]
    if len(t) == 7:
        u = ease((frame - sub["start"]) / max(1, sub["end"] - 1 - sub["start"]))
        x, g = x + (t[5] - x) * u, g + (t[6] - g) * u
    view = next((VIEW[c] for c in flags if c in VIEW), "front")
    seat = g if "s" in flags else None
    layer = "back" if "B" in flags else ("front" if seat is None and g > 1080 else "mid2")
    return fig(vid, x, ground=g, scale=scale, view=view, seat=seat, layer=layer)


def _bed(label):
    args = dict(P.BED[label])
    for key in ("skin", "hair"):
        if isinstance(args.get(key), str) and not args[key].startswith("#"):
            args[key] = K.CAST[args[key]][key]
    return prop(PR.bed_form(**args))


def build(sub, frame):
    """The scene of sub-shot `sub` at `frame`: dict(place, items, camera, inside, window)."""
    camera = camera_at(sub, frame)
    pid = PANEL_FOR.get(sub["label"])
    if pid:
        b = PANEL_BUILDS[pid](**PANEL_ARGS.get(sub["label"], {}))
        items = [it for it in b.get("items", ()) if not it.board]
        if sub["label"] == "01" and frame >= TITLE_FRAMES:
            items = [it for it in items if it.layer != "over"]      # the title has cleared
        return dict(place=b["place"], items=items, camera=camera, inside=b.get("inside"), window=b.get("window", False))
    items = []
    if sub["label"] in P.BED:
        items += _bed(sub["label"])
    for t in P.FIGS.get(sub["label"], ()):
        items += _figure(t, sub, frame)
    return dict(place=P.place_tuple(sub["place"]), items=items, camera=camera)
