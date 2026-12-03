#!/usr/bin/env python3
"""Audio-first timing analysis for the supplied narration (remote runner only).

The narration is the timing authority and is never rewritten, cut or stretched.

Modes (one per workflow job):
  --plan                 read the ORIGINAL WAV, measure it, run energy VAD, choose
                         silence-safe shard bounds -> production/plan.json, silence.json
  --asr --shard I        transcribe shard I with faster-whisper large-v3 (CPU int8) on
                         short pieces cut at real pauses -> production/shards/shard_II.json
  --merge                merge shards, re-transcribe speech spans the first pass left
                         uncovered, align ASR characters to the supplied script
                         characters, snap sentence edges to VAD onsets/offsets
                         -> production/*.json|md

Honesty limits: ASR word times are PROPOSALS. The narration is read in a regional dialect,
so the ASR spells many words differently from the script; alignment is therefore done at
character level and unmatched text is interpolated over measured speech time. Nothing here
is a listening review and nothing here is phoneme alignment.
"""
import argparse
import bisect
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
GAP_PAD = 0.20       # seconds of audio kept around a gap when it is re-transcribed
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


def to_mono16(pcm, sr, s0, s1, part, mono):
    write_wav(part, pcm[s0:s1], sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(part), "-vn", "-ac", "1", "-ar", "16000",
                    "-c:a", "pcm_s16le", str(mono)], check=True)
    return read_mono16(mono)          # float32 @16 kHz: faster-whisper skips its PyAV decoder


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
        part, mono = Path(td) / "part24.wav", Path(td) / "mono16.wav"
        for pi, (a, b) in enumerate(pieces):
            s0 = max(0, int((a - PIECE_PAD) * sr))
            s1 = min(len(pcm), int((b + PIECE_PAD) * sr))
            offset = s0 / sr
            audio = to_mono16(pcm, sr, s0, s1, part, mono)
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


# ----------------------------------------------------------------------------- ASR hygiene
def span_index(speech, t):
    return bisect.bisect_right([s[0] for s in speech], t + 0.05) - 1


def clamp_words(words, speech):
    """A word may not run past the end of the speech span it starts in (Whisper stretches the
    last word of a dropped region to the end of its window)."""
    n = 0
    for w in words:
        i = span_index(speech, w["start"])
        if i < 0 or w["start"] > speech[i][1] + 0.05:
            continue
        if w["end"] > speech[i][1] + 0.25:
            w["end"] = round(speech[i][1], 3)
            w["clamped"] = True
            n += 1
    return n


def repeated_runs(words, n=3):
    """Indices of words that belong to a loop of >= n identical consecutive words."""
    bad = set()
    i = 0
    while i < len(words):
        key = "".join(norm(words[i]["text"]))
        j = i + 1
        while key and j < len(words) and "".join(norm(words[j]["text"])) == key:
            j += 1
        if j - i >= n:
            bad.update(range(i, j))
        i = max(j, i + 1)
    return bad


