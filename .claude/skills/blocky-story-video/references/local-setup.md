# Local setup (only when the user wants it)

## 1. Check the PC first

| Needed | Full setup | Without a suitable graphics card |
|---|---|---|
| Windows 10 or 11, 64-bit | yes | yes |
| NVIDIA card with 12 GB and a current driver | yes | no, voices are then own recordings or light voices (`voice.md`) |
| Free space | 25 GB | about 10 GB |
| Edge or Chrome | yes | yes |

Look with `nvidia-smi --query-gpu=name,memory.total --format=csv` and the free space of the drive. Report the result in one line and name anything that is missing before downloading.

## 2. Get the maker

Ask which folder to use, then: `git clone https://github.com/pacostudios/AI-Slop.git <short path, for example D:\StoryVideos>`. Everything stays inside that folder, nothing is installed in Windows, and deleting the folder removes all of it.

## 3. Say what will be downloaded, and get a yes

- Python and packages, about 3.6 GB (python.org, pypi.org, pytorch.org)
- Voice model Higgs TTS 3 4B, 9.3 GB (`bosonai/higgs-tts-3-4b` on Hugging Face)

The voice licence allows the user's own videos, also when they earn money, if every post carries the credit line, and copying a voice only with permission. **The user accepts it, not Claude:** ask them to double-click `1 - SETUP (once).bat`, read the terms and type Y. Do not pass `-Yes` for them.

The setup checks the size and SHA256 of each file, continues after a lost connection, and ends with a test that writes `videos\voice-test.wav`. If it stops, read the message and run it again; finished files are not downloaded twice.

Without a suitable card: `powershell -ExecutionPolicy Bypass -File setup\setup.ps1 -SkipVoice`. Lines are then the user's own recordings (`references/audio.md`).

No image or video AI model belongs to this. The pictures are drawn by the maker's own 3D code.

## 4. Narrator

`2 - Choose narrator.bat`, or the user's recording. Nothing chosen: the Blox Machan voice from `assets/narrator` is used. The `narrator` folder of each PC is private and not in GitHub. To keep the same voice on another PC, copy that folder by USB or private storage.

## 5. Prove it works

Make a 5-second preview of a finished story: `python\python.exe app\make_video.py 29-santa-honda --preview 5`. Then go on with the user's video.

## Without this setup

- **Writing, characters, texts:** anywhere.
- **Voices:** own recordings, light voices on any processor (`voice.md`, part 6), or a computer with an NVIDIA card. Google Colab with a T4 was not tested.
- **Drawing without a graphics card:** the maker does it by itself on Linux, or on Windows with `DRAW_ON_CPU=1`: 720 x 1280, 2 samples, every picture saved so the same command continues after a break. Measured on a 12-thread desktop processor: about 1.2 to 3 seconds for each picture, so 20 to 45 minutes for 30 seconds of video. Expect a cloud computer to be slower. It needs Chrome or Chromium (`BROWSER_PATH` if it is not found), a font for the caption language, and the packages numpy, scipy and av. Running on a cloud computer was not tested.

**Claude Code in the cloud** (phone or claude.ai/code), from the official page on 27 December 2026: Ubuntu 24.04, 4 processor cores, 16 GB memory, Chrome already at `/usr/bin/google-chrome`. A session pauses after a few minutes without activity and can later be replaced, so commit work often and send finished files at once. Run `scripts/cloud_setup.sh` first. Start a long drawing in the background and look at it from time to time; the same command continues it.

## Problems

| Message | Do this |
|---|---|
| Microsoft Edge was not found | install Edge or Chrome, or set `BROWSER_PATH` |
| The voice needs 12 GB | own recordings, or another PC |
| Memory errors while speaking | close games, browsers and other AI programs |
| One line sounds wrong | another `"seed"` for that line |
| The 3D page stopped answering | close heavy programs and run the same command again |
