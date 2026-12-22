"""What-if explainer: a bullet meets a helicopter rotor. Every cut hangs on a word of the voice."""
import os; exec(open(os.environ['KIT'], encoding='utf8').read())
for o in list(sc.objects): bpy.data.objects.remove(o)   # Blender's start-up cube, lamp and camera
P = os.environ['PROJECT']; END = 27.1; Z = V((0, 0, 0))
C2, C3, C4, C5, C6 = T('Those') + .45, T('than') + .1, T('hour', end=True) - .15, T('Many') + .37, T('Still') + .19   # the five cuts
SHOT = T('What') + .56; HIT = T('off', end=True) - .2; OPEN = T('core') + .15; LAND = 26.2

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
HUB = V((.18, 0, 2.80)); JOINT = 2.35; TIP = 3.84; CH = .20
def blade_mat():
    """Dark or pale paint, white tip band, green highlight, and a skin that burns back from the tip: every one a value you can key."""
    m = bpy.data.materials.new('Blade'); m.use_nodes = True; t = m.node_tree; N = t.nodes.new; L = t.links.new; p = pb(m); p.inputs['Roughness'].default_value = .5; k = {}
    for n in ('pale', 'green', 'open'): k[n] = N('ShaderNodeValue'); k[n].name = n; k[n].outputs[0].default_value = 0
    def mix(f, a, b): x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(f, x.inputs[0]); [L(v, x.inputs[j]) if hasattr(v, 'links') else setattr(x.inputs[j], 'default_value', (*hexc(v), 1)) for j, v in ((6, a), (7, b))]; return x.outputs[2]
    def ma(op, a, b): x = N('ShaderNodeMath'); x.operation = op; x.use_clamp = op == 'MULTIPLY_ADD'; [L(v, x.inputs[j]) if hasattr(v, 'links') else setattr(x.inputs[j], 'default_value', v) for j, v in ((0, a), (1, b))]; return x.outputs[0]
    at = N('ShaderNodeAttribute'); at.attribute_name = 'span'; s = N('ShaderNodeSeparateXYZ'); L(at.outputs['Vector'], s.inputs[0]); r, c = s.outputs[0], s.outputs[1]
    band = ma('MULTIPLY', ma('GREATER_THAN', r, 3.30), ma('LESS_THAN', r, 3.40)); base = mix(k['green'].outputs[0], mix(band, mix(k['pale'].outputs[0], '#090a0b', '#b9aa97'), '#e4e2dc'), '#3fae35')
    ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 5; L(at.outputs['Vector'], ns.inputs[0]); edge = ma('ADD', ma('ADD', r, ma('MULTIPLY', ma('POWER', ma('ABSOLUTE', ma('ADD', c, .13), 0), 2), -1.3)), ma('MULTIPLY', ns.outputs[0], .05)); d = ma('SUBTRACT', edge, ma('SUBTRACT', TIP + .12, k['open'].outputs[0]))   # > 0 = skin gone
    burn = N('ShaderNodeMapRange'); burn.inputs[1].default_value = -.07; burn.inputs[2].default_value = 0; L(d, burn.inputs[0]); L(mix(burn.outputs[0], base, '#050404'), p.inputs['Base Color']); L(ma('SUBTRACT', 1, ma('MULTIPLY', ma('GREATER_THAN', d, 0), ma('GREATER_THAN', k['open'].outputs[0], .01))), p.inputs['Alpha'])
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
    a = blade_part(f'Blade{k}in', .32, JOINT, 60, jag1=True); b = blade_part(f'Blade{k}out', JOINT, TIP, 50, jag0=True); e = link(bpy.data.objects.new(f'BladeRoot{k}', None)); e.parent = rotor; e.rotation_euler = (rad(4), rad(-1.2), rad(180 * k)); a.parent = b.parent = e; bl.append((e, a, b))
    for q in (box('Grip', (.34, .09, .06), (.24, 0, 0), SIL, .015), box('Bolt', (.05, .05, .1), (.36, 0, 0), DARK, .01), box('Horn', (.05, .14, .03), (.16, -.1, -.02), SIL, .006)): q.parent = e
