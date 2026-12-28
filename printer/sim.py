"""A town of 1,000 people, cash only. One man prints $10 bills that all carry the same serial number.
Each day: people spend 4% of their bills at a shop near them, shops split the takings among their
25 workers, and shops that get more money than they have goods raise prices.
Shops stock for their usual number of customers, so without the printer prices stay near $10.
Once somebody notices the number, the news travels between co-workers and neighbours. Whoever hears it checks their
purse: half burn their fakes, half try to spend them all at once. A shop turns fakes away on days when the worker on the
till has heard. Anyone who found a fake at home spends half as much real money for 30 days."""
import numpy as np
N, SHOPS, DAYS = 1000, 40, 100
def run(seed, grow=1.07, printing=True, home=None, shop_xy=None, tell=True):
    r = np.random.default_rng(seed)
    home = r.random((N, 2)) if home is None else home; shop_xy = r.random((SHOPS, 2)) if shop_xy is None else shop_xy
    job = r.permutation(np.repeat(np.arange(SHOPS), N // SHOPS)); W = 0
    near = np.argsort(((home[:, None] - shop_xy[None]) ** 2).sum(2), 1)[:, :3]   # everyone's three closest shops
    goods = 2 * np.bincount(near.ravel(), minlength=SHOPS) / 3            # two $10 baskets per usual customer
    real = np.full(N, 50); fake = np.zeros(N, int); ash = 0; price = np.full(SHOPS, 10.)
    out = dict(home=home, shop_xy=shop_xy, job=job, W=W, shop=[], real=[], fake=[], price=[], printed=[], eat=[], know=[]); noticed = None
    q = np.random.default_rng(seed + 10**6); know = np.zeros(N, bool); burned = np.full(N, -999); honest = q.random(N) < .5; caught = heard = None
    pals = np.argsort(((home[:, None] - home[None]) ** 2).sum(2), 1)[:, 1:7]; mates = np.array([np.flatnonzero(job == k) for k in range(SHOPS)])
    for d in range(1, DAYS + 1):
        new = int(round(20 * grow ** (d - 1))) if printing and not caught and not know[W] else 0; fake[W] += new
        s = near[np.arange(N), r.integers(0, 3, N)]
        a, b = r.binomial(real, .04), r.binomial(fake, .04); b[W] = new + r.binomial(fake[W] - new, .04)
        if noticed and tell:
            till = know[mates[np.arange(SHOPS), q.integers(0, N // SHOPS, SHOPS)]]          # has today's cashier heard?
            a = np.where(d - burned < 30, q.binomial(a, .5), a)
            b = np.where(know, fake, b); b[till[s]] = 0
            if till[s[W]] and new and not caught: caught = (d, int(s[W])); ash += fake[W]; fake[W] = 0        # the stack is taken as evidence
        value = (a + b) * 10.; take = np.bincount(s, value, SHOPS); want = take / price; fill = np.minimum(1, goods / np.maximum(want, 1e-9))
        eat = value / price[s] * fill[s]
        real = real - a; fake = fake - b
        for k in range(SHOPS):                # deal the till out to the workers, bill by bill
            w = np.flatnonzero(job == k); m = s == k
            for pile, n in ((real, a[m].sum()), (fake, b[m].sum())): pile[w] += r.multinomial(n, np.full(len(w), 1 / len(w)))
        price = price * (1 + .15 * np.clip(want / np.maximum(goods, 1e-9) - 1, -.5, .5))
        # holding two bills with the same number: a tiny chance per matching pair of looking closely
        pairs = fake * (fake - 1) / 2; pairs[W] = 0
        if noticed is None:
            hit = np.flatnonzero(r.random(N) < 1 - np.exp(-pairs * 2e-5))
            if len(hit): noticed = (d, int(hit[0]))
        if noticed and tell:
            if d == noticed[0]: fresh = np.arange(N) == noticed[1]
            else: fresh = ~know & (q.random(N) < 1 - .97 ** (know[mates[job]].sum(1) + know[pals].sum(1)))
            know |= fresh; burned[fresh & (fake > 0)] = d; heard = d if fresh[W] else heard
            ash += fake[fresh & honest].sum(); fake[fresh & honest] = 0
            fake[know & honest] = 0
        for k, v in dict(know=know, shop=s, real=real, fake=fake, price=price, printed=new, eat=eat).items(): out[k].append(np.copy(v))
        assert real.sum() == N * 50 and (real >= 0).all() and (fake >= 0).all()      # real money is never made or lost
    out.update(noticed=noticed, caught=caught, heard=heard, burned=burned, honest=honest); return {k: np.array(v) if isinstance(v, list) else v for k, v in out.items()}
if __name__ == '__main__':
    base = run(1, printing=False); print('no printer: price d50', base['price'][49].mean().round(2), 'hungry', (base['eat'][45:50].mean(0) < 1).sum())
    for seed in range(8):
        o = run(seed); c = (o['fake'] > 0).sum(1); d, who = o['noticed']; f = lambda n: int(np.argmax(c >= n)) + 1
        print(seed, 'noticed', d, '| carriers d3,5,10,20', c[[2, 4, 9, 19]], '| 100 on', f(100), '500 on', f(500), '| at notice: carriers', c[d-1], 'price', o['price'][d-1].mean().round(1), 'max', o['price'][d-1].max().round(1),
              'hungry', (o['eat'][max(0,d-5):d].mean(0) < 1).sum(), 'printed/day', o['printed'][d-1]*10, 'total', o['printed'][:d].sum()*10, 'fake share', round(o['fake'][d-1].sum()/(o['fake'][d-1].sum()+50000), 2))
