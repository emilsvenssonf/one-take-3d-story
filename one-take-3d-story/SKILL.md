---
name: one-take-3d-story
description: Make vertical 3D Shorts on this computer, all in code Claude writes and runs (no Blender), in three formats. STORY - a ~30 s first-person social disaster told as one continuous camera take with big-faced 3D people, whip moves on the words and white captions. FAST STORY - the same kind of story at ~21 s with a new shot on every sentence, none over 2 s, recorded sound effects. EXPLAINER - a ~25 s "what if" film cut from up to 20 realistic outdoor shots (slow motion, cutaway, numbers). Also measures any linked Short and rebuilds its format shot by shot. Use this skill whenever the user wants a 3D story Short, storytime animation, one-take 3D video, plot-twist story, "what if" or "what happens when" 3D explainer, says "like that Short with the ring / the helicopter", or links a Short in one of these looks and asks to recreate it - even if they only give a topic. Not for flat cartoon shorts (cartoon-3d-short, scary-3d-short, drama-3d-short) or quick three.js explainers (anim-zach-d-films).
---

# 3D story and what-if Shorts

You write a small Python script that describes a real 3D scene, and let the words of the voice time every move. A hidden Chrome or Edge window draws it
(three.js, on the graphics card); no 3D program is involved. The kit carries the look, the speed and the
checks, so your effort goes into idea, modelling, acting and framing.

Paths: `SKILL` = this folder, `PROJECT` = a new folder per video. On a Mac, `python` is `python3`.

| Format | Read | Start from | `PROJECT/style.json` |
|---|---|---|---|
| STORY: people, one room, one take | `references/STORY.md`, `STYLE.md`, `KIT.md` | `example/` | none needed |
| FAST STORY: a new shot on every sentence | the same three, and "Fast cut" in `STORY.md` | `example-fast/` | none needed |
| EXPLAINER: one question outdoors, a new shot on every sentence (calm version: 5-7 shots) | `references/EXPLAINER.md`, `KIT.md` (Time, People) | `example-explainer-fast/`, calm: `example-explainer/` | `{"format": "explainer", "fps": 24, "glow": 0.5}` |

## Rules
- **Original work.** Copy the grammar (shot types, pace, light, sound), never a channel's words, characters, logo or name. When the user asks to
  rebuild an exact Short, do it as a test: own wording, own models, no names. Say plainly that a near copy is for practice, not for posting.
- **Ask before spending.** Voice, music and effects have free versions here. A better voice from Everygen (or another paid service) costs
  credits: name the price, ask once, wait. Never use an AI video generator for the picture.
- **Look at the pictures.** Numbers cannot see a hand inside a box. After every scene change, render stills and look at them.
- A check that did not run is reported as NOT RUN.

## Steps
0. **Reference given?** `python SKILL/scripts/study.py ref.mp4 OUTDIR` prints words, cuts, moves and frame rate, and writes `holds.png`. Then look at every
   shot closely (`ffmpeg -ss A -t B -vf fps=8,scale=150:-1,tile=13x1`), and write per shot: start, subject size and place in the frame, height of
   the horizon, camera move, what happens on which word. This table is what you build.
1. **Setup** (first time): `python SKILL/scripts/setup.py --check`; if something is missing, tell the user it downloads about 1.2 GB of free (CC0)
   characters, props, skies, ground and three.js, then run it without `--check`.
2. **Script** to `PROJECT/script.txt`. Offer three ideas unless the user gave one. **The user approves the script** before you build.
   To put lines at fixed seconds, start each with `[2.36] `.
3. **Voice.** `voice.py draft PROJECT` makes a free robotic draft; for the final, ask about a real voice and save it as `PROJECT/voice/voice.wav`. Then
   `voice.py words PROJECT` (with `[seconds]` in the script: `voice.py fit PROJECT take.wav` instead). A new voice means: `words` again, build again. `T('word')` re-times the scene by itself.
   Fast story: `voice.py tight PROJECT` after the voice cuts every pause to about 0.2 s and does `words` too. Do not run it twice or on a fitted voice.
   **Sound effects:** put recordings in `PROJECT/sfx/NAME.mp3|wav|ogg` and use NAME in `hits`. CC0 ones: Freesound search with its CC0 filter; open each sound's page to confirm.
4. **Scene.** Copy the example of your format to `PROJECT/scene.py` and change it. Build: `build.py PROJECT`. Fix every `WARN` over 0.05 m.
5. **Stills.** `build.py PROJECT --stills 0.5,2,4,...`: one per hold or shot start and end, 10-20 at once (about 15 s, plus 10-25 s for the build). Compare with the reference table, fix all
   you see in one go, repeat. Three or four rounds are normal. Look for: the twist visible before its word, camera inside something, hands through
   props, the subject cut off, the key thing under the captions (y 72-81 %).
6. **Polish, before the user sees anything.** Once the stills are correct, tell yourself: **"Make the visuals look better."** A first version that
   only works is too plain. Look at each still as a picture and improve the weakest things in it: materials (wear, gloss, texture), light and
   shadow, small real-world details on the main objects, a fuller background, colour, framing. Keep the story, timing and format look. Build, render the same
   stills again, compare, and keep only what looks better. Do this without asking or showing the plain version; two rounds at most.
7. **Approval.** Show the user the polished stills. **They approve before the long render.**
8. **Render** in the background: `render.py PROJECT`. It draws every 8th frame first: **open `out/preview.png` as soon as the log names it** (after about an eighth
   of the time) and stop your own render if something is wrong. RTX 5080: explainer
   about 1.5 minutes, story with six people about 5. It can be stopped and started again.
9. **Finish**, one command, about a minute: `finish.py PROJECT [--ref ref.mp4]`. Sound, video, captions, checks, phone copy. `FAIL` must be fixed, `look` must be
   judged. Open `out/qa_sheet.png`, and with `--ref` also `out/compare.png`.
10. **Deliver** `out/final.mp4` (and `out/clean.mp4`, no captions). Say which voice was used, what differs from the reference, what was not checked.

**Change one moment later:** edit the scene, `build.py`, then `render.py PROJECT --redo 2.8,8.0` (seconds) and `finish.py`. Only those frames are drawn again.

## Files
| Need | File |
|---|---|
| Story look in numbers / story shape | `references/STYLE.md` / `references/STORY.md` |
| Explainer: look, shot list, tools, traps | `references/EXPLAINER.md` |
| People, props, time, one-take camera | `references/KIT.md` |
| Finished scenes | `example/`, `example-fast/`, `example-explainer-fast/`, `example-explainer/` |
