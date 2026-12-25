# Tools for building cars. A car is one file, tools/cars/<car>.py; tools/cars/build.py makes assets/cars.nsm + cars.txt from all of them. See docs/assets.md.
# Space: x right, y up, s forward, metres, origin on the ground in the middle of the car. The engine's z is -s; write() turns it round.
# The way it works: a smooth body is described as a distance function, nets() turns it into an even mesh with exact normals, and Skin.cut() draws outlines
# into that mesh to the millimetre. What an outline encloses becomes a pane, a lamp, a grille or a panel with a real gap round it.
import math, struct
import numpy as np
# parts of a car, the parameter of M_CARBODY. Must match enum Part in src/shared.h
PAINT, GLASS, TINT, LENS, REDLENS, BLACK, CHROME, PLASTIC, CARBON, BULB, DRL, TAIL, BRAKE, BLINK, BOWL, PLATE, ENAMEL, UNDER, SEAL, REVERSE, HONEY, LEATHER, SUEDE, CLOTH, CARPET, WOOD, BRUSHED, SCREEN, DIALS, STITCH, HEAD, AMBIENT, BELT, SOFT, TYRE, RIMC, DISC, CALIPER, WIPER = range(39)
MIRROR, DIALS2, DIAL_REV, DIAL_V, DIAL_BOOST, DIAL_STILL = range(100, 106) # not parts: the glass of a mirror (M_GALV), and instruments that M_TRIM draws
def A(*v): return np.array(v, float)
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def gauss(x, w): return np.exp(-(x / w) ** 2)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * h * k / 6
def smax(a, b, k): return -smin(-a, -b, k)
def spl(*pts): # smooth curve through points (x, y), curvature continuous, level beyond its ends
    P = np.array(pts, float); x, y = P[:, 0], P[:, 1]; n = len(x); h = np.diff(x); assert (h > 0).all(), pts
    if n == 2: return lambda q: np.interp(q, x, y)
    B = np.eye(n); r = np.zeros(n)
    for i in range(1, n - 1): B[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; r[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    m = np.linalg.solve(B, r)
    def at(q):
        q = np.clip(q, x[0], x[-1]); i = np.clip(np.searchsorted(x, q) - 1, 0, n - 2); d = h[i]; a, b = (x[i + 1] - q) / d, (q - x[i]) / d
        return a * y[i] + b * y[i + 1] + ((a ** 3 - a) * m[i] + (b ** 3 - b) * m[i + 1]) * d * d / 6
    return at
def box(p, c, h, r=.01): q = np.abs(p - c) - h + r; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def ball(p, c, h): q = (p - c) / h; k = np.linalg.norm(q, axis=-1); return (k - 1) * min(h)
def capsule(p, a, b, ra, rb): e = b - a; o = p - a; t = np.clip(o @ e / (e @ e), 0, 1); return np.linalg.norm(o - e * t[..., None], axis=-1) - (ra + (rb - ra) * t)
def turn(p, c, a): # p seen from a part at c that leans back by a (turned about x)
    y, s = p[..., 1] - c[1], p[..., 2] - c[2]; k, q = math.cos(a), math.sin(a); return np.stack([p[..., 0] - c[0], k * y - q * s, k * s + q * y], -1)
def grad(f, p, h=.0015): g = np.stack([f(p + e) - f(p - e) for e in np.eye(3) * h], -1); return g / (2 * h)
def settle(f, p, iso=0, n=5, reach=.03): # moves points onto the surface f = iso; returns them with their normals
    for _ in range(n): g = grad(f, p); d = g * ((f(p) - iso) / np.maximum((g * g).sum(-1), .05))[:, None]; l = np.linalg.norm(d, axis=-1, keepdims=True); p = p - d * np.minimum(1, reach / np.maximum(l, 1e-9))
    return p, unit(grad(f, p))
def nets(f, lo, hi, cell, iso=0): # even mesh of the surface f = iso
    lo, hi = A(*lo), A(*hi); mid = (lo + hi) / 2; n = np.ceil((hi - lo) / cell).astype(int) // 2 * 2 + 2; ax = [mid[k] + (np.arange(n[k]) - (n[k] - 1) / 2) * cell for k in range(3)]
    F = np.empty(n, np.float32); YS = np.stack(np.meshgrid(ax[1], ax[2], indexing='ij'), -1)
    for i in range(0, n[0], 8): X = ax[0][i:i + 8]; F[i:i + 8] = f(np.concatenate([np.broadcast_to(X[:, None, None, None], (len(X), n[1], n[2], 1)), np.broadcast_to(YS, (len(X), n[1], n[2], 2))], -1)) - iso
    I = F < 0; c = [np.array(q) for q in np.ndindex(2, 2, 2)]; cnt = sum(I[q[0]:n[0] - 1 + q[0], q[1]:n[1] - 1 + q[1], q[2]:n[2] - 1 + q[2]].astype(np.int8) for q in c); on = (cnt > 0) & (cnt < 8); cells = np.argwhere(on); num = -np.ones(on.shape, int); num[on] = np.arange(len(cells))
    P = np.zeros((len(cells), 3)); W = np.zeros(len(cells))
    for q in c:
        for k in range(3):
            if q[k]: continue
            a = cells + q; b = a + np.eye(3, dtype=int)[k]; fa, fb = F[tuple(a.T)], F[tuple(b.T)]; x = (fa < 0) != (fb < 0); t = np.where(x, fa / np.where(x, fa - fb, 1), 0); e = a.astype(float); e[:, k] += t; P += e * x[:, None]; W += x
    P = A(ax[0][0], ax[1][0], ax[2][0]) + P / W[:, None] * cell; Q = []
    for k in range(3):
        u, v = (k + 1) % 3, (k + 2) % 3; s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[k] = slice(0, -1); s1[k] = slice(1, None); a, b = I[tuple(s0)], I[tuple(s1)]; e = np.argwhere(a != b); e = e[(e[:, u] > 0) & (e[:, v] > 0) & (e[:, u] < n[u] - 1) & (e[:, v] < n[v] - 1)]; ins = a[tuple(e.T)]; du, dv = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[v]
        q = np.stack([num[tuple((e - du - dv).T)], num[tuple((e - dv).T)], num[tuple(e.T)], num[tuple((e - du).T)]], 1); q[~ins] = q[~ins][:, ::-1]; Q.append(q)
    Q = np.concatenate(Q); Q = Q[(Q >= 0).all(1)]; P, N = settle(f, P, iso, 5, cell * .5); d0 = np.linalg.norm(P[Q[:, 0]] - P[Q[:, 2]], axis=1); d1 = np.linalg.norm(P[Q[:, 1]] - P[Q[:, 3]], axis=1); T = np.where((d0 < d1)[:, None, None], Q[:, [[0, 1, 2], [0, 2, 3]]], Q[:, [[0, 1, 3], [1, 2, 3]]]).reshape(-1, 3)
    g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); flip = (g * (N[T].sum(1))).sum(1) < 0; T[flip] = T[flip][:, ::-1]; return P, N, T

# ---------------------------------------------------------------- outlines
def outline(*pts, r=.02): # closed shape from corners (u, v) or (u, v, radius); the corners are rounded
    P = [(p[0], p[1], p[2] if len(p) > 2 else r) for p in pts]; out = []
    for i, (x, y, q) in enumerate(P):
        c = A(x, y); a = A(*P[i - 1][:2]) - c; b = A(*P[(i + 1) % len(P)][:2]) - c; la, lb = np.linalg.norm(a), np.linalg.norm(b); a /= la; b /= lb; w = math.acos(max(-1, min(1, a @ b))); t = q / math.tan(w / 2) if q else 0; m = min(la, lb) * .49
        if t < 1e-4 or w > 3.1: out.append(c); continue
        t = min(t, m); p0, p1 = c + a * t, c + b * t
        for k in range(9): u = k / 8; out.append(p0 * (1 - u) ** 2 + c * 2 * u * (1 - u) + p1 * u * u)
    return np.array(out)
def oval(c, rx, ry, a=0, p=2, n=40): t = np.arange(n) * 2 * math.pi / n; x, y = np.cos(t), np.sin(t); x, y = np.sign(x) * np.abs(x) ** (2 / p) * rx, np.sign(y) * np.abs(y) ** (2 / p) * ry; k, q = math.cos(a), math.sin(a); return np.stack([c[0] + x * k - y * q, c[1] + x * q + y * k], 1)
def sd(P, q): # signed distance of the points q to a closed outline P, negative inside; well away from it only a lower bound, which is all that is needed there
    lo, hi = P.min(0), P.max(0); out = np.linalg.norm(np.maximum(np.maximum(lo - q, q - hi), 0), axis=1); w = out < .05
    if w.any(): out[w] = _sd(P, q[w])
    return out
def _sd(P, q):
    a = P[:, None]; e = np.roll(P, -1, 0)[:, None] - a; w = q[None] - a; t = np.clip((w * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-12), 0, 1); d = ((w - t[..., None] * e) ** 2).sum(-1).min(0); b = np.roll(P, -1, 0); c = (P[:, 1:2] > q[:, 1]) != (b[:, 1:2] > q[:, 1]); dy = np.where(b[:, 1:2] == P[:, 1:2], 1, b[:, 1:2] - P[:, 1:2])
    return np.sqrt(d) * np.where((c & (q[:, 0] < e[..., 0] * (q[:, 1] - P[:, 1:2]) / dy + P[:, :1])).sum(0) % 2, -1, 1)
def line(P, q): # distance to an open line of points
    d = np.full(len(q), 1e9)
    for a, b in zip(P, P[1:]): a, b = A(*a), A(*b); e = b - a; w = q - a; t = np.clip(w @ e / max(e @ e, 1e-12), 0, 1); d = np.minimum(d, ((w - t[:, None] * e) ** 2).sum(1))
    return np.sqrt(d)
class View: # a direction to look along. d points from the car to the eye; outlines are drawn in (across, up) of that picture. Left and right halves are always treated alike
    def __init__(s, *d): s.d = unit(A(*d)); s.u = unit(np.cross(A(0, 1, 0), s.d)) if abs(s.d[1]) < .99 else A(1, 0, 0); s.v = np.cross(s.d, s.u); s.u, s.v = (s.u, s.v) if s.u[0] > .3 else (s.u, s.v)
    def flat(s, p): q = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); return np.stack([q @ s.u, q @ s.v], -1)
    def faces(s, n, p): q = n.copy(); q[:, 0] = np.where(p[:, 0] < 0, -q[:, 0], q[:, 0]); return q @ s.d