def repair_words(words, speech):
    """Put every word inside the speech span it belongs to and give it a real duration.

    Whisper often stamps a word at the end of its predecessor with no duration, or starts it
    inside the pause before the phrase. Speech cannot start in a pause, so:
      * a word that starts in a pause goes to the earlier span if that span still has room (its
        last word ends 0.08 s or more before the offset) and the word is stamped no more than
        0.60 s into the pause; otherwise it starts at the next onset;
      * a word with no duration takes the room left before the offset; if there is none and the
        next word begins after the following pause, it is the first word of that next span.
    Returns (moved to another span, given a duration)."""
    onsets = [s[0] for s in speech]
    offsets = [s[1] for s in speech]
    moved = squeezed = 0
    for k, w in enumerate(words):
        prev_end = words[k - 1]["end"] if k > 0 else 0.0
        nxt_start = words[k + 1]["start"] if k + 1 < len(words) else None
        i = bisect.bisect_right(onsets, w["start"] + 0.05) - 1
        if i < 0:
            w["start"] = onsets[0]
            w["end"] = max(w["end"], w["start"] + 0.08)
            w["moved"] = True
            moved += 1
            continue
        dur = max(w["end"] - w["start"], 0.0)
        zero = dur < 0.03
        room = offsets[i] - prev_end
        if w["start"] <= offsets[i]:
            after_pause = i + 1 < len(onsets) and (nxt_start is None or nxt_start >= onsets[i + 1] - 0.02)
            if zero and room < 0.08 and after_pause and offsets[i] - w["start"] < 0.12:
                w["start"] = onsets[i + 1]          # no room here: it is the first word of the next span
                w["end"] = max(w["end"], w["start"] + 0.08)
                w["moved"] = True
                moved += 1
                continue
            if zero:
                end = min(offsets[i], max(w["start"] + 0.08, min(nxt_start if nxt_start is not None else 1e9,
                                                                   w["start"] + 0.25)))
                if end - w["start"] < 0.08:
                    w["start"] = max(onsets[i], prev_end, offsets[i] - 0.12)
                    end = offsets[i]
                w["end"] = max(end, w["start"] + 0.03)
                squeezed += 1
            if w["end"] > offsets[i]:
                w["end"] = offsets[i]
                w["clamped"] = True
        elif room >= 0.08 and w["start"] - offsets[i] <= 0.60:
            w["end"] = offsets[i]                    # late stamp of the last word of this span
            w["start"] = max(onsets[i], prev_end, offsets[i] - max(min(dur, 0.25), 0.08))
            squeezed += 1
        elif i + 1 < len(onsets):
            w["start"] = onsets[i + 1]               # early stamp of the first word of the next span
            w["end"] = max(w["end"], w["start"] + 0.08)
            w["moved"] = True
            moved += 1
    return moved, squeezed


def fix_boundaries(aligned, speech):
    """A sentence that follows another with no measurable gap, where the earlier sentence ends
    within 0.25 s of a speech offset and the later sentence has no token of its own before the
    following pause (every token stamped there runs to the offset), starts at that pause's end."""
    offs = [s[1] for s in speech]
    ons = [s[0] for s in speech]
    n = 0
    for i in range(1, len(aligned)):
        a_end, b = aligned[i - 1]["raw_end"], aligned[i]
        j = bisect.bisect_left(offs, a_end - 0.02)
        if j + 1 >= len(ons) or offs[j] > a_end + 0.25 or ons[j + 1] - offs[j] > 2.0:
            continue
        off, nxt = offs[j], ons[j + 1]
        head = [tk for tk in b["tokens"] if tk["start"] < nxt - 0.05]
        if b["raw_start"] < nxt and head and all(tk["end"] >= off - 0.02 for tk in head):
            b["raw_start"] = nxt
            n += 1
    return n


def coverage(words, speech):
    covered = [False] * len(speech)
    for w in words:
        i = span_index(speech, w["start"])
        if i >= 0 and w["start"] <= speech[i][1] + 0.05:
            covered[i] = True
    return covered


def find_gaps(covered, speech, min_gap=0.30):
    gaps, i = [], 0
    while i < len(speech):
        if not covered[i]:
            j = i
            while j + 1 < len(speech) and not covered[j + 1]:
                j += 1
            if speech[j][1] - speech[i][0] >= min_gap:
                gaps.append((speech[i][0], speech[j][1], i, j))
            i = j + 1
        else:
            i += 1
    return gaps


