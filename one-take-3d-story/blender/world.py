# ---------- outdoors and multi-shot "what if" explainers: exec'd after stage.py ----------
def sky(hdri='kloofendal_48d_partly_cloudy_puresky', sun_az=127, strength=1.0, sat=1.25, gamma=1.0, tint=(1, 1, 1)):
    """Sky picture that also lights the scene. sun_az = compass angle the sun stands at (0 = +X, 90 = +Y): shadows fall the other way. Takes the largest file in the cache."""
    f = max(glob.glob(f'{LIB}/{hdri}/**/*.exr', recursive=True) + glob.glob(f'{LIB}/{hdri}/**/*.hdr', recursive=True), key=os.path.getsize, default=None)
    if not f: raise FileNotFoundError(f'HDRI {hdri} not in {LIB}')
    im = bpy.data.images.load(f, check_existing=True); s = im.copy(); s.scale(512, 256); a = np.empty(512 * 256 * s.channels, np.float32); s.pixels.foreach_get(a); a = a.reshape(256, 512, -1)[..., :3].sum(2); v, u = divmod(int(a.argmax()), 512); bpy.data.images.remove(s)
    th = ((u + .5) / 512 - .5) * math.tau; az = -math.degrees(th)
    world(hdri, az - sun_az, strength); t = sc.world.node_tree; e = next(n for n in t.nodes if n.type == 'TEX_ENVIRONMENT'); e.image = im; bg = t.nodes['Background']
    h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; g = t.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = gamma; m = t.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; m.inputs[7].default_value = (*tint, 1)
    t.links.new(e.outputs[0], h.inputs['Color']); t.links.new(h.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], m.inputs[6])
    lp = t.nodes.new('ShaderNodeLightPath'); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; t.links.new(lp.outputs['Is Camera Ray'], x.inputs[0]); t.links.new(e.outputs[0], x.inputs[6]); t.links.new(m.outputs[2], x.inputs[7]); t.links.new(x.outputs[2], bg.inputs[0])   # grade only what the camera sees, the light stays true
    return (v + .5) / 256 * 180 - 90