for q in (box('Teeter', (.24, .12, .1), (0, 0, .0), SIL, .03), lathe('HubCap', [(0, -.08), (.07, -.08), (.07, .06), (.045, .1), (0, .11)], (0, 0, 0), SIL)): q.parent = rotor
for q in [o for o in rotor.children_recursive]: q.cycles.motion_steps = 5
tail = link(bpy.data.objects.new('TailRotor', None)); tail.location = (4.72, -.30, 1.5); tail.parent = heli
for k in (0, 180): q = plate2('TailBlade', [(.06, -.045), (.54, -.05), (.55, .05), (.06, .045)], .012, DARK, 'xz'); q.parent = tail; q.rotation_euler.y = rad(k); q.cycles.motion_steps = 5
core = blade_part('Core', 3.0, TIP - .035, 24, scale=.86, m=FOAM); core.parent = bl[0][0]; ribs = [box(f'Rib{i}', (.26, .007, .010), (TIP - .165 - .035 * i, -CH * (.27 + .042 * i), .0118 - .0012 * i), GLASSF, .002) for i in range(5)]
for q in ribs: q.parent = bl[0][0]

# ---------- world ----------
sky(sun_az=128, sat=1.2, gamma=1.3, tint=(.9, 1, 1.08)); ground(size=5.2, relief=1.0, tint=(.97, .96, .86), val=.62, haze_at=1800); look(-.1)
HOVER = 5.2; H2 = 2.4   # lower in shot 2, so its shadow is in the picture

