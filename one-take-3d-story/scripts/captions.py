"""Burn the reference caption look onto a video: 1-3 words, white Poppins Bold, soft shadow, centre at 76.7 % of the height, no animation.
  python captions.py PROJECT in.mp4 out.mp4 [--cover]"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H, Y, SIZE = 1080, 1920, .767, 69
FONT = str(Path(__file__).resolve().parent.parent / 'assets' / 'Poppins-Bold.ttf')

def chunks(words, most=3, chars=19):
    out, cur = [], []
    for w in words:
        if cur and (len(cur) == most or len(' '.join(x['w'] for x in cur + [w])) > chars or cur[-1]['w'][-1] in '.,!?;:' or w['s'] - cur[-1]['e'] > .45): out.append(cur); cur = []
        cur.append(w)
    out.append(cur); return out

def main(p, src, dst):
    ws = json.loads((p / 'voice' / 'words.json').read_text(encoding='utf8')); ch = chunks(ws); f = ImageFont.truetype(FONT, SIZE); d = p / 'captions'; d.mkdir(exist_ok=True)
    total = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(src)], capture_output=True, text=True, check=True).stdout)
    blank = d / 'blank.png'; Image.new('RGBA', (W, 200)).save(blank); lst = []; t = 0
    for i, c in enumerate(ch):
        txt = ' '.join(x['w'] for x in c); im = Image.new('RGBA', (W, 200)); w = f.getlength(txt); ff = f if w < W * .86 else ImageFont.truetype(FONT, int(SIZE * W * .86 / w))
        sh = Image.new('RGBA', im.size); ImageDraw.Draw(sh).text((W / 2, 104), txt, font=ff, fill=(0, 0, 0, 215), anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0, 215)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5))); ImageDraw.Draw(im).text((W / 2, 100), txt, font=ff, fill='white', anchor='mm'); q = d / f'{i:03d}.png'; im.save(q)
        a = 0 if i == 0 else c[0]['s']; b = ch[i + 1][0]['s'] if i + 1 < len(ch) else total
        if b - c[-1]['e'] > .8: b = c[-1]['e'] + .35
        if a > t: lst.append((blank, a - t))
        lst.append((q, b - a)); t = b
    if t < total: lst.append((blank, total - t))
    (d / 'list.txt').write_text(''.join(f"file '{x.as_posix()}'\nduration {n:.4f}\n" for x, n in lst) + f"file '{lst[-1][0].as_posix()}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(src), '-f', 'concat', '-safe', '0', '-i', str(d / 'list.txt'), '-filter_complex', f'[1]fps=30,format=rgba[c];[0][c]overlay=0:{int(H * Y) - 100}:eof_action=pass,format=yuv420p', '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-c:a', 'copy', '-movflags', '+faststart', str(dst)], check=True); print(f'{len(ch)} captions -> {dst}')
if __name__ == '__main__': main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[3]))
