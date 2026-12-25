# Plants, stones and waterfalls of the big map. Everything stands around its middle on the ground (centre=True); trees go 0.4-0.6 m, rocks 1.5-3 m below it.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector, noise as NZ
TAU = 2 * math.pi
rng = lambda *k: random.Random(' '.join(map(str, k)))
def mul(c, g): return tuple(min(1, x * g) for x in c)
def mixc(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def lerp(a, b, t): return a + (b - a) * t
def smooth(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def ang(a): return V(math.cos(a), 0, math.sin(a))
def rv(r): return V(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)).normalized()

# ------------------------------------------------------------ building blocks of plants
def limb(m, pts, rad, n, col, par=0, flare=0, mat='BARK', lobes=5, tip=False): # one unbroken bent tube; flare: how much the lowest ring spreads into roots
    pts = [Vector(p) for p in pts]; vs = []; fs = []; u = None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if u is None: u = d.cross(V(0, 1, 0) if abs(d.y) < .9 else V(1, 0, 0)).normalized()
        u = (u - d * u.dot(d)).normalized(); w = d.cross(u); f = flare * math.exp(-max(0, p.y + .1) * 2.6 / max(rad[0] * 3, .3)) if flare else 0
        for k in range(n): a = TAU * k / n; q = rad[i] * (1 + f * (.55 + .75 * max(0, math.cos(a * lobes + 1)))); vs.append(p + (u * math.cos(a) + w * math.sin(a)) * q)
    for i in range(len(pts) - 1): fs += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    if tip: fs.append([(len(pts) - 1) * n + k for k in range(n)])
    m.mesh(vs, fs, mat, col, par)
def curve(a, b, c, n): return [a.lerp(b, k / n).lerp(b.lerp(c, k / n), k / n) for k in range(n + 1)] # arc from a to c, pulled towards b
def card(m, p, nrm, s, cells, col, par, r, long=1): # a piece of twig: cells x cells leaves cut out by the shader
    a = nrm.cross(rv(r)).normalized() * s; b = a.cross(nrm).normalized() * s * long; i, j = r.randrange(60) * 9, r.randrange(60) * 9; v = cells * long
    f = nrm * s * r.uniform(-.42, -.12); q = [a * r.uniform(-.28, .28) + b * r.uniform(-.28, .28) for _ in range(4)] # folded and out of square, so that the leaves do not stand in rows
    m.poly([p - a - b + q[0] + f, p + a - b + q[1], p + a + b + q[2] + f, p - a + b + q[3]], 'LEAF', col, par, [(i, j), (i + cells, j), (i + cells, j + v), (i, j + v)])
def tuft(m, p, d, L, wd, col, r): # flat needle tuft or fern leaflet
    s = d.cross(rv(r)).normalized() * wd; m.poly([p - s, p + s, p + d * L + s, p + d * L - s], 'LEAF', col, 1, [(-1, 0), (1, 0), (1, 1), (-1, 1)])
def ball(m, c, h, col, n=6, rings=3, mat='LEAF', half=False): # small closed or half round body
    c = V(*c); h = V(h, h, h) if not hasattr(h, '__len__') else V(*h); vs = [c + V(0, h.y, 0)]; fs = []; e = math.pi * (.5 if half else 1)
    for j in range(1, rings + (1 if half else 0)):
        t = e * j / rings; vs += [c + V(math.cos(TAU * k / n) * math.sin(t) * h.x, math.cos(t) * h.y, math.sin(TAU * k / n) * math.sin(t) * h.z) for k in range(n)]
        for k in range(n):
            q = (k + 1) % n
            if j == 1: fs.append((0, 1 + q, 1 + k))
            else: o = 1 + (j - 2) * n; fs.append((o + k, o + q, o + n + q, o + n + k))
    if not half: o = 1 + (rings - 2) * n; vs.append(c - V(0, h.y, 0)); fs += [(o + k, o + (k + 1) % n, len(vs) - 1) for k in range(n)]
    m.mesh(vs, fs, mat, col)
def far_crown(m, blobs, col, a0=.3, n=3, top=True): # crossed cards, each as wide as the crown is from its side
    y0, y1 = min(q.y - ry for q, rx, ry in blobs), max(q.y + ry for q, rx, ry in blobs); mid, hy = (y0 + y1) / 2, (y1 - y0) / 2 / .90; uv = [(-1, .15), (1, .15), (1, 1.01), (-1, 1.01)]
    for k in range(n):
        d = ang(a0 + k * math.pi / n); lo, hi = min(q.dot(d) - rx for q, rx, ry in blobs), max(q.dot(d) + rx for q, rx, ry in blobs); s = ang(a0 + k * math.pi / n + math.pi / 2); off = sum(q.dot(s) for q, *_ in blobs) / len(blobs); c, h = d * (lo + hi) / 2 + s * off, d * (hi - lo) / 2 / .92
        m.poly([c - h + V(0, mid - hy, 0), c + h + V(0, mid - hy, 0), c + h + V(0, mid + hy, 0), c - h + V(0, mid + hy, 0)], 'LEAF', mul(col, [.94, 1.05, 1][k % 3]), 5, uv)
    if top:
        X = [min(q.x - rx for q, rx, ry in blobs), max(q.x + rx for q, rx, ry in blobs)]; Z = [min(q.z - rx for q, rx, ry in blobs), max(q.z + rx for q, rx, ry in blobs)]; y = lerp(y0, y1, .62); m.poly([(X[0], y, Z[1]), (X[1], y, Z[1]), (X[1], y, Z[0]), (X[0], y, Z[0])], 'LEAF', col, 5, uv)
def far_trunk(m, p, q, r0, r1, col, par=0, n=2, mat='BARK'):
    for k in range(n): d = ang(.4 + k * math.pi / 2); m.poly([p - d * r0, p + d * r0, q + d * r1, q - d * r1], mat, col, par)
# ------------------------------------------------------------ trees grown from a skeleton: trunk, limbs, branches, twigs, and leaves only where twigs are, which leaves real gaps
def leafy(m, r, p, d, up, L, W, n, col, par): # a leafy twig is one triangle that runs out to its tip. Its two long sides follow the rows of cut-out leaves (n along each), so only the hidden inner end slices any
    s = d.cross(up).normalized(); i, k = r.randrange(80) * 9, r.randrange(80) * 9; m.poly([p + d * L, p - s * W, p + s * W * r.uniform(.8, 1.2)], 'LEAF', col, par, [(0, 1), (-1, 0), (1, 0)] if par == 1 else [(i, k), (i + n, k), (i, k + n)]) # kind 1: feathered instead of single leaves
class Crown: # the space the leaves of a tree reach: an egg with uneven sides
    def __init__(s, seed, c, rx, up, dn, wild=.20): s.c, s.rx, s.up, s.dn, s.wild, s.o = V(*c), rx, up, dn, wild, V(*(rng(seed, 'egg').uniform(0, 90) for _ in range(3)))
    def out(s, p): q = p - s.c; h = q.y / (s.up if q.y > 0 else s.dn); f = math.sqrt((q.x * q.x + q.z * q.z) / s.rx ** 2 + h * h); return f / (1 + s.wild * NZ.noise(q.normalized() * 1.9 + s.o) * 1.6) if q.length > .01 else 0
    def reach(s, p, d): # how far a branch from p along d stays or comes back inside
        return max((k * .15 for k in range(1, 80) if s.out(p + d * (k * .15)) < 1), default=0)
def grown(seed, T, R, E, limbs, start, rise, sub=5, twig=5, spread=.9, arch=.25, wob=.10, size=.62, flatness=.75, limbr=.55, stretch=1.0): # -> wood [(points, radii, order)], twigs [(point, direction, up, size, limb, light 0..1)]
    r = rng(seed, 'grow'); W = [(T, R, 0)]; S = []; seg = [(b - a).length for a, b in zip(T, T[1:])]; tot = sum(seg); y0, y1 = E.c.y - E.dn, E.c.y + E.up
    def at(t):
        x = t * tot
        for i, l in enumerate(seg):
            if x <= l or i == len(seg) - 1: k = min(1, x / l); return T[i].lerp(T[i + 1], k), lerp(R[i], R[i + 1], k)
            x -= l
    def path(o, d, L, n, lift): # a branch bends towards the light and wanders
        P = [o]; e = d
        for k in range(n): e = (e + V(0, lift / n, 0) + rv(r) * wob).normalized(); P.append(P[-1] + e * (L / n))
        return P
    def leaf(p, d, limb, s): u = (V(0, 1, 0) * flatness + rv(r) * (1.05 - flatness) + (p - E.c).normalized() * .30).normalized(); o = E.out(p); S.append((p, (d + V(0, .05, 0)).normalized(), u, size * s * r.uniform(.82, 1.2), limb, min(1, max(0, .52 * smooth(y0, y1, p.y) + .48 * smooth(.35, 1.0, o)))))
    a0 = r.uniform(0, TAU)
    for k in range(limbs):
        u = (k + .5) / limbs; o, rad = at(lerp(start, 1, u ** .9)); el = lerp(rise[0], rise[1], u) + r.uniform(-.14, .14); a = a0 + k * 2.39996 + r.uniform(-.3, .3); d = ang(a) * math.cos(el) + V(0, math.sin(el), 0); L = E.reach(o, (d + V(0, arch * .5, 0)).normalized()) * r.uniform(.80, 1.0) * stretch
        if L < .7: continue
        q0 = min(rad * .92, rad * limbr * r.uniform(.85, 1.15) + .004 * L); P = path(o, d, L, 5, arch); W.append((P, [lerp(q0, .014, (i / 5) ** .75) for i in range(6)], 1)); nb = max(2, round(sub * min(1.5, L / (.55 * E.rx))))
        for b in range(nb):
            t = lerp(.26, .96, (b + r.uniform(.1, .9)) / nb); p, dr = along(P, t); side = (V(-dr.z, 0, dr.x).normalized() * (1 if b & 1 else -1) + V(0, r.uniform(-.25, .55), 0)).normalized(); e = (dr * (1 - spread * .5) + side * spread).normalized(); l = min(E.reach(p, e) * 1.02 + .15, L * lerp(.62, .30, t) * r.uniform(.8, 1.2));
            if l < .25: l = .25
            Q = path(p, e, l, 3, arch * .6); q1 = max(.009, lerp(q0, .014, t ** .75) * .55); W.append((Q, [q1, q1 * .7, q1 * .42, .006], 2))
            for c in range(twig):
                v = lerp(.25, 1, (c + r.random() * .7) / max(1, twig - .3)); v = min(v, 1); g, dg = along(Q, v); sd = (V(-dg.z, 0, dg.x).normalized() * (1 if c & 1 else -1) + V(0, r.uniform(-.3, .4), 0)); f = (dg + sd * (.95 if v < .93 else .15)).normalized(); leaf(g, f, k, 1)
        for c in range(max(2, twig // 2)): p, dr = along(P, r.uniform(.72, 1)); leaf(p, (dr + rv(r) * .5).normalized(), k, 1)
    return W, S
def grouped(S, n): # neighbouring twigs of the same limb drawn as one: point, direction, up, half width, length, limb, light
    g = max(1, math.ceil(len(S) / n)); out = []; i = 0
    while i < len(S):
        j = i + 1; c = S[i][0]
        while j < min(len(S), i + g) and S[j][4] == S[i][4] and (S[j][0] - c).length < S[i][3] * 2.2: j += 1
        q = S[i:j]; i = j; c = sum((s[0] + s[1] * s[3] * .5 for s in q), V(0, 0, 0)) / len(q); d = sum((s[1] for s in q), V(0, 0, 0)); d = d.normalized() if d.length > .05 else q[0][1]; u = sum((s[2] for s in q), V(0, 0, 0)).normalized(); z = sum(k[3] for k in q) / len(q) * len(q) ** .36; out.append((c, d, u, z * .70, z * 1.30, q[0][4], sum(k[5] for k in q) / len(q)))
    return out
def far_tree(m, S, col, seed, grow=1.07, lit=(.70, 1.12)): # 10 triangles: two crossed cards as wide as the crown really is on each side, and its three outermost masses, so lumps and gaps stay where they are
    body, tops = col if len(col) == 2 else (col, col); r = rng(seed, 'far'); P = [s[0] + s[1] * s[3] * .5 for s in S]; mid = sum(P, V(0, 0, 0)) / len(P); y0, y1 = min(p.y for p in P), max(p.y for p in P); a0 = r.uniform(0, 3); uv = [(-1, .15), (1, .15), (1, 1.01), (-1, 1.01)]; C = [max(P, key=lambda p: (p - mid).length)]
    def one(g, c, d, up, k, col): X = sorted((p - c).dot(d) for p in g); Y = sorted((p - c).dot(up) for p in g); e = len(g) // 40; x0, x1, z0, z1 = X[e] - .5, X[-1 - e] + .5, Y[e] - .4, Y[-1 - e] + .5; o = c + d * (x0 + x1) / 2 + up * (z0 + z1) / 2; w, h = d * (x1 - x0) / 2 * grow, up * (z1 - z0) / 2 * grow; m.poly([o - w - h, o + w - h, o + w + h, o - w + h], 'LEAF', mul(col, k), 5, uv)
    for k in (0, 1): one(P, mid, ang(a0 + k * math.pi / 2), V(0, 1, 0), [.93, 1.0][k], body)
    while len(C) < 3: C.append(max(P, key=lambda p: min((p - c).length for c in C)))
    for k, c in enumerate(C):
        g = sorted(P, key=lambda p: (p - c).length)[:len(P) // 3]; c = sum(g, V(0, 0, 0)) / len(g); d = ang(a0 + math.pi / 4 + k * math.pi / 3); up = (V(0, 1, 0) + d.cross(V(0, 1, 0)) * (.6 if k & 1 else -.6)).normalized(); one(g, c, d, up, lerp(*lit, (c.y - y0) / (y1 - y0)), tops)
def dress(m, lod, seed, S, count, cell, cols, par, lit=(.45, 1.08), wide=.52, shade=(.80, 1.16), tone=.25, hue=None, fan=.95): # the leaves of a skeleton. count: triangles; cell: size of a leaf; hue(point, light) -> colour instead of cols
    r = rng(seed, 'leaf', lod); q = rng(seed, 'limb'); tint = [q.random() for _ in range(99)]; T = [(p + d * s * .5, d, u, s * .5, s, l, g) for p, d, u, s, l, g in S] if lod == 0 else grouped(S, count[1] / 2); n = len(T); e = cell[lod]
    for i in range(count[lod]):
        p, d, u, w, L, l, g = T[int(i * n / count[lod]) if count[lod] >= n else int((i + .5) * n / count[lod])]; s = d.cross(u).normalized(); a = r.uniform(-fan, fan); f = (d * math.cos(a) + s * math.sin(a) + u * r.gauss(0, .24)).normalized(); v = (u + rv(r) * .42).normalized(); z = L * r.uniform(.82, 1.25); o = p - d * L * .42 + s * (w * r.uniform(-.45, .45) + math.sin(a) * w * .3) + u * r.uniform(-.10, .10) * L
        c = hue(o, g, r) if hue else mixc(cols[0], cols[1], min(1, max(0, tint[l % 99] * .6 + .4 * g + r.uniform(-tone, tone)))); leafy(m, r, o, f, v, z, z * wide, max(2, round(z / e)), mul(c, lerp(lit[0], lit[1], g) * r.uniform(*shade)), par[lod])
def timber(m, lod, W, bark, par, sides=(11, 6, 4), flare=.9, budget=(900, 160), mat='BARK', lobes=5): # draws the wood, thickest first, until the budget is spent
    left = budget[lod]; W = sorted(W, key=lambda w: (w[2], -w[1][0]))
    for P, R, o in W:
        if lod: P, R = (P[::2] + ([P[-1]] if len(P) % 2 == 0 else []), R[::2] + ([R[-1]] if len(R) % 2 == 0 else [])) if o == 0 else (P[::len(P) // 2 + 1] + [P[-1]], R[::len(R) // 2 + 1] + [R[-1]])
        n = sides[o] if lod == 0 else [6, 3, 3][o]; n = max(3, n); c = (len(P) - 1) * n * 2
        if c > left: continue
        left -= c; limb(m, P, R, n, bark, par, flare if o == 0 else 0, mat, lobes)
def stem(seed, H, r0, r1, lean=(0, 0), wob=.10, n=8, y0=-.5): # the trunk: thick foot, bends that carry on
    r = rng(seed, 'stem'); P = [V(0, y0, 0), V(0, .04, 0), V(0, .5, 0)]; R = [r0 * 1.05, r0 * 1.02, r0 * .93]; q = V(0, 0, 0)
    for k in range(1, n + 1): t = k / n; q += V(r.uniform(-1, 1), 0, r.uniform(-1, 1)) * wob; P.append(V(lean[0] * t ** 1.6 + q.x, .5 + (H - .5) * t, lean[1] * t ** 1.6 + q.z)); R.append(lerp(r0 * .90, r1, t ** .85))
    return P, R
LEAFY = [(.240, .300, .185), (.315, .362, .220)] # the leaf picture (kind 3) makes this greener
# ------------------------------------------------------------ broadleaf trees
GREY, BROWN, DARK = (.34, .31, .27), (.36, .28, .20), (.24, .19, .15)
def camphor(v): # evergreen giant: a short thick trunk, limbs like arms, a wide crown that can close over a road
    s = 'camphor%d' % v; T, R = stem(s, [8.0, 6.6, 6.0][v], [.74, .60, .44][v], [.30, .25, .19][v], [(.3, -.25), (.2, 1.0), (-.6, .2)][v], .10); E = Crown(s, [(0, 8.6, 0), (.3, 7.6, 1.6), (-.3, 6.4, 0)][v], [9.6, 9.0, 6.0][v], [8.0, 6.4, 5.0][v], [4.4, 3.8, 3.2][v], .24)
    W, S = grown(s, T, R, E, [14, 13, 11][v], .36, (.12, 1.25), 6, 5, arch=.35, size=[1.12, 1.05, .82][v], flatness=.55, limbr=.62); return plantform(s, W, S, GREY, 0, LEAFY, (3050, 530), (.19, .23), (3, 3), (.27, .335, .175), (T[0], V(T[-1].x * .6, E.c.y, T[-1].z * .6), R[0], R[-1]))
def beech(v): # tall and vase shaped, like zelkova and beech in the mountains
    s = 'beech%d' % v; H = [17.5, 14.6, 9.5][v]; T, R = stem(s, H, [.46, .38, .20][v], [.10, .09, .05][v], [(.5, -.4), (-.5, .5), (.2, .3)][v], .09, 10); E = Crown(s, (T[6].x, [11.4, 9.6, 6.4][v], T[6].z), [7.0, 6.2, 3.5][v], [9.3, 7.8, 5.0][v], [6.2, 5.0, 3.9][v], .26)
    W, S = grown(s, T, R, E, [20, 19, 15][v], .30, (.25, 1.15), 5, 4, arch=.30, size=[1.0, .92, .72][v], flatness=.72, limbr=.50); return plantform(s, W, S, (.42, .40, .36), 2, [(.250, .315, .185), (.345, .390, .230)], (3050, 530), (.18, .22), (3, 3), (.295, .36, .18), (T[0], V(T[-1].x * .5, E.c.y + 2, T[-1].z * .5), R[0], R[6]))
def joined(parts): # several stems as one plant
    W, S = [], []
    for k, (w, s) in enumerate(parts): W += w; S += [(p, d, u, z, l + k * 13, g) for p, d, u, z, l, g in s]
    return W, S
def plantform(seed, wood, S, bark, bpar, cols, count, cell, par, far=None, foot=None, budget=(860, 160), flare=.9, mat='BARK', sides=(11, 6, 4), extra=None, **k): # any skeleton as a model with two or three levels
    def make(lod):
        m = M()
        if lod == 2: far_tree(m, S, far, seed); far_trunk(m, *foot, bark, bpar, 1, mat); return m
        timber(m, lod, wood, bark, bpar, flare=flare, budget=budget, mat=mat, sides=sides); dress(m, lod, seed, S, count, cell, cols, par, **k); extra and extra(m, lod); return m
    return make
PINK = [(.88, .70, .75), (.97, .87, .89)]
def cherry(v): # 0 old and spreading, 1 weeping, 2 young and upright
    s = 'cherry%d' % v
    if v != 1:
        T, R = stem(s, [3.6, 0, 3.4][v], [.30, 0, .13][v], [.13, 0, .05][v], [(.5, .2), 0, (.1, -.1)][v], .09, 6); E = Crown(s, (.2, [4.5, 0, 3.7][v], .1), [5.3, 0, 2.3][v], [2.7, 0, 2.2][v], [2.0, 0, 1.7][v], .26); W, S = grown(s, T, R, E, [11, 0, 10][v], [.42, 0, .38][v], [(.18, 1.15), 0, (.55, 1.25)][v], 6, 5, size=[.74, 0, .52][v], arch=.22, flatness=.5, limbr=.62, wob=.14)
        return plantform(s, W, S, DARK, 1, PINK, (3000, 520), (.125, .17), (2, 2), (.90, .75, .79), (T[0], V(T[-1].x * .7, E.c.y, T[-1].z * .7), R[0], R[-1]), flare=.7, lit=(.70, 1.03), wide=.62, shade=(.86, 1.08))
    T, R = stem(s, 5.4, .27, .10, (.4, -.3), .10, 7); E = Crown(s, (.2, 5.4, -.1), 3.1, 2.3, 1.5, .2); W, S = grown(s, T, R, E, 11, .50, (.45, 1.2), 5, 3, size=.55, arch=-.15, limbr=.6, wob=.12)
    def rain(m, lod): # hanging twigs full of blossom
        r = rng(s, 'rain', lod); n = [300, 62][lod]
        for k in range(n):
            p, d = S[int((k + .5) * len(S) / n)][:2]; o = V(p.x, 0, p.z).normalized(); L = r.uniform(.25, 1) * (p.y - r.uniform(.5, 1.6)); w = [.13, .30][lod] * r.uniform(.55, 1.5); f = ang(r.uniform(0, TAU)) * w; j = r.randrange(500); c = mul(mixc(*PINK, r.random()), r.uniform(.76, 1.03)); X = lambda t: p + o * .7 * math.sin(t * 1.9) * min(1, L / 3) + f * 1.2 * math.sin(t * 5 + j) - V(0, L * t * (.6 + .4 * t), 0); z = [3, 2][lod]; q = [3, 4][lod]
            for i in range(z): t0, t1 = i / z, (i + 1) / z; w0, w1 = 1 - .6 * t0, 1 - .6 * t1; e = L * [10, 8][lod]; m.poly([X(t0) - f * w0, X(t0) + f * w0, X(t1) + f * w1, X(t1) - f * w1], 'LEAF', c, 2, [(j, e * t0), (j + q, e * t0), (j + q, e * t1), (j, e * t1)])
    low = S + [(V(p.x * 1.15, lerp(p.y, 1.2, .8), p.z * 1.15), d, u, z, l, g) for p, d, u, z, l, g in S[::2]]; mk = plantform(s, W, S, DARK, 1, PINK, (900, 170), (.125, .17), (2, 2), (.90, .75, .79), flare=.7, lit=(.74, 1.03), wide=.62, shade=(.86, 1.08), extra=rain, budget=(700, 150))
    def make(lod):
        if lod < 2: return mk(lod)
        m = M(); far_tree(m, low, (.89, .74, .78), s); far_trunk(m, T[0], V(.2, 4.5, 0), .27, .12, DARK, 1, 1); return m
    return make
def stems(seed, n, foot, H, r0, E, spread, limbs, start=.35, rise=(.3, 1.2), **k): # n stems from one root
    r = rng(seed, 'stems'); out = []
    for i in range(n):
        a = i * TAU / n + r.uniform(-.4, .4); e = ang(a) * spread * r.uniform(.7, 1.1); h = H * r.uniform(.82, 1.08); P = curve(ang(a) * foot - V(0, .3, 0), ang(a) * foot * 1.6 + V(0, h * .5, 0) + e * .25, e + V(0, h, 0), 5); out.append(grown(f'{seed}{i}', P, [lerp(r0, r0 * .35, j / 5) for j in range(6)], E, limbs, start, rise, **k))
    return joined(out)
def garden(): # small tree with several stems; a quiet green that the placed copy can tint towards yellow or red
    E = Crown('garden', (0, 3.2, 0), 2.35, 1.5, 1.5, .24); W, S = stems('garden', 4, .08, 3.1, .07, E, .8, 5, sub=4, twig=4, size=.52, flatness=.85, arch=.2)
    return plantform('garden', W, S, BROWN, 1, [(.36, .43, .21), (.50, .52, .26)], (2900, 520), (.12, .17), (2, 2), (.42, .47, .23), (V(0, -.4, 0), V(0, 3, 0), .12, .08), flare=.4, wide=.6, sides=(6, 5, 3))
def maple(v): # Japanese maple: forks low, leaves in level sheets. 0 green, 1 turning, 2 young and red
    s = 'maple%d' % v; H = [6.9, 5.8, 3.7][v]; k = H / 6.9; T, R = stem(s, H * .62, [.21, .20, .08][v], [.06, .06, .025][v], [(.5, .3), (-.7, .3), (.15, .2)][v], .13 * k, 7); E = Crown(s, (T[5].x, H * .60, T[5].z), [4.0, 4.1, 1.9][v], H * .38, H * .30, .28); W, S = grown(s, T, R, E, [13, 12, 10][v], .26, (.12, 1.1), 6, 5, size=.72 * k ** .7, arch=.12, flatness=.93, limbr=.66, wob=.15, spread=1.0)
    G = [(.27, .34, .165), (.39, .435, .215)]; O = [(.50, .235, .15), (.62, .39, .19)]; q = Vector((3.1, 0, 7.7)); C = {0: G, 1: None, 2: [(.40, .165, .14), (.54, .235, .17)]}[v]
    hue = (lambda p, g, r: mixc(mixc(*G, r.random()), mixc(*O, r.random()), smooth(.30, .72, .62 * g + .5 * NZ.noise(p * .45 + q) + .10 + r.uniform(-.12, .12)))) if v == 1 else None
    return plantform(s, W, S, (.34, .30, .25), 2, C, (3050, 530), (.135, .18), (2, 2), [(.33, .39, .19), ((.33, .365, .19), (.55, .31, .17)), (.46, .20, .155)][v], (T[0], V(T[-1].x * .7, E.c.y, T[-1].z * .7), R[0], R[-1]), flare=.6, wide=.62, fan=1.15, hue=hue)
def birch(v): # white, slender, light crown with hanging ends
    s = 'birch%d' % v; H = [14.5, 11.5, 7.5][v]; T, R = stem(s, H * .95, [.17, .14, .075][v], .025, [(.6, .2), (-.5, .7), (.2, .1)][v], .10, 10); E = Crown(s, (T[7].x, H * .62, T[7].z), [2.9, 2.6, 1.6][v], H * .38, H * .36, .28); W, S = grown(s, T, R, E, [22, 20, 16][v], .30, (.55, 1.1), 4, 4, size=[.70, .64, .50][v], arch=-.35, flatness=.45, limbr=.40)
    def marks(m, lod): # dark scars and bands on the white bark
        r = rng(s, 'marks')
        for k in range([30, 8][lod]):
            y = r.uniform(.05, .62) ** 1.15 * H * .95; i = max(j for j in range(len(T) - 1) if T[j].y <= y); f = (y - T[i].y) / (T[i + 1].y - T[i].y); c, q = T[i].lerp(T[i + 1], f), lerp(R[i], R[i + 1], f) * 1.03; a = r.uniform(0, TAU); h = r.uniform(.015, .06) * [1, 2][lod]; n = [3, 2][lod]; w = r.uniform(.35, .8)
            for j in range(n): b0, b1 = ang(a + w * j) * q, ang(a + w * (j + 1)) * q; m.poly([c + b1 - V(0, h * (j < n - 1), 0), c + b0 - V(0, h * (j > 0), 0), c + b0 + V(0, h * (j > 0), 0), c + b1 + V(0, h * (j < n - 1), 0)], 'BARK', (.10, .09, .085))
    return plantform(s, W, S, (.74, .72, .67), 17, [(.275, .32, .165), (.385, .40, .205)], (2850, 520), (.15, .20), (3, 3), (.325, .375, .165), (T[0], V(T[7].x, E.c.y + 1, T[7].z), R[0], R[6]), flare=.35, mat='SCAN', extra=marks, budget=(860, 150), sides=(10, 4, 3))
def bare(): # dead tree: only wood, broken tips
    def make(lod):
        r = rng('bare'); m = M(); col = (.50, .47, .42)
        if lod == 2:
            far_trunk(m, V(0, -.5, 0), V(.5, 6.6, .1), .30, .05, col)
            for k in range(4): a = k * 1.65 + .3; o = V(.12, 2.9 + k * .75, 0); e = o + ang(a) * 2.5 + V(0, 1.9, 0); m.poly([o - V(0, .16, 0), e, o + V(0, .10, 0)], 'BARK', col)
            return m
        def grow(p, d, L, rad, dep):
            n = [4, 2][lod] if dep < 2 else [3, 1][lod]; P = [p]; e = d
            for k in range(n): e = (e + rv(r) * .30 + V(0, .10, 0)).normalized(); P.append(P[-1] + e * L / n)
            end = rad * (.45 if dep < 3 else .2); limb(m, P, [lerp(rad, end, k / n) for k in range(n + 1)], [[9, 6, 4, 3][dep], [6, 4, 3, 3][dep]][lod], col, 0, .8 if dep == 0 else 0, tip=dep == 0)
            if dep >= [3, 2][lod]: return
            k = [7, 4, 4][dep]
            for i in range(k): t = lerp(.38 if dep == 0 else .30, 1, (i + r.random() * .6) / k); x = min(int(t * n), n - 1); o = P[x].lerp(P[x + 1], t * n - x); a = i * 2.4 + r.uniform(-.5, .5) + dep; s = e.cross(ang(a)).normalized(); nd = (e * r.uniform(.25, .75) + s * .9 + V(0, .15, 0)).normalized(); grow(o, nd, L * r.uniform(.36, .56), rad * lerp(.58, .34, t), dep + 1)
        grow(V(0, -.5, 0), V(.08, 1, .02).normalized(), 7.2, .30, 0); return m
    return make

# ------------------------------------------------------------ conifers
SUGI = [(.190, .232, .150), (.285, .318, .195)]
def sugi(v): # Japanese cedar. 0 forest tree with a long bare trunk, 1 free-standing and old, 2 young
    s = 'sugi%d' % v; H = [21.0, 17.0, 9.5][v]; r0 = [.40, .44, .15][v]; low = [.42, .17, .09][v]; wid = [2.5, 3.1, 1.75][v]; r = rng(s); lean = V(r.uniform(-.3, .3), 0, r.uniform(-.3, .3)); T = [lean * (max(0, y) / H) ** 2 + V(0, y, 0) for y in [-.6, .05, .7] + [H * .985 * k / 7 for k in range(1, 8)]]; R = [r0 * 1.12, r0 * 1.08, r0 * .93] + [r0 * .90 * (1 - k / 7.25) ** .85 + .012 for k in range(1, 8)]; W = [(T, R, 0)]; S = []; N = [66, 74, 54][v]; o0 = V(r.uniform(0, 50), 0, 0)
    for k in range(N):
        u = (k + r.random()) / N; y = H * lerp(low, .965, u ** .92); a = k * 2.39996 + r.uniform(-.3, .3); d = ang(a); c = lean * (y / H) ** 2 + V(0, y, 0); L = (wid * (1 - u) ** .66 * min(1, .62 + 2.6 * u) + .30) * (1 + .55 * NZ.noise(V(math.cos(a), y * .33, math.sin(a)) + o0)) * r.uniform(.82, 1.12); dr = lerp(-.34, .42, u); X = lambda t: c + d * L * t + V(0, L * (dr * t + .22 * t * t), 0) # limbs sag and lift their ends again
        W.append(([X(0), X(.5), X(.92)], [.030 * L ** .5 + .012, .020 * L ** .5 + .006, .006], 1)); n = max(2, round(L / .62))
        for j in range(n):
            t = lerp(.24, 1.0, (j + .5) / n) if n > 2 else [.45, .92][j]; p = X(t); z = lerp(.76, .98, r.random()) * (.55 + .22 * min(2, L)); side = V(-d.z, 0, d.x)
            for q in range(3 if t > .6 else 2): e = (d * r.uniform(.45, 1) + side * r.uniform(-.95, .95) + V(0, r.uniform(-.35, .50), 0)).normalized(); S.append((p + e * z * .12 + V(0, r.uniform(-.2, .2) * z, 0), e, (V(0, 1, 0) + rv(r) * .7).normalized(), z * r.uniform(.85, 1.15), k, min(1, max(0, .42 * u + .58 * smooth(.35, 1, t) + r.uniform(-.1, .1)))))
    for q in range(6): S.append((T[-1] - V(0, .5 + .1 * q, 0), (V(0, 1, 0) + ang(q * 2.4) * .35).normalized(), ang(q * 2.4 + 1.5), .75, 98, 1))
    if v == 0: # dry stubs on the bare trunk
        for k in range(11): y = r.uniform(.14, .42) * H; a = r.uniform(0, TAU); o = lean * (y / H) ** 2 + V(0, y, 0); W.append(([o, o + ang(a) * r.uniform(.5, 1.3) - V(0, r.uniform(0, .3), 0)], [.028, .006], 2))
    def make(lod):
        m = M(); bark = (.33, .22, .15)
        if lod == 2: y0 = H * low - (H - H * low) * .11 - .3; A.cards(m, H + .15, wid * 1.62, y0, 4, (.235, .290, .165), rng(s, 'far')); far_trunk(m, T[0], T[6], r0 * 1.05, R[6], bark, 0, 2 if v == 0 else 1); return m
        timber(m, lod, W, bark, 0, flare=.65, budget=[(900, 150), (900, 150), (700, 140)][v], lobes=6, sides=(12, 3, 3)); dress(m, lod, s, S, [(3000, 540), (3050, 545), (2300, 420)][v], (.085, .135), SUGI, (3, 3), lit=(.42, 1.12), wide=[.46, .60][lod], fan=.85, tone=.3); return m
    return make
def pinetree(s, T, R, E, G, count=(3050, 530), budget=(880, 160), bark=(.46, .27, .18), far=(.285, .315, .175), size=.62, limbs=12): # needles stand in flat clouds at the ends of long bare arms
    W, S0 = grown(s, T, R, E, limbs, G[0], G[1], 5, 4, size=size, arch=.42, flatness=.9, limbr=.55, wob=.20); r = rng(s, 'needles'); S = [(p, (d * .55 + V(0, r.uniform(.05, .95), 0) + rv(r) * .45).normalized(), (u + rv(r) * .5).normalized(), z, l, min(1, max(0, .25 + .75 * smooth(-.5, .7, u.dot(V(0, 1, 0)) * r.uniform(.1, 1)) * (.4 + .6 * g)))) for p, d, u, z, l, g in S0]
    return plantform(s, W, S, bark, 0, [(.225, .262, .165), (.325, .345, .205)], count, (.075, .125), (3, 3), far, (T[0], T[-2], R[0], R[-2]), budget=budget, lit=(.46, 1.12), wide=.56, fan=1.3, flare=.7)
def pine(v): # 0 broad umbrella over the coast road, 1 tall red pine of the hills, 2 young
    s = 'pine%d' % v; H = [7.4, 12.6, 4.2][v]; T, R = stem(s, H, [.34, .27, .10][v], [.09, .06, .03][v], [(1.2, .4), (-1.0, .8), (.25, .1)][v], [.17, .20, .06][v], 8); q = T[-1]
    return pinetree(s, T, R, Crown(s, (q.x * .9, [7.4, 10.6, 3.1][v], q.z * .9), [5.0, 3.6, 1.7][v], [2.1, 3.3, 2.3][v], [2.0, 3.4, 2.0][v], .30), [(.62, (.30, 1.2)), (.55, (.08, 1.1)), (.30, (.25, 1.2))][v], size=[.80, .74, .55][v], limbs=[13, 16, 13][v], count=[(3050, 530), (3050, 530), (2100, 400)][v])
def windpine(v): # coast: everything streams away from the sea wind (+x). 1 lower and older, 2 young
    T = [[V(-1.0, -.6, 0), V(-.9, .1, 0), V(-.55, 1.3, .1), V(.05, 2.5, .25), V(.95, 3.6, .15), V(1.9, 4.5, -.1), V(2.8, 5.3, -.15), V(3.6, 6.0, 0)], [V(-1.0, -.6, 0), V(-.9, .1, 0), V(-.6, .9, -.1), V(.2, 1.7, -.3), V(1.3, 2.3, -.1), V(2.4, 2.8, .25), V(3.5, 3.4, .3), V(4.5, 3.9, .1)], [V(-.78, -.5, 0), V(-.72, .1, 0), V(-.6, .7, .05), V(-.3, 1.3, .1), V(.1, 1.9, .05), V(.55, 2.4, -.05), V(1.0, 2.8, -.1), V(1.4, 3.1, 0)]][v]; R = [x * [1, 1.15, .42][v] for x in (.32, .29, .25, .215, .18, .14, .10, .05)]
    E = Crown('wind%d' % v, [(2.3, 5.6, 0), (2.7, 3.6, 0), (.9, 2.7, 0)][v], [3.7, 4.2, 1.5][v], [1.5, 1.2, .9][v], [1.6, 1.3, .9][v], .26); return pinetree('wind%d' % v, T, R, E, [(.42, (.2, .9)), (.36, (.2, .9)), (.38, (.3, 1))][v], size=[.70, .72, .46][v], limbs=13, bark=(.42, .28, .20), count=[(3050, 530), (3050, 530), (1700, 340)][v])
def bamboo(v): # a clump: close canes that arch at the top under feathery leaves. 0 tall, 1 middle, 2 young and low
    s = 'bamboo%d' % v; r = rng(s); H = [11.5, 8.5, 5.0][v]; N = [15, 13, 15][v]; C = []; S = []
    for k in range(N):
        a = k * 2.39996; d = [.27, .25, .15][v] * math.sqrt(k) * r.uniform(.8, 1.15); o = ang(a) * d; h = H * r.uniform(.72, 1.05); b = (ang(a + r.uniform(-.6, .6)) + ang(r.uniform(0, TAU)) * .5) * h * r.uniform(.10, .24); X = lambda t, o=o, h=h, b=b: o + V(0, h * (t - .10 * max(0, t - .55) ** 2 / .2) - (.3 if t == 0 else 0), 0) + b * t ** 2.6; C.append((X, [.052, .042, .022][v] * r.uniform(.8, 1.15), r.random()))
        for j in range(16):
            t = lerp(.34, 1, (j + r.random()) / 16); p = X(t); e = (ang(r.uniform(0, TAU)) + V(0, r.uniform(-.55, .25), 0)).normalized(); S.append((p + e * r.uniform(.05, .35), e, (V(0, 1, 0) + rv(r) * .5).normalized(), [.80, .72, .50][v] * r.uniform(.75, 1.2) * (1.1 - .35 * abs(t - .7)), k, min(1, max(0, .35 * t + .55 * r.random() + .1))))
    def make(lod):
        m = M(); old, new = (.42, .43, .19), (.30, .40, .16)
        if lod == 2: far_tree(m, S, (.355, .395, .205), s); far_trunk(m, V(0, -.3, 0), V(0, H * .5, 0), .30, .30, (.24, .28, .12), 0, 1, 'LEAF'); return m
        n = [6, 3][lod]
        for k, (X, w, t) in enumerate(C):
            if lod and k % 2: continue
            c = mixc(old, new, t); limb(m, [X(i / n) for i in range(n + 1)], [w * (1.35 if lod else 1) * (1 - .8 * (i / n) ** 1.6) for i in range(n + 1)], [6, 3][lod], mul(c, .92), 0, 0, 'LEAF')
            if lod == 0 and k % 2 == 0:
                for i in range(1, 6): p = X(i * .075); u = ang(0) * w * 1.13; q = ang(math.pi / 2) * w * 1.13; m.mesh([p + (u * math.cos(z * TAU / 5) + q * math.sin(z * TAU / 5)) + V(0, y, 0) for y in (-.012, .012) for z in range(5)], [(z, (z + 1) % 5, 5 + (z + 1) % 5, 5 + z) for z in range(5)], 'LEAF', mul(mixc(c, (.62, .62, .42), .5), 1)) # nodes
        dress(m, lod, s, S, [(2300, 430), (2300, 430), (1700, 330)][v], (.12, .17), [(.300, .325, .185), (.415, .425, .245)], (3, 3), lit=(.55, 1.08), wide=[.40, .52][lod], fan=1.2); return m
    return make
NEEDLE = [(.20, .30, .13), (.28, .38, .16)]
def pads(m, r, P, count, L, cols, bed=(.10, .15, .07), n=8, w=.25, star=4): # flat cushions of needles, dense from above
    area = sum(rad ** 2 for q, rad, h in P)
    for q, rad, h in P:
        if bed: ball(m, q - V(0, h * .30, 0), (rad * .72, h * .66, rad * .72), bed, n, 2, half=True)
        t = r.random()
        for k in range(round(count * rad * rad / area)):
            a = r.uniform(0, TAU); u = math.sqrt(r.random()); o = q + V(math.cos(a) * rad * u, h * (.62 * math.sqrt(1 - u * u) - .22) + r.uniform(-.05, .05), math.sin(a) * rad * u); d = (ang(a) * (.25 + 1.0 * u) + V(0, 1.05 - .65 * u, 0) + rv(r) * .38).normalized(); l = L * r.uniform(.75, 1.25); cl = mul(mixc(*cols, t * .6 + r.random() * .4), r.uniform(.72, 1.12) * (.76 + .36 * (1 - u)))
            if k % 5 < 3: card(m, o, d, l * .60, star, cl, 2, r); continue # needle tufts seen from their tips are little stars
            tuft(m, o - d * l * .3, d, l, l * w, mul(mixc(*cols, t * .6 + r.random() * .4), r.uniform(.72, 1.12) * (.72 + .36 * (1 - u))), r)
def topiary(): # garden pine: an S-shaped trunk with clipped clouds
    T = [V(0, -.4, 0), V(.02, .1, 0), V(.28, .7, .05), V(.42, 1.25, .10), V(.18, 1.85, .05), V(-.18, 2.35, -.06), V(-.16, 2.85, -.08), V(.06, 3.35, 0)]; R = [.17, .165, .145, .125, .105, .085, .065, .04]
    P = [(V(1.55, 1.42, .35), .72, .42), (V(-.95, 1.72, .55), .66, .38), (V(.25, 1.55, -1.25), .64, .38), (V(-1.35, 2.42, -.35), .66, .38), (V(.95, 2.45, .60), .60, .36), (V(-.1, 2.35, 1.15), .52, .32), (V(.62, 3.02, -.55), .52, .32), (V(-.72, 3.08, .25), .48, .30), (V(.08, 3.62, .02), .66, .46)]; at = [3, 3, 3, 5, 4, 4, 6, 6, 7]
    def make(lod):
        m = M()
        if lod == 2: far_crown(m, [(q, a, h) for q, a, h in P], (.24, .33, .14), top=False); far_trunk(m, T[0], T[-1], .17, .06, (.42, .29, .20)); return m
        r = rng('topiary', lod); limb(m, T if lod == 0 else T[::2] + [T[-1]], R if lod == 0 else R[::2] + [R[-1]], [10, 5][lod], (.42, .29, .20), 0, .8)
        for (q, a, h), i in zip(P, at): e = q - V(0, h * .1, 0); limb(m, curve(T[i], T[i].lerp(e, .55) - V(0, .12, 0), e, [4, 1][lod]), [lerp(R[i] * .5, .018, k / [4, 1][lod]) for k in range([5, 2][lod])], [5, 3][lod], (.42, .29, .20))
        pads(m, r, P, [1580, 200][lod], [.22, .46][lod], NEEDLE, n=[10, 5][lod], w=[.24, .42][lod]); return m
    return make
SN = (.96, .97, 1)
FIRG = [(.165, .215, .150), (.250, .300, .195)]
def pillow(m, r, P, w, th, n): # snow lying along a bough: a rounded roll, highest in the middle, that hangs over both sides a little. P(t) -> point on the bough
    vs = [P(0)]; o = r.uniform(0, 90)
    for k in range(1, n):
        t = .5 - .5 * math.cos(math.pi * k / n); c = P(t); d = (P(t + .05) - P(t - .05)).normalized(); s = V(-d.z, 0, d.x).normalized(); f = math.sin(math.pi * k / n) ** .8; a, b = (w * f * (1 + .45 * NZ.noise(V(t * 4.3, q, o))) for q in (0, 7)); h = th * f * (1 + .45 * NZ.noise(V(t * 5, 3, o)))
        vs += [c - s * a - V(0, a * .30, 0), c - s * a * .66 + V(0, h * .70, 0), c + s * (b - a) * .2 + V(0, h, 0), c + s * b * .66 + V(0, h * .70, 0), c + s * b - V(0, b * .30, 0)]
    vs.append(P(1)); e = len(vs) - 1; q = 1 + (n - 2) * 5; fs = [(0, 2 + i, 1 + i) for i in range(4)] + [(e, q + i, q + i + 1) for i in range(4)]
    for k in range(n - 2): fs += [(1 + k * 5 + i, 2 + k * 5 + i, 7 + k * 5 + i, 6 + k * 5 + i) for i in range(4)]
    m.mesh(vs, fs, 'SNOW', mul(SN, r.uniform(.93, 1)))
def bough(m, P, u, w, col, n=1, fold=.35): # a fir bough as a bent card with a ridge: the shader (LEAF 7) cuts twigs and needles and lays snow on what is seen from above. P(t) -> stem
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n; a, b = P(t0), P(t1); s = (b - a).cross(u).normalized(); h = u * (w * fold)
        for e in (-1, 1): q = s * e * w - h; m.poly([a, b, b + q, a + q] if e < 0 else [a, a + q, b + q, b], 'LEAF', col, 7, [(0, t0), (0, t1), (e, t1), (e, t0)] if e < 0 else [(0, t0), (e, t0), (e, t1), (0, t1)])
def twig(m, p, d, u, L, w, col): bough(m, lambda t: p + d * L * t, u, w, col)
def mound(m, r, c, d, w, L, th, lod): # a rounded lump of snow on a cloud of needles, its edge broken by white needles
    s = V(-d.z, 0, d.x); n = [8, 5][lod]; o = r.uniform(0, 90); g = [1 + .30 * NZ.noise(V(math.cos(TAU * k / n) * 1.3, math.sin(TAU * k / n) * 1.3, o)) for k in range(n)]; R = lambda q, h: [c + (d * math.cos(TAU * k / n) * L + s * math.sin(TAU * k / n) * w) * q * g[k] + V(0, h, 0) for k in range(n)]
    Q = [R(.45, .90 * th), R(.82, .52 * th), R(1, -.15 * th)] if lod == 0 else [R(1, -.15 * th)]; vs = sum(Q, [c + V(0, th, 0)]); f = [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)] + [(1 + j * n + k, 1 + j * n + (k + 1) % n, 1 + (j + 1) * n + (k + 1) % n, 1 + (j + 1) * n + k) for j in range(len(Q) - 1) for k in range(n)]
    if (vs[1] - vs[0]).cross(vs[2] - vs[0]).y > 0: f = [q[::-1] for q in f]
    m.mesh(vs, f, 'SNOW', mul(SN, r.uniform(.93, 1)))
    for k in range([3, 0][lod]): a = r.uniform(0, TAU); e = d * math.cos(a) * L + s * math.sin(a) * w; twig(m, c + e * .55 + V(0, .1 * th, 0), (e.normalized() + V(0, r.uniform(-.35, .30), 0)).normalized(), V(0, 1, 0) + rv(r) * .5, e.length * r.uniform(.6, .95), e.length * .40, mul(SN, r.uniform(.80, 1)))
def snowfir(v): # fir under snow: every bough sags beneath its own load, the needles show at its sides and below. 0 tall, 1 middle, 2 old and wide, 3 young
    H, wid, r0, N, low = [(15.6, 2.65, .25, 158, .075), (7.6, 1.75, .13, 96, .05), (12.4, 3.25, .29, 150, .10), (4.0, 1.15, .07, 60, .04)][v]; s = 'snowfir%d' % v; r = rng(s); o0 = V(r.uniform(0, 50), 0, 0); lean = V(r.uniform(-.25, .25), 0, r.uniform(-.25, .25)) * H / 15; ax = lambda y: lean * (max(0, y) / H) ** 2 + V(0, y, 0); bark = (.29, .23, .19); B = []
    for k in range(N):
        u = (k + r.random()) / N; y = H * lerp(low, .955, u ** .90); a = k * 2.39996 + r.uniform(-.35, .35); d = ang(a); L = (wid * (1 - u) ** .80 + .16) * (1 + .60 * NZ.noise(V(math.cos(a), y * .4, math.sin(a)) + o0)) * r.uniform(.80, 1.12); B.append((ax(y), d, L, lerp(-.36, .50, u ** 1.4) + r.uniform(-.08, .08), r.uniform(.20, .42) * (1.1 - u * .6), u, r.random()))
    def make(lod):
        m = M(); r = rng(s, lod)
        if lod == 2: # 15 wide boughs in tiers round a dark core
            A.cards(m, H * 1.01, wid * .80, H * low * .5, 4, (.24, .28, .25), r); far_trunk(m, V(0, -.5, 0), V(0, H * .3, 0), r0, r0 * .7, bark)
            for k in range(15): u = (k + .5) / 15; y = H * lerp(low + .04, .93, u ** .9); d = ang(k * 2.39996); L = (wid * (1 - u) ** .80 + .25) * r.uniform(.95, 1.25); dr = lerp(-.40, .25, u); bough(m, lambda t: ax(y) + d * L * t + V(0, L * (dr * t - .22 * t * t), 0), V(0, 1, 0), L * .80 + .12, mul(mixc(*FIRG, r.random()), r.uniform(.7, 1)), 1, .45)
            return m
        n = [8, 3][lod]; limb(m, [V(0, -.6, 0)] + [ax(H * .985 * k / n) for k in range(n + 1)], [r0 * 1.1] + [r0 * (1 - k / n) ** .85 + .010 for k in range(n + 1)], [10, 5][lod], bark, 0, .6)
        for k, (c, d, L, dr, sag, u, load) in enumerate(B):
            if lod and k % 2: continue
            L *= [1, 1.15][lod]; side = V(-d.z, 0, d.x); X = lambda t: c + d * L * t + V(0, L * (dr * t - sag * t * t + .10 * t ** 4), 0); q = lambda: mul(mixc(*FIRG, r.random()), r.uniform(.62, 1.05) * lerp(.75, 1.08, u)); bare = load < .07 # one that has shed its snow
            bough(m, lambda t: X(.04 + .98 * t), (V(0, 1, 0) + rv(r) * .12).normalized(), L * [.40, .52][lod] + .08, q(), [2, 1][lod])
            for j in range(max(2, round(1.2 + 2.4 * L)) if lod == 0 else 2): # smaller boughs left and right give it depth
                t = r.uniform(.08, .62); e = side * (1 if j & 1 else -1); z = (L * lerp(.62, .34, t) + .16) * r.uniform(.85, 1.15); f = (d * r.uniform(.6, 1) + e * r.uniform(.5, .95) + V(0, r.uniform(-.50, .12), 0)).normalized(); twig(m, X(t) + V(0, r.uniform(-.06, .05), 0), f, (V(0, 1, 0) + e * .25 + rv(r) * .25).normalized(), z, z * [.42, .52][lod], q())
            if lod == 0:
                for j in range(max(1, round(1.2 * L))): z = L * .24 + .16; twig(m, X(r.uniform(.2, .85)), (d * .5 - V(0, 1, 0) + rv(r) * .4).normalized(), (d + rv(r) * .4).normalized(), z, z * .36, mul(q(), .75)) # what hangs below
            if bare or lod: continue # from farther away the snow in the shader is enough
            t0, t1 = r.uniform(.04, .14), r.uniform(.72, .90); pillow(m, r, lambda t: X(lerp(t0, t1, t)) + V(0, .02, 0), (L * .060 + .030) * lerp(.75, 1.3, load), .025 + .035 * L ** .7 * lerp(.7, 1.4, load), 4 if L > .5 else 3)
        top = ax(H * .985); pillow(m, r, lambda t: top + V(.02 * t, lerp(-.30, .16, t) * min(1, H / 9), .05 * math.sin(3 * t)), .055, .05, 3); return m
    return make
def laden(seed, S, n, low=.30): # snow for a tree grown from a skeleton: lumps on the clouds of needles that see the sky
    def f(m, lod):
        if lod > 1: return
        r = rng(seed, 'snow', lod); G = grouped(S, n[lod])
        for c, d, u, w, L, l, g in G:
            if g < low or r.random() < .35: continue
            d = V(d.x, 0, d.z).normalized() if abs(d.x) + abs(d.z) > .1 else ang(r.uniform(0, TAU)); mound(m, r, c + V(0, L * .10, 0), d, w * .40, L * .32, L * r.uniform(.09, .16), lod)
    return f
def snowpine(v): # red pine under snow. 0 tall, 1 young
    s = 'snowpine%d' % v; H = [10.8, 5.0][v]; T, R = stem(s, H, [.25, .12][v], [.06, .035][v], [(-.8, .6), (.3, .2)][v], [.16, .07][v], 8); q = T[-1]; E = Crown(s, (q.x * .9, [8.6, 3.6][v], q.z * .9), [3.4, 1.9][v], [3.0, 2.0][v], [3.2, 2.2][v], .30); W, S0 = grown(s, T, R, E, [15, 13][v], [.42, .26][v], (.05, 1.1), 5, 4, size=[.76, .56][v], arch=.25, flatness=.95, limbr=.55, wob=.18); r = rng(s, 'needles')
    S = [(p, (d * .7 + V(0, r.uniform(-.25, .45), 0) + rv(r) * .4).normalized(), (u + rv(r) * .4).normalized(), z, l, min(1, max(0, .25 + .75 * r.random() * (.4 + .6 * g)))) for p, d, u, z, l, g in S0]
    mk = plantform(s, W, S, (.42, .27, .19), 0, [(.205, .245, .160), (.300, .325, .200)], [(2500, 420), (1800, 340)][v], (.075, .125), (8, 8), (.62, .67, .66), (T[0], T[-2], R[0], R[-2]), budget=(860, 150), lit=(.46, 1.05), wide=.56, fan=1.3, flare=.7, extra=laden(s, S0, [(80, 24), (56, 18)][v])); return mk
def snowbirch(v): # bare birch in hoarfrost, snow along its limbs. 0 tall, 1 young
    s = 'birch%d' % [0, 2][v]; H = [13.0, 7.0][v]; T, R = stem('snow' + s, H * .95, [.16, .075][v], .02, [(.5, .3), (-.2, .2)][v], .10, 10); E = Crown(s, (T[7].x, H * .62, T[7].z), [2.9, 1.7][v], H * .38, H * .36, .28); W, S = grown('snow' + s, T, R, E, [24, 17][v], .28, (.50, 1.15), 5, 4, size=[.62, .46][v], arch=-.12, flatness=.4, limbr=.42); ice = [(.70, .74, .80), (.92, .94, .97)]
    def make(lod):
        m = M(); r = rng(s, 'ice', lod)
        if lod == 2: far_tree(m, S, (.70, .73, .77), s, 1.0); far_trunk(m, T[0], V(T[7].x, E.c.y + 1, T[7].z), R[0], R[6], (.74, .72, .67), 17, 1, 'SCAN'); return m
        timber(m, lod, W[:1], (.74, .72, .67), 17, (10, 4, 3), .35, (400, 90), 'SCAN'); timber(m, lod, W[1:], (.40, .35, .32), 0, (9, 4, 3), 0, (1900, 150))
        for P, R_, o in W[1:]:
            if o == 1 and (lod == 0 or r.random() < .6) and len(P) > 3: a, b = P[0].lerp(P[1], .3), len(P) - 1; pillow(m, r, lambda t, P=P, R_=R_: along(P, .06 + .80 * min(1, max(0, t)))[0] + V(0, R_[0] * (1 - t) * .8, 0), R_[0] * .75 + .012, .03 + R_[0] * .5, [5, 2][lod])
        for p, d, u, z, l, g in S[::[1, 4][lod]]: twig(m, p - d * z * .25, d, (u + rv(r) * .3).normalized(), z * [1.25, 2.1][lod], z * [.50, .90][lod], mul(mixc(*ice, r.random()), lerp(.80, 1.02, g)))
        return m
    return make
def snowdwarf(): # creeping pine, half buried: boughs that fan out from every cushion
    r = rng('dwarf'); P = [(V(math.cos(k * 2.4) * .52 * math.sqrt(k), .34 + r.uniform(-.10, .24) - .024 * k, math.sin(k * 2.4) * .46 * math.sqrt(k)), r.uniform(.60, .84), r.uniform(.42, .60)) for k in range(12)]
    def make(lod):
        m = M(); q = rng('snowdwarf', lod)
        if lod == 2: far_crown(m, [(c, a, h * 1.05) for c, a, h in P], (.70, .74, .76)); return m
        for c, a, h in P[:: 1 + lod]: limb(m, curve(V(0, -.2, 0), V(c.x * .5, .08, c.z * .5), c, [3, 1][lod]), [.05, .04, .03, .015] if lod == 0 else [.05, .02], [5, 3][lod], (.36, .25, .18))
        for c, a, h in P:
            for k in range([26, 8][lod]): u = (k + .5) / [26, 8][lod]; d = (ang(k * 2.4) * (.25 + u) + V(0, 1.15 - 1.25 * u, 0) + rv(q) * .2).normalized(); z = a * q.uniform(.75, 1.1); twig(m, c + ang(k * 2.4) * a * .12, d, (V(0, 1, 0) - ang(k * 2.4) * .4 + rv(q) * .3).normalized(), z, z * [.42, .62][lod], mul(mixc(*FIRG, q.random()), q.uniform(.7, 1.05)))
            if lod == 0: mound(m, q, c + V(0, h * .30, 0), ang(q.uniform(0, TAU)), a * .30, a * .38, h * .22, lod)
        return m
    return make
def dwarfpine(): # haimatsu: creeping pine above the tree line
    r = rng('dwarf'); P = [(V(math.cos(k * 2.4) * .52 * math.sqrt(k), .50 + r.uniform(-.12, .28) - .030 * k, math.sin(k * 2.4) * .46 * math.sqrt(k)), r.uniform(.50, .74), r.uniform(.42, .60)) for k in range(12)]
    def make(lod):
        m = M(); q = rng('dwarf', lod)
        if lod == 2: far_crown(m, [(c, a, h * 1.05) for c, a, h in P], (.23, .32, .14)); return m
        for c, a, h in P[:: 1 + lod]: limb(m, curve(V(0, -.2, 0), V(c.x * .5, .08, c.z * .5), c, [3, 1][lod]), [.05, .04, .03, .015] if lod == 0 else [.05, .02], [5, 3][lod], (.36, .25, .18))
        pads(m, q, P, [1060, 108][lod], [.32, .72][lod], NEEDLE, None, w=[.26, .42][lod]); return m
    return make

# ------------------------------------------------------------ palms and the south
def arc(o, a, e0, e1, L, n): # stalk that starts with slope e0 and bends down to e1 (radians)
    P = [Vector(o)]; d = ang(a)
    for k in range(n): e = lerp(e0, e1, ((k + .5) / n) ** 1.25); P.append(P[-1] + (d * math.cos(e) + V(0, math.sin(e), 0)) * L / n)
    return P
def along(P, t): x = min(max(t, 0) * (len(P) - 1), len(P) - 1.001); i = int(x); return P[i].lerp(P[i + 1], x - i), (P[i + 1] - P[i]).normalized()
def frond(m, r, lod, P, wide, col, pairs, w, hang=.55): # feather leaf: a stalk with two rows of narrow leaflets
    d = (P[-1] - P[0]); s = V(-d.z, 0, d.x).normalized()
    if lod: # the same leaf as a folded strip, cut in the shader
        n = 3; Q = [along(P, .10 + .90 * k / n)[0] for k in range(n + 1)]
        for k in range(n):
            for sd in (-1, 1): e = s * sd * wide * .95 - V(0, wide * hang * .8, 0); t0, t1 = k / n, (k + 1) / n; m.poly([Q[k], Q[k + 1], Q[k + 1] + e, Q[k] + e], 'LEAF', col, 1, [(0, t0), (0, t1), (sd, t1), (sd, t0)])
        return
    limb(m, P, [lerp(.040, .008, k / (len(P) - 1)) for k in range(len(P))], 3, mul(mixc(col, (.55, .52, .25), .5), 1), 0, 0, 'LEAF')
    for k in range(pairs):
        t = .14 + .86 * k / (pairs - 1); p, dr = along(P, t); l = wide * min(1, .45 + 2.4 * (t - .14)) * (1 - .62 * max(0, t - .45) / .55) * r.uniform(.86, 1.1); g = r.uniform(.80, 1.12)
        for sd in (-1, 1): e = (s * sd * (1 - .55 * t) + dr * (.40 + .75 * t) + V(0, .18, 0)).normalized(); mid = p + e * l * .45; tip = p + e * l * .88 - V(0, l * hang * r.uniform(.7, 1.25), 0); q = dr * w; m.poly([p, mid - q, tip, mid + q], 'LEAF', mul(col, g * (1 if sd > 0 else .90)))
def star_far(m, c, a0, L, cols, hang, wd): # far palm crown: eight one-triangle leaves
    for k in range(8): d = ang(a0 + k * TAU / 8 + (k % 3) * .15); s = V(-d.z, 0, d.x) * wd; h = [hang, .25, hang * .55, -.05][k % 4]; o = c + V(0, .2, 0); m.poly([o - s + d * .3, o + s + d * .3, o + d * L * [.88, .95, 1, .8][k % 4] - V(0, L * h, 0)], 'LEAF', cols[k & 1], 1, [(-.9, .22), (.9, .22), (0, 1)])
def coconut(v): # leaning trunk with a swollen foot; 1 leans further and lower
    H, ln = [(11.0, 1.5), (8.4, 3.4)][v]; bark = (.40, .36, .31); X = lambda t: V(ln * (t ** 1.7 if v == 0 else math.sin(t * 1.45) ** 1.3), H * t - (.5 if t == 0 else 0), .35 * math.sin(t * 2.5) * (1 if v else -.6)); top = X(1); G = [(.33, .45, .13), (.44, .53, .17)]
    def make(lod):
        m = M(); r = rng('coco', v)
        if lod == 2: far_trunk(m, X(0), X(1), .19, .13, bark); star_far(m, top, .4, 4.4, [mul(G[0], .92), mul(G[1], .92)], .72, 1.0); return m
        n = [9, 3][lod]; limb(m, [X(k / n) for k in range(n + 1)], [.17 + .15 * math.exp(-k / n * 11) - .035 * k / n for k in range(n + 1)], [9, 5][lod], bark, 0, .25)
        N = [21, 17][lod]
        for k in range(N):
            u = k / (N - 1); a = k * 2.39996 + r.uniform(-.2, .2); L = lerp(3.6, 4.7, math.sin(u * 2.6)) * r.uniform(.92, 1.08); e0 = lerp(1.35, -.10, u ** .85); P = arc(top + V(0, .12, 0), a, e0, e0 - lerp(.9, 1.35, u), L, 6); col = mixc(*G, r.random()) if u < .88 else (.50, .44, .20); frond(m, r, lod, P, .86, mul(col, lerp(1.08, .84, u)), 33, .046, .50)
        if lod == 0:
            for k in range(7): a = k * 1.1; ball(m, top + ang(a) * .22 + V(0, -.18 - .06 * (k % 3), 0), (.12, .15, .12), [(.42, .48, .16), (.50, .40, .20)][k % 2], 6, 4)
        return m
    return make
def fanpalm(): # Trachycarpus / Washingtonia: hairy trunk, round fan leaves, a skirt of dead ones
    H = 7.2; bark = (.34, .26, .18)
    def make(lod):
        m = M(); r = rng('fan'); top = V(.25, H, .1); X = lambda t: V(.25 * t * t, H * t - (.5 if t == 0 else 0), .1 * t)
        if lod == 2: far_trunk(m, X(0), X(1), .17, .20, bark); far_crown(m, [(top + V(0, .05, 0), 1.65, 1.35)], (.31, .42, .15)); return m
        n = [8, 3][lod]; limb(m, [X(k / n) for k in range(n + 1)], [.17 + .07 * math.exp(-k / n * 9) + .05 * smooth(.6, 1, k / n) for k in range(n + 1)], [9, 5][lod], bark, 0, .2); N = [42, 34][lod]
        for k in range(N):
            u = k / (N - 1); a = k * 2.39996 + r.uniform(-.2, .2); dead = u > .83; e = lerp(1.35, -.65, u) if not dead else -1.15; L = lerp(.75, 1.15, math.sin(u * 3)) if not dead else .55; P = arc(top - V(0, .35 * u, 0), a, e, e - .35, L, 2); d = (P[-1] - P[-2]).normalized(); s = V(-math.sin(a), 0, math.cos(a)); up = s.cross(d).normalized(); up = up if up.y > 0 else -up; R0 = r.uniform(.62, .78) * (1 if not dead else .85); col = mixc((.27, .40, .13), (.40, .50, .18), r.random()) if not dead else mixc((.44, .35, .20), (.36, .28, .17), r.random()); col = mul(col, lerp(1.08, .80, u)); c = P[-1]
            if lod == 1: q = c + d * R0 * .45; j = k * 7 + 3; m.poly([q - s * R0 - d * R0, q + s * R0 - d * R0, q + s * R0 + d * R0, q - s * R0 + d * R0], 'LEAF', col, 2, [(j, 0), (j + 1, 0), (j + 1, 1), (j, 1)]); m.poly([P[0] - s * .03, P[0] + s * .03, c + s * .03, c - s * .03], 'LEAF', col); continue
            m.poly([P[0] - s * .02, P[0] + s * .02, c + s * .014, c - s * .014], 'LEAF', mul(col, .85)); n = 17; F = lambda t, rr, lift: c + (d * math.cos(t) + s * math.sin(t)) * rr + up * lift
            for i in range(n): # folded segments with loose tips
                t = lerp(-2.25, 2.25, (i + .5) / n); h = 2.25 / n; l = R0 * (1 - .20 * abs(t) / 2.25) * r.uniform(.92, 1.06); w = up * R0 * .05; m.poly([c, F(t - h, l * .60, 0), F(t, l * .62, R0 * .05)], 'LEAF', mul(col, .86)); m.poly([c, F(t, l * .62, R0 * .05), F(t + h, l * .60, 0)], 'LEAF', col); m.poly([F(t - h, l * .60, 0), F(t, l, -R0 * .16) - (V(0, .10, 0) if not dead else V(0, 0, 0)), F(t + h, l * .60, 0)], 'LEAF', mul(col, .94))
        return m
    return make
def banana(): # a clump of three false trunks with torn paddle leaves
    S = [(V(0, 0, 0), 3.0, 0), (V(.75, 0, .35), 2.1, 1), (V(-.45, 0, .65), 1.45, 2)]; stem = (.33, .37, .18)
    def make(lod):
        m = M()
        if lod == 2:
            far_trunk(m, V(0, -.3, 0), V(0, 3, 0), .14, .08, stem, 0, 1)
            for k in range(5): d = ang(k * TAU / 5 + .3); s = V(-d.z, 0, d.x) * .42; o = V(0, 2.7, 0); q = o + d * 1.0 + V(0, .95, 0); e = o + d * 2.1 + V(0, .35, 0); m.poly([o, q + s, e, q - s], 'LEAF', mul((.36, .48, .17), .95 + .08 * (k % 2)))
            return m
        for base, H, si in S:
            r = rng('banana', si); n = [4, 2][lod]; tp = base + V(r.uniform(-.1, .1), H, r.uniform(-.1, .1)); limb(m, [base.lerp(tp, k / n) - V(0, .3 if k == 0 else 0, 0) for k in range(n + 1)], [.115 * H / 3 + .025 - .035 * k / n for k in range(n + 1)], [8, 5][lod], stem, 0, 0, 'LEAF'); N = [9, 8][si > 0]
            for k in range(N):
                u = k / (N - 1); a = k * 2.39996 + si; L = H * r.uniform(.74, .95); e0 = lerp(1.45, .55, u); P = arc(tp - V(0, .25 * u, 0), a, e0, e0 - lerp(.6, 1.9, u), L, 8); W = L * .15; dry = u > .9; col = mixc((.29, .43, .14), (.42, .53, .19), r.random()) if not dry else (.38, .30, .17); s = V(-math.sin(a), 0, math.cos(a)); Z = [15, 3][lod]; limb(m, P if lod == 0 else P[::4], [lerp(.035, .008, i / 8) for i in range(9)] if lod == 0 else [.035, .02, .008], 3, mul(mixc(col, (.6, .62, .3), .5), 1), 0, 0, 'LEAF')
                for sd in (-1, 1):
                    sag = r.uniform(.05, .35)
                    for i in range(Z): # each side is torn into strips that sag differently
                        t0, t1 = .16 + .84 * i / Z, .16 + .84 * (i + 1) / Z; w = lambda t: W * min(1, (t - .13) * 7) ** .6 * (1 - max(0, (t - .55) / .45) ** 2.2) ** .5 if t < 1 else .005; p0, d0 = along(P, t0); p1, d1 = along(P, t1); tear = r.random() < .42 and lod == 0; sag = r.uniform(.05, .75 + .5 * u) if tear else sag; g = .012 if tear else 0; D = V(0, -1, 0); f = (d0 * .18 + s * sd).normalized(); h = r.uniform(.88, 1.10); up = V(0, .22, 0)
                        q0, q1 = w(t0), w(t1); m.poly([p0 + d0 * g, p1, p1 + (f + up) * q1 * (1 - sag * .3) + D * q1 * sag, p0 + d0 * g * 3 + (f + up) * q0 * (1 - sag * .3) + D * q0 * sag], 'LEAF', mul(col, h * (1 if sd > 0 else .88)))
        return m
    return make
def treefern(): # dark fibrous trunk and a wide umbrella of fern leaves
    H = 3.9; bark = (.20, .15, .11); G = [(.27, .43, .13), (.40, .54, .18)]
    def make(lod):
        m = M(); r = rng('treefern'); top = V(.2, H, -.1); X = lambda t: V(.2 * t * t, H * t - (.5 if t == 0 else 0), -.1 * t)
        if lod == 2: far_trunk(m, X(0), X(1), .15, .11, bark); star_far(m, top, 0, 2.7, [G[0], mul(G[1], .92)], .30, .62); return m
        n = [6, 2][lod]; limb(m, [X(k / n) for k in range(n + 1)], [.17 - .05 * k / n for k in range(n + 1)], [9, 5][lod], bark, 0, .8, lobes=7); N = [17, 14][lod]
        for k in range(N):
            u = k / (N - 1); a = k * 2.39996; L = r.uniform(2.3, 2.9) * lerp(.72, 1, min(1, u * 3)); e0 = lerp(1.25, .30, u ** .7); P = arc(top, a, e0, e0 - lerp(1.1, 1.35, u), L, 6); s = V(-math.sin(a), 0, math.cos(a)); col = mul(mixc(*G, r.random()), lerp(1.1, .82, u))
            if lod: frond(m, r, 1, P, .58, col, 0, 0, .25); continue
            limb(m, P, [lerp(.022, .005, i / 6) for i in range(7)], 3, (.26, .22, .11), 0, 0, 'LEAF')
            for i in range(24): # leaflets, themselves feathered
                t = .13 + .85 * i / 23; p, d = along(P, t); l = .66 * math.sin(math.pi * min(1, .20 + t * .80)) ** .8 * r.uniform(.9, 1.08) + .05
                for sd in (-1, 1): e = (s * sd + d * .42 - V(0, .16 + .2 * u, 0)).normalized(); x = d * l * .125; m.poly([p - x, p + x, p + x + e * l, p - x + e * l], 'LEAF', mul(col, r.uniform(.85, 1.12)), 1, [(-1, 0), (1, 0), (1, 1), (-1, 1)])
            if k < 4: # rolled young leaves
                q = arc(top, a + 1, 1.5, 1.35, .7, 3); limb(m, q + [q[-1] + V(math.cos(a) * .08, .03, math.sin(a) * .08)], [.022, .02, .018, .015, .01], 4, (.34, .36, .14), 0, 0, 'LEAF')
        if lod == 0:
            for k in range(6): a = k * 2.4; q = arc(top - V(0, .12, 0), a + .2, -.6, -1.5, r.uniform(.8, 1.4), 2); A.spray(m, q[0], (q[1] - q[0]).normalized(), r.uniform(.6, 1.1), .10, -.9, .3, (.27, .21, .13))
        return m
    return make
def elephant(): # Alocasia: big heart leaves on fleshy stalks
    def make(lod):
        m = M(); r = rng('elephant'); N = [26, 18][lod]
        for k in range(N):
            u = k / (N - 1); a = k * 2.39996 + r.uniform(-.3, .3); h = lerp(1.75, .45, u ** .8) * r.uniform(.88, 1.1); P = arc(ang(a) * .10 * math.sqrt(k) + V(0, -.05, 0), a, lerp(1.50, 1.05, u), lerp(1.2, .45, u), h, 4); c = P[-1]; S = lerp(.78, .42, u) * r.uniform(.85, 1.15); dp = lerp(-.55, -.95, r.random()); d = ang(a) * math.cos(dp) + V(0, math.sin(dp), 0); s = V(-math.sin(a), 0, math.cos(a)); up = s.cross(d); up = up if up.y > 0 else -up; col = mul(mixc((.22, .37, .14), (.34, .48, .18), r.random()), lerp(1.05, .70, u)); st = mul((.40, .50, .22), .9)
            if lod == 0: limb(m, P, [.022, .02, .017, .014, .011], 4, st, 0, 0, 'LEAF')
            elif k % 2 == 0: m.poly([P[0] - s * .025, P[0] + s * .025, c + s * .015, c - s * .015], 'LEAF', st)
            E = [(-.38, .16), (-.36, .34), (-.16, .46), (.12, .47), (.42, .36), (.74, .17), (1.0, 0)] if lod == 0 else [(-.38, .24), (-.05, .47), (.45, .34), (1.0, 0)]; q = lambda x, y, sd: c + d * x * S + s * sd * y * S + up * (abs(y) * .30 - .25 * max(0, x) ** 2 + .03 * math.sin(x * 11) * (abs(y) > .3)) * S
            for sd in (-1, 1): # each half is one smooth surface from the midrib to the wavy edge
                X = [min(1, max(0, x)) for x, y in E]; Y = [q(x * .985, 0, sd) for x in X]; W_ = [q(x, y, sd) for x, y in E]; Z_ = [q(lerp(X[i], x, .55), y * .55, sd) + up * S * .05 for i, (x, y) in enumerate(E)] if lod == 0 else None; n = len(E)
                if lod == 0: m.mesh(Y + Z_ + W_, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in (0, 1) for i in range(n - 1)], 'LEAF', mul(col, 1 if sd > 0 else .90))
                else: m.mesh(Y + W_, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], 'LEAF', mul(col, 1 if sd > 0 else .90))
        return m
    return make
def straps(): # bird's-nest fern / shell ginger: long shining blades from one heart
    def make(lod):
        m = M(); r = rng('straps'); N = [44, 26][lod]
        for k in range(N):
            u = k / (N - 1); a = k * 2.39996; L = lerp(.85, 1.45, math.sin(u * 2.4)) * r.uniform(.85, 1.12); e0 = lerp(1.45, .55, u); n = [6, 2][lod]; P = arc(ang(a) * .06 - V(0, .05, 0), a, e0, e0 - lerp(.5, 1.45, u), L, n); W = L * [.078, .11][lod]; s = V(-math.sin(a), 0, math.cos(a)); col = mul(mixc((.30, .48, .14), (.46, .62, .21), r.random()), lerp(1.08, .72, u)); w = [.18, .62, .95, 1, .84, .52, .03] if lod == 0 else [.35, 1, .03]
            for sd in (-1, 1): m.mesh(P + [p + s * sd * W * x + V(0, W * x * .32 + .05 * W * math.sin(i * 2.6 + sd), 0) for i, (p, x) in enumerate(zip(P, w))], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], 'LEAF', mul(col, 1 if sd > 0 else .84))
        return m
    return make

# ------------------------------------------------------------ shrubs, field and garden plants
def hedge(): # 2 m long, 0.8 m deep, 1.35 m high; pieces touch end to end
    def make(lod):
        m = M(); r = rng('hedge', lod); hx, hz, h = 1.0, .36, 1.30; n = [830, 105][lod]; s = [.105, .27][lod]
        m.box((0, h * .5 - .05, 0), (hx, h * .5 - .02, hz - .06), 'LEAF', (.12, .17, .07), skip='d')
        A_ = [('f', hx * h * 2), ('b', hx * h * 2), ('t', hx * hz * 4), ('l', hz * h), ('r', hz * h)]
        for f, area in A_:
            for k in range(round(n * area / sum(x[1] for x in A_))):
                a, b = r.uniform(-1, 1), r.uniform(-1, 1); j = r.uniform(-.045, .055); y = (b * .5 + .5) * h
                p, nr = {'f': (V(a * hx, y, hz + j), V(0, 0, 1)), 'b': (V(a * hx, y, -hz - j), V(0, 0, -1)), 't': (V(a * hx, h + j, b * hz), V(0, 1, 0)), 'l': (V(-hx + .04, y, a * hz), V(-1, 0, 0)), 'r': (V(hx - .04, y, a * hz), V(1, 0, 0))}[f]; p.x = max(-hx + s * .4, min(hx - s * .4, p.x)); g = lerp(.58, 1.02, y / h) * r.uniform(.78, 1.16) * (1 + .10 * math.sin(p.x * 5 + y * 4)); card(m, p, (nr + rv(r) * .42).normalized(), s * r.uniform(.8, 1.25), [3, 6][lod], mul(mixc((.245, .310, .180), (.325, .372, .215), r.random()), g), 3, r)
        return m
    return make
def blade(m, p, f, L, w, lean, col, n=2): # grass blade: base, bend, tip
    s = V(-math.sin(f), 0, math.cos(f)) * w; d = ang(f); q = p + V(0, L * .60, 0) + d * L * lean * .30; e = p + V(0, L * (.97 - lean * .35), 0) + d * L * lean
    if n == 1: m.poly([p - s, p + s, e], 'LEAF', col); return
    m.poly([p - s, p + s, q + s * .8, q - s * .8], 'LEAF', col); m.poly([q - s * .8, q + s * .8, e], 'LEAF', mul(col, 1.1))
def pampas(): # susuki: arching blades, silver plumes that all nod one way
    def make(lod):
        m = M(); r = rng('pampas'); N = [250, 62][lod]
        for k in range(N): a = r.uniform(0, TAU); d = r.random() ** .7 * .42; g = r.uniform(.70, 1.1); blade(m, ang(a) * d - V(0, .05, 0), a + r.uniform(-.6, .6), r.uniform(.9, 1.85), [.010, .034][lod], r.uniform(.35, 1.0), mul((.52, .47, .28) if r.random() < .35 else (.36, .41, .21), g), 2 - lod)
        for k in range([30, 15][lod]):
            a = r.uniform(0, TAU); p = ang(a) * r.uniform(0, .32); h = r.uniform(1.5, 2.25); t = p + V(math.cos(a) * r.uniform(.2, .75) + .12, h, math.sin(a) * r.uniform(.2, .75)); s = V(.004, 0, .003) * (1 + lod * 2); m.poly([p - s, p + s, t + s, t - s], 'LEAF', (.56, .52, .30)); d = V(.42 + r.uniform(-.2, .2), .80, r.uniform(-.3, .3)).normalized(); col = mul(mixc((.86, .80, .68), (.76, .66, .52), r.random()), r.uniform(.9, 1.08))
            for j in range([4, 1][lod]): e = (d + rv(r) * .22).normalized(); A.spray(m, t - d * .04, e, r.uniform(.30, .42), [.045, .085][lod], -.25, .5, col, [2, 1][lod])
        return m
    return make
def rice(): # 4 x 4 m of planted rows; stands on the water or mud that the world lays below
    G = [(.40, .56, .16), (.54, .64, .22)]
    def make(lod):
        m = M(); r = rng('rice'); H = .62
        if lod == 2:
            m.poly([(-2, H * .72, 2), (2, H * .72, 2), (2, H * .72, -2), (-2, H * .72, -2)], 'LEAF', (.42, .54, .17))
            for a, b in (((-2, 2), (2, 2)), ((2, 2), (2, -2)), ((2, -2), (-2, -2)), ((-2, -2), (-2, 2))): m.poly([(a[0], -.1, a[1]), (b[0], -.1, b[1]), (b[0], H * .72, b[1]), (a[0], H * .72, a[1])], 'LEAF', (.34, .46, .14))
            return m
        if lod == 0:
            for i in range(16):
                for j in range(20):
                    x, z = -2 + (i + .5) * .25 + r.uniform(-.02, .02), -2 + (j + .5) * .2 + r.uniform(-.02, .02); g = .92 + .12 * NZ.noise(V(x, 0, z))
                    for k in range(7): a = k * TAU / 7 + r.random(); blade(m, V(x, -.05, z) + ang(a) * .02, a, H * r.uniform(.75, 1.15), .011, r.uniform(.15, .60), mul(mixc(*G, r.random()), g * r.uniform(.82, 1.1)), 1)
            return m
        for i in range(8): # rows of wide blades
            for j in range(17): x, z = -2 + (i + .5) * .5 + r.uniform(-.12, .12), -2 + (j + .5) * 4 / 17; a = r.uniform(0, TAU); [blade(m, V(x, -.05, z) + ang(a + q) * .06, a + q, H * r.uniform(.85, 1.1), .060, .45, mul(mixc(*G, r.random()), r.uniform(.80, 1.0)), 1) for q in (0, 3.1)]
        return m
    return make
def ivy(): # hangs on a wall at z = 0 (the plant is in front, +z), from y = 3.3 down to an uneven edge
    def make(lod):
        m = M(); r = rng('ivy', lod); q = rng('ivyv'); W = 2.0; H = 3.3; low = lambda x: .55 + 1.15 * (NZ.noise(V(x * .9, 7, 0)) + .35) + .5 * NZ.noise(V(x * 3.1, 2, 0)); G = [(.215, .280, .165), (.325, .372, .215)]
        for k in range([10, 4][lod]): # stems
            x = lerp(-1.9, 1.9, (k + .5) / [10, 4][lod]) + q.uniform(-.1, .1); y = max(.1, low(x) + q.uniform(-.45, .1)); P = [V(x + .10 * math.sin(i * 1.9 + k), lerp(H, y, i / 3), .01 + .02 * (i % 2)) for i in range(4)]; limb(m, P if lod == 0 else [P[0], P[3]], [.012] * 4 if lod == 0 else [.018] * 2, 3, BROWN)
        n = [1140, 135][lod]; k = 0
        while k < n:
            x = r.uniform(-W, W); y = H - (H - .05) * r.random() ** .9; edge = low(x) + r.uniform(-.55, .12) * (r.random() < .6); hole = NZ.noise(V(x * 1.1, y * .8, 4))
            if y < edge or (hole < -.32 and r.random() < .85): continue
            k += 1; bulge = .05 + .16 * max(0, NZ.noise(V(x * 1.6, y * 1.6, 1)) + .4) + .13 * smooth(H - .7, H, y); t = r.random(); s = [.135, .30][lod] * r.uniform(.75, 1.25); g = lerp(.46, 1.04, t) * r.uniform(.82, 1.12); card(m, V(max(-W + s * .5, min(W - s * .5, x)), min(y, H - .02), .02 + s * .35 + bulge * t), (V(0, .30, 1) + rv(r) * .45).normalized(), s, [3, 6][lod], mul(mixc(*G, r.random()), g), 2 if r.random() < .55 else 3, r)
        return m
    return make
def moss(m, r, n, place, s, lod): # small cushions, sprouts and ferns on dead wood
    for k in range(n): p, nr = place(r); card(m, p, (nr + rv(r) * .35).normalized(), s * r.uniform(.7, 1.3), [3, 4][lod], mul(mixc((.225, .290, .150), (.325, .365, .190), r.random()), r.uniform(.7, 1.05)), 3, r)
def fernlet(m, r, p, L, lod, n=9): # a small fern
    for k in range(n): a = k * 2.4 + r.random(); P = arc(p, a, 1.1, -.35, L * r.uniform(.8, 1.15), 3); [m.poly([P[i], P[i + 1], P[i + 1] + V(-math.sin(a), -.25, math.cos(a)) * sd * L * .17, P[i] + V(-math.sin(a), -.25, math.cos(a)) * sd * L * .17], 'LEAF', mul(mixc((.225, .325, .125), (.325, .425, .17), r.random()), r.uniform(.85, 1.08)), 1, [(0, i / 3), (0, (i + 1) / 3), (sd, (i + 1) / 3), (sd, i / 3)]) for i in range(3) for sd in (-1, 1)]
def wood_end(m, c, d, rad, n, col): # sawn or broken face, seen from outside along d
    u = d.cross(V(0, 1, 0) if abs(d.y) < .9 else V(1, 0, 0)).normalized(); w = d.cross(u); m.mesh([c + d * .01] + [c + (u * math.cos(TAU * k / n) + w * math.sin(TAU * k / n)) * rad for k in range(n)], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], 'WOOD', col, 0, False)
def lotus(): # y = 0 is the water: round leaves on stalks, lily pads lying flat, flowers
    def make(lod):
        m = M(); r = rng('lotus'); n = [14, 6][lod]
        for k in range(46):
            a = k * 2.39996; d = .27 * math.sqrt(k) * r.uniform(.9, 1.1); p = ang(a) * d; flat = r.random() < .45; h = .018 + .004 * (k % 5) if flat else r.uniform(.18, .62); s = r.uniform(.13, .22) if flat else r.uniform(.18, .31); tilt = rv(r) * (.0 if flat else .22); tilt.y = 0; col = mul(mixc((.27, .45, .20), (.42, .58, .27), r.random()), r.uniform(.82, 1.08)); c = p + V(0, h, 0); g = r.uniform(0, TAU); cup = .02 if flat else s * .28
            N = n - 1 if flat else n; E = [c + ang(g + TAU * i / n) * s * r.uniform(.95, 1.04) + V(0, (0 if flat else cup) + (ang(g + TAU * i / n).dot(tilt)) * s, 0) for i in range(n)]
            for i in range(N): m.poly([c, E[(i + 1) % n], E[i]], 'LEAF', mul(col, 1.05 if i % 2 else .94)) if lod == 0 or i % 2 == 0 or not flat else m.poly([c, E[(i + 1) % n], E[i]], 'LEAF', col)
            if not flat and lod == 0: limb(m, [p - V(0, .1, 0), c], [.008, .007], 3, (.36, .44, .20), 0, 0, 'LEAF')
        for k in range([9, 5][lod]):
            a = k * 2.1 + .4; p = ang(a) * r.uniform(.3, 1.6); h = r.uniform(.10, .72); c = p + V(0, h, 0); col = [(.95, .62, .74), (.96, .90, .92)][k % 2]
            if lod: ball(m, c, (.07, .07, .07), col, 4, 2); continue
            limb(m, [p - V(0, .1, 0), c], [.008, .008], 3, (.36, .44, .20), 0, 0, 'LEAF'); ball(m, c + V(0, .035, 0), .022, (.88, .72, .20), 5, 3)
            for w, q, e in ((8, .115, .45), (7, .095, .95)):
                for i in range(w): f = ang(i * TAU / w + e); s = V(-f.z, 0, f.x) * .034; md = c + f * q * .65 * math.cos(e) + V(0, q * math.sin(e) * .55, 0); m.poly([c, md + s, c + f * q * math.cos(e) + V(0, q * math.sin(e) * 1.1, 0), md - s], 'LEAF', mul(col, r.uniform(.9, 1.04)))
        return m
    return make

# ------------------------------------------------------------ stone
def creased(m, vs, fs, limit=42, mat='ROCK', col=(1, 1, 1)): # smooth faces, but sharp where the stone breaks: vertices are split along the edges
    vs = [Vector(v) for v in vs]; N = []; keep = []
    for f in fs:
        n = V(0, 0, 0)
        for i in range(1, len(f) - 1): n += (vs[f[i]] - vs[f[0]]).cross(vs[f[i + 1]] - vs[f[0]])
        if n.length > 1e-9: N.append(n.normalized()); keep.append(f)
    at = {}; cl = math.cos(math.radians(limit))
    for i, f in enumerate(keep):
        for v in f: at.setdefault(v, []).append(i)
    out, new = [], {}
    for v, F in at.items():
        left = list(F); g = 0
        while left: # faces around the vertex that belong to one smooth patch
            grp = [left.pop(0)]; k = 0
            while k < len(grp):
                for j in list(left):
                    if N[grp[k]].dot(N[j]) > cl: grp.append(j); left.remove(j)
                k += 1
            for j in grp: new[(j, v)] = len(out)
            out.append(vs[v] + V(.0006, .0003, .0006) * g); g += 1
    m.mesh(out, [[new[(i, v)] for v in f] for i, f in enumerate(keep)], mat, col)
def cell(p): return NZ.cell(p * 5.37 + V(.31, .77, .13)) * .5 + .5
def blocks(p, size, A, crack): # stone broken into blocks: each stands out by another amount, with a joint between
    q = V(p.x / size[0], p.y / size[1], p.z / size[2]); w = q * .8; q += V(NZ.noise(w), NZ.noise(w + V(31.4, 0, 0)), NZ.noise(w + V(0, 47.2, 0))) * .28;  d, c = NZ.voronoi(q); return (cell(c[0]) - .5) * A - crack * (1 - smooth(0, .16, d[1] - d[0])) # not NZ.noise_vector: that one is different in every run
ICO = {}
def ico(sub):
    if sub not in ICO: b = A.bmesh.new(); A.bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); b.verts.ensure_lookup_table(); ICO[sub] = ([Vector(v.co) for v in b.verts], [[v.index for v in f.verts] for f in b.faces]); b.free()
    return ICO[sub]
