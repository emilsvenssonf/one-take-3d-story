"""One-time setup: free characters (MakeHuman CC0 files), props, textures and skies (Poly Haven CC0) and the drawing library three.js (MIT) into ~/.cache/one-take-3d-story.
  python setup.py             download what is missing (about 1.2 GB) and test it
  python setup.py --check     only say what is missing
  --from DIR                  use files already on disk from DIR.   ONETAKE_CACHE=<dir> puts the cache somewhere else.
Chrome or Edge, ffmpeg and Python with pillow, numpy, scipy, faster-whisper are needed. Nothing is installed into them."""
import argparse, hashlib, importlib.util, os, shutil, subprocess, sys, tarfile, tempfile, urllib.request, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import build
from render import CACHE, SKILL, browser, draw, sheet
BODY = ('https://extensions.blender.org/download/sha256:c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad/add-on-mpfb-v2.0.18.zip', 'c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad')   # MPFB: only its MakeHuman data files are taken out, nothing in it is run
BODY_FILES = ('data/targets/', 'data/3dobjs/base.obj', 'data/mesh_metadata/basemesh_vertex_groups.json', 'data/rigs/standard/rig.game_engine.json', 'data/rigs/standard/weights.game_engine.json')
THREE = ('https://registry.npmjs.org/three/-/three-0.188.0.tgz', '6a831e501974e52888e996ef7f02dd6e4d964e469717f3171249a14049d8b8d9')
PACKS = dict(bodyparts01='518efd209dbd7a4c9722cf00f7fd47fd077cf1bbd7ddc37cb83741e0041d25be', bodyparts04='60ae7536f143d087a7e3ae9b05ef86b628ccfbc63f0e3cd10694defb3974b025', equipment01='d8afa9d98c52f0a5e92a0d3e9f691f5699dd878499d9f6681740d38ca2640236',
    hair01='49445d69848a313ec41a9970f6a0fe4bcf925c9f1c6ef40a76f119c2e07940c9', makehuman_system_assets='b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107', pants01='e4e0ec60db34f279be291a83cfd7b342a7c5cf09bb7676682a5f39f4f6ac4ad9',
    shirts01='a5a723b0e84a109bb190fcfeac7f1de4138d875da3e30fe5b3340eac9f38bcd3', shoes01='ded3f70428505eabbf1f6d7b5f61196a7366ef20757103d276ad0ed336c35ada', skins01='7495ab99287053bd19ff1636114e64b608994d9f7437fea6cc75ea387f96dba9',
    skins02='1613f1ef3afca53094511d26620ed7cf1d2dedc29ed3d384d60bdebe250698ae', skins03='be159362000e008d996366e3dd5977a40854e20ac6da98be267560c31f7e3fc5', suits01='2b1d8676f3863b188e9eea98c1d8f234543d54c440e791d92b819f8ee1861f19')
PROPS = 'potted_plant_01 potted_plant_02 potted_plant_04 book_encyclopedia_set_01 sofa_02 modern_arm_chair_01 wooden_display_shelves_01 wall_clock stationery_supplies'.split()
LIBRARY = [(x, '1k') for x in PROPS] + [('wood_floor', '2k'), ('wide_street_02', '4k'), ('kloofendal_48d_partly_cloudy_puresky', '4k'), ('mud_cracked_dry_riverbed_002', '2k')]
PEOPLE = CACHE / 'people'; OLD = CACHE / 'blender' / 'extensions'   # version 1 kept the same character files there: used if they are there
DATA = next((d for d in (PEOPLE, OLD / '.user' / 'user_default' / 'mpfb' / 'data') if (d / 'packs' / 'one_take_done.txt').exists()), PEOPLE); DONE = DATA / 'packs' / 'one_take_done.txt'

def fetch(url, sha, dst, src):
    have = src / dst.name if src else None
    if have and have.exists(): shutil.copy(have, dst)
    else:
        print('  downloading', url.rsplit('/', 1)[1], flush=True)
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'one-take-3d-story/1.0'}), timeout=120) as r, open(dst, 'wb') as f: shutil.copyfileobj(r, f, 1 << 20)
    h = hashlib.sha256()
    with open(dst, 'rb') as f:
        while b := f.read(1 << 20): h.update(b)
    if h.hexdigest() != sha: sys.exit(f'{dst.name}: checksum is wrong, so it was not installed. The file changed at the source or the download broke; run setup again.')

