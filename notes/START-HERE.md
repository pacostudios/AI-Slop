# Continue from anywhere

Read this first in a new Claude session (claude.ai/code with this repository, or any PC).
How to make a video, from idea to post, and how to set up a PC: the skill `.claude/skills/blocky-story-video`. The owner's rules: `CLAUDE.md`. First command in a cloud session: `bash .claude/skills/blocky-story-video/scripts/cloud_setup.sh`.

## Where things stand (27 December 2026)
| Story | State |
|---|---|
| 10-amma-slipper | Finished, about 1 minute. Cover and texts in `notes/posts`. |
| 28-school-walks | Finished, 51.5 s. "Part 2 soon" is promised at the end. |
| 30-school-walks-2 | Finished, about 1 minute. Film: `notes/tools/school2.py`, sounds: `school2_sounds.py`. |
| 29-santa-honda | Finished, 30 s, no end card so that it loops. |
| 27-kochi-power-3 | Belongs to Power Naadu. Made on the friend's PC so the narrator stays the same. |
| 31, 32, 33-kochi-power-4, 5, 6 | Finished on the friend's PC (67, 68 and 69 s), not posted yet. Power Naadu. Post in order: 4, 5, 6. `cover.jpg` and `description.txt` are in each story folder, subtitles in `notes/posts/subtitles`. Scripts: `notes/kochi-power-4-5-6.md`. |

The finished videos (stories 10, 28, 29, 30) are only on the owner's devices, NOT on GitHub, because they are not posted yet. Do not upload them until the owner asks. Which videos are live: `VIDEO LIST.xlsx`.

## The rules for every new video
- Channel: Blox Machan (YouTube and Instagram). About 1 minute, never over 1:30.
- Malayalam lines with English subtitles. Many small details. The music follows the feeling of the story.
- Every shot is looked at before the final video. Recipe: `assets/Guide/POWER-NAADU-VIDEO-GUIDE.md`, commands: `HOW TO WRITE A STORY.txt`.
- At most 5 hashtags, always with the trending `#hushushus` and `#inthistown` (`notes/posts/tags.txt`). The voice credit line stays in every post text.
- Ask before posting or pushing anything.

## What works without the home PC
- Writing scripts, characters and places: anywhere.
- Drawing: fast on Windows with a graphics card. Without one the maker also draws, but slowly (20 to 45 minutes for 30 seconds of video on the home PC), and it continues after a break. Linux support is written but not tested. Details: `references/local-setup.md` in the skill.
- New voices: need an NVIDIA GPU with about 10 GB free. Google Colab: T4 GPU. Not tested.
- Voices without a graphics card: small Malayalam voices (Piper, 38 speakers), explained in `references/voice.md` of the skill. They spoke 3 test lines on GitHub's computers without errors. Nobody has judged how they sound yet.
- GitHub's computers, started from a phone: change `notes/cloud-order.txt` and push, or Actions, "Run workflow". The check mode worked on 27 December 2026 (pictures and voice sample). A whole video has not been made there yet. In a public repository, everybody can see the result of a run, so ask the owner first.
- The Blox Machan voice was made by the maker itself (no real person) and is in `assets/narrator`. A PC without its own narrator uses it by itself. New Blox Machan stories set `"voice": {"narrator": "blox-machan", ...}`, so the friend's PC also uses it instead of its own Kochi narrator.
- Saved voices of stories 28 and 29 are in `stories/<name>/voice`, so both can be drawn again without a GPU for voices.

## Tools
- `notes/tools/lines.py` words and characters, `reel.py` lets a film be written in seconds, `school.py` and `santa.py` are the two films. `kochi/` holds Kochi Power Parts 4 to 6.
- `notes/tools/santa_sounds.py`, `santa_last.py`: Santa's sounds. `tunes.py`: the channel's music.
- `notes/tools/moments.sh`: several pictures of every shot at the real voice timing (its paths are for the home PC).
- `notes/school`: test pictures and `cover.py`, which writes the title on a cover.

## Next ideas (none chosen yet)
Same recipe as Santa, which the owner loved: one question, a sound that turns out to be something else, a short silence, the phonk drop, an ending that loops. 20 to 30 seconds.
1. "ഹസ് ഹസ് ഹസ്": the town thinks it is a ghost, it is amma's pressure cooker. The whistle is the drop. (Recommended: fits #hushushus and #inthistown.)
2. "മ്യാവൂ": everyone looks for a lost cat, it is appuppan's scooter that will not start.
3. "ടക് ടക് ടക്": a scary knock on New Year's night, it is a coconut tree dancing.

The school story is complete in two parts. A Part 3 is possible, not promised.
