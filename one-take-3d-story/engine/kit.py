"""One-take 3D story kit: plain Python that builds a scene, engine/view.js draws it. In scene.py: exec(open(KIT).read()).  API: references/KIT.md"""
import bisect, functools, glob, gzip, json, math, os, random, shutil, sys
import numpy as np
from scipy import sparse
from scipy.spatial import cKDTree
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(os.environ['KIT']))); sys.path.insert(0, os.path.join(SKILL, 'engine'))
from vec import V, Quaternion, Euler, Matrix, noise
FPS = int(os.environ.get('ONETAKE_FPS') or 30)   # from PROJECT/style.json
CACHE = os.environ.get('ONETAKE_CACHE') or os.path.join(os.path.expanduser('~'), '.cache', 'one-take-3d-story'); LIB = os.path.join(CACHE, 'lib')
_old = os.path.join(CACHE, 'blender', 'extensions')   # where version 1 kept the same character files: used if they are there
UD = next((p for p in (os.path.join(CACHE, 'people'), os.path.join(_old, '.user', 'user_default', 'mpfb', 'data')) if os.path.isdir(os.path.join(p, 'clothes'))), os.path.join(CACHE, 'people'))
CORE = next((p for p in (os.path.join(CACHE, 'people', 'core'), os.path.join(_old, 'user_default', 'mpfb', 'data')) if os.path.isdir(os.path.join(p, 'targets'))), os.path.join(CACHE, 'people', 'core'))
rad = math.radians
def url(p):
    """File path -> address the drawing page can load."""
    p = os.path.abspath(p)
    for k, d in (('p', os.environ['PROJECT']), ('c', CACHE), ('s', SKILL)):
        d = os.path.abspath(d)
        if p.startswith(d + os.sep): return k + '/' + os.path.relpath(p, d).replace(os.sep, '/')
    raise ValueError(f'{p} is outside the project, the cache and the skill: copy it into the project')

# ---------- things that change over time ----------
GAP = 1.05 / FPS
class Chan:
    """One animated value: keys (second, value, mode). mode = smooth | linear | const, or a function of t that rules until the next key."""
    def __init__(s): s.t, s.v, s.m, s.noise = [], [], [], None
    def key(s, t, v, mode):
        i = bisect.bisect_left(s.t, t - 1e-4)
        if i < len(s.t) and s.t[i] < t + 1e-4: s.v[i], s.m[i] = v, mode
        else: s.t.insert(i, t); s.v.insert(i, v); s.m.insert(i, mode)
    def rule(s, t0, t1, fn, after='const'):
        """fn(t) between t0 and t1; an older function goes on one frame later."""
        i = bisect.bisect_right(s.t, t1 + 1e-4) - 1; old = s.m[i] if i >= 0 else None; keep = [k for k in range(len(s.t)) if not t0 - 1e-4 <= s.t[k] <= t1 + 1e-4]; s.t, s.v, s.m = ([a[k] for k in keep] for a in (s.t, s.v, s.m))
        s.key(t0, fn(t0), fn); s.key(t1, fn(t1), after)
        if callable(old) and not any(t1 < x < t1 + GAP for x in s.t): s.key(t1 + 1 / FPS, old(t1 + 1 / FPS), old)
    def _slope(s, i, c):
        if i <= 0 or i >= len(s.t) - 1 or s.t[i] - s.t[i - 1] < GAP or s.t[i + 1] - s.t[i] < GAP or s.m[i - 1] != 'smooth': return 0
        a, b = (s.v[i][c] - s.v[i - 1][c]) / (s.t[i] - s.t[i - 1]), (s.v[i + 1][c] - s.v[i][c]) / (s.t[i + 1] - s.t[i]); return 0 if a * b <= 0 else math.copysign(min(abs(a + b) / 2, 3 * abs(a), 3 * abs(b)), a)
    def at(s, t):
        i = bisect.bisect_right(s.t, t + 1e-6) - 1; m = s.m[i] if i >= 0 else 'const'; v = s.v[max(i, 0)]
        if callable(m): v = m(t)
        elif m != 'const' and i + 1 < len(s.t) and s.t[i + 1] - s.t[i] > GAP:   # a one-frame jump (a cut) must not smear
            h = s.t[i + 1] - s.t[i]; u = (t - s.t[i]) / h; b = s.v[i + 1]
            if len(v) == 4 and sum(p * q for p, q in zip(v, b)) < 0: b = tuple(-q for q in b)   # the same turn, the short way round
            if m == 'linear': v = tuple(p + (q - p) * u for p, q in zip(v, b))
            elif v != b: v = tuple(p * (2 * u ** 3 - 3 * u * u + 1) + s._slope(i, c) * h * (u ** 3 - 2 * u * u + u) + q * (3 * u * u - 2 * u ** 3) + s._slope(i + 1, c) * h * (u ** 3 - u * u) for c, (p, q) in enumerate(zip(v, b)))
        if s.noise: v = tuple(x + s.noise(t, c) for c, x in enumerate(v))
        return v
