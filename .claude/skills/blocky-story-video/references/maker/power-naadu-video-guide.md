# Power Naadu video guide

The recipe for every new video. It is taken from **Kochi Part 1** (`stories/25-kochi-power-1`), the first video in this style that came out right.
Scene ideas and theory: `animation_prompt_checklist_guide.md`. Every option of `story.json`: `HOW TO WRITE A STORY.txt`.

## 1. The numbers to hit

**Length: about 1 minute, never over 1:30.** The videos under 1:30, and most of all those around 1 minute, get the best reach on our channels (seen by the channel owner, December 2026).

| What | Target (1 minute) | Amma's slipper, short | Kochi Part 1 (older, long) |
|---|---|---|---|
| Length | 0:50 to 1:05 with the end card | about 1:00 | 1:46 |
| End card | 2 seconds, 3 when a next part follows | 2.2 | 3.2 |
| Lines | 20 to 25, most of them 2 to 7 words | 24 | 34 |
| Camera shots | one new shot about every 1.3 seconds | 47 | 70 |
| Shots per line | 1 to 3, up to 5 in the biggest moment | 2 | 2.1 |
| Music stops | 4 to 6, only before a joke or a scare | more, the GPS voice needs silence | 4 |
| Full-screen lists | 1, never longer than 3 rows | 1 | 2 |
| Hashtags | 5 at most | 5 | 5 |

### How to cut a story to one minute

1. One idea, one place where it goes wrong, one twist. A second subplot goes into the next video.
2. The rule is told once, in one line. The viewer sees the rest.
3. Take out every line that says what the picture already shows.
4. Pauses: 0.1 to 0.3 normal, 0.5 after a joke, at most 1.3 for the biggest reveal.
5. Take out whole lines. Do not make the voices faster.

A story that really needs more time becomes two parts of one minute.

## 2. The shape of a story

The times below are for a long video. For one minute: hook 0 to 6 seconds, rule until 10, trouble until 20, chase until 40, the way out until 48, twist and end card until 60.

1. **Hook, 0 to 8 seconds.** Start in the middle of the fight or the worst moment. The hero says the problem, then promises something big: "this same power will make the whole college tremble".
2. **Rules, 8 to 25 seconds.** Tell a new viewer everything they need. Say it over moving pictures, or show it as a list.
3. **A small thing to remember.** Hide the clue early and point at it ("remember this!").
4. **The people.** One clear picture, a name on the screen and one line of character for each.
5. **The build-up.** Things go well for everyone else. Each turn is quicker than the one before.
6. **The fall.** Music stops, silence, the reveal, the reaction, the laugh.
7. **The turn.** One person does not laugh. Something is wrong.
8. **The ending.** The early clue comes back, the last line changes what we thought we knew, and the end card asks for the next part.

**Outro of every part that has a next part:** "for the next part, like and follow", for example `"title": "ഭാഗം 2 കാണണോ?", "note": "ഭാഗം 2-ന് ലൈക്ക് + ഫോളോ!"`, 3 seconds. The last part does not promise another one.

In a series, every new part also needs: a hook that works **without** seeing the last part, a recap of one or two lines, one new thing about the power, one joke that comes back from an earlier part, and a bigger ending than the last one.

## 3. Writing the lines

- The hero tells the story to a friend, and the others talk in the scene. Mix the two.
- Real spoken Malayalam, short, with "അയ്യോ!", "ഛേ!", small questions and commas for breathing.
- One idea in one line. If a line has two ideas, make it two lines.
- Every line gets a feeling: `"tone": ["emotion:fear", "prosody:expressive_high"]`. Whisper for secrets, shout only for real shouts.
- Letters are written for the voice in `say`: "എസ് ടയർ", "എഫ് ടയർ".
- `pause` after a normal line 0.1 to 0.2, after a joke 0.45 to 0.7, after a big reveal 1 to 4 (with things happening in it).
- Jokes come from Kerala life: the traffic block, tea, current cuts, assignments. No religion, no politics, no real people.

## 4. Camera

