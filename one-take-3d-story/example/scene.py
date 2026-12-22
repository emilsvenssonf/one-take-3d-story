import os; exec(open(os.environ['KIT'], encoding='utf8').read())
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
END = words(os.environ['PROJECT'])[-1]['e'] + .45

# ---------- set 1: the office ----------
room(7.6, 7.0, 3.1, openings={'S': [(-2.45, 1.7, .95, 2.4, 'window'), (0, 1.5, 0, 2.55, 'door'), (2.45, 1.7, .95, 2.4, 'window')], 'W': [(-1.9, 1.0, 0, 2.15, 'open')], 'E': [(-1.6, 1.7, .95, 2.4, 'window')]})
box('Hall_floor', (3, 3, .1), (-5.4, -1.9, -.05), mat('HallFloor', '#8c8f92', .4), 0); box('Hall_wall', (.1, 3, 3.1), (-5.6, -1.9, 1.55), mat('HallWall', '#d8dcdc', .6), 0); box('Hall_cab', (.5, 1.4, 1.1), (-5.2, -1.9, .55), mat('HallCab', '#b7bec2', .3, coat=.5))
box('Hall_s1', (3, .1, 3.1), (-5.4, -3.4, 1.55), mat('HallWall', '#d8dcdc', .6), 0); box('Hall_s2', (3, .1, 3.1), (-5.4, -.4, 1.55), mat('HallWall', '#d8dcdc', .6), 0); box('Hall_c', (3, 3, .1), (-5.4, -1.9, 3.1), mat('HallWall', '#d8dcdc', .6), 0)
text('Sign_break', 'BREAK ROOM', (-3.77, -1.9, 2.36), .10, mat('SignWarm', '#ffe6bd', emit=1.2), rot=(90, 0, 90))
for x, k in ((-2.2, 0), (-.75, 2), (.75, 3), (2.2, 1)): art((x, 3.5, 1.95), 0, .72, .92, k)
art((3.8, -.4, 1.9), -90, .7, .9, 2); art((3.8, 2.4, 1.9), -90, .7, .9, 0); art((-3.8, .9, 1.9), 90, .75, .95, 1); art((-3.8, 2.4, 1.9), 90, .6, .8, 3)
string_lights((-3.75, 3.42, 2.82), (3.75, 3.42, 2.82), 7); string_lights((3.72, 3.4, 2.82), (3.72, -3.4, 2.82), 6); string_lights((-3.72, 3.4, 2.82), (-3.72, -.4, 2.82), 4)
for x, y in ((-1.5, .4), (1.6, .3), (0, 2.5), (-1.6, -2.1), (1.7, -2.1)): pendant(x, y)
lib('potted_plant_01', (3.3, 3.05, 0), 20, 1.35); lib('potted_plant_02', (-3.3, 3.05, 0), 80, 1.2); lib('potted_plant_02', (-1.25, -3.1, 0), 10, 1.25); lib('potted_plant_01', (1.25, -3.1, 0), 140, 1.35)
desk(0, 0, 1.6, .75); office_chair(0, .60); laptop(.50, .10, .75, 14)
for x, y, r in ((-2.5, 1.9, 0), (2.5, 1.9, 0), (2.5, -1.4, 0)): desk(x, y, 1.4, .7, rot=r); office_chair(x, y + .6, r, col='#2f6f8f'); laptop(x + .1, y + .08, .75); mug(x - .4, y, .75, '#d9472b')
lib('potted_plant_04', (-.68, .16, .75), 0, .24)
box('Credenza', (2.6, .42, .78), (0, 3.22, 0), mat('CredenzaWhite', '#ece6da', .35, coat=.4), .01, origin='base'); lib('book_encyclopedia_set_01', (-.7, 3.2, .78), 0, .3); lib('potted_plant_04', (.8, 3.2, .78), 0, .35)

# ---------- set 2: her own office, for the last line ----------
OX = 16
room(6, 5.6, 3.0, (OX, 0), wall='#3f8f8b', low='#2f5f7a', trim='#d08a45', openings={'S': [(0, 1.4, 0, 2.5, 'door')], 'E': [(0, 2.4, .9, 2.4, 'window')], 'W': [(0, 2.0, .9, 2.4, 'window')]}, name='Own')
desk(OX, 0, 1.7, .8, body='#e0a63c'); office_chair(OX, .66, col='#b8452f'); laptop(OX + .48, .12, .75, 14); lib('sofa_02', (OX - 1.9, 2.2, 0), 0, .8); lib('wooden_display_shelves_01', (OX + 1.8, 2.5, 0), 0, 1.9); lib('decorative_book_set_01', (OX + 1.6, 2.5, .95), 0, .2)
for x, k in ((-1.5, 3), (-.6, 0), (.3, 2)): art((OX + x, 2.8, 1.95), 0, .62, .8, k)
lib('potted_plant_01', (OX - 2.5, -2.3, 0), 0, 1.5); lib('potted_plant_02', (OX + 2.5, -2.3, 0), 40, 1.3); pendant(OX - 1, .2, 3.0); pendant(OX + 1, .2, 3.0); string_lights((OX - 2.9, 2.72, 2.72), (OX + 2.9, 2.72, 2.72), 6)