class SideView(View): # from the side: across is s, so front is to the right
    def __init__(s): s.d = A(1, 0, 0); s.u = A(0, 0, 1); s.v = A(0, 1, 0)
class TopView(View): # from above: across is x, up is s
    def __init__(s): s.d = A(0, 1, 0); s.u = A(1, 0, 0); s.v = A(0, 0, 1)
class FrontView(View):
    def __init__(s): s.d = A(0, 0, 1); s.u = A(1, 0, 0); s.v = A(0, 1, 0)
class BackView(View):
    def __init__(s): s.d = A(0, 0, -1); s.u = A(1, 0, 0); s.v = A(0, 1, 0)
SIDE, TOP, FRONT, BACK = SideView(), TopView(), FrontView(), BackView()

# ---------------------------------------------------------------- the mesh of one detail level
class Car:
    def __init__(s, lod=0): s.lod = lod; s.P = []; s.N = []; s.T = []; s.M = []; s.C = []; s.U = []; s.n = 0; s.inside = False # inside: what is added now belongs to the cabin, where it neither gets wet nor dirty
    def add(s, p, n, t, part, col=(1, 1, 1), uv=None, mirror=False): # part: one number or one per triangle
        p, n, t = np.asarray(p, float), np.asarray(n, float), np.asarray(t, int).reshape(-1, 3)
        if not len(t): return
        assert np.isfinite(p).all() and np.isfinite(n).all(), part
        part = np.broadcast_to(part, len(t)); part = np.where((part < 64) & s.inside, part + 64, part); col = np.broadcast_to(np.asarray(col, float), (len(t), 3)); uv = np.zeros((len(p), 2)) if uv is None else np.asarray(uv, float)
        for m in (1, -1) if mirror else (1,): s.P.append(p * (m, 1, 1)); s.N.append(n * (m, 1, 1)); s.T.append((t if m > 0 else t[:, ::-1]) + s.n); s.M.append(part); s.C.append(col); s.U.append(uv); s.n += len(p)
    def flatfaces(s, p, faces, part, col=(1, 1, 1), uv=None, mirror=False): # polygons with a normal each
        P, N, T, U = [], [], [], []; p = np.asarray(p, float)
        for f in faces:
            q = p[list(f)]; g = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1)); k = len(P); P += list(q); N += [unit(g)] * len(q); T += [(k, k + i, k + i + 1) for i in range(1, len(q) - 1)]; U += list(uv) if uv is not None else [(0, 0)] * len(q)
        s.add(P, N, T, part, col, U, mirror)
    def box(s, c, h, part, col=(1, 1, 1), r=.004, axes=None, mirror=False): # box with rounded edges
        c, h = A(*c), A(*h); X = np.eye(3) if axes is None else np.array([unit(A(*a)) for a in axes]); r = min(r, *(h * .9)); P, N, T = [], [], []; seg = 1 if s.lod == 0 else 0
        g = [-1, 1]
        for k in range(3):
            u, v = (k + 1) % 3, (k + 2) % 3
            for m in g:
                b = len(P); us = [-h[u], -h[u] + r, h[u] - r, h[u]] if seg else [-h[u], h[u]]; vs = [-h[v], -h[v] + r, h[v] - r, h[v]] if seg else [-h[v], h[v]]
                for i, a in enumerate(us):
                    for j, d in enumerate(vs):
                        q = np.zeros(3); q[u], q[v], q[k] = a, d, h[k] * m; n = np.zeros(3); n[k] = m
                        if seg:
                            core = np.clip(q, -h + r, h - r); o = q - core
                            if i in (0, 3) or j in (0, 3): w = o / np.maximum(np.linalg.norm(o), 1e-9); q = core + w * r; n = w
                        P.append(q); N.append(n)
                m_ = len(vs)
                for i in range(len(us) - 1):
                    for j in range(m_ - 1): a = b + i * m_ + j; t = [(a, a + m_, a + m_ + 1), (a, a + m_ + 1, a + 1)]; T += t if m > 0 else [x[::-1] for x in t]
        s.add(np.array(P) @ X + c, np.array(N) @ X, T, part, col, None, mirror)
    def loft(s, rings, part, col=(1, 1, 1), closed=True, caps=True, mirror=False, uvs=None): # skin over rings of equally many points, smooth
        R = np.array(rings, float); m, n = R.shape[:2]; du = np.roll(R, -1, 1) - np.roll(R, 1, 1) if closed else np.gradient(R, axis=1); dv = np.gradient(R, axis=0); N = np.cross(du, dv); ctr = R.mean(1, keepdims=True); N = unit(N); N = -N if (N * (R - ctr)).sum() < 0 and closed else N; e = n if closed else n - 1; T = []
        for i in range(m - 1):
            for j in range(e): a, b = i * n + j, i * n + (j + 1) % n; T += [(a, b, b + n), (a, b + n, a + n)]
        T = np.array(T); P = R.reshape(-1, 3); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); f = (g * N.reshape(-1, 3)[T].sum(1)).sum(1) < 0; T[f] = T[f][:, ::-1]; s.add(P, N.reshape(-1, 3), T, part, col, uvs, mirror)
        if closed and caps:
            for k in (0, -1): q = R[k]; c = q.mean(0); o = unit(R[k] - R[1 if k == 0 else -2]).mean(0); o = unit(o); t = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]; g = np.cross(q[0] - c, q[1] - c); t = t if g @ o > 0 else [x[::-1] for x in t]; s.add(np.vstack([c, q]), np.tile(o, (n + 1, 1)), t, part, col, None, mirror)
    def tube(s, pts, r, part, col=(1, 1, 1), n=8, closed=False, mirror=False, flat=1.0, up=None): # flat: height against width; r: one number or one per point
        P = np.array(pts, float); n = max(3, n >> s.lod); m = len(P); r = np.broadcast_to(r, m); d = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else unit(np.gradient(P, axis=0)); R = []; w = None
        for i in range(m):
            if up is not None: w = np.asarray(up if np.ndim(up) == 1 else up[i], float)
            elif w is None: w = A(0, 1, 0) if abs(d[i][1]) < .9 else A(1, 0, 0)
            w = unit(w - d[i] * (w @ d[i])); u = np.cross(d[i], w); a = np.arange(n) * 2 * math.pi / n; R.append(P[i] + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w * flat) * r[i])
        s.loft(R + R[:1] if closed else R, part, col, True, not closed, mirror)
    def lathe(s, prof, n, part, col=(1, 1, 1), at=(0, 0, 0), axis=(1, 0, 0), mirror=False, smooth=True, uvk=0): # prof: (along the axis, radius)
        ax = unit(A(*axis)); u = unit(np.cross(ax, A(0, 1, 0) if abs(ax[1]) < .9 else A(1, 0, 0))); w = np.cross(ax, u); n = max(6, n >> s.lod); a = np.arange(n + 1) * 2 * math.pi / n; D = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w; prof = np.array(prof, float); segs = [prof] if smooth else [prof[i:i + 2] for i in range(len(prof) - 1)]
        for q in segs:
            t = np.gradient(q, axis=0); nx, nr = -t[:, 1], t[:, 0]; l = np.hypot(nx, nr) + 1e-12; P = np.concatenate([A(*at) + ax * x + D * r for x, r in q]); N = np.concatenate([ax * (a_ / l_) + D * (b_ / l_) for a_, b_, l_ in zip(nx, nr, l)]); T = []
            for i in range(len(q) - 1):
                for j in range(n): b = i * (n + 1) + j; T += [(b, b + 1, b + n + 2), (b, b + n + 2, b + n + 1)]
            T = np.array(T); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); f = (g * N[T].sum(1)).sum(1) < 0; T[f] = T[f][:, ::-1]; U = np.stack([np.tile(np.arange(n + 1) / n, len(q)), np.repeat(np.arange(len(q)) / max(1, len(q) - 1), n + 1)], 1); s.add(P, N, T, part, col, U, mirror)
    def disc(s, c, n, r, part, col=(1, 1, 1), seg=24, mirror=False, dome=0, uv=True): # round plate facing n
        n = unit(A(*n)); u = unit(np.cross(A(0, 1, 0) if abs(n[1]) < .9 else A(0, 0, -1), n)); v = np.cross(n, u); seg = max(6, seg >> s.lod); P = [A(*c) + n * dome]; N = [n]; T = []; U = [(.5, .5)]; rs = (.5, 1) if dome else (1,)
        for k, q in enumerate(rs):
            for i in range(seg):
                a = i * 2 * math.pi / seg; d = u * math.cos(a) + v * math.sin(a); P.append(A(*c) + d * r * q + n * dome * (1 - q * q)); N.append(unit(n + d * 2 * dome * q / r)); U.append((.5 - .5 * q * math.cos(a), .5 + .5 * q * math.sin(a))); j = 1 + k * seg; b = (i + 1) % seg
                T += [(0, 1 + i, 1 + b)] if k == 0 else [(j - seg + i, j + i, j + b), (j - seg + i, j + b, j - seg + b)]
        s.add(P, N, T, part, col, U, mirror)
    def solid(s, f, lo, hi, cell, part, col=(1, 1, 1), mirror=False): p, n, t = nets(f, lo, hi, cell * (1, 2, 3.4)[s.lod]); s.add(p, n, t, part, col, None, mirror)

