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
def far_trunk(m, p, q, r0, r1, col, par=0, n=2):
    for k in range(n): d = ang(.4 + k * math.pi / 2); m.poly([p - d * r0, p + d * r0, q + d * r1, q - d * r1], 'BARK', col, par)
def leaves(m, r, blobs, count, size, cells, cols, par, lit=(.50, 1.05), long=1, skirt=-.55): # leaf cards over the outside of every blob, dark below and inside
    mid = sum((b[0] for b in blobs), V(0, 0, 0)) / len(blobs); area = sum(b[1] ** 2 for b in blobs); top = max(b[0].y + b[2] for b in blobs); low = min(b[0].y - b[2] for b in blobs)
    for q, rx, ry in blobs:
        tint = r.random(); out = q - mid; out.y *= .5; ol = out.length; out = out / max(ol, .01)
        for k in range(max(2, round(count * rx * rx / area))):
            for _ in range(8):
                o = rv(r)
                if o.y > skirt and (ol < rx * .8 or o.dot(out) > -.45): break
            t = r.uniform(.55, 1.0) + .13 * r.random() ** 3; p = q + V(o.x * rx * t, o.y * ry * t, o.z * rx * t); g = lerp(*lit, (.55 * (o.y * .5 + .5) + .45 * (p.y - low) / (top - low))) * (.72 + .28 * smooth(.6, 1, t)) * r.uniform(.80, 1.14)
            card(m, p, (o + V(0, .35, 0) + rv(r) * .55).normalized(), size * r.uniform(.75, 1.25), cells, mul(mixc(cols[0], cols[1], min(1, max(0, tint + r.uniform(-.3, .3)))), g), par, r, long)
def tree(lod, seed, blobs, trunk, rads, forks, bark, bpar, cols, far, count, size, cells, par=3, flare=.9, lit=(.50, 1.05), far_r=None, limbk=.50): # trunk + limbs that carry the leaf masses
    m = M(); fork = trunk[-1]
    if lod == 2: far_crown(m, blobs, far); c = sum((b[0] for b in blobs), V(0, 0, 0)) / len(blobs); far_trunk(m, trunk[0], V(lerp(fork.x, c.x, .4), c.y, lerp(fork.z, c.z, .4)), rads[0] * 1.15, rads[-1] * .6, bark, bpar); return m
    r = rng(seed, 'wood'); limb(m, trunk if lod == 0 else trunk[::2] + ([trunk[-1]] if len(trunk) % 2 == 0 else []), rads if lod == 0 else rads[::2] + ([rads[-1]] if len(rads) % 2 == 0 else []), [11, 6][lod], bark, bpar, flare)
    groups = [[] for _ in range(forks)]; a0 = r.uniform(0, 6)
    for b in blobs: a = math.atan2(b[0].z - fork.z, b[0].x - fork.x); groups[int(((a - a0) % TAU) / TAU * forks) % forks].append(b)
    for g, gr in enumerate(groups):
        if not gr: continue
        c = sum((b[0] for b in gr), V(0, 0, 0)) / len(gr); i = r.choice([-1, -1, -2]) if len(trunk) > 3 else -1; o = trunk[i]; R0 = rads[i] * limbk * r.uniform(.85, 1.15); e = o.lerp(c, .62) - V(0, (c.y - o.y) * .06, 0); up = V(0, (c - o).length * .20, 0); P = curve(o, o.lerp(e, .45) + up * r.uniform(.1, .9) + rv(r) * .3, e, [4, 2][lod]); limb(m, P, [lerp(R0, R0 * .52, k / (len(P) - 1)) for k in range(len(P))], [6, 3][lod], bark, bpar)
        for j, (q, rx, ry) in enumerate(gr):
            if lod and j % 2: continue
            s = P[-1] if j % 2 == 0 else P[max(1, len(P) - 2)]; t = q + V(0, ry * .25, 0); Q = curve(s, s.lerp(t, .5) + rv(r) * rx * .22 - V(0, rx * .12, 0), t, [3, 1][lod]); R1 = R0 * .40; limb(m, Q, [lerp(R1, .018, k / (len(Q) - 1)) for k in range(len(Q))], [4, 3][lod], bark, bpar)
            if lod == 0:
                d = rv(r); d.y = abs(d.y) * .5; f = Q[1].lerp(Q[2], r.random()); limb(m, [f, f + d * rx * .85 + V(0, rx * .15, 0)], [R1 * .42, .010], 3, bark, bpar)
    leaves(m, rng(seed, 'leaf', lod), blobs, count[lod], size[lod], cells[lod], cols, par, lit); return m
