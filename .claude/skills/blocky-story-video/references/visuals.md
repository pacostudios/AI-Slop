# Picture: characters, places, camera, acting, details

## Before the shots

1. **Characters.** Recognisable as a black shape: one strong colour, one thing on the head or in the hand, one habit. Use the same clothes, colours, voice number and caption colour in every part.
2. **Places.** Two or three for a minute. One must be something the viewer has never seen (a school on legs).
3. Draw both as still pictures and show them before writing shots.

Settings that give the current look (top of `story.json`):

```json
"look": "studio", "sets": true, "sound": "wide", "captions": "word", "captionY": 0.73,
"film": {"samples": 8, "shutter": 0.15}
```

`film` adds cloth texture, contact shadows, a sky that lights the scene, warm skin, dust and motion blur. If fast things turn to mush, lower `shutter`. If the picture turns grey, lower `"air"`.

A story with its own world gets its own file, `app/web/<series>.js`, and `"series": "<series>"`. Copy the structure of `school.js` or `santa.js`. After changing `engine.js` or `studio.js`, look at a few pictures of an older story too, because all stories share them.

## Camera

A new shot about every 1.3 seconds (40 to 47 in a minute), and the camera always moves a little. Use `"cam": "wide"` and `"steady": 1`.

| Moment | dist | height | look | fov | Movement |
|---|---|---|---|---|---|
| Talking | 13 to 15 | 4.8 | 4.4 | 40 to 42 | push 0.14 |
| Strong feeling, face | 10.5 to 12 | 4.9 | 4.5 | 36 to 40 | push 0.2 |
| Threat, from below | 14 to 19 | 1.6 to 2.6 | 5.4 | 42 to 44 | push 0.25, kick, shake 1 |
| Showing a place | 24 to 34 | 3 to 9 | 6 to 9 | 46 to 50 | rise 4 or orbit 12 |

- Crash zoom (`"zoom": 0.7`) only for shock, three to six times. Shake and kick for hits and shouts.
- Never two shots after each other from the same side and distance.
- Look at the **last** picture of every close-up too. The camera has moved in by then, and may show a chest or cut off the head.
- Behind the people: something at two or three depths (a crowd, a prop, a wall), not empty ground.
- Eyes in the upper third. The bottom fifth and the right edge belong to the app's buttons.
- With a drop, cut exactly on the beat: seconds per beat = 60 / speed of the tune.

Writing times in seconds is easier than in fractions of a line. `notes/tools/reel.py` does the conversion, and `notes/tools/santa.py` is a complete example. Save the words in one place and let the film script write `story.json`.

## Acting

- New face or pose in every shot. Nobody just stands.
- After a joke, half a second of silent side-eye (`left`, `right`, `squint`).
- Whoever is hit, laughed at or surprised gets a shot.
- In a shot longer than a second the face changes once more, on the word that causes it.
- Who walks really travels over the ground, and the camera goes along.
- Hide people with `"show": false` when they are not in the shot, and show them again on purpose. Forgotten people in the background are the most common mistake.

## Details people rewatch for

- The world remembers: burnt stays black, shaken stays crooked, a bitten thing stays bitten.
- Somebody in the background has their own tiny story.
- Signs, boards and number plates carry a joke. Look at them once at full size.
- One clue is visible before it matters.