class Skin: # a mesh lying on a distance function, into which outlines are cut. S.part holds one number per triangle, S.col a colour
    def __init__(s, f, lo, hi, cell, part=PAINT, iso=0, fine=.02): s.fine = fine; s.lo, s.hi, s.holes = lo, hi, []; s.f = f; s.iso = iso; s.cell = cell; s.P, s.N, s.T = nets(f, lo, hi, cell, iso); s.part = np.full(len(s.T), part); s.col = np.ones((len(s.T), 3)); s.uv = np.zeros((len(s.P), 2)); s.fixed = np.zeros(len(s.P), bool); s.dip = np.zeros(len(s.P)); s.jobs = [] # dip: how far a point is to be pushed in at the end; jobs: hollows to be made then
    def mids(s): return s.P[s.T].mean(1)
    def refine(s, want, n=6): # halves edges until want(a, b, na, nb) no longer asks for it; the longest edge of a triangle goes first, so that none get thin
        for _ in range(n):
            T = s.T; E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); k = E[:, 0].astype(np.int64) << 32 | E[:, 1]; _, one, inv = np.unique(k, return_index=True, return_inverse=True); E = E[one]; I = inv.reshape(3, -1).T; a, b = s.P[E[:, 0]], s.P[E[:, 1]]; L = np.linalg.norm(a - b, axis=1); m = want(a, b, s.N[E[:, 0]], s.N[E[:, 1]], L)
            if not m.any(): return
            far = I[np.arange(len(I)), L[I].argmax(1)]
            while True:
                k = m[I].any(1) & ~m[far]
                if not k.any(): break
                m[far[k]] = True
            q = E[m]; p, nn = settle(s.f, (s.P[q[:, 0]] + s.P[q[:, 1]]) / 2, s.iso, 3, .01); hard = s.fixed[q[:, 0]] & s.fixed[q[:, 1]]; p[hard] = (s.P[q[hard, 0]] + s.P[q[hard, 1]]) / 2; new = np.full(len(E), -1); new[m] = len(s.P) + np.arange(len(q)); s.P = np.vstack([s.P, p]); s.N = np.vstack([s.N, nn]); s.uv = np.vstack([s.uv, (s.uv[q[:, 0]] + s.uv[q[:, 1]]) / 2]); s.dip = np.concatenate([s.dip, np.minimum(s.dip[q[:, 0]], s.dip[q[:, 1]])]); s.fixed = np.concatenate([s.fixed, hard])
            r = L[I].argmax(1); i = np.arange(len(T)); A_, B_, C_ = T[i, r], T[i, (r + 1) % 3], T[i, (r + 2) % 3]; x, y, z = new[I[i, r]], new[I[i, (r + 1) % 3]], new[I[i, (r + 2) % 3]]; o, src = [], [] # x lies on the longest edge AB, y on BC, z on CA
            for w, tr in ((x < 0, [(A_, B_, C_)]), ((x >= 0) & (z < 0), [(A_, x, C_)]), ((x >= 0) & (z >= 0), [(A_, x, z), (z, x, C_)]), ((x >= 0) & (y < 0), [(x, B_, C_)]), ((x >= 0) & (y >= 0), [(x, B_, y), (x, y, C_)])):
                for g in tr: o.append(np.stack(g, 1)[w]); src.append(np.where(w)[0])
            src = np.concatenate(src); s.T = np.concatenate(o); s.part = s.part[src]; s.col = s.col[src]
    def adapt(s, tol, lo, bend, where=None): s.refine(lambda a, b, na, nb, L: (L > lo) & (True if where is None else where(a)) & ((L * np.arccos(np.clip((na * nb).sum(1), -1, 1)) / 8 > tol) | ((na * nb).sum(1) < math.cos(bend)))) # more triangles where the surface bends
    def thin(s, tol, longest=.5, bend=.12, rounds=150): # takes out points that the shape does not need: one is merged into a neighbour if the surface, or the border it lies on, moves by less than tol
        ban = np.zeros(0, np.int64); rnd = np.random.default_rng(1)
        for _ in range(rounds):
            T = s.T; n = len(s.P); D = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); pa = np.tile(s.part, 3); lo, hi = np.sort(D, 1).T; key = lo.astype(np.int64) << 32 | hi; uq, one, inv, cnt = np.unique(key, return_index=True, return_inverse=True, return_counts=True)
            pmin = np.full(len(uq), 1 << 30); pmax = np.full(len(uq), -1); np.minimum.at(pmin, inv, pa); np.maximum.at(pmax, inv, pa); bd = (cnt == 1) | (pmin != pmax); e = np.stack([lo[one], hi[one]], 1); nb = np.bincount(e[bd].ravel(), minlength=n)
            V = np.concatenate([e[:, 0], e[:, 1]]); U = np.concatenate([e[:, 1], e[:, 0]]); B = np.tile(bd, 2); d = s.P[U] - s.P[V]; L = np.linalg.norm(d, axis=1); ang = np.arccos(np.clip((s.N[V] * s.N[U]).sum(1), -1, 1)); err = L * ang / 4 + np.abs(s.dip[V] - s.dip[U]) # how far the surface leaves the new, longer edge
            nx = np.zeros(n, int); sm = np.bincount(e[bd].ravel(), weights=e[bd][:, ::-1].ravel(), minlength=n); two = nb[V] == 2; o = np.where(two & B, sm[V] - U, U).astype(int); f = s.P[U] - s.P[o]; l = np.maximum(np.linalg.norm(f, axis=1), 1e-9); off = np.linalg.norm(np.cross(s.P[V] - s.P[o], f), axis=1) / l; sharp = ((s.P[V] - s.P[o]) * f).sum(1) < 0
            ok = ((nb[V] == 0) | (two & B & (off < tol * .6) & ~sharp & (o != U))) & (err < tol) & (ang < bend) & (L < longest); ok &= ~np.isin(V.astype(np.int64) << 32 | U, ban); c = np.where(ok, err + off * (nb[V] > 0) + L * tol * .5, 9e9) + rnd.random(len(V)) * 1e-7; q = np.lexsort((c, V)); first = np.ones(len(q), bool); first[1:] = V[q][1:] != V[q][:-1]; q = q[first]; best = np.full(n, 9e9); to = np.arange(n); best[V[q]] = c[q]; to[V[q]] = U[q]
            m = best[T].min(1); low = np.full(n, 9e9); [np.minimum.at(low, T[:, k], m) for k in range(3)]; go = (best < 1e9) & (best <= low)
            if go.sum() < 4: break
            w = np.where(go[T].any(1))[0]; t = T[w]; k = go[t].argmax(1); v = t[np.arange(len(t)), k]; new = np.where(go[t], to[t], t); a, b, c_ = s.P[new[:, 0]], s.P[new[:, 1]], s.P[new[:, 2]]; g = np.cross(b - a, c_ - a); ar = np.linalg.norm(g, axis=1); dead = (new[:, 0] == new[:, 1]) | (new[:, 1] == new[:, 2]) | (new[:, 2] == new[:, 0]); lm = np.maximum(np.maximum(((a - b) ** 2).sum(1), ((b - c_) ** 2).sum(1)), ((c_ - a) ** 2).sum(1))
            flip = ~dead & ((g * s.N[new].sum(1)).sum(1) < .9 * 3 * ar * .9) | ~dead & (ar < lm * .06); bad = np.zeros(n, bool); bad[v[flip]] = True
            nbv, nbw = np.concatenate([e[:, 0], e[:, 1]]), np.concatenate([e[:, 1], e[:, 0]]); z = go[nbv]; nbv, nbw = nbv[z], nbw[z]; u = to[nbv]; shared = np.isin(np.minimum(nbw, u).astype(np.int64) << 32 | np.maximum(nbw, u), uq) & (nbw != u); com = np.bincount(nbv[shared], minlength=n); bad |= go & (com != np.bincount(v[dead], minlength=n)); no = np.where(go & bad)[0]; ban = np.concatenate([ban, no.astype(np.int64) << 32 | to[no]]); go &= ~bad
            if not go.any(): continue
            r = np.where(go, to, np.arange(n)); T = r[T]; keep = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 2] != T[:, 0]); s.T = T[keep]; s.part = s.part[keep]; s.col = s.col[keep]
    def near(s, F, L, w=0): s.refine(lambda a, b, na, nb, l: (l > L) & (np.minimum(np.abs(F(a)), np.abs(F(b))) < l * .6 + w) & (np.minimum(F(a), F(b)) < .02)) # and along a line that is to be cut
    def norms(s): return unit(s.N[s.T].sum(1))
    def cut(s, F, who): # draws the line F = 0 into the triangles for which `who` is true. F: value per vertex, or a function of points
        f = F(s.P) if callable(F) else F; T = s.T; act = np.zeros(len(s.P), bool); act[T[who].ravel()] = True; near = act & ~s.fixed; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); l = np.full(len(s.P), 9.); L = np.linalg.norm(s.P[e[:, 0]] - s.P[e[:, 1]], axis=1); np.minimum.at(l, e[:, 0], L); np.minimum.at(l, e[:, 1], L); near &= np.abs(f) < l * .24
        if callable(F) and near.any(): # vertices next to the line move onto it, so that no slivers appear
            i = np.where(near)[0]; p = s.P[i]
            for _ in range(3): h = 1e-4; g = np.stack([(F(p + e) - F(p - e)) / (2 * h) for e in np.eye(3) * h], -1); n = unit(grad(s.f, p)); g -= n * (g * n).sum(-1, keepdims=True); p = p - g * (F(p) / np.maximum((g * g).sum(-1), .05))[:, None]; p, _n = settle(s.f, p, s.iso, 1)
            ok = np.linalg.norm(p - s.P[i], axis=1) < s.cell * .4; s.P[i[ok]] = p[ok]; s.N[i[ok]] = settle(s.f, p[ok], s.iso, 1)[1]; f = f.copy(); f[i[ok]] = 0; s.fixed[i[ok]] = True
        f = np.where(np.abs(f) < 1e-6, 0, f); sg = np.sign(f)[T]; x = who & (sg.min(1) < 0) & (sg.max(1) > 0)
        if not x.any(): return
        t = T[x]; E = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); c = np.sign(f[E[:, 0]]) * np.sign(f[E[:, 1]]) < 0; E = np.sort(E[c], 1); E = E[np.unique(E[:, 0].astype(np.int64) << 32 | E[:, 1], return_index=True)[1]]; a, b = E.T; w = f[a] / (f[a] - f[b]); p = s.P[a] + (s.P[b] - s.P[a]) * w[:, None]; p, n = settle(s.f, p, s.iso, 3)
        if callable(F):
            for _ in range(2): h = 1e-4; e_ = np.eye(3) * h; g = np.stack([(F(p + e) - F(p - e)) / (2 * h) for e in e_], -1); g -= n * (g * n).sum(-1, keepdims=True); d = g * (F(p) / np.maximum((g * g).sum(-1), .05))[:, None]; l = np.linalg.norm(d, axis=1, keepdims=True); p, n = settle(s.f, p - d * np.minimum(1, s.cell * .25 / np.maximum(l, 1e-9)), s.iso, 2)
        k0 = len(s.P); s.P = np.vstack([s.P, p]); s.N = np.vstack([s.N, n]); s.uv = np.vstack([s.uv, s.uv[a] + (s.uv[b] - s.uv[a]) * w[:, None]]); s.dip = np.concatenate([s.dip, np.minimum(s.dip[a], s.dip[b])]); s.fixed = np.concatenate([s.fixed, np.ones(len(p), bool)]); f = np.concatenate([f, np.zeros(len(p))]); idx = {(int(i), int(j)): k0 + k for k, (i, j) in enumerate(E)}
        out, src = [], []; ids = np.where(x)[0]
        for q in ids:
            tri = [int(v) for v in T[q]]; poly = []; hit = []
            for i in range(3):
                u, v = tri[i], tri[(i + 1) % 3]; poly.append(u)
                if f[u] == 0: hit.append(len(poly) - 1)
                if f[u] * f[v] < 0: poly.append(idx[(min(u, v), max(u, v))]); hit.append(len(poly) - 1)
            i, j = hit[0], hit[1]
            for part in (poly[i:j + 1], poly[j:] + poly[:i + 1]):
                if len(part) == 3: out.append(part); src.append(q)
                elif len(part) == 4:
                    d0 = ((s.P[part[0]] - s.P[part[2]]) ** 2).sum(); d1 = ((s.P[part[1]] - s.P[part[3]]) ** 2).sum(); out += [[part[0], part[1], part[2]], [part[0], part[2], part[3]]] if d0 < d1 else [[part[0], part[1], part[3]], [part[1], part[2], part[3]]]; src += [q, q]
        keep = ~x; s.T = np.vstack([T[keep], np.array(out)]); src = np.array(src); s.part = np.concatenate([s.part[keep], s.part[src]]); s.col = np.vstack([s.col[keep], s.col[src]])
    def pick(s, view, P, on=(PAINT,), face=.15, where=None): # triangles of the parts `on` that look towards the view
        w = np.isin(s.part, on) & (view.faces(s.norms(), s.mids()) > face); return w if where is None else w & where(s.mids())
    def inside(s, F, w=None): # triangles on the negative side of a line that has been cut in; their corners tell it better than their middle when they are thin
        f = F(s.P); f[np.abs(f) < 4e-4] = 0; q = f[s.T]; m = q.sum(1) < 0; z = (q == 0).all(1)
        if z.any(): m[z] = F(s.mids()[z]) < 0
        return m if w is None else m & w
    def step(s, P): return s.fine if callable(P) else min(s.fine, max(np.linalg.norm(P - np.roll(P, 1, 0), axis=1).sum() / 26, .006))
    def shape(s, view, P): return (lambda p: sd(P, view.flat(p))) if not callable(P) else (lambda p: P(p))
    def area(s, view, P, part, col=(1, 1, 1), on=(PAINT,), rim=0, rimpart=SEAL, rimcol=(1, 1, 1), sink=0, face=.15, where=None, grow=0, fine=0): # turns what the outline encloses into another part; rim: width of a border inside it; sink: how deep the inner part lies
        F0 = s.shape(view, P); F = (lambda p: F0(p) - grow) if grow else F0; s.near(lambda p: F(p) if where is None else np.where(where(p), F(p), 9), fine or s.step(P))
        if not callable(P): # a narrow shape is first cut along its middle: an edge that crosses both its sides would go unnoticed
            q = P - P.mean(0); w, ax = np.linalg.eigh(q.T @ q); e = q @ ax[:, 0]
            if np.ptp(e) < s.fine * 2.5: g = lambda p: (view.flat(p) - P.mean(0)) @ ax[:, 0] - (e.max() + e.min()) / 2; s.cut(g, s.pick(view, P, on, face, where) & (F(s.mids()) < s.fine * 2))
        s.cut(F, s.pick(view, P, on, face, where)); w = s.inside(F, s.pick(view, P, on, face, where)); s.part[w] = rimpart if rim else part; s.col[w] = rimcol if rim else col
        if rim:
            G = lambda p: F(p) + rim; on2 = w; s.cut(G, on2); m = (s.part == rimpart) & (view.faces(s.norms(), s.mids()) > face) & s.inside(G) & (where(s.mids()) if where else True); s.part[m] = part; s.col[m] = col; w = m
        if sink: v = np.unique(s.T[w]); s.dip[v] = sink
        return w
    def groove(s, view, P, w=.0045, depth=.007, on=(PAINT,), face=.15, where=None): # the gap between two panels, along the outline (or along any F = 0)
        F0 = s.shape(view, P); s.near(F0 if where is None else lambda p: np.where(where(p), F0(p), 9), s.step(P))
        for k in (-w / 2, w / 2): s.cut(lambda p: F0(p) + k, s.pick(view, P, on, face, where))
        s.cut(F0, s.pick(view, P, on, face, where) & (np.abs(F0(s.mids())) < w)); near = s.pick(view, P, on, face, where) & s.inside(lambda p: np.abs(F0(p)) - w / 2); v = np.unique(s.T[near]); v = v[np.abs(F0(s.P[v])) < 2e-4]; s.dip[v] = np.maximum(s.dip[v], depth); s.part[near] = SEAL; s.col[near] = .02
    def take(s, w): # removes triangles and returns them as (points, normals, triangles)
        t = s.T[w]; u, inv = np.unique(t, return_inverse=True); out = s.P[u] - s.N[u] * s.dip[u, None], s.N[u].copy(), inv.reshape(-1, 3), u; s.T = s.T[~w]; s.part = s.part[~w]; s.col = s.col[~w]; return out
    def copy(s, w): t = s.T[w]; u, inv = np.unique(t, return_inverse=True); return s.P[u] - s.N[u] * s.dip[u, None], s.N[u].copy(), inv.reshape(-1, 3), u
    def drop(s, w): s.T = s.T[~w]; s.part = s.part[~w]; s.col = s.col[~w]
    def finish(s, car, tol, longest, bend): # thins the mesh out, makes the hollows and hands everything over
        s.thin(tol, longest, bend)
        for k, job in s.jobs: job(s.part == k)
        car.add(s.P - s.N * s.dip[:, None], s.N, s.T, s.part, s.col, s.uv)
    def to(s, car): car.add(s.P - s.N * s.dip[:, None], s.N, s.T, s.part, s.col, s.uv)
    def ray(s, view, u, v, sgn=1, start=3.0): # the point of the body seen at (u, v) of a view, with its normal; sgn -1: on the left
        o = view.u * u + view.v * v; o = o + view.d * start; o = np.atleast_2d(o).astype(float); t = 0
        for _ in range(400):
            d = float(s.f(o)[0] - s.iso)
            if d < .0004: break
            assert abs(o).max() < 9, ('nothing there', view, u, v)
            o = o - view.d * max(d * .6, .0004)
        p, n = settle(s.f, o, s.iso, 1); return p[0] * (sgn, 1, 1), n[0] * (sgn, 1, 1)
    def trace(s, view, pts, off=0): # a line drawn in a view, laid on the body; off: height above it
        P = [s.ray(view, u, v) for u, v in pts]; return np.array([p + n * off for p, n in P]), np.array([n for _, n in P])
