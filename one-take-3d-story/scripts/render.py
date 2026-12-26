"""Draw PROJECT/scene to PROJECT/frames and encode out/clean.mp4. Safe to stop and run again: finished frames are kept.
  python render.py PROJECT [--percent 100] [--samples 40] [--range 1,300] [--redo 2.8,8.0] [--draft]
A hidden Chrome or Edge window does the drawing (engine/view.js), on the graphics card. More samples = softer shadows, blur and edges, and slower.
Every 8th frame comes first; when those are done, out/preview.png shows the whole film: look at it and stop the render if something is wrong."""
import argparse, http.server, json, os, queue, secrets, shutil, subprocess, sys, tempfile, threading, time, urllib.parse
from pathlib import Path
SKILL = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get('ONETAKE_CACHE') or Path.home() / '.cache' / 'one-take-3d-story')
KINDS = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.gltf': 'model/gltf+json', '.jpg': 'image/jpeg', '.png': 'image/png'}
def browser():
    pf = [os.environ.get(k) for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA')]
    c = [os.environ.get('CHROME'), *[f'{d}/{x}' for x in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe', 'Chromium/Application/chrome.exe') for d in pf if d], '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', *map(shutil.which, ('google-chrome', 'chromium', 'chromium-browser', 'microsoft-edge'))]
    return next((x for x in c if x and os.path.exists(x)), None) or sys.exit('Chrome or Edge not found: install one, or set CHROME to its path')
def draw(p, frames, size, samples, out, tick=lambda n: None, sky=None):
    """Open engine/view.html in a hidden browser window and collect the frames it draws. frames count from 1, in this order. Returns the graphics card's name.
    sky = address of an .exr file: only read it, and leave its bare numbers in out, named after its width."""
    if not (CACHE / 'three' / 'build' / 'three.module.js').exists(): sys.exit('three.js is missing: run scripts/setup.py')
    key = secrets.token_hex(12); roots = {'p': p, 'c': CACHE, 's': SKILL}; q = queue.Queue(); want = {'1024', '2048', '4096', '8192'} if sky else {f'{f:05d}' for f in frames}; out = Path(out); gpu = ['unknown']
    class H(http.server.BaseHTTPRequestHandler):   # only this computer can reach it, only with the key, and only these three folders
        protocol_version = 'HTTP/1.1'
        def log_message(s, *a): pass
        def path_(s): a = urllib.parse.unquote(s.path.split('?')[0]).split('/'); return a[2:] if len(a) > 2 and a[1] == key else None
        def send(s, code, body=b'', kind='application/octet-stream'): s.send_response(code); s.send_header('Content-Type', kind); s.send_header('Content-Length', str(len(body))); s.end_headers(); s.wfile.write(body)
        def do_GET(s):
            a = s.path_()
            if a == ['']: return s.send(200, (SKILL / 'engine' / 'view.html').read_bytes(), 'text/html')
            if a == ['job']: return s.send(200, json.dumps(dict(frames=list(frames), size=size, samples=samples, sky=sky)).encode(), 'application/json')
            f = roots[a[0]].joinpath(*a[1:]).resolve() if a and a[0] in roots else None
            if not f or not f.is_relative_to(roots[a[0]].resolve()) or not f.is_file(): return s.send(404)
            s.send(200, f.read_bytes(), KINDS.get(f.suffix.lower(), 'application/octet-stream'))
        def do_POST(s):
            a = s.path_() or ['']; body = s.rfile.read(int(s.headers['Content-Length'] or 0))
            if a[0] == 'frame' and a[-1] in want: t = out / (a[-1] + '.part'); t.write_bytes(body); os.replace(t, out / (a[-1] + '.png')); q.put(('frame', a[-1]))
            elif a[0] == 'say': q.put((a[-1], body.decode('utf8', 'replace')))
            else: return s.send(404)
            s.send(200)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); srv.daemon_threads = True; srv.handle_error = lambda *a: None; threading.Thread(target=srv.serve_forever, daemon=True).start(); n = 0; prof = tempfile.mkdtemp(prefix='onetake-')
    b = subprocess.Popen([browser(), '--headless=new', f'--user-data-dir={prof}', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--enable-gpu', '--ignore-gpu-blocklist', '--force-color-profile=srgb', f'--window-size={size[0]},{size[1]}', f'http://127.0.0.1:{srv.server_port}/{key}/'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        while True:
            try: kind, x = q.get(timeout=300)
            except queue.Empty: sys.exit(f'The drawing window said nothing for 5 minutes ({n} of {len(want)} frames are there). Run the same command again: finished frames are kept.')
            if kind == 'frame': n += 1; tick(n)
            elif kind == 'gpu': gpu[0] = x; 'SwiftShader' in x and print('OUT WARN no graphics card in the browser: this will be very slow')
            elif kind == 'note': print('NOTE', x[:1500])
            elif kind == 'error': sys.exit('The drawing window stopped: ' + x[:2500])
            elif kind == 'done': return gpu[0]
    finally:
        if os.name == 'nt': subprocess.run(['taskkill', '/PID', str(b.pid), '/T', '/F'], capture_output=True)
        else: b.terminate()
        b.wait(); srv.shutdown(); srv.server_close(); shutil.rmtree(prof, ignore_errors=True)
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
def env(p): return dict(os.environ, ONETAKE_FPS=str(style(p)['fps']), ONETAKE_CACHE=CACHE.as_posix(), KIT=(SKILL / 'engine' / 'kit.py').as_posix(), PROJECT=p.as_posix(), PYTHONIOENCODING='utf-8')
def length(p): return json.loads((p / 'scene' / 'scene.json').read_text(encoding='utf8'))['frames']
def encode(p, frames, dst, start=1, audio=True):
    mix = p / 'audio' / 'mix.wav'; cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(style(p)['fps']), '-start_number', str(start), '-i', str(frames / '%05d.png')]
    if audio and mix.exists(): cmd += ['-i', str(mix), '-c:a', 'aac', '-b:a', '320k', '-shortest']
    g = style(p)['glow']; vf = 'scale=1080:1920:flags=lanczos:out_color_matrix=bt709,unsharp=5:5:0.45:5:5:0'
    if g: vf = f"format=gbrp,split[a][b];[b]curves=all='0/0 0.72/0 1/1',scale=270:480,gblur=sigma=11,scale=1080:1920,format=gbrp[c];[a]scale=1080:1920:flags=lanczos,format=gbrp[d];[d][c]blend=all_mode=screen:all_opacity={g},unsharp=5:5:0.45:5:5:0,scale=out_color_matrix=bt709"
    subprocess.run(cmd + ['-vf', vf, '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', str(dst)], check=True)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--percent', type=int, default=100); ap.add_argument('--samples', type=int, default=40); ap.add_argument('--range', default='1,99999'); ap.add_argument('--redo', help='seconds a,b: throw these frames away and render them again (after a change to one moment)'); ap.add_argument('--draft', action='store_true', help='25 %%, 12 samples, own folder, out/draft.mp4'); a = ap.parse_args(); p = Path(a.project).resolve()
    if a.draft: a.percent, a.samples = 25, 12
    fr = p / ('frames_draft' if a.draft else 'frames'); fr.mkdir(exist_ok=True); (p / 'out').mkdir(exist_ok=True); f0, f1 = map(int, a.range.split(',')); f1 = min(f1, length(p)); t = time.time()
    if a.redo:
        lo, hi = (float(x) * style(p)['fps'] for x in a.redo.split(','))
        for x in fr.glob('?????.png'):
            if lo + .5 <= int(x.stem) <= hi + 1.5: x.unlink()
    order = list(dict.fromkeys(f for st in (8, 4, 2, 1) for f in range(f0, f1 + 1, st))); first = [fr / f'{f:05d}.png' for f in order if (f - f0) % 8 == 0]; todo = [f for f in order if not (fr / f'{f:05d}.png').exists()]; early = sum(f.stem in {f'{x:05d}' for x in todo} for f in first)
    def tick(n):
        if n == early + 4 and all(f.exists() for f in first): b = sheet(sorted(first), p / 'out' / 'preview.png'); print(f'out/preview.png: {len(first)} frames of the whole film after {time.time() - t:.0f} s' + (f' | LOOK, almost empty frames: {b}' if b else ''), flush=True)
        elif n % 100 == 0: print(f'{n} of {len(todo)} frames, {time.time() - t:.0f} s', flush=True)
    size = [round(d * a.percent / 200) * 2 for d in (1080, 1920)]
    if todo: print('drawn by', draw(p, todo, size, a.samples, fr, tick))
    n = len(list(fr.glob('?????.png'))); print(f'{n} frames, {time.time() - t:.0f} s'); encode(p, fr, p / 'out' / ('draft.mp4' if a.draft else 'clean.mp4'), f0); print('out/' + ('draft.mp4' if a.draft else 'clean.mp4'))
