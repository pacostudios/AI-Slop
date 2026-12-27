"""Turn a story pack into a finished vertical video: voice, 3D pictures, captions, sound effects.

python make_video.py [story folder name] [--preview SECONDS] [--silent] [--stills 1.0,5.5] [--voice-only] [--new-voice]
"""
import shutil, tempfile, argparse, hashlib, json, math, os, re, subprocess, sys, threading, time, traceback, warnings, wave, functools
from fractions import Fraction
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

import numpy as np

warnings.filterwarnings("ignore", category=DeprecationWarning)
APP = Path(__file__).resolve().parent
ROOT = APP.parent
WORK = ROOT / "work"
MODEL = ROOT / "models" / "higgs-tts-3-4b"
NARRATOR = ROOT / "narrator"
HUSS = ROOT / "assets" / "audio" / "hus-hus-hus.mp3"  # the channel's own shout
SOUNDS = (".wav", ".mp3", ".m4a", ".ogg", ".opus", ".aac", ".flac")
CREDIT = "This audio was created with Boson AI's Higgs Audio - https://www.boson.ai/higgs-audio"
RATE = 44100
for k in ("HF_HOME", "HF_MODULES_CACHE"):
    os.environ[k] = str(WORK / "hf-cache")
os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", PYTHONUTF8="1")


# ---------- voice ----------
def read_audio(path, rate=RATE, wide=False):
    import av
    with av.open(str(path)) as f:
        rs = av.AudioResampler(format="flt", layout="stereo" if wide else "mono", rate=rate)
        parts = [o.to_ndarray().ravel() for fr in f.decode(audio=0) for o in rs.resample(fr)]
        parts += [o.to_ndarray().ravel() for o in rs.resample(None)]
    x = np.concatenate(parts).astype(np.float32); return x.reshape(-1, 2) if wide else x


def write_wav(path, x):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(x.ndim); w.setsampwidth(2); w.setframerate(RATE)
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


TAGS = {
    "emotion": "affection amusement anger arousal awe bitterness confusion contemplation contentment determination disgust elation enthusiasm fear helplessness longing pride relief sadness shame surprise",
    "prosody": "speed_very_slow speed_slow speed_fast speed_very_fast pitch_low pitch_high expressive_high expressive_low pause long_pause",
    "style": "singing shouting whispering",
    "sfx": "cough laughter crying screaming burping humming sigh sniff sneeze",
}
SAMPLE = "നമസ്കാരം. ഇന്ന് ഞാൻ നിങ്ങളോട് ഒരു രസകരമായ കഥ പറയാം. കേൾക്കാൻ തയ്യാറാണോ?"

# A lively sample: every line copies its energy as well as its voice
STORY_SAMPLE = "അയ്യോ, ഇത് കേട്ടാൽ നിങ്ങൾ ഞെട്ടും! ഒരു ദിവസം ഞാൻ വീട്ടിലേക്ക് നടക്കുകയായിരുന്നു. പെട്ടെന്ന്, പിന്നിൽ ഒരു ശബ്ദം! ആരാ അത്? ഞാൻ പതുക്കെ തിരിഞ്ഞു നോക്കി. ഹേയ്, അതെന്റെ അമ്മൂമ്മയായിരുന്നു!"
# A calm, everyday sample for stories where the characters speak for themselves ("style": "talk")
TALK_SAMPLE = "എടാ, നീ ഇത് കേട്ടോ? ഇന്നലെ ഞാൻ വെറുതെ റോഡിലൂടെ നടക്കുകയായിരുന്നു. അപ്പൊ ഒരാള് വന്നിട്ട് ചോദിക്കുവാ, സമയം എത്രയായെന്ന്. ഞാൻ പറഞ്ഞു, എനിക്കറിയില്ല."
TALK_TONE = "<|emotion:amusement|><|prosody:expressive_high|>"
STORY_TONE = "<|emotion:enthusiasm|><|prosody:expressive_high|><|prosody:speed_fast|>"
TAKES = 4
PICKER = 3  # raise this when the way takes are chosen changes, so saved lines are made again


def spoken(line):
    """The words for the voice, with its emotion tags in front."""
    tone = line.get("tone") or []
    return "".join(f"<|{t}|>" for t in ([tone] if isinstance(tone, str) else tone)) + (line.get("say") or line["text"])


def expected(text):
    plain = re.sub(r"<\|.*?\|>", "", text)
    return max(1.0, len(re.sub(r"[\s.,!?]", "", plain)) / 13.5 + 0.25 * len(re.findall(r"[.,!?]", plain)))


class Voice:
    def __init__(self):
        import torch
        if not (MODEL / "model.safetensors").is_file(): raise SystemExit("The voice is not installed. Run \"1 - SETUP\" first.")
        if not torch.cuda.is_available(): raise SystemExit("The voice needs an NVIDIA graphics card with a recent driver.")
        print("Loading the voice (about a minute the first time)...", flush=True)
        sys.path.insert(0, str(Path(__file__).resolve().parent))  # the portable Python does not look here by itself
        from higgs_voice import Higgs
        try:
            self.h = Higgs(MODEL)
        except torch.cuda.OutOfMemoryError:
            raise SystemExit("Not enough graphics memory. Close games, browsers and other apps, then try again.")

    def say(self, text, seed, ref=None, ref_text=None, label="", takes=1, pitch=None):
        """Makes a few takes and keeps the liveliest good one. Takes that run on, stop too early or change the voice are not used."""
        want, best, notes, good = expected(text), None, [], []
        for k in range(takes + 3):
            x, ended = self.h.say(text, seed + 100 * k, int(25 * (3 + want * 2.2)), ref, ref_text, temperature=0.75 + 0.07 * (k % 4 if takes > 1 else 0))
            x = trim(resample(x)); n = len(x) / RATE
            notes.append(f"try {k + 1}: {n:.1f} s, {self.h.info}")
            off = abs(math.log(max(n, 0.05) / want)) + (0 if ended else 5)
            if best is None or off < best[0]: best = (off, x)
            if ended and 0.4 * want <= n <= 2.2 * want:
                p, lively = melody(x)
                same = not pitch or not p or abs(12 * math.log2(p / pitch)) < (10 if "shouting" in text or "pitch_high" in text else 5)  # a shout is naturally higher
                good.append((same, min(lively, 4.5) + min(want / n, 1.6), x))  # moving pitch and quick speech both sound energetic
                if len(good) >= takes: break
        if good:
            return max(good, key=lambda g: g[:2])[2]
        else:
            print(f"  Please listen to {label or 'this one'}: it may have extra or missing words.", flush=True)
        if len(best[1]) < RATE * 0.2: raise SystemExit("\n".join(notes) + f"\nNo sound for {label or 'the voice'}. Change \"seed\" in story.json and try again.")
        return best[1]


def melody(x):
    """(middle pitch in Hz or None, how much the pitch moves in semitones). A flat reading moves little."""
    n, hop = int(RATE * 0.04), int(RATE * 0.02)
    if len(x) < n * 5: return None, 0.0
    f = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    ac = np.fft.irfft(np.abs(np.fft.rfft(f, 2 * n)) ** 2)[:, :n]
    lo, hi = RATE // 700, RATE // 75
    ac = ac / np.maximum(np.arange(n, 0, -1) / n, 0.2)  # long periods have less overlap
    rising = np.maximum.accumulate(np.diff(ac[:, :hi + 1], axis=1) > 0, axis=1)  # skip the slope next to zero, which is not a pitch
    c = np.where(rising, ac[:, :hi], -1.0); c[:, :lo] = -1.0
    lag = (c >= 0.88 * c.max(1, keepdims=True)).argmax(1); lag = np.array([l + int(np.argmax(c[i, l:l + 40])) for i, l in enumerate(lag)])  # the first strong peak
    voiced = (ac[np.arange(len(ac)), lag] > 0.5 * ac[:, 0]) & (ac[:, 0] > 0.02 * ac[:, 0].max())
    if voiced.sum() < 8: return None, 0.0
    p = RATE / lag[voiced]; mid = float(np.median(p)); st = 12 * np.log2(p / mid)
    return mid, float(np.std(st[np.abs(st) < 9]))  # bigger jumps are measuring mistakes