def crown(seed, n, R, y0, y1, br, flat=.60, low=.35, off=(0, 0), sq=.5): # leaf masses on a dome: n round the outside, some lower and further in
    r = rng(seed, 'crown'); B = []
    for k in range(n):
        u = (k + .5) / n; a = k * 2.39996 + r.uniform(-.25, .25); rho = R * u ** sq * r.uniform(.86, 1.08); y = lerp(y0, y1, math.sqrt(max(0, 1 - (u * .97) ** 2)) ** .9) + r.uniform(-.06, .06) * (y1 - y0); s = br * r.uniform(.78, 1.22) * (1 - .15 * u); B.append((V(math.cos(a) * rho + off[0] * u, y, math.sin(a) * rho + off[1] * u), s, s * flat))
    for k in range(int(n * low)): a = k * 2.4 + 1; rho = R * r.uniform(.45, .78); s = br * r.uniform(.6, .9); B.append((V(math.cos(a) * rho + off[0] * .6, lerp(y0, y1, r.uniform(-.05, .28)), math.sin(a) * rho + off[1] * .6), s, s * flat))
    return B
def bole(seed, H, r0, r1, lean=(0, 0), wob=.12, n=6): # the trunk up to its fork
    r = rng(seed, 'bole'); P = [V(0, -.5, 0), V(0, .05, 0)]; R = [r0, r0]
    for k in range(1, n + 1): t = k / n; P.append(V(lean[0] * t * t + r.uniform(-wob, wob) * t, H * t, lean[1] * t * t + r.uniform(-wob, wob) * t)); R.append(lerp(r0 * .86, r1, t))
    return P, R

# ------------------------------------------------------------ broadleaf trees
GREY, BROWN, DARK = (.34, .31, .27), (.36, .28, .20), (.24, .19, .15)
def camphor(v): # evergreen giant: a short thick trunk, limbs like arms, a crown of many round cushions that can close over a road
    s = 'camphor%d' % v; B = crown(s, 22, [8.8, 7.9][v], [7.2, 6.5][v], [14.0, 12.0][v], [3.05, 2.75][v], .74, .45, [(0, 0), (.5, 3.2)][v]); T, R = bole(s, [3.6, 3.0][v], [.74, .60][v], [.60, .48][v], [(.2, -.15), (.1, .7)][v])
    return lambda lod: tree(lod, s, B, T, R, 6, GREY, 0, [(.29, .40, .18), (.45, .53, .23)], (.36, .455, .19), [1305, 232], [.60, 1.30], [10, 16])
def beech(v): # tall and vase shaped, like zelkova and beech in the mountains
    s = 'beech%d' % v; H = [21, 17.5][v]; r = rng(s); B = []
    for k in range(26):
        u = (k + .5) / 26; a = k * 2.39996; y = lerp(H * .36, H - 1.6, u); w = [6.4, 5.6][v] * math.sin(math.pi * min(1, .16 + u * .86) ** 1.25) ** .7 + .5; rho = w * r.uniform(.55, 1.05); q = [2.6, 2.3][v] * r.uniform(.75, 1.2) * (1 - .22 * u); B.append((V(math.cos(a) * rho, y, math.sin(a) * rho), q, q * .84))
    T, R = bole(s, H * .60, [.46, .38][v], .13, (r.uniform(-.6, .6), r.uniform(-.6, .6)), .16, 8)
    return lambda lod: tree(lod, s, B, T, R, 7, (.42, .40, .36), 2, [(.32, .45, .18), (.48, .57, .24)], (.385, .49, .20), [1335, 230], [.56, 1.20], [9, 15], limbk=.62)
