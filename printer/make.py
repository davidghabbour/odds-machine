"""Opening minute: one man, one money printer. Usage: python make.py ASSET_DIR [stills...]
Every dot, bill and price comes from one run of sim.py."""
import sys, math; sys.path.insert(0, '..')
import studio
studio.BG, studio.INK = '#0D1015', '#E9EDF2'
from studio import *
from sim import run, N
RED, DIM, BLD, SHOP, GOLD = '#FF3B30', '#5C6675', '#1A2029', '#33465C', '#FFC247'
# ---------- the town: 12 x 7 blocks, 4 shops on each of 10 blocks, one park, houses elsewhere ----------
BX, BY, PX, PY = 156, 150, 24, 15
g = np.random.default_rng(7); blocks = [(i, j) for j in range(7) for i in range(12)]; PARK = (6, 3)
sb = [b for b in blocks if b[0] % 3 == 1 and b[1] % 2 == 1 or b in [(3, 2), (9, 4), (6, 0), (6, 6)]][:16]; sb = [sb[i] for i in g.permutation(len(sb))[:10]]
block = lambda b: (PX + b[0] * BX, PY + b[1] * BY)
SHOPXY = np.array([(block(b)[0] + 33 + 66 * u, block(b)[1] + 31 + 62 * v) for b in sb for v in (0, 1) for u in (0, 1)], float)
HOUSE = np.array([(block(b)[0] + 17 + 33 * u, block(b)[1] + 31 + 62 * v) for b in blocks if b not in sb and b != PARK for v in (0, 1) for u in range(4)], float)
LIVE = np.concatenate([np.arange(len(HOUSE)), g.integers(0, len(HOUSE), N - len(HOUSE))]); LIVE[0] = int(np.argmin(((HOUSE - (700, 420)) ** 2).sum(1)))
HOME = HOUSE[LIVE]
def story(seed):
    o = run(seed, home=HOME, shop_xy=SHOPXY); c = (o['fake'] > 0).sum(1); d, who = o['noticed']; return o, c, d, who, o['price'][d - 1][np.unique(o['shop'][:d, 0])]
# one run, picked because the discovery comes just after half the town is carrying the bills
SEED = next(s for s in range(300) if 510 <= (x := story(s))[1][x[2] - 1] <= 620 and x[3] != 0 and x[4].max() >= 15)
O, CAR, END, ROSA, LOCAL = story(SEED); FIRST = int(np.argmax(CAR >= 100)) + 1; HALF = int(np.argmax(CAR >= 500)) + 1
num = lambda n: ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen'][n] if n < 20 else ['twenty', 'thirty', 'forty', 'fifty'][n // 10 - 2] + ('' if n % 10 == 0 else ' ' + num(n % 10))
CALM = np.mean([run(s, printing=False, home=HOME, shop_xy=SHOPXY)['price'][END - 1][np.unique(O['shop'][:END, 0])] for s in range(20)], 0)
assert (CALM < 12).all(), CALM                       # without the printer these shops stay near $10
LINES = [
 "This man is about to ruin a town of one thousand people. And he has no idea.",
 "His name is Walter. He's a baker. Last night, in his basement, he found a machine that prints money.",
 "Perfect money. The paper, the ink, the feel. Except for one mistake. Every single bill has the same serial number.",
 "You know that. Walter doesn't.",
 "Day one. He prints two hundred dollars, and buys groceries. Nothing happens.",
 "But watch the red. Every red dot is somebody carrying one of Walter's bills.",
 "The shop pays its workers. The workers go shopping. And Walter goes back to the machine.",
 f"Day {num(FIRST)}. One hundred people. Nobody has noticed.",
 f"Day {num(HALF)}. Half the town.",
 "And at the shop on Walter's corner, a ten dollar basket now costs " + num(int(LOCAL.max())) + ".",
 f"Then, on day {num(END)}, a woman named Rosa empties her purse on the kitchen table. And picks up two bills.",
 "The same number."]
assert LOCAL.max() < 60 and O['printed'][0] == 20
ST = narrate(LINES, [(55, 82.4, 110, 130.8), (55, 82.4, 110, 146.8), (51.9, 77.8, 103.8, 130.8), (55, 82.4, 110, 164.8)], 'am_onyx')
WAL = HOME[0]; RH = HOME[ROSA]

