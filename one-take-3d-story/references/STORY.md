# The story

One small social moment that looks like a disaster and turns out to be the opposite. 85-95 words, about 30 seconds.

| Beat | Share | Job |
|---|---|---|
| 1. Mid-action hook | 0-10 % | First sentence is the worst moment, already happening, said in first person. No hello, no setup. |
| 2. It gets worse | 10-40 % | The room reacts. The narrator is embarrassed. One physical thing she does with a prop. |
| 3. The odd one | 30-45 % | One person is strangely calm or amused. The viewer asks why. |
| 4. Twist | 45-55 % | "Then..." or "But suddenly...": the other person does something that does not fit. |
| 5. Reveal | 55-75 % | An object that can be read or recognised in one second. Say it one detail at a time and hold the key word to the end. |
| 6. Reaction | 75-85 % | Everyone knew. One line explains it. |
| 7. Epilogue | last 10-15 % | Hard cut, "Now, ...": a small funny consequence that points back to beat 1, so the loop feels natural. |

## Rules
- Every sentence shows something a camera can see. Cut thoughts and explanations.
- At most 3 speaking-size roles plus one person in the background, 1 main set plus 1 small epilogue set, 2-3 props that matter.
- Short words. Sentences under 16 words. Each sentence starts a new picture.
- The object of the twist must be visible or hidden in frame from the start, so a rewatch pays off.
- Family friendly, no real people, no brands.

## Three checks before anything is built
1. Would you tell this to a friend in one sentence, and would they ask "and then?"
2. Is the reveal a picture, not an explanation?
3. Is it ours? Not the plot, lines, characters or set of a video someone already made. Search the premise if unsure.

## Worked example (`example/`)
"My boss dropped a cardboard box on my desk and told me to pack my things. The whole office went silent. I put my mug in the box,
trying not to cry, while my best friend just stood there, grinning at me. Then my boss reached into the box and pulled out a door sign.
It had my name on it, and under it, one word. Manager. They had planned the whole thing for a week. Now, I have my own office, but I
still panic every time I see a cardboard box."

## Fast cut (example-fast/)
The same beats, but every sentence is a new picture. Measured on the example: 79 words, 21.8 s, 21 shots, 0.6-1.7 s each.
- 13-15 sentences of 3-8 words, one thing you can SEE in each. Two shots when a sentence is longer than about 1.6 s: cut on its key word.
- Cut 0.05 s before the first word: `S5 = round((T('he', 2) - .05) * FPS) / FPS`. Every hold gets `cut=True` and a `to=`, so the camera already moves on its first frame.
- Neighbouring shots must differ in size, height or side: close-up, low angle, over the shoulder, from inside the prop, wide.
- Something must happen inside each shot (a lid flips, a hand grabs). A pose for the new shot has `dur=1/FPS` at the cut. A walk ends one frame before a cut.
- Two or three small sets far apart in one file are cheap: people in another set are switched off by themselves.
- `sc['whoosh'] = []` before `cues()`: a whoosh on every cut is noise. Give sounds only to things that move in the picture.
- `qa.py` fails a missing cut or a shot over 2 s, and marks a pause over 0.45 s.