# ---------- the shooter ----------
man = person('Sam', 'm', age=.42, hair='short1', hair_color='#7d5534', muscle=.6, wear=[('shoes04', '#22242a'), ('toigo_wool_pants', '#2c4a6e'), ('elvs_crude_t-shirt_male', '#c9ccd0')])
MAN = V((2.35, -5.5, 0)); sam = Actor(man, at=MAN[:2], face=180); AIM = V((-.05, .42, .9)).normalized(); GRIPAT = MAN + V((-.02, .34, 1.70)); SIDE = V((1, 0, 0))
arm = lambda s: dict(at=GRIPAT + SIDE * (.035 * s) - AIM * .06, fingers=AIM * .55 + SIDE * (-.5 * s) + V((0, .5, -.1)), palm=SIDE * -s, hand='grip')
sam.pose(0, 0, look=GRIPAT + AIM * 6, lean=-6, r=arm(1), l=arm(-1)); sam.pose(SHOT + .06, .05, lean=-15, r=dict(arm(1), at=arm(1)['at'] - AIM * .07 + V((0, -.03, .05))), l=dict(arm(-1), at=arm(-1)['at'] - AIM * .07 + V((0, -.03, .05)))); sam.pose(SHOT + .5, .4, lean=-6, r=arm(1), l=arm(-1))
G = [lathe('Barrel', [(.0, .05), (.012, .05), (.012, .22), (.007, .222), (.007, .2), (0, .2)], Z, SIL, 24), box('Rib', (.008, .012, .17), (0, .014, .135), SIL, .002), box('Lug', (.012, .02, .12), (0, -.018, .11), SIL, .003), box('GunFrame', (.02, .055, .10), (0, -.006, .0), SIL, .005), lathe('Drum', [(0, -.022), (.021, -.022), (.022, -.018), (.022, .022), (0, .022)], (0, -.004, .012), SIL, 24), box('Butt', (.022, .1, .035), (0, -.062, -.05), mat('Wood', '#3a1d10', .4), .008), tube('Guard', [(0, -.03, .02), (0, -.062, .005), (0, -.045, -.03)], .003, SIL), box('Sight', (.003, .012, .012), (0, .022, .21), DARK, .001), box('Hammer', (.006, .02, .012), (0, .026, -.045), DARK, .002)]
gun = group('Gun', G); gun.rotation_euler = AIM.to_track_quat('Z', 'Y').to_euler(); gun.location = GRIPAT + AIM * .05 + V((0, -.02, .035)); GP = gun.location.copy()
kick = lambda t: 0 if t < SHOT else min(1, (t - SHOT) / .05) * math.exp(-8 * max(0, t - SHOT - .05)); up_ = lambda k: Quaternion((1, 0, 0), rad(24 * k)) @ AIM   # recoil: back, up and the muzzle climbs
bake(gun, lambda t: dict(location=GP + (V((0, -.03, .05)) - AIM * .07) * kick(t), rotation_euler=up_(kick(t)).to_track_quat('Z', 'Y').to_euler()), SHOT, SHOT + .6)
MUZ = GP + AIM * .23; fl = [lathe(f'Flame{i}', [(0, 0), (r * .5, l * .12), (r, l * .35), (r * .5, l * .7), (0, l)], MUZ, light_mat(f'Flash{i}', c, 5, soft=True), 16) for i, (r, l, c) in enumerate(((.05, .6, '#ffe9b8'), (.03, .34, '#ffffff')))]
for i, o in enumerate(fl): o.rotation_euler = (AIM + V((0, 0, 0))).to_track_quat('Z', 'Y').to_euler(); show(o, SHOT, SHOT + .13); bake(o, lambda t: dict(location=GP + (V((0, -.03, .05)) - AIM * .07) * kick(t) + up_(kick(t)) * .23, rotation_euler=up_(kick(t)).to_track_quat('Z', 'Y').to_euler()), SHOT, SHOT + .13)
lp = bpy.data.lights.new('FlashLight', 'POINT'); lp.color = (1, .85, .6); lp.shadow_soft_size = .05; lo = link(bpy.data.objects.new('FlashLight', lp)); lo.location = MUZ + AIM * .1; step(lp, 'energy', [(0, 0), (SHOT, 400), (SHOT + .13, 0)])
for i in range(5):
    q = lathe(f'Puff{i}', [(.06 * math.sin(a), -.06 * math.cos(a)) for a in [math.pi * j / 12 for j in range(13)]], MUZ, light_mat(f'Smoke{i}', '#dfe6ee', .8, .10, soft=True), 24); d = V((random.uniform(-.3, .3), random.uniform(-.2, .3), random.uniform(.2, 1.2))); show(q, SHOT + .04, SHOT + .9)
    bake(q, lambda t, d=d, i=i: dict(location=MUZ + AIM * .15 * i + d * (1 - math.exp(-3 * (t - SHOT))) * .5, scale=[1 + 2.2 * (1 - math.exp(-3.5 * (t - SHOT)))] * 3), SHOT, SHOT + .9)
def round_(name, k=1):
    b = lathe(name, [(0, -.5), (.40, -.5), (.44, -.47), (.44, .12)] + [(.44 * math.sqrt(1 - ((h - .12) / .78) ** 2), h) for h in [.12 + .78 * i / 14 for i in range(1, 14)]] + [(0, .9)], Z, mat('Copper', '#e08a22', .16, 1), 48); b.scale = (k,) * 3; return b
bul = round_('Bullet', .011); K = .011 * 1.0
U = AIM.lerp(V((-.02, .10, 1)), .55).normalized(); path = lambda t: MUZ + U * (.2 + 1.7 * (t - SHOT) + 1.1 * max(0, t - SHOT - .2) ** 1.6); show(bul, SHOT + .04, C2)
bake(bul, lambda t: dict(location=path(t), rotation_euler=U.to_track_quat('Z', 'Y').to_euler(), scale=[K * smooth([0, SHOT + .4, SHOT + 1.0, C2], [1, 1.2, 2.6, 2.6], t)] * 3), SHOT, C2)

# ---------- shot 2: the number ----------
tx = text('Rpm', '400-500\nRPM', (.18, -.1, 0), .82, mat('Number', '#a9bccb', .35, .1), depth=.05, font='<builtin>'); tx.data.space_line = .82; show(tx, C2, C3); bake(tx, lambda t: dict(location=(.18, 0, H2 + smooth([C2, C2 + .7, T('500'), C3], [3.75, 4.2, 5.0, 5.55], t))), C2, C3)

