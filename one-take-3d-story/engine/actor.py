# ---------- acting: exec'd after kit.py ----------
# Character space for plain tuples: (left +, forward +, up). A V is a WORLD point. The rest pose faces world -Y.
# Bones: at rest every bone counts as unturned, so a bone's turn is simply how far it has turned from the rest pose, in the rig's own axes.
FACES = {  # expression units, 0..1. Exaggerate: at phone size a subtle face reads as no face.
 'neutral': {},
 'smile': {'mouth-corner-puller': .9, 'eye-slit': .25, 'eyebrows-up': .25},
 'grin': {'mouth-corner-puller': 1.1, 'mouth-upward-retraction': .5, 'mouth-part-later': .7, 'eye-slit': .3, 'eyebrows-up': .5},
 'shock': {'mouth-open': .75, 'eye-opened-up': .9, 'eyebrows-up': .7, 'eyebrows-inner-up': 1.15},
 'worry': {'mouth-depression': .7, 'eyebrows-inner-up': 1.1, 'eye-opened-up': .45, 'mouth-parling': .2},
 'cry': {'mouth-depression-retraction': .9, 'eyebrows-inner-up': 1.2, 'eye-slit': .5, 'mouth-part-later': .3},
 'disgust': {'mouth-depression-retraction': .9, 'mouth-part-later': .8, 'eyebrows-inner-up': .7, 'eye-opened-up': .5},
 'angry': {'eyebrows-down': 1.1, 'mouth-compression': .6, 'mouth-depression': .5, 'eye-slit': .35},
 'stern': {'eyebrows-down': .8, 'mouth-depression': .35, 'mouth-compression': .3},
 'think': {'eyebrows-inner-up': .7, 'mouth-pursing': .35, 'eyebrows-up': .2},
 'relief': {'mouth-corner-puller': .7, 'eyebrows-inner-up': .9, 'mouth-part-later': .4},
 'smug': {'mouth-corner-puller': .7, 'eye-slit': .55, 'eyebrows-extern-up': .6},
}
FIST = dict(  # finger curl in degrees per joint: 4 fingers, thumb
 open=((4, 6, 4), (0, 0, 0)), rest=((18, 24, 14), (8, 8, 6)), flat=((2, 3, 2), (-6, 0, 0)), cup=((30, 34, 20), (14, 12, 10)),
 grip=((52, 64, 40), (22, 18, 16)), fist=((72, 88, 56), (30, 30, 30)), point=((70, 85, 55), (26, 26, 24)), pinch=((44, 44, 22), (30, 20, 16)),
 trigger=((64, 82, 50), (30, 26, 20), (16, 58, 34)), over=((36, 56, 40), (8, 10, 8)))   # third entry: the index finger on its own; over = the second hand round the first

