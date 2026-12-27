# Audio: voices, music, effects, mix

Work in this order: voices, tune, effects, silences.

## Voices

How to choose, cast and direct a voice, what each feeling looks like in numbers, and voices without a graphics card: `voice.md`. This part covers the local voice.

The local voice is Higgs TTS 3 (4B). It speaks many languages and copies the sound of a short recording.

- **Narrator:** `2 - Choose narrator.bat` offers voices, or save 10 to 20 seconds of lively talking as `narrator/my-voice.wav` with the exact words in `narrator/my-voice.txt`. Every line copies the mood of this recording, so a flat recording gives a flat video. Only the user's own voice, or one with clear permission.
- **More people:** `"voice": -2.5` in a character is lower, `2.5` higher. Small numbers sound more real. A recording named after a character (`narrator/appu.wav` and `.txt`) sounds best.
- **Feeling:** `"tone": ["emotion:fear", "prosody:expressive_high"]`. Whisper for secrets. Shout only for real shouts, because if everything is loud nothing is.
- **Spelling for the voice:** `"say"` holds what is spoken when it differs from the caption (letters, numbers, laughs).
- **One bad line:** change `"seed"` on that line only.
- **Own recordings:** `stories/<name>/voice/line01.wav`, `line02.wav` and so on always replace the AI voice. This is the way without a graphics card.
- Keep the finished `lineNN.wav` files in the story folder. The video can then be drawn again anywhere without the voice model.

Pauses after a line: 0.1 to 0.3 normal, about 0.5 after a joke, up to 1.3 before the biggest reveal.

## Music follows the feeling

Decide the main feeling first, then the tune (`"tune"` at the top of `story.json`):

| Feeling | Tune |
|---|---|
| sneaking, a silly plan | `tiptoe` |
| chase, chaos | `street` |
| sunny, friends, sweet ending | `ukulele` |
| giant, fight, big reveal | `phonk` |
| dark, a power with a price | none given, the usual `bgm.mp3` |

Nothing fits? Make a new loop in code, as `notes/tools/tunes.py` does: choose speed and key, write bass, chords, melody and drums as notes, and wrap the ends so the loop has no seam. Own music cannot be claimed by somebody else. A trending song is added in the app when posting, never copied into the file; then lower the video's own music with `"bgm"`.

For a sound joke, build the tune from the joke: Santa's "ho" became the beat of the phonk.

`"bgm"` on a line: 0 is silent, 0.45 is quiet under a talk, 1 is normal, more for the drop. `"hush": [0, 1]` stops everything during a line.

## Effects

- **Two sounds for each joke:** a real one and a funny one (slap + ding, gasp + pop).
- **Three layers for each hit:** the hit, something low (`boom`, `rumble`), and a reaction (`gasp`, `crowd`).
- `whoosh` for fast moves, `heart` for fear, `boom` only for real turns.
- `"sound": "wide"` places voices where people stand and gives every place its own background.
- **Recorded sounds** (public domain, for new stories): `thunder`, `splash`, `drip`, `steam`, `cartoonpop`, and the long ones `rain`, `downpour`, `flames`, `screams`, `cheers`. Give the long ones `"len"` in seconds, and `"vol"` below 1 when somebody speaks. Real nature sounds under made-up ones make a place believable.
- **A `riser` ends exactly on the reveal:** `{"at": 0, "sfx": "riser", "ends": 1}` on the line of the reveal. Once or twice in a video, and never into a planned silence.
- The same `pop` twice in a row sounds cheap: change between `pop`, `cartoonpop` and `ding`.
- Only use sounds with a clear licence (CC0, or made by us). "Free download" is not a licence.
- A missing sound: a small script that writes a wav into `stories/<name>/sounds/` (examples: `notes/tools/santa_sounds.py`, `school2_sounds.py`). For downloaded sounds check the licence first.

## Silence

Four to six short stops in a minute, only before a joke, a scare or the drop.

## Measure it

`scripts/check_video.py` prints the loudness of every half second. Check that:

- speech stays clearly above the music, and the drop is the loudest part
- the planned silences are really quiet
- peaks stay under 1.0; a handful of single samples above it cannot be heard, a longer stretch can