# ---------- shot 4: the hit ----------
SX = -90; e, a, b = bl[0]   # blade 0 points to -Y in this shot
up(); rib = lambda r: V((HUB.x, -r, HOVER + HUB.z + math.tan(rad(1.2)) * r)); IMP = rib(JOINT); b2 = round_('Bullet2', .02); show(b2, C4 + 1.6, C5)
bake(b2, lambda t: dict(location=IMP + V((-.35, .1, 0)) * 0 + V((0, 0, -1)) * (HIT - t) * (1.9 if t < HIT else .42) + V((0, -.12 * (t - HIT) if t > HIT else 0, 0)), rotation_euler=(0, 0, 0) if t < HIT else (1.3 * (t - HIT), .9 * (t - HIT), 0)), C4 + 1.6, C5)
for o in (a, b): kb = o.data.shape_keys.key_blocks['torn']; step(kb, 'value', [(0, 0), (HIT, 0), (HIT + .1, 1), (C5 - 1 / FPS, 1)], True); step(kb, 'value', [(C5, 0)])
def fly(t):
    u = max(0, t - HIT); u = u if t < C5 else 0; return dict(location=(1.9 * u ** 1.2, .5 * u, .75 * u - .7 * u * u), rotation_euler=(rad(75 * u), rad(-22 * u), rad(16 * u)))
bake(b, fly, HIT, C5); step(b, 'location', [(C5, (0, 0, 0))]); step(b, 'rotation_euler', [(C5, (0, 0, 0))]); show(b, 0, None)
for i in range(26):
    s = random.uniform(.006, .022); q = box(f'Chip{i}', (s, s * random.uniform(.5, 2), s * .35), IMP, random.choice((TORN, BM, GLASSF)), 0); d = V((random.gauss(0, .5), random.gauss(0, .7), random.uniform(.3, 2.6))); w = V((random.uniform(-9, 9), random.uniform(-9, 9), 0)); show(q, HIT, C5)
    bake(q, lambda t, d=d, w=w: dict(location=IMP + d * (t - HIT) * .9 + V((0, 0, -1.1)) * (t - HIT) ** 2, rotation_euler=w * (t - HIT)), HIT, C5)

# ---------- keyed looks, rotor speeds, landing ----------
step(KEY['pale'].outputs[0], 'default_value', [(0, 0), (C3, 1), (C4, .12), (C5, 0)]); step(KEY['green'].outputs[0], 'default_value', [(0, 0), (T('blade') - .15, 0), (T('blade') + .05, 1), (T('slices') + .15, 1), (T('slices') + .4, 0)], True); step(KEY['open'].outputs[0], 'default_value', [(0, 0), (OPEN, .02), (OPEN + .4, .42), (C6 - 1 / FPS, .44)], True); step(KEY['open'].outputs[0], 'default_value', [(C6, 0)])
show(core, C5, C6); [show(q, OPEN + .14, C6) for q in ribs]
step(bl[0][0], 'rotation_euler', [(0, (rad(4), rad(-1.2), 0)), (C5, (rad(30), rad(13), 0)), (C6, (rad(4), rad(-1.2), 0))]); step(bl[0][0], 'scale', [(0, (1, 1, 1)), (C5, (1, 2.7, 2.2)), (C6, (1, 1, 1))]); step(bl[0][0], 'location', [(0, (0, 0, 0)), (C5, (.36, 0, 0)), (C6, (0, 0, 0))])   # shot 5 cheats: blade turned to the lens and wider, or the layers are too thin to see
spin(rotor, 2, [(0, 430, 20), (C2, 430), (C3 - .02, 430), (C3, 420, 0), (C3 + .55, 300), (C3 + 1.0, 14), (C4 - .02, 9), (C4, 0, 0), (C5, 0, 0), (C6, 420, 0), (END, 380)], END)
spin(tail, 1, [(0, 900, 0), (C3 + .55, 900), (C3 + 1.0, 30), (C4, 20, 0), (C5, 700, 0), (C6, 900, 0)], END)
BL4 = lambda t: dict(rotation_euler=(0, 0, rad(smooth([C4, C4 + .8, C4 + 1.45, C4 + 2.1, HIT, C5], [-300, -258, -182, -99, -90, -85], t, .3)))); bake(rotor, BL4, C4, C5 - 1 / FPS)   # shot 4: the blade sweeps past the lens and slows into the bullet
bake(bl[0][0], lambda t: dict(rotation_euler=(rad(4), rad(-1.2 + 2.6 * math.exp(-5 * (t - HIT)) * math.sin(42 * (t - HIT))), 0)), HIT, C5 - 1 / FPS)   # the stub shudders
def fly_at(t):
    if t >= C6: return (0, 0, smooth([C6, C6 + 1.2, LAND - .5, LAND], [3.1, 2.1, .32, 0], t, .3) + (.022 * math.exp(-5 * (t - LAND)) * abs(math.sin(15 * (t - LAND))) if t > LAND else 0))
    return (0, 0, H2 if C2 <= t < C3 else HOVER)
