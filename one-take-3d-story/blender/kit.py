"""One-take 3D story kit. In scene.py: exec(open(KIT).read()).  API: references/KIT.md"""
import bpy, bmesh, glob, math, os, random, sys
import numpy as np
from mathutils import Vector as V, Matrix, Quaternion, Euler, kdtree, noise
from bl_ext.user_default.mpfb.services import HumanService, LocationService, TargetService
sc = bpy.context.scene
FPS = int(os.environ.get('ONETAKE_FPS') or 30)   # from PROJECT/style.json
UD = LocationService.get_user_data()
TG = LocationService.get_mpfb_data('targets')
up = lambda: bpy.context.view_layer.update()
rad = math.radians

# ---------- materials ----------
def pb(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def hexc(c):
    if not isinstance(c, str): return tuple(c)
    c = c.lstrip('#'); f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return tuple(f(int(c[i:i + 2], 16) / 255) for i in (0, 2, 4))
def mat(name, col, rough=.5, metal=0, coat=0, emit=0, trans=0, bump=0, scale=60):
    """Plain glossy material. col = '#hex' or linear rgb. emit = glow strength. trans = glass."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_fake_user = True; m.use_nodes = True; p = pb(m).inputs; c = (*hexc(col), 1)   # fake user: person() throws unused materials away
    p['Base Color'].default_value = c; p['Roughness'].default_value = rough; p['Metallic'].default_value = metal
    p['Coat Weight'].default_value = coat; p['Coat Roughness'].default_value = .08; p['Transmission Weight'].default_value = trans
    if emit: p['Emission Color'].default_value = c; p['Emission Strength'].default_value = emit
    if bump:
        t = m.node_tree; n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 4
        b = t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .004
        tc = t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'], n.inputs['Vector'])
        t.links.new(n.outputs[0], b.inputs['Height']); t.links.new(b.outputs[0], p['Normal'])
    return m

# ---------- people ----------
HAIR = {k: f'hair/{v}/*.mhclo' for k, v in dict(short1='short01', short2='short02', short3='short03', short4='short04', messy='cortu_short_messy_hair',
    afro='afro01', bob='bob01', bob2='bob02', bluntbob='toigo_blunt_bob', bangsbob='toigo_blunt_bob_with_bangs', curlbob='toigo_curled_under_bob', long='long01', long2='o4saken_long01',
    ponytail='ponytail01', braid='braid01', bun='rehmanpolanski_hair_bun_brown', bangs='cortu_straight_bangs', frenchbraid='elvs_french_braid_variation').items()}
def _asset(p):
    g = glob.glob(UD + '/' + p)
    if not g: raise FileNotFoundError(f'No character asset {p} - run scripts/setup.py')
    return g[0]
UNITS = ['eye-left-closure', 'eye-right-closure', 'eye-left-opened-up', 'eye-right-opened-up', 'eye-left-slit', 'eye-right-slit',
    'eyebrows-left-down', 'eyebrows-right-down', 'eyebrows-left-extern-up', 'eyebrows-right-extern-up', 'eyebrows-left-inner-up', 'eyebrows-right-inner-up',
    'eyebrows-left-up', 'eyebrows-right-up', 'mouth-corner-puller', 'mouth-upward-retraction', 'mouth-depression', 'mouth-depression-retraction',
    'mouth-open', 'mouth-parling', 'mouth-part-later', 'mouth-pursing', 'mouth-compression', 'mouth-retraction', 'mouth-elevation', 'mouth-protusion', 'mouth-eversion']

def person(name, sex='f', age=.5, race='caucasian', muscle=.5, weight=.36, height=.5, skin=None, hair='long', hair_color='#3a2216',
           wear=(), brow=None, big_eyes=1.5, warm=(1.0, .97, .94), targets=None):
    """wear = [(asset glob or folder name, '#colour' or None), ...]. Returns the body object."""
    m = dict(gender=1.0 if sex == 'm' else 0.0, age=age, muscle=muscle, weight=weight, proportions=.75, height=height, cupsize=.42, firmness=.6,
             race={r: float(r == race) for r in ('asian', 'caucasian', 'african')})
    b = HumanService.create_human(macro_detail_dict=m); b.name = name
    t = {f'eyes/{s}-eye-scale-incr': big_eyes for s in 'lr'}; t.update(targets or {})
    for k, w in t.items(): TargetService.load_target(b, f'{TG}/{k}.target.gz', weight=w, name=k.split('/')[-1])
    rig = HumanService.add_builtin_rig(b, 'game_engine'); rig.name = name + '_Rig'
    parts = {}
    def add(p, kind, key):
        o = HumanService.add_mhclo_asset(_asset(p), b, asset_type=kind, subdiv_levels=1); o.name = f'{name}_{key}'; parts[key] = o; return o
    add('eyes/high-poly/*.mhclo', 'Eyes', 'eyes'); add('eyelashes/eyelashes02/*.mhclo', 'Eyelashes', 'lashes')
    add('teeth/teeth_base/*.mhclo', 'Teeth', 'teeth'); add(f"eyebrows/{brow or ('eyebrow009' if sex == 'm' else 'eyebrow001')}/*.mhclo", 'Eyebrows', 'brows')
    if hair: tint(add(HAIR.get(hair, hair), 'Hair', 'hair'), hair_color, 1, .6)
    paint(parts['brows'], hair_color, .8)
    paint(parts['teeth'], '#e6d6bd', .3, keep=.2)
    for i, (w, col) in enumerate(wear):
        o = add(w if '/' in w else f'clothes/{w}/*.mhclo', 'Clothes', f'wear{i}')
        if col: tint(o, col, 1)
        o['soft'] = 'shirt' in w.lower()   # jersey: ironed flat in Actor, tailored clothes keep their detail
    skin = skin or f"{'young' if age < .62 else 'middleage' if age < .8 else 'old'}_{race}_{'male' if sex == 'm' else 'female'}"
    HumanService.set_character_skin(_asset(f'skins/{skin}/*.mhmat'), b, skin_type='ENHANCED_SSS')
    for m in {x.material for x in b.material_slots if x.material}:   # library skins are studio-pale: warm them
      for t in [m.node_tree] + [g.node_tree for g in m.node_tree.nodes if g.type == 'GROUP']:   # MPFB keeps the texture inside a group
        for n in [n for n in t.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB']:
            to = [l.to_socket for l in n.outputs[0].links]
            if not to: continue
            x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*warm, 1); t.links.new(n.outputs[0], x.inputs[6])
            for q in to: t.links.new(x.outputs[2], q)
    return b

def paint(o, col, rough=.5, keep=0):
    """Flat colour that keeps the asset's transparency. keep = how much of the texture stays."""
    for m in {s.material for s in o.material_slots if s.material}:
        t = m.node_tree; p = pb(m).inputs; p['Roughness'].default_value = rough; b = p['Base Color']; c = (*hexc(col), 1)
        if keep and b.links: x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[0].default_value = 1 - keep; t.links.new(b.links[0].from_socket, x.inputs[6]); x.inputs[7].default_value = c; t.links.new(x.outputs[2], b); continue
        for l in list(b.links): t.links.remove(l)
        b.default_value = c
def tint(o, col, fac=1, val=1):
    """Recolour a textured asset but keep the texture's light and dark detail."""
    c = hexc(col)
    for m in {s.material for s in o.material_slots if s.material}:
        t = m.node_tree; p = pb(m).inputs['Base Color']
        if not p.links: p.default_value = (*[x * val for x in c], 1); continue
        src = p.links[0].from_socket
        bw = t.nodes.new('ShaderNodeRGBToBW'); mr = t.nodes.new('ShaderNodeMapRange'); mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        lum = _mean_lum(src.node) or .3
        mr.inputs['From Max'].default_value = lum * 2; mr.inputs['To Max'].default_value = 2 * val; mr.clamp = False
        t.links.new(src, bw.inputs[0]); t.links.new(bw.outputs[0], mr.inputs[0]); t.links.new(mr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*c, 1)
        t.links.new(mx.outputs[2], p)
def _mean_lum(node):
    im = getattr(node, 'image', None)
    if im is None:
        for i in node.inputs:
            for l in i.links:
                r = _mean_lum(l.from_node)
                if r: return r
        return None
    a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, im.channels)
    if im.channels == 4: a = a[a[:, 3] > .3]
    s = a[:, :3] @ (.2126, .7152, .0722); return float((s ** 2.2).mean()) if len(s) else None

# ---------- render ----------
def gpu(samples=64, percent=100):
    p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try: p.compute_device_type = kind
        except TypeError: continue
        p.get_devices(); on = [d for d in p.devices if d.type == kind]
        if on:
            for d in p.devices: d.use = d.type == kind
            sc.cycles.device = 'GPU'; break
    r = sc.render; c = sc.cycles; r.engine = 'CYCLES'; c.samples = samples; c.use_adaptive_sampling = True; c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.max_bounces = 7; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 5; c.sample_clamp_direct = 20
    r.use_persistent_data = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, percent; r.fps = FPS
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 15

for _f in ('actor.py', 'stage.py', 'world.py'):
    _p = os.path.join(os.path.dirname(os.environ['KIT']), _f)
    if os.path.exists(_p): exec(compile(open(_p, encoding='utf8').read(), _p, 'exec'))
