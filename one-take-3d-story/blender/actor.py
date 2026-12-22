# ---------- acting: exec'd after kit.py ----------
# Character space for plain tuples: (left +, forward +, up). A Vector is a WORLD point. The rest pose faces world -Y.
from mathutils.bvhtree import BVHTree
def curves(o):
    ad = o.animation_data
    if not ad or not ad.action: return []
    return [f for l in ad.action.layers for s in l.strips for b in s.channelbags for f in b.fcurves]
def _ease(o, kind='BEZIER'):
    for f in curves(o):
        for k in f.keyframe_points: k.interpolation = kind; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'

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

CAST, HOLDS = [], []
class Actor:
    def __init__(s, body, at=(0, 0), face=0, seat=None, idle=1.0):
        """at = floor point (x, y). face = yaw in degrees, 0 looks toward world -Y, 90 toward +X. seat = seat height in m, or None when standing."""
        s.b = body; s.r = body.parent; s.n = body.name; s.idle = idle; r = s.r; r.rotation_mode = 'XYZ'
        s.seat = seat; r.location = (at[0], at[1], 0); r.rotation_euler = (0, 0, rad(face)); s.face_yaw = face
        for p in r.pose.bones: p.rotation_mode = 'QUATERNION'
        s.bone = {b.name: b for b in r.data.bones}; s.state = {}; s.last_look = None
        s._fit(); s._face_setup(); up()
        s.hipz = s.bone['thigh_l'].head_local.z; s.ank = {k: s.bone['foot_' + k].head_local.copy() for k in 'lr'}
        s.arm = (s.bone['upperarm_l'].length + s.bone['lowerarm_l'].length) * .985
        s.leg = (s.bone['thigh_l'].length + s.bone['calf_l'].length) * .995
        s.ctl = {}
        for k in 'lr':
            for part in ('hand', 'foot', 'elbow', 'knee'):
                e = bpy.data.objects.new(f'{s.n}_{part}_{k}', None); e.empty_display_size = .06; e.rotation_mode = 'QUATERNION'; e.parent = r
                sc.collection.objects.link(e); s.ctl[part + k] = e
        s._ik(); s._set(r, 'location', r.location.copy(), 0, 0, 'root'); s._set(r, 'rotation_euler', r.rotation_euler.copy(), 0, 0, 'root'); s.pose(0, snap=True, arms='down'); CAST.append(s)
    # -- build helpers
    def parts(s): return [o for o in bpy.data.objects if o.name.startswith(s.n + '_') and o.type == 'MESH']
    def _fit(s):
        """Push clothes out of the body, and later garments (list the top last) out of earlier ones."""
        dg = bpy.context.evaluated_depsgraph_get(); hid = []
        for m in s.b.modifiers:
            if m.type in ('ARMATURE',): hid.append(m); m.show_viewport = False
        up(); ev = s.b.evaluated_get(dg); me = ev.to_mesh(); trees = [(BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]), .004)]; ev.to_mesh_clear()
        for m in hid: m.show_viewport = True
        wears = sorted((o for o in s.parts() if '_wear' in o.name), key=lambda o: o.name)
        for o in wears:
            if o.get('soft'):   # iron out navel and ribs that a tight library shirt copies from the body
                bm = bmesh.new(); bm.from_mesh(o.data); vs = [v for v in bm.verts if not v.is_boundary]
                for _ in range(14): bmesh.ops.smooth_vert(bm, verts=vs, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
                bm.to_mesh(o.data); bm.free()
            for tr, gap in trees:
                for v in o.data.vertices:
                    c, n, i, d = tr.find_nearest(v.co, .05)
                    if c is not None:
                        k = (v.co - c).dot(n)
                        if k < gap and d < .045: v.co = v.co + n * (gap - k)
            trees.append((BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]), .015))
            cs = o.modifiers.new('Folds', 'CORRECTIVE_SMOOTH'); cs.iterations = 10; cs.factor = .5; cs.smooth_type = 'LENGTH_WEIGHTED'
            i = next((i for i, m in enumerate(o.modifiers) if m.type == 'ARMATURE'), 0); o.modifiers.move(len(o.modifiers) - 1, i + 1)
        # hide whatever is well under a later layer (skin under cloth, trousers under a shirt): it can never poke through while moving
        for li, o in enumerate([s.b] + wears[:-1]):
            bm = bmesh.new(); bm.from_mesh(o.data)
            if o is s.b:
                mix = o.shape_key_add(name='_mix', from_mix=True); co = [d.co.copy() for d in mix.data]; o.shape_key_remove(mix)
                for v, c in zip(bm.verts, co): v.co = c
            bm.normal_update(); cov = set()
            for v in bm.verts:
                for tr, _ in trees[li + 1:]:
                    if tr.ray_cast(v.co - v.normal * .03, v.normal, .095)[0] is not None: cov.add(v.index); break
            bm.verts.ensure_lookup_table(); nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
            for _ in range(4): cov |= {j for i in cov for j in nb[i]}   # close pinholes, then trim back to a margin at cuffs and hems
            for _ in range(6): cov = {i for i in cov if all(j in cov for j in nb[i])}
            bm.free(); g = o.vertex_groups.new(name='covered'); g.add(list(cov), 1, 'REPLACE'); mk = o.modifiers.new('Hide covered', 'MASK'); mk.vertex_group = 'covered'; mk.invert_vertex_group = True
        for o in [s.b] + s.parts():
            for p in o.data.polygons: p.use_smooth = True
            sd = next((m for m in o.modifiers if m.type == 'SUBSURF'), None) or o.modifiers.new('Smooth', 'SUBSURF'); sd.levels = 0; sd.render_levels = 1; sd.show_render = not o.name.endswith(('_teeth', '_lashes', '_brows'))
    def _face_setup(s):
        b = s.b
        for u in UNITS: TargetService.load_target(b, f'{TG}/expression/units/caucasian/{u}.target.gz', weight=0, name=u)
        for k, w in (('l', 'left'), ('r', 'right')): TargetService.load_target(b, f'{TG}/expression/units/caucasian/eye-{w}-closure.target.gz', weight=0, name='blink_' + k)
        kb = b.data.shape_keys.key_blocks; n = len(b.data.vertices); names = UNITS + ['blink_l', 'blink_r']
        for k in names: kb[k].slider_max = 1.5
        base = np.empty(n * 3, np.float32); kb[0].data.foreach_get('co', base); D = {}
        for k in names: a = np.empty(n * 3, np.float32); kb[k].data.foreach_get('co', a); D[k] = (a - base).reshape(-1, 3)
        cur = np.array([v.co for v in b.shape_key_add(name='_mix', from_mix=True).data]); b.shape_key_remove(b.data.shape_keys.key_blocks['_mix'])
        s.keys = [b.data.shape_keys]
        zmin = s.bone['head'].head_local.z - .04; tg = {g.index for g in b.vertex_groups if 'teeth' in g.name.lower()}
        def tree(ix): kd = kdtree.KDTree(len(ix)); [kd.insert(cur[i], int(i)) for i in ix]; kd.balance(); return kd
        ix_t = [v.index for v in b.data.vertices if any(g.group in tg for g in v.groups)]; print('OUT teeth helper verts', len(ix_t))
        kf = tree(np.where(cur[:, 2] > zmin)[0]); kt = tree(ix_t) if ix_t else kf
        for o in s.parts():
            if not o.name.endswith(('_brows', '_lashes', '_teeth')): continue
            kd = kt if o.name.endswith('_teeth') else kf; near = [kd.find_n(v.co, 4) for v in o.data.vertices]; o.shape_key_add(name='Basis')
            idx = np.array([[h[1] for h in q] for q in near]); w = np.array([[1 / (h[2] + 1e-4) for h in q] for q in near]); w /= w.sum(1, keepdims=True); co = np.array([v.co for v in o.data.vertices])
            for k in names:
                d = (D[k][idx] * w[..., None]).sum(1)
                if np.abs(d).max() < 1e-4: continue
                sk = o.shape_key_add(name=k); sk.slider_max = 1.5; sk.data.foreach_set('co', (co + d).astype(np.float32).ravel())
            s.keys.append(o.data.shape_keys)
        # eyeballs become two objects on the head bone so they can aim
        e = bpy.data.objects[s.n + '_eyes']; s.eye = {}
        for k in 'lr':
            o = e.copy(); o.data = e.data.copy(); o.name = f'{s.n}_eye_{k}'; sc.collection.objects.link(o)
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.x > 0) != (k == 'l')], context='VERTS'); bm.to_mesh(o.data); bm.free()
            c = sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices); lo = V([min(v.co[i] for v in o.data.vertices) for i in range(3)]); hi = V([max(v.co[i] for v in o.data.vertices) for i in range(3)]); c = (lo + hi) / 2
            o.data.transform(Matrix.Translation(-c))
            for m in list(o.modifiers): 
                if m.type in ('ARMATURE', 'MASK'): o.modifiers.remove(m)
            o.parent = s.r; o.parent_type = 'BONE'; o.parent_bone = 'head'; hb = s.bone['head']
            o.matrix_parent_inverse = Matrix(); M = hb.matrix_local @ Matrix.Translation((0, hb.length, 0)); o.matrix_basis = M.inverted() @ Matrix.Translation(c)
            o.rotation_mode = 'QUATERNION'; s.eye[k] = (o, c, o.rotation_quaternion.copy())
        bpy.data.objects.remove(e)
    def _ik(s):
        pb_ = s.r.pose.bones
        for k in 'lr':
            sx = 1 if k == 'l' else -1
            for low, hi, end, tgt, pole, guess in (('lowerarm_', 'upperarm_', 'hand_', 'hand', 'elbow', V((sx * .42, -.25, .95))), ('calf_', 'thigh_', 'foot_', 'foot', 'knee', V((sx * .1, -.2, s.hipz * .55)))):
                t = s.ctl[tgt + k]; p = s.ctl[pole + k]; c = pb_[low + k].constraints.new('IK'); c.target = t; c.chain_count = 2; c.use_stretch = False; c.pole_target = p
                t.location = guess; p.location = s.bone[hi + k].head_local + (V((sx * .5, .5, -.5)) if tgt == 'hand' else V((sx * .02, -1, -.3)))
                cr = pb_[end + k].constraints.new('COPY_ROTATION'); cr.target = t; best = None
                for a in range(-180, 180, 6):
                    c.pole_angle = rad(a); up(); e = (s.r.matrix_world @ pb_[low + k].head - p.matrix_world.translation).length
                    if best is None or e < best[0]: best = (e, a)
                c.pole_angle = rad(best[1]); up()
    # -- maths
    def w(s, p):
        """tuple (left, forward, up) or world Vector -> rig space"""
        return s.r.matrix_world.inverted() @ p if isinstance(p, V) else V((p[0], -p[1], p[2]))
    def d(s, p): return (s.r.matrix_world.to_3x3().inverted() @ p if isinstance(p, V) else V((p[0], -p[1], p[2]))).normalized()
    def _handq(s, k, fingers, palm):
        B = s.bone; h = B['hand_' + k]; F = (B['middle_01_' + k].head_local - h.head_local).normalized(); S = B['pinky_01_' + k].head_local - B['index_01_' + k].head_local
        P = (F.cross(S) if k == 'r' else S.cross(F)).normalized(); A = Matrix((F, P, F.cross(P))).transposed()
        f = s.d(fingers); p = s.d(palm); p = p - p.dot(f) * f
        if p.length < .05: p = V((0, 0, -1)) - f * -f.z
        p.normalize(); return (Matrix((f, p, f.cross(p))).transposed() @ A.inverted() @ h.matrix_local.to_3x3()).to_quaternion()
    def _arm(s, k, a):
        """named arm pose or dict(at=, fingers=, palm=, hand=) -> full dict. Uses the body as posed right now."""
        P = s.r.pose.bones; sx = 1 if k == 'l' else -1; f = lambda v: V((v.x, -v.y, v.z)); sh = f(P['upperarm_' + k].head); hd = f(P['head'].head); L = s.arm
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
        if 'fingers' not in b: g = s.w(p) - P['upperarm_' + k].head; b['fingers'] = (g.x, -g.y, g.z * .4)
        b.setdefault('palm', (-sx * .5, 0, -1)); b.setdefault('hand', 'rest'); return b
    def _set(s, o, path, val, t, dur, tag):
        key = (o.name, path); old = s.state.get(key); val = val.copy() if hasattr(val, 'copy') else val
        if old is not None and dur > 0:
            setattr(o, path, old); o.keyframe_insert(path, frame=(t - dur) * FPS + 1, group=tag)
            if path == 'rotation_quaternion' and old.dot(val) < 0: val = -val
        setattr(o, path, val); o.keyframe_insert(path, frame=t * FPS + 1, group=tag); s.state[key] = val
    def pose(s, t, dur=.35, snap=False, seat='same', lean=None, twist=None, side=None, look='same', face=None, arms=None, l=None, r=None, at=None, yaw=None, feet=None, tilt=None):
        """Reach this pose at second t, starting dur seconds earlier. Anything left out keeps its last value.
        lean/twist/side/tilt in degrees. look = world Vector, (left, fwd, up) tuple, object, Actor or None (straight ahead)."""
        if snap: dur = 0
        R = s.r; P = R.pose.bones; st = s.state; F = lambda k, v, dflt: st.setdefault('_' + k, dflt) if v is None else st.__setitem__('_' + k, v) or v
        lean = F('lean', lean, 0); twist = F('twist', twist, 0); side = F('side', side, 0); tilt = F('tilt', tilt, 0)
        if seat != 'same': s.seat = seat
        if at is not None: s._set(R, 'location', V((at[0], at[1], 0)), t, dur, 'root')
        if yaw is not None: s._set(R, 'rotation_euler', Euler((0, 0, rad(yaw))), t, dur, 'root')
        R.location = st.get((R.name, 'location'), R.location); R.rotation_euler = st.get((R.name, 'rotation_euler'), R.rotation_euler)
        # pelvis
        z = (s.seat + .115 if s.seat is not None else s.hipz - .012) - s.hipz; inv = s.bone['pelvis'].matrix_local.to_3x3().inverted(); s._set(P['pelvis'], 'location', inv @ V((0, 0, z)), t, dur, 'pelvis')
        def rot(n, *ar):
            I = s.bone[n].matrix_local.to_3x3().inverted(); q = Quaternion()
            for ax, dg in ar: q = q @ Quaternion(I @ V(ax), rad(dg))
            s._set(P[n], 'rotation_quaternion', q, t, dur, n)
        X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
        rot('pelvis', (X, lean * .25 if s.seat is None else -4))
        for n, a in (('spine_01', .3), ('spine_02', .4), ('spine_03', .3)): rot(n, (X, lean * a), (Z, twist * a), (Y, side * a))
        # look: neck and head share the turn, the eyes finish it
        if not (isinstance(look, str) and look == 'same'): s.last_look = look
        P['neck_01'].rotation_quaternion = P['head'].rotation_quaternion = Quaternion(); up(); lk = s.last_look; ey = pt = 0; H = P['head'].matrix.to_3x3() @ s.bone['head'].matrix_local.to_3x3().inverted(); eyec = P['head'].head + H @ V((0, -.09, .075))
        if isinstance(lk, Actor): lk = lk.eyes()
        elif hasattr(lk, 'matrix_world'): lk = lk.matrix_world.translation.copy()
        if lk is not None:
            g = H.inverted() @ (s.w(lk) - eyec); ey = math.degrees(math.atan2(g.x, -g.y)); pt = math.degrees(math.atan2(-g.z, math.hypot(g.x, g.y)))
        hy = max(-68, min(68, ey * .86)); hp = max(-32, min(38, pt * .8)); rot('neck_01', (Z, hy * .4), (X, hp * .35)); rot('head', (Z, hy * .6), (X, hp * .65), (Y, tilt)); up()
        for k in 'lr':
            o, c, q0 = s.eye[k]; I = (s.bone['head'].matrix_local.to_3x3()).inverted(); a = max(-26, min(26, ey - hy)); b_ = max(-16, min(16, pt - hp))
            s._set(o, 'rotation_quaternion', Quaternion(I @ V(Z), rad(a)) @ Quaternion(I @ V(X), rad(b_)) @ q0, t, min(dur, .12), 'eye')
        # arms
        if arms: st['_l'] = st['_r'] = arms
        if l is not None: st['_l'] = l
        if r is not None: st['_r'] = r
        for k in 'lr':
            a = s._arm(k, st['_' + k]); tgt = s.w(a['at']); sh = P['upperarm_' + k].head.copy(); v = tgt - sh
            if v.length > s.arm:
                if v.length > s.arm + .03: print(f'OUT WARN {s.n} hand_{k} {v.length - s.arm:.2f} m out of reach at {t:.2f}s')
                tgt = sh + v.normalized() * s.arm
            s._set(s.ctl['hand' + k], 'location', tgt, t, dur, 'hand'); s._set(s.ctl['hand' + k], 'rotation_quaternion', s._handq(k, a['fingers'], a['palm']), t, dur, 'hand')
            sx = 1 if k == 'l' else -1; e = a.get('elbow', (.55, -.45, -.8)); s._set(s.ctl['elbow' + k], 'location', sh + V((sx * e[0], -e[1], e[2])), t, dur, 'hand')
            four, th, *ix = FIST[a['hand']] if isinstance(a['hand'], str) else a['hand']; h = s.bone['hand_' + k]; Fv = (s.bone['middle_01_' + k].head_local - h.head_local).normalized(); S = s.bone['pinky_01_' + k].head_local - s.bone['index_01_' + k].head_local; Pn = (Fv.cross(S) if k == 'r' else S.cross(Fv)).normalized()
            for fn, m in (('index', .93), ('middle', 1), ('ring', 1.04), ('pinky', 1.08)):
                cu = four if fn != 'index' else ix[0] if ix else FIST['flat'][0] if a['hand'] == 'point' else four
                for i in (1, 2, 3): b = s.bone[f'{fn}_0{i}_{k}']; s._set(P[b.name], 'rotation_quaternion', Quaternion(b.matrix_local.to_3x3().inverted() @ Fv.cross(Pn), rad(cu[i - 1] * m)), t, dur, 'fingers')
            for i in (1, 2, 3): b = s.bone[f'thumb_0{i}_{k}']; T = (b.tail_local - b.head_local).normalized(); s._set(P[b.name], 'rotation_quaternion', Quaternion(b.matrix_local.to_3x3().inverted() @ T.cross(Pn).normalized(), rad(th[i - 1])), t, dur, 'fingers')
        # legs
        if feet is not None: st['_feet'] = feet
        ft = st.get('_feet') or {}
        for k in 'lr':
            sx = 1 if k == 'l' else -1; dx, dy, dz, ty = ft.get(k, (0, 0, 0, 0)); a0 = s.ank[k]
            loc = V((a0.x * .72 + sx * dx, a0.y - (.46 if s.seat is not None else 0) - dy, a0.z + dz)); s._set(s.ctl['foot' + k], 'location', loc, t, dur, 'foot')
            s._set(s.ctl['foot' + k], 'rotation_quaternion', (Matrix.Rotation(rad(sx * (8 + ty)), 3, 'Z') @ s.bone['foot_' + k].matrix_local.to_3x3()).to_quaternion(), t, dur, 'foot')
            s._set(s.ctl['knee' + k], 'location', V((a0.x + sx * .06, a0.y - 1.4, s.hipz * .75)), t, dur, 'foot')
        if face: s.face(t, face, min(dur, .3))
        up(); return s
    def face(s, t, name, dur=.2, amount=1.0):
        want = {}
        for k, v in (FACES[name] if isinstance(name, str) else name).items():
            pre, _, suf = k.partition('-'); ks = [k] if k in UNITS else [f'{pre}-left-{suf}', f'{pre}-right-{suf}']
            for q in ks: want[q] = v * amount
        for sk in s.keys:
            for u in UNITS:
                if u not in sk.key_blocks: continue
                kb = sk.key_blocks[u]; key = (sk.name, u); old = s.state.get(key, 0.0); new = want.get(u, 0.0)
                if old == new and key in s.state: continue
                if dur: kb.value = old; kb.keyframe_insert('value', frame=(t - dur) * FPS + 1)
                kb.value = new; kb.keyframe_insert('value', frame=t * FPS + 1); s.state[key] = new
        return s
    def eyes(s): up(); P = s.r.pose.bones['head']; return s.r.matrix_world @ (P.matrix @ s.bone['head'].matrix_local.inverted() @ (sum((e[1] for e in s.eye.values()), V()) / 2))
    def palm(s, k, out=.045, along=.09):
        """World point in the palm, for placing a prop before hold()."""
        up(); M = s.r.matrix_world @ s.r.pose.bones['hand_' + k].matrix @ s.bone['hand_' + k].matrix_local.inverted(); h = s.bone['hand_' + k]; F = (s.bone['middle_01_' + k].head_local - h.head_local).normalized(); S = s.bone['pinky_01_' + k].head_local - s.bone['index_01_' + k].head_local; Pn = (F.cross(S) if k == 'r' else S.cross(F)).normalized()
        return M @ (h.head_local + F * along + Pn * out)
    def walk(s, t0, t1, to, yaw=None, step=.62, swing=True):
        """Walk from the current floor point to `to`, facing the way he walks, then turn to yaw."""
        R = s.r; a = R.location.copy(); b = V((to[0], to[1], 0)); d = b - a; dist = d.length; y0 = math.degrees(R.rotation_euler.z); yw = math.degrees(math.atan2(d.x, -d.y)); yw = y0 + (yw - y0 + 180) % 360 - 180
        n = max(2, round(dist / step)); N = round((t1 - t0) * FPS); ye = yw if yaw is None else yw + (yaw - yw + 180) % 360 - 180; P = s.r.pose.bones; keep = {k: s.ctl['hand' + k].location.copy() for k in 'lr'}
        side0 = {k: V((s.ank[k].x * .72, s.ank[k].y, s.ank[k].z)) for k in 'lr'}
        for i in range(0, N + 1, 2):
            u = i / N; e = u * u * (3 - 2 * u) * .35 + u * .65; f = t0 * FPS + 1 + i; pos = a.lerp(b, e); ph = e * n
            yawn = y0 + (yw - y0) * min(1, u / .18) + (ye - yw) * max(0, (u - .82) / .18); R.location = pos; R.rotation_euler = (0, 0, rad(yawn)); R.keyframe_insert('location', frame=f); R.keyframe_insert('rotation_euler', frame=f)
            Q = Matrix.Rotation(rad(yawn), 4, 'Z').inverted()
            for j, k in enumerate('lr'):   # one foot plants while the other passes it
                q = ph + j; c = math.floor(q / 2); g = q / 2 - c; fr = lambda m: max(0, min(n, m)) / n * dist
                p0, p1 = fr(2 * c - j - .5 + .5), fr(2 * c - j + 2); sw = max(0, min(1, (g - .5) * 2)); w_ = sw * sw * (3 - 2 * sw); along = p0 + (p1 - p0) * w_
                off = (d.normalized() * along + a) - pos; o = Q.to_3x3() @ off; c_ = s.ctl['foot' + k]; c_.location = side0[k] + o + V((0, 0, .10 * math.sin(math.pi * sw))); c_.keyframe_insert('location', frame=f)
                if swing: h = s.ctl['hand' + k]; h.location = keep[k] + V((0, .17 * math.sin(math.pi * (ph + (1 - j))) * min(1, 6 * u, 6 * (1 - u)), 0)); h.keyframe_insert('location', frame=f)
        s.state[(R.name, 'location')] = b; s.state[(R.name, 'rotation_euler')] = Euler((0, 0, rad(ye))); R.location = b; R.rotation_euler = (0, 0, rad(ye))
        for k in 'lr': s.state[(s.ctl['foot' + k].name, 'location')] = side0[k]; s.state[(s.ctl['hand' + k].name, 'location')] = keep[k]
        up(); return s
    def finish(s, end):
        """Blinks, breathing and small sway. Call once per actor, last."""
        for o in [s.r, *s.ctl.values(), *(e[0] for e in s.eye.values()), *s.keys]:   # one-frame jumps (cuts) must not blur
            for f in curves(o):
                for a, b in zip(f.keyframe_points, f.keyframe_points[1:]):
                    if b.co.x - a.co.x < 1.05: a.interpolation = 'CONSTANT'
        rnd = random.Random(s.n); t = rnd.uniform(.6, 1.6)
        while t < end:
            for sk in s.keys:
                for k in ('blink_l', 'blink_r'):
                    if k in sk.key_blocks:
                        for dt, v in ((0, 0), (.07, 1), (.17, 0)): kb = sk.key_blocks[k]; kb.value = v; kb.keyframe_insert('value', frame=(t + dt) * FPS + 1)
            t += rnd.uniform(1.6, 3.8)
        for f in curves(s.r):
            amp = next((v for k, v in (('"spine_02"', .010), ('"spine_03"', .010), ('"head"', .016), ('"neck_01"', .010)) if k in f.data_path), 0)
            if amp and 'rotation' in f.data_path: m = f.modifiers.new('NOISE'); m.scale = rnd.uniform(38, 60); m.strength = amp * 2 * s.idle; m.phase = rnd.uniform(0, 99)
        for k in 'lr':
            a = s.state['_' + k]
            for f in curves(s.ctl['hand' + k]):
                if f.data_path == 'location': m = f.modifiers.new('NOISE'); m.scale = rnd.uniform(30, 50); m.strength = .007 * s.idle; m.phase = rnd.uniform(0, 99)