TYPES = dict(location=V, scale=V, rotation_euler=Euler, rotation_quaternion=Quaternion)
class Anim:
    def __init__(s): s.ch = {}
    def __setattr__(s, k, v): object.__setattr__(s, k, TYPES[k](v) if k in TYPES else v)
    def put(s, path, t, v, mode='smooth'): s.ch.setdefault(path, Chan()).key(t, tuple(v) if path in TYPES else (float(v),), mode)
    def val(s, path, t=None):
        """The value at second t, or the last one that was set."""
        c = s.ch.get(path)
        if t is None or not c: return getattr(s, path)
        r = c.at(t); return TYPES[path](r) if path in TYPES else r[0]
class Value(Anim):
    """A number a material can use and step() can change: Value(0), then step(x, 'value', [(t, v), ...])."""
    def __init__(s, v=0): super().__init__(); s.value = v
class Obj(Anim):
    def __init__(s, name, kind='empty', data=None, mats=(), loc=(0, 0, 0)):
        super().__init__(); s.name, s.kind, s.data, s.mats = name, kind, data, list(mats); s._parent, s.children, s.quat, s.follow, s.shown = None, [], False, None, False
        s.location, s.rotation_euler, s.rotation_quaternion, s.scale, s.hide_render, s.morph = loc, (0, 0, 0), (1, 0, 0, 0), (1, 1, 1), False, 0; sc.objects.append(s)
    def __setattr__(s, k, v):
        super().__setattr__(k, v)
        if k == 'rotation_quaternion' and any(tuple(v)[1:]): s.quat = True
    @property
    def parent(s): return s._parent
    @parent.setter
    def parent(s, p):
        if s._parent: s._parent.children.remove(s)
        s._parent = p
        if p: p.children.append(s)
    @property
    def children_recursive(s): return [d for c in s.children for d in (c, *c.children_recursive)]
    def local(s, t=None): return Matrix.TRS(s.val('location', t), s.turn(t), s.val('scale', t))
    def turn(s, t=None): return s.val('rotation_quaternion', t).normalized() if s.quat else s.val('rotation_euler', t).to_quaternion()
    def mw(s, t=None):
        """World matrix at second t, or as it was last set."""
        if s.follow: a, b, off = s.follow; return a.bone_world(b, t) @ off
        m = s.local(t); return s._parent.mw(t) @ m if s._parent else m
    @property
    def matrix_world(s): return s.mw()
    @matrix_world.setter
    def matrix_world(s, m): m = s._parent.mw().inverted() @ m if s._parent else m; s.location, s.rotation_euler, s.scale = m.translation, m.to_euler(), m.to_scale()
    def copy(s):
        o = Obj(s.name, s.kind, s.data, s.mats, s.location); o.rotation_euler, o.rotation_quaternion, o.scale, o.quat, o.parent = s.rotation_euler, s.rotation_quaternion, s.scale, s.quat, s._parent; return o
class Scene(dict):
    def __init__(s): super().__init__(whoosh=[], cuts=[]); s.objects, s.rooms, s.camera, s.frame_end, s.world, s.exposure = [], [], None, 1, None, 0
sc = Scene()
def empty(name, loc=(0, 0, 0)): return Obj(name, loc=loc)

# ---------- materials ----------
MATS = {}
class Mat:
    def __init__(s, name, **p): s.name, s.p = name, p; MATS[name] = s
def hexc(c):
    if not isinstance(c, str): return tuple(c)
    c = c.lstrip('#'); f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return tuple(f(int(c[i:i + 2], 16) / 255) for i in (0, 2, 4))
def mat(name, col, rough=.5, metal=0, coat=0, emit=0, trans=0, bump=0, scale=60, glsl=None, values=None, images=None):
    """Plain glossy material. col = '#hex' or linear rgb. emit = glow strength. trans = glass.
    glsl = your own code for colour: sets col (vec3), alpha, glow (vec3) or rough from p (place on the object), back (seen from inside), values (numbers for step()) and images (files)."""
    return MATS.get(name) or Mat(name, col=hexc(col), rough=rough, metal=metal, coat=coat, emit=emit, trans=trans, bump=bump, scale=scale, glsl=glsl, values=values or {}, images={k: url(f) for k, f in (images or {}).items()})
def image(name, a):
    """Save an array (h, w, 3, values 0-1, first row = top) as a picture for mat(images=...). Returns the file."""
    from PIL import Image
    f = os.path.join(os.environ['PROJECT'], 'scene', name + '.png'); os.makedirs(os.path.dirname(f), exist_ok=True); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f); return f

# ---------- meshes ----------
class Geo:
    """What the page draws: points, normals, triangles, groups = [(first index, count, material number)]."""
    def __init__(s, pos, nrm, tri, groups=None, uv=None, morph=None): s.pos, s.nrm, s.tri, s.uv, s.morph = pos, nrm, tri, uv, morph; s.groups = groups or [(0, tri.size, 0)]
def _ears(P, nn):
    a = np.eye(3)[np.argmin(np.abs(nn))]; x = np.cross(nn, a); x /= np.linalg.norm(x); y = np.cross(nn / np.linalg.norm(nn), x); Q = np.stack([P @ x, P @ y], 1).tolist(); I = list(range(len(Q))); o = []; side = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(I) > 3:
        for k in range(len(I)):
            i, j, l = I[k - 1], I[k], I[(k + 1) % len(I)]; a, b, c = Q[i], Q[j], Q[l]
            if side(a, b, c) > 1e-14 and not any(side(a, b, Q[m]) >= 0 and side(b, c, Q[m]) >= 0 and side(c, a, Q[m]) >= 0 for m in I if m not in (i, j, l)): break
        else: k = 0; i, j, l = I[-1], I[0], I[1]
        o.append((i, j, l)); I.pop(k)
    return np.array(o + [I])