def rim_edges(t): # border of a patch: directed edges that only one triangle has
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); k = np.sort(e, 1); _, inv, c = np.unique(k[:, 0].astype(np.int64) << 32 | k[:, 1], return_inverse=True, return_counts=True); return e[c[inv.ravel()] == 1]
def pocket(car, patch, d, wall, floor=None, wallcol=(1, 1, 1), floorcol=(1, 1, 1), bend=1.0): # a hollow behind a patch: walls along its border going back by the vector d, and a floor
    p, n, t, _ = patch; d = np.asarray(d, float); back = p + d * np.where(p[:, :1] < 0, (-1, 1, 1), 1); e = rim_edges(t); used, inv = np.unique(e, return_inverse=True); e2 = inv.reshape(-1, 2); a, b = p[used], back[used]; g = np.zeros_like(a); q = np.cross(p[e[:, 1]] - p[e[:, 0]], back[e[:, 0]] - p[e[:, 0]]); q = unit(q)
    for k in (0, 1): np.add.at(g, e2[:, k], -q)
    g = unit(g); m = len(used); T = np.concatenate([np.stack([e2[:, 0], e2[:, 1] + m, e2[:, 1]], 1), np.stack([e2[:, 0], e2[:, 0] + m, e2[:, 1] + m], 1)]); P = np.vstack([a, b]); G = np.vstack([g, g]); f = (np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]) * G[T].sum(1)).sum(1) < 0; T[f] = T[f][:, ::-1]; car.add(P, G, T, wall, wallcol)
    if floor is not None: car.add(back, n, t, floor, floorcol, np.stack([p[:, 0] + p[:, 2], p[:, 1]], 1))

