# ---------- outdoors and multi-shot "what if" explainers: exec'd after stage.py ----------
def sky(hdri='kloofendal_48d_partly_cloudy_puresky', sun_az=127, strength=1.0, sat=1.25, gamma=1.0, tint=(1, 1, 1)):
    """Sky picture that also lights the scene, with its sun as a real lamp. sun_az = compass angle the sun stands at (0 = +X, 90 = +Y): shadows fall the other way. Takes the largest file in the cache.
    sat, gamma and tint grade only what the camera sees, the light stays true. Returns how high the sun stands, in degrees."""
    f, w, h, d, E = _hdri(hdri); az = math.degrees(math.atan2(d.y, d.x)); el = math.asin(d.z); a = rad(sun_az); sc.world = dict(sky=url(f), w=w, h=h, rot=rad(az - sun_az), strength=strength, sat=sat, gamma=gamma, tint=tint)
    k = max(E); sun((-math.cos(el) * math.cos(a), -math.cos(el) * math.sin(a), -math.sin(el)), k * strength, tuple(E / k), .6); return math.degrees(el)
def ground(asset='mud_cracked_dry_riverbed_002', size=5.0, tint=(.8, .85, .88), sat=.25, relief=.5, haze=(.50, .66, .80), haze_at=700, extent=6000, val=1.0):
    """Endless flat ground to the horizon: one photo texture at two sizes (hides the tiling), deep relief, and haze that melts into the sky."""
    fs = glob.glob(f'{LIB}/{asset}/**/*.jpg', recursive=True); pick = lambda k: next(url(f) for f in fs if k in os.path.basename(f)); e = extent / 2
    return mesh('Ground', geo([(-e, -e, 0), (e, -e, 0), (e, e, 0), (-e, e, 0)], [(0, 1, 2, 3)]), Mat('Ground', col=tint, rough=.9, size=size, tex=dict(diff=pick('diff'), disp=pick('disp')), ground=dict(sat=sat, val=val, relief=relief, haze=haze, haze_at=haze_at)))

def smooth(xs, ys, x, ease=True):
    """Smooth curve through points (xs, ys): numbers or Vectors. ease = starts and stops gently (movement); False keeps the slope at the ends (shapes); .4 = softer ends that never stop (a camera)."""
    n = len(xs) - 1
    if n == 0: return ys[0]
    i = next((k for k in range(n) if x < xs[k + 1]), n - 1); d = lambda k: (ys[k + 1] - ys[k]) / (xs[k + 1] - xs[k])
    m = lambda k: d(min(k, n - 1)) * (1 - ease) if k in (0, n) else (d(k - 1) + d(k)) * .5
    h = xs[i + 1] - xs[i]; u = max(0, min(1, (x - xs[i]) / h)); return ys[i] * (2 * u ** 3 - 3 * u * u + 1) + m(i) * (h * (u ** 3 - 2 * u * u + u)) + ys[i + 1] * (3 * u * u - 2 * u ** 3) + m(i + 1) * (h * (u ** 3 - u * u))
def loft(name, rings, m, caps=True, smooth_=True, split=40):
    """Skin over rings of points (all rings the same count): bodies, wings, blades, fairings."""
    n = len(rings[0]); k = len(rings); q = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(k - 1) for i in range(n)]
    return mesh(name, geo([p for r in rings for p in r], q, [list(range(n))[::-1], list(range((k - 1) * n, k * n))] if caps else (), split=split if smooth_ else None), m)
def oval(c, a, b, n=48, k=2.0, axis='x'):
    """Ring round centre c, half sizes a (sideways) and b (up). k > 2 = squarer. axis = the direction the loft runs."""
    r = []
    for i in range(n):
        w = math.tau * i / n; s, q = math.sin(w), math.cos(w); u = a * math.copysign(abs(q) ** (2 / k), q); v = b * math.copysign(abs(s) ** (2 / k), s); r.append(V(c) + V({'x': (0, u, v), 'y': (u, 0, v), 'z': (u, v, 0)}[axis]))
    return r