def show(obj, t0, t1=None):
    """obj (and its children) is only there from t0 to t1: for props hidden in a box or pocket until the reveal."""
    obj['shown'] = True; obj.animation_data and [obj.animation_data.action and obj.keyframe_delete('hide_render', frame=k) for k in {round(q.co.x) for f in curves(obj) if f.data_path == 'hide_render' for q in f.keyframe_points}]
    own = {c for o in obj.children_recursive if o.get('shown') for c in (o, *o.children_recursive)}   # a child with its own show() keeps its own times
    for o in [obj, *(c for c in obj.children_recursive if c not in own)]:
        for t, h in ((0, True), (t0, False), (t1, True)):
            if t is not None: o.hide_render = h; o.keyframe_insert('hide_render', frame=round(t * FPS) + 1)
def attach(obj, actor, bone='head'):
    """Hat, glasses, badge: place obj where it belongs (actor.eyes() gives the eye point), then call this before the first timed pose. bone: head or spine_03."""
    up(); w = obj.matrix_world.copy(); obj.parent = actor.r; obj.parent_type = 'BONE'; obj.parent_bone = bone; up(); obj.matrix_world = w
def hold(obj, actor, hand, t0, t1=None, drop=None):
    """obj sticks to the hand from second t0 to t1, then stays where it was let go, or falls to drop=(x, y, z). Worked out in finish_acting(), when all poses are known."""
    if obj.parent: raise ValueError('hold() needs an object without a parent')
    HOLDS.append((t0, obj, actor, hand, t1, drop))