def cherry(v): # 0 spreading, 1 weeping
    s = 'cherry%d' % v; PINK = [(.93, .73, .79), (.98, .86, .89)]
    if v == 0:
        B = crown(s, 24, 4.7, 3.2, 6.4, 1.45, .62, .4); T, R = bole(s, 1.5, .30, .25, (.25, .1), .06, 4)
        return lambda lod: tree(lod, s, B, T, R, 5, DARK, 1, PINK, (.93, .75, .80), [1325, 228], [.38, .80], [10, 16], 2, .7, (.66, 1.03), limbk=.62)
    B = crown(s, 13, 3.0, 5.2, 7.2, 1.15, .55, 0); T, R = bole(s, 3.6, .27, .17, (.3, -.2), .10, 5)
    def make(lod):
        if lod == 2: m = M(); far_crown(m, [(V(q.x * 1.12, q.y - 1.9, q.z * 1.12), rx, ry + 1.7) for q, rx, ry in B], (.93, .75, .80), top=False); far_trunk(m, T[0], V(0, 4, 0), .3, .15, DARK, 1); return m
        m = tree(lod, s, B, T, R, 5, DARK, 1, PINK, 0, [330, 60], [.34, .72], [6, 9], 2, .7, (.72, 1.03), limbk=.62); r = rng(s, 'rain', lod)
        for k in range([270, 62][lod]): # hanging twigs full of blossom
            q, rx, ry = B[k % len(B)]; a = r.uniform(0, TAU); p = q + ang(a) * rx * r.uniform(.5, 1.1); o = (V(p.x, 0, p.z)).normalized(); L = r.uniform(1.6, p.y - .7); n = [3, 2][lod]; w = [.15, .36][lod] * r.uniform(.8, 1.3); f = ang(r.uniform(0, TAU)) * w; j = r.randrange(500); g = r.uniform(.74, 1.03); c = mul(mixc(*PINK, r.random()), g); X = lambda t: p + o * .75 * math.sin(t * 1.9) * min(1, L / 3) + V(0, ry * .3 - L * t * (.55 + .45 * t), 0); W = [3, 5][lod]
            for z in range(n): t0, t1 = z / n, (z + 1) / n; w0, w1 = 1 - .55 * t0, 1 - .55 * t1; e = L * 8.5 * [1, .75][lod]; m.poly([X(t0) - f * w0, X(t0) + f * w0, X(t1) + f * w1, X(t1) - f * w1], 'LEAF', c, 2, [(j, e * t0), (j + W, e * t0), (j + W, e * t1), (j, e * t1)])
        return m
    return make
def garden(): # small tree with several stems; a quiet green that the placed copy can tint towards yellow or red
    B = crown('garden', 15, 1.85, 2.5, 4.3, .85, .55, .35)
    def make(lod):
        if lod == 2: m = M(); far_crown(m, B, (.45, .50, .22), top=False); far_trunk(m, V(0, -.4, 0), V(0, 3, 0), .12, .1, BROWN); return m
        m = M(); r = rng('garden', 'w')
        for k in range(4):
            a = k * TAU / 4 + r.uniform(-.4, .4); f = V(0, -.3, 0) + ang(a) * .08; e = ang(a) * r.uniform(.6, .95) + V(0, r.uniform(2.1, 2.7), 0); P = curve(f, ang(a) * .22 + V(0, 1.3, 0), e, [6, 2][lod]); limb(m, P, [lerp(.075, .035, i / (len(P) - 1)) for i in range(len(P))], [7, 4][lod], BROWN, 1, .5)
            for q, rx, ry in B[k::4]: Q = curve(e, e.lerp(q, .5) + rv(r) * .12, q + V(0, ry * .3, 0), [3, 1][lod]); limb(m, Q, [lerp(.028, .008, i / (len(Q) - 1)) for i in range(len(Q))], [4, 3][lod], BROWN, 1)
        leaves(m, rng('garden', lod), B, [1500, 230][lod], [.18, .42][lod], [4, 6][lod], [(.37, .45, .20), (.52, .53, .25)], 2, (.52, 1.05)); return m
    return make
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
def windpine(): # coast: everything streams away from the sea wind (+x)
    T = [V(-1.0, -.6, 0), V(-.9, .1, 0), V(-.55, 1.3, .1), V(.05, 2.5, .25), V(.95, 3.6, .15), V(1.9, 4.5, -.1), V(2.8, 5.3, -.15), V(3.6, 6.0, 0)]; R = [.30, .28, .25, .215, .18, .14, .10, .05]; r = rng('wind'); P = []; at = []
    for k in range(15): i = 3 + k * 5 // 15; f = r.random(); o = T[i].lerp(T[min(i + 1, 7)], f); L = r.uniform(1.0, 2.7) * (1.15 - .09 * i); a = (k * 2.4) % TAU; q = o + V(math.cos(a) * L * .65 + 1.15, .55 + .35 * r.random() + .12 * L, math.sin(a) * L); P.append((q, r.uniform(.80, 1.20), r.uniform(.42, .58))); at.append((i, o))
    P.append((T[7] + V(.4, .25, 0), 1.0, .5)); at.append((7, T[7]))
    def make(lod):
        m = M()
        if lod == 2:
            far_crown(m, P, (.235, .325, .14), 0, 2, True); far_trunk(m, T[0], T[4], .30, .16, (.42, .28, .20)); return m
        q = rng('wind', lod); limb(m, T if lod == 0 else T[::2] + [T[-1]], R if lod == 0 else R[::2] + [R[-1]], [10, 5][lod], (.42, .28, .20), 0, .8)
        for (c, a, h), (i, o) in zip(P, at): e = c - V(0, h * .1, 0); n = [4, 1][lod]; limb(m, curve(o, o.lerp(e, .5) + V(-.2, .2, 0), e, n), [lerp(R[i] * .5, .02, k / n) for k in range(n + 1)], [5, 3][lod], (.42, .28, .20))
        pads(m, q, P, [1560, 270][lod], [.48, .95][lod], NEEDLE, None, w=[.24, .38][lod]); return m
    return make