def stone(m, seed, c, h, sub, rot=0, flats=15, rough=.05, round_=.10, limit=38, snow=0, mat='ROCK', col=(1, 1, 1)): # a boulder: a ball cut by random planes, then weathered. h: half sizes
    r = rng('stone', seed); P = [(rv(r), r.uniform(.62, .95)) for _ in range(flats)]; vs, fs = ico(sub); S = V(r.uniform(0, 99), r.uniform(0, 99), 0); out = []; cr, sr = math.cos(rot), math.sin(rot)
    for v in vs:
        k = 1.08
        for n, d in P:
            t = v.dot(n)
            if t > .05: k = min(k, d / t)
        k = lerp(k, 1, round_) + rough * NZ.fractal(v * 2.3 + S, 1, 2.1, 4) + (rough * .5 * NZ.noise(v * 9 + S) if sub > 3 else 0); q = v * k; q = V(q.x * h[0], q.y * h[1], q.z * h[2]); out.append(V(q.x * cr + q.z * sr, q.y, -q.x * sr + q.z * cr) + V(*c))
    fs = [f for f in fs if max(out[i].y for i in f) > -.8]; creased(m, out, fs, limit, mat, col)
    if snow: cap(m, out, fs, snow)
    return out
def cap(m, vs, fs, th, lim=.42): # snow on everything that faces up: it thins out and dives into the stone at its edge
    N = {}
    for f in fs:
        n = (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]])
        for i in f: N[i] = N.get(i, V(0, 0, 0)) + n
    L = {i: smooth(lim - .12, lim + .30, n.normalized().y + .28 * NZ.noise(vs[i] * 1.1)) if n.length > 1e-9 else 0 for i, n in N.items()}; ids = {}; P = []; F = []
    for f in fs:
        if max(L[i] for i in f) <= 0: continue
        for i in f:
            if i not in ids: ids[i] = len(P); P.append(vs[i] + N[i].normalized() * -.05 * (1 - L[i]) + V(0, th * L[i] * (.8 + .5 * NZ.noise(vs[i] * .7)) - .02 * (1 - L[i]), 0))
        F.append([ids[i] for i in f])
    if F: m.mesh(P, F, 'SNOW', (.96, .97, 1))
