# Audio analysis

## Measured format

- File: `inputs/NARRATION.wav` (46395404 bytes), sha256 `b18392f4e1335ce019c6a7e3437b6a751e0a92b34ef8742820bdc76eb020c0ac`
- Sample rate 24000 Hz, channels 1, PCM16; duration 966.570 s = 16m06.57s
- Frames at 24 fps: 23198 (exact audio length 23197.680 frames)
- Peak -1.31 dBFS, RMS -23.19 dBFS
- Energy VAD: floor -78.06 dB, speech peak -11.96 dB, threshold -47.96 dB
- Speech spans 417, pauses >=0.25 s: 413 (median 0.79 s, longest 1.64 s)

## Timing method

1. The unchanged WAV is cut into silence-safe shards, then into pieces of at most 18 s cut at real pauses.
2. faster-whisper large-v3 (CPU int8) transcribes every piece with word timestamps; the Silero VAD filter is off so no window is dropped as silence.
3. Script characters are matched to ASR characters with difflib (runs shorter than 3 characters are ignored); unmatched script text is spread linearly between its matched neighbours.
4. Each sentence start/end is snapped to the nearest energy-VAD speech onset/offset within 0.40 s.
5. The narration file is never rewritten, regenerated, cut or time-stretched.

## Limits

- ASR word timestamps are proposals and were not certified by listening.
- The narration is in a regional dialect; the ASR spells many words differently, so `matched_ratio` is a character-level measure, not a word accuracy score.
- Pieces with no ASR text: 0 of 90.
- This is not phoneme alignment; the film has no direct-dialogue lip-sync by design (single narrator).