def geo(verts, quads, ngons=(), split=40, morph=None, ngon_mat=0):
    """Mesh from points, four-cornered faces and flat many-cornered faces. split = edges sharper than this stay sharp (0 = all round, None = all flat)."""
    P = np.array([list(p) for p in verts], float); D = None if morph is None else np.array([list(p) for p in morph], float); T = []; F = []; n = 0
    Q = np.array(quads, int).reshape(-1, 4)
    if len(Q): T += [Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]; F += [np.arange(len(Q))] * 2; n = len(Q)
    first = sum(len(t) for t in T)
    for g in ngons:   # a fan round the middle, or cut ear by ear when the outline has a hollow
        g = np.array(g); c = len(P); R = P[g] - P[g].mean(0); X = np.cross(R, np.roll(R, -1, 0)); nn = X.sum(0)
        if (X @ nn < 0).any(): e = _ears(R, nn); T.append(g[e]); F.append(np.full(len(e), n)); n += 1; continue
        P = np.vstack([P, P[g].mean(0)]); D = None if D is None else np.vstack([D, D[g].mean(0)]); T.append(np.stack([np.full(len(g), c), g, np.roll(g, -1)], 1)); F.append(np.full(len(g), n)); n += 1
    T = np.vstack(T); F = np.concatenate(F); X = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); fn = np.zeros((n, 3)); np.add.at(fn, F, X); area = np.linalg.norm(fn, axis=1, keepdims=True) + 1e-20; unit = fn / area
    pairs, inv = np.unique(np.stack([T.ravel(), np.repeat(F, 3)], 1), axis=0, return_inverse=True); inv = inv.ravel(); N = np.zeros((len(pairs), 3)); lim = 2 if split is None else math.cos(rad(split or 180.1))
    _, start, cnt = np.unique(pairs[:, 0], return_index=True, return_counts=True)
    for c in np.unique(cnt):
        ix = start[cnt == c][:, None] + np.arange(c); f = pairs[ix, 1]; u = unit[f]; m = (np.einsum('mik,mjk->mij', u, u) >= lim) | np.eye(c, dtype=bool); N[ix] = np.einsum('mij,mjk->mik', m, fn[f])
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-20; k, back = np.unique(np.column_stack([pairs[:, 0], np.round(N * 300)]), axis=0, return_inverse=True); rep = np.zeros(len(k), int); rep[back.ravel()] = np.arange(len(pairs)); v = pairs[rep, 0]
    return Geo(P[v], N[rep], back.ravel()[inv].reshape(-1, 3), [(0, first * 3, 0), (first * 3, (len(T) - first) * 3, ngon_mat)] if ngon_mat else None, morph=None if D is None else D[v])
def mesh(name, g, m, loc=(0, 0, 0)): return Obj(name, 'mesh', g, m if isinstance(m, (list, tuple)) else [m], loc)

# ---------- people ----------
HAIR = {k: f'hair/{v}/*.mhclo' for k, v in dict(short1='short01', short2='short02', short3='short03', short4='short04', messy='cortu_short_messy_hair',
    afro='afro01', bob='bob01', bob2='bob02', bluntbob='toigo_blunt_bob', bangsbob='toigo_blunt_bob_with_bangs', curlbob='toigo_curled_under_bob', long='long01', long2='o4saken_long01',
    ponytail='ponytail01', braid='braid01', bun='rehmanpolanski_hair_bun_brown', bangs='cortu_straight_bangs', frenchbraid='elvs_french_braid_variation').items()}
UNITS = ['eye-left-closure', 'eye-right-closure', 'eye-left-opened-up', 'eye-right-opened-up', 'eye-left-slit', 'eye-right-slit',
    'eyebrows-left-down', 'eyebrows-right-down', 'eyebrows-left-extern-up', 'eyebrows-right-extern-up', 'eyebrows-left-inner-up', 'eyebrows-right-inner-up',
    'eyebrows-left-up', 'eyebrows-right-up', 'mouth-corner-puller', 'mouth-upward-retraction', 'mouth-depression', 'mouth-depression-retraction',
    'mouth-open', 'mouth-parling', 'mouth-part-later', 'mouth-pursing', 'mouth-compression', 'mouth-retraction', 'mouth-elevation', 'mouth-protusion', 'mouth-eversion']
def _asset(p):
    g = glob.glob(UD + '/' + p)
    if not g: raise FileNotFoundError(f'No character asset {p} - run scripts/setup.py')
    return g[0]
@functools.lru_cache(None)
def _obj(path, group=None):
    """Points, picture points, faces (n, 4; -1 = no fourth corner) of an .obj file."""
    P, U, F, T, on = [], [], [], [], group is None
    for l in open(path, encoding='utf8', errors='replace'):
        w = l.split()
        if not w: continue
        if w[0] == 'v': P.append([float(x) for x in w[1:4]])
        elif w[0] == 'vt': U.append([float(x) for x in w[1:3]])
        elif w[0] == 'g' and group: on = w[1] == group
        elif w[0] == 'f' and on:
            c = [(x.split('/') + [''])[:2] for x in w[1:]]; a, b = [int(x[0]) - 1 for x in c], [int(x[1]) - 1 if x[1] else 0 for x in c]
            for f, q in ((F, a), (T, b)): f += [q + [-1] * (4 - len(q))] if len(q) < 5 else [[q[0], q[i], q[i + 1], -1] for i in range(1, len(q) - 1)]
    return np.array(P), np.array(U or [[0, 0]]), np.array(F), np.array(T)