def wall_rock(m, seed, hx, z0, zb, H, nu, nv, shape, out=lambda x, y, p: p, batter=.14, base=-3.0, front=.76, limit=46, fine=True, topf=None, ends=.55, snow=0):
    """closed body of living rock: front at z about z0, back at zb. topf(x/hx) gives the height share along x, shape(p) the outward displacement, out() may still move a point."""
    top = topf or (lambda u: 1 - (1 - ends) * abs(u) ** 2.4 + .11 * NZ.noise(V(u * 2.1, seed, 0)) + .05 * NZ.noise(V(u * 6.3, seed, 3))); nb = max(3, round(nu * (1 - front))); nf = nu - nb; TH = [lerp(-1.72, 1.72, k / nf) for k in range(nf)] + [lerp(1.72, TAU - 1.72, k / nb) for k in range(nb)]; zc = (z0 + zb) / 2; hz = (z0 - zb) / 2; vs = []; cap_ = max(2, round(nv * .22)); nw = nv - cap_
    def base_at(th, v): # v 0..1 wall, 1..2 cap
        s, c = math.sin(th), math.cos(th); x = hx * math.copysign(abs(s) ** .72, s); z = hz * math.copysign(abs(c) ** .62, c); T = H * top(x / hx); w = min(v, 1); y = lerp(base, T, w); k = 1 - batter * max(0, y) / H; k *= 1 - .10 * smooth(.86, 1, w)
        if v > 1: t = v - 1; k *= 1 - t; y = T + .06 * H * math.sin(t * 1.4) * .6
        return V(x * k, y, zc + z * lerp(1, k, .8))
    for j in range(nv + 1):
        v = j / nw if j <= nw else 1 + (j - nw) / cap_
        for th in TH:
            p = base_at(th, v); n = V(math.sin(th) / hx, 0, math.cos(th) / hz).normalized(); n = (n * (1 - .85 * max(0, v - 1)) + V(0, .15 + .85 * smooth(.85, 1.2, v), 0)).normalized(); q = p + n * shape(p) * (1 - .8 * max(0, v - 1)); vs.append(out(p.x, p.y, q))
    fs = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]; fs = [t for a, b, c, d in fs for t in ((a, b, c), (a, c, d))]; creased(m, vs, fs, limit)
    if snow: cap(m, vs, fs, snow)
    return vs, fs
