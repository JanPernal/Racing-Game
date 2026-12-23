# Traditional houses, shops, farms and inns, with the things that stand around them. Rules: docs/assets.md
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from make_assets import Vector
from math import sin, cos, pi, hypot
FAR = (55, 260, 4000)
# timber: smoked dark, brown, weathered silver, red ochre stain, fresh cypress
DK, BR, OLD, BEN, LT = (.085, .056, .041), (.19, .12, .077), (.25, .215, .18), (.21, .062, .036), (.42, .29, .18)
WH, CR, OC, GY = (.84, .83, .78), (.76, .69, .54), (.62, .47, .28), (.56, .55, .51) # plaster: white, cream, ochre clay, grey
T1, T2, T3, T4 = (.150, .160, .178), (.090, .096, .106), (.215, .228, .250), (.155, .125, .105) # tiles: grey, black, silver, brown
IND, CHA, RED, KON = (.035, .060, .150), (.23, .13, .065), (.55, .045, .030), (.76, .72, .62) # cloth: indigo, tea, red, raw linen
STRAW, SOOT = (.55, .44, .25), (.020, .018, .016)

# ------------------------------------------------------------ frames, sweeps, small helpers
def fr(side, p): # a wall seen from outside: (a to the right, y up, d towards the viewer) -> the model's axes. a is x, -z, -x, z for f, r, b, l
    return {'f': lambda a, y, d=0: (a, y, p + d), 'b': lambda a, y, d=0: (-a, y, p - d), 'r': lambda a, y, d=0: (p + d, y, -a), 'l': lambda a, y, d=0: (p - d, y, a)}[side]
def bx(m, P, a0, a1, y0, y1, d0, d1, mat='WOOD', col=DK, par=0, skip='b'): # box on a wall; skip leaves out faces: f b u d l r
    q = [P(a, y, d) for a in (a0, a1) for y in (y0, y1) for d in (d0, d1)]; F = {'f': (1, 5, 7, 3), 'l': (0, 1, 3, 2), 'r': (5, 4, 6, 7), 'u': (3, 7, 6, 2), 'd': (0, 4, 5, 1), 'b': (4, 0, 2, 6)}
    m.mesh(q, [F[k] for k in F if k not in skip], mat, col, par, False)
def qd(m, P, a0, a1, y0, y1, d, mat, col=(1, 1, 1), par=0, uv=None): # upright rectangle, uv in metres from its lower left corner; uv='c': one point, for paper without a lattice
    w, h = a1 - a0, y1 - y0; u = [(.15, .15)] * 4 if uv == 'c' else [(0, y0), (w, y0), (w, y1), (0, y1)] if uv == 'y' else uv or [(0, 0), (w, 0), (w, h), (0, h)]
    m.poly([P(a0, y0, d), P(a1, y0, d), P(a1, y1, d), P(a0, y1, d)], mat, col, par, u)
def sweep(m, pts, prof, mat, col, par=0, caps='se'): # moves an outline (s to the right of the way, y up; from the left foot over the top to the right foot) along points
    pts = [Vector(p) for p in pts]; R0 = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d.y = 0; r = d.normalized().cross(V(0, 1, 0)); R0.append([p + r * s + V(0, y, 0) for s, y in prof])
    for a, b in zip(R0, R0[1:]):
        for j in range(len(prof) - 1): m.poly([a[j], a[j + 1], b[j + 1], b[j]], mat, col, par)
    closed = prof[0] == prof[-1]; n = len(prof) - closed
    if 's' in caps: m.poly(R0[0][:n][::-1], mat, col, par)
    if 'e' in caps: m.poly(R0[-1][:n], mat, col, par)
def board(w, y0, y1): return [(-w, y0), (-w, y1), (w, y1), (w, y0), (-w, y0)] # closed outline for sweep
def lathe(m, c, rings, n, mat, col, par=0, uv='c', caps=''): # rings (radius, y) from bottom to top around a point
    P = [[V(c[0] + r * cos(2 * pi * k / n), c[1] + y, c[2] - r * sin(2 * pi * k / n)) for k in range(n)] for r, y in rings]
    for a, b in zip(P, P[1:]):
        for k in range(n): j = (k + 1) % n; q = [a[k], a[j], b[j], b[k]]; m.poly(q, mat, col, par, [(.15, .15)] * 4 if uv == 'c' else None, True)
    if 'd' in caps: m.poly(P[0][::-1], mat, col, par, [(.15, .15)] * n if uv == 'c' else None)
    if 'u' in caps: m.poly(P[-1], mat, col, par, [(.15, .15)] * n if uv == 'c' else None)
def both(m, pts, mat, col, par=0): m.poly(pts, mat, col, par); m.poly(pts[::-1], mat, col, par) # thin cloth or leaf seen from both sides
def lin(a, b, n): return [a + (b - a) * k / n for k in range(n + 1)]

# ------------------------------------------------------------ roofs
class Slope:
    """One side of a roof. P: frame at the eave line; t runs from the eave (0) to `run` metres further in (1), a along the eave between lo(t) and hi(t).
    The slope hangs through a little (c), eaves rise towards the corners (up, over Lc metres), old roofs sag in the middle (sag)."""
    def __init__(s, P, run, ye, H, lo, hi, c=.2, up=0, Lc=2.6, sag=0): s.P, s.run, s.ye, s.H, s.lo, s.hi, s.c, s.up, s.Lc, s.sag = P, run, ye, H, lo, hi, c, up, Lc, sag
    def h(s, t): return s.H * ((1 - s.c) * t + s.c * t * t)
    def at(s, a, t, off=0, out=0):
        e = lambda x: max(0, min(1, 1 - x / s.Lc)) ** 2; y = s.ye + s.h(t) + off
        if s.up: y += s.up * (1 - t) ** 2 * (e(a - s.lo(t)) + e(s.hi(t) - a))
        if s.sag: y -= s.sag * sin(pi * max(0, min(1, (a - s.lo(0)) / (s.hi(0) - s.lo(0)))))
        return V(*s.P(a, y, out - s.run * t))
    def sheet(s, m, ts, fs, mat, col, par=0, off=0, under=False, lo=None, hi=None):
        lo, hi = lo or s.lo, hi or s.hi; v = lambda t: hypot(s.run * t, s.h(t)); A_ = lambda f, t: lo(t) + (hi(t) - lo(t)) * f
        for t0, t1 in zip(ts, ts[1:]):
            for f0, f1 in zip(fs, fs[1:]):
                q = [(A_(f0, t0), t0), (A_(f1, t0), t0), (A_(f1, t1), t1), (A_(f0, t1), t1)]
                if abs(q[2][0] - q[3][0]) < .002: q = q[:3]
                p = [s.at(a, t, off) for a, t in q]; uv = [(a, v(t)) for a, t in q]
                m.poly(p[::-1] if under else p, mat, col, par, uv[::-1] if under else uv)
    def eave(s, m, lod, fs, mat, col, thick, wood, tw, raft, caps, inset=.05, under=1.0, double=False):
        w = s.hi(0) - s.lo(0); A_ = [s.lo(0) + w * f for f in fs]; tile = mat == 'KAWARA'; e1 = .07 if tile else thick; ti = inset / s.run; edge = tuple(c * .8 for c in col)
        for a, b in zip(A_, A_[1:]):
            if lod: m.poly([s.at(a, ti, -thick), s.at(b, ti, -thick), s.at(b, 0), s.at(a, 0)], mat, edge); continue
            m.poly([s.at(a, 0 if tile else ti, -e1), s.at(b, 0 if tile else ti, -e1), s.at(b, 0), s.at(a, 0)], mat, edge)
            if tile: m.poly([s.at(a, ti, -thick), s.at(b, ti, -thick), s.at(b, ti, -e1 + .01), s.at(a, ti, -e1 + .01)], 'WOOD', wood); m.poly([s.at(a, 0, -e1), s.at(a, ti, -e1), s.at(b, ti, -e1), s.at(b, 0, -e1)], mat, edge)
        s.sheet(m, [ti, tw] if under < 1 else [ti] + lin(0, 1, 2)[1:], fs if lod == 0 else [0, 1] if not s.up else fs, 'WOOD', wood if raft else tuple(c * 1.3 for c in wood), 0, -thick, True)
        if lod: return
        if raft:
            n = max(2, round(w / raft))
            for lay in range(2 if double else 1):
                for k in range(n):
                    a = s.lo(0) + (k + .5) * w / n; t0, t1 = (.12 if not lay else .55 * tw * s.run) / s.run, tw
                    while t1 > t0 and not s.lo(t1) - .01 <= a <= s.hi(t1) + .01: t1 -= .08 / s.run
                    if t1 > t0 + .1 / s.run: o = -thick - .075 * lay; sweep(m, [s.at(a, t0, o), s.at(a, t1, o)], [(.032, .01), (.032, -.075), (-.032, -.075), (-.032, .01)], 'WOOD', tuple(c * 1.25 for c in wood), 0, 's')
        if caps and tile:
            n = round(w / .27)
            for k in range(n): a = s.lo(0) + (k + .5) * w / n; sweep(m, [s.at(a, 0, .005, .035), s.at(a, min(1, .22 / s.run), .005)], [(-.062, -.03), (-.036, .05), (.036, .05), (.062, -.03)] if w < 9.5 else [(-.062, -.03), (0, .065), (.062, -.03)], 'KAWARA', col, 0, 's')
def ends(up, lod, lo=False): return [0, 1] if lod == 2 or not up else [0, .08, .25, .5, .75, .92, 1] if lod == 0 and lo else [0, .05, .13, .26, .5, .74, .87, .95, 1] if lod == 0 else [0, .16, .84, 1]
def ridge(m, lod, pts, w, h, col, orn=True, mat='KAWARA'): # courses of flat tiles under a round one, with an end tile (onigawara)
    prof = [(-w, -.10), (-w, .09), (-w * .76, .10), (-w * .76, h - .10), (-w * .92, h - .09), (-w * .92, h - .04), (-w * .5, h), (0, h + .05), (w * .5, h), (w * .92, h - .04), (w * .92, h - .09), (w * .76, h - .10), (w * .76, .10), (w, .09), (w, -.10)] if lod == 0 else [(-w, -.10), (-w * .8, h), (w * .8, h), (w, -.10)]
    c = tuple(x * .85 for x in col); sweep(m, pts, prof, mat, c, 0, 'se' if lod < 2 else '')
    if orn and lod == 0:
        for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])): endtile(m, p, q, w * 1.35, h * 1.35, c)
def endtile(m, p, q, w, h, col):
    p = Vector(p); d = p - Vector(q); d.y = 0; d.normalize(); r = V(0, 1, 0).cross(d); o = [(-1, -.35), (1, -.35), (1.15, -.05), (.72, .22), (.80, .62), (.48, .78), (.30, 1.05), (0, .90), (-.30, 1.05), (-.48, .78), (-.80, .62), (-.72, .22), (-1.15, -.05)]
    f = [p + r * (a * w) + V(0, b * h, 0) + d * .09 for a, b in o]; g = [v - d * .13 for v in f]; m.poly(f, 'KAWARA', col); n = len(f)
    for k in range(1, n): j = (k + 1) % n; m.poly([g[k], g[j], f[j], f[k]], 'KAWARA', col)
def roof(m, lod, x0, x1, z0, z1, y, pitch=.5, over=.9, side=None, th=0, col=T1, ax='x', c=.2, up=.22, sag=0, mat='KAWARA', par=1, thick=.15, wood=DK, raft=.36, caps='f', wall=('SIDING', WH, 6), rw=.17, rh=.36, orn=True, go=.45, double=False, rear='b', lo=False):
    """Roof over the walls x0..x1, z0..z1 whose tops are at y. th: how far the ends are hipped: 0 gable (kirizuma), 1 hip (yosemune), between: hip-and-gable (irimoya).
    side: overhang at the gable ends. ax: direction of the ridge. caps: eaves with round tile ends. rear: side with fewer rafters. lo: saves triangles on big or minor roofs (fewer rafters; far away no ridge and soffit). Returns ridge height, gable foot height, distance of the gable from the walls."""
    if ax == 'z':
        t = M(); q = roof(t, lod, -z1, -z0, x0, x1, y, pitch, over, side, th, col, 'x', c, up, sag, mat, par, thick, wood, raft, ''.join({'f': 'l', 'r': 'f', 'b': 'r', 'l': 'b'}[k] for k in caps), wall, rw, rh, orn, go, double, 'r', lo); m.add(t, (0, 0, 0), pi / 2); return q
    side = over if side is None or th else side; X0, X1, Z0, Z1 = x0 - side, x1 + side, z0 - over, z1 + over; run = (Z1 - Z0) / 2; zc = (Z0 + Z1) / 2; H = run * pitch; tw = over / run; up = 0 if lod == 2 else up if th else up * .35
    if th == 1: th = min(1, (X1 - X0) / 2 / run)
    ye = y + thick - H * ((1 - c) * tw + c * tw * tw); mk = lambda s, p, a, b, k: Slope(fr(s, p), run, ye, H, lambda t: a + k * run * t, lambda t: b - k * run * t, c, up, 2.8, sag)
    F, B = mk('f', Z1, X0, X1, 1 if th else 0), mk('b', Z0, -X1, -X0, 1 if th else 0); nt = [3 if lo else 5, 2, 1][lod]; fs = ends(up, lod, lo) if not sag or lod == 2 else lin(0, 1, 6); gable = th < 1; dark = tuple(x * .85 for x in col)
    full = not th and side > .06
    for s, k in ((F, 'f'), (B, 'b')):
        s.sheet(m, lin(0, th or 1, nt), fs, mat, col, par)
        if lod < 2: s.eave(m, lod, fs, mat, col, thick, wood, tw, raft * ((0 if lo else 2) if k in rear else 1), k in caps, .05 if mat != 'THATCH' else .22, 1 if full else .5, double)
    if th:
        for s, k in ((mk('r', X1, -Z1, -Z0, 1), 'r'), (mk('l', X0, Z0, Z1, 1), 'l')):
            s.sheet(m, lin(0, th, nt), fs, mat, col, par)
            if lod < 2: s.eave(m, lod, fs, mat, col, thick, wood, tw, raft * ((0 if lo else 2) if k in rear else 1), k in caps, .05 if mat != 'THATCH' else .22, .5, double)
            for f in (s.lo, s.hi) if lod < 2 else (): # hip ridges
                p = [s.at(f(t), t, .02) for t in lin(0, th, [3 if lo else 4, 1][lod])]
                if mat == 'KAWARA': sweep(m, p, [(-.12, -.08), (-.08, .16), (.08, .16), (.12, -.08)] if lod == 0 else [(-.12, -.08), (0, .17), (.12, -.08)], mat, dark); lod == 0 and orn and endtile(m, p[0], p[1], .15, .24, dark)
    if lod == 2 and not lo: m.poly([(X0, ye - thick, Z0), (X1, ye - thick, Z0), (X1, ye - thick, Z1), (X0, ye - thick, Z1)], 'WOOD', wood)
    xg0, xg1 = (X0 + run * th - go, X1 - run * th + go) if th else (X0, X1); gx0, gx1 = (X0 + run * th, X1 - run * th) if th else (x0, x1); gy = ye + F.h(th) if th else y
    if gable:
        hi = Slope(fr('f', Z1), run, ye, H, lambda t: xg0, lambda t: xg1, c, 0, 1, sag); hb = Slope(fr('b', Z0), run, ye, H, lambda t: -xg1, lambda t: -xg0, c, 0, 1, sag); ts = lin(th, 1, [4, 2, 1][lod]) if th else lin(0, 1, nt); t0 = th or tw
        if th:
            for s in (hi, hb):
                s.sheet(m, ts, [0, 1], mat, col, par)
                if lod < 2: s.sheet(m, ts, [0, 1], 'WOOD', wood, 0, -.10, True)
        for sd, gx, xe in (('r', gx1, xg1), ('l', gx0, xg0)):
            g = fr(sd, gx); q = lambda s, t: s.at(xe if s is hi else -xe, t); tt = lin(t0, 1, [4, 2, 1][lod]); o = [(q(hi, t)) for t in tt] + [(q(hb, t)) for t in tt[::-1][1:]] # wall inside the gable follows the curve
            p = [V(gx, v.y - thick * .7, v.z) for v in o]
            if not th: p = [V(gx, y - .01, z1)] + p + [V(gx, y - .01, z0)]
            e = [(-v.z if sd == 'r' else v.z, v.y) for v in p]
            if wall: m.poly(p if sd == 'r' else p[::-1], wall[0], wall[1], wall[2], e if sd == 'r' else e[::-1])
            if lod == 2 or abs(xe - gx) < .06 and mat != 'THATCH': continue
            for s in (hi, hb): # verge: barge boards and a row of round tiles, or the cut edge of the thatch
                a = (xe if s is hi else -xe); way = [s.at(a, t) for t in ts]; k = 1 if xe > 0 else -1; inw = V(-.05 * k, 0, 0)
                if mat == 'THATCH':
                    for v, w in zip(way, way[1:]): b = [v - V(0, thick, 0) + inw * 3, w - V(0, thick, 0) + inw * 3, w, v]; m.poly(b if (k > 0) == (s is hi) else b[::-1], mat, dark)
                    continue
                if lod == 0: sweep(m, [v + inw * 1.6 for v in way], [(-.075, -.03), (-.045, .07), (.045, .07), (.075, -.03)], mat, dark)
                sweep(m, [v + inw for v in way], board(.03, -.30, -.01) if lod == 0 else board(.03, -.26, .02)[:-1], 'WOOD', wood)
            if lod == 0 and mat == 'KAWARA': b = fr(sd, xe); zz = -zc if sd == 'r' else zc; yy = ye + H - sag * 0; [bx(m, b, zz - w, zz + w, yy - h, yy - h + .16, 0, .035, 'WOOD', wood) for w, h in ((.17, .30), (.11, .46), (.05, .60))] # pendant under the peak
    r0, r1 = (xg0, xg1) if gable else (X0 + run * th, X1 - run * th); n = [4, 1, 1][lod] if not sag or lod == 2 else 6
    if r1 - r0 > .2 and not (lo and lod == 2):
        pts = [V(x, F.at(x, 1).y + (.07 * abs(2 * k / n - 1) ** 3 if n > 1 else 0), zc) for k, x in enumerate(lin(r0 + .04, r1 - .04, n))]
        if mat == 'KAWARA': ridge(m, lod, pts, rw, rh, col, orn)
        elif mat == 'THATCH': # straw saddle held down by crossed poles
            sweep(m, pts, [(-.75, -.75 * pitch - .05), (-.55, .16), (-.2, .36), (.2, .36), (.55, .16), (.75, -.75 * pitch - .05)] if lod < 2 else [(-.7, -.7 * pitch), (0, .4), (.7, -.7 * pitch)], mat, dark, 0, 'se' if lod < 2 else '')
            if lod == 0:
                nk = max(3, round((r1 - r0) / 1.5))
                for k in range(nk):
                    x = r0 + (k + .5) * (r1 - r0) / nk; yt = pts[0].y
                    for q in (-1, 1): m.cyl((x + q * .06, yt - .85 * pitch - .08, zc - q * .95), (x - q * .06, yt + .78, zc + q * .26), .055, .045, 5, 'WOOD', OLD)
                m.cyl((r0 - .1, yt + .47, zc), (r1 + .1, yt + .47, zc), .07, .07, 6, 'WOOD', OLD)
        else: sweep(m, pts, [(-.2, -.2 * pitch - .02), (-.16, .06), (.16, .06), (.2, -.2 * pitch - .02)], 'WOOD' if mat != 'METAL' else mat, dark)
    return ye + H, gy, gx1
def skirt(m, lod, x0, x1, z0, z1, y, depth=1.1, drop=.42, sides='f', col=T1, side=0, up=.1, thick=.13, wood=DK, raft=.36, caps='f', mat='KAWARA', par=1, c=.12):
    """Lean-to roof around the walls x0..x1, z0..z1 (between the storeys, over a veranda), its upper edge at y; sides that touch are mitred."""
    A0 = {'f': (x0, x1, z1), 'r': (-z1, -z0, x1), 'b': (-x1, -x0, z0), 'l': (z0, z1, x0)}; nx, pv = {'f': 'r', 'r': 'b', 'b': 'l', 'l': 'f'}, {'r': 'f', 'b': 'r', 'l': 'b', 'f': 'l'}
    for s in sides:
        a, b, p = A0[s]; q = p + depth * (1 if s in 'fr' else -1); m0, m1 = pv[s] in sides, nx[s] in sides; lo = (lambda t, a=a: a - depth * (1 - t)) if m0 else (lambda t, a=a: a - side); hi = (lambda t, b=b: b + depth * (1 - t)) if m1 else (lambda t, b=b: b + side)
        S = Slope(fr(s, q), depth, y - drop, drop, lo, hi, c, up if (m0 or m1) and lod < 2 else 0, 1.8); fs = ends(S.up, lod); S.sheet(m, lin(0, 1, [3, 1, 1][lod]), fs, mat, col, par)
        if lod == 2: continue
        S.eave(m, lod, fs, mat, col, thick, wood, 1, raft, s in caps, under=.5); dark = tuple(x * .85 for x in col)
        for e, f in ((m0, S.lo), (m1, S.hi)):
            w = [S.at(f(t), t, .015) for t in lin(0, 1, [3, 1][lod])]
            if e:
                if f is S.hi and mat == 'KAWARA': sweep(m, w, [(-.10, -.08), (-.09, .08), (0, .15), (.09, .08), (.10, -.08)] if lod == 0 else [(-.1, -.08), (0, .14), (.1, -.08)], mat, dark)
                continue
            k = -1 if f is S.lo else 1; P = S.P; aa = f(0); e3 = [P(aa, S.ye + S.h(t) + .02, -depth * t) for t in (0, 1)] + [P(aa, S.ye + drop - thick - .02, -depth), P(aa, S.ye - thick - .02, 0)]; m.poly(e3[::-1] if k > 0 else e3, 'WOOD', wood)
            if lod == 0 and mat == 'KAWARA': sweep(m, [v for v in w], [(-.07, -.03), (-.05, .05), (0, .075), (.05, .05), (.07, -.03)], mat, dark)
        if lod == 0: W = fr(s, p); bx(m, W, a, b, y - .03, y + .10, 0, .12, 'KAWARA' if mat == 'KAWARA' else 'WOOD', dark if mat == 'KAWARA' else wood)
def karahafu(m, lod, x, z0, z1, y, w, h, col, wood=DK): # undulating bath house gable over an entrance; z0 wall, z1 front
    n = [14, 8, 3][lod]; f = lambda k: (x - w + 2 * w * k / n, y + h * (.5 + .5 * cos(pi * abs(2 * k / n - 1) ** .92)) ** 1.15 + .16 * abs(2 * k / n - 1) ** 6); p = [f(k) for k in range(n + 1)]
    for (a, b), (c, d) in zip(p, p[1:]):
        m.poly([(a, b, z1), (c, d, z1), (c, d, z0), (a, b, z0)], 'KAWARA', col, 1, [(z1, a), (z1, c), (z0, c), (z0, a)])
        if lod < 2: m.poly([(a, b - .3, z0), (c, d - .3, z0), (c, d - .3, z1 - .06), (a, b - .3, z1 - .06)], 'WOOD', wood); m.poly([(a, b - .13, z1), (c, d - .13, z1), (c, d, z1), (a, b, z1)], 'KAWARA', tuple(q * .8 for q in col)); m.poly([(a, b - .36, z1 - .05), (c, d - .36, z1 - .05), (c, d - .12, z1 - .05), (a, b - .12, z1 - .05)], 'WOOD', wood)
    for s, (a, b) in ((-1, p[0]), (1, p[-1])) if lod < 2 else (): bx(m, fr('r' if s > 0 else 'l', a), -z1 if s > 0 else z0, -z0 if s > 0 else z1, b - .3, b, -.02, 0, 'WOOD', wood)
    if lod == 0:
        ridge(m, 0, [(x, y + h, z0 + .1), (x, y + h, z1 - .02)], .13, .26, col)
        for k in range(round(2 * w / .27)):
            a = (k + .5) / round(2 * w / .27) * n; i = min(n - 1, int(a)); u = a - i; X, Y = p[i][0] * (1 - u) + p[i + 1][0] * u, p[i][1] * (1 - u) + p[i + 1][1] * u; m.cyl((X, Y, z1 - .2), (X, Y, z1 + .04), .055, .055, 6, 'KAWARA', col)

