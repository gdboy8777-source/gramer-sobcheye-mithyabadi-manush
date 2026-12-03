#!/usr/bin/env python3
"""Audio-first timing analysis for the supplied narration (remote runner only).

The narration is the timing authority and is never rewritten, cut or stretched.

Modes (one per workflow job):
  --plan                 read the ORIGINAL WAV, measure it, run energy VAD, choose
                         silence-safe shard bounds -> production/plan.json, silence.json
  --asr --shard I        transcribe shard I with faster-whisper large-v3 (CPU int8) on
                         short pieces cut at real pauses -> production/shards/shard_II.json
  --merge [--reuse-asr]  merge shards, align ASR characters to the supplied script
                         characters, snap sentence edges to VAD onsets/offsets
                         -> production/*.json|md

Honesty limits: ASR word times are PROPOSALS. The narration is read in a regional dialect,
so the ASR spells many words differently from the script; alignment is therefore done at
character level and unmatched text is interpolated. Nothing here is a listening review and
nothing here is phoneme alignment.
"""
import argparse
import difflib
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WAV = ROOT / "inputs" / "NARRATION.wav"
SCRIPT = ROOT / "inputs" / "script.txt"
OUT = ROOT / "production"
SHARDS = OUT / "shards"
FPS = 24
N_SHARDS = 4
PAD = 0.15           # seconds of silence kept on each side of a shard
MIN_CUT_GAP = 0.60   # a shard boundary may only fall inside a pause at least this long
MAX_PIECE = 18.0     # longest audio piece handed to Whisper in one call
MIN_PIECE = 8.0      # do not start a new piece before this length when a long pause allows it
HARD_PAUSE = 0.60    # a pause long enough to end a piece
PIECE_PAD = 0.12     # seconds of silence kept on each side of a piece
MIN_BLOCK = 3        # ignore character matches shorter than this (stray single letters)
PROMPT = "গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ। কুদ্দুস চাচা, রাশেদ, জলিল, বাবু, হালিমা খালা, রহিমা, হেড স্যার।"
CHAR_RE = re.compile(r"[ঀ-৿0-9A-Za-z]")


# ----------------------------------------------------------------------------- audio
def load_wav(p):
    with wave.open(str(p), "rb") as w:
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    assert sw == 2, sw
    pcm = np.frombuffer(raw, "<i2").astype(np.float32) / 32768.0
    if ch > 1:
        pcm = pcm.reshape(-1, ch).mean(axis=1)
    return pcm, sr, ch, sw, n


def write_wav(p, pcm, sr):
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(pcm, -1, 1) * 32767.0).astype("<i2").tobytes())


def read_mono16(p):
    with wave.open(str(p), "rb") as w:
        assert w.getframerate() == 16000 and w.getnchannels() == 1 and w.getsampwidth() == 2
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768.0


def db(x):
    return 20 * np.log10(max(float(x), 1e-9))