def crag(seed, style, lod, amp=1.0): # displacement of a cliff. style 0: massive with big blocks, 1: upright columns, 2: tilted layers
    S = V(seed * 17.3, seed * 5.1, seed * 9.7); B, s = [((4.6, 3.4, 4.6), (1.5, 1.1, 1.5)), ((2.5, 9.0, 2.5), (1.0, 2.6, 1.0)), ((7.0, 1.7, 7.0), (2.4, .62, 2.4))][style]
    def f(p):
        q = p + S
        if style == 2: q = V(q.x, q.y + p.x * .22 + .5 * NZ.noise(q * .3), q.z)
        d = 1.5 * NZ.fractal(q * .11, 1, 2.0, 3) + blocks(q, B, 1.9, .30)
        if lod < 2: d += blocks(q * 1.0 + V(40, 0, 0), s, .62, .16 if lod == 0 else 0)
        if lod == 0: d += .12 * NZ.fractal(q * 1.6, 1, 2.0, 2)
        return d * amp
    return f
def tufts(m, r, vs, fs, n, lod, s=(.24, .55)): # green on ledges and in joints
    F = []
    for f in fs:
        n_ = (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]]); c = (vs[f[0]] + vs[f[1]] + vs[f[2]]) / 3; a = n_.length
        if a > 1e-6 and c.y > .3 and c.z > -3: n_ = n_ / a; w = a * (smooth(.15, .7, n_.y) + .35 * smooth(-.05, .5, NZ.noise(c * .35)) * (n_.y > -.2)); F.append((w, c, n_, f))
    tot = sum(x[0] for x in F); acc = 0; k = 0; step = tot / n; nxt = step * .5
    for w, c, n_, f in F:
        acc += w
        while acc > nxt: # evenly over the weighted area
            nxt += step; u, v = r.random(), r.random(); u, v = (1 - u, 1 - v) if u + v > 1 else (u, v); p = vs[f[0]] + (vs[f[1]] - vs[f[0]]) * u + (vs[f[2]] - vs[f[0]]) * v; z = s[lod] * r.uniform(.7, 1.4); hang = r.random() < .3; card(m, p + n_ * z * .45, (n_ + V(0, .5, 0) + rv(r) * .6).normalized(), z, [3, 5][lod], mul(mixc((.27, .42, .13), (.46, .56, .20), r.random()), r.uniform(.62, 1.05)), 3, r, 1.5 if hang else 1)