# ------------------------------------------------------------ writing: a few characters as brush strokes on a 10 x 10 grid
KANJI = {'山': '5,9 5,2|1.5,6 1.5,1.7 8.5,1.7|8.5,6.2 8.5,.9', '川': '2.2,9 2.1,4 1,1|5,8.4 5,2|8.4,9 8.4,.7', '田': '1.5,8.5 1.5,1|1.5,8.3 8.5,8.3 8.5,1|5,8.3 5,1.4|1.5,4.9 8.5,4.9|1.5,1.4 8.5,1.4', '中': '1.6,7 1.6,3|1.6,7 8.4,7 8.4,3|1.6,3.4 8.4,3.4|5,9.5 5,.3', '木': '1,6.8 9,6.8|5,9.5 5,.4|5,6.6 3.4,3.6 .8,1.8|5,6.6 6.8,3.6 9.3,1.9',
    '本': '1,7 9,7|5,9.6 5,.3|5,6.8 3.4,4 .8,2.4|5,6.8 6.8,4 9.3,2.5|3.2,2.3 6.8,2.3', '大': '1,6.4 9,6.4|5,9.4 4.7,5 1,.8|5,6 6.4,3 9.3,.9', '小': '5,9.2 5,.9 3.9,1.6|2.6,6.4 1,2.8|7.4,6.4 9,2.8', '上': '4.8,9.2 4.8,1.2|4.8,5.8 8.2,5.8|.9,1.2 9.2,1.2', '日': '2.4,9 2.4,.8|2.4,8.7 7.6,8.7 7.6,.8|2.4,5 7.6,5|2.4,1.2 7.6,1.2', '月': '2.7,9 2.6,4 1.4,.7|2.7,8.8 7.8,8.8 7.8,.9 6.6,1.3|2.7,6.4 7.8,6.4|2.6,4 7.8,4',
    '米': '1,5.4 9,5.4|5,9.4 5,.4|2.2,8.7 3.7,6.6|7.8,8.7 6.3,6.6|4.8,5.2 1,1.2|5.2,5.2 9.2,1.2', '酒': '1.2,8.8 2.3,7.7|.6,6.2 1.8,5.2|.8,1 2.4,3.9|3.4,8.7 9.4,8.7|4,6.7 4,.7|4,6.5 9,6.5 9,.7|5.7,8.5 5.6,5 4.8,4|7.2,8.5 7.2,4.4 8.5,4.4|4,2.8 9,2.8|4,1 9,1', '茶': '1,8.4 9,8.4|3.4,9.6 3.4,7.4|6.6,9.6 6.6,7.4|5,7.4 3.6,5.6 .7,4.4|5,7.4 6.6,5.6 9.4,4.4|2.6,3.8 7.4,3.8|5,5.4 5,.4|3.4,2.8 2,1.1|6.6,2.8 8.2,1.1',
    '湯': '1.2,8.8 2.3,7.7|.6,6.2 1.8,5.2|.8,1 2.4,3.9|4.2,9.3 4.2,5.8|4.2,9 8.4,9 8.4,5.8|4.2,7.5 8.4,7.5|4.2,6 8.4,6|3,4.8 9.4,4.8|4.6,4.6 3,2.6|4.2,3.6 8.8,3.6 8.2,.9 7.2,1.1|5.9,3.4 4,.9|7.4,3.4 5.8,.7', '土': '2,6 8,6|5,9.2 5,1.3|.8,1.3 9.2,1.3', '井': '1.3,6.8 8.7,6.8|.8,3.4 9.2,3.4|3.6,9.3 3.4,3.6 2,.7|6.6,9.3 6.6,.6', '三': '1.6,8.2 8.4,8.2|2.2,5 7.8,5|.8,1.4 9.2,1.4', '竹': '2.6,9.2 .9,6.3|1.8,7.2 4.6,7.2|3.1,7 3.1,.7|7,9.2 5.4,6.3|6.2,7.2 9.3,7.2|7.7,7 7.7,1 6.7,1.4',
    '松': '.6,6.8 4.6,6.8|2.6,9.4 2.6,.4|2.5,6.4 .6,2.9|2.8,5.8 4.4,4.3|6.4,8.8 4.9,5.2|7.5,8.8 9.5,5.4|7,4.8 5.3,1.4 8.6,1.9|8,3.2 9.3,.8', '石': '.9,8.6 9.1,8.6|4.6,8.4 3.6,5 .7,2.2|3.4,4.9 3.4,.6|3.4,4.7 8.3,4.7 8.3,.6|3.4,1 8.3,1', '吉': '1,7.8 9,7.8|5,9.6 5,5.6|2,5.6 8,5.6|2.4,3.7 2.4,.5|2.4,3.6 7.6,3.6 7.6,.5|2.4,.9 7.6,.9', '屋': '2,9 8.6,9 8.6,7.2|2,7.2 8.6,7.2|2,9 1.9,4 .6,.6|3.2,5.7 9,5.7|5.4,5.6 4.2,4 7.8,4.2|7,4.9 8.4,3.6|3.6,2.6 8.6,2.6|6,3.8 6,.9|2.6,.9 9.5,.9',
    '宿': '5,9.8 5,8.6|1.2,6.9 1.2,8.4 8.9,8.4 8.5,7|3,7.4 .9,4|2.2,5.6 2.2,.4|3.8,6.6 9.3,6.6|6.4,6.5 5.7,5.2|4.4,5 4.4,.4|4.4,4.9 8.7,4.9 8.7,.4|4.4,2.9 8.7,2.9|4.4,.8 8.7,.8', 'の': '5.4,7.6 4.6,4 3,2 1.6,3.2 1.8,5.6 3.6,7.8 6.2,8.1 8.4,6.4 8.6,4 7.4,1.9 5.6,1', 'ゆ': '2.2,8.6 1.7,5.6 2,2.6 3,5.6 5,7.6 7.4,7.2 8.4,5.2 7.4,3.2 5.6,3 4.4,3.8|5.8,9.4 6,5 5.4,2 3.8,.4', 'そ': '2.4,8.8 7,8.8 2.6,6 1,5.3 9,5.9|6.6,5.6 4.4,4.4 4,2.6 5,1.2 7.4,.8', 'ば': '1.6,8.8 1.2,5 1.7,1.2|3.6,6.6 8,6.6|6,8.8 6.1,3 5,1.4 3.6,1.6 3.9,2.9 6,2.8 8.6,1.4|8.2,9.6 8.9,8.4|9.3,9.9 10,8.7'}
def text(m, P, s, a, y, size, d, col=SOOT, down=True, wt=.13): # characters one below the other (down) or side by side, centred on a, top at y
    for i, ch in enumerate(s):
        ox, oy = (a - size / 2, y - (i + 1) * size) if down else (a + (i - len(s) / 2) * size, y - size); w = size * wt * .5
        for st in KANJI[ch].split('|'):
            p = [tuple(float(c) * .092 + .04 for c in q.split(',')) for q in st.split()]; p = [(ox + u * size, oy + v * size) for u, v in p]
            for k, ((a0, b0), (a1, b1)) in enumerate(zip(p, p[1:])):
                l = hypot(a1 - a0, b1 - b0); u, v = (a1 - a0) / l * w, (b1 - b0) / l * w; f = 1 if abs(b1 - b0) > abs(a1 - a0) else .72; g = .55 if k == len(p) - 2 and abs(a1 - a0) > .1 * size and abs(b1 - b0) > .1 * size else f # diagonal strokes run out thin
                m.poly([P(a0 - u * .8 + v * f, b0 - v * .8 - u * f, d), P(a1 + u * .8 + v * g, b1 + v * .8 - u * g, d), P(a1 + u * .8 - v * g, b1 + v * .8 + u * g, d), P(a0 - u * .8 - v * f, b0 - v * .8 + u * f, d)], 'WOOD', col)

# ------------------------------------------------------------ parts of walls (P: frame of the wall)
def body(m, lod, x0, x1, z0, z1, y1, mat='SIDING', col=WH, par=6, base=.35, stone=1, scol=(.50, .49, .46), sides='frbl'): # stone foundation and plain walls
    y0 = -2.5 if lod == 2 else base; A0 = {'f': (x0, x1, z1), 'r': (-z1, -z0, x1), 'b': (-x1, -x0, z0), 'l': (z0, z1, x0)}
    for s in sides:
        a, b, p = A0[s]; P = fr(s, p); qd(m, P, a, b, y0, y1, 0, mat, col, par, 'y')
        if lod < 2: qd(m, P, a - .05, b + .05, -2.5, base, .05, 'STONE', scol, stone); m.poly([P(a - .05, base, .05), P(b + .05, base, .05), P(b, base, 0), P(a, base, 0)], 'STONE', scol, stone)
def boards(m, P, a0, a1, y0, y1, d=.02, col=DK, par=2): qd(m, P, a0, a1, y0, y1, d, 'SIDING', col, par, 'y')
def post(m, lod, P, a, y0, y1, w=.12, d=.05, col=DK):
    if lod == 0: bx(m, P, a - w / 2, a + w / 2, y0, y1, 0, d, 'WOOD', col, 0, 'bud')
    elif lod == 1: qd(m, P, a - w / 2, a + w / 2, y0, y1, d, 'WOOD', col)
def beam(m, lod, P, a0, a1, y, h=.14, d=.055, col=DK):
    if lod == 0: bx(m, P, a0, a1, y - h / 2, y + h / 2, 0, d, 'WOOD', col)
    elif lod == 1: qd(m, P, a0, a1, y - h / 2, y + h / 2, d + .005, 'WOOD', col)
def timber(m, lod, P, a0, a1, y0, y1, posts, rails=(), col=DK, w=.12, d=.05): # visible frame: posts as positions or a number, rails as heights
    for a in (lin(a0 + w / 2, a1 - w / 2, posts) if isinstance(posts, int) else posts): post(m, lod, P, a, y0, y1, w, d, col)
    for y in rails: beam(m, lod, P, a0, a1, y, w, d + .012, col)
def slats(m, lod, P, a0, a1, y0, y1, pitch=.085, w=.028, d0=.03, d1=.07, col=DK, rails=()):
    if lod == 2: return
    n = max(1, round((a1 - a0) / (pitch * (1 if lod == 0 else 3))))
    for k in range(n):
        a = a0 + (k + .5) * (a1 - a0) / n
        if lod == 0: bx(m, P, a - w / 2, a + w / 2, y0, y1, d0, d1, 'WOOD', col, 0, 'bud')
        else: qd(m, P, a - w * 1.5, a + w * 1.5, y0, y1, d1, 'WOOD', col)
    for y in rails: beam(m, lod, P, a0, a1, y, .045, d1 + .012, col)
def paper(m, lod, P, a0, a1, y0, y1, n=2, glow=22, kosh=.0, d=.02, col=DK, tint=(.95, .90, .78)): # shoji screens: n leaves, with a wooden foot panel of height kosh
    w = (a1 - a0) / n; yy = y0 + kosh
    if kosh and lod < 2: boards(m, P, a0, a1, y0, yy, d, col, 2)
    if lod == 2: qd(m, P, a0, a1, y0, y1, max(d, .05), 'SHOJI', tint, glow); return
    qd(m, P, a0, a1, yy, y1, d, 'SHOJI', tint, glow)
    for k in range(n + 1): post(m, lod, P, a0 + k * w, y0, y1, .055, d + .025, col)
    for y in (y0 + .03, y1 - .03) + ((yy,) if kosh else ()): beam(m, lod, P, a0, a1, y, .06, d + .03, col)
def lattice(m, lod, P, a0, a1, y0, y1, pitch=.085, glow=14, d=.02, col=DK, rails=3, back='SHOJI'): # close wooden bars in front of paper or glass
    if back == 'SHOJI': qd(m, P, a0, a1, y0, y1, d if lod < 2 else .05, 'SHOJI', (.90, .82, .66) if lod < 2 else (.45, .40, .32), glow if lod < 2 else round(glow * .6), 'c')
    else: glass(m, 1 if lod < 2 else 2, P, a0, a1, y0, y1, back, d)
    slats(m, lod, P, a0, a1, y0, y1, pitch, .028, d + .012, d + .06, col, lin(y0 + .03, y1 - .03, rails - 1)); lod == 0 and [post(m, 0, P, a, y0, y1, .06, d + .07, col) for a in (a0, a1)]
def glass(m, lod, P, a0, a1, y0, y1, seed=0, d=.02, col=DK, n=0, bars=0, shop=False): # wooden window; n sashes, bars: glazing bars across
    w, h = a1 - a0, y1 - y0; qd(m, P, a0, a1, y0, y1, d if lod < 2 else .05, 'HOUSEWIN', (1, 1, 1), 1 << 20 | seed & 63 if shop else housewin(min(w, 6.2), min(h, 6.2), seed))
    if lod == 0:
        for a in lin(a0, a1, n or 1): post(m, 0, P, a, y0, y1, .06, d + .035, col)
        for y in (y0, y1): beam(m, 0, P, a0 - .05, a1 + .05, y, .07, d + .045, col)
        for y in lin(y0, y1, bars + 1)[1:-1]: beam(m, 0, P, a0, a1, y, .028, d + .02, col)
        for k in range((n or 1) * 2 if bars else 0): post(m, 0, P, a0 + (k + .5) * w / ((n or 1) * 2), y0, y1, .026, d + .018, col)
def cage(m, lod, P, a0, a1, y0, y1, col=WH): # insect-cage window (mushiko-mado): a long slot with thick plastered bars
    qd(m, P, a0, a1, y0, y1, .02, 'SHOJI', (.30, .24, .16), 5, 'c')
    if lod == 2: return
    n = max(3, round((a1 - a0) / (.115 if lod == 0 else .23)))
    for k in range(n): a = a0 + (k + .5) * (a1 - a0) / n; bx(m, P, a - .028, a + .028, y0, y1, .02, .07, 'SIDING', col, 6, 'bud') if lod == 0 else qd(m, P, a - .055, a + .055, y0, y1, .07, 'SIDING', col, 6)
    if lod == 0:
        for q in ((a0 - .09, a1 + .09, y1, y1 + .09), (a0 - .09, a1 + .09, y0 - .09, y0), (a0 - .09, a0, y0, y1), (a1, a1 + .09, y0, y1)): bx(m, P, *q, 0, .09, 'SIDING', col, 6)
def noren(m, lod, P, a0, a1, y, h, d, col=IND, n=3, mark='', mcol=WH, rod=True, seed=1): # split curtain on a pole; mark: one character per strip or 'o' for a ring crest
    r = random.Random(seed); w = (a1 - a0) / n
    if lod == 0 and rod: v = [V(*P(a, y + .03, d)) for a in (a0 - .12, a1 + .12)]; m.cyl(v[0], v[1], .018, .018, 6, 'WOOD', BR)
    for k in range(n):
        x0, x1 = a0 + k * w + .008, a0 + (k + 1) * w - .008; s = r.uniform(-.05, .07) if lod == 0 else 0; ys = [y, y - h * .5, y - h] if lod == 0 else [y, y - h]; ds = [d, d + s * .5, d + s] if lod == 0 else [d, d]
        for i in range(len(ys) - 1): both(m, [P(x0, ys[i + 1], ds[i + 1]), P(x1, ys[i + 1], ds[i + 1]), P(x1, ys[i], ds[i]), P(x0, ys[i], ds[i])], 'SIDING', col, 6)
        if lod == 0 and mark:
            z = min(w * .62, h * .5); Q = lambda a, yy, dd, ds=ds: P(a, yy, ds[0] + (ds[2] - ds[0]) * (y - yy) / h + dd); c = mark[k % len(mark)]; cx, cy = (x0 + x1) / 2, y - h * .5
            if c == 'o': [m.poly([Q(cx + cos(b) * z * q, cy + sin(b) * z * q, .018) for b, q in ((t, .36), (t, .5), (t + pi / 5, .5), (t + pi / 5, .36))], 'SIDING', mcol, 6) for t in [i * pi / 5 for i in range(10)]]; m.poly([Q(cx + cos(i * pi / 2) * z * .2, cy + sin(i * pi / 2) * z * .2, .018) for i in range(4)], 'SIDING', mcol, 6)
            elif c != ' ': text(m, Q, c, cx, cy + z / 2, z, .018, mcol)
def skirting(m, lod, P, a0, a1, h=.85, out=.42, col=(.44, .36, .19)): # inuyarai: bent bamboo against splashes and dogs
    if lod == 2: return
    p = [(h, .06), (h * .78, out * .55), (h * .4, out * .9), (0, out)] if lod == 0 else [(h, .06), (h * .5, out * .85), (0, out)]
    for (y1, d1), (y0, d0) in zip(p, p[1:]):
        if lod == 1: m.poly([P(a0, y0, d0), P(a1, y0, d0), P(a1, y1, d1), P(a0, y1, d1)], 'WOOD', tuple(c * .75 for c in col)); continue
        m.poly([P(a0, y0, d0 - .03), P(a1, y0, d0 - .03), P(a1, y1, d1 - .03), P(a0, y1, d1 - .03)], 'WOOD', (.05, .04, .03)); n = round((a1 - a0) / .062)
        for k in range(n): a = a0 + (k + .5) * (a1 - a0) / n; g = .8 + .35 * ((k * 7) % 5) / 5; m.poly([P(a - .024, y0, d0), P(a + .024, y0, d0), P(a + .024, y1, d1), P(a - .024, y1, d1)], 'WOOD', tuple(c * g for c in col))
    if lod == 0:
        for y, d in p[1:3]: bx(m, P, a0, a1, y - .02, y + .02, d, d + .025, 'WOOD', tuple(c * .8 for c in col))
        for a, k in ((a0, 1), (a1, -1)): q = [P(a, 0, 0)] + [P(a, y, d) for y, d in p[::-1]] + [P(a, h, 0)]; m.poly(q[::-1] if k < 0 else q, 'WOOD', (.10, .08, .05))
def bays(m, lod, P, a, y0, y1, L, col=DK, pw=.13, seed=0): # a front as a row of bays (width, kind, value) with posts between them; y0 floor, y1 underside of the beam
    post(m, lod, P, a + pw / 2, y0, y1, pw, .075, col); start = a
    for k, (w, kind, *v) in enumerate(L):
        v = v[0] if v else None; b0, b1 = a + (pw if k == 0 else pw / 2), a + w - (pw if k == len(L) - 1 else pw / 2); a += w; post(m, lod, P, a - (pw / 2 if k == len(L) - 1 else 0), y0, y1, pw, .075, col); t = min(y1, y0 + 2.02)
        if kind == 'lat': boards(m, P, b0, b1, y0, y0 + .5, .02, col) if lod < 2 else None; lattice(m, lod, P, b0, b1, y0 + .5, y1 - .06, glow=14 if v is None else v, col=col)
        elif kind == 'koshi': lattice(m, lod, P, b0, b1, y0 + .06, y1 - .06, .105, 14 if v is None else v, col=col, rails=4)
        elif kind == 'gkoshi': lattice(m, lod, P, b0, b1, y0 + .3, y1 - .06, .10, col=col, rails=3, back=v or seed + k)
        elif kind == 'door': # two sliding doors with bars and a fanlight
            lattice(m, lod, P, b0, b1, y0 + .55, t, .12, 20 if v is None else v, .02, col, 3); lod < 2 and boards(m, P, b0, b1, y0, y0 + .55, .03, col); post(m, lod, P, (b0 + b1) / 2, y0, t, .07, .085, col); beam(m, lod, P, b0, b1, t + .05, .1, .08, col)
            if y1 - t > .35: paper(m, lod if lod < 2 else 1, P, b0, b1, t + .1, y1, 1, 16, 0, .02, col) if lod < 2 else None
        elif kind == 'shoji': paper(m, lod, P, b0, b1, y0, t if y1 - t > .3 else y1, max(1, round((b1 - b0) / .85)), 22 if v is None else v, .35, .02, col); y1 - t > .3 and lod < 2 and (beam(m, lod, P, b0, b1, t + .05, .1, .06, col), slats(m, lod, P, b0, b1, t + .1, y1, .1, .03, .0, .04, col))
        elif kind == 'glass': lod < 2 and boards(m, P, b0, b1, y0, y0 + .7, .02, col); glass(m, lod, P, b0, b1, y0 + .7, y1 - .08, v or seed + k, col=col, n=max(1, round((b1 - b0) / .9)), bars=2)
        elif kind == 'shop': glass(m, lod, P, b0, b1, y0 + .12, min(y1 - .06, y0 + 2.3), v or seed + k, col=col, n=max(1, round((b1 - b0) / 1.1)), shop=True); lod < 2 and beam(m, lod, P, b0, b1, y0 + .06, .12, .08, col)
        elif kind == 'cage': cage(m, lod, P, b0 + .15, b1 - .15, y0 + .3, y1 - .3, v or WH)
        elif kind == 'bd': boards(m, P, b0, b1, y0, y1, .02 if lod < 2 else .05, v or col)
        elif kind == 'amado': # rain shutters
            boards(m, P, b0, b1, y0, y1, .02 if lod < 2 else .05, v or tuple(c * 1.6 for c in col)); [beam(m, lod, P, b0, b1, y, .05, .035, col) for y in lin(y0 + .1, y1 - .1, 3)]
        elif kind == 'dark': qd(m, P, b0, b1, y0, y1, .02 if lod < 2 else .05, 'WOOD', SOOT)
        elif kind == 'blind': # reed blinds let down in front of the paper
            paper(m, lod, P, b0, b1, y0 + .1, y1 - .06, max(1, round((b1 - b0) / .85)), 24 if v is None else v, 0, .02, col); h = (y1 - y0) * .62
            if lod < 2: bx(m, P, b0 + .03, b1 - .03, y1 - h, y1 - .02, .085, .10, 'SIDING', (.40, .29, .15), 0, 'b')
    return start, a
def railing(m, lod, P, a0, a1, y, h=.75, d=.5, col=DK, step=.13, cross=False): # veranda railing at distance d from the wall
    if lod == 2: return
    for yy, s in ((y + h, .07), (y + h * .72, .04), (y + .08, .05)): bx(m, P, a0, a1, yy - s / 2, yy + s / 2, d - .035, d + .035, 'WOOD', col, 0, 'lr' if lod else '')
    n = max(1, round((a1 - a0) / (step if lod == 0 else 1.1)))
    for k in range(n + 1): a = a0 + (a1 - a0) * k / n; big = lod or k % max(1, round(1.1 / step)) == 0; s = .035 if big else .012; bx(m, P, a - s, a + s, y, y + h + (.06 if big else -.2), d - s, d + s, 'WOOD', col, 0, 'd' if lod == 0 and big else 'dub' if lod == 0 else 'dubb')
