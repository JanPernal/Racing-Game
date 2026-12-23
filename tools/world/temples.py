# Temples, shrines, pagodas and the castle. Rules: docs/assets.md. Everything stands on a few parts: `Fr` (one side of a building: a along it, y up, b outwards), `roof` (all curved roofs), `storey` (posts, beams, bays), `bracket`, `rail`.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Matrix
PI = math.pi
# ---------------------------------------------------------------- colours: (material, colour, parameter)
RED = ('WOOD', (.72, .085, .035), 1); DARK = ('WOOD', (.120, .075, .048), 0); BROWN = ('WOOD', (.27, .165, .10), 0); PALE = ('WOOD', (.46, .33, .21), 0); BLACK = ('WOOD', (.022, .020, .020), 0); REDSOF = ('SIDING', (.50, .070, .030), 2)
PLASTER = ('SIDING', (.86, .845, .80), 6); CREAM = ('SIDING', (.70, .65, .54), 6); GOLD = ('METAL', (.78, .53, .14), 0); BRONZE = ('KAWARA', (.105, .125, .105), 0); PATINA = ('KAWARA', (.25, .36, .30), 0); IRON = ('METAL', (.045, .042, .040), 0); GREENBAR = ('WOOD', (.055, .17, .11), 0)
ROCK = ('ROCK', (.55, .54, .50), 0); CASTLE = ('STONE', (.46, .44, .40), 0); ASHLAR = ('STONE', (.52, .50, .46), 1); PAVE = ('STONE', (.50, .49, .46), 2); PAPER = ('SIDING', (.95, .95, .93), 6); ROPE = ('WOOD', (.62, .47, .24), 0); DIM = ('WOOD', (.018, .015, .013), 0)
def shoji(g=22, c=(1, .93, .80)): return ('SHOJI', c, g)
def tone(m, k): return (m[0], tuple(c * k for c in m[1]), m[2])
# roof coverings: top surface, ridges, edge thickness of the covering and of the eave boards below, what is modelled on top at level 0
TILE = dict(top=('KAWARA', (.105, .110, .120), 1), ridge=('KAWARA', (.080, .084, .092), 0), ta=.10, tb=.17, on='tile'); GREENTILE = dict(TILE, top=('KAWARA', (.075, .215, .160), 1), ridge=('KAWARA', (.060, .165, .125), 0))
COPPER = dict(top=('KAWARA', (.330, .520, .430), 0), ridge=('KAWARA', (.270, .440, .360), 0), ta=.13, tb=.16, on='rib'); BARKROOF = dict(top=('KAWARA', (.150, .105, .072), 0), ridge=('KAWARA', (.075, .080, .086), 0), ta=.34, tb=.14, on='')
# carpentry: posts and beams, wall, boards of the eave, rafter, rafter tip, bargeboard, fittings
WR = dict(post=RED, wall=PLASTER, sof=('SIDING', (.72, .66, .56), 6), raf=RED, tip=('METAL', (.86, .66, .20), 0), hafu=RED, fit=GOLD, bar=GREENBAR, far=('SIDING', (.42, .11, .06), 2)); WD = dict(post=DARK, wall=CREAM, sof=tone(DARK, .8), raf=DARK, tip=('SIDING', (.66, .62, .54), 6), hafu=DARK, fit=('METAL', (.40, .29, .10), 0), bar=tone(DARK, .8), far=('SIDING', (.13, .085, .058), 2))
WB = dict(WD, post=BROWN, raf=BROWN, sof=tone(BROWN, .7), hafu=BROWN, bar=tone(BROWN, .7), wall=PLASTER, far=('SIDING', (.26, .165, .105), 2)); WC = dict(post=PLASTER, wall=PLASTER, sof=tone(PLASTER, .92), raf=PLASTER, tip=PLASTER, hafu=PLASTER, fit=GOLD, bar=PLASTER, far=tone(PLASTER, .86))

LITE = [0]  # 1, 2: storeys high above the road are built with fewer parts
LEAN = [False]  # detail level 2 of small buildings: hardly more than walls and roof planes
def lean(make):
    def f(lod): LEAN[0] = lod == 2; m = make(lod); LEAN[0] = False; return m
    return f
class Fr: # a frame turned by rot: a to the right seen from outside, y up, b towards the viewer
    def __init__(s, m, cx=0, cz=0, rot=0, y=0): s.m, s.cx, s.cz, s.rot, s.y = m, cx, cz, rot, y; s.c, s.s = round(math.cos(rot), 9), round(math.sin(rot), 9)
    def p(s, a, y, b): return (s.cx + a * s.c + b * s.s, s.y + y, s.cz - a * s.s + b * s.c)
    def poly(s, P, t, uv=None, smooth=False, flip=False):
        Q = []; W = []
        for i, q in enumerate(P):
            if Q and max(abs(q[j] - Q[-1][j]) for j in range(3)) < 1e-4 or i == len(P) - 1 and max(abs(q[j] - P[0][j]) for j in range(3)) < 1e-4: continue
            Q.append(q); W.append(uv[i] if uv else (q[0], q[1]) if abs(P[0][1] - P[2][1]) > .02 else (q[0], q[2]))
        if len(Q) > 2: s.m.poly([s.p(*q) for q in (Q[::-1] if flip else Q)], *t, W[::-1] if flip else W, smooth)
    def rect(s, a0, a1, y0, y1, b, t): s.poly([(a0, y0, b), (a1, y0, b), (a1, y1, b), (a0, y1, b)], t)
    def flat(s, a0, a1, b0, b1, y, t): s.poly([(a0, y, b1), (a1, y, b1), (a1, y, b0), (a0, y, b0)], t)
    def box(s, a, y, b, ha, hy, hb, t, skip='', turn=0): s.m.box(s.p(a, y, b), (ha, hy, hb), *t, s.rot + turn, skip)
    def cyl(s, p, q, ra, rb, n, t, caps=True, smooth=True): s.m.cyl(s.p(*p), s.p(*q), ra, rb, n, *t, caps, smooth)
    def grid(s, rows, t, smooth=True, flip=False): # rows of (a, y, b, u, v)
        for A_, B_ in zip(rows, rows[1:]):
            for i in range(len(A_) - 1): q = (A_[i], A_[i + 1], B_[i + 1], B_[i]); s.poly([e[:3] for e in q], t, [e[3:] for e in q], smooth, flip)
def sides(m, w, d, cx=0, cz=0, y=0): return [(Fr(m, cx, cz, k * PI / 2, y), d if k & 1 else w, w if k & 1 else d) for k in range(4)] # frame, half length, distance of the side from the middle
def sweep(m, pts, prof, t, caps=True, smooth=False, closed=True): # prof: (right, up) counter-clockwise when looking along the path
    pts = [V(*p) for p in pts]; R_ = []; n = len(pts)
    for i, p in enumerate(pts): d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); r = d.cross(V(0, 1, 0)); r = r.normalized() if r.length > 1e-4 else V(1, 0, 0); u = r.cross(d); R_.append([p + r * a + u * b for a, b in prof])
    k = len(prof)
    for A_, B_ in zip(R_, R_[1:]):
        for j in range(k if closed else k - 1): m.poly([A_[j], B_[j], B_[(j + 1) % k], A_[(j + 1) % k]], *t, None, smooth)
    if caps and closed: m.poly(R_[0], *t); m.poly(R_[-1][::-1], *t)
def rprof(w, h, y=0): return [(-w, y), (w, y), (w, y + h), (-w, y + h)]
def lathe(m, c, prof, n, t, smooth=True, sx=1, sz=1, ph=0): # prof: (radius, height) from the bottom up
    vs = []; fs = []; k = len(prof)
    for i in range(n): a = 2 * PI * i / n + ph; vs += [(c[0] + math.sin(a) * r * sx, c[1] + y, c[2] + math.cos(a) * r * sz) for r, y in prof]
    for i in range(n):
        j = (i + 1) % n
        for q in range(k - 1):
            f = [i * k + q, j * k + q, j * k + q + 1, i * k + q + 1]
            if prof[q][0] < 1e-6: f = [f[0], f[2], f[3]]
            elif prof[q + 1][0] < 1e-6: f = [f[0], f[1], f[2]]
            fs.append(f)
    m.mesh(vs, fs, *t, smooth)
def ring(k): return tuple(k * q for q in (1,))

# ---------------------------------------------------------------- the roof
def oni(m, p, rot, s, t, lod): # ridge-end tile: a shield with two horns
    f = Fr(m, p[0], p[2], rot, p[1])
    if lod: f.box(0, .42 * s, 0, .36 * s, .5 * s, .07 * s, t, 'd'); return
    P = [(-.50, -.12), (.50, -.12), (.44, .28), (.30, .62), (.12, .80), (-.12, .80), (-.30, .62), (-.44, .28)]; b = .10 * s
    f.poly([(x * s, y * s, b) for x, y in P], t); f.poly([(x * s, y * s, -b) for x, y in P], t, flip=True)
    for i in range(8): (x, y), (u, v) = P[i], P[(i + 1) % 8]; f.poly([(x * s, y * s, b), (x * s, y * s, -b), (u * s, v * s, -b), (u * s, v * s, b)], t)
    f.box(0, .30 * s, b + .05 * s, .17 * s, .17 * s, .06 * s, t, 'b')
    for q in (-1, 1): f.cyl((q * .20 * s, .66 * s, 0), (q * .36 * s, 1.10 * s, .06 * s), .075 * s, .012 * s, 5, t, False)
def shachi(m, p, rot, s, t, lod): # the castle's dolphin: head down on the ridge, tail up
    f = Fr(m, p[0], p[2], rot, p[1]); n = (7, 4, 2)[lod]; k = (6, 4, 4)[lod]; pts = []
    for i in range(n + 1): u = i / n; pts.append((0, s * (.16 + 1.10 * u ** 1.25), s * (.30 - .62 * math.sin(u * 2.3) + .30 * u * u), s * (.27 * (1 - u) ** .8 + .055)))
    if lod == 2: f.cyl(pts[0][:3], pts[-1][:3], .24 * s, .10 * s, 3, t, False); return
    for a, b in zip(pts, pts[1:]): f.cyl(a[:3], b[:3], a[3], b[3], k, t, False)
    f.box(0, .20 * s, .34 * s, .19 * s, .17 * s, .24 * s, t)
    if lod < 2:
        for q in (-1, 1): # split tail, fins, back comb
            T = pts[-1]; P = [(0, T[1] - .1 * s, T[2]), (q * .10 * s, T[1] + .52 * s, T[2] + .30 * s), (q * .34 * s, T[1] + .40 * s, T[2] + .02 * s)]; f.poly(P, t); f.poly(P, t, flip=True)
            G = [(q * .22 * s, .40 * s, .16 * s), (q * .60 * s, .62 * s, .02 * s), (q * .20 * s, .72 * s, -.05 * s)]; f.poly(G, t); f.poly(G, t, flip=True)
        if not lod:
            for a in pts[1:-1]: P = [(0, a[1] - .06 * s, a[2] - a[3] * .8), (0, a[1] + .10 * s, a[2] - a[3] - .14 * s), (0, a[1] + .14 * s, a[2] - a[3] * .6)]; f.poly(P, t); f.poly(P, t, flip=True)
