#!/usr/bin/env python3
"""Build the shot timing map (production/shot_timing.json + shot_timing.md) and the
quoted-speech map (production/dialogue_map.json) from the audio-led sentence times.

Inputs : production/sentence_times.json, asr_words.json, silence.json, cue_audit.json,
         inputs/storyboard.txt (shot titles only)
Outputs: production/shot_timing.json, production/shot_timing.md, production/dialogue_map.json

The narration is the timing authority: every one of the 305 script sentences is assigned to
exactly one timeline entry, in narration order. The storyboard cues are anchors, not a
partition; the sentences a cue does not quote are placed by matching the shot's composition.
Cuts are placed at the middle of the measured pause between two shots; where the narration
runs on without a pause the cut is placed at the sentence boundary and flagged.

Owner decisions applied here (2026-12-03):
  * spoken script text is the narration text of record; a storyboard cue that differs is kept
    verbatim as a label and flagged;
  * shot 43 (the slap) follows the audio: 41a -> 43 -> 41b -> 42 -> 44;
  * shots 14, 35 and 60 are kept; shot 60 is a silent insert inside sentence S245.

Beats are coverage proposals for the key-scene gate, not approved shots. This script never
edits the script, the storyboard or the narration.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_audio as aa  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "production"
STORYBOARD = ROOT / "inputs" / "storyboard.txt"
FPS = 24

# Timeline entries in film order. "sents" is an inclusive sentence range.
# beats: (sentence range or token, coverage proposal, needs_new_coverage)
PLAN = [
    dict(shot=1, sents="S001-S001",
         beats=[("title", "0.00-3.37 s: the spoken title over the opening; the storyboard has no title card", True),
                ("S001-S001", "cemetery establishing wide, eleven attendees (as storyboard)", False)],
         note="The narration opens with the film title (not a script sentence) before S001."),
    dict(shot=2, sents="S002-S003",
         beats=[("S002-S003", "Rashed's POV count of the eleven, then his profile close-up (as storyboard)", False)]),
    dict(shot=3, sents="S004-S004", beats=[("S004-S004", "two villagers talking after the janaza (as storyboard)", False)]),
    dict(shot=4, sents="S005-S008",
         beats=[("S005-S006", "first speaker: the liar to the end", False),
                ("S007-S007", "second speaker: 'wouldn't the son come to his father's janaza?'", False),
                ("S008-S008", "Jalil's reaction", False)]),
    dict(shot=5, sents="S009-S014",
         beats=[("S009-S010", "over Rashed's shoulder: the grave; he lowers his head", False),
                ("S011-S012", "his fist closes and relaxes", False),
                ("S013-S014", "soil clump insert, then match cut to the tea-cup rim", False)],
         note="Inner narration over one static composition; the longest hold in chapter 1."),
    dict(shot=6, sents="S015-S015", beats=[("S015-S015", "bazaar establishing wide, tea stall, Kuddus on the bench (as storyboard)", False)]),
    dict(shot=7, sents="S016-S018", beats=[("S016-S018", "Jalil pours tea; Kuddus holds the cup (as storyboard)", False)]),
    dict(shot=8, sents="S019-S019", beats=[("S019-S019", "Kuddus tells the minister story (as storyboard)", False)]),
    dict(shot=9, sents="S020-S020", beats=[("S020-S020", "Jalil's question, reaction only (as storyboard)", False)]),
    dict(shot=10, sents="S021-S021", beats=[("S021-S021", "the minister's phone call (as storyboard)", False)]),
    dict(shot=11, sents="S022-S022", beats=[("S022-S022", "Jalil's tease (as storyboard)", False)]),
    dict(shot=12, sents="S023-S025", beats=[("S023-S025", "Kuddus's retort, the cup put down, the laughter", False)]),
    dict(shot=13, sents="S026-S035",
         beats=[("S026-S031", "quiet bazaar wide named in shot 12's transition: the claims about the son, the village's disbelief", True),
                ("S032-S033", "cloth shop: the new panjabi on the hanger (as storyboard)", False),
                ("S034-S035", "the Jalil-Kuddus dialogue about the shirt, over the panjabi", False)],
         note="The cue quotes S032-S033; the shot also carries S026-S031 and S034-S035."),
    dict(shot=14, sents="S036-S037",
         beats=[("S036-S037", "Kuddus alone at the shop while the others laugh (as storyboard)", False)],
         note="The cue line is not spoken; the picture matches S036-S037."),
    dict(shot=15, sents="S038-S040", beats=[("S038-S040", "Rahima's courtyard: mother and son (as storyboard)", False)]),
    dict(shot=16, sents="S041-S045", beats=[("S041-S045", "the meal: she pushes the bowl to him (as storyboard)", False)]),
    dict(shot=17, sents="S046-S051",
         beats=[("S046-S048", "the cough, the blood on the cloth (as storyboard)", False),
                ("S049-S051", "she refuses the doctor: 'don't worry about me, study'", False)]),
    dict(shot=18, sents="S052-S053", beats=[("S052-S053", "the doctor's hand gives the prescription (as storyboard)", False)]),
    dict(shot=19, sents="S054-S054", beats=[("S054-S054", "notes and coins in his hands (as storyboard)", False)]),
    dict(shot=20, sents="S055-S061",
         beats=[("S055-S058", "school office: Rashed writes the accounts, the Head Sir in the background (as storyboard)", False),
                ("S059-S061", "the drawer: eight thousand taka; where the key is kept", False)],
         note="S060 is low-confidence timing (interpolated)."),
    dict(shot=21, sents="S062-S067",
         beats=[("S062-S062", "night: the mother's cough (as storyboard)", False),
                ("S063-S067", "the glass of water; 'why aren't you asleep?'; she sits beside him", False)],
         note="S063 says Rashed sat in the courtyard; the storyboard puts him on the floor by the door inside."),
    dict(shot=22, sents="S068-S070", beats=[("S068-S070", "her hand on his; he says nothing (as storyboard)", False)]),
    dict(shot=23, sents="S071-S072",
         beats=[("S071-S071", "the village lane at night, the key in his hand (as storyboard)", False),
                ("S072-S072", "arrival at the school's back wall: the broken window", False)]),
    dict(shot=24, sents="S073-S079",
         beats=[("S073-S075", "inside the office: through the window, the drawer key, the eight thousand taka", True),
                ("S076-S079", "coming out: Kuddus in the alley; Rashed walks on (as storyboard)", False)],
         note="The break-in (S073-S075) has no storyboard picture."),
    dict(shot=25, sents="S080-S090",
         beats=[("S080-S085", "the examination; the doctor's hands; 'it has been going on a long time' (as storyboard)", False),
                ("S086-S090", "the hospital pharmacy: Kuddus buying his own medicine, the prescription in Rashed's hand, the salam", True)],
         note="The pharmacy meeting (S086-S090) has no storyboard picture; it is recalled in S147-S148."),
    dict(shot=26, sents="S091-S105",
         beats=[("S091-S093", "a few days later; he comes back with the medicine, she is lying still", False),
                ("S094-S099", "the glass of water, the nurse, he calls, no answer", False),
                ("S100-S105", "the cloth bag by the pillow, the washed school shirt (as storyboard)", False)],
         note="S123/S231/S232 are low-confidence timing (interpolated); this shot carries S091-S105."),
    dict(shot=27, sents="S106-S110", beats=[("S106-S110", "the Head Sir searches the drawer; Rashed lowers his head (as storyboard)", False)]),
    dict(shot=28, sents="S111-S112", beats=[("S111-S112", "'did you take it?'; Rashed says nothing (as storyboard)", False)]),
    dict(shot=29, sents="S113-S116", beats=[("S113-S116", "the crowd's verdict; Rashed does not react (as storyboard)", False)]),
    dict(shot=30, sents="S117-S117", beats=[("S117-S117", "Kuddus in the school doorway (as storyboard)", False)]),
    dict(shot=31, sents="S118-S120", beats=[("S118-S120", "'I took the money'; the Head Sir's 'you?'; 'yes' (as storyboard)", False)]),
    dict(shot=32, sents="S121-S125",
         beats=[("S121-S123", "'why did you take it?' 'needed money' 'you stole the poor students' exam money?' (as storyboard)", False),
                ("S124-S125", "Kuddus lowers his head; 'the police must be told'", False)],
         note="S123 is low-confidence timing (interpolated)."),
    dict(shot=33, sents="S126-S127", beats=[("S126-S127", "his hand rises: seven days (as storyboard)", False)]),
    dict(shot=34, sents="S128-S130", beats=[("S128-S130", "the land sale, the money returned, his last asset (as storyboard)", False)]),
    dict(shot=35, sents="S131-S135",
         beats=[("S131-S132", "the customer's remark at the tea shop", False),
                ("S133-S135", "Kuddus says nothing, puts the cup down (as storyboard)", False)],
         note="The cue line is not spoken; the picture matches S131-S135."),
    dict(shot=36, sents="S136-S143",
         beats=[("S136-S138", "Rashed enters; the wooden bed and the old almirah named in the narration", True),
                ("S139-S143", "the yard: 'sit'; 'how is your mother?'; Rashed lowers his head (as storyboard)", False)],
         note="The narration names a wooden bed and an almirah that shot 36's environment list does not include."),
    dict(shot=37, sents="S144-S150",
         beats=[("S144-S145", "the question; Rashed stiffens (as storyboard)", False),
                ("S146-S150", "Kuddus's account: the alley, the hospital, the prescription; Rashed silent; 'how much?'", False)],
         note="The cue quotes S144; the shot also carries S145-S150."),
    dict(shot=38, sents="S151-S153", beats=[("S151-S153", "'eight thousand'; 'what did you do with it?' 'treated my mother' (as storyboard)", False)]),
    dict(shot=39, sents="S154-S158",
         beats=[("S154-S155", "Kuddus looks toward the yard", False),
                ("S156-S158", "flashback: Babu in the old yard, class seven (as storyboard)", False)]),
    dict(shot=40, sents="S159-S161", beats=[("S159-S161", "the tin box: two hundred taka missing (as storyboard)", False)]),
    dict(shot=41, part="a", sents="S162-S163", beats=[("S162-S163", "Babu denies it (as storyboard)", False)]),
    dict(shot=43, sents="S164-S164", beats=[("S164-S164", "the two slaps (as storyboard)", False)],
         note="Moved before the confession to follow the narration; the cue's first-person wording is not spoken."),
    dict(shot=41, part="b", sents="S165-S165", beats=[("S165-S165", "Babu cries and tells the truth (as storyboard)", False)]),
    dict(shot=42, sents="S166-S169",
         beats=[("S166-S167", "Kuddus does not believe him (as storyboard)", False),
                ("S168-S169", "'I called him a thief in front of everyone' over Kuddus's face", False)],
         note="The cue is first person; the narration is third person. S168-S169 have no storyboard picture."),
    dict(shot=44, sents="S170-S172",
         beats=[("S170-S170", "the doorway: Babu leaves (as storyboard)", False),
                ("S171-S172", "Kuddus alone; the night passes", False)]),
    dict(shot=45, sents="S173-S175", beats=[("S173-S175", "the search: bazaar, relatives, bus stand; nowhere (as storyboard)", False)]),
    dict(shot=46, sents="S176-S178", beats=[("S176-S178", "the bed, the open door, the hand on the sheet (as storyboard)", False)]),
    dict(shot=47, sents="S179-S185",
         beats=[("S179-S183", "her last question; 'he's coming, he sent word'", False),
                ("S184-S185", "another lie; Kuddus alone", False)]),
    dict(shot=48, sents="S186-S190",
         beats=[("S186-S187", "present: Rashed asks, Kuddus shakes his head (verandah two-shot)", True),
                ("S188-S190", "the bus stand: the hand rises and falls (as storyboard)", False)],
         note="S186-S187 are present-time dialogue with no storyboard picture."),
    dict(shot=49, sents="S191-S198",
         beats=[("S191-S194", "'why didn't you call?'; 'if he recognises me and turns away?'; silence (as storyboard)", False),
                ("S195-S198", "'I'm not saying you're innocent'; 'if everyone calls you a thief...'", False)]),
    dict(shot=50, sents="S199-S205",
         beats=[("S199-S201", "'I couldn't give my son a second chance' (as storyboard)", False),
                ("S202-S205", "Rashed sits in the yard; 'don't give up your studies'", False)]),
    dict(shot=51, sents="S206-S208", beats=[("S206-S208", "the lane, the workshop, the lamp at night (as storyboard)", False)]),
    dict(shot=52, sents="S209-S209", beats=[("S209-S209", "the appointment paper (as storyboard)", False)]),
    dict(shot=53, sents="S210-S219",
         beats=[("S210-S211", "back in the village; meeting Kuddus", False),
                ("S212-S219", "the money offered and refused; 'the land is gone, land will come again' (as storyboard)", False)]),
    dict(shot=54, sents="S220-S222", beats=[("S220-S222", "the empty bench at the tea stall (as storyboard)", False)]),
    dict(shot=55, sents="S223-S227",
         beats=[("S223-S224", "the blue shirt, the missing button (as storyboard)", False),
                ("S225-S227", "'will you get this stitched?' 'yes' 'you could buy a new one'", False)]),
    dict(shot=56, sents="S228-S229", beats=[("S228-S229", "'this is Babu's shirt'; he looks down, a small smile (as storyboard)", False)]),
    dict(shot=57, sents="S230-S236",
         beats=[("S230-S232", "he is ill; in bed; the folded blue shirt (as storyboard)", False),
                ("S233-S236", "'seen a doctor?' 'yes' 'taking medicine?' 'yes'", False)],
         note="S231-S232 are low-confidence timing (interpolated)."),
    dict(shot=58, sents="S237-S243",
         beats=[("S237-S240", "'are there poor students in your school?' (as storyboard)", False),
                ("S241-S243", "silence; 'one day I'll come to your school'; 'come when you are well'", False)]),
    dict(shot=59, sents="S244-S245",
         beats=[("S244-S245a", "the neighbour at the door (as storyboard); 'a few days later'", False)],
         note="S244 ('he said nothing more') is bridged over the neighbour at the door so the shot is not under 2 s; "
              "starting after S244 would leave 1.45 s."),
    dict(shot=60, sents="S245-S245", cut=("word", "S245", "কুদ্দুস"),
         beats=[("S245b", "the empty room under 'Kuddus Chacha died' and the pause that follows (as storyboard)", False)],
         note="Silent insert inside S245; the cue line is not spoken."),
    dict(shot=61, sents="S246-S247", beats=[("S246-S247", "cemetery master, eleven attendees; they start to leave (as storyboard)", False)]),
    dict(shot=62, sents="S248-S249", beats=[("S248-S249", "the tea stall: 'if the son were really in Dubai, wouldn't he get word?' (as storyboard)", False)]),
    dict(shot=63, sents="S250-S261",
         beats=[("S250-S252", "Rashed stands; 'he has no son in Dubai'; everyone looks (as storyboard)", False),
                ("S253-S259", "the account of Babu: the two hundred taka, the thief, the boy who left", False),
                ("S260-S261", "Jalil's question; Rashed silent", False)]),
    dict(shot=64, sents="S262-S270",
         beats=[("S262-S263", "'I stole eight thousand taka too'; no one speaks (as storyboard)", False),
                ("S264-S268", "the fund, the treatment, Kuddus knew and took the blame", False),
                ("S269-S270", "Jalil puts the cup down", False)]),
    dict(shot=65, sents="S271-S275",
         beats=[("S271-S273", "no one abuses him; the Head Sir's bowed head (as storyboard)", False),
                ("S274-S275", "did they believe him? the thing in his chest came out", False)],
         note="S275 is low-confidence timing (interpolated)."),
    dict(shot=66, sents="S276-S282",
         beats=[("S276-S277", "the house; the door is open (as storyboard)", False),
                ("S278-S281", "the yard: Halima Khala; 'have you packed Chacha's things?' 'what else is there, son?'", True),
                ("S282-S282", "inside: the wooden box (as storyboard)", False)],
         note="The cue joins S276 and S282; S277-S281 are spoken between them."),
    dict(shot=67, sents="S283-S288", beats=[("S283-S288", "the notebook: the entries, the last page (as storyboard)", False)]),
    dict(shot=68, sents="S289-S291", beats=[("S289-S291", "the blue shirt under the notebook; the missing button (as storyboard)", False)]),
    dict(shot=69, sents="S292-S298",
         beats=[("S292-S294", "Halima Khala at the door: 'don't take it down, son'; he folds the shirt back (as storyboard)", False),
                ("S295-S298", "'did Chacha ever find Babu's address?' 'no, son; he only said, one day he'll come'", False)]),
    dict(shot=70, sents="S299-S305",
         beats=[("S299-S301", "Rashed at the door; the rusty hook beside it", False),
                ("S302-S305", "the door stays open; he leaves; the static wide holds to the end (as storyboard)", False)],
         note="The storyboard's final wide is static; the hook named in S300 is a small detail in it."),
]


def parse_range(s):
    a, b = s.split("-")
    return int(a[1:]), int(b[1:])


def parse_shots(text):
    out = {}
    for line in text.split("\n"):
        m = re.match(r"^SHOT (\d{2}) — (.+?)\s*$", line)
        if m:
            out[int(m.group(1))] = m.group(2)
    return out


def find_cut(prev_end, next_start, silences):
    """Midpoint of the measured silence that contains the boundary; otherwise the boundary."""
    b = (prev_end + next_start) / 2
    for s0, s1 in silences:
        if s0 - 1e-6 <= b <= s1 + 1e-6:
            return (s0 + s1) / 2, s1 - s0, "pause_mid"
    gap = next_start - prev_end
    return b, gap, ("sentence_gap" if gap >= 0.05 else "no_pause")


def main():
    st = json.loads((OUT / "sentence_times.json").read_text(encoding="utf-8"))
    sents = st["sentences"]
    by_id = {s["id"]: s for s in sents}
    silences = json.loads((OUT / "silence.json").read_text(encoding="utf-8"))["silence"]
    words = json.loads((OUT / "asr_words.json").read_text(encoding="utf-8"))["words"]
    audit = {r["shot"]: r for r in json.loads((OUT / "cue_audit.json").read_text(encoding="utf-8"))["rows"]}
    titles = parse_shots(STORYBOARD.read_text(encoding="utf-8"))
    total_frames = int(round(st["duration"] * FPS))

    # ---- validate the partition (S245 is split at a word boundary between shots 59 and 60)
    used = []
    for i, e in enumerate(PLAN):
        a, b = parse_range(e["sents"])
        for k in range(a, b + 1):
            if used and used[-1] == k and e.get("cut") and e["cut"][0] == "word":
                continue  # tail of the sentence whose head is in the previous entry
            used.append(k)
    assert used == list(range(1, len(sents) + 1)), "sentences must be assigned once, in order"

    entries = []
    for i, e in enumerate(PLAN):
        a, b = parse_range(e["sents"])
        ids = [f"S{k:03d}" for k in range(a, b + 1)]
        start = by_id[ids[0]]["start"]
        end = by_id[ids[-1]]["end"]
        cut_in = None
        if i > 0:
            prev = entries[-1]
            mode = e.get("cut")
            if mode and mode[0] == "word":
                s0 = by_id[mode[1]]["start"]
                cand = [w for w in words if w["start"] >= s0 - 0.15 and "".join(aa.norm(w["text"])).startswith(mode[2])]
                assert cand, f"word {mode[2]} not found in {mode[1]}"
                t, pause, rule = cand[0]["start"], 0.0, f"word_boundary:{mode[2]}"
            else:
                t, pause, rule = find_cut(prev["speech_end"], start, silences)
            cut_in = dict(time=round(t, 3), rule=rule, pause=round(pause, 3))
            prev["end"] = round(t, 3)
            start = t          # the entry begins at its cut, not at the first word
        entries.append(dict(order=i + 1, shot=e["shot"], part=e.get("part", ""), label=f"{e['shot']:02d}{e.get('part', '')}",
                            title=titles[e["shot"]], sentence_ids=ids, speech_start=by_id[ids[0]]["start"], speech_end=end,
                            start=start, end=None, cut_in=cut_in, beats=e["beats"], note=e.get("note", ""),
                            cut=e.get("cut")))
    entries[-1]["end"] = round(total_frames / FPS, 3)
    for i, en in enumerate(entries):
        en["start_frame"] = int(round(en["start"] * FPS))
    for i, en in enumerate(entries):
        en["end_frame"] = entries[i + 1]["start_frame"] if i + 1 < len(entries) else total_frames
        assert en["end_frame"] > en["start_frame"], (en["label"], en["start_frame"], en["end_frame"])
    assert entries[0]["start_frame"] == 0 and entries[-1]["end_frame"] == total_frames

    shots_out = []
    for en in entries:
        ids = en["sentence_ids"]
        dur = en["end_frame"] - en["start_frame"]
        chars = sum(by_id[i]["chars"] for i in ids)
        speech = sum(by_id[i]["end"] - by_id[i]["start"] for i in ids)
        low = [i for i in ids if by_id[i]["timing_confidence"] == "low"]
        au = audit[en["shot"]]
        flags = []
        if not au["cue_exact"]:
            flags.append(f"cue:{au['kind']}")
        if dur / FPS > 20.0:
            flags.append("long")
        if any(b[2] for b in en["beats"]):
            flags.append("new_coverage")
        if en["cut_in"] and en["cut_in"]["rule"] in ("no_pause", "sentence_gap"):
            flags.append("cut_without_measured_pause")
        if low:
            flags.append("low_confidence_sentence")
        shots_out.append(dict(
            order=en["order"], shot=en["shot"], part=en["part"], label=en["label"], title=en["title"],
            start_frame=en["start_frame"], end_frame=en["end_frame"], frames=dur,
            start=round(en["start_frame"] / FPS, 3), end=round(en["end_frame"] / FPS, 3),
            duration=round(dur / FPS, 3), cut_in=en["cut_in"],
            storyboard_cue=au["cue"], cue_is_exact_script_quote=au["cue_exact"], cue_kind=au["kind"],
            sentences=ids, sentence_count=len(ids),
            speech_start=round(en["speech_start"], 3), speech_end=round(en["speech_end"], 3),
            speech_seconds=round(speech, 2), chars=chars, chars_per_second=round(chars / speech, 1) if speech > 0 else None,
            low_confidence_sentences=low,
            beats=[dict(range=b[0], coverage=b[1], needs_new_coverage=b[2]) for b in en["beats"]],
            flags=flags, note=en["note"]))

    doc = dict(
        fps=FPS, total_frames=total_frames, duration=round(total_frames / FPS, 3), audio_duration=st["duration"],
        audio_sha256=st["audio_sha256"],
        authority="The narration WAV is the timing authority. Sentence times are ASR-derived proposals, not a listening review.",
        decisions=[
            "Spoken script text is the narration text of record; storyboard cues that differ are kept verbatim and flagged.",
            "Shot 43 follows the audio: 41a -> 43 -> 41b -> 42 -> 44.",
            "Shots 14, 35 and 60 are kept; shot 60 is a silent insert inside S245.",
        ],
        cut_rule="Cut at the middle of the measured silence between shots; if the narration runs on without a pause, cut at the "
                 "sentence boundary and flag it. Every boundary is quantised to 24 fps.",
        shot_count=len({s["shot"] for s in shots_out}), timeline_entries=len(shots_out),
        shots=shots_out)
    (OUT / "shot_timing.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- readable outline
    def mmss(t):
        return f"{int(t // 60)}:{t % 60:05.2f}"

    md = ["# Shot timing map (audio-led outline)", "",
          f"- Narration {st['duration']:.3f} s = {total_frames} frames at {FPS} fps; {len(sents)} sentences; "
          f"{doc['shot_count']} storyboard shots in {len(shots_out)} timeline entries.",
          "- The narration is the timing authority. Times are ASR-derived proposals, not a listening review.",
          "- Cut rule: " + doc["cut_rule"], "",
          "## Timeline", "",
          "| # | shot | start | end | dur | sentences | cue | flags |", "|---|---|---|---|---|---|---|---|"]
    for s in shots_out:
        cue = "exact" if s["cue_is_exact_script_quote"] else s["cue_kind"]
        md.append(f"| {s['order']} | {s['label']} {s['title']} | {mmss(s['start'])} | {mmss(s['end'])} | {s['duration']:.2f} | "
                  f"{s['sentences'][0]}-{s['sentences'][-1]} ({s['sentence_count']}) | {cue} | {', '.join(s['flags'])} |")
    md += ["", "## Beats and coverage proposals", ""]
    for s in shots_out:
        md.append(f"### {s['order']}. Shot {s['label']} — {s['title']}  ({mmss(s['start'])}–{mmss(s['end'])}, {s['duration']:.2f} s)")
        md.append("")
        if not s["cue_is_exact_script_quote"]:
            md.append(f"- Storyboard cue (not spoken as written): {s['storyboard_cue']}")
        for b in s["beats"]:
            md.append(f"- `{b['range']}` {b['coverage']}" + ("  **[new coverage]**" if b["needs_new_coverage"] else ""))
        if s["low_confidence_sentences"]:
            md.append(f"- Low-confidence timing: {', '.join(s['low_confidence_sentences'])} (interpolated; check by ear)")
        if s["cut_in"] and s["cut_in"]["rule"] in ("no_pause", "sentence_gap"):
            md.append(f"- Cut in at a sentence boundary without a measured pause ({s['cut_in']['pause']:.2f} s); check by ear")
        if s["note"]:
            md.append(f"- Note: {s['note']}")
        md.append("")
    (OUT / "shot_timing.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    # ---- quoted speech map (narrator quotes; no direct dialogue track)
    quotes = []
    for s in sents:
        if '"' in s["text"]:
            spans = re.findall(r'"([^"]*)"', s["text"])
            quotes.append(dict(sentence=s["id"], start=s["start"], end=s["end"], attribution=s["text"].split('"')[0].strip(),
                               quoted=spans, timing_confidence=s["timing_confidence"]))
    (OUT / "dialogue_map.json").write_text(json.dumps(dict(
        note="Single-narrator film: there is no direct-dialogue audio track. The narrator quotes characters; every mouth stays "
             "closed and no speech bubble is drawn. This file lists where quoted speech falls so reaction acting can be planned.",
        direct_dialogue=[], quoted_speech=quotes), ensure_ascii=False, indent=1), encoding="utf-8")

    durs = sorted(s["duration"] for s in shots_out)
    print(f"shot timing: {len(shots_out)} entries, {doc['shot_count']} shots, {total_frames} frames; "
          f"duration min {durs[0]:.2f} median {durs[len(durs) // 2]:.2f} max {durs[-1]:.2f}; "
          f"quoted sentences {len(quotes)}", flush=True)


if __name__ == "__main__":
    main()
