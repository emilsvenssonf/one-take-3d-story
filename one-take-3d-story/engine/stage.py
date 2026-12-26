# ---------- set, props, light, camera: exec'd after actor.py ----------
def cube(size, bevel=0, seg=3):
    """Box round its own middle, edges rounded by bevel."""
    if not bevel: s = np.array(list(np.ndindex(2, 2, 2))) - .5; return geo(s * size, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], split=None)
    a = np.tan(np.linspace(0, math.pi / 4, seg + 1)); u = np.r_[-a[::-1], a]; sg = np.r_[-np.ones(seg + 1), np.ones(seg + 1)]; n = len(u); P, N, T = [], [], []; h = np.array(size) / 2 - bevel; I = np.arange(n * n).reshape(n, n); q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); t = np.vstack([q[:, :3], q[:, [0, 2, 3]]])
    for ax in range(3):
        for d in (1, -1):
            x, y = (ax + 1) % 3, (ax + 2) % 3; D = np.zeros((n, n, 3)); D[..., ax] = d; D[..., x] = u[:, None]; D[..., y] = u; D /= np.linalg.norm(D, axis=2, keepdims=True); C = np.zeros((n, n, 3)); C[..., ax] = d * h[ax]; C[..., x] = sg[:, None] * h[x]; C[..., y] = sg * h[y]
            T.append((t if d > 0 else t[:, ::-1]) + len(P) * n * n); P.append((C + D * bevel).reshape(-1, 3)); N.append(D.reshape(-1, 3))
    return Geo(np.vstack(P), np.vstack(N), np.vstack(T))
def box(name, size, loc, m, bevel=.006, rot=0, origin='center'):
    """size (x, y, z); loc = centre, or centre of the bottom with origin='base'."""
    g = cube(size, bevel and min(bevel, min(size) * .4))
    if origin == 'base': g.pos = g.pos + (0, 0, size[2] / 2)
    o = mesh(name, g, m, loc); o.rotation_euler = (0, 0, rad(rot)); return o
def lathe(name, prof, loc, m, seg=48, solid=0):
    """Round prop from [(radius, height), ...], bottom to top: plates, cups, glasses, lamps, table legs."""
    p = np.array(prof, float)
    if solid: d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12; p = np.vstack([p, (p + np.stack([-d[:, 1], d[:, 0]], 1) * solid)[::-1], p[:1]]); p[:, 0] = np.maximum(p[:, 0], 0)
    a = np.arange(seg) * math.tau / seg; R, k = [], 0; P = []
    for r, z in p: n = 1 if r < 1e-5 else seg; R.append(np.full(seg, k) if n == 1 else np.arange(k, k + seg)); P += [(r * c, r * s, z) for c, s in zip(np.cos(a[:n]), np.sin(a[:n]))]; k += n
    return mesh(name, geo(P, np.vstack([np.stack([u, np.roll(u, -1), np.roll(v, -1), v], 1) for u, v in zip(R, R[1:])])), m, loc)
def tube(name, pts, r, m, cyclic=False):
    P = [V(p) for p in pts]; n = len(P); k = 1 if n == 2 else 6; N = n if cyclic else n - 1; C = []
    tan = lambda i: (P[(i + 1) % n] - P[i - 1]) / 2 if cyclic or 0 < i < n - 1 else (P[1] - P[0]) if i == 0 else (P[-1] - P[-2])
    for i in range(N):
        a, b, ta, tb = P[i], P[(i + 1) % n], tan(i), tan((i + 1) % n)
        for j in range(k): u = j / k; C.append(a * (2 * u ** 3 - 3 * u * u + 1) + ta * (u ** 3 - 2 * u * u + u) + b * (3 * u * u - 2 * u ** 3) + tb * (u ** 3 - u * u))
    if not cyclic: C.append(P[-1])
    M = len(C); D = [(C[(i + 1) % M] - C[i - 1] if cyclic or 0 < i < M - 1 else C[1] - C[0] if i == 0 else C[-1] - C[-2]).normalized() for i in range(M)]; x = D[0].cross((0, 0, 1) if abs(D[0].z) < .9 else (1, 0, 0)); R = []
    for c, d in zip(C, D): x = (x - d * x.dot(d)).normalized(); y = d.cross(x); R.append([c + (x * math.cos(w) + y * math.sin(w)) * r for w in np.arange(10) * math.tau / 10])
    q = [(i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) % M * 10 + (j + 1) % 10, (i + 1) % M * 10 + j) for i in range(M if cyclic else M - 1) for j in range(10)]; return mesh(name, geo([p for r_ in R for p in r_], q, split=60), m)
