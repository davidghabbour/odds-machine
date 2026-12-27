"""Episode 2: why your friend group is always late. Usage: python make.py ASSET_DIR [stills...]
Model: each friend is on time 80% of the time, otherwise late by an exponential delay averaging 15 minutes, independently."""
import sys, math; sys.path.insert(0, '..')
import studio
studio.BG, studio.INK = '#16213A', '#F6EBD9'
from studio import *
LATE, OK, GHOST = '#F0654A', '#4CB5AE', '#3A4663'
FR = ['#F2A541', '#7FB069', '#4CB5AE', '#C77DFF', '#5DA9E9', '#F0654A', '#FF8FA3', '#F7D154']
LINES = [
 "It's eight o'clock. Dinner was at eight. And somebody, as always, isn't here.",
 "It feels like you have that one friend who's always late. But what if you don't? What if nobody in the group is the problem?",
 "Let's build a very reasonable friend. Four times out of five, they're on time. One time in five, something happens, and they're about fifteen minutes late.",
 "Plan dinner with one friend like that, and they're on time eighty percent of the time. Easy.",
 "Now add a second friend. Both have to be on time, and that's only sixty four percent. With four friends, it's forty one. And with eight, it's down to seventeen.",
 "Nobody got worse. The group just got bigger. Because dinner doesn't start when your average friend arrives. It starts when the last one does.",
 "So let's run it. Ten thousand dinners. Eight friends, all exactly as reliable as each other.",
 "Five times out of six, the table ends up waiting for somebody. On average, an eight o'clock dinner starts at eight seventeen.",
 "So who are they waiting for? Here's who arrived last, across all ten thousand dinners. It's everyone, almost equally. There is no late friend. It's just somebody's turn.",
 "Fine. Get better friends. Make every one of them on time ninety five percent of the time. That's impressive. And one dinner in three still starts late.",
 "What about the classic trick: telling everyone to come fifteen minutes early? Fewer dinners start late. But now your punctual friends sit there even longer. Twenty three minutes, on average.",
 "There's a better fix, and it's free. Don't wait for all eight. Order when six of you are there.",
 "Same eight friends. Same bad luck. But now, dinner starts on time eighty percent of the time. And the average delay drops from seventeen minutes, to about one.",
 "Because waiting for everyone means waiting for the worst luck in the room. Waiting for most people doesn't.",
 "And it's not only dinner. It's group projects, family trips, and meetings. Anything that needs every single person, moves at the speed of whoever got unlucky today.",
 "So next time you're the one running late, relax. Statistically, it was just your turn."]
N = 10000; rng = np.random.default_rng(2)
def dinners(p): return np.where(rng.random((N, 8)) < p, 0, rng.exponential(15, (N, 8)))
D = dinners(.8); LAST = D.max(1); SIX = np.sort(D, 1)[:, 5]; BETTER = dinners(.95).max(1)
WHO = np.bincount(D[LAST > 0].argmax(1), minlength=8); EARLY = np.maximum(D - 15, 0).max(1); WAIT = np.maximum(LAST, 15).mean()
# every number the narration says
assert abs((LAST > 0).mean() - 5/6) < .01 and round(LAST.mean()) == 17 and abs((BETTER > 0).mean() - 1/3) < .01
assert [round(80 * .8**k) for k in (0, 1, 3, 7)] == [80, 64, 41, 17] and WHO.max() / WHO.min() < 1.1
assert (EARLY > 0).mean() < .5 and round(WAIT) == 23 and abs((SIX == 0).mean() - .8) < .01 and round(SIX.mean()) == 1
ST = narrate(LINES, [(130.8, 196, 246.9, 329.6), (110, 164.8, 196, 261.6), (87.3, 174.6, 220, 329.6), (98, 146.8, 174.6, 246.9)])

