"""What-if explainer: a bullet meets a helicopter rotor. Every cut hangs on a word of the voice."""
import os; exec(open(os.environ['KIT'], encoding='utf8').read())
for o in list(sc.objects): bpy.data.objects.remove(o)   # Blender's start-up cube, lamp and camera
P = os.environ['PROJECT']; Z = V((0, 0, 0))
# ---------- helicopter: nose -X, 1 unit = 1 m, skids on z = 0 ----------
RED = mat('Red', '#7a070c', .28, coat=1); SIL = mat('Silver', '#c9ced2', .22, 1); DARK = mat('DarkMetal', '#1b1c1e', .45, .6); BLK = mat('Black', '#0d0d0f', .5); WHT = mat('White', '#e9e9e6', .35, coat=.6); SEAT = mat('Seat', '#c9b48c', .8); GREY = mat('Grey', '#6e7276', .4, .7)
B = []
def paint_map():
    """Side-view paint plan drawn with the mesh kit: red channel glass, green white stripes, blue dark seams."""
    w, h = 2700, 1600; X, Zz = np.meshgrid(np.linspace(-1.7, 1.0, w), np.linspace(.4, 2.0, h)); im = np.zeros((h, w, 4), np.float32); im[..., 3] = 1
    def poly(pts, r=0):   # signed distance to a rounded convex outline (counter-clockwise)
        d = np.full(X.shape, -9.0, np.float32); n = len(pts)
        for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]): l = math.hypot(x1 - x0, z1 - z0); d = np.maximum(d, ((X - x0) * (z1 - z0) - (Zz - z0) * (x1 - x0)) / l + r)
        return d - r
    def rpoly(pts, r):
        q = np.zeros(X.shape); d = [((X - x0) * (z1 - z0) - (Zz - z0) * (x1 - x0)) / math.hypot(x1 - x0, z1 - z0) + r for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1])]
        for a in d: q += np.maximum(a, 0) ** 2
        return np.sqrt(q) - r
    aa = lambda d, w=.0015: np.clip(.5 - d / w / 2, 0, 1)
    wind = rpoly([(-1.72, .99), (-.80, 1.03), (-.64, 1.70), (-.72, 2.05), (-1.72, 2.05)], .05); door = rpoly([(-.70, 1.03), (.10, 1.06), (.16, 1.46), (.02, 1.68), (-.54, 1.70)], .09)
    im[..., 0] = np.maximum(aa(wind), aa(door)); im[..., 2] = np.maximum(aa(np.abs(wind) - .009), aa(np.abs(door) - .009)); frame = rpoly([(-.78, .64), (.16, .64), (.24, 1.46), (.05, 1.77), (-.60, 1.78)], .1); im[..., 2] = np.maximum(im[..., 2], .8 * aa(np.abs(frame) - .003))
    for off, th in ((0, .018), (-.055, .009)): c = .86 + off + .05 * np.sin((X + 1.7) * 1.5) + .11 * np.clip(X + .2, 0, 2) ** 1.5; im[..., 1] = np.maximum(im[..., 1], aa(np.abs(Zz - c) - th))
    i = bpy.data.images.new('PaintPlan', w, h, float_buffer=False); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(im.ravel()); i.pack(); return i
