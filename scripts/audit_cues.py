#!/usr/bin/env python3
"""Compare every storyboard narration cue with the supplied script and with the ASR
transcript of the narration, and write production/cue_audit.{json,md}.

This script never edits the script or the storyboard. It only records where the storyboard
cue is an exact quote of the script and where it is not, what the narration actually says at
that point (script sentence ids + raw ASR words), and the resulting conflict type.

The 16 non-exact cues were examined by hand against the storyboard blocks and the ASR; the
sentence ids below are that manual mapping. The ASR excerpt is computed from the mapping.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_audio as aa  # noqa: E402  (same sentence splitter and tokeniser as the timing run)

ROOT = Path(__file__).resolve().parents[1]
STORYBOARD = ROOT / "inputs" / "storyboard.txt"
SCRIPT = ROOT / "inputs" / "script.txt"
OUT = ROOT / "production"

# shot -> (script sentences the narration speaks for this cue, conflict kind, note)
MANUAL = {
    14: (["S034", "S035", "S036", "S037"], "cue-line-not-spoken",
         "The cue line is not in the script and is not heard. The picture (Kuddus alone while others laugh) "
         "matches the spoken passage."),
    26: (["S091"], "wording-differs", "Cue adds পরে; the narration says কয়দিন পর."),
    35: (["S131", "S132", "S133", "S134", "S135"], "cue-line-not-spoken",
         "The cue line is not in the script and is not heard. The picture (tea shop, Kuddus sitting apart) "
         "matches the spoken passage."),
    37: (["S144"], "wording-differs", "Cue drops কিছুক্ষণ পর and changes কইলেন to জিগাইলেন."),
    39: (["S155", "S156", "S157"], "wording-differs", "Cue joins S155 and S157 and leaves out S156, which is spoken between them."),
    41: (["S163", "S164", "S165"], "wording-differs", "Cue joins S163 and S165, adds পরে, and leaves out S164, which is spoken between them."),
    42: (["S166", "S167"], "person-differs", "Cue is first person (আমি বিশ্বাস করি নাই); the narration is third person about Kuddus Chacha."),
    43: (["S164"], "order-differs",
         "Cue is first person (আমি ... মারছিলাম); the narration says চাচা রাগ কইরা ... মারছিলেন. The slap is spoken "
         "inside shot 41's passage, before the confession, but the storyboard places this shot after shot 42."),
    44: (["S170"], "wording-differs", "Cue says চইলা গেল; the narration says চইলা যায়."),
    47: (["S181"], "wording-differs", "Cue leaves out কুদ্দুস চাচারে."),
    48: (["S188", "S189", "S190"], "wording-differs",
         "Cue says ওরে দেখছি মনে হয় / ডাকলাম না; the narration says দেখছি। দূর থেইকা। / ডাকতে গিয়া থাইমা গেছিলাম।"),
    56: (["S228"], "wording-differs", "Cue says চাচা কইলেন; the narration says তিনি কইলেন."),
    60: ([], "cue-line-not-spoken",
         "The cue line is not in the script and is not heard. No sentence is spoken between shot 59's cue (S245) "
         "and shot 61's cue (S246); the pause there is about 0.7 s."),
    61: (["S246"], "wording-differs", "Cue adds কুদ্দুস চাচার."),
    66: (["S276", "S277", "S278", "S279", "S280", "S281", "S282"], "wording-differs",
         "Cue joins S276 and S282 and leaves out S277-S281, which are spoken between them."),
    67: (["S283", "S284", "S285", "S286", "S287"], "wording-differs", "Cue leaves out S284, which is spoken between S283 and S285."),
}


def parse_shots(text):
    lines = text.split("\n")
    shots = []
    for i, line in enumerate(lines):
        m = re.match(r"^SHOT (\d{2}) — (.+?)\s*$", line)
        if not m:
            continue
        cue, cue_line = "", None
        for j in range(i + 1, min(i + 12, len(lines))):
            if lines[j].strip() == "NARRATION CUE":
                cue_line = j + 1
                cue = lines[j + 1].strip().strip('"').strip("“”")
                break
        shots.append(dict(shot=int(m.group(1)), title=m.group(2), cue=cue, cue_line=cue_line + 1 if cue_line else None))
    return shots


def main():
    sents = aa.split_sentences(SCRIPT.read_text(encoding="utf-8"))
    by_id = {f"S{i + 1:03d}": s for i, s in enumerate(sents)}
    toks, tok_sent = [], []
    for si, s in enumerate(sents):
        for t in aa.tokens(s["text"]):
            toks.append(t)
            tok_sent.append(si)
    times = json.loads((OUT / "sentence_times.json").read_text(encoding="utf-8"))["sentences"]
    t_by_id = {s["id"]: s for s in times}
    words = json.loads((OUT / "asr_words.json").read_text(encoding="utf-8"))["words"]
    shots = parse_shots(STORYBOARD.read_text(encoding="utf-8"))
    assert len(shots) == 70, len(shots)

    rows, covered = [], set()
    for sh in shots:
        ct = aa.tokens(sh["cue"])
        hit = None
        for i in range(len(toks) - len(ct) + 1):
            if toks[i:i + len(ct)] == ct:
                hit = (i, i + len(ct) - 1)
                break
        row = dict(shot=sh["shot"], title=sh["title"], cue=sh["cue"], cue_exact=hit is not None)
        if hit:
            ids = sorted({f"S{tok_sent[k] + 1:03d}" for k in range(hit[0], hit[1] + 1)})
            covered.update(ids)
            row.update(spoken_sentences=ids, kind="exact", note="")
        else:
            ids, kind, note = MANUAL[sh["shot"]]
            covered.update(ids)
            row.update(spoken_sentences=ids, kind=kind, note=note)
        if ids:
            lo = min(t_by_id[i]["start"] for i in ids)
            hi = max(t_by_id[i]["end"] for i in ids)
            row.update(window=[round(lo, 2), round(hi, 2)],
                       spoken_text=" ".join(by_id[i]["text"] for i in ids),
                       asr_text=" ".join(w["text"] for w in words if w["end"] > lo - 0.3 and w["start"] < hi + 0.3))
        else:
            row.update(window=None, spoken_text="", asr_text="")
        rows.append(row)

    (OUT / "cue_audit.json").write_text(json.dumps(dict(
        note="Storyboard cue vs script vs ASR. No source file was modified.",
        script_sentences=len(sents), shots=len(rows), exact=sum(1 for r in rows if r["cue_exact"]),
        sentences_quoted_by_exact_cues=len({x for r in rows if r["cue_exact"] for x in r["spoken_sentences"]}),
        sentences_covered_by_any_cue=len(covered),
        rows=rows), ensure_ascii=False, indent=1), encoding="utf-8")

    md = ["# Storyboard cue audit", "",
          "Every storyboard `NARRATION CUE` was compared with the supplied script and with the ASR transcript of "
          "the narration. Neither source file was edited.", "",
          f"- Shots: {len(rows)}; cues that are an exact quote of the script: {sum(1 for r in rows if r['cue_exact'])}",
          f"- Script sentences: {len(sents)}; sentences quoted by the exact cues: "
          f"{sum(len(r['spoken_sentences']) for r in rows if r['cue_exact'])}",
          f"- Cues that are not an exact quote: {sum(1 for r in rows if not r['cue_exact'])} "
          f"(shots {', '.join(str(r['shot']) for r in rows if not r['cue_exact'])})",
          "- In every non-exact case the narration speaks the script text, not the cue text (ASR evidence below).",
          "- ASR text is a machine transcript of a regional dialect: it is evidence of wording and order, not a "
          "certified transcript.", ""]
    for kind, title in (("cue-line-not-spoken", "Cue line not spoken"), ("order-differs", "Order differs"),
                        ("person-differs", "Person differs"), ("wording-differs", "Wording differs")):
        sel = [r for r in rows if r["kind"] == kind]
        if not sel:
            continue
        md += [f"## {title}", ""]
        for r in sel:
            md += [f"### Shot {r['shot']:02d} — {r['title']}", "",
                   f"- Storyboard cue: {r['cue']}",
                   f"- Spoken (script): {r['spoken_text'] or '(nothing)'}",
                   f"- Sentences: {', '.join(r['spoken_sentences']) or '(none)'}"
                   + (f"; audio window {r['window'][0]:.2f}-{r['window'][1]:.2f} s" if r["window"] else ""),
                   f"- ASR in that window: {r['asr_text'] or '(no words)'}",
                   f"- Note: {r['note']}", ""]
    (OUT / "cue_audit.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"cue audit: {len(rows)} shots, {sum(1 for r in rows if r['cue_exact'])} exact, "
          f"{sum(1 for r in rows if not r['cue_exact'])} non-exact", flush=True)


if __name__ == "__main__":
    main()
