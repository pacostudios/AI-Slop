# Voice map: understand, choose and direct the narration

Contents: 1 Which voice where, 2 How a voice carries feeling, 3 Feeling map, 4 Casting, 5 Speakers, 6 Making voices without a graphics card, 7 Studying a voice, 8 Mistakes

## 1. Which voice where

| Engine | Works | Sounds | Use it for |
|---|---|---|---|
| **User's own recordings** | anywhere, also a phone | best, real acting | a hero, a punchline, any line that must land |
| **Higgs TTS 3** (local setup) | NVIDIA card, 12 GB | lively, follows feeling tags, copies a permitted recording | the channel's usual narrator |
| **Light voices** (Piper) | any computer, no graphics card | clear and steady, little acting | the Claude app, drafts and timing, robots, side characters |

Say which one is used. Light voices are not the channel's narrator, so do not mix them into a series without asking: viewers notice when a hero's voice changes. Mixing by role works well: own recording for the hero, light voices for the others.

## 2. How a voice carries feeling

Listeners read five things, before they understand a word:

1. **Height** (pitch): higher is excited, scared or young; lower is powerful, old or tired.
2. **Movement** (range): much up and down is alive; flat is sad, dead, or a machine.
3. **Speed:** fast is panic or joy; slow is threat or grief.
4. **Silence:** the pause before a word makes that word important.
5. **Strength:** a shout is higher and tenser, not only louder. A whisper has no tone at all.

So direct a line with height, movement, speed and silence. Volume alone changes nothing.

## 3. Feeling map

Measured on the 44 recorded lines of the finished Blox Machan stories (school 1 and 2, Santa). Pitch in Hz; range is how far it moves, in semitones; speed is written Malayalam letters for each second.

| Feeling | Example | Pitch | Range | Speed | Write it like this |
|---|---|---|---|---|---|
| Everyday, cheeky | Unni, contentment | 210 to 260 | 11 to 14 | 5 to 6 | short, a comma, a small question |
| Question, confusion | Unni, Appu, Ammu | 210 to 320 | 12 to 15 | 4 to 7 | ends in "?", name first, then a pause |
| Laughing at somebody | Unni, amusement | 270 | 12 to 14 | 6 to 7 | very short |
| Fear | Appu, Unni | 180 to 240 | 13 to 16 | 5 to 6 | "അയ്യോ!" first |
| Shouted alarm | the boy, "Run!" | 320 to 330 | 2 to 11 | 6 to 7 | one word |
| Anger, high voice | Ammu, the mother | 335 to 345 | 10 to 13 | 5 to 9 | fast, no commas |
| Anger of a giant | headmaster | 185 to 250 | 12 to 16 | 3 to 5 | slow, a pause after the first word |
| Threat | the school | 150 to 185 | 10 to 12 | 2.5 to 4 | the name, "...", then the sentence |
| Sadness | the boy | 255 to 275 | **6 to 7** | 5 to 7 | flat and simple, no "!" |
| Defeat | Santa's last ho | 147 | 12 | 1.5 | drawn out with "..." |
| Joy, triumph | "The bell rang!", "Hondaaa!" | 300 to 310 | 3 to 11 | 2 to 5 | two words, or one long vowel |

Read it as distances, not as fixed numbers: a deep voice stays deep in every feeling. The two strongest contrasts are sadness (movement halves) and threat (speed halves).

## 4. Casting

- People who talk in the same scene should be at least 4 semitones apart (about a quarter higher), or clearly different in speed.
- Hero in the middle, funny friend lower and slower, clever one higher and faster, villain lowest and slowest.
- The small one with the high voice should say the frightening thing, the giant should be the one who is scared. The surprise is the joke.
- Write the choice down once and keep it for the whole series.

## 5. Light Malayalam speakers

Voice pack `ml_IN-google-medium`: 38 people. Pitch was measured on the official samples; age and character must be judged by ear, so let the user choose.

| Height | Speaker numbers (Hz) |
|---|---|
| Women, high | 0 (239), 9, 12, 14, 15 (229) |
| Women, middle | 6, 10, 11, 20 (219), 8 (216), 18 (213), 16 (211) |
| Women, low | 4 (205), 13 (203), 1, 2 (200), 3 (198), 7 (182), 5 (180), 19 (178), 17 (158) |
| Men, high | 30 (167), 33 (162), 26 (158), 35 (151), 34 (150) |
| Men, middle | 23 (138), 25 (137), 29 (136), 36 (132), 31 (129), 32 (128), 27 (126), 21 (124) |
| Men, low | 22 (119), 24 (117), 37 (113), 28 (111) |

