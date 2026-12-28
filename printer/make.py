"""One man, one money printer, 100 days. Usage: python make.py ASSET_DIR [stills...]
Every dot, bill, price and date comes from one run of sim.py, plus the same run with Rosa silent."""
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

SIL = run(SEED, home=HOME, shop_xy=SHOPXY, tell=False); NONE = run(SEED, home=HOME, shop_xy=SHOPXY, printing=False)
# ---------- the people and dates of the story, read from the run ----------
KNOW, FAKE, JOB, VISIT = O['know'], O['fake'], O['job'], O['shop'][:, 0]; HEARD = KNOW.argmax(0) + 1
CAUGHT, RSHOP = O['caught']; order = np.argsort(HEARD, kind='stable'); DANA = order[1]; FRANK = int(np.argmax(FAKE[END - 1])); CORN = 28
VICTOR = int(np.argmax(FAKE[-1])); NINA = int(np.argmax(HEARD)); RB = int(SIL['fake'][END - 1][ROSA])
mates = lambda shop, day: int(KNOW[day - 2][JOB == shop].sum())          # how many of a shop's workers have heard by that morning
baskets = lambda R: np.convolve(R['eat'].sum(1), np.ones(5) / 5, 'same')[:98]
TOLD, CALM_B = baskets(O), baskets(NONE); LOW = END + int(np.argmin(TOLD[END:])); BACK = LOW + int(np.argmax(TOLD[LOW:] >= CALM_B.mean() * .98))
AVG, SAVG = O['price'].mean(1), SIL['price'].mean(1); LOST = int(O['printed'].sum() - O['printed'][CAUGHT - 1]) * 10
def outcome(s): x = run(s, home=HOME, shop_xy=SHOPXY); return bool(x['caught']), bool(x['heard'])
def odds():
    """How often Walter is caught over 1,000 runs, computed once."""
    f = f'{OUT}/odds.json'
    if not os.path.exists(f):
        with Pool() as p: r = p.map(outcome, range(1000), 10)
        assert all(c or h for c, h in r)                          # whenever he is not caught, it is because he heard first
        json.dump(sum(c for c, _ in r), open(f, 'w'))
    return json.load(open(f))
# the script names these facts in words, so stop if the run ever changes
assert JOB[ROSA] == RSHOP == VISIT[END - 1] == VISIT[END] and RSHOP not in VISIT[END + 1:CAUGHT - 1] and mates(RSHOP, CAUGHT) == 25 and CAUGHT - END - 2 == 12
assert JOB[FRANK] == CORN and FAKE[END - 1][0] == 1 and O['honest'][FRANK] and O['heard'] == CAUGHT + 1 and not O['honest'][order[1:4]].any() and O['honest'][ROSA]
assert (HEARD[order[1:4]] == [38, 39, 39]).all() and FAKE[38][DANA] == 0 and (FAKE[39][order[2:4]] == 0).all() and not O['honest'][VICTOR] and HEARD[NINA] == 59
assert [mates(VISIT[d - 1], d) for d in (37, 46, 48)] == [1, 3, 8] and mates(JOB[0], 50) == 4 and (SIL['fake'][79] > 0).all() and RB / (RB + O['real'][END - 1][ROSA]) > .25 and .7 < 1 - 10 / SAVG[-1] < .77

U = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(); T = 'twenty thirty forty fifty sixty seventy eighty ninety'.split()
def num(n):
    n = int(n)
    if n < 20: return U[n]
    if n < 100: return T[n // 10 - 2] + (' ' + U[n % 10] if n % 10 else '')
    if n < 1000: return U[n // 100] + ' hundred' + (' and ' + num(n % 100) if n % 100 else '')
    return num(n // 1000) + ' thousand' + (' ' + num(n % 1000) if n % 1000 else '')
Num = lambda n: num(n).capitalize()

# ---------- overlays: each takes (d, p = share of the line, lt = seconds into it) ----------
OVER = set()                                     # overlays drawn on top of the map; all others fill the screen
def dark(d): rect(d, 0, 0, W, H, '#0D1015')
def tag(d, y, s, size=110, c=GOLD, p=1):
    w = d.textlength(s, font=font(size, 700)) / K / 2 + 50; rect(d, 960 - w, y - size * .75, 960 + w, y + size * .75, '#0D1015', 16); text(d, 960, y, s, size, c, 700, 'mm', p)
def say(s, y=930, c=INK, size=64, at=.2):
    def f(d, p, lt): lt > at and tag(d, y, s, size, c, min(1, (lt - at) / .3))
    OVER.add(f); return f
def one_bill(d, p, lt): dark(d); bill(d, 960, 520, 520 + 60 * ease(p), mix('#4C7355', RED, (p - .6) / .1)); [bill(d, 960 + k * 46, 520 + k * 62, 580) for k in range(1, 4) if p > .72]
def stack(d, p, lt): dark(d); [bill(d, 960 + k * 46, 520 + k * 62, 580) for k in range(4)]
def price(d, p, lt): lt > 1.2 and tag(d, 780, f'$10  →  ${int(LOCAL.max())}', 130, GOLD, min(1, (lt - 1.2) / .4))
def two(d, p, lt, c='#4C7355'): dark(d); bill(d, 480, 470, 430, c); bill(d, 1440, 610, 430, c)
def find(d, p, lt): p > .55 and (dark(d), bill(d, 960 - 480 * ease((p - .55) / .3), 470, 430, '#4C7355'), bill(d, 960 + 480 * ease((p - .55) / .3), 610, 430, '#4C7355'))
def mini(d, x, y, s, c): rect(d, x - s, y - s * .45, x + s, y + s * .45, c, 3)
def spot(x, i, n):
    """Place and size of bill i in a pile of n: rows of 12, smaller when the pile is big."""
    m = 1.3 if n < 100 else 1; return x + (i % 12 - (min(n, 12) - 1) / 2) * 54 * m, 330 + i // 12 * 32 * m, 23 * m
def heap(d, x, name, n, p, c=RED):
    """A person's fake bills, counted out one by one."""
    text(d, x, 170, name, 72, w=700, a='ma'); k = int(round(n * min(1, max(0, p))))
    for i in range(k): mini(d, *spot(x, i, n), c)
    text(d, x, 860, f'{k}', 120, c, 700, 'ma'); text(d, x, 1000, 'fake bills', 36, DIM, a='ma')
def heaps(*who):
    def f(d, p, lt): dark(d); [heap(d, 960 + (i - (len(who) - 1) / 2) * 860, w, n, (lt - .3) / 3.5, c) for i, (w, n, c) in enumerate(who)]
    return f
def fire(name, n, c='#6B7482', at=.35):
    """The same pile, turning to ash."""
    def f(d, p, lt):
        dark(d); left = int(round(n * (1 - ease((p - at) / .5)))); text(d, 960, 170, name, 72, w=700, a='ma')
        for i in range(n):
            mini(d, *spot(960, i, n), RED if i < left else '#1D222B')
        text(d, 960, 860, str(left), 120, RED if left else DIM, 700, 'ma'); text(d, 960, 1000, 'fake bills', 36, DIM, a='ma')
    return f
def rule(l, r):
    def f(d, p, lt):
        dark(d); text(d, 960, 200, 'WHEN YOU FIND OUT', 56, GOLD, 700, 'ma')
        for x, h, s, c, a in ((500, 'HALF', l, INK, .45), (1420, 'HALF', r, RED, .72)): text(d, x, 420, h, 130, c, 700, 'ma', (p - a) * 8); text(d, x, 600, s, 60, c, 500, 'ma', (p - a) * 8)
    return f
def till(day, shop, title, end=False):
    """The shop's 25 workers: gold ones have heard. The marker runs along them and stops at today's cashier."""
    k = mates(shop, day); r = np.random.default_rng(day); gold = set(r.permutation(25)[:k]); stop = next(i for i in r.permutation(25) if (i in gold) == end)
    def f(d, p, lt):
        dark(d); text(d, 960, 110, f'DAY {day}', 110, w=700, a='ma'); text(d, 960, 260, title, 48, DIM, a='ma'); u = ease(min(1, lt / 2.4)); at = int(round((50 + stop) * u)) % 25
        for i in range(25):
            x, y = 960 + (i % 13 - (6 if i < 13 else 5.5)) * 120, 470 + i // 13 * 150; dot(d, x, y, 40, GOLD if i in gold else '#4A5362')
            if i == at: d.ellipse([(x - 56) * K, (y - 56) * K, (x + 56) * K, (y + 56) * K], outline=INK, width=8 * K)
        text(d, 960, 780, f'{k} of 25 have heard', 54, GOLD, a='ma')
        if u >= 1: text(d, 960, 880, 'CAUGHT' if end else 'Not today.', 110 if end else 80, RED if end else INK, 700, 'ma', (lt - 2.4) / .25)
    return f
def chart(title, series, y0, y1, d0=30, ticks=(), fmt=str, note=None):
    """Lines revealed from left to right. series: (values from day 1, colour, label)."""
    X = lambda q: 220 + (q - d0) / (100 - d0) * 1330; Y = lambda v: 900 - (v - y0) / (y1 - y0) * 620
    def f(d, p, lt):
        dark(d); text(d, 220, 110, title, 60, w=700)
        for v in ticks: line(d, [(220, Y(v)), (1550, Y(v))], '#232A35', 2); text(d, 200, Y(v), fmt(v), 38, DIM, a='rm')
        for q in range(d0, 101, 10): text(d, X(q), 930, f'{q}', 38, DIM, a='ma')
        text(d, 885, 985, 'day', 38, DIM, a='ma'); now = d0 + (100 - d0) * ease(lt / 3.5)
        for v, c, lab in series:
            pts = [(X(q), Y(v[q - 1])) for q in range(d0, min(int(now), len(v)) + 1)]
            if len(pts) > 1: line(d, pts, c, 7); dot(d, *pts[-1], 11, c); text(d, pts[-1][0] + 26, pts[-1][1] + (30 if c == DIM else -14), lab, 40, c, a='lm')
    return f
def savings(d, p, lt):
    dark(d); text(d, 960, 130, '$500 of savings buys', 64, w=700, a='ma'); n = int(50 - (50 - int(500 / SAVG[-1])) * ease((p - .4) / .3))
    for i in range(50): x, y = 960 + (i % 10 - 4.5) * 110, 320 + i // 10 * 100; rect(d, x - 38, y - 34, x + 38, y + 34, GOLD if i < n else '#1D222B', 10)
    text(d, 960, 850, f'{n} baskets', 110, GOLD, 700, 'ma')
def versus(d, p, lt):
    dark(d); [(text(d, x, 300, a, 60, DIM, a='ma'), text(d, x, 420, b, 170, c, 700, 'ma'), text(d, x, 640, 'a basket on day 100', 44, DIM, a='ma')) for x, a, b, c in ((520, 'Rosa tells', f'${AVG[-1]:.2f}', INK), (1400, 'Rosa stays quiet', f'${SAVG[-1]:.2f}', RED))]
def flag(big, small, c=INK):
    return lambda d, p, lt: (dark(d), text(d, 960, 450, big, 170, c, 700, 'mm', lt / .4), text(d, 960, 620, small, 54, DIM, 500, 'mm', (lt - .5) / .4))
def runs(d, p, lt, dim=0):
    """One dot per run of the town: red where Walter is never caught."""
    dark(d); n = ODDS; r = np.random.default_rng(3).permutation(1000) >= n; k = 1000 if dim else int(1000 * ease(lt / 4))
    for i in range(k): dot(d, 210 + i % 40 * 38.5, 90 + i // 40 * 33, 11, RED if r[i] else mix('#4A5362', BG, dim * .75))
    text(d, 960, 960, f'he got away in {1000 - n} of 1,000 runs' if dim else f'caught in {n} of 1,000 runs', 60, w=700, a='ma')
def last(d, p, lt):
    dark(d); [dot(d, 100 + i * 107.5, 80 + j * 102, 9, '#2A313C') for i in range(17) for j in range(10) if (i, j) != (11, 4)]; r = 16 + 3 * math.sin(lt * 4); dot(d, 100 + 11 * 107.5, 80 + 4 * 102, r * 1.6, '#4A1618'); dot(d, 100 + 11 * 107.5, 80 + 4 * 102, r, RED)

# ---------- the film: line, (day from, day to), camera (x, y, zoom), overlay, names to show, which run ----------
OVER |= {price, find}; ODDS = odds(); ALL = (960, 540, 1); at = lambda i, z=5: (*HOME[i], z); sh = lambda s, z=4: (*SHOPXY[s], z); CORNER = SHOPXY[CORN]; WN = [(0, 'Walter')]
c = lambda day: int((FAKE[day - 1][1:] > 0).sum())     # as on screen: everybody but Walter
k = lambda day: int(KNOW[day - 1].sum())
FILM = [
 ("This man is about to ruin a town of one thousand people. And he has no idea.", None, at(0), say('1 town.  1,000 people.', 975, at=0), []),
 ("His name is Walter. He's a baker. Last night, in his basement, he found a machine that prints money.", None, at(0, 6), None, WN),
 ("Perfect money. The paper, the ink, the feel. Except for one mistake. Every single bill has the same serial number.", None, at(0, 6), one_bill, []),
 ("You know that. Walter doesn't.", None, at(0, 5), stack, []),
 ("Day one. He prints two hundred dollars, and buys groceries. Nothing happens.", (1, 1.95), at(0, 2.6), None, WN),
 ("But watch the red. Every red dot is somebody carrying one of Walter's bills.", (1.95, 3.2), at(0, 1.9), None, []),
 ("The shop pays its workers. The workers go shopping. And Walter goes back to the machine.", (3.2, FIRST), ALL, None, []),
 (f"Day {num(FIRST)}. One hundred people. Nobody has noticed.", (FIRST, HALF), ALL, None, []),
 (f"Day {num(HALF)}. Half the town.", (HALF + .7, HALF + .99), ALL, None, []),
 (f"And at the shop on Walter's corner, a ten dollar basket now costs {num(LOCAL.max())}.", (HALF + 1, END + .5), sh(CORN), price, []),
 (f"Then, on day {num(END)}, a woman named Rosa empties her purse on the kitchen table. And picks up two bills.", (END + .8, END + .99), at(ROSA, 8), find, [(ROSA, 'Rosa')]),
 ("The same number.||", None, at(ROSA, 8), lambda d, p, lt: two(d, p, lt, RED), []),
 (f"She keeps looking. {Num(RB)} of them. {Num(RB * 10)} dollars. More than a quarter of everything in her purse.", None, at(ROSA, 8), heaps(('Rosa', RB, RED)), []),
 ("If she stays quiet, she can still spend them. Nobody would ever know. If she speaks, that money is dead. Hers first.", None, at(ROSA, 7), None, [(ROSA, 'Rosa')]),
 ("Rosa burns them.|", None, at(ROSA, 7), fire('Rosa', RB, at=.1), []),
 ("And there is something she doesn't know. Rosa works in a shop. This one. And that same day, Walter was standing in it.|", (END + .3, END + .66), sh(RSHOP, 5), None, WN),
 ("So who is making them? If you emptied every pocket in town that night, the biggest pile would not be Walter's.", (END + .7, END + .99), ALL, None, []),
 (f"It would be Frank's. {Num(FAKE[END - 1][FRANK])} bills. Frank works at the shop on Walter's corner, so he gets paid in Walter's money. He has done nothing wrong.", None, at(FRANK, 5), heaps(('Frank', int(FAKE[END - 1][FRANK]), RED)), []),
 ("Walter has one. He never keeps them. He spends every bill on the day he prints it.", None, at(0, 5), heaps(('Frank', int(FAKE[END - 1][FRANK]), RED), ('Walter', 1, RED)), []),
 ("So if anyone goes looking for the guilty man, they will find Frank.|", None, at(FRANK, 6), None, [(FRANK, 'Frank')]),
 ("Day thirty eight. The news reaches its first person. A woman Rosa works with. Call her Dana.", (38.72, 38.99), at(DANA, 6), None, [(DANA, 'Dana')]),
 (f"Dana goes home and checks. {Num(FAKE[37][DANA])} bills. Same number.", None, at(DANA, 7), heaps(('Dana', int(FAKE[37][DANA]), RED)), []),
 ("I gave this town one rule. When you find out, you check your own money. Half the people are honest, and burn what they find. The other half try to get rid of it.", None, at(DANA, 7), rule('burn them', 'spend them, fast'), []),
 (f"Dana is in the other half. The next day she walks into a shop where nobody has heard yet, and spends all {num(FAKE[37][DANA])} at once.", (39.3, 39.66), sh(O['shop'][38][DANA], 5), None, [(DANA, 'Dana')]),
 ("The next two people to hear do exactly the same thing.", (40, 40.99), ALL, None, [(order[2], ''), (order[3], '')]),
 (f"So now two things are spreading. Gold is somebody who knows. Red is somebody carrying. On day forty two, {num(k(42))} people know. And {num(c(42))} are carrying.", (41, 42.99), ALL, None, []),
 ("Now, back to Walter. Every day he prints a little more than the day before. And every day, he picks one of the three shops near his house.", (43, 44.35), at(0, 2.2), None, WN),
 ("This is how he gets caught. Twenty five people work in every shop. One of them is on the till. If that person has heard, they check the numbers. And he is handing them a whole stack.", (44.36, 44.66), sh(RSHOP, 5), None, []),
 ("Day thirty seven, the day after Rosa found out, he walked straight back into her shop. Rosa knew. But Rosa wasn't on the till.", None, sh(RSHOP, 5), till(37, RSHOP, "Rosa's shop"), []),
 ("After that, for twelve days, he doesn't go back there. No reason. Just luck.", (44.6, 45.99), at(0, 2.2), None, WN),
 ("Day forty six. Three people in the shop have heard. None of them is on the till.", None, ALL, till(46, VISIT[45], 'the shop on his corner'), []),
 ("Day forty eight. Eight out of twenty five. He gets away with it again.", None, ALL, till(48, VISIT[47], 'the shop on his corner'), []),
 ("And the news is coming at him from the other side too. Four people at the bakery where he works have heard it. If one of them tells Walter, he stops printing. And nobody will ever catch him.", (49.02, 49.3), sh(JOB[0], 5), None, WN),
 ("So it's a race. Does the news reach Walter, before Walter reaches the wrong shop?|", (49.3, 49.99), at(0, 1.7), None, WN),
 (f"Day fifty. {Num(O['printed'][49])} bills. The biggest stack he has ever carried. And today, he picks Rosa's shop.|", (50.36, 50.66), sh(RSHOP, 2.6), None, WN),
 ("Everybody in it knows.|||", None, sh(RSHOP, 5), till(50, RSHOP, "Rosa's shop", True), []),
 ("The news would have reached him on day fifty one. He missed it by one day.|", None, sh(RSHOP, 6), flag('1 day', 'too late'), []),
 ("So, the town is saved. Right?|", (50.7, 50.99), ALL, None, []),
 (f"Look at the red. The machine is off. And {num(c(50))} people are still carrying his money. They are all about to find out.", (51, 51.99), ALL, None, []),
 (f"Frank hears on day fifty one. The night before, he had {num(FAKE[49][FRANK])} bills. Frank is honest. Frank burns them.", None, at(FRANK, 5), fire('Frank', int(FAKE[49][FRANK])), []),
 (f"Victor hears on day fifty three. He is holding {num(FAKE[52][VICTOR])}. And Victor is not honest.", (52, 53.99), at(VICTOR, 5), heaps(('Victor', int(FAKE[52][VICTOR]), RED)), []),
 ("He tries to spend them the next day. And the day after that. And the day after that. But now everybody is checking.|", (54, 57.99), ALL, None, [(VICTOR, 'Victor')]),
 ("Nina is the last to hear, on day fifty nine. After that, there is nobody left to fool. Victor still has every one of his.", (59.72, 59.99), at(NINA, 4), None, [(NINA, 'Nina')]),
 ("And this is the part I didn't expect. The town didn't break while the fake money was moving. It broke when it stopped.|", (59.99, 60), ALL, None, []),
 ("Almost nine hundred people had found fakes in their own pocket. So I gave them one more rule. If you've been burned, you get scared. For the next month, you spend half as much of your real money.", (60, 60.99), ALL, say('Burned?  Spend half.', 540, GOLD, 120, 5.5), []),
 ("But what you spend is what somebody else gets paid.", (61, 61.99), ALL, None, []),
 (f"Before Rosa, this town bought about eighteen hundred baskets of food a day. By day {num(LOW + 1)}, it's down to around {num(round(TOLD[LOW] / 100))} hundred.", None, ALL, chart('Baskets of food sold per day', [(CALM_B, DIM, 'no machine'), (TOLD, GOLD, 'this town')], 1000, 2000, 30, (1000, 1500, 2000), '{:,}'.format), []),
 ("There isn't less food. There isn't less money. Every real dollar this town ever had is still in it. People are just afraid of it.|", (62, 62.99), ALL, say('Real money in town: still $500,000', 540, INK, 90, 1.5), []),
 (f"It takes until about day {num(round((BACK + 1) / 5) * 5)} for the shops to recover.", (63, 80.99), ALL, None, []),
 ("So was Rosa wrong? She could have said nothing. Put the bills back in her purse. Nobody would ever have known.", (END + .99, END + .995), at(ROSA, 6), None, [(ROSA, 'Rosa')]),
 ("So I ran it again. Same people. Same shops. Same Walter. One difference. This time, Rosa stays quiet.|", (80.99, END + .99), ALL, say('REWIND', 540, RED, 150, .1), []),
 ("Day fifty. Nothing happens. Day sixty. Nothing happens. The shops are busy. Everybody is getting paid.", (END + 1, 60.99), ALL, None, [], SIL),
 ("Day eighty. Every other person in town is carrying Walter's money.|", (61, 80.99), ALL, None, [], SIL),
 (f"And on day one hundred, that ten dollar basket costs {num(SAVG[-1])}.", None, ALL, chart('Average price of a $10 basket', [(AVG, GOLD, 'Rosa tells'), (SAVG, RED, 'Rosa is quiet')], 0, 40, 30, (0, 10, 20, 30, 40), '${}'.format), []),
 (f"Five hundred dollars of savings used to buy fifty baskets. Now it buys {num(500 / SAVG[-1])}. And not one person ever found out why.|", None, ALL, savings, []),
 (f"In the town where Rosa told the truth, on day one hundred, the basket costs just under ten.", None, ALL, versus, []),
 ("So the truth cost this town a terrible month. The secret would have cost it three quarters of everything it had saved.|", (100, 100.99), ALL, None, []),
 (f"As for Walter, he got away with about {num(LOST // 1000)} thousand dollars of shopping before that till. Every dollar of it was paid by somebody who found out too late.", (1, 50.99), ALL, say(f'${LOST:,}, paid by the town', 540, RED, 110, 1.5), []),
 (f"One last thing. I ran this town a thousand times. In about nine out of ten, Walter walks into the wrong shop, and he's caught.", None, ALL, runs, []),
 ("But in the others, the news reaches him first. He turns off the machine. He goes back to baking bread.", None, ALL, lambda d, p, lt: runs(d, p, lt, min(1, .01 + lt)), []),
 ("And nobody ever finds out it was him.||", None, ALL, last, []),
 ("Go and check your wallet.||", None, ALL, last, []),
]
assert 12 <= LOW - END + 1 and 875 <= ODDS <= 925 and (O['burned'] > 0).sum() in range(880, 900) and 9.5 < AVG[-1] < 10 and 1750 < CALM_B.mean() < 1880
LINES = [f[0] for f in FILM]
A1, A2, A3 = (55, 82.4, 110, 130.8), (51.9, 77.8, 103.8, 130.8), (55, 82.4, 110, 164.8); B1, B2 = (49, 73.4, 98, 116.5), (43.7, 65.4, 87.3, 110)
ST = narrate(LINES, [A1, (55, 82.4, 110, 146.8), A2, A3, B1, B2, A1, A2, B2, A3], 'am_onyx')
DAYS, CAMS = [], []                              # fill the gaps: a line without its own days keeps the last moment
for f in FILM: DAYS.append(f[1] or ((DAYS[-1][1],) * 2 if DAYS else (1, 1))); CAMS.append(f[2])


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
def people(R, day, ph):
    """Everyone's position at phase ph (0 to 1) of a day."""
    shop = SHOPXY[R['shop'][day - 1]]; leg = lambda a: np.clip((ph - a) / .24 * 1.3 - LAG, 0, 1); a, b, c = leg(.02), leg(.36), leg(.7)
    at = np.where((c > 0)[:, None], route(shop, HOME, c), np.where((b > 0)[:, None], route(WORK, shop, b), route(HOME, WORK, a))); return at + JIT, b >= 1
def bill(d, x, y, s, c=RED, serial=True):
    rect(d, x - s, y - s * .43, x + s, y + s * .43, '#DCE8D6', s * .05); d.rounded_rectangle([(x - s * .93) * K, (y - s * .36) * K, (x + s * .93) * K, (y + s * .36) * K], s * .03 * K, outline='#4C7355', width=int(s * .02 * K))
    dot(d, x, y, s * .24, '#4C7355'); text(d, x, y, '10', s * .24, '#DCE8D6', 700, 'mm')
    if serial: text(d, x + s * .86, y - s * .25, 'B 4471 0926', s * .115, c, 700, 'rm')

def camera(n, lt):
    """Glide to this line's view, then push in slowly."""
    b = CAMS[n]; a = CAMS[n - 1] if n else ALL; p = ease(lt / (4 if n == 0 else 2.2)); z = a[2] * (b[2] / a[2]) ** p; return a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, z
def frame(t):
    im, d = canvas(); n = max(0, sum(t >= s for s in ST[:-1]) - 1); lt = t - ST[n]; p = min(1, max(0, lt / (ST[n + 1] - ST[n]))); f = FILM[n]; R = f[5] if len(f) > 5 else O; tell = R is O
    if f[3] and f[3] not in OVER: f[3](d, p, lt); return shrink(im)
    cx, cy, z = camera(n, lt); X = lambda q: (q[0] - cx) * z + 960; Y = lambda q: (q[1] - cy) * z + 540; seen = lambda x, y, m: -m < x < W + m and -m < y < H + m
    x = DAYS[n][0] + (DAYS[n][1] - DAYS[n][0]) * p; day, ph = min(100, int(x)), x % 1
    if abs(DAYS[n][1] - DAYS[n][0]) > 6: ph = .99 if (x % 1) > .5 else ph      # many days in one line: show each evening
    q, paid = people(R, day, ph); hot = np.where(paid, R['fake'][day - 1] > 0, R['fake'][day - 2] > 0 if day > 1 else False) if n >= 4 else np.zeros(N, bool)
    gold = np.where(paid, KNOW[day - 1], KNOW[day - 2]) if tell and day > END else np.zeros(N, bool); gone = tell and x > CAUGHT + .63; hot[0] = not gone
    if gone: q[0] = -999
    for b in blocks:
        x0, y0 = X(block(b)), Y(block(b))
        if x0 > W or y0 > H or x0 + 132 * z < 0 or y0 + 124 * z < 0: continue
        rect(d, x0, y0, x0 + 132 * z, y0 + 124 * z, '#14241C' if b == PARK else '#12161D', 5 * z)
    warm = np.bincount(LIVE, hot, len(HOUSE)) > 0
    for i, h in enumerate(HOUSE):
        x0, y0 = X(h), Y(h)
        if seen(x0, y0, 30 * z): rect(d, x0 - 13 * z, y0 - 20 * z, x0 + 13 * z, y0 + 20 * z, '#3A1A1D' if warm[i] else BLD, 2 * z)
    for h in SHOPXY:
        x0, y0 = X(h), Y(h)
        if seen(x0, y0, 40 * z): rect(d, x0 - 28 * z, y0 - 25 * z, x0 + 28 * z, y0 + 25 * z, SHOP, 3 * z)
    r = 2.6 * z ** .75
    for i in np.lexsort((hot, gold)):
        x0, y0 = X(q[i]), Y(q[i])
        if not seen(x0, y0, 20): continue
        if gold[i]: dot(d, x0, y0, r * 1.5, GOLD); hot[i] and dot(d, x0, y0, r * .9, RED)
        elif hot[i]: dot(d, x0, y0, r * 1.7, '#4A1618'); dot(d, x0, y0, r * 1.15, RED)
        else: dot(d, x0, y0, r, '#8D98A8')
    for i, name in f[4] + ([(0, '')] if n == 0 else []):
        x0, y0 = X(q[i]), Y(q[i]); u = (t * .8) % 1; e = r * 2 + 60 * u; d.ellipse([(x0 - e) * K, (y0 - e) * K, (x0 + e) * K, (y0 + e) * K], outline=mix(BG, INK if i else RED, 1 - u), width=3 * K)
        if name: rect(d, x0 - 115, y0 - 125, x0 + 115, y0 - 50, '#0D1015', 12); text(d, x0, y0 - 88, name, 54, w=700, a='mm')
    if n >= 4:                                                 # counters
        rect(d, 60, 56, 660, 320 if tell and day > END else 262, '#0D1015', 14); text(d, 92, 70, f'DAY {day}', 92, w=700)
        dot(d, 110, 214, 13, RED); text(d, 140, 214, f'{int(hot[1:].sum()):,} carrying his money', 40, a='lm')
        if tell and day > END: dot(d, 110, 274, 13, GOLD); text(d, 140, 274, f'{int(gold.sum()):,} know', 40, a='lm')
        if not tell: rect(d, 1420, 56, 1860, 150, '#0D1015', 14); text(d, 1640, 103, 'Rosa stays quiet', 46, RED, 700, 'mm')
    if f[3]: f[3](d, p, lt)
    return shrink(im)
if __name__ == '__main__':
    print('seed', SEED, 'end', END, 'caught', CAUGHT, 'odds', ODDS, 'low', LOW + 1, TOLD[LOW].round(), 'back', BACK + 1, 'lost', LOST, 'minutes', round(ST[-1] / 60, 2))
    main(frame, ST, 'money-printer.mp4')
