#!/usr/bin/env python3
"""Audio-first timing analysis for the supplied narration.

Runs on a remote GitHub Actions runner (never locally). Steps:
  1. Read the ORIGINAL narration WAV (unchanged) and measure format/duration/peaks.
  2. Energy VAD -> speech/silence intervals.
  3. faster-whisper large-v3 (CPU int8) with word timestamps -> ASR proposal.
  4. Align ASR words to the supplied script tokens (difflib + gap interpolation).
  5. Sentence start/end = first/last aligned token, snapped to the nearest real
     speech onset/offset from the energy VAD when one lies close.

Outputs (production/):
  audio_analysis.md, transcript.md, asr_words.json, silence.json,
  script_sentences.json, sentence_times.json

Honesty limits: ASR word times are PROPOSALS. Nothing here is a listening review
and nothing here is phoneme alignment. The audio is never rewritten or stretched.
"""
import difflib
import hashlib
import json
import re
import sys
import unicodedata
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WAV = ROOT / "inputs" / "NARRATION.wav"
SCRIPT = ROOT / "inputs" / "script.txt"
OUT = ROOT / "production"
OUT.mkdir(exist_ok=True)
FPS = 24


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


def db(x):
    return 20 * np.log10(max(float(x), 1e-9))


def vad(pcm, sr):
    hop = int(0.010 * sr)
    win = int(0.020 * sr)
    n = 1 + max(0, (len(pcm) - win) // hop)
    rms = np.empty(n, dtype=np.float32)
    for i in range(n):
        seg = pcm[i * hop:i * hop + win]
        rms[i] = np.sqrt(np.mean(seg * seg)) if len(seg) else 0.0
    rdb = 20 * np.log10(np.maximum(rms, 1e-9))
    floor = float(np.percentile(rdb, 10))
    peak = float(np.percentile(rdb, 99.5))
    thr = max(floor + 10.0, peak - 36.0)
    speech = rdb > thr
    t = lambda i: i * hop / sr
    spans = []
    i = 0
    while i < n:
        if speech[i]:
            j = i
            while j < n and speech[j]:
                j += 1
            spans.append([t(i), t(j) + win / sr])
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
    tok = unicodedata.normalize("NFC", tok)
    tok = re.sub(r"[^ঀ-৿0-9A-Za-z]", "", tok)
    return tok


def tokens(text):
    return [t for t in (norm(x) for x in text.split()) if t]


# ----------------------------------------------------------------------------- asr
def run_asr():
    cache = OUT / "asr_words.json"
    if "--reuse-asr" in sys.argv and cache.exists():
        d = json.loads(cache.read_text(encoding="utf-8"))
        lines = d.get("segments", [])
        print("reusing cached ASR words:", len(d["words"]), flush=True)
        return d["words"], lines, d["info"]
    import subprocess
    import tempfile
    from faster_whisper import WhisperModel
    # faster-whisper decodes through PyAV; a 16 kHz mono WAV makes decoding independent of the PyAV build.
    with tempfile.TemporaryDirectory() as td:
        mono = Path(td) / "mono16k.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(WAV), "-vn", "-ac", "1", "-ar", "16000",
                        "-c:a", "pcm_s16le", str(mono)], check=True)
        audio = mono.read_bytes()
    model = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
    segs, info = model.transcribe(
        audio, language="bn", beam_size=5, word_timestamps=True,
        vad_filter=True, vad_parameters=dict(min_silence_duration_ms=350),
        condition_on_previous_text=False, temperature=0.0,
    )
    words, lines = [], []
    for s in segs:
        lines.append(dict(start=round(s.start, 3), end=round(s.end, 3), text=s.text.strip()))
        for w in (s.words or []):
            txt = w.word.strip()
            if txt:
                words.append(dict(text=txt, start=round(float(w.start), 3), end=round(float(w.end), 3),
                                  prob=round(float(w.probability), 3)))
    return words, lines, dict(model="faster-whisper large-v3 int8 cpu", language=info.language,
                              duration=round(float(info.duration), 3))


def save_asr(words, lines, ainfo):
    (OUT / "asr_words.json").write_text(json.dumps(dict(info=ainfo, segments=lines, words=words),
                                                     ensure_ascii=False, indent=1), encoding="utf-8")


# ----------------------------------------------------------------------------- align
def align(script_tok, words):
    a = script_tok
    b = [norm(w["text"]) for w in words]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    times = [None] * len(a)
    conf = [0.0] * len(a)
    anchors = [(-1, -1)]
    for blk in sm.get_matching_blocks():
        if blk.size:
            anchors.append((blk.a, blk.b))
    anchors.append((len(a), len(b)))
    for (a0, b0), (a1, b1) in zip(anchors, anchors[1:]):
        for k in range(a1 - a0):
            w = words[b0 + k]
            times[a0 + k] = (w["start"], w["end"])
            conf[a0 + k] = 1.0
        if a1 == a0:
            continue
        # unmatched script span (a0, a1) sits between matched anchors; ASR span is (b1, b0)
        lo = anchors[anchors.index((a0, b0)) - 1] if (a0, b0) != anchors[0] else (-1, -1)
        prev_end = words[lo[1] + (a0 - lo[0]) - 1]["end"] if (a0, b0) != anchors[0] else 0.0
        nxt_start = words[b1]["start"] if b1 < len(b) else (words[-1]["end"] if words else 0.0)
        span = a1 - a0
        if b1 > b0:
            t0, t1 = words[b0]["start"], words[b1 - 1]["end"]
            if b1 - b0 == span:
                for k in range(span):
                    times[a0 + k] = (words[b0 + k]["start"], words[b0 + k]["end"])
                    conf[a0 + k] = 0.5
            else:
                lens = np.array([max(1, len(a[a0 + k])) for k in range(span)], dtype=float)
                cum = np.concatenate([[0], np.cumsum(lens)]) / lens.sum()
                for k in range(span):
                    times[a0 + k] = (round(float(t0 + (t1 - t0) * cum[k]), 3),
                                     round(float(t0 + (t1 - t0) * cum[k + 1]), 3))
                    conf[a0 + k] = 0.4
        else:
            lens = np.array([max(1, len(a[a0 + k])) for k in range(span)], dtype=float)
            cum = np.concatenate([[0], np.cumsum(lens)]) / lens.sum()
            for k in range(span):
                times[a0 + k] = (round(float(prev_end + (nxt_start - prev_end) * cum[k]), 3),
                                 round(float(prev_end + (nxt_start - prev_end) * cum[k + 1]), 3))
                conf[a0 + k] = 0.2
    # monotonic clean-up
    last = 0.0
    for i, tt in enumerate(times):
        if tt is None:
            times[i] = (last, last)
            continue
        s, e = tt
        s = max(s, last)
        e = max(e, s)
        times[i] = (s, e)
        last = e
    return times, conf