def text(name, body, loc, size, m, rot=(90, 0, 0), depth=.004, font=None, parent=None, line=1.0):
    """line = distance between lines, 1 = normal. font = a .ttf file."""
    o = Obj(name, 'text', dict(body=body, size=size, depth=depth, line=line, font=url(font or os.path.join(SKILL, 'assets', 'Poppins-Bold.ttf'))), [m], loc); o.rotation_euler = [rad(a) for a in rot]; o.parent = parent; return o
def lib(asset, loc, rot=0, height=None, name=None):
    """A Poly Haven model from the cache, standing on loc. height rescales it (m)."""
    f = glob.glob(f'{LIB}/{asset}/**/*.gltf', recursive=True)
    if not f: raise FileNotFoundError(f'{asset} not in the cache: python -I scripts/polyhaven.py get {asset} --to "{LIB}/{asset}" --res 1k')
    o = Obj(name or asset, 'lib', dict(src=url(f[0]), height=height), loc=loc); o.rotation_euler = (0, 0, rad(rot)); return o
def texture(asset, name=None, size=1.0, tint=None, rough=None, coat=0):
    """Poly Haven texture set as a world-scale box-projected material. size = metres per tile."""
    fs = [f for f in glob.glob(f'{LIB}/{asset}/**/*.*', recursive=True) if f.lower().endswith(('.jpg', '.png'))]; pick = lambda *k: next((url(f) for f in fs if any(x in os.path.basename(f).lower() for x in k)), None)
    if not pick('diff', '_col'): raise FileNotFoundError(f'texture {asset} not in {LIB}')
    return Mat(name or asset, col=tint or (1, 1, 1), rough=rough, coat=coat, size=size, tex=dict(diff=pick('diff', '_col'), nor=pick('nor_gl', 'nor'), rough=None if rough is not None else pick('rough', '_arm')))