@functools.lru_cache(None)
def _target(name):
    w = [l.split() for l in gzip.open(f'{CORE}/targets/{name}.target.gz', 'rt') if l.strip() and l[0] != '#']; return np.array([int(x[0]) for x in w], int), np.array([[float(y) for y in x[1:4]] for x in w]).reshape(-1, 3)
@functools.lru_cache(None)
def _core():
    """The rest body: joints, bone weights, vertex groups."""
    J = lambda f: json.load(open(f'{CORE}/{f}', encoding='utf8')); rig = J('rigs/standard/rig.game_engine.json'); grp = {k: np.concatenate([np.arange(a, b + 1) for a, b in v]) for k, v in J('mesh_metadata/basemesh_vertex_groups.json').items() if k.startswith('joint')}
    names = []; add = lambda n: (add(rig[n]['parent']) if rig[n]['parent'] and rig[n]['parent'] not in names else None, n in names or names.append(n))
    for n in rig: add(n)
    P = _obj(f'{CORE}/3dobjs/base.obj', 'body')[0]; W = np.zeros((len(P), len(names) + 2), np.float32)   # the last two are the eyes
    for n, v in J('rigs/standard/weights.game_engine.json')['weights'].items():
        for i, w in v: W[i, names.index(n)] = w
    return rig, grp, names, W
def _macro(sex, age, race, muscle, weight, height):
    """Which body targets, and how much of each: the mixing rules of MakeHuman."""
    def mix(v, *k): i = min(len(k) - 2, int(v * (len(k) - 1))); u = v * (len(k) - 1) - i; return [(k[i], 1 - u), (k[i + 1], u)]
    ages = [('child', (.5 - age) / .3125), ('young', (age - .1875) / .3125)] if age < .5 else mix(age * 2 - 1, 'young', 'old'); T = [(f'macrodetails/{race}-{sex}-{a}', w) for a, w in ages]
    for a, wa in ages:
        for m, wm in mix(muscle, 'minmuscle', 'averagemuscle', 'maxmuscle'):
            for k, wk in mix(weight, 'minweight', 'averageweight', 'maxweight'):
                w = wa * wm * wk; n = f'{a}-{m}-{k}'; T += [(f'macrodetails/universal-{sex}-{n}', w), (f'macrodetails/proportions/{sex}-{n}-idealproportions', w * .5)]
                if height != .5: T.append((f'macrodetails/height/{sex}-{n}-{"max" if height > .5 else "min"}height', w * abs(height * 2 - 1)))
                if sex == 'female': T += [(f'breast/female-{n}-{c}-{f}', w * x * y) for c, x in mix(.42, 'mincup', 'averagecup', 'maxcup') for f, y in mix(.6, 'minfirmness', 'averagefirmness', 'maxfirmness') if (c, f) != ('averagecup', 'averagefirmness')]
    return [(n, w) for n, w in T if w > .01]
@functools.lru_cache(None)
def _clo(path):
    """A MakeHuman clothes file: which three body points each point hangs on, and what skin it hides."""
    I, B, O, D, H, part = [], [], [], set(), {}, ''
    for l in open(path, encoding='utf8', errors='replace'):
        w = l.split()
        if not w or w[0][0] == '#': continue
        if not w[0].lstrip('-').isdigit(): part = w[0] if 'verts' in w[0] else part; H[w[0]] = w[1:]; continue   # other words can stand between 'verts 0' and its numbers
        if part == 'verts': v = (w[:3], w[3:6], w[6:9]) if len(w) >= 9 else ([w[0]] * 3, (1, 0, 0), (0, 0, 0)); I.append([int(x) for x in v[0]]); B.append([float(x) for x in v[1]]); O.append([float(x) for x in v[2]])
        elif part == 'delete_verts':
            i = 0
            while i < len(w): r = i + 2 < len(w) and w[i + 1] == '-'; D.update(range(int(w[i]), int(w[i + 2 if r else i]) + 1)); i += 3 if r else 1
    return np.array(I), np.array(B), np.array(O), sorted(D), H
def _mhmat(path):
    d = {}
    for l in open(path, encoding='utf8', errors='replace'):
        w = l.split(None, 1)
        if len(w) == 2 and w[0] in ('diffuseTexture', 'normalmapTexture'): f = os.path.join(os.path.dirname(path), w[1].strip()); d[w[0]] = f if os.path.exists(f) else None
    return d
@functools.lru_cache(None)
def _lum(path):
    from PIL import Image
    a = np.asarray(Image.open(path).convert('RGBA').resize((256, 256)), float) / 255; c = a[a[..., 3] > .3][:, :3]; return float(((c @ (.2126, .7152, .0722)) ** 2.2).mean()) if len(c) else .3
def _edges(F):
    n = np.where(F >= 0, np.roll(F, -1, 1), -1); n[:, 2] = np.where(F[:, 3] < 0, F[:, 0], n[:, 2]); ok = F >= 0; return F[ok], n[ok], np.repeat(np.arange(len(F)), 4).reshape(-1, 4)[ok]
