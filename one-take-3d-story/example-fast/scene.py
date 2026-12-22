"""The rude waiter: every sentence is a new picture. Three sets: A restaurant (0, 0), B back room (16, 0), C home (32, 0)."""
import os; exec(open(os.environ['KIT'], encoding='utf8').read())
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
LAST = words(os.environ['PROJECT'])[-1]['e']; END = LAST + .75; J = 1 / FPS; Q_ = lambda t: round(t * FPS) / FPS
# ---------- the cuts: just before the first word of each sentence, or on a word inside it ----------
S1, S1b, S2, S2b, S3, S4, S5, S5b, S6, S6b, S7, S8, S9, S10, S11, S12, S12b, S13, S14, S14b = [Q_(max(0, x - .05)) for x in (
    0, T('my'), T('then'), T('back') - .22, T('everybody'), T('i'), T('he', 2), T('giant') + .02, T('and'), T('right') + .02, T('my', 3), T('then', 2), T('and', 2), T('he', 3),
    T('inside', 2), T('the', 3), T('staged'), T('i', 2), T('but'), T('like'))]

# ---------- set A: the restaurant ----------
room(7.6, 7.0, 3.1, openings={'S': [(-2.45, 1.7, .95, 2.4, 'window'), (0, 1.5, 0, 2.55, 'door'), (2.45, 1.7, .95, 2.4, 'window')], 'W': [(-1.9, 1.0, 0, 2.15, 'open')], 'E': [(-1.6, 1.7, .95, 2.4, 'window')]})
for n, s, p in (('fl', (3, 3, .1), (-5.4, -1.9, -.05)), ('w', (.1, 3, 3.1), (-5.9, -1.9, 1.55)), ('s1', (3, .1, 3.1), (-5.4, -3.4, 1.55)), ('s2', (3, .1, 3.1), (-5.4, -.4, 1.55)), ('c', (3, 3, .1), (-5.4, -1.9, 3.1))): box('Hall_' + n, s, p, mat('HallDark', '#5d6a6a', .6), 0)
SG = mat('SignWarm', '#ffe6bd', emit=1.6)
text('SignStaff', 'STAFF ONLY', (-3.76, -1.9, 2.36), .13, SG, rot=(90, 0, 90))
for x, k in ((-2.4, 0), (-.8, 2), (.8, 1), (2.4, 3)): art((x, 3.5, 1.95), 0, .72, .92, k)
art((3.8, .6, 1.9), -90, .7, .9, 2); art((3.8, 2.4, 1.9), -90, .7, .9, 0); art((-3.8, .9, 1.9), 90, .75, .95, 1); art((-3.8, 2.4, 1.9), 90, .6, .8, 3)
string_lights((-3.75, 3.42, 2.82), (3.75, 3.42, 2.82), 7); string_lights((3.72, 3.4, 2.82), (3.72, -3.4, 2.82), 6); string_lights((-3.72, 3.4, 2.82), (-3.72, -.4, 2.82), 4)
for x, y in ((-1.3, .5), (1.5, .3), (.1, 2.5), (-1.6, -2.1), (1.7, -2.1)): pendant(x, y)
lib('potted_plant_01', (3.3, 3.05, 0), 20, 1.35); lib('potted_plant_02', (-3.3, 3.05, 0), 80, 1.2); lib('potted_plant_02', (-1.25, -3.1, 0), 10, 1.25); lib('potted_plant_01', (1.25, -3.1, 0), 140, 1.35)
WHT = mat('China', '#eef0f0', .12, coat=1); SIL = mat('Cutlery', '#c9ced2', .2, 1); RED = mat('Velvet', '#8c0f1c', .6, coat=.2); GOLD = mat('Gold', '#ffc24a', .18, 1); CUSH = mat('Cushion', '#f3ead9', .8); GLASS = mat('Glass2', '#ffffff', .02, trans=1)
def candle(x, y, z=.75): lathe('Jar', [(.0, 0), (.034, 0), (.036, .004), (.036, .08), (.034, .08), (.033, .006), (0, .006)], (x, y, z), GLASS); lathe('Wax', [(0, .008), (.031, .008), (.031, .04), (0, .04)], (x, y, z), mat('Wax', '#ffcf8a', .5, emit=1.2)); lathe('Flame', [(0, .042), (.007, .052), (.004, .068), (0, .078)], (x, y, z), mat('Flame', '#ffb84a', emit=14), 16)
def glass_of(x, y, z=.75, col='#5a0a16'): lathe('WineGlass', [(0, 0), (.034, 0), (.034, .003), (.005, .006), (.004, .075), (.03, .1), (.038, .135), (.033, .18), (.032, .18), (.036, .135), (.028, .102), (0, .09)], (x, y, z), GLASS); lathe('Wine', [(0, .092), (.027, .104), (.034, .128), (0, .128)], (x, y, z), mat('Wine', col, .1, coat=1))
table_round(0, 0); chair_wood(0, .82, 0); chair_wood(0, -.82, 180); candle(-.02, -.05); glass_of(-.24, .16); glass_of(.22, -.2); plate(0, -.36, .75)
for x, y in ((2.25, 1.75), (-2.4, 1.7), (2.3, -1.7)): table_round(x, y); candle(x + .1, y); plate(x - .2, y + .25, .75); glass_of(x + .28, y + .12)
for x, y, r in ((1.72, 2.45, -8), (2.78, 2.45, 8), (-2.4, 2.5, 0), (-2.4, .9, 180), (2.3, -.9, 0), (2.3, -2.5, 180)): chair_wood(x, y, r)
fk = [box('Fork', (.006, .16, .003), (.17, .36, .85), SIL, .001)]

