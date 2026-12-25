# Step 3 of the map compiler: the land, and the height of every road on it (bridges, tunnels, ramps, level crossings).
import numpy as np, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import biome
from biome import CITY, MODERN, SUBURB, COAST, NATURE, TRAD, HILLS, ALPS, SEA
from net import HW, LANE, RH, GRADE, Road, project, crossings, cum, length, at
from plan import resample, smooth, W
HALF = 3584.; SEA_Y = -2.6; LAKE_Y = 9.; CELL = 4; N = int(2 * HALF / CELL) + 1        # 1793 x 1793 heights
KIND = ['autobahn', 'highway', 'main', 'small', 'ramp', 'ring', 'rail', 'river']; KI = {k: i for i, k in enumerate(KIND)}
HWK = np.array([HW['autobahn'], HW['highway'], HW['main'], HW['small'], RH, HW['ring'], HW['rail'], 8.])
STEEP = np.array([.055, .065, .09, .14, .085, .02, .035, 9.]); BEND = np.array([1 / 2500, 1 / 1500, 1 / 420, 1 / 120, 1 / 320, 1 / 900, 1 / 3000, 9.]); MOVE = np.array([.3, .4, .7, 1, 1, .7, .2, .15]); ALONG = np.array([220., 160, 60, 24, 40, 40, 250, 60])
def blur(a, s):                                   # Gaussian of sigma s cells; three box passes, so it stays quick for wide ones
    if s > 6:
        r = max(1, int(round(math.sqrt(s * s * 4 + 1) / 2 - .5)))
        for _ in range(3):
            for ax in (0, 1):
                b = np.concatenate([np.repeat(np.take(a, [0], ax), r + 1, ax), a, np.repeat(np.take(a, [-1], ax), r, ax)], ax).cumsum(ax, dtype=np.float64); n = a.shape[ax]; a = (np.take(b, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(b, range(0, n), ax)) / (2 * r + 1)
        return a
    r = int(3 * s) + 1; k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum()
    for ax in (0, 1):
        b = np.concatenate([np.repeat(np.take(a, [0], ax), r, ax), a, np.repeat(np.take(a, [-1], ax), r, ax)], ax); n = a.shape[ax]; a = sum(k[i] * np.take(b, range(i, i + n), ax) for i in range(2 * r + 1))
    return a
def away(m, n):                                   # distance in cells from the true cells of m, up to n
    d = np.where(m, 0., n)
    for _ in range(int(n)):
        e = np.pad(d, 1, 'edge'); d = np.minimum(d, np.minimum(np.minimum(np.minimum(e[2:, 1:-1], e[:-2, 1:-1]), np.minimum(e[1:-1, 2:], e[1:-1, :-2])) + 1, np.minimum(np.minimum(e[2:, 2:], e[:-2, :-2]), np.minimum(e[2:, :-2], e[:-2, 2:])) + 1.414))
    return d
def bilinear(g, x, z, c):                         # sample of a grid whose first point is at -HALF
    u = np.clip((np.asarray(x) + HALF) / c, 0, g.shape[1] - 1.001); v = np.clip((np.asarray(z) + HALF) / c, 0, g.shape[0] - 1.001); i = u.astype(int); j = v.astype(int); u = u - i; v = v - j
    return (g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v
def noise(n, cell, wave, rng):                    # smooth noise in -1..1 on an n x n grid
    m = int(n * cell / wave) + 4; g = rng.random((m, m)) * 2 - 1; t = np.arange(n) * cell / wave; i = t.astype(int); f = t - i; w = [(1 - f) ** 3 / 6, (3 * f ** 3 - 6 * f ** 2 + 4) / 6, (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) / 6, f ** 3 / 6]
    a = sum(w[k][:, None] * g[i + k] for k in range(4)); return sum(w[k][None, :] * a[:, i + k] for k in range(4)) * 1.8
def regions():                                    # region number on the 16 m grid, with the edges of the map closed by ridges
    a = -HALF + np.arange(449) * 16.; X, Z = np.meshgrid(a, a); rng = np.random.default_rng(3); q = [noise(449, 16, w, rng) for w in (420, 420, 150, 150, 64, 64)]; b = biome.ids(X + 70 * q[0] + 26 * q[2], Z + 70 * q[1] + 26 * q[3]); fx, fz = X + 24 * q[2] + 12 * q[4], Z + 24 * q[3] + 12 * q[5]; sea = biome.ids(fx, fz) == SEA; lk = biome.lake(fx, fz)
    b[sea] = SEA; b[(b == SEA) & ~sea] = COAST; land = ~sea; gap = (b == ALPS) & land & (Z > -1960) & (Z < 3000) & (X < 2100)
    for _ in range(40):                           # slivers between two regions of the sketch belong to a neighbour
        if not gap.any(): break
        for ax, d in ((0, 1), (1, 1), (0, -1), (1, -1)): q_ = np.roll(b, d, ax); k = gap & ~np.roll(gap, d, ax) & (q_ != SEA) & (q_ != ALPS); b[k] = q_[k]; gap &= ~k
    b[land & ((Z > 3200 + 110 * q[0]) | (Z < -3170 + 60 * q[1]))] = ALPS; return X, Z, b, lk
# ground made in the sea: x0, z0, x1, z1, height; the airport and the container port (src/places.cpp builds on them)
PADS = [(-2560, 480, -1640, 1540, 4.2), (-2060, 2580, -1580, 3080, 4.2)]
def land():                                       # the land before any road: heights on the 4 m grid
    X, Z, b, lk = regions(); rng = np.random.default_rng(11); T = np.array([18., 18, 17, 6, 88, 84, 76, 330, -14]); A = np.array([.4, 1.6, 3.5, 1.5, 24, 24, 26, 95, 1.])
    t = T[b]; amp = A[b]; west = (b == NATURE) & (X < 0) & (Z > -1700); t[west] = 24; amp[west] = 9; south = (b == ALPS) & (Z > 2600); t[south] = 210; amp[south] = 40; se = (b == HILLS) & (Z > 0); t[se] = 105; amp[se] = 30
    nw = (b == ALPS) & (X < -900); t[nw] = 170; amp[nw] = 40
    d = away(b == SEA, 60) * 16; s = blur(t * (b != SEA), 9.); amp = blur(amp, 7.)
    near = lambda x: x * x * (3 - 2 * x); s = np.minimum(s, 1.6 + d * .055 + np.maximum(d - 120, 0) * .5); s = blur(s, 1.6)
    n1 = noise(449, 16, 620, rng); n2 = noise(449, 16, 300, rng); n3 = noise(449, 16, 140, rng); rid = 1 - 2 * np.abs(noise(449, 16, 900, rng)); rid2 = 1 - 2 * np.abs(noise(449, 16, 380, rng)); wild = np.clip((amp - 40) / 50, 0, 1)
    hills = blur(np.array([19., 14, 7, 0, 0, 0, 0, 0, 0])[b], 8.) * (.8 * noise(449, 16, 290, np.random.default_rng(23)) + .35 * noise(449, 16, 170, np.random.default_rng(29)))   # the towns lie on low hills, so their streets climb and fall
    calm = np.clip((np.hypot(X + 765, Z + 413) - 200) / 300, 0, 1)   # a tight interchange keeps the low, level ground it was laid out for
    h = s - 2.5 * (1 - calm) + hills * calm * near(np.clip((d - 60) / 300, 0, 1)) + amp * near(np.clip(d / 260, 0, 1)) * ((.62 * n1 + .34 * n2 + .13 * n3) * (1 - wild) + (.75 * rid + .4 * rid2 + .16 * n3) * wild); h = np.where(b == SEA, SEA_Y - .4 - np.minimum(away(b != SEA, 60) * 16 * .06, 15), np.maximum(h, 1.2)); h = blur(h, 1.1)
    ld = away(~lk, 30) * 16; lo = away(lk, 30) * 16; shore = LAKE_Y + 1.4 + lo * .035; k = near(np.clip(1 - lo / 330, 0, 1)); h = h * (1 - k) + np.minimum(h, shore + lo * .1) * k; k = near(np.clip(1 - lo / 90, 0, 1)); h = h * (1 - k) + shore * k; h = np.where(lk, LAKE_Y + .8 - np.minimum(ld * .09, 8), h); h = blur(h, .7)
    a = -HALF + np.arange(N) * 4.; XX, ZZ = np.meshgrid(a, a); H = cubic(h); rough = bilinear(amp, XX, ZZ, 16.); H += rough * near(np.clip(bilinear(d, XX, ZZ, 16.) / 200, 0, 1)) * (.05 * noise(N, 4, 62, rng) + .025 * noise(N, 4, 27, rng)) * np.where(bilinear(lo, XX, ZZ, 16.) < 30, 0, 1)
    for x0, z0, x1, z1, y in PADS: H[(XX >= x0) & (XX <= x1) & (ZZ >= z0) & (ZZ <= z1)] = y; b[(X >= x0) & (X <= x1) & (Z >= z0) & (Z <= z1)] = MODERN
    return H.astype(np.float32), b, amp
def cubic(h):                                     # 16 m grid to 4 m, B-spline, so slopes have no facets
    n = h.shape[0]; t = np.arange(N) / 4.; i = np.minimum(t.astype(int), n - 2); f = t - i; g = np.pad(h, 1, 'edge'); w = [(1 - f) ** 3 / 6, (3 * f ** 3 - 6 * f ** 2 + 4) / 6, (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) / 6, f ** 3 / 6]; g = np.pad(g, ((0, 1), (0, 1)), 'edge')
    a = sum(w[k][:, None] * g[i + k] for k in range(4)); return sum(w[k][None, :] * a[:, i + k] for k in range(4))
def lean(H, o, roads):                            # the wide shape of the land gives way to the lanes and streets that cross it
    k = np.isin(o['K'], [KI[n] for n in ('main', 'small', 'ring', 'ramp')]) & ~o['over'] & ~o['under'] & (level_of(roads)[o['R']] == 0) & ~biome.lake(*o['P'].T); P, y = o['P'][k], o['y'][k]; H = H.astype(float)
    for sig in (34, 15, 7):
        i = np.clip(np.round((P + HALF) / 4).astype(int), 1, N - 2); w = np.zeros(N * N); v = np.zeros(N * N); g = bilinear(H, P[:, 0], P[:, 1], 4.); c = i[:, 1] * N + i[:, 0]; np.add.at(w, c, 1); np.add.at(v, c, y - g); w = blur(w.reshape(N, N), sig); v = blur(v.reshape(N, N), sig); full = 8 / 4 * sig * 2.507 ; H += v / np.maximum(w, 1e-7) * np.clip(w * full * 1.6, 0, 1)
    return H.astype(np.float32)
def ridges(H, o, roads, log=print):               # spurs of the mountains that motorways and the railway pass in tunnels
    P, R, K, y, z = o['P'], o['R'], o['K'], o['y'], o['zone']; H = H.astype(float); c = np.floor(P / 32).astype(int); cells = {}; km = 0; tops = np.full(N * N, -1e9)
    for i, q in enumerate(c): cells.setdefault((q[0], q[1]), []).append(i)
    def clear(i, rad):
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                for j in cells.get((c[i, 0] + dx, c[i, 1] + dz), ()):
                    if R[j] != R[i] and np.hypot(*(P[i] - P[j])) < rad + HWK[K[j]]: return False
        return True
    for k, r in enumerate(roads):
        if r.kind not in ('autobahn', 'highway', 'rail'): continue
        a, b = o['start'][k], o['start'][k + 1]; m = np.array([z[i] in (NATURE, TRAD, HILLS, ALPS) and y[i] > 14 and clear(i, 78) for i in range(a, b)] + [False]); s0 = None
        for i, v in enumerate(m):
            if v and s0 is None: s0 = i
            if not v and s0 is not None:
                n = i - s0; at_ = s0 + 7
                while at_ + 24 < i - 5:           # tunnels of up to 340 m with open stretches between them
                    e = min(at_ + 42, i - 6); km += (e - at_) * 8; q = np.arange(a + at_, a + e); t = np.linspace(0, 1, len(q)); hgt = 13 + 17 * np.sin(np.pi * t) ** .6
                    for j, h in zip(q, hgt):
                        ci, cj = int((P[j, 0] + HALF) / 4), int((P[j, 1] + HALF) / 4); w = 34; i0, i1, j0, j1 = max(ci - w, 0), min(ci + w + 1, N), max(cj - w, 0), min(cj + w + 1, N); xx, zz = np.meshgrid(np.arange(i0, i1) - ci, np.arange(j0, j1) - cj); d = np.hypot(xx, zz) * 4; f = np.where(d < 22, 1, np.exp(-((d - 22) / 50) ** 2)); G = H[j0:j1, i0:i1]; np.maximum(G, G * (1 - f) + np.maximum(G, y[j] + h) * f, out=G)
                    at_ = e + 34
                s0 = None
    log('tunnel ridges over', km, 'm'); return H.astype(np.float32)
def erode(H, m, steps=260):                       # rain runs down the high mountains on an 8 m grid and cuts branching gullies where m says it may
    h = H[::2, ::2].astype(np.float32); M = m[::2, ::2].astype(np.float32); rows, cols = np.nonzero(M > .01)
    if not len(rows): return H
    D = [(0, 1, 1.), (0, -1, 1.), (1, 0, 1.), (-1, 0, 1.), (1, 1, .7071), (1, -1, .7071), (-1, 1, .7071), (-1, -1, .7071)]; h0 = h.copy(); rng = np.random.default_rng(5); h += M * rng.normal(0, .9, h.shape).astype(np.float32); w = np.ones_like(h); n = len(h); sl = lambda d: (slice(max(0, d), n + min(0, d)), slice(max(0, -d), n + min(0, -d)))
    for k in range(steps):
        drop = []; tot = np.full_like(h, 1e-6); top = np.zeros_like(h)
        for dz, dx, r in D:
            (za, zb), (xa, xb) = sl(-dz), sl(-dx); d = np.zeros_like(h); d[za, xa] = np.maximum(h[za, xa] - h[zb, xb], 0) * r / 8; top = np.maximum(top, d); d = d ** 3; tot += d; drop.append(d)
        nw = np.ones_like(h)
        for (dz, dx, r), d in zip(D, drop): (za, zb), (xa, xb) = sl(-dz), sl(-dx); nw[zb, xb] += (w * d / tot)[za, xa]
        w = .5 * w + .5 * np.minimum(nw, 4000); h -= M * np.minimum(.062 * np.sqrt(w) * np.minimum(top, 1.3), .42)
        if k % 4 == 0:                             # loose ground slides where it would stand steeper than rock can
            e = np.pad(h, 1, 'edge'); mean = (e[2:, 1:-1] + e[:-2, 1:-1] + e[1:-1, 2:] + e[1:-1, :-2]) / 4; h += M * np.where(top > 1.7, .30, .006) * (mean - h)
    a = -HALF + np.arange(N) * 4.; XX, ZZ = np.meshgrid(a, a); return H + bilinear(h - h0, XX, ZZ, 8.)
def peaks(H, b, F):                               # sharp summits and gullies in the high mountains, wherever no road runs
    road = np.zeros((449, 449), bool)
    for f in F: q = np.clip(np.round((f['p'][:, [0, 2]] + HALF) / 16).astype(int), 0, 448); road[q[:, 1], q[:, 0]] = True
    near = lambda x: x * x * (3 - 2 * x); d = blur(away(road, 24) * 16, 1.); m = blur((b == ALPS).astype(float), 3.) ** 1.5 * near(np.clip((d - 45) / 190, 0, 1)); a = -HALF + np.arange(N) * 4.; XX, ZZ = np.meshgrid(a, a); rng = np.random.default_rng(29); m = bilinear(m, XX, ZZ, 16.)
    wx, wz = noise(N, 4, 210, rng) * 9, noise(N, 4, 210, rng) * 9; pick = lambda g: g[np.clip(np.arange(N)[:, None] + wz.astype(int), 0, N - 1), np.clip(np.arange(N)[None, :] + wx.astype(int), 0, N - 1)]; r = [np.clip(1 - np.abs(noise(N, 4, w, rng)), 0, 1) for w in (520, 230, 105, 48)]
    up = 118 * pick(r[0]) ** 2.2 + pick(r[0]) * (52 * pick(r[1]) ** 2 + 24 * r[2] ** 2 + 9 * r[3] ** 1.5) - 42; H = erode(H + m * blur(up, .8), m); over = H - 380; return np.where(over > 0, 380 + 85 * np.tanh(over / 85), H).astype(np.float32)
def rivers():
    out = []
    for name, px in (('Shirakawa', [(985, 142), (1000, 205), (962, 262), (930, 310), (893, 338), (812, 352), (770, 356), (700, 352), (652, 352)]), ('Shirakawa Lower', [(568, 590), (520, 600), (470, 626), (430, 640), (392, 690)])):
        p = smooth(resample(np.array([W(q) for q in px]), 4), 60, 4, False); t = np.gradient(p, axis=0); t /= np.hypot(*t.T)[:, None]; u = np.arange(len(p)) * 4.; e = np.minimum(1, np.minimum(u, u[-1] - u) / 150); p = p + np.stack([t[:, 1], -t[:, 0]], 1) * (e * (26 * np.sin(u / 74) + 13 * np.sin(u / 31 + 2)))[:, None]; r = Road('river', name, resample(p, 4)); r.end = [None, None]; out.append(r)
    return out
def near_pairs(P, H, R, cell=32.):                # all pairs of nodes of different roads that overlap sideways
    c = np.floor(P / cell).astype(np.int64) + 4000; key = c[:, 0] * 10000 + c[:, 1]; o = np.argsort(key, kind='stable'); K = key[o]; I, J = [], []
    for dx, dz in ((0, 0), (1, -1), (1, 0), (1, 1), (0, 1)):
        q = key + dx * 10000 + dz; a = np.searchsorted(K, q, 'left'); b = np.searchsorted(K, q, 'right'); n = b - a; i = np.repeat(np.arange(len(P)), n); j = o[np.repeat(a, n) + np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)]
        k = (R[i] != R[j]) & ((i < j) if dx == dz == 0 else True); i, j = i[k], j[k]; k = np.hypot(*(P[i] - P[j]).T) < H[i] + H[j] + .8; I.append(i[k]); J.append(j[k])
    I, J = np.concatenate(I), np.concatenate(J); s = R[I] > R[J]; I[s], J[s] = J[s], I[s].copy(); return I, J
def level_of(roads): return np.array([getattr(r, 'level', 0) for r in roads])
DEEP = 10.6                                        # how far a road tunnel in town lies below the streets
def solve(roads, H0, b16, log=print, quick=False):
    ST = 8.; P, R, S, K, start, first, loops = [], [], [], [], [], 0, []
    for k, r in enumerate(roads):
        L = length(r); n = max(3, int(round(L / ST)) + (0 if r.loop else 1)); s = np.arange(n) * (L / n if r.loop else L / (n - 1)); C = cum(r); q = np.vstack([r.p, r.p[:1]]) if r.loop else r.p
        P.append(np.stack([np.interp(s, C, q[:, i]) for i in (0, 1)], 1)); R.append(np.full(n, k)); S.append(s); K.append(np.full(n, KI[r.kind])); start.append(first); first += n
    P, R, S, K = map(np.concatenate, (P, R, S, K)); start = np.array(start + [first]); M = len(P); nxt = np.arange(M) + 1; prv = np.arange(M) - 1; e = np.ones(M, bool); f = np.ones(M, bool)
    for k, r in enumerate(roads):
        a, z = start[k], start[k + 1] - 1
        if r.loop: nxt[z] = a; prv[a] = z
        else: nxt[z] = z; prv[a] = a; e[z] = False; f[z] = f[a] = False
    ds = np.hypot(*(P - P[nxt]).T); zone = b16[np.clip(((P[:, 1] + HALF) / 16 + .5).astype(int), 0, 448), np.clip(((P[:, 0] + HALF) / 16 + .5).astype(int), 0, 448)]; town = np.isin(zone, (CITY, MODERN)); g = bilinear(H0, P[:, 0], P[:, 1], 4.); fl = np.where(biome.lake(*P.T), LAKE_Y + np.where(K <= 1, 4.6, 2.9), SEA_Y + 3.2); y0 = np.maximum(g, fl); fl[K == KI['river']] = -99 # nothing dips into the water
    dual = K <= 1; lift = np.where(town & dual, 8.2, 0) + np.where((zone == CITY) & (K == KI['rail']), 7.6, 0); index = {id(r): k for k, r in enumerate(roads)}
    for k, r in enumerate(roads):                 # follow the land as closely as the kind of road does
        sl = slice(start[k], start[k + 1]); y = (y0 + lift)[sl]
        y0[sl] = y if r.kind == 'river' else smooth(np.stack([y, y], 1), min(ALONG[KI[r.kind]], length(r) / 5), ST, r.loop)[:, 0]
        if getattr(r, 'level', 0):                 # up onto its bridge, or down into its tunnel, over the first 130 m
            e_ = np.minimum(S[sl], S[sl][-1] - S[sl]); y0[sl] += (7.2 if r.level > 0 else -DEEP) * np.clip((e_ - 14) / 105, 0, 1)
        if r.kind != 'river':                      # nearest line that is never too steep: half way between the two envelopes
            y = y0[sl]; g_ = STEEP[KI[r.kind]] * .85 * length(r) / max(1, len(y) - (0 if r.loop else 1)); t = np.concatenate([y] * 3) if r.loop else y; q = np.arange(len(t)) * g_
            lo = np.maximum(np.maximum.accumulate(t + q) - q, np.maximum.accumulate((t - q)[::-1])[::-1] + q); hi = np.minimum(np.minimum.accumulate(t - q) + q, np.minimum.accumulate((t + q)[::-1])[::-1] - q); t = .5 * (lo + hi); y0[sl] = t[len(y):2 * len(y)] if r.loop else t
        else:
            y = np.minimum.accumulate(y - 1.0); m = biome.lake(*P[sl].T); y = np.minimum(y, 1e9 if not m.any() else np.where(np.arange(len(y)) >= np.nonzero(m)[0][0], LAKE_Y, 1e9)); y = np.maximum(y, SEA_Y if 'Lower' in r.name else LAKE_Y); y0[sl] = np.minimum(y, LAKE_Y) if 'Lower' in r.name else y
    # fixed relations: a node equals a mix of two others
    ti, ta, tb, tw = [], [], [], []; host_of = np.full(M, -1)
    def tie(i, k, s):
        r = roads[k]; n = start[k + 1] - start[k]; L = length(r); u = (s % L if r.loop else min(max(s, 0), L)) / (L / n if r.loop else L / (n - 1)); a = int(u); w = u - a; b_ = (a + 1) % n if r.loop else min(a + 1, n - 1); a = a % n if r.loop else min(a, n - 1); ti.append(i); ta.append(start[k] + a); tb.append(start[k] + b_); tw.append(w)
    flat = np.zeros(M, bool); skip = set(); joint = []
    for k, r in enumerate(roads):
        for e_ in (0, 1):
            E = r.end[e_] if not r.loop and getattr(r, 'end', None) else None; i = start[k + 1] - 1 if e_ else start[k]; way = -1 if e_ else 1
            if not E or E.t in ('dead', 'open', 'stop') or id(E.host) not in index: continue
            h = index[id(E.host)]; host = E.host
            if E.t == 'T': tie(i, h, E.s); joint.append((k, h, P[i])); flat[[i, i + way]] = True
            elif E.t in ('butt', 'lead'): tie(i, h, length(host) if E.at or (E.t == 'lead' and E.s) else 0.); joint.append((k, h, P[i]))
            elif E.t == 'merge':
                j = i
                while start[k] <= j < start[k + 1]:
                    d, s, _, _ = project(host, P[j])
                    if d > HW[host.kind] + RH + 1.1 and abs(j - i) > 3: break
                    tie(j, h, s); host_of[j] = h; j += way
                for _ in range(7):                # still counts as part of the motorway a little further on
                    if start[k] <= j < start[k + 1] and host_of[j] < 0: host_of[j] = h; j += way
                skip.add((k, h, e_)); joint.append((k, h, P[i]))
    ends = {}                                     # start from heights that already agree where roads meet
    for i, a_, b_, w in zip(ti, ta, tb, tw):
        k = R[i]; ends.setdefault(k, {}).setdefault(int(i > .5 * (start[k] + start[k + 1])), (i, a_, b_, w))
    for k in sorted(ends, key=lambda k: (-{'autobahn': 6, 'highway': 5, 'rail': 4, 'ring': 3, 'main': 2, 'small': 1, 'ramp': 0}[roads[k].kind], k)) * 3:
        a_, z = start[k], start[k + 1]; v = {e_: y0[t[1]] * (1 - t[3]) + y0[t[2]] * t[3] - y0[a_ if not e_ else z - 1] for e_, t in ends[k].items()}; q = np.linspace(0, 1, z - a_); l_ = q * length(roads[k])
        if len(v) == 2: y0[a_:z] += v[0] * (1 - q) + v[1] * q
        else: e_, d = next(iter(v.items())); l_ = l_ if not e_ else l_[::-1]; y0[a_:z] += d * np.maximum(0, 1 - l_ / max(60, abs(d) / .05))
        g_ = STEEP[KI[roads[k].kind]] * .9 * (l_.max() / (z - a_ - 1)); t = y0[a_:z]; q = np.arange(z - a_) * g_; lo = np.maximum(np.maximum.accumulate(t + q) - q, np.maximum.accumulate((t - q)[::-1])[::-1] + q); hi = np.minimum(np.minimum.accumulate(t - q) + q, np.minimum.accumulate((t + q)[::-1])[::-1] - q); y0[a_:z] = .5 * (lo + hi)
    y = y0.copy()
    ti, ta, tb, tw = map(np.array, (ti, ta, tb, tw)); istied = np.zeros(M, bool); istied[ti] = True
    I, J = near_pairs(P, HWK[K], R); keep = np.ones(len(I), bool); jt = {}
    for k, h, p in joint: jt.setdefault((min(k, h), max(k, h)), []).append((p, 34. if 'ramp' not in (roads[k].kind, roads[h].kind) else 30.)); 
    pk = R[I].astype(np.int64) * 100000 + R[J]; o = np.argsort(pk, kind='stable'); I, J, pk = I[o], J[o], pk[o]; u, st = np.unique(pk, return_index=True); st = np.append(st, len(pk)); groups = []
    for v, a, z in zip(u, st, st[1:]):
        r, q = int(v // 100000), int(v % 100000); ii, jj = I[a:z], J[a:z]; m = np.ones(len(ii), bool)
        for p, rad in jt.get((r, q), []): m &= np.hypot(*(P[ii] - p).T) > rad
        A, B = roads[r], roads[q]
        if A.kind == 'ramp' and any((r, q, x) in skip for x in (0, 1)): m &= ~istied[ii]
        if B.kind == 'ramp' and any((q, r, x) in skip for x in (0, 1)): m &= ~istied[jj]
        ii, jj = ii[m], jj[m]
        if not len(ii): continue
        oo = np.argsort(ii); ii, jj = ii[oo], jj[oo]; cutp = np.nonzero(np.diff(ii) > 3)[0] + 1; X = crossings(A, B)
        for gi, gj in zip(np.split(ii, cutp), np.split(jj, cutp)): c = P[gi].mean(0); ext = np.hypot(*(P[gi] - c).T).max() + 14; groups.append((r, q, gi, gj, any(np.hypot(*(x[2] - c)) < ext for x in X)))
    soft = np.where(dual | (K == KI['rail']), .012, np.where(K == KI['ramp'], .002, np.where(level_of(roads)[R] != 0, .2, .05))); lock = K == KI['river']; mv = np.where(lock, 0, np.where(level_of(roads)[R] != 0, 5., MOVE[K])); steep = np.where(flat, .035, 1) ; steep = np.minimum(STEEP[K], steep); edge = np.nonzero(e)[0]; en = nxt[edge]; mid = np.nonzero(f)[0]
    far = []                                      # the same limits over longer stretches, or a road would need tens of thousands of rounds to spread a climb out
    for h in (3, 9, 27):
        a_, m_, b_ = [], [], []
        for k, r in enumerate(roads):
            n = start[k + 1] - start[k]; i = np.arange(n)
            if r.kind not in ('autobahn', 'highway', 'main', 'rail') or n < 2 * h + 1: continue
            if r.loop: a_.append(start[k] + (i - h) % n); m_.append(start[k] + i); b_.append(start[k] + (i + h) % n)
            else: i = i[h:n - h]; a_.append(start[k] + i - h); m_.append(start[k] + i); b_.append(start[k] + i + h)
        a_, m_, b_ = map(np.concatenate, (a_, m_, b_)); span = h * ds[m_]; far.append((a_, m_, b_, BEND[K[m_]] * span ** 2 * .5, STEEP[K[m_]] * span * 2))
    def run(n, sep, final=0):
        nonlocal y
        U, L_, G = sep if sep else (np.zeros(0, int),) * 3
        for it in range(n):
            last = it >= n - final
            if not last: y = y + (y0 - y) * soft
            D = np.zeros(M); C = np.zeros(M)
            def push(i, d): nonlocal D, C; D += np.bincount(i, d, M); C += np.bincount(i, d != 0, M)
            d = y[en] - y[edge]; lim = steep[edge] * ds[edge]; x = np.clip(d, -lim, lim) - d; w = mv[edge] + mv[en] + 1e-9; push(en, x * mv[en] / w); push(edge, -x * mv[edge] / w)
            c = .5 * (y[prv[mid]] + y[nxt[mid]]) - y[mid]; lim = BEND[K[mid]] * ds[mid] ** 2 * .5; x = c - np.clip(c, -lim, lim); x = x * (mv[mid] > 0); push(mid, x * .5); push(prv[mid], -x * .25); push(nxt[mid], -x * .25)
            for a_, m_, b_, bend, climb in far:
                c = .5 * (y[a_] + y[b_]) - y[m_]; x = c - np.clip(c, -bend, bend); push(m_, x * .5); push(a_, -x * .25); push(b_, -x * .25)
                d = y[b_] - y[a_]; x = np.clip(d, -climb, climb) - d; push(b_, x * .5); push(a_, -x * .5)
            if len(U): x = np.maximum(G - (y[U] - y[L_]), 0); w = mv[U] + mv[L_] + 1e-9; push(U, x * mv[U] / w); push(L_, -x * mv[L_] / w)
            if len(eqi): x = y[eqj] - y[eqi]; w = mv[eqi] + mv[eqj] + 1e-9; push(eqi, x * mv[eqi] / w); push(eqj, -x * mv[eqj] / w)
            y = y + D / np.maximum(C, 1) * 1.25
            x = y[ta] * (1 - tw) + y[tb] * tw - y[ti]; heavy = .12; push2 = np.bincount(ta, -x * (1 - tw) * heavy, M) + np.bincount(tb, -x * tw * heavy, M); cnt = np.bincount(ta, None, M) + np.bincount(tb, None, M); y = y + push2 / np.maximum(cnt, 1) * (mv > 0); y[ti] += x * .9
            y = np.maximum(y, fl); y[lock] = y0[lock]
    eqi = eqj = np.zeros(0, int); run(500, None)
    U, L_, G, ei, ej = [], [], [], [], []; nlevel = nover = 0; level = []; over = np.zeros(M, bool); under = np.zeros(M, bool)
    wide = P[dual]
    groups.sort(key=lambda t: (roads[t[0]].kind == 'ramp') + (roads[t[1]].kind == 'ramp')); chosen = {}
    def eff(r, n): h = host_of[n]; h = h[h >= 0]; return int(np.bincount(h).argmax()) if len(h) * 2 >= len(n) else r
    for r, q, gi, gj, x in groups:
        A, B = roads[r], roads[q]; ka, kb = A.kind, B.kind; d = float(np.mean(y[gi] - y[gj])); zc = np.bincount(zone[gi]).argmax(); rk = {ka, kb}
        ra, qa = eff(r, gi), eff(q, gj); c = P[gi].mean(0); known = min(((np.hypot(*(p - c)), u_ == (ra == a_)) for a_, b_, p, u_ in chosen.get((min(ra, qa), max(ra, qa)), [])), default=None)
        if ra == qa: near = np.hypot(*(P[gi] - P[gj]).T) < HWK[K[gi]] + HWK[K[gj]] - .5; ei.append(gi[near]); ej.append(gj[near]); continue
        if 'river' in rk: up = ka != 'river' if abs(d) < 14 or (ka == 'river') == (d < 0) else d > 0; gap = 3.4 if (up and kb == 'river') or (not up and ka == 'river') else 9.
        elif getattr(A, 'level', 0) != getattr(B, 'level', 0): up = getattr(A, 'level', 0) > getattr(B, 'level', 0); gap = 8.3 if min(getattr(A, 'level', 0), getattr(B, 'level', 0)) < 0 else 7.4 if 'rail' in rk else 6.5
        elif x and 'rail' in rk and rk & {'main', 'small'} and zc != CITY and np.hypot(*(wide - c).T).min() < 70: up = kb == 'rail'; gap = 7.4; log('road over the railway beside a motorway', A.name, B.name, c.round())   # no room there to come down to the track
        elif x and 'rail' in rk and rk & {'main', 'small'} and zc != CITY: ei.append(gi); ej.append(gj); nlevel += 1; level.append((r, q, P[gi].mean(0))); continue
        elif not x and (abs(d) < 3.6 and not (rk & {'autobahn', 'highway'} and rk & {'main', 'small', 'ring', 'rail'}) or rk <= {'main', 'small', 'ring'}): 
            near = np.hypot(*(P[gi] - P[gj]).T) < HWK[K[gi]] + HWK[K[gj]] - .5; ei.append(gi[near]); ej.append(gj[near]); continue
        elif x and rk <= {'main', 'small', 'ring'}: ei.append(gi); ej.append(gj); log('unsplit crossing', A.name, B.name, P[gi].mean(0).round()); continue
        else:
            bias = {'autobahn': 1.5, 'highway': 1., 'rail': .5, 'main': 0, 'small': 0, 'ring': 0, 'ramp': .4}; up = d + (bias[ka] - bias[kb]) * (3 if zc in (CITY, MODERN) else 1) > 0; 
            if known and known[0] < 220 and (ra, qa) != (r, q): up = bool(known[1])
            elif 'ramp' in rk:                    # a ramp passes a third road the way its own motorway does nearby
                fam = lambda k, e_: {e_, k} | ({h_ for (a_, b_) in jt if k in (a_, b_) for h_ in (a_, b_)} if roads[k].kind == 'ramp' else set())
                best = min(((np.hypot(*(p - c)), a_ in fam(r, ra), u_) for a_ in fam(r, ra) | fam(q, qa) for b_ in fam(q, qa) | fam(r, ra) if a_ != b_ for a__, b__, p, u_ in chosen.get((min(a_, b_), max(a_, b_)), []) if a__ == a_ and (a_ in fam(r, ra)) != (a_ in fam(q, qa)) and (b_ in fam(r, ra)) != (b_ in fam(q, qa)) and (a_ in fam(r, ra)) != (b_ in fam(r, ra))), default=None)
                if best and best[0] < 170: up = bool(best[2] == best[1])
            low = kb if up else ka; gap = 7.4 if low == 'rail' else 6.5
        chosen.setdefault((min(ra, qa), max(ra, qa)), []).append((ra, qa, c, up)); nover += 1; hi, lo = (gi, gj) if up else (gj, gi); U.append(hi); L_.append(lo); G.append(np.full(len(hi), gap)); over[hi] = True; under[lo] = True
    cat = lambda a: np.concatenate(a) if a else np.zeros(0, int)
    eqi, eqj = cat(ei), cat(ej); sep = (cat(U), cat(L_), np.concatenate(G)); log(M, 'nodes', len(I), 'close pairs', nover, 'bridges over something', nlevel, 'level crossings'); run(300 if quick else 2600, sep, 100 if quick else 700)
    d = sep[2] - (y[sep[0]] - y[sep[1]]); bad = {}
    for i, j, v in zip(sep[0], sep[1], d):
        if v > .5: k = (roads[R[i]].name or 'street', roads[R[j]].name or 'street', *(P[i] // 150)); bad[k] = max(bad.get(k, (0,))[0], v), P[i].round()
    for k, (v, p) in sorted(bad.items(), key=lambda t: -t[1][0])[:25]: log('  too low by %.1f' % v, k[0], 'over', k[1], p)
    gr = np.abs(y[en] - y[edge]) / ds[edge] - steep[edge]; o = np.argsort(-gr); seen = set()
    for i in o[:400]:
        k = (R[edge[i]], int(S[edge[i]] // 200))
        if gr[i] > .012 and k not in seen and len(seen) < 20: seen.add(k); log('  too steep by %.1f %%' % (gr[i] * 100), roads[k[0]].name or 'street', roads[k[0]].kind, P[edge[i]].round())
    t = np.abs(y[ta] * (1 - tw) + y[tb] * tw - y[ti]); log('largest gap at a joint %.2f m, separation short: %d places, steep: %d nodes' % (t.max(), len(bad), (gr > .012).sum()))
    return dict(P=P, R=R, S=S, K=K, start=start, y=y, over=over, under=under, zone=zone, level=level, ground=g, pairs=sep[:2])