def snowfir(v): # fir with snow lying on every branch
    H = [15.0, 7.0][v]; W = [2.9, 1.75][v]; bark = (.30, .23, .18); rows, per = [[21, 14], [16, 11]][v], [[7, 6], [6, 5]][v]
    def make(lod):
        r = rng('fir', v, lod); m = M(); SN = (.96, .97, 1)
        if lod == 2: A.cards(m, H, W * 1.12, .25, 4, (.70, .75, .76), r); far_trunk(m, V(0, -.5, 0), V(0, H * .2, 0), H * .018, H * .015, bark); return m
        n = [6, 2][lod]; limb(m, [V(0, -.6, 0)] + [V(0, H * .97 * k / n, 0) for k in range(n + 1)], [H * .021] + [H * .019 * (1 - k / n) + .012 for k in range(n + 1)], [9, 5][lod], bark, 0, .5); wh, pr = rows[lod], per[lod]
        for w in range(wh):
            u = w / wh; y = H * (.07 + .90 * u ** .92); full = W * (1 - u) ** .80 + .16
            for b in range(pr):
                a = w * 2.4 + b * TAU / pr + r.uniform(-.3, .3); L = full * r.uniform(.80, 1.12); d = ang(a); s = V(-d.z, 0, d.x); o = V(0, y + r.uniform(-.24, .24) * H / 15, 0); dr = -.34 - .22 * (1 - u) + .42 * u; c = r.uniform(.75, 1.1); col = mul((.20, .29, .19), c); P = lambda t: o + d * L * t + V(0, L * (dr * t - .16 * t * t), 0)
                if lod == 0:
                    A.spray(m, P(.12), d, L * .92, L * .22 + .07, dr, .45, col, 1)
                    for sd in (-1, 1): A.spray(m, P(.30), (d * .75 + s * sd * .7).normalized(), L * .56 + .05, L * .16 + .05, dr * .9, .5, mul(col, .9))
                else: A.spray(m, P(.08), d, L * .95, L * .42 + .10, dr, .35, col)
                g = r.uniform(.90, 1); lift = V(0, .03 + .035 * L, 0)
                for t0, t1 in ([(r.uniform(.06, .16), r.uniform(.46, .58)), (r.uniform(.56, .64), r.uniform(.82, .96))] if lod == 0 else [(r.uniform(.06, .18), r.uniform(.70, .95))]):
                    if r.random() < .14: continue
                    f = min(.24, L * (.175 if lod == 0 else .21) * (1.15 - .5 * t0) + .03) * r.uniform(.75, 1.25); tm = lerp(t0, t1, r.uniform(.38, .55)); a_, b_ = P(tm) + s * f - V(0, f * .30, 0), P(tm + .05) - s * f * r.uniform(.8, 1.1) - V(0, f * .30, 0); q = [P(t0) + lift * .3, P(lerp(t0, tm, .4)) + s * f * .7 + lift * .2, a_, P(lerp(tm, t1, .6)) + s * f * .55, P(t1) + lift * .1, P(lerp(tm, t1, .5)) - s * f * .6, b_, P(lerp(t0, tm, .4)) - s * f * .75 + lift * .2]; top = P(tm) + lift * 2.0
                    if lod == 0: m.mesh([top] + q, [(0, i + 1, (i + 1) % 8 + 1) for i in range(8)], 'SNOW', mul(SN, g))
                    else: m.mesh([q[0], q[2], q[4], q[6], top], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'SNOW', mul(SN, g))
        ball(m, (0, H * .985, 0), (.10, .22, .10), SN, 5, 3, 'SNOW'); return m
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
def hydrangea():
    B = [(V(math.cos(k * 2.4) * .28 * math.sqrt(k), .62 - .035 * k, math.sin(k * 2.4) * .28 * math.sqrt(k)), .46, .44) for k in range(8)]; HUE = [(.42, .50, .86), (.56, .50, .84), (.50, .62, .90), (.70, .56, .82)]
    def make(lod):
        m = M(); r = rng('hyd', lod); q = rng('hydf')
        for k in range(6): a = k * TAU / 6; limb(m, [V(0, -.1, 0), ang(a) * .3 + V(0, .5, 0)], [.018, .010], 3, BROWN)
        leaves(m, r, B, [500, 50][lod], [.12, .30][lod], [2, 3][lod], [(.32, .48, .17), (.46, .60, .22)], 3, (.50, 1.02))
        for k in range(26):
            u = (k + .5) / 26; a = k * 2.39996; e = lerp(1.5, .22, u ** .8); p = V(math.cos(a) * math.cos(e) * .98, .16 + math.sin(e) * .98, math.sin(a) * math.cos(e) * .98) * q.uniform(.95, 1.05); s = q.uniform(.095, .135); col = mul(q.choice(HUE), q.uniform(.88, 1.06))
            if lod: ball(m, p, s, col, 4, 2, half=True) if k % 2 == 0 else None; continue
            ball(m, p, s * .86, mul(col, .78), 6, 3)
            for j in range(13): o = rv(r); o.y = abs(o.y) * 1.2 - .25; o.normalize(); card(m, p + o * s, (o + rv(r) * .25).normalized(), s * .52, 2, mul(col, r.uniform(.86, 1.16)), 2, r)
        return m
    return make
