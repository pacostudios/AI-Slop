# Animation Prompt & Pre-Generation Checklist

Use this guide as a reference or system prompt when generating short-form comedic animation scenes.

## 1. Master Scene Prompt Template

```text
[SHOT TYPE & CAMERA]: (e.g., Over-the-shoulder medium shot / Crash zoom / Low-angle close-up)
[SUBJECT & ACTION]: (Character name, exact expression, and one clear physical beat)
[CHARACTER ANCHOR]: (Paste exact Character Bible descriptor + art style to prevent drift)
[PACING & TIMING]: (e.g., Hold 0.4s of dead silence before the reveal, then snappy hard cut)
[CAMERA MOVEMENT]: (e.g., Static with subtle handheld micro-shake on impact / Fast whip-zoom onto face)
[LIGHTING & VIBE]: (e.g., Warm sitcom lighting / Harsh dramatic spotlight for nightmare gag)
[AUDIO & SFX]:
- Dialogue: "[Exact line]" (Delivery: deadpan / panicked / whispered with slight echo)
- SFX: (e.g., Crisp cloth whoosh, cartoon pop sting, collective crowd gasp)
- Music: (e.g., Upbeat background track abruptly mutes on the punchline, silence for 0.5s)
```

---

## 2. Pre-Generation Checklist: What to Keep in Mind

### The First 1.5-Second Hook
* **Start mid-action or mid-conflict:** Skip slow establishing shots or characters walking into a room. Open right as someone is yelling, pointing, or revealing something unexpected.
* **Visual curiosity:** Put an unusual visual element on screen in the first second (an exaggerated expression, floating text, or a strange prop) so viewers pause to see what is happening.

### Pacing & Rhythm
* **One beat per shot:** Avoid cramming a setup, physical gag, and reaction into one static clip. Split them so the edit carries the comedy.
* **The pre-punchline pause:** Leave 0.3–0.5 seconds of visual breathing room right before or right after a big reveal so the viewer registers the joke.
* **Escalation:** For repeated gags or montages, make each cut 20–30% faster than the previous one to build tension.
* **Reaction holds:** Never cut away the millisecond a line ends. Let the shocked or awkward expression sit for half a second.

### Camera & Framing
* **Break the flat front-facing view:** Avoid lining up arguing characters side-by-side facing the camera. Use over-the-shoulder (OTS) shot-reverse-shot framing.
* **Match movement to emotion:**
  * **Snap / Crash zoom:** Shock, embarrassment, or sudden reveals.
  * **Dutch angle (slight tilt):** Surreal, nightmare, or flashback cuts.
  * **Low angle:** Confident comebacks or heroic moments.
  * **Subtle handheld shake:** Loud shouts, impacts, or crowd reactions.
* **Eye-line consistency:** If Character A looks screen-right to talk to Character B, Character B should look screen-left in the reverse shot.
* **Readable focal points:** Keep floating text, numbers, or props isolated against a clean area of the frame so they read instantly.

### Sound Design
* **Contrast over constant volume:** Do not loop background music at a flat volume from start to finish. Drop it completely (hard mute or vinyl scratch) on the main punchline.
* **Layer at least 2 SFX per gag:** Pair a grounded foley sound (wind whoosh, cloth rustle, footsteps) with a comedic punctuation sound (pop, ding, record scratch, crowd gasp).
* **Match room acoustics:** When cutting to a different space (bedroom, flashback, dream), shift the voice filter (e.g., add light reverb or a muffled EQ) to sell the transition.
* **Duck the BGM:** Keep background music tucked well under dialogue (-12dB to -18dB) and only let it swell during transitions or the final sting.

### Character Consistency & Visual Anchors
* **Lock a "Character Bible" string:** Reuse the exact same visual descriptor in every prompt (e.g., *"22-year-old South Indian man, messy black hair, orange polo shirt, blue jeans, 3D blocky cartoon style"*).
* **Maintain art style & rendering:** Explicitly specify the rendering style in every shot so one clip doesn't suddenly shift in lighting, texture, or proportions.
* **Prop continuity:** If a character is holding an item or wearing a cap in Shot 1, explicitly mention it in Shot 2 until it is removed on-screen.

### Acting, Micro-Expressions & Body Language
* **Avoid the "blank stare":** Prompt for specific eye movements—side-eye, rapid blinking, squinting in suspicion, or widening in panic.
* **Use silhouette & posture:** Make the body sell the emotion even without audio (slumped shoulders for embarrassment, leaning forward for an argument, crossed arms for defensiveness).
* **Secondary motion:** Include small beats like a twitching eyebrow, a nervous gulp, or a slight head tilt during pauses to keep characters feeling alive.

### Vertical Framing & UI Safe Zones (9:16)
* **Protect the bottom 20% and right 15%:** Keep faces, visual gags, and floating text away from the bottom area (captions/descriptions) and right edge (like/comment/share icons).
* **Plan for subtitles:** Leave clean negative space in the lower-middle third for captions so they never cover a character's mouth or a key prop.
* **Center-top focal point:** Frame characters slightly higher so their eyes sit in the upper third of the screen.

### Lighting & Color Shifts
* **Keep baseline lighting consistent:** If the main scene has warm afternoon light coming from the left, maintain that direction across shot-reverse-shot cuts.
* **Break the lighting for gags:** Drop the background into dark shadow with a single harsh overhead spotlight for dramatic realizations, or shift to a cool/desaturated tint for flashbacks and nightmares.

### Lip-Sync & Dialogue Clarity
* **Keep mouth shapes readable:** Avoid extreme side profiles during fast dialogue. Three-quarter (`3/4`) views work best for clear lip-sync.
* **Clean pauses:** During silence or breaths, ensure the character's mouth actually closes instead of hovering slightly open.