def _near(F, n): a, b, _ = _edges(F); return (sparse.coo_matrix((np.ones(len(a) * 2), (np.r_[a, b], np.r_[b, a])), (n, n)).tocsr() > 0).astype(float)
def _normals(P, F):
    d = np.where(F[:, 3] < 0, F[:, 2], F[:, 3]); X = np.cross(P[F[:, 2]] - P[F[:, 0]], P[d] - P[F[:, 1]]); X[F[:, 3] < 0] = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])[F[:, 3] < 0]; N = np.zeros_like(P)
    for k in range(4): ok = F[:, k] >= 0; np.add.at(N, F[ok, k], X[ok])
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-20)
def _smooth(F, FT, U, n):
    """One round of Catmull-Clark: matrix that makes the new points from the old ones, new faces, new picture points."""
    a, b, f = _edges(F); m = len(F); e = np.sort(np.stack([a, b], 1), 1); E, ie, ce = np.unique(e, axis=0, return_inverse=True, return_counts=True); ie = ie.ravel(); k = len(E); S = lambda v, r, c, s: sparse.coo_matrix((v, (r, c)), s).tocsr()
    size = np.bincount(f, minlength=m); FP = S(1 / size[f], f, a, (m, n)); mid = S(np.full(k * 2, .5), np.r_[np.arange(k), np.arange(k)], np.r_[E[:, 0], E[:, 1]], (k, n)); edge = ce < 2
    EP = sparse.diags(np.where(edge, 1, .5)) @ mid + sparse.diags(np.where(edge, 0, .25)) @ S(np.ones(len(f)), ie, f, (k, m)) @ FP
    val = np.maximum(np.bincount(a, minlength=n), 1); Qf = S(1 / val[a], a, f, (n, m)) @ FP; r = np.r_[E[:, 0], E[:, 1]]; c = np.r_[np.arange(k)] ; c = np.r_[c, c]; dg = np.maximum(np.bincount(r, minlength=n), 1); R = S(1 / dg[r], r, c, (n, k)) @ mid
    rim = np.zeros(n, bool); rim[E[edge].ravel()] = True; I = sparse.identity(n, format='csr'); D = lambda x: sparse.diags(np.where(rim, 0, x)); on = edge[c]; nb = np.maximum(np.bincount(r[on], minlength=n), 1)
    VP = D(1 / val) @ Qf + D(2 / val) @ R + D((val - 3) / val) @ I + sparse.diags(np.where(rim, .5, 0)) @ (I + S(1 / nb[r[on]], r[on], c[on], (n, k)) @ mid)
    pos = np.full(F.shape, -1); ok = F >= 0; pos[ok] = np.arange(len(a)); last = size[f] - 1; q = np.where(ok)[1]; prev = pos[f, np.where(q == 0, last, q - 1)]; nxt = pos[f, np.where(q == last, 0, q + 1)]
    uv = U[FT[ok]]; mean = np.zeros((m, 2)); np.add.at(mean, f, uv); mean /= size[:, None]; new = np.stack([a, n + ie, n + k + f, n + ie[prev]], 1); nuv = np.stack([uv, (uv + uv[nxt]) / 2, mean[f], (uv + uv[prev]) / 2], 1).reshape(-1, 2)
    return sparse.vstack([VP, EP, FP]).tocsr(), new, np.arange(len(nuv)).reshape(-1, 4), nuv
def _dense(P, F, N, step=.009):
    """Points all over a surface with their normals, for asking what lies over what."""
    d = np.where(F[:, 3] < 0, F[:, 2], F[:, 3]); C = [F[:, 0], F[:, 1], F[:, 2], d]; k = int(np.clip(np.percentile(np.linalg.norm(P[C[1]] - P[C[0]], axis=1), 90) / step, 1, 9)) + 1; o = [], []
    for u in np.linspace(0, 1, k):
        for v in np.linspace(0, 1, k):
            for A, r in zip((P, N), o): r.append((A[C[0]] * (1 - u) + A[C[1]] * u) * (1 - v) + (A[C[3]] * (1 - u) + A[C[2]] * u) * v)
    return cKDTree(np.vstack(o[0])), np.vstack(o[0]), np.vstack(o[1])
class Part:
    """One skinned piece of a person."""
    def __init__(s, key, P, F, FT, U, W, D, look, round_=False):
        s.key, s.P, s.F, s.FT, s.U, s.W, s.D, s.look, s.round_, s.gone = key, P, F, FT, U, W, D, look, round_, np.zeros(len(P), bool)
    def pack(s, faces):
        P, F, T, U, W, D = s.P, s.F, s.FT, s.U, s.W, {k: s.D[k] for k in faces if k in s.D and np.abs(s.D[k]).max() > 1e-5}; ok = ~(s.gone[np.maximum(F, 0)] & (F >= 0)).any(1)
        if s.round_: S, F, T, U = _smooth(F, T, U, len(P)); P = S @ P; W = S @ W; D = {k: S @ d for k, d in D.items()}; ok = np.repeat(ok, (s.F >= 0).sum(1))
        N = _normals(P, F); D = {k: (d, _normals(P + d, F) - N) for k, d in D.items()}; F, T = F[ok], T[ok]; c = np.stack([F.ravel(), T.ravel()], 1); c[c[:, 0] < 0] = -1; k, inv = np.unique(np.column_stack([c[:, 0], np.round(U[c[:, 1]] * 8192)]).astype(np.int64), axis=0, return_inverse=True); q = inv.reshape(-1, 4); first = np.zeros(len(k), int); first[inv.ravel()] = np.arange(len(c)); v = c[first, 0]
        tri = np.vstack([q[:, :3], q[F[:, 3] >= 0][:, [0, 2, 3]]]); w = np.asarray(W[v]); ix = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, ix, 1); ww /= ww.sum(1, keepdims=True) + 1e-9
        g = Geo(P[v], N[v], tri, uv=U[c[first, 1]]); g.bone, g.weight = ix.astype(np.uint16), ww; g.units = {k: (d[v], n[v]) for k, (d, n) in D.items()}; return g
