#!/usr/bin/env python3
"""Build the audio-led shot timing map (production/shot_timing.json + shot_timing.md) and the
quoted-speech map (production/dialogue_map.json) from the sentence times of the narration.

Inputs : production/sentence_times.json, asr_words.json, silence.json, cue_audit.json,
         inputs/storyboard.txt (shot titles only)
Outputs: production/shot_timing.json, production/shot_timing.md, production/dialogue_map.json

The narration is the timing authority: every one of the 305 script sentences is assigned to
exactly one timeline entry, in narration order. The storyboard cues are anchors, not a
partition; the sentences a cue does not quote are placed by matching the shot's picture.
Cuts are placed at the middle of the measured pause between two units; where the narration
runs on without a pause the cut is placed at the sentence (or word) boundary and flagged.
Every boundary is quantised to 24 fps.

Owner decisions applied here (2026-12-03):
  * the spoken script text is the narration text of record; a storyboard cue that differs is
    kept verbatim as a label and flagged;
  * shot 43 (the slap) follows the audio: 41a -> 43 -> 41b -> 42 -> 44;
  * shots 14, 35 and 60 are kept; 14 and 35 are timed on the spoken passages their pictures
    match (S034-S037, S131-S135); 60 is a silent insert inside S245.

Beats are coverage proposals for the key-scene gate, not approved shots. This script never
edits the script, the storyboard or the narration.
"""
import difflib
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
LONG_SHOT = 20.0
LONG_HOLD = 15.0


def B(r, t, new=False, q=""):
    """A beat: range spec, coverage proposal, needs a picture the storyboard does not describe,
    open question for the key-scene gate."""
    return dict(r=r, t=t, new=new, q=q)