def hedge(): # 2 m long, 0.8 m deep, 1.35 m high; pieces touch end to end
    def make(lod):
        m = M(); r = rng('hedge', lod); hx, hz, h = 1.0, .36, 1.30; n = [830, 105][lod]; s = [.105, .27][lod]
        m.box((0, h * .5 - .05, 0), (hx, h * .5 - .02, hz - .06), 'LEAF', (.12, .17, .07), skip='d')
        A_ = [('f', hx * h * 2), ('b', hx * h * 2), ('t', hx * hz * 4), ('l', hz * h), ('r', hz * h)]
        for f, area in A_:
            for k in range(round(n * area / sum(x[1] for x in A_))):
                a, b = r.uniform(-1, 1), r.uniform(-1, 1); j = r.uniform(-.045, .055); y = (b * .5 + .5) * h
                p, nr = {'f': (V(a * hx, y, hz + j), V(0, 0, 1)), 'b': (V(a * hx, y, -hz - j), V(0, 0, -1)), 't': (V(a * hx, h + j, b * hz), V(0, 1, 0)), 'l': (V(-hx + .04, y, a * hz), V(-1, 0, 0)), 'r': (V(hx - .04, y, a * hz), V(1, 0, 0))}[f]; p.x = max(-hx + s * .4, min(hx - s * .4, p.x)); g = lerp(.58, 1.02, y / h) * r.uniform(.78, 1.16) * (1 + .10 * math.sin(p.x * 5 + y * 4)); card(m, p, (nr + rv(r) * .42).normalized(), s * r.uniform(.8, 1.25), [3, 6][lod], mul(mixc((.32, .46, .16), (.46, .56, .21), r.random()), g), 3, r)
        return m
    return make
def blade(m, p, f, L, w, lean, col, n=2): # grass blade: base, bend, tip
    s = V(-math.sin(f), 0, math.cos(f)) * w; d = ang(f); q = p + V(0, L * .60, 0) + d * L * lean * .30; e = p + V(0, L * (.97 - lean * .35), 0) + d * L * lean
    if n == 1: m.poly([p - s, p + s, e], 'LEAF', col); return
    m.poly([p - s, p + s, q + s * .8, q - s * .8], 'LEAF', col); m.poly([q - s * .8, q + s * .8, e], 'LEAF', mul(col, 1.1))