def shell_mat():
    m = bpy.data.materials.new('Shell'); m.use_nodes = True; t = m.node_tree; N = t.nodes.new; L = t.links.new; p = pb(m); tc = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], s.inputs[0]); c = N('ShaderNodeCombineXYZ')
    for ax, k, lo, n in ((0, 0, -1.7, 2.7), (2, 1, .4, 1.6)): r = N('ShaderNodeMapRange'); r.inputs[1].default_value = lo; r.inputs[2].default_value = lo + n; L(s.outputs[ax], r.inputs[0]); L(r.outputs[0], c.inputs[k])
    im = N('ShaderNodeTexImage'); im.image = paint_map(); im.extension = 'EXTEND'; L(c.outputs[0], im.inputs[0]); q = N('ShaderNodeSeparateColor'); L(im.outputs[0], q.inputs[0])
    def mix(f, a, b): x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(f, x.inputs[0]); [L(v, x.inputs[k]) if hasattr(v, 'links') else setattr(x.inputs[k], 'default_value', (*hexc(v), 1)) for k, v in ((6, a), (7, b))]; return x.outputs[2]
    geo = N('ShaderNodeNewGeometry'); L(mix(geo.outputs['Backfacing'], mix(q.outputs[2], mix(q.outputs[1], '#7a070c', '#e9e9e6'), '#0a0a0c'), '#a89674'), p.inputs['Base Color']); p.inputs['Roughness'].default_value = .27; p.inputs['Coat Weight'].default_value = 1; p.inputs['Coat Roughness'].default_value = .05
    ab = N('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L(s.outputs[1], ab.inputs[0]); pil = N('ShaderNodeMath'); pil.operation = 'GREATER_THAN'; pil.inputs[1].default_value = .032; L(ab.outputs[0], pil.inputs[0]); g = N('ShaderNodeMath'); g.operation = 'MULTIPLY'; L(pil.outputs[0], g.inputs[0]); L(q.outputs[0], g.inputs[1])
    tr = N('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.95, .97, .98, 1); gl = N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02; fr = N('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.45; gm = N('ShaderNodeMixShader'); L(fr.outputs[0], gm.inputs[0]); L(tr.outputs[0], gm.inputs[1]); L(gl.outputs[0], gm.inputs[2])
    o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); mx = N('ShaderNodeMixShader'); L(g.outputs[0], mx.inputs[0]); L(p.outputs[0], mx.inputs[1]); L(gm.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); return m
xs = [-1.56, -1.50, -1.36, -1.15, -.85, -.45, 0, .42, .80]; top = [.98, 1.10, 1.27, 1.45, 1.66, 1.81, 1.84, 1.76, 1.52]; bot = [.86, .77, .68, .61, .56, .54, .55, .62, .84]; hw = [.07, .20, .34, .47, .57, .61, .59, .50, .33]
S = [-1.56 + 2.36 * (i / 70) ** 1.35 for i in range(71)]; B.append(loft('Cabin', [oval((x, 0, (smooth(xs, top, x, False) + smooth(xs, bot, x, False)) / 2), smooth(xs, hw, x, False), (smooth(xs, top, x, False) - smooth(xs, bot, x, False)) / 2, 96, 2.45) for x in S], shell_mat(), split=0))
for y in (-.27, .27): B += [box('SeatBase', (.5, .44, .22), (-.18, y, .82), SEAT, .06), box('SeatBack', (.14, .34, .58), (.10, y * .8, 1.14), SEAT, .06), box('Headrest', (.08, .24, .14), (.12, y * .7, 1.48), SEAT, .04)]
B += [box('Panel', (.16, .34, .42), (-.98, 0, 1.0), BLK, .03), box('PanelTop', (.2, .42, .16), (-.98, 0, 1.25), BLK, .03), tube('Cyclic', [(-.55, 0, .68), (-.6, 0, 1.0), (-.55, 0, 1.12)], .014, GREY), tube('CyclicBar', [(-.55, -.3, 1.16), (-.55, 0, 1.12), (-.55, .3, 1.16)], .012, BLK), box('Firewall', (.04, .8, .8), (.3, 0, 1.14), SEAT, .02)]
B.append(loft('Mast fairing', [oval((.13 + .05 * u, 0, 1.74 + .84 * u), .27 - .16 * u ** .8, .155 - .075 * u, 48, 2.3, 'z') for u in [i / 12 for i in range(13)]], RED))
B += [lathe('Mast', [(.032, 2.5), (.032, 2.8)], (.18, 0, 0), SIL), lathe('Swash', [(.0, 2.57), (.085, 2.57), (.085, 2.61), (.05, 2.63), (.05, 2.66), (0, 2.66)], (.18, 0, 0), SIL)]
# engine bay, fan, tail
B += [box('Engine', (.62, .5, .36), (.60, 0, .86), DARK, .04), box('Sump', (.4, .3, .16), (.6, 0, .66), BLK, .03)]
for x in (.42, .72):
    for s in (-1, 1): c = lathe('Cylinder', [(0, 0)] + [(r, z) for i in range(9) for r, z in ((.095, i * .024), (.095, i * .024 + .011), (.075, i * .024 + .011), (.075, i * .024 + .022))] + [(0, .22)], (x, s * .22, .9), GREY, 24); c.rotation_euler = (rad(-90 * s), 0, 0); B.append(c); B.append(tube('Exhaust', [(x, s * .4, .86), (x + .06, s * .42, .72), (x + .28, s * .3, .62)], .024, DARK))
f = lathe('Fan', [(.10, -.02), (.33, -.02), (.36, .02), (.36, .22), (.32, .26), (.12, .26), (.12, .2), (.29, .2), (.29, .03), (.10, .03)], (.86, 0, 1.08), RED, 64); f.rotation_euler = (0, rad(90), 0); B.append(f); g = lathe('FanHub', [(0, 0), (.27, 0), (.27, .19), (0, .22)], (.88, 0, 1.08), DARK, 48); g.rotation_euler = (0, rad(90), 0); B.append(g)
B += [tube('Frame', p, .016, DARK) for p in ([(.45, -.42, 1.4), (.95, -.3, .7)], [(.45, .42, 1.4), (.95, .3, .7)], [(.95, -.3, .7), (1.05, 0, 1.36)], [(.95, .3, .7), (1.05, 0, 1.36)], [(.5, -.3, .62), (.95, -.3, .7)], [(.5, .3, .62), (.95, .3, .7)])]
bz = lambda x: 1.44 + .012 * x; br = lambda x: .155 - .021 * x
B.append(loft('Boom', [oval((x, 0, bz(x)), br(x), br(x), 40) for x in [.55 + 4.2 * i / 20 for i in range(21)]], RED)); B += [loft('Band', [oval((x, 0, bz(x)), br(x) + .003, br(x) + .003, 40) for x in (a, a + .07)], WHT) for a in (2.75,)]; B += [loft('Rivets', [oval((x, 0, bz(x)), br(x) + .0025, br(x) + .0025, 40) for x in (a, a + .012)], RED) for a in (1.3, 2.0, 3.5, 4.2)]
B += [plate2('FinUp', [(4.46, 1.5), (4.78, 1.5), (4.99, 2.24), (4.80, 2.24)], .045, RED), plate2('FinLow', [(4.46, 1.5), (4.66, .82), (4.86, .82), (4.80, 1.5)], .045, RED), plate2('Stab', [(4.02, .05), (4.32, .05), (4.38, .92), (4.16, .92)], .035, RED, 'xy', bz(4.2)), plate2('StabTip', [(4.13, 1.40), (4.41, 1.40), (4.41, 1.58), (4.13, 1.58)], .02, WHT, 'xz', .93)]
B += [tube('TailSkid', [(4.70, 0, .86), (4.76, 0, .70), (4.92, 0, .62), (5.06, 0, .63)], .013, RED), tube('Antenna', [(3.55, 0, 1.34), (3.68, 0, 1.02)], .022, RED), tube('Whip', [(1.5, 0, 1.6), (1.9, 0, 1.98)], .005, BLK)]
gb = lathe('Gearbox', [(0, 0), (.075, 0), (.09, .02), (.09, .10), (.065, .13), (.065, .2), (.08, .21), (.08, .27), (.05, .3), (.05, .36), (0, .37)], (4.72, .02, 1.5), SIL); gb.rotation_euler = (rad(90), 0, 0); B.append(gb)
for y in (-1, 1): B += [tube('Skid', [(-1.62, y * .92, .24), (-1.42, y * .92, .07), (-1.15, y * .92, .035), (0, y * .92, .035), (1.05, y * .92, .035)], .035, SIL), box('SkidShoe', (.16, .1, .05), (1.02, y * .92, .035), SIL, .01)] + [tube('SkidLeg', [(x, y * .92, .05), (x, y * .74, .36), (x, y * .3, .60), (x, 0, .62)], .026, SIL) for x in (-.72, .5)] + [tube('SkidStrut', [(x, y * .92, .05), (x + d, y * .44, .60)], .014, SIL) for x, d in ((-.72, .3), (.5, -.3))]
for x in (-.05, .05): l = lathe('NoseLight', [(0, 0), (.03, 0), (.036, .01), (0, .02)], (-1.44, x, .82), mat('Lamp', '#fff6dc', .1, emit=2), 24); l.rotation_euler = (0, rad(-80), 0); B.append(l)
heli = group('Heli', B)

# ---------- rotor: blades that can tear and be cut open ----------
HUB = V((.18, 0, 2.80)); JOINT = 2.35; HOLE = 2.75; TIP = 3.84; CH = .20
def blade_mat():
    """Dark or pale paint, white tip band, green highlight, and a skin that burns back from the tip: every one a value you can key."""
    m = bpy.data.materials.new('Blade'); m.use_nodes = True; t = m.node_tree; N = t.nodes.new; L = t.links.new; p = pb(m); p.inputs['Roughness'].default_value = .5; k = {}
    for n in ('pale', 'green', 'open', 'hole'): k[n] = N('ShaderNodeValue'); k[n].name = n; k[n].outputs[0].default_value = 0
    def mix(f, a, b): x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(f, x.inputs[0]); [L(v, x.inputs[j]) if hasattr(v, 'links') else setattr(x.inputs[j], 'default_value', (*hexc(v), 1)) for j, v in ((6, a), (7, b))]; return x.outputs[2]
    def ma(op, a, b): x = N('ShaderNodeMath'); x.operation = op; x.use_clamp = op == 'MULTIPLY_ADD'; [L(v, x.inputs[j]) if hasattr(v, 'links') else setattr(x.inputs[j], 'default_value', v) for j, v in ((0, a), (1, b))]; return x.outputs[0]
    at = N('ShaderNodeAttribute'); at.attribute_name = 'span'; s = N('ShaderNodeSeparateXYZ'); L(at.outputs['Vector'], s.inputs[0]); r, c = s.outputs[0], s.outputs[1]
    band = ma('MULTIPLY', ma('GREATER_THAN', r, 3.30), ma('LESS_THAN', r, 3.40)); base = mix(k['green'].outputs[0], mix(band, mix(k['pale'].outputs[0], '#090a0b', '#cfc4b2'), '#e4e2dc'), '#3fae35')
    ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 5; L(at.outputs['Vector'], ns.inputs[0]); edge = ma('ADD', ma('ADD', r, ma('MULTIPLY', ma('POWER', ma('ABSOLUTE', ma('ADD', c, .13), 0), 2), -1.3)), ma('MULTIPLY', ns.outputs[0], .05)); d = ma('SUBTRACT', edge, ma('SUBTRACT', TIP + .12, k['open'].outputs[0]))   # > 0 = skin gone
    burn = N('ShaderNodeMapRange'); burn.inputs[1].default_value = -.07; burn.inputs[2].default_value = 0; L(d, burn.inputs[0]); L(mix(burn.outputs[0], base, '#050404'), p.inputs['Base Color']); hd = ma('ADD', ma('POWER', ma('ADD', ma('POWER', ma('SUBTRACT', r, HOLE), 2), ma('POWER', ma('ABSOLUTE', ma('MULTIPLY', c, CH * 1.7), 0), 2)), .5), ma('MULTIPLY', ma('SUBTRACT', ns.outputs[0], .5), .05)); inside = ma('LESS_THAN', hd, ma('MULTIPLY', k['hole'].outputs[0], .062)); L(ma('SUBTRACT', 1, inside), p.inputs['Alpha'])
    L(mix(k['green'].outputs[0], '#000000', '#2fbf25'), p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .55; return m, k
BM, KEY = blade_mat(); FOAM = mat('Core', '#d2541f', .75, bump=.5, scale=55); GLASSF = mat('Laminate', '#efe9dc', .5, bump=.3, scale=140); TORN = mat('TornCore', '#8c4a22', .85, bump=.8, scale=70)
def foil(n=28):   # chord -0.5..0.5 (front at -), thickness
    o = []
    for i in range(n): a = math.tau * i / n; x = .5 * math.cos(a); u = x + .5; th = .075 * (2.97 * math.sqrt(max(u, 0)) - 1.26 * u - 3.52 * u * u + 2.84 * u ** 3 - 1.03 * u ** 4) * 1.15; o.append((x, max(th, .012) * math.copysign(1, math.sin(a)) if 0 < i < n / 2 or i > n / 2 else 0))
    return o
FO = foil(); random.seed(3); JAG = [.05 * math.sin(c[0] * 23) + random.uniform(-.045, .045) for c in FO]
def blade_part(name, r0, r1, n, jag0=False, jag1=False, scale=1, m=None):
    R = []
    for i in range(n):
        u = i / (n - 1); r = r0 + (r1 - r0) * u; ch = CH * scale * min(1, .35 + (r - .3) * 3); R.append([V((r + (JAG[k] * (1 - min(1, (r - r0) / .3)) if jag0 else 0) + (JAG[k] * (1 - min(1, (r1 - r) / .3)) if jag1 else 0), c[0] * ch, c[1] * ch * .92)) for k, c in enumerate(FO)])
    o = loft(name, R, m or BM, split=50); a = o.data.attributes.new('span', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array([(v.co.x, v.co.y / CH, 0) for v in o.data.vertices], np.float32).ravel())
    if jag0 or jag1:   # cap at the tear shows the core; shape key bends the torn end
        o.data.materials.append(TORN); fc = [q for q in o.data.polygons if len(q.vertices) > 4]; fc[0 if jag0 else -1].material_index = 1; o.shape_key_add(name='Basis'); s = o.shape_key_add(name='torn'); s.value = 0
        for v, q in zip(o.data.vertices, s.data):
            e = max(0, 1 - ((v.co.x - r0) if jag0 else (r1 - v.co.x)) / .34); w = noise.noise(v.co * 14); q.co = v.co + V((w * .03 * e, w * .05 * e + v.co.y * -.15 * e, (.055 if jag1 else .12) * e ** 2.2 + w * .035 * e + v.co.z * 1.6 * e))
            if jag0: q.co.z += .10 * max(0, 1 - (v.co.x - r0) / 1.4) ** 2
    return o
rotor = link(bpy.data.objects.new('Rotor', None)); rotor.location = HUB; rotor.parent = heli; bl = []
for k in (0, 1):
    a = b = blade_part(f'Blade{k}', .32, TIP, 110); e = link(bpy.data.objects.new(f'BladeRoot{k}', None)); e.parent = rotor; e.scale.y = -1; e.rotation_euler = (rad(4), rad(-1.2), rad(180 * k)); a.parent = b.parent = e; bl.append((e, a, b))
    for q in (box('Grip', (.34, .09, .06), (.24, 0, 0), SIL, .015), box('Bolt', (.05, .05, .1), (.36, 0, 0), DARK, .01), box('Horn', (.05, .14, .03), (.16, -.1, -.02), SIL, .006)): q.parent = e
for q in (box('Teeter', (.24, .12, .1), (0, 0, .0), SIL, .03), lathe('HubCap', [(0, -.08), (.07, -.08), (.07, .06), (.045, .1), (0, .11)], (0, 0, 0), SIL)): q.parent = rotor
for q in [o for o in rotor.children_recursive]: q.cycles.motion_steps = 5
tail = link(bpy.data.objects.new('TailRotor', None)); tail.location = (4.72, -.30, 1.5); tail.parent = heli
for k in (0, 180): q = plate2('TailBlade', [(.06, -.045), (.54, -.05), (.55, .05), (.06, .045)], .012, DARK, 'xz'); q.parent = tail; q.rotation_euler.y = rad(k); q.cycles.motion_steps = 5

# ========== the film: 8 sentences, 18 shots ==========
q_ = lambda t: round(t * FPS) / FPS; F1 = 1 / FPS; Tm = lambda *a, d=-.05: q_(T(*a) + d)
A1, A2 = 0, Tm('at'); B1, B2, B3, B4 = Tm('Those'), Tm('insanely'), Tm('at', 2), Tm('500'); D1 = Tm('And'); E1, E2, E3 = Tm('Every'), Tm('slices'), Tm('over')
G1, G2, G3 = Tm('Strangely'), Tm('round'), Tm('it'); I1, I2, I3 = Tm('Many'), Tm('around', 2), Tm('not'); K1, K2 = Tm('Still'), Tm('instant', d=-.2); L1, L2 = Tm('Crews'), Tm('with'); END = q_(words(P)[-1]['e'] + .42)
CUT = [A1, A2, B1, B2, B3, B4, D1, E1, E2, E3, G1, G2, G3, I1, I2, I3, K1, K2, L1, L2, END]
SH1, SH2 = q_(T('fired') + .06), q_(G1 + .30); HIT = q_(T('punches') + .10); HITA = q_(B1 - .25); SLAM = q_(T('solid') + .12); LOW = q_(T('crash') - .05); LAND = q_(L1 + .42)
shot = lambda t: max(i for i, c in enumerate(CUT[:-1]) if t >= c - 1e-6); sm = smooth; R3 = lambda a: V((math.cos(rad(a)), math.sin(rad(a)), 0)); nz = lambda s, t: noise.noise(V((t, s * 7.3, 0))) * 1.6
sky(sun_az=128, sat=1.2, gamma=1.3, tint=(.9, 1, 1.08)); ground(size=5.2, relief=1.0, tint=(1.0, .95, .84), val=.72, haze_at=1800); look(0)
HOV = 5.2; PAD = V((0, 60, .05)); LAB = V((60, 0, 3.0)); LAB2 = V((60, -30, 0)); FAST = 30

# ---------- where the helicopter is: (x, y, z), (roll, nose up, turn) ----------
def heli_at(t):
    i = shot(t); u = t - CUT[i]; n = CUT[i + 1] - CUT[i]
    if i < 2: return (0, 0, HOV), (1.5 * nz(1, t), 2 * nz(2, t), 2 * nz(3, t))
    if i == 2: return (0, 0, HOV + .5 * u), (9 * math.sin(3 * u), 6, 14 - 40 * u)
    if i == 3: return (19 - FAST * u, 0, 2.6 + .5 * u * u), (-13 + 3 * nz(1, 3 * t), -13, 3 * u)
    if i in (4, 5): u = t - B3; n = D1 - B3; return (0, 0, sm([0, .9, n], [2.2, 2.7, 4.8], u)), (4 * math.sin(4 * u), sm([0, 1, n], [0, 5, -5], u), sm([0, n], [2, 30], u))
    if i == 6: k = sm([0, .18, n], [0, .03, 1], u); return (-5.2 * k, -5.2 * k, sm([0, .15, .6, n], [0, .15, 2.4, 5.6], u)), (sm([0, .3, n], [0, 7, -16], u), sm([0, .25, .6, n], [0, 14, -9, -16], u), 45)
    if i == 7: return (0, 0, HOV), (0, 0, 0)
    if i == 8: return (0, 0, HOV), (3, -3, 0)
    if i == 9: return (30 - FAST * u, 0, 9), (4 * math.sin(3 * u), -8, 0)
    if i in (10, 11, 12): return (0, 0, HOV), (0, 0, 0)
    if i in (13, 14, 15): return (0, 0, HOV), (0, 0, 0)
    if i == 16: return (1.2 * math.sin(5 * u), 0, sm([0, .3, n], [15, 14.2, 8.5], u, .5)), (24 * math.sin(7.5 * u + .4), 12 * math.sin(6 * u + 1), 20 + 150 * u + 20 * math.sin(9 * u))
    if i == 17: w = LOW - K2; return (13 - 13.5 * u, .9 * u, sm([0, w * .6, w, n], [7.2, 2.6, .42, 2.9], u, .4)), (sm([0, w, n], [16, 0, -9], u), sm([0, w * .55, w, n], [-24, -12, 13, 9], u), -4)
    w = LAND - L1; z = sm([0, w * .7, w], [1.25, .28, 0], u, .6) if u < w else .03 * math.exp(-7 * (u - w)) * abs(math.sin(18 * (u - w))); 
    if i == 19: z = 0
    return PAD + V((sm([0, w], [.7, 0], min(u, w), .5) if i == 18 else 0, 0, z)), (sm([0, w], [5, 0], min(u, w)) if i == 18 else 0, sm([0, w * .6, w, w + .2], [8, 5, 2.4, 0], u) if i == 18 else 0, 0)
heli.rotation_mode = 'XYZ'
def heli_fn(t): p, r = heli_at(t); e = Euler([rad(a) for a in r]); return dict(location=V(p) + HUB - e.to_matrix() @ HUB, rotation_euler=e)
bake(heli, heli_fn, 0, END)
M_ = lambda t: (lambda d: d['location'] + d['rotation_euler'].to_matrix() @ HUB)(heli_fn(t))   # the hub in the world

# ---------- the rotor angle: fast blur, or slow motion when a blade matters ----------
ANGA = -58; _w = lambda t: 9 if t >= HITA else 100 + 2480 * (1 - (lambda x: x * x * (3 - 2 * x))(min(1, max(0, (t - SH1) / .6))))   # full speed, then time slows down with the shot
def ang_a(t): n = 200; h = (HITA - t) / n; return ANGA - sum(_w(t + h * (k + .5)) for k in range(n)) * h
def ang(t):
    i = shot(t); u = t - CUT[i]; n = CUT[i + 1] - CUT[i]; fast = 430 * 6 * t
    if i < 2: return ang_a(t)
    if i == 2: return 60 + 95 * 6 * u
    if i == 7: return sm([0, n], [-128, -38], u, False)
    if i == 8: return -200 + 62 * 6 * u
    if i == 9: return 40 + 88 * 6 * u
    if i == 10: return 95 * 6 * u
    if i == 11: return sm([0, .75, n], [-172, -118, -93], u, .3)
    if i == 12: return sm([0, HIT - G3, n], [-91.5, -90, -86.5], u, .3)
    if i == 19: return sm([0, .38], [-124, -90], u, .1) if u < .38 else -90 + 1.2 * math.exp(-6 * (u - .38)) * math.sin(14 * (u - .38))
    if i == 18: return 200 * 6 * u
    return fast
bake(rotor, lambda t: dict(rotation_euler=(0, 0, rad(ang(t)))), 0, END); bake(tail, lambda t: dict(rotation_euler=(0, rad((900 if shot(t) not in (7, 8, 10, 11, 12) else 60) * 6 * t), 0)), 0, END)
for o in (rotor, tail): o.cycles.motion_steps = 5
root = bl[0][0]; blade = bl[0][1]; WIDE = (1, -1.9, 1.7)
step(root, 'scale', [(0, WIDE), (B1, (1, -1, 1)), (E1, (1, -1.7, 1.5)), (E3, (1, -1, 1)), (G2, WIDE), (I1, (1, -1, 1)), (L2, WIDE)])
step(root, 'rotation_euler', [(0, (rad(-4), rad(-1.2), 0))]); bake(root, lambda t: dict(rotation_euler=(rad(-4) + rad(5) * math.exp(-4 * (t - HIT)) * math.sin(38 * (t - HIT)), rad(-1.2 + 3.2 * math.exp(-4 * (t - HIT)) * math.sin(34 * (t - HIT))), 0)), HIT, I1 - F1)
step(KEY['pale'].outputs[0], 'default_value', [(0, .15), (B1, .75), (B2, .1), (E1, .25), (E3, 1), (G1, .1)]); step(KEY['green'].outputs[0], 'default_value', [(0, 0), (E1, 0), (q_(T('blade')), .0), (q_(T('blade') + .12), 1), (E2 - F1, 1)], True); step(KEY['green'].outputs[0], 'default_value', [(E2, .55), (E3, 0)])
step(bl[1][0], 'scale', [(0, WIDE), (B1, (1, -1, 1))]); flap = lambda a: (lambda t: dict(rotation_euler=(rad(-4) + rad(5) * math.exp(-4 * (t - a)) * math.sin(38 * (t - a)), rad(-1.2 + 3.2 * math.exp(-4 * (t - a)) * math.sin(34 * (t - a))), 0))); bake(root, flap(HITA), HITA, B1 - F1); step(root, 'rotation_euler', [(B1, (rad(-4), rad(-1.2), 0))])
step(KEY['hole'].outputs[0], 'default_value', [(0, 0), (HITA, 1), (B1, 0), (HIT, 1), (I1, 0), (K1, 1)])
rim = []
for i in range(11):   # splinters round the hole, bent up where the bullet came out
    a = math.tau * i / 11; q = plate2(f'Splinter{i}', [(0, -.009), (random.uniform(.010, .024), 0), (0, .009)], .002, FOAM if i % 4 == 0 else BM if i % 4 == 1 else GLASSF, 'xy', 0, .0005); q.location = (HOLE + .058 * math.cos(a), .058 * math.sin(a) / 1.9, .013); q.rotation_euler = (0, rad(-random.uniform(35, 70)), a); q.parent = root; rim.append(q); show(q, HIT, I1); c = q.copy(); c.animation_data_clear(); link(c); c.parent = root; c.hide_render = False; show(c, HITA, B1) 
    if i % 2 == 0: c = q.copy(); c.animation_data_clear(); link(c); c.parent = root; c.hide_render = False; show(c, K1)
def liner():
    p = [(.0615, -.013), (.066, -.013), (.066, .013), (.0615, .013)]; return lathe('Liner', p, (HOLE, 0, 0), FOAM, 40, .001)
li = liner(); li.parent = root; li.scale = (1, 1 / 1.9, 1); show(li, HIT, I1); li2 = liner(); li2.parent = root; li2.scale = (1, 1 / 1.9, 1); show(li2, L2); li3 = liner(); li3.parent = root; li3.scale = (1, 1 / 1.9, 1); show(li3, HITA, B1)

# ---------- light trails of the tips ----------
def arc(name, r, a0, a1, w, m):   # a thin ribbon behind the tip, wide at the blade and gone at the end
    bm = bmesh.new(); n = 60; R = [[bm.verts.new(R3(a0 + (a1 - a0) * i / n) * (r + s * w * (1 - i / n) ** .7) + V((0, 0, .01 * s))) for s in (-1, 1)] for i in range(n + 1)]
    for a, b in zip(R, R[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
    return mesh(name, bm, m)
TR = []
for k in (0, 180):
    for j, (r, l, w) in enumerate(((3.82, 118, .055), (3.62, 80, .020), (3.42, 58, .012))): o = arc(f'Trail{k}{j}', r, k - 1.5, k - l, w, light_mat(f'TrailM{j}', '#eafcff', 1.6, (.75, .4, .3)[j])); o.parent = rotor; o.location.z = .08; show(o, E2, G1); TR.append(o)

# ---------- numbers ----------
NUM = mat('Number', '#ff9d00', .35, .0, coat=.6, emit=.5); slam = lambda t, a: 1 + 1.6 * math.exp(-16 * (t - a)) - .10 * math.exp(-7 * (t - a)) * math.sin(26 * (t - a))
def number(body, t0, t1, size, at, rot=(90, 0, 0), a=None): o = text('N' + body, body, (0, 0, 0), size, NUM, rot, .06, '<builtin>'); o.data.space_line = .8; show(o, t0, t1); bake(o, lambda t: dict(location=at(t), scale=[slam(t, a if a is not None else t0)] * 3), t0, t1); return o
up5 = lambda t: V(heli_at(t)[0]) + V((-.05, .4, 4.05)); TICK = [q_(T('400') + .32 + .17 * i) for i in range(5)]; NR = (90, 0, 6)
number('400\nRPM', B3, TICK[0], 1.5, up5, NR)
for i, n in enumerate(('420', '440', '460', '480')): number(n + '\nRPM', TICK[i], TICK[i + 1], 1.5, up5, NR, a=-9)
number('500\nRPM', TICK[4], D1, 1.5, up5, NR)
mph = lambda t: V(heli_at(t)[0]) + V((.1, 3.4, 3.6)); number('400\nMPH', q_(T('400', 2) - .02), G1, 1.75, mph, (22, 0, 0))

# ---------- dust ----------
DUST = [light_mat(f'Dust{i}', c, .70, .26, soft=True) for i, c in enumerate(('#c9b594', '#d8c8ab', '#b39f80'))]
def dust(name, at, t0, t1, n=22, r=3.2, up=.9, size=.8, vel=(0, 0, 0)):
    for i in range(n):
        a = 360 * i / n + random.uniform(-9, 9); k = random.uniform(.6, 1.15); q = lathe(f'{name}{i}', [(math.sin(b), -math.cos(b)) for b in [math.pi * j / 10 for j in range(11)]], (0, 0, 0), DUST[i % 3], 20); s0 = size * random.uniform(.5, 1.1); d = random.uniform(0, .10); show(q, t0, t1)
        bake(q, lambda t, a=a, k=k, s0=s0, d=d: dict(location=V(at) + V(vel) * (t - t0) + R3(a) * (.5 + r * k * (1 - math.exp(-2.4 * max(0, t - t0 - d)))) + V((0, 0, .15 + up * k * (1 - math.exp(-1.6 * max(0, t - t0 - d))) * s0)), scale=[max(.001, s0 * (1 - math.exp(-3.2 * max(0, t - t0 - d))) * (1.35 if t < t1 else 1))] * 3), t0, t1)
dust('DustJump', (0, 0, 0), D1, E1, 26, 4.2); dust('DustLow', (13 - 13.5 * (LOW - K2), .5, 0), q_(LOW - .16), L1, 24, 3.4, 1.0, .8, (-5, 0, 0)); dust('DustPad', PAD, q_(L1 + .06), L2, 22, 4.6, .5, .6); dust('DustSlam', LAB2, SLAM, K1, 20, 1.7, .5, .32); dust('DustFly', (-1, 0, 0), q_(B2 + .5), B3, 20, 4, .8, .9, (-8, 0, 0))

# ---------- the shooter ----------
man = person('Sam', 'm', age=.42, hair='short1', hair_color='#7d5534', muscle=.6, wear=[('shoes04', '#22242a'), ('toigo_wool_pants', '#2c4a6e'), ('elvs_crude_t-shirt_male', '#c9ccd0')])
for o in man.parent.children_recursive:   # keep the shirt off the skin when he lifts his arms
    if o.type == 'MESH' and o.name == 'Sam_wear2': q = o.modifiers.new('Loose', 'DISPLACE'); q.mid_level = 0; q.strength = .016; print('OUT shirt', o.name)
MAN = V((2.35, -5.5, 0)); sam = Actor(man, at=(MAN.x, MAN.y + .11), face=180); AIM = V((-.115, .45, .9)).normalized(); GRIPAT = MAN + V((-.02, .34, 1.70)); SIDE = V((1, 0, 0))
arm = lambda s: dict(at=GRIPAT + SIDE * (.03 * s) - AIM * .08 + V((0, .03, 0)), fingers=AIM, palm=SIDE * -s, hand='trigger' if s > 0 else 'over', elbow=(.42, -.10, -.9))
sam.pose(0, 0, look=GRIPAT + AIM * 6, lean=-6, r=arm(1), l=arm(-1), face='angry')
for s in (SH1, SH2): sam.pose(s + .06, .05, lean=-9); sam.pose(s + .45, .35, lean=-6)
HOLEP = PAD + HUB + V((0, -HOLE, .058)); WV = lambda a, s=1: dict(at=V((HOLEP.x + .01 + (.215 + .045 * a if s > 0 else -.24), HOLEP.y - (.40 if s > 0 else .52), 1.66 if s > 0 else .98)), fingers=V((.35 * a, .15, 1)) if s > 0 else V((0, .6, -.5)), palm=V((0, .5, .9)) if s > 0 else V((1, 0, 0)), hand='open'); sam.pose(L2, F1, at=(HOLEP.x + .01, HOLEP.y - .66), yaw=180, look=HOLEP + V((0, .10, .25)), lean=-6, r=WV(0), l=WV(0, -1), face='shock'); sam.pose(L2 + .62, .25, face='smile', tilt=6)
for k in range(5): sam.pose(L2 + .75 + .22 * k, .2, r=WV(1 if k % 2 == 0 else -1), tilt=6 - 3 * k)
for o in [man, *man.parent.children_recursive]:
    if o.type == 'MESH': step(o, 'hide_render', [(0, False), (B1, True), (G1, False), (G2, True), (L2, False)])
G = [lathe('Barrel', [(.0, .05), (.012, .05), (.012, .22), (.007, .222), (.007, .2), (0, .2)], Z, SIL, 24), box('Rib', (.008, .012, .17), (0, .014, .135), SIL, .002), box('Lug', (.012, .02, .12), (0, -.018, .11), SIL, .003), box('GunFrame', (.02, .055, .10), (0, -.006, .0), SIL, .005), lathe('Drum', [(0, -.022), (.021, -.022), (.022, -.018), (.022, .022), (0, .022)], (0, -.004, .012), SIL, 24), box('Butt', (.028, .105, .042), (0, -.066, -.05), mat('Wood', '#3a1d10', .4), .008), tube('Guard', [(0, -.03, .02), (0, -.062, .005), (0, -.045, -.03)], .003, SIL), box('Sight', (.003, .012, .012), (0, .022, .21), DARK, .001), box('Hammer', (.006, .02, .012), (0, .026, -.045), DARK, .002)]
gun = group('Gun', G); GP = GRIPAT + AIM * .05 + V((0, -.02, .035))
def kick(t): s = SH2 if t >= SH2 else SH1; return 0 if t < s else min(1, (t - s) / .05) * math.exp(-8 * max(0, t - s - .05))
up_ = lambda k: Quaternion((1, 0, 0), rad(24 * k)) @ AIM; gunp = lambda t: GP + (V((0, -.03, .05)) - AIM * .07) * kick(t); gune = lambda t: up_(kick(t)).to_track_quat('Z', 'Y').to_euler()
bake(gun, lambda t: dict(location=gunp(t), rotation_euler=gune(t)), 0, G2)
for o in gun.children: step(o, 'hide_render', [(0, False), (B1, True), (G1, False), (G2, True)])
MUZ = GP + AIM * .23; lp = bpy.data.lights.new('FlashLight', 'POINT'); lp.color = (1, .85, .6); lp.shadow_soft_size = .05; lo = link(bpy.data.objects.new('FlashLight', lp)); lo.location = MUZ + AIM * .1; step(lp, 'energy', [(0, 0), (SH1, 400), (SH1 + .13, 0), (SH2, 400), (SH2 + .13, 0)])
for j, s in enumerate((SH1, SH2)):
    for i, (r, l, c) in enumerate(((.05, .6, '#ffe9b8'), (.03, .34, '#ffffff'))): o = lathe(f'Flame{j}{i}', [(0, 0), (r * .5, l * .12), (r, l * .35), (r * .5, l * .7), (0, l)], MUZ, light_mat(f'Flash{i}', c, 5, soft=True), 16); show(o, s, s + .13); bake(o, lambda t: dict(location=gunp(t) + up_(kick(t)) * .23, rotation_euler=gune(t)), s, s + .13)
    for i in range(6): q = lathe(f'Puff{j}{i}', [(.06 * math.sin(a), -.06 * math.cos(a)) for a in [math.pi * n / 12 for n in range(13)]], MUZ, light_mat(f'Smoke{i}', '#dfe6ee', .8, .10, soft=True), 24); d = V((random.uniform(-.3, .3), random.uniform(-.2, .3), random.uniform(.2, 1.2))); show(q, s + .04, (B1, G2)[j]); bake(q, lambda t, d=d, i=i, s=s: dict(location=MUZ + AIM * .15 * i + d * (1 - math.exp(-3 * (t - s))) * .5, scale=[1 + 2.2 * (1 - math.exp(-3.5 * (t - s)))] * 3), s, (B1, G2)[j])

# ---------- bullets ----------
COP = mat('Copper', '#e08a22', .16, 1)
def round_(name, k): b = lathe(name, [(0, -.5), (.40, -.5), (.44, -.47), (.44, -.30), (.41, -.28), (.41, -.24), (.44, -.22), (.44, .12)] + [(.44 * math.sqrt(1 - ((h - .12) / .78) ** 2), h) for h in [.12 + .78 * i / 14 for i in range(1, 14)]] + [(0, .9)], Z, COP, 48); b.scale = (k,) * 3; return b
AR = heli_fn(HITA)['rotation_euler'].to_matrix() @ Matrix.Rotation(rad(ANGA), 3, 'Z'); P0 = MUZ; P1 = M_(HITA) + AR @ V((HOLE, 0, .05)); FLY = lambda t: P0 + (P1 - P0) * ((t - SH1) / (HITA - SH1)); FD = (P1 - P0).normalized(); FQ = FD.to_track_quat('Z', 'Y'); print('OUT aim off by', round(math.degrees(FD.angle(AIM)), 1), 'deg')
bA = round_('BulletA', .036); show(bA, SH1, B1); bake(bA, lambda t: dict(location=FLY(t), rotation_euler=(FQ @ Quaternion((0, 0, 1), 9 * t)).to_euler()), SH1, B1); l2 = bpy.data.lights.new('HitLight', 'POINT'); l2.color = (1, .8, .5); l2.shadow_soft_size = .05; o2 = link(bpy.data.objects.new('HitLight', l2)); o2.location = P1 - FD * .22 + R3(ANGA + 90) * .12; step(l2, 'energy', [(0, 0), (HITA, 5), (HITA + F1, 2), (HITA + 2 * F1, 0)])
for i in range(46):   # splinters at the first hit
    z = random.uniform(.006, .022); q = box(f'ChipA{i}', (z, z * random.uniform(.5, 2.4), z * .3), P1, random.choice((FOAM, FOAM, BM, GLASSF)), 0); q.modifiers.clear(); d = V((random.gauss(0, 1), random.gauss(0, 1), random.uniform(-1.3, .5))) * random.uniform(.5, 1.6); w = V((random.uniform(-9, 9), random.uniform(-9, 9), 3)); show(q, HITA, B1); bake(q, lambda t, d=d, w=w: dict(location=P1 + d * (.05 + t - HITA), rotation_euler=w * (t - HITA)), HITA, B1)
bB = round_('BulletB', .013); show(bB, SH2, G2); CAM5 = GP + V((-.33, .72, 1.05)); BD = (CAM5 + V((.09, 0, .02)) - MUZ); bake(bB, lambda t: dict(location=MUZ + BD * (.12 + 2.6 * (t - SH2)), rotation_euler=BD.to_track_quat('Z', 'Y').to_euler()), SH2, G2)
IMP = V((HUB.x, -HOLE, HOV + HUB.z + math.tan(rad(1.2)) * HOLE)); bC = round_('BulletC', .036); show(bC, G2, I1); BZ = lambda t: IMP + V((0, 0, -1)) * (HIT - t) * (1.05 if t < G3 else 1.9 if t < HIT else .95) + V((.10, .05, 0)) * max(0, t - HIT)
bake(bC, lambda t: dict(location=BZ(t), rotation_euler=(.5 * max(0, t - HIT), .7 * max(0, t - HIT), 8 * t)), G2, I1); step(bC, 'scale', [(G2, (.085,) * 3), (G3, (.036,) * 3)])
for i in range(26):   # streaks of air the bullet climbs past
    a = random.uniform(0, 360); q = tube(f'Air{i}', [(0, 0, 0), (0, 0, random.uniform(.10, .30))], .0007, light_mat('AirM', '#ffffff', 1.2, .35)); q.location = IMP + R3(a) * random.uniform(.10, .42) + V((0, 0, -.35 - 2.6 * i / 26)); show(q, G2, G3)
for i in range(70):
    s = random.uniform(.005, .020); q = box(f'Chip{i}', (s, s * random.uniform(.5, 2.4), s * .3), IMP, random.choice((FOAM, FOAM, BM, GLASSF)), 0); q.modifiers.clear(); up1 = i % 5 > 0; d = V((random.gauss(0, .38), random.gauss(0, .38), random.uniform(.4, 1.9) if up1 else -random.uniform(.2, .8))); w = V((random.uniform(-9, 9), random.uniform(-9, 9), 3)); show(q, HIT, I1)
    bake(q, lambda t, d=d, w=w: dict(location=IMP + d * (.05 + .62 * (1 - math.exp(-1.7 * (t - HIT)))) + V((0, 0, -.25)) * (t - HIT) ** 2, rotation_euler=w * (t - HIT)), HIT, I1)
for i in range(5): q = lathe(f'HitDust{i}', [(math.sin(b), -math.cos(b)) for b in [math.pi * j / 10 for j in range(11)]], IMP, light_mat(f'HitD{i}', '#e9e2d6', .8, .14, soft=True), 20); show(q, HIT, I1); bake(q, lambda t, i=i: dict(location=IMP + V((.03 * nz(i, 1), .03 * nz(i, 5), .12 + .10 * i)) * (1 + 1.4 * (t - HIT)), scale=[.03 + (.05 + .02 * i) * (1 - math.exp(-6 * (t - HIT)))] * 3), HIT, I1)

# ---------- what a blade is made of: one section, 1.9 m long, 0.8 m deep ----------
FO2 = foil(48); UPF = [c for c in FO2[1:24]]; LOF = [c for c in FO2[25:]]; LEN = 1.9; CW = .85
def skin(name, pts, o0, o1, m, x0=-LEN / 2, x1=LEN / 2, trim=0):
    ring = lambda x: [V((x, y * CW * (1 - trim), (z + math.copysign(o1, z)) * CW)) for y, z in pts] + [V((x, y * CW * (1 - trim), (z + math.copysign(o0, z)) * CW)) for y, z in reversed(pts)]; return loft(name, [ring(x0 + (x1 - x0) * i / 8) for i in range(9)], m)
CARB = mat('BladePaint', '#17191c', .3, coat=.9); CRM = mat('LamCream', '#f1e3c4', .5, bump=.3, scale=140); BLU = mat('LamBlue', '#2b7bd1', .45, bump=.3, scale=140); FO3 = mat('CoreBig', '#ee6a22', .8, bump=.7, scale=22)
LAY = [(skin('SkinT', UPF, .026, .036, CARB), 1.02, 0), (skin('LamT2', UPF, .014, .024, BLU), .70, 1), (skin('LamT1', UPF, .002, .012, CRM), .38, 2), (skin('LamB1', LOF, .002, .012, CRM), -.34, 2), (skin('LamB2', LOF, .014, .024, BLU), -.62, 1), (skin('SkinB', LOF, .026, .036, CARB), -.90, 0)]
band = skin('Band', UPF, .0365, .038, WHT, .50, .66); band.parent = LAY[0][0]
corex = loft('CoreBig', [[V((x, y * CW * .97, z * CW * .97)) for y, z in FO2] for x in [-LEN / 2 + .004 + (LEN - .008) * i / 8 for i in range(9)]], FO3); sect = group('Section', [a[0] for a in LAY] + [corex]); TL = q_(T('layers') - .06); CO = q_(T('light') - .04); pop = lambda u: 0 if u < 0 else 1 - math.exp(-9 * u) * math.cos(13 * u)
for o, z, k in LAY: bake(o, lambda t, z=z, k=k: dict(location=(-1.45 * (1 - math.exp(-4.2 * max(0, t - CO))) - .1 * max(0, t - CO), 0, z * (pop(t - TL - .20 * k) if t < I2 else math.exp(-((t - I2) / .13) ** 2)))), I1, I3)

sect.location = LAB; bake(sect, lambda t: dict(rotation_euler=(rad(sm([I1, TL, I2], [-150, -8, 12], t, .3)) if t < I2 else rad(6 * math.sin(3 * (t - I2))), rad(4 * math.sin(2 * t)), rad(sm([I1, I2], [-14, 20], t, .5) if t < I2 else 4))), I1, I3)
for o in [corex, band, *[a[0] for a in LAY]]: show(o, I1, I3)
CHR = mat('Steel', '#c4ccd4', .16, 1); bar = loft('SteelBar', [[V((x, y * CW * .9, z * CW * 1.25)) for y, z in FO2] for x in [-1.25 + 2.5 * i / 10 for i in range(11)]], CHR); show(bar, I3, K1)
def bar_fn(t):
    u = t - SLAM
    if u < 0: return dict(location=LAB2 + V((0, 0, .10 - u * 9.5 - u * u * 3)), rotation_euler=(rad(-10 * u * 6), rad(-26 * min(1, -u / .2)), rad(58)))
    h = .16 * abs(math.sin(9 * u)) * math.exp(-5 * u); return dict(location=LAB2 + V((.12 * u, 0, .10 + h)), rotation_euler=(rad(5 * math.sin(20 * u) * math.exp(-5 * u)), rad(7 * math.sin(14 * u) * math.exp(-5 * u)), rad(58 + 7 * u)))
bake(bar, bar_fn, I3, K1)
for i in range(26):
    s = random.uniform(.02, .06); q = box(f'Clod{i}', (s, s * 1.3, s * .8), LAB2, mat('Clod', '#8f8069', .95, bump=.8, scale=40), .004); d = R3(random.uniform(0, 360)) * random.uniform(.8, 2.6) + V((0, 0, random.uniform(1.6, 4))); show(q, SLAM, K1); bake(q, lambda t, d=d: dict(location=LAB2 + V(((d.x * .3), d.y * .3, 0)) + d * (t - SLAM) + V((0, 0, -4.9)) * (t - SLAM) ** 2, rotation_euler=d * (6 * (t - SLAM))), SLAM, K1)

# ---------- the landing pad ----------
CON = mat('Concrete', '#8e9296', .8, bump=.35, scale=9); PW = mat('PadPaint', '#f2f2ee', .6); PY = mat('PadYellow', '#f0b21c', .55); flat = lambda n, s, p, m: box(n, s, (PAD.x + p[0], PAD.y + p[1], PAD.z + .001), m, 0)
lathe('Pad', [(0, -.2), (6.6, -.2), (6.6, -.012), (6.55, 0), (0, 0)], PAD, CON, 96); lathe('PadRing', [(5.6, .001), (5.95, .001), (5.95, .004), (5.6, .004)], PAD, PY, 96)
flat('H1', (.55, 4.2, .006), (-1.35, 0), PW); flat('H2', (.55, 4.2, .006), (1.35, 0), PW); flat('H3', (2.2, .55, .006), (0, 0), PW)
for i in range(16): lathe('PadLamp', [(0, 0), (.07, 0), (.07, .05), (.04, .09), (0, .09)], PAD + R3(i * 22.5) * 6.3, mat('PadLampM', '#7dff9a', .2, emit=3), 16)
tube('SockPole', [tuple(PAD + V((-7.4, 3.4, -.05))), tuple(PAD + V((-7.4, 3.4, 4.6)))], .05, WHT); OR = mat('SockO', '#f0561d', .7); sock = group('Sock', [loft(f'Sock{i}', [oval((.1 + .42 * (i + j / 3), 0, -.05 * (i + j / 3) ** 1.5), .34 - .045 * (i + j / 3), .34 - .045 * (i + j / 3), 28) for j in range(4)], OR if i % 2 == 0 else WHT, caps=False) for i in range(5)]); sock.location = PAD + V((-7.4, 3.4, 4.45)); bake(sock, lambda t: dict(rotation_euler=(0, rad(7 + 8 * nz(4, 3 * t)), rad(-30 + 16 * nz(5, 2.4 * t)))), L1, END)
finish_acting(END)
BUTT = V((0, -.060, -.05)); FR = V((0, -.24, .97)); FL = V((-.30, -.30, .90)).normalized()   # gun space: +X is his left, -Y down the handle, +Z the barrel
for sk in sam.keys:   # no blink while he aims
    for c in curves(sk):
        if 'blink' in c.data_path:
            for q in c.keyframe_points:
                if any(a * FPS - 5 < q.co.x < b * FPS + 5 for a, b in ((0, A2), (G1, G2))): q.co.y = q.handle_left.y = q.handle_right.y = 0
for a, b in ((0, B1), (G1, G2)): grip(sam, gun, a, b, r=dict(at=BUTT - FR * .078 - V((.030, 0, 0)), fingers=FR, palm=(1, 0, 0)), l=dict(at=BUTT - FL * .080 + V((.058, -.014, .016)), fingers=FL, palm=(-1, 0, 0)))

# ---------- cameras ----------
cam = film_camera(); H_ = lambda t: V(heli_at(t)[0]); loc = lambda dx, dy, dz: (lambda t: H_(t) + V((dx, dy, dz)))
side1 = FD.cross(V((0, 0, 1))).normalized(); up1 = side1.cross(FD).normalized(); beh = lambda b, s, u: (lambda t: FLY(t) - FD * b + side1 * s + up1 * u); ahead = lambda k, s=0, u=0: (lambda t: FLY(t) + FD * k + side1 * s + up1 * u)
rl = lambda r, y, z: (lambda t: M_(t) + Matrix.Rotation(rad(ang(t)), 3, 'Z') @ V((r, y, z)))   # rides on the blade
bz = lambda dx, dy, dz: (lambda t: BZ(t) + V((dx, dy, dz))); bz2 = lambda dx, dy, dz: IMP + V((dx, dy, dz))
OUT = R3(ANGA); RT = lambda t: P1.lerp(M_(t), .45); mix = lambda c: (lambda w: (lambda t: c(t) + ((FLY(t) - c(t)).normalized() * (1 - w) + (RT(t) - c(t)).normalized() * w).normalized()))   # looks between the bullet and the rotor, so both stay in the picture
ca, cb, cc = (lambda t: FLY(t) + OUT * .42 - FD * .52), (lambda t: FLY(t) + OUT * .62 - FD * .34 + side1 * .10), (lambda t: FLY(t) + OUT * .55 - FD * .50); lk, lk2, lk3 = mix(ca), mix(cb), mix(cc)
shots(cam, [
 (A1, [(0, MAN + V((-.46, -1.45, 1.0)), MAN + V((-.34, .7, 2.95)), dict(fov=62, roll=-4)), (SH1 - .04, MAN + V((-.42, -.74, 1.42)), MAN + V((-.12, .50, 2.26)), dict(fov=58, roll=2)), (SH1 + .40, ca, lk(.42), dict(fov=66, roll=-7)), (SH1 + 1.05, cb, lk2(.45), dict(fov=66, roll=5)), (HITA - .15, cc, lk3(.35), dict(fov=62, roll=-3)), (B1, lambda t: P1 + OUT * .42 - FD * .66, lambda t: P1 + R3(ANGA + 90) * .05, dict(fov=54, roll=3))]),
 (B1, [(B1, lambda t: M_(t) + V((2.3, -2.6, 1.15)), lambda t: M_(t) + V((-.3, .3, -.5)), dict(fov=62, roll=-6)), (B2, lambda t: M_(t) + V((-1.5, -2.2, .62)), lambda t: M_(t) + V((.4, .4, -.35)), dict(fov=62, roll=6))]),
 (B2, [(B2, (1.2, -6.4, 1.0), lambda t: H_(t) + V((-1.0, 0, 1.6)), dict(fov=50)), (B2 + .62, (.4, -6.0, .9), lambda t: H_(t) + V((.1, 0, 1.9)), dict(fov=58, roll=-5)), (B3, (-.6, -5.8, 1.1), lambda t: H_(t) + V((2.0, 0, 1.7)), dict(fov=46, roll=-2))]),
 (B3, [(B3, (-3.4, -12.8, 1.5), lambda t: H_(t) + V((.1, 0, 2.95)), dict(fov=52, roll=-4)), (TICK[4], (.6, -10.6, 1.9), lambda t: H_(t) + V((.1, 0, 3.0)), dict(fov=52, roll=1)), (D1, (3.0, -9.2, 2.4), lambda t: H_(t) + V((.1, 0, 3.0)), dict(fov=55, roll=-3))]),
 (D1, [(D1, (-5.6, -6.2, .55), lambda t: H_(t) + V((0, 0, 1.3)), dict(fov=62, roll=-3)), (D1 + .6, (-5.4, -5.9, .5), lambda t: H_(t) + V((-.3, -.3, 1.5)), dict(fov=66)), (E1, (-5.1, -5.5, .5), lambda t: H_(t) + V((-.4, -.4, 1.4)), dict(fov=72, roll=7))]),
 (E1, [(E1, V((.18, 0, 8.0)) + R3(-84) * 4.5 + V((0, 0, .62)), V((.18, 0, 8.0)) + R3(-96) * 2.7, dict(fov=60, roll=-4)), (E2, V((.18, 0, 8.0)) + R3(-78) * 4.25 + V((0, 0, .42)), V((.18, 0, 8.0)) + R3(-62) * 2.7, dict(fov=60, roll=4))]),
 (E2, [(E2, rl(4.75, -.75, .85), rl(2.2, .05, -.35), dict(fov=62, roll=-9)), (E3, rl(4.30, -.42, .48), rl(2.2, .05, -.30), dict(fov=68, roll=6))]),
 (E3, [(E3, loc(-1.2, -6.4, 15.0), loc(.1, .9, 3.0), dict(fov=52, roll=-9)), (G1, loc(.5, -5.0, 12.2), loc(.1, 1.0, 3.0), dict(fov=52, roll=3))]),
 (G1, [(G1, CAM5 + V((-.16, .26, .24)), MAN + V((0, .16, 1.62)), dict(fov=42, roll=-6)), (G2, CAM5 + V((.02, .05, 0)), MAN + V((-.02, .2, 1.62)), dict(fov=36, roll=3))]),
 (G2, [(G2, bz(.55, -1.75, -.10), lambda t: BZ(t).lerp(IMP, .55), dict(fov=66, roll=-6)), (G3, bz(.22, -1.05, -.30), lambda t: BZ(t).lerp(IMP, .45), dict(fov=58, roll=4))]),
 (G3, [(G3, bz2(-.86, -.52, .34), bz2(0, 0, .07), dict(fov=46, roll=4)), (HIT + .10, bz2(-.80, -.46, .40), bz2(0, 0, .16), dict(fov=46, roll=2)), (I1, bz2(-.30, -.24, .50), bz2(0, 0, .02), dict(fov=46, roll=-6))]),
 (I1, [(I1, LAB + V((1.5, -3.6, .5)), LAB, dict(fov=48, roll=5)), (I2, LAB + V((2.3, -3.5, .9)), LAB + V((0, 0, .06)), dict(fov=52, roll=-3))]),
 (I2, [(I2, LAB + V((2.9, -2.3, .75)), LAB + V((.35, 0, 0)), dict(fov=48, roll=-5)), (I3, LAB + V((2.9, -1.0, .95)), LAB + V((-.15, 0, 0)), dict(fov=52, roll=4))]),
 (I3, [(I3, LAB2 + V((.9, -4.3, 1.25)), LAB2 + V((0, 0, .85)), dict(fov=50, roll=-4)), (SLAM, LAB2 + V((.5, -4.0, 1.15)), LAB2 + V((0, 0, .38)), dict(fov=50)), (K1, LAB2 + V((-.5, -3.2, 1.05)), LAB2 + V((0, 0, .16)), dict(fov=50, roll=4))]),
 (K1, [(K1, (2.5, -8.8, 17.0), lambda t: H_(t) + V((.4, 0, 1.6)), dict(fov=54, roll=-12)), (K2, (1.0, -8.0, 12.6), lambda t: H_(t) + V((.4, 0, 1.5)), dict(fov=52, roll=10))]),
 (K2, [(K2, (-3.8, -4.9, .55), lambda t: H_(t) + V((0, 0, 1.4)), dict(fov=50, roll=4)), (LOW, (-3.6, -5.2, .50), lambda t: H_(t) + V((.4, 0, 1.4)), dict(fov=62, roll=-4)), (L1, (-4.0, -5.4, .60), lambda t: H_(t) + V((1.2, 0, 1.5)), dict(fov=60, roll=-2))]),
 (L1, [(L1, PAD + V((-4.6, -6.4, .75)), PAD + V((.5, 0, 1.75)), dict(fov=56, roll=-3)), (L2, PAD + V((-3.3, -5.7, .60)), PAD + V((.4, 0, 1.40)), dict(fov=56, roll=2))]),
 (L2, [(L2, HOLEP + V((.55, .62, .74)), HOLEP + V((0, .06, 0)), dict(fov=54, roll=-12)), (L2 + .7, HOLEP + V((.10, .26, .52)), HOLEP + V((0, -.01, 0)), dict(fov=48, roll=-4)), (L2 + 1.1, HOLEP + V((.01, .16, .36)), HOLEP + V((0, -.02, -.05)), dict(fov=46, focus=1.5)), (END, HOLEP + V((.0, .075, .18)), HOLEP + V((0, -.06, -.15)), dict(fov=44, roll=3, focus=1.4))]),
], END, jolts=[(SH1, 1.6), (B2 + .62, 1.2), (HITA, 2.2), (B3 + .04, .8), (TICK[4] + .04, 1.0), (SH2, 1.8), (HIT, 2.0), (SLAM, 2.2), (LOW, 1.2), (LAND, .8)])
seg = [b - a for a, b in zip(CUT, CUT[1:])]; print('OUT end shots', len(seg), 'longest', round(max(seg), 2), 'shortest', round(min(seg), 2), 'cuts', [round(c, 2) for c in CUT])
cues(END, hits=[(0, 'rotor', .20, E1), (E2, 'rotor', .22, G2 - E2), (K1, 'strain', .30, L1 - K1), (L1, 'rotor', .22, END - L1),
  (SH1, 'gunshot', 1.0), (SH1 + .22, 'sweep', .6), (HITA - .10, 'whizz', .5), (HITA, 'crack', .8), (HITA + .02, 'debris', .35, .5), (B2 - .40, 'flyby', .75), (B3 + .02, 'impact', .55), *[(t, 'tick', .4) for t in TICK[:4]], (TICK[4], 'impact', .6), (D1 + .02, 'leap', .75),
  (E1 - .15, 'sweep', .8), (q_(T('400', 2)), 'impact', .55), (SH2, 'gunshot', 1.0), (HIT - .75, 'sweep', .85, .75), (HIT, 'crack', 1.0), (HIT + .03, 'debris', .5, 1.0),
  (TL, 'pop', .5), (TL + .2, 'pop', .5), (TL + .4, 'pop', .5), (I2 + .10, 'tick', .7), (CO, 'swish', .6), (SLAM, 'bar', .9), (SLAM, 'clang', .6), (SLAM, 'impact', .6),
  (LOW - .95, 'flyby', .8), (LAND, 'impact', .55), (L2 + .02, 'sweep', .55)])
bpy.ops.wm.save_as_mainfile(filepath=P + '/scene.blend', compress=False); print('OUT end', round(END, 2))
