"""Turn a story pack into a finished vertical video: voice, 3D pictures, captions, sound effects.

python make_video.py [story folder name] [--preview SECONDS] [--silent] [--stills 1.0,5.5] [--voice-only] [--new-voice]
"""
import argparse, hashlib, json, math, os, re, subprocess, sys, threading, time, warnings, wave
from fractions import Fraction
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

import numpy as np

warnings.filterwarnings("ignore", category=DeprecationWarning)
APP = Path(__file__).resolve().parent
ROOT = APP.parent
WORK = ROOT / "work"
MODEL = ROOT / "models" / "ZONOS3-Mini-hf"
RATE = 44100
for k in ("HF_HOME", "HF_MODULES_CACHE"):
    os.environ[k] = str(WORK / "hf-cache")
os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", PYTHONUTF8="1")


# ---------- voice ----------
def read_audio(path):
    import av
    with av.open(str(path)) as f:
        rs = av.AudioResampler(format="flt", layout="mono", rate=RATE)
        parts = [o.to_ndarray().ravel() for fr in f.decode(audio=0) for o in rs.resample(fr)]
        parts += [o.to_ndarray().ravel() for o in rs.resample(None)]
    return np.concatenate(parts).astype(np.float32)


def write_wav(path, x):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def trim(x):
    """Cut silence at both ends, so that the pictures follow the speech."""
    n = RATE // 100
    if len(x) < n * 10:
        return x
    e = np.sqrt(np.mean(x[: len(x) // n * n].reshape(-1, n) ** 2, axis=1))
    on = np.flatnonzero(e > max(0.004, e.max() * 0.03))
    return x[max(0, on[0] - 3) * n:(on[-1] + 8) * n] if len(on) else x


def tempo(x, k):
    """Faster or slower speech with the same pitch (overlap-add)."""
    if abs(k - 1) < 0.01:
        return x
    size, hop, look = 2048, 512, 400
    win, out, pos = np.hanning(size).astype(np.float32), [], 0.0
    x = np.pad(x, (0, size + look * 2))
    y = np.zeros(int(len(x) / k) + size * 2, np.float32); norm = np.zeros_like(y)
    o, prev = 0, None
    while pos + size + look < len(x):
        p = int(pos)
        if prev is not None:
            target, lo = x[prev + hop:prev + hop + size], max(0, p - look)
            if len(target) == size:
                p = lo + int(np.argmax(np.correlate(x[lo:p + look + size], target, "valid")))
        y[o:o + size] += x[p:p + size] * win; norm[o:o + size] += win
        prev, o, pos = p, o + hop, pos + hop * k
    return y[:o] / np.maximum(norm[:o], 1e-3)


class Voice:
    def __init__(self, model_dir=MODEL):
        import torch
        from transformers import AutoConfig, AutoModel
        print("Loading the voice...", flush=True)
        self.torch = torch
        torch.set_num_threads(max(1, (os.cpu_count() or 4) // 2))
        self.m = AutoModel.from_pretrained(str(model_dir), trust_remote_code=True, dtype=torch.float32).eval()

    def say(self, text, language, cfg, own, frames):
        kw = {"voice": cfg.get("name", "Sravya")}
        if own is not None:
            kw = {"speaker_audio": own[: RATE * 30], "speaker_sample_rate": RATE}
        out = self.m.generate(text, language=language, seed=int(cfg.get("seed", 7)), max_new_frames=frames, **kw)
        return np.asarray(out.waveform.float().cpu(), np.float32).ravel(), int(out.sampling_rate)


def make_voice(story, folder, work, redo=False):
    cfg, clips, engine = story.get("voice", {}), [], None
    own_file = next((p for p in (folder / "voice").glob("my-voice.*")), None) if (folder / "voice").is_dir() else None
    own = read_audio(own_file) if own_file else None
    tag = hashlib.sha256(own_file.read_bytes()).hexdigest() if own_file else cfg.get("name", "Sravya")
    for i, line in enumerate(story["lines"], 1):
        ready = next((p for p in (folder / "voice").glob(f"line{i:02d}.*")), None) if (folder / "voice").is_dir() else None
        if ready:
            clips.append(trim(read_audio(ready))); print(f"  line {i:02d}: using {ready.name}"); continue
        text = line.get("say") or line["text"]
        key = hashlib.sha256(json.dumps([text, story["language"], tag, cfg.get("seed", 7)]).encode()).hexdigest()[:12]
        cache = work / "voice" / f"line{i:02d}-{key}.wav"
        if redo or not cache.exists():
            engine = engine or Voice()
            t = time.time()
            x, rate = engine.say(text, story["language"], cfg, own, int(15 * (4 + len(text) / 6)))
            if rate != RATE:
                x = np.interp(np.arange(0, len(x), rate / RATE), np.arange(len(x)), x).astype(np.float32)
            if len(x) < RATE * 0.3:
                raise SystemExit(f"Line {i} came out empty. Change \"seed\" in story.json and try again.")
            write_wav(cache, x); print(f"  line {i:02d}: {len(x) / RATE:.1f} s of speech, made in {time.time() - t:.0f} s", flush=True)
        clips.append(trim(read_audio(cache)))
    return [tempo(c, float(cfg.get("tempo", 1))) for c in clips]


def guess_lengths(story):
    """Rough speech lengths, for previews without a voice."""
    return [max(1.2, len(re.sub(r"[\s.,!?]", "", x["text"])) / 13.5 + 0.25 * len(re.findall(r"[.,!?]", x["text"]))) for x in story["lines"]]


def timeline(lengths, gap):
    t, lines = 0.1, []
    for n in lengths:
        lines.append({"start": t, "voiceEnd": t + n, "end": t + n + gap}); t += n + gap
    return {"lines": lines, "duration": t + 0.6}


# ---------- sound ----------
def effect(kind):
    r = np.random.default_rng(1)
    def T(s): return np.arange(int(RATE * s)) / RATE
    if kind == "freeze":
        t = T(0.7); return 0.32 * sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((2100, 7), (3170, 9), (4230, 12))) / 1.6
    if kind == "pop":
        t = T(0.14); return 0.5 * np.sin(2 * np.pi * (320 * t + 1500 * t * t)) * np.exp(-t * 26)
    if kind in ("down", "powerdown"):
        s = 0.7 if kind == "down" else 1.2; t = T(s); return 0.33 * np.sin(2 * np.pi * (520 * t - 440 / s / 2 * t * t)) * (1 - t / s)
    if kind == "whoosh":
        t = T(0.55); n = np.convolve(r.normal(size=len(t)), np.ones(24) / 24, "same"); return 0.9 * n * np.sin(np.pi * t / 0.55) ** 2
    if kind == "ring":
        t = T(1.3); return 0.22 * (np.sin(2 * np.pi * 1250 * t) + np.sin(2 * np.pi * 1590 * t)) * (np.sin(2 * np.pi * 22 * t) > -0.2) * ((t % 0.65) < 0.45) * np.exp(-t * 0.6)
    raise SystemExit(f"Unknown sound: {kind}")


def mix(story, timing, clips):
    a = np.zeros(int(timing["duration"] * RATE) + RATE * 2, np.float32)
    for c, l in zip(clips, timing["lines"]):
        c = c / max(1e-4, float(np.sqrt(np.mean(c ** 2)))) * 0.13
        s = int(l["start"] * RATE); a[s:s + len(c)] += c
    for line, l in zip(story["lines"], timing["lines"]):
        for e in line.get("do", []):
            if "sfx" in e:
                x = effect(e["sfx"]) * 0.45; s = int((l["start"] + e.get("at", 0) * (l["end"] - l["start"])) * RATE)
                x = x[: len(a) - s]; a[s:s + len(x)] += x.astype(np.float32)
    a = np.tanh(a * 1.15)
    return a[: int(timing["duration"] * RATE)]


# ---------- pictures ----------
TYPES = {".html": "text/html", ".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


class Studio:
    """Serves the 3D page on this PC only, and collects the finished frames."""
    def __init__(self, job, folder, on_frame):
        self.finished, self.error, self.count, self.last = threading.Event(), None, 0, time.time()
        me = self

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            def log_message(self, *a): pass
            def reply(self, code, body=b"", kind="text/plain"):
                self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)
            def do_GET(self):
                p = unquote(urlparse(self.path).path)
                if p == "/api/job":
                    return self.reply(200, json.dumps(job).encode(), "application/json")
                base, rel = (folder, p[7:]) if p.startswith("/story/") else (APP / "web", p.lstrip("/") or "index.html")
                f = (base / rel).resolve()
                if not f.is_relative_to(base.resolve()) or f.suffix.lower() not in TYPES or not f.is_file():
                    return self.reply(404)
                self.reply(200, f.read_bytes(), TYPES[f.suffix.lower()])
            def do_POST(self):
                body, u = self.rfile.read(int(self.headers.get("Content-Length", 0))), urlparse(self.path)
                me.last = time.time()
                try:
                    if u.path == "/api/frame":
                        i = int(parse_qs(u.query)["i"][0])
                        if i != me.count: raise ValueError(f"frame {i} arrived, expected {me.count}")
                        on_frame(i, body); me.count += 1
                    elif u.path == "/api/log": print("  " + body.decode()[:200], flush=True)
                    elif u.path == "/api/error": me.error = body.decode(); me.finished.set()
                    elif u.path == "/api/done": me.finished.set()
                    self.reply(200)
                except Exception as e:
                    me.error = f"{type(e).__name__}: {e}"; me.finished.set(); self.reply(500, me.error.encode())

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.server.handle_error = lambda *a: None  # the browser closing its connection is normal
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()


def find_browser():
    tail = [r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe"]
    for t in tail:
        for v in ("ProgramFiles(x86)", "ProgramFiles", "LocalAppData"):
            p = Path(os.environ.get(v, "C:/none")) / t
            if p.is_file(): return p
    raise SystemExit("Microsoft Edge was not found. Install Edge or Chrome, then try again.")


def render(job, folder, on_frame):
    s = Studio(job, folder, on_frame)
    exe = find_browser()
    p = subprocess.Popen([str(exe), "--headless=new", f"--user-data-dir={WORK / 'browser'}", "--no-first-run", "--no-default-browser-check",
                          "--disable-extensions", "--disable-sync", "--disable-background-networking", "--ignore-gpu-blocklist", "--mute-audio",
                          "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--window-size=800,900", s.url],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    total, shown, t0 = len(job["stills"] or range(job["frames"])), 0, time.time()
    try:
        while not s.finished.wait(1):
            if s.count - shown >= 150:
                shown = s.count; print(f"  {shown} of {total} frames, about {(total - shown) * (time.time() - t0) / shown:.0f} s left", flush=True)
            if time.time() - s.last > 120: s.error = "The 3D page stopped answering for 2 minutes."; break
    finally:
        # stops only the browser started here, with its own profile
        subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
        s.server.shutdown()
    if s.error: raise SystemExit("Drawing failed: " + s.error)
    if s.count != total: raise SystemExit(f"Drawing stopped early: {s.count} of {total} frames.")


class Encoder:
    def __init__(self, path, w, h, fps):
        import av
        self.av, self.f = av, av.open(str(path), "w", options={"movflags": "+faststart"})
        self.v = self.f.add_stream("libx264", rate=fps, options={"crf": "21", "preset": "medium"})
        self.tb = Fraction(1, fps)
        self.v.width, self.v.height, self.v.pix_fmt = w, h, "yuv420p"
        self.a = self.f.add_stream("aac", rate=48000, layout="stereo")
        self.a.bit_rate = 192000
        self.jpg = av.CodecContext.create("mjpeg", "r")

    def frame(self, i, data):
        fr = self.jpg.decode(self.av.Packet(data))[0].reformat(format="yuv420p", src_color_range="JPEG", dst_color_range="MPEG")
        fr.pts = i; fr.time_base = self.tb
        for p in self.v.encode(fr): self.f.mux(p)

    def finish(self, audio):
        for p in self.v.encode(): self.f.mux(p)
        rs = self.av.AudioResampler(format="fltp", layout="stereo", rate=48000)
        pts = 0
        for s in range(0, len(audio), RATE):
            fr = self.av.AudioFrame.from_ndarray(audio[None, s:s + RATE].astype(np.float32), format="flt", layout="mono")
            fr.sample_rate, fr.pts = RATE, pts; pts += fr.samples
            for o in rs.resample(fr):
                for p in self.a.encode(o): self.f.mux(p)
        for o in rs.resample(None):
            for p in self.a.encode(o): self.f.mux(p)
        for p in self.a.encode(): self.f.mux(p)
        self.f.close()


# ---------- checks ----------
def check(story, folder):
    bad, people = [], set(story.get("characters", {}))
    for i, l in enumerate(story.get("lines", []), 1):
        if not l.get("text", "").strip(): bad.append(f"line {i}: no text")
        for e in l.get("do", []):
            who = e.get("who") or []
            for w in ([] if who == "all" else [who] if isinstance(who, str) else who):
                if w not in people: bad.append(f"line {i}: unknown character '{w}'")
            if "sfx" in e: effect(e["sfx"])
        for s in l.get("shots", []):
            if isinstance(s.get("on"), str) and s["on"] not in people: bad.append(f"line {i}: camera looks at unknown '{s['on']}'")
    if not story.get("lines") or not story["lines"][0].get("shots"): bad.append("line 1 needs at least one shot")
    for n, c in story.get("characters", {}).items():
        for k in ("faceImage", "shirtImage"):
            if c.get(k) and not (folder / c[k]).is_file(): bad.append(f"{n}: picture not found: {c[k]}")
    if bad: raise SystemExit("Fix story.json first:\n  " + "\n  ".join(bad))


def pick(name):
    packs = sorted(p.parent for p in (ROOT / "stories").glob("*/story.json"))
    if not packs: raise SystemExit("No stories found. Put a story folder inside 'stories'.")
    if name:
        for p in packs:
            if p.name == name: return p
        raise SystemExit(f"Story not found: {name}")
    if len(packs) == 1: return packs[0]
    for i, p in enumerate(packs, 1): print(f"  {i}. {p.name}")
    n = input("Which story? Type its number: ").strip()
    if not n.isdigit() or not 1 <= int(n) <= len(packs): raise SystemExit("That number is not in the list.")
    return packs[int(n) - 1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story", nargs="?"); ap.add_argument("--preview", type=float); ap.add_argument("--silent", action="store_true")
    ap.add_argument("--stills"); ap.add_argument("--voice-only", action="store_true"); ap.add_argument("--new-voice", action="store_true")
    ap.add_argument("--no-captions", action="store_true"); ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        import av, torch, transformers
        print(f"  Tools OK: torch {torch.__version__}, transformers {transformers.__version__}, av {av.__version__}; browser: {find_browser().name}", flush=True)
        if not a.silent:
            x, rate = Voice().say("നമസ്കാരം, ഇത് ഒരു ശബ്ദ പരിശോധനയാണ്.", "ml", {}, None, 150)
            if len(x) < rate * 0.5: raise SystemExit("The voice made no sound.")
            write_wav(ROOT / "videos" / "voice-test.wav", np.interp(np.arange(0, len(x), rate / RATE), np.arange(len(x)), x)); print("  Voice OK: videos\\voice-test.wav")
        return
    folder = pick(a.story)
    story = json.loads((folder / "story.json").read_text(encoding="utf-8-sig"))
    check(story, folder)
    work, out = WORK / folder.name, ROOT / "videos"
    work.mkdir(parents=True, exist_ok=True); out.mkdir(exist_ok=True)
    print(f"Story: {folder.name}", flush=True)
    quiet = a.silent or bool(a.stills)
    clips = [] if quiet else make_voice(story, folder, work, a.new_voice)
    timing = timeline(guess_lengths(story) if quiet else [len(c) / RATE for c in clips], float(story.get("voice", {}).get("gap", 0.22)))
    audio = mix(story, timing, clips)
    if a.voice_only:
        write_wav(out / f"{folder.name}-voice.wav", audio); print(f"Voice saved: videos\\{folder.name}-voice.wav  ({timing['duration']:.0f} s)"); return
    small = bool(a.preview or a.stills)
    w, h, fps = (540, 960, 30) if small else (1080, 1920, 30)
    seconds = min(timing["duration"], a.preview or 1e9)
    job = {"story": story, "timing": timing, "width": w, "height": h, "fps": fps, "frames": math.ceil(seconds * fps),
           "stills": [float(x) for x in a.stills.split(",")] if a.stills else None, "captions": not a.no_captions}
    t0 = time.time()
    if a.stills:
        render(job, folder, lambda i, b: (work / f"still-{i:02d}.jpg").write_bytes(b)); print(f"Stills saved in {work}"); return
    print(f"Drawing {seconds:.0f} seconds of video...", flush=True)
    name = f"{folder.name}{'-preview' if a.preview else ''}{'-silent' if a.silent else ''}{'-clean' if a.no_captions else ''}.mp4"
    part = work / ("part-" + name)
    enc = Encoder(part, w, h, fps)
    render(job, folder, enc.frame)
    enc.finish(audio[: int(seconds * RATE)])
    os.replace(part, out / name)
    print(f"Done in {time.time() - t0:.0f} s: videos\\{name}")


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8", errors="replace")
    main()
