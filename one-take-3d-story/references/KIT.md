# The kit

`scene.py` starts with `import os; exec(open(os.environ['KIT'], encoding='utf8').read())` and ends by saving `scene.blend`. Metres, seconds, degrees.
The room is centred on (0, 0): **-Y is the window/door side, +Y the back wall**. `face=0` looks toward -Y, `90` toward +X, `180` toward +Y.

## Time
`T('word')` = second the word starts, `T('word', 2)` its second use, `T('word', end=True)` its end. Hang every pose, prop and camera hold on
`T(...)`, never on typed numbers, so a new voice re-times the film.

## Set
- `room(w, d, h, at, wall, low, trim, floor, openings={'S': [(x, width, z0, z1, 'window'|'door'|'open')], 'E': ..., 'W': ...})`
- Light: `world(rot=, strength=)`, `sun(dir, power)`, `soft_ceiling(x, y, w, d, z, power)`, `window_light(pos, look, power=)`, `pendant(x, y)`,
  `string_lights(a, b, n)`, `look(exposure)`.
- Furniture: `desk, table_round, chair_wood, office_chair, art, laptop, mug, plate, carton, box, lathe, tube, text`. All set pieces have the same
  yaw rule as actors: a desk user at +Y sits with `face=0`.
- `lib('id', loc, rot, height)` puts a Poly Haven model from the cache, scaled to `height`. More models:
  `python -I scripts/polyhaven.py search models "vase"`, then `get ID --to ~/.cache/one-take-3d-story/lib/ID --res 1k`.
- The epilogue set is a second `room(...)` 16 m away in the same scene.

## People
`person(name, 'f'|'m', age=.5, race=, hair=, hair_color=, skin=, wear=[(asset, '#colour' or None), ...])` then `Actor(body, at=(x, y), face=, seat=None or .47)`.
- `wear` goes inner to outer: **shoes, trousers, top**. A wrong order lets trousers poke through the shirt.
- Hair that looks good on camera: `bangs, long, long2, short1..4, messy, afro`. `bob2` covers one eye. Ponytail and bun look bald from the
  front, but `bun` is right under a hat.
- Clothes known to work: `shoes01, shoes03, shoes04, toigo_wool_pants, cortu_cargo_pants, joepal_crude_t-shirt_female, elvs_crude_t-shirt_male,
  namuhekam_male_polo_shirt, male_elegantsuit01` (suit: colour `None`). A white shirt should be `#cfcbc4`, or it burns out.
- Coloured clothes render lighter than the hex: choose a darker one. Body shape: `weight=`, `muscle=`, `height=` (0-1), `targets={...}`.
- **Age limit:** `age=1.0` still looks about 60. Do not write a story that depends on someone looking 90, or on children under about 14.
- One strong colour per person, so the viewer knows who is who in a half-second whip.

## Acting
`actor.pose(t, dur, face=, look=, lean=, twist=, tilt=, arms= or l=, r=, at=, yaw=)`: **the move ARRIVES at `t` and starts `dur` earlier.** Call poses of one actor in time order.
- Faces: `neutral smile grin shock worry cry disgust angry stern think relief smug`. Go bigger than feels right.
- `look` = an actor, an object or `V((x, y, z))`. Eyes and head follow. Give every person a look target in every beat.
- Arms: `down lap table hips chin mouth cheek chest offer point stop shrug cheer crossed`, or a hand placed exactly:
  `dict(at=V(world wrist), fingers=V(dir), palm=V(dir), hand='flat|grip|pinch|point|fist|open|cup')`. A plain tuple is in the actor's own space
  (left, forward, up). `at` is the **wrist**: the fingertips are 18 cm further.
- `actor.walk(t0, t1, (x, y), yaw)`; carrying something: `swing=False`.
- `hold(obj, actor, 'l'|'r', t0, t1, drop=(x, y, z))` glues a prop to a hand, then drops it. `t0` = the `t` of the pose that puts the hand on the prop.
- `grip(actor, prop, t0, t1, r=dict(at=, fingers=, palm=), l=...)` is the other way round: the hands follow a prop that moves on its own (gun, steering wheel, rope). Values are in the prop's own space, `at` = the wrist. Call it after `finish_acting()`. It prints `OUT WARN grip` when a hand slips more than 5 mm (arm too short: move the actor closer). Hand shapes for it: `trigger` (index finger on its own) and `over` (second hand round the first).
  For a small prop, put it at `actor.palm('r', out=.028, along=.118)` (pinch) after that pose.
- `attach(obj, actor, 'head')` for hats and glasses; `actor.eyes()` is the point between the eyes, also good to aim the camera at.
- `show(obj, t0, t1)`: the prop exists only then. For things hidden in a box or pocket. A child prop (a flame on a candle) may have its own `show()`.
- A jump (the epilogue cut) is a pose with `dur=1/FPS` at the exact frame of the cut: `round(t * FPS) / FPS`.
- After the last pose and hold: `finish_acting(END)` (blinks, breathing, props into hands).

## Camera
```
cam = camera()
take(cam, [(t, pos, look, dict(to=drift end, look2=, roll=, focus=, whip=.42, via=, cut=True)), ...], END)
cues(END, tension=(a, b), joke=(a, b), warm=(a, b), hits=[(t, 'thud|pop|riser|sparkle|boom')])   # or (t, 'name of a file in PROJECT/sfx', loudness, seconds)
```
- One hold per spoken idea, 1-2.5 s, starting about 0.05 s before its word. 13-18 holds in 30 s.
- Wide lens: a face fills the frame at 0.6-0.8 m, an object at 0.35-0.5 m, everybody at 3 m. Closer than 0.3 m distorts.
- Camera height 1.2-1.45 m, aimed slightly down, so the ceiling fills the top third and faces sit at 35-50 % of the height, above the captions.
- Always `to=` a point 10-20 cm closer: a hold that stands still looks like a freeze.
- Whips fly in a straight line. If one passes through a head, use `via=`.
- `focus=` when the subject is not at the look point.
- Hats and raised hands block high shots: look at every still.
- `build.py` prints only lines that contain `OUT WARN` or `OUT end`; print your own checks that way.
- `cues()` also switches people off in frames where nobody sees them (`cull`), because one person costs 0.3-1.5 s per frame even off screen.
  If a reflection or long shadow of someone outside the picture goes missing, raise its `r`.
- `pos`, `look`, `to`, `look2` and `focus` in `take()` may be functions of t: the camera then chases a moving thing (the thrown box in `example-fast/`).
- `cues()` after `take()` or `shots()`: whooshes come from the camera moves, and it warns when the camera is inside a person.