def room(w=7.5, d=6.5, h=3.1, at=(0, 0), wall='#1c7f86', low='#6a3323', trim='#b87444', ceiling='#cfc6b8', floor=None, openings=None, rail=1.02, name='Room'):
    """Room centred on `at`. openings = {'N': [(offset, width, z0, z1, kind)], ...}; N = +Y, S = -Y, E = +X, W = -X;
    offset runs left to right as seen from inside; kind = window | door | open. Every wall exists, because the camera turns all the way round."""
    W_, L_, T_ = mat(name + '_wall', wall, .55, bump=.12, scale=90), mat(name + '_low', low, .45, coat=.15), mat(name + '_trim', trim, .35, coat=.3)
    fl = box(name + '_floor', (w, d, .1), (at[0], at[1], -.05), floor or texture('wood_floor', name + '_floorwood', 2.2, (.40, .29, .23), None, .4), 0); box(name + '_ceil', (w, d, .1), (at[0], at[1], h + .05), mat(name + '_ceiling', ceiling, .8), 0)
    root = {'N': (0, d / 2, 0, w), 'S': (0, -d / 2, 180, w), 'E': (w / 2, 0, -90, d), 'W': (-w / 2, 0, 90, d)}; sc.rooms.append(dict(at=list(at), w=w, d=d, h=h))
    for side, (x, y, yaw, L) in root.items():
        q = Matrix.Translation((at[0] + x, at[1] + y, 0)) @ Matrix.Rotation(rad(yaw), 4, 'Z'); ops = sorted((openings or {}).get(side, []))
        def slab(n, x0, x1, z0, z1, m, th=.12, off=.06, bev=0):
            if x1 - x0 < .005 or z1 - z0 < .005: return
            o = box(f'{name}_{side}_{n}', (x1 - x0, th, z1 - z0), (0, 0, 0), m, bev); o.matrix_world = q @ Matrix.Translation(((x0 + x1) / 2, off, (z0 + z1) / 2)); return o
        def band(n, z0, z1, m, th, off, bev=0):
            c = -L / 2
            for o in ops:
                a, b = o[0] - o[1] / 2, o[0] + o[1] / 2
                if o[2] < z1 and o[3] > z0: slab(n, c, a, z0, z1, m, th, off, bev); c = b
            slab(n, c, L / 2, z0, z1, m, th, off, bev)
        zs = sorted({0, h, rail} | {z for o in ops for z in (o[2], o[3])})
        for a, b in zip(zs, zs[1:]): band('wall', a, b, L_ if b <= rail + .001 else W_, .12, .06)
        band('rail', rail - .02, rail + .045, T_, .04, -.02, .008); band('base', 0, .11, T_, .03, -.015, .006); slab('crown', -L / 2, L / 2, h - .13, h - .05, T_, .07, -.035, .015); slab('crown2', -L / 2, L / 2, h - .05, h, T_, .11, -.055, .015)
        n = int(L / .42)
        for i in range(1, n):   # panel grooves below the rail
            gx = -L / 2 + i * L / n
            if not any(o[0] - o[1] / 2 - .03 < gx < o[0] + o[1] / 2 + .03 and o[2] < rail for o in ops): slab('groove', gx - .008, gx + .008, .11, rail - .02, mat(name + '_groove', '#3f1d14', .6), .012, -.004)
        for ox, ow, z0, z1, kind in ops:
            a, b = ox - ow / 2, ox + ow / 2; F = .07
            for r_ in ((a - F, a, z0, z1 + F), (b, b + F, z0, z1 + F), (a - F, b + F, z1, z1 + F)) + (((a - F, b + F, z0 - F, z0),) if z0 > .05 else ()): slab('frame', *r_, T_, .17, .045, .01)
            if kind == 'open': continue
            cols = 2 if ow < 1.3 else 4; rows = max(2, round((z1 - z0) / .45)); lo = z0 + (.35 if kind == 'door' else 0)
            if kind == 'door': slab('kick', a, b, z0, lo, T_, .05, .05, .008)
            for i in range(1, cols): g = a + i * ow / cols; k = .03 if i == cols // 2 else .012; slab('mull', g - k, g + k, z0, z1, T_, .05, .05, .005)
            for i in range(1, rows): g = lo + i * (z1 - lo) / rows; slab('mull', a, b, g - .011, g + .011, T_, .04, .05, .004)
    return fl
def light(name, kind, loc, power, col='#ffffff', size=.1):
    """kind point | area | sun. power as on a real lamp's light (point, area: W of light, sun: W/m2). Change it over time with step(lamp, 'energy', ...)."""
    o = Obj(name, 'light', loc=loc); o.data = o; o.type, o.energy, o.color, o.size = kind, power, col, size; return o