# ---------- walking: along the streets, home > work > shop > home ----------
def route(a, b, u):
    """Points u of the way from a to b, keeping to the streets."""
    ya = PY + (a[:, 1] - PY) // BY * BY + 137; yb = PY + (b[:, 1] - PY) // BY * BY + 137; xb = PX + (b[:, 0] - PX) // BX * BX + 144
    pts = np.stack([a, np.c_[a[:, 0], ya], np.c_[xb, ya], np.c_[xb, yb], np.c_[b[:, 0], yb], b], 1)
    seg = np.abs(np.diff(pts, axis=1)).sum(2); cum = np.c_[np.zeros(len(a)), seg.cumsum(1)]; s = u * cum[:, -1]
    k = np.minimum((s[:, None] >= cum[:, 1:]).sum(1), 4); i = np.arange(len(a)); f = (s - cum[i, k]) / np.maximum(seg[i, k], 1e-9)
    return pts[i, k] + (pts[i, k + 1] - pts[i, k]) * f[:, None]
JIT = g.normal(0, 3.2, (N, 2)); LAG = g.random(N) * .3
WORK = SHOPXY[O['job']]
def people(day, ph):
    """Everyone's position at phase ph (0 to 1) of a day."""
    shop = SHOPXY[O['shop'][day - 1]]; leg = lambda a: np.clip((ph - a) / .24 * 1.3 - LAG, 0, 1); a, b, c = leg(.02), leg(.36), leg(.7)
    at = np.where((c > 0)[:, None], route(shop, HOME, c), np.where((b > 0)[:, None], route(WORK, shop, b), route(HOME, WORK, a))); return at + JIT, b >= 1
def clock(t):
    """Video time to (day, phase): slow at first, then faster and faster."""
    k = [(ST[4], 1.0), (ST[5], 1.95), (ST[6], 3.2), (ST[7], FIRST), (ST[8], HALF + .7), (ST[9], max(HALF + .75, (HALF + END) / 2)), (ST[10], END + .8)]
    x = float(np.interp(t, *zip(*k))); return min(END, int(x)), x % 1 if t < ST[10] else .99
def camera(t):
    """Centre and zoom over time."""
    k = [(0, 960, 540, 1), (1.2, 960, 540, 1), (4.2, *WAL, 5), (ST[3], *WAL, 6), (ST[4], *WAL, 5), (ST[5], *WAL, 2.6), (ST[6], *WAL, 1.9), (ST[7], 960, 540, 1), (ST[9], 960, 540, 1), (ST[9] + 1.5, *CORNER, 4), (ST[10], *CORNER, 4), (ST[10] + 2.6, *RH, 6), (ST[-1], *RH, 9)]
    i = max(j for j, q in enumerate(k) if q[0] <= t); a, b = k[i], k[min(i + 1, len(k) - 1)]; p = ease((t - a[0]) / max(b[0] - a[0], 1e-9))
    z = a[3] * (b[3] / a[3]) ** p; return a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p, z
used = np.unique(O['shop'][:END, 0]); CORNER = SHOPXY[used[np.argmax(O['price'][END - 1][used])]]; CSHOP = used[np.argmax(O['price'][END - 1][used])]
def bill(d, x, y, s, c=RED, serial=True):
    rect(d, x - s, y - s * .43, x + s, y + s * .43, '#DCE8D6', s * .05); d.rounded_rectangle([(x - s * .93) * K, (y - s * .36) * K, (x + s * .93) * K, (y + s * .36) * K], s * .03 * K, outline='#4C7355', width=int(s * .02 * K))
    dot(d, x, y, s * .24, '#4C7355'); text(d, x, y, '10', s * .24, '#DCE8D6', 700, 'mm')
    if serial: text(d, x + s * .86, y - s * .25, 'B 4471 0926', s * .115, c, 700, 'rm')