def coat(n, s=(.30, .66), low=-9): return lambda name, lod, vs, fs: (lambda m: (tufts(m, rng(name, lod), [v if v.y > low else V(v.x, -9, v.z) for v in vs], fs, n[lod], lod, s), m)[1])(M()) # the plants on a rock, as a model of their own
def pair(build, green): # the stone, and its green coat made from the same surface
    return (lambda lod: build(lod)[0]), (lambda lod: green('green', lod, *build(lod)[1:]))
CLIFF = [(14.0, [(108, 40), (38, 14), (16, 6)], .80), (14.8, [(108, 36), (38, 13), (16, 6)], .84), (13.2, [(108, 38), (38, 14), (16, 6)], .76)]
def cliff(k): # 0 big blocks, 1 columns, 2 tilted layers
    H, N, ends = CLIFF[k]; step = [lambda u: .10 * smooth(-.15, .05, u) - .08 * smooth(.45, .6, u), lambda u: .09 * (1 - smooth(.1, .3, u)), lambda u: -.12 * smooth(-.3, .5, u)][k]
    top = lambda u: min(1.06, 1 - (1 - ends) * abs(u) ** 3 + step(u) + .10 * NZ.noise(V(u * 2.6, k + 1, 0)) + .06 * NZ.noise(V(u * 7.3, k + 1, 3)))
    def build(lod): m = M(); vs, fs = wall_rock(m, k + 1, 9.3, 3.0, -5.5, H, *N[lod], crag(k + 1, k, lod), topf=top, batter=.10); return m, vs, fs
    return build
