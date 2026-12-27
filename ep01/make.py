"""Episode 1: the 100 prisoners riddle. Usage: python make.py ASSET_DIR [still seconds...]
ASSET_DIR: see the README."""
import sys, math, random; sys.path.insert(0, '..')
from studio import *
RED, TEAL, GOLD, SOFT = '#D1432A', '#1F7A74', '#D99A1C', '#D8CDB9'
COL = [TEAL, GOLD, RED, '#5B4B8A', '#4C7FB0', '#8A5A3B', '#6B7F3A', '#A34A78']
LINES = [
 "One hundred prisoners are offered a way out. And the odds look impossible.",
 "In a room sit one hundred closed boxes. Each box hides one prisoner's number, in random order.",
 "One at a time, each prisoner walks in and may open fifty boxes, looking for their own number. Then every box is closed again. No messages. No signals.",
 "If all one hundred find their number, everyone goes free. If even one of them misses, nobody leaves.",
 "Open boxes at random, and each prisoner has a one in two chance. For all one hundred to succeed, that's one half, multiplied by itself one hundred times.",
 "That's a decimal point, followed by thirty zeros, before the first real digit. It's never going to happen.",
 "But there is a strategy that wins almost one time in three. Not for one prisoner. For all of them.",
 "Here it is. Go to the box with your own number on it, and open it. Whatever number is inside, go to that box next. Keep following the trail, until you find yourself.",
 "Why does that work? Because the boxes are secretly arranged in loops. Every box points to another box, and every trail eventually comes back to where it started.",
 "And the box that sends you back to the start is the one holding your number. So you are always on the right loop. The only question is how long it is.",
 "If every loop is fifty boxes or shorter, everyone wins. But if one loop is longer than fifty, everyone on that loop runs out of tries.",
 "So these are no longer one hundred separate coin flips. The prisoners' fates are tied together. They mostly win together, or lose together.",
 "Don't take my word for it. Let's run it. Ten thousand prisons, each one shuffled at random.",
 "The win rate wobbles, then settles, right around thirty one percent. Exactly what the maths predicts.",
 "Here's how many prisoners succeed in each run. Guessing at random, it piles up around fifty, and never gets close to one hundred. Following the loops, it's either everyone, or fewer than half.",
 "And here's the strangest part. With a thousand prisoners, or even a million, the odds barely move. They never fall below thirty point six percent.",
 "Same boxes. Same rules. No communication. The only thing that changed, was the path they took."]

# ---------- maths ----------
def cycles(p):
    seen, out = set(), []
    for i in range(len(p)):
        c = []
        while i not in seen: seen.add(i); c.append(i); i = p[i]
        if c: out.append(c)
    return sorted(out, key=len, reverse=True)
def shuffled(seed, n=100):
    p = list(range(n)); random.Random(seed).shuffle(p); return p