def deck(m, lod, P, a0, a1, y=.45, out=1.1, col=BR, step=True): # engawa: veranda boards on short posts over stones
    bx(m, P, a0, a1, y - .10, y, 0, out, 'WOOD', col, 0, 'b' if lod < 2 else 'blrd')
    if lod: return
    for a in lin(a0 + .1, a1 - .1, max(1, round((a1 - a0) / 1.8))): bx(m, P, a - .05, a + .05, -.3, y - .1, out - .16, out - .06, 'WOOD', DK, 0, 'ud'); bx(m, P, a - .14, a + .14, -.3, .06, out - .25, out + .03, 'ROCK', (.5, .5, .48), 0, 'd')
    if step: c = (a0 + a1) / 2; bx(m, P, c - .55, c + .55, -.3, .20, out + .02, out + .45, 'ROCK', (.5, .5, .48), 0, 'd')

# ------------------------------------------------------------ things
def lantern(m, lod, x, y, z, r=.17, h=.44, col=(1, .86, .66), glow=26, cord=.12, mark=''): # paper lantern hanging from (x, y, z)
    y -= cord; n = [9, 5][min(lod, 1)]; R = [(.62, 0), (.93, .18), (1, .5), (.93, .82), (.62, 1)] if lod == 0 else [(.7, 0), (1, .5), (.7, 1)]
    lathe(m, (x, y - h, z), [(a * r, b * h) for a, b in R], n, 'SHOJI', col, glow);
    for b, k in ((y - .005, 1), (y - h - .035, 0)): lathe(m, (x, b, z), [(r * .66, 0), (r * .66, .04)], n if lod == 0 else 5, 'WOOD', SOOT, 0, None, 'ud')
    if lod == 0:
        m.cyl((x, y, z), (x, y + cord, z), .008, .008, 3, 'METAL', SOOT, caps=False)
        if mark: [text(m, (lambda a, yy, d, s=s: fr(s, 0)(a, yy, sqrt0(r * r * .97 - a * a) + d) if s in 'fb' else (0, 0, 0)), mark, 0, h * .5 + len(mark) * r * .5, r, .012) for s in ()]
def sqrt0(x): return math.sqrt(max(0, x))
def barrel(m, lod, x, y, z, r=.3, h=.62, col=BR, straw=False, mark=''):
    n = [12, 7][min(lod, 1)]
    if straw: # sake barrel wrapped in straw matting
        lathe(m, (x, y, z), [(r * .93, 0), (r, h * .15), (r, h * .85), (r * .93, h)], n, 'SIDING', (.80, .76, .62), 6, None, 'u')
        if lod == 0:
            for b in (.13, .84): lathe(m, (x, y + h * b, z), [(r * 1.0, 0), (r * 1.045, .02), (r * 1.0, .045)], n, 'THATCH', STRAW, 0, None)
            if mark: P = lambda a, yy, d: (x + a, yy, z + sqrt0(r * r - a * a) + d); text(m, P, mark, 0, y + h * .5 + r * .5, r, .012, RED if hash_(x, y) else SOOT)
    else:
        lathe(m, (x, y, z), [(r * .92, 0), (r, h)], n, 'WOOD', col, 0, None, 'u' if lod else '')
        if lod == 0: lathe(m, (x, y, z), [(r * .90, h), (r * .90, h - .06)], n, 'WOOD', col, 0, None); m.poly([(x + r * .9 * cos(2 * pi * k / n), y + h - .06, z - r * .9 * sin(2 * pi * k / n)) for k in range(n)], 'WATER'); [lathe(m, (x, y + h * b, z), [(r * (.925 + .08 * b), 0), (r * (.945 + .08 * b), .015), (r * (.925 + .08 * b), .035)], n, 'WOOD', (.30, .24, .12), 0, None) for b in (.16, .75)]
def hash_(x, y): return int(x * 13 + y * 7) & 1
def firewood(m, lod, P, a0, a1, y0, h, d0, depth=.45, seed=3, s=.135): # split logs stacked against a wall under a board
    bx(m, P, a0, a1, y0, y0 + h - .03, d0, d0 + depth - .05, 'WOOD', (.06, .042, .03) if lod == 0 else (.20, .14, .09), 0, 'bd')
    if lod: return
    r = random.Random(seed); rows = int(h / (s * .87)); n = int((a1 - a0) / s)
    for j in range(rows):
        for i in range(n - (j & 1)):
            a, y = a0 + s * (i + .5 + .5 * (j & 1)), y0 + s * .5 + j * s * .87; k = r.uniform(.40, .5) * s; o = r.uniform(0, 2); g = r.uniform(.7, 1.15); d = d0 + depth + r.uniform(-.04, .05); e = 5 if r.random() < .7 else 3
            m.poly([P(a + cos(o + 2 * pi * q / e) * k, y + sin(o + 2 * pi * q / e) * k, d) for q in range(e)], 'WOOD', (.46 * g, .32 * g, .19 * g))
def plant(m, x, y, z, s, r, n=22, col=(.40, .58, .26), pot=True): # potted plant
    if pot: m.cyl((x, y, z), (x, y + .26 * s, z), .11 * s, .15 * s, 8, 'WOOD', r.choice([(.40, .20, .12), (.30, .31, .32), (.12, .15, .19), (.45, .42, .36)])); y += .25 * s
    for k in range(n):
        a = r.uniform(0, 6.283); l = s * r.uniform(.18, .42); g = r.uniform(.65, 1.1); p = V(x, y, z); q = p + V(cos(a) * l * .7, l, sin(a) * l * .7); w = V(-sin(a), 0, cos(a)) * .045 * s; m.poly([p, p.lerp(q, .55) + w, q, p.lerp(q, .55) - w], 'LEAF', tuple(c * g for c in col))
def leaves(m, c, size, n, r, s=.16, col=(.42, .55, .24)): # leafy mass filling a flattened ball; also climbers when one half axis is small
    for k in range(n):
        o = V(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)).normalized() * r.uniform(.55, 1); p = V(c[0] + o.x * size[0], c[1] + o.y * size[1], c[2] + o.z * size[2]); a = V(r.uniform(-1, 1), r.uniform(-.4, .6), r.uniform(-1, 1)).normalized(); b = a.cross(V(r.uniform(-1, 1), 1, r.uniform(-1, 1))).normalized(); q = s * r.uniform(.7, 1.3); g = r.uniform(.6, 1.05) * (.75 + .25 * o.y); u = k % 60 * 3
        m.poly([p - a * q - b * q, p + a * q - b * q, p + a * q + b * q, p - a * q + b * q], 'LEAF', tuple(x * g for x in col), 3, [(u, 0), (u + 3, 0), (u + 3, 3), (u, 3)])
def vsign(m, lod, x, y, z, s, w=.42, col=WH, tcol=SOOT, frame=DK, glow=0, d=.06, roofed=True, out=.12): # upright signboard at right angles to the wall, read from both directions; (x, z) wall point, y lower edge
    size = w * .80; h = size * len(s) * 1.06 + .16; c = z + out + w / 2
    if lod == 2: return
    m.box((x, y + h / 2, c), (d - .012, h / 2, w / 2), 'SHOJI' if glow else 'SIDING', col, glow or 6) if not glow else [qd(m, fr(k, x + (d if k == 'r' else -d) * .8), *((-c - w / 2, -c + w / 2) if k == 'r' else (c - w / 2, c + w / 2)), y, y + h, 0, 'SHOJI', col, glow, 'c') for k in 'rl']
    if lod == 0:
        for q in ((y - .03, .03), (y + h + .03, .03)): m.box((x, q[0], c), (d + .015, q[1], w / 2 + .045), 'WOOD', frame)
        for q in (-1, 1): m.box((x, y + h / 2, c + q * (w / 2 + .02)), (d + .01, h / 2, .025), 'WOOD', frame)
        for q in (y + h * .85, y + h * .15): m.box((x, q, z + out / 2), (.015, .015, out / 2 + .02), 'METAL', SOOT)
        if roofed: [m.poly([(x + k * .2, y + h + .05, c + w * .72), (x + k * .2, y + h + .05, c - w * .72), (x, y + h + .19, c - w * .72), (x, y + h + .19, c + w * .72)][::k], 'WOOD', frame) for k in (1, -1)]; [m.poly([(x - .2, y + h + .05, c + q * w * .72), (x + .2, y + h + .05, c + q * w * .72), (x, y + h + .19, c + q * w * .72)][::q], 'WOOD', frame) for q in (1, -1)]
    if lod == 0 or w > .5: [text(m, fr(k, x + (d if k == 'r' else -d)), s, -c if k == 'r' else c, y + h - .08, size * 1.06, .012, tcol) for k in 'rl']
def hsign(m, lod, P, a, y, s, size=.42, d=.10, col=LT, tcol=SOOT, frame=DK, pad=.3): # board with writing over a door
    w = size * len(s) / 2 + pad
    if lod == 2: return
    bx(m, P, a - w, a + w, y, y + size * 1.3, d - .05, d, 'WOOD' if col != WH else 'SIDING', col, 0 if col != WH else 6, 'b' if lod == 0 else 'budlr')
    text(m, P, s, a, y + size * 1.15, size, d + .012, tcol, False)
    if lod == 0: [beam(m, 0, lambda aa, yy, dd: P(aa, yy, dd + d - .05), a - w - .04, a + w + .04, q, .05, .07, frame) for q in (y - .01, y + size * 1.3 + .01)]
def andon(m, lod, x, z, s='', h=1.15, w=.34, y=0, glow=24): # standing box lantern with a sign on it
    if lod == 2: return
    for k, p in (('f', z + w / 2), ('b', z - w / 2), ('r', x + w / 2), ('l', x - w / 2)): c = {'f': x, 'b': -x, 'r': -z, 'l': z}[k]; qd(m, fr(k, p), c - w / 2, c + w / 2, y + .18, y + h, 0, 'SHOJI', (1, .90, .74), glow, 'c')
    m.box((x, y + h + .025, z), (w / 2 + .05, .03, w / 2 + .05), 'WOOD', DK)
    if lod == 0:
        m.box((x, y + .15, z), (w / 2 + .03, .03, w / 2 + .03), 'WOOD', DK)
        for a in (-1, 1):
            for b in (-1, 1): m.box((x + a * w / 2, y + h / 2, z + b * w / 2), (.02, h / 2, .02), 'WOOD', DK)
        if s: [text(m, fr(k, p), s, {'f': x, 'r': -z, 'l': z}[k], y + h - .06, min(w * .8, (h - .3) / len(s)), .012) for k, p in (('f', z + w / 2), ('r', x + w / 2), ('l', x - w / 2))]
def bench(m, lod, x, y, z, w=.9, d=.4, cloth=True, col=BR): # low seat with a red cloth
    m.box((x, y + .42, z), (w, .03, d), 'WOOD', col); [m.box((x + a * (w - .1), y + .195, z + b * (d - .08)), (.035, .195, .035), 'WOOD', col) for a in (-1, 1) for b in (-1, 1)] if lod == 0 else m.box((x, y + .2, z), (w - .1, .2, .03), 'WOOD', col)
    if cloth: bx(m, fr('f', z), x - w * .8, x + w * .8, y + .26, y + .465, -d - .02, d + .02, 'SIDING', RED, 6, 'd')
def parasol(m, lod, x, y, z, r=1.15, h=2.35, col=RED, tilt=.12): # big paper umbrella
    n = [14, 8][min(lod, 1)]; top = V(x + tilt * .3, y + h, z); rim = [V(x + cos(2 * pi * k / n) * r, y + h - .48 - cos(2 * pi * k / n) * tilt, z - sin(2 * pi * k / n) * r) for k in range(n)]
    m.cyl((x, y, z), top + V(0, .1, 0), .025, .025, 6, 'WOOD', BR)
    for k in range(n): a, b = rim[k], rim[(k + 1) % n]; m.poly([a, b, top], 'SIDING', col, 6); m.poly([b, a, top - V(0, .03, 0)], 'SIDING', tuple(c * .7 for c in col), 6); lod == 0 and m.cyl(top - V(0, .05, 0), a - V(0, .01, 0), .008, .008, 3, 'WOOD', LT, caps=False)
    if lod == 0: m.cyl(top + V(0, -.05, 0), top + V(0, .10, 0), .07, .04, 8, 'WOOD', SOOT)
def pipe(m, lod, x, z, y0, y1, r=.035, col=(.16, .10, .07)): lod == 0 and m.cyl((x, y0, z), (x, y1, z), r, r, 6, 'METAL', col, caps=False) # copper rain pipe
def stones(m, lod, pts, r=.35, h=.10): # stepping stones
    if lod == 0: [m.cyl((x, -.3, z), (x, h, z), r * 1.05, r * (.86 + .1 * (k % 2)), 8, 'ROCK', (.5, .5, .48)) for k, (x, z) in enumerate(pts)]
def bikes(m, lod, x, z, rot=pi / 2, col=(.10, .16, .14)): lod == 0 and A.bicycle(m, x, z, rot, col)
def solid(*b): return [(x, z, hx, hz, y0, y1) for x, z, hx, hz, y0, y1 in b]

# ------------------------------------------------------------ town houses of the lane (stand wall to wall)
def sides(m, lod, W, D, y0, y1, low=2.4, col=DK, seed=0): # plain side and back walls: dark boards below, plaster above, small windows, meter, pipes
    x = W / 2
    for s, p, a0, a1 in (('r', x, 0, D), ('l', -x, -D, 0), ('b', -D, -x, x)):
        P = fr(s, p); boards(m, P, a0, a1, y0, low, .02 if lod < 2 else .05, col)
        if lod < 2:
            beam(m, lod, P, a0, a1, low, .09, .05, col); post(m, lod, P, a0 + .06, low, y1, .12, .05, col); post(m, lod, P, a1 - .06, low, y1, .12, .05, col)
            if s == 'b': glass(m, lod, P, -1.2, .2, 1.0, 2.0, seed + 5, .03, col, 2); glass(m, lod, P, x - 1.6, x - .7, .4, 2.35, seed + 8, .03, col, 1, 3); y1 > 4.4 and glass(m, lod, P, -1.1, .9, 3.6, 4.5, seed + 6, .02, col, 2)
def town1(lod): # low upper floor with insect-cage windows, close lattice, bamboo skirting
    m = M(); W, D, h1, h2 = 5.6, 11.5, 2.75, 4.35; x = W / 2; P = fr('f', 0); body(m, lod, -x, x, -D, 0, h2); sides(m, lod, W, D, .35, h2, seed=1)
    bays(m, lod, P, -x, .35, h1 - .1, [(1.55, 'door'), (4.05, 'koshi')], seed=3); beam(m, lod, P, -x, x, h1, .2, .1); bays(m, lod, P, -x, h1 + .45, h2, [(2.8, 'cage'), (2.8, 'cage')])
    skirt(m, lod, -x, x, -D, 0, h1 + .5, 1.15, .45, 'f', T1); roof(m, lod, -x, x, -D, 0, h2, .44, .85, 0, col=T1, up=0); skirting(m, lod, P, -x + 1.7, x - .05)
    if lod < 2: noren(m, lod, P, -x + .15, -x + 1.45, 2.2, .95, .16, IND, 3, 'o'); lantern(m, lod, -x + 1.75, 2.42, .62, .16, .46)
    if lod == 0:
        r = random.Random(1); m.box((-x + .78, .11, .45), (.62, .16, .30), 'STONE', (.52, .51, .48), 1); plant(m, -x + .25, .0, .75, 1.0, r); plant(m, x - .28, 0, .72, 1.2, r); plant(m, x - .62, 0, .66, .8, r, col=(.60, .40, .24)); pipe(m, lod, x - .06, .10, .1, h1)
        bx(m, P, -x + 1.62, -x + 1.80, 1.45, 1.95, .08, .11, 'WOOD', LT); text(m, P, '木田', -x + 1.71, 1.93, .15, .125)
    return m
def town2(lod): # two full floors: shop below, paper screens with a railing above
    m = M(); W, D, h1, h2 = 5.0, 10.0, 2.95, 5.65; x = W / 2; P = fr('f', 0); body(m, lod, -x, x, -D, 0, h2, col=CR); sides(m, lod, W, D, .3, h2, 3.0, BR, 11)
    bays(m, lod, P, -x, .3, h1 - .1, [(3.1, 'shop', 7), (1.9, 'door')], BR); beam(m, lod, P, -x, x, h1, .2, .1, BR); bays(m, lod, P, -x, h1 + .55, h2 - .05, [(5.0, 'shoji', 26)], BR); railing(m, lod, P, -x + .05, x - .05, h1 + .62, .7, .34, BR)
    skirt(m, lod, -x, x, -D, 0, h1 + .52, 1.25, .46, 'f', T4, wood=BR); roof(m, lod, -x, x, -D, 0, h2, .46, .95, 0, col=T4, up=0, wood=BR, wall=('SIDING', CR, 6))
    if lod < 2: noren(m, lod, P, -x + .1, x - .05, 2.30, .48, .95, CHA, 5, '茶の木屋 '); vsign(m, lod, x - .32, 3.62, 0, '茶屋', .46, out=.42); lantern(m, lod, -x + .35, 2.46, .8, .19, .5, (1, .30, .12), 24)
    if lod == 0:
        r = random.Random(2); m.box((x - .95, .1, .4), (.8, .13, .28), 'STONE', (.5, .5, .47), 1)
        for k in range(3): m.box((-x + .55 + k * .82, .36, .42), (.36, .05, .26), 'WOOD', LT); m.box((-x + .55 + k * .82, .16, .42), (.33, .15, .23), 'WOOD', BR); [m.cyl((-x + .33 + k * .82 + q * .15, .41, .34 + (q % 2) * .14), (-x + .33 + k * .82 + q * .15, .53 + .04 * (q % 2), .34 + (q % 2) * .14), .055, .05, 7, 'WOOD', [(.20, .30, .16), (.45, .20, .10), (.60, .56, .46)][(k + q) % 3]) for q in range(4)]
        plant(m, x - .2, 0, .75, 1.1, r); pipe(m, lod, x - .06, .10, .1, h1, col=(.2, .28, .22))
    return m
def town3(lod): # broad white house with a dark frame, two hipped roofs one over the other
    m = M(); W, D, h1, h2 = 9.0, 9.6, 3.0, 6.0; x = W / 2; P = fr('f', 0); u = x - .1; body(m, lod, -x, x, -D, 0, 3.2); body(m, lod, -u, u, -D + .3, -.35, h2, base=3.1, sides='frbl' if lod < 2 else 'f'); U = fr('f', -.35)
    if lod == 2: [qd(m, fr(s, u), *((.35, D - .3) if s == 'r' else (-D + .3, -.35)), 3, h2, 0, 'SIDING', WH, 6) for s in 'r']
    for s, a0, a1 in (('r', 0, D), ('l', -D, 0)):
        S = fr(s, x if s == 'r' else -x); boards(m, S, a0, a1, .35, 1.2, .02, DK) if lod < 2 else None; lod < 2 and timber(m, lod, S, a0, a1, .35, 3.05, 5, (1.2, 2.2)); S = fr(s, u if s == 'r' else -u); b0, b1 = (.35, D - .3) if s == 'r' else (-D + .3, -.35); lod < 2 and (timber(m, lod, S, b0, b1, 3.4, h2, 5, (4.0, 5.3)), glass(m, lod, S, (b0 + b1) / 2 - .85, (b0 + b1) / 2 + .85, 4.1, 5.2, 21, .02, DK, 2, 2))
    B = fr('b', -D); lod < 2 and (boards(m, B, -x, x, .35, 2.2), glass(m, lod, B, -2, 0, 1, 2.1, 23, .035, DK, 2), glass(m, lod, B, 2, 2.9, .4, 2.4, 24, .035, DK, 1, 3), glass(m, lod, fr('b', -D + .3), -2.5, 2.5, 4.1, 5.2, 25, .02, DK, 4))
    bays(m, lod, P, -x, .35, h1 - .1, [(2.3, 'door'), (1.3, 'lat'), (3.6, 'shop', 9), (1.8, 'wall')]); beam(m, lod, P, -x, x, h1 - .02, .2, .1)
    bays(m, lod, U, -u, 3.55, h2 - .1, [(1.5, 'wall'), (5.8, 'gkoshi', 30), (1.5, 'wall')]); lod < 2 and [beam(m, lod, U, -u, u, y, .13, .06) for y in (3.75, 5.75)]
    skirt(m, lod, -x, x, -D, 0, h1 + .55, 1.1, .45, 'f', T3, caps='f'); roof(m, lod, -u, u, -D + .3, -.35, h2, .50, .85, .12, col=T3, up=0, caps='f')
    if lod < 2: noren(m, lod, P, -x + .2, -x + 2.15, 2.35, 1.35, .22, KON, 3, 'o', IND); vsign(m, lod, x - .9, .95, 0, '竹本', .36, out=.10, roofed=False, d=.04)
    if lod == 0:
        r = random.Random(3); m.box((-x + 1.15, .1, .45), (1.0, .14, .35), 'STONE', (.52, .51, .48), 1); m.box((x - 1.9, .55, .6), (.02, .55, .02), 'WOOD', DK); m.box((x - 1.9, 1.05, .62), (.17, .23, .02), 'WOOD', LT); bikes(m, lod, 1.6, .75, pi / 2); plant(m, x - .4, 0, .5, 1.4, r, 30); plant(m, -x + 2.45, 0, .4, 1.0, r); pipe(m, lod, x - .07, .1, .1, 2.6)
    return m
def town4(lod): # one storey, wide eaves, lattice in red ochre
    m = M(); W, D, h = 6.6, 9.0, 3.05; x = W / 2; P = fr('f', 0); body(m, lod, -x, x, -D, 0, h, col=OC, base=.3); sides(m, lod, W, D, .3, h, 2.2, BEN, 31)
    bays(m, lod, P, -x, .3, h - .35, [(2.2, 'koshi', 16), (1.7, 'door'), (2.7, 'koshi', 16)], BEN); beam(m, lod, P, -x, x, h - .25, .2, .1, BEN)
    ry, *_ = roof(m, lod, -x, x, -D, 0, h, .55, 1.25, 0, col=T1, up=0, wood=BEN, wall=('SIDING', OC, 6), double=True, caps='f'); skirting(m, lod, P, x - 2.62, x - .05, .8); skirting(m, lod, P, -x + .05, -x + 2.1, .8)
    if lod < 2: noren(m, lod, P, -x + 2.3, -x + 3.8, 2.25, 1.0, .18, RED, 3, '松の屋'); [lantern(m, lod, a, 2.52, .7, .15, .42) for a in (-x + 2.05, -x + 4.05)]
    if lod == 0: # smoke louver on the ridge
        r = random.Random(4); m.box((.8, ry + .35, -D / 2), (.75, .42, .5), 'WOOD', BEN); [m.box((.8, ry + .2 + k * .14, -D / 2), (.6, .03, .53), 'WOOD', SOOT) for k in range(4)]; roof(m, 1, .05, 1.55, -D / 2 - .5, -D / 2 + .5, ry + .75, .5, .3, .25, col=T1, up=0, rw=.08, rh=.14); m.box((-x + 3.05, .08, .45), (.7, .12, .3), 'STONE', (.5, .5, .47), 1); plant(m, -x + 2.05, 0, .6, .9, r); plant(m, x - .3, 0, .75, 1.3, r)
    return m
