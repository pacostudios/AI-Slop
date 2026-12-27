"""Shows how a voice behaves: height, movement, pauses, phrases, and a picture of the sound. Needs numpy and av.
python voice_map.py <audio> [<audio> ...] [--picture out.jpg]"""
import argparse, sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import av, numpy as np, sheet
R = 16000


def load(f):
    c = av.open(str(f)); s = c.streams.audio[0]; r = av.AudioResampler(format="flt", layout="mono", rate=R)
    return np.concatenate([q.to_ndarray()[0] for k in [*c.decode(s), None] for q in r.resample(k)])


def measure(x):
    """loudness and pitch for every hundredth of a second (pitch 0 = no tone)"""
    w, h = 640, 160; x = np.pad(x, (0, w)); F = np.stack([x[i:i + w] for i in range(0, len(x) - w, h)]); F = F - F.mean(1, keepdims=True)
    db = 20 * np.log10(np.sqrt((F ** 2).mean(1)) + 1e-6); A = np.fft.irfft(abs(np.fft.rfft(F * np.hanning(w), 2560)) ** 2)[:, :w]; A /= A[:, :1] + 1e-9
    k = R // 450 + A[:, R // 450:R // 65].argmax(1); return db, np.where((A[np.arange(len(k)), k] > 0.45) & (db > np.percentile(db, 95) - 28), R / k, 0)


def phrases(on, gap=18, least=9):
    out = []
    for i in np.flatnonzero(on):
        if out and i - out[-1][1] <= gap: out[-1][1] = i
        else: out.append([i, i])
    return [(a, b + 1) for a, b in out if b - a >= least]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("audio", nargs="+"); ap.add_argument("--picture"); a = ap.parse_args()
    for f in a.audio:
        x = load(f); db, p = measure(x); on = db > np.percentile(db, 95) - 28; v = p[p > 0]; g = phrases(on); print(f"\n{Path(f).name}: {len(x) / R:.2f} s, loudest {abs(x).max():.2f}, quietest part {np.percentile(db, 3):.0f} dB")
        if len(v) < 5: print("  no clear voice found"); continue
        rng = 12 * np.log2(np.percentile(v, 90) / np.percentile(v, 10)); m = np.median(v)
        print(f"  height {m:.0f} Hz ({'low' if m < 130 else 'middle' if m < 190 else 'high' if m < 270 else 'very high'}), movement {rng:.0f} semitones ({'flat' if rng < 6 else 'calm' if rng < 9 else 'lively' if rng < 17 else 'very wide: maybe several voices or other sounds'})")
        for n, (s, e) in enumerate(g):
            q = p[s:e]; q = q[q > 0]; gap = (g[n + 1][0] - e) / 100 if n + 1 < len(g) else 0
            print(f"  {s / 100:6.2f} to {e / 100:6.2f} s  {db[s:e].max():4.0f} dB  " + (f"{np.median(q):4.0f} Hz, {np.median(q[:8]):.0f} at the start, {np.median(q[-8:]):.0f} at the end" if len(q) > 4 else "no tone (noise, whisper or breath)") + (f", then {gap:.2f} s of silence" if gap else ""))
    if a.picture:
        n = 512; hop = max(80, len(x) // 1700); Z = np.stack([abs(np.fft.rfft(x[i:i + n] * np.hanning(n))) for i in range(0, len(x) - n, hop)], 1); im = np.clip((20 * np.log10(Z + 1e-6) + 40) / 80, 0, 1)[::-1]
        im = (np.repeat(im, 2, 0) * 255).astype(np.uint8); im = im[:im.shape[0] // 2 * 2, :im.shape[1] // 2 * 2]; sheet.save([np.stack([im] * 3, -1)], a.picture, 1); print("picture of the last file:", a.picture)
