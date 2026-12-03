"""Render the film from the timeline: stills, contact sheets, frame ranges, segments and the final assembly.

Run from anywhere (the repository root is found from this file):

    python scripts/render_film.py info
    python scripts/render_film.py sheet --out local/sheet.jpg                 # one thumbnail per sub-shot
    python scripts/render_film.py stills --labels 01,13a,24b,66b --out local/stills
    python scripts/render_film.py segment --start 0 --end 240 --out local/preview.mp4
    python scripts/render_film.py assemble --segments local/segments --out local/film.mp4

Every frame is a pure function of its frame number, so a range rendered on any machine is the same range.
`assemble` needs `inputs/NARRATION.wav` (the supplied narration, unchanged); the workflows download it from the
release and check its sha256 first.
"""
import argparse
import hashlib
import json
import multiprocessing as mp
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from film import render as R  # noqa: E402
from film import timeline as T  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-g", "48", "-keyint_min", "48",
        "-sc_threshold", "0", "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]


def _bytes(frame):
    return R.frame_bytes(frame)


def render_many(frames, workers=1):
    """The frames as RGB bytes, in order."""
    frames = list(frames)
    if workers <= 1 or len(frames) < 8:
        for f in frames:
            yield _bytes(f)
        return
    with mp.get_context("fork").Pool(workers) as pool:
        yield from pool.imap(_bytes, frames, chunksize=2)


def image_of(data, size=None):
    im = Image.frombytes("RGB", (T.WIDTH, T.HEIGHT), data)
    return im if size is None else im.resize(size, Image.LANCZOS)


def parse_size(text):
    if not text:
        return None
    w, h = (int(v) for v in text.lower().split("x"))
    return w, h


def parse_labels(text):
    return [s.strip() for s in text.split(",") if s.strip()]


def still_frame(tl, sub, at):
    """The frame a still of `sub` shows: its first frame (`start`), its middle (`mid`) or its last (`end`).

    A first frame that lies inside the fade from black or inside a cross-dissolve is moved to the first frame of
    the sub-shot's own picture, so that a still is never a half-dissolved or dark frame.
    """
    if at == "mid":
        f = (sub["start"] + sub["end"]) // 2
    elif at == "end":
        f = sub["end"] - 1
    else:
        f = sub["start"]
    while f < sub["end"] - 1 and (tl.fade_at(f) < 1.0 or tl.dissolve_at(f)):
        f += 1
    return f


def caption(draw, x, y, w, lines):
    draw.rectangle((x, y, x + w, y + 18 * len(lines) + 6), fill="#f1e1bf")
    for i, line in enumerate(lines):
        draw.text((x + 6, y + 3 + 18 * i), line, fill="#332f30")


