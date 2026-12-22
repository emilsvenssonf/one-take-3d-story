"""Sound bed made in code (no licence questions), shaped like the reference, plus the voice at -14 LUFS.
  python mix.py PROJECT            reads voice/voice.wav + cues.json, writes audio/mix.wav
rotor = [[start, end, beats per second, loudness], ...] helicopter. More hits: gunshot, zip (bullet flying by), crack (something breaks).
cues.json: {"end": 32.5, "tension": [0, 11.2], "joke": [11.2, 15.4], "warm": [22.7, 32.5], "whoosh": [1.2, ...], "hits": [[0.62, "thud"], [17.5, "sparkle"], ...]}
Real recordings: PROJECT/sfx/NAME.mp3 (or .wav, .ogg) is used for the hit NAME, also for whoosh and the built-in names. A hit may carry [time, name, loudness (1 = as loud as the voice), seconds].
tension = low two-note drone; joke = everything drops to a deep sub; warm = soft major chords. hits: thud, sparkle, pop, boom, riser."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; rng = np.random.default_rng(1)
filt = lambda x, k, f: sosfilt(butter(2, f, k, fs=SR, output='sos'), x)
def fade(x, a, b):
    n = len(x); e = np.ones(n); a, b = min(n, int(a * SR)), min(n, int(b * SR))
    if a: e[:a] = np.linspace(0, 1, a) ** 2
    if b: e[-b:] *= np.linspace(1, 0, b) ** 2
    return x * e
def tone(f, n, det=.35): t = np.arange(n) / SR; return sum(np.sin(2 * np.pi * (f + d) * t + rng.uniform(0, 6)) for d in (-det, 0, det)) / 3
def pad(chords, dur, bright):
    n = int(dur * SR); x = np.zeros(n); m = n // len(chords) + 1
    for i, c in enumerate(chords): s = i * m; k = min(n - s, m + SR // 3); x[s:s + k] += fade(sum(tone(f, k) + bright * tone(2 * f, k) + bright * .4 * tone(3 * f, k) for f in c), .5, .5)[:k] if k > 0 else 0
    return x / (np.abs(x).max() + 1e-9)
def fx(kind):
    T = lambda s: np.arange(int(s * SR)) / SR
    if kind == 'whoosh': t = T(.46); e = np.exp(-((t - .2) / .085) ** 2); w = rng.standard_normal(len(t)); return (filt(w, 'bandpass', (350, 1800)) * e + .6 * filt(w, 'bandpass', (1800, 7000)) * np.exp(-((t - .23) / .06) ** 2)) * .5
    if kind == 'thud': t = T(.4); return np.sin(2 * np.pi * (62 * t + 9 * (1 - np.exp(-t * 28)))) * np.exp(-t * 13) + .35 * filt(rng.standard_normal(len(t)), 'lowpass', 1400) * np.exp(-t * 45)
    if kind == 'boom': t = T(1.8); return np.sin(2 * np.pi * (46 * t + 5 * (1 - np.exp(-t * 7)))) * np.exp(-t * 2.4)
    if kind == 'pop': t = T(.09); return np.sin(2 * np.pi * (420 * t + 2600 * t * t)) * np.exp(-t * 45) * .6
    if kind == 'riser': t = T(1.0); return filt(rng.standard_normal(len(t)), 'bandpass', (500, 5000)) * (t ** 2.5) * .35
    if kind == 'sparkle':
        t = T(1.5); return sum(np.where(t > i * .055, np.sin(2 * np.pi * f * (t - i * .055)) * np.exp(-np.maximum(0, t - i * .055) * 5), 0) for i, f in enumerate((1568, 1976, 2349, 3136, 3951, 4699))) * .2
    if kind == 'gunshot': t = T(1.1); w = rng.standard_normal(len(t)); return w * np.exp(-t * 60) * .9 + filt(w, 'lowpass', 900) * np.exp(-t * 11) * 1.3 + np.sin(2 * np.pi * 58 * t) * np.exp(-t * 9) * .7 + filt(w, 'bandpass', (600, 3500)) * np.exp(-t * 4.5) * .10
    if kind == 'zip': t = T(.35); return filt(rng.standard_normal(len(t)), 'bandpass', (2500, 9000)) * np.exp(-((t - .17) / .06) ** 2) * .7 + np.sin(2 * np.pi * (3200 * t - 3400 * t * t)) * np.exp(-((t - .17) / .05) ** 2) * .12
    if kind == 'crack':
        t = T(1.0); w = rng.standard_normal(len(t)); x = w * np.exp(-t * 90) + filt(w, 'bandpass', (700, 4500)) * np.exp(-t * 14) * .7 + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 12) * .8
        for d in rng.uniform(.06, .7, 14): x += np.where(t > d, filt(w, 'highpass', 2500) * np.exp(-np.maximum(0, t - d) * 220), 0) * (.5 - d * .6)
        return x
    sys.exit(f'unknown hit {kind}')
def rec(p, kind, sec=None):
    """A recording from PROJECT/sfx, from its first loud moment, its loudest 50 ms as loud as the voice. None if there is no such file."""
    f = next(iter(sorted((p / 'sfx').glob(kind + '.*'))), None)
    if not f: return None
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(f), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], check=True, capture_output=True).stdout, np.float32); a = max(0, int(np.argmax(np.abs(x) > .06 * np.abs(x).max())) - 240); x = x[a:a + int((sec or 9) * SR)].astype(float)
    h = 2400; m = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)).max() if len(x) > h else np.sqrt((x ** 2).mean()); return fade(x, .003, min(.25, len(x) / SR * .3)) * min(.17 / (m + 1e-9), .9 / (np.abs(x).max() + 1e-9))
def bright(f):
    """EQ that lifts a dull voice to the brightness measured in the references (2-6 kHz 4 dB and 6-16 kHz 9 dB under the middle). A bright voice stays as it is."""
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(f), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], check=True, capture_output=True).stdout, np.float32); lv = lambda a, b: 20 * np.log10(np.sqrt((sosfilt(butter(4, (a, b), 'bandpass', fs=SR, output='sos'), x) ** 2).mean()) + 1e-6)
    m = lv(300, 2000); g1, g2 = (float(np.clip(m - t - lv(a, b), 0, 9)) for t, a, b in ((4, 2000, 6000), (9, 6000, 16000))); return f'equalizer=f=3600:t=o:w=1.6:g={g1:.1f},treble=f=8000:g={max(0, g2 - g1 * .3):.1f},deesser=i=0.25'
def main(p):
    c = json.loads((p / 'cues.json').read_text()); n = int(c['end'] * SR); bed, sfx = np.zeros(n), np.zeros(n); (p / 'audio').mkdir(exist_ok=True)
    def put(b, x, t, g): s = int(max(0, t) * SR); k = min(len(x), n - s); b[s:s + k] += x[:k] * g
    if 'tension' in c: a, b = c['tension']; x = pad([(73.4, 146.8, 293.7, 370)], b - a, .12); t = np.arange(len(x)) / SR; put(bed, fade(x * (.86 + .14 * np.sin(2 * np.pi * 2.2 * t)), .05, .25), a, .26)
    if 'joke' in c: a, b = c['joke']; x = tone(61.7, int((b - a) * SR)) + .5 * tone(123.5, int((b - a) * SR)); put(bed, fade(x, .03, .3), a, .22); put(sfx, fx('boom'), a, .32)
    if 'warm' in c: a, b = c['warm']; put(bed, fade(pad([(196, 247, 294, 440), (165, 247, 330, 392), (131, 196, 330, 494), (147, 220, 294, 370)][:max(2, round((b - a) / 2.4))], b - a, .25), .3, .8), a, .20)
    for a, b, hz, g in c.get('rotor', []):   # helicopter: engine hum + one air thump per blade pass
        k = int((b - a) * SR); t = np.arange(k) / SR; ph = (t * hz) % 1; w = rng.standard_normal(k); x = filt(w, 'bandpass', (60, 420)) * np.exp(-((ph - .3) / .16) ** 2) * 2.2 + filt(w, 'bandpass', (900, 4000)) * np.exp(-((ph - .32) / .10) ** 2) * .35 + tone(86, k) * .16 + tone(129, k) * .08; put(bed, fade(x, .06, .35), a, .17 * g)
    for t in c.get('whoosh', []): x = rec(p, 'whoosh'); put(sfx, *((fx('whoosh'), t - .22, .55) if x is None else (x, t - (np.argmax(np.abs(x)) / SR), .5)))
    for t, k, *o in c.get('hits', []):
        x = rec(p, k, *o[1:])
        if x is not None: put(sfx, x, t, o[0] if o else .7); continue
        put(sfx, fx(k), t - (1 if k == 'riser' else 0), o[0] if o else {'gunshot': .75, 'crack': .8, 'zip': .5, 'thud': .5, 'boom': .4, 'sparkle': .45}.get(k, .4))
    room = filt(rng.standard_normal(n), 'bandpass', (150, 5000)); put(bed, fade(room, .05, .3), 0, .035)   # room tone: a gap between words is never digital silence
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(p / 'voice' / 'voice.wav'), '-af', 'highpass=f=80,' + bright(p / 'voice' / 'voice.wav') + ',loudnorm=I=-16:TP=-2', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], check=True, capture_output=True).stdout; v = np.zeros(n); x = np.frombuffer(raw, np.float32)[:n]; v[:len(x)] = x
    env = filt(np.abs(v), 'lowpass', 6); duck = 1 - .35 * np.clip(env / .06, 0, 1); d = int(.011 * SR); R = lambda b: np.concatenate([np.zeros(d), b[:-d]])
    m = np.stack([v + bed * duck + sfx, v + .5 * bed * duck + .5 * R(bed) * duck + sfx], 1); tmp = p / 'audio' / 'raw.wav'; wavfile.write(tmp, SR, (m / max(1, np.abs(m).max()) * .98).astype(np.float32))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(tmp), '-af', 'loudnorm=I=-13.8:TP=-1.5:LRA=6,alimiter=limit=.75:level=false', '-ar', str(SR), str(p / 'audio' / 'mix.wav')], check=True); print('audio/mix.wav', round(c['end'], 2), 's')
if __name__ == '__main__': main(Path(sys.argv[1]).resolve())