def aim(o, d): o.rotation_euler = V(d).to_track_quat('-Z', 'Y').to_euler(); return o
def window_light(side_pt, look, size=(1.4, 1.6), power=160, col='#dcecff'): return aim(light('WindowLight', 'area', side_pt, power, col, size), V(look) - V(side_pt))
def pendant(x, y, ceil=3.1, drop=.75, power=22):
    blk = mat('LampBlack', '#15161a', .3, coat=.6); z = ceil - drop; lathe('Lamp_rose', [(.0, ceil), (.07, ceil), (.07, ceil - .03), (0, ceil - .03)], (x, y, 0), blk); tube('Lamp_cord', [(x, y, ceil), (x, y, z)], .005, blk)
    lathe('Lamp_shade', [(.02, .02), (.05, .0), (.13, -.06), (.135, -.075)], (x, y, z), blk, solid=.004); lathe('Lamp_glass', [(.115, -.07), (.12, -.13), (.09, -.21), (.05, -.225)], (x, y, z), mat('LampGlass', '#ffffff', .03, trans=1), solid=.002); lathe('Lamp_bulb', [(0, -.19), (.035, -.18), (.052, -.14), (.03, -.09), (.018, -.06)], (x, y, z), mat('Bulb', '#ffd9a0', emit=16))
    light('LampLight', 'point', (x, y, z - .3), power, (1, .74, .48), .08)
def string_lights(a, b, n=5, sag=.10, step=.22):
    a, b = V(a), V(b); m = mat('StringBulb', '#ffcf8a', emit=11); T = max(2, int((b - a).length / step)); f = lambda u: a.lerp(b, u) - V((0, 0, sag * abs(math.sin(math.pi * n * u)))); tube('String_wire', [f(i / (T * 2)) for i in range(T * 2 + 1)], .0025, mat('Wire', '#20302e', .6))
    s = lathe('String_bulbs', [(.017 * math.sin(w), -.017 * math.cos(w)) for w in np.linspace(0, math.pi, 7)], (0, 0, 0), m, 10); g = s.data; C = np.array([list(f(i / T) - V((0, 0, .02))) for i in range(T + 1)]); k = len(g.pos)
    s.data = Geo((C[:, None] + g.pos).reshape(-1, 3), np.tile(g.nrm, (T + 1, 1)), (np.arange(T + 1)[:, None, None] * k + g.tri).reshape(-1, 3)); return s
def art(loc, yaw, w=.6, h=.8, kind=0, frame='#b5622e', cols=('#e8e0d0', '#d9472b', '#f0b43a', '#27476b', '#1c1c22')):
    """Framed abstract picture. loc = centre on the wall face, yaw = degrees the picture faces (0 = toward -Y). kind 0 rings, 1 blocks, 2 arches, 3 sun."""
    q = Matrix.Translation(V(loc)) @ Matrix.Rotation(rad(yaw), 4, 'Z'); e = empty('Art'); e.matrix_world = q; mm = [mat('Art_' + c, c, .6) for c in cols]
    def put(o): o.parent = e; return o
    put(box('Art_frame', (w + .07, .035, h + .07), (0, -.018, 0), mat('ArtFrame_' + frame, frame, .4, coat=.3), .008)); put(box('Art_paper', (w, .01, h), (0, -.034, 0), mm[0], 0))
    def disc(r, x, z, m, i): o = put(lathe('Art_disc', [(0, 0), (r, 0), (r, .002), (0, .002)], (x, -.040 - i * .0022, z), m)); o.rotation_euler.x = rad(90)
    if kind == 0: [disc(w * .40 * (1 - i * .19), 0, 0, mm[[4, 1, 0, 3, 2][i]], i) for i in range(5)]
    elif kind == 1:
        for x, z, a, b, c in ((-.25, .22, .46, .5, 1), (.25, .3, .46, .34, 2), (-.25, -.27, .46, .4, 3), (.25, -.17, .46, .54, 0), (.25, -.36, .3, .12, 4)): put(box('Art_block', (w * a, .004, h * b), (x * w, -.041, z * h), mm[c], 0))
    elif kind == 2:
        for i in range(4): r = w * .42 * (1 - i * .24); disc(r, 0, -h * .02, mm[[3, 2, 1, 0][i]], i); put(box('Art_leg', (2 * r, .002, h * .36), (0, -.040 - i * .0022, -h * .2), mm[[3, 2, 1, 0][i]], 0))
    else: disc(w * .27, 0, h * .12, mm[1], 0); put(box('Art_hill', (w, .004, h * .3), (0, -.043, -h * .35), mm[3], 0)); put(box('Art_hill2', (w * .7, .004, h * .12), (0, -.046, -h * .16), mm[2], 0))
    return e