def person(name, sex='f', age=.5, race='caucasian', muscle=.5, weight=.36, height=.5, skin=None, hair='long', hair_color='#3a2216',
           wear=(), brow=None, big_eyes=1.5, warm=(1.0, .97, .94), targets=None):
    """wear = [(asset glob or folder name, '#colour' or None, extra room in m (optional)), ...]. Returns the body object; its parent is the rig."""
    rig, grp, names, W0 = _core(); male = sex == 'm'; base, U, F, FT = _obj(f'{CORE}/3dobjs/base.obj', 'body'); M = base.copy()
    for n, w in _macro('male' if male else 'female', age, race, muscle, weight, height) + [(f'eyes/{s}-eye-scale-incr', big_eyes) for s in 'lr'] + list((targets or {}).items()): i, d = _target(n); M[i] += d * w
    turn = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1) * .1; nb = 13380; floor = turn(M[:nb])[:, 2].min(); world = lambda a: turn(a) - (0, 0, floor)
    D = {}
    for n in UNITS: i, d = _target(f'expression/units/caucasian/{n}'); x = np.zeros((len(M), 3)); x[i] = turn(d); D[n] = x
    body = Part('body', world(M[:nb]), F, FT, U, W0[:nb], {k: d[:nb] for k, d in D.items()}, dict(kind='skin'), True); parts = [body]
    def add(path, key, **look):
        path = _asset(path); I, B, O, hide, H = _clo(path); P, u, f, ft = _obj(os.path.join(os.path.dirname(path), ' '.join(H['obj_file']))); size = [abs(M[int(H[a + '_scale'][0]), i] - M[int(H[a + '_scale'][1]), i]) / float(H[a + '_scale'][2]) if a + '_scale' in H else 1 for i, a in enumerate('xyz')]
        P = world((M[I] * B[..., None]).sum(1) + O * size); r = np.repeat(np.arange(len(I)), 3); X = sparse.coo_matrix((B.ravel(), (r, I.ravel())), (len(I), len(M))).tocsr(); mm = _mhmat(os.path.join(os.path.dirname(path), ' '.join(H['material']))) if 'material' in H else {}
        look = dict(map=mm.get('diffuseTexture'), nor=mm.get('normalmapTexture') if key.startswith('wear') else None) | look; p = Part(key, P, f, ft, u, np.maximum(X @ W0, 0), {k: X @ d for k, d in D.items()} if key in ('lashes', 'brows', 'teeth') else {}, look); p.hide = hide; parts.append(p); return p
    e = add('eyes/high-poly/*.mhclo', 'eyes', kind='eyes'); add('eyelashes/eyelashes02/*.mhclo', 'lashes', kind='cut'); add('teeth/teeth_base/*.mhclo', 'teeth', kind='plain', tint='#e6d6bd', keep=.2, rough=.3)
    add(f"eyebrows/{brow or ('eyebrow009' if male else 'eyebrow001')}/*.mhclo", 'brows', kind='cut', tint=hair_color, keep=0, rough=.8)
    if hair: add(HAIR.get(hair, hair), 'hair', kind='cut', tint=hair_color, val=.6, rough=.5)
    layers = []
    for i, (w, col, *gap) in enumerate(wear): p = add(w if '/' in w else f'clothes/{w}/*.mhclo', f'wear{i}', kind='cloth', tint=col, rough=.8 if 'shoe' not in w else .45); p.soft = 'shirt' in w.lower(); p.gap = gap[0] if gap else 0; p.round_ = 'shoe' not in w; layers.append(p)
    # push clothes out of the body, and later garments (list the top last) out of earlier ones
    S = _smooth(F, FT, U, nb); BP = S[0] @ body.P; under = [((cKDTree(BP), BP, _normals(BP, S[1])), .004)]; cover = []
    for p in layers:
        A = _near(p.F, len(p.P)); a, b, _ = _edges(p.F); E, c = np.unique(np.sort(np.stack([a, b], 1), 1), axis=0, return_counts=True); rim = np.zeros(len(p.P), bool); rim[E[c < 2].ravel()] = True; deg = np.maximum(np.asarray(A.sum(1)), 1)
        for _ in range(3): rim |= (A @ rim) > 0   # hems are folded in: ironing the fold tears it
        for _ in range(10 if p.soft else 0): p.W = .5 * p.W + .5 * (A @ p.W) / deg   # a hem hangs together, it does not follow each thigh by itself
        for _ in range(14 if p.soft else 0): p.P = np.where(rim[:, None], p.P, .5 * p.P + .5 * (A @ p.P) / deg)   # iron out the ribs a tight library shirt copies from the body
        for (tree, Q, N), g in under * 2: d, i = tree.query(p.P); k = ((p.P - Q[i]) * N[i]).sum(1); m = (k < g + p.gap) & (d < .05); p.P[m] += N[i[m]] * (g + p.gap - k[m])[:, None]
        N = _normals(p.P, p.F); N = -N if (N * under[0][0][2][under[0][0][0].query(p.P)[1]]).sum() < 0 else N; s_ = _dense(p.P, p.F, N); under.append((s_, .015 if p.soft or 'suit' in p.key else .006)); cover.append(s_[0])
    # hide whatever is well under a later layer: it can never poke through while moving
    for li, p in enumerate([body] + layers[:-1]):
        N = _normals(p.P, p.F); cov = np.zeros(len(p.P), bool); A = _near(p.F, len(p.P))
        for tr in cover[li:]:
            for h in np.linspace(-.02, .06, 9): cov |= tr.query(p.P + N * h, distance_upper_bound=.0085)[0] < .0085
        for _ in range(4): cov |= (A @ cov) > 0   # close pinholes, then trim back to a margin at cuffs and hems
        for _ in range(6): cov &= ~((A @ ~cov) > 0)
        p.gone |= cov
    for p in layers:
        if 'shoe' in p.look.get('map', '') or not p.round_: body.gone[np.array([i for i in p.hide if i < nb], int)] = True
    # joints; each eyeball gets a bone of its own so it can aim
    J = world(M); at = lambda q: V(J[grp[q['cube_name']]].mean(0) if q['strategy'] == 'CUBE' else J[q['vertex_indices']].mean(0)); head = {n: at(rig[n]['head']) for n in names}; tail = {n: at(rig[n]['tail']) for n in names}; nm = names + ['eye_l', 'eye_r']; e.W[:] = 0
    for k, q in enumerate((e.P[:, 0] > 0, e.P[:, 0] <= 0)): e.W[q, len(names) + k] = 1; n = nm[len(names) + k]; head[n] = tail[n] = V((e.P[q].min(0) + e.P[q].max(0)) / 2)
    skin = skin or f"{'young' if age < .62 else 'middleage' if age < .8 else 'old'}_{race}_{'male' if male else 'female'}"; body.look.update(map=_mhmat(_asset(f'skins/{skin}/*.mhmat'))['diffuseTexture'], warm=warm); e.look['map'] = f'{UD}/eyes/materials/brown_eye.png'
    r = Obj(name + '_Rig'); b = Obj(name, 'skin', parts); b.parent = r; b.names, b.head, b.tail, b.up = nm, head, tail, {n: rig[n]['parent'] for n in names} | {'eye_l': 'head', 'eye_r': 'head'}; return b

