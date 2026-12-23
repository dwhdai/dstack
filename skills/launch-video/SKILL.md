---
name: launch-video
description: Makes a short animated launch or promo video (MP4) for a product, app, website or feature, written as code with HyperFrames and rendered on this machine, with no filming or editing app. Use it whenever someone wants a launch video, promo, teaser, hype video, product demo clip, app walkthrough video, App Store style preview, Reel, TikTok or Short about something they built, or asks to redo, lengthen, shorten or reformat one made this way, even if they only say "make a video for my app". Takes the length, desktop, mobile or square format, audience, message and call to action. Not for cutting real footage, talking-head videos or slide decks.
---

# Launch video

Turn a product into a 15 to 60 second video: big type, the product's real interface rebuilt in HTML, one clear story, generated sound effects. The result is an MP4 plus a source folder that can be changed and rendered again.

What makes these work is less the animation than the script. People forgive plain motion. They don't forgive a video that moves on before they've read it, or that never says what the product is. So most of the care goes into steps 2 and 3, before any code.

## 1. Settle the brief

Take what the person already told you. Ask for what is missing in one message, with the defaults filled in so they can answer "go". Don't ask about anything the repo or the site answers.

| Input | Default | Why it matters |
|---|---|---|
| **Product** | none, ask | A URL, a repo or an app you can look at |
| **Format** | `desktop` 1920x1080 | `mobile` is 1080x1920, `square` is 1080x1080 |
| **Length** | 35 seconds | Decides how many demo steps fit |
| **Where it will be posted** | anywhere | TikTok, Reels and Shorts cover part of the frame (`--social`) |
| **The one thing to remember** | your proposal | Everything that doesn't serve it gets cut |
| **Who it's for** | people who have never heard of it | Decides what needs explaining |
| **Call to action** | name plus URL or store | The end card |
| **Sound** | effects, no music | Music needs a track they have the rights to |

"Mobile" can mean a tall video, a video of a phone app, or both. If it's an iOS or Android app, assume both. If it's a website, ask.

If they want two formats, agree on the script once, then make one project per format. A tall video is laid out again, not cropped from a wide one.

## 2. Learn the product

Use the product, or read its source closely, before writing a word about it.

- **Website:** open it, use the main feature, and take screenshots. `npx hyperframes capture <url>` saves the page's assets and screenshots.
- **Mobile app:** read the view code for layout, colors, fonts and copy. Take simulator screenshots where one is available (`xcrun simctl io booted screenshot shot.png`), or ask for a few.
- **Write down:** the exact palette, fonts, corner radii, button labels, the product's own tagline, and the shortest path through its main feature.

Use the product's own look and words. A video that looks like the product teaches people to recognize it.

## 3. Write the scenario and get a yes

Write the video out in text and show it before building. Changing a sentence here is free, and changing it after a render is not. Skip the approval only if they told you to go straight to the video.

The story that works by default:

1. **Hook** (about 2 s): one line, on screen from the first frame.
2. **Tension**: the problem as a little scene, not a description of one. A joke with a punchline is ideal.
3. **Bridge** (about 3 s): one card that says what the product is and why it answers that problem.
4. **Demo**: the product doing its main job, one caption per step.
5. **End card** (3 to 5 s): name, one line, call to action, where to get it.

| Length | Hook | Tension | Bridge | Demo | End | Demo steps |
|---|---|---|---|---|---|---|
| 15 s | 2 | 3 | 2 | 5.5 | 2.5 | 2 |
| 30 s | 2 | 7 | 3 | 14 | 4 | 4 to 5 |
| 45 s | 2.5 | 11 | 3 | 23 | 5.5 | 7 to 8 |
| 60 s | 2.5 | 14 | 4 | 33 | 6.5 | 9 to 10 |

Show them this:

```
<Product>, <length>, <format>
Hook      0-2 s     "<exact words>"
Tension   2-9 s     <what happens, with every line of text>
Bridge    9-12 s    "<exact words>"
Demo      12-26 s   1. <action> → <what changes>   caption: "<exact words>"
                    2. ...
End       26-30 s   <name>, "<line>", <button>, <URL>
Made up: <names, numbers, sample data, claims that aren't in the product>
```

What to hold it to:

- **Linger on what's worth it.** Too-fast cutting is the usual complaint. Spend the time on the punchline and the demo, and keep the hook and any title card short. When it doesn't fit, cut a step, never the reading time.
- **Anyone should follow it.** Choose sample content that a stranger understands, like a dinner invitation or a shopping list, not something only the product's experts would read. Jargon stays only when the audience shares it.
- **Connect the opening to the product.** Watch the join between tension and demo. If a newcomer would ask "so what is this?", the bridge isn't doing its job.
- **Every step must be true.** Do the demo in the real product, or trace it in the code, and check that each action does what its caption says. Someone will try it.
- **Say what you invented.** Sample data is fine. Fake testimonials, user counts, ratings or features the product lacks are not.

`references/shots.md` has patterns for each part. Read it when you plan the shots.

## 4. Build

You need Node 22.19 or later, FFmpeg and Python 3. From this skill's folder:

```bash
python3 scripts/new_video.py <folder> --format mobile --seconds 30          # add --social for TikTok, Reels, Shorts
```

That gives you a working film for a made-up product, already in the right format. Replace its copy, colors, fonts and shots with the approved scenario. Read `references/building.md` first: it covers how shots, timing, sound and fonts work, and the mistakes that cost time.

After changing shot lengths or cues, from the project folder:

```bash
python3 <skill>/scripts/retime.py index.html                         # sets every start time and the total
python3 <skill>/scripts/make_sfx.py index.html assets/audio/sfx.wav  # rebuilds the sound to match
```

## 5. Check it, then look at it

```bash
npm run check                                                # add: -- --safe-zone off, for a tall video that isn't for TikTok, Reels or Shorts
npx hyperframes@0.10.62 snapshot --at 0,1.5,4,8 --no-end     # stills and a contact sheet
```

Fix every error. Read the warnings: `line_unread`, `first_frame_empty`, `outside_safe_zone` and contrast are nearly always right. The two about splitting shots into sub-compositions can be ignored for a film this short.

Then open the stills yourself, at least two per shot plus one mid-transition. A pass doesn't mean it looks good. Look for:

- text that is small, clipped, crowded or colliding
- a caption that covers the thing it describes
- a caption that no longer matches what's on screen
- the first frame, which becomes the thumbnail
- for mobile, whether it reads at phone size: shrink a still to about 360 px wide and see

## 6. Render and hand over

```bash
npx hyperframes@0.10.62 render --output <product>-<seconds>s-<format>.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of compact <file>.mp4
```

Give them the MP4 and say where the source is. Tell them the length, what you made up, and that nothing was posted. Posting, `hyperframes share` and `hyperframes publish` put the video in front of other people, so do those only when asked.

## 7. Change it

Expect two or three rounds. Copy the project to a new folder for each cut and keep the earlier ones, because people often go back. If the feedback changes the story, show the new scenario before rebuilding. If it's a specific fix, just make it.