def table_round(x, y, r=.55, h=.75, m=None):
    b = mat('TableBlack', '#101114', .12, coat=1); lathe('Table_leg', [(0, .0), (.27, 0), (.27, .02), (.04, .045), (.035, h - .04), (.12, h - .03), (0, h - .03)], (x, y, 0), b); return lathe('Table_top', [(0, h - .035), (r - .01, h - .035), (r, h - .028), (r, h - .008), (r - .008, h), (0, h)], (x, y, 0), m or texture('wood_floor', 'TableWood', 1.6, (.50, .28, .18), .25, .5), 72)
def desk(x, y, w=1.5, d=.75, h=.75, rot=0, top=None, body='#e9e2d5'):
    e = empty('Desk'); B = mat('Desk_body_' + body, body, .4, coat=.3); ps = [box('Desk_top', (w, d, .04), (0, 0, h - .02), top or texture('wood_floor', 'DeskWood', 1.6, (.42, .27, .19), .28, .5), .01)] + [box('Desk_side', (.04, d - .06, h - .04), (s * (w / 2 - .06), 0, (h - .04) / 2), B) for s in (-1, 1)] + [box('Desk_back', (w - .16, .025, h * .5), (0, -d / 2 + .1, h * .68), B)]
    for p in ps: p.parent = e
    e.location = (x, y, 0); e.rotation_euler.z = rad(rot); return e
def chair_wood(x, y, rot=0, seat=.46, m=None):
    """Spindle chair. rot 0 faces -Y like an actor with face=0."""
    m = m or mat('ChairOak', '#b9783c', .35, coat=.4, bump=.05); e = empty('Chair'); P = []
    s = lathe('Chair_seat', [(0, seat - .035), (.19, seat - .035), (.215, seat - .02), (.215, seat - .006), (.2, seat), (0, seat - .008)], (0, 0, 0), m); P.append(s)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): P.append(tube('Chair_leg', [(a * .13, b * .13, seat - .03), (a * .19, b * .2, 0)], .014, m))
    for i in range(6): t = (i - 2.5) / 2.5; P.append(tube('Chair_spindle', [(t * .15, .17 - .03 * t * t, seat - .01), (t * .19, .245 - .05 * t * t, seat + .43)], .008 if abs(t) < 1 else .012, m))
    P.append(tube('Chair_rail', [(-.215, .195, seat + .43), (0, .255, seat + .455), (.215, .195, seat + .43)], .019, m))
    for p in P: p.parent = e
    e.location = (x, y, 0); e.rotation_euler.z = rad(rot); return e
def office_chair(x, y, rot=0, seat=.47, col='#d9662f'):
    c = mat('OfficeChair_' + col, col, .55, bump=.2, scale=300); k = mat('ChairBlack', '#14151a', .3, coat=.4); e = empty('OfficeChair'); P = [box('OC_seat', (.48, .46, .08), (0, .02, seat - .045), c, .035), box('OC_back', (.44, .07, .5), (0, .27, seat + .40), c, .032), lathe('OC_post', [(.03, .08), (.03, seat - .08)], (0, 0, 0), k), box('OC_arm', (.05, .05, .4), (0, .30, seat + .10), k, .01)]
    for i in range(5): a = i * math.tau / 5; P += [tube('OC_star', [(0, 0, .10), (.28 * math.cos(a), .28 * math.sin(a), .065)], .017, k), lathe('OC_wheel', [(0, 0), (.028, 0), (.03, .028), (.028, .056), (0, .056)], (.28 * math.cos(a), .28 * math.sin(a), 0), k, 16)]
    for p in P: p.parent = e
    e.location = (x, y, 0); e.rotation_euler.z = rad(rot); return e
