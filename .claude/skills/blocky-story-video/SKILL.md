---
name: blocky-story-video
description: Makes short vertical story videos with blocky, Roblox-style 3D characters - idea, script, voices, music, sound effects, camera shots, drawing, cover and post texts - and can set up everything on the user's own PC (Python, voice model, video maker). Use it whenever the user wants a reel, Short, animation, funny story, new part or episode, sound-joke video, script, storyboard, background music, narration, voice-over, voice choice, cover, caption or hashtags for a channel like Blox Machan or Power Naadu, says things like "make a video like this", "next story", "part two" or "do the Santa one", or asks to install the video maker or its models locally, even if they never say "skill" or "Roblox".
---

# Blocky story videos

A story becomes one folder, `stories/<nn-name>/`, with a `story.json` that holds the words, feelings, camera shots, actions and sounds. A program (the "maker", https://github.com/pacostudios/AI-Slop) speaks it, mixes the sound and draws it frame by frame. No video AI model is used, so characters never change shape between shots and any single line or shot can be fixed alone.

## 1. First: where will this be made?

Look before asking. If `app/make_video.py` is in the project, the maker is here. If `python/python.exe` and `models/higgs-tts-3-4b/model.safetensors` are there too, the local setup is done: say so and go to step 2.

Otherwise ask one question: **"Do you want me to set this up on your PC, or only write the video for now?"**

| Answer | What to do |
|---|---|
| Set it up locally | Read `references/local-setup.md`, do it, then continue. |
| Only write / phone / cloud | Do steps 2 to 4 and the post texts. Voices then come from the user's own recordings or from light voices that need no graphics card (`references/voice.md`), and drawing without a graphics card takes very long (see the same file). Say this at the start, not at the end. |

Also find out, without interrogating: the idea, the language, the channel name, and whether it is a new story or a next part. Pick sensible defaults and state them. In the AI-Slop project read `notes/START-HERE.md` and `VIDEO LIST.xlsx` first: they hold the channel's own rules and which videos are live. Leave live videos alone.

## 2. Pick the format

| Format | Length | Use it for |
|---|---|---|
| **Story** | 50 to 65 s, never over 90 | a character, a rule, trouble, a twist, "next part?" |
| **Sound joke** | 20 to 30 s | one sound that turns out to be something else, and a loop |

Around a minute reached the most people on these channels. If a story does not fit, make two parts.

Offer 2 or 3 ideas in one line each, recommend one, and write only the chosen one. Read `references/story.md` for the beat-by-beat flow of both formats, line writing and the script template. **Show the script and get a yes before building**, because words are cheap to change and shots are not.

## 3. Sound before picture

The length of every spoken line decides when each shot starts. So the order is: words, voices, music, effects, and only then the camera. Read `references/voice.md` for choosing and directing the narration, and `references/audio.md` for music, effects and the mix. When the user sends an audio file, run `scripts/voice_map.py` on it before saying anything about it.

## 4. Picture

New characters or places: draw them first as still pictures and show them. Then write the shots. Read `references/visuals.md` for camera numbers, acting, the look and small details. The full list of commands is `HOW TO WRITE A STORY.txt` in the maker; the closest finished story is the best template.

## 5. Check, then draw

Run from the maker's folder. `PY` is `python\python.exe` on Windows after setup, otherwise the Python that has the packages.

```
PY .claude/skills/blocky-story-video/scripts/shots.py <story> --per 3     pictures of every shot at the real voice timing
PY app/make_video.py <story> --preview 10                                 first 10 seconds, small, with sound
PY app/make_video.py <story>                                              the finished 1080 x 1920 video
PY .claude/skills/blocky-story-video/scripts/check_video.py <video.mp4>   length, loudness, silence, picture sheet
```

Open every sheet and look at each picture. This step finds most mistakes, and it takes seconds where a full drawing takes minutes. Look for:

- a face that is blocked, cut off or covered by a caption
- somebody standing inside somebody or something, or still there after they left
- a camera inside a wall, or a jump between two shots that look alike
- a face that does not match the line (a scared line needs a scared face)
- a first shot that makes no sense with the sound off
- a part with a sequel whose end card does not say "like and follow for the next part"

Fix, look again, and only then make the finished video. Claude cannot listen: measure the levels, and ask the user to hear the voices once. Say this plainly instead of calling the sound "good".

## 6. Cover and posts

Read `references/publish.md`. Hand over the video, cover and texts together. Never post, upload or push without a clear yes.

## Rules that keep the channel safe

- Stories, characters and music are original. Do not use the Roblox name or logo as if the video were official, or a real person's face or voice without permission.
- Keep it friendly for young viewers: no gore, nothing sexual, no religion or politics as the joke.
- The credit line of the voice that was used stays in every post, because the voice licences ask for it.
- Turn on the platform's label for AI content.

## All files of this skill

| File | Read it when |
|---|---|
| `references/story.md`, `voice.md`, `audio.md`, `visuals.md`, `publish.md` | you reach that step |
| `scripts/voice_map.py`, `scripts/light_voice.py` | you study a voice, or speak the lines without a graphics card |
| `references/local-setup.md` | the user wants it on their PC, or something does not start |
| `references/maker/how-to-write-a-story.txt` | you write `story.json`: every command, pose, face, sound and prop |
| `references/maker/power-naadu-video-guide.md` | you want the channel's full recipe with all numbers |
| `references/maker/animation_prompt_checklist_guide.md` | you need scene ideas and animation theory |
| `references/maker/example-script-santa-honda.md`, `example-script-school-walks.md` | you write a script: a sound joke and a one-minute story |
| `references/maker/example-story-santa-honda.json` | you want to see a complete finished `story.json` |
| `references/maker/example-posts-santa-honda.txt`, `tags.txt` | you write the post texts |
| `references/maker/read-me-first.txt` | the user asks how to use the maker by double-clicking |

The files in `references/maker` are copies, so the skill also works without the project. Inside the project the originals are newer and win. After changing one, run `scripts/refresh_copies.sh`.