# ---------- set B: the back room ----------
B = 16
room(5.4, 5.0, 2.9, (B, 0), wall='#8fa88f', low='#33463f', trim='#c98a4a', ceiling='#cfc6b8', openings={'E': [(.2, 1.15, 0, 2.2, 'open')], 'W': [(1.2, 1.1, 1.1, 2.1, 'window')]}, name='Back')
for n, s, p in (('fl', (3, 3, .1), (B + 4.2, -.2, -.05)), ('w', (.1, 3, 3.1), (B + 5.2, -.2, 1.55)), ('s1', (2.6, .1, 3.1), (B + 4.05, -1.6, 1.55)), ('s2', (2.6, .1, 3.1), (B + 4.05, 1.2, 1.55)), ('c', (3, 3, .1), (B + 4.2, -.2, 3.0))): box('Kit_' + n, s, p, mat('KitchenWall', '#dfe6e4', .4), 0)
table_round(B, 0, .45); chair_wood(B, .76, 0); chair_wood(B - .80, 0, 90)
lib('wooden_display_shelves_01', (B - 1.2, 2.2, 0), 0, 1.9); lib('wooden_display_shelves_01', (B + 1.1, 2.2, 0), 0, 1.9)
for x, y, z, r in ((-2.1, 1.9, 0, 12), (-2.1, 1.9, .34, -9), (-2.25, 1.2, 0, 30), (2.1, 2.0, 0, -14), (2.1, 2.0, .34, 10), (-1.9, -2.0, 0, 20), (2.0, -2.0, 0, 8), (2.0, -2.0, .34, -12)): carton('Crate', (.46, .36, .30), (B + x, y, z), r, flaps=z > 0 or x == -2.25)
lib('potted_plant_02', (B - 2.2, -1.1, 0), 40, 1.1); art((B, 2.5, 1.9), 0, .7, .8, 1); pendant(B - .15, .1, 2.9, .7, 26); plate(B - .02, .30, .75, .11)
SL = [string_lights((B - 2.6, 2.42, 2.55), (B + 2.6, 2.42, 2.55), 5), string_lights((B - 2.62, 2.4, 2.55), (B - 2.62, -2.4, 2.55), 5), string_lights((B + 2.62, 2.4, 2.55), (B + 2.62, -2.4, 2.55), 5), string_lights((B - 2.6, 1.2, 2.72), (B + 2.6, 1.2, 2.72), 6)]
for o in SL: show(o, S12b, S14)
JR = [mat('Jar' + c, c, .3, coat=.6) for c in ('#b5432e', '#d9a441', '#3f6f5a', '#e9e2d0')]
for sx in (-1.2, 1.1):
    for i in range(6): lathe('ShelfJar', [(0, 0), (.045, 0), (.05, .01), (.05, .11), (.035, .13), (.038, .15), (0, .15)], (B + sx - .34 + .135 * i, 2.16, .95), JR[(i * 3 + int(sx)) % 4], 20)
# the bin: hollow, on wheels, its front looks to -X, the lid hangs on the waiter's side
def sq(z, a, b, r=.06, n=8):
    p = []
    for cx, cy, a0 in ((a - r, b - r, 0), (-a + r, b - r, 90), (-a + r, -b + r, 180), (a - r, -b + r, 270)):
        for i in range(n + 1): w = rad(a0 + 90 * i / n); p.append((cx + r * math.cos(w), cy + r * math.sin(w), z))
    return p
BM_, BI, BK = mat('BinBlue', '#1d57b5', .38, coat=.25), mat('BinInside', '#133a78', .6), mat('BinBlack', '#14161a', .5)
can = [loft('BinOut', [sq(.07, .19, .20), sq(.10, .205, .215), sq(.86, .265, .275), sq(.87, .29, .30), sq(.93, .295, .305)], BM_, caps=False), loft('BinRim', [sq(.93, .295, .305), sq(.935, .285, .295), sq(.93, .262, .272)], BM_, caps=False), loft('BinIn', [sq(.93, .262, .272), sq(.86, .25, .26), sq(.12, .19, .20)], BI, caps=False), box('BinFloor', (.38, .40, .03), (0, 0, .11), BI, 0), tube('BinAxle', [(.2, -.25, .1), (.2, .25, .1)], .012, BK), tube('BinHandle', [(.30, -.2, .90), (.37, -.2, .93), (.37, .2, .93), (.30, .2, .90)], .014, BM_)]
for s in (-1, 1): w = lathe('BinWheel', [(0, -.025), (.09, -.025), (.1, -.018), (.1, .018), (.09, .025), (0, .025)], (.2, s * .26, .1), BK, 32); w.rotation_euler.x = rad(90); can.append(w)
for y in (-.12, 0, .12): can.append(box('BinRibs', (.02, .03, .55), (-.245, y, .5), BM_, .008)); can[-1].rotation_euler.y = rad(-4.5)
binn = group('Bin', can); lid = link(bpy.data.objects.new('BinLid', None)); lid.parent = binn; lid.location = (.30, 0, .945)
for q in (box('LidTop', (.62, .64, .03), (-.30, 0, .02), BM_, .012), box('LidLip', (.05, .3, .03), (-.62, 0, .012), BM_, .01)): q.parent = lid
BINX = B + .86; BINY = -.12

# ---------- set C: home ----------
C = 32
room(6, 5.6, 3.0, (C, 0), wall='#3f8f8b', low='#2f5f7a', trim='#d08a45', openings={'S': [(0, 1.8, .9, 2.4, 'window')], 'E': [(0, 2.4, .9, 2.4, 'window')]}, name='Own')
sofa = lib('sofa_02', (C, 1.25, 0), 0, .82); lib('wooden_display_shelves_01', (C + 1.9, 2.5, 0), 0, 1.9); lib('decorative_book_set_01', (C + 1.7, 2.5, .95), 0, .2); lib('potted_plant_01', (C - 2.4, 2.2, 0), 0, 1.5); lib('potted_plant_02', (C + 2.4, -2.2, 0), 40, 1.3); lib('potted_plant_01', (C - 2.4, -2.2, 0), 70, 1.4)
for x, k in ((-1.3, 3), (-.45, 0), (.4, 2)): art((C + x, 2.8, 1.95), 0, .62, .8, k)
box('Rug', (2.6, 2.0, .015), (C, -.2, .008), mat('Rug', '#b8452f', .95, bump=.6, scale=200), .004); pendant(C - 1, .2, 3.0); pendant(C + 1, -.6, 3.0); string_lights((C - 2.9, 2.72, 2.72), (C + 2.9, 2.72, 2.72), 6)