def pampas(): # susuki: arching blades, silver plumes that all nod one way
    def make(lod):
        m = M(); r = rng('pampas'); N = [250, 62][lod]
        for k in range(N): a = r.uniform(0, TAU); d = r.random() ** .7 * .42; g = r.uniform(.70, 1.1); blade(m, ang(a) * d - V(0, .05, 0), a + r.uniform(-.6, .6), r.uniform(.9, 1.85), [.010, .034][lod], r.uniform(.35, 1.0), mul((.56, .52, .26) if r.random() < .3 else (.40, .50, .20), g), 2 - lod)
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
def meadow():
    FL = [(.95, .93, .88), (.96, .80, .20), (.62, .46, .84), (.93, .52, .66)]
    def make(lod):
        m = M(); r = rng('meadow')
        for k in range([330, 72][lod]): a = r.uniform(0, TAU); d = math.sqrt(r.random()) * .95; g = r.uniform(.68, 1.1); blade(m, ang(a) * d - V(0, .04, 0), r.uniform(0, TAU), r.uniform(.22, .55), [.012, .032][lod], r.uniform(.15, .8), mul((.56, .52, .26) if r.random() < .18 else (.36, .52, .19), g), 2 - lod)
        for k in range([75, 34][lod]):
            a = r.uniform(0, TAU); d = math.sqrt(r.random()) * .92; p = ang(a) * d; kind = int((NZ.noise(p * 1.4 + V(3, 0, 5)) * .5 + .5) * 3.99 + r.uniform(-.6, .6)) % 4; h = r.uniform(.28, .60); t = p + V(r.uniform(-.08, .08), h, r.uniform(-.08, .08)); s = V(.004, 0, .003); col = mul(FL[kind], r.uniform(.85, 1.03)); w = [.034, .055][lod] * r.uniform(.8, 1.25); up = (V(0, 1, 0) + rv(r) * .5).normalized(); j = r.randrange(900)
            if lod == 0:
                m.poly([p - s, p + s, t], 'LEAF', (.36, .48, .18)); x = up.cross(V(1, 0, 0)).normalized(); z = up.cross(x); m.mesh([t] + [t + (x * math.cos(TAU * i / 10) + z * math.sin(TAU * i / 10)) * w * (1 if i % 2 == 0 else .55) + up * w * .25 for i in range(10)], [(0, i + 1, (i + 1) % 10 + 1) for i in range(10)], 'LEAF', col); m.poly([t + x * w * .28 + up * w * .22, t + z * w * .28 + up * w * .22, t - x * w * .28 + up * w * .22, t - z * w * .28 + up * w * .22], 'LEAF', (.90, .68, .15))
            else: x = up.cross(V(1, 0, 0)).normalized() * w; z = up.cross(x).normalized() * w; m.poly([t - x, t - z, t + x, t + z], 'LEAF', col)
        return m
    return make
def ivy(): # hangs on a wall at z = 0 (the plant is in front, +z), from y = 3.3 down to an uneven edge
    def make(lod):
        m = M(); r = rng('ivy', lod); q = rng('ivyv'); W = 2.0; H = 3.3; low = lambda x: .55 + 1.15 * (NZ.noise(V(x * .9, 7, 0)) + .35) + .5 * NZ.noise(V(x * 3.1, 2, 0)); G = [(.24, .37, .14), (.40, .51, .20)]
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
    for k in range(n): p, nr = place(r); card(m, p, (nr + rv(r) * .35).normalized(), s * r.uniform(.7, 1.3), [3, 4][lod], mul(mixc((.30, .42, .12), (.46, .54, .18), r.random()), r.uniform(.7, 1.05)), 3, r)
def fernlet(m, r, p, L, lod, n=9): # a small fern
    for k in range(n): a = k * 2.4 + r.random(); P = arc(p, a, 1.1, -.35, L * r.uniform(.8, 1.15), 3); [m.poly([P[i], P[i + 1], P[i + 1] + V(-math.sin(a), -.25, math.cos(a)) * sd * L * .17, P[i] + V(-math.sin(a), -.25, math.cos(a)) * sd * L * .17], 'LEAF', mul(mixc((.28, .46, .13), (.42, .57, .19), r.random()), r.uniform(.85, 1.08)), 1, [(0, i / 3), (0, (i + 1) / 3), (sd, (i + 1) / 3), (sd, i / 3)]) for i in range(3) for sd in (-1, 1)]
def wood_end(m, c, d, rad, n, col): # sawn or broken face, seen from outside along d
    u = d.cross(V(0, 1, 0) if abs(d.y) < .9 else V(1, 0, 0)).normalized(); w = d.cross(u); m.mesh([c + d * .01] + [c + (u * math.cos(TAU * k / n) + w * math.sin(TAU * k / n)) * rad for k in range(n)], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], 'WOOD', col, 0, False)