def seastack(): # 22 m needle with a green top and a wave-cut foot
    f = [crag(9, 0, l, 1.0) for l in range(3)]
    def build(lod):
        m = M(); nu, nv = [(76, 56), (28, 18), (12, 8)][lod]; vs, fs = wall_rock(m, 9, 5.6, 4.8, -4.8, 20.6, nu, nv, lambda p: f[lod](p) - 1.2 * math.exp(-((p.y - 1.2) / 1.1) ** 2) + .8 * NZ.noise(p * .16), batter=.42, front=.5, base=-4, topf=lambda u: 1 - .30 * smooth(-.2, .8, u) + .10 * NZ.noise(V(u * 2, 4, 0)))
        if lod == 0: [stone(m, 'st%d' % i, (math.cos(a) * 6.8, -.1, math.sin(a) * 6.2), (1.5, 1.0, 1.3), 3, a) for i, a in enumerate((.4, 2.2, 3.9, 5.2))]
        return m, vs, fs
    return build
def arch(): # stands across the road (road along z). Free opening: 11 m wide up to y = 3.6, 9 m at 5.2, 6.5 m high in the middle
    A0, B0 = 5.95, 7.0 # half width and height of the hole's outline before weathering
    def build(lod):
        m = M(); na, nc = [(72, 46), (26, 16), (12, 8)][lod]; f = crag(5, 0, lod, 1.0); vs = []
        for i in range(na + 1):
            t = lerp(-.12, 1.12, i / na) * math.pi; c, s = math.cos(t), math.sin(t); e = 2 / 3.0; hx, hy = A0 * math.copysign(abs(c) ** e, c), B0 * math.copysign(abs(s) ** e, s); out = V(c * 1.0, s * 1.15, 0).normalized(); foot = max(0, 1 - max(0, s) * 1.4); W = lerp(2.5, 4.6, foot ** 1.2) * (1 + .20 * NZ.noise(V(t * 1.7, 2, 0))); D = lerp(2.7, 4.3, foot) * (1 + .15 * NZ.noise(V(t * 1.3, 8, 0)))
            for j in range(nc):
                a = TAU * j / nc; u = math.copysign(abs(math.cos(a)) ** .75, math.cos(a)); w = math.copysign(abs(math.sin(a)) ** .75, math.sin(a)); p = V(hx, hy, 0) + out * (W * (1 + u)) + V(0, 0, D * w); n = (out * u + V(0, 0, w)).normalized(); q = p + n * f(p) * (.40 + .75 * (u + 1) / 2)
                k = (abs(q.x) / 5.55) ** 3 + (max(q.y, 0) / 6.62) ** 3 # nothing may reach into the opening
                if k < 1 and q.y > -.5: z = max(k, 1e-6) ** (-1 / 3); q = V(q.x * z, q.y * z, q.z)
                elif q.y <= -.5 and abs(q.x) < 5.55: q.x = math.copysign(5.55, p.x)
                vs.append(q)
        fs = [(i * nc + j, i * nc + (j + 1) % nc, (i + 1) * nc + (j + 1) % nc, (i + 1) * nc + j) for i in range(na) for j in range(nc)]; fs = [t for a, b, c, d in fs for t in ((a, b, c), (a, c, d))]; creased(m, vs, fs, 46)
        return m, vs, fs
    return build
def cave(): # rock face with a dark mouth 5.4 m wide and 4.6 m high that goes 7 m in (not a way through)
    def make(lod):
        m = M(); nu, nv = [(112, 46), (44, 18), (18, 8)][lod]; f = crag(7, 0, lod, .85); hole = lambda x, y: 1 - smooth(.86, 1.14, ((abs(x) / 2.7) ** 2.6 + (max(y + .4, 0) / 5.0) ** 2.6) ** (1 / 2.6) + .10 * NZ.noise(V(x * .8, y * .8, 3)))
        def shape(p): return f(p)
        def out(x, y, q):
            if q.z > -2:
                h = hole(q.x, q.y)
                if h > 0: d = 7.0 * h; k = 1 - .22 * h; return V(q.x * k, lerp(q.y, max(q.y * .86, -.05) if q.y > 0 else -.05, h), q.z - d)
            return q
        wall_rock(m, 7, 8.2, 3.2, -7.5, 11.0, nu, nv, shape, out, ends=.45, front=.84); return m
    return make
def boulders(k): # 0 three big blocks, 1 wide low field, 2 one giant with rubble
    r = rng('boulders', k); L = [[((0, .75, 0), (1.9, 1.45, 1.6)), ((2.3, .35, .9), (1.15, .85, 1.0)), ((-1.9, .30, 1.2), (.95, .72, 1.1)), ((.5, .15, 2.1), (.62, .45, .55))], [((-1.5, .32, -.4), (1.35, .75, 1.1)), ((1.2, .28, .5), (1.15, .70, 1.25)), ((-.1, .18, 1.7), (.75, .50, .65)), ((2.6, .15, -1.0), (.70, .48, .80)), ((-2.7, .12, 1.3), (.55, .40, .50)), ((.5, .15, -1.5), (.65, .46, .55))], [((0, 1.5, 0), (2.9, 2.5, 2.4)), ((3.0, .25, 1.2), (.95, .65, .80)), ((-2.6, .20, 1.7), (.80, .55, .70)), ((1.2, .12, 2.7), (.50, .36, .45))]][k]
    def make(lod):
        m = M(); [stone(m, 'b%d.%d' % (k, i), c, h, [[4, 3, 3, 3, 3, 3], [2, 2, 2, 1, 1, 1], [2, 1, 1, 1, 1, 1]][lod][i] if k != 1 else [3, 2, 1][lod] if i < 3 else [3, 1, 1][lod], i * 1.3, 15 + 4 * (i == 0)) for i, (c, h) in enumerate(L)]; return m
    return make
def riverstones(): # worn flat stones, 5 x 4 m
    def make(lod):
        m = M(); r = rng('river'); put = []
        for k in range(400):
            if len(put) >= 26: break
            s = [.75, .5, .32][min(2, len(put) // 5)] * r.uniform(.75, 1.2); a = r.uniform(0, TAU); d = math.sqrt(r.random()); p = V(math.cos(a) * 2.3 * d, 0, math.sin(a) * 1.8 * d)
            if all((p - q).length > (s + t) * .86 for q, t in put): put.append((p, s))
        for i, (p, s) in enumerate(put):
            if i >= [24, 13, 9][lod]: break
            stone(m, 'r%d' % i, (p.x, s * .10, p.z), (s, s * r.uniform(.34, .48), s * r.uniform(.68, .9)), ([3, 2, 1] if i < [5, 1, 0][lod] else [2, 1, 1])[lod], r.uniform(0, 6), 7, .03, .45, 60, mat='CONCRETE', col=mul(mixc((.30, .30, .29), (.46, .43, .38), r.random()), r.uniform(.75, 1.1)))
        return m
    return make
def snowrock(k):
    L = [[((0, .8, 0), (2.0, 1.6, 1.7)), ((2.1, .3, 1.0), (.95, .75, .9)), ((-1.8, .25, 1.1), (.8, .6, .75))], [((0, 1.9, 0), (2.5, 3.4, 2.2)), ((1.9, .9, .9), (1.4, 1.7, 1.2)), ((-2.2, .4, .8), (1.1, .9, 1.0))]][k]
    def make(lod): m = M(); [stone(m, 's%d.%d' % (k, i), c, h, [[4, 3, 2], [2, 2, 1], [2, 1, 1]][lod][i], i * 1.7, 14, .06, .06, snow=.20 if k else .24) for i, (c, h) in enumerate(L)]; return m
    return make

# ------------------------------------------------------------ undergrowth, grass and stones of the waysides
def shrub(v): # 0 round evergreen, 1 tall and loose, 2 low grey-green cushion of the dunes
    s = 'shrub%d' % v; E = Crown(s, (0, [.62, 1.15, .32][v], 0), [.85, .95, .95][v], [.62, 1.05, .40][v], [.60, 1.0, .34][v], .30); W, S = stems(s, [6, 6, 9][v], .07, [.85, 1.7, .42][v], [.018, .022, .014][v], E, [.45, .55, .62][v], 4, .18, (.25, 1.15), sub=4, twig=3, size=[.30, .38, .24][v], flatness=.45)
    C = [[(.235, .295, .175), (.330, .372, .215)], [(.27, .335, .185), (.375, .425, .225)], [(.33, .345, .265), (.44, .445, .335)]][v]; return plantform(s, W, S, BROWN, 0, C, [(1500, 250), (1500, 250), (1300, 210)][v], [(.075, .11), (.095, .14), (.05, .08)][v], (3, 3), budget=(330, 30), flare=0, sides=(4, 3, 3), wide=.60, lit=(.38, 1.10), fan=1.3)
def fern(v): # 0 wood fern: broad feathered fronds, 1 sword fern, 2 young, low and bright
    G = [[(.215, .330, .115), (.335, .440, .165)], None, [(.280, .390, .130), (.400, .490, .185)]][v]; U = [(.085, .107, .240, .950), (.310, .020, .460, .765), (.715, .105, .845, .900)]
    def make(lod):
        m = M(); s = 'fern%d' % v; r = rng(s); N = [13, 17, 10][v]
        for k in range(N):
            u = k / (N - 1); a = k * 2.39996 + r.uniform(-.25, .25); L = [1.10, .85, .55][v] * r.uniform(.78, 1.08) * lerp(.8, 1, min(1, u * 2)); e0 = lerp(1.25, .55, u); P = arc(ang(a) * .05 - V(0, .04, 0), a, e0, e0 - lerp(1.0, 1.45, u), L, [6, 3][lod]); side = V(-math.sin(a), 0, math.cos(a)); n = len(P) - 1
            if v == 1: # the photographed frond
                x0, y0, x1, y1 = U[k % 3]; c = (x0 + x1) / 2; w = L * .105; g = r.uniform(.8, 1.15); g = (min(1, .85 * g),) * 3
                for sd in ((-1, 1) if lod == 0 else (0,)):
                    for i in range(n):
                        t0, t1 = i / n, (i + 1) / n; q = lambda t: lerp(y1, y0, t); o = V(0, w * .35, 0)
                        if sd: m.poly([P[i], P[i + 1], P[i + 1] + side * sd * w + o, P[i] + side * sd * w + o][::sd], 'SCAN', g, 23, [(c, q(t0)), (c, q(t1)), (c + sd * (x1 - x0) / 2, q(t1)), (c + sd * (x1 - x0) / 2, q(t0))][::sd], True)
                        else: m.poly([P[i] - side * w, P[i + 1] - side * w, P[i + 1] + side * w, P[i] + side * w], 'SCAN', g, 23, [(x0, q(t0)), (x0, q(t1)), (x1, q(t1)), (x1, q(t0))], True)
                continue
            col = mixc(*G, r.random()); col = mul(col, lerp(1.08, .78, u)); q = [13, 6][lod]
            if lod == 0: limb(m, P[::2], [.007, .005, .003, .002], 3, mul(mixc(col, (.42, .36, .18), .5), .9), 0, 0, 'LEAF')
            for i in range(q):
                t = .20 + .78 * i / (q - 1); p, d = along(P, t); l = L * .34 * math.sin(math.pi * min(1, .30 + .70 * t)) ** .85 + .02
                for sd in (-1, 1): e = (side * sd + d * .45 - V(0, .22, 0)).normalized(); w = d * l * [.21, .40][lod]; m.poly([p + e * l, p - w, p + w], 'LEAF', mul(col, r.uniform(.84, 1.12) * (1 if sd > 0 else .9)), 1, [(0, 1), (-1, 0), (1, 0)])
        return m
    return make
def tussock(m, r, c, n, H, R, w, cols, lean=(.25, .9), dry=(.52, .475, .33), some=.15, wind=0, one=False): # grass from one root: dark and close at the foot, light at the ends
    for k in range(n):
        a = r.uniform(0, TAU); p = c + ang(a) * R * r.random() ** .6 - V(0, .04, 0); L = H * r.uniform(.55, 1.10); f = a + r.uniform(-.7, .7); d = (ang(f) + V(wind, 0, 0)); l = r.uniform(*lean); g = r.uniform(.78, 1.14); col = mul(dry if r.random() < some else mixc(*cols, r.random()), g); s = V(-math.sin(f), 0, math.cos(f)) * w * r.uniform(.75, 1.25); q = p + V(0, L * .56, 0) + d * L * l * .26; e = p + V(0, L * (.96 - l * .42), 0) + d * L * l * .85
        if one: m.poly([p - s, p + s, e], 'LEAF', mul(col, .86)); continue
        m.poly([p - s, p + s, q + s * .8, q - s * .8], 'LEAF', mul(col, .70)); m.poly([q - s * .8, q + s * .8, e], 'LEAF', col)
def ears(m, r, c, n, H, R, col, lod, size=.16, wind=.1, wide=.012): # seed heads above the grass
    for k in range(n):
        a = r.uniform(0, TAU); p = c + ang(a) * R * r.random(); t = p + ang(a) * H * r.uniform(.05, .30) + V(wind * H, H * r.uniform(.82, 1.15), 0); s = ang(a + 1.57) * .0042 * (1 + 1.5 * lod); m.poly([p - s, p + s, t + s * .8, t - s * .8], 'LEAF', mul(col, .74)); d = (t - p).normalized() + V(wind, -.15, 0); w = ang(a + 1.57) * wide * (1 + .8 * lod); g = mul(col, r.uniform(.85, 1.12)); q = t - d * size * .3; m.poly([q, q + d * size * .45 + w, q + d * size, q + d * size * .45 - w], 'LEAF', g)
def dunegrass(v): # marram: pale arching tufts that lean with the wind
    def make(lod):
        m = M(); r = rng('dune', v); C = [(.41, .435, .29), (.55, .535, .385)]; K = [[(0, 0, 1)], [(0, 0, 1), (.75, .35, .72), (-.45, .62, .55)], [(0, 0, .62), (.34, -.2, .45)]][v]; tot = sum(q[2] ** 2 for q in K)
        for x, z, k in K:
            n = [[430, 100], [520, 125], [260, 62]][v][lod]; n = round(n * k * k / tot); tussock(m, r, V(x, 0, z), n, 1.05 * k, .22 * k, [.0075, .0190][lod], C, (.35, 1.15), (.61, .565, .42), .35, .28, lod == 1); ears(m, r, V(x, 0, z), round([26, 9][lod] * k), 1.12 * k, .16 * k, (.62, .56, .42), lod, .17, .22)
        return m
    return make
def roadgrass(v): # tall grass of the verges, uncut. 0 lush, 1 seeding and drier, 2 long strip
    def make(lod):
        m = M(); r = rng('verge', v); C = [[(.27, .36, .14), (.38, .46, .19)], [(.34, .39, .18), (.47, .48, .24)], [(.28, .37, .14), (.41, .48, .20)]][v]; K = [(r.uniform(-1, 1) * [.55, .55, 1.15][v], r.uniform(-1, 1) * [.5, .5, .28][v], r.uniform(.62, 1.08)) for _ in range([9, 9, 13][v])]
        for x, z, k in K: tussock(m, r, V(x, 0, z), [round([96, 88, 74][v] * k), round([26, 24, 17][v] * k)][lod], [.74, .84, .62][v] * k, .22, [.0095, .021][lod], C, (.15, .85), some=[.08, .28, .10][v], one=lod == 1); ears(m, r, V(x, 0, z), [[3, 7, 3], [1, 3, 1]][lod][v], [.88, .98, .74][v] * k, .12, (.54, .50, .36), lod, .12, .05, .009)
        return m
    return make
def turf(v): # low grass for the middle of a track and its edges: tufts, clover and bare gaps
    def make(lod):
        m = M(); r = rng('turf', v); hx, hz = [(.45, 1.0), (.8, .8)][v]
        for k in range([30, 32][v]):
            x, z = r.uniform(-1, 1), r.uniform(-1, 1); g = 1.12 - .5 * max(abs(x), abs(z)) ** 2; tussock(m, r, V(x * hx, 0, z * hz), [44, 8][lod], .21 * g * r.uniform(.6, 1.3), .19, [.0070, .021][lod], [(.32, .39, .19), (.45, .50, .27)], (.3, 1.2), some=.16, one=True)
        return m
    return make
def flower(m, p, up, w, kind, lod, col, r):
    x = up.cross(V(1, 0, .2)).normalized(); z = up.cross(x)
    if lod: m.poly([p - x * w, p - z * w, p + x * w, p + z * w], 'LEAF', col); return
    if kind == 2: # bell: hangs from its stalk
        n = 5; m.mesh([p + V(0, w * .5, 0)] + [p + (x * math.cos(TAU * i / n) + z * math.sin(TAU * i / n)) * w * .55 - V(0, w * .15, 0) for i in range(n)] + [p + (x * math.cos(TAU * i / n) + z * math.sin(TAU * i / n)) * w * .85 - V(0, w * 1.0, 0) for i in range(n)], [(0, i + 1, (i + 1) % n + 1) for i in range(n)] + [(i + 1, n + i + 1, n + (i + 1) % n + 1, (i + 1) % n + 1) for i in range(n)], 'LEAF', col); return
    n = 5 if kind == 1 else 8
    for i in range(n): # petals, then the middle
        a = TAU * i / n; d = x * math.cos(a) + z * math.sin(a); s = (z * math.cos(a) - x * math.sin(a)) * w * (.34 if kind == 1 else .20); m.poly([p, p + d * w * .7 - s + up * w * .12, p + d * w + up * w * .10, p + d * w * .7 + s + up * w * .12], 'LEAF', mul(col, r.uniform(.92, 1.04)))
    c = w * .26; m.poly([p + x * c + up * w * .14, p + z * c + up * w * .14, p - x * c + up * w * .14, p - z * c + up * w * .14], 'LEAF', (.72, .52, .12))
def meadow(v): # wild flowers in grass, each kind in groups of its own. 0 mixed, 1 white and yellow, 2 bellflowers
    FL = [(.86, .84, .78), (.82, .66, .16), (.44, .37, .68), (.70, .44, .56)]; mix = [(0, 1, 2, 3), (0, 1, 0, 1), (2, 2, 0, 2)][v]
    def make(lod):
        m = M(); r = rng('meadow', v); R = [1.0, .85, .8][v]; P = [ang(k * 2.39996) * R * .80 * math.sqrt((k + .5) / 14) for k in range(14)]
        for p in P: tussock(m, r, p, [80, 9][lod], .42 * r.uniform(.65, 1.2), .27, [.0085, .023][lod], [(.30, .375, .175), (.43, .485, .24)], (.2, 1.0), some=.14, one=True)
        G = [ang(k * 2.4 + v) * R * .62 * math.sqrt((k + .4) / 7) for k in range(7)]
        for k in range([46, 30][lod]):
            i = k % 7; kind = mix[i % 4]; p = G[i] + ang(r.uniform(0, TAU)) * r.random() * .24; h = r.uniform(.26, .52); t = p + V(r.uniform(-.07, .07), h, r.uniform(-.07, .07)); s = V(.0038, 0, .003) * (1 + 1.5 * lod); m.poly([p - s, p + s, t], 'LEAF', (.27, .35, .14)); flower(m, t, (V(0, 1, 0) + rv(r) * .45).normalized(), [.029, .021, .032, .025][kind] * r.uniform(.85, 1.2) * [1, 1.25][lod], kind, lod, mul(FL[kind], r.uniform(.86, 1.04)), r)
        return m
    return make
def hydrangea(v): # mophead. 0 blue to violet, 1 clear blue, 2 low, pale blue
    s = 'hyd%d' % v; k0 = [1, 1.12, .78][v]; HUE = [[(.36, .43, .74), (.46, .44, .73), (.43, .54, .78), (.55, .48, .70)], [(.30, .41, .74), (.36, .47, .78), (.43, .55, .80)], [(.52, .60, .78), (.60, .66, .80), (.55, .58, .74)]][v]
    def make(lod):
        m = M(); r = rng(s, lod); q = rng(s, 'f'); Q = []
        for k in range(7): a = k * TAU / 7; limb(m, [V(0, -.1, 0), ang(a) * .3 * k0 + V(0, .5 * k0, 0)], [.014, .008], 3, BROWN) if lod == 0 or k % 2 else None
        n = [430, 48][lod]
        for k in range(n): # one real leaf on each piece near by, a few far away
            u = (k + .5) / n; a = k * 2.39996; e = math.asin(min(1, lerp(.02, 1, 1 - u))); t = r.uniform(.70, 1.0) * k0; b = 1 + .16 * NZ.noise(V(math.cos(a) * 1.4, u * 3, math.sin(a) * 1.4 + v * 9)); o = V(math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)); p = V(o.x * .92, .10 + o.y * .88, o.z * .92) * t * b; nr = (o * .7 + V(0, .75, 0) + rv(r) * .38).normalized(); g = lerp(.45, 1.05, .5 * o.y + .5 * smooth(.70, .96, t / k0)) * r.uniform(.82, 1.12); card(m, p, nr, [.082, .17][lod] * r.uniform(.8, 1.2) * k0 ** .5, [1, 2][lod], mul(mixc((.255, .315, .180), (.335, .385, .215), r.random()), g), 3, r)
        N = [24, 25, 15][v]
        for k in range(N):
            u = (k + .5) / N; a = k * 2.39996 + q.uniform(-.25, .25); e = lerp(1.45, .15, u ** .8); f = q.uniform(.92, 1.06) * k0; p = V(math.cos(a) * math.cos(e) * .95, .14 + math.sin(e) * .93, math.sin(a) * math.cos(e) * .95) * f; z = q.uniform(.085, .125); c = mul(q.choice(HUE), q.uniform(.86, 1.05)); g0 = lerp(1, .8, u); c = mul(c, g0)
            if lod: ball(m, p, (z * 1.15, z * .92, z * 1.15), c, 4, 2, half=True) if k % 5 < 3 - (v == 1) else None; continue
            ball(m, p, (z * .84, z * .70, z * .84), mul(c, .62), 6, 3)
            for j in range(20): y = 1 - 1.55 * (j + .5) / 20; t = j * 2.39996; h = math.sqrt(max(0, 1 - y * y)); o = V(math.cos(t) * h, y, math.sin(t) * h); w = z * .30; x = o.cross(rv(r)).normalized() * w; y_ = x.cross(o); i = r.randrange(900); w0 = p + V(o.x * z, o.y * z * .85, o.z * z); m.poly([w0 - x - y_, w0 + x - y_, w0 + x + y_, w0 - x + y_], 'LEAF', mul(c, r.uniform(.84, 1.16)), 2, [(i, 0), (i + 2, 0), (i + 2, 2), (i, 2)])
        return m
    return make
def bark_tube(m, P, R, n, col=(1, 1, 1), layer=10): # lying or standing wood with the photographed bark laid properly around it (BARK only fits upright trunks)
    x = 0; ring = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = d.cross(V(0, 1, 0) if abs(d.y) < .9 else V(1, 0, 0)).normalized(); w = d.cross(u); x += (p - P[i - 1]).length if i else 0; ring.append(([p + (u * math.cos(TAU * k / n) + w * math.sin(TAU * k / n)) * (R[i] * (1 + .10 * NZ.noise(V(k * 1.7, i * .9, R[0] * 40)))) for k in range(n)], x))
    rep = max(1, round(TAU * R[0] / 1.6))
    for (a, xa), (b, xb) in zip(ring, ring[1:]):
        for k in range(n): q = (k + 1) % n; m.poly([a[k], a[q], b[q], b[k]], 'SCAN', col, layer, [(rep * k / n, xa / 1.6), (rep * (k + 1) / n, xa / 1.6), (rep * (k + 1) / n, xb / 1.6), (rep * k / n, xb / 1.6)], True)
def mosscap(m, place, nu, nv, th, seed, lim=-.05, col=(1, 1, 1)): # a skin of moss on what faces the sky; place(u, v) -> point, normal. It dives into the wood along its ragged edge
    vs = []; N = []
    for j in range(nv + 1):
        for i in range(nu + 1): p, n = place(i / nu, j / nv); e = min(i, nu - i) / nu * 9; f = smooth(-.25, .30, NZ.noise(p * 1.9 + V(seed, 0, 0)) + .55 * NZ.noise(p * 5.3 + V(0, seed, 0)) - lim + min(0, n.y - .88) * 5 - max(0, .5 - e)); vs.append(p + n * (lerp(-.05, th, f) + .012 * NZ.noise(p * 14))); N.append(f)
    w = nu + 1; m.mesh(vs, [q for j in range(nv) for i in range(nu) for q in [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i)] if max(N[a] for a in q) > .12], 'ROCK', col)