# ---------- light ----------
world(rot=150, strength=1.6); sun((.35, .85, -.62), 4.2); soft_ceiling(0, 0, 5.5, 5, 3.0, 95); back = soft_ceiling(B, 0, 3.6, 3.4, 2.8, 85, '#fff0d8'); soft_ceiling(C, 0, 4.5, 4, 2.9, 80)
window_light((-2.4, -3.35, 1.8), (0, 0, 1.0), power=120); window_light((2.4, -3.35, 1.8), (0, 0, 1.0), power=120); window_light((B + 3.4, -.2, 1.7), (B, 0, 1.0), (1.0, 1.9), 70, '#e8f4ff'); window_light((B - 1.6, -2.3, 2.0), (B, .3, 1.1), (1.4, 1.2), 55, '#ffe9cf'); window_light((C + 2.9, 0, 1.7), (C, 0, 1), power=90); window_light((C - 2.2, -2.2, 1.9), (C, .6, 1), power=80)
step(back.data, 'energy', [(0, 85), (S12b, 150)])
bl = bpy.data.lights.new('BinGlow', 'POINT'); bl.energy = 14; bl.shadow_soft_size = .1; bl.color = (.8, .9, 1); blo = link(bpy.data.objects.new('BinGlow', bl)); blo.location = (BINX - .12, BINY + .1, .35); show(blo, S6, S6b)
look()

# ---------- cast ----------
SHOES, PANTS = ('shoes03', None), 'cortu_cargo_pants'
ella = Actor(person('Ella', 'f', hair='long', hair_color='#4a2818', skin='young_caucasian_female2', wear=[('shoes04', '#efece4'), ('toigo_wool_pants', '#2c3550'), ('joepal_crude_t-shirt_female', '#c78a12')]), at=(0, .80), seat=.47)
ben = Actor(person('Ben', 'm', hair='messy', hair_color='#20140e', skin='young_caucasian_male', wear=[SHOES, (PANTS, '#2b2f38'), ('namuhekam_male_polo_shirt', '#a8322c')]), at=(0, -.80), face=180, seat=.47)
wai = Actor(person('Waiter', 'm', age=.66, hair='short1', hair_color='#120d0b', skin='middleage_caucasian_male', wear=[('shoes01', '#15110f'), ('male_elegantsuit01', None)]), at=(.80, .28), face=-90)
g1 = Actor(person('Gwen', 'f', hair='bangsbob', hair_color='#b5742e', skin='young_asian_female', race='asian', wear=[('shoes04', '#efece4'), ('toigo_wool_pants', '#3a3a44'), ('joepal_crude_t-shirt_female', '#3b7a4a')]), at=(1.72, 2.43), face=-6, seat=.47)
g2 = Actor(person('Omar', 'm', age=.55, hair='afro', hair_color='#17110e', skin='young_african_male', race='african', wear=[SHOES, (PANTS, '#3a4256'), ('elvs_crude_t-shirt_male', '#7a4ea3')]), at=(2.78, 2.43), face=6, seat=.47)
g3 = Actor(person('Olaf', 'm', age=.78, hair='short3', hair_color='#a5a29c', weight=.6, wear=[SHOES, (PANTS, '#4a4038'), ('namuhekam_male_polo_shirt', '#d9d2c2')]), at=(2.22, 3.02), face=0)
def stache(name):   # origin in the middle, looks to -Y
    e = link(bpy.data.objects.new(name, None)); m = mat('Stache', '#120d0b', .8, bump=.6, scale=300)
    for s in (-1, 1): q = loft('StacheHalf', [oval((s * .032 * u, -.004 - .004 * math.sin(math.pi * u) + .010 * u * u, .007 * math.sin(2.6 * u) - .012 * u * u + .004 * max(0, u - .7) * 8), .0055 * (1 - u) ** .5 + .0005, .0085 * (1 - u) ** .55 + .0008, 16) for u in [i / 12 for i in range(13)]], m, split=0); q.parent = e
    return e
MOU = V((0, -.041, -.063))   # moustache place seen from between the eyes, in his own space (forward = -Y)
m1 = stache('Stache1'); e0 = wai.eyes(); m1.rotation_euler = (0, 0, rad(-90)); m1.location = e0 + Matrix.Rotation(rad(-90), 3, 'Z') @ MOU; attach(m1, wai, 'head'); show(m1, 0, T('whole') + .14); m2 = stache('Stache2')