def transcribe_gaps(pcm, sr, speech, gaps):
    """Second pass over speech the first pass left without words."""
    from faster_whisper import WhisperModel
    model = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
    report, new_words = [], []
    with tempfile.TemporaryDirectory() as td:
        part, mono = Path(td) / "part24.wav", Path(td) / "mono16.wav"
        for g0, g1, i0, i1 in gaps:
            s0 = max(0, int((g0 - GAP_PAD) * sr))
            s1 = min(len(pcm), int((g1 + GAP_PAD) * sr))
            offset = s0 / sr
            audio = to_mono16(pcm, sr, s0, s1, part, mono)
            best, best_cov, used = [], -1, ""
            for label, kw in (("no-prompt", dict()), ("prompt", dict(initial_prompt=PROMPT))):
                segs, _ = model.transcribe(
                    audio, language="bn", beam_size=5, word_timestamps=True, vad_filter=False,
                    condition_on_previous_text=False, temperature=[0.0, 0.2, 0.4],
                    no_speech_threshold=None, no_repeat_ngram_size=3, **kw,
                )
                ws = []
                for s in segs:
                    for w in (s.words or []):
                        txt = w.word.strip()
                        if txt:
                            ws.append(dict(text=txt,
                                           start=round(min(max(float(w.start) + offset, g0 - GAP_PAD), g1 + GAP_PAD), 3),
                                           end=round(min(max(float(w.end) + offset, g0 - GAP_PAD), g1 + GAP_PAD), 3),
                                           prob=round(float(w.probability), 3), pass2=True))
                cov = sum(1 for c in coverage(ws, speech) if c)
                if cov > best_cov:
                    best, best_cov, used = ws, cov, label
                if ws:
                    break
            new_words += best
            report.append(dict(gap=[round(g0, 3), round(g1, 3)], spans=[i0, i1], attempt=used,
                               words=len(best), text=" ".join(w["text"] for w in best)))
            print(f"gap {g0:.2f}-{g1:.2f}s: {len(best)} words via {used or 'none'}", flush=True)
    return new_words, report


# ----------------------------------------------------------------------------- align
def speech_map(speech, t_from, t_to):
    segs = [(max(a, t_from), min(b, t_to)) for a, b in speech if b > t_from and a < t_to]
    cum = [0.0]
    for a, b in segs:
        cum.append(cum[-1] + (b - a))
    return cum, segs


def speech_to_real(cum, segs, tau):
    if not segs or tau <= 0:
        return segs[0][0] if segs else 0.0
    for k, (a, b) in enumerate(segs):
        if tau <= cum[k + 1] + 1e-9:
            return a + (tau - cum[k])
    return segs[-1][1]


def align_chars(sents, words, dur, speech):
    """Give every script character a time from the ASR characters it matches.

    Unmatched runs are spread over the measured speech time between their matched
    neighbours, so interpolated text never lands inside a pause.
    """
    s_chars, s_sent, s_tok, tok_text = [], [], [], []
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
    # an unmatched run lies between the END of its previous matched character and the START of
    # its next matched character; the next character's own time is not part of the run
    edges = [(-1, 0.0, 0.0)] + [(i, t0[i], t1[i]) for i in hits] + [(len(s_chars), dur, dur)]
    for (pi, _, pe), (ni, ns, _) in zip(edges, edges[1:]):
        span = ni - pi - 1
        if span <= 0:
            continue
        cum, segs = speech_map(speech, pe, ns)
        total = cum[-1] if segs else 0.0
        prev_sent = s_sent[pi] if pi >= 0 else -1
        next_sent = s_sent[ni] if ni < len(s_chars) else 10 ** 9
        idxs = [pi + 1 + k for k in range(span)]
        tail = [i for i in idxs if s_sent[i] == prev_sent]
        head = [i for i in idxs if s_sent[i] == next_sent]
        if not segs or any(s_sent[i] not in (prev_sent, next_sent) for i in idxs):
            # nothing measured between the anchors, or a whole unmatched sentence: spread over the
            # interval; such a sentence is flagged low confidence
            groups = [(idxs, (0.0, total))]
        elif len(segs) == 1 or not tail or not head:
            # one segment, or only one side of the boundary is unmatched: that side takes all the
            # measured speech between the anchors (before the first sentence, only the segment
            # that ends at the anchor: the speech before it is the spoken title)
            span_all = (cum[-2], cum[-1]) if (pi < 0 and len(segs) > 1) else (0.0, total)
            groups = [(g, span_all) for g in (tail, head) if g]
        else:
            # both sides are unmatched and a pause separates them: the tail of the earlier
            # sentence takes the speech before the last pause, the head of the later sentence
            # the speech after it
            cut = len(segs) - 1
            groups = [(tail, (cum[0], cum[cut])), (head, (cum[cut], cum[-1]))]
        for group, (c0, c1) in groups:
            g = len(group)
            for k, idx in enumerate(group):
                if total > 0:
                    t0[idx] = speech_to_real(cum, segs, c0 + (c1 - c0) * k / g)
                    t1[idx] = speech_to_real(cum, segs, c0 + (c1 - c0) * (k + 1) / g)
                else:
                    t0[idx] = pe + (ns - pe) * k / g
                    t1[idx] = pe + (ns - pe) * (k + 1) / g
    last = 0.0
    for i in range(len(s_chars)):  # keep times monotonic
        t0[i] = max(t0[i], last)
        t1[i] = max(t1[i], t0[i])
        last = t1[i]
    out = []
    for si, s in enumerate(sents):
        idx = [i for i, o in enumerate(s_sent) if o == si]
        seen = {}
        for i in idx:
            seen.setdefault(s_tok[i], []).append(i)
        tks = []
        for ti, ii in seen.items():
            m = sum(1 for i in ii if matched[i])
            tks.append(dict(text=tok_text[ti], start=round(t0[ii[0]], 3), end=round(t1[ii[-1]], 3),
                            matched_ratio=round(m / len(ii), 3)))
        out.append(dict(tokens=tks, n_chars=len(idx),
                        char_matched=round(sum(1 for i in idx if matched[i]) / max(1, len(idx)), 3),
                        raw_start=t0[idx[0]], raw_end=t1[idx[-1]]))
    return out, sum(1 for m in matched if m), len(s_chars)


