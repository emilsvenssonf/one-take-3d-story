# The "what if" explainer

Measured on the reference (27.3 s, 24 fps): 6 shots of 2.8-5.3 s with hard cuts, ~70 words at 160 a minute, no captions, no music, clean voice over a
quiet helicopter, real silence when time slows, one gunshot and one impact. Bright real-world light, endless plain ground, one shiny hero object.

## Script shape (65-80 words)
Question with the action already happening (0-2.4) -> the surprising number (to 8) -> make it bigger, slow motion (to 12.5) -> "surprisingly...", the event
(to 17.5) -> why, cutaway (to 21.8) -> "but that does not mean...", calm end shot (to 27). Check every fact and keep the sources.

## Shot list that works
| Shot | Camera | Cut |
|---|---|---|
| 1 Action | behind the person, looking up; follow the small thing in flight, roll from under it to above it | about .45 s after the next sentence starts |
| 2 Number | level side view, slow rise, the 3D number climbs with it | on the last word |
| 3 Slow motion | high three-quarter view, slow push in; speed drops, part lights up green on its word | |
| 4 Event | wide and low with the person small in the corner, fly in to a close side view, hit, hold on the damage | |
| 5 Why | close-up, the skin burns back and shows the inside | |
| 6 Calm | high view, sink to eye level while the object lands | end .4 s after the last word |

Keep the hero at the same height in the frame over a cut, always move the camera, and put the horizon where the reference has it: that alone sells the match.

## Fast version (use this unless the user wants the calm one)
Same story at ~24 s with about 18 shots, none over 2 s except one or two that travel (2.5 s at most). Finished film: `example-explainer-fast/`.
- **Every sentence starts on a hard cut**, .05 s before its first word: `T('word') - .05`, never after it. A sentence over 1.5 s gets a second or third shot, on the word that brings the next thing.
- **Every shot has its own event** you can name in five words ("dives at the ground, pulls up"). "The camera moves around it" is not an event. Write the table (words, event, camera, sound) before building.
- **One action is one shot.** Gun, bullet, hit: the camera flies along without a cut (`FLY(t)` from the muzzle to the target, camera keys as functions of it). A number that counts up is one shot too: steps of 20, about .17 s each, landing on the spoken word. Cutting inside an action feels rushed.
- **Hands must really hold things.** Animating prop and hands apart leaves the prop floating between the palms. Use `grip()` for anything held with one or two hands, then render a close-up from the front, both sides and behind before the real render: from far away a bad grip hides in the contact sheet, on a phone it does not. No blinking in a shot under a second.
- **Show what will be hit from the first frame of the shot.** Aim point, moving part and bullet all in the picture, closing in on each other: camera on the outer side, looking between them. A part that enters in the last .2 s looks like a miss. Compute the target from the moving part (blade angle at the hit), never by eye.
- Taking things apart: slide the shell off and leave the inside still. A core pulled out while it turns cuts through its shell.
- Never stretch the voice to a reference's timing: that puts dead air in. Raw take -> `voice.py tight` -> `words`.
- Change size and direction at each cut: wide after close, from below after from above, slow motion after fast.
- One function `heli_at(t)` that returns place and angle per shot number is easier to steer than keyframes; same for the rotor angle.
- `qa.py` checks it by itself when shots average 2.5 s or less: longest shot, longest pause, and that each sentence has its cut. A shot that moves under ~3 grey levels a frame on the draft looks frozen: restage it.
- Sound: recorded files in `sfx/`; rotor bed at .20-.25, taken away in slow motion; gunshot, hit, slam at .9-1.0; ticks and pops at .4-.5.

## Tools (`blender/world.py`)
- The default sky and ground come with `setup.py`. Others: `python -I SKILL/scripts/polyhaven.py get NAME --to ~/.cache/one-take-3d-story/lib/NAME --res 4k` (CC0).
- `sky(hdri, sun_az=, sat=, gamma=, tint=)`: lights the scene and turns the picture so the sun stands at `sun_az`. A second lamp is not needed.
  `ground(asset, size=, relief=, tint=, val=, haze=)`: endless, no visible tiling, haze at the horizon.
- Modelling: `loft(name, rings, m)` with `oval(c, a, b, k=)` for bodies, booms and fairings; `plate2(name, outline, thickness, m)` for fins;
  `lathe`, `tube`, `box` from the kit; `group(name, objs)`. A shell with windows: paint a side-view plan (glass, stripe, seam) and project it, as the example does.
  Silver parts, seams, bolts, struts and an interior behind the glass make it look real more than polygons do.
- Time: `bake(obj, fn, t0, t1)` for flight paths, `step(socket or obj, path, [(t, v)], linear=)` for switches and ramps, `spin(obj, axis, [(t, rpm), (t, rpm, angle)], END)`,
  `show(obj, t0, t1)`, `light_mat(..., soft=True)` for flash and smoke.
- Camera: `cam = film_camera(); shots(cam, [(cut, [(t, pos, look, dict(fov=, roll=, fstop=)), ...]), ...], END)`. `pos` and `look` may be functions of `t`, to ride with a bullet.
- Sound: `cues(END, hits=[(t, 'gunshot|zip|crack|thud|boom|pop')], rotor=[(t0, t1, beats per second, loudness)])`.

## Traps
- Skin through a shirt when the arms move: a DISPLACE modifier (mid_level 0, strength .016) on `NAME_wear2`, see `example-explainer-fast`. Check people at full size, the small sheet hides it.
- A camera on a blade or wheel looks IN along it, with the machine behind; looking out shows only blurred ground.
- What must stay in view during a whip (the hero after a gunshot) needs its own look key: a camera that follows the arm ends in empty sky.
- Say and show the same thing: "punches right through" is a hole, not a blade torn off.
- Things may change between shots: height, angle, size, colour. Viewers never notice, and it is how a thin blade becomes readable. Use `step` on the cut.
- A new shape key starts at 0: set it. Parts that stay hidden still need `show()`.
- Motion blur draws the fast rotor by itself (`spin` sets the extra steps). Do not model a blur disc.
- Text over sky: `font='<builtin>'`, light grey-blue, `depth=.05`.
- A flash with a hard edge looks like a cartoon star: strength 5 with `soft=True`, and let `glow` in style.json do the rest.
- **Stiff motion** passes every number in `qa.py`, so look for it yourself: put strips of every 5th frame of the reference and yours above each other, shot by shot. What made the first version stiff:
  - the camera stood still at each cut (`shots()` now keeps it moving; add `roll` of 2-6 degrees in fast moves and `jolts=[(t, degrees)]` on shots and impacts);
  - the hero hung frozen in the air: use `hover(obj, t0, t1, at, rot, amp, pivot)` for anything that flies, and give a landing a lean, a nose-up flare and a turn of the tail;
  - nothing passed close to the lens: let a big part (a blade, a wing) sweep past the camera while it flies in;
  - the followed thing was nailed to the middle: let it drift by 5-10 % of the picture;
  - no kick: a gun jumps back and up in .05 s and settles in .3 s, and what is hit shudders.
- People are the slow part (1.5 s of a 1.9 s frame): keep them to one or two shots. Everything else draws in about 0.4 s. Fewer samples save almost nothing.
- Hidden inner parts must appear after the skin opens, not with the cut: look at the frames before the opening too.
- Start with `for o in list(sc.objects): bpy.data.objects.remove(o)`, or the default cube stands in your desert.