def town5(lod): # raised fire walls with their own little roofs at both ends (udatsu), dark merchant house
    m = M(); W, D, h1, h2 = 7.6, 12.0, 2.95, 5.1; x = W / 2; w = .42; P = fr('f', 0); G = (.36, .355, .34); body(m, lod, -x, x, -D, 0, h2, col=G); sides(m, lod, W, D, .35, h2, 2.6, DK, 41)
    bays(m, lod, P, -x, .35, h1 - .1, [(1.9, 'shoji', 18), (1.5, 'door'), (2.4, 'gkoshi', 43), (1.8, 'amado')] if lod < 2 else [(3.4, 'shoji', 14), (4.2, 'bd')]); beam(m, lod, P, -x, x, h1, .22, .1); bays(m, lod, P, -x + w, h1 + .5, h2, [(3.38, 'koshi', 10), (3.38, 'koshi', 6)])
    skirt(m, lod, -x + w, x - w, -D, 0, h1 + .5, 1.2, .46, 'f', T2); roof(m, lod, -x + w, x - w, -D, 0, h2, .46, .8, 0, col=T2, up=0, wall=('SIDING', G, 6), lo=True)
    for s in (-1, 1): # the fire walls step forward over the eaves
        c = s * (x - w / 2 + .0); y0, y1 = h1 + .35, h2 + .62; m.box((c, (y0 + y1) / 2, .05), (w / 2 - .01, (y1 - y0) / 2, .75), 'SIDING', WH, 6, 0, '' if lod < 2 else 'budlr')
        rr = (D / 2 + .8) * .46; yr = lambda z: h2 + .15 - .29 + (1 - abs(z + D / 2) / (D / 2 + .8)) * rr + .60; zs = lin(-D + .2, .62, 6) if lod == 0 else [-D + .2, -D / 2, .62]
        for a, b in zip(zs, zs[1:]):
            ya, yb = yr(a), yr(b); bot = h2 - .3; [m.poly([(c + k * (w / 2 - .012), bot, a), (c + k * (w / 2 - .012), bot, b), (c + k * (w / 2 - .012), yb, b), (c + k * (w / 2 - .012), ya, a)][::-k], 'SIDING', G if a < -1.3 else WH, 6) for k in ((-1, 1) if lod < 2 else (-s,))]
        if lod < 2: ridge(m, lod, [(c, yr(z), z) for z in (zs[0], -D / 2, zs[-1] + .22)], w * .62, .26, T2, lod == 0)
        else: [m.poly([(c - w * .6, yr(a) + .2, a), (c - w * .6, yr(b) + .2, b), (c + w * .6, yr(b) + .2, b), (c + w * .6, yr(a) + .2, a)], 'KAWARA', T2) for a, b in zip(zs, zs[1:])]
        m.poly([(c - w / 2 + .012, h2 - .3, .62), (c + w / 2 - .012, h2 - .3, .62), (c + w / 2 - .012, yr(.62), .62), (c - w / 2 + .012, yr(.62), .62)], 'SIDING', WH, 6)
    if lod < 2: noren(m, lod, P, -x + 1.95, -x + 3.35, 2.3, 1.1, .2, IND, 3, '山川屋'); hsign(m, lod, P, -x + 4.6, h1 + .60, '山川屋', .40, .72, DK, (.75, .58, .22)); lantern(m, lod, -x + 1.75, 2.4, .8, .17, .5)
    if lod == 0: r = random.Random(5); m.box((-x + 2.65, .1, .45), (.75, .14, .32), 'STONE', (.52, .51, .48), 1); barrel(m, 0, x - .55, 0, .5, .26, .6); [barrel(m, 0, x - .55, .6, .5, .17, .22)]; bench(m, lod, -x + 5.0, 0, .5, .8, .22, False); plant(m, -x + .35, 0, .5, 1.2, r)
    return m
def town6(lod): # three narrow storeys, tea house of the pleasure quarter: red walls, blinds, balconies
    m = M(); W, D, h1, h2, h3 = 6.2, 10.4, 2.9, 5.6, 8.1; x = W / 2; P = fr('f', 0); C = (.50, .17, .10); body(m, lod, -x, x, -D, 0, h3, col=C); sides(m, lod, W, D, .35, h3, 5.4, DK, 51)
    bays(m, lod, P, -x, .35, h1 - .1, [(3.9, 'koshi', 22), (2.3, 'door', 26)]); beam(m, lod, P, -x, x, h1, .2, .1); bays(m, lod, P, -x, h1 + .5, h2, [(3.1, 'blind', 30), (3.1, 'blind', 30)]); bays(m, lod, P, -x, h2 + .42, h3 - .05, [(3.1, 'blind', 8), (3.1, 'blind', 26)])
    skirt(m, lod, -x, x, -D, 0, h1 + .48, 1.2, .45, 'f', T1); skirt(m, lod, -x, x, -D, 0, h2 + .42, .85, .34, 'f', T1); roof(m, lod, -x, x, -D, 0, h3, .45, .95, 0, col=T1, up=0, wall=('SIDING', C, 6))
    railing(m, lod, P, -x + .05, x - .05, h1 + .58, .75, .42, DK, .16); railing(m, lod, P, -x + .05, x - .05, h2 + .50, .7, .30, DK, .16)
    if lod < 2:
        noren(m, lod, P, x - 2.15, x - .15, 2.3, .55, .2, KON, 4, '月 ', RED); [lantern(m, lod, -x + .5 + k * 1.3, h1 + .02 - .02, 1.05, .15, .42, (1, .25, .10), 30) for k in range(5)]; vsign(m, lod, -x + .35, 3.75, 0, '月の宿', .44, out=.55, glow=16); skirting(m, lod, P, -x + .05, x - 2.4)
    if lod == 0: r = random.Random(6); m.box((x - 1.15, .1, .45), (.95, .14, .32), 'STONE', (.52, .51, .48), 1); plant(m, x - .25, 0, .8, 1.3, r, 26); plant(m, x - 2.2, 0, .72, 1.0, r); pipe(m, lod, -x + .06, .10, .1, h1)
    return m
def corner(lod): # corner shop-house: roofs, windows and shop front run around the right corner
    m = M(); x, D, h1, h2 = 4.4, 9.4, 3.05, 5.95; P, Q = fr('f', 0), fr('r', x); body(m, lod, -x, x, -D, 0, h2); L = fr('l', -x); B = fr('b', -D)
    bays(m, lod, P, -x, .35, h1 - .1, [(2.0, 'lat', 16), (1.9, 'door'), (4.9, 'shop', 13)]); bays(m, lod, Q, 0, .35, h1 - .1, [(3.4, 'shop', 14), (2.6, 'lat', 16), (3.4, 'bd')])
    for S, a, b in ((P, -x, x), (Q, 0, D)): beam(m, lod, S, a, b, h1 - .02, .2, .1); lod < 2 and timber(m, lod, S, a, b, h1 + .5, h2, 4 if S is P else 5, (h1 + .78, h2 - .28), DK, .13)
    glass(m, lod, P, -2.1, 2.1, 4.05, 5.45, 33, .03, DK, 4, 2); glass(m, lod, Q, 2.45, 6.95, 4.05, 5.45, 35, .03, DK, 4, 2)
    if lod < 2: slats(m, lod, P, -2.1, 2.1, 4.05, 4.6, .12, .03, .08, .11); slats(m, lod, Q, 2.45, 6.95, 4.05, 4.6, .12, .03, .08, .11); boards(m, L, -D, 0, .35, 5.4); boards(m, B, -x, x, .35, 3.0); glass(m, lod, B, -2, 0, 1, 2.1, 36, .035, DK, 2); glass(m, lod, B, -1, 1, 4.1, 5.2, 37, .02, DK, 2)
    skirt(m, lod, -x, x, -D, 0, h1 + .5, 1.1, .45, 'fr', T2, caps='fr'); roof(m, lod, -x, x, -D, 0, h2, .52, .95, None, .50, T2, caps='fr', up=.2, raft=.48)
    if lod < 2: noren(m, lod, P, -x + 2.05, -x + 3.85, 2.3, .95, .2, IND, 3, '田中屋'); noren(m, lod, Q, .3, 3.2, 2.42, .42, .9, CHA, 5, 'o '); vsign(m, lod, -x + .4, 3.75, 0, '田中', .5, out=.62)
    if lod == 0: r = random.Random(7); m.box((-1.45, .1, .45), (.9, .14, .32), 'STONE', (.52, .51, .48), 1); lantern(m, lod, -.35, 2.42, .8, .17, .5); [plant(m, x + .45, 0, -7 - k * .55, 1.1 + .2 * (k % 2), r, 18) for k in range(4)]; m.box((x + .35, .35, -4.7), (.22, .35, .75), 'WOOD', BR); [barrel(m, 0, x + .35, .7, -4.25 - k * .45, .16, .2) for k in range(3)]; pipe(m, lod, -x + .06, .1, .1, h1)
    return m
def soba(lod): # noodle restaurant: entrance set back behind a small garden, open grille, big curtain
    m = M(); W, D, h, h2 = 7.6, 10.5, 3.0, 5.2; x = W / 2; P, R_ = fr('f', 0), fr('f', -1.4); body(m, lod, -x, x, -D, -1.4, h2, col=CR); sides(m, lod, W, D, .3, h2, 2.8, BR, 61)
    xm = .4; body(m, lod, xm, x, -1.4, 0, 3.1, col=CR, sides='frl'); lod < 2 and [boards(m, fr(s, x), 0, 1.4, .3, 2.8, .021, BR) for s in 'r']
    bays(m, lod, P, xm, .3, h - .1, [(3.4, 'shop', 17)], BR); bays(m, lod, R_, -x, .3, h - .1, [(1.7, 'shoji', 26), (2.5, 'door', 28)], BR); bays(m, lod, R_, -x, h + .75, h2 - .05, [(2.5, 'cage', CR), (2.6, 'gkoshi', 66), (2.5, 'cage', CR)], BR); beam(m, lod, P, -x, x, h, .22, .1, BR)
    if lod < 2: bx(m, P, -x, -x + .16, 0, h, -.16, 0, 'WOOD', BR, 0, 'ud'); bx(m, P, -x, xm, h - .1, h + .1, -.16, 0, 'WOOD', BR, 0, '')
    skirt(m, lod, -x, x, -D, -1.4, 3.75, 2.4, .85, 'f', T4, wood=BR); lod < 2 and [m.poly([(s * (x - .01), 3.0, -1.4), (s * (x - .01), 3.0, 0), (s * (x - .01), 3.65, -1.4)][::-s], 'SIDING', CR, 6) for s in (-1, 1)]; roof(m, lod, -x, x, -D, -1.4, h2, .48, .9, 0, col=T4, up=0, wood=BR, wall=('SIDING', CR, 6))
    if lod < 2: noren(m, lod, P, -x + .25, xm - .1, 2.82, .95, -.05, IND, 4, 'そば '); hsign(m, lod, P, (xm + x) / 2, 2.62, 'そば', .42, .24, LT); andon(m, lod, -x + .5, .35, '吉田'); lantern(m, lod, xm + .1, 2.55, .7, .19, .52, (1, .28, .1), 28)
    if lod == 0:
        r = random.Random(8); stones(m, lod, [(-1.5, .25), (-1.3, -.45), (-1.35, -1.0)], .33); leaves(m, (-x + .75, .35, -.7), (.45, .4, .42), 45, r, .12); plant(m, -x + .5, 0, -1.0, 2.6, r, 26, (.44, .62, .26), False)
        for k in range(7): m.cyl((-x + .28 + k * .05, 0, -.35 - .06 * k), (-x + .3 + k * .07, 2.6 + .1 * (k % 3), -.4 - .07 * k), .018, .014, 5, 'WOOD', (.30, .36, .14), caps=False)
        m.box((x - .5, .55, .32), (.30, .55, .02), 'WOOD', SOOT); m.box((x - .5, .62, .345), (.26, .42, .004), 'SIDING', (.05, .08, .06), 6)
    return m
def craft(lod): # workshop with an open front: floor, shelves and work in progress to be seen
    m = M(); W, D, h = 8.2, 9.0, 3.3; x = W / 2; P = fr('f', 0); z = -3.4; body(m, lod, -x, x, -D, 0, h + .9, 'SIDING', OLD, 2, sides='rbl', base=.3); qd(m, P, -x, x, h - .35, h + .9, 0, 'SIDING', OLD, 2, 'y') if lod < 2 else qd(m, P, -x, x, -2.5, h + .9, 0, 'SIDING', OLD, 2, 'y')
    ry, *_ = roof(m, lod, -x, x, -D, 0, h + .9, .5, 1.0, .5, col=T4, up=0, wood=OLD, wall=('SIDING', OLD, 2)); skirt(m, lod, -x, x, -D, 0, h + .25, 1.35, .42, 'f', (.20, .13, .10), wood=OLD, mat='RUST', par=1)
    if lod == 2: qd(m, P, -x + 2.4, x - .2, .2, 2.7, .05, 'SHOJI', (.35, .26, .16), 9, 'c'); return m
    a0, a1 = -x + 2.45, x - .15; I = fr('f', z); qd(m, I, a0, a1, .2, h, 0, 'SIDING', (.34, .24, .16), 2, 'y'); m.poly([(a0, .22, 0), (a1, .22, 0), (a1, .22, z), (a0, .22, z)], 'WOOD', (.20, .15, .11)); m.poly([(a0, 2.95, z), (a1, 2.95, z), (a1, 2.95, 0), (a0, 2.95, 0)], 'WOOD', (.12, .09, .07))
    m.poly([(a0, .2, 0), (a0, .2, z), (a0, 3, z), (a0, 3, 0)], 'SIDING', OC, 6); m.poly([(a1, .2, z), (a1, .2, 0), (a1, 3, 0), (a1, 3, z)], 'SIDING', OC, 6); qd(m, P, -x, a0, .3, h - .3, 0, 'SIDING', OLD, 2, 'y'); bx(m, P, a0, a1, -2.5, .22, -.2, .02, 'STONE', (.5, .49, .46), 1, 'b'); qd(m, P, -x - .05, a0, -2.5, .3, .05, 'STONE', (.5, .49, .46), 1); glass(m, lod, P, -x + .5, -x + 1.95, 1.2, 2.3, 71, .02, OLD, 2, 2)
    for a in (-x + .08, a0, (a0 + a1) / 2, a1 + .07): post(m, lod, P, a, .2, h, .16, .06, OLD)
    beam(m, lod, P, -x, x, h - .32, .24, .09, OLD); m.box((a0 - .75 + .1, 1.55, .13), (.95, 1.3, .03), 'SIDING', BR, 2); m.box(((a0 + a1) / 2, 2.8, -1.6), (.55, .03, .05), 'EMISSIVE', (1, .80, .52), 60) # sliding door pushed aside, lamp
    m.box(((a0 + a1) / 2 - .3, .80, -1.5), (1.25, .05, .42), 'WOOD', LT); [m.box(((a0 + a1) / 2 - .3 + s * 1.1, .5, -1.5), (.05, .3, .36), 'WOOD', BR) for s in (-1, 1)]
    for y in (1.0, 1.6, 2.2): m.box(((a0 + a1) / 2, y, z + .2), ((a1 - a0) / 2 - .1, .025, .18), 'WOOD', BR)
    if lod == 0:
        r = random.Random(9)
        for y in (1.025, 1.625, 2.225):
            t = a0 + .3
            while t < a1 - .3: s = r.uniform(.09, .16); lathe(m, (t, y, z + .22), [(s * .6, 0), (s, s * r.uniform(.8, 1.3)), (s * .8, s * 2.1)], 7, 'WOOD', r.choice([LT, STRAW, (.45, .18, .08), IND, (.2, .3, .2)]), 0, None, 'u'); t += s * 2 + r.uniform(.05, .25)
        for k in range(4): lathe(m, (a0 + 1.1 + k * .55, .85, -1.5 + .1 * (k % 2)), [(.10, 0), (.19, .22), (.17, .24)], 8, 'WOOD', STRAW, 0, None, 'u')
        for k in range(9): m.cyl((-x + .25 + k * .06, 0, .22 + .05 * (k % 3)), (-x + .30 + k * .075, 2.5 + .15 * (k % 4), .08), .022, .018, 5, 'WOOD', (.36, .38, .16))
        for k in range(3): both(m, [(x + .03 - 1.5 - k * .62, 1.25, 1.05), (x + .03 - .95 - k * .62, 1.2, 1.09), (x - .95 - k * .62, 2.62, 1.02), (x - 1.5 - k * .62, 2.62, 1.02)], 'SIDING', [IND, (.08, .16, .30), KON][k], 6)
        m.cyl((x - 3.0, 2.63, 1.02), (x - .8, 2.63, 1.02), .02, .02, 5, 'WOOD', LT); [m.box((q, 1.5, 1.02), (.03, 1.5, .03), 'WOOD', OLD) for q in (x - 3.0, x - .8)]; barrel(m, 0, -x + 1.7, 0, .55, .32, .55); plant(m, x - .25, 0, .4, 1.0, r)
    hsign(m, lod, P, -.1 + x / 4, h - .22 + .1, '竹石', .36, .18, LT); return m
def sake(lod): # brewery: long white front over dark boards, cedar ball, barrels, brick chimney behind
    m = M(); W, D, h1, h2 = 15.0, 14.0, 3.3, 5.7; x = W / 2; P = fr('f', 0); body(m, lod, -x, x, -D, 0, h2, base=.5); sides(m, lod, W, D, .5, h2, 3.2, DK, 81)
    bays(m, lod, P, -x, .5, h1 - .15, [(2.6, 'bd'), (2.4, 'koshi', 18), (3.0, 'shoji', 24), (2.4, 'koshi', 18), (2.0, 'lat', 14), (2.6, 'bd')], pw=.18); beam(m, lod, P, -x, x, h1 - .02, .26, .12); bays(m, lod, P, -x, h1 + .55, h2, [(3, 'cage')] * 5, pw=.16)
    skirt(m, lod, -x, x, -D, 0, h1 + .55, 1.4, .52, 'f', T2); ry, *_ = roof(m, lod, -x, x, -D, 0, h2, .48, 1.0, 0, col=T2, up=0, rh=.5, rw=.2, lo=True)
    cx, cz = x - 3.2, -D + 2.4; n = [4, 4, 4][lod]; bk = (.33, .15, .10); q = [(-.62, 0), (.62, 0)]; top = 13.5 # square brick chimney
    for s, p in (('f', cz + .55), ('b', cz - .55), ('r', cx + .55), ('l', cx - .55)): c = {'f': cx, 'b': -cx, 'r': -cz, 'l': cz}[s]; qd(m, fr(s, p), c - .55, c + .55, h2 + 1, top, 0, 'SIDING', bk, 5, 'y')
    m.poly([(cx - .55, top, cz + .55), (cx + .55, top, cz + .55), (cx + .55, top, cz - .55), (cx - .55, top, cz - .55)], 'WOOD', SOOT); lod < 2 and [m.box((cx, y, cz), (.60, .06, .60), 'METAL', (.10, .07, .06)) for y in (top - .25, top - 2.2, top - 4.5)]
    if lod < 2:
        lathe(m, (0, h1 - .85 - .28, .95), [(.02, 0), (.28, .13), (.40, .42), (.28, .71), (.02, .84)] if lod == 0 else [(.05, 0), (.40, .42), (.05, .84)], [12, 7][lod], 'THATCH', (.34, .22, .11), 0, None); noren(m, lod, P, -2.35, .35, 2.62, 1.0, .25, KON, 4, '酒 本 ', IND); hsign(m, lod, P, -1.0, h1 + .62, '大山酒', .62, .95 - .2, LT, SOOT)
        for i in range(3):
            for j in range(3 - i): barrel(m, lod, 1.2 + 2.55 + i * .33 + j * .66, i * .56 + .02, .62, .31, .56, straw=True, mark='酒米吉'[(i + j) % 3])
        text(m, fr('f', cz + .55), '大山', cx, top - .5, .85, .015, WH)
    if lod == 0:
        m.cyl((0, h1 - .3, .95), (0, h1 + .05, .95), .012, .012, 4, 'WOOD', STRAW); m.box((-1.0, .15, .55), (1.4, .16, .42), 'STONE', (.52, .51, .48), 1); [barrel(m, 0, -x + .6 + k * .8, 0, .55, .36, .8) for k in range(3)]; [lantern(m, lod, a, 2.78, 1.0, .19, .52) for a in (-2.6, .75)]; r = random.Random(10); plant(m, 5.9, 0, .5, 1.3, r); m.cyl((x - .3, 0, .4), (x - .4, 2.1, .1), .03, .03, 6, 'WOOD', LT)
    return m
def kura(lod): # fireproof storehouse: thick white walls, black tiles with raised joints, heavy double shutters
    m = M(); W, D, h = 6.0, 8.4, 5.9; x = W / 2; P = fr('f', 0); body(m, lod, -x, x, -D, 0, h, base=.55, stone=1, col=(.88, .87, .84)); low = 2.35
    for s, p, a0, a1 in (('f', 0, -x, x), ('r', x, 0, D), ('l', -x, -D, 0), ('b', -D, -x, x)):
        S = fr(s, p); g = [(a0, a1)] if s != 'f' else [(a0, -1.05), (1.05, a1)]
        for u0, u1 in g:
            qd(m, S, u0, u1, .55, low, .03 if lod < 2 else .05, 'SIDING', (.050, .054, .060), 6)
            if lod < 2 and s != 'b': # diagonal joints
                st = .60 if lod == 0 else 1.2; w = .034 if lod == 0 else .06; h0 = low - .55; k = math.floor((u0 - h0) / st) * st
                while k < u1:
                    for dr in (1, -1):
                        e = [(k, .55), (k + h0, low)] if dr > 0 else [(k, low), (k + h0, .55)]; (p0, q0), (p1, q1) = e; c0, c1 = max(p0, u0), min(p1, u1)
                        if c1 - c0 > .05: f = lambda a: q0 + (a - p0) * dr; b = f(c0), f(c1); n = w * 1.41; pts = [S(c0, b[0] - n, .032), S(c1, b[1] - n, .032), S(c1, b[1], .055), S(c0, b[0], .055)]; m.poly(pts, 'SIDING', WH, 6); m.poly([S(c0, b[0], .055), S(c1, b[1], .055), S(c1, b[1] + n, .032), S(c0, b[0] + n, .032)], 'SIDING', WH, 6)
                    k += st
        if lod < 2: bx(m, S, a0 - .06, a1 + .06, low, low + .16, 0, .09, 'SIDING', WH, 6); bx(m, S, a0 - .06, a1 + .06, h - .42, h - .22, 0, .10, 'SIDING', WH, 6)
    if lod < 2:
        for q in ((-1.05, -.8), (.8, 1.05)): bx(m, P, *q, .4, 2.9, 0, .22, 'SIDING', WH, 6)
        bx(m, P, -1.05, 1.05, 2.65, 2.95, 0, .24, 'SIDING', WH, 6)
        for s in (-1, 1): bx(m, P, s * 1.32 - .42, s * 1.32 + .42, .6, 2.6, .10, .32, 'SIDING', (.10, .10, .105), 6, ''); lod == 0 and [bx(m, P, s * 1.32 - .30, s * 1.32 + .30, a, a + .82, .32, .345, 'SIDING', (.16, .16, .165), 6) for a in (.72, 1.66)]
        slats(m, lod, P, -.8, .8, .5, 2.65, .12, .04, .0, .05, DK, (.6, 1.5, 2.5)); qd(m, P, -.8, .8, .5, 2.65, -.0 + .016, 'WOOD', SOOT)
        for a, S in ((0, P), (D / 2, fr('r', x)), (-D / 2, fr('l', -x))): # small window with iron shutters under its own roof
            bx(m, S, a - .55, a + .55, 3.75, 4.95, 0, .14, 'SIDING', WH, 6); qd(m, S, a - .36, a + .36, 3.92, 4.78, .155, 'WOOD', SOOT); slats(m, lod, S, a - .36, a + .36, 3.92, 4.78, .12, .02, .155, .18, SOOT); [bx(m, S, a + k * .80 - .24, a + k * .80 + .24, 3.85, 4.85, .06, .2, 'SIDING', (.10, .10, .105), 6) for k in (-1, 1)]
            if lod == 0: [m.poly([S(a - .95, 5.02, .62), S(a + .95, 5.02, .62), S(a + .95, 5.30, 0), S(a - .95, 5.30, 0)], 'KAWARA', T2, 1, [(0, 0), (1.9, 0), (1.9, .68), (0, .68)]), bx(m, S, a - .95, a + .95, 4.95, 5.02, 0, .62, 'WOOD', DK)]
    roof(m, lod, -x, x, -D, 0, h, .55, .62, .55, col=T2, ax='z', up=0, raft=0, caps='rl', wood=(.80, .79, .75), wall=('SIDING', (.88, .87, .84), 6), rw=.2, rh=.5)
    skirt(m, lod, -1.9, 1.9, -1, 0, 3.55, 1.25, .42, 'f', T2)
    if lod < 2: [m.box((s * 1.75, 1.6, 1.05), (.07, 1.6, .07), 'WOOD', DK) for s in (-1, 1)]; m.box((0, 3.02, 1.05), (1.9, .08, .06), 'WOOD', DK); text(m, fr('f', .3), '吉', 0, h + 1.25, .8, -.27, SOOT)
    if lod == 0: m.box((0, .12, .55), (1.1, .15, .5), 'STONE', (.5, .49, .46), 1); m.box((0, .36, .28), (.9, .10, .24), 'STONE', (.52, .51, .48), 1); m.cyl((-.05, 1.45, .10), (.05, 1.45, .10), .05, .05, 8, 'METAL', SOOT)
    return m