# ---------- light ----------
world(rot=150, strength=1.6); sun((.35, .85, -.62), 4.2)
soft_ceiling(0, 0, 5.5, 5, 3.0, 95); soft_ceiling(OX, 0, 4.5, 4, 2.9, 75)
window_light((-2.4, -3.35, 1.8), (0, 0, 1.0), power=120); window_light((2.4, -3.35, 1.8), (0, 0, 1.0), power=120); window_light((OX + 2.9, 0, 1.7), (OX, 0, 1), power=90); window_light((OX - 2.9, 0, 1.7), (OX, 0, 1), power=90); window_light((-3.7, -1.9, 1.6), (0, 0, 1), (.9, 1.8), 40)
b = bpy.data.lights.new('Hall', 'POINT'); b.energy = 90; b.shadow_soft_size = .6; link(bpy.data.objects.new('Hall', b)).location = (-5, -1.9, 2.6)
look()

# ---------- cast ----------
mia = Actor(person('Mia', 'f', hair='bangs', hair_color='#1a1210', skin='young_caucasian_female', wear=[('shoes04', '#efece4'), ('toigo_wool_pants', '#23262e'), ('joepal_crude_t-shirt_female', '#b85a68')]), at=(0, .60), seat=.47)
boss = Actor(person('Boss', 'm', age=.68, hair='short1', hair_color='#1b1512', skin='jartur69_middleage_slavic_male_with_genitals_and_beard', wear=[('shoes01', '#15110f'), ('male_elegantsuit01', None)]), at=(-.28, -.70), face=180)
jo = Actor(person('Jo', 'm', hair='short2', hair_color='#5a2c14', skin='young_caucasian_male2', wear=[('shoes03', None), ('cortu_cargo_pants', '#2b2f38'), ('elvs_crude_t-shirt_male', '#cfcbc4')]), at=(1.25, .42), face=-75)
tom = Actor(person('Tom', 'm', age=.6, hair='afro', hair_color='#17110e', skin='young_african_male', race='african', wear=[('shoes03', None), ('cortu_cargo_pants', '#3a4256'), ('namuhekam_male_polo_shirt', '#d8a13a')]), at=(-2.5, 2.5), seat=.47)

# ---------- props ----------
BX, BY = -.28, -.17; crt = carton('Box', (.40, .30, .24), (BX, BY, 1.12)); cup = mug(.20, .235, .75)
sg = box('DoorSign', (.27, .012, .115), (BX, BY, .87), mat('SignWood', '#8a4a22', .3, coat=.6), .004)
for body, z, s_ in (('MIA', .018, .045), ('MANAGER', -.026, .036)): text('SignText', body, (0, .0075, z), s_, mat('SignGold', '#ffd27a', .25, metal=.6, emit=.25), rot=(90, 0, 180), depth=.0012, parent=sg)
sg2 = box('DoorSign2', (.27, .012, .115), (OX - .25, -.28, .81), mat('SignWood', '#8a4a22', .3, coat=.6), .004)
for body, z, s_ in (('MIA', .018, .045), ('MANAGER', -.026, .036)): text('SignText2', body, (0, -.0075, z), s_, mat('SignGold', '#ffd27a', .25, metal=.6, emit=.25), depth=.0012, parent=sg2)
crt2 = carton('Box2', (.40, .30, .26), (OX, -2.0 + .36, 1.0))