def vad(pcm, sr):
    hop = int(0.010 * sr)
    win = int(0.020 * sr)
    n = 1 + max(0, (len(pcm) - win) // hop)
    idx = np.arange(n)[:, None] * hop + np.arange(win)[None, :]
    seg = pcm[idx]
    rms = np.sqrt(np.mean(seg * seg, axis=1))
    rdb = 20 * np.log10(np.maximum(rms, 1e-9))
    floor = float(np.percentile(rdb, 10))
    peak = float(np.percentile(rdb, 99.5))
    thr = max(floor + 10.0, peak - 36.0)
    speech = rdb > thr
    spans = []
    i = 0
    while i < n:
        if speech[i]:
            j = i
            while j < n and speech[j]:
                j += 1
            spans.append([i * hop / sr, j * hop / sr + win / sr])
            i = j
        else:
            i += 1
    merged = []
    for s in spans:  # merge gaps < 0.22 s
        if merged and s[0] - merged[-1][1] < 0.22:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    merged = [s for s in merged if s[1] - s[0] >= 0.08]
    sil = []
    prev = 0.0
    for a, b in merged:
        if a - prev > 0.05:
            sil.append([round(prev, 3), round(a, 3)])
        prev = b
    dur = len(pcm) / sr
    if dur - prev > 0.05:
        sil.append([round(prev, 3), round(dur, 3)])
    return merged, sil, dict(floor_db=round(floor, 2), peak_db=round(peak, 2), threshold_db=round(thr, 2))


def plan_shards(speech, dur, n):
    """Cut only inside long pauses, as close as possible to equal speech time per shard."""
    cum, total = [], 0.0
    for a, b in speech:
        total += b - a
        cum.append(total)
    cands = []
    for k, ((a0, b0), (a1, b1)) in enumerate(zip(speech, speech[1:])):
        if a1 - b0 >= MIN_CUT_GAP:
            cands.append(dict(t=round((b0 + a1) / 2, 3), gap=round(a1 - b0, 3), speech_before=round(cum[k], 3)))
    cuts = []
    for k in range(1, n):
        target = total * k / n
        pool = [c for c in cands if all(abs(c["t"] - x["t"]) > 20.0 for x in cuts)]
        if not pool:
            break
        best = min(pool, key=lambda c: abs(c["speech_before"] - target) - 2.0 * c["gap"])
        cuts.append(best)
    cuts.sort(key=lambda c: c["t"])
    bounds = [0.0] + [c["t"] for c in cuts] + [round(dur, 3)]
    return bounds, cuts


def build_pieces(speech, lo, hi):
    """Group VAD speech spans into pieces <= MAX_PIECE, cutting only at real pauses."""
    pieces, cur = [], None
    for a, b in speech:
        if b <= lo or a >= hi:
            continue
        if cur is None:
            cur = [a, b]
            continue
        pause = a - cur[1]
        if b - cur[0] > MAX_PIECE or (pause >= HARD_PAUSE and cur[1] - cur[0] >= MIN_PIECE):
            pieces.append(cur)
            cur = [a, b]
        else:
            cur[1] = b
    if cur:
        pieces.append(cur)
    return pieces


# ----------------------------------------------------------------------------- script
def split_sentences(text):
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    out = []
    for pi, para in enumerate(paras):
        if para.startswith("#"):
            continue
        para = re.sub(r"\s+", " ", para)
        parts = re.findall(r"[^।?!]+[।?!]?[\"”’]?", para)
        for part in parts:
            part = part.strip()
            if part:
                out.append(dict(paragraph=pi + 1, text=part))
    return out


def norm(tok):
    return CHAR_RE.findall(unicodedata.normalize("NFC", tok))


def tokens(text):
    return [t for t in ("".join(norm(x)) for x in text.split()) if t]


# ----------------------------------------------------------------------------- modes
def mode_plan():
    OUT.mkdir(exist_ok=True)
    pcm, sr, ch, sw, n = load_wav(WAV)
    dur = len(pcm) / sr
    sha = hashlib.sha256(WAV.read_bytes()).hexdigest()
    speech, sil, vstat = vad(pcm, sr)
    bounds, cuts = plan_shards(speech, dur, N_SHARDS)
    (OUT / "silence.json").write_text(json.dumps(dict(
        speech=[[round(a, 3), round(b, 3)] for a, b in speech], silence=sil, stats=vstat), indent=1), encoding="utf-8")
    (OUT / "plan.json").write_text(json.dumps(dict(
        audio_sha256=sha, bytes=WAV.stat().st_size, sample_rate=sr, channels=ch, duration=round(dur, 3),
        fps=FPS, frames=int(round(dur * FPS)), requested_shards=N_SHARDS,
        shards=[[bounds[i], bounds[i + 1]] for i in range(len(bounds) - 1)], cuts=cuts,
        vad=vstat, speech_spans=len(speech), pauses=len(sil)), indent=1), encoding="utf-8")
    print(f"plan: {dur:.3f}s sr={sr} ch={ch} speech_spans={len(speech)} shards={len(bounds) - 1} bounds={bounds}", flush=True)


def mode_asr(shard):
    plan = json.loads((OUT / "plan.json").read_text(encoding="utf-8"))
    speech = json.loads((OUT / "silence.json").read_text(encoding="utf-8"))["speech"]
    t0, t1 = plan["shards"][shard]
    pcm, sr, *_ = load_wav(WAV)
    pieces = build_pieces(speech, t0, t1)
    from faster_whisper import WhisperModel
    model = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
    words, lines, empty = [], [], 0
    with tempfile.TemporaryDirectory() as td:
        part = Path(td) / "part24.wav"
        mono = Path(td) / "mono16.wav"
        for pi, (a, b) in enumerate(pieces):
            s0 = max(0, int((a - PIECE_PAD) * sr))
            s1 = min(len(pcm), int((b + PIECE_PAD) * sr))
            offset = s0 / sr
            write_wav(part, pcm[s0:s1], sr)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(part), "-vn", "-ac", "1", "-ar", "16000",
                            "-c:a", "pcm_s16le", str(mono)], check=True)
            audio = read_mono16(mono)      # float32 @16 kHz: faster-whisper skips its PyAV decoder
            segs, info = model.transcribe(
                audio, language="bn", beam_size=5, word_timestamps=True, vad_filter=False,
                condition_on_previous_text=False, temperature=[0.0, 0.2, 0.4],
                no_speech_threshold=None, initial_prompt=PROMPT,
            )
            n_before = len(words)
            for s in segs:
                text = s.text.strip()
                if not text:
                    continue
                lines.append(dict(start=round(s.start + offset, 3), end=round(s.end + offset, 3), text=text))
                for w in (s.words or []):
                    txt = w.word.strip()
                    if txt:
                        words.append(dict(text=txt,
                                          start=round(min(max(float(w.start) + offset, a - PIECE_PAD), b + PIECE_PAD), 3),
                                          end=round(min(max(float(w.end) + offset, a - PIECE_PAD), b + PIECE_PAD), 3),
                                          prob=round(float(w.probability), 3)))
            if len(words) == n_before:
                empty += 1
            print(f"shard {shard}: piece {pi + 1}/{len(pieces)} {a:.1f}-{b:.1f}s words={len(words) - n_before}", flush=True)
    SHARDS.mkdir(parents=True, exist_ok=True)
    (SHARDS / f"shard_{shard:02d}.json").write_text(json.dumps(dict(
        shard=shard, bounds=[t0, t1], pieces=[[round(a, 3), round(b, 3)] for a, b in pieces], empty_pieces=empty,
        segments=lines, words=words), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"shard {shard} done: pieces={len(pieces)} empty={empty} words={len(words)} segments={len(lines)}", flush=True)


# ----------------------------------------------------------------------------- align
def align_chars(sents, words, dur):
    """Give every script character a time from the ASR characters it matches.

    Returns per-sentence token times and the fraction of characters matched. The ASR spells
    the dialect differently, so matching is done on characters; unmatched runs are spread
    linearly between their matched neighbours.
    """
    s_chars, s_sent, s_tok = [], [], []
    tok_text = []
    for si, s in enumerate(sents):
        for tk in tokens(s["text"]):
            ti = len(tok_text)
            tok_text.append(tk)
            for c in tk:
                s_chars.append(c)
                s_sent.append(si)
                s_tok.append(ti)
    a_chars, a_t0, a_t1 = [], [], []
    for w in words:
        cs = norm(w["text"])
        n = len(cs)
        for k, c in enumerate(cs):
            a_chars.append(c)
            a_t0.append(w["start"] + (w["end"] - w["start"]) * k / n)
            a_t1.append(w["start"] + (w["end"] - w["start"]) * (k + 1) / n)
    t0 = [None] * len(s_chars)
    t1 = [None] * len(s_chars)
    matched = [False] * len(s_chars)
    sm = difflib.SequenceMatcher(None, s_chars, a_chars, autojunk=False)
    for blk in sm.get_matching_blocks():
        if blk.size < MIN_BLOCK:
            continue
        for k in range(blk.size):
            t0[blk.a + k] = a_t0[blk.b + k]
            t1[blk.a + k] = a_t1[blk.b + k]
            matched[blk.a + k] = True
    hits = [i for i, m in enumerate(matched) if m]
    edges = [(-1, 0.0)] + [(i, t1[i]) for i in hits] + [(len(s_chars), dur)]
    for (pi, pe), (ni, ns) in zip(edges, edges[1:]):
        span = ni - pi - 1
        if span <= 0:
            continue
        for k in range(span):
            f0, f1 = k / span, (k + 1) / span
            t0[pi + 1 + k] = pe + (ns - pe) * f0
            t1[pi + 1 + k] = pe + (ns - pe) * f1
    last = 0.0
    for i in range(len(s_chars)):  # keep times monotonic
        t0[i] = max(t0[i], last)
        t1[i] = max(t1[i], t0[i])
        last = t1[i]
    out = []
    for si, s in enumerate(sents):
        idx = [i for i, o in enumerate(s_sent) if o == si]
        tks, seen = [], {}
        for i in idx:
            seen.setdefault(s_tok[i], []).append(i)
        for ti, ii in seen.items():
            m = sum(1 for i in ii if matched[i])
            tks.append(dict(text=tok_text[ti], start=round(t0[ii[0]], 3), end=round(t1[ii[-1]], 3),
                            matched_ratio=round(m / len(ii), 3)))
        out.append(dict(tokens=tks, char_matched=round(sum(1 for i in idx if matched[i]) / max(1, len(idx)), 3),
                        raw_start=t0[idx[0]], raw_end=t1[idx[-1]]))
    return out, sum(1 for m in matched if m), len(s_chars)


def snap_start(t, onsets, tol=0.40):
    c = [o for o in onsets if abs(o - t) <= tol]
    return min(c, key=lambda o: abs(o - t)) if c else t


def snap_end(t, offsets, tol=0.40):
    c = [o for o in offsets if abs(o - t) <= tol]
    return min(c, key=lambda o: abs(o - t)) if c else t


def mode_merge(reuse):
    OUT.mkdir(exist_ok=True)
    pcm, sr, ch, sw, n = load_wav(WAV)
    dur = len(pcm) / sr
    sha = hashlib.sha256(WAV.read_bytes()).hexdigest()
    assert sha == json.loads((OUT / "plan.json").read_text(encoding="utf-8"))["audio_sha256"], "narration changed"
    sil_data = json.loads((OUT / "silence.json").read_text(encoding="utf-8"))
    speech, sil, vstat = sil_data["speech"], sil_data["silence"], sil_data["stats"]
    onsets = [s[0] for s in speech]
    offsets = [s[1] for s in speech]

    cache = OUT / "asr_words.json"
    if reuse and cache.exists():
        d = json.loads(cache.read_text(encoding="utf-8"))
        words, lines, ainfo = d["words"], d.get("segments", []), d["info"]
        print("reusing cached ASR words:", len(words), flush=True)
    else:
        files = sorted(SHARDS.glob("shard_*.json"))
        assert files, "no shard results found"
        words, lines, pieces, empty = [], [], 0, 0
        for f in files:
            d = json.loads(f.read_text(encoding="utf-8"))
            words += d["words"]
            lines += d["segments"]
            pieces += len(d.get("pieces", []))
            empty += d.get("empty_pieces", 0)
        last = 0.0
        for w in words:  # keep the merged list monotonic
            w["start"] = max(w["start"], last)
            w["end"] = max(w["end"], w["start"])
            last = w["end"]
        ainfo = dict(model="faster-whisper large-v3 int8 cpu, sharded, <=18 s pieces cut at pauses",
                     language="bn", shards=len(files), pieces=pieces, empty_pieces=empty, duration=round(dur, 3))
        cache.write_text(json.dumps(dict(info=ainfo, segments=lines, words=words), ensure_ascii=False, indent=1),
                         encoding="utf-8")
    print(f"asr words={len(words)} segments={len(lines)}", flush=True)

    sents = split_sentences(SCRIPT.read_text(encoding="utf-8"))
    aligned, hit, total = align_chars(sents, words, dur)
    print(f"script sentences={len(sents)} chars={total} matched={hit} ({hit / max(1, total):.1%})", flush=True)

    out = []
    for s, al in zip(sents, aligned):
        st = snap_start(al["raw_start"], onsets)
        en = snap_end(al["raw_end"], offsets)
        out.append(dict(id=f"S{len(out) + 1:03d}", paragraph=s["paragraph"], text=s["text"],
                        start=round(st, 3), end=round(en, 3), asr_start=round(al["raw_start"], 3),
                        asr_end=round(al["raw_end"], 3), start_frame=int(round(st * FPS)),
                        end_frame=int(round(en * FPS)), matched_ratio=al["char_matched"], tokens=al["tokens"]))
    for a, b in zip(out, out[1:]):
        if a["end"] > b["start"]:
            mid = round((a["end"] + b["start"]) / 2, 3)
            a["end"] = mid
            b["start"] = mid
    (OUT / "script_sentences.json").write_text(json.dumps(sents, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "sentence_times.json").write_text(json.dumps(dict(
        fps=FPS, audio_sha256=sha, duration=round(dur, 3), method=ainfo,
        note="ASR word times are proposals; script characters are matched to ASR characters and unmatched text is "
             "interpolated; sentence boundaries are snapped to energy-VAD onsets/offsets. Not a listening review.",
        sentences=out), ensure_ascii=False, indent=1), encoding="utf-8")

    md = ["# Narration transcript and timing proposal", "",
          f"- Audio: `{WAV.name}` {dur:.3f} s, {sr} Hz, {ch} ch, PCM16, sha256 `{sha}`",
          f"- ASR: {ainfo['model']} (word timestamps = proposals, not certified)",
          f"- Script characters matched by ASR: {hit} / {total} ({hit / max(1, total):.1%})",
          "- Script sentences are the semantic source; the audio is the timing source.", "",
          "## Script sentences with proposed times", "", "| id | start | end | matched | text |", "|---|---|---|---|---|"]
    for s in out:
        md.append(f"| {s['id']} | {s['start']:.2f} | {s['end']:.2f} | {s['matched_ratio']:.2f} | {s['text']} |")
    md += ["", "## Raw ASR segments", "", "| start | end | text |", "|---|---|---|"]
    for l in lines:
        md.append(f"| {l['start']:.2f} | {l['end']:.2f} | {l['text']} |")
    (OUT / "transcript.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    peak = float(np.max(np.abs(pcm))) if len(pcm) else 0.0
    rms = float(np.sqrt(np.mean(pcm * pcm))) if len(pcm) else 0.0
    gaps = [b - a for a, b in sil if b - a >= 0.25]
    rep = ["# Audio analysis", "",
           "## Measured format", "",
           f"- File: `inputs/NARRATION.wav` ({WAV.stat().st_size} bytes), sha256 `{sha}`",
           f"- Sample rate {sr} Hz, channels {ch}, PCM16; duration {dur:.3f} s = {int(dur // 60)}m{dur % 60:05.2f}s",
           f"- Frames at {FPS} fps: {int(round(dur * FPS))} (exact audio length {dur * FPS:.3f} frames)",
           f"- Peak {db(peak):.2f} dBFS, RMS {db(rms):.2f} dBFS",
           f"- Energy VAD: floor {vstat['floor_db']} dB, speech peak {vstat['peak_db']} dB, threshold {vstat['threshold_db']} dB",
           f"- Speech spans {len(speech)}, pauses >=0.25 s: {len(gaps)} (median {float(np.median(gaps)) if gaps else 0:.2f} s, longest {max(gaps) if gaps else 0:.2f} s)",
           "", "## Timing method", "",
           "1. The unchanged WAV is cut into silence-safe shards, then into pieces of at most 18 s cut at real pauses.",
           "2. faster-whisper large-v3 (CPU int8) transcribes every piece with word timestamps; the Silero VAD filter is off "
           "so no window is dropped as silence.",
           "3. Script characters are matched to ASR characters with difflib (runs shorter than 3 characters are ignored); "
           "unmatched script text is spread linearly between its matched neighbours.",
           "4. Each sentence start/end is snapped to the nearest energy-VAD speech onset/offset within 0.40 s.",
           "5. The narration file is never rewritten, regenerated, cut or time-stretched.", "",
           "## Limits", "",
           "- ASR word timestamps are proposals and were not certified by listening.",
           "- The narration is in a regional dialect; the ASR spells many words differently, so `matched_ratio` is a "
           "character-level measure, not a word accuracy score.",
           f"- Pieces with no ASR text: {ainfo.get('empty_pieces', 'n/a')} of {ainfo.get('pieces', 'n/a')}.",
           "- This is not phoneme alignment; the film has no direct-dialogue lip-sync by design (single narrator).", ""]
    (OUT / "audio_analysis.md").write_text("\n".join(rep), encoding="utf-8")
    print("DONE", len(out), "sentences", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--asr", action="store_true")
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--merge", action="store_true")
    ap.add_argument("--reuse-asr", action="store_true")
    a = ap.parse_args()
    if a.plan:
        return mode_plan()
    if a.asr:
        return mode_asr(a.shard)
    if a.merge:
        return mode_merge(a.reuse_asr)
    ap.error("choose --plan, --asr or --merge")


if __name__ == "__main__":
    sys.exit(main())
