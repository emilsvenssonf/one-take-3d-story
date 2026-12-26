"""Run PROJECT/scene.py, which writes PROJECT/scene/, and look at it.
  python build.py PROJECT                      build only
  python build.py PROJECT --stills 0.5,2,4.2   build, then one still per second given -> stills.png
  python build.py PROJECT --strip              3 small frames a second of the whole film -> strip.png
  --no-build                                   use the scene that is there"""
import argparse, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import draw, env, length, style
def build(p):
    r = subprocess.run([sys.executable, str(p / 'scene.py')], env=env(p), capture_output=True, text=True, encoding='utf8', errors='replace', cwd=p)
    for l in r.stdout.splitlines():
        if 'OUT WARN' in l or 'OUT end' in l: print(l[:240])
    if r.returncode: sys.exit(r.stderr[-3000:] + '\nscene.py stopped: see the lines above.')
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--stills'); ap.add_argument('--strip', action='store_true'); ap.add_argument('--no-build', action='store_true'); a = ap.parse_args(); p = Path(a.project).resolve()
    if not a.no_build: build(p)
    if not (a.stills or a.strip): return
    fps, n = style(p)['fps'], length(p); fr = list(range(1, n + 1, fps // 3)) if a.strip else list(dict.fromkeys(min(n, round(float(x) * fps) + 1) for x in a.stills.split(',')))
    with tempfile.TemporaryDirectory() as d:
        draw(p, fr, *(([216, 384], 8) if a.strip else ([486, 864], 32)), d)
        c, w = (14, 140) if a.strip else (min(6, len(fr)), 330); h = w * 16 // 9; sh = Image.new('RGB', (c * w, -(-len(fr) // c) * h))
        for i, f in enumerate(fr): im = Image.open(f'{d}/{f:05d}.png').convert('RGB').resize((w, h)); ImageDraw.Draw(im).text((4, 4), f'{(f - 1) / fps:06.2f}', fill='yellow'); sh.paste(im, (i % c * w, i // c * h))
        q = p / ('strip.png' if a.strip else 'stills.png'); sh.save(q); print(q, len(fr), 'frames')
if __name__ == '__main__': main()