def person(d, x, y, s, c, mood=1):
    """mood 1 smiles, 0 is bored; colour GHOST with mood None is an empty seat."""
    d.pieslice([(x - s * .62) * K, (y + s * .5) * K, (x + s * .62) * K, (y + s * 1.9) * K], 180, 360, fill=c); dot(d, x, y, s * .46, c)
    if mood is None: return
    for q in (-1, 1): dot(d, x + q * s * .16, y - s * .05, s * .055, studio.BG)
    b = [(x - s * .16) * K, (y + s * .03) * K, (x + s * .16) * K, (y + s * .25) * K]
    if mood: d.arc(b, 20, 160, fill=studio.BG, width=int(s * .05 * K))
    else: line(d, [(x - s * .13, y + s * .18), (x + s * .13, y + s * .18)], studio.BG, s * .05)
def clock(d, x, y, r, m):
    dot(d, x, y, r, INK); dot(d, x, y, r * .9, BG)
    for h in range(12): a = h * math.pi / 6; dot(d, x + r * .74 * math.sin(a), y - r * .74 * math.cos(a), r * .04, INK)
    for a, l, c, w in (((8 + m / 60) * math.pi / 6, .42, INK, .08), (m * math.pi / 30, .64, LATE, .055)): line(d, [(x, y), (x + r * l * math.sin(a), y - r * l * math.cos(a))], c, r * w)
    dot(d, x, y, r * .07, LATE)
def table(d, seat, mood=lambda i: 1, food=0):
    """seat(i): 0 empty to 1 seated."""
    for i in range(8):
        x = 302 + i * 188; person(d, x, 640, 130, GHOST, None)
        if seat(i) > 0: person(d, x, 640 - 60 * (1 - ease(seat(i))), 130, mix(GHOST, FR[i], seat(i)), mood(i))
    rect(d, 170, 775, 1750, 835, '#B9774A', 18); rect(d, 260, 835, 300, 1000, '#8C5735'); rect(d, 1620, 835, 1660, 1000, '#8C5735')
    for i in range(8):
        x = 302 + i * 188; d.ellipse([(x - 52) * K, 758 * K, (x + 52) * K, 786 * K], fill=INK)
        if food and seat(i) > 0: r = 34 * ease(food); d.pieslice([(x - r) * K, (770 - r) * K, (x + r) * K, (770 + r) * K], 180, 360, fill='#E9B44C')
def mosaic(d, start, k):
    """All dinners as a 100 by 100 mosaic, in the order they were run."""
    side = 8.6
    for i in range(int(k)): x, y = 130 + i % 100 * side, 110 + i // 100 * side; d.rectangle([x * K, y * K, (x + 6.6) * K, (y + 6.6) * K], fill=LATE if start[i] > 0 else OK)
def bar(d, x, base, h, w, c, label, p=1):
    if p > 0: rect(d, x - w/2, base - max(6, h * ease(p)), x + w/2, base, c, 8); text(d, x, base - h * ease(p) - 14, label, 48, w=700, a='mb', p=p)
EVE = [0, 0, 0, 0, 0, 22, 0, 9]                       # the example evening, minutes late
def timeline(d, k, rule):
    """k: minutes past eight so far. rule: how many people dinner waits for."""
    X = lambda m: 330 + m * 50; stop = sorted(EVE)[rule - 1]
    line(d, [(X(0), 900), (X(25), 900)], GHOST, 5)
    for m in range(0, 26, 5): line(d, [(X(m), 890), (X(m), 912)], INK, 3); text(d, X(m), 928, f'8:{m:02}', 36, a='ma')
    for i, m in enumerate(EVE):
        y = 235 + i * 80
        if k >= 0: line(d, [(X(0), y), (X(max(.02, min(k, m))), y)], mix(BG, LATE, .75), 9); person(d, X(min(k, m)) + (0 if m else -34), y - 14, 46, FR[i], 1)
    if k >= stop: line(d, [(X(stop) + 30, 180), (X(stop) + 30, 890)], '#E9B44C', 6); text(d, X(stop) + 30, 165, 'dinner starts', 42, '#E9B44C', 700, 'mb')
