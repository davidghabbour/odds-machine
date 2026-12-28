"""Shared by every episode: narration and music, drawing helpers, rendering.
An episode sets BG/INK if it wants, calls narrate(LINES), then main(frame)."""
import sys, os, json, subprocess
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont
A = sys.argv[1]; OUT = 'out'; os.makedirs(OUT, exist_ok=True)
FPS, W, H, K = 30, 1920, 1080, 2          # drawn at 2x, then downscaled for smooth edges
BG, INK = '#F3EBDD', '#1D2A35'
CHORDS = [(110, 164.8, 220, 261.6), (87.3, 174.6, 220, 261.6), (130.8, 196, 261.6, 329.6), (98, 146.8, 196, 246.9)]

def narrate(lines, chords=CHORDS, voice='am_michael'):
    """Speak the lines over quiet music (once), write captions, return each line's start plus the end time.
    Each "|" at the end of a line adds a second of silence after it."""
    if not os.path.exists(f'{OUT}/time.json'):
        import soundfile as sf
        from kokoro_onnx import Kokoro
        k = Kokoro(f'{A}/kokoro.onnx', f'{A}/voices.bin'); parts, starts, t = [], [], .5
        for s in lines:
            a, sr = k.create(s.rstrip('|'), voice=voice, speed=.97, lang='en-us')
            starts.append(t); parts.append((t, a)); t += len(a) / sr + .55 + s.count('|')
        dur = t + 2.5; mix = np.zeros(int(dur * sr) + sr)
        n = int(8 * sr); x = np.arange(n + 2 * sr) / sr
        env = np.clip(x / 2, 0, 1) * np.clip((10 - x) / 2, 0, 1)
        for i in range(int(dur // 8) + 1):
            c = chords[i % len(chords)]
            pad = sum(np.sin(2 * np.pi * f * x) + .3 * np.sin(2 * np.pi * f * 2.003 * x) for f in c) * env * .011
            for j in range(16):                          # soft plucks, twice a second
                m = int(j * .5 * sr); y = x[:sr]; f = c[(j * 3) % 4] * 2
                pad[m:m + sr] += np.sin(2 * np.pi * f * y) * np.exp(-6 * y) * np.clip(y / .005, 0, 1) * .022
            a = i * n; e = min(len(mix), a + len(pad)); mix[a:e] += pad[:max(0, e - a)]
        for t0, a in parts: i = int(t0 * sr); mix[i:i + len(a)] += a
        mix = mix[:int(dur * sr)]; f = int(2 * sr); mix[-f:] *= np.linspace(1, 0, f)
        sf.write(f'{OUT}/raw.wav', mix * .8 / abs(mix).max(), sr)
        ts = lambda s: f'{int(s//3600):02}:{int(s%3600//60):02}:{int(s%60):02},{int(s%1*1000):03}'
        open('captions.srt', 'w').write('\n'.join(f'{i+1}\n{ts(t0)} --> {ts(t0+len(a)/sr)}\n{s.rstrip("|")}\n' for i, (s, (t0, a)) in enumerate(zip(lines, parts))))
        json.dump({'starts': starts, 'dur': dur}, open(f'{OUT}/time.json', 'w'))
    tm = json.load(open(f'{OUT}/time.json')); return tm['starts'] + [tm['dur']]

@lru_cache(None)
def font(s, w=600):
    f = ImageFont.truetype(f'{A}/font.ttf', int(s * K)); f.set_variation_by_axes([w]); return f
ease = lambda x: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, x)))
def mix(a, b, p):
    h = lambda c: [int(c[i:i+2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(x + (y - x) * min(1, max(0, p))) for x, y in zip(h(a), h(b)))
def canvas():
    im = Image.new('RGB', (W * K, H * K), BG); return im, ImageDraw.Draw(im)
def shrink(im): return im.resize((W, H), Image.LANCZOS)
def text(d, x, y, s, size=54, c=None, w=600, a='la', p=1):
    if p > 0: d.multiline_text((x * K, (y + 14 * (1 - ease(p))) * K), s, font=font(size, w), fill=mix(BG, c or INK, p), anchor=a if '\n' not in s else a[0] + 'a', spacing=size * .25 * K)
def line(d, pts, c, w=5): d.line([(x * K, y * K) for x, y in pts], fill=c, width=int(w * K), joint='curve')
def dot(d, x, y, r, c): d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=c)
def rect(d, x0, y0, x1, y1, c, r=0): d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], r * K, fill=c)

def main(frame, st, name):
    """No extra arguments: render the episode. Numbers like 7.95: a still of line 7, 95% through."""
    if len(sys.argv) > 2:
        for n in map(float, sys.argv[2:]): i = int(n); frame(st[i] + (n - i) * (st[i + 1] - st[i])).save(f'{OUT}/still-{n:05.2f}.png')
        return
    global raw
    def raw(i): return frame(i / FPS).tobytes()
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', f'{OUT}/raw.wav',
        '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', '48000', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', name], stdin=subprocess.PIPE)
    with Pool() as pool:
        for b in pool.imap(raw, range(int(st[-1] * FPS)), 8): ff.stdin.write(b)
    ff.stdin.close(); sys.exit(ff.wait())