# Timeline entries in film order. "sents" is an inclusive sentence range.
PLAN = [
    dict(shot=1, sents="S001-S001", beats=[
        B("title", "the spoken title 'গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ।' (0.00-2.12 s, not a script sentence) plays over the opening",
          q="the storyboard has no title card: title over the cemetery wide as the first picture, or a separate title card?"),
        B("S001-S001", "cemetery establishing wide, exactly eleven attendees, camera fixed (as storyboard)")],
        note="The narration opens with the film title before S001."),
    dict(shot=2, sents="S002-S003", beats=[
        B("S002-S003", "Rashed's POV of the attendees while the count begins (as storyboard)"),
        B("S003@আর-S003", "cut to Rashed's profile close-up at 'আর বাকি চারজন আত্মীয়' (storyboard: POV, then profile close-up; the cut point is a proposal)")]),
    dict(shot=3, sents="S004-S004", beats=[
        B("S004-S004", "two villagers talking beside the cemetery after the janaza; the grave and the others behind (as storyboard)")]),
    dict(shot=4, sents="S005-S008", beats=[
        B("S005-S006", "first speaker in the foreground, two men behind, Jalil beside them: palm turned up, a small laugh (as storyboard)"),
        B("S007-S007", "second speaker: 'পোলা থাকলে বাপের জানাজায় আইত না?'"),
        B("S008-S008", "Jalil's reaction (storyboard: medium group shot, then Jalil's reaction)")]),
    dict(shot=5, sents="S009-S014", beats=[
        B("S009-S010", "over Rashed's shoulder: the grave in the middle ground; he lowers his head (as storyboard)"),
        B("S011-S012", "his right hand slowly closes into a fist and relaxes; no crying (as storyboard)"),
        B("S013-S014@টাকাটা", "he stands still: the long hold on one composition",
          q="about 18 s on one composition: approve a slow push-in toward the grave (camera move, not a cut)?"),
        B("S014@টাকাটা-S014", "close insert of a small round clump of grave soil, then match cut to the tea-cup rim (storyboard transition)")],
        note="Inner narration over one composition; the longest hold of the film."),
    dict(shot=6, sents="S015-S015", beats=[
        B("S015-S015", "tea-cup rim (match cut from the soil clump), then the bazaar establishing wide: stall on the right, Kuddus on the bench, Jalil behind the counter, two customers; slow reframing toward Kuddus (as storyboard)")]),
    dict(shot=7, sents="S016-S018", beats=[
        B("S016-S017", "medium two-shot: Jalil pours from the kettle, Kuddus holds the cup with one hand, sips and puts it down (as storyboard)"),
        B("S018-S018", "Kuddus's small story gesture with his hand (as storyboard)")]),
    dict(shot=8, sents="S019-S019", beats=[
        B("S019-S019", "Kuddus medium close-up, leaning forward, two listeners behind; index-finger emphasis; three-quarter view (as storyboard)")]),
    dict(shot=9, sents="S020-S020", beats=[
        B("S020-S020", "Jalil's medium close-up over Kuddus's shoulder: head tilt, a hand on the counter, a suppressed smile; reaction only, no lip-sync (as storyboard)")]),
    dict(shot=10, sents="S021-S021", beats=[
        B("S021-S021", "Kuddus's upper body: points to his own chest, then extends his hand forward; shoulder leaning (as storyboard)")]),
    dict(shot=11, sents="S022-S022", beats=[
        B("S022-S022", "Jalil leans over the counter and gestures at the shop; Kuddus in the foreground; a short pause before Kuddus reacts (as storyboard)")]),
    dict(shot=12, sents="S023-S025", beats=[
        B("S023-S023", "Kuddus's three-quarter face, Jalil behind: a smile at one corner of his mouth, one eyebrow raised; he puts the cup down (as storyboard)"),
        B("S024-S025", "someone behind laughs lightly; Kuddus laughs too")]),
    dict(shot=13, sents="S026-S033", beats=[
        B("S026-S031", "quiet bazaar picture named in shot 12's transition: Kuddus's claims about the son and the village's disbelief", new=True,
          q="the storyboard names the picture but no action: Kuddus on the bench telling the story to listeners who do not believe him?"),
        B("S032-S033", "cloth shop: the new panjabi on a wooden hanger; Kuddus straightens it, takes it down and holds it to his chest (as storyboard)")],
        note="The cue quotes S032-S033; the shot also carries S026-S031."),
    dict(shot=14, sents="S034-S037", beats=[
        B("S034-S036", "Kuddus alone at one end of the shop bench, the others busy at the other end; he looks at his cup, looks up once, looks back at the tea; static medium-wide with empty space (as storyboard)"),
        B("S037-S037", "the others laugh; no one looks at Kuddus")],
        note="The cue line is not spoken; the picture matches S034-S037 (owner decision)."),
    dict(shot=15, sents="S038-S040", beats=[
        B("S038-S040", "courtyard: bamboo fence, door, tubewell; Rahima tidies clothes with a small cloth bag; Rashed sits beside her with a school notebook; she looks at him once (as storyboard)")]),
    dict(shot=16, sents="S041-S045", beats=[
        B("S041-S043", "inside: mother and son on a small mat with one bowl; medium two-shot (as storyboard)"),
        B("S044-S045", "close insert of the bowl and their hands: she pushes the bowl toward him; he looks at the food, then at her (as storyboard)")]),
    dict(shot=17, sents="S046-S051", beats=[
        B("S046-S047", "profile medium: the dry cough - shoulders rise, she leans forward, hand to her mouth (as storyboard)"),
        B("S048-S048", "hand insert: a small red stain on the cloth (as storyboard)"),
        B("S049-S051", "she refuses the doctor: 'আমারে নিয়া এত চিন্তা করিস না। তুই পড়াশোনা কর।' - reaction only, no lip-sync")]),
    dict(shot=18, sents="S052-S053", beats=[
        B("S052-S053", "top-down insert: the doctor's hand gives the prescription, Rashed's hand takes it; then Rashed's face close-up, eyes down (as storyboard)")]),
    dict(shot=19, sents="S054-S054", beats=[
        B("S054-S054", "hand close-up: a few notes and coins between his hands; he counts them twice and closes his fist; then his eyes (as storyboard)")]),
    dict(shot=20, sents="S055-S061", beats=[
        B("S055-S058", "school office: Rashed writes the accounts, pen on paper; the Head Sir busy in the background (as storyboard)"),
        B("S059-S061", "the iron drawer with the eight thousand taka; 'ড্রয়ারের চাবি কোথায় থাকে, আমি জানতাম'")],
        note="S060 is low-confidence timing (interpolated)."),
    dict(shot=21, sents="S062-S067", beats=[
        B("S062-S062", "night inside: the mother's cough; hurricane lantern (as storyboard)"),
        B("S063-S064", "Rashed gets up and gives her the glass of water; she drinks and lies down (as storyboard)"),
        B("S065-S067", "'ঘুমাস নাই ক্যান?' 'ঘুম আসতেছে না।'; she sits beside him for a while")],
        note="S063 says Rashed sat in the courtyard; the storyboard puts him on the floor by the door inside."),
    dict(shot=22, sents="S068-S070", beats=[
        B("S068-S070", "she holds his hand; he wants to say something and does not; her fingers rest on his hand; hands to profile two-shot; no crying, no heavy music (as storyboard)")]),
    dict(shot=23, sents="S071-S072", beats=[
        B("S071-S072", "night lane: Rashed from behind with a small key, looks back at his house once, walks on (as storyboard)")],
        note="The broken back window named in S072 is established at the head of shot 24 (window in the foreground)."),
    dict(shot=24, sents="S073-S079", beats=[
        B("S073-S075", "through the broken window in the foreground: Rashed inside takes the drawer key and the eight thousand taka", new=True,
          q="the storyboard's composition has the school window in the foreground with Rashed already coming out; the interior action needs approval"),
        B("S076-S079", "Rashed comes out; in the distance, in dim light, Kuddus sits by the road; Rashed's perspective, then Kuddus's profile; Kuddus looks up and says nothing; Rashed walks on quickly (as storyboard)")]),
    dict(shot=25, sents="S080-S090", beats=[
        B("S080-S082", "hospital: Rahima on the bed, Rashed beside her with the papers; the doctor's hands give the medicine (as storyboard)"),
        B("S083-S085", "the doctor's hands; 'রোগটা অনেক দিন ধইরা চলতেছে'; Rashed still believes she will come home"),
        B("S086-S090", "the hospital pharmacy: Kuddus buying his own medicine; he sees the mother's prescription in Rashed's hand; Rashed gives salam and walks away", new=True,
          q="the pharmacy meeting is recalled later in S147-S148 but has no storyboard picture")]),
    dict(shot=26, sents="S091-S105", beats=[
        B("S091-S093", "a few days later: Rashed comes back with the medicine; she is lying still"),
        B("S094-S099", "the glass of water by her face; the nurse straightens the sheet; he calls, no answer; the nurse looks at him; he still does not understand"),
        B("S100-S105", "the cloth bag by the pillow; inside, his washed school shirt; hand detail, shirt, Rashed's still face (as storyboard)")]),
    dict(shot=27, sents="S106-S110", beats=[
        B("S106-S107", "the day after the burial: the Head Sir opens the drawer and searches, then stops (as storyboard)"),
        B("S108-S110", "'রাশেদ, তুই তো হিসাবের কাজ করতি। টাকার খবর জানস?'; his eyes go to the account book; Rashed lowers his head (as storyboard)")]),
    dict(shot=28, sents="S111-S112", beats=[
        B("S111-S112", "the Head Sir in front, Rashed on the other side, the table between them; he asks with papers in his hand; Rashed looks at him, then lowers his eyes; hands at his sides (as storyboard)")]),
    dict(shot=29, sents="S113-S116", beats=[
        B("S113-S116", "two or three teachers and villagers behind: one whispers, another looks at Rashed with suspicion; Rashed in the foreground, seen through the gap between shoulders; he does not react (as storyboard)")]),
    dict(shot=30, sents="S117-S117", beats=[
        B("S117-S117", "the school door in the middle of the frame: Kuddus stands in the doorway, looks inside, his eyes go to Rashed, then to the Head Sir; interior wide to doorway medium (as storyboard)")]),
    dict(shot=31, sents="S118-S120", beats=[
        B("S118-S118", "Kuddus medium close-up, static three-quarter: 'টাকাডা আমি নিছি'; then he closes his lips and looks down (as storyboard)"),
        B("S119-S120", "the Head Sir's astonished 'আপনি?' and Kuddus's 'হ।' over the same frame")]),
    dict(shot=32, sents="S121-S125", beats=[
        B("S121-S123", "two-shot, the Head Sir on the left third, Kuddus opposite: 'ক্যান নিছেন?' 'টাকার দরকার আছিল।' 'গরিব পোলাপানের পরীক্ষার টাকা চুরি করলেন?' (as storyboard)"),
        B("S124-S125", "Kuddus lowers his head; 'পুলিশে খবর দিতে হইব'")],
        note="S123 is low-confidence timing (interpolated)."),
    dict(shot=33, sents="S126-S127", beats=[
        B("S126-S127", "close-up of Kuddus's hand rising slightly; no pleading, no crying; then the hand lowers; cut to his face (as storyboard)")]),
    dict(shot=34, sents="S128-S130", beats=[
        B("S128-S129", "the land: Kuddus at the boundary; his signature on the paper, the deed in the buyer's hand (as storyboard)"),
        B("S130-S130", "the school office: the money returned, his hand does not hesitate; 'জমিটাই ছিল তাঁর শেষ সম্বল' (as storyboard)")]),
    dict(shot=35, sents="S131-S135", beats=[
        B("S131-S132", "tea shop wide: two customers talking; one puts his cup down and gestures; the insult (as storyboard)"),
        B("S133-S135", "Kuddus, sitting a little apart: he looks, then looks at his cup; says nothing; puts the cup down; isolated profile (as storyboard)")],
        note="The cue line is not spoken; the picture matches S131-S135 (owner decision)."),
    dict(shot=36, sents="S136-S143", beats=[
        B("S136-S138", "Rashed enters; the narration names a wooden bed in the room and an old almirah by the wall", new=True,
          q="the storyboard's environment list for this shot has neither a bed nor an almirah: an interior glimpse, or the lines over the yard?"),
        B("S139-S143", "the yard: Kuddus looks up; Rashed gives salam; 'বস'; 'তোর মা কেমন আছে?'; Rashed lowers his head; Kuddus asks nothing more (as storyboard)")]),
    dict(shot=37, sents="S144-S150", beats=[
        B("S144-S145", "the question; Rashed stiffens and shifts his weight from one foot to the other (as storyboard)"),
        B("S146-S150", "Kuddus's account: the alley, the hospital, the prescription; Rashed silent; 'কত টাকা নিছস?' - same two-shot, no flashback")],
        note="The cue quotes S144; the shot also carries S145-S150."),
    dict(shot=38, sents="S151-S153", beats=[
        B("S151-S151", "Rashed's half-body close-up, Kuddus's shoulder behind: he raises his face to answer 'আট হাজার', then lowers his eyes (as storyboard)"),
        B("S152-S153", "'কী করলি টাকাডা?' 'মায়ের চিকিৎসা করাইছি।'")]),
    dict(shot=39, sents="S154-S158", beats=[
        B("S154-S155", "Kuddus says nothing more; then looks toward the yard: 'আমারও একটা পোলা আছিল'"),
        B("S156-S158", "flashback from Kuddus's eyes: the old yard; Kuddus beside the small tin box; Babu a few steps away with a notebook; 'নাম বাবু। তখন ক্লাস সেভেনে পড়ে' (as storyboard)")]),
    dict(shot=40, sents="S159-S161", beats=[
        B("S159-S160", "top-down insert of the tin box: Kuddus searches with his hand; Babu behind (as storyboard)"),
        B("S161-S161", "medium of the two: Kuddus first thinks he misplaced the money")]),
    dict(shot=41, part="a", sents="S162-S163", beats=[
        B("S162-S163", "Babu denies it: a hand to his chest, the other slightly forward; profile close-up (as storyboard)")]),
    dict(shot=43, sents="S164-S164", beats=[
        B("S164-S164", "side view, both bodies fully visible: the hand rises, clear contact on Babu's cheek; the second blow from a new angle; Babu's head turns slightly, he keeps his weight on his feet; the hand returns to rest; one low-impact contact sound (as storyboard)")],
        note="Moved before the confession to follow the narration; the cue's first-person wording is not spoken."),
    dict(shot=41, part="b", sents="S165-S165", beats=[
        B("S165-S165", "Babu cries and tells the truth: 'মায়ের ওষুধ কিনতে টাকা নিছে'; eyes glistening, no caricature (as storyboard)")]),
    dict(shot=42, sents="S166-S169", beats=[
        B("S166-S167", "Kuddus does not believe him: brow tightens, eyes narrow, fingers clench; Babu slowly lowers his hand (as storyboard)"),
        B("S168-S169", "'আমি ওরে সবার সামনে চোর কইছিলাম' over Kuddus's face (owner decision)")],
        note="The cue is first person; the narration is third person."),
    dict(shot=44, sents="S170-S172", beats=[
        B("S170-S170", "the doorway from inside: Babu pauses, Kuddus's hand rises slightly and does not stop him, Babu leaves (as storyboard)"),
        B("S171-S172", "Kuddus alone; the night passes; Babu does not return")]),
    dict(shot=45, sents="S173-S175", beats=[
        B("S173-S174", "the search: the bazaar shopkeeper; the relative's door, someone inside shakes his head (as storyboard)"),
        B("S175-S175", "the bus stand: a small adolescent silhouette far away in the crowd; Kuddus starts forward and stops (as storyboard)")]),
    dict(shot=46, sents="S176-S178", beats=[
        B("S176-S177", "the bed, the pillow, the medicine bottle; the camera moves toward the open door; a hand comes to rest on the sheet (as storyboard)"),
        B("S178-S178", "Kuddus stands near the door; 'বাবু ফিরছে নাকি'")]),
    dict(shot=47, sents="S179-S185", beats=[
        B("S179-S180", "her illness worsens; she lies in bed"),
        B("S181-S183", "her last question: 'পোলাডা কি আইল?'; her hand on his; a pause; 'আইতেছে। খবর দিছে' (as storyboard)"),
        B("S184-S185", "that too was a lie; Kuddus lowers his head; after her death he lives alone")]),
    dict(shot=48, sents="S186-S190", beats=[
        B("S186-S187", "present: Rashed asks, Kuddus shakes his head", new=True,
          q="present-time dialogue with no storyboard picture: carry it on the verandah two-shot of shot 49?"),
        B("S188-S190", "the bus stand: Kuddus in the foreground, a young man's back-view silhouette far away; his hand rises and falls; the figure is lost among the passengers (as storyboard)")]),
    dict(shot=49, sents="S191-S198", beats=[
        B("S191-S194", "verandah two-shot: 'ক্যান ডাকেন নাই?'; he looks at Rashed; 'যদি চিনে ফেলে আবার মুখ ফিরাইয়া নেয়?'; silence (as storyboard)"),
        B("S195-S198", "Kuddus's face close-up: 'তোরে আমি নির্দোষ কইতেছি না রাশেদ'; 'তোরে যদি সবাই চোর কইয়া দূরে সরাইয়া দেয়...'")]),
    dict(shot=50, sents="S199-S205", beats=[
        B("S199-S201", "Rashed lowers his head; Kuddus's face in the foreground, the old wooden box behind: 'আমার পোলারে আমি দ্বিতীয়বার সুযোগ দিতে পারি নাই' (as storyboard)"),
        B("S202-S205", "Rashed sits in the yard a long time; Kuddus never asked for forgiveness; 'পড়াশোনা ছাড়িস না'; 'স্কুলের গরিব পোলাপানের পাশে দাঁড়াস'")]),
    dict(shot=51, sents="S206-S208", beats=[
        B("S206-S206", "the village lane: Rashed walks with a small bag on his shoulder (as storyboard)"),
        B("S207-S207", "the workshop corner: one hand on the part, the other on the tool (as storyboard)"),
        B("S208-S208", "night: a small lamp, a book open (as storyboard)")]),
    dict(shot=52, sents="S209-S209", beats=[
        B("S209-S209", "a school office corner: Rashed with the appointment paper, a slight natural smile; transition from the white of the paper to the village yard's door (as storyboard)")]),
    dict(shot=53, sents="S210-S219", beats=[
        B("S210-S211", "back in the village; meeting Kuddus"),
        B("S212-S215", "Rashed offers folded money; Kuddus brings his hand close, then withdraws it; Rashed takes it back and lowers his hand (as storyboard)"),
        B("S216-S219", "'জমি গেছে। আবার জমি হইব। তোর জীবনটা আগে ঠিক কর'; he never raises the subject again")]),
    dict(shot=54, sents="S220-S222", beats=[
        B("S220-S221", "the tea stall wide with more empty space: Kuddus sits small, the empty bench beside him; Jalil looks at him once and returns to work (as storyboard)"),
        B("S222-S222", "he still goes to the bazaar once before Eid")]),
    dict(shot=55, sents="S223-S227", beats=[
        B("S223-S224", "the tailor's shop: the blue shirt in Kuddus's hand, the missing button; shirt close-up (as storyboard)"),
        B("S225-S227", "'চাচা, এইটা সেলাই করাইবেন?' 'হ।' 'নতুন একটা কিনলেই তো পারেন'; the tailor takes the cloth; Kuddus's face")]),
    dict(shot=56, sents="S228-S229", beats=[
        B("S228-S229", "Kuddus holds the shirt to his chest, the sewing machine behind; he looks down at it, then smiles very slightly; no flashback dissolve (as storyboard)")]),
    dict(shot=57, sents="S230-S236", beats=[
        B("S230-S232", "he is ill; Rashed finds him lying on the bed; the folded blue shirt at one side of the room (as storyboard)"),
        B("S233-S236", "'চাচা, ডাক্তার দেখাইছেন?' 'দেখাইছি।' 'ওষুধ খাইতেছেন?' 'হ।' - Rashed leans forward; Kuddus nods slightly (as storyboard)")],
        note="S231-S232 are low-confidence timing (interpolated)."),
    dict(shot=58, sents="S237-S243", beats=[
        B("S237-S240", "'তোর স্কুলে গরিব পোলাপান আছে?' 'আছে।' 'পরীক্ষার ফরম ফিলাপ করতে পারে না, এমন কেউ?' 'আছে চাচা।' (as storyboard)"),
        B("S241-S243", "silence; 'একদিন তোর স্কুলে যামু'; 'শরীর ভালো হইলে যাইয়েন'; Kuddus looks toward the door; small reframing along his eyeline (as storyboard)")]),
    dict(shot=59, sents="S244-S245", beats=[
        B("S244-S244", "the neighbour at the open door: he pushes it a little with his hand, then looks toward the next house (as storyboard)",
          q="S244 'তিনি আর কোনো কথা কইলেন না' is bridged over this shot so it is not under 2 s; the alternative is to keep S244 in shot 58 (Kuddus in bed) and let shot 59 run about 1.5 s"),
        B("S245a-S245a", "'এর কয়েক দিন পরই' - the same yard, the neighbour at the door")],
        note="The cue quotes S245 only; the entry ends at the word boundary before 'কুদ্দুস চাচা মারা গেলেন'."),
    dict(shot=60, sents="S245-S245", cut=("word", "S245", "কুদ্দুস"), beats=[
        B("S245b-S245b", "the empty room: a wooden chair by the bed, a glass of water on the table, cloth on the alna, the blue shirt rolled up; no character animation (as storyboard) - silent insert under 'কুদ্দুস চাচা মারা গেলেন' and the pause")],
        note="Silent insert inside S245; the cue line is not spoken."),
    dict(shot=61, sents="S246-S247", beats=[
        B("S246-S246", "cemetery master from chapter 1: the same angle and geography, eleven attendees in the same positions, more empty area (as storyboard)"),
        B("S247-S247", "they start to leave")]),
    dict(shot=62, sents="S248-S249", beats=[
        B("S248-S248", "Jalil's tea stall again: three men talking, one with a cup in his hand (as storyboard)"),
        B("S249-S249", "the question; the other shakes his head; Jalil's smile is not fully there (as storyboard)")]),
    dict(shot=63, sents="S250-S261", beats=[
        B("S250-S252", "Rashed stands up from the bench, one hand on it for support: 'কুদ্দুস চাচার কোনো পোলা দুবাই থাকে না'; everyone looks at him (as storyboard)"),
        B("S253-S259", "closer composition: the account of Babu - the two hundred taka, the thief, the boy who left and never returned"),
        B("S260-S261", "Jalil's question 'তুই এসব জানলি কেমনে?'; Rashed stays silent")]),
    dict(shot=64, sents="S262-S270", beats=[
        B("S262-S263", "Rashed close-up: 'আট হাজার টাকা আমিও চুরি করছিলাম'; no one speaks (as storyboard)"),
        B("S264-S268", "the fund, the treatment, Kuddus knew and took the blame, sold his last land"),
        B("S269-S270", "cup contact insert: Jalil puts the cup down (as storyboard)")]),
    dict(shot=65, sents="S271-S275", beats=[
        B("S271-S272", "no one abuses him; no one says anything: Jalil looks down; a customer turns his face away (as storyboard)"),
        B("S273-S273", "the Head Sir on the bench in front of the shop, head bowed (as storyboard)"),
        B("S274-S275", "did they believe him? the thing held in his chest for fifteen years came out")],
        note="S275 is low-confidence timing (interpolated)."),
    dict(shot=66, sents="S276-S282", beats=[
        B("S276-S277", "the house: the door is open (as storyboard)"),
        B("S278-S281", "the yard: Halima Khala; 'চাচার জিনিসপত্র গুছাইছেন?' 'আর কী আছে বাবা? কয়েকটা কাপড়চোপড়'", new=True,
          q="the storyboard goes from the exterior wide straight into the room; the yard conversation has no picture"),
        B("S282-S282", "inside: Rashed crouches at the wooden box and opens the lid with both hands (as storyboard)")],
        note="The cue joins S276 and S282; S277-S281 are spoken between them."),
    dict(shot=67, sents="S283-S288", beats=[
        B("S283-S284", "the notebook: a few handwritten accounts (as storyboard)"),
        B("S285-S287", "the finger moves from entry to entry: Babu's school fee, exam fee, shirt money (as storyboard)"),
        B("S288-S288", "the last page: no more accounts")]),
    dict(shot=68, sents="S289-S291", beats=[
        B("S289-S290", "insert close-up: the blue shirt under the notebook; the missing button (as storyboard)"),
        B("S291-S291", "Rashed takes the shirt in his hand; his profile (as storyboard)")]),
    dict(shot=69, sents="S292-S298", beats=[
        B("S292-S294", "Halima Khala at the door: 'ওইটা নামাইও না বাবা'; he folds the shirt back (as storyboard)"),
        B("S295-S298", "'খালা, চাচা কি কোনোদিন বাবুর ঠিকানা পাইছিল?'; she shakes her head; 'না বাবা। শুধু কইত, একদিন আইব'")]),
    dict(shot=70, sents="S299-S305", beats=[
        B("S299-S301", "Rashed at the door; the rusty hook beside it (named in the narration, present in the storyboard's final wide)"),
        B("S302-S305", "he starts to close the door, stops, lets go; looks inside once; crosses the yard and leaves; the static wide holds on the open door to the end (as storyboard)")],
        note="The narration ends 0.21 s before the audio does; the film ends with the audio."),
]