All shots use `"cam": "wide"` with these numbers and `"steady": 1`. The camera **always** moves a little.

| Moment | dist | height | look | fov | Movement |
|---|---|---|---|---|---|
| Talking | 13 to 15 | 4.8 | 4.4 | 40 to 42 | push 0.14, slide 1 or orbit 10 |
| Strong feeling, face | 10.5 to 12 | 4.9 | 4.5 | 36 to 40 | push 0.2 |
| Power or threat, from below | 14 to 19 | 1.6 to 2.6 | 5.4 | 42 to 44 | push 0.2 to 0.3, kick, shake 1 |
| Showing a place | 24 to 34 | 3 to 9 | 6 to 9 | 46 to 50 | rise 4, or orbit 12 |
| Two people arguing | over the shoulder, 5 to 6 behind the listener | 5.3 | 4.3 | 40 to 46 | push 0.12, then the other side |
| Tiny thing (Kuttappan) | 5 to 6 | 0.9 to 1.1 | 0.8 | 40 to 46 | base = its height |

- **Crash zoom** `"zoom": 0.7`: only for shock. Three to six in a video.
- **Lean** 8 and `"memory": 1`: flashback. **Roll** 4 to 5: something is wrong.
- **Shake** and **kick**: shouts, hits, powers. Not in calm lines.
- Never two shots from the same side and distance after each other.
- Eyes sit in the upper third. Keep faces and lists away from the bottom 20% and the right 15%.

## 5. Acting

- Change the face or the pose in every shot. Nobody stands and stares.
- After a joke, hold a silent reaction for about half a second: `left`, `right` (side-eye) or `squint`.
- Everyone who is hurt, laughed at or surprised gets their own shot.
- Poses: `slump` sad, `rage` angry, `proud` full of himself, `scared`, `shock`, `sulk` on the floor, `point` at somebody.

### Small details (every video)

- The world remembers: what burns leaves a black ring and smoke, what shakes stays crooked in all later shots.
- Somebody in the background does something: the students get scared, one calm person drinks tea while everyone runs.
- Marks stay on people (bites, plaster, no bag) until the story removes them.
- Every hit has three layers of sound: the hit itself, something low (`boom`, `rumble`) and a reaction (`gasp`, `crowd`).
- Look at small things at full size once. If it looks like something else, build it again.

## 6. Sound

- Two sounds for every joke: a real one and a funny one (`slap` + `ding`, `gasp` + `pop`, `down` + `scratch`).
- **The music follows the emotion of the story.** Decide the main feeling first, then pick the tune with `"tune"` at the top of `story.json`:

| The story feels | Tune |
|---|---|
| funny, sneaking, a silly plan | `"tune": "tiptoe"` |
| a chase, chaos, a street fight that is a joke | `"tune": "street"` |
| happy, sunny, friends, a sweet ending | `"tune": "ukulele"` |
| epic: a giant, a big fight, a hero moment | `"tune": "phonk"` (heavy, with the HUS HUS HUS shout) |
| dark, mysterious, a power with a price (Kochi series) | no `"tune"`, the usual `bgm.mp3` |

  If no tune fits (sad, scary, heroic), make a new one before the video is drawn (`Documentation/tunes.py` in the studio folder). Never put the dark tune under a comedy.
- Stop the music before a big moment with `"hush": [0, 1]`. Silence is part of the joke.
- `boom` only for real turns, `heart` for fear, `whoosh` for quick moves.
- The hall echoes, the street has horns, flashbacks sound far away. This works by itself with `"sound": "wide"`.
- Credit line that must stay in the post text: "This audio was created with Boson AI's Higgs Audio - https://www.boson.ai/higgs-audio"

## 7. Settings for the top of story.json

```json
"look": "studio", "sets": true, "sound": "wide", "captions": "word", "captionY": 0.73,
"music": {"volume": 0}, "voice": {"style": "talk", "seed": 7, "tempo": 1.0, "gap": 0.12},
"outro": {"title": "ഭാഗം 2 കാണണോ?", "note": "ഭാഗം 2-ന് ലൈക്ക് + ഫോളോ!", "len": 3.2}
```