# ---------- hand the scene to the page ----------
def save():
    """Write PROJECT/scene/scene.json and scene.bin. Every moving thing is sampled twice per frame: shutter open and shutter shut, so motion blur is right."""
    out = os.path.join(os.environ['PROJECT'], 'scene'); os.makedirs(out, exist_ok=True); N = sc.frame_end; ts = []; blob = open(os.path.join(out, 'scene.bin.part'), 'wb'); done, kept = {}, []; pos = 0   # kept: an id is only unique while its mesh lives
    for f in range(N):   # a cut between two frames belongs to the frame the camera cuts on: nothing may smear over it
        a, b = f / FPS, (f + .5) / FPS
        for c in sc['cuts']:
            if round(c * FPS) == f: a = max(a, c + 1e-4); b = max(a, b)
            elif round(c * FPS) == f + 1: b = min(b, max(a, c - 1e-4))
        ts += [a, b]
    objs = [o for o in sc.objects if o.kind != 'empty' or any(c.kind != 'empty' for c in o.children_recursive)]; heap = {}
    def still(o): return not o.ch and not o.follow and (o.parent is None or still(o.parent))
    melt = {o for o in objs if o.kind == 'mesh' and o.data.morph is None and not o.hide_render and still(o)}
    for o in [o for o in objs if o in melt and all(c in melt for c in o.children_recursive)]:   # melt everything that never moves into one mesh per material and place: far fewer things to draw
        M = o.mw().m; g = o.data; objs.remove(o); W = g.pos @ M[:3, :3].T + M[:3, 3]; n = g.nrm @ np.linalg.inv(M[:3, :3]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-20; room = tuple(np.round(W.mean(0) / 12).astype(int))
        for a, c, k in g.groups: t = g.tri.reshape(-1)[a:a + c]; u, inv = np.unique(t, return_inverse=True); inv = inv.reshape(-1, 3); heap.setdefault((o.mats[k].name, room), []).append((W[u], n[u], g.pos[u], inv[:, ::-1] if np.linalg.det(M[:3, :3]) < 0 else inv, o.mats[k]))
    for (name, _), L in heap.items(): off = np.cumsum([0] + [len(p[0]) for p in L]); g = Geo(*(np.vstack([p[i] for p in L]) for i in (0, 1)), np.vstack([p[3] + k for p, k in zip(L, off)])); g.place = np.vstack([p[2] for p in L]); o = Obj('still ' + name, 'mesh', g, [L[0][4]]); objs.append(o)
    def put(a, kind=np.float32):
        nonlocal pos
        a = np.ascontiguousarray(a, kind); r = [{'f': 'f', 'u': 'u' if a.itemsize == 4 else 'h' if a.itemsize == 2 else 'b'}[a.dtype.kind], pos, a.size]; b = a.tobytes(); b += b'\0' * (-len(b) % 4); blob.write(b); pos += len(b); return r
    used = {}; mi = lambda m: used.setdefault(m.name, (len(used), m))[0]
    def geom(g):
        if id(g) not in done: kept.append(g); done[id(g)] = dict(pos=put(g.pos), nrm=put(g.nrm), tri=put(g.tri, np.uint32), groups=[list(map(int, x)) for x in g.groups]) | ({'uv': put(g.uv)} if g.uv is not None else {}) | ({'morph': put(g.morph - g.pos)} if g.morph is not None else {}) | ({'place': put(g.place)} if hasattr(g, 'place') else {})
        return done[id(g)]
    num = lambda o, k: dict(v=float(o.val(k, 0))) | ({'a': put([o.val(k, t) for t in ts[::2]])} if k in o.ch else {})
    index = {o: i for i, o in enumerate(objs)}; O = []
    for o in objs:
        d = dict(name=o.name, kind=o.kind, up=index[o.parent] if o.parent and not o.follow else -1); vis = [not o.val('hide_render', t) for t in ts[::2]] if 'hide_render' in o.ch else None; d['vis'] = put(vis, np.uint8) if vis else not o.hide_render
        def trs(t):
            if o.follow: m = o.mw(t); return (*m.translation, *(lambda q: (q.x, q.y, q.z, q.w))(m.to_quaternion()), *m.to_scale())
            q = o.turn(t); return (*o.val('location', t), q.x, q.y, q.z, q.w, *o.val('scale', t))
        if o.follow or any(k in o.ch for k in TYPES):
            kids = [vis] + [0 if 'hide_render' not in c.ch else [not c.val('hide_render', t) for t in ts[::2]] for c in o.children_recursive]; on = None if vis is None or any(k == 0 for k in kids) else np.any(kids, 0); a = []
            for i, t in enumerate(ts): a.append(trs(t) if on is None or on[i // 2] or not a else a[-1])
            d['trs'] = put(a)
        d['at'] = trs(0)
        if o.kind in ('mesh', 'text', 'lib'): d['mats'] = [mi(m) for m in o.mats]
        if o.kind == 'mesh': d['geo'] = geom(o.data)
        if o.kind in ('text', 'lib'): d |= o.data
        if o.kind == 'mesh' and o.data.morph is not None: d['morph'] = num(o, 'morph')
        if o.kind == 'light': d |= dict(type=o.type, col=hexc(o.color), size=o.size, energy=num(o, 'energy'))
        if o.kind == 'skin':
            a = o.actor; bones = []
            for i, t in enumerate(ts): bones.append(a.sample(t) if vis is None or vis[i // 2] or not bones else bones[-1])
            W = {u: [a.weight(u, t) for t in ts[::2]] for u in UNITS}; W = {u: w for u, w in W.items() if max(w) > 0}; d['bones'] = put(bones); d['rest'] = put([list(o.head[n]) for n in o.names]); d['units'] = [put(w) for w in W.values()]; d['parts'] = []
            for p in o.data:
                g = p.pack(W); q = geom(g) | dict(bone=put(g.bone, np.uint16), weight=put(g.weight), units=[]); L = p.look; q['look'] = {k: v for k, v in L.items() if v is not None} | {k: url(L[k]) for k in ('map', 'nor') if L.get(k)} | ({'tint': hexc(L['tint'])} if L.get('tint') else {}) | ({'lum': _lum(L['map'])} if L.get('map') else {})
                for u in W: x, n = g.units.get(u, (np.zeros((0, 3)),) * 2); ix = np.flatnonzero(np.abs(x).max(1) + np.abs(n).max(1) > 1e-5) if len(x) else []; q['units'].append([put(ix, np.uint32), put(x[ix]), put(n[ix])] if len(ix) else None)
                d['parts'].append(q)
        O.append(d)
    M = [dict(name=m.name) | {k: v for k, v in m.p.items() if k != 'values'} | dict(values={k: num(v, 'value') for k, v in m.p.get('values', {}).items()}) for _, m in sorted(used.values(), key=lambda x: x[0])]
    cam = sc.camera; C = dict(lens=cam.lens, near=cam.near, keys=put([cam.at(t) for t in ts])); blob.close(); os.replace(os.path.join(out, 'scene.bin.part'), os.path.join(out, 'scene.bin'))
    with open(os.path.join(out, 'scene.json'), 'w') as f: json.dump(dict(fps=FPS, frames=N, objects=O, mats=M, camera=C, world=sc.world, rooms=sc.rooms, exposure=sc.exposure), f, default=lambda x: x.item() if hasattr(x, 'item') else list(x))
    print(f'OUT end scene: {N} frames, {len(O)} objects, {pos / 1e6:.0f} MB')

for _f in ('actor.py', 'stage.py', 'world.py'):
    _p = os.path.join(SKILL, 'engine', _f); exec(compile(open(_p, encoding='utf8').read(), _p, 'exec'))
