# Blox Machan and Power Naadu story videos

Rules from the channel owner. They apply on every device, so the videos stay the same everywhere.

**Before any video work, use the skill `blocky-story-video`** (`.claude/skills/blocky-story-video/SKILL.md`). Then read `notes/START-HERE.md` (what is finished, next ideas) and check `VIDEO LIST.xlsx` (live videos are not touched).

## Every new video
- Channel: **Blox Machan | ബ്ലോക്സ് മച്ചാൻ** (@bloxmachan, YouTube and Instagram). The Kochi series belongs to Power Naadu and is made on the friend's PC.
- About 1 minute, never over 1:30. A sound joke is 20 to 30 seconds and loops.
- Spoken Malayalam, English meaning for each line. Many small details.
- Show the script first and wait for a yes. Do not build or draw a video before that.
- The music follows the feeling of the story.
- If another part follows, the end card says "ഭാഗം 2 കാണണോ?" with Like and Follow, 3 seconds. The last part promises nothing.
- 5 hashtags at most, always with `#hushushus` and `#inthistown` (`notes/posts/tags.txt`).
- Every new Blox Machan story has `"narrator": "blox-machan"` inside `"voice"`, so each PC speaks with the channel's voice.
- Keep the credit line of the voice that was used.
- The same people keep the same clothes, colours, voices and caption colours: `notes/tools/lines.py` (CAST).
- No religion, politics or real people in the stories.

## Working together
- Simple English, short answers, one clear question at a time.
- Do not waste time or build extras. If something was not tested or cannot be heard, say so.
- Ask before posting, pushing or downloading something large (name the size).
- This repository is **public**: no private names, e-mail addresses, passwords or recordings of real people in it.

## On a phone or in the cloud (Linux, no graphics card)
- Works: ideas, script, characters, shots as still pictures, post texts. Run `bash .claude/skills/blocky-story-video/scripts/cloud_setup.sh` once for the tools.
- Voices: the owner's phone recordings, or light voices (`references/voice.md`). Never replace the narrator of a series without asking.
- Drawing is slow: check still pictures first, then ask whether to draw here (small, may take hours) or on the friend's PC (`MAKE THIS VIDEO`, minutes, with the real voices).
- Save work often: commit to a branch and ask before pushing. Files that are only in the cloud session can be lost. Send finished videos to the owner directly, because mp4 files are not in GitHub.
