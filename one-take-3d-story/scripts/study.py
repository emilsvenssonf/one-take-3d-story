"""Study a reference Short: words, camera moves, hard cuts, loudness, and one frame per camera hold.
  python study.py ref.mp4 OUTDIR        -> OUTDIR/study.json, holds.png (one frame per hold, time in the corner), voice/words.json (times to compare with)"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from qa import motion, rate
from voice import words

def main(v, out):
    (out / 'voice').mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(v), '-vn', '-ac', '1', '-ar', '48000', str(out / 'voice' / 'voice.wav')], check=True); words(out); ws = json.loads((out / 'voice' / 'words.json').read_text(encoding='utf8'))
    g, d, whips, cuts = motion(v); n = len(g); fps = rate(v); marks = sorted([(int(r[0]), int(r[-1]) + 1) for r in whips if not any(abs(c - 1 - r[0]) < 3 for c in cuts)] + [(c, c) for c in cuts]); holds = []; a = 0
    for s, e in marks + [(n, n)]:
        if s - a >= 6: holds.append((a, s))
        a = e
    rows = [dict(start=round(a / fps, 2), end=round(b / fps, 2), says=' '.join(w['w'] for w in ws if a / fps - .15 <= w['s'] < b / fps + .15)) for a, b in holds]
    F = [min(n - 1, a + int((b - a) * .6)) for a, b in holds]; c = 7; sh = Image.new('RGB', (c * 280, -(-len(F) // c) * 498))
    for i, f in enumerate(F):
        p = out / '_f.png'; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{f / fps:.3f}', '-i', str(v), '-frames:v', '1', '-vf', 'scale=280:498', str(p)], check=True)
        im = Image.open(p).convert('RGB'); ImageDraw.Draw(im).text((5, 5), f'{i + 1}: {f / fps:.2f}s', fill='yellow', stroke_width=2, stroke_fill='black'); sh.paste(im, (i % c * 280, i // c * 498)); p.unlink()
    sh.save(out / 'holds.png'); (out / 'study.json').write_text(json.dumps(dict(fps=round(fps, 3), seconds=n / fps, cuts=[round(c / fps, 2) for c in cuts], holds=rows), indent=1), encoding='utf8')
    print('cuts', [round(c / fps, 2) for c in cuts], '| holds', len(rows), '| words', len(ws))
    for i, r in enumerate(rows): print(f"{i + 1:2} {r['start']:6.2f}-{r['end']:<6.2f} {r['says']}")
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf8'); main(Path(sys.argv[1]), Path(sys.argv[2]))