# ---------- props that move ----------
CK, CR, FR, ST = mat('Sponge', '#5a2c17', .8, bump=.6, scale=90), mat('Cream', '#f6e7d2', .5, coat=.3), mat('Frosting', '#e0597f', .22, coat=1), mat('Strawberry', '#c4121d', .25, coat=.8)
def cake(name):
    """Small round cake on a plate. Origin = middle of the plate's underside."""
    P = [lathe(name + 'P', [(0, .003), (.075, .003), (.12, .014), (.12, .018), (.075, .008), (0, .008)], (0, 0, 0), WHT)]
    for z, m, r in ((.008, CK, .058), (.026, CR, .0585), (.032, CK, .058), (.050, CR, .0585), (.056, CK, .058)): h = .018 if m is CK else .006; P.append(lathe(name + 'L', [(0, 0), (r - .002, 0), (r, .002), (r, h - .002), (r - .002, h), (0, h)], (0, 0, z), m))
    P.append(lathe(name + 'F', [(.058, .068), (.0605, .066), (.0625, .072), (.060, .081), (.050, .084), (0, .085)], (0, 0, 0), FR))
    for i in range(11): a = i * math.tau / 11; d = .012 + .016 * ((i * 7) % 5) / 4; P.append(lathe(name + 'D', [(0, -d), (.006, -d + .003), (.0075, -d + .01), (.006, 0), (0, .004)], (.0605 * math.cos(a), .0605 * math.sin(a), .071), FR, 14))
    for i in range(6): a = i * math.tau / 6; P.append(lathe(name + 'R', [(0, 0), (.011, 0), (.012, .005), (.007, .012), (0, .018)], (.043 * math.cos(a), .043 * math.sin(a), .083), CR, 16))
    P.append(lathe(name + 'S', [(0, 0), (.010, .003), (.017, .014), (.017, .022), (.010, .030), (0, .032)], (0, 0, .083), ST, 24)); P.append(lathe(name + 'G', [(0, .030), (.012, .029), (.003, .034), (.002, .042), (0, .042)], (0, 0, .083), mat('Leaf', '#3c7a2a', .5), 10))
    return group(name, P)