Most lively samples: 4, 12, 13, 16 (women), 30, 33, 36 (men). Flattest, good for machines and sad people: 9, 28, 37.

Single voices: `ml_IN-arjun-medium` (man, 126 Hz) and `ml_IN-meera-medium` (woman, 250 Hz). Their recordings come from the Indic TTS corpus, and its terms for videos that earn money were not confirmed. The 38-speaker pack is CC BY-SA 4.0, so prefer it and credit it.

**Credit when light voices are used:** `Voices: Piper, ml_IN-google (OpenSLR 63, Google, CC BY-SA 4.0)`. The Boson AI line is only for Higgs voices.

There are no child voices. A child is a woman's voice raised by 2 to 4 semitones and slightly faster.

## 6. Making voices without a graphics card

Needs: `pip install piper-tts` (about 35 MB, plus onnxruntime) and one voice pack (77 MB: `ml_IN-google-medium.onnx` and `ml_IN-google-medium.onnx.json` from https://huggingface.co/rhasspy/piper-voices, folder `ml/ml_IN/google/medium`). Name the sizes and ask before downloading.

**In a Claude Code cloud session:** `scripts/cloud_setup.sh --voices` does all of this and checks the file; the model is then `models/light/ml_IN-google-medium.onnx`. The Python packages come from PyPI, which a Claude Code cloud environment allows by default. `huggingface.co` was not found in its default list (checked 27 December 2026), so the user either adds `huggingface.co`, `*.huggingface.co` and `*.hf.co` to the environment's allowed domains, or attaches the two voice files. Normal chat may have other limits: try, and report what happened instead of promising.

```
python scripts/light_voice.py <story folder> --plan                    casts the people and shows every line's settings
python scripts/light_voice.py <story folder> --model <voice>.onnx      speaks all lines into voice/lineNN.wav
python scripts/light_voice.py <story folder> --model <voice>.onnx --only 3,7 --redo
```

`--plan` writes `voices.json` into the story folder. Change speaker, pitch and speed there, then run again. Recordings that this tool did not make are never replaced. It turns the `tone` tags of `story.json` into pitch, speed and movement following the map above. It cannot really whisper, cry or laugh: use a recording for that, or a sound effect plus a silent face.

Then make the video as usual; the maker takes the files in `voice/` and needs no voice model.

**Make a flat voice livelier:** shorter sentences; "?" and "!" where they belong; one line becomes two with a pause between; and let the faces, effects and music do the acting.

## 7. Studying a voice

`python scripts/voice_map.py <audio file>` prints pitch, movement, pauses and every phrase, and draws a picture of the sound. Use it to

- compare a new voice with the feeling map
- see whether two characters are far enough apart
- find a line that came out flat (range under 6 when it should not be)
- check a recording from the user: background noise, too quiet, cut off

Claude cannot hear. These numbers show height, movement and timing, not whether the acting is good or a word is pronounced right. The user listens once, best with the English meaning next to it.

**Example:** `facaf653...mp3`, made in claude.ai on 27 December 2026, 11.7 s. An animal-like call (0.3 to 2.0 s, about 420 Hz), then a man's voice in English (2.5 to 7.5 s, about 160 Hz, wide movement, three short phrases with quarter-second gaps, "in this town ... many, many animals"), then more calls. What to learn from it: a sound before the first word, three phrases instead of one sentence, and a sound as the punchline. Its label says that Claude provided the file, but not which voice was used, so ask the user what they typed if they want the same voice again.

## 8. Mistakes

| It sounds | Reason | Do this |
|---|---|---|
| read aloud | long, correct sentences | write as people talk, break it up |
| all the same | one feeling for everything | plan the curve: calm, scared, quiet, loud |
| shouted all the time | shouting for every joke | shout twice in a minute |
| rushed | too many words | take out lines, never raise the speed above 1.2 |
| wrong word | numbers, English words, short forms | write it in Malayalam letters in `say` |
| like a copy of a real person | voice copied without permission | only own voices or clear permission |