def exact(n): return 1 - sum(1 / k for k in range(n // 2 + 1, n + 1))
WIN = next(p for p in map(shuffled, range(10**6)) if (L := [len(c) for c in cycles(p)])[0] <= 44 and 5 <= len(L) <= 6 and L[-1] >= 4 and 8 in L)
LOSE = next(p for p in map(shuffled, range(10**6)) if 58 <= (L := [len(c) for c in cycles(p)])[0] <= 64 and 3 <= len(L) <= 5 and L[-1] >= 4)
CW, CL = cycles(WIN), cycles(LOSE)
TRAIL = next(c for c in CW if len(c) == 8); ME = TRAIL[0]
def simulate(n=10000):
    rng = np.random.default_rng(1); loop, rand = [], []
    for _ in range(n):
        loop.append(sum(len(c) for c in cycles(rng.permutation(100).tolist()) if len(c) <= 50))
        rand.append(int((rng.random(100) < .5).sum()))   # 50 of 100 boxes at random: exactly 1/2 each
    return np.array(loop), np.array(rand)
LOOP, RAND = simulate()
RATE = np.cumsum(LOOP == 100) / np.arange(1, len(LOOP) + 1)
assert abs(RATE[-1] - exact(100)) < .015 and RAND.max() < 100 and abs(exact(100) - .3118) < 1e-4
assert not ((LOOP >= 50) & (LOOP < 100)).any()          # "everyone, or fewer than half"
assert exact(1000) > 1 - math.log(2) > .306 and f'{.5**100:.33f}'.startswith('0.' + '0' * 30 + '7')

ST = narrate(LINES)

# ---------- drawing ----------
def box(d, x, y, s, label, inside=None, c=INK, open_=0):
    """Closed: dark with its own number. Opened: light, showing the number inside."""
    if s < 2: return
    q = abs(1 - 2 * open_) if 0 < open_ < 1 else 1; op = open_ >= .5
    d.rounded_rectangle([(x - s/2 * q) * K, (y - s/2) * K, (x + s/2 * q) * K, (y + s/2) * K], s * .16 * K, fill='#FFFDF7' if op else c, outline=c, width=int(3 * K))
    if q > .6: d.text((x * K, y * K), str((inside if op else label) + 1), font=font(s * .4, 700), fill=c if op else BG, anchor='mm')
grid = lambda i: (150 + (i % 10) * 88, 144 + (i // 10) * 88)
def loops(cs):
    """Place each loop as a ring: longest on the left, the rest in columns to its right."""
    sp = min(50, 2 * math.pi * 400 / len(cs[0])); R = [max(sp * len(c) / 2 / math.pi, sp * .75) for c in cs]
    pos, cen, x, y, colw = {}, [], 90, 0, 0
    cols = [[0], [1], list(range(2, len(cs)))]
    for col in cols:
        if not col: continue
        r = max(R[i] for i in col); gap = 90; tot = sum(2 * R[i] for i in col) + gap * (len(col) - 1); y = 560 - tot / 2
        for i in col:
            cx, cy = x + r + 25, y + R[i]; cen.append((cx, cy, R[i])); y += 2 * R[i] + gap
            for j, b in enumerate(cs[i]):
                a = 2 * math.pi * j / len(cs[i]) - math.pi / 2; pos[b] = (cx + R[i] * math.cos(a), cy + R[i] * math.sin(a))
        x += 2 * r + 110
    return pos, cen, sp * .84
PW, CENW, SW = loops(CW); PL, CENL, SL = loops(CL)
def rings(d, cs, pos, cen, s, morph=1, only=None, colour=None):
    for i, c in enumerate(cs):
        k = colour(i) if colour else COL[i]
        if only is not None and i != only: k = SOFT
        if morph > .6: x, y, r = cen[i]; d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], outline=mix(BG, k, (morph - .6) / .4), width=5 * K)
        for b in c:
            g, q = grid(b), pos[b]
            box(d, g[0] + (q[0] - g[0]) * morph, g[1] + (q[1] - g[1]) * morph, 76 + (s - 76) * morph, b, c=mix(INK, k, morph * 2))
RX = 1090
ORDER = [b for b in random.Random(5).sample(range(100), 100) if WIN[b] != ME][:50]
def frame(t):
    im, d = canvas()
    n = max(0, sum(t >= s for s in ST[:-1]) - 1); lt = t - ST[n]; L = ST[n + 1] - ST[n]; p = min(1, max(0, lt / L))
    IN = lambda at, dur=.4: min(1, max(0, (p - at) * L / dur))      # fade in at a fraction of the line
    G = lambda f=lambda i: 0, c=lambda i: INK, s=lambda i: 76: [box(d, *grid(i), s(i), i, WIN[i], c(i), f(i)) for i in range(100)]
    if n == 0:
        G(s=lambda i: 76 * ease((t - i * .018) / .35))
        text(d, RX, 380, '100 prisoners.\n100 boxes.', 88, w=700, p=IN(.05)); text(d, RX, 640, 'One way out.', 60, RED, p=IN(.5))
    elif n == 1:
        G(lambda i: ease((lt - 2.2 - (i % 10 + i // 10) * .07) / .35) - ease((lt - 4.6 - (i % 10 + i // 10) * .04) / .35))
        text(d, RX, 380, 'Every box hides\none number.', 78, w=700, p=IN(.3)); text(d, RX, 620, 'The order is random.', 48, TEAL, p=IN(.7))
    elif n == 2:
        k = max(0, (p - .15) / .5) * 50; order = {b: i for i, b in enumerate(ORDER)}
        G(lambda i: ease((k - order[i]) / 1.5) * (1 - ease((p - .78) / .05)) if i in order else 0)
        text(d, RX, 300, f'Prisoner {ME + 1}', 78, w=700, p=IN(0)); text(d, RX, 430, 'boxes opened', 44)
        text(d, RX, 490, f'{min(50, int(k))} / 50', 130, RED if k >= 50 else INK, 700)
        text(d, RX, 690, 'Not found.', 54, RED, p=IN(.67)); text(d, RX, 780, 'No messages. No signals.', 44, p=IN(.8))
    elif n == 3:
        G(c=lambda i: mix(INK, TEAL, IN(.12)) if p < .55 else mix(TEAL, RED if i == 62 else '#8E8A80', IN(.55)))
        text(d, RX, 330, 'All 100 succeed', 64, TEAL, 700, p=IN(.1)); text(d, RX, 415, 'Everyone goes free.', 48, p=IN(.3))
        text(d, RX, 580, 'Just one misses', 64, RED, 700, p=IN(.55)); text(d, RX, 665, 'Nobody leaves.', 48, p=IN(.75))
    elif n == 4:
        m = int(ease((p - .45) / .45) * 100)
        text(d, 960, 190, 'Open boxes at random', 60, a='ma', p=IN(0)); text(d, 960, 300, '½ each', 110, TEAL, 700, 'ma', IN(.18))
        for i in range(100): dot(d, 405 + (i % 25) * 46.25, 545 + (i // 25) * 50, 15, TEAL if i < m else SOFT)
        if p > .45: text(d, 960, 800, f'½ × ½ × ½ …  ({m} times)', 64, a='ma', p=IN(.45))
    elif n == 5:
        s = '0.' + '0' * 30 + '79'; k = 2 + int(ease(p / .6) * 32)
        text(d, 960, 270, 'Chance that all 100 succeed', 54, a='ma')
        for i, ch in enumerate(s[:k]): text(d, 160 + i * 48.5, 460, ch, 78, RED if i >= 32 else INK, 700, 'ma')
        text(d, 960, 680, 'Basically never.', 72, RED, 700, 'ma', IN(.68))
    elif n == 6:
        text(d, 960, 200, 'One strategy', 60, a='ma'); text(d, 960, 300, f'{ease(p / .4) * 31.2:.1f}%', 300, TEAL, 700, 'ma')
        text(d, 960, 730, 'for all 100 prisoners, together', 60, a='ma', p=IN(.6))
    elif n == 7:
        k = max(0, (p - .2) / .7) * 8; j = min(7, int(k)); seen = TRAIL[:j + 1] if p > .2 else []
        G(lambda i: ease((k - TRAIL.index(i)) * 3) if i in seen else 0, lambda i: RED if i in seen else mix(INK, '#9AA0A3', IN(.12)) if i != ME else RED)
        pts = [grid(b) for b in seen]
        for a, b in zip(pts, pts[1:]):
            v = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / v, (b[1] - a[1]) / v)
            line(d, [(a[0] + u[0] * 40, a[1] + u[1] * 40), (b[0] - u[0] * 40, b[1] - u[1] * 40)], GOLD, 6); dot(d, b[0] - u[0] * 42, b[1] - u[1] * 42, 10, GOLD)
        text(d, RX, 270, f'Prisoner {ME + 1}', 78, w=700); text(d, RX, 400, f'1.  Start at box {ME + 1}', 50, p=IN(.12))
        text(d, RX, 480, '2.  Go to the number inside', 50, p=IN(.4)); text(d, RX, 560, '3.  Repeat', 50, p=IN(.62))
        text(d, RX, 700, f'Found it, in {len(TRAIL)} boxes.', 58, TEAL, 700, p=IN(.9))
    elif n == 8:
        rings(d, CW, PW, CENW, SW, ease((p - .2) / .25)); text(d, 1830, 70, 'Every box belongs to a loop', 50, a='ra', p=IN(.45))
    elif n == 9:
        i = CW.index(TRAIL); rings(d, CW, PW, CENW, SW, 1, i if p > .08 else None, lambda j: RED if j == i and p > .08 else COL[j])
        x, y, r = CENW[i]; a = 2 * math.pi * min(1, p / .55) - math.pi / 2; dot(d, x + (r + 38) * math.cos(a), y + (r + 38) * math.sin(a), 11, INK)
        text(d, 1830, 70, f"Prisoner {ME + 1}'s loop ends at the box holding {ME + 1}", 46, a='ra', p=IN(.2))
    elif n == 10:
        if p < .45: rings(d, CW, PW, CENW, SW); text(d, 1830, 70, f'Longest loop: {len(CW[0])}.  Everyone wins.', 50, TEAL, 700, 'ra')
        else: rings(d, CL, PL, CENL, SL, 1, None, lambda j: RED if j == 0 else '#9AA0A3'); text(d, 1830, 70, f'Longest loop: {len(CL[0])}.  {len(CL[0])} prisoners fail.', 50, RED, 700, 'ra')
    elif n == 11:
        b = int(lt / .7)
        for r, (x0, h) in enumerate([(200, 'Guessing at random'), (1070, 'Following the loops')]):
            text(d, x0 - 20, 190, h, 56, w=700); rng = random.Random(b * 7 + r); run = shuffled(b + 40)
            lost = {q for c in cycles(run) if len(c) > 50 for q in c}
            for i in range(100): dot(d, x0 + (i % 10) * 62, 330 + (i // 10) * 62, 22, TEAL if (rng.random() < .5 if r == 0 else i not in lost) else RED)
        dot(d, 1220, 1000, 14, TEAL); text(d, 1245, 1000, 'found it', 36, a='lm'); dot(d, 1450, 1000, 14, RED); text(d, 1475, 1000, 'missed', 36, a='lm')
    elif n in (12, 13):
        q = (t - ST[12]) / (ST[14] - ST[12] - 1.5); N = max(1, int(10000 * min(1, max(0, q)) ** 2.2)); x0, y0, w, h = 200, 900, 1060, 640; Y = lambda v: y0 - h * v / .6
        for v in (0, .2, .4, .6): line(d, [(x0, Y(v)), (x0 + w, Y(v))], SOFT, 2); text(d, x0 - 20, Y(v), f'{v:.0%}', 34, a='rm')
        for i in range(0, 53): line(d, [(x0 + i * 20, Y(exact(100))), (x0 + i * 20 + 10, Y(exact(100)))], RED, 3)
        X = lambda m: x0 + w * math.log10(m) / 4
        ks = sorted({int(10 ** (i / 150)) for i in range(601)} | {N}); line(d, [(X(m), Y(min(.6, RATE[m - 1]))) for m in ks if m <= N] or [(x0, y0)] * 2, TEAL, 6)
        for m in (1, 10, 100, 1000, 10000): text(d, X(m), y0 + 25, f'{m:,}', 32, a='ma')
        text(d, x0, 110, 'Win rate, prison by prison', 56, w=700); text(d, x0 + w, y0 + 75, 'prisons simulated', 32, a='ra')
        text(d, 1350, 330, f'{N:,}', 100, w=700); text(d, 1350, 455, 'prisons', 44); text(d, 1350, 570, f'{RATE[N - 1]:.1%}', 130, TEAL, 700); text(d, 1350, 725, 'everyone went free', 44)
        text(d, 1350, 820, f'Maths says {exact(100):.1%}', 44, RED, p=IN(.6) if n == 13 else 0)
    elif n == 14:
        for r, (dat, c, h, at) in enumerate([(RAND, RED, 'Guessing at random', .08), (LOOP, TEAL, 'Following the loops', .55)]):
            y0 = 500 + r * 460; hh = np.bincount(dat, minlength=101); g = ease((p - at) / .15)
            text(d, 200, y0 - 350, h, 48, c, 700, p=IN(at)); line(d, [(200, y0), (1720, y0)], INK, 3)
            for i, v in enumerate(hh):
                if v and g: X = 205 + i * 15; z = max(3, 300 * g * v / hh.max()); d.rectangle([X * K, (y0 - z) * K, (X + 11) * K, y0 * K], fill=c)
            for i in (0, 50, 100): text(d, 210 + i * 15, y0 + 12, str(i), 32, a='ma')
        text(d, 1690, 640, f'all 100: {(LOOP == 100).mean():.0%} of runs', 40, TEAL, 700, 'ra', IN(.75)); text(d, 960, 1022, 'prisoners who found their number', 32, a='ma')
    elif n == 15:
        for i, (a, v) in enumerate([('100', exact(100)), ('1,000', exact(1000)), ('1,000,000', exact(10**6))]):
            y = 290 + i * 180; g = ease((p - .15 - i * .13) / .1); text(d, 620, y, a, 70, a='rm', w=700, p=g)
            if g: d.rounded_rectangle([680 * K, (y - 45) * K, (680 + max(20, 2200 * v * g)) * K, (y + 45) * K], 12 * K, fill=TEAL); text(d, 1400, y, f'{v:.2%}', 70, a='lm', w=700, p=g)
        text(d, 620, 130, 'prisoners', 40, a='ra'); text(d, 680, 130, 'chance everyone goes free', 40)
        text(d, 960, 850, f'It never drops below 1 − ln 2 = {1 - math.log(2):.2%}', 56, RED, 700, 'ma', IN(.72))
    else:
        cc = {b: COL[i] for i, c in enumerate(CW) for b in c}; G(c=lambda i: mix(INK, cc[i], IN(.45, 1)))
        text(d, RX, 330, 'Same boxes.\nSame rules.', 84, w=700, p=IN(.03)); text(d, RX, 590, 'A different path.', 64, RED, 700, p=IN(.5)); text(d, RX, 760, 'What should we simulate next?', 40, p=IN(.75))
    return shrink(im)
if __name__ == '__main__': main(frame, ST, '100-prisoners.mp4')