# ---------------------------------------------------------------- files
def octa(n): n = n / (np.abs(n).sum(1, keepdims=True) + 1e-9); x, y, z = n.T; sx, sz = np.where(x >= 0, 1, -1), np.where(z >= 0, 1, -1); x, z = np.where(y < 0, (1 - np.abs(z)) * sx, x), np.where(y < 0, (1 - np.abs(x)) * sz, z); return np.round(np.clip(np.stack([x, z], 1), -1, 1) * 32767).astype('<i2')
BODY, GALV = 12, 15 # M_CARBODY, M_GALV; 35 is M_TRIM, 13, 14, 21 are M_RUBBER, M_RIM, M_DISC
TRIM = {HEAD + 64: 10, SCREEN + 64: 5, DIALS + 64: 4, DIALS2: 4, DIAL_REV: 12, DIAL_V: 13, DIAL_BOOST: 11, DIAL_STILL: 11}
def pack(car, model=0, R=.335): # one mesh for the file: vertices shared only where everything agrees. Glass comes first and the mirrors last, as src/scene.h wants it. What the shaders need to know of a pane is where the wipers reach: its uv
    P, N, U = np.vstack(car.P), np.vstack(car.N), np.vstack(car.U); T, M, C = np.vstack(car.T), np.concatenate(car.M), np.vstack(car.C); ok = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) > 1e-10; T, M, C = T[ok], M[ok], C[ok]
    clear = np.isin(M, (GLASS, TINT) if car.lod else (GLASS, TINT, LENS)); o = np.argsort(np.where(clear, 0, np.where(M == MIRROR, 2, 1)), kind='stable'); T, M, C = T[o], M[o], C[o]; m = np.repeat(M, 3); i = T.ravel(); z = A(1, 1, -1)
    v = np.zeros(len(i), [('p', '<f4', 3), ('n', '<i2', 2), ('uv', '<f2', 2), ('mat', '<u4'), ('c', 'u1', 4)]); p, n, uv = P[i], N[i], U[i].copy(); g = np.isin(m, (GLASS, TINT)); side = np.abs(n[:, 0]) > .5; front = g & ~side & (n[:, 2] > 0)
    uv[g] = np.stack([-p[g, 2], p[g, 1] * 1.25], 1)
    if front.any(): y = p[front, 1]; mid = np.abs(p[front, 0]) < .4; k = np.polyfit(y[mid], p[front][mid, 2], 1)[0]; uv[front] = np.stack([p[front, 0], (y - y[mid].min()) * math.hypot(1, k)], 1)
    v['p'] = p * z; v['n'] = octa(n * z); v['uv'] = uv; mat = BODY | m << 8; w = m >= 64; mat[w] = 35 | m[w] << 8
    for a, b in TRIM.items(): mat[m == a] = 35 | b << 8
    for a, b in ((MIRROR, GALV | (model + 1) << 8), (TYRE, 13 | round(R * 1000) << 8), (RIMC, 14 | 3 << 8), (DISC, 21)): mat[m == a] = b
    v['mat'] = mat; v['c'][:, :3] = np.round(np.sqrt(np.clip(np.repeat(C, 3, 0), 0, 1)) * 255); v['c'][:, 3] = np.where(np.isin(m, (DIALS2, DIAL_BOOST)), 0, 255) # colours are stored as square roots
    _, first, inv = np.unique(v.view(np.dtype((np.void, v.itemsize))), return_index=True, return_inverse=True); rank = np.argsort(np.argsort(first)); return v[np.sort(first)], rank[inv.ravel()].reshape(-1, 3)[:, ::-1], int(clear.sum()) * 3, int((M == MIRROR).sum()) * 3