def snap(t, points, tol):
    c = [o for o in points if abs(o - t) <= tol]
    return min(c, key=lambda o: abs(o - t)) if c else t


def settle_edges(aligned, speech, silences, dur):
    """Sentence edges from the raw character edges, respecting the measured speech.

    A sentence cannot start or end inside a pause: such an edge is moved to the pause edge. An
    edge pair that overlaps is split at its midpoint. An edge is then snapped to the nearest
    measured onset/offset within tolerance (0.40 s; 0.90 s for a low-confidence sentence) only
    when that does not cross the neighbouring sentence."""
    onsets = [s[0] for s in speech]
    offsets = [s[1] for s in speech]
    n = len(aligned)
    st = [a["raw_start"] for a in aligned]
    en = [a["raw_end"] for a in aligned]
    tol = [0.40 if a["char_matched"] >= 0.3 else 0.90 for a in aligned]

    def pause_at(t):
        for p0, p1 in silences:
            if p0 + 0.02 < t < p1 - 0.02:
                return p0, p1
        return None

    for i in range(1, n):
        a, b = en[i - 1], st[i]
        if a > b:
            a = b = (a + b) / 2
        p = pause_at(a)
        if p:
            a = p[0] if p[0] <= b + 0.02 else b
        q = pause_at(b)
        if q:
            b = q[1] if q[1] >= a - 0.02 else a
        if a == b:
            r = pause_at(a)
            if r:
                a, b = r
        en[i - 1], st[i] = a, b
    for i in range(n):
        c = [o for o in onsets if abs(o - st[i]) <= tol[i] and o <= en[i] and (i == 0 or o >= en[i - 1] - 0.02)]
        if c:
            st[i] = min(c, key=lambda o: abs(o - st[i]))
        c = [o for o in offsets if abs(o - en[i]) <= tol[i] and o >= st[i]
             and (i + 1 == n or o <= st[i + 1] + 0.02)]
        if c:
            en[i] = min(c, key=lambda o: abs(o - en[i]))
    for i in range(1, n):
        if en[i - 1] > st[i]:
            st[i] = en[i - 1] = (en[i - 1] + st[i]) / 2
    return st, en


def unassigned_speech(st, en, speech):
    """Measured speech time that lies in no sentence interval."""
    total = free = 0.0
    for a, b in speech:
        total += b - a
        cur = a
        for s0, s1 in zip(st, en):
            if s1 <= cur:
                continue
            if s0 >= b:
                break
            if s0 > cur:
                free += min(s0, b) - cur
            cur = max(cur, s1)
            if cur >= b:
                break
        if cur < b:
            free += b - cur
    return total, free