INK, BG = studio.INK, studio.BG
def frame(t):
    im, d = canvas()
    n = max(0, sum(t >= s for s in ST[:-1]) - 1); lt = t - ST[n]; L = ST[n + 1] - ST[n]; p = min(1, max(0, lt / L))
    IN = lambda at, dur=.4: min(1, max(0, (p - at) * L / dur))
    if n == 0:
        table(d, lambda i: 0 if i == 5 else min(1, max(0, (t - i * .12) / .4)), lambda i: int(p < .6)); m = 12 * ease((p - .35) / .65)
        clock(d, 960, 285, 170, m); text(d, 1180, 285, f'8:{int(m):02}', 110, w=700, a='lm')
    elif n == 1:
        table(d, lambda i: 0 if i == 5 and p < .5 else 1, lambda i: int(p > .5))
        if p < .45: text(d, 1242, 470, 'that friend?', 50, LATE, 700, 'mb', IN(.1)); line(d, [(1242, 490), (1242, 560)], LATE, 6)
        text(d, 960, 230, 'What if nobody is the problem?', 84, w=700, a='ma', p=IN(.6))
    elif n == 2:
        person(d, 450, 370, 330, FR[4]); text(d, 960, 170, 'One reasonable friend', 72, w=700)
        for i in range(5):
            g = IN(.25 + i * .05) if i < 4 else IN(.58)
            if g > 0: person(d, 1010 + i * 165, 440, 100 * ease(g), OK if i < 4 else LATE, int(i < 4))
        text(d, 960, 660, 'On time 4 times out of 5', 54, OK, p=IN(.35)); text(d, 960, 745, 'Otherwise, about 15 minutes late', 54, LATE, p=IN(.65))
        text(d, 960, 900, 'Assumes friends run late independently', 34, mix(GHOST, INK, .5), p=IN(.7))
    elif n == 3:
        person(d, 620, 390, 330, FR[0]); text(d, 1000, 400, f'{80 * ease(p / .45):.0f}%', 260, OK, 700, 'lm'); text(d, 1010, 590, 'chance of starting on time', 54, p=IN(.4))
    elif n == 4:
        text(d, 960, 90, 'Chance that everyone is on time', 64, w=700, a='ma'); at = [0, .1, .42, .48, .66, .71, .76, .81]
        for i in range(8):
            x = 302 + i * 188; g = IN(at[i]) if i else 1
            if g > 0: bar(d, x, 760, 660 * .8**(i + 1), 110, mix(OK, LATE, i / 7), f'{.8**(i + 1):.0%}', g); person(d, x, 830, 88 * ease(g), FR[i])
        text(d, 960, 1010, 'friends invited: ' + str(sum(p >= a for a in at)), 42, a='ma')
    elif n == 5: timeline(d, (p - .3) / .55 * 22 if p > .3 else 0, 8); text(d, 330, 60, 'Dinner starts when the last one arrives', 54, w=700, p=IN(.55))
    elif n in (6, 7):
        k = N * min(1, max(0, (t - ST[6] - 1) / (ST[7] - ST[6] + .5))) ** 2; mosaic(d, LAST, k); k = max(1, int(k))
        text(d, 1100, 130, f'{k:,}', 120, w=700); text(d, 1105, 270, 'dinners', 48)
        rect(d, 1105, 402, 1141, 438, LATE, 5); text(d, 1165, 420, f'started late: {(LAST[:k] > 0).mean():.0%}', 58, a='lm', w=700); rect(d, 1105, 492, 1141, 528, OK, 5); text(d, 1165, 510, 'started on time', 50, a='lm')
        if n == 7: text(d, 1105, 660, 'average start', 48, p=IN(.55)); text(d, 1100, 720, f'8:{LAST.mean():.0f}', 190, LATE, 700, p=IN(.7))
    elif n == 8:
        text(d, 960, 90, 'Who arrived last?', 72, w=700, a='ma')
        for i, v in enumerate(WHO): x = 302 + i * 188; bar(d, x, 760, v * .45, 120, FR[i], f'{v:,}', min(1, max(0, (p - .2 - i * .025) * L / .6))); person(d, x, 830, 88, FR[i])
        text(d, 960, 1010, f'dinners that started late: {(LAST > 0).sum():,}', 40, a='ma', p=IN(.45))
    elif n == 9:
        text(d, 960, 90, 'Dinners that start late', 64, w=700, a='ma')
        bar(d, 660, 820, 640 * (LAST > 0).mean(), 300, LATE, f'{(LAST > 0).mean():.0%}'); text(d, 660, 850, 'each friend on time\n80% of the time', 44, a='ma')
        bar(d, 1260, 820, 640 * (BETTER > 0).mean(), 300, '#E9B44C', f'{(BETTER > 0).mean():.0%}', IN(.7)); text(d, 1260, 850, 'each friend on time\n95% of the time', 44, a='ma', p=IN(.2))
    elif n == 10:
        for x, h, vals, at in ((190, 'Dinners that start late', [((LAST > 0).mean(), '{:.0%}'), ((EARLY > 0).mean(), '{:.0%}')], .4), (1070, "Punctual friend's wait", [(LAST.mean() / 30, '{:.0f} min'), (WAIT / 30, '{:.0f} min')], .7)):
            text(d, x + 330, 100, h, 52, w=700, a='ma')
            for j, (v, f) in enumerate(vals): bar(d, x + 170 + j * 320, 840, 620 * v, 210, '#E9B44C' if j else GHOST, f.format(v if '%' in f else v * 30), IN(at) if j else 1); text(d, x + 170 + j * 320, 870, ['"Come at 8:00"', '"Come at 7:45"'][j], 40, a='ma')
    elif n == 11:
        table(d, lambda i: 0 if EVE[i] else 1, food=IN(.72, .6)); text(d, 960, 190, "Don't wait for all 8.", 90, w=700, a='ma', p=IN(.32)); text(d, 960, 330, 'Order at 6.', 110, '#E9B44C', 700, 'ma', IN(.68))
    elif n == 12:
        mosaic(d, np.where(np.arange(N) < N * ease((p - .15) / .3), SIX, LAST), N); text(d, 1105, 130, 'Order when 6 are here', 60, w=700)
        text(d, 1100, 260, f'{(SIX == 0).mean():.0%}', 210, OK, 700, p=IN(.45)); text(d, 1105, 500, 'start on time', 50, p=IN(.45))
        text(d, 1105, 660, 'average delay', 48, p=IN(.68)); text(d, 1100, 730, f'{LAST.mean():.0f} min', 80, mix(GHOST, INK, .5), 700, p=IN(.7)); text(d, 1100, 830, f'{SIX.mean():.0f} min', 130, OK, 700, p=IN(.88))
    elif n == 13: timeline(d, 25, 8 if p < .6 else 6); text(d, 330, 50, 'Waiting for all 8' if p < .6 else 'Waiting for 6', 54, w=700)
    elif n == 14:
        for i, (s, at) in enumerate([('Group projects', .17), ('Family trips', .27), ('Meetings', .36)]): text(d, 200, 170 + i * 130, s, 100, FR[i * 2], 700, p=IN(at))
        g = p * 6
        for i in range(8): x = 250 + i * 150 + (0 if i == 0 else 240) + 14 * math.sin(g * 3 + i); person(d, x, 790, 110, FR[i], int(i > 0))
        line(d, [(320, 860), (560, 860)], INK, 5); text(d, 200, 640, 'everyone moves at the speed of the unluckiest', 46, p=IN(.6))
    else:
        table(d, lambda i: 1 if i != 5 else IN(.12, .6), food=1); text(d, 960, 190, 'It was just your turn.', 110, w=700, a='ma', p=IN(.5)); text(d, 960, 370, 'What should we simulate next?', 46, '#E9B44C', a='ma', p=IN(.72))
    return shrink(im)
if __name__ == '__main__': main(frame, ST, 'always-late.mp4')
