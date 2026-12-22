"""Render PROJECT/scene.blend to PROJECT/frames and encode out/clean.mp4. Safe to stop and run again: finished frames are kept.
  python render.py PROJECT [--percent 75] [--samples 24] [--workers 2] [--range 1,300] [--redo 2.8,8.0] [--draft]
Workers: 2 when the graphics card is free (they take turns: one prepares characters on the processor while the other draws), 1 when a game or
editor is using it. Every 8th frame comes first; when those are done, out/preview.png shows the whole film: look at it and stop the render if something is wrong."""
import json, argparse, glob, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get('ONETAKE_CACHE') or Path.home() / '.cache' / 'one-take-3d-story')
PY = '''
import os; exec(open(os.environ['KIT'], encoding='utf8').read())
a = sys.argv[sys.argv.index('--') + 1:]; pc, sp, w, n, f0, f1, out = int(a[0]), int(a[1]), int(a[2]), int(a[3]), int(a[4]), int(a[5]), a[6]
gpu(sp, pc); sc.cycles.adaptive_threshold = .03; f1 = min(f1, sc.frame_end)
order = []   # every 8th frame first, then the gaps: the whole film can be judged after an eighth of the time
for st in (8, 4, 2, 1): order += [f for f in range(f0, f1 + 1, st) if f not in order]
for f in order[w::n]:
    p = f'{out}/{f:05d}.png'
    if os.path.exists(p): continue
    sc.frame_set(f); sc.render.filepath = p + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(p + '.part.png', p)
'''
def blender():
    c = [os.environ.get('BLENDER'), shutil.which('blender'), *sorted(glob.glob('C:/Program Files/Blender Foundation/Blender */blender.exe'), reverse=True), '/Applications/Blender.app/Contents/MacOS/Blender']
    return next((x for x in c if x and os.path.exists(x)), None) or sys.exit('Blender not found: set BLENDER to its path')
def busy():
    """Percent of the graphics card other programs use now, 0 when it cannot be read."""
    try: return max(int(subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu', '--format=csv,noheader,nounits'], capture_output=True, text=True, check=True).stdout.split()[0]) for _ in range(6) if not time.sleep(.4))
    except (OSError, subprocess.CalledProcessError, ValueError, IndexError): return 0
def sheet(files, dst, cols=12, w=160):
    from PIL import Image, ImageDraw
    h = w * 16 // 9; sh = Image.new('RGB', (cols * w, -(-len(files) // cols) * h)); bad = []
    for i, f in enumerate(files):
        im = Image.open(f).convert('RGB').resize((w, h)); lo, hi = im.convert('L').getextrema(); ImageDraw.Draw(im).text((4, 4), f.stem, fill='yellow'); sh.paste(im, (i % cols * w, i // cols * h))
        if hi - lo < 60: bad.append(f.stem)
    sh.save(dst); return bad
def style(p):
    """PROJECT/style.json, all optional: format story|explainer, fps, glow 0-1 (bloom on bright things), lufs."""
    f = Path(p) / 'style.json'; return dict(format='story', fps=30, glow=0, lufs=-14) | (json.loads(f.read_text(encoding='utf8')) if f.exists() else {})
def env(p): return dict(os.environ, ONETAKE_FPS=str(style(p)['fps']), KIT=(SKILL / 'blender' / 'kit.py').as_posix(), PROJECT=p.as_posix(), BLENDER_USER_RESOURCES=(CACHE / 'blender').as_posix())
def encode(p, frames, dst, start=1, audio=True):
    mix = p / 'audio' / 'mix.wav'; cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(style(p)['fps']), '-start_number', str(start), '-i', str(frames / '%05d.png')]
    if audio and mix.exists(): cmd += ['-i', str(mix), '-c:a', 'aac', '-b:a', '320k', '-shortest']
    g = style(p)['glow']; vf = 'scale=1080:1920:flags=lanczos:out_color_matrix=bt709,unsharp=5:5:0.45:5:5:0'
    if g: vf = f"format=gbrp,split[a][b];[b]curves=all='0/0 0.72/0 1/1',scale=270:480,gblur=sigma=11,scale=1080:1920,format=gbrp[c];[a]scale=1080:1920:flags=lanczos,format=gbrp[d];[d][c]blend=all_mode=screen:all_opacity={g},unsharp=5:5:0.45:5:5:0,scale=out_color_matrix=bt709"
    subprocess.run(cmd + ['-vf', vf, '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', str(dst)], check=True)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--percent', type=int, default=75); ap.add_argument('--samples', type=int, default=24); ap.add_argument('--workers', type=int, default=0); ap.add_argument('--range', default='1,99999'); ap.add_argument('--redo', help='seconds a,b: throw these frames away and render them again (after a change to one moment)'); ap.add_argument('--draft', action='store_true', help='25 %%, 12 samples, own folder, out/draft.mp4'); a = ap.parse_args(); p = Path(a.project).resolve()
    if a.draft: a.percent, a.samples = 25, 12
    fr = p / ('frames_draft' if a.draft else 'frames'); fr.mkdir(exist_ok=True); (p / 'out').mkdir(exist_ok=True); f0, f1 = a.range.split(','); t = time.time()
    if a.redo:
        lo, hi = (float(x) * style(p)['fps'] for x in a.redo.split(','))
        for x in fr.glob('?????.png'):
            if lo + .5 <= int(x.stem) <= hi + 1.5: x.unlink()
    a.workers = a.workers or (1 if busy() > 25 else 2); print(f'{a.workers} worker(s)', flush=True)
    with tempfile.TemporaryDirectory() as d:
        s = Path(d) / 'r.py'; s.write_text(PY); ps = []
        for w in range(a.workers): ps.append(subprocess.Popen([blender(), '-b', str(p / 'scene.blend'), '--python-exit-code', '1', '-P', str(s), '--', str(a.percent), str(a.samples), str(w), str(a.workers), f0, f1, fr.as_posix()], env=env(p), stdout=open(p / 'out' / f'render{w}.log', 'w'), stderr=subprocess.STDOUT))
        seen = False
        while any(q.poll() is None for q in ps):
            time.sleep(2); first = sorted(x for x in fr.glob('?????.png') if (int(x.stem) - int(f0)) % 8 == 0)
            if not seen and first and len(list(fr.glob('?????.png'))) > len(first) + 2: seen = True; b = sheet(first, p / 'out' / 'preview.png'); print(f'out/preview.png: {len(first)} frames of the whole film after {time.time() - t:.0f} s' + (f' | LOOK, almost empty frames: {b}' if b else ''), flush=True)
        bad = [w for w, q in enumerate(ps) if q.wait()]
    if bad: sys.exit(f'worker {bad} failed: read out/render{bad[0]}.log, then run the same command again (finished frames are kept)')
    n = len(list(fr.glob('?????.png'))); print(f'{n} frames, {time.time() - t:.0f} s'); encode(p, fr, p / 'out' / ('draft.mp4' if a.draft else 'clean.mp4'), int(f0)); print('out/' + ('draft.mp4' if a.draft else 'clean.mp4'))