def fly_rot(t):
    if t < C6: return (0, 0, 0)
    return (smooth([C6, C6 + 1.2, LAND - .7, LAND], [-6, 4, -2, 0], t), smooth([C6, C6 + .7, C6 + 1.7, LAND - .8, LAND, LAND + .3], [-3, 4, -3, 6, 1.2, 0], t), smooth([C6, C6 + 1.6, LAND - .3, END], [-13, -2, 9, 10], t, .5))   # lean, flare (nose up) before touching down, tail coming round
hover(heli, 0, END, fly_at, fly_rot, lambda t: 1.1 if t < C2 else .55 if t < C3 else 1.2 if t < C4 else smooth([C4, C4 + 1.7], [1.2, 0], t) if t < C5 else .3 if t < C6 else smooth([C6, LAND - .6, LAND], [1, .5, 0], t), pivot=HUB)

# ---------- the shooter stands somewhere else in shot 4 ----------
M2 = V((-13.0, -1.9, 0)); Q = Quaternion((0, 0, 1), rad(-90)); D2 = lambda v: Q @ v; aim2 = D2(AIM); g2 = M2 + D2(GRIPAT - MAN)
arm2 = lambda s: dict(at=g2 + D2(arm(s)['at'] - GRIPAT), fingers=D2(arm(s)['fingers']), palm=D2(arm(s)['palm']), hand='grip'); f2 = 1 / FPS
sam.pose(round(C2 * FPS) / FPS, f2, at=M2[:2], yaw=90, look=g2 + aim2 * 6, lean=-6, r=arm2(1), l=arm2(-1))
step(gun, 'location', [(C2, M2 + D2(GP - MAN))]); step(gun, 'rotation_euler', [(C2, aim2.to_track_quat('Z', 'Y').to_euler())])
for o in [man, *man.parent.children_recursive, gun]:
    if o.type == 'MESH' or o is gun: show(o, 0, C5)
finish_acting(END)