def grip(actor, prop, t0, t1, **hands):
    """The hands stay on a prop that has its own animation (a gun, a wheel, a rope). Call after finish_acting(). hands: r=dict(at=, fingers=, palm=) in the prop's own space, at = where the wrist is. Pose the arms close to it first: that sets elbows and curl."""
    for k in hands:
        e = actor.ctl['hand' + k]
        for c in curves(e):
            for m in list(c.modifiers): c.modifiers.remove(m)   # breathing would pull the hand off the prop
    worst = (0, 0, '')
    for f in range(round(t0 * FPS) + 1, round(t1 * FPS) + 1):
        sc.frame_set(f); M = prop.matrix_world.copy(); R = M.to_3x3()
        for k, h in hands.items():
            e = actor.ctl['hand' + k]; e.location = actor.w(M @ V(h['at'])); e.rotation_quaternion = actor._handq(k, R @ V(h['fingers']), R @ V(h['palm']))
            for path in ('location', 'rotation_quaternion'): e.keyframe_insert(path, frame=f)
        up()
        for k, h in hands.items(): worst = max(worst, ((actor.r.matrix_world @ actor.r.pose.bones['hand_' + k].head - M @ V(h['at'])).length, f / FPS, k))
    for k in hands:
        for c in curves(actor.ctl['hand' + k]):
            for q in c.keyframe_points:
                if t0 * FPS + 1 <= q.co.x < t1 * FPS + 1: q.interpolation = 'LINEAR'
    print(f"OUT {'WARN ' if worst[0] > .005 else ''}grip {actor.n}: hand {worst[2]} at most {worst[0] * 1000:.0f} mm off the prop, at {worst[1]:.2f}s")
