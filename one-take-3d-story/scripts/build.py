"""Build PROJECT/scene.py into scene.blend and look at it.
  python build.py PROJECT                      build only (about 40 s)
  python build.py PROJECT --stills 0.5,2,4.2   build, then one still per second given -> stills.png
  python build.py PROJECT --strip              3 small frames a second of the whole film -> strip.png
  --no-build                                   use the scene.blend that is there"""
import argparse, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import blender, env
PY = '''
import os; exec(open(os.environ['KIT'], encoding='utf8').read())
a = sys.argv[sys.argv.index('--') + 1:]; gpu(int(a[2]), int(a[1])); ts = [float(x) for x in a[3].split(',')] if a[3] != 'all' else [f / FPS for f in range(0, sc.frame_end, FPS // 3)]
for t in ts: sc.frame_set(round(t * FPS) + 1); sc.render.filepath = f'{a[0]}/{t:06.2f}.png'; bpy.ops.render.render(write_still=True)
'''
def run(p, *args):
    r = subprocess.run([blender(), '-b', *args], env=env(p), capture_output=True, text=True, encoding='utf8', errors='replace', cwd=p)
    for l in (r.stdout + r.stderr).splitlines():
        if any(k in l for k in ('OUT WARN', 'Error', 'Traceback', 'File "', 'OUT end')): print(l[:240])
    if r.returncode: sys.exit('Blender stopped: see the lines above.')
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--stills'); ap.add_argument('--strip', action='store_true'); ap.add_argument('--no-build', action='store_true'); a = ap.parse_args(); p = Path(a.project).resolve()
    if not a.no_build: run(p, '--python-exit-code', '1', '-P', str(p / 'scene.py')); print('built scene.blend')
    if not (a.stills or a.strip): return
    with tempfile.TemporaryDirectory() as d:
        s = Path(d) / 's.py'; s.write_text(PY); o = Path(d) / 'o'; o.mkdir()
        run(p, str(p / 'scene.blend'), '--python-exit-code', '1', '-P', str(s), '--', o.as_posix(), *(('20', '8', 'all') if a.strip else ('45', '24', a.stills)))
        F = sorted(o.glob('*.png')); c, w = (14, 140) if a.strip else (min(6, len(F)), 330); h = w * 16 // 9; sh = Image.new('RGB', (c * w, -(-len(F) // c) * h))
        for i, f in enumerate(F): im = Image.open(f).convert('RGB').resize((w, h)); ImageDraw.Draw(im).text((4, 4), f.stem, fill='yellow'); sh.paste(im, (i % c * w, i // c * h))
        q = p / ('strip.png' if a.strip else 'stills.png'); sh.save(q); print(q, len(F), 'frames')
if __name__ == '__main__': main()