def laptop(x, y, z, rot=0, col='#aeb4ba', screen='#bfe3ff'):
    """Slim laptop. rot 0: the user sits on the +Y side, like an actor with face=0."""
    m = mat('LaptopShell', col, .3, metal=.7); e = empty('Laptop'); P = [box('LT_base', (.31, .215, .014), (0, 0, .007), m, .005), box('LT_keys', (.27, .10, .002), (0, .0 - .02, .0148), mat('LT_keys', '#1b1d22', .5), 0)]
    lid = empty('LT_lid'); lid.parent = e; lid.location = (0, -.107, .012); lid.rotation_euler.x = rad(18)
    for p in (box('LT_back', (.31, .008, .205), (0, 0, .1025), m, .004), box('LT_screen', (.29, .001, .18), (0, .0046, .106), mat('LT_screen_' + screen, screen, .2, emit=1.4), 0), lathe('LT_logo', [(0, 0), (.016, 0), (.016, .001), (0, .001)], (0, -.0042, .11), mat('LT_logo', '#eef2f5', .2, emit=.5))): p.parent = lid
    lid.children[-1].rotation_euler.x = rad(90)
    for p in P: p.parent = e
    e.location = (x, y, z); e.rotation_euler.z = rad(rot); return e
def mug(x, y, z, col='#f2c230'): 
    m = mat('Mug_' + col, col, .15, coat=1); o = lathe('Mug', [(0, .004), (.034, 0), (.040, .006), (.041, .092), (.038, .095), (.036, .09), (.035, .01), (0, .008)], (x, y, z), m); h = tube('Mug_handle', [(.039, 0, .075), (.066, 0, .068), (.068, 0, .036), (.039, 0, .022)], .0055, m); h.parent = o; return o
def plate(x, y, z, r=.13): return lathe('Plate', [(0, .003), (r * .62, .003), (r, .016), (r, .02), (r * .62, .008), (0, .008)], (x, y, z), mat('China', '#eef0f0', .12, coat=1))
def carton(name, size, loc, rot=0, th=.006, flaps=True):
    """Open cardboard box; origin at the centre of its base. One mesh, so hold() can carry it."""
    x, y, z = size; P, Q = [], []
    def b(sz, c, r=None): k = len(P); M = Matrix.Translation(c) @ (r or Matrix()) @ Matrix.Diagonal((*sz, 1)); P.extend(M @ V(v) for v in np.array(list(np.ndindex(2, 2, 2))) - .5); Q.extend([k + i for i in f] for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)))
    b((x, y, th), (0, 0, th / 2))
    for s in (-1, 1):
        b((x, th, z), (0, s * y / 2, z / 2)); b((th, y, z), (s * x / 2, 0, z / 2))
        if flaps:
            f = y * .42; A = Matrix.Rotation(rad(s * -28), 4, 'X'); b((x * .98, f, th), V((0, s * y / 2, z)) + A @ V((0, s * f / 2, 0)), A)
            B = Matrix.Rotation(rad(s * 35), 4, 'Y'); b((f, y * .98, th), V((s * x / 2, 0, z)) + B @ V((s * f / 2, 0, 0)), B)
    o = mesh(name, geo(P, Q, split=None), mat('Cardboard', '#b07a43', .85, bump=.25, scale=160), loc); o.rotation_euler = (0, 0, rad(rot)); return o