def write(path, models): # NSC1: 16 bytes a vertex and 2 an index. Places are 16-bit steps through the box round the mesh (under 0.1 mm), material and colour come from a list
    with open(path, 'wb') as o:
        o.write(b'NSC1' + struct.pack('<I', len(models)))
        for name, (v, i, clear, seen) in models:
            lo, hi = v['p'].min(0), v['p'].max(0); pal, k = np.unique(np.stack([v['mat'], v['c'].copy().view('<u4').ravel()], 1), axis=0, return_inverse=True); assert len(pal) < 65536; q = np.zeros(len(v), [('p', '<u2', 3), ('k', '<u2'), ('n', '<i2', 2), ('uv', '<f2', 2)]); q['p'] = np.round((v['p'] - lo) / np.maximum(hi - lo, 1e-9) * 65535); q['k'] = k.ravel(); q['n'] = v['n']; q['uv'] = v['uv']
            o.write(name.encode().ljust(24, b'\0') + struct.pack('<5I6f', len(v), i.size, clear, seen, len(pal), *lo, *hi)); o.write(pal.astype('<u4').tobytes()); o.write(q.tobytes()); o.write(i.astype('<u2' if len(v) < 65536 else '<u4').tobytes())

# ---------------------------------------------------------------- the usual way to describe a body
class Body: # curves over s unless said otherwise. bonnet: top on the centre line, wing: top above the wheels, x0, x1: where one goes over into the other; wide: half width at its widest, at height yw; up, low: how fast the side draws in above and below;
    # nose, tail: s of the front and rear end over y; sweepF, sweepR: how far they draw back over x; roof, cab: height of the roof and half width of the cabin at the belt; lean: how much narrower it gets per metre of height
    def __init__(s, **k): s.__dict__.update(dict(yw=.55, up=.5, low=.35, crown=.05, rcrown=.10, kside=.09, kend=.06, kbot=.05, kroof=.10, kcab=.06, x0=.35, x1=.70, belt=.95, lean=.55, lean2=0, arch=.398, extra=None, lip=.012, cabf=1.1, cabe=-2, cabr=None)); s.__dict__.update(k)
    def __call__(b, p):
        x, y, s = np.abs(p[..., 0]), p[..., 1], p[..., 2]; q = np.stack([x, y, s], -1); W = b.wide(s) - np.where(y > b.yw, b.up, b.low) * (y - b.yw) ** 2; wd = np.minimum(np.hypot(s - b.wbF, y - b.R), np.hypot(s + b.wbR, y - b.R)); W = W + b.lip * gauss(wd - b.arch - .012, .03) * (y > .2)
        if hasattr(b, 'flank'): W = W + b.flank(s, y)
        t = ss(b.x0, b.x1, x); T = b.bonnet(s) * (1 - t) + b.wing(s) * t - b.crown * x * x
        if hasattr(b, 'deck'): T = T + b.deck(x, s)
        d = smax(x - W, (y - T) * .92, b.kside); d = smax(d, np.maximum(b.bottom(s) - y, -9), b.kbot); d = smax(d, smax((s - b.nose(y) + b.sweepF(x)) * .8, (b.tail(y) + b.sweepR(x) - s) * .8, .01), b.kend)
        cw = b.cab(s) - np.where(y > b.belt, b.lean * (y - b.belt) + b.lean2 * (y - b.belt) ** 2, np.where(y > b.belt - .12, b.lean * (y - b.belt), 1.1 * (b.belt - .12 - y) - .12 * b.lean)); # below the belt the cabin shrinks away inside the hull
        c = smax((x - cw) * .88, (y - b.roof(s) + b.rcrown * x * x) * .85, b.kroof)
        if b.cabr is not None: c = smax(c, (b.cabr(y) + .10 * x * x - s) * .9, .06)
        c = np.maximum(c, np.maximum(s - b.cabf, b.cabe - s)); d = smin(d, c, b.kcab)
        return b.extra(d, q) if b.extra else d
class Sheet: # turns pixels of a design sheet into metres
    def __init__(s, k, mid, ground, front, rear): s.k, s.mid, s.g, s.f, s.r = k, mid, ground, front, rear # front, rear: (scale, centre, ground)
    def side(s, *P, r=.02): return outline(*[((s.mid - q[0]) * s.k, (s.g - q[1]) * s.k, *(q[2:])) for q in P], r=r)
    def front(s, *P, r=.02): return outline(*[((q[0] - s.f[1]) * s.f[0], (s.f[2] - q[1]) * s.f[0], *(q[2:])) for q in P], r=r)
    def rear(s, *P, r=.02): return outline(*[((q[0] - s.r[1]) * s.r[0], (s.r[2] - q[1]) * s.r[0], *(q[2:])) for q in P], r=r)