# The only sentence a cue quotes that does not sit inside its own shot: shot 41's cue quotes
# S163-S165, but the owner decided to follow the audio, so the slap (S164) is shot 43.
CUE_SENTENCE_ELSEWHERE = {(41, "S164"): 43}


def parse_range(s):
    a, b = s.split("-")
    return int(a[1:]), int(b[1:])


def parse_spec(s):
    """'S034' | 'S014@টাকাটা' | 'S245a' | 'S245b' | 'title' -> (sentence id or None, suffix, word)."""
    if s == "title":
        return None, "", ""
    m = re.fullmatch(r"S(\d{3})([ab]?)(?:@(.+))?", s)
    assert m, f"bad range part: {s}"
    return f"S{m.group(1)}", m.group(2), m.group(3) or ""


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


def find_word(sentence, prefix, words):
    """The ASR word in this sentence that best matches the given script word."""
    want = "".join(aa.norm(prefix))
    best, score = None, 0.0
    for w in words:
        if not (sentence["start"] - 0.15 <= w["start"] <= sentence["end"] + 0.05):
            continue
        have = "".join(aa.norm(w["text"]))
        r = difflib.SequenceMatcher(None, want, have, autojunk=False).ratio()
        if r > score:
            best, score = w, r
    assert best is not None and score >= 0.6, f"word {prefix!r} not found in {sentence['id']} (best {score:.2f})"
    return best