# ---------- light and world ----------
def _sky(f):
    """Read a sky picture once: keeps it small in the cache and takes the sun out, because a thing that small and bright must be a lamp. Returns (file, width, height, sun direction in the picture, sun light)."""
    b = f[:-4] + '.onetake'
    if not os.path.exists(b + '.json'):
        import tempfile; sys.path.insert(0, os.path.join(SKILL, 'scripts')); from render import draw
        with tempfile.TemporaryDirectory() as d: draw(os.environ['PROJECT'], [], (64, 64), 1, d, sky=url(f)); g = glob.glob(d + '/*.png')[0]; w = int(os.path.basename(g)[:-4]); h = w // 2; a = np.fromfile(g, np.float32).reshape(h, w, 4)[::-1, :, :3]
        if w == 8192: w, h = 4096, 2048; a = a.reshape(h, 2, w, 2, 3).mean((1, 3))
        a = np.nan_to_num(np.maximum(a, 0)); L = a.max(2); lim = max(12, float(np.percentile(L, 99.5)) * 1.5); k = np.minimum(1, lim / np.maximum(L, 1e-6))[..., None]; lost = a * (1 - k); el = math.pi * (.5 - (np.arange(h) + .5) / h); az = math.tau * (.5 - (np.arange(w) + .5) / w); dA = np.cos(el)[:, None, None] * (math.pi / h) * (math.tau / w); E = (lost * dA).sum((0, 1)); m = lost.sum(2) * dA[..., 0]
        if not L.any(): raise RuntimeError(f'{f} came out black')
        d = [float((m * x).sum()) for x in (np.cos(el)[:, None] * np.cos(az), np.cos(el)[:, None] * np.sin(az), np.sin(el)[:, None])]; o = np.ones((h, w, 4), np.float16); o[..., :3] = a * k; o.tofile(b + '.f16')
        with open(b + '.json', 'w') as g: json.dump(dict(w=w, h=h, dir=d, sun=E.tolist()), g)
    j = json.load(open(b + '.json')); return b + '.f16', j['w'], j['h'], V(j['dir']).normalized(), V(j['sun'])
def _hdri(hdri):
    f = max(glob.glob(f'{LIB}/{hdri}/**/*.exr', recursive=True), key=os.path.getsize, default=None)
    if not f: raise FileNotFoundError(f'HDRI {hdri} not in {LIB}')
    return _sky(f)
def world(hdri='wide_street_02', rot=0, strength=1.0): f, w, h, _, _ = _hdri(hdri); sc.world = dict(sky=url(f), w=w, h=h, rot=rad(rot), strength=strength)
def soft_ceiling(x, y, w, d, z=3.0, power=110, col='#ffe6c8'): return light('CeilingSoft', 'area', (x, y, z), power, col, (w, d))
def sun(direction=(.6, -.9, -.55), power=3.5, col='#ffd9a8', angle=2): return aim(light('Sun', 'sun', (0, 0, 0), power, col, rad(angle)), direction)
def look(exposure=-.15): sc.exposure = exposure

# ---------- timing ----------
def words(project): return json.load(open(os.path.join(project, 'voice', 'words.json'), encoding='utf8'))
def T(word, n=1, end=False, _c={}):
    """Second at which the n-th `word` starts (or ends) in the voice."""
    if not _c: _c['w'] = words(os.environ['PROJECT'])
    f = lambda x: ''.join(c for c in x.lower() if c.isalnum()); h = [w for w in _c['w'] if f(w['w']) == f(word)]
    if len(h) < n: raise ValueError(f'"{word}" #{n} is not in the voice')
    return h[n - 1]['e' if end else 's']

# ---------- the one-take camera ----------
def camera(fov=112, fstop=2.0):
    """Curved wide lens. fov = vertical degrees across the 9:16 frame."""
    o = sc.camera = Obj('OneTake'); o.lens, o.fov, o.fstop, o.near = 'curved', fov, fstop, .02; f = light('CameraFill', 'area', (-.35, .45, .15), 7, (1, .93, .84), (.7, .7)); f.parent = o; f.rotation_euler = (rad(-14), rad(-10), 0); return o
def _film(cam, end, at):
    """at(t) -> place, turn, vertical degrees, focus distance, f-stop."""
    cam.quat = True; at = functools.lru_cache(8)(at); cam.at = lambda t: (lambda p, q, *r: (p.x, p.y, p.z, q.x, q.y, q.z, q.w, *r))(*at(t)); sc.frame_end = round(end * FPS)
    for i, k in enumerate(('location', 'rotation_quaternion')): cam.ch[k] = Chan(); cam.ch[k].rule(0, end + 1, lambda t, i=i: tuple(at(t)[i]))
    return cam