def contact_sheet(entries, cols, thumb, path, title):
    """`entries`: [(rgb_bytes, [caption lines]), ...] -> a JPEG sheet."""
    tw, th = thumb
    rows = -(-len(entries) // cols)
    cap_h = 18 * max(len(c) for _, c in entries) + 6
    head = 34
    sheet = Image.new("RGB", (cols * tw, head + rows * (th + cap_h)), "#f1e1bf")
    d = ImageDraw.Draw(sheet)
    d.text((8, 9), title, fill="#332f30")
    for i, (data, lines) in enumerate(entries):
        x, y = (i % cols) * tw, head + (i // cols) * (th + cap_h)
        sheet.paste(image_of(data, thumb), (x, y))
        caption(d, x, y + th, tw, lines)
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path, quality=90)
    return path


def cmd_info(args):
    tl = T.load()
    info = dict(frames=tl.frames, fps=T.FPS, size=[T.WIDTH, T.HEIGHT], seconds=tl.frames / T.FPS,
                timeline_entries=len(tl.shots), subshots=len(tl.subshots),
                subshots_with_a_move=sum(1 for s in tl.subshots if s["move"]),
                entries_with_a_move=len({s["entry"] for s in tl.subshots if s["move"]}),
                fade_in=list(T.FADE_IN),
                dissolves=[dict(start=a, end=b, outgoing=o["label"], incoming=i["label"]) for a, b, o, i in tl.dissolves],
                segments=[dict(index=i, start=a, end=b, frames=b - a) for i, a, b in tl.segments(args.segment_frames)])
    print(json.dumps(info, indent=1))


def cmd_stills(args):
    tl = T.load()
    if args.frames:
        picks = [(None, f) for f in args.frames]
    else:
        labels = parse_labels(args.labels) if args.labels else [s["label"] for s in tl.subshots]
        picks = [(lab, still_frame(tl, tl.subshot(lab), args.at)) for lab in labels]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    size = parse_size(args.size)
    thumbs, made = [], []
    for data, (lab, f) in zip(render_many((f for _, f in picks), args.workers), picks):
        sub = tl.subshot_at(f)
        name = f"still_{lab or sub['label']}_f{f:05d}.jpg"
        image_of(data, size).save(out / name, quality=94)
        made.append(name)
        thumbs.append((data, [f"{lab or sub['label']}  f{f}  {f / T.FPS:.2f} s", f"{sub['place']}  cam {tuple(round(v, 2) for v in tl.camera_at(sub, f))}"]))
    sheet = contact_sheet(thumbs, args.cols, (480, 270), out / "stills_sheet.jpg",
                          f"Stills: {len(made)} frames at {args.at if not args.frames else 'chosen'} frame, "
                          f"{T.WIDTH}x{T.HEIGHT} rendered, sheet thumbnails 480x270")
    print(json.dumps(dict(stills=made, sheet=str(sheet)), indent=1))


def cmd_sheet(args):
    tl = T.load()
    labels = parse_labels(args.labels) if args.labels else [s["label"] for s in tl.subshots]
    subs = [tl.subshot(lab) for lab in labels]
    entries = []
    for data, sub in zip(render_many((still_frame(tl, s, args.at) for s in subs), args.workers), subs):
        f = still_frame(tl, sub, args.at)
        cam = tuple(round(v, 2) for v in tl.camera_at(sub, f))
        move = "fixed" if sub["move"] is None else f"move f{sub['move'][0]}-{sub['move'][1]}"
        entries.append((data, [f"{sub['label']}  f{sub['start']}-{sub['end']}  ({sub['end'] - sub['start']} f)",
                               f"{sub['place']}  {cam} {move}"]))
    path = contact_sheet(entries, args.cols, (384, 216), Path(args.out),
                         f"Timeline: {len(subs)} sub-shots, {tl.frames} frames at {T.FPS} fps, still at the {args.at} frame "
                         f"(layout pass: approved panels + neutral blocking)")
    print(json.dumps(dict(sheet=str(path), subshots=len(subs)), indent=1))


def cmd_frames(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for data in render_many(range(args.start, args.end), args.workers):
        Image.frombytes("RGB", (T.WIDTH, T.HEIGHT), data).save(out / f"f{args.start + n:05d}.png")
        n += 1
    print(json.dumps(dict(frames=n, out=str(out))))


def cmd_segment(args):
    tl = T.load()
    assert 0 <= args.start < args.end <= tl.frames, (args.start, args.end, tl.frames)
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg, "ffmpeg is not on PATH"
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    log = open(out.with_suffix(".ffmpeg.log"), "w")
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{T.WIDTH}x{T.HEIGHT}", "-framerate", str(T.FPS), "-i", "-", "-an"] + X264 + ["-movflags", "+faststart", str(out)]
    t0 = time.time()
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=log, stderr=log)
    n = 0
    try:
        for data in render_many(range(args.start, args.end), args.workers):
            p.stdin.write(data)
            n += 1
            if n % 240 == 0:
                print(f"  {n}/{args.end - args.start} frames, {time.time() - t0:.0f} s", flush=True)
    finally:
        p.stdin.close()
        code = p.wait()
        log.close()
    assert code == 0 and n == args.end - args.start, (code, n)
    side = dict(file=out.name, start=args.start, end=args.end, frames=n, fps=T.FPS, size=[T.WIDTH, T.HEIGHT],
                seconds=n / T.FPS, sha256=hashlib.sha256(out.read_bytes()).hexdigest(), bytes=out.stat().st_size,
                render_seconds=round(time.time() - t0, 1), workers=args.workers, x264=" ".join(X264))
    out.with_suffix(".json").write_text(json.dumps(side, indent=1) + "\n")
    print(json.dumps(side, indent=1))


def cmd_assemble(args):
    """Join the segments without re-encoding and mux the narration once."""
    seg_dir = Path(args.segments)
    # seg_0000_f00000-01000.json is a sidecar; seg_0000_f00000-01000.verify.json is
    # that segment's verification report and is not a segment.
    sides = sorted(f for f in seg_dir.glob("seg_*.json") if not f.name.endswith(".verify.json"))
    assert sides, f"no segment sidecars in {seg_dir}"
    segs = [json.loads(s.read_text()) for s in sides]
    segs.sort(key=lambda s: s["start"])
    assert segs[0]["start"] == 0 and segs[-1]["end"] == T.load().frames, "the segments do not cover the film"
    for a, b in zip(segs, segs[1:]):
        assert a["end"] == b["start"], f"gap or overlap between f{a['end']} and f{b['start']}"
    for s in segs:
        f = seg_dir / s["file"]
        assert f.is_file(), f
        assert hashlib.sha256(f.read_bytes()).hexdigest() == s["sha256"], f"{f}: sha256 differs from its sidecar"
    wav = Path(args.narration)
    assert wav.is_file(), wav
    lst = seg_dir / "concat.txt"
    # The concat demuxer resolves a relative path against the list file's own
    # directory, so the list carries absolute paths.
    lst.write_text("".join(f"file '{(seg_dir / s['file']).resolve().as_posix()}'\n" for s in segs))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    total = segs[-1]["end"]
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
           "-i", str(wav), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
           "-t", f"{total / T.FPS:.6f}", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print(json.dumps(dict(out=str(out), frames=total, segments=len(segs), bytes=out.stat().st_size,
                          narration=str(wav), narration_sha256=hashlib.sha256(wav.read_bytes()).hexdigest()), indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("info", help="timeline summary as JSON")
    p.add_argument("--segment-frames", type=int, default=1000)
    p.set_defaults(fn=cmd_info)
    p = sub.add_parser("stills", help="full frames of chosen sub-shots or frame numbers")
    p.add_argument("--labels", help="comma-separated sub-shot labels (default: all)")
    p.add_argument("--frames", type=int, nargs="*", help="frame numbers instead of labels")
    p.add_argument("--at", choices=("start", "mid", "end"), default="start")
    p.add_argument("--out", required=True)
    p.add_argument("--size", help="WxH to save at (default 1920x1080)")
    p.add_argument("--cols", type=int, default=4)
    p.add_argument("--workers", type=int, default=1)
    p.set_defaults(fn=cmd_stills)
    p = sub.add_parser("sheet", help="contact sheet with one thumbnail per sub-shot")
    p.add_argument("--labels", help="comma-separated sub-shot labels (default: all)")
    p.add_argument("--at", choices=("start", "mid", "end"), default="start")
    p.add_argument("--out", required=True)
    p.add_argument("--cols", type=int, default=7)
    p.add_argument("--workers", type=int, default=1)
    p.set_defaults(fn=cmd_sheet)
    p = sub.add_parser("frames", help="PNG frames of a range (short ranges only)")
    p.add_argument("--start", type=int, required=True)
    p.add_argument("--end", type=int, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--workers", type=int, default=1)
    p.set_defaults(fn=cmd_frames)
    p = sub.add_parser("segment", help="H.264 segment (no audio) of a frame range")
    p.add_argument("--start", type=int, required=True)
    p.add_argument("--end", type=int, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--workers", type=int, default=1)
    p.set_defaults(fn=cmd_segment)
    p = sub.add_parser("assemble", help="join segments and mux the narration once")
    p.add_argument("--segments", required=True)
    p.add_argument("--narration", default=str(ROOT / "inputs" / "NARRATION.wav"))
    p.add_argument("--out", required=True)
    p.set_defaults(fn=cmd_assemble)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