def log(v): # along x: 0 is 5.2 m, half rotten under moss; 1 is 3.4 m, thinner and drier
    L, r0 = [(2.6, .40), (1.7, .22)][v]; r1 = r0 * [.68, .72][v]
    def make(lod):
        m = M(); r = rng('log', v); X = lambda t: V(lerp(-L, L, t), r0 * .76 - r0 * .22 * t + .035 * math.sin(t * 9), [.10, .05][v] * math.sin(t * 6)); Q = lambda t: lerp(r0, r1, t); n = [9, 3][lod]; k = [14, 7][lod]; bark_tube(m, [X(i / n) for i in range(n + 1)], [Q(i / n) for i in range(n + 1)], k, [(.92, .92, .90), (1, 1, 1)][v]); wood_end(m, X(0), V(-1, 0, 0), r0, k, (.42, .32, .20)); wood_end(m, X(1), V(1, 0, 0), r1, k, (.36, .27, .17))
        for t, a, l in (((.33, .9, .55), (.63, 2.3, .8), (.81, .5, .4)) if v == 0 else ((.30, 1.2, .7), (.55, 2.5, .5), (.78, .8, .6))): o = X(t); e = V(.35, math.sin(a), math.cos(a)).normalized(); limb(m, [o, o + e * (r0 * .75 + l * .5), o + e * (r0 * .75 + l) + V(.05, 0, 0)], [r0 * .19, r0 * .14, r0 * .07], [6, 3][lod], (.30, .23, .17), tip=True)
        nv = [8, 3][lod]; up = lambda w: V(0, math.sin(lerp(.12, math.pi - .12, w)), -math.cos(lerp(.12, math.pi - .12, w))); on = lambda u, w: (X(u) + up(w) * Q(u) * 1.03, up(w)); mosscap(m, on, [30, 8][lod], nv, [.032, .018][v], 3 + 5 * v, [-.10, .16][v])
        r = rng('logf', v)
        for t in ((.20, .55, .86) if v == 0 else (.7,)): fernlet(m, r, X(t) + V(0, Q(t) * .92, .05), [.42, .26][v], lod, [9, 5][lod])
        moss(m, r, [70, 6][lod] // (1 + v), lambda r: on(r.uniform(.03, .97), r.gauss(.5, .17)), [.055, .11][lod], lod)
        return m
    return make
def stump(v): # 0 sawn long ago and overgrown, 1 snapped off, taller
    def make(lod):
        m = M(); r = rng('stump', v); n = [18, 9][lod]; H = [.52, .82][v]; k0 = [1, .72][v]; rim = [H + ([.03, .15][v] * math.sin(k * 1.1) + ([.05, .42][v] if k in (3, 4, 5) else 0)) for k in range(18)][::18 // n]; W = lambda a: max(0, math.cos(a * 5 + .6)) ** .7; ring = lambda y, rad, f: [V(math.cos(TAU * k / n) * rad * k0 * (1 + f * W(TAU * k / n)), rim[k] if y is None else y, math.sin(TAU * k / n) * rad * k0 * (1 + f * W(TAU * k / n))) for k in range(n)]
        B = [ring(-.35, .74, .75), ring(.02, .56, .52), ring(.17, .45, .24), ring(None, .40, .08)]; vs = sum(B, []); m.mesh(vs, [(i * n + (k + 1) % n, i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n) for i in range(3) for k in range(n)], 'BARK', (.32, .25, .18)); top = [V(p.x * .90, p.y - .015, p.z * .90) for p in B[3]]; m.mesh(B[3] + top, [((k + 1) % n, k, n + k, n + (k + 1) % n) for k in range(n)], 'WOOD', (.30, .23, .15), 0, False); m.mesh([V(0, H - .05, 0)] + top, [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)], 'WOOD', (.40, .32, .22), 0, v == 0)
        def side(u, w): a = u * TAU; y = lerp(-.05, H * .93, w); rad = lerp(.58 * (1 + .52 * W(a)), .405 * (1 + .08 * W(a)), min(1, (w * 1.05) ** .45)) * k0; return ang(a) * (rad + .01) + V(0, y, 0), (ang(a) + V(0, .85 - .6 * w, 0)).normalized()
        mosscap(m, lambda u, w: (ang(u * TAU) * w * .37 * k0 + V(0, H - .035, 0), V(0, 1, 0)), [12, 7][lod], 2, .02, 21 + v, .02)
        fernlet(m, r, V(.50 * k0, .02, .32 * k0), .42, lod, [9, 5][lod]); fernlet(m, r, V(-.30, .02, -.52 * k0), .30, lod, [7, 4][lod]); moss(m, r, [60, 10][lod], lambda r: side(r.random(), r.random() ** 1.4), [.045, .10][lod], lod); return m
    return make
def rockscan(m, k, tris, size, at, turn, sink=.20): # a scanned rock (scans/objects/rock_moss_set_01, CC0) under the game's own mossy stone
    v, i = A.scanned('rock_moss_set_01', f'rock_moss_set_01_rock0{k + 1}', 26, tris, 0, move=A.centre); q = max(math.hypot(p[0], p[2]) for p in v); m.scan(([(*p[:6], *p[6:8], MAT['ROCK'], 1, 1, 1) for p in v], i), (at[0], -sink * size, at[1]), turn, size / q)
def mossrock(v): # 0 knee high, 1 waist high with a smaller one beside it, 2 a big one with its rubble; ferns and grass close the foot
    Q = [[(0, .42, 0, 0, .3)], [(1, .95, 0, 0, 1.0), (3, .42, .95, .45, 2.0)], [(4, 1.75, 0, 0, .4), (2, .80, 1.75, .75, 1.7), (5, .50, -1.55, 1.15, 2.8), (0, .32, .6, 1.85, .2)]][v]; tot = sum(q[1] ** 1.2 for q in Q)
    def make(lod):
        m = M(); r = rng('mossrock', v); n = [[620, 150], [1200, 150], [1620, 170]][v][min(lod, 1)] if lod < 2 else 90
        for k, s, x, z, t in Q: rockscan(m, k, max(16, round(n * s ** 1.2 / tot)), s, (x, z), t)
        if lod == 2: m.poly([(0, 0, 0)] * 3, 'ROCK'); return m
        for k, s, x, z, t in Q:
            for j in range([round(5 * s) + 1, 1][lod]): a = r.uniform(0, TAU); p = V(x, 0, z) + ang(a) * s * r.uniform(.72, .98); (fernlet(m, r, p, r.uniform(.22, .40), lod, [7, 4][lod]) if j % 3 == 0 else tussock(m, r, p, [16, 4][lod], .26, .10, [.005, .014][lod], [(.26, .34, .14), (.37, .43, .18)], (.3, 1.1), one=True))
        return m
    return make
def loose_stones(v): # 0 pebbles along a path edge (2.2 x .7 m), 1 wider scatter, 2 a few stones of 15-35 cm
    def make(lod):
        m = M(); r = rng('stones', v); N, hx, hz, a, b = [(46, 1.1, .32, .018, .060), (52, .9, .9, .020, .075), (9, .7, .55, .07, .18)][v]
        for k in range(N):
            s = lerp(a, b, r.random() ** 2.2); x, z = r.gauss(0, .5) * hx, r.gauss(0, .5) * hz; x, z = max(-hx, min(hx, x)), max(-hz, min(hz, z)); g = r.uniform(.62, 1.0)
            if lod and (s < lerp(a, b, .22) or k % 3 == 2): continue
            stone(m, f'p{v}{k}', (x, s * .22, z), (s * r.uniform(.85, 1.3), s * r.uniform(.5, .8), s), 1 if v < 2 else [2, 1][lod], r.uniform(0, 3), 9, .05, .25, 50, col=(g, g, g), mat='ROCK')
        return m
    return make

# ------------------------------------------------------------ falling water
def sheet(m, prof, x0, x1, nx, seed, lift, rag=.25, thin=0): # FALLS along a profile of (y, z) points; uv.x across, uv.y down the fall, both in metres
    L = [0]
    for (ya, za), (yb, zb) in zip(prof, prof[1:]): L.append(L[-1] + math.hypot(yb - ya, zb - za))
    X = lambda i, j: lerp(x0 + rag * NZ.noise(V(L[j] * .45, seed, 1)) + thin * L[j], x1 + rag * NZ.noise(V(L[j] * .45, seed, 9)) - thin * L[j], i / nx); Z = lambda x, j: prof[j][1] + lift + .16 * NZ.noise(V(x * .9, L[j] * .30, seed)) * (0 if j == 0 else 1)
    P = [[V(X(i, j), prof[j][0], Z(X(i, j), j)) for i in range(nx + 1)] for j in range(len(prof))]
    for j in range(len(prof) - 1):
        for i in range(nx): a, b, c, d = P[j + 1][i], P[j + 1][i + 1], P[j][i + 1], P[j][i]; m.poly([a, b, c, d], 'FALLS', (1, 1, 1), 0, [(a.x + seed * 7, L[j + 1]), (b.x + seed * 7, L[j + 1]), (c.x + seed * 7, L[j]), (d.x + seed * 7, L[j])], True)
def pool(m, r, cz, R, n, foam=True): # dark water with a bright ring of spray where the fall lands
    ring = lambda k, y, w=0: [V(math.cos(TAU * i / n) * k * 1.15 * (1 + w * NZ.noise(ang(TAU * i / n) * 1.7 + V(5, 0, 0))), y, cz + math.sin(TAU * i / n) * k * .85 * (1 + w * NZ.noise(ang(TAU * i / n) * 1.7 + V(5, 0, 0)))) for i in range(n)]
    e = ring(R, .06, .2); m.mesh([V(0, .06, cz)] + e, [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)], 'WATER', (1, 1, 1))