def ringbox(name, ring=True):
    """Red box, origin at the bottom middle, opens to -Y. Returns (box, lid): lid.rotation_euler.x = 0 shut, -1.75 open."""
    s = .064; P = [box(name + 'B', (s, s, .030), (0, 0, .015), RED, .005), box(name + 'C', (s - .010, s - .010, .006), (0, 0, .0295), CUSH, .002)]; e = group(name, P); l = link(bpy.data.objects.new(name + 'Lid', None)); l.parent = e; l.location = (0, s / 2, .031)
    for q in (box(name + 'T', (s, s, .024), (0, -s / 2, .013), RED, .005), box(name + 'U', (s - .012, s - .012, .002), (0, -s / 2, .0006), CUSH, .001), box(name + 'V', (.008, .003, .008), (0, -s - .001, .003), GOLD, .001)): q.parent = l
    if ring:
        bm = bmesh.new(); n, k = 40, 10; R = [[bm.verts.new(((.0125 + .0016 * math.cos(b)) * math.cos(a), .0016 * math.sin(b), (.0125 + .0016 * math.cos(b)) * math.sin(a))) for b in [math.tau * j / k for j in range(k)]] for a in [math.tau * i / n for i in range(n)]]
        for i in range(n):
            for j in range(k): bm.faces.new((R[i][j], R[(i + 1) % n][j], R[(i + 1) % n][(j + 1) % k], R[i][(j + 1) % k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); r = mesh(name + 'Ring', bm, GOLD, True); r.location = (0, -.004, .040); r.parent = e
        d = lathe(name + 'Gem', [(0, -.006), (.0065, .001), (.0045, .0035), (0, .0035)], (0, -.004, .0575), mat('Diamond', '#f4fbff', .0, trans=1, emit=.35), 8); d.parent = e
    return e, l
def soda(x, y, z):
    P = [lathe('SodaGlass', [(0, 0), (.030, 0), (.036, .13), (.034, .13), (.0285, .006), (0, .006)], (0, 0, 0), GLASS), lathe('Soda', [(0, .007), (.0282, .007), (.0325, .10), (0, .10)], (0, 0, 0), mat('Soda', '#e2551c', .1, coat=1)), tube('Straw', [(.008, 0, .012), (-.012, 0, .15), (-.018, 0, .19)], .0035, mat('Straw', '#f4f1ea', .4))]
    e = group('SodaCup', P); e.location = (x, y, z); return e
wr = lambda a, p: a.r.matrix_world @ V((p[0], -p[1], p[2]))   # his own (left, forward, up) -> world
PL = dict(fingers=(0, 1, -.05), palm=(0, 0, -1), hand='pinch'); plate_from = lambda p: (p[0], p[1] + .245, p[2] - .040)   # a plate pinched at its edge: wrist -> middle of the plate

# ---------- 1: the snatch ----------
CP = V((.08, .36, .75)); c1 = cake('CakeA'); c1.location = CP; tg = T('snatched') + .10; g = lambda p: dict(PL, at=p)
gp = (-(CP.y - .28), .80 - CP.x - .245, CP.z + .040)
ella.pose(0, snap=True, face='smile', look=CP + V((0, 0, .08)), lean=10, l='lap', r=dict(at=V((-.12, .44, .97)), fingers=V((.5, -.6, -.6)), palm=V((.3, 0, -1)), hand='pinch')); ben.pose(0, snap=True, face='neutral', look=ella, arms='table')
hold(fk[0], ella, 'r', 0, None); show(fk[0], 0, S1b); up(); fk[0].location = ella.palm('r', out=.02, along=.15); fk[0].rotation_euler = (rad(-35), 0, rad(-38))
wai.pose(0, snap=True, face='stern', look=CP, lean=16, l='down', r=g((gp[0] - .1, gp[1] - .42, gp[2] + .30))); wai.pose(tg, .26, lean=38, r=g(gp)); hold(c1, wai, 'r', tg)
up_p = (-.30, .13, 1.20); wai.pose(tg + .34, .30, lean=2, look=ella, r=g(up_p)); ella.pose(tg + .12, .2, face='shock', look=wai, lean=2); ella.pose(S1b + .25, .3, r=dict(at=V((.12, .50, 1.05)), fingers=V((1, -.3, .3)), palm=V((0, 0, -1)), hand='open'), l='table')
wai.pose(S1b + .5, .4, r=g((-.30, .14, 1.23)), lean=-3)
# ---------- 2: to the back ----------
wai.pose(S2 + .30, .26, look=V((-.6, .4, 1.3)), lean=8, twist=8, face='angry', l=dict(at=(.12, .50, 1.36), fingers=(.25, 1, -.02), palm=(-.5, 0, -1), hand='point')); ben.pose(S2 + .2, .3, look=wai)
for a, x, y in ((ella, -1.55, -1.72), (ben, -1.10, -2.20)): a.pose(S2b, J, at=(x, y), yaw=-90, seat=None, lean=3, look=V((-3.8, -1.9, 1.4)), arms='down', face='worry')
wai.pose(S2b, J, at=(-3.05, -2.80), yaw=140, look=ella, lean=2, twist=0, l=dict(at=(.48, .28, 1.36), fingers=(1, .3, 0), palm=(0, .2, -1), hand='point'), r=g((-.30, .28, 1.30)))
ella.walk(S2b, S3, (-2.75, -1.80), -90); ben.walk(S2b, S3, (-2.30, -2.12), -90)
# ---------- 3: everybody stares ----------
eye3 = V((2.2, -.2, 1.3))
g1.pose(0, snap=True, face='shock', look=eye3, lean=4, l='table', r=dict(like='mouth', hand='flat')); g2.pose(0, snap=True, face='disgust', look=eye3, lean=6, l='table', r=dict(at=(-.10, .30, 1.10), fingers=(.5, .5, .5), palm=(0, 0, -1), hand='pinch')); g3.pose(0, snap=True, face='stern', look=eye3, lean=14, l='hips', r='hips')
g1.pose(S3 + .45, .3, look=V((1.2, -.2, 1.3)), lean=9); g2.pose(S3 + .5, .3, look=V((1.3, -.2, 1.3)), twist=8); g3.pose(S3 + .5, .35, lean=20)
# ---------- 4: she wants to disappear ----------
ella.pose(S4, J, at=(B, .76), yaw=0, seat=.47, face='cry', look=V((B + .1, -1, .9)), lean=8, l='cheek', r='cheek'); ben.pose(S4, J, at=(B - .80, 0), yaw=90, seat=.47, look=V((B + 1, 0, 1.2)), face='neutral', arms='table', lean=2)
ella.pose(S5 - .1, .75, lean=17, seat=.36, tilt=6, l='mouth', r='mouth')
# ---------- 5: the bin ----------
WX = BINX + .54; HB = lambda s: dict(at=(s * .16, .16, 1.0), fingers=(s * -.2, 1, -.35), palm=(0, 0, -1), hand='grip'); W5 = B + 3.1
c2 = cake('CakeB'); show(c2, S5b, S14)
wai.pose(S5, J, at=(W5, BINY), yaw=-90, look=V((B, .3, .9)), lean=14, twist=0, face='smug', l=HB(1), r=HB(-1)); show(c1, 0, S3)
w0, w1, wx1 = S5, S5b - J, WX + .40   # the walk must end before the cut, or its last keys drag him back
wai.walk(w0, w1, (wx1, BINY), -90, swing=False)
ez = lambda u: u * u * (3 - 2 * u) * .35 + u * .65
bx = lambda t: W5 + (wx1 - W5) * ez(max(0, min(1, (t - w0) / (w1 - w0)))) - .54
bake(binn, lambda t: dict(location=(BINX if t > S5b else bx(t), BINY, .004 * abs(math.sin(t * 46)) if t < S5b else 0), rotation_euler=(rad(1.4 * math.sin(t * 31)) if t < S5b else 0, rad(7 * max(0, 1 - (t - S5) * 4)) if t < S5b else 0, 0)), S5, S6)
ella.pose(S5, J, seat=.47, face='worry', look=V((BINX, BINY, .9)), lean=2, tilt=0, l='table', r='chest'); ella.pose(S5b + .15, .25, face='shock', lean=-8, look=wai)
up5 = (-.10, .02, 1.46)
wai.pose(S5b, J, at=(WX, BINY), yaw=-90, lean=4, l=HB(1), r=g((-.50, .08, 1.30)), look=ella); up(); c2.rotation_euler = (0, 0, 0); c2.location = wr(wai, plate_from((-.50, .08, 1.30))); hold(c2, wai, 'r', S5b)
bake(lid, lambda t: dict(rotation_euler=(0, rad(smooth([S5b, S5b + .18, S5b + .46, S5b + .6], [0, 0, 262, 250], t)), 0)), S5b, S5b + .7); step(lid, 'rotation_euler', [(0, (0, 0, 0))])
# ---------- 6: cake over the bin ----------
over = (-.13, .195, 1.24); wai.pose(S6, J, r=g((-.18, .06, 1.38)), look=V((BINX - .2, BINY, .9)), face='angry', lean=10); wai.pose(S6 + .30, .28, lean=24, r=dict(PL, at=over, fingers=(0, 1, -.42), palm=(0, -.42, -1)))
wai.pose(S6b, .3, r=dict(PL, at=over, fingers=(.12, 1, -.36), palm=(.2, -.36, -1))); wai.pose(S7 - .05, .4, look=ella, face='smug', r=dict(PL, at=over, fingers=(-.05, 1, -.25), palm=(-.1, -.25, -1)))
ella.pose(S6b, J, face='shock', look=V((BINX, BINY, 1.25)), lean=6, l='table', r='table'); ella.pose(S6b + .28, .26, lean=22, l=dict(at=V((B + .42, .30, 1.10)), fingers=V((.8, -.6, .5)), palm=V((.5, -.6, -.4)), hand='open'), r=dict(at=V((B + .02, .28, 1.14)), fingers=V((.7, -.7, .5)), palm=V((.5, -.6, -.4)), hand='open'))
# ---------- 7: calm Ben ----------
SO = (-.02, .30, .98); so = dict(at=(-.115, .235, 1.02), fingers=(.75, .75, 0), palm=(.75, -.75, 0), hand='grip'); ben.pose(S7, J, face='smug', look=V((B + .9, -.5, 1.15)), lean=3, l='table', r=so); cup = soda(*wr(ben, SO)); cup.rotation_euler.z = rad(0); hold(cup, ben, 'r', S7); show(cup, S7, S10)
FACES['sip'] = {'mouth-pursing': 1.2, 'eyebrows-up': .9, 'eye-slit': .3}; S7b = Q_(T('sipped') - .06); ben.pose(S7b - .06, .3, face='sip', lean=9, look=V((B + .9, .1, 1.15)), tilt=0); up()
Mo = ben.r.matrix_world.inverted() @ (ben.eyes() + V((.046, 0, -.076)) + V((.018, 0, -.19))); so2 = dict(so, at=(Mo.x - .095, -Mo.y - .065, Mo.z + .04)); ben.pose(S7b - .06, .3, r=so2); ben.pose(S8 - .05, .4, look=V((B + .3, .7, 1.2)), tilt=-3)
# ---------- 8, 9: into the bin ----------
dn = lambda z, x=.44, y=.02: dict(at=(y, x, z), fingers=(0, .25, -1), palm=(-1, 0, 0), hand='rest'); side_c = (-.50, .02, 1.12)
wai.pose(S8, J, r=g(side_c), lean=16, face='stern', look=V((BINX, BINY, .6)), l=dn(1.12)); wai.pose(S8 + .42, .34, lean=44, l=dn(.76, .50), face='disgust'); wai.pose(S8 + .75, .28, l=dn(.72, .46, .08), tilt=8); wai.pose(S9 - .08, .3, l=dn(.76, .50, -.04), tilt=-6)
ella.pose(S8, J, face='disgust', lean=-6, l='chest', r='table', look=V((BINX, BINY, .9)))
b1, _ = ringbox('BoxA', False); upb = dict(at=(.17, .36, 1.12), fingers=(-.15, .8, .75), palm=(-.85, .3, 0), hand='pinch')
wai.pose(S9, J, l=dict(upb, at=(.08, .42, .86)), lean=36, tilt=0, face='smug', look=V((BINX, BINY, 1.0))); wai.pose(T('tiny') + .02, .55, l=upb, lean=8, look=ella); up(); b1.location = wai.palm('l', out=.045, along=.135) - V((0, 0, .025)); b1.rotation_euler.z = rad(-90); hold(b1, wai, 'l', T('tiny') + .02, S10 + .30)
# (the box is glued from the moment it is up; before that it follows the same hand backwards, see below)
# ---------- 10: the toss ----------
rel = S10 + .30; cat = T('boyfriend', 2) + .16
wai.pose(S10, J, l=dict(upb, at=(.10, .30, 1.06)), look=ben, face='smug', lean=4); wai.pose(rel, .22, l=dict(upb, at=(.04, .62, 1.30)), lean=12); P0 = wai.palm('l', out=.045, along=.135) - V((0, 0, .025)); wai.pose(rel + .25, .22, l=dict(at=(.04, .62, 1.38), fingers=(0, 1, .4), palm=(0, 0, 1), hand='open'))
ben.pose(S10, J, face='neutral', look=wai, lean=0, tilt=0, l='table', r='table'); CA = dict(at=(.02, .34, 1.13), fingers=(-.3, .8, .55), palm=(0, -.45, 1), hand='cup'); ben.pose(cat, .28, l=dict(CA, at=(.09, .33, 1.13), fingers=(-.45, .8, .4)), r=dict(CA, at=(-.09, .33, 1.13), fingers=(.45, .8, .4)), face='smile'); up(); P1 = ben.palm('r', out=.05, along=.10).lerp(ben.palm('l', out=.05, along=.10), .5)
arc = lambda t: (lambda u: P0.lerp(P1, u) + V((0, 0, .95 * u * (1 - u))))(max(0, min(1, (t - rel) / (cat - rel))))
# ---------- 11: the ring ----------
BP = V((B - .20, .25, 1.02)); byaw = 150; b2, l2 = ringbox('BoxB'); b2.location = BP; b2.rotation_euler.z = rad(byaw); show(b2, S11, S14); opn = T('ring') - .12
ben.pose(S11, J, face='smile', look=ella, lean=12, twist=20, l=dict(at=BP + V((-.10, -.05, -.045)), fingers=V((1, .35, 0)), palm=V((0, 0, 1)), hand='cup'), r=dict(at=BP + V((-.03, -.17, .05)), fingers=V((.25, 1, .1)), palm=V((-.3, .1, -1)), hand='pinch')); ben.pose(opn + .15, .3, r=dict(at=BP + V((-.09, -.20, .06)), fingers=V((.1, .9, .5)), palm=V((.6, 0, -.6)), hand='rest'), face='grin')
bake(l2, lambda t: dict(rotation_euler=(rad(smooth([S11, S11 + .15, opn + .12, opn + .3], [-4, -12, -108, -102], t)), 0, 0)), S11, opn + .4)
# ---------- 12: the moustache comes off ----------
tm = T('whole') + .14; lip = wai.r.matrix_world
wai.pose(S12, J, look=V((B + .3, .2, 1.45)), face='smug', lean=2, tilt=0, l='chest'); ey = wai.eyes(); mo = ey + Matrix.Rotation(rad(-90), 3, 'Z') @ MOU
pin = lambda p: dict(at=p + V((.02, -.135, -.075)), fingers=V((-.25, .8, .55)), palm=V((.9, .3, .1)), hand='pinch', elbow=(.7, .1, -.6))
wai.pose(tm, .17, l=pin(mo)); m2.rotation_euler.z = rad(-90); m2.location = mo; hold(m2, wai, 'l', tm); show(m2, tm, S13); wai.pose(tm + .24, .20, l=pin(mo + V((-.10, -.16, .02))), face='grin', tilt=6)
A12 = dict(arms='cheer', face='grin')
wai.pose(S12b, J, l='cheer', lean=0, look=V((B, -1.2, 1.4)), face='grin', tilt=0)
for a, x, y, w in ((g1, B - .62, 1.55, 8), (g2, B + .55, 1.62, -10), (g3, B - .02, 1.95, 0)): a.pose(S12b, J, at=(x, y), yaw=w, seat=None, lean=0, twist=0, look=V((B, -1.5, 1.45)), l='down', r='down', face='grin'); a.pose(S12b + .22, .2, l='cheer', r='cheer')
ben.pose(S12b, J, twist=0, lean=2, look=ella, face='grin', l=dict(at=(.10, .42, 1.02), fingers=(-.6, 1, 0), palm=(0, 0, 1), hand='cup'), r='cheer'); ella.pose(S12b, J, face='shock', look=wai, lean=0, l='cheek', r='cheek')
step(b2, 'location', [(0, BP), (S12b, V((B - .42, .02, 1.045)))]); step(b2, 'rotation_euler', [(0, (0, 0, rad(byaw))), (S12b, (0, 0, rad(60)))])
random.seed(5); CC = ['#ffcf3a', '#e0597f', '#3fb6c9', '#6fce5a', '#ffffff', '#e8553a']
for i in range(150):
    q = box(f'Conf{i}', (.022, .014, .001), (0, 0, 0), mat('Conf' + CC[i % 6], CC[i % 6], .4, emit=.25), 0); q.modifiers.clear(); a = V((B + random.uniform(-1.3, 1.3), random.uniform(-1.0, 1.7), random.uniform(1.7, 2.7))); ph, w = random.uniform(0, 6), V((random.uniform(-9, 9), random.uniform(-9, 9), random.uniform(-5, 5))); v = random.uniform(.35, .75); show(q, S12b, S14)
    bake(q, lambda t, a=a, ph=ph, w=w, v=v: dict(location=a + V((.07 * math.sin(3 * t + ph), .07 * math.cos(2.6 * t + ph), .35 * (1 - math.exp(-6 * (t - S12b))) - v * (t - S12b))), rotation_euler=w * t), S12b, S14)
# ---------- 13: yes ----------
ella.pose(S13, J, face='cry', look=V((B - .30, -.1, 1.20)), lean=2, l='chest', r='chest'); ella.pose(T('yes') + .10, .22, face='relief', lean=14, tilt=6); ella.face(T('yes') + .2, {'mouth-corner-puller': 1.1, 'mouth-part-later': .6, 'eyebrows-inner-up': .9, 'eye-slit': .2}, .2)
# ---------- 14: again, at home ----------
HE = V((C - .05, .98, 0)); b3, l3 = ringbox('BoxC'); B3 = V((C - .10, .26, .90)); b3.location = B3; b3.rotation_euler.z = rad(180); l3.rotation_euler.x = rad(-102); show(b3, S14, S14b)
ella.pose(S14, J, at=HE[:2], yaw=0, seat=.43, face='smug', lean=-4, tilt=0, look=V((C, .1, 1.1)), arms='crossed'); ben.pose(S14, J, at=(C, -.22), yaw=180, seat=.22, face='worry', lean=6, look=ella, l=dict(at=B3 + V((-.07, -.13, -.05)), fingers=V((.4, 1, 0)), palm=V((0, 0, 1)), hand='cup'), r='chest')
ben.pose(T('ask') + .15, .3, face='smile', lean=14, tilt=6); c3 = cake('CakeC'); show(c3, S14b); CC3 = V((C + .06, .62, .98))
ben.pose(S14b, J, l='down', r='down'); fk2 = box('Fork2', (.006, .16, .003), CC3 + V((-.12, .06, .06)), SIL, .001); fk2.rotation_euler = (rad(20), 0, rad(-70)); show(fk2, S14b); ella.pose(S14b, J, lean=2, face='smug', look=V((C + .1, -.6, 1.15)), l=dict(at=CC3 + V((.14, .12, -.05)), fingers=V((-.8, -.6, 0)), palm=V((0, 0, 1)), hand='cup'), r=dict(at=CC3 + V((-.24, .12, .10)), fingers=V((.8, -.5, -.3)), palm=V((.3, 0, -1)), hand='pinch')); c3.location = CC3
ella.pose(T('normal') + .1, .3, face='smile', tilt=6); ts = LAST + .16
wai.pose(S14b, J, at=(C + .84, .60), yaw=-90, face='stern', look=CC3, lean=12, l='down', r=g((-.02, .15, 1.30))); wai.pose(ts, .2, lean=20, r=g((-(CC3.y - .60), C + .84 - CC3.x - .245, CC3.z + .040))); hold(c3, wai, 'r', ts); wai.pose(ts + .34, .28, lean=0, r=g((-.10, .06, 1.42))); ella.pose(ts + .2, .16, face='shock', look=V((C + .30, -.2, 1.32)), lean=8, tilt=0)
finish_acting(END)
bake(b1, lambda t: dict(location=arc(t), rotation_quaternion=Euler((9 * (t - rel), 4 * (t - rel), rad(-90))).to_quaternion()), rel, cat); show(b1, S9, S11)
# the box rides up with the hand before its hold begins
h1 = wai.ctl['handl']; tt = T('tiny') + .02; sc.frame_set(round(tt * FPS) + 1); rel_m = h1.matrix_world.inverted() @ b1.matrix_world
R = []
for f in range(round(S9 * FPS), round(tt * FPS)): sc.frame_set(f + 1); R.append((f, h1.matrix_world @ rel_m))
for f, M in R: b1.location, b1.rotation_quaternion = M.to_translation(), M.to_quaternion(); b1.keyframe_insert('location', frame=f + 1); b1.keyframe_insert('rotation_quaternion', frame=f + 1)

# ---------- camera: a hard cut on every sentence ----------
cam = camera(); cut = lambda **k: dict(k, cut=True); bc = V((BINX, BINY, 0)); fl = lambda t: P0 + V((-.03, 0, .0)) if t < rel else arc(t)
take(cam, [
 (S1, (.16, -.10, 1.00), (.0, .52, .92), dict(to=(.09, .02, .94), look2=(.02, .56, .95), roll=-3, focus=CP + V((0, 0, .05)))),
 (S1b, (-.16, .26, 1.18), (.80, .50, 1.43), cut(to=(.06, .30, 1.27), look2=(.80, .54, 1.44), roll=5, focus=(.62, .35, 1.5))),
 (S2, (-.26, .62, 1.24), (.95, .18, 1.46), cut(to=(.02, .48, 1.32), roll=-5, focus=(1.0, .28, 1.55))),
 (S2b, (.10, -1.55, 1.50), (-3.0, -1.80, 1.20), cut(to=(-.62, -1.66, 1.42), roll=2)),
 (S3, (2.48, .95, 1.34), (2.22, 2.5, 1.20), cut(to=(1.98, 1.36, 1.30), look2=(2.30, 2.5, 1.18), roll=-3)),
 (S4, (B + .28, .10, 1.32), (B, .72, 1.12), cut(to=(B + .11, .26, 1.12), look2=(B, .72, 1.0), roll=6)),
 (S5, (B + .34, -.70, .60), (B + 2.2, -.12, .92), cut(to=(B + .26, -.62, .74), look2=(B + 1.3, -.12, 1.06), roll=-3)),
 (S5b, (B + .22, .56, .98), (BINX + .24, BINY, 1.20), cut(to=(B + .44, .46, .98), look2=(BINX + .25, BINY + .14, 1.30), roll=5)),
 (S6, (BINX - .16, BINY + .02, .52), (BINX + .24, BINY + .02, 1.34), cut(to=(BINX - .20, BINY + .03, .78), roll=-8, focus=(BINX + .1, BINY + .1, 1.25))),
 (S6b, (BINX - .26, -.20, 1.28), (B + .04, .62, 1.16), cut(to=(BINX - .50, .06, 1.28), roll=-4, focus=(B, .6, 1.2))),
 (S7, (B - .08, -.46, 1.22), (B - .74, .02, 1.14), cut(to=(B - .20, -.24, 1.19), look2=(B - .74, .02, 1.14), roll=2)),
 (S7b, (B - .16, .17, 1.20), (B - .62, .0, 1.24), cut(to=(B - .27, .12, 1.21), look2=(B - .62, .0, 1.25), roll=-6, focus=(B - .58, 0, 1.24))),
 (S8, (B + .34, -1.06, 1.50), (BINX + .16, BINY, .98), cut(to=(B + .66, -.62, 1.62), roll=-5)),
 (S9, (B + .32, -.34, 1.02), (BINX + .02, BINY, .98), cut(to=(B + .42, -.30, 1.16), look2=(BINX + .06, BINY + .0, 1.24), roll=3, focus=(BINX + .05, BINY, 1.15))),
 (S10, lambda t: fl(t) + V((-.12, -.62, .04)), lambda t: fl(t) + V((.02, 0, .02)), cut(to=lambda t: fl(t) + V((.22, -.50, .06)), look2=lambda t: fl(t) + V((-.03, 0, .0)), roll=-4)),
 (S11, BP + V((.20, .34, .21)), BP + V((-.03, -.05, .06)), cut(to=BP + V((.09, .17, .105)), look2=BP + V((-.02, -.02, .045)), focus=BP + V((0, 0, .04)), roll=3)),
 (S12, (B + .72, -.02, 1.52), (BINX + .60, BINY, 1.52), cut(to=(B + .84, -.04, 1.54), roll=-5)),
 (S12b, (B + .06, -2.05, 1.50), (B + .38, .6, 1.14), cut(to=(B + .16, -1.55, 1.42), roll=3)),
 (S13, (B - .20, .06, 1.24), (B, .72, 1.15), cut(to=(B - .10, .22, 1.24), look2=(B, .70, 1.14), roll=-4)),
 (S14, (C + .24, .78, 1.30), (C - .05, -.20, 1.0), cut(to=(C + .04, .40, 1.20), roll=3)),
 (S14b, (C - .20, .0, 1.24), (C + .05, .95, 1.10), cut(to=(C - .02, .32, 1.20), roll=-3)),
], END)
cuts = [S1b, S2, S2b, S3, S4, S5, S5b, S6, S6b, S7, S7b, S8, S9, S10, S11, S12, S12b, S13, S14, S14b]; Ls = [b - a for a, b in zip([0] + cuts, cuts + [END])]
print('OUT end shots', len(Ls), 'longest', round(max(Ls), 2), 'at', round(([0] + cuts)[Ls.index(max(Ls))], 2), 'shortest', round(min(Ls), 2))
sc['whoosh'] = []   # hard cuts need no whoosh each: only what really flies through the picture gets one
cues(END, tension=(0, S7), joke=(S7, S8), warm=(opn, END), hits=[(tg, 'swish', .6), (tg + .04, 'plate', .5), (S1b, 'thud', .5), (S2b + .02, 'steps', .55), (S3, 'gasp', .4), (S5, 'wheels', .55, S5b - S5 + .1), (S5b + .18, 'lid', .7), (S6 + .3, 'swish', .35),
    (S7b + .12, 'slurp', .6, S8 - S7b), (S8 + .15, 'rummage', .6, S9 - S8), (rel, 'swish', .6), (cat, 'catch', .7), (opn, 'sparkle', .45), (tm + .17, 'rip', .55), (S12b, 'popper', .65), (S12b + .05, 'cheer', .4, S14 - S12b), (ts, 'swish', .6), (ts + .04, 'plate', .5)])
import json; json.dump(dict(shots=[0] + cuts, grab=tg, point=S2 + .3, lid=S5b + .46, over=S6 + .45, sip=T('sipped'), dive=S8 + .42, boxup=S9, toss=rel, catch=cat, open=opn, peel=tm, party=S12b, yes=T('yes'), regrab=ts, end=END), open(os.environ['PROJECT'] + '/events.json', 'w'), indent=1)
gpu(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.environ['PROJECT'], 'scene.blend')); print('OUT end', round(END, 2))
