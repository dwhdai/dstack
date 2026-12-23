# Building the film

The project is one HTML page that HyperFrames plays frame by frame and records. GSAP does the animation. HyperFrames has its own docs: `npx hyperframes docs <topic>`, and the `AGENTS.md` in each project.

## Contents

- How the page is laid out
- Shots and timing
- Cues: one list for picture and sound
- The helpers in `film.js`
- Formats
- Fonts and assets
- Mistakes that cost time

## How the page is laid out

| Part of `index.html` | What it holds |
|---|---|
| `:root` | palette and fonts |
| `html[data-resolution=...]` | canvas, padding and type sizes per format |
| `<section class="clip">` | one per shot, in playing order |
| `<script id="cues">` | every moment that has a sound |
| last `<script>` | one `shot(...)` block per shot |

## Shots and timing

Write each shot's animation in its own time, where 0 is the start of that shot. `film.js` places it at the section's `data-start`. That way a new shot in the middle doesn't mean rewriting every number after it.

You set `data-duration`. `retime.py` works out each `data-start` and the total. To let a shot start before the last one ends, for a crossfade, put `data-overlap="0.3"` on it.

To add a shot: add its `<section>` with any `data-start`, add its `shot("id", (t, len) => {...})`, then run `retime.py`.

`retime.py --seconds 30` fits the shots to a new total. When the film gets longer, shots marked `data-stretch="no"` (the hook, bridge and end card) keep their length and the others take the extra time. It doesn't move what happens inside a shot, so a stretched one ends in a long hold and a squeezed one can cut off its last action. Go through each shot afterwards.

## Cues: one list for picture and sound

```json
{ "id": "tap-fern", "shot": "demo", "at": 2.2, "sound": "tap" }
```

Animate with `at("tap-fern")` instead of typing 2.2 again. `make_sfx.py` reads the same list, so sound and picture can't drift apart. Sounds: `key`, `tap`, `pop`, `thud`, `boom`, `whoosh`, `chime`. `"gain": 0.5` makes one quieter.

For music, add a second `<audio id="music" class="clip" ...>` with `data-volume` around 0.3. Use only a track the person has the rights to.

## The helpers in `film.js`

| Helper | Use |
|---|---|
| `words(t, sel, start)` | words drop in one by one |
| `rise(t, sel, start)` | a line, card or button arrives |
| `stamp(t, sel, start, tilt)` | the punchline lands |
| `drift(t, sel, len)` | slow zoom for the whole shot |
| `type(t, sel, text, start, step)` | typed text; returns when it finishes |
| `caption(t, hostSel, text, from, to)` | one demo caption |
| `press(t, dotSel, targetSel, time)` | a tap; the dot is a child of the target |

They are starting points. Write plain GSAP wherever a shot needs its own move.

## Formats

`new_video.py` sets the canvas. The type sizes and the padding follow from `data-resolution`, so use the `xl`, `l`, `m` and `s` classes instead of pixel sizes.

For a tall video:

- Stack things. Side-by-side layouts from desktop don't survive.
- A phone app can fill most of the frame, so the phone's edge becomes the frame of the demo.
- Nothing that has to be read goes under about 36 px.
- With `--social`, `data-safe="social"` keeps words inside the box that TikTok, Reels and Shorts all leave clear: 120 to 780 px across and 288 to 1248 px down. The layout sits up and to the left on purpose. The phone's body may run past that box, but not the part being talked about.

## Fonts and assets

- HyperFrames supplies a set of common fonts by name, Inter and Archivo Black among them. For any other, Google Fonts included, put the file in `assets/fonts` and add an `@font-face`. The check reports `font_family_without_font_face` when one is missing, and the text would render in a fallback font.
- Check that the font's license allows use in a video. Apple's San Francisco has narrow terms, so use Inter for iOS interfaces unless the person says otherwise.
- GSAP is free to use but not open source, so `new_video.py` downloads it into each project. Don't commit it to this skill.
- Keep everything else local. A file that loads from the network during a render can be missing from some frames.

## Mistakes that cost time

- **Anything random or clock-based.** Frames are rendered out of order, so no `Math.random()`, `Date.now()`, CSS animations or `setTimeout`. All movement goes on the timeline.
- **A paused shot timeline.** Only the main timeline is paused. `shot()` handles this.
- **Two `fromTo` calls on the same property of one element.** The second one's starting values apply at load. Add `immediateRender: false` to it.
- **Swapping text by changing `textContent` in a callback.** It breaks when frames are rendered out of order. Stack the versions and switch their opacity with `t.set`. A number that counts up can use `onUpdate`, because that runs for every frame.
- **Swapped text flagged as `content_overlap`.** Put `data-layout-allow-overlap` on the element that holds the versions.
- **Text dimmed behind a punchline.** It reads as clutter and fails the contrast check. Take it off screen.
- **A caption and the thing it describes fighting for the same space.** Keep the caption band empty in every shot of the demo.
- **Judging motion from stills.** Snapshot a transition at three or four close times (`--at 6.9,7.0,7.1,7.2`), or render that part alone with `render --start 6 --end 9`.

HyperFrames sends anonymous usage data. `HYPERFRAMES_NO_TELEMETRY=1` turns it off.