def finish_acting(end):
    """Call once after the last pose() and hold(): blinks, breathing, then props into hands."""
    for a in CAST: a.finish(end)
    for t0, o, a, k, t1, dr in sorted(HOLDS, key=lambda h: h[0]): _hold(o, a, k, t0, t1, dr)
def _hold(obj, actor, hand, t0, t1, drop):
    h = actor.ctl['hand' + hand]; sc.frame_set(round(t0 * FPS) + 1); H0 = h.matrix_world.copy(); M0 = obj.matrix_world.copy(); obj.rotation_mode = 'QUATERNION'
    c = obj.constraints.new('CHILD_OF'); c.target = h; c.inverse_matrix = H0.inverted()
    def k(t, inf, M=None):
        f = round(t * FPS) + 1
        if M is not None: obj.location, obj.rotation_quaternion = M.to_translation(), M.to_quaternion(); obj.keyframe_insert('location', frame=f); obj.keyframe_insert('rotation_quaternion', frame=f)
        c.influence = inf; c.keyframe_insert('influence', frame=f)
    k(0, 0); k(t0, 1, M0)
    if t1 is not None: sc.frame_set(round(t1 * FPS) + 1); k(t1, 0, h.matrix_world @ H0.inverted() @ M0)
    if drop:
        z0 = obj.location.copy(); n = max(2, round(math.sqrt(max(.01, z0.z - drop[2]) * 2 / 9.8) * FPS))
        for i in range(1, n + 1): u = i / n; obj.location = (z0.x + (drop[0] - z0.x) * u, z0.y + (drop[1] - z0.y) * u, z0.z + (drop[2] - z0.z) * u * u); obj.keyframe_insert('location', frame=round(t1 * FPS) + 1 + i)
    for f in curves(obj):
        for q in f.keyframe_points: q.interpolation = 'CONSTANT' if q.co.x >= t0 * FPS + .5 or 'influence' in f.data_path else q.interpolation
    return obj