For the film look (section 8) also `"film": {"samples": 8, "shutter": 0.15}`.

For the Kochi series also `"series": "power"`. Copy the characters from the last part and do not change them: same clothes, colours, voice numbers and caption colours.

## 8. The film look (every new video)

One line at the top of `story.json` turns everything on: `"film": {"samples": 8, "shutter": 0.15}`.
First used in `27-kochi-power-3-v2`, then in `10-amma-slipper`. Videos that are already posted keep their old look.

| Effect | What it does in the picture | Setting | Watch out for |
|---|---|---|---|
| Procedural noise | fine texture on cloth, hair and walls | `noise` | too strong looks like stone |
| Roughness map | uneven shine, so nothing looks like clean plastic | `noise` | dark metal gets darker, use a light colour |
| Ambient occlusion | soft dark where things touch | `ao` | dirty faces in close-ups |
| HDRI sky | a sky with clouds that also lights the scene | always on | nothing to download, it is made in code |
| Soft shadows | shadow edges are blurred | `soft` | |
| Subsurface scattering | warm red light inside the skin | `skin` | people who are too orange |
| Particles | dust floating in the light | `dust` | |
| Volumetric light | light hangs around lamps, fire and the moon | `air` | a grey, foggy picture |
| Motion blur | fast things blur | `shutter` | above 0.2 small fast things turn to mush |
| Film grain | very light, hides stripes in the sky | `grain` | |

- Every setting goes from 0 (off) to 1 (normal), for example `"film": {"samples": 8, "shutter": 0.15, "air": 0.5}`.
- `samples` = drawings mixed into one picture. 8 is normal, 4 is for a quick test, 12 for the smoothest blur.
- Drawing time at 8: about 6 minutes for a video of 1:45 on an RTX 3060.
- Look at close-ups, dark metal, wings, smoke and glowing things once at full size. They change the most.

## 9. Cover and post texts

- **Cover:** 1080 x 1920. The hero in front, one big strange thing beside him, the threat behind. Two big faces, no crowd.
- **Title on the cover:** two short lines, 2 to 4 words, white then yellow, and the part number in green near the bottom.
- Everything important stays in the middle 3:4 (between 240 and 1680 from the top), because the Instagram profile cuts off the rest.
- All parts of a series use the same layout. Look at it as small as a thumbnail before using it.
- **Caption:** the joke first, then a question for the comments, a "tag a friend", the next part, the credit line, 5 hashtags.
- **Hashtags for reels:** `#malayalamcomedy #malayalamreels #hushushus #inthistown #bloxmachan`
- **Hashtags for Shorts:** `#malayalamcomedy #malayalamshorts #hushushus #inthistown #bloxmachan`
- `#hushushus` and `#inthistown` are trending (27 December 2026): keep both in every reel and short. Swap one of the others when it fits the story, still 5 at most: `#malayalam` `#kerala` `#school` `#huss` `#robloxanimation`.
- **YouTube tag box:** always add `hus hus hus,huss,in this town,inthistown`. Full list: `notes/posts/tags.txt`.
- **YouTube title:** the surprise first, then the series name and the part number.

## 10. Checks before it is pushed

- [ ] The first 3 seconds make sense with the sound off
- [ ] A new viewer understands it without the last part
- [ ] Every shot was looked at as a still: nothing blocks a face, nobody stands inside somebody
- [ ] The last picture of every close-up still shows the whole face
- [ ] With the film look: faces are still easy to read, and fast things are still recognisable
- [ ] Captions do not cover a mouth or an important thing
- [ ] No arm goes through a body
- [ ] The tune fits the emotion of the story
- [ ] The music really is silent where it should be, and nothing is too loud
- [ ] Older stories still look and sound the same
- [ ] Live videos (VIDEO LIST.xlsx) were not touched

Then: push, the friend pulls, double-clicks `MAKE THIS VIDEO`, and we watch it once with the sound on before posting.
