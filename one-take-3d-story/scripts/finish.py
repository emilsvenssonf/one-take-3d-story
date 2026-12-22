"""Everything after the pictures, in one command: sound -> video -> captions -> checks -> small copy for a phone.
  python finish.py PROJECT [--ref ref.mp4]     about 1 minute. Writes out/clean.mp4, out/final.mp4, out/phone.mp4, out/qa_sheet.png
Captions are added for format "story"; an "explainer" has none unless style.json says "captions": true. Exit code 1 if a hard check fails."""
import json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import encode, style
here = Path(__file__).resolve().parent
def main(p, ref=None):
    t = time.time(); run = lambda s, *a: subprocess.run([sys.executable, str(here / s), *map(str, a)]).returncode
    if not (p / 'cues.json').exists(): sys.exit('no cues.json: build the scene first')
    want = round(json.loads((p / 'cues.json').read_text())['end'] * style(p)['fps']); have = {int(f.stem) for f in (p / 'frames').glob('?????.png')}; gone = [i for i in range(1, want + 1) if i not in have]
    if gone: sys.exit(f'{len(gone)} of {want} frames missing (first: {gone[0]}): run render.py again')
    if run('mix.py', p): sys.exit('mix.py failed')
    out = p / 'out'; out.mkdir(exist_ok=True); encode(p, p / 'frames', out / 'clean.mp4'); final = out / 'clean.mp4'; s = style(p)
    if s.get('captions', s['format'] == 'story'):
        if run('captions.py', p, final, out / 'final.mp4'): sys.exit('captions.py failed')
    else: (out / 'final.mp4').write_bytes(final.read_bytes())
    small = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(out / 'final.mp4'), '-c:v', 'libx264', '-crf', '21', '-maxrate', '6500k', '-bufsize', '13000k', '-c:a', 'copy', '-movflags', '+faststart', str(out / 'phone.mp4')])
    bad = run('qa.py', p, out / 'final.mp4', *(['--ref', ref] if ref else [])); print('phone copy', 'failed' if small.wait() else f"{(out / 'phone.mp4').stat().st_size / 1e6:.0f} MB", f'| finished in {time.time() - t:.0f} s'); return bad
if __name__ == '__main__': a = sys.argv; sys.exit(main(Path(a[1]).resolve(), a[a.index('--ref') + 1] if '--ref' in a else None))
