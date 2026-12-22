# ---------- set, props, light, camera: exec'd after actor.py ----------
LIB = os.path.join(os.environ.get('ONETAKE_CACHE') or os.path.join(os.path.expanduser('~'), '.cache', 'one-take-3d-story'), 'lib')
def link(o, m=None):
    if o.name not in sc.collection.all_objects: sc.collection.objects.link(o)
    if m: o.data.materials.clear(); o.data.materials.append(m)
    return o
def mesh(name, bm, m=None, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me), m)
    for p in me.polygons: p.use_smooth = smooth
    return o
def box(name, size, loc, m, bevel=.006, rot=0, origin='center'):
    """size (x, y, z); loc = centre, or centre of the bottom with origin='base'."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if origin == 'base': bmesh.ops.translate(bm, vec=(0, 0, size[2] / 2), verts=bm.verts)
    o = mesh(name, bm, m); o.location = loc; o.rotation_euler.z = rad(rot)
    if bevel: b = o.modifiers.new('Bevel', 'BEVEL'); b.width = min(bevel, min(size) * .4); b.segments = 3; b.harden_normals = True
    return o
def lathe(name, prof, loc, m, seg=48, solid=0):
    """Round prop from [(radius, height), ...], bottom to top: plates, cups, glasses, lamps, table legs."""
    bm = bmesh.new(); vs = [bm.verts.new((r, 0, z)) for r, z in prof]; es = [bm.edges.new((a, b)) for a, b in zip(vs, vs[1:])]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=math.tau, steps=seg); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mesh(name, bm, m, True); o.location = loc
    if solid: s = o.modifiers.new('Solid', 'SOLIDIFY'); s.thickness = solid
    b = o.modifiers.new('Edge', 'EDGE_SPLIT'); b.split_angle = rad(40); return o
def tube(name, pts, r, m, cyclic=False):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; s = c.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1); s.use_cyclic_u = cyclic
    for p, q in zip(s.bezier_points, pts): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
    return link(bpy.data.objects.new(name, c), m)
def text(name, body, loc, size, m, rot=(90, 0, 0), depth=.004, font=None, parent=None):
    c = bpy.data.curves.new(name, 'FONT'); c.body = body; c.size = size; c.extrude = depth; c.align_x = 'CENTER'; c.align_y = 'CENTER'
    f = font or os.path.join(os.path.dirname(os.environ['KIT']), '..', 'assets', 'Poppins-Bold.ttf'); c.font = bpy.data.fonts.load(f, check_existing=True)
    o = link(bpy.data.objects.new(name, c), m); o.location = loc; o.rotation_euler = [rad(a) for a in rot]; o.parent = parent; return o
def lib(asset, loc, rot=0, height=None, name=None):
    """A Poly Haven model from the cache, standing on loc. height rescales it (m). Returns one empty that moves it all."""
    f = glob.glob(f'{LIB}/{asset}/**/*.blend', recursive=True) + glob.glob(f'{LIB}/{asset}/**/*.gltf', recursive=True)
    if not f: raise FileNotFoundError(f'{asset} not in the cache: python -I scripts/polyhaven.py get {asset} --to "{LIB}/{asset}" --res 1k')
    if f[0].endswith('.blend'):
        with bpy.data.libraries.load(f[0]) as (a, b): b.objects = a.objects
        ob = [o for o in b.objects if o]
    else: old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f[0]); ob = [o for o in bpy.data.objects if o not in old]
    e = link(bpy.data.objects.new(name or asset, None))
    for o in ob:
        link(o)
        if o.parent is None: o.parent = e
    up(); ms = [o for o in ob if o.type == 'MESH']; pts = [o.matrix_world @ V(c) for o in ms for c in o.bound_box]; lo = V([min(p[i] for p in pts) for i in range(3)]); hi = V([max(p[i] for p in pts) for i in range(3)]); k = height / (hi.z - lo.z) if height else 1
    for o in ob:
        if o.parent == e: o.location = o.location - V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    e.scale = (k,) * 3; e.location = loc; e.rotation_euler.z = rad(rot); return e
def texture(asset, name=None, size=1.0, tint=None, rough=None, coat=0):
    """Poly Haven texture set as a world-scale box-projected material. size = metres per tile."""
    fs = [f for f in glob.glob(f'{LIB}/{asset}/**/*.*', recursive=True) if f.lower().endswith(('.jpg', '.png', '.exr'))]; pick = lambda *k: next((f for f in fs if any(x in os.path.basename(f).lower() for x in k)), None)
    m = bpy.data.materials.new(name or asset); m.use_nodes = True; t = m.node_tree; p = pb(m).inputs; tc = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; t.links.new(tc.outputs['Object'], mp.inputs[0])
    def img(f, data):
        n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f, check_existing=True); n.projection = 'BOX'; n.projection_blend = .1; t.links.new(mp.outputs[0], n.inputs[0])
        if data: n.image.colorspace_settings.name = 'Non-Color'
        return n.outputs[0]
    c = img(pick('diff', '_col'), False)
    if tint: x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; t.links.new(c, x.inputs[6]); x.inputs[7].default_value = (*tint, 1); c = x.outputs[2]
    t.links.new(c, p['Base Color']); r = pick('rough', '_arm')
    if rough is not None: p['Roughness'].default_value = rough
    elif r: t.links.new(img(r, True), p['Roughness'])
    n = pick('nor_gl', 'nor')
    if n: nm = t.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = .6; t.links.new(img(n, True), nm.inputs[1]); t.links.new(nm.outputs[0], p['Normal'])
    p['Coat Weight'].default_value = coat; p['Coat Roughness'].default_value = .12; return m

def room(w=7.5, d=6.5, h=3.1, at=(0, 0), wall='#1c7f86', low='#6a3323', trim='#b87444', ceiling='#cfc6b8', floor=None, openings=None, rail=1.02, name='Room'):
    """Room centred on `at`. openings = {'N': [(offset, width, z0, z1, kind)], ...}; N = +Y, S = -Y, E = +X, W = -X;
    offset runs left to right as seen from inside; kind = window | door | open. Every wall exists, because the camera turns all the way round."""
    W_, L_, T_ = mat(name + '_wall', wall, .55, bump=.12, scale=90), mat(name + '_low', low, .45, coat=.15), mat(name + '_trim', trim, .35, coat=.3)
    fl = box(name + '_floor', (w, d, .1), (at[0], at[1], -.05), floor or texture('wood_floor', name + '_floorwood', 2.2, (.40, .29, .23), None, .4), 0); box(name + '_ceil', (w, d, .1), (at[0], at[1], h + .05), mat(name + '_ceiling', ceiling, .8), 0)
    root = {'N': (0, d / 2, 0, w), 'S': (0, -d / 2, 180, w), 'E': (w / 2, 0, -90, d), 'W': (-w / 2, 0, 90, d)}; glass = mat('Glass', '#ffffff', .02, trans=1); glass.node_tree.nodes  # thin pane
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
        for i in range(n): band  # panel grooves below the rail
        for i in range(1, n):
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
def window_light(side_pt, look, size=(1.4, 1.6), power=160, col='#dcecff'):
    l = bpy.data.lights.new('WindowLight', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = hexc(col); o = link(bpy.data.objects.new('WindowLight', l)); o.location = side_pt; o.rotation_euler = (V(look) - V(side_pt)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
def pendant(x, y, ceil=3.1, drop=.75, power=22):
    blk = mat('LampBlack', '#15161a', .3, coat=.6); z = ceil - drop; lathe('Lamp_rose', [(.0, ceil), (.07, ceil), (.07, ceil - .03), (0, ceil - .03)], (x, y, 0), blk); tube('Lamp_cord', [(x, y, ceil), (x, y, z)], .005, blk)
    lathe('Lamp_shade', [(.02, .02), (.05, .0), (.13, -.06), (.135, -.075)], (x, y, z), blk, solid=.004); lathe('Lamp_glass', [(.115, -.07), (.12, -.13), (.09, -.21), (.05, -.225)], (x, y, z), mat('LampGlass', '#ffffff', .03, trans=1), solid=.002); lathe('Lamp_bulb', [(0, -.19), (.035, -.18), (.052, -.14), (.03, -.09), (.018, -.06)], (x, y, z), mat('Bulb', '#ffd9a0', emit=16))
    l = bpy.data.lights.new('LampLight', 'POINT'); l.energy = power; l.color = (1, .74, .48); l.shadow_soft_size = .08; o = link(bpy.data.objects.new('LampLight', l)); o.location = (x, y, z - .3)
def string_lights(a, b, n=5, sag=.10, step=.22):
    a, b = V(a), V(b); m = mat('StringBulb', '#ffcf8a', emit=11); pts = []; T = max(2, int((b - a).length / step)); f = lambda u: a.lerp(b, u) - V((0, 0, sag * abs(math.sin(math.pi * n * u)))); tube('String_wire', [f(i / (T * 2)) for i in range(T * 2 + 1)], .0025, mat('Wire', '#20302e', .6))
    bm = bmesh.new()
    for i in range(T + 1): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.017, matrix=Matrix.Translation(f(i / T) - V((0, 0, .02))))
    return mesh('String_bulbs', bm, m, True)
def art(loc, yaw, w=.6, h=.8, kind=0, frame='#b5622e', cols=('#e8e0d0', '#d9472b', '#f0b43a', '#27476b', '#1c1c22')):
    """Framed abstract picture. loc = centre on the wall face, yaw = degrees the picture faces (0 = toward -Y). kind 0 rings, 1 blocks, 2 arches, 3 sun."""
    q = Matrix.Translation(V(loc)) @ Matrix.Rotation(rad(yaw), 4, 'Z'); e = link(bpy.data.objects.new('Art', None)); e.matrix_world = q; mm = [mat('Art_' + c, c, .6) for c in cols]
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
    e = link(bpy.data.objects.new('Desk', None)); B = mat('Desk_body_' + body, body, .4, coat=.3); ps = [box('Desk_top', (w, d, .04), (0, 0, h - .02), top or texture('wood_floor', 'DeskWood', 1.6, (.42, .27, .19), .28, .5), .01)] + [box('Desk_side', (.04, d - .06, h - .04), (s * (w / 2 - .06), 0, (h - .04) / 2), B) for s in (-1, 1)] + [box('Desk_back', (w - .16, .025, h * .5), (0, -d / 2 + .1, h * .68), B)]
    for p in ps: p.parent = e
    e.location = (x, y, 0); e.rotation_euler.z = rad(rot); return e
def chair_wood(x, y, rot=0, seat=.46, m=None):
    """Spindle chair. rot 0 faces -Y like an actor with face=0."""
    m = m or mat('ChairOak', '#b9783c', .35, coat=.4, bump=.05); e = link(bpy.data.objects.new('Chair', None)); P = []
    s = lathe('Chair_seat', [(0, seat - .035), (.19, seat - .035), (.215, seat - .02), (.215, seat - .006), (.2, seat), (0, seat - .008)], (0, 0, 0), m); P.append(s)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): P.append(tube('Chair_leg', [(a * .13, b * .13, seat - .03), (a * .19, b * .2, 0)], .014, m))
    for i in range(6): t = (i - 2.5) / 2.5; P.append(tube('Chair_spindle', [(t * .15, .17 - .03 * t * t, seat - .01), (t * .19, .245 - .05 * t * t, seat + .43)], .008 if abs(t) < 1 else .012, m))
    P.append(tube('Chair_rail', [(-.215, .195, seat + .43), (0, .255, seat + .455), (.215, .195, seat + .43)], .019, m))
    for p in P: p.parent = e
    e.location = (x, y, 0); e.rotation_euler.z = rad(rot); return e
def office_chair(x, y, rot=0, seat=.47, col='#d9662f'):
    c = mat('OfficeChair_' + col, col, .55, bump=.2, scale=300); k = mat('ChairBlack', '#14151a', .3, coat=.4); e = link(bpy.data.objects.new('OfficeChair', None)); P = [box('OC_seat', (.48, .46, .08), (0, .02, seat - .045), c, .035), box('OC_back', (.44, .07, .5), (0, .27, seat + .40), c, .032), lathe('OC_post', [(.03, .08), (.03, seat - .08)], (0, 0, 0), k), box('OC_arm', (.05, .05, .4), (0, .30, seat + .10), k, .01)]
    for i in range(5): a = i * math.tau / 5; P += [tube('OC_star', [(0, 0, .10), (.28 * math.cos(a), .28 * math.sin(a), .065)], .017, k), lathe('OC_wheel', [(0, 0), (.028, 0), (.03, .028), (.028, .056), (0, .056)], (.28 * math.cos(a), .28 * math.sin(a), 0), k, 16)]
    for p in P: p.parent = e
    e.location = (x, y, 0); e.rotation_euler.z = rad(rot); return e
def laptop(x, y, z, rot=0, col='#aeb4ba', screen='#bfe3ff'):
    """Slim laptop. rot 0: the user sits on the +Y side, like an actor with face=0."""
    m = mat('LaptopShell', col, .3, metal=.7); e = link(bpy.data.objects.new('Laptop', None)); P = [box('LT_base', (.31, .215, .014), (0, 0, .007), m, .005), box('LT_keys', (.27, .10, .002), (0, .0 - .02, .0148), mat('LT_keys', '#1b1d22', .5), 0)]
    lid = link(bpy.data.objects.new('LT_lid', None)); lid.parent = e; lid.location = (0, -.107, .012); lid.rotation_euler.x = rad(18)
    for p in (box('LT_back', (.31, .008, .205), (0, 0, .1025), m, .004), box('LT_screen', (.29, .001, .18), (0, .0046, .106), mat('LT_screen_' + screen, screen, .2, emit=1.4), 0), lathe('LT_logo', [(0, 0), (.016, 0), (.016, .001), (0, .001)], (0, -.0042, .11), mat('LT_logo', '#eef2f5', .2, emit=.5))): p.parent = lid
    bpy.data.objects[lid.children[-1].name].rotation_euler.x = rad(90)
    for p in P: p.parent = e
    e.location = (x, y, z); e.rotation_euler.z = rad(rot); return e
def mug(x, y, z, col='#f2c230'): 
    m = mat('Mug_' + col, col, .15, coat=1); o = lathe('Mug', [(0, .004), (.034, 0), (.040, .006), (.041, .092), (.038, .095), (.036, .09), (.035, .01), (0, .008)], (x, y, z), m); h = tube('Mug_handle', [(.039, 0, .075), (.066, 0, .068), (.068, 0, .036), (.039, 0, .022)], .0055, m); h.parent = o; return o
def plate(x, y, z, r=.13): return lathe('Plate', [(0, .003), (r * .62, .003), (r, .016), (r, .02), (r * .62, .008), (0, .008)], (x, y, z), mat('China', '#eef0f0', .12, coat=1))
def carton(name, size, loc, rot=0, th=.006, flaps=True):
    """Open cardboard box; origin at the centre of its base. One mesh, so hold() can carry it."""
    x, y, z = size; bm = bmesh.new()
    def b(sz, c, r=None): bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ (r or Matrix()) @ Matrix.Diagonal((*sz, 1)))
    b((x, y, th), (0, 0, th / 2))
    for s in (-1, 1):
        b((x, th, z), (0, s * y / 2, z / 2)); b((th, y, z), (s * x / 2, 0, z / 2))
        if flaps:
            f = y * .42; A = Matrix.Rotation(rad(s * -28), 4, 'X'); b((x * .98, f, th), V((0, s * y / 2, z)) + A.to_3x3() @ V((0, s * f / 2, 0)), A)
            B = Matrix.Rotation(rad(s * 35), 4, 'Y'); b((f, y * .98, th), V((s * x / 2, 0, z)) + B.to_3x3() @ V((s * f / 2, 0, 0)), B)
    o = mesh(name, bm, mat('Cardboard', '#b07a43', .85, bump=.25, scale=160)); o.location = loc; o.rotation_euler.z = rad(rot); return o

# ---------- light and world ----------
def world(hdri='wide_street_02', rot=0, strength=1.0):
    w = sc.world or bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; f = glob.glob(f'{LIB}/{hdri}/**/*.exr', recursive=True) + glob.glob(f'{LIB}/{hdri}/**/*.hdr', recursive=True)
    if not f: raise FileNotFoundError(f'HDRI {hdri} not in {LIB}')
    e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f[0]); m = t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2] = rad(rot); c = t.nodes.new('ShaderNodeTexCoord'); t.links.new(c.outputs['Generated'], m.inputs[0]); t.links.new(m.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
def soft_ceiling(x, y, w, d, z=3.0, power=110, col='#ffe6c8'):
    l = bpy.data.lights.new('CeilingSoft', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, d; l.energy = power; l.color = hexc(col); o = link(bpy.data.objects.new('CeilingSoft', l)); o.location = (x, y, z); o.visible_camera = False; o.visible_glossy = False; return o
def sun(direction=(.6, -.9, -.55), power=3.5, col='#ffd9a8', angle=2):
    l = bpy.data.lights.new('Sun', 'SUN'); l.energy = power; l.color = hexc(col); l.angle = rad(angle); o = link(bpy.data.objects.new('Sun', l)); o.rotation_euler = V(direction).to_track_quat('-Z', 'Y').to_euler(); return o
def look(exposure=-.15, contrast='AgX - Medium High Contrast'):
    v = sc.view_settings; v.view_transform = 'AgX'; v.look = contrast; v.exposure = exposure

# ---------- timing ----------
def words(project):
    import json
    return json.load(open(os.path.join(project, 'voice', 'words.json'), encoding='utf8'))
def T(word, n=1, end=False, _c={}):
    """Second at which the n-th `word` starts (or ends) in the voice."""
    if not _c: _c['w'] = words(os.environ['PROJECT'])
    f = lambda x: ''.join(c for c in x.lower() if c.isalnum()); h = [w for w in _c['w'] if f(w['w']) == f(word)]
    if len(h) < n: raise ValueError(f'"{word}" #{n} is not in the voice')
    return h[n - 1]['e' if end else 's']

# ---------- the one-take camera ----------
def camera(fov=112, fstop=2.0):
    """Curved wide lens. fov = vertical degrees across the 9:16 frame."""
    d = bpy.data.cameras.new('OneTake'); o = link(bpy.data.objects.new('OneTake', d)); sc.camera = o; d.type = 'PANO'; h = 36.0; d.sensor_fit = 'VERTICAL'; d.sensor_height = h; d.sensor_width = h * 9 / 16
    d.panorama_type = 'FISHEYE_EQUISOLID'; d.fisheye_fov = rad(200); d.fisheye_lens = h / 2 / (2 * math.sin(rad(fov / 4))); d.clip_start = .02
    d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.lens = d.fisheye_lens
    l = bpy.data.lights.new('CameraFill', 'AREA'); l.size = .7; l.energy = 7; l.color = (1, .93, .84); f = link(bpy.data.objects.new('CameraFill', l)); f.parent = o; f.location = (-.35, .45, .15); f.rotation_euler = (rad(-14), rad(-10), 0); f.visible_camera = False; f.visible_glossy = False
    return o
def take(cam, holds, end, whip=.42, shake=.35):
    """holds = [(t, pos, look, opts)]: from second t the camera is AT pos looking at look, and drifts until the next hold.
    opts: to = drift end position, look2 = drift end target, roll = degrees, roll2, whip = seconds for the move INTO this hold, cut = True for a hard cut, focus = point.
    pos, look, to, look2 and focus may be functions of t, to fly along with something.
    A whip is centred on t, eased in and out, so the new framing lands just after its word starts."""
    H = [(t, p, l, o[0] if o else {}) for t, p, l, *o in holds]; ev = lambda x, t: V(x(t)) if callable(x) else V(x); cam.rotation_mode = 'QUATERNION'; prev = None; N = round(end * FPS)
    qz = lambda p, l, r: (l - p).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), rad(r))
    def hold(i, t):
        t0, p, l, o = H[i]; p, l = ev(p, t), ev(l, t); t1 = H[i + 1][0] if i + 1 < len(H) else end; u = max(-.1, min(1.1, (t - t0) / max(.01, t1 - t0))); p2 = ev(o['to'], t) if 'to' in o else p + (l - p) * .10; l2 = ev(o['look2'], t) if 'look2' in o else l; r = o.get('roll', 0); r2 = o.get('roll2', r); e = u
        return p.lerp(p2, e), l.lerp(l2, e), r + (r2 - r) * e, (ev(o['focus'], t) if 'focus' in o else l.lerp(l2, e))
    for f in range(N + 1):
        t = f / FPS; i = max([k for k in range(len(H)) if H[k][0] <= t] or [0]); mix = None
        for k in range(1, len(H)):
            o = H[k][3]; w = o.get('whip', whip)
            if o.get('cut'): continue
            if H[k][0] - w / 2 < t < H[k][0] + w / 2: x = (t - H[k][0]) / w + .5; mix = (k, x * x * x * (x * (6 * x - 15) + 10))
        if mix:
            k, e = mix; a, la, ra, fa = hold(k - 1, t); b, lb, rb, fb = hold(k, t); via = H[k][3].get('via'); pos = a.lerp(b, e) if via is None else (a * (1 - e) ** 2 + V(via) * 2 * e * (1 - e) + b * e * e); q = qz(a, la, ra).slerp(qz(b, lb, rb), e); foc = (fa - a).length * (1 - e) + (fb - b).length * e
        else: a, la, ra, fa = hold(i, t); pos = a; q = qz(a, la, ra); foc = (fa - a).length
        n = lambda s: noise.noise(V((t * .55, s, 0))) * rad(shake) * 2
        q = q @ Euler((n(1), n(5), n(9))).to_quaternion(); q = -q if prev and prev.dot(q) < 0 else q; prev = q.copy()
        cam.location = pos; cam.rotation_quaternion = q; cam.data.dof.focus_distance = foc
        for path in ('location', 'rotation_quaternion'): cam.keyframe_insert(path, frame=f + 1)
        cam.data.dof.keyframe_insert('focus_distance', frame=f + 1)
    cuts = {round(h[0] * FPS) for h in H if h[3].get('cut')}
    for o in (cam, cam.data):
        for c in curves(o):
            for k in c.keyframe_points: k.interpolation = 'CONSTANT' if round(k.co.x) in cuts else 'LINEAR'
    sc['whoosh'] = [h[0] for h in H[1:] if not h[3].get('cut')]; sc['cuts'] = [h[0] for h in H[1:] if h[3].get('cut')]
    sc.frame_start, sc.frame_end = 1, N; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5; sc.render.motion_blur_position = 'START'
    return cam
def cull(r=1.9):
    """Switch off people while they are out of the picture (with r metres to spare for shadows and mirrors). One person costs 0.3-1.5 s per frame even when nobody sees them."""
    cam = sc.camera; d = cam.data; N = sc.frame_end; C = {(c.data_path, c.array_index): c for o in (cam, d) for c in curves(o)}; ev = lambda c, i, f, x: C[c, i].evaluate(f) if (c, i) in C else x; saved = 0
    seen = {a: set() for a in CAST}; A = {a: {(c.data_path, c.array_index): c for c in curves(a.r)} for a in CAST}
    for f in range(1, N + 2):
        p = V([ev('location', i, f, cam.location[i]) for i in range(3)]); fw = Quaternion([ev('rotation_quaternion', i, f, cam.rotation_quaternion[i]) for i in range(4)]) @ V((0, 0, -1)); half = rad(68) if d.type == 'PANO' else math.atan(20.7 / ev('lens', 0, f, d.lens))   # half the picture's diagonal
        for a in CAST:
            q = V([A[a]['location', i].evaluate(f) if ('location', i) in A[a] else a.r.location[i] for i in range(3)]) + V((0, 0, .95)) - p
            if q.length < r * 1.1 or fw.angle(q) - math.asin(r / q.length) < half: seen[a].update(range(f - 2, f + 3))
    for a in CAST:
        for o in (a.b, *[c for c in a.r.children_recursive if c.type == 'MESH' and c is not a.b]):
            old = next((c for c in curves(o) if c.data_path == 'hide_render'), None); was = [(old.evaluate(f) > .5 if old else o.hide_render) for f in range(1, N + 2)]; last = None
            for f in range(1, N + 2):
                h = was[f - 1] or f not in seen[a]
                if h != last: o.hide_render = h; o.keyframe_insert('hide_render', frame=f); last = h
        saved += sum(f not in seen[a] for f in range(1, N + 1))
    print(f'OUT end culled: {100 * saved / max(1, N * len(CAST)):.0f} % of the people-frames are switched off')
def cues(end, hits=(), **parts):
    """Write cues.json for scripts/mix.py, after take(): whooshes come from the camera moves. parts: tension=(a, b), joke=(a, b), warm=(a, b). hits=[(t, 'thud')]."""
    import json
    for f in range(1, sc.frame_end + 1, 6):
        sc.frame_set(f); c = sc.camera.matrix_world.translation
        for a in CAST:
            if min((a.r.matrix_world @ a.r.pose.bones[b].matrix @ V((0, .09, 0)) - c).length - r for b, r in (('head', .14), ('spine_03', .17), ('spine_01', .16))) < 0: print(f'OUT WARN camera inside {a.n} at {(f - 1) / FPS:.1f}s')
    ends = {round(c * FPS) for c in sc.get('cuts', [])}
    for o in sc.objects if ends else ():   # hold everything on the last frame before a cut, or its jump to the next shot smears
        for c in curves(o):
            for k in c.keyframe_points:
                if round(k.co.x) in ends: k.interpolation = 'CONSTANT'
            if c.data_path == 'rotation_euler':   # but a rotor keeps turning while the shutter is open: held still it shows one razor-sharp blade for a frame
                y = {round(k.co.x): k.co.y for k in c.keyframe_points}
                for x in [x for x in ends if x in y and x - 1 in y and y[x] != y[x - 1]]:
                    c.keyframe_points.insert(x + .5, y[x] + (y[x] - y[x - 1]) * .5).interpolation = 'CONSTANT'
                    next(k for k in c.keyframe_points if k.co.x == x).interpolation = 'LINEAR'
    if CAST: cull()
    with open(os.path.join(os.environ['PROJECT'], 'cues.json'), 'w') as f: json.dump(dict(end=end, whoosh=list(sc['whoosh']), cuts=list(sc.get('cuts', [])), hits=[list(h) for h in hits], **parts), f, indent=1)
def preview(times, out, percent=30, samples=24):
    """Small stills at these seconds, for looking at while blocking."""
    gpu(samples, percent)
    for i, t in enumerate(times): sc.frame_set(round(t * FPS) + 1); sc.render.filepath = f'{out}/p{i:02d}.png'; bpy.ops.render.render(write_still=True)