def main():
    st = json.loads((OUT / "sentence_times.json").read_text(encoding="utf-8"))
    sents = st["sentences"]
    by_id = {s["id"]: s for s in sents}
    silences = json.loads((OUT / "silence.json").read_text(encoding="utf-8"))["silence"]
    speech = json.loads((OUT / "silence.json").read_text(encoding="utf-8"))["speech"]
    words = json.loads((OUT / "asr_words.json").read_text(encoding="utf-8"))["words"]
    audit = {r["shot"]: r for r in json.loads((OUT / "cue_audit.json").read_text(encoding="utf-8"))["rows"]}
    titles = parse_shots(STORYBOARD.read_text(encoding="utf-8"))
    total_frames = int(round(st["duration"] * FPS))
    first = by_id["S001"]
    title_end = max([w["end"] for w in words if w["end"] <= first["start"] + 0.01] or [0.0])

    def edge(spec, which):
        sid, _, _ = parse_spec(spec)
        if sid is None:
            return 0.0 if which == "start" else title_end
        return by_id[sid][which]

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
                w = find_word(by_id[mode[1]], mode[2], words)
                pause = next(((s0, s1) for s0, s1 in silences if s1 - s0 >= 0.2 and abs(s1 - w["start"]) <= 0.03), None)
                t = (pause[0] + pause[1]) / 2 if pause else w["start"]
                rule = f"word_boundary:{mode[2]}"
                pause_len = (pause[1] - pause[0]) if pause else 0.0
            else:
                t, pause_len, rule = find_cut(prev["speech_end"], start, silences)
            cut_in = dict(time=round(t, 3), rule=rule, pause=round(pause_len, 3))
            prev["end"] = round(t, 3)
            start = t          # the entry begins at its cut, not at the first word
        entries.append(dict(order=i + 1, shot=e["shot"], part=e.get("part", ""), label=f"{e['shot']:02d}{e.get('part', '')}",
                            title=titles[e["shot"]], sentence_ids=ids, speech_start=by_id[ids[0]]["start"], speech_end=end,
                            start=start, end=None, cut_in=cut_in, beats=e["beats"], note=e.get("note", "")))
    entries[0]["start"] = 0.0          # the film opens on frame 0; the first sentence starts later
    entries[-1]["end"] = round(total_frames / FPS, 3)
    for en in entries:
        en["start_frame"] = int(round(en["start"] * FPS))
    for i, en in enumerate(entries):
        en["end_frame"] = entries[i + 1]["start_frame"] if i + 1 < len(entries) else total_frames
        assert en["end_frame"] > en["start_frame"], (en["label"], en["start_frame"], en["end_frame"])
    assert entries[0]["start_frame"] == 0 and entries[-1]["end_frame"] == total_frames

    # ---- beats: frame-accurate boundaries with the same cut rule
    def in_speech(t):
        return any(a + 1e-6 < t < b - 1e-6 for a, b in speech)

    for en in entries:
        bs = en["beats"]
        starts, rules = [], []
        for j, bt in enumerate(bs):
            first = bt["r"].split("-")[0]
            sid, suffix, word = parse_spec(first)
            if j == 0:
                t, rule, pause = en["start"], "shot_start", 0.0
            elif word:
                w = find_word(by_id[sid], word, words)
                p = next(((s0, s1) for s0, s1 in silences if s1 - s0 >= 0.2 and abs(s1 - w["start"]) <= 0.03), None)
                t = (p[0] + p[1]) / 2 if p else w["start"]
                rule, pause = f"word_boundary:{word}", ((p[1] - p[0]) if p else 0.0)
            elif suffix == "b":
                t, rule, pause = en["start"], "shot_start", 0.0
            else:
                prev_last = bs[j - 1]["r"].split("-")[-1]
                t, pause, rule = find_cut(edge(prev_last, "end"), edge(first, "start"), silences)
            starts.append(t)
            rules.append((rule, pause))
        for j, bt in enumerate(bs):
            sf = int(round(starts[j] * FPS))
            ef = int(round(starts[j + 1] * FPS)) if j + 1 < len(bs) else en["end_frame"]
            assert ef > sf, (en["label"], bt["r"], sf, ef)
            rule, pause = rules[j]
            bt.update(start_frame=sf, end_frame=ef, frames=ef - sf, start=round(sf / FPS, 3), end=round(ef / FPS, 3),
                      duration=round((ef - sf) / FPS, 3), cut_in=dict(time=round(starts[j], 3), rule=rule, pause=round(pause, 3)),
                      cut_inside_speech=in_speech(sf / FPS))

    shots_out = []
    for en in entries:
        ids = en["sentence_ids"]
        dur = en["end_frame"] - en["start_frame"]
        chars = sum(by_id[i]["chars"] for i in ids)
        sp = sum(by_id[i]["end"] - by_id[i]["start"] for i in ids)
        low = [i for i in ids if by_id[i]["timing_confidence"] == "low"]
        au = audit[en["shot"]]
        flags = []
        if not au["cue_exact"]:
            flags.append(f"cue:{au['kind']}")
        if dur / FPS > LONG_SHOT:
            flags.append("long")
        if any(b["frames"] / FPS > LONG_HOLD for b in en["beats"]):
            flags.append("long_hold")
        if any(b["new"] for b in en["beats"]):
            flags.append("new_coverage")
        if any(b["q"] for b in en["beats"]):
            flags.append("open_question")
        if en["cut_in"] and en["cut_in"]["rule"] in ("no_pause", "sentence_gap"):
            flags.append("cut_without_measured_pause")
        if low:
            flags.append("low_confidence_sentence")
        shots_out.append(dict(
            order=en["order"], shot=en["shot"], part=en["part"], label=en["label"], title=en["title"],
            start_frame=en["start_frame"], end_frame=en["end_frame"], frames=dur,
            start=round(en["start_frame"] / FPS, 3), end=round(en["end_frame"] / FPS, 3),
            duration=round(dur / FPS, 3), cut_in=en["cut_in"], cut_inside_speech=in_speech(en["start_frame"] / FPS),
            storyboard_cue=au["cue"], cue_is_exact_script_quote=au["cue_exact"], cue_kind=au["kind"],
            cue_sentences=au["spoken_sentences"],
            sentences=ids, sentence_count=len(ids),
            speech_start=round(en["speech_start"], 3), speech_end=round(en["speech_end"], 3),
            speech_seconds=round(sp, 2), chars=chars, chars_per_second=round(chars / sp, 1) if sp > 0 else None,
            low_confidence_sentences=low,
            beats=[dict(range=b["r"], start_frame=b["start_frame"], end_frame=b["end_frame"], frames=b["frames"],
                        start=b["start"], end=b["end"], duration=b["duration"], cut_in=b["cut_in"],
                        cut_inside_speech=b["cut_inside_speech"], coverage=b["t"],
                        needs_new_coverage=b["new"], open_question=b["q"]) for b in en["beats"]],
            flags=flags, note=en["note"]))

    # ---- every sentence a cue quotes must sit inside its shot
    by_shot = {}
    for s in shots_out:
        by_shot.setdefault(s["shot"], set()).update(s["sentences"])
    for shot, ids in by_shot.items():
        missing = [x for x in audit[shot]["spoken_sentences"]
                   if x not in ids and CUE_SENTENCE_ELSEWHERE.get((shot, x)) not in by_shot]
        assert not missing, f"shot {shot}: cue sentences outside the shot: {missing}"

    beats = [b for s in shots_out for b in s["beats"]]
    doc = dict(
        fps=FPS, total_frames=total_frames, duration=round(total_frames / FPS, 3), audio_duration=st["duration"],
        audio_sha256=st["audio_sha256"],
        authority="The narration WAV is the timing authority. Sentence times are ASR-derived proposals, not a listening review.",
        decisions=[
            "Spoken script text is the narration text of record; storyboard cues that differ are kept verbatim and flagged.",
            "Shot 43 follows the audio: 41a -> 43 -> 41b -> 42 -> 44.",
            "Shots 14, 35 and 60 are kept; 14 and 35 are timed on the spoken passages their pictures match (S034-S037, S131-S135); "
            "60 is a silent insert inside S245.",
        ],
        cut_rule="Cut at the middle of the measured silence between two units; if the narration runs on without a pause, cut at the "
                 "sentence (or word) boundary and flag it. Every boundary is quantised to 24 fps.",
        title_speech=dict(start=0.0, end=round(title_end, 3), text="গ্রামের সবচেয়ে মিথ্যাবাদী মানুষ।",
                          note="Spoken before S001; not a script sentence."),
        shot_count=len(by_shot), timeline_entries=len(shots_out), beat_count=len(beats),
        new_coverage_beats=sum(1 for b in beats if b["needs_new_coverage"]),
        open_questions=sum(1 for b in beats if b["open_question"]),
        shots=shots_out)
    (OUT / "shot_timing.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- readable outline
    def mmss(t):
        return f"{int(t // 60)}:{t % 60:05.2f}"

    md = ["# Shot timing map (audio-led outline)", "",
          f"- Narration {st['duration']:.3f} s = {total_frames} frames at {FPS} fps; {len(sents)} sentences; "
          f"{doc['shot_count']} storyboard shots in {len(shots_out)} timeline entries and {len(beats)} beats.",
          "- The narration is the timing authority. Times are ASR-derived proposals, not a listening review.",
          "- Cut rule: " + doc["cut_rule"],
          f"- Beats needing a picture the storyboard does not describe: {doc['new_coverage_beats']}; "
          f"open questions for the key-scene gate: {doc['open_questions']}.",
          "- Beats are coverage proposals, not approved shots.", "",
          "## Timeline", "",
          "| # | shot | start | end | dur | sentences | cue | flags |", "|---|---|---|---|---|---|---|---|"]
    for s in shots_out:
        cue = "exact" if s["cue_is_exact_script_quote"] else s["cue_kind"]
        md.append(f"| {s['order']} | {s['label']} {s['title']} | {mmss(s['start'])} | {mmss(s['end'])} | {s['duration']:.2f} | "
                  f"{s['sentences'][0]}-{s['sentences'][-1]} ({s['sentence_count']}) | {cue} | {', '.join(s['flags'])} |")
    md += ["", "## Beats and coverage proposals", ""]
    for s in shots_out:
        md.append(f"### {s['order']}. Shot {s['label']} — {s['title']}  ({mmss(s['start'])}–{mmss(s['end'])}, {s['duration']:.2f} s, "
                  f"frames {s['start_frame']}–{s['end_frame']})")
        md.append("")
        if not s["cue_is_exact_script_quote"]:
            md.append(f"- Storyboard cue (not spoken as written): {s['storyboard_cue']}")
        md.append("")
        md.append("| beat | range | start | end | dur | coverage |")
        md.append("|---|---|---|---|---|---|")
        for j, b in enumerate(s["beats"], 1):
            cov = b["coverage"] + (" **[new coverage]**" if b["needs_new_coverage"] else "")
            if b["cut_in"]["rule"] in ("no_pause", "sentence_gap"):
                cov += "  *(cut at a sentence boundary without a measured pause)*"
            if b["cut_in"]["rule"].startswith("word_boundary") and b["cut_inside_speech"]:
                cov += "  *(cut at a word boundary inside continuous speech)*"
            md.append(f"| {j} | `{b['range']}` | {mmss(b['start'])} | {mmss(b['end'])} | {b['duration']:.2f} | {cov} |")
        md.append("")
        for b in s["beats"]:
            if b["open_question"]:
                md.append(f"- Gate question (`{b['range']}`): {b['open_question']}")
        if s["low_confidence_sentences"]:
            md.append(f"- Low-confidence timing: {', '.join(s['low_confidence_sentences'])} (interpolated; check by ear)")
        if s["cut_in"] and s["cut_in"]["rule"] in ("no_pause", "sentence_gap"):
            md.append(f"- Shot cut at a sentence boundary without a measured pause ({s['cut_in']['pause']:.2f} s); check by ear")
        if s["note"]:
            md.append(f"- Note: {s['note']}")
        md.append("")
    md += ["## Key-scene gate items", "", "### Pictures the storyboard does not describe", ""]
    for s in shots_out:
        for b in s["beats"]:
            if b["needs_new_coverage"]:
                md.append(f"- Shot {s['label']} `{b['range']}` ({mmss(b['start'])}–{mmss(b['end'])}, {b['duration']:.2f} s): {b['coverage']}")
    md += ["", "### Open questions", ""]
    for s in shots_out:
        for b in s["beats"]:
            if b["open_question"]:
                md.append(f"- Shot {s['label']} `{b['range']}`: {b['open_question']}")
    md += ["", "### Long holds", ""]
    for s in shots_out:
        for b in s["beats"]:
            if b["duration"] > LONG_HOLD:
                md.append(f"- Shot {s['label']} `{b['range']}`: {b['duration']:.2f} s on one beat")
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
    bdurs = sorted(b["duration"] for b in beats)
    print(f"shot timing: {len(shots_out)} entries, {doc['shot_count']} shots, {len(beats)} beats, {total_frames} frames; "
          f"shot duration min {durs[0]:.2f} median {durs[len(durs) // 2]:.2f} max {durs[-1]:.2f}; "
          f"beat duration min {bdurs[0]:.2f} median {bdurs[len(bdurs) // 2]:.2f} max {bdurs[-1]:.2f}; "
          f"new coverage {doc['new_coverage_beats']}, questions {doc['open_questions']}, quoted sentences {len(quotes)}", flush=True)


if __name__ == "__main__":
    main()