def resample(x, rate=24000):
    """Clean change of sample rate (or of pitch and speed together), without the metallic edge of simple methods."""
    if not len(x): return np.zeros(0, np.float32)
    k, pad = RATE / rate, 512
    y = np.pad(np.asarray(x, np.float64), pad); m = round(len(y) * k); f = np.fft.rfft(y); g = np.zeros(m // 2 + 1, complex)
    n = min(len(f), len(g)); g[:n] = f[:n]; edge = max(1, n // 40); g[n - edge:n] *= np.linspace(1, 0, edge)
    a = round(pad * k); return (np.fft.irfft(g, m) * m / len(y))[a:a + max(1, round(len(x) * k))].astype(np.float32)


def narrator(folder, engine):
    """The sample every line copies, so that one person tells the whole story: (wav file, its words or None)."""
    for d, stem in ((folder / "voice", "my-voice"), (NARRATOR, "my-voice"), (NARRATOR, "narrator")):
        f = next((p for p in d.glob(stem + ".*") if p.suffix.lower() in SOUNDS), None) if d.is_dir() else None
        if f:
            t = f.with_suffix(".txt")
            return f, t.read_text(encoding="utf-8-sig").strip() if t.is_file() else None
    ours = ROOT / "assets" / "narrator"
    if (ours / "narrator.wav").is_file():  # the channel's voice, made by this program. A narrator chosen on this PC always comes first
        NARRATOR.mkdir(parents=True, exist_ok=True)
        for p in ours.iterdir(): shutil.copy2(p, NARRATOR / p.name)
        print("  No narrator chosen yet, so the channel's voice is used."); return NARRATOR / "narrator.wav", SAMPLE
    print("  No narrator chosen yet, so the first one is used.")
    save_narrator(engine().say(SAMPLE, 11, label="the narrator"))
    return NARRATOR / "narrator.wav", SAMPLE


def storyteller(folder, engine, talk=False):
    """The chosen narrator again, but telling a story with energy. Your own recording is used as it is."""
    who, words = narrator(folder, engine)
    if who.stem == "my-voice": return who, words
    name, tone, sample = ("talker", TALK_TONE, TALK_SAMPLE) if talk else ("storyteller", STORY_TONE, STORY_SAMPLE)
    f, mark = NARRATOR / f"{name}.wav", NARRATOR / f"{name}.txt"
    made_from = hashlib.sha256(who.read_bytes() + (tone + sample + str(PICKER)).encode()).hexdigest()
    if not (f.is_file() and mark.is_file() and mark.read_text() == made_from):
        print(f"  Making the {name} version of your narrator (once)...", flush=True)
        x = read_audio(who); v = engine()
        write_wav(f, v.say(tone + sample, 21, v.h.reference(read_audio(who, 24000)), words, f"narrator\\{name}.wav", 6, melody(x)[0]))
        mark.write_text(made_from)
    return f, sample


def save_narrator(x):
    write_wav(NARRATOR / "narrator.wav", x)
    (NARRATOR / "narrator.txt").write_text(SAMPLE, encoding="utf-8")


def choose_narrator():
    v, out = Voice(), ROOT / "videos" / "narrators"
    base = int(time.time()) % 100000
    for i in range(1, 5):
        write_wav(out / f"voice-{i}.wav", v.say(SAMPLE, base + i, label=f"voice {i}")); print(f"  voice-{i}.wav is ready", flush=True)
    os.startfile(out)
    n = input("Listen to the four files. Type 1, 2, 3 or 4 to keep one, or press Enter to keep the old one: ").strip()
    if n in ("1", "2", "3", "4"):
        save_narrator(read_audio(out / f"voice-{n}.wav")); print(f"Voice {n} is now the narrator for all stories.")


def make_voice(story, folder, work, redo=False, saved=False):
    cfg, clips, box = story.get("voice", {}), [], []
    def engine():
        if saved: raise LookupError("not every line has a saved voice")
        if not box: box.append(Voice())
        return box[0]
    ready = {i: next((p for p in (folder / "voice").glob(f"line{i:02d}.*") if p.suffix.lower() in SOUNDS), None) for i in range(1, len(story["lines"]) + 1)}
    talk, refs, last, people = cfg.get("style") == "talk", {}, {}, story.get("characters", {})
    if not all(ready.values()):
        ours = ROOT / "assets" / "narrator" / "talker.wav"  # "narrator": "blox-machan" in "voice" = the same voice on every PC
        who, words = (ours, TALK_SAMPLE) if talk and cfg.get("narrator") == "blox-machan" and ours.is_file() else storyteller(folder, engine, talk)
        tag = hashlib.sha256(who.read_bytes()).hexdigest()
    for i, line in enumerate(story["lines"], 1):
        by = line.get("by", ""); by = by if isinstance(by, str) else "+".join(by); shift = float(people.get(by, {}).get("voice", 0))  # semitones: other people sound like someone else
        own = next((p for d in (folder / "voice", NARRATOR) if by and "+" not in by for p in d.glob(by + ".*") if p.suffix.lower() in SOUNDS), None)  # a recording just for this person
        me, me_words, me_tag = (own, own.with_suffix(".txt").read_text(encoding="utf-8-sig").strip() if own.with_suffix(".txt").is_file() else None, hashlib.sha256(own.read_bytes()).hexdigest()) if own else (who, words, tag) if not ready[i] else (None, None, None)
        if own: shift = 0.0
        key = (by if own else "", shift)
        if ready[i]:
            clips.append(trim(read_audio(ready[i]))); print(f"  line {i:02d}: using {ready[i].name}"); last.pop(by, None); continue
        if line.get("huss"): clips.append(huss(line, float(people.get(by, {}).get("voice", 0)))); print(f"  line {i:02d}: using {HUSS.name}"); continue
        text, seed, before = spoken(line), int(line.get("seed", cfg.get("seed", 7))), last.get(by)  # before = this person's last line: (its words, its wav file)
        cache = work / "voice" / f"line{i:02d}-{hashlib.sha256(json.dumps([text, me_tag, me_words, seed, shift, before and before[0], TAKES, PICKER]).encode()).hexdigest()[:12]}.wav"
        if redo or not cache.exists():
            v, t = engine(), time.time()
            if key not in refs:
                k = 2 ** (shift / 12); x = read_audio(me, 24000)[: 24000 * 20]
                refs[key] = v.h.reference(resample(x, RATE * k) if shift else x), (melody(read_audio(me))[0] or 0) * k
            (codes, pitch), ref_words = refs[key], me_words
            ref = codes
            if before and me_words and melody(read_audio(before[1]))[1] > 1.8:  # a flat line must not make the next one flat; hearing the line before makes this one continue the story
                ref, ref_words = v.h.join(codes, v.h.reference(read_audio(before[1], 24000))), me_words + " " + before[0]
            x = v.say(text, seed, ref, ref_words, f"line {i}", TAKES, pitch)
            write_wav(cache, x); print(f"  line {i:02d}: {len(x) / RATE:.1f} s of speech, made in {time.time() - t:.0f} s", flush=True)
        x = trim(read_audio(cache))
        if line.get("chant"): x = chant(x, rhythm(line))
        elif not line.get("solo"): last[by] = (re.sub(r"<\|.*?\|>", "", text), cache)
        if line.get("many"): x = many(x)
        clips.append(x)
    return [c if l.get("chant") else tempo(tighten(c, 0.35 if "pause|>" in spoken(l) else 0.13), float(l.get("tempo", cfg.get("tempo", 1.12)))) for c, l in zip(clips, story["lines"])]


def hits(count, every=0.3):
    """Chant rhythm: three quick ones, a short gap, three more. "every" = seconds from one to the next."""
    return [every * i + 0.35 * (i // 3) for i in range(count)]


def rhythm(line):
    if line.get("huss"): return huss_beats(line["chant"])[0]
    return hits(line["chant"], float(line.get("every", 0.3)))


def use_huss(story):
    """Loud, quick "huss huss huss" lines play the channel's own recording. "huss": false keeps the AI voice; slow lines (whisper, crying) keep it too."""
    for line in story["lines"]:
        words = re.sub(r"[^\w\s\u0d00-\u0d7f]", " ", line["text"]).split()
        fits = words and all(w == "ഹസ്" for w in words) and float(line.get("every", 0.3)) <= 0.4
        line["huss"] = bool(HUSS.is_file() and fits and line.get("huss", True))
        if line["huss"] and not line.get("chant"): line["chant"] = max(3, len(words)); line.setdefault("thump", False)


@functools.lru_cache(None)
def huss_parts():
    """Finds the single shouts in the recording: (sound, where each starts)."""
    x = trim(read_audio(HUSS)); hop = RATE // 200; e = level(x, hop); e = e / e.max(); at, low = [], True
    for i, v in enumerate(e):
        if low and v > 0.4: at.append(max(0, i - 4) * hop); low = False
        elif v < 0.12: low = True
    if len(at) < 3: raise SystemExit(f"{HUSS.name} needs at least three separate shouts.")
    return x, at


def huss_beats(count):
    """When each shout starts, and which one it is; longer chants start the recording again."""
    x, at = huss_parts(); n = len(at)
    return [(at[i % n] - at[0] + i // n * (len(x) + RATE // 4)) / RATE for i in range(count)], [i % n for i in range(count)]


def huss(line, shift=0.0):
    """The recording for one line. Other people are higher or lower, a crowd is several people; every shout stays on its beat."""
    x, at = huss_parts(); when, which = huss_beats(line["chant"]); ends = at[1:] + [len(x)]
    out = np.zeros(int(chant_length(line) * RATE), np.float32); n = RATE // 250
    crowd = ((1, 0, 1), (0.84, 0.02, 0.7), (1.19, 0.03, 0.7), (0.92, 0.045, 0.55), (1.3, 0.035, 0.45)) if line.get("many") else ((2 ** (shift / 12), 0, 1),)
    for k, late, v in crowd:
        for t, w in zip(when, which):
            y = x[at[w]: min(ends[w], at[w] + int(RATE * 0.45))]; y = (resample(y, RATE * k) if k != 1 else y).copy()
            y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); q = int((t + late) * RATE); y = y[: len(out) - q]; out[q:q + len(y)] += y * v
    return out / (1.8 if line.get("many") else 1)


def chant_length(line):
    """How long a chant line lasts. With the recording it is never shorter than the shouts, nor than the scene was planned."""
    every = float(line.get("every", 0.3)); n = hits(line["chant"], every)[-1] + every + 0.04
    return max(n, rhythm(line)[-1] + 0.32) if line.get("huss") else n


def many(x):
    """One shout becomes a small crowd: copies with other pitches, slightly apart."""
    out = np.zeros(len(x) + int(RATE * 0.3), np.float32)
    for k, late, v in ((1, 0, 1), (0.84, 0.03, 0.7), (1.19, 0.045, 0.7), (0.92, 0.075, 0.55), (1.3, 0.06, 0.45)):
        y = resample(x, RATE * k) * v; q = int(late * RATE); y = y[: len(out) - q]; out[q:q + len(y)] += y
    return trim(out / 1.8)


def chant(x, at):
    """Takes the clearest single shout and repeats it in rhythm."""
    hop = int(RATE * 0.01); e = level(x, hop); on = e > 0.14 * e.max(); parts, i = [], 0
    while i < len(on):
        j = i
        while j < len(on) and on[j:j + 4].any(): j += 1
        if j > i: parts.append((i, j))
        i = j + 1
    room = (min(b - a for a, b in zip(at, at[1:])) if len(at) > 1 else 0.7) + 0.04; lo, hi = (10, 34) if room < 0.4 else (18, int(room * 100))
    good = [q for q in parts if lo <= q[1] - q[0] <= hi] or [(q[0], min(q[1], q[0] + int(hi * 0.8))) for q in parts]
    a, b = max(good, key=lambda q: float((e[q[0]:q[1]] ** 2).sum()))
    one = x[max(0, a - 1) * hop: b * hop].copy(); n = int(RATE * 0.008)
    one[:n] *= np.linspace(0, 1, n); one[-3 * n:] *= np.linspace(1, 0, 3 * n)
    out = np.zeros(int((at[-1] + room) * RATE), np.float32)
    for k, t in enumerate(at):  # small changes, so it does not sound like a machine
        y = resample(one, RATE * (1, 1.03, 0.97)[k % 3]) * (1, 0.88, 0.96)[k % 3]; q = int(t * RATE); y = y[: len(out) - q]; out[q:q + len(y)] += y
    return out


def tighten(x, keep=0.13):
    """Shortens silences inside a line, so there is no dead air."""
    hop = int(RATE * 0.01); n = len(x) // hop
    if n < 20: return x
    e = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1)); quiet = e < 0.045 * np.percentile(e, 95)
    out, i, cut, fade = [], 0, int(keep / 0.01), np.linspace(0, 1, hop, dtype=np.float32)
    while i < n:
        j = i
        while j < n and quiet[j] == quiet[i]: j += 1
        part = x[i * hop: j * hop]
        if quiet[i] and j - i > cut:
            a, b = part[: cut // 2 * hop].copy(), part[-(cut - cut // 2) * hop:].copy()
            a[-hop:] *= fade[::-1]; b[:hop] *= fade; part = np.concatenate([a, b])
        out.append(part); i = j
    return np.concatenate([*out, x[n * hop:]])


def smooth(e, up, down):
    """Level follower: quick up, slower down."""
    out, v = np.empty_like(e), 0.0
    for i, a in enumerate(e): v += (a - v) * (up if a > v else down); out[i] = v
    return out


def level(x, hop=240):
    n = -(-len(x) // hop); return np.sqrt((np.pad(x, (0, n * hop - len(x))).reshape(n, hop) ** 2).mean(1))


def punch(x, soft=False):
    """Radio-style voice: less rumble, clearer words, even and loud. Soft: close to how a person really sounds."""
    if len(x) < 2400: return x
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    db = (1.5 if soft else 4.5) * np.exp(-(np.log2(np.maximum(f, 1) / 3400) / 0.8) ** 2) + 1.5 * np.exp(-(np.log2(np.maximum(f, 1) / 180) / 0.6) ** 2)
    x = np.fft.irfft(np.fft.rfft(x) * 10 ** (db / 20) / (1 + (75 / np.maximum(f, 1)) ** 4), len(x))
    x = x / max(1e-4, np.percentile(np.abs(x), 99.5))
    e = smooth(level(x), 0.6, 0.08); g = np.where(e > 0.12, (np.maximum(e, 1e-4) / 0.12) ** (-0.3 if soft else -0.6), 1.0)
    x = x * np.interp(np.arange(len(x)), np.arange(len(g)) * 240 + 120, g)
    return (np.tanh(x * (1.1 if soft else 2.2)) / (1.1 if soft else 2.2)).astype(np.float32)


def air(x, amount=0.05):
    """A little sound of the street around the speaker, so the voice is not stuck to the screen."""
    r = np.random.default_rng(5); n = int(RATE * 0.22); t = np.arange(n) / RATE
    h = np.convolve(r.normal(size=n), np.ones(9) / 9, "same") * np.exp(-t * 26); h[: int(RATE * 0.009)] = 0; h *= amount / np.sqrt((h ** 2).sum())
    for ms, v in ((11, 0.10), (19, 0.07), (31, 0.05)): h[int(RATE * ms / 1000)] += v
    m = len(x) + n; return (np.pad(x, (0, n)) + np.fft.irfft(np.fft.rfft(x, 2 * m) * np.fft.rfft(h, 2 * m), 2 * m)[:m]).astype(np.float32)


# ---------- music ----------
BGM = ROOT / "assets" / "audio" / "bgm.mp3"


def tune_file(story):
    """"tune": "tiptoe" in a story = assets/audio/tunes/tiptoe.wav (or .mp3) instead of the usual bgm.mp3."""
    if not story.get("tune"): return BGM
    f = next((p for p in (BGM.parent / "tunes").glob(story["tune"] + ".*") if p.suffix.lower() in SOUNDS), None)
    if not f: raise SystemExit(f'There is no tune called "{story["tune"]}" in assets/audio/tunes')
    return f


def tune(timing, story, voice, x=None, marks=()):
    """The channel's own music, quiet under the voice. "bgm": 0.5 in a story = half as loud, 0 = none. The same in one line changes that line."""
    k = float(story.get("bgm", 1))
    if not k or not tune_file(story).is_file(): return 0
    x, n, B = read_audio(tune_file(story)) if x is None else x, len(voice), int(RATE * 25.6); f = int(RATE * 0.03)  # 5 rounds of 5.12 s, then from the top
    if len(x) < B + f: B = len(x) - f
    ring = x[:B].copy(); w = np.linspace(0, 1, f); ring[:f] = ring[:f] * w + x[B:B + f] * (1 - w)
    m = np.resize(ring, n); m[: min(B, n)][:f] = x[: min(f, n)]
    for a, b in marks: m[b:] = np.resize(ring, n)[: max(0, n - b)]  # back in with the first beat
    for a, b in marks: q = min(int(RATE * 0.05), b - a); m[a:a + q] *= np.linspace(1, 0, q)[: len(m[a:a + q])]; m[a + q:b] = 0
    env = np.ones(n, np.float32)
    for line, l in zip(story["lines"], timing["lines"]): env[int(l["start"] * RATE): int(l["end"] * RATE)] = float(line.get("bgm", 1))
    at = np.arange(-(-n // 240)) * 240; soft = np.ones(151) / 151; slow = np.convolve(np.pad(env[at], 75, "edge"), soft, "valid")
    talk = np.clip(smooth(level(voice), 0.5, 0.06) / 0.1, 0, 1)[: len(at)]
    out = m * np.interp(np.arange(n), at, slow * (0.3 - 0.19 * talk)) * k
    end = int(timing["duration"] * RATE); q = min(int(RATE * 1.2), end); out[end - q:end] *= np.linspace(1, 0, q); out[end:] = 0
    return out


def beat(timing, story, voice):
    """An original drum, bass and bell loop. Each line's "beat" sets its power: 0 stop, 1 light, 2 full, 3 drop."""
    cfg = story.get("music", {})
    if cfg is False or cfg.get("volume", 1) == 0: return 0
    n, step = len(voice), 60 / float(cfg.get("bpm", 132)) / 4
    r = np.random.default_rng(3); T = lambda s: np.arange(int(RATE * s)) / RATE
    layers = [np.zeros(n + RATE, np.float32) for _ in range(4)]  # hats, drums, bass, bells
    def put(k, at, x, v=1.0): i = int(at * RATE); layers[k][i:i + len(x)] += (x * v)[: len(layers[k]) - i]
    t = T(0.22); kick = np.sin(2 * np.pi * (48 * t + 3.2 * (1 - np.exp(-t * 32)))) * np.exp(-t * 13)
    hiss = lambda s: np.diff(r.normal(size=int(RATE * s) + 1))
    hat, clap = hiss(0.05) * np.exp(-T(0.05) * 85) * 0.16, hiss(0.2) * np.exp(-T(0.2) * 24) * 0.3 + np.sin(2 * np.pi * 190 * T(0.2)) * np.exp(-T(0.2) * 30) * 0.4
    note = lambda k, base: base * 2 ** (k / 12)
    def bass(k, s): t = T(s); return np.tanh(2.6 * np.sin(2 * np.pi * note(k, 55) * t)) * np.exp(-t * 2.5) * np.minimum(1, (s - t) * 60) * 0.55
    def bell(k): t = T(0.24); f = note(k, 440); return (np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.48 * t))) * np.exp(-t * 15) * 0.16
    roots, tune = (0, 0, -4, -2), (0, None, 0, 3, None, 7, None, 3, 0, None, -2, None, 0, 3, None, 5)
    for q in range(int(n / RATE / step)):
        at, k, root = q * step, q % 16, roots[q // 16 % 4]
        put(0, at, hat, 1.0 if k % 4 == 2 else 0.55)
        if k in (0, 3, 6, 10): put(1, at, kick); put(2, at, bass(root, step * (3 if k < 10 else 5)))
        if k in (4, 12): put(1, at, clap)
        if tune[k] is not None: put(3, at, bell(tune[k] + root))
    gain = {0: (0, 0, 0, 0), 1: (0.8, 0.45, 0.6, 0), 2: (1, 1, 1, 0.35), 3: (1, 1.25, 1.2, 1)}
    env = np.zeros((4, n), np.float32)
    for line, l in zip(story["lines"], timing["lines"]):
        a, b = int(l["start"] * RATE), min(n, int(l["end"] * RATE)); env[:, a:b] = np.array(gain[int(line.get("beat", 1))])[:, None]
    env[:, b:] = np.linspace(1, 0, n - b) * env[:, b - 1:b]; env[:, : int(timing["lines"][0]["start"] * RATE)] = env[:, int(timing["lines"][0]["start"] * RATE)][:, None]
    m = sum(x[:n] * np.convolve(np.pad(v, 120, "edge"), np.ones(241) / 241, "valid") for x, v in zip(layers, env))
    duck = np.interp(np.arange(n), np.arange(-(-n // 240)) * 240, np.clip(smooth(level(voice), 0.5, 0.06) / 0.1, 0, 1))
    return np.tanh(m * 1.1) * 0.3 * float(cfg.get("volume", 1)) * (1 - np.where(env[3] > 0.9, 0.35, 0.6) * duck)  # a drop stays loud under the voice


def guess_lengths(story):
    """Rough speech lengths, for previews without a voice."""
    return [chant_length(x) if x.get("chant") else expected(x["text"]) * 0.88 for x in story["lines"]]


def timeline(lengths, gaps):
    t, lines = 0.1, []
    for n, gap in zip(lengths, gaps):
        lines.append({"start": t, "voiceEnd": t + n, "end": t + n + gap}); t += n + gap
    return {"lines": lines, "duration": t + 0.6}


# ---------- sound ----------
def effect(kind, folder):
    """A file in the story's "sounds" folder wins over the built-in sound with the same name."""
    f = next((p for p in (folder / "sounds").glob("*") if p.stem == kind and p.suffix.lower() in SOUNDS), None)
    if f:
        x = trim(read_audio(f)); return x / max(1e-4, float(np.abs(x).max())) * 0.8
    r = np.random.default_rng(1)
    def T(s): return np.arange(int(RATE * s)) / RATE
    if kind == "freeze":
        t = T(0.7); return 0.32 * sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((2100, 7), (3170, 9), (4230, 12))) / 1.6
    if kind == "pop":
        t = T(0.14); return 0.5 * np.sin(2 * np.pi * (320 * t + 1500 * t * t)) * np.exp(-t * 26)
    if kind in ("down", "powerdown"):
        s = 0.7 if kind == "down" else 1.2; t = T(s); return 0.33 * np.sin(2 * np.pi * (520 * t - 440 / s / 2 * t * t)) * (1 - t / s)
    if kind == "boom":  # a big drum for a punchline
        t = T(1.1); n = np.convolve(r.normal(size=len(t)), np.ones(50) / 50, "same"); return 0.95 * np.sin(2 * np.pi * (46 * t + 2.4 * (1 - np.exp(-t * 26)))) * np.exp(-t * 4.2) + 0.9 * n * np.exp(-t * 11)
    if kind in ("buzz", "swarm"):  # one mosquito, or thousands of them coming closer
        t = T(2.4 if kind == "buzz" else 3.6); wing = lambda f, p: np.tanh(2.2 * np.sin(2 * np.pi * (f * t + 9 * np.sin(2 * np.pi * 0.9 * t + p) / 6.3 + 0.5 * np.sin(2 * np.pi * 5.3 * t + p))))
        if kind == "buzz": return 0.2 * wing(560, 0) * (0.35 + 0.65 * np.sin(np.pi * t / 1.2) ** 2) * np.minimum(1, t * 12) * np.minimum(1, (2.4 - t) * 6)
        return 0.6 * sum(wing(f, f) for f in r.uniform(380, 760, 14)) / 14 * (t / 3.6) ** 1.5 * np.minimum(1, (3.6 - t) * 5)
    if kind == "gasp":  # many people breathe in
        t = T(0.6); x = sum(band(r.normal(size=len(t)), f, f * 1.5) * g for f, g in ((700, 1.0), (1500, 0.8), (2600, 0.5))); return 0.5 * x / np.abs(x).max() * np.clip(t / 0.34, 0, 1) ** 1.6 * np.clip((0.6 - t) / 0.2, 0, 1)
    if kind == "scratch":  # the needle slides over the record
        t = T(0.42); f = 900 + 700 * np.sin(2 * np.pi * 5.2 * t); n = band(r.normal(size=len(t)), 500, 4200); n /= np.abs(n).max(); return (0.55 * n * np.abs(np.sin(2 * np.pi * 5.2 * t)) + 0.16 * np.sin(2 * np.pi * np.cumsum(f) / RATE)) * np.clip((0.42 - t) / 0.08, 0, 1)
    if kind == "rumble":  # the ground shakes
        t = T(2.6); n = band(r.normal(size=len(t)), 28, 130); return 0.75 * n / np.abs(n).max() * np.clip(t / 0.5, 0, 1) * np.clip((2.6 - t) / 0.9, 0, 1) * (0.7 + 0.3 * np.sin(2 * np.pi * 7 * t))
    if kind == "gust":  # thousands of wings make a wind
        t = T(2.0); n = band(r.normal(size=len(t)), 180, 1500); return 0.6 * n / np.abs(n).max() * np.sin(np.pi * t / 2.0) ** 1.5 * (0.75 + 0.25 * np.sin(2 * np.pi * 21 * t))
    if kind == "trumpet":  # the elephant
        t = T(1.5); f = 330 + 190 * np.minimum(1, t * 5) + 60 * np.sin(2 * np.pi * 1.3 * t) + 26 * np.sin(2 * np.pi * 31 * t); p = 2 * np.pi * np.cumsum(f) / RATE; n = band(r.normal(size=len(t)), 700, 3200)
        return 0.3 * (np.tanh(3 * np.sin(p) + 1.4 * np.sin(2 * p + 0.4)) + 0.5 * n / np.abs(n).max()) * np.minimum(1, t * 18) * np.clip((1.5 - t) / 0.5, 0, 1)
    if kind == "engine":  # a motorbike goes past
        t = T(1.9); f = 62 + 70 * np.minimum(1, t / 0.9) - 26 * np.clip(t - 1.0, 0, 1); p = 2 * np.pi * np.cumsum(f) / RATE; return 0.42 * np.tanh(2.6 * (np.sin(p) + 0.6 * np.sin(2 * p + 1) + 0.35 * np.sin(3.02 * p))) * np.minimum(1, t * 9) * np.clip((1.9 - t) / 0.6, 0, 1)
    if kind == "crack":  # stone or crystal breaks
        t = T(0.9); n = r.normal(size=len(t)); k = sum(np.exp(-(t - a).clip(0) * 55) * (t >= a) * v for a, v in ((0, 1), (0.09, 0.6), (0.15, 0.8), (0.3, 0.5), (0.42, 0.35))); return 0.6 * n * k + 0.22 * np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 9) * (r.random(len(t)) > 0.3)
    if kind == "drain":  # a power is pulled out of somebody
        t = T(1.4); f = 1500 * np.exp(-t * 1.9) + 90; n = band(r.normal(size=len(t)), 300, 2600); return (0.3 * np.sin(2 * np.pi * np.cumsum(f) / RATE + 4 * np.sin(2 * np.pi * 13 * t)) + 0.35 * n / np.abs(n).max() * (t / 1.4)) * np.minimum(1, t * 10) * np.clip((1.4 - t) / 0.25, 0, 1)
    if kind == "cricket":  # nothing happens
        t = T(1.5); return 0.16 * np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 30 * t) > 0) * ((t % 0.75) < 0.34)
    if kind == "punch":
        t = T(0.7); n = r.normal(size=len(t)); return 1.1 * np.sin(2 * np.pi * (58 * t + 3 * (1 - np.exp(-t * 30)))) * np.exp(-t * 8) + 0.9 * n * np.exp(-t * 48)
    if kind == "ding":
        t = T(0.7); return 0.3 * (np.sin(2 * np.pi * 1760 * t) + 0.45 * np.sin(2 * np.pi * 3520 * t)) * np.exp(-t * 7)
    if kind == "slap": t = T(0.16); return 1.1 * r.normal(size=len(t)) * np.exp(-t * 60) + 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 40)
    if kind == "fire":
        t = T(1.5); n = r.normal(size=len(t)); low = np.convolve(n, np.ones(60) / 60, "same"); return (3.2 * low + 0.5 * n * (r.random(len(t)) > 0.992)) * np.minimum(1, t * 14) * np.exp(-t * 1.6)
    if kind == "whoosh":
        t = T(0.55); n = np.convolve(r.normal(size=len(t)), np.ones(24) / 24, "same"); return 0.9 * n * np.sin(np.pi * t / 0.55) ** 2
    if kind == "ring":
        t = T(1.3); return 0.22 * (np.sin(2 * np.pi * 1250 * t) + np.sin(2 * np.pi * 1590 * t)) * (np.sin(2 * np.pi * 22 * t) > -0.2) * ((t % 0.65) < 0.45) * np.exp(-t * 0.6)
    def thump(s=0.16, f=95): t = T(s); return 0.75 * np.sin(2 * np.pi * (f * t + 1.6 * (1 - np.exp(-t * 40)))) * np.exp(-t * 24)
    def spread(total, hits):
        a = np.zeros(int(RATE * total))
        for at, x in hits: i = int(RATE * at); x = x[: len(a) - i]; a[i:i + len(x)] += x
        return a
    if kind == "bounce": return spread(2.2, [(k * 0.5, thump()) for k in range(4)])
    if kind == "kick": return 1.3 * thump(0.22, 80)
    if kind == "whistle":
        t = T(0.75); return 0.3 * np.sin(2 * np.pi * 2300 * t + 9 * np.sin(2 * np.pi * 28 * t)) * np.minimum(1, (0.75 - t) * 12) * np.minimum(1, t * 60)
    if kind == "crowd":
        t = T(2.0); n = np.convolve(r.normal(size=len(t)), np.ones(12) / 12, "same"); return 1.0 * n * np.minimum(1, t * 6) * np.minimum(1, (2.0 - t) * 1.2) * (0.8 + 0.2 * np.sin(2 * np.pi * 5 * t))
    if kind == "party":
        notes = (220, 262, 330, 262, 294, 349, 330, 262); t = T(0.2)
        return spread(3.0, [(k * 0.5, thump(0.2, 60)) for k in range(6)] + [(k * 0.25, 0.13 * np.sign(np.sin(2 * np.pi * notes[k % 8] * t)) * np.exp(-t * 14)) for k in range(12)])
    if kind == "powerup":
        t = T(0.8); return 0.3 * np.sin(2 * np.pi * (160 * t + 420 * t * t)) * np.minimum(1, (0.8 - t) * 8) + 0.25 * np.sin(2 * np.pi * 1320 * t) * (t > 0.5) * np.exp(-(t - 0.5).clip(0) * 9)
    if kind == "switch":
        t = T(0.05); return 0.9 * r.normal(size=len(t)) * np.exp(-t * 150)
    if kind == "heart": return 1.5 * spread(2.6, [(k * 0.65 + d, thump(0.2, 52) * v) for k in range(4) for d, v in ((0, 1), (0.2, 0.7))])
    if kind == "sting":
        t = T(1.3); return 0.16 * sum(np.tanh(3 * np.sin(2 * np.pi * f * t)) for f in (147, 175, 208, 294)) * np.exp(-t * 2.2) * np.minimum(1, t * 90)
    if kind == "tape":
        t = T(0.35); return 0.55 * np.diff(r.normal(size=len(t) + 1)) * (0.4 + 0.6 * t / 0.35) * np.minimum(1, (0.35 - t) * 40)
    if kind == "tick": return spread(1.6, [(k * 0.4, 0.5 * r.normal(size=len(T(0.03))) * np.exp(-T(0.03) * 260) + 0.4 * np.sin(2 * np.pi * (2100 if k % 2 else 1700) * T(0.03)) * np.exp(-T(0.03) * 150)) for k in range(4)])
    if kind == "bell":
        t = T(2.8); return 0.2 * sum(v * np.sin(2 * np.pi * 196 * f * t) * np.exp(-t * d) for f, v, d in ((0.5, 1, 0.9), (1, 1, 1.2), (1.19, 0.8, 1.8), (1.5, 0.6, 2.2), (2, 0.8, 2.6), (2.74, 0.4, 4), (4.1, 0.25, 7))) * np.minimum(1, t * 400) * np.minimum(1, (2.8 - t) * 4)
    if kind == "rocket":
        t = T(2.0); n = r.normal(size=len(t)); low = np.convolve(n, np.ones(40) / 40, "same"); return (1.5 * low + 0.12 * n + 0.1 * np.sin(2 * np.pi * (500 * t + 420 * t * t))) * np.minimum(1, t * 14) * np.minimum(1, (2.0 - t) * 1.6)
    if kind == "fireworks":
        def boom(): t = T(0.9); n = r.normal(size=len(t)); return (1.7 * np.convolve(n, np.ones(60) / 60, "same") * np.exp(-t * 6) + 0.6 * np.sin(2 * np.pi * (52 * t + 1.2 * (1 - np.exp(-t * 30)))) * np.exp(-t * 9)) * np.minimum(1, t * 300)
        def crackle(): t = T(0.8); return 0.35 * r.normal(size=len(t)) * (r.random(len(t)) > 0.985) * np.exp(-t * 2.5)
        return spread(3.6, [(k, boom() * v) for k, v in ((0.0, 1), (0.42, .7), (0.8, .9), (1.35, .6), (1.7, 1), (2.3, .7))] + [(k + 0.25, crackle()) for k in (0.0, 0.8, 1.7, 2.3)])
    if kind == "horn": return spread(0.75, [(k, 0.32 * np.tanh(2.5 * (np.sin(2 * np.pi * 415 * T(0.26)) + 0.7 * np.sin(2 * np.pi * 523 * T(0.26)))) * np.minimum(1, T(0.26) * 90) * np.minimum(1, (0.26 - T(0.26)) * 60)) for k in (0, 0.36)])
    if kind == "bells": return spread(1.9, [(k * 0.15, 0.13 * sum(np.sin(2 * np.pi * f * T(0.35)) * np.exp(-T(0.35) * d) for f, d in ((3150, 14), (4420, 18), (5870, 24)))) for k in range(10)])
    if kind == "waves": t = T(3.0); n = np.convolve(r.normal(size=len(t)), np.ones(14) / 14, "same"); return 0.9 * n * np.sin(np.pi * t / 3.0) ** 2
    if kind == "magic": return spread(1.6, [(k * 0.07, 0.17 * np.sin(2 * np.pi * f * T(0.8)) * np.exp(-T(0.8) * 5)) for k, f in enumerate((784, 988, 1175, 1568, 1976, 2349, 3136))])
    if kind == "cash": return spread(0.9, [(0, 0.3 * r.normal(size=len(T(0.05))) * np.exp(-T(0.05) * 90))] + [(0.07 + k * 0.08, 0.22 * np.sin(2 * np.pi * f * T(0.6)) * np.exp(-T(0.6) * 7)) for k, f in enumerate((2093, 2637))])
    if kind == "riser":  # tension that grows, use it with "ends": 1
        t = T(1.8); k = t / 1.8; n = band(r.normal(size=len(t)), 500, 5000); return (0.4 * n / np.abs(n).max() + 0.12 * np.sin(2 * np.pi * np.cumsum(180 * 5 ** k) / RATE)) * k ** 2.2 * np.clip((1.8 - t) / 0.02, 0, 1)
    f = ROOT / "assets" / "audio" / "sfx" / f"{kind}.wav"  # recorded sounds, public domain, see credits.json there
    if f.exists(): return read_audio(f)
    raise SystemExit(f"Unknown sound: {kind}. Add {kind}.wav to the story's sounds folder.")



def placed(e, l, folder):
    """One sound of a story and the sample where it starts. "len" = only so many seconds, "vol" = louder or softer, "ends": 1 = it ends at "at"."""
    x = effect(e["sfx"], folder) * 0.45 * float(e.get("vol", 1))
    if e.get("len"): x = x[: int(float(e["len"]) * RATE)].copy(); q = min(len(x) // 2, int(0.35 * RATE)); x[len(x) - q:] *= np.linspace(1, 0, q)
    s = int((l["voiceEnd"] if e.get("at") == "end" else l["start"] + e.get("at", 0) * (l["end"] - l["start"])) * RATE)
    if e.get("ends"): x = x[-s:] if s else x[:0]; s -= len(x)
    return x, s


def around(kind, start, n):
    """Quiet background of a place: party (music through the walls), night (crickets), crowd."""
    r, t = np.random.default_rng(5), start + np.arange(n) / RATE
    if kind == "rain": x = 0.05 * r.normal(size=n) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.6 * t)) + 0.16 * np.convolve(r.normal(size=n), np.ones(30) / 30, "same")
    elif kind == "night": x = 0.012 * np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 31 * t) > 0) * (t % 0.9 < 0.42) + 0.004 * np.convolve(r.normal(size=n), np.ones(30) / 30, "same")
    elif kind == "party":
        b = t % 0.5; x = 0.2 * np.sin(2 * np.pi * (52 * b + 2.5 * (1 - np.exp(-b * 30)))) * np.exp(-b * 11)
        tune = np.array([220, 262, 330, 262, 294, 349, 330, 262])[(t / 0.25).astype(int) % 8]; x += 0.03 * np.tanh(3 * np.sin(2 * np.pi * tune * t)) * np.exp(-(t % 0.25) * 9)
        x += 0.1 * np.convolve(r.normal(size=n), np.ones(40) / 40, "same") * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t))
    else: x = 0.11 * np.convolve(r.normal(size=n), np.ones(40) / 40, "same") * (0.7 + 0.3 * np.sin(2 * np.pi * 0.9 * t))
    f = min(n // 2, int(RATE * 0.03)); x[:f] *= np.linspace(0, 1, f); x[n - f:] *= np.linspace(1, 0, f)
    return x.astype(np.float32)


# ---------- wide sound: "sound": "wide" in a story ----------
PLACES = (("home", 130, 120), ("fort", 130, 0), ("bus", -130, 0), ("beach", -130, -120), ("moon", 130, -130), ("hall", -70, 60), ("hall", 70, 60), ("kochi", -250, 0), ("ceremony", 300, 300), ("yard", 420, 100), ("roof", 560, 100), ("home", 700, 100), ("hall", 840, 100), ("ceremony", 400, 520), ("home", 400, 620))


def walk(story, timing):
    """Where everybody is and what the camera sees: [start sample, place, function that tells left (-1) or right (1)]."""
    cast = story.get("characters", {}); pos = {k: list(c.get("pos", [0, 0])) for k, c in cast.items()}; turn = {k: float(c.get("turn") or 0) for k, c in cast.items()}
    out = []
    for line, l in zip(story["lines"], timing["lines"]):
        when = lambda e: l["voiceEnd"] if e.get("at") == "end" else l["start"] + float(e.get("at", 0)) * (l["end"] - l["start"])
        steps = sorted([(when(e), 0, e) for e in line.get("do", [])] + [(when(s), 1, s) for s in line.get("shots", [])], key=lambda q: q[:2])
        for t, shot, e in steps:
            if not shot:
                who = e.get("who") or []; who = list(cast) if who == "all" else [who] if isinstance(who, str) else who
                for w in who:
                    if w not in pos: continue
                    to = e.get("place", e.get("to"))
                    if to: pos[w] = list(to[:2])
                    if "turn" in e: turn[w] = float(e["turn"])
                continue
            on = e.get("on", "")
            x, z = on if isinstance(on, list) else pos.get(on, [0, 0]); a = math.radians((0 if isinstance(on, list) else e.get("fixed", turn.get(on, 0))) + e.get("yaw", 18))
            d = float(e.get("dist") or {"face": 8.6, "close": 10, "medium": 12.5, "full": 16, "low": 10, "top": 20, "prop": 6.2}.get(e.get("cam", "medium"), 19.5)) * float(e.get("back", story.get("back", 1)))
            def side(w, here={k: tuple(v) for k, v in pos.items()}, x=x, z=z, a=a, d=d):
                if w not in here: return 0.0
                u, v = here[w][0] - x, here[w][1] - z; deep = d - (u * math.sin(a) + v * math.cos(a))
                return float(np.clip((u * math.cos(a) - v * math.sin(a)) / (max(deep, 2) * (0.6 if story.get("wide") else 0.2)), -1, 1))
            out.append((int(t * RATE), next((n for n, px, pz in PLACES if abs(x - px) < 45 and abs(z - pz) < 45), "town"), side))
    return out or [(0, "town", lambda w: 0.0)]


def glide(n, steps, ms=40):
    """A value that changes at some moments, without clicks. steps: (sample, value)."""
    v = np.zeros(n, np.float32)
    for i, x in steps: v[max(0, i):] = x
    k = max(1, int(RATE * ms / 1000)); c = np.cumsum(np.pad(v.astype(np.float64), (k // 2 + 1, k), "edge")); return ((c[k:k + n] - c[:n]) / k).astype(np.float32)


def pan(x, p):
    """Mono to left and right with the same power. p: -1 left, 0 middle, 1 right."""
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1).astype(np.float32) * 1.4142


def band(x, lo, hi):
    n = -(-len(x) // 65536) * 65536 if len(x) > 400000 else len(x)  # a round length: many times faster for a long story
    f = np.fft.rfftfreq(n, 1 / RATE); g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(np.fft.rfft(x, n) * g, n)[: len(x)]


def room(x, kind):
    """The echo of a place. x: left and right."""
    wet, sec, dark, first = {"home": (0.20, 0.32, 3800, 5), "hall": (0.26, 0.8, 3200, 14), "ceremony": (0.24, 1.25, 3400, 22), "kochi": (0.09, 0.4, 3400, 15), "moon": (0.22, 1.3, 1800, 25), "roof": (0.17, 0.75, 3400, 24), "fort": (0.15, 0.6, 3600, 17), "beach": (0.05, 0.2, 3000, 20)}.get(kind, (0.10, 0.42, 3400, 13))
    n = int(RATE * sec); t = np.arange(n) / RATE; r = np.random.default_rng(11); m = 1 << (len(x) + n).bit_length(); out = np.zeros_like(x); mid = x.mean(1)
    for c in (0, 1):  # a little different left and right: that is what makes it feel wide
        h = band(r.normal(size=n), 220, dark) * np.exp(-t * 6.9 / sec); h[: int(RATE * first / 1000)] = 0; h *= 0.8 / np.sqrt((h ** 2).sum())
        for k in range(4): h[int(RATE * first / 1000 * (1 + k * 0.7 + 0.13 * c))] += 0.35 * 0.7 ** k
        out[:, c] = np.fft.irfft(np.fft.rfft(0.7 * mid + 0.3 * x[:, c], m) * np.fft.rfft(h, m), m)[: len(x)] * wet
    return out


def scenery(kind, n):
    """The quiet sound of a place, left and right."""
    r, t = np.random.default_rng(21), np.arange(n) / RATE; out = np.zeros((n, 2), np.float32)
    slow = lambda every, lo=0.0: np.interp(t, np.arange(0, t[-1] + 2 * every, every), r.uniform(lo, 1, int(t[-1] / every) + 3)[: len(np.arange(0, t[-1] + 2 * every, every))])
    def cricket(f, every, on, rate, v, p):
        b = (t + p) % every; gate = np.clip(np.minimum(b, on - b) * 60, 0, 1) * (0.5 + 0.5 * np.sin(2 * np.pi * rate * t)) ** 2
        return pan(v * np.sin(2 * np.pi * f * t) * gate * (0.55 + 0.45 * slow(2.3)), p)
    def far_people(v):
        for p in (-0.9, -0.4, 0.5, 0.95):  # words that cannot be understood
            f0 = r.uniform(110, 230); f = f0 * (1 + 0.12 * (slow(0.35) - 0.5)); s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / RATE)) * 0.5 + 0.35 * r.normal(size=n)
            out[:] += pan(v * band(s, 350, 1100) * np.clip(slow(0.13) * 1.6 - 0.5, 0, 1) * np.clip(slow(1.9) * 2 - 0.7, 0, 1), p)
    def wind(v, hi):
        for c in (0, 1): w = band(r.normal(size=n), 60, hi); out[:, c] += v * w / np.sqrt((w ** 2).mean()) * (0.6 + 0.4 * slow(3.1))
    if kind == "home":
        wind(0.0035, 260); out[:] += cricket(3900, 1.1, 0.4, 27, 0.0022, 0.8)  # crickets outside the window
        b = t % 1.0; tick = np.where((t % 2) < 1, 2300, 1900); out[:] += pan(0.05 * np.sin(2 * np.pi * tick * t) * np.exp(-b * 130), -0.6)  # the wall clock
    elif kind == "beach":
        for c, q in ((0, 0.0), (1, 1.4)): w = band(r.normal(size=n), 120, 2600); out[:, c] += 0.035 * w / np.sqrt((w ** 2).mean()) * (0.25 + 0.75 * np.clip(np.sin(2 * np.pi * (t + q) / 7.5), 0, 1) ** 1.5)
    elif kind == "moon": out[:] += pan(0.012 * (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 82.7 * t)) * (0.6 + 0.4 * slow(4)), 0)
    elif kind in ("hall", "ceremony"): wind(0.005, 300)
    elif kind == "kochi":  # engines everywhere and somebody always on the horn
        wind(0.012, 300); far_people(0.02)
        for f, p in ((41, -0.8), (53, 0.7), (67, 0.1)): out[:] += pan(0.012 * np.tanh(2 * np.sin(2 * np.pi * f * t + 0.8 * np.sin(2 * np.pi * f / 5 * t))) * (0.4 + 0.6 * slow(1.7)), p)
        for k in range(int(t[-1] / 1.3) + 1):
            f, at, s = r.choice((370, 415, 440, 523)), k * 1.3 + r.uniform(0, 0.8), r.choice((0.12, 0.2, 0.45)); g = np.clip(np.minimum(t - at, at + s - t) * 70, 0, 1); out[:] += pan(0.02 * np.tanh(2 * (np.sin(2 * np.pi * f * t) + 0.7 * np.sin(2 * np.pi * f * 1.26 * t))) * g, r.uniform(-1, 1))
    else:
        wind(0.005, 420); far_people(0.04 if kind == "bus" else 0.026)
        out[:] += cricket(4300, 0.9, 0.42, 31, 0.011, -0.75) + cricket(4720, 1.27, 0.5, 26, 0.008, 0.85) + cricket(3650, 2.1, 0.7, 22, 0.005, 0.2)
        if kind == "bus": out[:] += pan(0.012 * np.tanh(2 * np.sin(2 * np.pi * 47 * t + 0.6 * np.sin(2 * np.pi * 11 * t))), 0.5)
    return out


def hush_marks(story, timing):
    """"hush": [0, 1] in a line = the music stops dead for that part of the line and comes back with its first beat."""
    out = []
    for line, l in zip(story["lines"], timing["lines"]):
        if not line.get("hush"): continue
        a, b = (int((l["voiceEnd"] if q == "end" else l["start"] + q * (l["end"] - l["start"])) * RATE) for q in line["hush"])
        if out and a - out[-1][1] < RATE // 10: a = out.pop()[0]  # one long silence
        if b > a: out.append((a, b))
    return out


def wide_mix(story, timing, clips, folder):
    """Voices and sounds stand where they are in the picture, every place has its own air and echo, and the music lies around the voices."""
    n = int(timing["duration"] * RATE) + RATE * 2; dry = np.zeros((n, 2), np.float32); voice = np.zeros(n, np.float32); flat = np.zeros((n, 2), np.float32)
    shots = walk(story, timing); place = lambda ms, name: glide(n, [(0, float(shots[0][1] == name))] + [(i, float(p == name)) for i, p, _ in shots], ms)
    def put(bus, s, x): x = x[: max(0, n - s)]; bus[s:s + len(x)] += x
    clips = [punch(c, story.get("voice", {}).get("style") == "talk") for c in clips]; loud = [max(1e-4, float(np.sqrt(np.mean(c ** 2)))) for c in clips]
    for line, c, l, v in zip(story["lines"], clips, timing["lines"], loud):
        c = c / v * 0.17 * float(np.clip((v / np.median(loud)) ** 0.5, 0.75, 1.3)) * float(line.get("loud", 1.45 if line.get("chant") else 1)); s = int(l["start"] * RATE); put(voice, s, c)
        by = line.get("by", ""); by = by if isinstance(by, str) else "+"
        if line.get("many"):  # the crowd stands from left to right
            put(dry, s, pan(c * 0.8, 0))
            for k, late, p in ((0.94, 0.021, -0.9), (1.07, 0.034, 0.9), (0.88, 0.055, -0.45), (1.13, 0.047, 0.5)): put(dry, s + int(late * RATE), pan(resample(c, RATE * k).astype(np.float32) * 0.36, p))
        else:
            where = [(i - s, 0.42 * f(by)) for i, _, f in shots]; put(dry, s, pan(c, glide(len(c), [q for q in where if q[0] < len(c)] or [(0, 0.0)], 60)))
    for line, l in zip(story["lines"], timing["lines"]):
        i, m = int(l["start"] * RATE), int((l["end"] - l["start"]) * RATE)
        if line.get("around"): put(flat, i, pan(around(line["around"], l["start"], m), 0))
        for t in l.get("hits", []) if line.get("thump", True) else []: put(flat, i + int(t * RATE), pan(effect("kick", folder) * 0.32, 0))
        for e in line.get("do", []):
            if "sfx" not in e: continue
            x, s = placed(e, l, folder)
            if e["sfx"] in ("whoosh", "rocket"): p = np.linspace(-0.85, 0.85, len(x)) * float(e.get("way", 1))  # flies past; "way": -1 = from right to left
            elif e["sfx"] == "buzz": p = 0.9 * np.sin(np.arange(len(x)) / RATE * 4.2) * float(e.get("way", 1))  # from ear to ear
            else: w = e.get("who"); p = 0.6 * [f for i, _, f in shots if i <= s + 9][-1](w) if isinstance(w, str) and any(i <= s + 9 for i, _, _ in shots) else 0
            put(dry, s, pan(x, p))
    out = dry + flat; marks = hush_marks(story, timing)
    still = 1 + 0.9 * glide(n, [q for a, b in marks for q in ((a, 1.0), (b, 0.0))], 200)[:, None]  # crickets come forward when the music stops
    for name in sorted({p for _, p, _ in shots}):
        k = place(20, name)[:, None]; out += room(dry * k, name) + scenery(name, n) * place(250, name)[:, None] * still * {"town": 1.8, "fort": 1.8, "home": 1.6, "hall": 1.6}.get(name, 1)
    old = [(int((a + q * (b - a)) * RATE), v) for line, l in zip(story["lines"], timing["lines"]) for a, b in [(l["start"], l["end"])] for sh in line.get("shots", []) for q, v in [((l["voiceEnd"] - a) / (b - a) if sh.get("at") == "end" else sh.get("at", 0), float(bool(sh.get("memory"))))]]
    if any(v for _, v in old): g = glide(n, sorted(old), 60)[:, None]; out = out * (1 - g) + g * 1.5 * np.stack([band(out[:, c], 260, 1500) for c in (0, 1)], 1)  # a memory sounds far away
    if story.get("bgm", 1) and tune_file(story).is_file():
        lr = read_audio(tune_file(story), wide=True); mid, side = lr.mean(1), (lr[:, 0] - lr[:, 1]) / 2; q = int(RATE * 0.011)
        extra = band(np.concatenate([np.zeros(q, np.float32), mid[:-q]]), 350, 9000).astype(np.float32); side = 1.2 * side + 0.45 * extra  # goes away in mono, so a phone speaker still gets the full tune
        m, d = tune(timing, story, voice, mid, marks), tune(timing, story, voice, side, marks); out += np.stack([m + d, m - d], 1)
    b = beat(timing, story, voice)
    if not np.isscalar(b): out += pan(b * (1 - glide(n, [q for a, z in marks for q in ((a, 1.0), (z, 0.0))], 40)), 0)
    end = int(timing["duration"] * RATE); q = int(RATE * 0.5); out[end - q:end] *= np.linspace(1, 0, q)[:, None]
    return np.tanh(out[:end] * 1.25).astype(np.float32)


def mix(story, timing, clips, folder):
    if story.get("sound") == "wide": return wide_mix(story, timing, clips, folder)
    a = np.zeros(int(timing["duration"] * RATE) + RATE * 2, np.float32)
    talk = story.get("voice", {}).get("style") == "talk"
    clips = [punch(c, talk) for c in clips]
    loud = [max(1e-4, float(np.sqrt(np.mean(c ** 2)))) for c in clips]
    for line, c, l, v in zip(story["lines"], clips, timing["lines"], loud):
        c = c / v * 0.17 * float(np.clip((v / np.median(loud)) ** 0.5, 0.75, 1.3))  # quiet lines stay a little quieter
        c = c * float(line.get("loud", 1.45 if line.get("chant") else 1))
        if talk: c = air(c)
        s = int(l["start"] * RATE); c = c[: len(a) - s]; a[s:s + len(c)] += c
    voice = a.copy()
    for line, l in zip(story["lines"], timing["lines"]):
        i, n = int(l["start"] * RATE), int((l["end"] - l["start"]) * RATE)
        if line.get("around"): a[i:i + n] += around(line["around"], l["start"], n)[: len(a) - i]
        for t in l.get("hits", []) if line.get("thump", True) else []:
            q = int((l["start"] + t) * RATE); x = effect("kick", folder) * 0.32; a[q:q + len(x)] += x[: len(a) - q].astype(np.float32)
    for line, l in zip(story["lines"], timing["lines"]):
        for e in line.get("do", []):
            if "sfx" in e:
                x, s = placed(e, l, folder)
                x = x[: len(a) - s]; a[s:s + len(x)] += x.astype(np.float32)
    a = a + beat(timing, story, voice) + tune(timing, story, voice)
    a = np.tanh(a * 1.25)
    return a[: int(timing["duration"] * RATE)]


# ---------- pictures ----------
TYPES = {".html": "text/html", ".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


class Studio:
    """Serves the 3D page on this PC only, and collects the finished frames."""
    def __init__(self, job, folder, on_frame):
        self.finished, self.error, self.count, self.last, self.opened = threading.Event(), None, 0, time.time(), False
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
                    me.opened, me.last = True, time.time()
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
    if os.environ.get("BROWSER_PATH"): return Path(os.environ["BROWSER_PATH"])
    if os.name != "nt":  # Linux, for example a Claude session in the cloud
        for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"):
            if shutil.which(n): return Path(shutil.which(n))
        for d in (os.environ.get("PLAYWRIGHT_BROWSERS_PATH"), Path.home() / ".cache/ms-playwright", "/ms-playwright", "/opt/pw-browsers"):
            found = sorted(Path(d).glob("chromium-*/chrome-linux*/chrome")) if d else []
            if found: return found[-1]
        raise SystemExit("No Chrome or Chromium was found. Install one, or set BROWSER_PATH to it.")
    tail = [r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe"]
    for t in tail:
        for v in ("ProgramFiles(x86)", "ProgramFiles", "LocalAppData"):
            p = Path(os.environ.get(v, "C:/none")) / t
            if p.is_file(): return p
    raise SystemExit("Microsoft Edge was not found. Install Edge or Chrome, then try again.")


def leash(p):
    """Closing this window also closes the hidden browser. A forgotten one would block the next video."""
    try:
        import ctypes
        from ctypes import wintypes as w
        class Basic(ctypes.Structure): _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("flags", w.DWORD), ("c", ctypes.c_size_t), ("d", ctypes.c_size_t), ("e", w.DWORD), ("f", ctypes.c_size_t), ("g", w.DWORD), ("h", w.DWORD)]
        class Limits(ctypes.Structure): _fields_ = [("basic", Basic), ("io", ctypes.c_uint64 * 6), ("m", ctypes.c_size_t * 4)]
        k = ctypes.WinDLL("kernel32", use_last_error=True); k.CreateJobObjectW.restype = w.HANDLE; k.CreateJobObjectW.argtypes = [ctypes.c_void_p, w.LPCWSTR]
        k.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]; k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
        job, x = k.CreateJobObjectW(None, None), Limits(); x.basic.flags = 0x2000  # everything in the job ends when this program ends
        k.SetInformationJobObject(job, 9, ctypes.byref(x), ctypes.sizeof(x)); k.AssignProcessToJobObject(job, int(p._handle))
        return job
    except Exception: return None  # only a comfort: drawing works without it


def on_cpu(): return os.name != "nt" or bool(os.environ.get("DRAW_ON_CPU"))  # no graphics card: much slower, same picture


def render(job, folder, on_frame):
    s = Studio(job, folder, on_frame)
    exe = find_browser(); WORK.mkdir(parents=True, exist_ok=True)
    for old in WORK.glob("browser-*"):  # left by a window that was closed, at least a day ago
        if time.time() - old.stat().st_mtime > 86400: shutil.rmtree(old, ignore_errors=True)
    total, shown, t0 = len(job["stills"] or range(job["frames"])), 0, time.time()
    try:
        for go in range(3):  # its own browser folder every time, so an older browser can never be in the way
            home = Path(tempfile.mkdtemp(prefix="browser-", dir=WORK)); began = s.last = time.time()
            p = subprocess.Popen([str(exe), "--headless=new", f"--user-data-dir={home}", "--no-first-run", "--no-default-browser-check",
                                  "--disable-extensions", "--disable-sync", "--disable-background-networking", "--ignore-gpu-blocklist", "--mute-audio",
                                  "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--window-size=800,900",
                                  *(["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] if on_cpu() else []), *(["--no-sandbox", "--disable-dev-shm-usage"] if os.name != "nt" else []), s.url],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=os.name != "nt")
            held = leash(p)
            try:
                while not s.finished.wait(1):
                    if not s.opened and (p.poll() is not None or time.time() - began > (300 if on_cpu() else 60)): break
                    if s.count - shown >= (20 if on_cpu() else 150):
                        shown = s.count; print(f"  {shown} of {total} frames, about {(total - shown) * (time.time() - t0) / shown:.0f} s left", flush=True)
                    if time.time() - s.last > (900 if on_cpu() else 120): s.error = "The 3D page stopped answering."; break
            finally:
                # stops only the browser started here, with its own folder
                if os.name == "nt": subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
                else:
                    try: os.killpg(p.pid, 9)
                    except ProcessLookupError: pass
                    p.wait()
                for _ in range(10):
                    shutil.rmtree(home, ignore_errors=True)
                    if not home.exists(): break
                    time.sleep(0.3)
            if s.opened or s.error: break
            print("  The hidden browser did not open the page" + (", trying again..." if go < 2 else "."), flush=True)
        else: s.error = "The hidden browser did not start. Restart the PC and try again."
    finally: s.server.shutdown()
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
            fr = self.av.AudioFrame.from_ndarray(audio[s:s + RATE].reshape(1, -1).astype(np.float32), format="flt", layout="stereo" if audio.ndim == 2 else "mono")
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
        for t in re.findall(r"<\|(.*?)\|>", spoken(l)):
            k, _, v = t.partition(":")
            if v not in TAGS.get(k, "").split(): bad.append(f"line {i}: unknown voice tag '{t}'")
        for w in [l["by"]] if isinstance(l.get("by", []), str) else l.get("by", []):
            if w not in people: bad.append(f"line {i}: unknown speaker '{w}'")
        if l.get("around") not in (None, "party", "night", "crowd", "rain"): bad.append(f"line {i}: around must be party, night, crowd or rain")
        if l.get("beat", 1) not in (0, 1, 2, 3): bad.append(f"line {i}: beat must be 0, 1, 2 or 3")
        for e in l.get("do", []):
            who = e.get("who") or []
            for w in ([] if who == "all" else [who] if isinstance(who, str) else who):
                if w not in people: bad.append(f"line {i}: unknown character '{w}'")
            if "sfx" in e: effect(e["sfx"], folder)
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


def load(folder):
    """Reads a story. A story with "join": [part folders] becomes one long story made of those parts."""
    story = json.loads((folder / "story.json").read_text(encoding="utf-8-sig"))
    if not story.get("join"): return story
    parts, lines, people, looks = [], [], {}, {}
    for name in story["join"]:
        d = ROOT / "stories" / name
        if not (d / "story.json").is_file(): raise SystemExit(f"Part not found: stories\\{name}")
        q = json.loads((d / "story.json").read_text(encoding="utf-8-sig")); parts.append(d)
        for k, c in q["characters"].items(): people.setdefault(k, {**c, "show": False}); looks[k] = c
        clean = [{"at": 0, "dur": 0.01, "night": 0, "cold": 0, "rain": 0, "xmas": 0, "dark": 0, "fireworks": 0, "statue": 0, "swarm": 0, "cheer": 0, "empty": 0, "blackout": 0, "fear": 0}]  # every part starts on an empty stage
        clean += [{"at": 0, "prop": e["prop"], "show": False} for l in lines for e in l.get("do", []) if e.get("prop")]
        for k in people:
            c = q["characters"].get(k, {"show": False})
            clean.append({"at": 0, "who": k, "place": c.get("pos", [0, 40]), "turn": c.get("turn", 0), "up": 0, "size": 1, "dur": 0.01, "pose": c.get("pose", "idle"), "face": c.get("face", "smile"), "show": c.get("show", True), "phone": c.get("phone", True), "hold": None, "trail": 0, "spark": 0, "smoke": 0, "rocket": 0, "nobag": 0, "out": 0, "bites": 0, "tag": None})
        q["lines"][0]["do"] = clean + q["lines"][0].get("do", []); lines += q["lines"]
    first = json.loads((parts[0] / "story.json").read_text(encoding="utf-8-sig")); first.pop("outro", None)
    return {**first, **story, "characters": people, "lines": lines, "parts": parts}


def fingerprint(folder):
    """Changes when the script, pictures, sounds or recordings of a story change."""
    files = [folder / "story.json", *(f for d in ("images", "sounds", "voice") for f in sorted((folder / d).rglob("*")) if f.is_file())]
    h = hashlib.sha256()
    for f in files: h.update(f.relative_to(folder).as_posix().encode() + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    story = load(folder); use_huss(story)
    for d in story.get("parts", []): h.update(fingerprint(d).encode())
    if any(l["huss"] for l in story["lines"]): h.update(HUSS.read_bytes())
    if story.get("bgm", 1) and tune_file(story).is_file(): h.update(tune_file(story).read_bytes())
    return h.hexdigest()


def live_stories():
    """Stories marked Live = Yes in VIDEO LIST.xlsx: these are posted, so they are not made again."""
    f = ROOT / "VIDEO LIST.xlsx"
    if not f.is_file(): return set()
    import zipfile, xml.etree.ElementTree as ET
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"; text = lambda e: "".join(t.text or "" for t in e.iter(ns + "t"))
    try:
        with zipfile.ZipFile(f) as z:
            words = [text(e) for e in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(ns + "si")] if "xl/sharedStrings.xml" in z.namelist() else []
            sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        live, cols = set(), None
        for row in sheet.iter(ns + "row"):
            cells = {}
            for c in row.iter(ns + "c"):
                v = c.find(ns + "v"); x = text(c) if c.get("t") == "inlineStr" else (v.text or "") if v is not None else ""
                cells[re.sub(r"\d", "", c.get("r"))] = (words[int(x)] if c.get("t") == "s" and x else x).strip()
            if cols is None:
                at = {t.lower(): k for k, t in cells.items()}
                if "story folder" in at and "live" in at: cols = at["story folder"], at["live"]
            elif cells.get(cols[1], "").lower() in ("yes", "y", "live"): live.add(cells.get(cols[0], ""))
        if cols is None: raise ValueError('the columns "Story folder" and "Live" are missing')
        return live
    except Exception as e:
        raise SystemExit(f"Cannot read VIDEO LIST.xlsx ({e}). Close it in Excel and try again.")


def make_all(a):
    """Every story folder without an up-to-date finished video gets one."""
    todo, stories, done, failed, live = [], [], [], [], live_stories()
    for d in sorted(p for p in (ROOT / "stories").iterdir() if p.is_dir()):
        if not (d / "story.json").is_file(): print(f"  {d.name}: no story.json yet, skipped"); continue
        if d.name in live: print(f"  {d.name}: LIVE, left as it is"); continue
        mark = WORK / d.name / "done.txt"
        ready = (d / f"{d.name}.mp4").is_file() and mark.is_file() and mark.read_text() == fingerprint(d)
        print(f"  {d.name}: {'already made' if ready else 'NEW'}"); stories.append(d)
        if not ready: todo.append(d)
    if not todo:
        if not stories: raise SystemExit("Nothing to make: every story is live, or none was found.")
        print("\nNothing new. Pull in GitHub Desktop to get new stories, or make one again.")
        n = input("Press Enter to close, or type a number to make it again (" + ", ".join(f"{i} = {d.name}" for i, d in enumerate(stories, 1)) + "): ").strip()
        if not n.isdigit() or not 1 <= int(n) <= len(stories): return
        todo = [stories[int(n) - 1]]
    for d in todo:
        print(f"\n=== {d.name} ===", flush=True)
        try:
            print_of = fingerprint(d); make(d, a)
            (WORK / d.name / "done.txt").write_text(print_of); done.append(d)
        except (SystemExit, Exception) as e:  # one bad story must not stop the others
            if not isinstance(e, SystemExit): traceback.print_exc()
            failed.append(d); print(f"PROBLEM in {d.name}: {e}", flush=True)
    print("\n" + "=" * 40)
    for d in done: print(f"READY: stories\\{d.name}\\{d.name}.mp4")
    for d in failed: print(f"NOT MADE: {d.name}. Send a screenshot of this window.")
    if done: os.startfile(done[-1])
    if failed: raise SystemExit(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story", nargs="?"); ap.add_argument("--preview", type=float); ap.add_argument("--silent", action="store_true")
    ap.add_argument("--part", help="3/20 = draw only every 20th picture, starting with number 3, so that many computers can share one video"); ap.add_argument("--few", type=int, help="with --part: only this many pictures, for a test")
    ap.add_argument("--width", type=int, help="720 = smaller and faster, 1080 = full size"); ap.add_argument("--samples", type=int, help="2 = faster, 8 = smoother movement")
    ap.add_argument("--stills"); ap.add_argument("--voice-only", action="store_true"); ap.add_argument("--new-voice", action="store_true")
    ap.add_argument("--no-captions", action="store_true"); ap.add_argument("--subtitles", action="store_true"); ap.add_argument("--selftest", action="store_true"); ap.add_argument("--choose-narrator", action="store_true"); ap.add_argument("--all", action="store_true"); ap.add_argument("--skip-live", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        import av, torch, transformers
        print(f"  Tools OK: torch {torch.__version__}, transformers {transformers.__version__}, av {av.__version__}; browser: {find_browser().name}", flush=True)
        if not a.silent:
            write_wav(ROOT / "videos" / "voice-test.wav", Voice().say(SAMPLE, 11, label="the test")); print("  Voice OK: videos\\voice-test.wav")
        return
    if a.choose_narrator: return choose_narrator()
    if a.all: return make_all(a)
    if a.subtitles: return subtitles_only(a)
    if a.skip_live and a.story in live_stories(): print("LIVE, left as it is (see VIDEO LIST.xlsx)."); return
    make(pick(a.story), a)


def srt(lines, timing, key):
    """Subtitles for YouTube: every line with its start and end."""
    clock = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t * 1000) % 1000)
    out, spots = [], timing["lines"]
    for i, (line, l) in enumerate(zip(lines, spots)):
        text = " ".join((line.get(key) or line["text"]).split()); end = min(l["voiceEnd"] + 0.5, spots[i + 1]["start"] - 0.02 if i + 1 < len(spots) else l["voiceEnd"] + 0.5)
        if len(text) > 42: k = min((j for j, c in enumerate(text) if c == " "), key=lambda j: abs(j - len(text) / 2), default=0); text = text[:k] + "\n" + text[k + 1:] if k else text  # two even rows
        out.append(f"{len(out) + 1}\n{clock(int(l['start'] * 1000) / 1000)} --> {clock(int(max(end, l['start'] + 0.3) * 1000) / 1000)}\n{text}\n")
    return "\n".join(out)


def save_subtitles(story, timing, folder):
    for key, name in (("en", "english"), ("text", "malayalam")): (folder / f"{folder.name}-{name}.srt").write_text(srt(story["lines"], timing, key), encoding="utf-8")


def subtitles_only(a):
    """Subtitles for videos that are already made, from their saved voices. Nothing is recorded or drawn."""
    for d in [pick(a.story)] if a.story else sorted(p for p in (ROOT / "stories").iterdir() if (p / f"{p.name}.mp4").is_file()):
        try:
            story = load(d); parts = story.pop("parts", None); check(story, d); use_huss(story); clips = []
            for q, f in [(load(f), f) for f in parts] if parts else [(story, d)]:
                if parts: use_huss(q)
                clips += make_voice(q, voices(q, f), WORK / voices(q, f).name, saved=True)
            save_subtitles(story, timeline([len(c) / RATE for c in clips], [float(l.get("pause", story.get("voice", {}).get("gap", 0.12))) for l in story["lines"]]), d); print(f"READY: {d.name}-english.srt", flush=True)
        except (Exception, SystemExit) as e: print(f"  {d.name}: skipped, {e}", flush=True)


def voices(story, folder):
    """"voices": "27-kochi-power-3" in a story = use the recordings of that story, for a second version with the same lines."""
    return ROOT / "stories" / story["voices"] if story.get("voices") else folder


def make(folder, a):
    story = load(folder); parts = story.pop("parts", None)
    check(story, folder); use_huss(story)
    work, out = WORK / folder.name, folder  # the video is saved next to its story
    work.mkdir(parents=True, exist_ok=True)
    print(f"Story: {folder.name}", flush=True)
    quiet = a.silent or bool(a.stills)
    clips = []
    if not quiet and parts:  # the same recordings as in the parts, so nothing is spoken twice
        for d in parts:
            q = load(d); check(q, d); use_huss(q); w = WORK / d.name; w.mkdir(parents=True, exist_ok=True); clips += make_voice(q, d, w, a.new_voice)
    elif not quiet: v = voices(story, folder); (WORK / v.name).mkdir(parents=True, exist_ok=True); clips = make_voice(story, v, WORK / v.name, a.new_voice)
    timing = timeline(guess_lengths(story) if quiet else [len(c) / RATE for c in clips], [float(l.get("pause", story.get("voice", {}).get("gap", 0.12))) for l in story["lines"]])
    for line, l in zip(story["lines"], timing["lines"]):
        if line.get("chant"): l["hits"] = rhythm(line)
    if story.get("outro"): timing["card"] = timing["duration"] - 0.6; timing["duration"] = timing["card"] + float(story["outro"].get("len", 3))  # the end card
    share = getattr(a, "part", None)
    if not a.stills and not share: print("Mixing the sound. This can take a few minutes without a new line, please wait...", flush=True)
    audio = None if share else mix(story, timing, clips, folder)
    lips = np.zeros(int(timing["duration"] * RATE) + RATE, np.float32)
    for c, l in zip(clips, timing["lines"]): i = int(l["start"] * RATE); lips[i:i + len(c)] = c / max(1e-4, float(np.percentile(np.abs(c), 99)))
    if a.voice_only:
        write_wav(out / f"{folder.name}-voice.wav", audio); print(f"Voice saved: stories\\{folder.name}\\{folder.name}-voice.wav  ({timing['duration']:.0f} s)"); return
    small = bool(a.preview or a.stills)
    w, h, fps = (540, 960, 30) if small and not (a.stills and a.width == 1080) else (1080, 1920, 30)
    if not small and (a.width or on_cpu() or share): w = a.width or 720; h = w * 16 // 9  # without a graphics card a lighter picture, unless asked otherwise
    if story.get("film") and (a.samples or ((on_cpu() or share) and not a.stills)): story["film"]["samples"] = a.samples or 2
    if story.get("wide"): w, h = h, w  # for YouTube
    seconds = min(timing["duration"], a.preview or 1e9)
    job = {"story": story, "timing": timing, "width": w, "height": h, "fps": fps, "frames": math.ceil(seconds * fps),
           "stills": [float(x) for x in a.stills.split(",")] if a.stills else None, "captions": not a.no_captions,
           "lips": None if quiet else [round(float(v), 2) for v in level(lips, RATE // fps)]}
    t0 = time.time()
    if a.stills:
        render(job, folder, lambda i, b: (work / f"still-{i:02d}.jpg").write_bytes(b)); print(f"Stills saved in {work}"); return
    print(f"Drawing {seconds:.0f} seconds of video...", flush=True)
    name = f"{folder.name}{'-preview' if a.preview else ''}{'-silent' if a.silent else ''}{'-clean' if a.no_captions else ''}.mp4"
    part = work / ("part-" + name)
    enc = None if share else Encoder(part, w, h, fps)
    if on_cpu() or share:  # hours instead of minutes: every picture is kept, so the same command continues after a break
        key = hashlib.sha256(json.dumps([job["story"], job["timing"], w, h, job["captions"], job["lips"], [hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT / "app/web").glob("*.js"))]], sort_keys=True, default=str).encode()).hexdigest()[:10]
        keep = work / f"frames-{key}"; keep.mkdir(exist_ok=True); file = lambda i: keep / f"{i:05d}.jpg"
        def save(i, b): t = file(i).with_suffix(".part"); t.write_bytes(b); os.replace(t, file(i))
        todo = [i for i in range(job["frames"]) if not file(i).is_file()]; print(f"{job['frames'] - len(todo)} of {job['frames']} pictures are already drawn ({w} x {h})", flush=True)
        if share:
            k, n = map(int, share.split("/")); todo = [i for i in todo if i % n == k - 1]
            if a.few: todo = todo[len(todo) // 3:][:a.few]
        if todo: render({**job, "stills": [i / fps for i in todo]}, folder, lambda i, b: save(todo[i], b))
        if share: print(f"Part {share} is drawn: {len(todo)} pictures in {time.time() - t0:.0f} s"); return
        for i in range(job["frames"]): enc.frame(i, file(i).read_bytes())
    else: render(job, folder, enc.frame)
    enc.finish(audio[: int(seconds * RATE)])
    os.replace(part, out / name)
    if not quiet:
        if not a.preview: save_subtitles(story, timing, out); print(f"Subtitles for YouTube: stories\\{folder.name}\\{folder.name}-english.srt")
        (out / f"{folder.name}-post.txt").write_text((story.get("post", story["title"]) + "\n\n" + CREDIT + "\n").strip() + "\n", encoding="utf-8")
        print(f"Post text with the required credit: stories\\{folder.name}\\{folder.name}-post.txt")
    print(f"Done in {time.time() - t0:.0f} s: stories\\{folder.name}\\{name}")


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8", errors="replace")
    main()
