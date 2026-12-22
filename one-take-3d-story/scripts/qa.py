"""Measure a finished Short against the reference numbers (references/STYLE.md) and write a contact sheet.
  python qa.py PROJECT out/final.mp4 [--ref ref.mp4]   with --ref also out/compare.png (reference above, yours below, same seconds) and the differences in cuts, light and colour
                                             exit code 1 if a hard limit fails. Look at out/qa_sheet.png too: numbers cannot see a hand through a box."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import style
W, H = 108, 192

def rate(v): a, b = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', str(v)], capture_output=True, text=True, check=True).stdout.strip().strip(',').split('/'); return int(a) / int(b)
def motion(v):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(v), '-vf', f'scale={W}:{H},format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16); d = np.abs(np.diff(g[:, :int(H * .7)], axis=0)).mean((1, 2)); fast = d > 13
    whips = [r for r in np.split(np.flatnonzero(fast), np.flatnonzero(np.diff(np.flatnonzero(fast)) > 6) + 1) if len(r)]
    cuts = [i + 1 for i in range(1, len(d) - 1) if d[i] > 25 and d[i] > 3 * max(d[i - 1], d[i + 1])]
    return g, d, whips, cuts

def main(p, v):
    info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(v)], capture_output=True, text=True, check=True).stdout)
    vs = next(s for s in info['streams'] if s['codec_type'] == 'video'); has_a = any(s['codec_type'] == 'audio' for s in info['streams']); dur = float(info['format']['duration'])
    g, d, whips, cuts = motion(v); fast = d > 13
    frozen = max((len(m[0]) for m in re.finditer('1+', ''.join('1' if x < .08 else '0' for x in d))), default=0)
    e = subprocess.run(['ffmpeg', '-i', str(v), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr if has_a else ''
    lufs = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]) if e else None; peak = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]) if e else None
    ws = json.loads((p / 'voice' / 'words.json').read_text(encoding='utf8')); wpm = len(ws) / (ws[-1]['e'] - ws[0]['s']) * 60; gap = max(((b['s'] - a['e'], a['w']) for a, b in zip(ws, ws[1:])), default=(0, ''))
    k = np.abs(np.diff(g[:, :, :96].reshape(-1, 8, 24, 4, 24).mean((2, 4)), axis=0)).mean((1, 2))   # change in big blocks: blur and fast moves cancel out, a cut does not
    st = style(p); plan = json.loads((p / 'cues.json').read_text()).get('cuts', []); fast_cut = len(plan) > 2 and (st['format'] != 'explainer' or dur / (len(plan) + 1) <= 2.5); film = st['format'] == 'explainer' or fast_cut; plan = plan if film else []; got = [c / rate(v) for c in cuts]; jump = lambda c: (lambda i: 0 < i < len(k) - 1 and k[i] > 1.5 * max(k[i - 1], k[i + 1]))(round(c * rate(v)) - 1); lost = [round(c, 2) for c in plan if not jump(c) and not any(abs(c - x) < 1.6 / rate(v) for x in got)]; extra = [round(x, 2) for x in got if not any(abs(c - x) < 1.6 / rate(v) for c in plan)]
    rows = [  # name, value, ok, target, hard
        ('size', f"{vs['width']}x{vs['height']}", (vs['width'], vs['height']) == (1080, 1920), '1080x1920', 1), ('fps', vs['r_frame_rate'], rate(v) == st['fps'], st['fps'], 1),
        ('seconds', round(dur, 1), 20 <= dur <= 45, '25-35 (reference 32)', 1), ('loudness', lufs, lufs is not None and -15.5 <= lufs <= -12.5, '-14 LUFS', 1), ('peak', peak, peak is not None and peak <= -.5, '<= -0.5 dBFS', 1),
        ('frozen frames', frozen, frozen < 15, '< 15 in a row', 1), ('hard cuts', [round(c / rate(v), 2) for c in cuts], len(cuts) <= 2, '1, into the last line', 0),
        ('whip moves', len(whips), 8 <= len(whips) <= 20, '10-16 (reference 14)', 0), ('seconds per move', round(dur / max(1, len(whips) + len(cuts)), 2), dur / max(1, len(whips) + len(cuts)) <= 3.2, '<= 3.2 (reference 2.1)', 0),
        ('hold motion', round(float(np.median(d[~fast])), 2), .4 <= np.median(d[~fast]) <= 8, '2-8, never still', 0), ('whip motion', round(float(np.percentile(d[fast], 75)) if fast.any() else 0, 1), fast.any(), '15-30', 0),
        ('words per minute', round(wpm), 145 <= wpm <= (240 if fast_cut else 200), '~165, fast cut up to 240', 0), ('longest pause', [round(gap[0], 2), gap[1]], gap[0] < 1.0, '< 1 s', 0)]
    if film: rows = [r for r in rows if r[0] not in ('hard cuts', 'whip moves', 'seconds per move', 'whip motion', 'longest pause', 'hold motion')] + [('cuts not seen', lost, not lost, f'none of {len(plan)} planned', 1), ('cuts not planned', extra, not extra, 'none (a jump inside a shot)', 0), ('seconds per shot', round(dur / (len(plan) + 1), 1), dur / (len(plan) + 1) <= 6, '<= 6 (reference 4.5)', 0), ('motion in shots', round(float(np.median(d)), 2), np.median(d) >= .4, '>= 0.4, never still', 0)]
    if fast_cut: b = [0] + plan + [dur]; n = max(range(len(b) - 1), key=lambda i: b[i + 1] - b[i]); rows += [('longest shot', [round(b[n + 1] - b[n], 2), f'at {b[n]:.1f}'], b[n + 1] - b[n] <= (2.55 if st['format'] == 'explainer' else 2.05), '<= 2 s (explainer 2.5, for a shot that travels)', 1), ('longest pause', [round(gap[0], 2), gap[1]], gap[0] <= .45, '<= 0.45 s', 0)]
    if fast_cut and st['format'] == 'explainer': late = [b['w'] for a, b in zip(ws, ws[1:]) if a['w'].strip()[-1:] in '.?!' and not any(-.05 <= b['s'] - c <= .25 for c in plan)]; rows.append(('sentence, no cut', late, not late, 'every sentence starts a new shot', 1))
    pngs = sorted((p / 'frames').glob('?????.png'))
    if pngs:   # the video must have the colours of the rendered pictures
        k = [pngs[len(pngs) * i // 6] for i in range(1, 6)]; A = grab(v, [(int(x.stem) - 1.5) / rate(v) for x in k]); off = max(float(np.abs(a.astype(int).mean((0, 1)) - np.asarray(Image.open(x).convert('RGB').resize((180, 320))).astype(int).mean((0, 1))).max()) for a, x in zip(A, k)); rows.append(('colour vs frames', round(off), off < 25, '< 25 of 255', 1))
    for n, val, ok, want, hard in rows: print(f"{'ok  ' if ok else 'FAIL' if hard else 'look'}  {n:18} {str(val):24} target {want}")
    n = 24; f = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(v), '-vf', f"select='not(mod(n,{max(1, len(g) // n)}))',scale=180:320,tile=8x3", '-frames:v', '1', '-y', str(p / 'out' / 'qa_sheet.png')], capture_output=True, text=True)
    print('sheet: out/qa_sheet.png' if not f.returncode else 'NOT RUN: contact sheet ' + f.stderr[-200:]); return any(not ok and hard for _, _, ok, _, hard in rows)
def grab(v, ts, w=180):
    def one(t): r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', str(v), '-frames:v', '1', '-vf', f'scale={w}:{w * 16 // 9}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout; return np.frombuffer(r, np.uint8).reshape(w * 16 // 9, w, 3) if r else np.zeros((w * 16 // 9, w, 3), np.uint8)
    with ThreadPoolExecutor(8) as ex: return list(ex.map(one, ts))
def compare(p, v, ref):
    """Same seconds side by side. Numbers: distance between cuts, light and colour strength per frame."""
    L = lambda x: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(x)], capture_output=True, text=True, check=True).stdout); end = min(L(v), L(ref)) - .1; ts = [end * (i + .5) / 24 for i in range(24)]; A, B = grab(ref, ts), grab(v, ts)
    sh = Image.new('RGB', (12 * 180, 4 * 320 + 12))
    for i, (a, b, t) in enumerate(zip(A, B, ts)): x, y = i % 12 * 180, i // 12 * 652; sh.paste(Image.fromarray(a), (x, y)); im = Image.fromarray(b); ImageDraw.Draw(im).text((4, 4), f'{t:.1f}', fill='yellow'); sh.paste(im, (x, y + 320))
    sh.save(p / 'out' / 'compare.png'); f = lambda X: (np.array([x.mean() for x in X]), np.array([(x.max(2).astype(int) - x.min(2)).mean() for x in X])); (la, sa), (lb, sb) = f(A), f(B); ca, cb = ([c / rate(x) for c in motion(x)[3]] for x in (ref, v))
    print('compare: out/compare.png (reference above). cuts reference', [round(c, 2) for c in ca], 'yours', [round(c, 2) for c in cb]); print(f'light {la.mean():.0f} -> {lb.mean():.0f}, colour {sa.mean():.0f} -> {sb.mean():.0f} (0-255, reference -> yours); furthest off in light at', [round(ts[i], 1) for i in np.argsort(-abs(la - lb))[:4]])
if __name__ == '__main__':
    P, a = Path(sys.argv[1]).resolve(), sys.argv; bad = main(P, Path(a[2])); '--ref' in a and compare(P, Path(a[2]), Path(a[a.index('--ref') + 1])); sys.exit(bad)