def mode_merge():
    OUT.mkdir(exist_ok=True)
    pcm, sr, ch, sw, n = load_wav(WAV)
    dur = len(pcm) / sr
    sha = hashlib.sha256(WAV.read_bytes()).hexdigest()
    assert sha == json.loads((OUT / "plan.json").read_text(encoding="utf-8"))["audio_sha256"], "narration changed"
    sil_data = json.loads((OUT / "silence.json").read_text(encoding="utf-8"))
    speech, sil, vstat = sil_data["speech"], sil_data["silence"], sil_data["stats"]
    onsets = [s[0] for s in speech]
    offsets = [s[1] for s in speech]

    files = sorted(SHARDS.glob("shard_*.json"))
    assert files, "no shard results found (run the asr job or keep production/shards in the repo)"
    words, lines, pieces, empty = [], [], 0, 0
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        words += d["words"]
        lines += d["segments"]
        pieces += len(d.get("pieces", []))
        empty += d.get("empty_pieces", 0)
    print(f"pass 1: words={len(words)} segments={len(lines)} pieces={pieces}", flush=True)

    # pass 2: speech spans the first pass left without words
    clamped = clamp_words(words, speech)
    bad = repeated_runs(words)
    words = [w for i, w in enumerate(words) if i not in bad]
    cov = coverage(words, speech)
    gaps = find_gaps(cov, speech)
    gap_report, still_open = [], []
    if gaps:
        new_words, gap_report = transcribe_gaps(pcm, sr, speech, gaps)
        bad2 = repeated_runs(new_words)
        new_words = [w for i, w in enumerate(new_words) if i not in bad2]
        for g0, g1, i0, i1 in gaps:
            words = [w for w in words if not (g0 - 0.05 <= w["start"] <= g1 + 0.05)]
        words += new_words
        clamp_words(words, speech)
        words.sort(key=lambda w: (w["start"], w["end"]))
        moved, squeezed = repair_words(words, speech)
        clamp_words(words, speech)
        words.sort(key=lambda w: (w["start"], w["end"]))
        cov = coverage(words, speech)
        still_open = [[round(speech[i][0], 3), round(speech[i][1], 3)] for i, c in enumerate(cov) if not c]
    still_open = [[round(speech[i][0], 3), round(speech[i][1], 3)] for i, c in enumerate(cov) if not c]
    if not gaps:
        moved, squeezed = repair_words(words, speech)
        clamp_words(words, speech)
        words.sort(key=lambda w: (w["start"], w["end"]))
    bad2 = bad2 if gaps else []
    last = 0.0
    for w in words:  # keep the merged list monotonic
        w["start"] = max(w["start"], last)
        w["end"] = max(w["end"], w["start"])
        last = w["end"]
    ainfo = dict(model="faster-whisper large-v3 int8 cpu, sharded, <=18 s pieces cut at pauses",
                 language="bn", shards=len(files), pieces=pieces, empty_pieces=empty, duration=round(dur, 3),
                 pass1_words=len(words) - sum(1 for w in words if w.get("pass2")), pass2_gaps=len(gap_report),
                 pass2_words=sum(1 for w in words if w.get("pass2")), clamped_words=clamped,
                 words_moved_to_another_span=moved, words_given_a_duration=squeezed,
                 repeated_words_removed=len(bad) + len(bad2),
                 uncovered_spans_after_pass2=len(still_open))
    (OUT / "asr_words.json").write_text(json.dumps(dict(info=ainfo, segments=lines, words=words),
                                                    ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "gap_pass.json").write_text(json.dumps(dict(gaps=gap_report, uncovered_spans=still_open),
                                                  ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"pass 2: gaps={len(gap_report)} clamped={clamped} repeats_removed={len(bad)} moved={moved} "
          f"squeezed={squeezed} uncovered_after={len(still_open)}", flush=True)

    sents = split_sentences(SCRIPT.read_text(encoding="utf-8"))
    aligned, hit, total = align_chars(sents, words, dur, speech)
    shifted = fix_boundaries(aligned, speech)
    ainfo["sentence_starts_moved_to_next_onset"] = shifted
    (OUT / "asr_words.json").write_text(json.dumps(dict(info=ainfo, segments=lines, words=words),
                                                    ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"script sentences={len(sents)} chars={total} matched={hit} ({hit / max(1, total):.1%}) "
          f"starts_moved={shifted}", flush=True)

    out = []
    starts, ends = settle_edges(aligned, speech, sil, dur)
    for s, al, st, en in zip(sents, aligned, starts, ends):
        conf = "high" if al["char_matched"] >= 0.5 else ("medium" if al["char_matched"] >= 0.3 else "low")
        out.append(dict(id=f"S{len(out) + 1:03d}", paragraph=s["paragraph"], text=s["text"],
                        start=round(st, 3), end=round(en, 3), asr_start=round(al["raw_start"], 3),
                        asr_end=round(al["raw_end"], 3), start_frame=int(round(st * FPS)),
                        end_frame=int(round(en * FPS)), matched_ratio=al["char_matched"], timing_confidence=conf,
                        chars=al["n_chars"], tokens=al["tokens"]))
    speech_total, speech_free = unassigned_speech([s["start"] for s in out], [s["end"] for s in out], speech)
    ainfo["speech_seconds"] = round(speech_total, 2)
    ainfo["speech_seconds_outside_sentences"] = round(speech_free, 2)
    for s in out:
        d = s["end"] - s["start"]
        s["chars_per_second"] = round(s["chars"] / d, 1) if d > 0 else None
        s["flags"] = ([] if s["timing_confidence"] != "low" else ["interpolated"]) + \
                     (["zero_length"] if d <= 0.05 else []) + \
                     (["fast"] if d > 0 and s["chars_per_second"] > 22 else []) + \
                     (["slow"] if d > 0 and s["chars_per_second"] < 3 else [])
    (OUT / "script_sentences.json").write_text(json.dumps(sents, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "sentence_times.json").write_text(json.dumps(dict(
        fps=FPS, audio_sha256=sha, duration=round(dur, 3), method=ainfo,
        note="ASR word times are proposals; script characters are matched to ASR characters, unmatched text is "
             "spread over measured speech time, and sentence boundaries are snapped to energy-VAD onsets/offsets. "
             "Not a listening review.",
        sentences=out), ensure_ascii=False, indent=1), encoding="utf-8")

    md = ["# Narration transcript and timing proposal", "",
          f"- Audio: `{WAV.name}` {dur:.3f} s, {sr} Hz, {ch} ch, PCM16, sha256 `{sha}`",
          f"- ASR: {ainfo['model']} (word timestamps = proposals, not certified)",
          f"- Script characters matched by ASR: {hit} / {total} ({hit / max(1, total):.1%})",
          f"- Pass 2 re-transcribed {len(gap_report)} uncovered gaps; speech spans still without words: {len(still_open)}",
          "- Script sentences are the semantic source; the audio is the timing source.", "",
          "## Script sentences with proposed times", "",
          "| id | start | end | conf | matched | chars/s | text |", "|---|---|---|---|---|---|---|"]
    for s in out:
        md.append(f"| {s['id']} | {s['start']:.2f} | {s['end']:.2f} | {s['timing_confidence']} | "
                  f"{s['matched_ratio']:.2f} | {s['chars_per_second']} | {s['text']} |")
    md += ["", "## Raw ASR segments (pass 1)", "", "| start | end | text |", "|---|---|---|"]
    for l in lines:
        md.append(f"| {l['start']:.2f} | {l['end']:.2f} | {l['text']} |")
    (OUT / "transcript.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    peak = float(np.max(np.abs(pcm))) if len(pcm) else 0.0
    rms = float(np.sqrt(np.mean(pcm * pcm))) if len(pcm) else 0.0
    gaps_s = [b - a for a, b in sil if b - a >= 0.25]
    n_low = sum(1 for s in out if s["timing_confidence"] == "low")
    n_flag = sum(1 for s in out if s["flags"])
    rep = ["# Audio analysis", "",
           "## Measured format", "",
           f"- File: `inputs/NARRATION.wav` ({WAV.stat().st_size} bytes), sha256 `{sha}`",
           f"- Sample rate {sr} Hz, channels {ch}, PCM16; duration {dur:.3f} s = {int(dur // 60)}m{dur % 60:05.2f}s",
           f"- Frames at {FPS} fps: {int(round(dur * FPS))} (exact audio length {dur * FPS:.3f} frames)",
           f"- Peak {db(peak):.2f} dBFS, RMS {db(rms):.2f} dBFS",
           f"- Energy VAD: floor {vstat['floor_db']} dB, speech peak {vstat['peak_db']} dB, threshold {vstat['threshold_db']} dB",
           f"- Speech spans {len(speech)}, pauses >=0.25 s: {len(gaps_s)} (median {float(np.median(gaps_s)) if gaps_s else 0:.2f} s, longest {max(gaps_s) if gaps_s else 0:.2f} s)",
           "", "## Timing method", "",
           "1. The unchanged WAV is cut into silence-safe shards, then into pieces of at most 18 s cut at real pauses.",
           "2. Pass 1: faster-whisper large-v3 (CPU int8) transcribes every piece with word timestamps (Silero VAD off).",
           f"3. Words are clamped to the speech span they start in; a word stamped with no duration or inside a "
           f"pause is put into the speech span it belongs to ({ainfo['words_moved_to_another_span']} moved, "
           f"{ainfo['words_given_a_duration']} given a duration); repeated-word loops (3 or more) are removed.",
           "4. Pass 2: every run of speech spans without words is re-transcribed on its own.",
           "5. Script characters are matched to ASR characters with difflib (runs shorter than 3 characters are ignored); "
           "an unmatched run is spread over the measured speech between its matched neighbours, and where a pause "
           "separates two sentences the earlier sentence's unmatched tail takes the speech before the pause and the "
           "later sentence's unmatched head the speech after it.",
           "6. A sentence edge inside a measured pause is moved to the pause edge, an overlapping edge pair is split at "
           "its midpoint, and an edge is snapped to the nearest energy-VAD onset/offset within 0.40 s (0.90 s for a "
           "low-confidence sentence) only when that does not cross the neighbouring sentence. A sentence that follows "
           "another with no gap and has no token of its own before the following pause starts at that pause's end "
           f"({shifted} sentences).",
           "7. The narration file is never rewritten, regenerated, cut or time-stretched.", "",
           "## Result", "",
           f"- Script characters matched: {hit} / {total} ({hit / max(1, total):.1%})",
           f"- Sentences: {len(out)}; low timing confidence: {n_low}; flagged for review: {n_flag}",
           f"- Pass 2 gaps: {len(gap_report)}; speech spans still without words: {len(still_open)}",
           f"- Measured speech {speech_total:.2f} s; outside every sentence interval: {speech_free:.2f} s "
           f"({speech_free / max(1e-9, speech_total):.1%}); the spoken title before the first sentence is part of this.",
           "", "## Limits", "",
           "- ASR word timestamps are proposals and were not certified by listening.",
           "- The narration is in a regional dialect; the ASR spells many words differently, so `matched_ratio` is a "
           "character-level measure, not a word accuracy score.",
           "- `timing_confidence: low` means the sentence text was interpolated between matched neighbours and snapped "
           "to pauses; its edges should be checked by ear before a cut depends on them.",
           "- This is not phoneme alignment; the film has no direct-dialogue lip-sync by design (single narrator).", ""]
    (OUT / "audio_analysis.md").write_text("\n".join(rep), encoding="utf-8")
    print("DONE", len(out), "sentences", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--asr", action="store_true")
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--merge", action="store_true")
    a = ap.parse_args()
    if a.plan:
        return mode_plan()
    if a.asr:
        return mode_asr(a.shard)
    if a.merge:
        return mode_merge()
    ap.error("choose --plan, --asr or --merge")


if __name__ == "__main__":
    sys.exit(main())