def snap_start(t, onsets, tol=0.40):
    c = [o for o in onsets if abs(o - t) <= tol]
    return min(c, key=lambda o: abs(o - t)) if c else t


def snap_end(t, offsets, tol=0.40):
    c = [o for o in offsets if abs(o - t) <= tol]
    return min(c, key=lambda o: abs(o - t)) if c else t


def main():
    pcm, sr, ch, sw, n = load_wav(WAV)
    dur = len(pcm) / sr
    sha = hashlib.sha256(WAV.read_bytes()).hexdigest()
    speech, sil, vstat = vad(pcm, sr)
    onsets = [s[0] for s in speech]
    offsets = [s[1] for s in speech]

    sents = split_sentences(SCRIPT.read_text(encoding="utf-8"))
    script_tok, owner = [], []
    for si, s in enumerate(sents):
        tk = tokens(s["text"])
        script_tok += tk
        owner += [si] * len(tk)
    print(f"audio {dur:.3f}s sr={sr} ch={ch} | script sentences={len(sents)} tokens={len(script_tok)}", flush=True)

    words, lines, ainfo = run_asr()
    print(f"asr words={len(words)} segments={len(lines)}", flush=True)
    save_asr(words, lines, ainfo)
    (OUT / "silence.json").write_text(json.dumps(dict(speech=[[round(a, 3), round(b, 3)] for a, b in speech],
                                                       silence=sil, stats=vstat), indent=1), encoding="utf-8")

    times, conf = align(script_tok, words)

    out = []
    for si, s in enumerate(sents):
        idx = [i for i, o in enumerate(owner) if o == si]
        raw_s, raw_e = times[idx[0]][0], times[idx[-1]][1]
        st = snap_start(raw_s, onsets)
        en = snap_end(raw_e, offsets)
        ws = []
        for i in idx:
            ws.append(dict(text=script_tok[i], start=round(times[i][0], 3), end=round(times[i][1], 3),
                           matched=conf[i] >= 1.0, conf=conf[i]))
        out.append(dict(id=f"S{si + 1:03d}", paragraph=s["paragraph"], text=s["text"],
                        start=round(st, 3), end=round(en, 3), asr_start=round(raw_s, 3), asr_end=round(raw_e, 3),
                        start_frame=int(round(st * FPS)), end_frame=int(round(en * FPS)),
                        matched_ratio=round(sum(1 for i in idx if conf[i] >= 1.0) / max(1, len(idx)), 3),
                        words=ws))
    # enforce order / no overlap
    for a, b in zip(out, out[1:]):
        if a["end"] > b["start"]:
            mid = round((a["end"] + b["start"]) / 2, 3)
            a["end"] = mid
            b["start"] = mid
    (OUT / "script_sentences.json").write_text(json.dumps(sents, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "sentence_times.json").write_text(json.dumps(dict(
        fps=FPS, audio_sha256=sha, duration=round(dur, 3), method=ainfo,
        note="ASR word times are proposals; sentence boundaries are snapped to energy-VAD onsets/offsets. Not a listening review.",
        sentences=out), ensure_ascii=False, indent=1), encoding="utf-8")

    # transcript.md
    md = ["# Narration transcript and timing proposal", "",
          f"- Audio: `{WAV.name}` {dur:.3f} s, {sr} Hz, {ch} ch, PCM16, sha256 `{sha}`",
          f"- ASR: {ainfo['model']} (word timestamps = proposals, not certified)",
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
           "1. faster-whisper large-v3 (CPU int8) transcribes the unchanged WAV with word timestamps.",
           "2. ASR words are aligned to the supplied script tokens with difflib; unmatched spans are interpolated and flagged (`conf`).",
           "3. Each sentence start/end is the first/last aligned token, snapped to the nearest energy-VAD speech onset/offset within 0.40 s.",
           "4. The narration file is never rewritten, regenerated, cut or time-stretched.", "",
           "## Limits", "",
           "- ASR word timestamps are proposals and were not certified by listening.",
           "- Bengali numerals/words that ASR writes differently are interpolated (`matched_ratio` < 1).",
           "- This is not phoneme alignment; the film has no direct-dialogue lip-sync by design (single narrator).", ""]
    (OUT / "audio_analysis.md").write_text("\n".join(rep), encoding="utf-8")
    print("DONE", len(out), "sentences", flush=True)


if __name__ == "__main__":
    sys.exit(main())