def frame(t):
    im, d = canvas(); n = max(0, sum(t >= s for s in ST[:-1]) - 1); lt = t - ST[n]; p = min(1, max(0, lt / (ST[n + 1] - ST[n])))
    cx, cy, z = camera(t); X = lambda q: (q[0] - cx) * z + 960; Y = lambda q: (q[1] - cy) * z + 540; seen = lambda x, y, m: -m < x < W + m and -m < y < H + m
    day, ph = clock(t) if n >= 4 else (1, .0); q, paid = people(day, ph)
    prev = O['fake'][day - 2] > 0 if day > 1 else np.zeros(N, bool); hot = np.where(paid, O['fake'][day - 1] > 0, prev) if n >= 4 else np.zeros(N, bool); hot[0] = True
    for b in blocks:
        x, y = block(b); x0, y0 = X((x, y)), Y((x, y))
        if x0 > W or y0 > H or x0 + 132 * z < 0 or y0 + 124 * z < 0: continue
        rect(d, x0, y0, x0 + 132 * z, y0 + 124 * z, '#14241C' if b == PARK else '#12161D', 5 * z)
    warm = np.bincount(LIVE, hot, len(HOUSE)) > 0
    for i, h in enumerate(HOUSE):
        x, y = X(h), Y(h)
        if seen(x, y, 30 * z): rect(d, x - 13 * z, y - 20 * z, x + 13 * z, y + 20 * z, '#3A1A1D' if warm[i] else BLD, 2 * z)
    for h in SHOPXY:
        x, y = X(h), Y(h)
        if seen(x, y, 40 * z): rect(d, x - 28 * z, y - 25 * z, x + 28 * z, y + 25 * z, SHOP, 3 * z)
    r = 2.6 * z ** .75
    for layer in (False, True):
        for i in np.flatnonzero(hot == layer):
            x, y = X(q[i]), Y(q[i])
            if not seen(x, y, 20): continue
            if layer: dot(d, x, y, r * 2, '#4A1618' if z < 3 else mix('#0D1015', RED, .3))
        for i in np.flatnonzero(hot == layer):
            x, y = X(q[i]), Y(q[i])
            if seen(x, y, 20): dot(d, x, y, r * (1.15 if layer else 1), RED if layer else '#8D98A8')
    if n <= 3 or n == 4:                                       # Walter stands out
        x, y = X(q[0]), Y(q[0]); u = (t * .8) % 1; e = (r * 2 + 60 * u); d.ellipse([(x - e) * K, (y - e) * K, (x + e) * K, (y + e) * K], outline=mix(BG, RED, 1 - u), width=3 * K)
        if n == 1 or n == 4: rect(d, x - 115, y - 125, x + 115, y - 50, '#0D1015', 12); text(d, x, y - 88, 'Walter', 54, w=700, a='mm')
    if n == 0 and t < 3.6: rect(d, 590, 925, 1330, 1025, '#0D1015', 14); text(d, 960, 940, '1 town.  1,000 people.', 60, w=700, a='ma', p=min(1, max(0, lt) / .4))
    if n in (2, 3):
        rect(d, 0, 0, W, H, '#0D1015') if p > 0 else None
        s = 520 + 60 * ease(p); bill(d, 960, 520, s, mix('#4C7355', RED, (p - .6) / .1) if n == 2 else RED)
        if n == 3 or p > .72:
            for k in range(1, 4): bill(d, 960 + k * 46, 520 + k * 62, s)
    if 4 <= n < 11:                                            # counters
        rect(d, 60, 56, 640, 262, '#0D1015', 14); text(d, 92, 70, f'DAY {day}', 92, w=700); c = int((hot[1:]).sum()) if n < 11 else 0
        dot(d, 110, 214, 13, RED); text(d, 140, 214, f'{c:,} carrying his money', 40, a='lm')
    if n == 9 and lt > 1.2:
        v = O['price'][day - 1][CSHOP]; rect(d, 620, 690, 1300, 870, '#0D1015', 16); text(d, 960, 700, f'$10  →  ${int(v)}', 130, GOLD, 700, 'ma', min(1, (lt - 1.2) / .4))
    if n == 10 and p > .55:
        rect(d, 0, 0, W, H, '#0D1015'); k = ease((p - .55) / .3); bill(d, 960 - 480 * k, 470, 430, '#4C7355'); bill(d, 960 + 480 * k, 610, 430, '#4C7355')
    if n == 11:
        rect(d, 0, 0, W, H, '#0D1015')
        if lt < 2.4: bill(d, 480, 470, 430); bill(d, 1440, 610, 430)
        else: text(d, 960, 480, f'DAY {END + 1}', 150, RED, 700, 'mm', min(1, (lt - 2.4) / .3))
    return shrink(im)
if __name__ == '__main__':
    print('seed', SEED, 'first100', FIRST, 'half', HALF, 'end', END, 'rosa', ROSA, 'carriers', CAR[END - 1], 'local', LOCAL.round(1), 'without printer', CALM.round(1), 'printed', O['printed'][:END].sum() * 10)
    main(frame, ST, 'printer-opening.mp4')
