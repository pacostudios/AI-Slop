"""Length, size, loudness for every half second, quiet moments and a picture sheet of a finished video.
python check_video.py <video.mp4> [--pictures 30] [--out sheet.jpg]"""
import argparse, sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import av, numpy as np, sheet
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--pictures", type=int, default=30); ap.add_argument("--out")
a = ap.parse_args(); out = Path(a.out or Path(a.video).with_name(Path(a.video).stem + "-check.jpg"))
c = av.open(a.video); v = c.streams.video[0]; long = c.duration / 1e6
print(f"{v.width} x {v.height}, {float(v.average_rate):g} pictures a second, {long:.1f} s")
if long > 90: print("LONGER than 90 seconds")
if c.streams.audio:
    s = c.streams.audio[0]; rs = av.AudioResampler(format="fltp", layout=s.layout.name, rate=s.rate); parts = []
    for f in c.decode(s): parts += [q.to_ndarray() for q in rs.resample(f)]
    x = np.concatenate(parts, 1); over = np.abs(x).max(0) >= 1; db = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-6); h = s.rate // 2
    print(f"loudest sample {np.abs(x).max():.2f}, samples at or over full level: {int(over.sum())}", [round(float(t), 1) for t in np.unique(np.floor(np.flatnonzero(over) / s.rate * 10) / 10)][:12])
    print("loudness for every half second (dB):", " ".join(f"{db(x[:, i:i + h]):.0f}" for i in range(0, x.shape[1], h)))
    k = s.rate // 10; q = [db(x[:, i:i + k]) for i in range(0, x.shape[1] - k, k)]; low = np.median(q) - 14; print("quiet moments (s, dB):", [(round(i / 10, 1), round(v)) for i, v in enumerate(q) if v < low])
else: print("NO SOUND in this file")
c.close(); c = av.open(a.video); tiles = []; W = 190
for i in range(a.pictures):
    t = (i + 0.5) * long / a.pictures; c.seek(int(t * 1e6)); f = next((f for f in c.decode(video=0) if f.time >= t - 0.02), None)
    if f: tiles.append(sheet.small(f, W, W * f.height // f.width))
sheet.save(tiles, out, 10); print(f"{out}  one picture every {long / a.pictures:.1f} s, 10 in a row")