X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def _frame(a, b): a = a.normalized(); b = (b - a * a.dot(b)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
CAST, HOLDS = [], []
class Actor:
    def __init__(s, body, at=(0, 0), face=0, seat=None, idle=1.0):
        """at = floor point (x, y). face = yaw in degrees, 0 looks toward world -Y, 90 toward +X. seat = seat height in m, or None when standing."""
        s.b = body; s.r = r = body.parent; s.n = body.name; body.actor = s; s.idle = idle; s.seat = seat; s.st = {}; s.last_look = None
        r.location = (at[0], at[1], 0); r.rotation_euler = (0, 0, rad(face)); s.h = h = body.head; s.names = body.names; s.up = body.up
        s.P = {n: Anim() for n in s.names}
        for p in s.P.values(): p.rotation_quaternion = Quaternion(); p.location = V()
        s.hipz = h['thigh_l'].z; s.ank = {k: h['foot_' + k] for k in 'lr'}; s.len = {n: (h[m] - h[n]).length for k in 'lr' for n, m in ((q[0] + k, q[1] + k) for q in (('upperarm_', 'lowerarm_'), ('lowerarm_', 'hand_'), ('thigh_', 'calf_'), ('calf_', 'foot_')))}
        s.arm = (s.len['upperarm_l'] + s.len['lowerarm_l']) * .985; s.wt = {u: Chan() for u in UNITS}; s.now = {u: 0.0 for u in UNITS}; s.blink = Chan(); s.noblink = []; s.ctl = {}
        for k in 'lr':
            F = (h['middle_01_' + k] - h['hand_' + k]).normalized(); S = h['pinky_01_' + k] - h['index_01_' + k]; s.st['F' + k] = F; s.st['N' + k] = (F.cross(S) if k == 'r' else S.cross(F)).normalized()
            for part in ('hand', 'foot', 'elbow', 'knee'): e = s.ctl[part + k] = Obj(f'{s.n}_{part}_{k}'); e.parent = r; e.quat = True
        # rest frames of the two-bone chains: along the bone, and the way the joint folds (elbows forward, knees back)
        s.rest = {hi + k: [_frame(h[b] - h[a], V((0, f, 0))).transposed() for a, b in ((hi + k, lo + k), (lo + k, en + k))] for hi, lo, en, f in (('upperarm_', 'lowerarm_', 'hand_', -1), ('thigh_', 'calf_', 'foot_', 1)) for k in 'lr'}
        s.off = {n: h[n] - h[s.up[n]] if s.up[n] else h[n] for n in s.names}
        s._set(r, 'location', r.location, 0, 0); s._set(r, 'rotation_euler', r.rotation_euler, 0, 0); s.pose(0, snap=True, arms='down'); CAST.append(s)
    # -- maths
    def fk(s, t=None):
        """Every bone at second t (or as last posed): {name: (place, turn)} in rig space."""
        o = {}
        def one(n):
            q = s.P[n]; q = q.val('rotation_quaternion', t) if t is None or 'rotation_quaternion' in q.ch else Quaternion(); u = s.up[n]
            if u: p, r = o[u]; p = p + r @ s.off[n]; r = r @ q.normalized()
            else: p, r = s.off[n], q.normalized()
            if n == 'pelvis': p = p + s.P[n].val('location', t)
            o[n] = (p, r)
        for n in s.names:
            c = n[:-1]
            if c in ('lowerarm_', 'hand_', 'calf_', 'foot_'): continue
            if c not in ('upperarm_', 'thigh_'): one(n); continue
            k = n[-1]; lo, en, tg, po = ('lowerarm_', 'hand_', 'hand', 'elbow') if c == 'upperarm_' else ('calf_', 'foot_', 'foot', 'knee'); u = s.up[n]; p, r = o[u]; a = p + r @ s.off[n]
            la, lb = s.len[n], s.len[lo + k]; g = s.ctl[tg + k]; w = g.val('location', t); d = w - a; L = max(abs(la - lb) + .01, min((la + lb) * .9995, d.length)); d = d.normalized(); w = a + d * L; e = s.ctl[po + k].val('location', t) - a; e = (e - d * d.dot(e)).normalized()
            x = (la * la - lb * lb + L * L) / (2 * L); m = a + d * x + e * math.sqrt(max(0, la * la - x * x)); R = s.rest[n]; o[n] = (a, (_frame(m - a, -e) @ R[0]).to_quaternion()); o[lo + k] = (m, (_frame(w - m, -e) @ R[1]).to_quaternion()); o[en + k] = (w, g.val('rotation_quaternion', t).normalized())
        return o
    def sample(s, t): o = s.fk(t); return [x for n in s.names for p, q in (o[n],) for x in (p.x, p.y, p.z, q.x, q.y, q.z, q.w)]
    def bone_world(s, b, t=None): p, q = s.fk(t)[b]; return s.r.mw(t) @ Matrix.TRS(p, q)
    def weight(s, u, t): c = s.wt[u]; return (c.at(t)[0] if c.t else 0) + (s.blink.at(t)[0] if u in ('eye-left-closure', 'eye-right-closure') and s.blink.t else 0)
    def w(s, p, t=None):
        """tuple (left, forward, up) or world V -> rig space"""
        return s.r.mw(t).inverted() @ p if isinstance(p, V) else V((p[0], -p[1], p[2]))
    def d(s, p, t=None): return (s.r.mw(t).to_3x3().inverted() @ p if isinstance(p, V) else V((p[0], -p[1], p[2]))).normalized()
    def _handq(s, k, fingers, palm, t=None):
        f = s.d(fingers, t); p = s.d(palm, t); p = p - f * p.dot(f)
        if p.length < .05: p = V((0, 0, -1)) + f * f.z
        return (_frame(f, p) @ _frame(s.st['F' + k], s.st['N' + k]).transposed()).to_quaternion()
    def _arm(s, k, a):
        """named arm pose or dict(at=, fingers=, palm=, hand=) -> full dict. Uses the body as posed right now."""
        P = s.fk(); sx = 1 if k == 'l' else -1; f = lambda v: V((v.x, -v.y, v.z)); sh = f(P['upperarm_' + k][0]); hd = f(P['head'][0]); L = s.arm
        t = lambda x, y, z: (sh.x + sx * x * L, sh.y + y * L, sh.z + z * L)
        N = {'down': dict(at=t(.18, .10, -.95), fingers=(0, .12, -1), palm=(-sx, 0, 0), hand='rest'),
             'lap': dict(at=t(-.05, .55, -.62), fingers=(-sx * .5, 1, -.1), palm=(0, 0, -1), hand='rest'),
             'table': dict(at=t(.02, .74, -.50), fingers=(-sx * .45, 1, 0), palm=(0, 0, -1), hand='flat'),
             'hips': dict(at=t(.10, .02, -.72), fingers=(-sx, .5, -.3), palm=(-sx * .3, -.4, -1), hand='rest', elbow=(.75, -.35, -.35)),
             'chin': dict(at=(hd.x + sx * .035, hd.y + .125, hd.z - .215), fingers=(-sx * .25, .12, 1), palm=(-sx * .15, -1, .1), hand='point', elbow=(.25, .35, -.9)),
             'mouth': dict(at=(hd.x + sx * .055, hd.y + .175, hd.z - .155), fingers=(-sx * .55, -.1, 1), palm=(-sx * .3, -1, 0), hand='flat', elbow=(.35, .3, -.8)),
             'cheek': dict(at=(hd.x + sx * .115, hd.y + .10, hd.z - .115), fingers=(-sx * .12, -.15, 1), palm=(-sx, -.35, 0), hand='flat', elbow=(.35, .3, -.8)),
             'chest': dict(at=t(-.20, .36, -.30), fingers=(-sx, .1, .35), palm=(0, -1, 0), hand='flat', elbow=(.5, .1, -.7)),
             'offer': dict(at=t(-.05, .84, -.32), fingers=(-sx * .1, 1, .1), palm=(0, 0, 1), hand='cup'),
             'point': dict(at=t(-.02, .90, -.12), fingers=(0, 1, 0), palm=(-sx * .4, 0, -1), hand='point'),
             'stop': dict(at=t(.05, .74, -.05), fingers=(0, .25, 1), palm=(0, 1, 0), hand='open'),
             'shrug': dict(at=t(.42, .42, -.42), fingers=(sx * .8, .8, .15), palm=(0, 0, 1), hand='open'),
             'cheer': dict(at=t(.30, .30, .80), fingers=(0, .1, 1), palm=(0, 1, 0), hand='fist'),
             'crossed': dict(at=(sh.x * -.35, sh.y + .20, sh.z - .27 + (.035 if k == 'l' else 0)), fingers=(-sx, .05, .12), palm=(0, -1, 0), hand='rest', elbow=(.55, .3, -.5))}
        if isinstance(a, str): return dict(N[a])
        a = dict(a); b = dict(N[a.pop('like')]) if 'like' in a else {}; b.update(a); p = b.get('at', t(0, .7, -.5)); b['at'] = p
        if 'fingers' not in b: g = s.w(p) - P['upperarm_' + k][0]; b['fingers'] = (g.x, -g.y, g.z * .4)
        b.setdefault('palm', (-sx * .5, 0, -1)); b.setdefault('hand', 'rest'); return b
    def _set(s, o, path, val, t, dur):
        val = TYPES[path](val); old = getattr(o, path)
        if path == 'rotation_quaternion' and old.dot(val) < 0: val = -val
        if path in o.ch and dur > 0: o.put(path, t - dur, old)
        setattr(o, path, val); o.put(path, t, val)
    def pose(s, t, dur=.35, snap=False, seat='same', lean=None, twist=None, side=None, look='same', face=None, arms=None, l=None, r=None, at=None, yaw=None, feet=None, tilt=None):
        """Reach this pose at second t, starting dur seconds earlier. Anything left out keeps its last value.
        lean/twist/side/tilt in degrees. look = world V, (left, fwd, up) tuple, object, Actor or None (straight ahead)."""
        if snap: dur = 0
        P = s.P; st = s.st; F = lambda k, v, dflt: st.setdefault(k, dflt) if v is None else st.__setitem__(k, v) or v
        lean = F('lean', lean, 0); twist = F('twist', twist, 0); side = F('side', side, 0); tilt = F('tilt', tilt, 0)
        if seat != 'same': s.seat = seat
        if at is not None: s._set(s.r, 'location', (at[0], at[1], 0), t, dur)
        if yaw is not None: s._set(s.r, 'rotation_euler', (0, 0, rad(yaw)), t, dur)
        s._set(P['pelvis'], 'location', (0, 0, (s.seat + .115 if s.seat is not None else s.hipz - .012) - s.hipz), t, dur)
        def rot(n, *ar):
            q = Quaternion()
            for ax, dg in ar: q = q @ Quaternion(ax, rad(dg))
            s._set(P[n], 'rotation_quaternion', q, t, dur)
        rot('pelvis', (X_, lean * .25 if s.seat is None else -4))
        for n, a in (('spine_01', .3), ('spine_02', .4), ('spine_03', .3)): rot(n, (X_, lean * a), (Z_, twist * a), (Y_, side * a))
        # look: neck and head share the turn, the eyes finish it
        if not (isinstance(look, str) and look == 'same'): s.last_look = look
        nh = P['neck_01'].rotation_quaternion, P['head'].rotation_quaternion; P['neck_01'].rotation_quaternion = P['head'].rotation_quaternion = Quaternion(); hp0, H = s.fk()['head']; P['neck_01'].rotation_quaternion, P['head'].rotation_quaternion = nh
        lk = s.last_look; ey = pt = 0; lk = lk.eyes() if isinstance(lk, Actor) else lk.matrix_world.translation if isinstance(lk, Obj) else lk
        if lk is not None: g = H.inverted() @ (s.w(lk) - hp0) - V((0, -.09, .075)); ey = math.degrees(math.atan2(g.x, -g.y)); pt = math.degrees(math.atan2(-g.z, math.hypot(g.x, g.y)))
        hy = max(-68, min(68, ey * .86)); hp = max(-32, min(38, pt * .8)); rot('neck_01', (Z_, hy * .4), (X_, hp * .35)); rot('head', (Z_, hy * .6), (X_, hp * .65), (Y_, tilt))
        for k in 'lr': s._set(P['eye_' + k], 'rotation_quaternion', Quaternion(Z_, rad(max(-26, min(26, ey - hy)))) @ Quaternion(X_, rad(max(-16, min(16, pt - hp)))), t, min(dur, .12))
        # arms
        if arms: st['l'] = st['r'] = arms
        if l is not None: st['l'] = l
        if r is not None: st['r'] = r
        now = s.fk()
        for k in 'lr':
            a = s._arm(k, st[k]); tgt = s.w(a['at']); sh = now['upperarm_' + k][0]; v = tgt - sh; sx = 1 if k == 'l' else -1; e = a.get('elbow', (.55, -.45, -.8))
            if v.length > s.arm:
                if v.length > s.arm + .03: print(f'OUT WARN {s.n} hand_{k} {v.length - s.arm:.2f} m out of reach at {t:.2f}s')
                tgt = sh + v.normalized() * s.arm
            s._set(s.ctl['hand' + k], 'location', tgt, t, dur); s._set(s.ctl['hand' + k], 'rotation_quaternion', s._handq(k, a['fingers'], a['palm']), t, dur); s._set(s.ctl['elbow' + k], 'location', sh + V((sx * e[0], -e[1], e[2])), t, dur)
            four, th, *ix = FIST[a['hand']] if isinstance(a['hand'], str) else a['hand']; Pn = st['N' + k]; ax = st['F' + k].cross(Pn)
            for fn, m in (('index', .93), ('middle', 1), ('ring', 1.04), ('pinky', 1.08)):
                cu = four if fn != 'index' else ix[0] if ix else FIST['flat'][0] if a['hand'] == 'point' else four
                for i in (1, 2, 3): s._set(P[f'{fn}_0{i}_{k}'], 'rotation_quaternion', Quaternion(ax, rad(cu[i - 1] * m)), t, dur)
            for i in (1, 2, 3): n = f'thumb_0{i}_{k}'; s._set(P[n], 'rotation_quaternion', Quaternion((s.b.tail[n] - s.h[n]).normalized().cross(Pn), rad(th[i - 1])), t, dur)
        # legs
        if feet is not None: st['feet'] = feet
        ft = st.get('feet') or {}
        for k in 'lr':
            sx = 1 if k == 'l' else -1; dx, dy, dz, ty = ft.get(k, (0, 0, 0, 0)); a0 = s.ank[k]
            s._set(s.ctl['foot' + k], 'location', (a0.x * .72 + sx * dx, a0.y - (.46 if s.seat is not None else 0) - dy, a0.z + dz), t, dur); s._set(s.ctl['foot' + k], 'rotation_quaternion', Quaternion(Z_, rad(sx * (8 + ty))), t, dur); s._set(s.ctl['knee' + k], 'location', (a0.x + sx * .06, a0.y - 1.4, s.hipz * .75), t, dur)
        if face: s.face(t, face, min(dur, .3))
        return s
    def face(s, t, name, dur=.2, amount=1.0):
        want = {}
        for k, v in (FACES[name] if isinstance(name, str) else name).items():
            pre, _, suf = k.partition('-')
            for q in [k] if k in UNITS else [f'{pre}-left-{suf}', f'{pre}-right-{suf}']: want[q] = v * amount
        for u in UNITS:
            old, new, c = s.now[u], want.get(u, 0.0), s.wt[u]
            if old == new: continue
            if dur: c.key(t - dur, (old,), 'smooth')
            c.key(t, (new,), 'smooth'); s.now[u] = new
        return s
    def eyes(s, t=None): p, q = s.fk(t)['head']; return s.r.mw(t) @ (p + q @ ((s.h['eye_l'] + s.h['eye_r']) / 2 - s.h['head']))
    def palm(s, k, out=.045, along=.09):
        """World point in the palm, for placing a prop before hold()."""
        p, q = s.fk()['hand_' + k]; return s.r.mw() @ (p + q @ (s.st['F' + k] * along + s.st['N' + k] * out))
    def walk(s, t0, t1, to, yaw=None, step=.62, swing=True):
        """Walk from the current floor point to `to`, facing the way of the walk, then turn to yaw."""
        R = s.r; a = R.location; b = V((to[0], to[1], 0)); d = b - a; dist = d.length; y0 = math.degrees(R.rotation_euler.z); yw = math.degrees(math.atan2(d.x, -d.y)); yw = y0 + (yw - y0 + 180) % 360 - 180
        n = max(2, round(dist / step)); N = round((t1 - t0) * FPS); ye = yw if yaw is None else yw + (yaw - yw + 180) % 360 - 180; keep = {k: s.ctl['hand' + k].location for k in 'lr'}
        side0 = {k: V((s.ank[k].x * .72, s.ank[k].y, s.ank[k].z)) for k in 'lr'}
        for i in sorted({*range(0, N + 1, 2), N}):
            u = i / N; e = u * u * (3 - 2 * u) * .35 + u * .65; t = t0 + i / FPS; pos = a.lerp(b, e); ph = e * n
            yawn = y0 + (yw - y0) * min(1, u / .18) + (ye - yw) * max(0, (u - .82) / .18); R.put('location', t, pos); R.put('rotation_euler', t, (0, 0, rad(yawn))); Q = Quaternion(Z_, -rad(yawn))
            for j, k in enumerate('lr'):   # one foot plants while the other passes it
                q = ph + j; c = math.floor(q / 2); g = q / 2 - c; fr = lambda m: max(0, min(n, m)) / n * dist
                p0, p1 = fr(2 * c - j - .5 + .5), fr(2 * c - j + 2); sw = max(0, min(1, (g - .5) * 2)); w_ = sw * sw * (3 - 2 * sw); along = p0 + (p1 - p0) * w_
                s.ctl['foot' + k].put('location', t, side0[k] + Q @ (d.normalized() * along + a - pos) + V((0, 0, .10 * math.sin(math.pi * sw))))
                if swing: s.ctl['hand' + k].put('location', t, keep[k] + V((0, .17 * math.sin(math.pi * (ph + (1 - j))) * min(1, 6 * u, 6 * (1 - u)), 0)))
        R.location = b; R.rotation_euler = (0, 0, rad(ye))
        for k in 'lr': s.ctl['foot' + k].location = side0[k]
        return s
    def finish(s, end):
        """Blinks, breathing and small sway. Call once per actor, last. No blinks inside s.noblink = [(from, to), ...]."""
        rnd = random.Random(s.n); t = rnd.uniform(.6, 1.6)
        while t < end:
            if not any(a - .2 < t < b for a, b in s.noblink):
                for dt, v in ((0, 0), (.07, 1), (.17, 0)): s.blink.key(t + dt, (v,), 'smooth')
            t += rnd.uniform(1.6, 3.8)
        def sway(ch, amp, slow): ph = rnd.uniform(0, 99); ch.noise = lambda t, c: amp * noise.noise((t * 30 / slow + ph, c * 7.3, 0))
        for n, amp in (('spine_02', .010), ('spine_03', .010), ('head', .016), ('neck_01', .010)): sway(s.P[n].ch['rotation_quaternion'], amp * s.idle, rnd.uniform(38, 60))
        for k in 'lr': sway(s.ctl['hand' + k].ch['location'], .0035 * s.idle, rnd.uniform(30, 50))

def show(obj, t0, t1=None):
    """obj (and its children) is only there from t0 to t1: for props hidden in a box or pocket until the reveal."""
    obj.shown = True; own = {c for o in obj.children_recursive if o.shown for c in (o, *o.children_recursive)}   # a child with its own show() keeps its own times
    for o in [obj, *(c for c in obj.children_recursive if c not in own)]: o.ch.pop('hide_render', None); step(o, 'hide_render', [(t, h) for t, h in ((0, True), (t0, False), (t1, True)) if t is not None])
def attach(obj, actor, bone='head'):
    """Hat, glasses, badge: place obj where it belongs (actor.eyes() gives the eye point), then call this before the first timed pose. bone: head or spine_03."""
    off = actor.bone_world(bone).inverted() @ obj.mw(); obj.parent = actor.r; obj.follow = (actor, bone, off)
def hold(obj, actor, hand, t0, t1=None, drop=None):
    """obj sticks to the hand from second t0 to t1, then stays where it was let go, or falls to drop=(x, y, z). Worked out in finish_acting(), when all poses are known."""
    if obj.parent: raise ValueError('hold() needs an object without a parent')
    HOLDS.append((t0, obj, actor, hand, t1, drop))
def grip(actor, prop, t0, t1, **hands):
    """The hands stay on a prop that has its own animation (a gun, a wheel, a rope). Call after finish_acting(). hands: r=dict(at=, fingers=, palm=) in the prop's own space, at = where the wrist is. Pose the arms close to it first: that sets elbows and curl."""
    for k, h in hands.items():
        e = actor.ctl['hand' + k]; e.ch['location'].noise = None   # breathing would pull the hand off the prop
        def turn(t, k=k, h=h): R = prop.mw(t).to_3x3(); return tuple(actor._handq(k, R @ V(h['fingers']), R @ V(h['palm']), t))
        e.ch['location'].rule(t0, t1, lambda t, h=h: tuple(actor.w(prop.mw(t) @ V(h['at']), t)), 'linear'); e.ch['rotation_quaternion'].rule(t0, t1, turn, 'linear')
    worst = max(((actor.bone_world('hand_' + k, f / FPS).translation - prop.mw(f / FPS) @ V(h['at'])).length, f / FPS, k) for f in range(round(t0 * FPS), round(t1 * FPS)) for k, h in hands.items())
    print(f"OUT {'WARN ' if worst[0] > .005 else ''}grip {actor.n}: hand {worst[2]} at most {worst[0] * 1000:.0f} mm off the prop, at {worst[1]:.2f}s")
def finish_acting(end):
    """Call once after the last pose() and hold(): blinks, breathing, then props into hands."""
    for a in CAST: a.finish(end)
    for t0, o, a, k, t1, dr in sorted(HOLDS, key=lambda h: h[0]): _hold(o, a, k, t0, t1, dr)
def _hold(obj, actor, hand, t0, t1, drop):
    t0 = round(t0 * FPS) / FPS; h = actor.ctl['hand' + hand]; K = h.mw(t0).inverted() @ obj.mw(t0); q0 = obj.turn(t0); end = 1e4 if t1 is None else round(t1 * FPS) / FPS
    if not obj.quat: obj.quat = True; obj.ch.pop('rotation_euler', None); obj.put('rotation_quaternion', 0, q0, 'const')
    if 'location' not in obj.ch: obj.put('location', 0, obj.location, 'const')
    for path, get in (('location', Matrix.to_translation), ('rotation_quaternion', Matrix.to_quaternion)): obj.ch[path].rule(t0, end, lambda t, get=get: tuple(get(h.mw(t) @ K)))
    obj.location = obj.val('location', end); obj.rotation_quaternion = obj.val('rotation_quaternion', end)
    if drop: a = obj.location; b = V(drop); n = max(2 / FPS, math.sqrt(max(.01, a.z - b.z) * 2 / 9.8)); obj.ch['location'].rule(end, end + n, lambda t: (lambda u: (a.x + (b.x - a.x) * u, a.y + (b.y - a.y) * u, a.z + (b.z - a.z) * u * u))((t - end) / n)); obj.location = b
    return obj