def curve(rise, d, a): return lambda r: rise * (a * r / d + (1 - a) * (r / d) ** 2)
def roof(m, w, d, y, rise, lod, ov, cover=TILE, wood=WD, cx=0, cz=0, cut=None, rg=None, og=.7, gable=False, lift=.5, reach=None, a=.55, drop=None, sp=.42, rs=1.0, ends='oni', fill='lattice', bells=False, tiers=2, front=True, ridge=True):
    """w, d: half size at the eave (w >= d, ridge along x); y: top of the eave in the middle; rise to the ridge at depth d; ov: overhang over the wall.
    cut: a skirt roof that stops this far in; rg: hip-and-gable, the gable starts this far in; gable: plain gable roof; else hip, or a pyramid when w == d.
    Heights: concave slope H(r), corners rise by `lift` within `reach` metres. Returns (H, soffit height at the wall)."""
    H = curve(rise, d, a); G = 0 if gable else rg; rend = cut or (rg if rg else d); L = 0 if gable else lift; Lc = reach or min(d * .85, 6.5); rl = max(rend, .01); top, rid, ta, tb = cover['top'], cover['ridge'], cover['ta'], cover['tb']; te = ta + tb; drop = ov * .27 if drop is None else drop; yw = y - te + drop
    up = lambda c: L * max(0, 1 - c / Lc) ** 2.3; Y = lambda r, c: y + H(r) + up(c) * max(0, 1 - r / rl) ** 2
    arc = lambda r: sum(math.hypot(r / 12, H(r * (i + 1) / 12) - H(r * i / 12)) for i in range(12)); LT = LITE[0]; thin = lod == 2 and LEAN[0]; n = (5 if LT else 6, 3, 2)[lod]; us = [1 - (1 - i / n) ** 1.7 for i in range(n + 1)]; us = [-u for u in us[:0:-1]] + us; tiers = 1 if LT else tiers
    if lod == 2: us = [-1, -.55, .55, 1]
    if gable or thin: us = [-1, 1]; L = 0
    ins = .10 if lod == 0 else 0; Fs = sides(m, w, d, cx, cz)
    for k, (f, A_, B_) in enumerate(Fs):
        if gable and k & 1: continue
        hl = (lambda r: A_) if gable else (lambda r: A_ - r)
        if not gable: # lower slopes with their hips
            nr = (4 if LT and cut else 6, 3 if cut else 4, 1 if cut or thin and d < 5 and rg else 2)[lod]; e = .0015 * (k & 1); f.grid([[(u * hl(r), Y(r, A_ - abs(u) * hl(r)) - e, B_ - r, u * hl(r), arc(r)) for u in us] for r in (rend * j / nr for j in range(nr + 1))], top)
        if G is not None and not k & 1: # upper slopes between the gables
            xo = w if gable else w - rg + og; nr = (6, 4, 1 if thin else 2)[lod]; f.grid([[(s * xo, y + H(r), d - r, s * xo, arc(r)) for s in (-1, 1)] for r in (G + (d - G) * j / nr for j in range(nr + 1))], top)
        E = [(u, up(A_ * (1 - abs(u)))) for u in us]; strip = lambda b0, y0, b1, y1, t, fl=False: f.grid([[(u * (A_ - (0 if gable else B_ - b0)), y + e + y0, b0, u * A_, y0) for u, e in E], [(u * (A_ - (0 if gable else B_ - b1)), y + e + y1, b1, u * A_, y1) for u, e in E]], t, False, fl) # the thick, layered eave
        edge = cover['top'] if cover['on'] != 'tile' else rid; edge = (edge[0], tuple(c * .8 for c in edge[1]), 0)
        if lod == 2: strip(B_, -te, B_, 0, edge)
        else:
            strip(B_, -ta, B_, 0, edge); strip(B_ - ins, -te, B_ - ins, -ta, wood['hafu'])
            if ins: strip(B_ - ins, -ta, B_, -ta, edge)
        Aw = A_ - ov; Bw = B_ - ov; Bi = B_ - ins; sof = lambda q, c: yw + (y - te + up(c) - yw) * q; ln = (lambda q: A_) if gable else (lambda q: Aw + q * (ov - ins))
        t = wood['sof'] if lod == 0 else wood['far']; lod < 2 and f.grid([[(u * ln(q), sof(q, A_ - abs(u) * ln(q)), Bw + q * (Bi - Bw), u * ln(q), 3 + q * ov) for u in us] for q in ((0, .5, 1) if lod == 0 else (0, 1))], t, True, True)
        if lod == 0 and sp: # two rows of rafters
            N = max(2, int(2 * A_ / (sp * 1.3 if LT else sp))); rw = sp * .17
            for i in range(N):
                x = -A_ + (i + .5) * 2 * A_ / N; c = A_ - abs(x); q0 = 0 if gable else max(0, (abs(x) - Aw) / ov)
                for qa, qb, h in (((q0, .60, .17), (max(q0, .52), .97, .10)) if tiers == 2 else ((q0, .96, .13),)):
                    if qb - qa < .05: continue
                    p, q = [(sof(z, c), Bw + z * (Bi - Bw)) for z in (qa, qb)]
                    f.poly([(x - rw, p[0] - h, p[1]), (x + rw, p[0] - h, p[1]), (x + rw, q[0] - h, q[1]), (x - rw, q[0] - h, q[1])], wood['raf'])
                    for s in (-1, 1): f.poly([(x + s * rw, p[0] - h, p[1]), (x + s * rw, q[0] - h, q[1]), (x + s * rw, q[0] + .01, q[1]), (x + s * rw, p[0] + .01, p[1])], wood['raf'], flip=s > 0)
                    f.rect(x - rw, x + rw, q[0] - h, q[0] + .01, q[1], wood['tip'])
        if lod == 0 and cover['on'] == 'tile': # round tile ends
            N = int(2 * A_ / (.36, .56, .72)[LT]); r0 = (.075, .085, .095)[LT]; g = (H(.4) - 0) / .4
            for i in range(N):
                x = -A_ + (i + .5) * 2 * A_ / N; e = up(A_ - abs(x)); P = [(x + math.cos(z) * r0, y + e - .015 + math.sin(z) * r0 * 1.15) for z in (0, 1.05, 2.09, PI)]; dy = g * .4 - (e - up(A_ - abs(x)) * (1 - .4 / rl) ** 2)
                if abs(x) > A_ - .3 and not gable: continue
                f.poly([(p[0], p[1], B_ + .05) for p in P], top[:2] + (0,))
                for p, q in zip(P, P[1:]): f.poly([(p[0], p[1], B_ + .05), (p[0], p[1] + dy, B_ - .4), (q[0], q[1] + dy, B_ - .4), (q[0], q[1], B_ + .05)], top[:2] + (0,), None, True, True)
        if lod == 0 and cover['on'] == 'rib': # rolled seams of a copper roof
            N = int(2 * A_ / .62)
            for i in range(1, N):
                x = -A_ + i * 2 * A_ / N; e = d if gable or (rg and not k & 1 and abs(x) < w - rg + og - .1) else min(rend, A_ - abs(x))
                if e < .4: continue
                nn = 3 if e < 3 else 5; P = [(Y(e * j / nn, A_ - abs(x)) if e * j / nn < rl else y + H(e * j / nn), B_ - e * j / nn) for j in range(nn + 1)]
                for (y0, b0), (y1, b1) in zip(P, P[1:]):
                    for s in (-1, 1): f.poly([(x + s * .045, y0 - .01, b0), (x, y0 + .055, b0), (x, y1 + .055, b1), (x + s * .045, y1 - .01, b1)], top, flip=s > 0)
    hw, hh = .15 * rs, .34 * rs; prof = lambda s: [(-hw * s, -.10), (hw * s, -.10), (hw * s, hh * s * .62), (hw * .55 * s, hh * s), (-hw * .55 * s, hh * s), (-hw * s, hh * s * .62)] if lod == 0 and LT < 2 else [(-hw * s, -.10), (hw * s, -.10), (0, hh * s * 1.05)]
    if not gable:
        for sx in (-1, 1):
            for sz in (-1, 1):
                P = lambda r: (cx + sx * (w - r), Y(r, r), cz + sz * (d - r)); rot = math.atan2(sx, sz)
                if lod < 2:
                    e0 = 1.5 if lod == 0 and rend > 3 else .22; nn = (5 if LT else 7, 3)[lod]; sweep(m, [P(rend + (e0 - rend) * j / nn) for j in range(nn + 1)], prof(1), rid, smooth=False)
                    if e0 > 1: sweep(m, [P(e0 + .1 + (.2 - e0 - .1) * j / 3) for j in range(4)], prof(.62), rid); oni(m, P(e0 - .03), rot, .62 * rs, rid, max(lod, min(LT, 1)))
                    oni(m, P(.17), rot, .46 * rs, rid, max(lod, min(LT, 1)))
                    q = lambda z: (cx + sx * (w - ov + z * (ov - ins * .5)), yw + (y - te + up(ov * (1 - z)) - yw) * z, cz + sz * (d - ov + z * (ov - ins * .5))); hr = min(1, rs * 1.6); lod == 0 and sweep(m, [q(0), q(.5), q(1)], rprof(.10 * hr, .24 * hr, -.235 * hr), wood['raf'])
                    if lod == 0:
                        if bells: c = q(.95); m.cyl((c[0], c[1] - .24, c[2]), (c[0], c[1] - .42, c[2]), .012, .012, 3, *IRON); lathe(m, (c[0], c[1] - .74, c[2]), [(.13, 0), (.09, .22), (0, .34)] if LT else [(.13, 0), (.10, .10), (.09, .24), (.03, .33), (0, .34)], 5 if LT else 6, BRONZE)
    if not cut and ridge and not (thin and d < 5): # the main ridge
        Lr = (w if gable else w - rg + og) - .04 if G is not None else w - d; RH, RW = .62 * rs, .19 * rs
        if Lr > .1:
            nn = (8, 4, 1)[lod]; P = [(cx + Lr * (2 * j / nn - 1), y + rise + .16 * rs * abs(2 * j / nn - 1) ** 2.5, cz) for j in range(nn + 1)]
            if lod == 0: sweep(m, P, rprof(RW * 1.45, RH * .35, -.12), rid); sweep(m, P, rprof(RW, RH * .62, RH * .2), rid); sweep(m, P, rprof(RW * 1.25, .05 * rs, RH * .80), rid); sweep(m, P, [(-RW * .7, RH * .84), (RW * .7, RH * .84), (RW * .5, RH * 1.06), (-RW * .5, RH * 1.06)], rid)
            else: sweep(m, P, rprof(RW, RH * 1.1, -.08), rid, not thin)
            for s in (-1, 1):
                e = (cx + s * Lr, P[0][1], cz)
                if lod < 2: oni(m, (e[0] + s * .02, e[1] - .05, cz), s * PI / 2, 1.05 * rs, rid, lod)
                if ends == 'shachi': shachi(m, (cx + s * (Lr - .75 * rs), e[1] + RH, cz), s * PI / 2, 1.35 * rs, GOLD, lod)
                if ends == 'shibi' and lod < 2: f = Fr(m, cx + s * (Lr - .45 * rs), cz, s * PI / 2, e[1] + RH * .9); S = rs * 1.25; Q = [(-.40, 0), (.42, 0), (.46, .55), (.20, 1.05), (.02, 1.0), (.10, .55), (-.18, .30)]; [f.poly([(u * .14 * S, b_, a_) for a_, b_ in ((q[0] * S, q[1] * S) for q in Q)], GOLD, flip=u < 0) for u in (-1, 1)]; [f.poly([(-.14 * S, p[1] * S, p[0] * S), (.14 * S, p[1] * S, p[0] * S), (.14 * S, q[1] * S, q[0] * S), (-.14 * S, q[1] * S, q[0] * S)], GOLD, flip=True) for p, q in zip(Q, Q[1:] + Q[:1])]
                if ends == 'chigi' and lod < 2:
                    for z in (-1, 1): X = cx + s * (Lr - .25); sweep(m, [(X + z * .06, e[1] + .30 * rs, cz - z * .08 * rs), (X + z * .06, e[1] + 1.7 * rs, cz + z * .85 * rs)], rprof(.05 * rs, .20 * rs), wood['post'])
            if ends == 'chigi' and lod < 2:
                for i in range(5): x = cx + (i - 2) * Lr * .36; m.cyl((x, P[0][1] + RH + .10 * rs, cz - .62 * rs), (x, P[0][1] + RH + .10 * rs, cz + .62 * rs), .14 * rs, .14 * rs, (8, 5)[lod], *rid)
    if G is not None and not cut: # gable ends
        xo = w if gable else w - rg + og; xw = w - ov if gable else w - rg; r0 = ov if gable else rg; nn = (6, 4, 1 if thin else 2)[lod]; hb = (.42 if gable else .50) * rs
        for s in (-1, 1):
            f = Fr(m, cx, cz, s * PI / 2); C = [(d - r, y + H(r)) for r in (G + (d - G) * j / nn for j in range(nn + 1))]; W_ = [(d - r, y + H(r) - .02) for r in (r0 + (d - r0) * j / nn for j in range(nn + 1))]; by = W_[0][1] - .1
            T = wood['wall'] if fill == 'plaster' or lod == 2 and fill != 'boards' else wood['bar'] if fill == 'lattice' else wood['post']; f.poly([(-W_[0][0], by, xw), (W_[0][0], by, xw)] + [(p[0], p[1], xw) for p in W_] + [(-p[0], p[1], xw) for p in W_[-2::-1]], T)
            for q in (-1, 1):
                for (a0, y0), (a1, y1) in zip(C, C[1:]):
                    fl = q < 0; R4 = lambda hi, lo, b: [(q * a1, y1 - lo, b), (q * a0, y0 - lo, b), (q * a0, y0 - hi, b), (q * a1, y1 - hi, b)]
                    lod < 2 and f.poly(R4(0, ta, xo), edge, flip=fl); f.poly(R4(ta if lod < 2 else 0, ta + hb, xo - .05), wood['hafu'], flip=fl)
                    if lod < 2: f.poly([(q * a1, y1 - ta, xw), (q * a0, y0 - ta, xw), (q * a0, y0 - ta, xo), (q * a1, y1 - ta, xo)], wood['sof'], flip=not fl)
                    if lod == 0: f.poly([(q * a1, y1 - ta - hb, xo - .15), (q * a0, y0 - ta - hb, xo - .15), (q * a0, y0 - ta - hb, xo - .05), (q * a1, y1 - ta - hb, xo - .05)], wood['hafu'], flip=not fl); f.poly(R4(ta, ta + hb, xo - .15), wood['hafu'], flip=not fl)
                if lod < 2 and cover['on'] == 'tile': sweep(m, [f.p(q * (d - r), y + H(r), xo - .42) for r in (d - .15 + (G + .15 - d + .15) * j / nn for j in range(nn + 1))], prof(.8), rid)
                if lod == 0: f.poly([(q * C[0][0], C[0][1] - ta - hb, xo - .05), (q * C[0][0], C[0][1] - ta - hb, xo - .15), (q * C[0][0], C[0][1] - ta, xo - .15), (q * C[0][0], C[0][1] - ta, xo - .05)], wood['hafu'], flip=q < 0)
            hy = y + rise; z = .55 * rs
            if lod < 2: # the pendant under the peak, gold fittings
                P = [(0, -1.35), (.28, -1.02), (.62, -.92), (.50, -.62), (.30, -.42), (0, -.18), (-.30, -.42), (-.50, -.62), (-.62, -.92), (-.28, -1.02)]; f.poly([(p[0] * z, hy - ta - hb * .5 + p[1] * z + .1, xo + .01) for p in P], wood['fit'] if fill != 'plaster' else wood['hafu']); f.poly([(p[0] * z, hy - ta - hb * .5 + p[1] * z + .1, xo - .04) for p in P], wood['hafu'], flip=True)
            if lod == 0:
                f.cyl((0, hy - ta - hb * .5 - .72 * z, xo), (0, hy - ta - hb * .5 - .72 * z, xo + .06), .13 * z, .10 * z, 6, GOLD)
                if fill in ('lattice', 'boards'): # beam, strut and lattice in the gable
                    W0 = W_[0][0]; inside = lambda x: y + H(d - abs(x)) - .12; g = min(1, (hy - by) / 2.4)
                    if fill == 'lattice':
                        nb = int(W0 * 1.8 / .34)
                        for i in range(nb): x = -W0 * .9 + (i + .5) * W0 * 1.8 / nb; f.box(x, (by + inside(x)) / 2, xw + .03, .035, max(.02, (inside(x) - by) / 2), .03, wood['post'], 'bdu')
                    f.box(0, by + .28 * g, xw + .10 * g, W0 * .84, .16 * g, .10 * g, wood['post'], 'b'); f.box(0, by + (hy - by) * .45, xw + .10 * g, W0 * .38, .12 * g, .10 * g, wood['post'], 'b'); f.box(0, (by + hy) / 2 - .1 * g, xw + .12 * g, .13 * g, (hy - by) * .40, .08 * g, wood['post'], 'b')
                if fill == 'plaster': f.box(0, by + .16, xw + .08, W_[0][0] * .95, .10, .08, wood['hafu'], 'b')
    if lod == 2 and not gable: m.poly([(cx + a * w, y - te, cz + b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], *wood['far'])
    return H, yw
def dormer(f, a0, bf, y0, W_, Hd, bb, lod, kind='tri', cover=TILE, wood=WC, back=.45): # a gable standing on a roof, or over a porch: tri = straight-lined triangle, kara = undulating
    n = (5 if LITE[0] else 7, 3, 1 if kind == 'tri' else 2)[lod]; g = (lambda u: Hd * (.62 * (1 - u) + .38 * (1 - u) ** 2) + .05 * Hd * u ** 5) if kind == 'tri' else (lambda u: Hd * ((.5 + .5 * math.cos(PI * min(1, u * 1.12))) ** .85 + .10 * u ** 4)); ta = cover['ta'] * .9; hb = .30 * min(1.4, max(.7, Hd / 2.2)); us = [i / n for i in range(-n, n + 1)]; P = [(a0 + u * W_, y0 + g(abs(u))) for u in us]; arc = [0]
    for p, q in zip(P, P[1:]): arc.append(arc[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    edge = (cover['ridge'][0], tuple(c * .85 for c in cover['ridge'][1]), 0); mid = arc[-1] / 2
    for i in range(2 * n):
        (x0, h0), (x1, h1) = P[i], P[i + 1]; v0, v1 = mid - abs(arc[i] - mid), mid - abs(arc[i + 1] - mid); s = 1 if i < n else -1; f.poly([(x0, h0, bf), (x1, h1, bf), (x1, h1, bb), (x0, h0, bb)], cover['top'], [(s * bf, v0), (s * bf, v1), (s * bb, v1), (s * bb, v0)], kind != 'tri')
        band = lambda lo, hi, b, t, fl=False: f.poly([(x0, h0 - lo, b), (x1, h1 - lo, b), (x1, h1 - hi, b), (x0, h0 - hi, b)], t, flip=fl)
        lod < 2 and band(ta, 0, bf, edge); band(ta + hb, ta if lod < 2 else 0, bf - .05, wood['hafu'])
        if lod < 2: f.poly([(x0, h0 - ta, bf), (x1, h1 - ta, bf), (x1, h1 - ta, bf - back), (x0, h0 - ta, bf - back)], wood['sof'], flip=True)
        if lod == 0: band(ta + hb, ta, bf - .16, wood['hafu'], True); f.poly([(x0, h0 - ta - hb, bf - .05), (x1, h1 - ta - hb, bf - .05), (x1, h1 - ta - hb, bf - .16), (x0, h0 - ta - hb, bf - .16)], wood['hafu'], flip=True)
    f.poly(([(P[0][0], y0 - .5, bf - back), (P[-1][0], y0 - .5, bf - back)] if lod < 2 or kind != 'tri' else []) + [(p[0], p[1] - .03, bf - back) for p in P[::-1]], wood['wall'])
    if lod < 2:
        z = .42 * hb / .3; h = y0 + Hd - ta - hb * .55; Q = [(0, -1.2), (.28, -.95), (.60, -.85), (.45, -.5), (0, -.05), (-.45, -.5), (-.60, -.85), (-.28, -.95)]; f.poly([(a0 + p[0] * z, h + p[1] * z, bf + .015) for p in Q], wood['fit'])
        sweep(f.m, [f.p(a0, y0 + Hd, bb), f.p(a0, y0 + Hd, bf - .1)], [(-.15, -.06), (.15, -.06), (.12, .26), (-.12, .26)], cover['ridge']); q = f.p(a0, y0 + Hd - .02, bf + .02); oni(f.m, q, f.rot, .62, cover['ridge'], max(lod, min(1, LITE[0])))
    if lod == 0 and cover['on'] == 'tile':
        for i in (0, 1):
            Q = P[:n + 1] if i == 0 else P[n:]; sweep(f.m, [f.p(p[0], p[1] + .0, bf - .22) for p in (Q if i == 0 else Q[::-1])], [(-.10, -.05), (.10, -.05), (.06, .16), (-.06, .16)], cover['ridge'])
def pent(f, a0, a1, b0, b1, y0, y1, cover, wood, lod, sag=.12, sp=.42): # a sheet of roof that goes on from an eave: porch roof. b0 inner, high; b1 outer, low
    n = (5, 3, 1)[lod]; te = cover['ta'] + cover['tb'] * .7; R_ = [(b1 + (b0 - b1) * i / n, y1 + (y0 - y1) * i / n - sag * math.sin(PI * i / n)) for i in range(n + 1)]; e = tone(cover['top'], .8)[:2] + (0,)
    f.grid([[(a, h, b, a, b1 - b) for a in (a0, a1)] for b, h in R_], cover['top']); f.grid([[(a, h - te, b, a, 3 + b1 - b) for a in (a0, a1)] for b, h in R_], wood['far'] if lod else wood['sof'], True, True); f.rect(a0, a1, y1 - te, y1, b1, wood['hafu'])
    f.rect(a0, a1, y1 - cover['ta'], y1, b1 + .02, e)
    for (b, h), (c, g) in zip(R_, R_[1:]):
        for x, s in ((a0, -1), (a1, 1)): f.poly([(x, h - te, b), (x, g - te, c), (x, g, c), (x, h, b)], wood['hafu'], flip=s < 0)
    if lod == 0:
        N = int((a1 - a0) / sp)
        for i in range(N):
            x = a0 + (i + .5) * (a1 - a0) / N
            for (b, h), (c, g) in zip(R_, R_[1:]): f.poly([(x - .06, h - te - .11, b - .03), (x - .06, g - te - .11, c - .03), (x + .06, g - te - .11, c - .03), (x + .06, h - te - .11, b - .03)], wood['raf']); [f.poly([(x + s * .06, h - te - .11, b - .03), (x + s * .06, g - te - .11, c - .03), (x + s * .06, g - te, c - .03), (x + s * .06, h - te, b - .03)], wood['raf'], flip=s < 0) for s in (-1, 1)]
            f.rect(x - .06, x + .06, y1 - te - .11, y1 - te, b1 - .03, wood['tip'])
        if cover['on'] == 'tile':
            N = int((a1 - a0) / .36)
            for i in range(N): x = a0 + (i + .5) * (a1 - a0) / N; f.cyl((x, y1 + .01, b1 + .06), (x, y1 + .01 + (y0 - y1) / (b1 - b0) * .3, b1 - .3), .072, .072, 5, cover['top'][:2] + (0,))

# ---------------------------------------------------------------- walls, posts, brackets, railings
def bracket(f, a, b, y, u, steps, wood, lod=0): # a bearing block, arms reaching out and along, small blocks on them. Height (.7 + .9 * (steps + 1)) * u
    t = wood['post']; f.box(a, y + .35 * u, b, .52 * u, .35 * u, .52 * u, t, 'u')
    for j in range(steps + 1):
        h = y + (.7 + .9 * j) * u; o = b + j * .95 * u; f.box(a, h + .27 * u, o, 1.62 * u, .27 * u, .19 * u, t, 'u'); f.box(a, h + .26 * u, b + (j + .8) * .5 * u, .20 * u, .26 * u, (j + 1.2) * .5 * u, t, 'ub')
        if not LITE[0] or j == steps: [f.box(a + x * u, h + .72 * u, o, .30 * u, .18 * u, .30 * u, wood.get('blk', t), 'ub') for x in (-1.32, 0, 1.32)]
def eavework(m, w, d, y1, wood, lod, u, steps, cols, colz, cx=0, cz=0): # the zone of brackets above a wall top; far away stepped beams of the same outline
    hh = (.7 + .9 * (steps + 1)) * u; out = steps * .95 * u
    for k, (f, A_, B_) in enumerate(sides(m, w, d, cx, cz)):
        cs = colz if k & 1 else cols
        if lod == 0:
            for a in cs: bracket(f, a, B_, y1, u, steps, wood)
            for a, b in zip(cs, cs[1:]) if not LITE[0] else (): f.box((a + b) / 2, y1 + .75 * u, B_ - .02, .17 * u, .75 * u, .15 * u, wood['post'], 'bu'); f.box((a + b) / 2, y1 + 1.65 * u, B_, .34 * u, .17 * u, .26 * u, wood['post'], 'bu')
            f.rect(-A_, A_, y1, y1 + hh + .35, B_ - .06, wood['wall'])
        elif lod == 1:
            f.rect(-A_, A_, y1, y1 + hh + .3, B_, wood['wall'])
            for a in cs: f.box(a, y1 + hh * .5, B_ + out * .5, .9 * u, hh * .5, out * .5 + .15 * u, wood['post'], 'bud')
        else: f.rect(-A_, A_, y1, y1 + hh + .3, B_, tone(wood['far'], 1.3))
        if lod < 2: f.box(0, y1 + hh - .02, B_ + out, A_ + out + .5 * u, .27 * u, .22 * u, wood['post'], 'b' if lod == 0 else 'bu')
    return hh
def bays(A_, s, mid=1.18): # edges of the bays of one side; the middle one is wider
    n = len(s); w = [mid if n & 1 and i == n // 2 else 1 for i in range(n)]; t = sum(w); e = [-A_]
    for q in w: e.append(e[-1] + 2 * A_ * q / t)
    return e
def infill(f, c, x0, x1, y0, y1, b, wood, lod, glow=20): # one bay. p plaster, d board doors, s paper screens, r barred window, k bell-shaped window, o open, b boards
    W_, h = x1 - x0, y1 - y0; X = (x0 + x1) / 2
    if c == 'o': return
    if c == 's':
        f.rect(x0, x1, y0, y0 + h * .24, b, wood['post']); f.poly([(x0, y0 + h * .24, b), (x1, y0 + h * .24, b), (x1, y1, b), (x0, y1, b)], shoji(glow), [(0, 0), (W_, 0), (W_, h * .76), (0, h * .76)])
        if lod == 0:
            for i in range(1, 4): f.box(x0 + W_ * i / 4, y0 + h / 2, b + .025, .035, h / 2, .03, wood['post'], 'bud')
            f.box(X, y0 + h * .24, b + .03, W_ / 2, .04, .035, wood['post'], 'blr'); f.box(X, y0 + h * .80, b + .03, W_ / 2, .03, .03, wood['post'], 'blr')
        return
    if c == 'b': f.rect(x0, x1, y0, y1, b, ('SIDING', wood['far'][1], 2)); return
    if c == 'd':
        f.rect(x0, x1, y0, y1, b, wood['far'])
        if lod == 0 and LITE[0]: f.box(X, y0 + h / 2, b + .04, .045, h / 2, .03, wood['post'], 'bud'); f.box(X, y0 + h * .5, b + .03, W_ / 2, .07, .025, wood['post'], 'blr')
        elif lod == 0:
            for q in (-1, 1):
                Z = X + q * W_ / 4
                for z in (y0 + .08, y0 + h * .36, y0 + h * .68, y1 - .08): f.box(Z, z, b + .025, W_ / 4 - .02, .07, .025, wood['post'], 'blr')
                for z in (y0 + h * .36, y0 + h * .68): f.box(X + q * W_ * .42, z, b + .052, .10, .05, .008, wood['fit'], 'b'); f.box(X + q * .09, z, b + .052, .06, .05, .008, wood['fit'], 'b')
            f.box(X, y0 + h / 2, b + .04, .045, h / 2, .03, wood['post'], 'bud')
        return
    f.rect(x0, x1, y0, y1, b, wood['wall'])
    if c == 'r':
        a0, a1, h0, h1 = x0 + W_ * .16, x1 - W_ * .16, y0 + h * .30, y0 + h * .86; f.rect(a0, a1, h0, h1, b + .02, DIM if lod == 0 else tone(wood['bar'], .8))
        if lod == 0:
            n = max(4, int((a1 - a0) / (.26 if LITE[0] else .14)))
            for i in range(n): f.box(a0 + (i + .5) * (a1 - a0) / n, (h0 + h1) / 2, b + .045, .05 if LITE[0] else .032, (h1 - h0) / 2, .025, wood['bar'], 'bud')
            for z in (h0, h1): f.box(X, z, b + .06, (a1 - a0) / 2 + .10, .06, .05, wood['post'], 'b')
            for a in (a0, a1): f.box(a, (h0 + h1) / 2, b + .06, .05, (h1 - h0) / 2, .05, wood['post'], 'bud')
    if c == 'k' and lod == 2: f.poly([(X - .3 * min(W_, h * .62), y0 + h * .2, b + .03), (X + .3 * min(W_, h * .62), y0 + h * .2, b + .03), (X, y0 + h * .9, b + .03)], shoji(glow)); return
    if c == 'k':
        K = min(W_, h * .62); P = lambda s: [(X + p[0] * K * s, y0 + h * .20 + p[1] * h * .68 * (1 + (s - 1) * .5)) for p in ((-.36, 0), (.36, 0), (.30, .35), (.29, .62), (.17, .84), (0, 1), (-.17, .84), (-.29, .62), (-.30, .35))]
        f.poly([(p[0], p[1], b + .02) for p in P(1.12)], BLACK); f.poly([(p[0], p[1], b + .04) for p in P(1)], shoji(glow), [(p[0] - X, p[1] - y0) for p in P(1)])
def storey(m, w, d, y0, y1, plan, wood, lod, cx=0, cz=0, cr=.20, glow=20, mids=True, inset=.10): # plan: bays of the front, right, back, left side
    out = []
    for k, (f, A_, B_) in enumerate(sides(m, w, d, cx, cz)):
        s = plan[k % len(plan)]; e = bays(A_, s); out.append(e); t = wood['post']; hy = y1 - y0
        if lod == 2 and LEAN[0] and k: f.rect(-A_, A_, y0, y1, B_, wood['wall'] if 'p' in s else tone(wood['far'], 1.2)); continue
        if lod == 2 and set(s) != {'o'}: f.rect(-A_, A_, y0, y1, B_, t)
        if lod == 2 and LITE[0]: f.rect(-A_ + .35, A_ - .35, y0, y1 - .35, B_ + .04, tone(wood['wall'], .62)); continue
        for c, a0, a1 in zip(s, e, e[1:]): infill(f, c, a0 + (0 if lod < 2 else .3), a1 - (0 if lod < 2 else .3), y0, y1 - (0 if lod < 2 else .35), B_ - inset if lod < 2 else B_ + .04, wood, lod, glow)
        if lod < 2:
            for a in e[:-1]: f.cyl((a, y0, B_), (a, y1, B_), cr, cr * .94, (8 if LITE[0] else 12, 4)[lod], t, False)
            for z, h in ((y0 + .13, .13), (y1 - .16, .16)) + (((y0 + hy * .74, .09),) if mids and lod == 0 else ()):
                if 'o' in s and z < y1 - .3: 
                    for c, a0, a1 in zip(s, e, e[1:]):
                        if c != 'o': f.box((a0 + a1) / 2, z, B_ + cr * .55, (a1 - a0) / 2 + cr, h, cr * .55, t, 'b')
                else: f.box(0, z, B_ + cr * .55, A_ + cr * 1.1, h, cr * .55, t, 'b' if lod == 0 else 'blr')
            if lod == 0 and not LITE[0]:
                for a in e: f.box(a, y1 - .16, B_ + cr * 1.12, .13, .09, .02, wood['fit'], 'b')
    return out
def rail(m, w, d, y, h, wood, lod, cx=0, cz=0, gap=None, skip=(), step=1.7): # balustrade: rails that cross and turn up at the corners. gap: free half width in the middle of the front
    t = wood['post']
    for k, (f, A_, B_) in enumerate(sides(m, w, d, cx, cz)):
        if k in skip: continue
        for a0, a1 in ([(-A_, A_)] if gap is None or k else [(-A_, -gap), (gap, A_)]):
            if lod == 2: LEAN[0] or f.rect(a0, a1, y + h * .35, y + h, B_, t); continue
            X, L = (a0 + a1) / 2, (a1 - a0) / 2; n = max(1, round(2 * L / (step * (1.35 if LITE[0] else 1) if lod == 0 else step * 4)))
            if lod: f.box(X, y + h * .97, B_, L + .2, .06, .06, t, 'd'); f.box(X, y + h * .42, B_, L, .10, .04, t, 'ud')
            else:
                e0, e1 = (.42 if abs(z) > A_ - .01 else .12 for z in (a0, a1)); P = [(a0 - e0, y + h * 1.10, B_), (a0 - e0 * .4, y + h * 1.0, B_), (a0 + .3, y + h * .97, B_), (a1 - .3, y + h * .97, B_), (a1 + e1 * .4, y + h * 1.0, B_), (a1 + e1, y + h * 1.10, B_)]; [f.cyl(p, q, .055, .055, 4 if LITE[0] else 6, t, i in (0, 4)) for i, (p, q) in enumerate(zip(P, P[1:]))]
                f.box(X, y + h * .62, B_, L + .25, .045, .035, t); f.box(X, y + h * .14, B_, L + .25, .06, .05, t)
            for i in range(n + 1):
                a = a0 + 2 * L * i / n
                if i == n and k < 3 and a1 > A_ - .01 and lod: continue
                f.box(a, y + h * .48, B_, .06, h * .48, .06, t, 'ud')
                if lod == 0 and not LITE[0] and i in (0, n): f.box(a, y + h * .62, B_ + .042, .075, .055, .035, wood['fit'], 'b')
def steps(f, hw, y1, b0, b1, n, t, lod, a=0, cheek=ROCK): # n steps from the ground at b1 up to y1 at b0
    if lod == 2: f.poly([(a - hw, 0, b1), (a + hw, 0, b1), (a + hw, y1, b0), (a - hw, y1, b0)], t)
    else:
        for i in range(n): b = b1 + (b0 - b1) * i / n; f.box(a, y1 * (i + 1) / n - (y1 / n + .3) / 2, (b + b0) / 2, hw, (y1 / n + .3) / 2, abs(b - b0) / 2, t, 'bd' if lod == 0 else 'bdlr')
    if cheek and lod < 2:
        for s in (-1, 1): X = a + s * (hw + .20); Q = [(b0, -.5), (b1 + .15, -.5), (b1 + .15, .22), (b0, y1 + .16)]; [f.poly([(X + z * .20, q[1], q[0]) for q in Q], cheek, [(q[0], q[1]) for q in Q], flip=z > 0) for z in (-1, 1)]; f.poly([(X - .2, .22, b1 + .15), (X + .2, .22, b1 + .15), (X + .2, y1 + .16, b0), (X - .2, y1 + .16, b0)], cheek); f.rect(X - .2, X + .2, -.5, .22, b1 + .15, cheek)
def podium(m, w, d, y, t, lod, cx=0, cz=0, lip=.10, low=-2.5, floor=PAVE):
    for f, A_, B_ in sides(m, w, d, cx, cz):
        f.rect(-A_, A_, low, y - (.22 if lod < 2 else 0), B_, t)
        if lod < 2: f.box(0, y - .11, B_ + lip / 2 - .25, A_ + lip, .11, .25 + lip / 2, ROCK, 'bu' if lod == 0 else 'bulr')
    Fr(m, cx, cz).flat(-w - (lip if lod < 2 else 0), w + (lip if lod < 2 else 0), -d - (lip if lod < 2 else 0), d + (lip if lod < 2 else 0), y, floor)
def deck(m, w, d, y, th, t, lod, cx=0, cz=0): m.box((cx, y - th / 2, cz), (w, th / 2, d), *t, 0, 'd' if lod == 2 else '')
def sorin(m, c, h, lod, t=BRONZE, base=.55): # the spire: dew basin, bowl, lotus, nine rings, water flame, jewel
    x, y, z = c; k = h / 10; n = (12, 8, 4)[lod]; m.box((x, y + .35 * k, z), (base, .42 * k + .1, base), *t, 0, 'd')
    if lod == 0: m.box((x, y + .80 * k, z), (base * 1.18, .06, base * 1.18), *t)
    q = y + .8 * k; lathe(m, (x, q, z), [(base * .85, 0), (base * .80, .35 * k), (base * .35, .62 * k), (base * .9, .95 * k), (.10 * k + .03, 1.05 * k)] if lod < 2 else [(base * .8, 0), (.12 * k, 1 * k)], n, t)
    m.cyl((x, q + .9 * k, z), (x, y + 9.4 * k, z), .085 * k + .02, .05 * k + .015, (8, 5, 3)[lod], *t)
    if lod == 2: lathe(m, (x, y + 2.1 * k, z), [(.10 * k, 0), (.50 * k, .1), (.30 * k, 5.0 * k), (.05, 5.1 * k)], 4, t); return
    for i in range(9): # nine rings
        r = (.66 - i * .032) * k; Y_ = y + (2.25 + i * .56) * k; e = .085 * k
        if lod == 0:
            lathe(m, (x, Y_, z), [(r * .78, -e), (r, -e * .8), (r * 1.03, e), (r * .80, e), (r * .78, -e)], 11, t, False)
            for a in (0, PI / 2): m.box((x, Y_, z), (r * .85, .03 * k, .035 * k), *t, a)
        else: m.cyl((x, Y_ - e, z), (x, Y_ + e, z), r, r, 6, *t)
    F = [(.05, 0), (.42, .18), (.30, .42), (.52, .62), (.28, .86), (.34, 1.15), (.05, 1.55)] if lod == 0 else [(.05, 0), (.46, .4), (.05, 1.55)]
    for i in range(4): f = Fr(m, x, z, i * PI / 2 + PI / 4, y + 7.25 * k); P = [(p[0] * k * 1.1, p[1] * k, .012) for p in F]; f.poly(P + [(.02, 1.5 * k, .012)], t); f.poly([(p[0], p[1], -.012) for p in P] + [(.02, 1.5 * k, -.012)], t, flip=True)
    lathe(m, (x, y + 8.95 * k, z), [(0, 0), (.17 * k, .12 * k), (.17 * k, .22 * k), (.05 * k, .36 * k), (.20 * k, .55 * k), (.19 * k, .72 * k), (0, 1.05 * k)], (8, 5)[lod], t)
def jewel(m, c, s, lod, t=GOLD):
    if lod == 2: lathe(m, c, [(.55 * s, 0), (0, 1.7 * s)], 4, t); return
    m.box((c[0], c[1] + .2 * s, c[2]), (.5 * s, .28 * s, .5 * s), *t); lathe(m, (c[0], c[1] + .45 * s, c[2]), [(.40 * s, 0), (.18 * s, .18 * s), (.40 * s, .45 * s), (.42 * s, .62 * s), (.20 * s, .95 * s), (0, 1.25 * s)], (10, 6, 4)[lod], t)
def stonebase(m, w, d, y1, B, lod, cx=0, cz=0, y0=0, low=-2.5, quoin=True, t=CASTLE, skip=()): # fitted-stone base with the fan-shaped batter: steep at the top, wide at the foot
    out = lambda y: B * max(0, (y1 - y) / (y1 - y0)) ** 1.7; n = (9, 5, 3)[lod]; Y_ = [low] + [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    for k, (f, A_, B_) in enumerate(sides(m, w, d, cx, cz)):
        if k in skip: continue
        rows = []; v = 0; p = None
        for y in Y_:
            q = (out(y), y); v += math.hypot(q[0] - p[0], q[1] - p[1]) if p else 0; p = q; rows.append([(s * (A_ + q[0]), y, B_ + q[0], s * (A_ + q[0]), v) for s in (-1, 1)])
        f.grid(rows, t, True)
        if quoin and lod < 2: # long corner stones, alternating
            N = int((y1 - y0) / .85); hs = (y1 - y0) / N
            for i in range(N):
                a, b = y0 + hs * i + .02, y0 + hs * (i + 1) - .02; oa, ob = out(a), out(b); L = 2.1 if (i + k) % 2 else 1.05
                for s in (-1, 1): L_ = L if s > 0 else 3.15 - L; f.poly([(s * (A_ + oa + .05), a, B_ + oa + .05), (s * (A_ + ob + .05), b, B_ + ob + .05), (s * (A_ + ob + .05 - L_), b, B_ + ob + .05), (s * (A_ + oa + .05 - L_), a, B_ + oa + .05)], ('STONE', (.52, .50, .46), 1), flip=s < 0) if lod == 0 else None
    return out
def lamp(f, a, y, b, s, lod, post=RED, glow=34): # hanging lantern, bottom at y
    if lod == 2: return
    f.box(a, y + .30 * s, b, .17 * s, .24 * s, .17 * s, shoji(glow, (1, .85, .62)), 'ud'); f.box(a, y + .03 * s, b, .20 * s, .035 * s, .20 * s, post); lathe(f.m, f.p(a, y + .54 * s, b), [(.30 * s, 0), (.12 * s, .13 * s), (0, .2 * s)], 4, post, False, ph=PI / 4 + f.rot)
    if lod == 0: [f.box(a + p * .17 * s, y + .30 * s, b + q * .17 * s, .018 * s, .25 * s, .018 * s, post, 'ud') for p in (-1, 1) for q in (-1, 1)]; f.cyl((a, y + .7 * s, b), (a, y + 1.15 * s, b), .012, .012, 3, IRON, False)
def shide(f, a, y, b, s): # zigzag paper streamer
    x = a
    for i in range(4): f.box(x, y - (.5 + i) * .20 * s, b + .004 * i, .09 * s, .11 * s, .004, PAPER); x += .07 * s * (1 if i % 2 == 0 else -1.2)
def rope(m, P, r, lod, t=ROPE, k=None): # straw rope: thick, slightly twisted
    n = len(P)
    for i in range(n - 1): m.cyl(P[i], P[i + 1], r(i / (n - 1)), r((i + 1) / (n - 1)), (8, 4, 3)[lod], *t, i in (0, n - 2))
    if lod == 0:
        for s in range(2):
            Q = []
            for i in range((n - 1) * 2 + 1): j = min(i // 2, n - 2); u = i / 2 - j; A_, B_ = V(*P[j]), V(*P[j + 1]); d = (B_ - A_).normalized(); a = d.cross(V(0, 1, 0)).normalized(); b = d.cross(a); w = i * 1.25 + s * PI; q = r(i / 2 / (n - 1)) * .92; Q.append(A_.lerp(B_, u) + a * math.cos(w) * q + b * math.sin(w) * q)
            m.tube([tuple(q) for q in Q], r(.5) * .22, 3, *t)
SCULPT = {}
def sculpt(key, parts, vox, tris, smooth=4): # soft shapes: ellipsoids ('e', centre, radii[, turn about z]) and limbs ('c', a, b, ra, rb) melted together, then thinned out to `tris`
    if key not in SCULPT:
        bm = bmesh.new()
        for p in parts:
            if p[0] == 'e': bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1, matrix=Matrix.Translation(V(*p[1])) @ Matrix.Rotation(p[3] if len(p) > 3 else 0, 4, 'Z') @ Matrix.Diagonal((*p[2], 1)))
            else:
                a, b = V(*p[1]), V(*p[2]); n = max(2, int((b - a).length / (min(p[3], p[4]) * .45)))
                for i in range(n + 1): r = p[3] + (p[4] - p[3]) * i / n; bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(a.lerp(b, i / n)))
        me = bpy.data.meshes.new(key); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(key, me); bpy.context.collection.objects.link(ob); r = ob.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; s = ob.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = smooth
        SCULPT[key] = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob)
    me = SCULPT[key]; ob = bpy.data.objects.new(key + 'd', me); bpy.context.collection.objects.link(ob); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / max(1, sum(len(p.vertices) - 2 for p in me.polygons))); e = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob)
    return [tuple(v.co) for v in e.vertices], [list(p.vertices) for p in e.polygons]
def up4(w, d, h, c, tilt=.42, r=60, cosine=.72): # four flood lights on the ground at the corners, aimed up at the body
    out = []
    for sx in (-1, 1):
        for sz in (-1, 1): D = V(-sx * w * tilt, h, -sz * d * tilt).normalized(); out.append((sx * w, .4, sz * d, *c, r, .5, cosine, *D))
    return out
LAMP = (14, 8, 3.5); FAR = (140, 700, 8000)

# ---------------------------------------------------------------- pagodas
def pagoda(lod, tiers, wood, cover, y, rise, plan, sp, spire, u, base=None, rs=.8, lift=.55): # tiers: (half body, half eave, wall height)
    m = M(); base and base(m, lod)
    for i, (b, e, h) in enumerate(tiers):
        LITE[0] = min(i, 2); ov = e - b; last = i == len(tiers) - 1; E = storey(m, b, b, y, y + h, plan if i == 0 or last else plan[1:] + plan[:1], wood, lod, cr=.19 if b < 3.2 else .22, glow=16)[0]
        st = 1; hh = eavework(m, b, b, y + h, wood, lod, u, st, E, E); drop = ov * .25; te = cover['ta'] + cover['tb']; yw = y + h + hh + .30 + drop * (st * .95 * u / ov); Y_ = yw + te - drop; R_ = rise * e / tiers[-1][1]
        if last: roof(m, e, e, Y_, rise * 1.12, lod, ov, cover, wood, lift=lift, sp=sp, rs=rs, bells=True, drop=drop, a=.62); top = Y_ + rise * 1.12
        else:
            nb = tiers[i + 1][0]; de = nb + .95; H, _ = roof(m, e, e, Y_, R_, lod, ov, cover, wood, cut=e - nb - .45, lift=lift, sp=sp, rs=rs, bells=True, drop=drop); y2 = Y_ + H(e - de) + .42; r0 = Y_ + H(e - nb - .55) - .5
            for f, A_, B_ in sides(m, nb + .5, nb + .5): f.rect(-A_, A_, r0, y2 - .16, B_, wood['wall'] if lod < 2 else wood['post']); lod < 2 and [f.box(a * (nb + .5) / nb * .98, (r0 + y2) / 2, B_ + .05, .11, (y2 - r0) / 2, .09, wood['post'], 'bud') for a in bays(nb, plan[0])]
            deck(m, de, de, y2, .16, wood['post'], lod); rail(m, de - .1, de - .1, y2, .82, wood, lod); y = y2
    LITE[0] = 0; sorin(m, (0, top - .15, 0), spire, lod, GOLD if wood is WR else BRONZE, .60 if wood is WR else .72); return m
def redbase(m, lod): # open ground floor in vermilion and white, with a wide gallery on top
    podium(m, 6.7, 6.7, .75, ASHLAR, lod); storey(m, 4.55, 4.55, .75, 4.05, ('psdsp', 'pkkkp', 'pkdkp', 'pkkkp'), WR, lod, cr=.24, glow=26); E = bays(4.55, 'ppppp'); f0 = Fr(m); steps(f0, 1.7, .75, 6.75, 8.1, 5, ROCK, lod)
    for f, A_, B_ in sides(m, 4.55, 4.55):
        f.rect(-A_, A_, 4.05, 4.72, B_, WR['wall'] if lod < 2 else RED)
        if lod < 2: # cantilever beams under the gallery
            for a in E: f.box(a, 4.42, B_ + .85, .12, .16, .95, RED, 'bu'); f.box(a, 4.18, B_ + .40, .10, .12, .45, RED, 'bu')
            f.box(0, 4.60, B_ + 1.55, A_ + 1.7, .10, .10, RED, 'u')
    deck(m, 6.6, 6.6, 4.86, .18, RED, lod); rail(m, 6.45, 6.45, 4.86, .95, WR, lod, step=1.5)
def pagoda3(lod): return pagoda(lod, [(3.35, 6.6, 2.55), (2.95, 6.2, 1.55), (2.6, 6.0, 1.55)], WR, COPPER, 4.86, 2.75, ('rdr', 'rdr'), .40, 5.4, .24, redbase, .72, .62)
def darkbase(m, lod): podium(m, 5.3, 5.3, 1.15, ASHLAR, lod); steps(Fr(m), 1.3, 1.15, 5.35, 7.1, 7, ROCK, lod); steps(Fr(m, rot=PI), 1.3, 1.15, 5.35, 7.1, 7, ROCK, lod)
def pagoda5(lod): return pagoda(lod, [(3.45, 7.2, 3.7), (3.25, 6.9, 2.35), (3.05, 6.6, 2.30), (2.85, 6.35, 2.25), (2.65, 6.15, 2.25)], WD, TILE, 1.15, 4.1, ('rdr', 'rdr'), .57, 11.6, .27, darkbase, .85, .60)

# ---------------------------------------------------------------- the castle
def slit(f, a, y, b, w, h, lod, lit=0): # window with thick plastered bars
    f.rect(a - w / 2, a + w / 2, y, y + h, b + .025, (shoji(lit, (1, .8, .5)) if lit else DIM) if lod == 0 else ('WOOD', (.17, .165, .155), 0))
    if lod == 0:
        n = max(2, round(w / .30))
        for i in range(n - 1): f.box(a - w / 2 + (i + 1) * w / n, y + h / 2, b + .07, .055, h / 2, .05, PLASTER, 'bud')
        f.box(a, y - .05, b + .08, w / 2 + .10, .05, .08, PLASTER, 'b'); f.box(a, y + h + .06, b + .10, w / 2 + .12, .06, .10, PLASTER, 'b')
def loophole(f, a, y, b, k, lod): # arrow and gun holes: long, round, triangular
    if lod == 2: return
    P = [[(-.09, 0), (.09, 0), (.09, .55), (-.09, .55)], [(math.cos(i * PI / 4) * .15, .15 + math.sin(i * PI / 4) * .15) for i in range(8 if lod == 0 else 0)] or [(-.14, 0), (.14, 0), (.14, .28), (-.14, .28)], [(-.17, 0), (.17, 0), (0, .30)]][k % 3]; f.poly([(a + p[0], y + p[1], b + .02) for p in P], DIM)
def ctier(m, w, d, y0, y1, lod, wins, cx=0, cz=0, holes=True, boards=1.0, lit=0): # one white storey: black weather boards at the foot, windows, loopholes
    for k, (f, A_, B_) in enumerate(sides(m, w, d, cx, cz)):
        f.rect(-A_, A_, y0, y1, B_, PLASTER)
        if boards: f.box(0, y0 + boards / 2, B_ + .03, A_ + .06, boards / 2, .03, ('SIDING', (.040, .036, .034), 0), 'bd') if lod < 2 else f.rect(-A_, A_, y0, y0 + boards, B_ + .04, ('SIDING', (.040, .036, .034), 0))
        n = wins[k & 1]; h = min(1.35, (y1 - y0) * .34); y = y0 + max(boards + .25, (y1 - y0) * .40)
        for i in range(n): a = -A_ + (i + .5) * 2 * A_ / n; slit(f, a, y, B_, min(1.5, A_ / n * 1.1), h, lod, lit)
        if holes:
            for i in range(n + 1): a = -A_ + i * 2 * A_ / n; a = max(-A_ + .5, min(A_ - .5, a)); loophole(f, a, y0 + boards + .22, B_, i + k, lod)
        if lod == 0: f.box(0, y1 - .55, B_ + .04, A_ + .08, .07, .04, PLASTER, 'b')
KB = 13.0; KEEP = [(12.4, 10.6, 5.3, 2.35, 3.3), (10.9, 9.1, 4.9, 2.25, 3.2), (9.1, 7.4, 4.5, 2.15, 3.0), (7.3, 5.8, 4.1, 2.05, 2.7), (5.7, 4.5, 3.5, 2.25, 0)] # half body, wall height, overhang, height of the skirt roof at the next wall
def keep(lod):
    m = M(); LITE[0] = 1 if lod == 0 else 0; stonebase(m, 12.9, 11.1, KB, 6.2, lod); lod < 2 and Fr(m).flat(-12.9, 12.9, -11.1, 11.1, KB, PAVE); y = KB
    for i, (w, d, h, ov, sk) in enumerate(KEEP):
        ctier(m, w, d, y - .3 if i else y, y + h, lod, [(7, 6), (6, 5), (5, 4), (4, 3), (4, 3)][i], holes=i in (0, 1, 2), boards=1.1 if i == 0 or i == 4 and lod < 2 else 0, lit=9 if i in (2, 4) else 0); W_, D_ = w + ov, d + ov; te = TILE['ta'] + TILE['tb']; drop = ov * .12; E = y + h - .15 + te - drop
        if i < 4:
            nw, nd = KEEP[i + 1][:2]; cut = W_ - nw; a = .62; t = cut / D_; rise = 2.45 / (a * t + (1 - a) * t * t) * (cut / 3.9); H, _ = roof(m, W_, D_, E, rise, lod, ov, TILE, WC, cut=cut + .1, lift=.50, sp=.62, rs=.9, a=a, drop=drop, tiers=1); top = E + H(cut)
            Z = sides(m, W_, D_) # the gables on the roofs differ from storey to storey
            if i == 0:
                for k in (0, 2): f, A_, B_ = Z[k]; [dormer(f, s * 5.6, B_ - .75, E + H(.75) - .15, 3.5, 2.7, B_ - ov - 1.8, lod) for s in (-1, 1)]
                for k in (1, 3): f, A_, B_ = Z[k]; dormer(f, 0, B_ - .75, E + H(.75) - .15, 5.0, 3.9, B_ - ov - 1.9, lod)
            if i == 1:
                for k in (0, 2): f, A_, B_ = Z[k]; dormer(f, 0, B_ - .70, E + H(.7) - .15, 5.6, 4.3, B_ - ov - 2.0, lod)
                for k in (1, 3): f, A_, B_ = Z[k]; [dormer(f, s * 4.2, B_ - .75, E + H(.75) - .15, 2.8, 2.2, B_ - ov - 1.9, lod) for s in (-1, 1)]
            if i == 2:
                for k in (0, 2): f, A_, B_ = Z[k]; dormer(f, 0, B_ + .15, E - .05, 3.3, 1.55, B_ - ov - 1.8, lod, 'kara')
                for k in (1, 3): f, A_, B_ = Z[k]; dormer(f, 0, B_ - .75, E + H(.75) - .15, 3.4, 2.6, B_ - ov - 1.9, lod)
            if i == 3:
                for k in (0, 2): f, A_, B_ = Z[k]; dormer(f, 0, B_ - .75, E + H(.75) - .15, 2.7, 2.1, B_ - ov - 1.6, lod)
            y = top - .1
        else:
            roof(m, W_, D_, E, 5.6, lod, ov, TILE, WC, rg=2.9, og=.75, lift=.6, sp=.62, rs=1.15, drop=drop, tiers=1, ends='shachi', fill='plaster'); rail(m, w + .55, d + .55, y + .75, .85, dict(WD, post=BLACK, fit=GOLD), lod); deck(m, w + .7, d + .7, y + .75, .18, BLACK, lod)
    LITE[0] = 0; return m
TB = 8.0
def turret(lod): # corner turret on its own piece of rampart, same height and batter as tprampart
    m = M(); stonebase(m, 5.6, 5.0, TB, 2.8, lod); Fr(m).flat(-5.6, 5.6, -5, 5, TB, PAVE); ctier(m, 5.2, 4.6, TB, TB + 3.7, lod, (4, 3), boards=1.0); te = .27; ov = 1.5; E = TB + 3.7 - .15 + te - .18; H, _ = roof(m, 6.7, 6.1, E, 5.2, lod, ov, TILE, WC, cut=2.75, lift=.4, sp=.55, rs=.75, drop=.18, tiers=1)
    f, A_, B_ = sides(m, 6.7, 6.1)[0]; dormer(f, 0, B_ - .55, E + H(.55) - .12, 2.6, 2.0, B_ - 3.1, lod); f, A_, B_ = sides(m, 6.7, 6.1)[1]; dormer(f, 0, B_ - .55, E + H(.55) - .12, 2.4, 1.85, B_ - 3.2, lod); y = E + H(2.65) - .1; ctier(m, 4.05, 3.45, y - .3, y + 3.0, lod, (3, 3), boards=0, lit=9); E = y + 3.0 - .15 + te - .18
    roof(m, 5.6, 5.0, E, 4.0, lod, 1.55, TILE, WC, rg=2.0, og=.55, lift=.45, sp=.55, rs=.85, drop=.18, tiers=1, ends='shachi', fill='plaster'); return m
def castlegate(lod): # turret gate: a white storey across two stone abutments
    m = M(); y = 5.55
    for s in (-1, 1): # abutments, the inner face upright
        f = Fr(m, s * 6.35, 0); stonebase(m, 2.75, 3.3, y, 1.1, lod, cx=s * 6.35, skip=(3 if s > 0 else 1,)); g = Fr(m, 0, 0, -s * PI / 2); X = -3.6; P = [(-3.3 - 1.1 * ((y - h) / y) ** 1.7, h) for h in (0, 1.4, 2.8, 4.2, y)]
        g.poly([(P[0][0], -2.5, X), (-P[0][0], -2.5, X)] + [(-p[0], p[1], X) for p in P] + [(p[0], p[1], X) for p in P[::-1]], CASTLE); f.flat(-2.75, 2.75, -3.3, 3.3, y, PAVE)
        for z in (-2.7, .3, 2.7): m.box((s * 3.33, 2.4, z), (.27, 2.95, .27), *DARK)
        m.box((s * 3.36, 2.50, -1.2), (.10, 2.42, 1.32), *('SIDING', (.10, .068, .045), 2)) # the open leaf
        if lod == 0:
            for h in (.6, 1.7, 2.8, 3.9, 4.7): m.box((s * 3.245, h, -1.2), (.02, .07, 1.30), *IRON); [m.cyl((s * 3.23, h, z), (s * 3.18, h, z), .045, .02, 5, *IRON) for z in (-2.2, -1.5, -.8, -.2)]
    for z in (-2.9, 2.9): m.box((0, 5.30, z), (3.9, .27, .32), *DARK)
    m.box((0, 5.60, 0), (9.0, .16, 3.75), *DARK)
    if lod < 2: [m.box((x * .9, 5.32, 0), (.12, .14, 2.6), *DARK) for x in range(-3, 4)]
    if lod == 0: [m.box((x, 5.32, 3.23), (.16, .16, .02), *GOLD) for x in (-3.2, -1.6, 0, 1.6, 3.2)]
    ctier(m, 8.8, 3.55, 5.76, 9.3, lod, (7, 2), boards=.95, lit=12); E = 9.24; roof(m, 10.4, 5.15, E, 4.1, lod, 1.6, TILE, WC, rg=2.0, og=.6, lift=.45, sp=.55, rs=.95, drop=.19, tiers=1, ends='shachi', fill='plaster')
    for s in (-1, 1): lamp(Fr(m), s * 2.5, 4.1, 3.35, 1.0, lod, DARK)
    return m
def capwall(lod): # plastered castle wall, 12 m, the long faces to +z and -z
    m = M(); f = Fr(m); g = Fr(m, rot=PI); L = 6.0
    for q in (f, g):
        q.rect(-L, L, -2.5, .55, .46, CASTLE); q.rect(-L, L, .55, 2.35, .30, PLASTER); q.flat(-L, L, .30, .46, .55, ROCK)
        if lod < 2: q.box(0, 2.38, .36, L, .09, .10, PLASTER, 'blr')
    for i in range(8): # loopholes, each with its raised plaster frame on the outside
        x = -L + .75 + i * 1.5; loophole(f, x, 1.15 if i % 3 else 1.0, .30, i, lod)
    roof(m, L, .95, 2.55, .62, lod, .62, dict(TILE, ta=.07, tb=.09), WC, gable=True, a=.8, sp=0, rs=.55, drop=.05, ends='', fill='none') if False else tiled(m, L, .92, 2.52, .60, lod)
    if lod < 2:
        for x in (-4.5, -1.5, 1.5, 4.5): m.box((x, 1.0, -1.05), (.09, 1.15, .09), *DARK); m.box((x, 1.75, -.68), (.06, .07, .42), *DARK)
    for s in (-1, 1): e = Fr(m, rot=s * PI / 2); e.rect(-.46, .46, -2.5, .55, L - .012, CASTLE); e.rect(-.30, .30, .55, 2.5, L - .012, PLASTER)
    return m
def tiled(m, L, d, y, rise, lod, cover=TILE, ridge=.20, sof=PLASTER, wl=.30, a=.8): # straight tiled cap or corridor roof that ends flush at x = -L and L, so that pieces join
    H = curve(rise, d, a); n = (4, 2, 1)[lod]; tl, rd = cover['top'], cover['ridge']
    for rot in (0, PI):
        f = Fr(m, rot=rot); R_ = [d * i / n for i in range(n + 1)]; f.grid([[(x, y + H(r), d - r, x, r * 1.15) for x in (-L, L)] for r in R_], tl); f.rect(-L, L, y - .12, y, d, tone(rd, .8)); f.poly([(-L, y - .12, d), (L, y - .12, d), (L, y - .10, wl), (-L, y - .10, wl)], sof, flip=True)
        if lod == 0:
            N = round(2 * L / .30); q = 3 if d > 2 else 1
            for i in range(N): x = -L + (i + .5) * 2 * L / N; [f.cyl((x, y + .005 + H(d * j / q), d + (.045 if j == 0 else -d * j / q)), (x, y + .005 + H(d * (j + 1) / q), d - d * (j + 1) / q), .060, .060, 5, tl[:2] + (0,), j == 0) for j in range(q)]
    if lod < 2: m.box((0, y + rise + ridge * .5 - .04, 0), (L, ridge * .5 + .04, .12), *rd, 0, 'lrd'); f = Fr(m); [m.poly(P, *rd) for P in ([(-L, y + rise + ridge, .085), (L, y + rise + ridge, .085), (L, y + rise + ridge + .07, 0), (-L, y + rise + ridge + .07, 0)], [(L, y + rise + ridge, -.085), (-L, y + rise + ridge, -.085), (-L, y + rise + ridge + .07, 0), (L, y + rise + ridge + .07, 0)])]
    else: m.box((0, y + rise + ridge * .5, 0), (L, ridge * .6, .12), *rd, 0, 'lrd')
    for s in (-1, 1): e = Fr(m, rot=s * PI / 2); Q = [(d - r, y + H(r)) for r in [d * i / n for i in range(n + 1)]]; e.poly([(-d, y - .12, L - .012), (d, y - .12, L - .012)] + [(p[0], p[1] - .003, L - .012) for p in Q] + [(-p[0], p[1] - .003, L - .012) for p in Q[-2::-1]], sof)
def rampart(lod): # 12 m of castle wall face, 8 m high: the edge of the top at z = -1.2, the foot at z = +1.6, earth side at z = -2.8
    m = M(); n = (9, 5, 3)[lod]; out = lambda y: 2.8 * ((TB - y) / TB) ** 1.7; f = Fr(m, 0, -1.2); rows = []; v = 0; p = None; Y_ = [-2.5] + [TB * i / n for i in range(n + 1)]
    for y in Y_: q = (out(max(y, 0)) + (.35 * -y if y < 0 else 0), y); v += math.hypot(q[0] - p[0], q[1] - p[1]) if p else 0; p = q; rows.append([(x, y, q[0], x, v) for x in (-6, 6)])
    f.grid(rows, CASTLE); f.flat(-6, 6, -1.6, 0, TB, ('ROCK', (.5, .5, .5), 0)); Fr(m, 0, -2.8, PI).rect(-6, 6, -2.5, TB, 0, CASTLE)
    if lod == 0: # cap stones, never two alike
        r = random.Random(5); x = -6
        while x < 5.99: L = min(r.uniform(.7, 1.25), 6 - x); L = 6 - x if 6 - x - L < .5 else L; f.box(x + L / 2, TB - .10, -.22, L / 2 - .012, .16 + r.uniform(-.03, .03), .27 + r.uniform(-.02, .02), ('ROCK', (.5, .5, .5), 0), 'bd'); x += L
    for s in (-1, 1): e = Fr(m, 0, -1.2, s * PI / 2); Q = [(-r[0][2] * s, r[0][1]) for r in rows]; P = [(1.6 * s, -2.5), (Q[0][0], -2.5)] + Q[1:] + [(1.6 * s, TB)]; e.poly([(q[0], q[1], 5.985) for q in P], CASTLE, flip=s > 0)
    return m

# ---------------------------------------------------------------- halls and gates
def hall(lod): # main temple hall: 30 m, hip-and-gable, porch in front
    m = M(); cz = -13.4; w, d, y = 12.2, 8.6, 1.9; ov = 3.7; podium(m, 14.6, 11.0, 1.0, ASHLAR, lod, 0, cz); deck(m, w + 1.75, d + 1.75, y, .20, BROWN, lod, 0, cz)
    if lod < 2: [f.box(a, 1.40, B_ - .25, .13, .42, .13, BROWN, 'ud') for f, A_, B_ in sides(m, w + 1.7, d + 1.7, 0, cz) for a in [(-A_ + .3) + i * (2 * A_ - .6) / (12 if lod == 0 else 6) for i in range((13 if lod == 0 else 7))]]
    for f, A_, B_ in sides(m, w + .6, d + .6, 0, cz): f.rect(-A_, A_, .9, y - .2, B_, DIM)
    rail(m, w + 1.6, d + 1.6, y, .85, WD, lod, 0, cz, gap=3.6); h = 4.6; E = storey(m, w, d, y, y + h, ('kssdssk', 'ppspp', 'pppdppp', 'ppspp'), WB, lod, 0, cz, cr=.27, glow=24); hh = eavework(m, w, d, y + h, WB, lod, .30, 2, E[0], E[1], 0, cz); drop = 1.0; te = .27; reach = .57; yw = y + h + hh + .32 + drop * (reach / ov); Y_ = yw + te - drop
    H, _ = roof(m, w + ov, d + ov, Y_, 9.6, lod, ov, TILE, WB, 0, cz, rg=5.2, og=1.0, lift=.75, reach=7, sp=.46, rs=1.45, drop=drop, ends='shibi', a=.50); f = Fr(m, 0, cz)
    b = d + ov; pent(f, -4.6, 4.6, b - 1.0, b + 1.35 - .12, Y_ + H(1.0) - .02, Y_ - 1.05, TILE, WB, lod); pb = b + .35 # porch
    for x in (-3.9, -1.45, 1.45, 3.9): m.box((x, 1.0 + 2.55, cz + pb), (.21, 2.55, .21), *BROWN) if lod < 2 else f.rect(x - .2, x + .2, 1, 6.1, pb, BROWN)
    m.box((0, 5.45, cz + pb), (4.5, .22, .15), *BROWN); m.box((0, 6.30, cz + pb), (4.5, .16, .17), *BROWN)
    if lod == 0: [bracket(f, x, pb, 5.68, .20, 0, WB) for x in (-3.9, -1.45, 1.45, 3.9)]; [m.box((x, 5.72, cz + pb), (.45, .12, .08), *BROWN) for x in (-2.7, 0, 2.7)]
    lodd = lod; steps(f, 3.3, .95, 9.55 + 1.55, 9.55 + 3.6, 6, ROCK, lod); f1 = Fr(m, 0, cz, 0, 1.0); steps(f1, 3.3, .9, d + 1.75, d + 1.75 + 1.3, 5, BROWN, lod, cheek=None)
    m.box((0, 2.25, cz + d + 1.1), (1.1, .36, .42), *DARK) # offering box
    if lod == 0: [m.box((0, 2.62, cz + d + .80 + i * .12), (1.02, .02, .025), *BROWN) for i in range(6)]
    lathe(m, (0, 3.75, cz + pb - .75), [(.30, 0), (.55, .16), (.66, .55), (.66, .95), (.55, 1.32), (.30, 1.48)], (16, 8, 5)[lod], ('SHOJI', (1, .30, .16), 26)); [lathe(m, (0, h_, cz + pb - .75), [(0, 0), (.34, 0), (.34, .12), (0, .12)], (12, 6, 4)[lod], BLACK, False) for h_ in (3.64, 5.20)]
    for s in (-1, 1): lamp(f, s * 7.2, 4.6, d + 1.3, 1.5, lod, IRON); lamp(f, s * 10.6, 4.6, d + 1.3, 1.5, lod, IRON)
    return m
def hallsmall(lod): # square hall with a bark-brown pyramid roof and a jewel
    m = M(); cz = -6.9; w, y = 4.6, 1.25; ov = 2.5; podium(m, 6.3, 6.3, .55, ASHLAR, lod, 0, cz); deck(m, w + 1.25, w + 1.25, y, .16, BROWN, lod, 0, cz); rail(m, w + 1.12, w + 1.12, y, .75, WB, lod, 0, cz, gap=1.5, step=1.5)
    for f, A_, B_ in sides(m, w + .5, w + .5, 0, cz) if lod < 2 else (): f.rect(-A_, A_, .5, y - .1, B_, DIM); lod < 2 and [f.box(a, .85, B_ + .55, .10, .33, .10, BROWN, 'ud') for a in (-A_, -A_ / 3, A_ / 3, A_)]
    E = storey(m, w, w, y, y + 3.1, ('ksk', 'psp', 'pdp', 'psp'), WB, lod, 0, cz, cr=.20, glow=26); hh = eavework(m, w, w, y + 3.1, WB, lod, .22, 1, E[0], E[1], 0, cz); drop = .65; te = BARKROOF['ta'] + BARKROOF['tb']; Y_ = y + 3.1 + hh + .30 + drop * (.21 / ov) + te - drop
    roof(m, w + ov, w + ov, Y_, 4.7, lod, ov, BARKROOF, WB, 0, cz, lift=.55, sp=.36, rs=.62, drop=drop, a=.52); jewel(m, (0, Y_ + 4.6, cz), 1.15, lod, BRONZE); f = Fr(m, 0, cz); steps(f, 1.35, .55, 6.35, 7.4, 3, ROCK, lod); steps(Fr(m, 0, cz, 0, .55), 1.35, .70, w + 1.25, w + 2.0, 4, BROWN, lod, cheek=None)
    for s in (-1, 1): lamp(f, s * 2.3, 3.3, w + 1.0, 1.0, lod, IRON)
    return m
def sanmon(lod): # two-storey gate, the middle bay 5.4 m wide and 5 m high is free
    m = M(); w, d = 8.6, 3.3; t = WD['post']; h = 5.5; P = (-8.6, -5.6, -2.95, 2.95, 5.6, 8.6); podium(m, 3.45, 4.2, .22, ASHLAR, lod, -6.35); podium(m, 3.45, 4.2, .22, ASHLAR, lod, 6.35)
    for x in P:
        for z in (-d, 0, d):
            if lod < 2: m.cyl((x, .2, z), (x, h, z), .27, .25, (14, 6)[lod], *t, False); m.cyl((x, .15, z), (x, .40, z), .42, .33, (12, 6)[lod], *ROCK)
            elif z and abs(x) != 5.6: m.box((x, h / 2, z), (.25, h / 2, .25), *t, 0, 'ud')
    for s in (-1, 1): # closed side bays: screens of bars in front, walls behind
        c = s * 7.1; a = 1.5
        for k, (f, A_, B_) in enumerate(sides(m, 1.5, d, c)): (f.rect(-A_, A_, .22, h, B_ - .1, WD['wall']) if k & 1 else None)
        for q in (1, -1): f = Fr(m, c, 0, 0 if q > 0 else PI); f.rect(-a, a, .22, h, d - .75, tone(DARK, .6)); f.rect(-a, a, .22, 1.3, d - .08, WD['far']); lod == 0 and [f.box(-a + (i + .5) * .25, 2.75, d - .06, .045, 1.45, .045, t, 'bud') for i in range(12)]; lod < 2 and f.box(0, 4.2, d, a, .13, .12, t); lod < 2 and f.box(0, 1.3, d, a, .10, .12, t)
        c = s * 4.28
        for f in (Fr(m, c, 0), Fr(m, c, 0, PI)): f.rect(-1.33, 1.33, .22, h, .04, WD['wall']); lod < 2 and f.box(0, 1.7, .08, 1.33, .10, .06, t, 'b'); lod < 2 and f.box(0, 3.8, .08, 1.33, .10, .06, t, 'b')
        m.box((s * 2.62, 2.6, -1.25), (.07, 2.35, 1.15), *WD['far']) # open door leaf
    for z in (-d, 0, d): m.box((0, h - .20, z), (9.0, .22, .18), *t)
    for x in P: m.box((x, h - .25, 0), (.14, .18, 3.6), *t)
    f = Fr(m); m.poly([(-w, h, d), (-w, h, -d), (w, h, -d), (w, h, d)], *WD['far']); E = [list(P), [-d, 0, d]]; hh = eavework(m, w, d, h, WD, lod, .25, 1, *E); drop = .7; ov = 2.7; Y_ = h + hh + .30 + drop * .24 / ov + .27 - drop; H, _ = roof(m, w + ov, d + ov, Y_, 4.2, lod, ov, TILE, WD, cut=3.5, lift=.5, sp=.42, rs=.85, drop=drop)
    w2, d2 = 7.7, 2.6; y = Y_ + H(2.5) + .42; [f.rect(-A_, A_, Y_ + H(3.2) - .6, y - .1, B_, WD['wall']) for f, A_, B_ in sides(m, w2 + .4, d2 + .4)]; deck(m, w2 + 1, d2 + 1, y, .16, t, lod); rail(m, w2 + .9, d2 + .9, y, .85, WD, lod); E = storey(m, w2, d2, y, y + 2.7, ('krdrk', 'pp'), WD, lod, cr=.2, glow=20); hh = eavework(m, w2, d2, y + 2.7, WD, lod, .25, 1, E[0], E[1])
    Y_ = y + 2.7 + hh + .30 + drop * .24 / 3 + .27 - drop; roof(m, w2 + 3.0, d2 + 3.0, Y_, 5.0, lod, 3.0, TILE, WD, rg=2.5, og=.8, lift=.65, sp=.42, rs=1.1, drop=drop)
    f = Fr(m); f.box(0, y + 2.62, d2 + .62, .62, .78, .06, BLACK, turn=0); lod < 2 and f.box(0, y + 2.62, d2 + .69, .47, .62, .015, GOLD, 'b')
    for s in (-1, 1): lamp(f, s * 5.6, 3.3, d + .9, 1.3, lod, IRON)
    return m
def belltower(lod):
    m = M(); podium(m, 3.6, 3.6, 1.35, CASTLE, lod); steps(Fr(m), 1.0, 1.35, 3.65, 5.3, 7, ROCK, lod); t = BROWN; y = 1.35; T = 5.05; n = (12, 6, 3)[lod]
    for sx in (-1, 1):
        for sz in (-1, 1): m.cyl((sx * 2.35, y, sz * 2.35), (sx * 1.95, T, sz * 1.95), .24, .20, n, *t, False); lod < 2 and m.cyl((sx * 2.36, y - .05, sz * 2.36), (sx * 2.34, y + .2, sz * 2.34), .36, .29, n, *ROCK)
    for f, A_, B_ in sides(m, 2, 2) if lod < 2 else (): f.box(0, y + 1.0, 2.25, 2.55, .11, .07, t); f.box(0, T - .45, 2.0, 2.5, .15, .10, t); f.box(0, T - .02, 1.95, 2.35, .14, .16, t)
    if lod == 0: [bracket(f, a, 1.95, T + .1, .20, 1, WB) for f, A_, B_ in sides(m, 2, 2) for a in (-1.95, 0, 1.95)]
    elif lod == 1: [f.rect(-2, 2, T + .1, T + .7, 2.1, t) for f, A_, B_ in sides(m, 2, 2)]
    lod < 2 and m.poly([(-2, T + .5, 2), (-2, T + .5, -2), (2, T + .5, -2), (2, T + .5, 2)], *tone(t, .6)); roof(m, 4.2, 3.9, T + .52, 3.3, lod, 1.95, TILE, WB, rg=1.75, og=.5, lift=.5, sp=.36, rs=.8, drop=.5)
    lod < 2 and m.box((0, T - .25, 0), (2.0, .16, .16), *t); lod < 2 and m.cyl((0, T - .3, 0), (0, T - .75, 0), .05, .05, 5, *IRON); B_ = BRONZE; b = 2.05 # the bell, 1.5 m across, 2.2 m high
    lathe(m, (0, b, 0), [(.60, .04), (.76, 0), (.78, .10), (.70, .20), (.69, .62), (.71, .66), (.71, .74), (.68, .78), (.65, 1.30), (.66, 1.34), (.66, 1.40), (.62, 1.44), (.56, 1.78), (.40, 1.96), (0, 2.02)] if lod == 0 else [(.76, 0), (.69, .5), (.65, 1.3), (.54, 1.8), (0, 2.02)][::4 if lod == 2 else 1], (24, 10, 4)[lod], B_)
    if lod == 2: return m
    if lod == 0:
        for q in (-1, 1): m.cyl((q * .16, b + 1.95, 0), (0, b + 2.32, 0), .07, .06, 6, *B_)
        for i in range(4):
            a = i * PI / 2 + PI / 4; f = Fr(m, 0, 0, a, b); f.box(0, .98, .665, .045, .33, .03, B_, 'b')
            for r in range(3):
                for c in range(3): f2 = Fr(m, 0, 0, a + .45 + c * .23, b); f2.cyl((0, 1.48 + r * .10, .60 - r * .012), (0, 1.48 + r * .10, .70 - r * .02), .035, .025, 5, B_)
        for z in (.70, -.70): Fr(m).cyl((0, b + .50, z * .97), (0, b + .50, z * 1.06), .13, .10, 10, B_)
    m.cyl((-3.0, b + .5, 0), (-.95, b + .5, 0), .12, .12, (10, 6, 4)[lod], *PALE)
    if lod < 2: [m.cyl((x, b + .6, 0), (x, T - .1, 0), .02, .02, 4, *ROPE) for x in (-2.6, -1.4)]; m.cyl((-2.0, b + .4, 0), (-2.0, b - .6, 0), .025, .025, 4, *ROPE)
    return m
def shrinemain(lod): # vermilion shrine with green tiles: hall, porch with undulating gable, wings with end pavilions
    m = M(); cz = -6.6; w, d, y = 5.4, 3.9, 1.35; ov = 2.6; C = GREENTILE; podium(m, 7.4, 5.6, .85, ASHLAR, lod, 0, cz); deck(m, w + 1.4, d + 1.4, y, .16, RED, lod, 0, cz); rail(m, w + 1.28, d + 1.28, y, .8, WR, lod, 0, cz, gap=2.2, step=1.6)
    for f, A_, B_ in sides(m, w + .5, d + .5, 0, cz): f.rect(-A_, A_, .8, y - .1, B_, PLASTER); 
    E = storey(m, w, d, y, y + 3.7, ('psdsp', 'rpr', 'prdrp', 'rpr'), WR, lod, 0, cz, cr=.23, glow=26); hh = eavework(m, w, d, y + 3.7, WR, lod, .25, 1, E[0], E[1], 0, cz); drop = .7; Y_ = y + 3.7 + hh + .30 + drop * .24 / ov + .27 - drop; H, _ = roof(m, w + ov, d + ov, Y_, 5.3, lod, ov, C, WR, 0, cz, rg=2.7, og=.7, lift=.65, sp=.42, rs=1.05, drop=drop, ends='shibi'); f = Fr(m, 0, cz); b = d + ov
    dormer(f, 0, b + .55, Y_ - .72, 3.0, 1.45, b - 2.6, lod, 'kara', C, WR, .5)
    for x in (-2.45, 2.45): m.box((x, .85 + 2.35, cz + b - .25), (.17, 2.35, .17), *RED); lod < 2 and m.box((x, 1.0, cz + b - .25), (.24, .16, .24), *BLACK)
    m.box((0, 5.02, cz + b - .25), (3.0, .20, .14), *RED); m.box((0, 5.42, cz + b - .25), (.5, .22, .10), *RED); lod < 2 and [m.box((s * 2.95, 5.02, cz + b - .25), (.07, .22, .16), *GOLD) for s in (-1, 1)]
    if lod < 2: rope(m, [(-2.2 + i * .55, 4.75 - .28 * math.sin(PI * i / 8), cz + b - .02) for i in range(9)], lambda u: .05 + .11 * math.sin(PI * u), max(1, lod)); lod == 0 and [shide(f, x, 4.45, b + .05, 1.4) for x in (-1.2, 0, 1.2)]
    steps(f, 2.0, .85, 5.65, 6.75, 5, ROCK, lod); steps(Fr(m, 0, cz, 0, .85), 2.0, .5, d + 1.4, d + 2.1, 3, RED, lod, cheek=None); m.box((0, 1.70, cz + d + .95), (.85, .32, .34), *DARK)
    LEAN[0] = lod == 2
    for s in (-1, 1): # wings
        c = s * 10.3; podium(m, 3.0, 2.2, .55, ASHLAR, lod, c, cz - .6); storey(m, 2.95, 1.7, .55, 3.35, ('rsr', 'r', 'rrr', 'r'), WR, lod, c, cz - .6, cr=.16, glow=22)
        [f_.rect(-A_, A_, 3.35, 3.75, B_ - .02, PLASTER) for f_, A_, B_ in sides(m, 2.95, 1.7, c, cz - .6)]
        q = M(); roof(q, 3.35, 3.0, 3.70, 1.9, lod, 1.3, C, WR, gable=True, sp=.42, rs=.7, drop=.33, fill='boards'); m.add(q, (s * 10.05, 0, cz - .6)); g = s * 14.0; podium(m, 1.75, 2.9, .75, ASHLAR, lod, g, cz - .2)
        E = storey(m, 1.35, 2.2, .75, 4.35, ('s', 'rs', 'r', 'rs'), WR, lod, g, cz - .2, cr=.18, glow=26); hh = eavework(m, 1.35, 2.2, 4.35, WR, lod, .19, 0, E[0], E[1], g, cz - .2); q = M(); roof(q, 3.55, 2.7, 4.35 + hh + .30 + .27 - .36, 2.7, lod, 1.35, C, WR, rg=1.35, og=.4, lift=.45, sp=.38, rs=.7, drop=.36, ends='oni'); m.add(q, (g, 0, cz - .2), PI / 2)
        lamp(f, s * 3.6, 3.4, d + 1.1, 1.2, lod, GOLD); lamp(f, s * 10.3, 2.3, 1.6, .8, lod, GOLD)
    LEAN[0] = False; return m
def shrinesmall(lod): # roadside shrine: a little house on fieldstones
    m = M(); cz = -1.35; r = random.Random(3); m.box((0, -1.0, cz), (1.15, 1.42, 1.05), *ROCK, 0, 'd'); m.box((0, .47, cz), (1.0, .08, .9), *ROCK) if lod < 2 else None; y = .52; w = .62; d = .50; t = WB
    if lod == 0: [m.box((-1.2 + (i % 6) * .48, .12 + r.uniform(-.05, .05), cz + (1.08 if i < 6 else .5)), (.22, .16 + r.uniform(0, .06), .13), *ROCK, r.uniform(-.2, .2)) for i in range(6)]
    for sx in (-1, 1) if lod < 2 else ():
        for sz in (-1, 1): m.box((sx * w, y + .65, cz + sz * d), (.055, .70, .055), *BROWN, 0, 'ud')
        m.box((sx * w * .92, .95, cz + .98), (.045, .50, .045), *BROWN, 0, 'ud')
    for k, (f, A_, B_) in enumerate(sides(m, w, d, 0, cz)): (f.rect(-A_, A_, y + .25, y + 1.3, B_ - .02, ('SIDING', (.27, .17, .105), 2)) if k else f.poly([(-A_, y + .25, B_ - .05), (A_, y + .25, B_ - .05), (A_, y + 1.15, B_ - .05), (-A_, y + 1.15, B_ - .05)], shoji(26), [(0, 0), (1.24, 0), (1.24, .9), (0, .9)])); lod < 2 and f.box(0, y + 1.2, B_, A_ + .1, .06, .04, BROWN, 'b')
    if lod < 2: m.box((0, y + .22, cz + .12), (w + .25, .035, d + .30), *BROWN); m.box((0, 1.42, cz + .98), (.78, .05, .05), *BROWN)
    q = M(); roof(q, 1.28, 1.12, 1.68, .82, lod, .58, dict(COPPER, ta=.07, tb=.06), WB, gable=True, sp=.16, rs=.42, drop=.12, ends='chigi', fill='boards', tiers=1); m.add(q, (0, .02, cz + .08))
    if lod == 0:
        rope(m, [(-.6 + i * .15, 1.36 - .10 * math.sin(PI * i / 8), cz + 1.05) for i in range(9)], lambda u: .018 + .035 * math.sin(PI * u), 1); f = Fr(m, 0, cz); [shide(f, x, 1.27, 1.08, .55) for x in (-.36, 0, .36)]; m.box((0, .66, cz + .95), (.26, .11, .12), *DARK)
        for s in (-1, 1): m.cyl((s * .42, .55, cz + .86), (s * .42, .74, cz + .86), .035, .05, 8, *PAPER); m.cyl((s * .42, .72, cz + .86), (s * .42, .98, cz + .86), .07, .02, 5, *GREENBAR)
    return m
def stage(lod): # hall on a mountain edge; its dance stage stands on tall timber posts. y = 0 is the ground at the back, the posts in front reach down 13 m
    m = M(); t = WB; Y_ = .75; X = (-8.4, -5.04, -1.68, 1.68, 5.04, 8.4); Z = ((-1.0, -13.5), (-3.9, -13.5), (-6.8, -11.5), (-9.7, -7.5)); n = (10, 5, 4)[lod]; r = random.Random(9)
    for z, low in Z:
        for x in X:
            if lod == 2 and z < -4: continue
            m.cyl((x, low, z), (x, Y_ - .5, z), .30, .26, n, *tone(BROWN, r.uniform(.8, 1.1)), False)
            if lod < 2 and z > -4: m.box((x, low + .8, z), (.55, .5, .55), *ROCK)
    h = Y_ - 2.4
    while h > -13: # tie beams through the posts
        for i, (z, low) in enumerate(Z):
            if h > low + .5 and (lod < 2 or i == 0): m.box((0, h, z), (9.0, .17, .10), *BROWN)
        if lod < 2 or h < 0: L = 4 if h > -7 else 3 if h > -11 else 2; [m.box((x, h - .32, (-.4 + Z[L - 1][0] - .5) / 2), (.10, .15, (Z[L - 1][0] - .1) / -2), *BROWN) for x in (X if lod < 2 else (X[0], X[-1]))]
        h -= 2.55
    for z in ((-1.0, -3.9, -6.8, -9.7) if lod < 2 else (-1.0,)): m.box((0, Y_ - .42, z), (9.3, .20, .17), *BROWN)
    if lod == 0: [m.box((x * .88, Y_ - .20, -5.3), (.09, .11, 5.1), *BROWN, 0, 'u') for x in range(-10, 11)]
    m.box((0, Y_ - .05, -11.0), (9.45, .06, 11.0), *PALE); cz = -14.8; m.box((0, -1.0, -16.4), (9.2, 1.68, 5.4), *CASTLE, 0, 'd')
    q = M(); rail(q, 9.3, 5.5, 0, .95, t, lod, skip=(2,), step=1.68); m.add(q, (0, Y_, -5.65)); w, d = 7.4, 4.3
    E = storey(m, w, d, Y_, Y_ + 4.0, ('sssss', 'psp', 'ppdpp', 'psp'), t, lod, 0, cz, cr=.23, glow=26); hh = eavework(m, w, d, Y_ + 4.0, t, lod, .25, 1, E[0], E[1], 0, cz); ov = 2.7; drop = .7; B_ = BARKROOF; te = B_['ta'] + B_['tb']; E_ = Y_ + 4.0 + hh + .3 + drop * .24 / ov + te - drop; H, _ = roof(m, w + ov, d + ov, E_, 5.9, lod, ov, B_, t, 0, cz, rg=2.9, og=.8, lift=.6, sp=.42, rs=1.0, drop=drop)
    f = Fr(m, 0, cz); b = d + ov; pent(f, -5.4, 5.4, b - .9, b + 2.6, E_ + H(.9) - .02, E_ - .95, B_, t, lod); pz = cz + b + 1.9
    for x in (-4.8, -1.6, 1.6, 4.8): m.cyl((x, Y_, pz), (x, E_ - 1.35, pz), .20, .18, n, *BROWN, False)
    m.box((0, E_ - 1.45, pz), (5.4, .17, .13), *BROWN)
    for x in (-3.2, 0, 3.2): lamp(f, x, 3.5, b + 1.9, 1.3, lod, IRON)
    return m
def cloister(lod): # corridor piece, 6 m along x; the closed side with barred windows is at the back
    m = M(); L = 3.0; d = 1.75; y = .45; f = Fr(m); g = Fr(m, rot=PI)
    for q in (f, g): q.rect(-L, L, -2.5, y - .0, 2.15, ASHLAR)
    f.flat(-L, L, -2.15, 2.15, y, PAVE); T = 3.55
    for s in (-1, 1): e = Fr(m, rot=s * PI / 2); e.rect(-2.15, 2.15, -2.5, y, L - .012, ASHLAR)
    for x in (-1.5, 1.5):
        for z in (-d, d): m.cyl((x, y, z), (x, T, z), .17, .16, (12, 6, 3)[lod], *RED, False); lod < 2 and m.cyl((x, y - .02, z), (x, y + .12, z), .27, .22, (10, 6)[lod], *ROCK)
        lod < 2 and m.box((x, T - .05, 0), (.11, .16, 1.9), *RED); lod == 0 and m.box((x, T + .35, 0), (.09, .28, .09), *RED)
        if lod == 0: [bracket(q, x, d, T - .05, .17, 0, WR) for q in (f, g)]
    for q in (f, g) if lod < 2 else (): q.box(0, T - .28, d, L, .13, .09, RED, 'lr'); q.box(0, T + .27, d, L, .10, .10, RED, 'lr')
    for q, b in ((g, d - .05), (f, -d - .05 + .10)): # wall seen from outside and from the walk
        q.rect(-L, L, y, T + .3, b, PLASTER); lod < 2 and q.box(0, y + .12, b + .04, L, .12, .05, RED, 'blr'); lod < 2 and q.box(0, y + .85, b + .04, L, .08, .05, RED, 'blr')
        for x in (-2.25, -.75, .75, 2.25):
            q.rect(x - .55, x + .55, 1.45, 2.95, b + .015, DIM if lod == 0 else tone(GREENBAR, .8))
            if lod == 0: [q.box(x - .55 + (i + .5) * .1375, 2.2, b + .035, .030, .75, .022, GREENBAR, 'bud') for i in range(8)]; [q.box(x, z, b + .04, .62, .05, .04, RED, 'b') for z in (1.42, 2.98)]
    tiled(m, L, 2.95, 3.75, 1.65, lod, TILE, .26, ('SIDING', (.44, .13, .07), 2), .05, .7)
    if lod == 0:
        for q in (f, g):
            for i in range(15): x = -L + (i + .5) * .4; q.poly([(x - .045, 3.52, 2.85), (x - .045, 3.60, 1.6), (x + .045, 3.60, 1.6), (x + .045, 3.52, 2.85)], RED); [q.poly([(x + s * .045, 3.52, 2.85), (x + s * .045, 3.60, 1.6), (x + s * .045, 3.68, 1.6), (x + s * .045, 3.64, 2.85)], RED, flip=s < 0) for s in (-1, 1)]; q.rect(x - .045, x + .045, 3.52, 3.64, 2.85, WR['tip'])
    lamp(f, 0, 2.55, 0, .85, lod, GOLD); return m

# ---------------------------------------------------------------- torii
def torii(m, H, S, r, lod, red=RED, cap=BLACK, foot=BLACK, low=0, plaque=True, cx=0, cz=0, straight=False, rot=0, seg=None): # H: height of the top beam's upper edge in the middle, S: distance of the posts, r: their radius
    f = Fr(m, cx, cz, rot); n = seg or (20, 8, 4)[lod]; k = H / 16; lean = .032 * H; h = H - (1.55 if lod < 2 else .7) * k; hs = S / 2
    for s in (-1, 1):
        f.cyl((s * (hs + lean * (1 - low / H) * .5), low, 0), (s * (hs - lean * .5), h, 0), r, r * .86, n, red, False)
        if foot and lod < 2: x = lambda y: s * (hs + lean * .5 - lean * y / h); f.cyl((x(-.3), -.3, 0), (x(1.5 * k), 1.5 * k, 0), r * 1.13, r * 1.10, n, foot); red is not RED or f.cyl((x(h - .35 * k), h - .35 * k, 0), (x(h), h, 0), r * 1.12, r * 1.12, n, foot if cap else red)
        if foot is None and lod < 2: f.cyl((s * (hs + lean * .5), -.3, 0), (s * (hs + lean * .5), .22 * k + .06, 0), r * 1.6, r * 1.35, n, red)
    y = H - 4.35 * k; f.box(0, y, 0, hs + 1.55 * k, .50 * k, r * .52, red, 'lr' if lod == 2 else '') # tie beam
    if lod == 0: [f.box(s * (hs - lean * .25 + q * (r + .12 * k)), y + .62 * k, 0, .17 * k, .12 * k, r * .62, red) for s in (-1, 1) for q in (-1, 1)]
    if plaque and lod < 2: f.box(0, H - 2.7 * k, 0, .55 * k, 1.2 * k, r * .30, red); f.box(0, H - 2.65 * k, r * .30 + .10 * k, .75 * k, 1.05 * k, .08 * k, BLACK if red is RED else tone(ROCK, 1)); red is RED and f.box(0, H - 2.65 * k, r * .30 + .19 * k, .58 * k, .88 * k, .02 * k, GOLD, 'b')
    N = (14, 4 if seg else 5, 3)[lod]; up = 0 if straight else 1.15 * k; L = hs + 3.0 * k
    for y0, y1, l0, l1, dp, t in ((H - 1.55 * k, H - .72 * k, L * .955, L * .975, r * .80, red), (H - .72 * k, H - .02 * k, L * .98, L * 1.03, r * 1.05, red))[0 if lod < 2 else 1:] + (((H - .02 * k, H + .30 * k, L * 1.035, L * 1.055, r * 1.32, cap),) if cap else ()):
        g = lambda u: up * abs(u) ** 2.6; P = [u / N * 2 - 1 for u in range(N + 1)] if lod < 2 else [-1, -.6, .6, 1]
        for a, b in zip(P, P[1:]):
            for q in (f, Fr(m, cx, cz, rot + PI)): q.poly([(a * l0, y0 + g(a), dp), (b * l0, y0 + g(b), dp), (b * l1, y1 + g(b), dp), (a * l1, y1 + g(a), dp)], t)
            lod < 2 and f.poly([(a * l0, y0 + g(a), -dp), (b * l0, y0 + g(b), -dp), (b * l0, y0 + g(b), dp), (a * l0, y0 + g(a), dp)], t); f.poly([(a * l1, y1 + g(a), dp), (b * l1, y1 + g(b), dp), (b * l1, y1 + g(b), -dp), (a * l1, y1 + g(a), -dp)], t)
        for s in (-1, 1) if lod < 2 else (): f.poly([(s * l0, y0 + up, dp), (s * l0, y0 + up, -dp), (s * l1, y1 + up, -dp), (s * l1, y1 + up, dp)], t, flip=s < 0)
def toriibig(lod): m = M(); torii(m, 15.6, 13.4, .80, lod); lod < 2 and [m.cyl((s * 6.95, -2.5, 0), (s * 6.95, .28, 0), 1.45, 1.30, (24, 10)[lod], *ROCK) for s in (-1, 1)]; return m
def toriimid(lod): m = M(); torii(m, 6.6, 5.0, .27, lod); lod < 2 and [m.cyl((s * 2.6, -1.5, 0), (s * 2.6, .12, 0), .55, .48, (16, 8)[lod], *ROCK) for s in (-1, 1)]; return m
def toriistone(lod):
    m = M(); torii(m, 5.2, 3.9, .24, lod, ROCK, None, None)
    if lod < 2: rope(m, [(-1.65 + i * .33, 3.62 - .22 * math.sin(PI * i / 10), .20) for i in range(0, 11, 1 if lod == 0 else 2)], lambda u: .03 + .07 * math.sin(PI * u), lod); lod == 0 and [shide(Fr(m), x, 3.33, .24, 1.0) for x in (-.9, 0, .9)]
    return m
def toriirow(lod): # six gates in 6 m along z; the next piece stands 6 m further
    m = M(); r = random.Random(17)
    for i in range(6): h = 3.0 + r.uniform(-.06, .06); torii(m, h, 2.30, .115 + r.uniform(-.008, .012), lod, cz=-2.5 + i, cx=r.uniform(-.02, .02), plaque=False, seg=(12, 4, 3)[lod], rot=r.uniform(-.008, .008))
    if lod < 2: m.box((0, -.55, 0), (1.05, .575, 2.995), *PAVE, 0, 'd')
    return m
def toriisea(lod): # four-legged gate standing in the water; y = 0 is the water
    m = M(); H = 14.6; k = H / 16; torii(m, H, 10.8, .78, lod, low=-6, foot=None if False else ('WOOD', (.055, .060, .050), 0))
    for s in (-1, 1):
        for z in (-1, 1): m.cyl((s * 5.66, -6, z * 3.0), (s * 5.5, 6.2, z * 2.55), .42, .36, (14, 6, 4)[lod], *RED, False); m.box((s * 5.5, 6.3, z * 2.55), (.85, .16, .62), *BLACK); lod < 2 and m.box((s * 5.5, 6.12, z * 2.55), (.62, .10, .45), *RED); lod < 2 and m.cyl((s * 5.665, -.6, z * 3.0), (s * 5.64, 1.1, z * 2.95), .455, .445, (14, 6)[lod], 'WOOD', (.055, .060, .050))
        for y in (1.9, 4.7): m.box((s * 5.62, y, 0), (.14, .24, 3.35), *RED)
    return m

# ---------------------------------------------------------------- small things
def lantern(lod): # big stone lantern, 4.3 m
    m = M(); t = ROCK; n = (6, 6, 4)[lod]; S = lambda P, k=n, sm=False, ph=0: lathe(m, (0, 0, 0), P, k, t, sm, ph=ph)
    if lod == 2: S([(.95, -.3), (.85, .5), (.26, .6), (.26, 2.2), (.7, 2.4), (.45, 2.6), (.45, 3.2), (.95, 3.25), (.15, 3.8), (0, 4.3)]); return m
    m.box((0, -.6, 0), (1.15, .75, 1.15), *t); S([(.92, .15), (.92, .34), (.80, .42), (.80, .50), (.58, .66), (.40, .74)]); S([(.30, .70), (.27, .95), (.27, 1.30), (.33, 1.36), (.33, 1.46), (.27, 1.52), (.27, 2.02), (.32, 2.12)] if lod == 0 else [(.30, .70), (.27, 2.1)], (14, 5)[lod], True); S([(.34, 2.08), (.66, 2.30), (.74, 2.36), (.74, 2.48), (.62, 2.52), (0, 2.52)])
    for i in range(6): a = i * PI / 3; m.box((math.sin(a) * .44, 2.84, math.cos(a) * .44), (.06, .34, .06), *t, a, 'ud' if lod == 0 else 'udb')
    lathe(m, (0, 0, 0), [(.385, 2.5), (.385, 3.16)], 6, shoji(46, (1, .82, .55)), False); S([(0, 3.10), (.50, 3.10), (1.02, 3.16), (1.05, 3.28), (.55, 3.52), (.24, 3.74), (.20, 3.78), (0, 3.78)]); S([(.18, 3.74), (.30, 3.86), (.16, 3.93), (.27, 4.06), (.20, 4.22), (0, 4.42)], (10, 4)[lod], True)
    if lod == 0:
        for i in range(6): a = i * PI / 3; f = Fr(m, 0, 0, a); f.cyl((0, 3.20, .93), (0, 3.40, 1.13), .10, .085, 6, t); f.cyl((-.09, 3.44, 1.08), (.09, 3.44, 1.08), .10, .10, 8, t); f.box(0, 2.20, .60, .12, .07, .05, t, turn=0)
    return m
def lanternrow(lod): # vermilion wooden lantern for rows along steps and paths, 2.1 m
    m = M(); m.box((0, -.2, 0), (.19, .32, .19), *ROCK); m.box((0, .75, 0), (.055, .70, .055), *RED, 0, 'ud'); f = Fr(m); y = 1.42
    if lod < 2: m.box((0, .17, 0), (.075, .06, .075), *BLACK); m.box((0, y - .03, 0), (.21, .03, .21), *RED); [m.box((x * .16, y + .22, z * .16), (.018, .22, .018), *RED, 0, 'ud') for x in (-1, 1) for z in (-1, 1)]
    m.box((0, y + .22, 0), (.145, .22, .145), *shoji(40, (1, .85, .60)), 0, 'ud'); lathe(m, (0, y + .43, 0), [(.0, 0), (.36, 0), (.37, .045), (.16, .15), (0, .23)] if lod == 0 else [(.36, 0), (0, .23)], 4, RED if lod == 9 else BLACK, False, ph=PI / 4)
    if lod == 0: [m.box((0, y - .10 - i * .03, 0), (.14 - i * .035, .02, .14 - i * .035), *RED) for i in range(2)]; [f_.box(0, y + .22, .15, .15, .010, .008, RED, 'b') for f_, a, b in sides(m, 1, 1)]; m.box((0, y + .69, 0), (.035, .05, .035), *BLACK)
    return m
def lion(op): # a seated guardian lion-dog, looking along +z, 1.05 m
    P = [('e', (0, .30, -.20), (.21, .25, .25)), ('e', (0, .48, -.03), (.18, .27, .20), 0), ('e', (0, .60, .07), (.175, .19, .16)), ('e', (0, .82, .14), (.155, .145, .16)), ('e', (0, .765, .28), (.095, .055, .10)), ('e', (0, .845, .28), (.10, .050, .10)), ('e', (0, .90, .36), (.035, .03, .03)), ('e', (0, .74 if not op else .715, .27), (.075, .03, .085))]
    for s in (-1, 1):
        P += [('c', (s * .125, .50, .12), (s * .125, .08, .20), .068, .055), ('e', (s * .125, .045, .25), (.072, .05, .105)), ('e', (s * .19, .22, -.14), (.10, .20, .20)), ('e', (s * .20, .05, .04), (.075, .05, .14)), ('e', (s * .145, .91, .06), (.045, .085, .03), s * .5), ('e', (s * .062, .885, .262), (.034, .028, .03)), ('c', (s * .13, .955, .20), (s * .05, .935, .285), .022, .028)]
        for y, z, r in ((.86, .02, .062), (.74, .03, .068), (.62, .02, .066), (.79, .10, .055), (.67, .115, .058), (.52, -.02, .055)): P.append(('e', (s * (.155 if z < .08 else .165), y, z), (r, r, r)))
    for y, z, r in ((.94, 0, .07), (.86, -.05, .08), (.75, -.08, .08), (.63, -.12, .07), (.30, -.44, .09), (.44, -.47, .10), (.60, -.46, .085), (.73, -.42, .05)): P.append(('e', (0, y, z), (r * 1.15, r, r * .9)))
    for s in (-1, 1): P += [('e', (s * .09, .42, -.45), (.06, .08, .05)), ('e', (s * .085, .57, -.45), (.055, .08, .05))]
    return P
def komainu(lod): # the pair flanks a path; 4.8 m between the middles
    m = M(); N = (930, 95, 24)[lod]
    for s in (-1, 1):
        m.box((s * 2.4, -.2, 0), (.62, .42, .80), *ROCK); m.box((s * 2.4, .65, 0), (.42, .48, .60), *ROCK, 0, 'd'); lod < 2 and m.box((s * 2.4, 1.20, 0), (.50, .09, .68), *ROCK); vs, fs = sculpt(f'lion{s}', lion(s < 0), .019, N, 2); rot = -s * .45; c, q = math.cos(rot), math.sin(rot); k = 1.18
        m.mesh([(s * 2.4 + (x * c + z * q) * k, 1.27 + y * k, (-x * q + z * c) * k) for x, y, z in vs], fs, *ROCK)
    return m
def stairs(lod): # 20 steps, 6 m wide, rises 3 m over 6 m: the next piece goes 6 m back and 3 m up
    m = M(); n = 20; r = random.Random(2); f = Fr(m)
    if lod == 2: m.poly([(-3, 0, 3), (3, 0, 3), (3, 3, -3), (-3, 3, -3)], *PAVE); [f.poly([(s * 3, -2.5, 3), (s * 3, -2.5, -3), (s * 3, 3, -3), (s * 3, 0, 3)], CASTLE, [(3, -2.5), (-3, -2.5), (-3, 3), (3, 0)], flip=s < 0) for s in (-1, 1)]; return m
    for i in range(n):
        z = 3 - i * .3; y = i * .15; nose = .035 if lod == 0 else 0
        if lod: f.rect(-2.6, 2.6, y, y + .15, z, ROCK); f.flat(-2.6, 2.6, z - .3, z, y + .15, ROCK); continue
        x = -2.6
        while x < 2.59: L = r.uniform(.8, 1.5); L = 2.6 - x if 2.6 - x - L < .5 else L; e = r.uniform(-.008, .008); m.box((x + L / 2, y + .04 + e, z - .17 + nose), (L / 2 - .006, .11, .20), *ROCK, r.uniform(-.004, .004), 'bd'); x += L
    m.poly([(-2.6, -.12, 3.0), (2.6, -.12, 3.0), (2.6, 2.88, -3.0), (-2.6, 2.88, -3.0)], *ROCK) if lod == 0 else None
    for s in (-1, 1):
        X = s * 2.8; Q = [(3, -2.5), (3, .30), (-3, 3.30), (-3, .5)]; [f.poly([(X + z * .2, q[1], q[0]) for q in Q], ('ROCK', (.5, .5, .5), 0), [(q[0], q[1]) for q in Q], flip=z < 0) for z in (-1, 1)]; f.poly([(X - .2, .30, 3), (X + .2, .30, 3), (X + .2, 3.30, -3), (X - .2, 3.30, -3)], ROCK)
        for z in (3, -3): Fr(m, X, 0, 0 if z > 0 else PI).rect(-.2, .2, -2.5 if z > 0 else .5, .30 if z > 0 else 3.30, 2.988, ROCK)
    for z in (2.25, .75, -.75, -2.25): y = (3 - z) / 2; m.cyl((0, y, z), (0, y + 1.0, z), .026, .026, (8, 4)[lod], *IRON) # hand rail in the middle
    m.cyl((0, .97, 3), (0, 3.97, -3), .028, .028, (8, 4)[lod], *IRON, 0, False); lod == 0 and m.cyl((0, .55, 3), (0, 3.55, -3), .018, .018, 6, *IRON, 0, False); return m
def temizuya(lod): # water pavilion
    m = M(); podium(m, 2.35, 1.75, .16, ASHLAR, lod, low=-1.5); t = WB; T = 2.95; n = (8, 5, 3)[lod]
    for sx in (-1, 1):
        for sz in (-1, 1): m.cyl((sx * 1.85, .16, sz * 1.25), (sx * 1.72, T, sz * 1.14), .105, .09, n, *BROWN, False); lod < 2 and m.box((sx * 1.85, .2, sz * 1.25), (.17, .10, .17), *ROCK)
    for f, A_, B_ in sides(m, 1.72, 1.14) if lod < 2 else (): f.box(0, T - .30, B_, A_ + .32, .085, .05, BROWN); f.box(0, T - .02, B_, A_ + .30, .10, .08, BROWN)
    q = M(); roof(q, 2.75, 2.15, T + .30, 1.45, lod, 1.0, dict(COPPER, ta=.09, tb=.08), WB, rg=.95, og=.3, lift=.28, sp=.27 if lod == 0 else 0, rs=.5, drop=.25, tiers=1, fill='boards'); m.add(q)
    B_ = [(-1.05, -.52), (1.05, -.52), (1.05, .52), (-1.05, .52)]; m.box((0, .44, 0), (1.12, .30, .58), *ROCK, 0, 'ud'); lod < 2 and [f.box(0, .75, z - .06, a, .05, .08, ROCK) for f, a, z in ((Fr(m), 1.14, .58), (Fr(m, rot=PI), 1.14, .58), (Fr(m, rot=PI / 2), .5, 1.12), (Fr(m, rot=-PI / 2), .5, 1.12))]; m.poly([(-1.02, .735, .48), (1.02, .735, .48), (1.02, .735, -.48), (-1.02, .735, -.48)], 'WATER')
    if lod < 2: m.cyl((-.75, .2, -.68), (-.75, 1.22, -.68), .055, .055, n, 'WOOD', (.36, .38, .16)); m.cyl((-.75, 1.12, -.74), (-.75, 1.0, -.22), .04, .04, n, 'WOOD', (.36, .38, .16))
    if lod == 0:
        for z in (-.12, .12): m.cyl((-1.05, .83, z), (1.05, .83, z), .018, .018, 5, 'WOOD', (.40, .42, .20))
        for i in range(5): x = -.3 + i * .27; m.cyl((x, .86, .28), (x + .02, .87, -.42), .009, .009, 4, *PALE); m.cyl((x, .84, .30), (x, .92, .30), .04, .042, 7, *PALE)
        [m.box((-1.5 + i * .5, T - .62, 1.18), (.11, .19, .01), *PALE) for i in range(7) if i != 3]; lamp(Fr(m), 0, 2.05, 0, .62, 0, IRON)
    return m
def incense(lod): # bronze incense burner with its own little roof
    m = M(); t = ('KAWARA', (.090, .085, .070), 0); n = (18, 6, 5)[lod]; lathe(m, (0, 0, 0), [(1.30, -.5), (1.30, .16), (1.22, .20), (0, .20)] if lod == 0 else [(1.3, -.1), (1.3, .2), (0, .2)], (8, 8, 5)[lod], ROCK, False)
    for i in range(3 if lod < 2 else 0): a = i * 2 * PI / 3; s, c = math.sin(a), math.cos(a); m.cyl((s * .62, .2, c * .62), (s * .52, .72, c * .52), .10, .17, (8, 3, 3)[lod], *t, False); lod == 0 and m.cyl((s * .64, .2, c * .64), (s * .62, .30, c * .62), .16, .10, 8, *t)
    lathe(m, (0, 0, 0), [(0, .52), (.42, .54), (.70, .70), (.82, .95), (.80, 1.15), (.74, 1.22), (.90, 1.27), (.92, 1.36), (.84, 1.38), (.78, 1.30), (0, 1.24)] if lod == 0 else [(.4, .54), (.82, .95), (.9, 1.36), (0, 1.3)], n, t); lod == 0 and lathe(m, (0, 0, 0), [(.77, 1.24), (.4, 1.31), (0, 1.33)], n, ('CONCRETE', (.40, .38, .36), 0))
    for i in range(4): a = i * PI / 2 + PI / 4; s, c = math.sin(a), math.cos(a); m.cyl((s * .80, 1.32, c * .80), (s * .80, 2.18, c * .80), .045, .04, (8, 3, 3)[lod], *t, False)
    LITE[0] = 1; LEAN[0] = lod > 0; q = M(); roof(q, 1.12, 1.12, 2.24, .66, 2 if lod else 0, .52, dict(COPPER, top=('KAWARA', (.12, .17, .14), 0), ridge=('KAWARA', (.09, .13, .11), 0), ta=.05, tb=.05), dict(WD, raf=t, sof=t, far=t, hafu=t), lift=.20, sp=0, rs=.34, drop=.10); m.add(q); LITE[0] = 0; jewel(m, (0, 2.84, 0), .36, 2 if lod else 0, GOLD)
    if lod == 0:
        r = random.Random(4); [m.cyl((x, 1.28, z), (x + r.uniform(-.02, .02), 1.28 + r.uniform(.14, .26), z), .007, .007, 3, *REDSOF) for x, z in ((r.uniform(-.45, .45), r.uniform(-.45, .45)) for _ in range(22))]
        for s in (-1, 1): m.cyl((s * .84, 1.02, 0), (s * 1.08, 1.12, 0), .05, .05, 6, *t); m.cyl((s * 1.08, 1.08, 0), (s * 1.08, 1.52, 0), .05, .035, 6, *t)
        m.cyl((0, .98, .80), (0, .98, .86), .17, .15, 10, *GOLD)
    return m
def ema(lod): # rack with prayer plaques
    m = M(); r = random.Random(8); L = 1.75
    for x in (-L, 0, L): m.box((x, .9, 0), (.055, 1.25, .055), *BROWN, 0, 'ud'); lod < 2 and m.box((x, -.05, 0), (.13, .14, .13), *ROCK)
    for y in (.62, 1.12, 1.62, 2.02) if lod < 2 else (): m.box((0, y, 0), (L + .08, .035, .03), *BROWN)
    LEAN[0] = lod > 0; q = M(); roof(q, L + .38, .55, 2.20, .34, 2 if lod else 0, .38, dict(TILE if False else COPPER, ta=.05, tb=.05), WB, gable=True, sp=0, rs=.28, drop=.06, a=.85, fill='boards'); m.add(q)
    for f in (Fr(m), Fr(m, rot=PI)):
        for j, y in enumerate((.62, 1.12, 1.62)):
            if lod: f.rect(-L + .1, L - .1, y - .30, y - .02, .06, ('WOOD', (.56, .42, .27), 0)); continue
            for i in range(17):
                if r.random() < .14: continue
                x = -L + .16 + i * .2 + r.uniform(-.015, .015); b = .055 + r.random() * .05; w = .085; a = r.uniform(-.03, .03); P = [(-w, -.19), (w, -.19), (w, -.07), (0, -.02), (-w, -.07)]; f.poly([(x + p[0] - p[1] * a, y + p[1], b) for p in P], ('WOOD', (r.uniform(.52, .68), r.uniform(.40, .50), .28), 0)); k = r.random()
                k < .5 and f.rect(x - .05, x + .05, y - .165, y - .085, b + .006, ('WOOD', ((.55, .06, .04), (.08, .12, .30), (.05, .05, .05))[int(k * 6)], 0))
    if lod == 0: # paper fortunes tied to a line
        for i in range(34): x = -L + .1 + i * .1; m.box((x, 1.98 - r.uniform(.02, .07), .05), (.012, r.uniform(.04, .07), .012), *PAPER, r.uniform(-.5, .5))
    return m
def graves(lod): # family graves, a five-ring stupa and tall wooden slats
    m = M(); r = random.Random(12); t = ROCK; grey = ('CONCRETE', (.20, .20, .205), 0)
    for i in range(8):
        x = -2.55 + (i % 4) * 1.7 + r.uniform(-.08, .08); z = (.95 if i < 4 else -1.05) + r.uniform(-.06, .06); g = r.uniform(.85, 1.15); a = r.uniform(-.04, .04)
        if i == 5: # stupa of five rings: cube, ball, roof, bowl, jewel
            if lod: lathe(m, (x, -.1, z), [(.6, 0), (.4, 1.6), (0, 2.6)] if lod == 2 else [(.60, 0), (.52, .62), (.36, .70), (.38, 1.55), (.54, 1.75), (.16, 2.12), (.21, 2.35), (0, 2.68)], 4, t, False, ph=PI / 4); continue
            m.box((x, .15, z), (.55, .40, .55), *t); m.box((x, .80, z), (.36, .27, .36), *t); lathe(m, (x, 1.05, z), [(.16, 0), (.36, .16), (.38, .34), (.30, .52), (.16, .58)], (14, 5, 4)[lod], t); lathe(m, (x, 1.60, z), [(.18, 0), (.52, .05), (.54, .15), (.14, .42), (0, .42)], 4, t, False, ph=PI / 4); lathe(m, (x, 2.0, z), [(.12, 0), (.23, .12), (.22, .18), (.12, .20), (.20, .34), (.15, .46), (0, .60)][::1 if lod == 0 else 2], (10, 4, 4)[lod], t); continue
        c = grey if r.random() < .6 else t; lod < 2 and m.box((x, -.05, z), (.60, .25, .62), *t, 0, 'd'); lod == 0 and m.box((x, .30, z), (.42, .13, .42), *c, a); m.box((x, .40, z), (.33, .24, .33), *c, a, 'd'); m.box((x, .64 + .42 * g, z), (.165, .42 * g, .165), *c, a, 'd')
        if lod == 0:
            m.box((x, .64 + .86 * g, z), (.13, .03, .13), *c, a); m.box((x, .5, z + .42), (.10, .07, .07), *c); [m.cyl((x + s * .28, .40, z + .46), (x + s * .28, .62, z + .46), .04, .05, 7, *c) for s in (-1, 1)]; k = r.random() < .6
            if k: [m.cyl((x + s * .28, .60, z + .46), (x + s * .30, .86, z + .46), .02, .09, 5, *GREENBAR) for s in (-1, 1)]
            for j in range(r.randint(1, 4)): X = x - .3 + j * .17; h = r.uniform(1.6, 2.1); m.box((X, h / 2, z - .52), (.045, h / 2, .009), 'WOOD', (r.uniform(.35, .55), r.uniform(.28, .40), .24), 0, r.uniform(-.05, .05))
        elif lod == 1: m.box((x, .9, z - .52), (.25, .9, .01), 'WOOD', (.42, .33, .23), 0, 0, 'udlr')
    return m
def bridge(lod): # arched garden bridge along z, 14 m, 3 m wide; ends at y = 0
    m = M(); n = (18, 8, 4)[lod]; H = 1.85; Y_ = lambda z: H * (1 - (z / 7) ** 2) + .02; Z = [7 - 14 * i / n for i in range(n + 1)]; w = 1.5
    for a, b in zip(Z, Z[1:]):
        m.poly([(-w, Y_(a), a), (w, Y_(a), a), (w, Y_(b), b), (-w, Y_(b), b)], *('SIDING', (.36, .22, .14), 2), [(a, 3 - w), (a, 3 + w), (b, 3 + w), (b, 3 - w)]); lod < 2 and m.poly([(-w, Y_(b) - .16, b), (w, Y_(b) - .16, b), (w, Y_(a) - .16, a), (-w, Y_(a) - .16, a)], *RED)
        for s in (-1, 1): f = Fr(m, 0, 0, s * PI / 2); f.poly([(-s * a, Y_(a) - .34, w + .08), (-s * b, Y_(b) - .34, w + .08), (-s * b, Y_(b) + .10, w + .08), (-s * a, Y_(a) + .10, w + .08)], RED, flip=s < 0); lod < 2 and [f.poly([(-s * a, Y_(a) + .10, w + .08), (-s * b, Y_(b) + .10, w + .08), (-s * b, Y_(b) + .10, w - .10), (-s * a, Y_(a) + .10, w - .10)], RED, flip=s < 0), f.poly([(-s * a, Y_(a), w - .10), (-s * b, Y_(b), w - .10), (-s * b, Y_(b) + .10, w - .10), (-s * a, Y_(a) + .10, w - .10)], RED, flip=s > 0), f.poly([(-s * a, Y_(a) - .34, w + .08), (-s * b, Y_(b) - .34, w + .08), (-s * b, Y_(b) - .34, w - .2), (-s * a, Y_(a) - .34, w - .2)], RED, flip=s > 0), f.poly([(-s * a, Y_(a) - .34, w - .2), (-s * b, Y_(b) - .34, w - .2), (-s * b, Y_(b) - .10, w - .2), (-s * a, Y_(a) - .10, w - .2)], RED, flip=s > 0)]
    for s in (-1, 1):
        x = s * w
        for h, r, k in ((.98, .055, 6), (.66, .035, 4), (.30, .035, 4)): lod < 2 and m.tube([(x, Y_(z) + h, z) for z in Z[::1 if lod == 0 else 2]], r, k if lod == 0 else 3, *RED) if h != .30 or lod == 0 else None
        if lod == 2: f = Fr(m, 0, 0, s * PI / 2); [f.poly([(-s * a, Y_(a) + .5, w), (-s * b, Y_(b) + .5, w), (-s * b, Y_(b) + 1, w), (-s * a, Y_(a) + 1, w)], RED, flip=(s < 0) ^ q) for a, b in zip(Z, Z[1:]) for q in (0, 1)]
        for i in range(9):
            z = 6.85 - i * 13.7 / 8; big = i in (0, 2, 4, 6, 8)
            if lod == 2 or lod == 1 and not big: continue
            h = 1.16 if big else .92; r = .095 if big else .055; m.cyl((x, Y_(z) - .30, z), (x, Y_(z) + h, z), r, r, (10, 5)[lod], *RED, 1 if False else big)
            if big: lathe(m, (x, Y_(z) + h, z), [(.105, 0), (.105, .05), (.06, .07), (.055, .10), (.105, .17), (.095, .24), (.0, .36)] if lod == 0 else [(.10, 0), (.10, .2), (0, .36)], (10, 5)[lod], GOLD)
    for z in (-3.4, 3.4): # trestles in the water
        for x in (-1.15, 1.15): m.cyl((x * 1.12, -3, z), (x, Y_(z) - .2, z), .17, .16, (12, 6, 3)[lod], *RED, False)
        lod < 2 and m.box((0, Y_(z) - .45, z), (1.75, .13, .13), *RED); lod < 2 and m.box((0, .10, z), (1.55, .09, .07), *RED)
    for z in (-1, 1) if lod < 2 else (): m.box((0, -.72, z * 7.0), (1.85, .72, .35), *ROCK)
    return m
def buddhaparts():
    P = [('e', (0, 1.05, .45), (4.2, 1.05, 2.6)), ('e', (0, 3.6, -.55), (2.15, 2.6, 1.5)), ('e', (0, 2.7, -.05), (2.05, 1.4, 1.55)), ('e', (0, 5.15, -.35), (2.25, 1.35, 1.32)), ('c', (-2.05, 5.75, -.6), (2.05, 5.75, -.6), .92, .92), ('c', (0, 6.3, -.45), (0, 7.5, -.10), .86, .74), ('e', (0, 1.9, -1.2), (3.0, 1.8, 1.6))]
    P += [('c', (-3.35, 1.10, 1.35), (1.3, 1.25, 2.65), .92, .58), ('c', (3.35, 1.05, 1.35), (-1.2, .82, 2.75), .92, .55), ('e', (0, 2.18, 2.10), (1.10, .26, .62)), ('e', (.12, 2.42, 2.18), (.95, .20, .52)), ('e', (0, 1.7, 1.6), (1.6, .8, 1.2))]
    P += [('e', (0, 8.72, .02), (1.22, 1.50, 1.30)), ('e', (0, 8.05, .22), (.98, .84, .98)), ('e', (0, 9.32, -.14), (1.36, 1.10, 1.40)), ('e', (0, 10.42, -.28), (.72, .60, .72)), ('c', (0, 9.02, 1.30), (0, 8.48, 1.50), .09, .17), ('e', (0, 8.44, 1.36), (.25, .11, .18)), ('e', (0, 8.10, 1.20), (.36, .075, .16)), ('e', (0, 7.93, 1.17), (.28, .085, .16)), ('e', (0, 7.52, .96), (.40, .28, .28)), ('e', (0, 9.42, 1.28), (.09, .09, .08))]
    for s in (-1, 1):
        P += [('e', (s * 3.15, 1.12, .95), (1.35, 1.02, 1.55)), ('c', (s * 2.62, 5.5, -.55), (s * 3.10, 3.35, -.05), .88, .80), ('c', (s * 3.05, 3.15, .05), (s * 1.15, 2.35, 1.75), .78, .46), ('e', (s * 2.9, 2.35, .55), (.95, 1.15, 1.15)), ('c', (s * .55, 2.55, 2.45), (s * .08, 2.98, 2.42), .13, .11), ('e', (s * 1.29, 8.45, -.12), (.16, .52, .28)), ('e', (s * 1.27, 7.78, -.06), (.14, .36, .18)), ('e', (s * .92, 8.15, .72), (.42, .50, .50))]
        P += [('c', (s * .16, 9.06, 1.30), (s * .52, 9.15, 1.20), .055, .06), ('c', (s * .52, 9.15, 1.20), (s * .92, 8.98, .92), .06, .045), ('e', (s * .50, 8.80, 1.14), (.34, .14, .17)), ('c', (s * .20, 8.70, 1.30), (s * .52, 8.66, 1.28), .030, .035), ('c', (s * .52, 8.66, 1.28), (s * .82, 8.73, 1.06), .035, .030)]
    def fold(pts, r): return [('c', a, b, r, r) for a, b in zip(pts, pts[1:])]
    for i in range(4): u = i * .42; P += fold([(-1.9 + u * .3, 6.35 - u * .9, .18 - i * .03 + .08 * i), (-1.5 + u * .2, 5.0 - u * .7, 1.02 + .02 * i), (-.4, 3.75 - u * .8, 1.52 + .03 * i), (1.0, 3.25 - u * .7, 1.42 + .04 * i), (2.1, 3.3 - u * .6, .95)], .11)
    P += fold([(1.65, 6.4, .10), (1.35, 5.2, 1.0), (.55, 4.1, 1.30), (-.3, 3.75, 1.42)], .13)
    for s in (-1, 1):
        for i in range(4): P += fold([(s * 3.45, 5.3 - i * .62, -.55 + i * .10), (s * (3.55 + i * .06), 4.75 - i * .60, .10 + i * .06), (s * 3.05, 4.35 - i * .55, .72 + i * .05)], .10)
        for i in range(5): P += fold([(s * (1.3 + i * .55), 1.72 - i * .05, 2.35 - i * .26), (s * (1.7 + i * .55), 1.0, 2.88 - i * .28), (s * (1.75 + i * .52), .35, 2.95 - i * .28)], .095)
    return P
def buddha(lod): # seated bronze Buddha, 11 m on a pedestal of 2 m
    m = M(); b = 1.95; vs, fs = sculpt('buddha', buddhaparts(), .062, (17000, 3300, 420)[lod], 3); vs = [(x, y + b if y > .02 else b, z) for x, y, z in vs]; m.mesh(vs, fs, *PATINA)
    m.box((0, -.95, .2), (6.4, 1.55, 5.4), *ASHLAR, 0, 'd'); lod < 2 and m.box((0, .66, .2), (6.6, .10, 5.6), *ROCK); S = lambda P, n, t, sm: lathe(m, (0, 0, .45), P, n, t, sm, 1, .72); S([(5.35, .60), (5.35, 1.0), (4.9, 1.10), (4.75, 1.25)], (28, 12, 8)[lod], ASHLAR, False); S([(4.6, 1.2), (4.95, 1.75), (4.75, 1.96), (0, 1.97)], (28, 12, 8)[lod], PATINA, False)
    if lod < 2: # lotus petals
        N = (26, 13)[lod]
        for i in range(N):
            a = 2 * PI * i / N; s, c = math.sin(a), math.cos(a); f = Fr(m, s * 4.86, .45 + c * 4.86 * .72, math.atan2(s * .72, c)); w = .56 * 26 / N * (.72 + .28 * abs(c)); P = [(-w * .55, 1.16, .02), (w * .55, 1.16, .02), (w, 1.52, .22), (w * .55, 1.86, .24), (0, 2.04, .16), (-w * .55, 1.86, .24), (-w, 1.52, .22)]; [f.poly([(0, 1.5, .36), P[j], P[(j + 1) % 7]], PATINA, None, True) for j in range(7)]
    if lod == 0: # snail curls of the hair
        for i in range(260):
            u = (i + .5) / 260; y = 1 - u * 1.28; r = math.sqrt(max(0, 1 - y * y)); a = i * 2.39996; d = V(math.sin(a) * r, y, math.cos(a) * r)
            if d.z > .1 and y < .30 + .10 * d.z or y < -.15: continue
            c = V(0, 9.32, -.14); p = c + V(d.x * 1.36, d.y * 1.10, d.z * 1.40)
            if (p.x / .72) ** 2 + ((p.y - 10.42) / .6) ** 2 + ((p.z + .28) / .72) ** 2 < 1.02: continue
            m.cyl((p.x - d.x * .04, p.y - d.y * .04 + b, p.z - d.z * .04), (p.x + d.x * .10, p.y + d.y * .10 + b, p.z + d.z * .10), .115, .035, 5, *PATINA)
        for i in range(44):
            u = (i + .5) / 44; y = 1 - u * 1.0; r = math.sqrt(max(0, 1 - y * y)); a = i * 2.39996; d = V(math.sin(a) * r, y, math.cos(a) * r); p = V(d.x * .72, 10.42 + d.y * .60, -.28 + d.z * .72); m.cyl((p.x, p.y + b - .03, p.z), (p.x + d.x * .10, p.y + d.y * .10 + b, p.z + d.z * .10), .11, .035, 5, *PATINA)
    m.box((0, .98, 6.35), (.95, .10, .40), *ROCK); lod < 2 and m.box((0, .78, 6.35), (.7, .12, .3), *ROCK); [m.cyl((s * 2.4, .7, 5.35), (s * 2.4, 1.75, 5.35), .20, .28, (10, 6, 4)[lod], *BRONZE) for s in (-1, 1)]; m.box((0, .33, 6.35), (1.2, .36, .62), *ROCK); steps(Fr(m, 0, .2), 2.2, .6, 5.45, 6.6, 4, ROCK, lod) if False else None
    return m
def rockradius(a, h): # outline of the sacred rock at angle a, height share h
    s = 1.0 + .16 * math.sin(a * 2 + 1.1 + h * 1.3) + .09 * math.sin(a * 3 - h * 4 + .4) + .06 * math.sin(a * 5 + h * 7) + .035 * math.sin(a * 9 - h * 11 + 2); return 2.15 * s * (max(0, 1 - h ** 2.6) ** .62 + .02) * (1.06 - .10 * math.sin(h * 9 + a))
def sacredrock(lod):
    m = M(); n, k = ((30, 17), (11, 6), (7, 4))[lod]; HR = 4.7; P = lambda a, h: (math.sin(a) * rockradius(a, h) + h * .35, h * HR - .15, math.cos(a) * rockradius(a, h) * .85); vs = []; fs = []
    for j in range(k + 1): h = (j / k) ** .9; h = -.25 if j == 0 else h; vs += [P(2 * PI * i / n, max(0, h)) if h >= 0 else (lambda q: (q[0] * 1.03, -.8, q[2] * 1.03))(P(2 * PI * i / n, 0)) for i in range(n)]
    for j in range(k): fs += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    m.mesh(vs, fs + [[k * n + i for i in range(n)]], *ROCK)
    if lod < 2:
        N = (20, 7)[lod]; h = .52; R_ = lambda a, o=.13: (lambda q: (q[0] + math.sin(a) * o, q[1] - .10 * math.cos(a), q[2] + math.cos(a) * o))(P(a, h)); L = [R_(2 * PI * i / N) for i in range(N + 1)]; rope(m, L, lambda u: .155, lod)
        for i, a in enumerate((-.95, -.32, .32, .95, 2.2, PI, 4.1)): q = R_(a, .28); lod == 0 and shide(Fr(m, q[0], q[2], a, q[1] - .12), 0, 0, .03, 2.0); lod == 0 and i < 4 and m.cyl((R_(a + .3, .20)[0], R_(a + .3)[1] - .1, R_(a + .3, .20)[2]), (R_(a + .3, .26)[0], R_(a + .3)[1] - .75, R_(a + .3, .26)[2]), .045, .12, 7, *ROPE)
    for s, x, z, g in ((1, -2.5, 1.3, .55), (2, 2.35, 1.0, .42), (3, 1.7, -1.9, .6)): lathe(m, (x, -.2, z), [(g * 1.15, 0), (g * 1.05, g * .6), (g * .6, g * 1.05), (0, g * 1.15)], (9, 6, 4)[lod], ROCK, True, 1, .8, s)
    return m

# ---------------------------------------------------------------- what the world builder gets
warm = (900, 560, 270); model('tppagoda3', pagoda3, 'temple', 6.8, 6.8, 25, far=FAR, centre=True, boxes=[(0, 0, 6.7, 6.7, -2.5, 5.8), (0, 0, 3.6, 3.6, 5.8, 19), (0, 7.4, 1.9, .7, -1, .7)], lights=[(9, .4, 9, *warm, 60, .5, .60, -.42, .8, -.42), (-9, .4, 9, *warm, 60, .5, .60, .42, .8, -.42), (0, .4, -11, *warm, 60, .5, .60, 0, .8, .55), (0, 3.4, 6.2, *LAMP, 14, .3)], tags='pagoda,red,landmark,free')
model('tppagoda5', pagoda5, 'temple', 5.7, 5.7, 46, far=FAR, centre=True, boxes=[(0, 0, 5.4, 5.4, -2.5, 1.15), (0, 0, 3.6, 3.6, 1.15, 34)], lights=[(sx * 10, .4, sz * 10, 1700, 1050, 520, 60, .5, .62, -sx * .30, .90, -sz * .30) for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1))], tags='pagoda,dark,landmark,free')
cool = (2600, 2150, 1500); model('tpkeep', lean(keep), 'temple', 19.2, 17.4, 50, far=FAR, centre=True, boxes=[(0, 0, 17.6, 15.8, -2.5, 3), (0, 0, 15, 13.2, 3, 7), (0, 0, 13, 11.2, 7, 45)], lights=[(sx * 26, .5, sz * 24, *cool, 60, .8, .62, -sx * .50, .72, -sz * .48) for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1))], tags='castle,keep,landmark,free')
model('tpturret', lean(turret), 'temple', 8.4, 7.8, 21.5, far=FAR, centre=True, boxes=[(0, 0, 7.6, 7.0, -2.5, 2), (0, 0, 5.8, 5.2, 2, 19)], lights=[(9, .5, 12, 900, 740, 500, 45, .5, .62, -.42, .75, -.5), (-9, .5, 12, 900, 740, 500, 45, .5, .62, .42, .75, -.5)], tags='castle,turret,corner')
model('tpcastlegate', lean(castlegate), 'temple', 9.2, 4.4, 15, far=FAR, centre=True, boxes=[(6.4, 0, 3.3, 4.0, -2.5, 5.5), (-6.4, 0, 3.3, 4.0, -2.5, 5.5), (0, 0, 9, 3.8, 5.05, 13)], lights=[(2.5, 4.3, 3.9, *LAMP, 14, .3), (-2.5, 4.3, 3.9, *LAMP, 14, .3), (8, .4, 9, 420, 330, 210, 35, .5, .6, -.3, .7, -.65), (-8, .4, 9, 420, 330, 210, 35, .5, .6, .3, .7, -.65)], tags='castle,gate,drivable')
model('tpcastlewall', capwall, 'temple', 6, .95, 3.4, centre=True, boxes=[(0, 0, 6, .46, -2.5, 3.2)], tags='castle,wall,piece')
model('tprampart', rampart, 'temple', 6, 2.8, 8, far=(110, 600, 4000), centre=True, boxes=[(0, -.7, 6, 2.1, -2.5, 1.6), (0, -1.6, 6, 1.2, 1.6, 8)], tags='castle,rampart,piece')
model('tphall', hall, 'temple', 15, 12.6, 21, far=FAR, boxes=[(0, -13.4, 14.7, 11.1, -2.5, 1.0), (0, -13.4, 12.6, 9, 1, 14), (0, -1.7, 4.2, .4, 1, 6)], lights=[(0, 4.0, -.9, 26, 13, 5, 18, .4), (-9, 4.9, -2.6, *LAMP, 14, .3), (9, 4.9, -2.6, *LAMP, 14, .3)], tags='temple,hall,main')
model('tphallsmall', lean(hallsmall), 'temple', 6.5, 6.6, 13, boxes=[(0, -6.9, 6.3, 6.3, -2.5, .6), (0, -6.9, 4.9, 4.9, .6, 9)], lights=[(0, 3.6, -1.0, *LAMP, 14, .3)], tags='temple,hall,small')
model('tpsanmon', sanmon, 'temple', 10.2, 4.8, 19, far=FAR, centre=True, boxes=[(6.3, 0, 3.5, 4.0, -2.5, 5.5), (-6.3, 0, 3.5, 4.0, -2.5, 5.5), (0, 0, 9, 3.6, 5.05, 16)], lights=[(5.6, 3.6, 5.2, *LAMP, 14, .3), (-5.6, 3.6, 5.2, *LAMP, 14, .3), (9, .4, 10, 520, 330, 170, 40, .5, .6, -.35, .7, -.6), (-9, .4, 10, 520, 330, 170, 40, .5, .6, .35, .7, -.6)], tags='temple,gate,drivable')
model('tpbelltower', lean(belltower), 'temple', 3.7, 3.7, 9.7, centre=True, boxes=[(0, 0, 3.65, 3.65, -2.5, 1.35), (0, 0, 2.5, 2.5, 1.35, 8)], lights=[(1.4, 4.4, 1.6, 9, 5.5, 2.6, 10, .3)], tags='temple,bell,small')
model('tpshrine', shrinemain, 'temple', 15.2, 6.4, 14, far=FAR, boxes=[(0, -6.6, 7.4, 5.7, -2.5, 1), (0, -6.6, 5.7, 4.2, 1, 11), (11.4, -7, 4.3, 2.8, -2.5, 5), (-11.4, -7, 4.3, 2.8, -2.5, 5)], lights=[(0, 4.0, -.9, *LAMP, 16, .3), (-3.6, 3.7, -1.9, *LAMP, 12, .3), (3.6, 3.7, -1.9, *LAMP, 12, .3)], tags='shrine,hall,main,red')
model('tpshrinesmall', lean(shrinesmall), 'temple', 1.2, 1.25, 2.9, boxes=[(0, -1.35, 1.1, 1.0, -1, 2.4)], lights=[(0, 1.35, .1, 5, 2.9, 1.2, 8, .15)], tags='shrine,small,roadside')
model('tpstage', stage, 'temple', 9.5, 10.8, 13.5, far=FAR, boxes=[(0, -11, 9.4, 11, -13, .75), (0, -14.8, 7.7, 4.6, .75, 11)], lights=[(-3.2, 3.8, -5.4, *LAMP, 14, .3), (3.2, 3.8, -5.4, *LAMP, 14, .3), (-7, -11, 3.5, 420, 260, 125, 35, .5, .6, .3, .85, -.35), (7, -11, 3.5, 420, 260, 125, 35, .5, .6, -.3, .85, -.35)], tags='shrine,mountain,stage')
model('tpcloister', lean(cloister), 'temple', 3, 2.95, 5.7, centre=True, boxes=[(0, 0, 3, 2.15, -2.5, .45), (0, -1.75, 3, .2, .45, 3.8), (-1.5, 1.75, .2, .2, .45, 3.6), (1.5, 1.75, .2, .2, .45, 3.6)], lights=[(0, 2.75, .45, 8, 4.8, 2.1, 9, .25)], tags='temple,corridor,piece')
post = lambda x, r, h, y=-1: [(s * x, 0, r, r, y, h) for s in (-1, 1)]
model('tptoriibig', toriibig, 'temple', 10, 1.5, 17, far=(140, 700, 6000), centre=True, boxes=post(6.95, 1.0, 14) + [(0, 0, 9, .5, 11, 17)], lights=[(s * 6.9, .5, 3.6, 620, 400, 210, 40, .5, .7, 0, .95, -.28) for s in (-1, 1)], tags='torii,shrine,gate,big,red,drivable')
model('tptoriimid', toriimid, 'temple', 4, .55, 7.2, centre=True, boxes=post(2.6, .35, 6), tags='torii,shrine,gate,red,drivable')
model('tptoriistone', toriistone, 'temple', 3.1, .45, 5.7, centre=True, boxes=post(2.0, .32, 5), tags='torii,shrine,gate,stone')
model('tptoriirow', toriirow, 'temple', 1.9, 3, 3.25, lods=2, far=(60, 420), centre=True, boxes=[(s * 1.2, 0, .15, 3, -1, 2.9) for s in (-1, 1)], tags='torii,shrine,tunnel,piece,red')
model('tplanternbig', lantern, 'temple', 1.15, 1.15, 4.4, centre=True, boxes=[(0, 0, 1.0, 1.0, -1, 4)], lights=[(0, 2.86, .95, 9, 5.2, 2.2, 11, .3)], tags='lantern,stone', bevel=.012)
model('tplanternrow', lanternrow, 'temple', .37, .37, 2.15, centre=True, boxes=[(0, 0, .2, .2, -.5, 2.1)], lights=[(0, 1.6, .42, 6, 3.4, 1.4, 9, .2)], tags='lantern,red,row', bevel=.006, breaks=7)
model('tpkomainu', komainu, 'temple', 3.05, .8, 2.6, centre=True, boxes=[(s * 2.4, 0, .6, .8, -.6, 2.4) for s in (-1, 1)], tags='shrine,statue,pair')
model('tpstairs', stairs, 'temple', 3, 3, 3, centre=True, boxes=[(0, 3 - .75 - i * 1.5, 3, .75, -2.5, .75 * (i + .5)) for i in range(4)], tags='stairs,stone,piece')
model('tptemizuya', lean(temizuya), 'temple', 2.4, 1.8, 5, centre=True, boxes=[(0, 0, 1.15, .6, -1, .85)] + [(sx * 1.8, sz * 1.2, .15, .15, 0, 3) for sx in (-1, 1) for sz in (-1, 1)], lights=[(0, 2.1, .5, 6, 3.6, 1.6, 9, .2)], tags='shrine,water,small')
model('tpincense', lean(incense), 'temple', 1.3, 1.3, 3.3, centre=True, boxes=[(0, 0, 1.1, 1.1, -.5, 2.9)], tags='temple,small,bronze')
model('tpema', lean(ema), 'temple', 2.1, .5, 2.6, centre=True, boxes=[(0, 0, 1.85, .15, -.2, 2.3)], tags='shrine,small,wood')
model('tpgraves', graves, 'temple', 3.3, 1.8, 2.6, centre=True, boxes=[(0, .95, 3.2, .5, -.3, 1.5), (0, -1.05, 3.2, .5, -.3, 1.6)], tags='temple,graves,stone')
model('tptoriisea', toriisea, 'temple', 8.6, 3.6, 16, far=(140, 700, 6000), centre=True, boxes=[(s * 5.6, 0, .9, 3.4, -6, 6.4) for s in (-1, 1)], lights=[(s * 5.6, .8, 7.5, 560, 360, 190, 40, .5, .62, 0, .72, -.69) for s in (-1, 1)], tags='torii,shrine,water,big,red')
model('tpbridge', bridge, 'temple', 1.85, 7.35, 3.3, centre=True, boxes=[(0, 0, 1.5, 2.5, 1.0, 1.7), (0, 4.6, 1.5, 2.1, -.5, .8), (0, -4.6, 1.5, 2.1, -.5, .8), (1.5, 0, .1, 6.9, 0, 2.2), (-1.5, 0, .1, 6.9, 0, 2.2)], tags='garden,bridge,red')
model('tpbuddha', buddha, 'temple', 6.6, 6.2, 13.1, far=FAR, centre=True, boxes=[(0, .2, 6.5, 5.5, -2.5, 1.9), (0, .2, 4.4, 3, 1.9, 4.5), (0, -.4, 3.2, 1.8, 4.5, 12.8)], lights=[(6.5, .5, 10, 520, 400, 250, 40, .5, .6, -.42, .5, -.75), (-6.5, .5, 10, 520, 400, 250, 40, .5, .6, .42, .5, -.75)], tags='temple,statue,landmark,free')
model('tpsacredrock', sacredrock, 'temple', 2.7, 2.3, 4.7, centre=True, boxes=[(0, 0, 2.0, 1.7, -.8, 4)], tags='shrine,rock')
done()
