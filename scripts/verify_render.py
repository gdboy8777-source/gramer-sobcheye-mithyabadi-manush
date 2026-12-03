"""Technical verification of a rendered MP4 (a segment, a preview or the final film). No artistic attestation.

    python scripts/verify_render.py VIDEO --start 0 --end 240 --report local/preview.json
    python scripts/verify_render.py local/film.mp4 --narration inputs/NARRATION.wav --min-motion 0.8 \
        --report production/render_report.json --markdown production/quality_report.md

What it checks
  * the container and streams (ffprobe): H.264, 1920x1080, 24 fps;
  * a full decode of every frame: the exact frame count, no black frame, how many frame pairs differ;
  * the audio, when the file has any: duration against the picture, peak below full scale, and correlation with
    the supplied narration over the same time range (the narration is the only sound of the film).

`--min-motion` is the share of frame pairs that must differ (the reference pipeline's visible-motion check, 0.80).
Without it the share is only reported. Technical checks never stand in for an artistic or listening review: the
receipt keeps `artisticReviewComplete`, `listeningVerified`, `dialogueTimingReviewed` and `finalDeliveryReady` false.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

FPS, WIDTH, HEIGHT = 24, 1920, 1080
SW, SH = 320, 180


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def decode_video(path):
    """Every frame at 320x180: (frames, black frames, changing frame pairs)."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={SW}:{SH}:flags=area", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    n = black = changes = 0
    prev = None
    size = SW * SH * 3
    while True:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        s = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3).astype(np.int16)
        black += int(s.max() < 8)
        if prev is not None:
            changes += int(float(np.abs(s - prev).mean()) > 0.001)
        prev = s
        n += 1
    err = p.stderr.read().decode()
    assert p.wait() == 0 and not err, err
    return n, black, changes


def decode_audio(path, rate):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ar", str(rate), "-ac", "1", "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, "<f4")


def film_frames():
    """The film's frame count (production/shot_timing.json)."""
    import json
    root = Path(__file__).resolve().parents[1]
    return json.loads((root / "production" / "shot_timing.json").read_text(encoding="utf-8"))["total_frames"]


def verify(path, start=0, end=None, narration=None, min_motion=None):
    path = Path(path)
    if end is None:
        end = film_frames()
    info = probe(path)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    n, black, changes = decode_video(path)
    expected = None if end is None else end - start
    r = dict(scope="technical QC only, not final artistic or timing approval", file=path.name, bytes=path.stat().st_size,
             sha256=hashlib.sha256(path.read_bytes()).hexdigest(), videoCodec=v["codec_name"], size=[v["width"], v["height"]],
             fps=v["r_frame_rate"], framesDecoded=n, framesExpected=expected, fullVideoDecode="passed",
             allBlackFrames=black, changingFramePairs=changes, motionFraction=round(changes / max(1, n - 1), 4),
             frameRange=[start, start + n], durationSeconds=round(n / FPS, 4))
    problems = []
    if v["codec_name"] != "h264" or [v["width"], v["height"]] != [WIDTH, HEIGHT] or v["r_frame_rate"] != "24/1":
        problems.append(f"stream is {v['codec_name']} {v['width']}x{v['height']} {v['r_frame_rate']}, expected h264 1920x1080 24/1")
    if expected is not None and n != expected:
        problems.append(f"decoded {n} frames, expected {expected}")
    if black:
        problems.append(f"{black} black frames")
    if min_motion is not None:
        r["motionMinimumFraction"] = min_motion
        r["motionPassed"] = bool(changes > n * min_motion)
        if not r["motionPassed"]:
            problems.append(f"only {changes} of {n} frame pairs differ (minimum share {min_motion})")
    if a is not None:
        r["audioCodec"] = a["codec_name"]
        if narration:
            with wave.open(str(narration), "rb") as w:
                rate, ch = w.getframerate(), w.getnchannels()
                w.setpos(round(start / FPS * rate))
                raw = w.readframes(round(n / FPS * rate))
            src = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
            if ch > 1:
                src = src.reshape(-1, ch).mean(axis=1)
            audio = decode_audio(path, rate)
            m = min(len(src), len(audio))
            corr = float(np.corrcoef(src[:m], audio[:m])[0, 1]) if m else 0.0
            peak = float(np.abs(audio).max()) if len(audio) else 0.0
            # The correlation is scale-invariant, so the level is compared as well:
            # the narration must reach the film at its own level.
            rms_out = float(np.sqrt(np.mean(audio[:m] ** 2))) if m else 0.0
            rms_src = float(np.sqrt(np.mean(src[:m] ** 2))) if m else 0.0
            level = float(20 * np.log10(max(rms_out, 1e-9) / max(rms_src, 1e-9)))
            r.update(audioSeconds=round(len(audio) / rate, 4), audioPeakDbfs=round(float(20 * np.log10(max(peak, 1e-9))), 2),
                     audioRmsDbfs=round(float(20 * np.log10(max(rms_out, 1e-9))), 2),
                     sourceRmsDbfs=round(float(20 * np.log10(max(rms_src, 1e-9))), 2), audioLevelDifferenceDb=round(level, 2),
                     audioCorrelationToOriginalSource=round(corr, 5),
                     sourceNarrationSha256=hashlib.sha256(Path(narration).read_bytes()).hexdigest())
            if abs(len(audio) / rate - n / FPS) > 0.1:
                problems.append(f"audio is {len(audio) / rate:.3f} s for {n / FPS:.3f} s of picture")
            if peak >= 1.0:
                problems.append("audio peak is at or above full scale")
            if corr <= 0.98:
                problems.append(f"audio correlation to the narration is {corr:.4f} (minimum 0.98)")
            if abs(level) > 1.0:
                problems.append(f"audio level differs from the narration by {level:+.2f} dB (maximum 1.0 dB)")
        else:
            problems.append("the file has audio but no --narration was given to compare it with")
    elif narration:
        problems.append("the file has no audio stream")
    r["problems"] = problems
    r["technicalPassed"] = not problems
    r.update(artisticReviewComplete=False, listeningVerified=False, dialogueTimingReviewed=False, finalDeliveryReady=False)
    return r


