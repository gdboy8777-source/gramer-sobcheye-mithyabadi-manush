"""The film's timeline: 23,198 frames at 24 fps, cut into the sub-shots of the camera plan.

Timing comes from `production/shot_timing.json` (the audio is the timing source) and the cuts and cameras from
`production/camera_plan.md` (the authority). This module only reads them; it never guesses a frame.
"""
import bisect
import json
from functools import lru_cache
from pathlib import Path

from film import plan as P
from film.stage import clamp_cam

ROOT = Path(__file__).resolve().parents[1]
FPS = 24
WIDTH, HEIGHT = 1920, 1080

FADE_IN = (0, 12)                              # block 01: "fade from black over f0-12"
DISSOLVE_FRAMES = 12                           # blocks 12, 39, 47: "12-frame cross-dissolve centred on f<cut>"
DISSOLVE_CUTS = (2562, 12473, 14793)           # the cut frames those three dissolves are centred on


def ease(t):
    """Cubic ease-in-out on [0, 1] (the plan's easing for camera moves)."""
    t = min(1.0, max(0.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


class Timeline:
    def __init__(self):
        timing = json.loads((ROOT / "production" / "shot_timing.json").read_text(encoding="utf-8"))
        text = (ROOT / "production" / "camera_plan.md").read_text(encoding="utf-8")
        self.timing = timing
        self.frames = timing["total_frames"]
        self.shots = timing["shots"]
        self.subshots = P.parse_subshots(text, timing)
        for s in self.subshots:
            s["place"] = P.PLACE_SUB.get(s["label"], P.PLACE[s["entry"]])
        self._check()
        self._starts = [s["start"] for s in self.subshots]
        half = DISSOLVE_FRAMES // 2
        self.dissolves = []
        for cut in DISSOLVE_CUTS:
            out, inc = self.subshot_at(cut - half), self.subshot_at(cut)
            assert out["end"] == cut and inc["start"] == cut, (cut, out["label"], inc["label"])
            self.dissolves.append((cut - half, cut + half, out, inc))

    def _check(self):
        subs = self.subshots
        assert subs[0]["start"] == 0 and subs[-1]["end"] == self.frames, (subs[0]["start"], subs[-1]["end"])
        for a, b in zip(subs, subs[1:]):
            if a["labels"] == b["labels"]:          # the two labels of one take (64a/64b): the same frames
                assert a["start"] == b["start"] and a["end"] == b["end"]
                continue
            assert a["end"] == b["start"] and b["start"] > a["start"], (a["label"], a["end"], b["label"], b["start"])
        assert len({s["label"] for s in subs}) == len(subs)

    def subshot_at(self, frame):
        """The sub-shot that shows `frame` (the first label of a two-label take)."""
        i = bisect.bisect_right(self._starts, frame) - 1
        assert i >= 0, frame
        while i and self._starts[i - 1] == self._starts[i]:
            i -= 1
        return self.subshots[i]

    def subshot(self, label):
        return next(s for s in self.subshots if s["label"] == label)

    def camera_at(self, sub, frame):
        """The camera of `sub` at `frame`: (cx, cy, zoom), clamped to the stage."""
        if sub["cam_end"] is None:
            return clamp_cam(sub["cam"])
        a, b = sub["move"]
        u = ease((frame - a) / (b - a))
        c0, c1 = sub["cam"], sub["cam_end"]
        return clamp_cam((c0[0] + (c1[0] - c0[0]) * u, c0[1] + (c1[1] - c0[1]) * u, c0[2] * (c1[2] / c0[2]) ** u))

    def dissolve_at(self, frame):
        """`(outgoing, incoming, alpha)` while `frame` is inside a cross-dissolve, else None.

        `alpha` is the share of the incoming picture: 1/13 on the first of the 12 frames, 12/13 on the last.
        """
        for a, b, out, inc in self.dissolves:
            if a <= frame < b:
                return out, inc, (frame - a + 1) / (DISSOLVE_FRAMES + 1)
        return None

    def fade_at(self, frame):
        """Picture brightness: the fade from black over f0-12, then 1."""
        if FADE_IN[0] <= frame < FADE_IN[1]:
            return (frame - FADE_IN[0] + 1) / (FADE_IN[1] - FADE_IN[0] + 1)
        return 1.0

    def segments(self, frames_per_segment):
        """Deterministic frame ranges `(index, start, end)` covering the film; the last one may be shorter."""
        return [(i, a, min(a + frames_per_segment, self.frames))
                for i, a in enumerate(range(0, self.frames, frames_per_segment))]


@lru_cache(maxsize=None)
def load():
    return Timeline()


def camera_at(sub, frame):
    """The camera of sub-shot `sub` at `frame` (see `Timeline.camera_at`)."""
    return load().camera_at(sub, frame)