# ------------------------------------------------------------ inns
def upper(m, lod, P, a0, a1, y, h, n, glow, col, fine=True): # guest floor: paper doors behind a railed veranda
    w = (a1 - a0) / n
    for k in range(n): g = glow if (k * 5 + n) % 4 else 5; paper(m, lod, P, a0 + k * w + .1, a0 + (k + 1) * w - .1, y + .12, y + 2.05, max(2, round(w / .9)), g, .3, .02, col) if lod < 2 or n <= 3 else None; post(m, lod, P, a0 + k * w, y, y + h, .13, .06, col)
    if lod == 2 and n > 3: qd(m, P, a0, a1, y + .3, y + 2.05, .05, 'SHOJI', (.75, .70, .60), glow)
    post(m, lod, P, a1, y, y + h, .13, .06, col); beam(m, lod, P, a0, a1, y + 2.12, .11, .07, col); lod == 0 and fine and slats(m, lod, P, a0, a1, y + 2.18, y + h - .1, .16, .035, 0, .04, col)
def forestinn(lod): # dark timber inn at the forest road, white signboards (reference picture)
    m = M(); x, D, h1, h2 = 6.4, 9.4, 3.0, 5.9; P = fr('f', 0); C = (.105, .07, .05); body(m, lod, -x, x, -D, 0, h2, col=(.74, .71, .63), base=.5, stone=3)
    for s, p, a0, a1 in (('r', x, 0, D), ('l', -x, -D, 0), ('b', -D, -x, x)):
        S = fr(s, p); boards(m, S, a0, a1, .5, 4.1, .02 if lod < 2 else .05, C); lod < 2 and (timber(m, lod, S, a0, a1, 4.1, h2, 4, (4.15, 5.7), C), glass(m, lod, S, a0 + 1.2, a0 + 2.8, 1.4, 2.5, 91, .035, C, 2, 1), glass(m, lod, S, a0 + 5.2, a0 + 6.8, 4.35, 5.4, 92, .02, C, 2, 1))
    bays(m, lod, P, -x, .5, h1 - .1, [(2.4, 'glass', 93), (2.2, 'door', 30), (2.7, 'shoji', 26), (2.8, 'glass', 95), (2.7, 'bd')], C); beam(m, lod, P, -x, x, h1, .22, .12, C); upper(m, lod, P, -x + .1, x - .1, h1 + .35, h2 - h1 - .4, 4, 24, C)
    lod < 2 and bx(m, P, -x, x, h1 + .30, h1 + .42, 0, 1.05, 'WOOD', C, 0, 'b'); railing(m, lod, P, -x + .05, x - .05, h1 + .42, .8, .98, C, .15); [railing(m, lod, fr(s, x if s == 'r' else -x), -1.0 if s == 'r' else 0, 0 if s == 'r' else 1.0, h1 + .42, .8, 0, C, .16) for s in 'rl' if lod == 0]
    skirt(m, lod, -x, x, -D, 0, h1 + .22, 1.45, .42, 'f', T2, wood=C, side=.1); roof(m, lod, -x, x, -D, 0, h2, .46, 1.35, None, .48, T2, raft=.55, lo=True, wood=C, up=.18, caps='f', wall=('SIDING', (.74, .71, .63), 6))
    if lod == 0: [bx(m, P, a - .06, a + .06, h1 + .4, h2 + .02, .92, 1.04, 'WOOD', C, 0, 'ud') for a in lin(-x + .1, x - .1, 4)]
    if lod < 2: vsign(m, lod, -x + 1.0, 3.75, .98, '山の宿', .62, out=.02, d=.05, roofed=False); hsign(m, lod, P, -2.9 + .0, 2.24, '松川', .34, 1.36, WH, SOOT); lantern(m, lod, -1.75, 2.55, 1.15, .2, .56); lantern(m, lod, -x + 2.3, 2.55, 1.15, .2, .56)
    if lod == 0:
        r = random.Random(11); [m.box((-2.9, .08 + k * .16, 1.05 - k * .34), (1.0, .09, .22), 'ROCK', (.5, .5, .48)) for k in range(3)]; firewood(m, lod, P, x - 2.55, x - .2, 0, 1.35, .06, .5, 4, .145); [leaves(m, (a, .3, 1.0), (.6, .38, .35), 40, r, .13) for a in (-.3, 1.1)]; plant(m, -x + .5, 0, .8, 1.3, r); andon(m, lod, -x + .75, 1.15, '宿', .95)
        for a in lin(-x + .15, x - .15, 4): m.box((a, 1.3, 1.25), (.06, 1.5, .06), 'WOOD', C) if abs(a + 2.9) > 1.2 else None
    return m
def ryokan1(lod): # small riverside inn: the big white gable looks at the road, roofs around it
    m = M(); x, D, h1, h2 = 5.6, 12.5, 3.1, 6.0; P = fr('f', 0); u = x - .7; C = (.14, .09, .06); O = (.66, .52, .30); body(m, lod, -x, x, -D, 0, 3.3, col=O, base=.6, stone=3, scol=(.42, .42, .39)); body(m, lod, -u, u, -D + .7, -.9, h2, col=WH, base=3.2)
    U = fr('f', -.9); bays(m, lod, P, -x, .6, h1 - .1, [(3.2, 'glass', 101), (1.0, 'wall'), (2.4, 'door', 30), (1.0, 'wall'), (3.6, 'shoji', 26)], C); beam(m, lod, P, -x, x, h1, .22, .1, C); upper(m, lod, U, -u + .1, u - .1, h1 + .75, h2 - h1 - .8, 3, 26, C)
    for s, k in (('r', 1), ('l', -1)):
        S, T = fr(s, k * x), fr(s, k * u); a0, a1 = (0, D) if k > 0 else (-D, 0); b0, b1 = (.9, D - .7) if k > 0 else (-D + .7, -.9)
        if lod < 2: timber(m, lod, S, a0, a1, .6, 3.2, 5, (1.35,), C); boards(m, S, a0, a1, .6, 1.3, .02, C); [glass(m, lod, S, a0 + q, a0 + q + 1.7, 1.45, 2.6, 103 + int(q), .02, C, 2, 2) for q in (2.8, 7.9)]; upper(m, lod, T, b0 + .1, b1 - .1, h1 + .75, h2 - h1 - .8, 3, 18, C, False)
        else: qd(m, T, b0, b1, 4.1, 5.6, .05, 'SHOJI', (.6, .55, .45), 14)
    skirt(m, lod, -x + .7, x - .7, -D + .7, -.9, h1 + .78, 1.95, .72, 'frl', T3, wood=C, caps='f', raft=.55); railing(m, lod, U, -u, u, h1 + .85, .7, .45, C, .16)
    yr, gy, gx = roof(m, lod, -u, u, -D + .7, -.9, h2, .52, 1.1, None, .30, T3, 'z', wood=C, up=.22, caps='f', go=.5, raft=.55, lo=True); g = fr('f', gx - D - .2); hw = (u + 1.1) * .70 # timber in the white gable
    if lod < 2:
        for a in (-1.5, 0, 1.5): post(m, lod, g, a, gy + .02, gy + (1 - abs(a) / hw) * (yr - gy) - .28, .12, .05, C)
        for q in (.30, .58): w = hw * (1 - q) - .40; beam(m, lod, g, -w, w, gy + q * (yr - gy), .11, .062, C)
        noren(m, lod, P, -1.05, 1.0, 2.55, .9, .2, IND, 4, '川の宿 '); hsign(m, lod, P, 0, 2.66 + .1, '川の宿', .34, .30, LT); lantern(m, lod, -1.5, 2.55, .7, .18, .5); lantern(m, lod, 1.5, 2.55, .7, .18, .5); andon(m, lod, 1.9, 1.15, '宿')
    if lod == 0: r = random.Random(12); [m.box((0, .10 + k * .19, 1.15 - k * .36), (1.25, .10, .24), 'STONE', (.5, .5, .47), 1) for k in range(3)]; [leaves(m, (a, .4, .75), (.85, .45, .4), 46, r, .14) for a in (-4.4, -2.8, 3.4, 4.9)]; pipe(m, lod, x - .1, .1, .5, h1)
    return m
def tilewall(m, lod, P, a0, a1, h=1.9, col=WH, tile=T1, t=.18, foot=.45, ends_=True): # garden wall with a tile cap; P: its middle line
    if lod == 2: bx(m, P, a0, a1, -2.5, h + .2, -t, t, 'SIDING', col, 6, 'dlru'); return
    bx(m, P, a0, a1, -2.5, foot, -t - .05, t + .05, 'STONE', (.46, .45, .42), 3, 'd'); bx(m, P, a0, a1, foot, h, -t, t, 'SIDING', col, 6, 'du'); lod == 0 and [bx(m, P, a0, a1, h - .12, h + .03, d0, d1, 'WOOD', DK, 0, '') for d0, d1 in ((t, t + .1), (-t - .1, -t))]
    for k in (1, -1):
        q = [P(a0, h, k * .46), P(a1, h, k * .46), P(a1, h + .27, 0), P(a0, h + .27, 0)]; m.poly(q[::k], 'KAWARA', tile, 1, [(0, 0), (a1 - a0, 0), (a1 - a0, .53), (0, .53)][::k]); m.poly([P(a0, h - .05, k * .46), P(a1, h - .05, k * .46), P(a1, h, k * .46), P(a0, h, k * .46)][::k], 'KAWARA', tile); m.poly([P(a0, h - .04, k * t), P(a1, h - .04, k * t), P(a1, h - .05, k * .46), P(a0, h - .05, k * .46)][::k], 'WOOD', DK)
        if lod == 0:
            for i in range(round((a1 - a0) / .27)): a = a0 + (i + .5) * .27; v = [P(a, h + .01, k * .49), P(a, h + .13, k * .24)]; sweep(m, v, [(-.055, -.03), (0, .06), (.055, -.03)], 'KAWARA', tile, 0, 's')
    ridge(m, lod, [P(a0, h + .25, 0), P(a1, h + .25, 0)], .11, .16, tile, False)
    for a, k in ((a0, -1), (a1, 1)): q = [P(a, h - .05, .46), P(a, h - .05, -.46), P(a, h, -.46), P(a, h + .27, 0), P(a, h, .46)]; m.poly(q[::k], 'WOOD', DK)
def gateroof(m, lod, x, z, w, y, d=1.1, col=T1, wood=DK, pitch=.55, post_=.13): # roofed garden gate, open passage 2 (w - .3) wide
    for s in (-1, 1) if lod < 2 else ():
        m.box((x + s * w, y / 2 - .6, z), (post_, y / 2 + .6, post_), 'WOOD', wood)
        if lod == 0: m.box((x + s * w, .1, z), (.24, .12, .24), 'ROCK', (.5, .5, .48)); m.box((x + s * w, y / 2, z - .85), (.08, y / 2, .08), 'WOOD', wood); m.box((x + s * w, y * .75, z - .42), (.05, .07, .5), 'WOOD', wood)
    lod < 2 and m.box((x, y - .1, z), (w + .55, .13, .11), 'WOOD', wood); lod < 2 and m.box((x, y - .5, z), (w, .07, .06), 'WOOD', wood)
    roof(m, lod, x - w - .15, x + w + .15, z - .35, z + .35, y + .05, pitch, d - .35, .5, 0, col, wood=wood, up=.2, wall=('WOOD', wood, 0), rw=.13, rh=.3, raft=.42, caps='f', lo=True)
def ryokan2(lod): # large inn: gate and garden wall, reception wing, three-storey main house, side wing
    m = M(); hx, D = 14.0, 24.0; C = DK; zf = -7.0
    # main house of three storeys, set back behind the court
    x0, x1, z0, z1, h = -5.0, 12.8, -D + .5, zf - 5, 9.1; P = fr('f', z1); body(m, lod, x0, x1, z0, z1, h, base=.5, col=WH)
    for k, y in enumerate((.55, 3.5, 6.4)):
        if lod == 2: k and qd(m, P, x0 + .3, x1 - .3, y + .4, y + 2.1, .05, 'SHOJI', (.72, .66, .55), 20)
        elif k: upper(m, lod, P, x0 + .1, x1 - .1, y + .1, 2.6, 5, 24, C, False); railing(m, 1, P, x0, x1, y + .1, .75, .85, C) if lod == 0 else [qd(m, P, x0, x1, y + q, y + q + .07, .86, 'WOOD', C) for q in (.45, .8)]; bx(m, P, x0, x1, y - .02, y + .1, 0, .95, 'WOOD', C)
        for s, p in (('r', x1), ('l', x0)): a0, a1 = (-z1, -z0) if s == 'r' else (z0, z1); S = fr(s, p); lod < 2 and (glass(m, 1, S, a0 + 1.5, a0 + 4.2, y + .8, y + 2.1, 111 + k, .02, C), glass(m, 1, S, a1 - 4.4, a1 - 1.7, y + .8, y + 2.1, 115 + k, .02, C), beam(m, lod, S, a0, a1, y + 2.45, .13, .05, C))
    if lod < 2: skirt(m, lod, x0, x1, z0, z1, 6.35, 1.2, .42, 'f', T1, raft=0, caps=''); lod == 0 and [timber(m, 1, fr(s, x1 if s == 'r' else x0), *((-z1, -z0) if s == 'r' else (z0, z1)), .5, h, 5, (), C, .14) for s in 'rl']
    roof(m, lod, x0, x1, z0, z1, h, .50, 1.4, None, .52, T1, up=.32, raft=1.6, caps='', rh=.6, rw=.22, lo=True)
    # left wing, two storeys, its gable to the street
    a0, a1, b0, b1, hw = -13.6, -5.0, -D + 2, zf + 1.5, 5.9; body(m, lod, a0, a1, b0, b1, hw, base=.5, col=OC); F = fr('f', b1); R_ = fr('r', a1)
    bays(m, lod, F, a0, .5, 2.9, [(2.3, 'glass', 126), (4.0, 'shoji', 26), (2.3, 'glass', 127)] if lod < 2 else [(8.6, 'wall')]); lod < 2 and bays(m, lod, F, a0, 3.65, hw - .05, [(2.3, 'wall'), (4.0, 'glass', 121), (2.3, 'wall')]); lod < 2 and [beam(m, lod, F, a0, a1, y, .16, .08) for y in (2.95, 3.65)]
    lod < 2 and (glass(m, 1, R_, 6.2, 9.4, 3.9, 5.2, 122), glass(m, 1, R_, 6.2, 9.4, 1.0, 2.5, 123), glass(m, 1, fr('l', a0), -14, -10.5, 3.9, 5.2, 124), glass(m, 1, fr('l', a0), -20, -17, 3.9, 5.2, 125), boards(m, fr('l', a0), b0, b1, .5, 2.9))
    roof(m, lod, a0, a1, b0, b1, hw, .50, 1.05, None, .42, T1, 'z', up=.25, raft=1.1, caps='', lo=True); lod < 2 and skirt(m, lod, a0, a1, b0, b1, 3.55, 1.1, .42, 'f', T1, caps='', raft=.6)
    # entrance porch in front of the main house, tall gable
    e0, e1, f1 = 1.2, 7.0, z1 + 4.0; body(m, lod, e0, e1, z1, f1, 3.4, base=.45, col=WH, sides='frl' if lod < 2 else 'f'); E = fr('f', f1); bays(m, lod, E, e0, .45, 3.0, [(1.4, 'lat', 20), (3.0, 'shoji', 34), (1.4, 'lat', 20)] if lod < 2 else [(1.4, 'wall'), (3.0, 'shoji', 34), (1.4, 'wall')]); roof(m, lod, e0, e1, z1 - 1.2, f1, 3.4, .62, 1.0, None, .25 if lod < 2 else 0, T1, 'z', up=.25 if lod == 0 else 0, caps='f', raft=.8, lo=True)
    # wall and gate at the street
    W_ = fr('f', -.55); gx = 4.1; tilewall(m, max(lod, 1), W_, -hx, gx - 2.1, 1.9); tilewall(m, max(lod, 1), W_, gx + 2.1, hx, 1.9)
    gateroof(m, lod, gx, -.55, 1.85, 3.0)
    if lod < 2: lod == 0 and hsign(m, lod, fr('f', -.4), gx, 2.04, '松月屋', .34, .05, LT); noren(m, lod, E, e0 + 1.5, e1 - 1.5, 2.6, .8, .2, IND, 3, '松月屋'); lantern(m, lod, gx, 2.72, -.35, .17, .5); [lantern(m, max(lod, 1), (e0 + e1) / 2 + s * 1.75, 2.75, f1 + .6, .19, .56) for s in ((-1, 1) if lod == 0 else ())]; m.poly([(gx - 1.3, .02, -.6), (gx + 1.3, .02, -.6), (gx + 1.3, .02, f1), (gx - 1.3, .02, f1)], 'STONE', (.45, .45, .43), 2)
    if lod == 0: r = random.Random(13); [leaves(m, (a, .45, b), (.9, .5, .7), 16, r, .17) for a, b in ((-3.2, -2.4), (-8, -2.2), (9.6, -2.6))]; stonelamp(m, 1, 1.4, -3.4, 1.0); stonelamp(m, 1, 7.4, -4.0, .9)
    return m
def onsen(lod): # bath house: curved entrance gable, steam louvres on the ridge, tall chimney
    m = M(); x, D, h = 7.4, 15.0, 4.6; P = fr('f', 0); body(m, lod, -x, x, -D, 0, h, col=WH, base=.5)
    for s, k in (('r', 1), ('l', -1)):
        S = fr(s, k * x); a0, a1 = (0, D) if k > 0 else (-D, 0); lod < 2 and boards(m, S, a0, a1, .5, 2.0, .02, BR)
        if lod < 2: timber(m, lod, S, a0, a1, 2.0, h, 6, (2.05, 4.2), BR); [glass(m, 1, S, a0 + q, a0 + q + 2.0, 2.75, 3.75, 131 + int(q), .02, BR) for q in (2.8, 7.8, 10.3)]
    bays(m, lod, P, -x, .5, 3.1, [(2.6, 'glass', 133), (2.2, 'lat', 20), (2.6, 'door', 34), (2.6, 'door', 34), (2.2, 'lat', 20), (2.6, 'glass', 136)] if lod < 2 else [(4.8, 'wall'), (5.2, 'door', 34), (4.8, 'wall')], BR); beam(m, lod, P, -x, x, 3.2, .24, .1, BR); lod < 2 and timber(m, lod, P, -x, x, 3.2, h, 8, (4.3,), BR)
    skirt(m, lod, -x, x, -D, 0, 3.95, 1.3, .48, 'f', T1, wood=BR, side=.3, raft=.6) if lod < 2 else None; ry, gy, gx = roof(m, lod, -x, x, -D, 0, h, .56, 1.1, None, .40, T1, up=.28, wood=BR, raft=.6, caps='f', rh=.5, lo=True)
    karahafu(m, lod, 0, -.2, 1.5, 3.62, 3.3, 1.25, T1, BR)
    if lod < 2:
        for s in (-1, 1): m.box((s * 2.75, 1.6, 1.15), (.11, 1.65, .11), 'WOOD', BR); m.box((s * 2.75, .12, 1.15), (.2, .15, .2), 'ROCK', (.5, .5, .48))
        m.box((0, 3.32, 1.15), (3.1, .15, .11), 'WOOD', BR); qd(m, fr('f', 1.05), -2.1, 2.1, 3.46, 4.2, 0, 'SIDING', WH, 6); m.box((0, 3.85, 1.13), (.36, .22, .05), 'WOOD', (.55, .42, .16)); noren(m, lod, fr('f', 1.15), -2.55, 2.55, 3.1, 1.0, .02, IND, 6, ' ゆゆゆゆ ', WH)
        [lantern(m, lod, s * 2.35, 3.0, 1.35, .2, .6, (1, .80, .55), 30) for s in (-1, 1)]; m.box((0, .2, .6), (2.5, .22, .85), 'STONE', (.52, .51, .48), 1)
    # louvred steam tower
    z = -D / 2; body(m, lod, -2.6, 2.6, z - 1.1, z + 1.1, ry + 1.3, 'WOOD', BR, 0, ry - .7, sides='frbl' if lod < 2 else 'f'); lod < 2 and [[bx(m, fr(s, p), -2.5 if s in 'fb' else -z - 1.0 if s == 'r' else z - 1.0, 2.5 if s in 'fb' else -z + 1.0 if s == 'r' else z + 1.0, ry + .1 + k * .22, ry + .22 + k * .22, 0, .07, 'WOOD', SOOT) for k in range(5)] for s, p in (('f', z + 1.1), ('b', z - 1.1), ('r', 2.6), ('l', -2.6))]
    roof(m, max(1, lod), -2.6, 2.6, z - 1.1, z + 1.1, ry + 1.3, .5, .55, .6, 0, T1, up=0, wood=BR, lo=True)
    cx, cz, n = 4.9, -D + 2, [14, 8, 3][lod]; lathe(m, (cx, 3.5, cz), [(.62, 0), (.42, 14)], n, 'CONCRETE', (.62, .60, .56), 0, None, 'u' if lod < 2 else ''); lod < 2 and lathe(m, (cx, 16.6, cz), [(.50, 0), (.50, .25)], n, 'METAL', (.1, .08, .07), 0, None, 'ud'); lod < 2 and text(m, lambda a, y, d: (cx + a, y, cz + sqrt0(.25 - a * a) + d + .03), '松の湯', 0, 15.6, .85, .02, SOOT)
    if lod == 0: r = random.Random(14); bench(m, 0, -4.4, 0, .7, .9, .25, False); [plant(m, a, 0, .6, 1.3, r) for a in (-6.6, 6.7, 3.5)]; firewood(m, 0, P, 4.2, 6.2, 0, .9, .08, .5, 6, .15); m.cyl((-2.6, 0, 1.75), (-2.6, .5, 1.75), .02, .02, 5, 'WOOD', BR); [m.box((-x - .12, 1.1 + .0, -5 - k * .5), (.12, .3, .2), 'METAL', (.5, .5, .48)) for k in range(2)]
    return m