# ---------------------------------------------------------------- parts that every car has
def wells(car, K, b, x=.52): # wheel arches: the skin inside the arch goes, a rolled edge and a liner take its place
    for c in (b.wbF, -b.wbR):
        F = lambda p, c=c: np.hypot(p[..., 2] - c, p[..., 1] - b.R) - b.arch; low = lambda p: x - np.abs(p[..., 0]); n = (36, 20, 12)[car.lod]; lo = max(float(b.bottom(c + b.arch)), float(b.bottom(c - b.arch)), float(b.bottom(c))) + .025; t0 = math.asin((lo - b.R) / b.arch)
        a = np.linspace(t0, math.pi - t0, n); e, _ = K.trace(SIDE, np.stack([c + np.cos(a) * b.arch, b.R + np.sin(a) * b.arch], 1)); K.near(F, K.step(oval((0, 0), b.arch, b.arch))); K.cut(F, np.abs(K.mids()[:, 0]) > x - .02); K.cut(low, K.inside(F)); K.drop(K.inside(F) & K.inside(low))
        q = np.stack([c + np.cos(a) * (b.arch + .006), b.R + np.sin(a) * (b.arch + .006)], 1); f = np.stack([np.full(n, x), q[:, 1], q[:, 0]], 1); i = e - (.014, 0, 0); nn = np.stack([np.zeros(n), -np.sin(a), -np.cos(a)], 1); T = []
        for k in range(n - 1): T += [(k, k + 1, k + n + 1), (k, k + n + 1, k + n)]
        T = np.array(T); T = T if (np.cross(i[1] - e[0], i[0] - e[0]) @ nn[0]) < 0 else T[:, ::-1]
        for u, v, part in ((e, i, PAINT), (i, f, UNDER)): car.add(np.vstack([u, v]), np.vstack([nn, nn]), T, part, (1, 1, 1) if part == PAINT else (.2, .2, .2), None, True)
        car.add(np.vstack([[(x, b.R, c)], f]), np.tile(A(1, 0, 0), (n + 1, 1)), [(0, 2 + k, 1 + k) if np.cross(f[1] - f[0], A(x, b.R, c) - f[0])[0] < 0 else (0, 1 + k, 2 + k) for k in range(n - 1)], UNDER, (.2, .2, .2), None, True)
def shell(car, K, y0, d=.028, part=HEAD, col=(.1, .1, .11)): # lining behind the pillars and the roof, seen through the windows
    k = Skin(K.f, (-1.05, y0 - .1, K.lo[2]), K.hi, (.05, .08, .1)[car.lod], part, -d, (.04, .08, .1)[car.lod])
    for view, P, where in K.holes: k.area(view, P, 99, on=(part,), where=where, face=.1)
    f = lambda p: y0 - p[..., 1]; k.cut(f, np.ones(len(k.T), bool)); w = k.inside(f) & (k.part == part); p, n, t, _ = k.copy(w); car.inside = True; car.add(p, -n, t[:, ::-1], part, col); car.inside = False
def pane(car, K, view, P, part=GLASS, rim=.022, sink=.003, where=None, face=.15, frame=0, framepart=BLACK, deep=.03): # window: gap, black border, glass; and the edge of the opening behind it
    K.holes.append((view, P, where))
    if frame: K.area(view, P, framepart, where=where, face=face, grow=frame)
    k = 200 + len(K.jobs); K.area(view, P, k, on=(PAINT, framepart), rim=rim, rimpart=BLACK, sink=sink, where=where, face=face)
    def job(w):
        if car.lod < 2: p, n, t, u = K.copy(w); pocket(car, (p - n * .004, n, t, u), -unit(view.d) * deep, SEAL, None, (.02, .02, .02))
        K.part[w] = part
    K.jobs.append((k, job)); return k
def hollow(car, K, view, P, d, wall=PLASTIC, floor=HONEY, lens=None, on=(PAINT,), where=None, face=.15, rim=0, rimpart=BLACK, wallcol=(1, 1, 1)): # opening in the skin with a depth; lens: what closes it at the surface
    k = 200 + len(K.jobs); K.area(view, P, k, on=on, rim=rim, rimpart=rimpart, where=where, face=face)
    def job(w):
        if car.lod == 2: K.part[w] = lens if lens is not None else floor; return
        p, n, t, u = K.copy(w)
        for sg in (1, -1): # the two sides separately, as the vector is mirrored; what crosses the middle goes straight back
            g = p[t].mean(1)[:, 0] * sg > 0 if abs(d[0]) > 1e-6 else np.full(len(t), sg > 0)
            if g.any(): v, inv = np.unique(t[g], return_inverse=True); pocket(car, (p[v], n[v], inv.reshape(-1, 3), u), d, wall, floor, wallcol)
        shut = lens is not None and (car.lod == 0 or lens != LENS) # from afar the lamps show best without their clear cover
        if shut: K.part[w] = lens
        else: K.drop(K.part == k)
    K.jobs.append((k, job)); return k
def bar(car, K, view, a, b, r, part, n=8, off=0, col=(1, 1, 1), flat=1.0, seg=6): # rod between two points of a view, following the skin, left and right
    u = np.linspace(0, 1, n)[:, None]; q, m = K.trace(view, A(*a) * (1 - u) + A(*b) * u, off); car.tube(q, r, part, col, seg, mirror=min(a[0], b[0]) > .001 or view is SIDE, flat=flat, up=m)
def badge(car, c, n, up, polys, h=.004): # emblem: polygons (points across, up in metres; part; colour), each one a little higher than the last
    n = unit(A(*n)); u = unit(np.cross(A(*up), n)); v = np.cross(n, u)
    for k, (P, part, col) in enumerate(polys):
        P = np.asarray(P, float); z = h * (k + 1) / len(polys) + .001; top = A(*c) + P[:, :1] * u + P[:, 1:] * v + n * z; m = len(P); area = (P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1)).sum(); I = ears(P if area > 0 else P[::-1]); top = top if area > 0 else top[::-1]; car.add(top, np.tile(n, (m, 1)), I, part, col)
        if car.lod == 0: car.flatfaces(np.vstack([top, top - n * (z + .003)]), [(i, i + m, (i + 1) % m + m, (i + 1) % m) for i in range(m)], part, np.asarray(col) * .8)
def ears(P): # triangles of a simple polygon, anticlockwise
    I = list(range(len(P))); T = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(I) > 3:
        for i in range(len(I)):
            a, b, c = I[i - 1], I[i], I[(i + 1) % len(I)]
            if cr(P[a], P[b], P[c]) > 0 and not any(cr(P[a], P[b], P[q]) >= 0 and cr(P[b], P[c], P[q]) >= 0 and cr(P[c], P[a], P[q]) >= 0 for q in I if q not in (a, b, c)): T.append((a, b, c)); I.pop(i); break
        else: I.pop(0)
    return T + [tuple(I)]
def plate(car, y, s, back=True): # number plate: the picture comes from the sign atlas
    k = -1 if back else 1; h = A((-.165, y - .082, s + k * .004), (.165, y - .082, s + k * .004), (.165, y + .082, s + k * .004), (-.165, y + .082, s + k * .004)); car.add(h, [(0, 0, k)] * 4, [(0, 2, 1), (0, 3, 2)] if back else [(0, 1, 2), (0, 2, 3)], PLATE, (1, 1, 1), [(0, 1), (1, 1), (1, 0), (0, 0)] if back else [(1, 1), (0, 1), (0, 0), (1, 0)]); car.box((0, y, s - k * .004), (.176, .092, .006), PLASTIC)
def lip(h, sharp, n): a = np.arange(n) * 2 * math.pi / n; e = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** sharp * h[0], np.sign(np.sin(a)) * np.abs(np.sin(a)) ** sharp * h[1]], 1); d = np.roll(e, -1, 0) - np.roll(e, 1, 0); return e, unit(np.stack([d[:, 1], -d[:, 0]], 1)) # a mirror's edge and which way is out
def glass_mirror(car, c, eye, look, h, R, sharp, deep, shrink=.9, rim=.006): # glass aimed from the driver's eye along `look`, slightly convex, in a raised black frame `rim` wide, with its case. R is known to mirrorG() in shaders/3_raster.metal
    n = unit(unit(eye - c) + unit(look)); u = unit(np.cross(A(0, 1, 0), n)); v = np.cross(n, u); N = 32; e, w = lip(h, sharp, N); q = np.vstack([[(0, 0)], e * .5, e]); P = c + q[:, :1] * u + q[:, 1:] * v - n * ((q ** 2).sum(1) / (2 * R))[:, None]; M = unit(n + (q[:, :1] * u + q[:, 1:] * v) / R)
    T = [(0, 1 + i, 1 + (i + 1) % N) for i in range(N)]
    for i in range(N): j = (i + 1) % N; T += [(1 + i, 1 + N + i, 1 + N + j), (1 + i, 1 + N + j, 1 + j)]
    car.add(P, M, T, MIRROR, (1, 1, 1), q); w = w[:, :1] * u + w[:, 1:] * v; E = c + e[:, :1] * u + e[:, 1:] * v; car.loft([P[-N:] - n * .001] + [E + w * rim * a + n * b for a, b in ((-.05, .0022), (.30, .0036), (.75, .0030), (1, .0002), (1, -.010))], PLASTIC, caps=False)
    if deep: r0 = E - n * .010 + w * rim; r1 = c + e[:, :1] * shrink * u + e[:, 1:] * shrink * v - n * deep; car.loft([r0, r0 * .3 + r1 * .7 - n * .002, r1], PLASTIC, caps=True)