def log(): # along x, 5.2 m
    def make(lod):
        m = M(); r = rng('log'); P = [V(lerp(-2.6, 2.6, k / 8), .30 + .035 * math.sin(k * 1.3), .10 * math.sin(k * .8)) for k in range(9)]; R = [.40, .37, .355, .35, .33, .32, .31, .30, .27]; st = [1, 4][lod]; limb(m, P[::st], R[::st], [14, 7][lod], (.30, .23, .17)); wood_end(m, P[0], V(-1, 0, 0), .40, [14, 7][lod], (.42, .32, .20)); wood_end(m, P[-1], V(1, 0, 0), .27, [14, 7][lod], (.40, .30, .19))
        for x, a, L in ((-.9, .9, .55), (.7, 2.3, .8), (1.6, .5, .4)): o = V(x, .32, 0); e = V(.35, math.sin(a), math.cos(a)).normalized(); limb(m, [o, o + e * (.3 + L * .5), o + e * (.3 + L) + V(.05, 0, 0)], [.075, .055, .03], [6, 3][lod], (.30, .23, .17), tip=True)
        def on(r): x = r.uniform(-2.45, 2.45); a = r.gauss(math.pi / 2, .62); i = (x + 2.6) / 5.2 * 8; k = min(int(i), 7); q = P[k].lerp(P[k + 1], i - k); n = V(0, math.sin(a), math.cos(a)); return q + n * (lerp(R[k], R[k + 1], i - k) + .012), n
        moss(m, r, [430, 60][lod], on, [.085, .22][lod], lod)
        for x in (-1.7, .15, 1.9)[:3 - lod]: fernlet(m, r, V(x, .60, .08), .42, lod, [9, 4][lod])
        return m
    return make
def stump():
    def make(lod):
        m = M(); r = rng('stump'); n = [16, 8][lod]; H = .62; rim = [H + .10 * math.sin(k * 1.1) + (.16 if k in (3, 4) else 0) for k in range(16)][::16 // n]; ring = lambda y, rad, f: [V(math.cos(TAU * k / n) * rad * (1 + f * max(0, math.cos(TAU * k / n * 5))), y if y is not None else rim[k], math.sin(TAU * k / n) * rad * (1 + f * max(0, math.cos(TAU * k / n * 5)))) for k in range(n)]
        L = [ring(-.4, .56, .55), ring(.02, .47, .42), ring(.20, .40, .22), ring(None, .36, .1)]; vs = sum(L, []); m.mesh(vs, [(i * n + (k + 1) % n, i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n) for i in range(3) for k in range(n)], 'BARK', (.32, .25, .18)); inner = [V(p.x * .86, p.y - .03, p.z * .86) for p in L[3]]; m.mesh(L[3] + inner, [((k + 1) % n, k, n + k, n + (k + 1) % n) for k in range(n)], 'WOOD', (.36, .27, .17), 0, False); m.mesh([V(0, H - .16, 0)] + inner, [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)], 'WOOD', (.46, .35, .22), 0, False)
        def on(r):
            a = r.uniform(0, TAU); t = r.random(); w = max(0, math.cos(a * 5)); y = lerp(.02, H, t ** 1.6); rad = lerp(.47 * (1 + .42 * w), .37 * (1 + .1 * w), min(1, t ** .5)); nr = (ang(a) + V(0, .7, 0)).normalized()
            if r.random() < .22: q = r.uniform(.05, .28); return ang(a) * q + V(0, H - .12, 0), V(0, 1, 0)
            return ang(a) * (rad + .012) + V(0, y, 0), nr
        moss(m, r, [380, 46][lod], on, [.055, .15][lod], lod); fernlet(m, r, V(.46, .02, .30), .40, lod, [9, 4][lod]); return m
    return make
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
    q = V(p.x / size[0], p.y / size[1], p.z / size[2]); q += NZ.noise_vector(q * .8) * .28; d, c = NZ.voronoi(q); return (cell(c[0]) - .5) * A - crack * (1 - smooth(0, .16, d[1] - d[0]))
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
    return (lambda lod: build(lod)[0]), (lambda lod: green(str(green.__code__.co_firstlineno), lod, *build(lod)[1:]))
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
def plant(name, make, size, h, far, tags, trunk=0, tall=4, **k): model('nt' + name, make, 'plant', hx=size[0], hz=size[1], h=h, far=far, plant=True, centre=True, boxes=[(0, 0, trunk, trunk, -1, tall)] if trunk and 'boxes' not in k else k.pop('boxes', []), tags=tags, **k); measure()
def measure(): # writes the real size of the model into its line
    if not TEXT or not TEXT[-1]: return
    i = max(k for k, t in enumerate(TEXT) if t.startswith('model')); q = TEXT[i].split(); o = next((o for o in A.OUT if o[0] == q[1] + '_0'), None); vs = o[1]; q[3], q[4], q[5] = ('%.2f' % max(abs(v[k]) for v in vs) for k in (0, 2, 1)); q[5] = '%.2f' % max(.05, max(v[1] for v in vs)); TEXT[i] = ' '.join(q)