# ------------------------------------------------------------ country houses
def teahouse(lod): # tea ceremony hut: clay walls, round window, shingle roof, crawl-in door
    m = M(); x, D, h = 2.9, 4.6, 2.5; P = fr('f', 0); G = (.17, .145, .115); body(m, lod, -x, x, -D, 0, h, col=OC, base=.32, stone=3)
    ry, gy, gx = roof(m, lod, -x, x, -D, 0, h, .62, .85, None, .42, G, up=.14, mat='THATCH', par=0, thick=.30, wood=BR, raft=.42, wall=('SIDING', OC, 6)); skirt(m, lod, -x + 2.6, x + .4, -D, 0, 2.52, 1.35, .42, 'f', G, wood=BR, mat='THATCH', par=0, side=.1, thick=.10)
    if lod == 2: qd(m, P, 1.0, 2.2, .6, 1.9, .05, 'SHOJI', (.8, .72, .55), 22); return m
    timber(m, lod, P, -x, x, .32, h, [-x + .06, -.35, .55, x - .06], (h - .28,), BR, .10); [timber(m, lod, fr(s, k * x), *((0, D) if k > 0 else (-D, 0)), .32, h, 3, (1.35, h - .28), BR, .10) for s, k in (('r', 1), ('l', -1))]
    paper(m, lod, P, .62, 2.55, .42, 2.1, 2, 26, .25, .02, BR); n = [18, 10][lod]; c = (-1.65, 1.45); q = [(c[0] + cos(2 * pi * k / n) * .62, c[1] + sin(2 * pi * k / n) * .62) for k in range(n)]; m.poly([P(a, y, .02) for a, y in q], 'SHOJI', (.95, .88, .72), 26, [(a, y) for a, y in q])
    for k in range(n): (a, y), (b, z) = q[k], q[(k + 1) % n]; f = 1.11; g = lambda p: (c[0] + (p[0] - c[0]) * f, c[1] + (p[1] - c[1]) * f); (e, w), (i, j) = g((a, y)), g((b, z)); m.poly([P(a, y, .055), P(e, w, .055), P(i, j, .055), P(b, z, .055)], 'WOOD', BR)
    S = fr('r', x); bx(m, S, 1.2, 1.95, .62, 1.38, 0, .05, 'WOOD', LT); glass(m, lod, S, 2.7, 3.7, 1.5, 2.15, 141, .02, BR, 1); paper(m, lod, fr('l', -x), -3.4, -2.2, 1.0, 2.0, 2, 22, 0, .02, BR)
    if lod == 0:
        r = random.Random(15); deck(m, lod, P, .4, 2.75, .40, .85, BR); stones(m, lod, [(1.6, 1.8), (1.0, 2.3), (.2, 2.5)][:1], .28); [bx(m, fr('f', 1.25), a, a + .09, -.3, 2.1, -.05, .04, 'WOOD', BR, 0, 'u') for a in (-.28, 3.1)]; stonelamp(m, 1, -2.4, .95, .8); leaves(m, (-1.4, .25, .8), (.55, .3, .35), 34, r, .11)
        m.cyl((-.1, 0, .55), (-.1, .42, .55), .2, .23, 10, 'ROCK', (.5, .5, .48)); m.cyl((-.1, .62, .15), (-.1, .56, .6), .022, .018, 6, 'WOOD', (.36, .38, .16)); lantern(m, 0, -.28, 2.12, 1.32, .13, .3)
    return m
def gassho(lod): # steep thatched farmhouse, three attic floors for silkworms behind paper windows; gable to the road
    m = M(); x, D, h = 5.2, 15.0, 2.9; P = fr('f', 0); W_ = (.17, .125, .09); body(m, lod, -x, x, -D, 0, h, 'SIDING', W_, 2, .4, 3); T = (.235, .205, .155)
    ry, *_ = roof(m, lod, -x, x, -D, 0, h - .1, 1.72, .75, .95, 0, T, 'z', c=.03, up=0, mat='THATCH', par=0, thick=1.0, wood=W_, raft=0, wall=('SIDING', W_, 2))
    for s, p, sg in (('f', 0, 1), ('b', -D, -1)):
        S = fr(s, p)
        for k, (y, w) in enumerate(((3.45, 3.2), (6.0, 2.0), (8.35, .85))):
            if lod == 2 and (s == 'b' or k == 2): continue
            paper(m, lod, S, -w, w, y, y + 1.15, max(2, round(w * 2 / .8)), (22, 14, 0)[k] or 8, 0, .02, W_)
            if lod < 2: bx(m, S, -w - .7, w + .7, y - .32, y - .18, 0, .12, 'WOOD', W_); post(m, lod, S, -w - .25, y - .3, y + 1.4, .14, .06, W_); post(m, lod, S, w + .25, y - .3, y + 1.4, .14, .06, W_)
        if lod < 2: skirt(m, lod, -x, x, -D, 0, h + .22, 1.05, .32, s, T, wood=W_, mat='THATCH', par=0, thick=.16, raft=.45, side=.15)
    bays(m, lod, P, -x, .4, h - .15, [(2.4, 'shoji', 26), (2.2, 'door', 28), (2.8, 'shoji', 26), (3.0, 'amado', (.22, .17, .125))], W_); beam(m, lod, P, -x, x, h - .1, .2, .1, W_)
    for s, k in (('r', 1), ('l', -1)):
        S = fr(s, k * x); a0 = 0 if k > 0 else -D; lod < 2 and (timber(m, lod, S, a0, a0 + D, .4, h - .3, 8, (1.3,), W_, .14), [paper(m, lod, S, a0 + q, a0 + q + 1.9, .95, 2.15, 2, 16, 0, .025, W_) for q in (2.1, 7.7, 11.4)])
    if lod == 0:
        r = random.Random(16); firewood(m, 0, P, 2.4, 4.9, 0, 1.3, .1, .45, 8, .16); m.box((-1.7, .15, .5), (.9, .16, .35), 'ROCK', (.5, .5, .48))
        for k in range(9): m.cyl((-4.9 + k * .28, 2.35, .55), (-4.9 + k * .28, 1.8 + .1 * (k % 3), .55), .045, .015, 5, 'WOOD', (.62, .32, .08)) # persimmons and roots drying
        m.cyl((-5.05, 2.36, .55), (-2.5, 2.36, .55), .02, .02, 5, 'WOOD', LT); barrel(m, 0, -.2, 0, .55, .3, .6); lantern(m, 0, -.55, 2.42, .6, .17, .46)
    return m
def minka(lod): # low thatched house, hipped roof with small gables, veranda along the front
    m = M(); x, D, h = 7.2, 8.6, 3.2; P = fr('f', 0); T = (.27, .23, .165); body(m, lod, -x, x, -D, 0, h, col=OC, base=.4, stone=3)
    ry, gy, gx = roof(m, lod, -x, x, -D, 0, h, .98, 1.1, None, .72, T, c=-.10, up=0, mat='THATCH', par=0, thick=.52, wood=BR, raft=.55, wall=('WOOD', SOOT, 0), go=.35)
    bays(m, lod, P, -x, .5, 2.45, [(2.6, 'wall'), (2.2, 'door', 26), (2.8, 'shoji', 28), (2.8, 'shoji', 28), (2.0, 'shoji', 6), (2.0, 'amado', OLD)], BR); beam(m, lod, P, -x, x, 2.52, .18, .08, BR); deck(m, lod, P, -2.35, x - .1, .48, 1.0, OLD)
    for s, k in (('r', 1), ('l', -1)): S = fr(s, k * x); a0 = 0 if k > 0 else -D; lod < 2 and (timber(m, lod, S, a0, a0 + D, .4, h, 4, (1.3,), BR), boards(m, S, a0, a0 + D, .4, 1.25, .02, BR), glass(m, lod, S, a0 + 2.6, a0 + 4.2, 1.5, 2.4, 151, .02, BR, 2, 1))
    if lod < 2: glass(m, lod, P, -x + .7, -x + 1.9, 1.35, 2.2, 152, .02, BR, 2, 1); [m.box((a, 1.25, .72), (.055, 1.25, .055), 'WOOD', BR) for a in (-2.3, .5, 3.4, x - .15)]
    if lod == 0:
        r = random.Random(17); m.box((-3.5, .14, .5), (.9, .16, .35), 'ROCK', (.5, .5, .48)); firewood(m, 0, P, -x + .15, -x + 2.4, 0, 1.0, .06, .45, 9, .15); barrel(m, 0, -4.75, 0, .6, .32, .7); lathe(m, (1.6, .48, .55), [(.22, 0), (.34, .1), (.32, .12)], 10, 'WOOD', STRAW, 0, None, 'u'); [m.cyl((3.9 + k * .22, 2.5, .5), (3.9 + k * .22, 2.0, .5), .05, .02, 5, 'WOOD', (.62, .5, .3)) for k in range(6)]
        [plant(m, a, .0, 1.3, 1.1, r) for a in (-2.6, 6.7)]; lantern(m, 0, -2.4, 2.38, .5, .15, .4); plant(m, .2, ry + .3, -D / 2, .7, r, 14, pot=False); plant(m, -1.2, ry + .3, -D / 2, .5, r, 12, pot=False)
    return m
def farm(lod): # tiled farmhouse: big roof, lower roof around the veranda, entrance hall with its own gable
    m = M(); x, D, h1, h2 = 8.2, 10.5, 2.75, 4.5; P = fr('f', 0); u = x - 1.0; body(m, lod, -x, x, -D, 0, 2.95, 'SIDING', (.92, .90, .84), 3, .45, 3); body(m, lod, -u, u, -D + 1, -1.2, h2, 'SIDING', (.92, .90, .84), 3, 2.9, sides='frbl' if lod < 2 else 'f')
    bays(m, lod, P, -x, .5, h1 - .1, [(2.0, 'wall'), (3.0, 'shoji', 26), (3.0, 'shoji', 28), (3.0, 'shoji', 6), (1.4, 'amado', BR), (4.0, 'wall')], BR); beam(m, lod, P, -x, x, h1, .18, .08, BR); deck(m, lod, P, -6.1, 3.0, .5, 1.05, BR)
    skirt(m, lod, -u, u, -D + 1, -1.2, 3.98, 2.15, .92, 'frbl', T3, wood=BR, caps='f', raft=.6)
    if lod < 2: U = fr('f', -1.2); timber(m, lod, U, -u, u, 3.9, h2, 8, (4.42,), BR)
    ry, gy, gx = roof(m, lod, -u, u, -D + 1, -1.2, h2, .55, 1.0, None, .45, T3, up=.16, wood=BR, raft=.6, caps='f', rh=.55, rw=.2, lo=True)
    E = fr('f', 1.25); body(m, lod, 4.0, 7.2, -.2, 1.25, 2.9, 'SIDING', (.92, .90, .84), 3, .3, 3, sides='frl' if lod < 2 else 'f'); bays(m, lod, E, 4.0, .3, 2.6, [(3.2, 'door', 30)], BR); roof(m, lod, 4.0, 7.2, -1.6, 1.0, 2.85, .52, .45, .5, 0, T3, 'z', up=0, wood=BR, raft=.5, caps='rl', wall=('SIDING', (.92, .90, .84), 3), lo=True)
    for s, k in (('r', 1), ('l', -1)): S = fr(s, k * x); a0 = 0 if k > 0 else -D; lod < 2 and (timber(m, lod, S, a0, a0 + D, .45, 2.8, 5, (1.35,), BR), boards(m, S, a0, a0 + D, .45, 1.3, .02, BR), [glass(m, lod, S, a0 + q, a0 + q + 1.6, 1.5, 2.45, 161 + int(q), .02, BR, 2, 1) for q in (2.5, 6.6)])
    lod < 2 and glass(m, lod, P, -x + .45, -x + 1.7, 1.2, 2.3, 165, .02, BR, 2, 1)
    if lod == 0:
        r = random.Random(18); [m.box((a, 1.3, 1.0), (.06, 1.42, .06), 'WOOD', BR) for a in (-6.0, -3.1, -.1, 2.9)]; m.box((5.6, .10, 1.42), (1.2, .12, .08), 'ROCK', (.5, .5, .48)); A.aircon(m, x + .25, 0, -8.6, pi / 2); [plant(m, a, .0, 1.3, 1.2, r) for a in (-7.6, -6.7, 3.4)]; lantern(m, 0, 4.0 - .12, 2.35, 1.35, .13, .34); m.cyl((-2.0, 2.4, 1.18), (1.6, 2.4, 1.18), .02, .02, 5, 'WOOD', (.36, .38, .16)); [both(m, [(a, 1.5, 1.2), (a + .55, 1.5, 1.2), (a + .55, 2.41, 1.18), (a, 2.41, 1.18)], 'SIDING', c, 6) for a, c in ((-1.7, WH), (-1.0, (.2, .32, .5)), (.3, KON))]
    return m
def cottage(lod): # low boarded house with a wide hipped roof and one glowing window band (dusk picture)
    m = M(); x, D, h = 5.6, 7.4, 2.95; P = fr('f', 0); C = (.24, .145, .085); body(m, lod, -x, x, -D, 0, h, 'SIDING', C, 0, .45, 3); ry, *_ = roof(m, lod, -x, x, -D, 0, h, .42, 1.3, None, 1, (.115, .10, .092), up=.05, wood=C, mat='KAWARA', raft=.45, caps='f', rh=.26)
    for a0, a1, g in ((-4.7, -1.2, 40), (2.0, 4.8, 34)): paper(m, lod, P, a0, a1, 1.2, 2.45, round((a1 - a0) / .85), g, 0, .02, C, (1, .80, .50))
    paper(m, lod, P, -.55, 1.15, .5, 2.45, 2, 24, .5, .02, C)
    for s, k in (('r', 1), ('l', -1)): S = fr(s, k * x); a0 = 0 if k > 0 else -D; lod < 2 and (timber(m, lod, S, a0, a0 + D, .45, h, 3, (), C), paper(m, lod, S, a0 + 1.4, a0 + 3.4, 1.2, 2.3, 2, 30, 0, .02, C, (1, .80, .50)))
    lod < 2 and (timber(m, lod, P, -x, x, .45, h, [-x + .06, -.75, 1.35, x - .06], (h - .3,), C), glass(m, lod, fr('b', -D), -1, 1, 1.2, 2.2, 171, .02, C, 2))
    if lod == 0: r = random.Random(19); deck(m, 0, P, -4.9, 1.5, .45, .95, OLD); firewood(m, 0, P, 3.0, 5.3, 0, 1.0, .06, .45, 10, .15); [leaves(m, (a, .3, .8), (.6, .4, .4), 40, r, .14) for a in (2.3, -5.4)]; m.cyl((3.2, ry - 1.0, -4.8), (3.2, ry + .7, -4.8), .10, .10, 8, 'GALV'); m.cyl((3.2, ry + .75, -4.8), (3.2, ry + .95, -4.8), .19, .04, 8, 'GALV'); lantern(m, 0, 1.45, 2.6, .8, .15, .4)
    return m