def door_mirror(car, c, h, foot, eye, part=PAINT, low=None, sharp=.70, rise=0): # housing (centre, half sizes) that grows out of the frame of its glass, so the edge can never cover the glass; stalk down to `foot` on the door. low: the part of its underside, rise: how far its tip climbs
    c, h, foot = A(*c), A(*h), A(*foot); g = c - (0, 0, h[2] * .5); n = unit(unit(eye - g) + unit(A(.10, -.05, -1))); u = unit(np.cross(A(0, 1, 0), n)); v = np.cross(n, u); u, v = (u, v) if u[0] > 0 else (-u, v); m = (32, 20, 12)[car.lod]; e, w = lip(h[:2] * .86, sharp, m); R = []; back = unit(A(-.18, 0, 1)) # forward and a little inwards, as the air goes
    for d, k, q in ((.0, .0062, 1), (.03, .0105, 1), (.16, .0125, 1), (.42, .0110, 1), (.72, .005, .97), (1.0, 0, .87), (1.25, 0, .68), (1.42, 0, .42), (1.50, 0, .004)): t = ss(0, .6, d); f = e * q + w * k; f[:, 1] += t * rise * ss(-.2, 1, f[:, 0] / h[0]) ** 2 * h[1]; R.append(g + f[:, :1] * u + f[:, 1:] * v + d * h[2] * (back * t - n * (1 - t)))
    R = np.array(R)[:: (1, 1, 2)[car.lod]]; dark = (e[:, 1] + np.roll(e, -1, 0)[:, 1]) / 2 < -h[1] * .30; car.loft(R, part if low is None else np.repeat(np.tile(np.where(dark, low, part), len(R) - 1), 2), caps=False, mirror=True)
    o = g + back * h[2] * .62; car.tube([foot, foot * .45 + (o - v * h[1] * .72) * .55, o - v * h[1] * .60], [.024, .017, .021], PLASTIC, flat=1.7, mirror=True, up=(0, 0, 1))
    if car.lod < 2: [glass_mirror(car, g * (sg, 1, 1), eye, A(sg * .10, -.05, -1), h[:2] * .86, 1.4, sharp, 0, rim=.0070) for sg in (1, -1)]
    return R[:, (np.nonzero(dark)[0][-1] + 1) % m] # the edge of the dark part on the outside
def wheel(lod, R, r, w=.245, spokes=5, twin=True, style=None, dark=.0, disc=.18, cap=None, face=.012, width=(.030, .020), split=.13, dish=.02, col=(.62, .62, .64), bolts=5): # outer face at +x. R tyre, r rim radius; split: angle between the two arms of a twin spoke
    c = Car(lod); h = w / 2; n = 56; k = R - r; T = c.lathe
    T([(-h + .012, r), (-h - .004, r + k * .30), (-h + .002, r + k * .62), (-h + .022, R - .012), (-h + .05, R - .002), (0, R), (h - .05, R - .002), (h - .022, R - .012), (h - .002, r + k * .62), (h + .004, r + k * .30), (h - .012, r)], n, TYRE)
    lip = h - .010; T([(lip - .004, r + .006), (lip + .004, r + .004), (lip + .005, r - .004), (lip - .006, r - .012), (lip - .05, r - .020), (-h + .02, r - .016), (-h + .012, r)], n, RIMC, col) # flange and barrel
    X = lip - face; hub = .052
    def arm(a0, a1, w0, w1):
        rs = np.linspace(hub * .75, r - .008, 3 if lod else 6); R_ = []
        for q in rs: t = (q - rs[0]) / (rs[-1] - rs[0]); a = a0 + (a1 - a0) * t; wd = w0 + (w1 - w0) * min(1, t * 1.4) + .012 * ss(.86, 1, t); x = X - dish * (1 - t) ** 2 - .006 * (1 - t); d = A(0, math.cos(a), math.sin(a)); s_ = A(0, -math.sin(a), math.cos(a)); th = .030 + .016 * t; R_.append([A(x - .005, 0, 0) + d * q - s_ * wd * .5, A(x, 0, 0) + d * q - s_ * wd * .30, A(x, 0, 0) + d * q + s_ * wd * .30, A(x - .005, 0, 0) + d * q + s_ * wd * .5, A(x - th, 0, 0) + d * q + s_ * wd * .42, A(x - th, 0, 0) + d * q - s_ * wd * .42])
        R_ = np.array(R_); m = R_.shape[1]
        for i in range(m): # each side its own surface, for crisp edges
            j = (i + 1) % m; q = np.stack([R_[:, i], R_[:, j]], 1); g = np.cross(q[-1, 0] - q[0, 0], q[0, 1] - q[0, 0]); mid = R_.mean((0, 1)); g = unit(g); g = g if g @ (q.mean((0, 1)) - mid) > 0 else -g; t = []
            for e in range(len(q) - 1): a, b, c_, d_ = e * 2, e * 2 + 1, e * 2 + 3, e * 2 + 2; t += [(a, b, c_), (a, c_, d_)]
            P = q.reshape(-1, 3); t = np.array(t); f = (np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]) * g).sum(1) < 0; t[f] = t[f][:, ::-1]; c.add(P, np.tile(g, (len(P), 1)), t, RIMC, np.asarray(col) * (1 if i in (0, 1, 2) else 1 - dark))
    for i in range(spokes):
        a = i * 2 * math.pi / spokes + math.pi / 2
        if twin:
            for sg in (-1, 1): arm(a + sg * split * .9, a + sg * split, *width)
        else: arm(a, a + style if style else a, *width)
    T([(X - .06, hub + .012), (X - dish - .012, hub + .012), (X - dish - .004, hub + .004), (X - dish - .002, .034), (X - dish - .008, .031)], 28, RIMC, col); c.disc((X - dish - .004, 0, 0), (1, 0, 0), .032, RIMC if lod else ENAMEL, (.03, .03, .03), 24, dome=.004)
    if cap and lod == 0: badge(c, (X - dish + .000, 0, 0), (1, 0, 0), (0, 1, 0), cap, .003)
    if lod == 0:
        for i in range(bolts): a = (i + .5) * 2 * math.pi / bolts; T([(X - dish - .02, .010), (X - dish - .004, .010), (X - dish - .002, .007), (X - dish - .008, .0001)], 6, CHROME, at=(0, .047 * math.cos(a) * 1.0, .047 * math.sin(a)))
    xd = -.012; T([(xd - .014, .07), (xd - .014, disc), (xd + .014, disc), (xd + .014, .085)], 40, DISC, smooth=False); T([(xd + .014, .088), (xd + .034, .082), (xd + .036, .02)], 24, UNDER, (.1, .1, .1)); T([(-h + .02, r - .02), (-h + .018, .05)], 24, UNDER, (.03, .03, .03)); return c
def caliper(lod, disc=.18, col=(.7, .05, .03), at=1.95): # stands still beside the turning disc; +x is outside
    c = Car(lod); a = np.linspace(at - .48, at + .48, 7); R_ = []
    for t in a: d = A(0, math.cos(t), math.sin(t)); k = 1 - .22 * abs(t - at) / .48; R_.append([d * (disc + .026) + A(-.05 * k, 0, 0), d * (disc + .026) + A(.030 * k, 0, 0), d * (disc + .008) + A(.044 * k, 0, 0), d * (disc - .062 * k) + A(.044 * k, 0, 0), d * (disc - .070 * k) + A(.030, 0, 0), d * (disc - .070 * k) + A(-.05, 0, 0)])
    c.loft(R_, CALIPER, col); return c