def rock(name, make, size, h, far, tags, boxes, kind='rock', **k): model('nt' + name, make, kind, hx=size[0], hz=size[1], h=h, far=far, centre=True, boxes=boxes, tags=tags, **k); measure()
for v in (0, 1):
    plant(f'coconut{v}', coconut(v), (4.6, 4.6), [12.2, 9.4][v], (34, 135, 2000), 'tropical,tree,palm', .19, 3)
    plant(f'camphor{v}', camphor(v), [(11.6, 11.6), (10.6, 11.5)][v], [15.2, 13.0][v], (36, 130, 2500), 'forest,natural,tree,canopy,wide', [.75, .62][v])
    plant(f'beech{v}', beech(v), [(8, 8), (7, 7)][v], [21.5, 18][v], (34, 125, 2500), 'forest,hills,natural,tree,tall', [.46, .38][v])
    plant(f'cherry{v}', cherry(v), [(6, 6), (4.4, 4.4)][v], [7.4, 8.0][v], (32, 125, 2000), 'trad,garden,tree,blossom', [.31, .27][v], 2.5)
    plant(f'snowfir{v}', snowfir(v), [(3, 3), (1.9, 1.9)][v], [15.2, 7.2][v], (30, 115, [2300, 1700][v]), 'snow,mountain,tree,conifer', [.30, .15][v])
plant('fanpalm0', fanpalm(), (1.9, 1.9), 8.4, (30, 125, 1700), 'tropical,suburb,tree,palm', .19)
plant('banana0', banana(), (2.5, 2.5), 4.4, (26, 110, 900), 'tropical,garden,tree', .17, 2.5)
plant('treefern0', treefern(), (2.8, 2.8), 4.9, (26, 110, 1500), 'tropical,natural,tree,understorey', .17, 3.5)
plant('garden0', garden(), (2.7, 2.7), 4.8, (26, 110, 1500), 'garden,suburb,trad,tree,small', .12, 2)
plant('topiary0', topiary(), (2.3, 2.0), 4.1, (24, 100, 1500), 'garden,trad,tree,small,pine', .18, 2)
plant('windpine0', windpine(), (5.2, 3.6), 7.0, (30, 120, 2000), 'coast,tree,pine', boxes=[(-.8, 0, .30, .30, -1, 1.6), (.3, .2, .8, .30, 1.6, 3.4)])
plant('deadtree0', bare(), (3.6, 3.6), 7.8, (32, 140, 1500), 'mountain,natural,tree,dead', .31)
plant('dwarfpine0', dwarfpine(), (2.2, 2.0), 1.3, (22, 90, 700), 'mountain,shrub,pine')
plant('bigleaf0', elephant(), (1.7, 1.7), 2.0, (20, 95), 'tropical,natural,understorey,shrub', lods=2)
plant('bigleaf1', straps(), (1.3, 1.3), 1.4, (18, 90), 'tropical,natural,understorey,shrub', lods=2)
plant('hydrangea0', hydrangea(), (1.1, 1.1), 1.25, (20, 100), 'garden,trad,suburb,shrub,flower', lods=2)
plant('hedge0', hedge(), (1.0, .42), 1.36, (18, 160), 'garden,suburb,trad,hedge', lods=2, boxes=[(0, 0, 1.0, .38, -.5, 1.32)])
plant('pampas0', pampas(), (1.2, 1.1), 2.5, (24, 110), 'hills,river,field,grass', lods=2)
plant('rice0', rice(), (2, 2), .7, (24, 85, 900), 'field,rice')
plant('meadow0', meadow(), (1, 1), .6, (18, 75), 'hills,field,flower', lods=2)
plant('ivy0', ivy(), (2, .25), 3.4, (22, 150), 'wall,overgrown,natural', lods=2)
plant('log0', log(), (2.7, .7), 1.0, (22, 110), 'forest,natural,wood', lods=2, boxes=[(0, 0, 2.6, .36, -.3, .62)])
plant('stump0', stump(), (.95, .95), .8, (20, 100), 'forest,natural,wood', lods=2, boxes=[(0, 0, .45, .45, -.3, .60)])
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
done()
