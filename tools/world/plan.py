# Step 1 of the map compiler: reads roads.txt, follows the drawn strokes and returns smooth centre lines in metres.
import numpy as np, heapq, math, os, json
PX = 5.0; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
W = lambda p: ((p[0] - 735) * PX, (p[1] - 728) * PX)
COL = {'small': 1, 'main': 2, 'highway': 3, 'autobahn': 4, 'rail': 5}
SMOOTH = {'autobahn': 170, 'highway': 95, 'main': 34, 'small': 13, 'rail': 80}          # metres: how far a wobble of the pen is evened out
class Road:
    def __init__(s, kind, name, pts, loop=False, dead=False, late=False): s.kind, s.name, s.p, s.loop, s.dead, s.late = kind, name, np.asarray(pts, float), loop, dead, late
def resample(p, step, loop=False):
    p = np.asarray(p, float); q = np.vstack([p, p[:1]]) if loop else p; L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0)[:, :2].T))]); n = max(2, int(round(L[-1] / step)))
    s = np.linspace(0, L[-1], n + 1); s = s[:-1] if loop else s; return np.stack([np.interp(s, L, q[:, i]) for i in range(q.shape[1])], 1)
def smooth(p, sigma, step, loop):                                                          # Gaussian along the line, ends stay where they are
    n = len(p); r = int(3 * sigma / step) + 1; k = np.exp(-.5 * (np.arange(-r, r + 1) * step / sigma) ** 2); k /= k.sum()
    if loop: q = p[np.arange(-r, n + r) % n]
    else: q = np.vstack([2 * p[0] - p[np.minimum(np.arange(r, 0, -1), n - 1)], p, 2 * p[-1] - p[np.maximum(n - 1 - np.arange(1, r + 1), 0)]])
    return np.stack([np.convolve(q[:, i], k, 'valid') for i in range(p.shape[1])], 1)
def follow(cost, a, b):                                                                    # cheapest pixel path from a to b
    a = (int(round(a[1])), int(round(a[0]))); b = (int(round(b[1])), int(round(b[0]))); m = 45; y0, y1, x0, x1 = min(a[0], b[0]) - m, max(a[0], b[0]) + m, min(a[1], b[1]) - m, max(a[1], b[1]) + m
    D = {a: 0.}; P = {}; h = [(0., a)]
    while h:
        d, c = heapq.heappop(h)
        if c == b: break
        if d > D[c]: continue
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                n = (c[0] + dy, c[1] + dx)
                if (dy or dx) and y0 <= n[0] <= y1 and x0 <= n[1] <= x1:
                    e = d + (1.414 if dy and dx else 1) * cost[n]
                    if e < D.get(n, 1e18): D[n] = e; P[n] = c; heapq.heappush(h, (e, n))
    o = [b]
    while o[-1] != a: o.append(P[o[-1]])
    return [(x, y) for y, x in reversed(o)]
def load():                                        # kept in build/ until the plan, the strokes or this file change
    import pickle; src = [os.path.join(HERE, n) for n in ('roads.txt', 'strokes.npy', 'plan.py')]; c = os.path.join(ROOT, 'build', 'plan.pickle')
    if os.path.exists(c) and os.path.getmtime(c) > max(map(os.path.getmtime, src)): return pickle.load(open(c, 'rb'))
    r = trace(); pickle.dump(r, open(c, 'wb')); return r
def trace():
    cl = np.load(os.path.join(HERE, 'strokes.npy')); cost = {}
    for k in range(1, 6):
        d = np.where(cl == k, 0, 99).astype(float)
        for _ in range(12): 
            for ax in (0, 1): d = np.minimum(d, np.minimum(np.roll(d, 1, ax), np.roll(d, -1, ax)) + 1)
        cost[k] = 1 + np.minimum(d, 7) * .9
    roads, rings = [], []
    for ln in open(os.path.join(HERE, 'roads.txt')):
        t = ln.split('#')[0].split()
        if not t: continue
        kind = t.pop(0); opt = t.pop(0) if t[0][0] == '[' else ''; name = t.pop(0).replace('-', ' ')
        if kind == 'ring': rings.append((name, *W(tuple(map(float, t[0].split(',')))), float(t[1]))); continue
        pts = [(q[0] == '!', tuple(map(float, q.lstrip('!').split(',')))) for q in t]; loop = 'loop' in opt; out = []
        snap = lambda p: p
        c = cl == COL[kind]; ys, xs = np.nonzero(c)
        def near(p):
            d = (xs - p[0]) ** 2 + (ys - p[1]) ** 2; i = int(d.argmin()); return (float(xs[i]), float(ys[i])) if d[i] < 14 ** 2 else p
        P = [(f, p if f or i in (0, len(pts) - 1) and not loop else near(p)) for i, (f, p) in enumerate(pts)]
        if loop: P.append((False, P[0][1]))
        out = [P[0][1]]
        for (f0, a), (f1, b) in zip(P, P[1:]): out += [b] if f1 or f0 and math.dist(a, b) < 3 else follow(cost[COL[kind]], a, b)[1:]
        if loop: out.pop()
        p = np.array([W(q) for q in out]); p = resample(p, 4, loop); p = smooth(p, SMOOTH[kind], 4, loop); roads.append(Road(kind, name, p, loop, 'dead' in opt, 'late' in opt))
    return roads, rings