def plate2(name, poly, th, m, plane='xz', at=0, bevel=.01):
    """Flat panel cut from an outline: fins, doors, signs."""
    f = (lambda p, d: (p[0], at + d, p[1])) if plane == 'xz' else (lambda p, d: (p[0], p[1], at + d)); P = np.array(poly, float); b = min(bevel, th * .45); h = th / 2
    if not b: return loft(name, [[f(p, d) for p in P] for d in (-h, h)], m, smooth_=False)
    e = np.roll(P, -1, 0) - P; n = np.stack([-e[:, 1], e[:, 0]], 1) / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-12) * np.sign((P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum()); c = n + np.roll(n, 1, 0); In = P + c / np.maximum((c * c).sum(1, keepdims=True) / 2, .4) * b   # the outline, b further in
    return loft(name, [[f(p, d) for p in r] for r, d in ((In, -h), (P, b - h), (P, h - b), (In, h))], m, smooth_=False)
def group(name, objs):
    e = empty(name)
    for o in objs:
        if o.parent is None: o.parent = e
    return e
def light_mat(name, col, strength=20, alpha=1, soft=False):
    """Glow. soft = fades to nothing at the outline (smoke, flash, halo)."""
    return Mat(name, col=hexc(col), unlit=True, emit=strength, alpha=alpha, soft=soft)

# ---------- time ----------
def bake(o, fn, t0, t1):
    """fn(t) -> dict(location=, rotation_euler=, scale=) from t0 to t1. For flying, falling, anything with its own path. Before and after it stands still. fn is also asked for times between frames, so it must depend on t alone."""
    t0, t1 = round(t0 * FPS) / FPS, round(t1 * FPS) / FPS; fn = functools.lru_cache(8)(fn)
    for k in fn(t0): o.ch.setdefault(k, Chan()).rule(t0, t1, lambda t, k=k: tuple(TYPES[k](fn(t)[k]))); setattr(o, k, fn(t1)[k])
def step(target, path, keys, linear=False):
    """Set a value at given seconds: step(obj_or_Value, 'energy', [(0, 0), (9.3, 1)]). Jumps, or ramps with linear=True."""
    for t, v in keys: target.put(path, round(t * FPS) / FPS, v, 'linear' if linear else 'const'); setattr(target, path, v)
def hover(o, t0, t1, at, rot=(0, 0, 0), amp=1, pivot=(0, 0, 0), seed=0):
    """Flying or floating: never still. It leans first and slides that way a moment later, hanging from pivot (the rotor hub, in its own space).
    at = place, rot = (roll, pitch, yaw) in degrees, amp = how lively (1 = about 4 degrees and 0.3 m): each a value or a function of t. amp must be 0 where something has to hit it exactly."""
    ev = lambda x, t: x(t) if callable(x) else x; n = lambda s, t: noise.noise(V((t * .55, seed + s * 7.3, 0))) * 1.6; P = V(pivot)
    def fn(t):
        a = ev(amp, t); r = ev(rot, t); e = Euler((rad(r[0] + a * 4 * n(1, t)), rad(r[1] + a * (3.5 * n(2, t) + .25 * n(6, t * 7))), rad(r[2] + a * 5 * n(4, t))))
        return dict(location=V(ev(at, t)) + V((.3 * n(2, t - .4), -.3 * n(1, t - .4), .22 * n(3, t))) * a + P - e.to_quaternion() @ P, rotation_euler=e)
    bake(o, fn, t0, t1)
def spin(o, axis, keys, end):
    """Rotor or wheel. keys = [(t, turns per minute), (t, rpm, angle in degrees)]: speed slides from key to key; an angle makes it jump there (use it on a cut)."""
    K = []   # (second, rpm, angle there, how fast rpm changes)
    for i, k in enumerate(keys):
        t = round(k[0] * FPS) / FPS if len(k) > 2 else k[0]; a = k[2] if len(k) > 2 else 0 if not K else K[-1][2] + 6 * ((t - K[-1][0]) * K[-1][1] + K[-1][3] * (t - K[-1][0]) ** 2 / 2); q = keys[i + 1] if i + 1 < len(keys) else None; K.append((t, k[1], a, (q[1] - k[1]) / (q[0] - k[0]) if q and len(q) < 3 else 0))
    def fn(t): T0, w, a, g = next((k for k in reversed(K) if k[0] <= t + 1e-6), K[0]); u = t - T0; r = list(o.rotation_euler); r[axis] = rad(a + 6 * (u * w + g * u * u / 2)); return dict(rotation_euler=r)
    base = o.rotation_euler; bake(o, fn, 0, end + 1 / FPS); o.rotation_euler = base

# ---------- cut-together shots ----------
def film_camera(near=.02):
    """Normal straight lens for outdoor and technical shots (camera() is the curved one for rooms)."""
    o = sc.camera = Obj('Film'); o.lens, o.near = 'straight', near; return o
def shots(cam, S, end, shake=.35, jolts=()):
    """S = [(cut second, [(t, pos, look, opts), ...]), ...]. Inside a shot the camera glides through its keys and is already moving at the cut (a camera that starts and stops in every shot looks stiff); between shots it is a hard cut. To let it rest, give two keys the same place.
    shake = floating in degrees. jolts = [(t, degrees)]: a knock that dies out, for shots and impacts.
    pos and look: a point, or a function of t to follow something. opts: fov (vertical degrees, 50), roll, fstop (16), focus = distance in m (default: to look)."""
    ev = lambda p, t: V(p(t)) if callable(p) else V(p); st = [round(s[0] * FPS) for s in S]
    def at(t):
        f = math.floor(t * FPS + 1e-4); i = max(k for k in range(len(S)) if st[k] <= f or k == 0); K = S[i][1]; X = [k[0] for k in K]; o = [k[3] if len(k) > 3 else {} for k in K]; g = lambda y: smooth(X, y, t, .4) if len(K) > 1 else y[0]
        p = g([ev(k[1], t) for k in K]); l = g([ev(k[2], t) for k in K]); q = (l - p).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), rad(g([x.get('roll', 0) for x in o]))); n = lambda s: (noise.noise(V((t * .6, s, 0))) + .3 * noise.noise(V((t * 2.4, s, 9)))) * rad(shake) * 2; J = [(rad(a) * math.exp(-8 * (t - j)), t - j) for j, a in jolts if 0 <= t - j < 1 and st[i] <= j * FPS]
        q = q @ Euler((n(1) + sum(a * math.cos(40 * u) for a, u in J), n(5) + sum(a * .7 * math.sin(33 * u) for a, u in J), n(9) * .6)).to_quaternion()
        return p, q, g([x.get('fov', 50) for x in o]), g([x.get('focus') or (ev(k[2], t) - ev(k[1], t)).length for k, x in zip(K, o)]) if any(x.get('focus') for x in o) else (l - p).length, g([x.get('fstop', 16) for x in o])
    sc['whoosh'] = []; sc['cuts'] = [s[0] for s in S[1:]]; return _film(cam, end, at)
