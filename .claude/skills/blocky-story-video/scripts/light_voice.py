"""Speaks the lines of a story with small Piper voices, without a graphics card. See references/voice.md.
python light_voice.py <story folder> --plan | --model <voice>.onnx [--only 3,7] [--redo]"""
import argparse, json, re, sys, wave
from pathlib import Path
import numpy as np
WOMEN, MEN, DEEP = [16, 4, 12, 13, 0, 10, 8], [33, 30, 34, 23, 25, 29], [36, 27, 22, 24, 28, 37]  # the lively ones first
# feeling: (semitones higher, times faster, movement 0 to 1)
FEEL = {"fear": (1.5, 1.1, .75), "anger": (1, 1.06, .75), "sadness": (-1, .86, .3), "elation": (2, 1.08, .8), "enthusiasm": (1.5, 1.08, .8), "amusement": (1, 1.06, .75), "confusion": (1, .98, .7), "surprise": (2, 1.04, .8),
        "determination": (-.5, .94, .5), "helplessness": (-1, .88, .35), "longing": (-.5, .9, .4), "shame": (-1, .9, .35), "pride": (-.5, .95, .6)}
MORE = {"shouting": (2, 1.03, .1), "whispering": (-1, .92, -.2), "pitch_low": (-2, 1, 0), "pitch_high": (2, 1, 0), "speed_slow": (0, .82, 0), "speed_fast": (0, 1.15, 0), "expressive_high": (0, 1, .1), "expressive_low": (0, 1, -.25)}


def direct(line, me):
    up, fast, move = float(me.get("pitch", 0)), float(me.get("speed", 1)), .5; tone = line.get("tone", []); tone = tone.split() if isinstance(tone, str) else tone
    for t in tone:
        a, b, c = FEEL.get(t.split(":")[-1]) or (0, 1, .5)
        if t.split(":")[-1] in FEEL: up += a; fast *= b; move = c
    for t in tone:
        a, b, c = MORE.get(t.split(":")[-1], (0, 1, 0)); up += a; fast *= b; move += c
    return round(up, 2), round(min(1.35, max(.6, fast)), 3), round(min(.9, max(.15, move)), 2), "whispering" in " ".join(tone), "shouting" in " ".join(tone)


def words(line): return re.sub(r"\s+", " ", re.sub(r"<\|.*?\|>", " ", line.get("say") or line["text"])).strip()


def cast(story):
    out, w, m, z = {}, 0, 0, 0; people = story.get("characters", {})
    for l in story["lines"]:
        by = l.get("by", "narrator"); by = by if isinstance(by, str) else by[0]
        if by in out: continue
        v = float(people.get(by, {}).get("voice", 0))
        if v > 0: out[by] = {"speaker": WOMEN[w % len(WOMEN)], "pitch": min(3, round(v / 2, 1)), "speed": 1.04}; w += 1
        elif v <= -2: out[by] = {"speaker": DEEP[z % len(DEEP)], "pitch": max(-3, round((v + 2) / 2, 1)), "speed": 1.0}; z += 1  # already a deep speaker
        else: out[by] = {"speaker": MEN[m % len(MEN)], "pitch": max(-3, round(v / 2, 1)), "speed": 1.0}; m += 1
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); ap = argparse.ArgumentParser(); ap.add_argument("story"); ap.add_argument("--plan", action="store_true"); ap.add_argument("--model"); ap.add_argument("--only"); ap.add_argument("--redo", action="store_true"); a = ap.parse_args()
    d = Path(a.story); d = d if (d / "story.json").is_file() else Path("stories") / a.story; story = json.loads((d / "story.json").read_text(encoding="utf-8-sig")); f = d / "voices.json"
    plan = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {"people": {}, "made": []}
    plan["people"] = {**cast(story), **plan["people"]}; save = lambda: f.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8"); save(); only = {int(x) for x in a.only.split(",")} if a.only else None
    if not a.plan:
        if not a.model or not Path(a.model).is_file(): raise SystemExit("Give the voice file with --model, or use --plan. Where to get it: references/voice.md")
        try: from piper_tts import PiperVoice, SynthesisConfig
        except ImportError: raise SystemExit("Piper is missing: pip install piper-tts (version 1.9 or newer)")
        voice = PiperVoice.load(a.model); count = json.loads(Path(a.model + ".json").read_text(encoding="utf-8")).get("num_speakers", 1); (d / "voice").mkdir(exist_ok=True)
        if count == 1: print("This pack has one speaker, so people differ only in pitch and speed.")
    for i, l in enumerate(story["lines"], 1):
        if only and i not in only: continue
        by = l.get("by", "narrator"); by = by if isinstance(by, str) else by[0]; me = plan["people"][by]; up, fast, move, hush, shout = direct(l, me); name = f"line{i:02d}.wav"
        note = f"{i:2} {by:10} speaker {me['speaker']:2} pitch {up:+.1f} speed {fast:.2f} movement {move:.2f}{' quiet' if hush else ' strong' if shout else ''} | {l.get('en') or words(l)}"
        have = list((d / "voice").glob(f"line{i:02d}.*"))
        if a.plan: print(note + ("   (has a recording)" if have else "")); continue
        if l.get("chant"): print(f"{i:2} chant, left to the maker"); continue
        if have and (name not in plan["made"] or not a.redo): print(f"{i:2} {'kept' if name in plan['made'] else 'recording kept'}"); continue
        k = 2 ** (up / 12); cfg = SynthesisConfig(speaker_id=me["speaker"] if count > 1 else None, length_scale=k / fast, noise_scale=move, noise_w_scale=min(.8, .2 + move * .6)); parts = []
        for c in voice.synthesize(words(l), syn_config=cfg): parts += [np.frombuffer(c.audio_int16_bytes, "<i2") / 32768, np.zeros(int(.12 * c.sample_rate))]; rate = c.sample_rate
        x = np.concatenate(parts); x = np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)  # played faster = higher; length_scale has already made room for it
        if shout: x = np.tanh(x * 2) / np.tanh(2)
        x *= (.35 if hush else .9) / max(1e-4, abs(x).max())
        with wave.open(str(d / "voice" / name), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((x * 32767).astype("<i2").tobytes())
        if name not in plan["made"]: plan["made"].append(name)
        save(); print(f"{note}   {len(x) / rate:.1f} s")
    if a.plan: print(f"\nSaved: {f}. Change speakers, pitch and speed there.")


if __name__ == "__main__": main()