def ground(asset='mud_cracked_dry_riverbed_002', size=5.0, tint=(.8, .85, .88), sat=.25, relief=.5, haze=(.50, .66, .80), haze_at=700, extent=6000, val=1.0):
    """Endless flat ground to the horizon: one photo texture at two sizes (hides the tiling), deep relief, and haze that melts into the sky."""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=extent); m = bpy.data.materials.new('Ground'); o = mesh('Ground', bm, m); m.use_nodes = True; t = m.node_tree; N = t.nodes.new; L = t.links.new; p = pb(m)
    fs = glob.glob(f'{LIB}/{asset}/**/*.jpg', recursive=True); pick = lambda k: next(f for f in fs if k in os.path.basename(f)); tc = N('ShaderNodeTexCoord')
    def both(k, data):
        r = []
        for sz, rot in ((size, 0), (size * 1.73, 37)):
            mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / sz,) * 3; mp.inputs['Rotation'].default_value[2] = rad(rot); L(tc.outputs['Object'], mp.inputs[0]); n = N('ShaderNodeTexImage'); n.image = bpy.data.images.load(pick(k), check_existing=True); L(mp.outputs[0], n.inputs[0]); r.append(n.outputs[0])
            if data: n.image.colorspace_settings.name = 'Non-Color'
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(fac, x.inputs[0]); L(r[0], x.inputs[6]); L(r[1], x.inputs[7]); return x.outputs[2]
    ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = .09; L(tc.outputs['Object'], ns.inputs[0]); rp = N('ShaderNodeMapRange'); rp.inputs[1].default_value = .42; rp.inputs[2].default_value = .58; L(ns.outputs[0], rp.inputs[0]); fac = rp.outputs[0]
    h = N('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; L(both('diff', False), h.inputs['Color']); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*tint, 1); L(h.outputs[0], x.inputs[6])
    v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 2.6 / size * 5; L(tc.outputs['Object'], v.inputs[0]); bw = N('ShaderNodeRGBToBW'); L(v.outputs['Color'], bw.inputs[0]); mr = N('ShaderNodeMapRange'); mr.inputs[3].default_value = .72; mr.inputs[4].default_value = 1.2; L(bw.outputs[0], mr.inputs[0]); y = N('ShaderNodeMix'); y.data_type = 'RGBA'; y.blend_type = 'MULTIPLY'; y.inputs[0].default_value = 1; L(x.outputs[2], y.inputs[6]); L(mr.outputs[0], y.inputs[7]); L(y.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .9; b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = 1; b.inputs['Distance'].default_value = relief; L(both('disp', True), b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    cd = N('ShaderNodeCameraData'); q = N('ShaderNodeMath'); q.operation = 'DIVIDE'; q.inputs[1].default_value = -haze_at; L(cd.outputs['View Distance'], q.inputs[0]); ex = N('ShaderNodeMath'); ex.operation = 'EXPONENT'; L(q.outputs[0], ex.inputs[0]); em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*haze, 1); mx = N('ShaderNodeMixShader'); L(ex.outputs[0], mx.inputs[0]); L(em.outputs[0], mx.inputs[1]); L(p.outputs[0], mx.inputs[2]); L(mx.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
    return o

def smooth(xs, ys, x, ease=True):
    """Smooth curve through points (xs, ys): numbers or Vectors. ease = starts and stops gently (movement); False keeps the slope at the ends (shapes); .4 = softer ends that never stop (a camera)."""
    n = len(xs) - 1
    if n == 0: return ys[0]
    i = next((k for k in range(n) if x < xs[k + 1]), n - 1); d = lambda k: (ys[k + 1] - ys[k]) / (xs[k + 1] - xs[k])
    m = lambda k: d(min(k, n - 1)) * (1 - ease) if k in (0, n) else (d(k - 1) + d(k)) * .5
    h = xs[i + 1] - xs[i]; u = max(0, min(1, (x - xs[i]) / h)); return ys[i] * (2 * u ** 3 - 3 * u * u + 1) + m(i) * (h * (u ** 3 - 2 * u * u + u)) + ys[i + 1] * (3 * u * u - 2 * u ** 3) + m(i + 1) * (h * (u ** 3 - u * u))
def loft(name, rings, m, caps=True, smooth_=True, split=40):
    """Skin over rings of points (all rings the same count): bodies, wings, blades, fairings."""
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rings]; n = len(rings[0])
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if caps: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = mesh(name, bm, m, smooth_)
    if split: e = o.modifiers.new('Edge', 'EDGE_SPLIT'); e.split_angle = rad(split)
    return o
def oval(c, a, b, n=48, k=2.0, axis='x'):
    """Ring round centre c, half sizes a (sideways) and b (up). k > 2 = squarer. axis = the direction the loft runs."""
    r = []
    for i in range(n):
        w = math.tau * i / n; s, q = math.sin(w), math.cos(w); u = a * math.copysign(abs(q) ** (2 / k), q); v = b * math.copysign(abs(s) ** (2 / k), s); r.append(V(c) + V({'x': (0, u, v), 'y': (u, 0, v), 'z': (u, v, 0)}[axis]))
    return r
def plate2(name, poly, th, m, plane='xz', at=0, bevel=.01):
    """Flat panel cut from an outline: fins, doors, signs."""
    f = (lambda p, d: (p[0], at + d, p[1])) if plane == 'xz' else (lambda p, d: (p[0], p[1], at + d)); o = loft(name, [[f(p, -th / 2) for p in poly], [f(p, th / 2) for p in poly]], m, smooth_=False, split=0)
    if bevel: b = o.modifiers.new('Bevel', 'BEVEL'); b.width = min(bevel, th * .45); b.segments = 2
    return o
def group(name, objs):
    e = link(bpy.data.objects.new(name, None))
    for o in objs:
        if o.parent is None: o.parent = e
    return e
def light_mat(name, col, strength=20, alpha=1, soft=False):
    """Glow. soft = fades to nothing at the outline (smoke, flash, halo)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*hexc(col), 1); e.inputs[1].default_value = strength; x = t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = alpha; b = t.nodes.new('ShaderNodeBsdfTransparent'); t.links.new(b.outputs[0], x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0])
    if soft: w = t.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; q = t.nodes.new('ShaderNodeMath'); q.operation = 'SUBTRACT'; q.inputs[0].default_value = 1; t.links.new(w.outputs['Facing'], q.inputs[1]); p = t.nodes.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 2.5; t.links.new(q.outputs[0], p.inputs[0]); z = t.nodes.new('ShaderNodeMath'); z.operation = 'MULTIPLY'; z.inputs[1].default_value = alpha; t.links.new(p.outputs[0], z.inputs[0]); t.links.new(z.outputs[0], x.inputs[0])
    return m

# ---------- time ----------
def bake(o, fn, t0, t1):
    """fn(t) -> dict(location=, rotation_euler=, scale=) for every frame from t0 to t1. For flying, falling, anything with its own path. Before and after it stands still."""
    for f in range(round(t0 * FPS), round(t1 * FPS) + 1):
        for k, v in fn(f / FPS).items(): setattr(o, k, v); o.keyframe_insert(k, frame=f + 1)
    F = range(round(t0 * FPS) + 1, round(t1 * FPS) + 2)
    for c in curves(o):
        for k in c.keyframe_points:
            if round(k.co.x) in F: k.interpolation = 'LINEAR'   # keys outside belong to step()
def step(target, path, keys, linear=False):
    """Set a value at given seconds: step(obj_or_socket, 'default_value', [(0, 0), (9.3, 1)]). Jumps, or ramps with linear=True."""
    for t, v in keys: setattr(target, path, v); target.keyframe_insert(path, frame=round(t * FPS) + 1)
    d = target.id_data
    for c in [c for x in (d, getattr(d, 'node_tree', None)) if x and x.animation_data for c in curves(x)]:   # a lamp has a node tree too, but its energy is animated on the lamp
        if c.data_path.endswith(path):
            for k in [k for k in c.keyframe_points if round(k.co.x) in {round(t * FPS) + 1 for t, _ in keys}]: k.interpolation = 'LINEAR' if linear else 'CONSTANT'
def hover(o, t0, t1, at, rot=(0, 0, 0), amp=1, pivot=(0, 0, 0), seed=0):
    """Flying or floating: never still. It leans first and slides that way a moment later, hanging from pivot (the rotor hub, in its own space).
    at = place, rot = (roll, pitch, yaw) in degrees, amp = how lively (1 = about 4 degrees and 0.3 m): each a value or a function of t. amp must be 0 where something has to hit it exactly."""
    ev = lambda x, t: x(t) if callable(x) else x; n = lambda s, t: noise.noise(V((t * .55, seed + s * 7.3, 0))) * 1.6; P = V(pivot); o.rotation_mode = 'XYZ'
    def fn(t):
        a = ev(amp, t); r = ev(rot, t); e = Euler((rad(r[0] + a * 4 * n(1, t)), rad(r[1] + a * (3.5 * n(2, t) + .25 * n(6, t * 7))), rad(r[2] + a * 5 * n(4, t))))
        return dict(location=V(ev(at, t)) + V((.3 * n(2, t - .4), -.3 * n(1, t - .4), .22 * n(3, t))) * a + P - e.to_matrix() @ P, rotation_euler=e)
    bake(o, fn, t0, t1)
def spin(o, axis, keys, end):
    """Rotor or wheel. keys = [(t, turns per minute), (t, rpm, angle in degrees)]: speed slides from key to key; an angle makes it jump there (use it on a cut)."""
    a = keys[0][2] if len(keys[0]) > 2 else 0; J = {round(k[0] * FPS): k[2] for k in keys if len(k) > 2}; o.rotation_mode = 'XYZ'; T0 = [k[0] for k in keys]; o.cycles.motion_steps = 5
    for f in range(round(end * FPS) + 2):
        t = f / FPS; a = J.get(f, a); r = list(o.rotation_euler); r[axis] = rad(a); o.rotation_euler = r; o.keyframe_insert('rotation_euler', index=axis, frame=f + 1); i = max([k for k in range(len(keys)) if T0[k] <= t + 1e-6] or [0]); k0 = keys[i]; k1 = keys[min(i + 1, len(keys) - 1)]
        w = k0[1] if k1 is k0 or len(k1) > 2 else k0[1] + (k1[1] - k0[1]) * (t - k0[0]) / (k1[0] - k0[0]); a += w * 6 / FPS
    for c in curves(o):
        if c.data_path == 'rotation_euler' and c.array_index == axis:
            for k in c.keyframe_points: k.interpolation = 'CONSTANT' if round(k.co.x) in J else 'LINEAR'

# ---------- cut-together shots ----------
def film_camera(near=.02):
    """Normal straight lens for outdoor and technical shots (camera() is the curved one for rooms)."""
    d = bpy.data.cameras.new('Film'); o = link(bpy.data.objects.new('Film', d)); sc.camera = o; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.clip_start = near; d.clip_end = 20000; d.dof.use_dof = True; return o
def shots(cam, S, end, shake=.35, jolts=()):
    """S = [(cut second, [(t, pos, look, opts), ...]), ...]. Inside a shot the camera glides through its keys and is already moving at the cut (a camera that starts and stops in every shot looks stiff); between shots it is a hard cut. To let it rest, give two keys the same place.
    shake = floating in degrees. jolts = [(t, degrees)]: a knock that dies out, for shots and impacts.
    pos and look: a point, or a function of t to follow something. opts: fov (vertical degrees, 50), roll, fstop (16), focus = distance in m (default: to look)."""
    cam.rotation_mode = 'QUATERNION'; prev = None; N = round(end * FPS); ev = lambda p, t: V(p(t)) if callable(p) else V(p); d = cam.data; st = [round(s[0] * FPS) for s in S]
    for f in range(N + 1):
        i = max(k for k in range(len(S)) if st[k] <= f or k == 0); K = S[i][1]; t = f / FPS; X = [k[0] for k in K]; o = [k[3] if len(k) > 3 else {} for k in K]; g = lambda y: smooth(X, y, t, .4) if len(K) > 1 else y[0]
        p = g([ev(k[1], t) for k in K]); l = g([ev(k[2], t) for k in K]); q = (l - p).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), rad(g([x.get('roll', 0) for x in o]))); n = lambda s: (noise.noise(V((t * .6, s, 0))) + .3 * noise.noise(V((t * 2.4, s, 9)))) * rad(shake) * 2; J = [(rad(a) * math.exp(-8 * (t - j)), t - j) for j, a in jolts if 0 <= t - j < 1 and st[i] <= j * FPS]
        q = q @ Euler((n(1) + sum(a * math.cos(40 * u) for a, u in J), n(5) + sum(a * .7 * math.sin(33 * u) for a, u in J), n(9) * .6)).to_quaternion(); q = -q if prev and prev.dot(q) < 0 else q; prev = q.copy(); cam.location = p; cam.rotation_quaternion = q; d.lens = 18 / math.tan(rad(g([x.get('fov', 50) for x in o]) / 2)); d.dof.focus_distance = g([x.get('focus') or (ev(k[2], t) - ev(k[1], t)).length for k, x in zip(K, o)]) if any(x.get('focus') for x in o) else (l - p).length; d.dof.aperture_fstop = g([x.get('fstop', 16) for x in o])
        for a, path in ((cam, 'location'), (cam, 'rotation_quaternion'), (d, 'lens'), (d.dof, 'focus_distance'), (d.dof, 'aperture_fstop')): a.keyframe_insert(path, frame=f + 1)
    for o in (cam, d):
        for c in curves(o):
            for k in c.keyframe_points: k.interpolation = 'CONSTANT' if round(k.co.x) in st else 'LINEAR'
    sc['whoosh'] = []; sc['cuts'] = [s[0] for s in S[1:]]; sc.frame_start, sc.frame_end = 1, N; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5; sc.render.motion_blur_position = 'START'; return cam