def fall(k): # 1: 12 m in two steps, 2: 28 m in three, 3: 60 m thin veil
    H, W, hx, z0, zb, S = {1: (12.0, 6.0, 8.0, 1.2, -5.5, [(1.0, 0), (.42, 1.3), (0, .5)]), 2: (28.0, 9.0, 13.0, 1.5, -8.5, [(1.0, 0), (.62, 1.7), (.24, 1.5), (0, .6)]), 3: (60.0, 12.0, 17.0, 1.5, -11.0, [(1.0, 0), (.12, 2.6), (0, .9)])}[k]
    rec = [0, 1.7, 2.3, 2.6][k]; lip = z0 - rec # the water runs in a channel this deep in the face
    prof = [(H + .02, lip - 3.2), (H, lip - .3)]; z = lip + .35
    for i in range(len(S) - 1): # each step: a free fall that bends outwards, then a splash over the ledge
        ya, yb, dz = S[i][0] * H, S[i + 1][0] * H, S[i + 1][1]; n = max(3, round((ya - yb) / 3.2)); prof += [(lerp(ya, yb, (q / n) ** 1.0) - (.05 if q == n else 0), z + (.55 if k < 3 else .9) * math.sqrt(q / n) - (.35 if q == 0 else 0)) for q in range(0 if i else 1, n + 1)]; z += (.55 if k < 3 else .9) + dz * .55
    steps = [(s[0] * H, sum(q[1] for q in S[1:i + 1]) * .55 + (.55 if k < 3 else .9) * i) for i, s in enumerate(S)]
    def make(lod):
        m = M(); nu, nv = {1: [(92, 40), (36, 14), (16, 7)], 2: [(112, 62), (44, 22), (18, 10)], 3: [(116, 98), (46, 36), (18, 12)]}[k][lod]; f = crag(20 + k, 0 if k != 2 else 1, lod, 1.0 if k == 1 else 1.25)
        def top(u): x = abs(u) * hx; return (1 + (.16 if k == 1 else .10) * smooth(W / 2 - .2, W / 2 + 1.6, x) - .42 * smooth(W / 2 + 2, hx, x) + .05 * NZ.noise(V(u * 5, k, 0)) * smooth(W / 2, W / 2 + 2, x)) * (1 - (.02 if k > 1 else .03))
        def out(x, y, q): # carve the channel and its ledges
            if q.z < zb + 1.5: return q
            c = 1 - smooth(W / 2 - .3, W / 2 + 1.5, abs(q.x)); led = 0
            for (ya, za), (yb, zq) in zip(steps, steps[1:]):
                if q.y < yb + .4: led = max(led, zq * (1 - smooth(yb - .5, yb + .4, q.y)))
            wall = lip - .25 + led + .35 * NZ.noise(q * .7)
            return V(q.x, q.y, lerp(q.z + led * .55, min(wall, q.z) if q.y > .2 else wall, c)) if c > 0 else V(q.x, q.y, q.z + led * .35)
        vs, fs = wall_rock(m, 20 + k, hx, z0, zb, H, nu, nv, f, out, batter=.10, topf=top, front=.84)
        nx = [6, 3, 1][lod]; st = [1, 2, 4][lod]; Pf = prof if lod == 0 else [prof[0], prof[1]] + prof[2:-1][::st] + [prof[-1]]
        if k < 3: sheet(m, Pf, -W / 2, W / 2, nx, 1, 0, .5)
        else: sheet(m, Pf, -W * .36, W * .30, nx, 1, 0, .9)
        if lod < 2: sheet(m, Pf[1:], -W * [0, .42, .40, .20][k], W * [0, .06, .10, .05][k], max(2, nx // 2), 3, .22, .8); sheet(m, Pf[1:], W * [0, .16, .20, .12][k], W * [0, .45, .42, .47][k], max(2, nx // 2), 5, .34, .8)
        foot = prof[-1][1]; pool(m, None, foot + W * .42, W * .82, [28, 14, 8][lod]); r = rng('foot', k)
        for i in range([0, 13, 16, 20][k] if lod == 0 else 7 if lod == 1 else 0): # stones around the pool; the wet ones in the spray lie closest
            a = lerp(-.25, math.pi + .25, (i + .5) / ([0, 13, 16, 20][k] if lod == 0 else 7)); s = r.uniform(.5, 1.15) * (1 + .22 * k); stone(m, 'f%d.%d' % (k, i), (math.cos(a) * W * .96 * r.uniform(.92, 1.12), .10, foot + W * .42 + math.sin(a) * W * .72 * r.uniform(.95, 1.15)), (s, s * .62, s * .8), 3 - lod if lod == 0 else 1, r.uniform(0, 6))
        return m
    return make, prof
def cascade(): # steep stream: runs from (y 4, z -4) down to (y 0, z +4), bed 3 m wide
    ST = [(4.0, -4.3), (3.95, -3.2), (3.0, -2.9), (2.9, -1.5), (2.0, -1.2), (1.9, .1), (1.05, .4), (.95, 1.9), (.25, 2.2), (.05, 4.2)]; bed = lambda z: next(lerp(a[0], b[0], (z - a[1]) / (b[1] - a[1])) for a, b in zip(ST, ST[1:]) if a[1] <= z <= b[1] or b is ST[-1])
    def make(lod):
        m = M(); r = rng('cascade')
        nz, nx = [(40, 20), (14, 8), (6, 3)][lod]; vs = [] # the bed, banks raised, sides going into the slope
        for i in range(nz + 1):
            for j in range(nx + 1): z = lerp(-4.2, 4.1, i / nz); x = lerp(-2.7, 2.7, j / nx); b = smooth(1.0, 1.9, abs(x)); y = bed(z) - .22 + b * (.45 + .35 * NZ.noise(V(x, 0, z) * .9)) - 1.6 * smooth(2.1, 2.7, abs(x)) + .22 * NZ.fractal(V(x, 3, z) * 1.3, 1, 2, 3) * (.3 + b); vs.append(V(x, y, z))
        fs = [(i * (nx + 1) + j, (i + 1) * (nx + 1) + j, (i + 1) * (nx + 1) + j + 1, i * (nx + 1) + j + 1) for i in range(nz) for j in range(nx)]; creased(m, vs, [t for a, b, c, d in fs for t in ((a, b, c), (a, c, d))], 50)
        sheet(m, ST if lod < 2 else ST[::3], -1.35, 1.35, [5, 2, 1][lod], 2, 0, .45)
        if lod < 2: sheet(m, [(y + .05, z + .05) for y, z in ST], -.7, .5, 2, 6, .05, .7)
        for i in range([24, 9, 0][lod]):
            z = lerp(-3.9, 3.9, (i + .5) / [24, 9, 1][lod]); sd = 1 if i % 2 else -1; s = r.uniform(.35, .85); x = sd * r.uniform(1.35, 2.2) if i % 5 else sd * .5; s = s if i % 5 else .42; stone(m, 'c%d' % i, (x, bed(z) + .05, z), (s, s * .7, s * .85), [3 if i % 5 == 0 or s > .7 else 2, 1, 1][lod], r.uniform(0, 6))
        return m
    return make
def icicles(): # 3 m wide, hangs down from y = 0 at z = 0 (place it at the edge of a roof or ledge)
    def make(lod):
        m = M(); r = rng('ice'); n = [46, 20][lod]; m.mesh([V(lerp(-1.5, 1.5, (i % 13) / 12), [.03, -.05 - .04 * ((i * 7) % 5) / 5, .03, -.05][i // 13], [-.05, .02, .10, .10][i // 13]) for i in range(39)], [(13 + i, 14 + i, 27 + i, 26 + i) for i in range(12)] + [(i, i + 1, 14 + i, 13 + i) for i in range(12)], 'LEAF', (.80, .90, .97))
        for k in range(n): x = lerp(-1.45, 1.45, (k + .5) / n) + r.uniform(-.02, .02); L = (.12 + .75 * r.random() ** 2.2) * (1.15 - .3 * abs(x)); w = .016 + .028 * L; z = .04 + r.uniform(-.03, .05); limb(m, [V(x, .01, z), V(x + r.uniform(-.004, .004), -L * .5, z), V(x, -L, z)], [w, w * .62, .002], [6, 3][lod], mul((.80, .90, .97), r.uniform(.9, 1.03)), 0, 0, 'LEAF')
        return m
    return make

# ------------------------------------------------------------ the list
def tidy(make): # Blender gets slow with a material per colour and with finished models lying about: colours in steps of 2 %, and a clean table
    def f(lod):
        m = make(lod); m.f = [(*q[:2], tuple(round(c * 50) / 50 if c > .1 else c for c in q[2]), *q[3:]) for q in m.f]
        for i, o in enumerate(A.OUT):
            if o[3]: q = o[3].data; w = [*q.materials]; bpy.data.batch_remove([o[3], q]); bpy.data.batch_remove([x for x in w if x and not x.users]); A.OUT[i] = (*o[:3], None)
        return m
    return f
def plant(name, make, size, h, far, tags, trunk=0, tall=4, **k): model('nt' + name, tidy(make), 'plant', hx=size[0], hz=size[1], h=h, far=far, plant=True, centre=True, boxes=[(0, 0, trunk, trunk, -1, tall)] if trunk and 'boxes' not in k else k.pop('boxes', []), tags=tags, **k); measure()
def measure(): # writes the real size of the model into its line
    if not TEXT or not TEXT[-1]: return
    i = max(k for k, t in enumerate(TEXT) if t.startswith('model')); q = TEXT[i].split(); o = next((o for o in A.OUT if o[0] == q[1] + '_0'), None); vs = o[1]; q[3], q[4], q[5] = ('%.2f' % max(abs(v[k]) for v in vs) for k in (0, 2, 1)); q[5] = '%.2f' % max(.05, max(v[1] for v in vs)); TEXT[i] = ' '.join(q)
def rock(name, make, size, h, far, tags, boxes, kind='rock', **k): model('nt' + name, tidy(make), kind, hx=size[0], hz=size[1], h=h, far=far, centre=True, boxes=boxes, tags=tags, **k); measure()
for v in (0, 1):
    plant(f'coconut{v}', coconut(v), (4.6, 4.6), [12.2, 9.4][v], (34, 135, 2000), 'tropical,tree,palm', .19, 3)
    plant(f'camphor{v}', camphor(v), [(11.6, 11.6), (10.6, 11.5)][v], [15.2, 13.0][v], (36, 130, 2500), 'forest,natural,tree,canopy,wide', [.75, .62][v])
    plant(f'beech{v}', beech(v), [(8, 8), (7, 7)][v], [21.5, 18][v], (34, 125, 2500), 'forest,hills,natural,tree,tall', [.46, .38][v])
    plant(f'cherry{v}', cherry(v), [(6, 6), (4.4, 4.4)][v], [7.4, 8.0][v], (32, 125, 2000), 'trad,garden,tree,blossom', [.31, .27][v], 2.5)
    plant(f'snowfir{v}', snowfir(v), [(3, 3), (2, 2)][v], [15.8, 7.8][v], (27, 105, [2300, 1700][v]), 'snow,mountain,tree,conifer', [.27, .15][v])
plant('fanpalm0', fanpalm(), (1.9, 1.9), 8.4, (30, 125, 1700), 'tropical,suburb,tree,palm', .19)
plant('banana0', banana(), (2.5, 2.5), 4.4, (26, 110, 900), 'tropical,garden,tree', .17, 2.5)
plant('treefern0', treefern(), (2.8, 2.8), 4.9, (26, 110, 1500), 'tropical,natural,tree,understorey', .17, 3.5)
plant('garden0', garden(), (2.7, 2.7), 4.8, (26, 110, 1500), 'garden,suburb,trad,tree,small', .12, 2)
plant('topiary0', topiary(), (2.3, 2.0), 4.1, (24, 100, 1500), 'garden,trad,tree,small,pine', .18, 2)
plant('windpine0', windpine(0), (5.2, 3.6), 7.0, (30, 120, 2000), 'coast,tree,pine', boxes=[(-.8, 0, .30, .30, -1, 1.6), (.3, .2, .8, .30, 1.6, 3.4)])
plant('deadtree0', bare(), (3.6, 3.6), 7.8, (32, 140, 1500), 'mountain,natural,tree,dead', .31)
plant('dwarfpine0', dwarfpine(), (2.2, 2.0), 1.3, (22, 90, 700), 'mountain,shrub,pine')
plant('bigleaf0', elephant(), (1.7, 1.7), 2.0, (20, 95), 'tropical,natural,understorey,shrub', lods=2)
plant('bigleaf1', straps(), (1.3, 1.3), 1.4, (18, 90), 'tropical,natural,understorey,shrub', lods=2)
plant('hydrangea0', hydrangea(0), (1.1, 1.1), 1.25, (20, 100), 'garden,trad,suburb,shrub,flower', lods=2)
plant('hedge0', hedge(), (1.0, .42), 1.36, (18, 160), 'garden,suburb,trad,hedge', lods=2, boxes=[(0, 0, 1.0, .38, -.5, 1.32)])
plant('pampas0', pampas(), (1.2, 1.1), 2.5, (24, 110), 'hills,river,field,grass', lods=2)
plant('rice0', rice(), (2, 2), .7, (24, 85, 900), 'field,rice')
plant('meadow0', meadow(0), (1, 1), .6, (18, 75), 'hills,field,flower', lods=2)
plant('ivy0', ivy(), (2, .25), 3.4, (22, 150), 'wall,overgrown,natural', lods=2)
plant('log0', log(0), (2.7, .7), 1.0, (22, 110), 'forest,natural,wood', lods=2, boxes=[(0, 0, 2.6, .36, -.3, .62)])
plant('stump0', stump(0), (.95, .95), .8, (20, 100), 'forest,natural,wood', lods=2, boxes=[(0, 0, .45, .45, -.3, .60)])
plant('lotus0', lotus(), (1.95, 1.95), .75, (20, 90), 'pond,garden,trad,water', lods=2)
def green(name, make, far, tags): plant(name, make, (1, 1), 1, far, 'overlay,' + tags, lods=2) # stands on exactly the same place, turn and scale as the rock
for k, t in enumerate(('bare,mountain', 'forest,hills', 'natural,forest')):
    R_, G_ = pair(cliff(k), coat([(500, 110), (700, 140), (1750, 150)][k], [(.30, .66), (.30, .66), (.36, 1.0)][k])); rock(f'cliff{k}', R_, (10, 6), 15, (60, 330, 3000), 'cliff,' + t, [(0, -1.4, 8.2, 4.2, -3, 11), (0, -1.4, 9.3, 3.0, -3, 7)])
    if k: green(f'cliffgreen{k}', G_, (45, 420), 'cliff,forest')
R_, G_ = pair(seastack(), coat([420, 100], low=13)); rock('seastack0', R_, (7.6, 7.2), 21.8, (70, 380, 4000), 'coast,sea', [(0, 0, 4.4, 3.9, -4, 9), (0, 0, 3.0, 2.8, 9, 21)], 'landmark'); green('seastackgreen0', G_, (50, 450), 'coast')
for k, (sx, sz, h) in enumerate(((3.3, 2.7, 2.2), (3.3, 2.5, 1.1), (3.9, 3.2, 4.0))): rock(f'boulders{k}', boulders(k), (sx, sz), h, (32, 190, 1100), 'boulder,natural,mountain,coast', [[(0, 0, 1.6, 1.3, -.5, 2.0), (2.3, .9, .9, .8, -.5, 1.0), (-1.9, 1.2, .75, .9, -.5, .85)], [(-1.5, -.4, 1.1, .9, -.5, .9), (1.2, .5, .95, 1.0, -.5, .85)], [(0, 0, 2.4, 2.0, -.5, 3.7), (3.0, 1.2, .75, .65, -.5, .75)]][k])
rock('riverstones0', riverstones(), (2.7, 2.2), .45, (26, 120, 500), 'river,pebble,garden', [])
for k in (0, 1): rock(f'snowrock{k}', snowrock(k), [(3.0, 2.0), (3.4, 2.3)][k], [2.5, 5.2][k], (34, 210, 1600), 'snow,mountain,boulder', [[(0, 0, 1.65, 1.4, -.5, 2.2), (2.1, 1.0, .75, .7, -.5, .9)], [(0, 0, 2.0, 1.8, -.5, 4.8), (1.9, .9, 1.1, 1.0, -.5, 2.3)]][k])
R_, G_ = pair(arch(), coat([900, 140])); green('archgreen0', G_, (45, 420), 'arch,natural')
rock('arch0', R_, (12.5, 5), 12.4, (70, 380, 3000), 'arch,road,opening11x6.5', [(-8.6, 0, 3.0, 3.6, -2, 7), (8.6, 0, 3.0, 3.6, -2, 7), (0, 0, 7.5, 2.6, 7.2, 11.5)], 'landmark')
rock('cave0', cave(), (8.8, 6), 11.5, (60, 320, 2200), 'cave,natural', [(-5.6, -2, 2.6, 4.8, -3, 9), (5.6, -2, 2.6, 4.8, -3, 9), (0, -5.4, 3.0, 2.0, -3, 9), (0, -2, 3.0, 4.5, 4.8, 9)], 'landmark')
for k, (hx, hz, H, W) in enumerate(((8.6, 8, 12, 6), (14, 12, 28, 9), (18.5, 15, 60, 12)), 1): mk, pr = fall(k); rock(f'fall{k}', mk, (hx, hz), H * 1.13, [(70, 380, 3500), (90, 500, 5000), (130, 800, 8000)][k - 1], f'waterfall,natural,w{W}h{H}', [(0, -2.4 if k == 1 else -3.6 if k == 2 else -4.8, hx * .86, [3.2, 4.8, 6.2][k - 1], -3, H)], 'landmark')
rock('cascade0', cascade(), (2.7, 4.2), 4.9, (34, 210, 1400), 'waterfall,stream', [(0, -2.8, 2.2, 1.4, -1, 3.0), (0, 0, 2.2, 1.4, -1, 1.8), (0, 2.8, 2.2, 1.4, -1, .5)])
plant('icicles0', icicles(), (1.5, .12), .05, (20, 80), 'snow,eaves,hang', lods=2)
# later additions stand at the end, so that everything above keeps its place in the file
FOREST = 'forest,hills,natural,tree'
plant('camphor2', camphor(2), (6, 6), 11.5, (32, 125, 2000), 'forest,natural,tree,canopy', .45)
plant('beech2', beech(2), (4, 4), 11.5, (30, 115, 2000), FOREST, .20)
plant('cherry2', cherry(2), (2.6, 2.6), 6, (28, 110, 1500), 'trad,garden,suburb,tree,small,blossom', .14, 2.5)
for v in range(3):
    plant(f'cedar{v}', sugi(v), [(2.9, 2.9), (3.5, 3.5), (2, 2)][v], [21.5, 17.5, 10][v], [(34, 125, 2500), (34, 125, 2300), (28, 105, 1700)][v], FOREST + ',trad,conifer,cedar' + [',tall', ',tall', ',young'][v], [.41, .45, .16][v])
    plant(f'pine{v}', pine(v), [(5.5, 5.5), (4.2, 4.2), (2, 2)][v], [9.5, 14, 5.4][v], [(32, 120, 2200), (32, 120, 2300), (26, 100, 1300)][v], ['coast,trad,tree,pine,wide', 'hills,trad,natural,tree,pine,tall', 'coast,hills,garden,tree,pine,young'][v], [.34, .27, .11][v], [3.5, 4, 2][v])
    plant(f'maple{v}', maple(v), [(4.5, 4.5), (4.5, 4.5), (2.2, 2.2)][v], [6.9, 5.8, 3.7][v], [(32, 120, 1800), (32, 120, 1800), (26, 100, 1200)][v], ['forest,trad,garden,natural,tree,maple', 'forest,trad,garden,natural,tree,maple,autumn', 'trad,garden,tree,small,maple,autumn,red'][v], [.22, .21, .09][v], 2)
    plant(f'birch{v}', birch(v), [(3.2, 3.2), (3, 3), (1.9, 1.9)][v], [14.5, 11.5, 7.5][v], [(32, 120, 2000), (32, 120, 2000), (28, 105, 1400)][v], 'mountain,hills,natural,tree,birch' + [',tall', '', ',young'][v], [.18, .15, .08][v])
    plant(f'bamboo{v}', bamboo(v), [(3, 3), (2.6, 2.6), (1.6, 1.6)][v], [11.5, 8.5, 5][v], [(28, 120, 1200), (28, 115, 1000), (24, 100, 700)][v], 'trad,forest,natural,bamboo' + [',tree,tall', ',tree', ',garden,small'][v], [.9, .8, .5][v], 3)
    plant(f'shrub{v}', shrub(v), [(1, 1), (1.1, 1.1), (1.1, 1.1)][v], [1.3, 2.3, .75][v], (20, 105), ['forest,garden,hills,shrub', 'forest,hills,natural,shrub,tall', 'coast,dune,shrub,low'][v], lods=2)
    plant(f'fern{v}', fern(v), [(1, 1), (.8, .8), (.5, .5)][v], [.8, .7, .4][v], (18, 80), 'forest,natural,understorey,fern', lods=2)
    plant(f'dunegrass{v}', dunegrass(v), [(1, 1), (1.6, 1.4), (.9, .8)][v], [1.2, 1.2, .8][v], (22, 110), 'coast,dune,grass', lods=2)
    plant(f'roadgrass{v}', roadgrass(v), [(1, 1), (1, 1), (1.6, .8)][v], [.8, .9, .7][v], (20, 95), 'hills,field,forest,verge,grass', lods=2)
for v in (1, 2):
    plant(f'windpine{v}', windpine(v), [(7, 4.2), (2.4, 1.5)][v - 1], [5, 3.8][v - 1], [(30, 120, 1800), (26, 100, 1200)][v - 1], 'coast,tree,pine' + [',low', ',young'][v - 1], boxes=[[(-.8, 0, .33, .33, -1, 1.2), (.2, -.2, .8, .33, 1.0, 2.3)], [(-.65, 0, .14, .14, -1, 1.4)]][v - 1])
    plant(f'hydrangea{v}', hydrangea(v), [(1.2, 1.2), (.85, .85)][v - 1], [1.4, 1][v - 1], (20, 100), 'garden,trad,suburb,forest,shrub,flower', lods=2)
    plant(f'meadow{v}', meadow(v), (1, 1), .6, (18, 80), ['hills,field,verge,flower', 'hills,forest,field,flower'][v - 1], lods=2)
for v in (0, 1): plant(f'turf{v}', turf(v), [(.55, 1.1), (.9, .9)][v], .25, (15, 60), 'track,verge,field,grass,low', lods=2)
plant('log1', log(1), (1.8, .5), .7, (20, 100), 'forest,hills,coast,natural,wood', lods=2, boxes=[(0, 0, 1.7, .22, -.3, .36)])
plant('stump1', stump(1), (.7, .7), 1.2, (20, 100), 'forest,hills,natural,wood', lods=2, boxes=[(0, 0, .32, .32, -.3, .80)])
for v in range(3): rock(f'mossrock{v}', mossrock(v), [(.5, .5), (1.4, 1.1), (2.6, 2.2)][v], [.4, .8, 1.6][v], [(24, 110, 400), (28, 140, 700), (32, 180, 1100)][v], 'forest,natural,trad,boulder,moss', [[(0, 0, .30, .30, -.4, .30)], [(0, 0, .68, .66, -.5, .62), (.95, .45, .28, .28, -.4, .25)], [(0, 0, 1.25, 1.2, -.5, 1.2), (1.75, .75, .55, .55, -.5, .5), (-1.55, 1.15, .33, .33, -.4, .3)]][v], plant=True)
for v in range(3): rock(f'stones{v}', loose_stones(v), [(1.15, .4), (.95, .95), (.9, .75)][v], [.08, .1, .22][v], [(14, 55), (14, 60), (20, 95)][v], ['track,verge,river,pebble', 'track,coast,river,pebble', 'track,forest,hills,stone'][v], [], lods=2)
for v in (2, 3): plant(f'snowfir{v}', snowfir(v), [(3.6, 3.6), (1.3, 1.3)][v - 2], [12.6, 4.2][v - 2], [(27, 105, 2200), (22, 90, 1200)][v - 2], 'snow,mountain,tree,conifer' + ['', ',young'][v - 2], [.31, .09][v - 2])
for v in (0, 1):
    plant(f'snowpine{v}', snowpine(v), [(4, 4), (2.2, 2.2)][v], [12, 5.8][v], [(32, 115, 2100), (28, 105, 1400)][v], 'snow,mountain,tree,pine' + ['', ',young'][v], [.29, .16][v])
    plant(f'snowbirch{v}', snowbirch(v), [(3.2, 3.2), (2, 2)][v], [13, 7][v], [(32, 115, 1800), (28, 105, 1300)][v], 'snow,mountain,tree,birch' + ['', ',young'][v], [.18, .09][v])
plant('snowdwarf0', snowdwarf(), (2.2, 2.0), 1.5, (24, 95, 800), 'snow,mountain,shrub,pine')
done()
