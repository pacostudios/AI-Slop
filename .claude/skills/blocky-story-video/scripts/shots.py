"""Pictures of every shot at the real voice timing, before the long drawing.
python shots.py <story> [--per 3] [--cols 9] [--maker <folder>]     run it from the maker's folder"""
import argparse, sys
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("story"); ap.add_argument("--per", type=int, default=3); ap.add_argument("--cols", type=int, default=9); ap.add_argument("--maker", default=".")
a = ap.parse_args(); home = Path(a.maker).resolve()
if not (home / "app/make_video.py").is_file(): raise SystemExit("Run this from the maker's folder, or give it with --maker.")
sys.stdout.reconfigure(encoding="utf-8", errors="replace"); sys.dont_write_bytecode = True
sys.path[:0] = [str(home / "app"), str(Path(__file__).resolve().parent)]
import av, make_video as m, sheet

folder = m.ROOT / "stories" / a.story; story = m.load(folder)
if story.get("join") or story.get("parts"): raise SystemExit("This story joins parts. Check the parts one by one.")
work = m.WORK / a.story; work.mkdir(parents=True, exist_ok=True); m.check(story, folder); m.use_huss(story)
gaps = [float(l.get("pause", story.get("voice", {}).get("gap", 0.12))) for l in story["lines"]]
try: lengths = [len(c) / m.RATE for c in m.make_voice(story, m.voices(story, folder), m.WORK / m.voices(story, folder).name, saved=True)]
except (LookupError, FileNotFoundError): print("No saved voices yet: the timing is a guess."); lengths = m.guess_lengths(story)
time, times, names = m.timeline(lengths, gaps), [], []
for n, (l, line) in enumerate(zip(time["lines"], story["lines"]), 1):
    size = l["end"] - l["start"]; at = lambda v: (l["voiceEnd"] - l["start"]) / size if v == "end" else float(v)
    shots = line.get("shots") or [{"at": 0}]
    for i, s in enumerate(shots):
        x, e = at(s.get("at", 0)), at(shots[i + 1].get("at", 0)) if i + 1 < len(shots) else 1
        for j in range(a.per): times.append(l["start"] + (x + (e - x) * (j + 0.5) / a.per) * size); names.append(f"line {n} shot {i + 1}")
for old in work.glob("still-*.jpg"): old.unlink()  # the maker's own test pictures
m.guess_lengths = lambda s: lengths  # test pictures normally use guessed lengths
m.make(folder, argparse.Namespace(story=a.story, preview=None, silent=True, stills=",".join(f"{t:.3f}" for t in times), voice_only=False, new_voice=False, no_captions=False, width=None, samples=None))
files = sorted(work.glob("still-*.jpg"), key=lambda p: int(p.stem.split("-")[1])); w = 1900 // a.cols; tiles = []
for f in files:
    with av.open(str(f)) as c: fr = next(c.decode(video=0)); tiles.append(sheet.small(fr, w, w * fr.height // fr.width))
page = a.cols * max(1, 1500 // tiles[0].shape[0])
for p in range(0, len(tiles), page):
    out = work / f"shots-{p // page + 1}.jpg"; sheet.save(tiles[p:p + page], out, a.cols); print(f"\n{out}")
    for r in range(p, min(p + page, len(tiles)), a.cols): print("  row", (r - p) // a.cols + 1, "|", ", ".join(dict.fromkeys(f"{names[i]} ({times[i // a.per * a.per]:.1f} s)" for i in range(r, min(r + a.cols, len(tiles))))))