# ---------- acting ----------
t_drop = T('dropped') + .12; t_cry = T('trying'); t_sign = T('pulled') + .25; t_man = T('manager'); t_plan = T('planned'); t_now = round((T('now') - .10) * FPS) / FPS; t_panic = T('panic')
grab = lambda z: dict(l=dict(at=V((BX - .238, BY, z)), fingers=V((.12, 1, -.25)), palm=V((1, 0, 0)), hand='flat', elbow=(.7, -.2, -.6)), r=dict(at=V((BX + .238, BY, z)), fingers=V((-.12, 1, -.25)), palm=V((-1, 0, 0)), hand='flat', elbow=(.7, -.2, -.6)))
box_at = V((BX, BY, .92))
boss.pose(0, snap=True, face='stern', look=mia, lean=10, **grab(1.24)); mia.pose(0, snap=True, face='smile', arms='table', look=V((.4, 0, .95)), lean=6)
jo.pose(0, snap=True, face='neutral', look=mia, l='down', r='hips'); tom.pose(0, snap=True, arms='table', look=V((-2.3, 1.9, .95)), lean=8)
hold(crt, boss, 'r', 0, t_drop)
boss.pose(t_drop, .22, lean=36, **grab(.87)); boss.pose(T('told') - .05, .35, lean=8, l='hips', r=dict(like='point', at=V((-.02, -.12, 1.38)), fingers=V((.2, 1, -.35))), face='angry'); boss.pose(T('things') + .1, .4, r='crossed', l='crossed', lean=-3, face='stern')
mia.pose(t_drop + .28, .22, face='shock', look=boss, lean=-6, r=dict(like='stop', at=(-.24, .30, 1.10)), l='table')
mia.pose(T('pack') + .1, .4, face='worry', arms='table', lean=2); tom.pose(T('whole') + .15, .3, look=mia, face='shock', lean=-2, twist=-12); jo.pose(T('whole'), .4, look=boss, face='neutral')
t_mug = T('put'); mia.pose(t_mug - .05, .5, look=cup, lean=16, r=dict(at=V((.215, .30, .80)), fingers=V((-.35, -1, -.05)), palm=V((-1, .3, 0)), hand='grip'))
hold(cup, mia, 'r', t_mug, T('box', 2) + .2, drop=(BX + .08, BY + .04, .758))
mia.pose(t_mug + .45, .4, look=crt, lean=16, r=dict(at=V((-.10, .10, 1.16)), fingers=V((-.55, -1, -.05)), palm=V((-1, .5, 0)), hand='grip')); mia.pose(T('box', 2) + .15, .3, lean=22, r=dict(at=V((-.14, .06, 1.04)), fingers=V((-.55, -1, -.2)), palm=V((-1, .5, 0)), hand='grip'))
mia.pose(t_cry + .1, .4, face='cry', lean=6, look=V((.1, -.9, 1.0)), tilt=8, r='chest', l='table')
jo.pose(T('best'), .5, look=mia, face='grin', l='crossed', r='crossed', lean=-3); mia.pose(T('grinning') + .1, .35, look=jo, face='worry', tilt=0)
t_r = T('reached'); boss.pose(t_r + .15, .5, look=crt, face='smug', lean=26, l='down', r=dict(at=V((BX + .20, BY - .045, .90)), fingers=V((-1, 0, -.2)), palm=V((0, 1, 0)), hand='flat')); jo.pose(t_r, .4, look=boss)
hold(sg, boss, 'r', t_sign - .45); show(sg, t_sign - .45)
shw = dict(at=V((.08, -.30, 1.31)), fingers=V((-1, 0, -.2)), palm=V((0, 1, 0)), hand='flat'); mia.pose(t_r + .3, .4, look=crt, face='worry')
boss.pose(t_sign, .42, look=mia, face='grin', lean=10, r=shw, l=dict(at=V((-.198, -.198, 1.208)), fingers=V((1, 0, .04)), palm=V((0, -1, 0)), hand='flat'));   # his hand hides the word until it is said
boss.pose(t_man + .10, .22, l=dict(like='shrug'), face='grin'); mia.pose(t_sign + .15, .3, look=V((-.1, -.2, 1.3)), face='shock', lean=8, arms='table')
mia.pose(T('under'), .3, face='think', lean=14, look=V((-.1, -.25, 1.27))); mia.pose(t_man + .55, .3, face='shock', l='mouth', r='mouth', lean=-4, look=V((.25, -.9, 1.35))); mia.pose(t_man + 1.25, .35, face='grin', l='cheek', r='chest', look=boss)
jo.pose(t_man, .35, look=mia, arms='cheer', face='grin'); tom.pose(t_man + .1, .3, arms='cheer', face='grin'); jo.pose(t_plan + .4, .4, l='hips', r=dict(like='point', at=(-.18, .5, 1.25)))
mia.pose(t_plan + .3, .4, look=jo, face='grin', l='table', r='table', lean=4)
# last line: a hard cut to her own office
J = 1 / FPS
mia.pose(t_now, J, at=(OX, .66), face='smile', look=V((OX + .5, .1, .95)), lean=-5, l='table', r='chin'); jo.pose(t_now, J, at=(OX, -2.0), yaw=180, look=mia, face='smile', lean=0, **{k: dict(at=V((OX + sx * .238, -2.0 + .36, 1.10)), fingers=V((sx * -.1, 1, -.1)), palm=V((-sx, 0, 0)), hand='flat', elbow=(.7, -.2, -.6)) for k, sx in (('l', -1), ('r', 1))})
hold(crt2, jo, 'r', t_now); jo.walk(t_now + .5, t_panic + .15, (OX, -1.05), 180, swing=False)
mia.pose(T('office', 2), .4, look=V((OX + .5, -1.2, 1.35)), face='smug'); mia.pose(t_panic + .1, .22, look=jo, face='shock', lean=-12, arms='stop'); mia.pose(T('box', 4), .3, face='disgust', l='cheek', r='cheek', lean=-6)
finish_acting(END)