# ---------- cameras ----------
for o in [*B, *tail.children]: step(o, 'hide_render', [(0, False), (C4 + 2.0, True), (C5, o.name.startswith('Stab')), (C6, False)])   # shot 4 ends on the blade alone
cam = film_camera(); hv = V((0, 0, HOVER)); bp = lambda d, el, az=-90: (lambda t: path(t) + V((math.cos(rad(el)) * math.cos(rad(az)), math.cos(rad(el)) * math.sin(rad(az)), math.sin(rad(el)))) * d)
near = lambda t: V((.18, -JOINT + .1, HOVER + HUB.z))
S3P = V((5.8, -7.0, HOVER + 8.2)); L3 = hv + V((.7, 0, .4))
fol = lambda k: (lambda t: path(t) + V((math.sin(2.6 * (t - SHOT) + .4), 0, .7 * math.cos(3.1 * (t - SHOT)))) * k)   # the bullet drifts through the picture, it is not nailed to the middle
shots(cam, [
 (0, [(0, MAN + V((-.46, -1.75, .95)), MAN + V((-.36, .7, 3.05)), dict(fov=62, roll=-3)), (SHOT - .06, MAN + V((-.40, -.72, 1.42)), MAN + V((-.12, .50, 2.26)), dict(fov=58, roll=2)), (SHOT + .12, MAN + V((-.36, -.48, 1.50)), MAN + V((-.10, .56, 2.55)), dict(fov=56, roll=2)), (SHOT + .5, bp(.75, -66), fol(.10), dict(fov=52)), (SHOT + 1.0, bp(.55, -52, -96), fol(.08), dict(fov=46)), (SHOT + 1.4, bp(.42, -8, -104), fol(.05), dict(fov=46, fstop=11)), (SHOT + 1.76, bp(.36, 34, -145), fol(.05), dict(fov=54, fstop=11, roll=6)), (C2, bp(.40, 55, -190), fol(.05), dict(fov=60, fstop=11))]),
 (C2, [(C2, (-.6, -11.4, 3.5), (.05, 0, 4.25), dict(fov=56)), (C2 + 2.4, (.2, -11.1, 5.2), (.1, 0, 4.15), dict(fov=56)), (C3, (1.0, -10.6, 7.0), (.15, 0, 4.17), dict(fov=56))]),
 (C3, [(C3, S3P * 1.28 - hv * .28 + V((1.6, .4, .4)), L3 + V((.5, 0, .3)), dict(fov=54)), (C4, S3P * .72 + hv * .28 + V((-1.0, -.4, .5)), L3 + V((.2, 0, .1)), dict(fov=54))]),
 (C4, [(C4, (-24, 1.6, 2.4), (0, -.4, 7.0), dict(fov=54, roll=2)), (C4 + .8, (-18.5, .6, 3.4), (0, -.9, 6.9), dict(fov=54)), (C4 + 1.45, (-9.5, -1.6, 6.2), (0, -1.6, 7.4), dict(fov=56, roll=-4)), (C4 + 2.1, (-2.7, -2.5, 8.0), (.18, -2.45, 8.2), dict(fov=57)), (HIT, (-2.0, -2.35, 8.12), (.18, -2.3, 8.25), dict(fov=58)), (C5, (-1.75, -2.2, 8.0), (.18, -2.25, 8.32), dict(fov=58, roll=2))]),
 (C5, [(C5, (4.35, -4.3, HOVER + 3.0), (4.25, 0, HOVER + 1.9), dict(fov=46)), (C5 + 1.2, (3.78, -2.55, HOVER + 2.72), (4.35, 0, HOVER + 1.95), dict(fov=46)), (C6, (3.62, -2.2, HOVER + 2.66), (4.33, 0, HOVER + 1.97), dict(fov=46))]),
 (C6, [(C6, S3P * 1.15 + V((.8, -1.4, -.6)), hv + V((1.3, 0, -2.6)), dict(fov=54, roll=-2)), (C6 + 1.6, (8.6, -9.4, 7.2), (1.5, 0, 1.9), dict(fov=54)), (END - 1.4, (8.8, -9.5, 4.4), (2.2, 0, 1.9), dict(fov=54)), (END, (8.5, -9.3, 2.9), (2.45, 0, 1.75), dict(fov=54))]),
], END, jolts=[(SHOT, 1.6), (HIT, 1.3), (LAND, .35)])
cues(END, hits=[(SHOT, 'gunshot'), (SHOT + .5, 'zip'), (HIT - .35, 'zip'), (HIT, 'crack'), (HIT, 'boom'), (OPEN, 'thud')], rotor=[(0, C2, 7, .5), (C2, C3 + .45, 7, 1.2), (C4, C5 - .5, 3, .8), (C6, END - .4, 7, .8)])
bpy.ops.wm.save_as_mainfile(filepath=P + '/scene.blend', compress=False); print('OUT end', round(END, 2))