def missing():
    m = [f'{x} (program)' for x in ('ffmpeg', 'ffprobe') if not shutil.which(x)] + [f'{p} (pip install {q})' for p, q in (('PIL', 'pillow'), ('numpy', 'numpy'), ('scipy', 'scipy'), ('faster_whisper', 'faster-whisper')) if not importlib.util.find_spec(p)]
    try: browser()
    except SystemExit as e: m.append(str(e))
    done = DONE.read_text().split() if DONE.exists() else []; have = lambda d: (d / 'polyhaven_log.json').exists() and (not (d / 'models').exists() or any(d.glob('models/*/*.gltf')))
    return m, not any((d / 'targets').exists() for d in (PEOPLE / 'core', OLD / 'user_default' / 'mpfb' / 'data')), not (CACHE / 'three' / 'build' / 'three.module.js').exists(), [p for p in PACKS if p not in done], [(a, r) for a, r in LIBRARY if not have(CACHE / 'lib' / a)]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--check', action='store_true'); ap.add_argument('--from', dest='src', type=Path); a = ap.parse_args(); m, body, three, packs, lib = missing()
    for x in m: print('MISSING', x)
    if a.check: print('body:', 'missing' if body else 'ok', '| three.js:', 'missing' if three else 'ok', '| packs missing:', packs or 'none', '| props missing:', [x for x, _ in lib] or 'none'); return bool(m or body or three or packs or lib)
    if m: return 1
    DONE.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE) as t:   # in the cache, so a finished folder can be moved into place in one go
        t = Path(t)
        if body:
            z = t / 'mpfb.zip'; fetch(*BODY, z, a.src)
            with zipfile.ZipFile(z) as f: f.extractall(t, [n for n in f.namelist() if n.startswith(BODY_FILES)])
            PEOPLE.mkdir(exist_ok=True); os.replace(t / 'data', PEOPLE / 'core'); print('  installed the body', flush=True)
        if three:
            z = t / 'three.tgz'; fetch(*THREE, z, a.src)
            with tarfile.open(z) as f: f.extractall(t, filter='data')
            os.replace(t / 'package', CACHE / 'three'); print('  installed three.js', flush=True)
        for p in packs:
            z = t / f'{p}_cc0.zip'; fetch(f'https://files.makehumancommunity.org/asset_packs/{p}/{p}_cc0.zip', PACKS[p], z, a.src)
            with zipfile.ZipFile(z) as f: f.extractall(DATA)
            with open(DONE, 'a') as f: f.write(p + '\n')
            z.unlink(); print('  installed', p, flush=True)
    for x, r in lib: subprocess.run([sys.executable, '-I', str(SKILL / 'scripts' / 'polyhaven.py'), 'get', x, '--to', str(CACHE / 'lib' / x), '--res', r], check=True, stdout=subprocess.DEVNULL); print('  installed', x, flush=True)
    with tempfile.TemporaryDirectory() as t:   # one person in one room, all the way to a picture
        t = Path(t); (t / 'scene.py').write_text("import os; exec(open(os.environ['KIT'], encoding='utf8').read())\nroom(); soft_ceiling(0, 0, 4, 4); look()\nActor(person('Test', 'f', wear=[('shoes04', '#ffffff'), ('toigo_wool_pants', '#222222'), ('joepal_crude_t-shirt_female', '#cc3355')])).pose(0, snap=True, face='shock')\nfinish_acting(1); take(camera(), [(0, (0, -1.6, 1.4), (0, 0, 1.3), {})], 1); save()\n", encoding='utf8')
        build(t); gpu = draw(t, [1], (270, 480), 8, t)
        if sheet([t / '00001.png'], t / 'test.png'): sys.exit('The test picture came out empty.')
    print('ready:', CACHE, '| drawn by', gpu)
if __name__ == '__main__': sys.exit(main())
