"""Voice and word times.
  python voice.py draft PROJECT            script.txt -> voice/voice.wav with the computer's own free voice (Windows / macOS), only for timing and drafts
  python voice.py words PROJECT            voice/voice.wav + script.txt -> voice/words.json [{w, s, e}] (local faster-whisper, spelling taken from script.txt)
  python voice.py fit PROJECT take.wav     a real voice reading the whole script in one take: cut into the script's lines and put on their [seconds]
  python voice.py tight PROJECT [gap]      cut every pause in voice/voice.wav down to gap seconds (0.12), then `words`: no dead space in a fast cut
Without [seconds] in the script: replace voice/voice.wav with the real voice, run `words` again, and the story's timing follows it."""
import difflib, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MARK = re.compile(r'^\s*\[([\d.]+)\]\s*', re.M)
def say(txt, out, rate=0):
    if sys.platform == 'darwin': subprocess.run(['say', '-r', '190', '-o', str(out), '--data-format=LEI16@44100', txt], check=True); return
    t = out.with_suffix('.txt'); t.write_text(txt, encoding='utf-8-sig')
    ps = f"""Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoiceByHints('Female'); $s.Rate = {rate}; $s.SetOutputToWaveFile('{out}'); $s.Speak([IO.File]::ReadAllText('{t}')); $s.Dispose()"""
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True); t.unlink()
def draft(p, take=None):
    """Lines may start with [seconds]: that line then starts there, and is sped up if it would run into the next one."""
    txt = (p / 'script.txt').read_text(encoding='utf8'); out = p / 'voice' / 'voice.wav'; out.parent.mkdir(exist_ok=True); at = [float(x) for x in MARK.findall(txt)]
    if not at: from render import style; return say(txt, out, int(style(p)['format'] == 'explainer'))   # the fast explainer is made for about 200 words a minute
    lines = [x.strip() for x in MARK.split(txt)[2::2]]; cmd = ['ffmpeg', '-y', '-loglevel', 'error']; fl = []
    trim = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'
    def line(i):
        if not take: return say(lines[i], out.parent / f'l{i}.wav')
        a, b = take[1][i]; subprocess.run(cmd + ['-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', str(take[0]), str(out.parent / f'l{i}.wav')], check=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda i: (line(i), subprocess.run(cmd + ['-i', str(out.parent / f'l{i}.wav'), '-af', trim, str(out.parent / f't{i}.wav')], check=True)), range(len(lines))))
    for i, a in enumerate(at):
        n = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(out.parent / f't{i}.wav')], capture_output=True, text=True, check=True).stdout); room = (at[i + 1] - a - .12) if i + 1 < len(at) else n; k = max(1, n / room)
        if k > 1.35: print(f'LOOK: line {i + 1} is {k:.2f} times too long for its place: shorten it')
        cmd += ['-i', str(out.parent / f't{i}.wav')]; fl.append(f'[{i}]atempo={min(2, k):.3f},adelay={a * 1000:.0f}:all=1[a{i}]')
    subprocess.run(cmd + ['-filter_complex', ';'.join(fl) + ';' + ''.join(f'[a{i}]' for i in range(len(at))) + f'amix={len(at)}:normalize=0', str(out)], check=True)
    for f in out.parent.glob('[lt][0-9]*.wav'): f.unlink()
def fit(p, f):
    import shutil
    (p / 'voice').mkdir(exist_ok=True); shutil.copy(f, p / 'voice' / 'voice.wav'); words(p); w = json.loads((p / 'voice' / 'words.json').read_text(encoding='utf8')); n = 0; cut = []
    for x in MARK.split((p / 'script.txt').read_text(encoding='utf8'))[2::2]: k = len(x.split()); cut.append([w[n]['s'], w[n + k - 1]['e']]); n += k
    for a, b in zip(cut, cut[1:]): a[1] = b[0] = (a[1] + b[0]) / 2   # cut in the middle of the pause
    cut[0][0] = 0; cut[-1][1] += 1; draft(p, (f, cut)); words(p)

def tight(p, gap=.12):
    """Pauses are where 10 ms loudness stays 38 dB under the loud parts. The middle of each long one goes, with 5 ms fades, so no word is touched."""
    import numpy as np
    from scipy.io import wavfile
    v = p / 'voice' / 'voice.wav'; sr = 48000; x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(v), '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], check=True, capture_output=True).stdout, np.float32); h = sr // 100; n = len(x) // h
    e = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)); on = np.flatnonzero(e > np.percentile(e, 95) * 10 ** (-38 / 20)); k = round(float(gap) * 50); parts, a = [], max(0, on[0] - 2)   # k = half the pause that stays, in 10 ms steps
    for i, j in zip(on, on[1:]):
        if j - i > 2 * k + 1: parts.append((a, i + 1 + k)); a = j - k
    parts.append((a, min(n, on[-1] + 20))); f = np.linspace(0, 1, 240, dtype=np.float32); out = []
    for a, b in parts: y = x[a * h:b * h].copy(); y[:240] *= f; y[-240:] *= f[::-1]; out.append(y)
    y = np.concatenate(out); wavfile.write(v, sr, (np.clip(y, -1, 1) * 32767).astype(np.int16)); print(f'{len(x) / sr:.1f} s -> {len(y) / sr:.1f} s, {len(parts) - 1} pauses cut'); words(p)
def words(p):
    import numpy as np
    from faster_whisper import WhisperModel
    f = p / 'script.txt'; script = re.findall(r"\S+", MARK.sub('', f.read_text(encoding='utf8'))) if f.exists() else []; norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower())
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(p / 'voice' / 'voice.wav'), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], check=True, capture_output=True).stdout   # own decode: some PyAV versions break faster-whisper's
    seg, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(np.frombuffer(raw, np.float32), word_timestamps=True, initial_prompt=' '.join(script) or None); seg = list(seg); script = script or [w.word.strip() for s in seg for w in s.words]   # no script (studying a reference): keep what is heard
    got = [(norm(w.word), w.start, w.end) for s in seg for w in s.words]; a = [norm(w) for w in script]; t = [None] * len(script)
    for m in difflib.SequenceMatcher(None, a, [g[0] for g in got], False).get_matching_blocks():
        for i in range(m.size): t[m.a + i] = got[m.b + i][1:]
    miss = sum(x is None for x in t)
    if miss > len(t) * .15: sys.exit(f'{miss} of {len(t)} words not found: script.txt and voice.wav do not match')
    for i, x in enumerate(t):   # spread unheard words between their neighbours
        if x is None:
            a0 = t[i - 1][1] if i else 0; j = next((k for k in range(i, len(t)) if t[k]), None); b0 = t[j][0] if j is not None else a0 + .3 * (len(t) - i); n = (j or len(t)) - i; t[i] = (a0, a0 + max(.05, (b0 - a0) / n))
    r = [dict(w=w, s=round(x[0], 3), e=round(x[1], 3)) for w, x in zip(script, t)]
    (p / 'voice' / 'words.json').write_text(json.dumps(r, ensure_ascii=False, indent=0), encoding='utf8'); print(f'{len(r)} words, {r[-1]["e"]:.2f} s, {miss} estimated, {len(r) / r[-1]["e"] * 60:.0f} words per minute')

if __name__ == '__main__': {'draft': draft, 'words': words, 'fit': fit, 'tight': tight}[sys.argv[1]](Path(sys.argv[2]).resolve(), *[x if sys.argv[1] == 'tight' else Path(x).resolve() for x in sys.argv[3:]])