def barn(lod): # farm barn: open bay for the tractor, hay loft, rusty iron over the old thatch
    m = M(); x, D, h = 5.4, 8.4, 3.5; P = fr('f', 0); O = (.23, .20, .17); a = .3; body(m, lod, -x, x, -D, 0, h, 'SIDING', O, 2, .3, 3, sides='rbl'); qd(m, P, -x, a, .3 if lod < 2 else -2.5, h, 0, 'SIDING', O, 2, 'y'); ru = (.30, .155, .10)
    roof(m, lod, -x, x, -D, 0, h, 1.0, .75, None, .62, ru, c=-.05, up=0, mat='RUST', par=1, thick=.12, wood=O, raft=.6, wall=('SIDING', O, 2), go=.3)
    if lod == 2: qd(m, P, a, x, 0, 3.0, 0, 'WOOD', SOOT); return m
    qd(m, P, -x - .05, a, -2.5, .3, .05, 'STONE', (.46, .45, .42), 3); I = fr('f', -5.5); qd(m, I, a, x, 0, h, 0, 'SIDING', (.10, .08, .065), 2, 'y'); m.poly([(a, 0, 0), (a, 0, -5.5), (a, h, -5.5), (a, h, 0)], 'SIDING', (.12, .10, .08), 2); m.poly([(x - .06, 0, -5.5), (x - .06, 0, 0), (x - .06, h, 0), (x - .06, h, -5.5)], 'SIDING', (.12, .10, .08), 2); m.poly([(a, .02, 0), (x, .02, 0), (x, .02, -5.5), (a, .02, -5.5)], 'ROCK', (.3, .27, .22)); m.poly([(a, 2.9, -5.5), (x, 2.9, -5.5), (x, 2.9, 0), (a, 2.9, 0)], 'WOOD', O); bx(m, P, a, x, 2.85, h + .05, -.12, .03, 'WOOD', O, 0, '')
    m.poly([(a, -2.5, .02), (x, -2.5, .02), (x, .02, .02), (a, .02, .02)], 'STONE', (.46, .45, .42), 3); [m.box((b, 1.45, -.05), (.10, 1.5, .10), 'WOOD', O) for b in (a, x - .1)]; beam(m, lod, P, -x, a, 2.75, .16, .06, O); timber(m, lod, P, -x, a, .3, h, 3, (), O, .15, .05); boards(m, P, -4.3, -2.2, .35, 2.45, .075, (.30, .25, .20)); lod == 0 and [bx(m, P, -4.3, -2.2, y, y + .1, .075, .11, 'WOOD', O) for y in (.6, 2.1)]
    if lod == 0:
        r = random.Random(20)
        for k in range(9): m.box((x - 1.0 - (k % 3) * .95 * (k < 6), .22 + (k // 3) * .42, -4.6 + r.uniform(-.1, .1)), (.44, .2, .5), 'THATCH', STRAW, 0, r.uniform(-.08, .08))
        m.box((1.9, .62, -2.2), (.42, .28, .9), 'METAL', (.42, .06, .04)); m.box((1.9, 1.0, -2.75), (.30, .05, .28), 'RUBBER', (.05, .05, .05), 1); [m.cyl((1.9 + s * .52 - .12 * s, q, z), (1.9 + s * .52 + .12 * s, q, z), q, q, 14, 'RUBBER', (.05, .05, .05), 1) for s in (-1, 1) for q, z in ((.52, -2.8), (.30, -1.45))]; m.cyl((1.9, .9, -2.0), (1.9, 1.25, -2.3), .02, .02, 5, 'METAL', SOOT); m.cyl((1.9, 1.25, -2.33), (1.9, 1.27, -2.29), .18, .18, 10, 'METAL', SOOT)
        for k in range(5): z = k * .13; m.cyl((-1.5 + z, 0, .32), (-1.55 + z, 1.6 + .2 * (k % 3), .07), .02, .02, 5, 'WOOD', LT)
        m.box((-1.2, 1.55, .12), (.12, .2, .02), 'RUST', (.35, .2, .13)); [m.box((-4.9, .2 + k * .3, .5), (.30, .14, .42), 'PLASTIC', [(.30, .22, .05), (.05, .13, .26), (.26, .20, .06)][k]) for k in range(3)]; firewood(m, 0, fr('r', x), 1.0, 4.4, 0, 1.5, .06, .5, 12, .17); m.cyl((-2.0, 2.55, .12), (-2.0, 2.9, .12), .17, .10, 8, 'WOOD', STRAW); [leaves(m, (-x + .1, .4, -a_), (.3, .5, .7), 20, r, .16) for a_ in (2, 5)]
    return m
def mill(lod): # water mill: undershot wheel at the right side, flume on trestles
    m = M(); x, D, h = 3.0, 6.0, 2.9; P = fr('f', 0); T = (.25, .215, .155); body(m, lod, -x, x, -D, 0, h, 'SIDING', (.20, .15, .11), 0, .6, 3); C = (.13, .09, .062)
    ry, *_ = roof(m, lod, -x, x, -D, 0, h, .95, .7, None, .7, T, 'z', c=-.06, up=0, mat='THATCH', par=0, thick=.5, wood=C, raft=.5, wall=('WOOD', SOOT, 0), go=.3)
    bays(m, lod, P, -x, .6, 2.65, [(1.7, 'bd', (.24, .18, .13)), (1.9, 'door', 24), (2.4, 'glass', 181)], C); S = fr('r', x); wx, wz, wy, R_ = x + .75, -3.1, 1.55, 1.95; n = [20, 12, 7][lod]
    if lod == 2: q = [V(wx + .36, wy + R_ * cos(2 * pi * k / n), wz + R_ * sin(2 * pi * k / n)) for k in range(n)]; both(m, q, 'WOOD', C); [both(m, [q[k], q[(k + 1) % n], q[(k + 1) % n] - V(.72, 0, 0), q[k] - V(.72, 0, 0)], 'WOOD', C) for k in range(0)]; return m
    for s in (-1, 1): # two rims with a flat ring
        X = wx + s * .36; p = lambda k, r_, X=X: V(X, wy + r_ * cos(2 * pi * k / n), wz + r_ * sin(2 * pi * k / n))
        for k in range(n):
            q = [p(k, R_), p(k + 1, R_), p(k + 1, R_ - .28), p(k, R_ - .28)]; both(m, q if s < 0 else q[::-1], 'WOOD', C)
            if lod == 0 and s > 0: both(m, [V(wx - .36, *p(k, R_)[1:]), V(wx + .36, *p(k, R_)[1:]), V(wx + .36, *p(k + .35, R_ - .28)[1:]), V(wx - .36, *p(k + .35, R_ - .28)[1:])], 'WOOD', BR)
            if s > 0: both(m, [V(wx - .36, *p(k, R_ - .28)[1:]), V(wx + .36, *p(k, R_ - .28)[1:]), V(wx + .36, *p(k + 1, R_ - .28)[1:]), V(wx - .36, *p(k + 1, R_ - .28)[1:])], 'WOOD', C)
        if lod < 2: [m.cyl(p(k * n / 8, .1), p(k * n / 8, R_ - .15), .05, .05, 4, 'WOOD', C, caps=False) for k in range(8)]
    m.cyl((x - .1, wy, wz), (wx + .75, wy, wz), .11, .11, [10, 5, 4][lod], 'WOOD', C)
    if lod < 2:
        m.box((wx + .72, wy / 2 - .7, wz), (.13, wy / 2 + .6, .2), 'WOOD', C); fy = wy + R_ + .12 # flume
        m.box((wx, fy, -7.0 + .1), (.34, .03, 3.6), 'WOOD', C); [m.box((wx + s * .34, fy + .15, -6.9), (.03, .18, 3.6), 'WOOD', C) for s in (-1, 1)]; m.poly([(wx - .31, fy + .17, -3.3), (wx + .31, fy + .17, -3.3), (wx + .31, fy + .17, -10.5), (wx - .31, fy + .17, -10.5)], 'WATER'); [m.box((wx + s * .4, fy / 2 - 1.2, z), (.07, fy / 2 + 1.2, .07), 'WOOD', C) for s in (-1, 1) for z in (-6.2, -8.4, -10.2)]
        m.poly([(wx - .28, fy - .1 - .4, wz + .9), (wx + .28, fy - .1 - .4, wz + .9), (wx + .28, fy + .17, -3.29), (wx - .28, fy + .17, -3.29)], 'FALLS', (1, 1, 1), 0, [(0, 1), (.56, 1), (.56, 0), (0, 0)]); m.poly([(wx - .8 + .1, .03, wz + 2.3), (wx + .75, .03, wz + 2.3), (wx + .75, .03, wz - 2.3), (wx - .7, .03, wz - 2.3)], 'WATER')
        [m.box((wx + s * .85, -.55, wz), (.12, .72, 2.5), 'STONE', (.42, .42, .39), 3) for s in (1,)]; glass(m, lod, fr('l', -x), -3.6, -2.4, 1.4, 2.3, 183, .02, C, 2, 1)
    if lod == 0:
        r = random.Random(21); m.box((-.35, .22, .45), (.8, .2, .35), 'ROCK', (.5, .5, .48)); [m.cyl((-2.7 + k * .45, 0, .5), (-2.7 + k * .45, .62, .5), .2, .16, 8, 'THATCH', STRAW) for k in range(3)]; [leaves(m, (a, .2, b), (.35, .35, .6), 26, r, .14) for a, b in ((-3.2, -2), (-3.2, -4.4), (2.2, .6))]; hsign(m, 0, P, -.35, 2.66 - .02, '米屋', .3, .5 - .3, LT)
    return m
def samurai(lod): # residence behind a plastered wall with a roofed gate
    m = M(); hx, D = 10.0, 20.0; W_ = fr('f', -.6); gx = -3.0; tilewall(m, lod, W_, -hx, gx - 1.75, 2.1, OC, T1); tilewall(m, max(lod, 1), W_, gx + 1.75, hx, 2.1, OC, T1)
    for s, p in (('r', hx - .3), ('l', -hx + .3)): tilewall(m, max(lod, 1), fr(s, p), *((1.0, D - 1) if s == 'r' else (-D + 1, -1.0)), 2.1, OC, T1) if lod < 2 else None
    gateroof(m, lod, gx, -.6, 1.55, 3.0, 1.25, T1, DK, .6, .16); lod < 2 and [m.box((gx + s * 1.42, 1.3, -1.15), (.045, 1.25, .62), 'SIDING', DK, 2) for s in (-1, 1)]
    x0, x1, z0, z1, h = -7.6, 7.8, -D + 1.2, -7.0, 3.35; P = fr('f', z1); body(m, lod, x0, x1, z0, z1, h, base=.5, col=WH); bays(m, lod, P, x0, .55, 2.65, [(2.4, 'lat', 14), (3.2, 'shoji', 28), (3.2, 'shoji', 28), (3.2, 'shoji', 12), (3.4, 'amado', BR)] if lod < 2 else [(5.6, 'wall'), (6.4, 'shoji', 28), (3.4, 'wall')]); beam(m, lod, P, x0, x1, 2.75, .18, .08); deck(m, lod, P, -5.0, x1 - .1, .55, 1.1, BR)
    for s, p in (('r', x1), ('l', x0)): a0, a1 = (-z1, -z0) if s == 'r' else (z0, z1); S = fr(s, p); lod < 2 and (boards(m, S, a0, a1, .5, 1.5), timber(m, lod, S, a0, a1, .5, h, 5, (1.55,)), glass(m, 1, S, a0 + 3, a0 + 5, 1.7, 2.6, 191))
    roof(m, lod, x0, x1, z0, z1, h, .56, 1.45, None, .5, T1, up=.3, caps='f', rh=.6, rw=.21, raft=.9, lo=True)
    e0, e1, f1 = -6.4, -2.2, -4.2; body(m, lod, e0, e1, z1, f1, 3.0, base=.5, sides='frl') if lod < 2 else None; lod < 2 and bays(m, lod, fr('f', f1), e0, .5, 2.7, [(.8, 'koshi', 16), (2.6, 'shoji', 32), (.8, 'koshi', 16)]); roof(m, lod, e0, e1, z1 - .8, f1, 3.0, .6, .85, None, .28 if lod < 2 else 0, T1, 'z', up=.22, caps='f', raft=.5, lo=True) # entrance hall
    if lod < 2: m.poly([(gx - 1.2, .02, f1), (gx - 1.2, .02, -.6), (gx + 1.2, .02, -.6), (gx + 1.2, .02, f1)], 'STONE', (.45, .45, .43), 2); m.box(((e0 + e1) / 2, .2, f1 + .35), (1.4, .2, .35), 'ROCK', (.5, .5, .48))
    if lod == 0: r = random.Random(22); stonelamp(m, 1, -.6, -3.2, 1.1); [leaves(m, (a, .5, b), (1.0, .6, .8), 28, r, .19) for a, b in ((2.4, -2.6), (6.6, -3.0), (4.6, -4.4))]; lantern(m, 0, gx, 2.42, -.55, .19, .5); bx(m, fr('f', -.44), gx + 1.42, gx + 1.68, 1.5, 2.1, 0, .03, 'WOOD', LT); text(m, fr('f', -.44), '大井', gx + 1.55, 2.08, .24, .045)
    return m
def nagaya(lod): # long gatehouse with a passage wide enough to drive through
    m = M(); x, D, h, g = 8.4, 4.8, 3.9, 1.9; P = fr('f', 0); top = 3.45
    for a0, a1 in ((-x, -g), (g, x)):
        body(m, lod, a0, a1, -D, 0, h, base=.5, stone=1); Q = P
        for s, p, b0, b1 in (('f', 0, a0, a1), ('b', -D, -a1, -a0), ('r', a1, 0, D), ('l', a0, -D, 0)): S = fr(s, p); boards(m, S, b0, b1, .5, 2.0, .02 if lod < 2 else .05) if lod < 2 or s in 'f' else None; lod < 2 and (beam(m, lod, S, b0, b1, 2.04, .1, .06), timber(m, lod, S, b0, b1, .5, h, 4 if s in 'fb' else 3, (), DK, .13, .055))
        c = (a0 + a1) / 2; lattice(m, lod, P, c - .8, c + .8, 2.3, 3.05, .12, 18, .03, DK, 2); lod < 2 and glass(m, lod, fr('b', -D), -c - .8, -c + .8, 1.4, 2.4, 201, .03, DK, 2, 1)
    qd(m, P, -g, g, top, h, 0, 'SIDING', WH, 6, 'y'); qd(m, fr('b', -D), -g, g, top, h, 0, 'SIDING', WH, 6, 'y'); m.poly([(-g, top, -D), (g, top, -D), (g, top, 0), (-g, top, 0)], 'WOOD', DK)
    if lod < 2:
        for s in (-1, 1): m.box((s * (g - .02), 1.7, -.8), (.16, 1.75, .19), 'WOOD', DK); m.box((s * (g - .19), 1.72, -1.9), (.05, 1.6, .85), 'SIDING', BR, 2); lod == 0 and [m.box((s * (g - .25), y, -1.9), (.02, .05, .85), 'METAL', SOOT) for y in (.7, 1.8, 2.8)]
        m.box((0, top - .16, -.8), (g + .1, .18, .16), 'WOOD', DK); beam(m, lod, P, -x, x, top + .02, .16, .08)
        m.poly([(-g, .02, .3), (g, .02, .3), (g, .02, -D - .3), (-g, .02, -D - .3)], 'STONE', (.45, .45, .43), 2); [lantern(m, lod, s * (g + .35), 3.05, .5, .2, .56) for s in (-1, 1)]
    roof(m, lod, -x, x, -D, 0, h, .58, 1.0, None, .46, T1, up=.22, caps='f', rh=.5, rw=.19)
    if lod == 0: r = random.Random(23); [m.box((s * (g + .3), .2, .3), (.2, .28, .2), 'ROCK', (.5, .5, .48)) for s in (-1, 1)]; hsign(m, 0, P, 0, top + .05 + .06, '大石', .27, .13, LT); plant(m, -x + .5, 0, .45, 1.3, r); [barrel(m, 0, x - .6 - k * .62, 0, .4, .28, .6) for k in range(2)]
    return m
def rest(lod): # roadside rest stop: long open hall, shop, drinks, toilets
    m = M(); x, D, h = 9.0, 8.5, 3.3; P = fr('f', 0); z = -2.6; C = BR; I = fr('f', z); body(m, lod, -x, x, -D, z, h, base=.2, col=CR); y = .18
    bx(m, P, -x, x, -2.5, y, z, 0, 'STONE', (.48, .47, .45), 1, 'b' if lod < 2 else 'blr'); bays(m, lod, I, -x, y, 2.85, [(5.4, 'shop', 23), (2.4, 'door', 34), (3.6, 'glass', 211), (3.3, 'bd', LT), (3.3, 'bd', LT)], C); beam(m, lod, I, -x, x, 2.95, .2, .08, C)
    ry, *_ = roof(m, lod, -x, x, -D, 0, h, .46, 1.2, 1.1, 0, T4, up=0, wood=C, raft=.45, caps='f', wall=('SIDING', (.24, .16, .10), 2), rh=.42)
    for a in lin(-x + .15, x - .15, 6): m.box((a, 1.75, -.15), (.10, 1.58, .10), 'WOOD', C) if lod < 2 else None
    if lod < 2:
        m.box((0, h - .12, -.15), (x, .13, .09), 'WOOD', C); hsign(m, lod, P, -3.0, 2.62 + .1, '山の茶屋', .55, .28, LT); noren(m, lod, I, -3.55, -1.3, 2.35, .6, .3, IND, 4, '茶 屋 '); [bench(m, lod, a, y, -1.9, .85, .24, False, LT) for a in (1.2, 3.3)]
        for a, c in ((4.45, (.03, .10, .35)), (7.75, (.55, .05, .05))): bx(m, I, a + .45, a + 1.25, y, 2.3, .02, .06, 'WOOD', C); bx(m, I, a + .5, a + 1.2, 1.35, 2.1, .06, .08, 'SIDING', c, 6)
        [m.box((-x + .9 + k * 1.02, y + .92, z + .45), (.46, .92, .38), 'METAL', c) for k, c in enumerate(((.75, .76, .76), (.55, .05, .04)))]; [qd(m, fr('f', z + .83), -x + .52 + k * 1.02, -x + 1.28 + k * 1.02, y + .95, y + 1.68, .012, 'SIGN', (1, 1, 1), 34, sign_uv(4, k)) for k in (0, 1)] # drink machines
        for a in (-x + 1.6, 0, x - 1.6): m.box((a, 2.98, -1.2), (.5, .03, .06), 'EMISSIVE', (1, .86, .62), 60)
    if lod == 0: r = random.Random(24); [m.box((.2 + 2.0 * k, y + .35, -.65), (.42, .03, .42), 'WOOD', LT) for k in (0, 1)]; [m.box((.2 + 2.0 * k, y + .17, -.65), (.06, .17, .06), 'WOOD', C) for k in (0, 1)]; [plant(m, a, y, -.5, 1.2, r) for a in (-x + .5, x - .5, -4.4)]; nob(m, 0, -5.6, .9, RED, '茶'); nob(m, 0, 5.9, .9, IND, '米'); m.box((-3.9, y + .45, z + .4), (.3, .45, .25), 'METAL', (.12, .25, .16)); [barrel(m, 0, 6.3 + k * .7, y, -.55, .28, .55) for k in range(2)]
    return m
def tower(lod): # fire watch tower of round logs with a bell under a small roof
    m = M(); C = OLD; H = 8.6; c = (0, -1.3); b, t = 1.25, .72; n = [8, 5, 4][lod]; L = lambda sx, sz, y: V(sx * (b + (t - b) * y / H), y, c[1] + sz * (b + (t - b) * y / H)); Q = [(-1, 1), (1, 1), (1, -1), (-1, -1)]
    for q in Q: m.cyl(L(*q, -2.5), L(*q, H + 2.05), .13, .09, n, 'WOOD', C, caps=False); lod == 0 and m.box((q[0] * b, .06, c[1] + q[1] * b), (.3, .16, .3), 'ROCK', (.5, .5, .48))
    if lod == 2: m.box((0, H, c[1]), (1.15, .08, 1.15), 'WOOD', C, 0, 0, ''); roof(m, 2, -.9, .9, c[1] - .9, c[1] + .9, H + 2.05, .7, .45, None, 1, T2, up=0); return m
    for i, y in enumerate((.9, 3.0, 5.1, 7.2)):
        for q, w in zip(Q, Q[1:] + Q[:1]):
            m.cyl(L(*q, y), L(*w, y), .055, .055, [6, 4][lod], 'WOOD', C, caps=False)
            if i < 3: m.cyl(L(*q, y), L(*w, y + 2.1), .035, .035, [5, 3][lod], 'WOOD', C, caps=False); lod == 0 and m.cyl(L(*w, y) + V(0, .001, 0), L(*q, y + 2.1), .035, .035, 5, 'WOOD', C, caps=False)
    m.box((0, H, c[1]), (1.2, .05, 1.2), 'WOOD', C); [railing(m, lod, fr(s, p), *a, H + .05, .85, 0, C, .2) for s, p, a in (('f', c[1] + 1.12, (-1.12, 1.12)), ('b', c[1] - 1.12, (-1.12, 1.12)), ('r', 1.12, (-c[1] - 1.12, -c[1] + 1.12)), ('l', -1.12, (c[1] - 1.12, c[1] + 1.12)))]
    roof(m, lod, -.78, .78, c[1] - .78, c[1] + .78, H + 2.0, .72, .55, None, 1, T2, up=.12, wood=C, raft=.3, caps='frbl'); top = H + 2.0 + 1.33 * .72; lathe(m, (0, top - .12, c[1]), [(.17, 0), (.2, .16), (.08, .3), (.13, .42), (.01, .62)] if lod == 0 else [(.17, 0), (.01, .6)], [8, 5][lod], 'KAWARA', T2, 0, None)
    lathe(m, (0, H + 1.15, c[1]), [(.20, 0), (.19, .12), (.16, .38), (.05, .48)], [12, 6][lod], 'METAL', (.10, .16, .13), 0, None); m.cyl((0, H + 1.6, c[1]), (0, H + 2.05, c[1]), .015, .015, 4, 'METAL', SOOT, caps=False)
    for s in (-1, 1): m.cyl((s * .22, -.3, b + c[1] + .12), (s * .22, H + .9, t + c[1] + .42), .035, .03, [6, 3][lod], 'WOOD', C, caps=False)
    for k in range([26, 9][lod]): f = (k + 1) / [27, 10][lod]; y = -.3 + f * (H + 1.0); zz = b + c[1] + .12 + (t - b + .30) * (y + .3) / (H + 1.2); m.cyl((-.24, y, zz), (.24, y, zz), .02, .02, [5, 3][lod], 'WOOD', LT, caps=False)
    if lod == 0: m.box((0, H + .8, c[1] + .5), (.03, .22, .03), 'WOOD', LT); bx(m, fr('f', c[1] + 1.14), -.7, .7, H - .55, H - .1, 0, .04, 'WOOD', (.72, .70, .64)); text(m, fr('f', c[1] + 1.14), '中田', 0, H - .15, .36, .055, RED, False)
    return m
def ruin(lod): # abandoned house: sagging roof with holes, broken paper, climbers
    m = M(); x, D, h = 5.0, 7.8, 2.9; P = fr('f', 0); O = (.20, .175, .145); r = random.Random(25); body(m, lod, -x, x, -D, 0, h, col=(.50, .44, .33), base=.4, stone=3); g = (.33, .46, .20)
    ry, *_ = roof(m, lod, -x, x, -D, 0, h, .56, 1.0, .6, 0, (.13, .125, .11), sag=.34, up=0, wood=O, raft=.5, caps='', wall=('SIDING', O, 2), orn=False)
    bays(m, lod, P, -x, .45, 2.4, [(2.2, 'amado', O), (2.6, 'shoji', 0), (2.2, 'dark'), (3.0, 'bd', O)], O); beam(m, lod, P, -x, x, 2.5, .18, .07, O); run = (D + 2) / 2; H = run * .56; S = Slope(fr('f', 1.0), run, h + .15 - H * (.8 / run + .2 / run ** 2), H, lambda t: -x - .6, lambda t: x + .6, .2, 0, 1, .34)
    for a0, a1, t0, t1 in ((-3.4, -1.3, .34, .72), (1.8, 3.0, .10, .36)): # tiles have slid off, boards and dark holes show
        S.sheet(m, [t0, (t0 + t1) / 2, t1], [0, 1], 'WOOD', (.10, .08, .06), 0, .02, lo=lambda t: a0, hi=lambda t: a1)
        if lod < 2: S.sheet(m, [t0 + .08, t1 - .1], [0, 1], 'WOOD', SOOT, 0, .04, lo=lambda t: a0 + .4, hi=lambda t: a1 - .5); lod == 0 and [sweep(m, [S.at(a, t0, .05), S.at(a + .1, t1, .05)], board(.03, -.03, .03), 'WOOD', O) for a in lin(a0 + .1, a1 - .1, 4)]
    if lod == 2: return m
    [timber(m, lod, fr(s, k * x), *((0, D) if k > 0 else (-D, 0)), .4, h, 4, (1.3,), O) for s, k in (('r', 1), ('l', -1))]; [qd(m, P, a, a + w, y, y + v, .05, 'WOOD', SOOT) for a, w, y, v in ((-2.0, .5, 1.3, .55), (-1.2, .32, .95, .8), (-.75, .28, 1.75, .3))]; q = 150 if lod == 0 else 45; z = .15 if lod == 0 else .27
    leaves(m, (x, 1.7, -1.2), (.20, 1.7, 1.6), q, r, z, g); leaves(m, (x - 1.2, 3.35, .55), (1.4, .28, .55), q // 2, r, z, g); leaves(m, (-x, .7, -4), (.35, .9, 2.4), q, r, z, g); leaves(m, (-3.6, .35, .9), (1.3, .5, .5), q // 2, r, z, g); leaves(m, (2.4, .35, .8), (1.6, .5, .45), q // 2, r, z, g)
    if lod == 0:
        m.box((-.2, 1.2, .5), (.95, .03, .06), 'WOOD', O, 0, .4); m.cyl((2.6, 0, 1.0), (2.2, 2.7, .75), .06, .06, 6, 'WOOD', O); m.box((1.3, .10, .75), (.75, .02, .45), 'WOOD', O, 0, .5); [m.box((-3.0 + r.uniform(-1, 1.6), .03, 1.1 + r.uniform(-.3, .3)), (.13, .03, .14), 'KAWARA', T1, 0, r.uniform(0, 3)) for k in range(9)]; barrel(m, 0, 4.4, 0, .7, .3, .55, O); [plant(m, a, 0, 1.2, 2.0, r, 18, (.48, .52, .24), False) for a in (-4.6, -1.5, .3, 3.7)]
        for a, t in ((-.6, .2), (1.0, .55), (3.4, .8), (-4.2, .15)): v = S.at(a, t); plant(m, v.x, v.y, v.z, 1.0, r, 9, (.46, .50, .22), False)
    return m
def hut(lod): # mountain tea stall: open front, board roof held down with stones
    m = M(); x, D, h = 3.3, 4.6, 2.75; P = fr('f', 0); C = OLD; z = -1.9; body(m, lod, -x, x, -D, z, h, 'SIDING', C, 0, .3, 3); bx(m, P, -x, x, -2.5, .16, z, 0, 'STONE', (.46, .45, .42), 3, 'b')
    ry, *_ = roof(m, lod, -x, x, -D, 0, h, .36, .8, .6, 0, (.21, .19, .165), c=0, up=0, mat='WOOD', par=0, thick=.10, wood=C, raft=.5, wall=('SIDING', C, 0)); I = fr('f', z); bays(m, lod, I, -x, .3, 2.5, [(2.4, 'shoji', 28), (2.0, 'dark'), (2.2, 'shoji', 26)], C)
    if lod == 2: return m
    [m.box((s * (x - .1), 1.4, -.12), (.07, 1.42, .07), 'WOOD', C) for s in (-1, 0, 1)]; m.box((0, h - .08, -.12), (x + .2, .09, .07), 'WOOD', C); run, H = D / 2 + .8, (D / 2 + .8) * .36; ye = h + .10 - .8 * .36
    for s in (1, -1): # battens with stones
        for t in (.12, .5, .86):
            zz = -D / 2 + s * run * (1 - t); yy = ye + H * t; m.box((0, yy + .03, zz), (x + .55, .025, .05), 'WOOD', C); r = random.Random(int(t * 100))
            if lod == 0: [m.cyl((a + r.uniform(-.2, .2), yy + .02, zz), (a + r.uniform(-.2, .2), yy + .20, zz), .17, .10, 6, 'ROCK', (.5, .5, .48)) for a in lin(-x + .3, x - .3, 4)]
    m.box((.0, .72, z + .3), (.95, .05, .28), 'WOOD', LT); m.box((0, .5, z + .25), (.9, .2, .2), 'WOOD', C); bench(m, lod, -1.9, .16, -.75, .95, .32); bench(m, lod, 1.9, 0, .75, .95, .32); noren(m, lod, P, -1.0, 1.0, 2.5, .5, -.02, IND, 4, '茶 屋 '); lantern(m, lod, x - .45, 2.55, .25, .19, .55, (1, .25, .1), 28, mark=''); hsign(m, lod, P, -2.1, 2.36, '茶屋', .30, .06, LT)
    if lod == 0:
        r = random.Random(26); nob(m, 0, -3.0, 1.1, RED, '茶'); firewood(m, 0, fr('r', x), 2.0, 4.4, 0, 1.3, .05, .42, 14, .15); m.cyl((0, .3, z + .5), (0, .3, z + .5001), .01, .01, 3, 'WOOD'); [lathe(m, (-.6 + k * .28, .77, z + .3), [(.05, 0), (.07, .09)], 7, 'WOOD', [(.20, .28, .2), (.5, .45, .35)][k % 2], 0, None, 'u') for k in range(5)]; lathe(m, (.75, .77, z + .3), [(.09, 0), (.14, .1), (.09, .2)], 9, 'METAL', SOOT, 0, None, 'u'); parasol(m, 0, 1.9, 0, .35, 1.1); plant(m, -3.0, 0, .35, 1.1, r); barrel(m, 0, 3.0, 0, .2, .26, .6)
    return m
def bridge(lod): # covered bridge: road deck along z between two roofed galleries, 4.6 m clear
    m = M(); C = (.20, .135, .09); w, L, h = 2.75, 9.0, 4.35; n = 6
    for s in (-1, 1):
        S = fr('r' if s > 0 else 'l', s * w); T = fr('l' if s > 0 else 'r', s * w);
        for k in range(n + 1): zz = -L + .2 + k * (2 * L - .4) / n; m.box((s * w, h / 2 - .2, zz), (.13, h / 2 + .2, .13), 'WOOD', C, 0, 0, '' if lod < 2 else 'udbf') if lod < 2 or k % 3 == 0 else None
        for F_ in (S, T): bx(m, F_, -L, L, -.45, 1.05, 0, .06, 'SIDING', C, 2, 'b' if lod < 2 else 'budlr'); bx(m, F_, -L, L, h - .75, h - .02, 0, .06, 'SIDING', C, 2, 'b' if lod < 2 else 'budlr')
        if lod < 2:
            m.box((s * w, 1.10, 0), (.15, .06, L), 'WOOD', C); m.box((s * w, h - .06, 0), (.12, .12, L), 'WOOD', C)
            for k in range(n): z0 = -L + .2 + k * (2 * L - .4) / n; z1 = z0 + (2 * L - .4) / n; m.cyl((s * w, 1.15, z0 if k % 2 else z1), (s * w, h - .75, z1 if k % 2 else z0), .055, .055, [5, 3][lod], 'WOOD', C, caps=False)
            m.box((s * (w - .28), -.02, 0), (.14, .10, L), 'WOOD', C)
        lod < 2 and m.box((s * 1.7, -.62, 0), (.18, .30, L), 'WOOD', C)
    m.box((0, -.17, 0), (w, .15, L), 'WOOD', (.24, .19, .145), 0, 0, '' if lod < 2 else 'dlr') # deck, its top 2 cm under the road
    if lod < 2: [m.box((0, h - .12, -L + .2 + k * (2 * L - .4) / n), (w, .11, .10), 'WOOD', C) for k in range(n + 1)]
    if lod == 0: [m.box((0, -.015, -L + .15 + k * .3), (w - .42, .012, .135), 'WOOD', (.27, .215, .165)) for k in range(60)]; [m.cyl((s * 2.6, h - .85, z0), (s * 1.6, h - .12, z0), .05, .05, 5, 'WOOD', C, caps=False) for s in (-1, 1) for z0 in lin(-L + .2, L - .2, n)]
    yr, *_ = roof(m, lod, -w, w, -L, L, h, .52, .95, .7, 0, T2, 'z', up=.1, wood=C, raft=.5, caps='rl', wall=('SIDING', C, 2), rh=.4, lo=True)
    if lod < 2: [lantern(m, lod, 0, h - .2, z, .19, .46, cord=.03) for z in (-5.6, 0, 5.6)]; [(m.box((0, h + .55, s * (L + .06)), (.85, .24, .04), 'WOOD', LT), text(m, fr('f' if s > 0 else 'b', s * (L + .10)), '山川', 0, h + .76, .40, .012, SOOT, False)) for s in (1, -1)]
    return m

# ------------------------------------------------------------ props
def stonelamp(m, lod, x, z, s=1.0, y=0): # stone lantern
    G = (.52, .52, .49); n = [6, 6][min(lod, 1)]; q = lambda r, a, b, k=None, c='': lathe(m, (x, y + a * s, z), [(r * s, 0), ((k or r) * s, (b - a) * s)], n, 'ROCK', G, 0, None, c)
    q(.30, -.15, .16, .27, 'u'); q(.13, .16, .78); q(.17, .78, .84, .27); q(.27, .84, .92, None, 'u'); q(.40, 1.20, 1.25, .42, 'd'); q(.42, 1.25, 1.50, .10); lathe(m, (x, y + 1.48 * s, z), [(.05 * s, 0), (.10 * s, .07 * s), (.01, .20 * s)], n, 'ROCK', G, 0, None)
    lathe(m, (x, y + .92 * s, z), [(.155 * s, 0), (.155 * s, .29 * s)], n, 'SHOJI', (1, .82, .55), 30)
    if lod == 0: [m.box((x + cos(k * pi / 3) * .19 * s, y + 1.06 * s, z - sin(k * pi / 3) * .19 * s), (.035 * s, .15 * s, .035 * s), 'ROCK', G, 0, k * pi / 3) for k in range(6)]
def nob(m, lod, x, z, col, s, y=0, H=2.75): # tall banner on a pole in a stone foot
    m.cyl((x, y, z), (x, y + H, z), .017, .014, [7, 4][lod], 'METAL', (.75, .75, .72)); m.cyl((x, y + H - .06, z), (x + .62, y + H - .06, z), .010, .010, [5, 3][lod], 'METAL', (.75, .75, .72)); m.cyl((x, y - .1, z), (x, y + .14, z), .22, .18, [10, 6][lod], 'ROCK', (.5, .5, .48)); n = [6, 2][lod]; f = lambda k: (y + H - .08 - 1.85 * k / n, .05 * sin(k * 1.3) * (k / n) if lod == 0 else 0)
    for k in range(n): (y1, d1), (y0, d0) = f(k), f(k + 1); both(m, [(x + .03, y0, z), (x + .60, y0, z + d0), (x + .60, y1, z + d1), (x + .03, y1, z)], 'SIDING', col, 6)
    P = lambda a, yy, d: (a, yy, z + (a - x - .03) / .57 * .05 * sin((y + H - .08 - yy) / 1.85 * 6 * 1.3) * (y + H - .08 - yy) / 1.85 * (lod == 0) + d); Q = lambda a, yy, d: P(-a, yy, -d)
    for c in range(3 if lod == 0 else 1): text(m, P, s, x + .315, y + H - .20 - c * .55, .46, .014, WH); lod == 0 and text(m, Q, s, -x - .315, y + H - .20 - c * .55, .46, .014, WH)
def plamp(lod): # post with a roofed paper lantern
    m = M(); m.box((0, 1.25, 0), (.06, 1.55, .06), 'WOOD', DK); m.box((0, .05, 0), (.16, .13, .16), 'ROCK', (.5, .5, .48)); m.box((.24, 2.62, 0), (.36, .04, .04), 'WOOD', DK); lod == 0 and m.cyl((.04, 2.25, 0), (.36, 2.6, 0), .02, .02, 6, 'WOOD', DK); lantern(m, lod, .42, 2.60, 0, .19, .56)
    for s in (1, -1): m.poly([(-.28, 2.80, s * .30), (.78, 2.80, s * .30), (.78, 2.98, 0), (-.28, 2.98, 0)][::s], 'WOOD', BR); m.poly([(-.28, 2.76, 0), (.78, 2.76, 0), (.78, 2.80, s * .30), (-.28, 2.80, s * .30)][::s], 'WOOD', DK)
    for a, k in ((-.28, -1), (.78, 1)): m.poly([(a, 2.80, .30), (a, 2.80, -.30), (a, 2.98, 0)][::k], 'WOOD', DK)
    lod == 0 and m.box((.25, 2.99, 0), (.56, .025, .04), 'WOOD', DK); return m
def ptoro(lod): m = M(); stonelamp(m, lod, 0, 0, 1.0); return m
def pbamboo(lod): # fence of split bamboo tied to rails, 2 m
    m = M(); r = random.Random(31); n = [27, 14][lod]; B_ = (.42, .36, .19)
    for k in range(n): a = -1 + (k + .5) * 2 / n; g = r.uniform(.75, 1.15); m.cyl((a, -.4, 0), (a, 1.55 + r.uniform(-.02, .03), 0), .033 if lod == 0 else .068, .033 if lod == 0 else .068, [7, 4][lod], 'WOOD', tuple(c * g for c in B_))
    for y in (.35, .85, 1.32):
        for s in (-1, 1): m.cyl((-1, y, s * .055), (1, y, s * .055), .026, .026, [6, 4][lod], 'WOOD', (.36, .30, .15)); lod == 0 and [m.box((a, y, s * .07), (.02, .04, .022), 'WOOD', SOOT) for a in (-.8, -.27, .27, .8)]
    m.cyl((-1, 1.60, 0), (1, 1.60, 0), .055, .055, [8, 5][lod], 'WOOD', (.36, .30, .15)); [m.cyl((s * .98, -.5, 0), (s * .98, 1.68, 0), .06, .055, [9, 5][lod], 'WOOD', DK) for s in (-1, 1)]; return m
def plog(lod): # thick round posts with two rails, 2 m (post at the left end and in the middle, so that pieces join up)
    m = M(); r = random.Random(32); C = (.20, .165, .13); n = [14, 6][lod]
    for a in (-.98, .02): m.cyl((a, -.6, 0), (a, .93, 0), .135, .125, n, 'BARK', (.8, .74, .66), caps=False); m.cyl((a, .93, 0), (a, .97, 0), .125, .105, n, 'WOOD', (.36, .28, .20)); lod == 0 and [m.cyl((a, .9701, 0), (a, .9706 + .001 * k, 0), .085 - .03 * k, .083 - .03 * k, 12, 'WOOD', c) for k, c in enumerate(((.27, .21, .15), (.38, .30, .21)))]
    for y in (.38, .74): m.cyl((-1.0, y, 0), (1.0, y, 0), .07, .07, [10, 5][lod], 'WOOD', C, caps=True)
    return m
def psign(lod): # wooden guide post with arrows
    m = M(); m.box((0, 1.0, 0), (.065, 1.4, .065), 'WOOD', OLD); lathe(m, (0, 2.4, 0), [(.11, 0), (.01, .12)], 4, 'WOOD', DK, 0, None, 'd')
    for y, s, t, rot in ((1.95, 1, '山川', .12), (1.60, -1, '石井', -.1), (1.25, 1, '上田', -.25)):
        q = M(); p = [(-.12, -.13), (.62, -.13), (.78, 0), (.62, .13), (-.12, .13)]; p = p if s > 0 else [(-a, b) for a, b in p][::-1]
        for z, k in ((.105, 1), (.070, -1)): q.poly([(a, y + b, z) for a, b in p][::k], 'WOOD', LT)
        for (a, b), (c, d) in zip(p, p[1:] + p[:1]): q.poly([(a, y + b, .070), (c, y + d, .070), (c, y + d, .105), (a, y + b, .105)], 'WOOD', BR)
        text(q, fr('f', .105), t, s * .30, y + .11, .21, .012, SOOT, False); m.add(q, (0, 0, 0), rot * .3)
    lod == 0 and m.box((0, .03, 0), (.17, .1, .17), 'ROCK', (.5, .5, .48)); return m
def pwall(lod): m = M(); tilewall(m, lod, fr('f', 0), -2, 2, 1.9, (.80, .77, .68)); return m
def pnobori(lod): m = M(); [nob(m, lod, a, 0, c, s) for a, c, s in ((-1.5, RED, '茶'), (-.35, IND, '酒'), (.8, (.07, .26, .13), '米'))]; return m
def prick(lod): # rickshaw, shafts resting on the ground towards +z
    m = M(); n = [20, 8][lod]; K = (.045, .012, .010); R_ = .56
    for s in (-1, 1):
        X = s * .50; rim = [V(X, R_ + cos(2 * pi * k / n) * (R_ - .02), -.25 + sin(2 * pi * k / n) * (R_ - .02)) for k in range(n + 1)]; m.tube(rim, .024, [5, 3][lod], 'RUBBER', (1, 1, 1), 1); m.cyl((X - .05, R_, -.25), (X + .05, R_, -.25), .05, .05, 8, 'METAL', (.6, .45, .15)) if lod == 0 else None; [m.cyl((X, R_, -.25), rim[round(k * n / 10) % n], .010, .008, 3, 'METAL', (.55, .55, .52), caps=False) for k in range(10 if lod == 0 else 0)]
        way = [V(s * .33, .62, -.55), V(s * .33, .66, .30), V(s * .31, .50, .85), V(s * .27, .10, 1.75), V(s * .27, .04, 1.95)][::1 if lod == 0 else 2]; m.tube(way, .024, [7, 3][lod], 'WOOD', K); lod == 0 and m.cyl((s * .42, .66, -.62), (s * .42, .66, .05), .02, .02, 5, 'METAL', (.6, .45, .15))
        m.poly([(s * .36, .68, -.62), (s * .36, .68, .12), (s * .36, .98, .02), (s * .36, 1.38, -.60)][::s] if s < 0 else [(s * .36, 1.38, -.60), (s * .36, .98, .02), (s * .36, .68, .12), (s * .36, .68, -.62)], 'METAL', K); m.poly([(s * .33, .68, -.62), (s * .33, .68, .12), (s * .33, .98, .02), (s * .33, 1.38, -.60)][::-s] if s < 0 else [(s * .33, .68, -.62), (s * .33, .68, .12), (s * .33, .98, .02), (s * .33, 1.38, -.60)], 'METAL', (.3, .03, .03))
    m.cyl((-.55, R_, -.25), (.55, R_, -.25), .022, .022, 6, 'METAL', (.5, .5, .48)); m.cyl((-.29, .12, 1.72), (.29, .12, 1.72), .02, .02, 6, 'WOOD', K); m.box((0, .66, -.25), (.345, .03, .40), 'WOOD', K); m.box((0, .82, -.28), (.32, .13, .28), 'SIDING', RED, 6); m.box((0, 1.12, -.60), (.33, .30, .05), 'SIDING', RED, 6); m.box((0, .40, .48), (.26, .025, .22), 'WOOD', K); m.box((0, .52, .28), (.26, .14, .02), 'WOOD', K); m.box((0, 1.10, -.67), (.36, .33, .015), 'METAL', K)
    k = [7, 4][lod]; arc = [(1.36 + sin(pi * t / k * .62) * .62, -.64 + (1 - cos(pi * t / k * .62)) * .70) for t in range(k + 1)] # folding hood
    for (y0, z0), (y1, z1) in zip(arc, arc[1:]): both(m, [(-.38, y0, z0), (.38, y0, z0), (.38, y1, z1), (-.38, y1, z1)], 'SIDING', (.03, .03, .035), 6); [both(m, [(s * .38, y0, z0), (s * .38, y1, z1), (s * .37, 1.36, -.40)], 'SIDING', (.03, .03, .035), 6) for s in (-1, 1)]
    lod == 0 and [lantern(m, 0, s * .34, .60, .62, .07, .2, cord=.02, glow=20) for s in (1,)]; return m
def pbench(lod): m = M(); bench(m, lod, 0, 0, 0, .9, .45); parasol(m, lod, -.55, 0, -.62, 1.2, 2.45); lod == 0 and [lathe(m, (a, .468, .1), [(.045, 0), (.06, .07)], 7, 'WOOD', (.22, .30, .2), 0, None, 'u') for a in (.1, .4)]; m.cyl((-.55, 0, -.62), (-.55, .22, -.62), .20, .16, [10, 6][lod], 'ROCK', (.5, .5, .48)); return m
def pbasin(lod): # stone water basin with a bamboo spout and ladle
    m = M(); n = [14, 7][lod]; G = (.5, .5, .48); r = random.Random(35); lathe(m, (0, -.2, 0), [(.42, 0), (.46, .45), (.43, .76), (.40, .80), (.30, .80), (.27, .72)], n, 'ROCK', G, 0, None); m.poly([(.285 * cos(2 * pi * k / n), .54, -.285 * sin(2 * pi * k / n)) for k in range(n)], 'WATER')
    m.cyl((-.62, -.2, -.1), (-.62, .98, -.1), .04, .04, [8, 5][lod], 'WOOD', (.36, .38, .16)); m.cyl((-.66, .90, -.1), (-.16, .80, -.02), .030, .028, [8, 5][lod], 'WOOD', (.36, .38, .16)); m.cyl((-.17, .79, -.02), (-.13, .55, -.01), .012, .016, 5, 'FALLS', caps=False)
    if lod == 0: m.cyl((.05, .625, .25), (.55, .66, -.12), .010, .010, 5, 'WOOD', LT); lathe(m, (.02, .60, .28), [(.05, 0), (.055, .08)], 8, 'WOOD', LT, 0, None); [m.cyl((a, -.15, b), (a * 1.02, .10 + .05 * (k % 3), b), .17, .10, 7, 'ROCK', G) for k, (a, b) in enumerate(((.62, .15), (-.35, .52), (.25, .60), (.50, -.45), (-.55, .35), (-.15, .62)))]; plant(m, -.45, 0, -.5, 1.1, r, 16, (.36, .52, .24), False); plant(m, .55, 0, -.4, .8, r, 14, pot=False)
    return m

# ------------------------------------------------------------ the pack
P1, P2 = (13, 7.6, 3.4), (15, 6, 2.2) # light of a white and of a red paper lantern
def add(n, f, kind, hx, hz, h, tags, lights=(), w=1.0, boxes=None, far=FAR, **k): model('tr' + n, f, kind, hx=hx, hz=hz, h=h, far=far, tags=tags, lights=lights, weight=w, boxes=boxes, **k)
add('machiya1', town1, 'trad', 2.8, 5.75, 7.6, 'town', [(-1.05, 2.0, .9, *P1, 9, .2)], 1.3)
add('machiya2', town2, 'trad', 2.5, 5.0, 8.4, 'town,shop', [(-2.1, 2.1, 1.1, *P2, 9, .25), (.4, 2.2, .7, *P1, 9, .3)], 1.3)
add('machiya3', town3, 'trad', 4.5, 4.8, 8.7, 'town,shop', [(-3.3, 2.3, .8, *P1, 10, .3), (1.6, 2.3, .7, *P1, 9, .3)])
add('machiya4', town4, 'trad', 3.3, 4.5, 6.2, 'town', [(-1.25, 2.0, .95, *P1, 9, .2), (.75, 2.0, .95, *P1, 9, .2)], 1.2)
add('machiya5', town5, 'trad', 3.8, 6.0, 8.3, 'town,shop', [(-2.05, 2.0, 1.0, *P1, 9, .2)])
add('machiya6', town6, 'trad', 3.1, 5.2, 10.8, 'town,shop', [(-1.3, 2.5, 1.35, *P2, 11, .5), (1.95, 2.3, .8, *P1, 9, .25)])
add('corner', corner, 'trad', 4.4, 4.7, 8.6, 'town,shop,corner', [(-.35, 2.0, 1.1, *P1, 10, .3), (5.0, 2.3, -1.8, *P1, 9, .3)], .8)
add('soba', soba, 'trad', 3.8, 5.25, 7.6, 'town,shop', [(.5, 2.1, 1.0, *P2, 9, .25), (-2.0, 2.3, -.7, *P1, 9, .3)])
add('craft', craft, 'trad', 4.1, 4.5, 6.6, 'town,rural,shop', [(1.1, 2.6, -1.0, 16, 11, 6, 11, .4, .05, 0, -1, 0)])
add('sake', sake, 'trad', 7.5, 7.0, 13.5, 'town,shop', [(-2.6, 2.3, 1.3, *P1, 11, .25), (.75, 2.3, 1.3, *P1, 11, .25)], .5, solid((0, -7, 7.5, 7, -2.5, 9)))
add('kura', kura, 'trad', 3.0, 4.2, 8.5, 'town,rural,farm', (), .7)
add('forestinn', forestinn, 'inn', 6.4, 4.7, 8.5, 'forest,rural', [(-1.75, 2.2, 1.5, *P1, 12, .3), (-4.1, 2.2, 1.5, *P1, 12, .3)])
add('ryokan', ryokan1, 'inn', 5.6, 6.25, 8.9, 'forest,rural,town', [(-1.5, 2.2, 1.1, *P1, 11, .25), (1.5, 2.2, 1.1, *P1, 11, .25)])
add('ryokanbig', ryokan2, 'inn', 14.0, 12.0, 13.0, 'rural,forest', [(4.1, 2.5, .2, *P1, 12, .4), (4.1, 2.6, -6.9, 20, 12, 5.5, 14, .5), (-9.3, 2.6, -4.3, *P1, 11, .4)], .5, solid((-5.9, -.55, 8.0, .3, -2.5, 2.2), (10.1, -.55, 3.9, .3, -2.5, 2.2), (3.9, -17.7, 8.9, 5.8, -2.5, 12), (-9.3, -13.7, 4.3, 8.2, -2.5, 8.5), (4.1, -10, 2.9, 2, -2.5, 5)))
add('onsen', onsen, 'inn', 7.4, 7.5, 17.5, 'town,rural', [(-2.35, 2.5, 1.7, *P1, 12, .3), (2.35, 2.5, 1.7, *P1, 12, .3)], .6, solid((0, -7.5, 7.4, 7.5, -2.5, 9), (-2.75, 1.15, .2, .2, 0, 3.3), (2.75, 1.15, .2, .2, 0, 3.3)))
add('teahouse', teahouse, 'trad', 2.9, 2.3, 4.6, 'rural,forest,small', [(-.28, 1.7, 1.5, *P1, 8, .2)], .6)
add('gassho', gassho, 'trad', 5.2, 7.5, 13.0, 'rural,farm', [(-.55, 2.1, .9, *P1, 10, .25)])
add('minka', minka, 'trad', 7.2, 4.3, 8.0, 'rural,farm,forest', [(-2.4, 2.0, .8, *P1, 10, .3), (1.9, 1.9, 1.4, 9, 5.6, 2.8, 9, .8)])
add('farm', farm, 'trad', 8.2, 5.25, 7.6, 'rural,farm', [(3.88, 2.1, 1.5, *P1, 10, .3), (-3.0, 2.0, 1.4, 9, 5.6, 2.8, 9, .8)], 1.3)
add('cottage', cottage, 'trad', 5.6, 3.7, 5.2, 'rural,forest,farm', [(1.45, 2.2, 1.0, *P1, 9, .25), (-3.0, 1.9, .8, 14, 7.5, 2.8, 11, .9)], 1.3)
add('barn', barn, 'trad', 5.4, 4.2, 8.6, 'farm,rural', (), .9)
add('mill', mill, 'trad', 3.0, 3.0, 6.7, 'rural,farm,forest', (), .5, solid((0, -3, 3, 3, -2.5, 6), (3.75, -3.1, .75, 2, -2.5, 3.5), (3.75, -8.3, .4, 2.2, -2.5, 3.8)))
add('samurai', samurai, 'trad', 10.0, 10.0, 8.0, 'rural,town', [(-3.0, 2.1, -.3, *P1, 11, .3), (-4.3, 2.3, -3.6, *P1, 10, .4)], .6, solid((-7.4, -.6, 2.6, .3, -2.5, 2.3), (4.4, -.6, 5.6, .3, -2.5, 2.3), (.1, -12.9, 7.7, 5.9, -2.5, 7.5), (-4.3, -5.6, 2.1, 1.4, -2.5, 4.5), (9.7, -10, .3, 9, -2.5, 2.3), (-9.7, -10, .3, 9, -2.5, 2.3)))
add('nagayamon', nagaya, 'trad', 8.4, 2.4, 6.2, 'rural,town,gate', [(-2.25, 2.6, .8, *P1, 11, .3), (2.25, 2.6, .8, *P1, 11, .3)], .5, solid((-5.15, -2.4, 3.25, 2.4, -2.5, 6), (5.15, -2.4, 3.25, 2.4, -2.5, 6)))
add('reststop', rest, 'trad', 9.0, 4.25, 6.2, 'rural,forest,roadside', [(-7.4, 2.6, -1.0, 16, 13, 9, 13, .5, .05, 0, -1, 0), (0, 2.6, -1.0, 16, 12, 7, 13, .5, .05, 0, -1, 0), (7.4, 2.6, -1.0, 16, 12, 7, 13, .5, .05, 0, -1, 0)], .6)
add('firetower', tower, 'trad', 1.3, 1.3, 12.0, 'rural,town,farm,small', (), .4, solid((0, -1.3, 1.35, 1.35, -2.5, 9)))
add('ruin', ruin, 'trad', 5.0, 3.9, 6.0, 'rural,forest,abandoned', (), .5)
add('teastall', hut, 'trad', 3.3, 2.3, 4.2, 'forest,rural,roadside,small', [(2.85, 2.0, .55, *P2, 10, .3), (0, 2.0, -.9, *P1, 8, .4)], .8, solid((0, -3.25, 3.3, 1.35, -2.5, 3.6), (0, -.95, 3.3, .95, -2.5, .16)))
add('coveredbridge', bridge, 'trad', 2.9, 9.0, 6.6, 'bridge,rural,forest', [(0, 3.6, z, *P1, 11, .3) for z in (-5.6, 0, 5.6)], .3, solid((-2.75, 0, .2, 9, -1, 4.4), (2.75, 0, .2, 9, -1, 4.4)), centre=True)
def prop(n, f, hx, hz, h, tags, lights=(), breaks=0, boxes=None, bevel=0, w=1.0): model('tr' + n, f, 'prop', hx=hx, hz=hz, h=h, lods=2, tags=tags, lights=lights, breaks=breaks, boxes=boxes, centre=True, bevel=bevel, weight=w)
prop('lamp', plamp, .3, .3, 3.0, 'town,rural', [(.42, 2.2, .0, *P1, 11, .2)], 7, solid((0, 0, .08, .08, -.3, 2.8)))
prop('toro', ptoro, .3, .3, 1.7, 'town,rural,forest', [(0, 1.05, .35, 9, 5, 2, 7, .15)], 8)
prop('bamboofence', pbamboo, 1.0, .08, 1.65, 'town,rural,fence', (), 5)
prop('logfence', plog, 1.0, .13, .97, 'forest,rural,fence', (), 12)
prop('signpost', psign, .1, .1, 2.5, 'rural,forest', (), 6)
prop('wall', pwall, 2.0, .3, 2.3, 'town,rural,wall')
prop('nobori', pnobori, 1.6, .2, 2.75, 'town,rural', (), 3)
prop('rickshaw', prick, .55, .95, 1.95, 'town', (), 4)
prop('bench', pbench, .9, .5, 2.5, 'town,rural', (), 5, solid((0, 0, .9, .45, 0, .45)))
prop('basin', pbasin, .5, .5, 1.0, 'town,rural', (), 9)
done()