# ---------- one take ----------
cam = camera(); H = V((0, .52, 1.20)); B = V((-.28, -.62, 1.50)); Jh = V((1.2, .42, 1.55))
take(cam, [
 (0, (.62, -.62, 1.32), (-.06, .30, 1.10), dict(to=(.50, -.50, 1.26))),
 (T('cardboard') + .1, (.42, .42, 1.18), (-.22, -.50, 1.30), dict(to=(.30, .32, 1.22), focus=B)),
 (T('told') + .1, (.16, .20, 1.36), (-.18, -.60, 1.40), dict(to=(.10, .10, 1.40))),
 (T('whole'), (2.55, -2.35, 1.45), (-.1, .1, 1.0), dict(to=(2.25, -2.15, 1.35), roll=-3)),
 (T('put') - .1, (.52, -.62, 1.42), (-.06, .22, 1.02), dict(to=(.36, -.48, 1.42), focus=(0, .4, 1.1))),
 (T('trying'), (.30, -.12, 1.28), H, dict(to=(.24, -.02, 1.27), roll=4)),
 (T('best', 1) - .05, (.42, -.10, 1.38), Jh - V((0, 0, .15)), dict(to=(.60, .0, 1.42), roll=-3)),
 (T('grinning'), (-.62, .98, 1.38), (.75, .35, 1.22), dict(to=(-.50, .90, 1.36), focus=Jh)),
 (T('reached') - .05, (.55, .10, 1.30), (-.26, -.45, 1.15), dict(to=(.40, .05, 1.28))),
 (T('door') + .05, (.05, .36, 1.34), (-.12, -.40, 1.32), dict(to=(.0, .24, 1.34), focus=(-.1, -.2, 1.3))),
 (T('name') - .05, (-.10, .13, 1.33), (-.11, -.30, 1.29), dict(to=(-.10, .08, 1.32), focus=(-.1, -.2, 1.3))),
 (T('under') - .05, (.20, -.13, 1.29), H, dict(to=(.14, -.04, 1.28), roll=4)),
 (T('one') - .05, (-.11, .11, 1.32), (-.115, -.30, 1.275), dict(to=(-.11, .05, 1.31), focus=(-.1, -.24, 1.27))),
 (t_man + .68, (.22, -.12, 1.30), H, dict(to=(.16, .0, 1.29), roll=-4)),
 (t_plan, (-2.0, -.35, 1.45), (.2, .0, 1.12), dict(to=(-1.65, -.30, 1.38), roll=3)),
 (t_now, (OX + .55, -.55, 1.34), (OX - .04, .5, 1.08), dict(cut=True, to=(OX + .42, -.38, 1.30))),
 (T('office', 2) - .05, (OX - .16, -.74, 1.04), (OX - .22, -.20, .84), dict(to=(OX - .20, -.64, .99), focus=(OX - .25, -.28, .81))),
 (t_panic - .15, (OX + .55, .85, 1.45), (OX - .02, -1.0, 1.15), dict(to=(OX + .45, .75, 1.42))),
 (T('cardboard', 2) - .1, (OX + .10, -.20, 1.28), (OX, .55, 1.20), dict(to=(OX + .06, -.08, 1.27), roll=4)),
], END)
cues(END, tension=(0, T('reached')), joke=(T('reached'), t_man), warm=(t_man, END), hits=[(t_drop, 'thud'), (T('box', 2) + .35, 'pop'), (t_sign, 'riser'), (t_man, 'sparkle'), (t_panic + .1, 'boom')])
sc['END'] = END; print('OUT end', round(END, 2), 'frames', sc.frame_end)
gpu(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.environ['PROJECT'], 'scene.blend'))