def markdown(r):
    rows = [("File", f"`{r['file']}` ({r['bytes']:,} bytes, sha256 `{r['sha256'][:16]}…`)"),
            ("Picture", f"{r['videoCodec']}, {r['size'][0]}×{r['size'][1]}, {r['fps']} fps, {r['framesDecoded']} frames "
                        f"({r['durationSeconds']} s), frames {r['frameRange'][0]}–{r['frameRange'][1]}"),
            ("Decode", f"{r['fullVideoDecode']}; black frames: {r['allBlackFrames']}"),
            ("Motion", f"{r['changingFramePairs']} of {r['framesDecoded'] - 1} frame pairs differ "
                       f"({r['motionFraction']:.1%})" + (f"; minimum {r['motionMinimumFraction']:.0%}: "
                                                          f"{'passed' if r['motionPassed'] else 'NOT passed'}"
                                                          if "motionMinimumFraction" in r else " (reported only)"))]
    if "audioCodec" in r:
        rows.append(("Audio", f"{r['audioCodec']}, {r['audioSeconds']} s, peak {r['audioPeakDbfs']} dBFS, RMS {r.get('audioRmsDbfs', 'n/a')} dBFS "
                              f"(narration {r.get('sourceRmsDbfs', 'n/a')}, difference {r.get('audioLevelDifferenceDb', 'n/a')} dB), "
                              f"correlation to the supplied narration {r.get('audioCorrelationToOriginalSource', 'n/a')}"))
    rows.append(("Technical result", "passed" if r["technicalPassed"] else "FAILED: " + "; ".join(r["problems"])))
    rows.append(("Artistic / listening review", "not done — `artisticReviewComplete`, `listeningVerified`, "
                                                "`dialogueTimingReviewed` and `finalDeliveryReady` are false"))
    return ("# Quality report\n\n"
            "Generated by `scripts/verify_render.py` from the rendered file. Technical checks only; they never stand in\n"
            "for an artistic or listening review, and they do not grant approval.\n\n"
            "| Check | Result |\n|---|---|\n" + "".join(f"| {k} | {v} |\n" for k, v in rows))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--start", type=int, default=0, help="first frame of the range the file covers")
    ap.add_argument("--end", type=int, help="one past the last frame (default: the film's last frame, 23198)")
    ap.add_argument("--narration", help="the supplied narration WAV, to compare the audio with")
    ap.add_argument("--min-motion", type=float, help="require this share of frame pairs to differ (0.80 in the reference)")
    ap.add_argument("--report", help="write the JSON receipt here")
    ap.add_argument("--markdown", help="write a markdown summary here")
    args = ap.parse_args()
    r = verify(args.video, args.start, args.end, args.narration, args.min_motion)
    text = json.dumps(r, indent=2)
    if args.report:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(text + "\n")
    if args.markdown:
        Path(args.markdown).write_text(markdown(r))
    print(text)
    return 0 if r["technicalPassed"] else 1


if __name__ == "__main__":
    sys.exit(main())