def take(cam, holds, end, whip=.42, shake=.35):
    """holds = [(t, pos, look, opts)]: from second t the camera is AT pos looking at look, and drifts until the next hold.
    opts: to = drift end position, look2 = drift end target, roll = degrees, roll2, whip = seconds for the move INTO this hold, cut = True for a hard cut, focus = point.
    pos, look, to, look2 and focus may be functions of t, to fly along with something.
    A whip is centred on t, eased in and out, so the new framing lands just after its word starts."""
    H = [(round(t * FPS) / FPS if o and o[0].get('cut') else t, p, l, o[0] if o else {}) for t, p, l, *o in holds]; ev = lambda x, t: V(x(t)) if callable(x) else V(x)
    qz = lambda p, l, r: (l - p).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), rad(r))
    def hold(i, t):
        t0, p, l, o = H[i]; p, l = ev(p, t), ev(l, t); t1 = H[i + 1][0] if i + 1 < len(H) else end; u = max(-.1, min(1.1, (t - t0) / max(.01, t1 - t0))); p2 = ev(o['to'], t) if 'to' in o else p + (l - p) * .10; l2 = ev(o['look2'], t) if 'look2' in o else l; r = o.get('roll', 0); r2 = o.get('roll2', r)
        return p.lerp(p2, u), l.lerp(l2, u), r + (r2 - r) * u, (ev(o['focus'], t) if 'focus' in o else l.lerp(l2, u))
    def at(t):
        i = max([k for k in range(len(H)) if H[k][0] <= t + 1e-6] or [0]); mix = None
        for k in range(1, len(H)):
            o = H[k][3]; w = o.get('whip', whip)
            if o.get('cut'): continue
            if H[k][0] - w / 2 < t < H[k][0] + w / 2: x = (t - H[k][0]) / w + .5; mix = (k, x * x * x * (x * (6 * x - 15) + 10))
        if mix:
            k, e = mix; a, la, ra, fa = hold(k - 1, t); b, lb, rb, fb = hold(k, t); via = H[k][3].get('via'); pos = a.lerp(b, e) if via is None else (a * (1 - e) ** 2 + V(via) * 2 * e * (1 - e) + b * e * e); q = qz(a, la, ra).slerp(qz(b, lb, rb), e); foc = (fa - a).length * (1 - e) + (fb - b).length * e
        else: a, la, ra, fa = hold(i, t); pos = a; q = qz(a, la, ra); foc = (fa - a).length
        n = lambda s: noise.noise(V((t * .55, s, 0))) * rad(shake) * 2
        return pos, q @ Euler((n(1), n(5), n(9))).to_quaternion(), cam.fov, foc, cam.fstop
    sc['whoosh'] = [h[0] for h in H[1:] if not h[3].get('cut')]; sc['cuts'] = [h[0] for h in H[1:] if h[3].get('cut')]; return _film(cam, end, at)
def cues(end, hits=(), **parts):
    """Write cues.json for scripts/mix.py, after take(): whooshes come from the camera moves. parts: tension=(a, b), joke=(a, b), warm=(a, b). hits=[(t, 'thud')]."""
    for f in range(0, sc.frame_end, 6):
        t = f / FPS; c = sc.camera.val('location', t)
        for a in CAST:
            r = a.r.mw(t)
            if (r.translation - c).length > 3: continue
            B = a.fk(t)
            if min((r @ (B[b][0] + B[b][1] @ V((0, 0, .09))) - c).length - d for b, d in (('head', .14), ('spine_03', .17), ('spine_01', .16))) < 0: print(f'OUT WARN camera inside {a.n} at {t:.1f}s')
    with open(os.path.join(os.environ['PROJECT'], 'cues.json'), 'w') as f: json.dump(dict(end=end, whoosh=list(sc['whoosh']), cuts=list(sc['cuts']), hits=[list(h) for h in hits], **parts), f, indent=1)
