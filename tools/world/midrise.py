# Smaller city buildings: pencil buildings, hotels, flats, offices, shops, public and entertainment houses. See docs/assets.md.
# First the parts (class B), then one function per building, then the list with names and tags.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from math import cos, sin, pi, hypot, atan2, ceil
from random import Random

def _pcg(v): s = (v * 747796405 + 2891336453) & 0xffffffff; w = (((s >> ((s >> 28) + 4)) ^ s) * 277803737) & 0xffffffff; return (w >> 22) ^ w
def h11(n): return (_pcg(n & 0xffffffff) >> 8) / 16777216  # the shader's own hash: tells how wide the bays of a seed are and which floors are lit
def unit(mat, seed): return {'OFFICE': 3.0, 'APARTMENT': 2.9, 'SHOP': 2.7, 'CURTAIN': 1.5}[mat] * (1.35 if mat in ('OFFICE', 'APARTMENT') and h11(seed) > .6 else 1)
def lobby(n, warm, k=0): # a seed of OFFICE whose first floor is a lit lobby in n bays
    for s in range(k * 131 + 1, 60000):
        if h11(s * 7 + 3) > .62 and (h11(s + 3) > .62) == warm and h11(s) <= .6 and all(h11(_pcg(s * 31 + (i + 500) * 977 + 9 * 6151)) < .66 for i in range(n)): return s
WHITE, CREAM, GREY, DARK, STEEL, BLACK = (.72, .71, .68), (.66, .60, .50), (.46, .46, .45), (.16, .165, .17), (.60, .61, .61), (.035, .035, .04)
WARM, COOL = (1, .74, .44), (.80, .92, 1)
NEON = [(1, .08, .30), (.05, .75, 1), (1, .50, .05), (.55, .15, 1), (.15, 1, .55), (1, .10, .08)]
VC = [(1, .12, .10), (.15, .55, 1), (1, .75, .15), (1, .2, .65), (.2, 1, .55), (1, .45, .1), (.95, .95, 1), (.55, .25, 1), (1, .1, .3), (.1, .9, 1), (1, .85, .4), (.3, 1, .25), (1, .3, .1), (.35, .45, 1), (1, .5, .8), (1, 1, .85)]  # glow of the upright signs, as in src/city.cpp

class F:
    """One wall seen from outside: a runs from left to right (0..L), y up, d outwards."""
    def __init__(s, m, p, q): s.m, s.o, s.L = m, p, hypot(q[0] - p[0], q[1] - p[1]); s.c, s.s = (q[0] - p[0]) / s.L, -(q[1] - p[1]) / s.L; s.rot = atan2(s.s, s.c); s.facs = []
    def pt(s, a, y, d=0): return (s.o[0] + a * s.c + d * s.s, y, s.o[1] - a * s.s + d * s.c)
    def quad(s, a0, a1, y0, y1, d, mat, col=(1, 1, 1), par=0, uv=None, back=False):
        p = [s.pt(a0, y0, d), s.pt(a1, y0, d), s.pt(a1, y1, d), s.pt(a0, y1, d)]; uv = uv or [(a0, y0), (a1, y0), (a1, y1), (a0, y1)]
        s.m.poly(p[::-1] if back else p, mat, col, par, uv[::-1] if back else uv)
    def flat(s, a0, a1, d0, d1, y, mat, col=(1, 1, 1), par=0, up=True): p = [s.pt(a0, y, d1), s.pt(a1, y, d1), s.pt(a1, y, d0), s.pt(a0, y, d0)]; s.m.poly(p if up else p[::-1], mat, col, par)
    def cheek(s, a, y0, y1, d0, d1, mat, col=(1, 1, 1), par=0, right=True): p = [s.pt(a, y0, d1), s.pt(a, y0, d0), s.pt(a, y1, d0), s.pt(a, y1, d1)]; uv = [(0, y0), (d1 - d0, y0), (d1 - d0, y1), (0, y1)]; s.m.poly(p if right else p[::-1], mat, col, par, uv if right else uv[::-1])  # upright wall across the front; right: faces the right-hand side
    def box(s, a0, a1, y0, y1, d0, d1, mat='METAL', col=STEEL, par=0, skip='b'): s.m.box(s.pt((a0 + a1) / 2, (y0 + y1) / 2, (d0 + d1) / 2), (abs(a1 - a0) / 2, abs(y1 - y0) / 2, abs(d1 - d0) / 2), mat, col, par, s.rot, skip)
    def tube(s, pts, r, n=5, mat='METAL', col=STEEL, par=0): s.m.tube([V(*s.pt(*p)) for p in pts], r, n, mat, col, par)
    def cyl(s, p, q, r0, r1, n, mat, col=STEEL, par=0, caps=True): s.m.cyl(s.pt(*p), s.pt(*q), r0, r1, n, mat, col, par, caps)
    def prof(s, pts, d0, d1, mat, col, par=0, back=True): # outline (a, y) drawn out over the depth
        s.m.poly([s.pt(a, y, d1) for a, y in pts], mat, col, par)
        if back: s.m.poly([s.pt(a, y, d0) for a, y in pts][::-1], mat, col, par)
        for p, q in zip(pts, pts[1:] + pts[:1]): s.m.poly([s.pt(*p, d1), s.pt(*p, d0), s.pt(*q, d0), s.pt(*q, d1)], mat, col, par)
    def cross(s, pts, a0, a1, mat, col, par=0, ends=True): # outline (d, y) drawn out along the wall
        if ends: s.m.poly([s.pt(a0, y, d) for d, y in pts], mat, col, par); s.m.poly([s.pt(a1, y, d) for d, y in pts][::-1], mat, col, par)
        for p, q in zip(pts, pts[1:] + pts[:1]): s.m.poly([s.pt(a0, p[1], p[0]), s.pt(a1, p[1], p[0]), s.pt(a1, q[1], q[0]), s.pt(a0, q[1], q[0])], mat, col, par)

def rect(x0, x1, z0, z1): return [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]  # corners in the order front left, front right, back right, back left
def inset(P, e): # the outline moved inwards by e
    out = []
    for i in range(len(P)):
        a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; u, v = hypot(b[0] - a[0], b[1] - a[1]), hypot(c[0] - b[0], c[1] - b[1]); n = ((b[1] - a[1]) / u, -(b[0] - a[0]) / u); k = ((c[1] - b[1]) / v, -(c[0] - b[0]) / v); d = 1 + n[0] * k[0] + n[1] * k[1]; out.append((b[0] + (n[0] + k[0]) * e / d, b[1] + (n[1] + k[1]) * e / d))
    return out

class B:
    """A building in the making."""
    def __init__(s, lod, W, D, seed=0, pts=None): s.lod, s.m, s.W, s.D, s.seed, s.lights, s.boxes, s.h = lod, M(), W, D, seed, [], None, 0; s.pts = pts or rect(-W / 2, W / 2, -D, 0); s.E = s.frames(s.pts); s.f = s.E[0]; s.k = s.E[-2]; s.l = s.E[-1]; s.r = s.E[-3]
    def frames(s, P): return [F(s.m, P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
    def rnd(s, *k): return Random(f'{s.seed}/' + '/'.join('%.2f' % q for q in k))
    def light(s, f, a, y, d, col, power, radius=10, size=.3): s.lights.append((*f.pt(a, y, d), *(c * power for c in col), radius, size)) if s.lod == 0 else None
    # ---- walls
    def wall(s, f, y0, y1, skin, a0=0, a1=None, d=0): # a wall without windows
        a1 = f.L if a1 is None else a1; mat, par, col = skin; o = -300 if mat in ('OFFICE', 'APARTMENT') else 0
        if a1 - a0 > .01 and y1 - y0 > .01: f.quad(a0, a1, y0, y1, d, mat, col, par, [(a0, y0 + o), (a1, y0 + o), (a1, y1 + o), (a0, y1 + o)])
    def fac(s, f, skin, y0, y1, nf, nb=None, a0=0, a1=None, d=0, f0=0, u0=0): # nf floors of nb bays with windows from the material
        a1 = f.L if a1 is None else a1; mat, par, col = skin; U = unit(mat, par & 65535); V0, dv = (4.4, 3.5) if mat != 'CURTAIN' else (4, 4); nb = nb or max(1, round((a1 - a0) / U)); u, v = u0 * U, V0 + f0 * dv; q = [(u, v), (u + nb * U, v), (u + nb * U, v + nf * dv), (u, v + nf * dv)]; f.quad(a0, a1, y0, y1, d, mat, col, par, q); f.facs.append((a0, a1, y0, y1, mat, col, par, q))
    def side(s, f, y0, y1, skin, strips=(), yw=None, fh=3.2, nf=1, low=-2.5, win=None): # a plain wall with upright strips (a0, a1, bays) of windows between yw and yw + nf * fh
        a = 0; yw = y0 if yw is None else yw; top = yw + nf * fh
        if s.lod == 2: # far away the windows lie on the wall instead of in it
            s.wall(f, min(low, y0), y1, skin); [s.fac(f, win or skin, yw, top, nf, nb, p, q, .08, 2, 7 + 3 * k) for k, (p, q, nb) in enumerate(strips)]; return
        if low < y0 and strips: s.wall(f, low, y0, skin); 
        elif low < y0: y0 = low
        for k, (p, q, nb) in enumerate(strips): s.wall(f, y0, y1, skin, a, p); s.wall(f, y0, yw, skin, p, q); s.fac(f, win or skin, yw, top, nf, nb, p, q, f0=2, u0=7 + 3 * k); s.wall(f, top, y1, skin, p, q); a = q
        s.wall(f, y0, y1, skin, a, f.L)
    def win(s, f, a, y, w, h, seed=0, frame=(.10, .10, .10), sill=True, d=0, lods=2, bare=False): # one window, a = middle, y = sill
        if s.lod > lods: return
        a0, a1 = a - w / 2, a + w / 2; f.quad(a0, a1, y, y + h, d + .02, 'HOUSEWIN', (1, 1, 1), housewin(w, h, seed), [(0, 0), (w, 0), (w, h), (0, h)])
        if s.lod: return
        for q in () if bare else (a0 - .05, a1): f.box(q, q + .05, y, y + h, d, d + .08, 'METAL', frame, 0, 'bud')
        f.box(a0 - .05, a1 + .05, y + h, y + h + .05, d, d + .08, 'METAL', frame)
        if sill: f.box(a0 - .09, a1 + .09, y - .06, y, d, d + .13, 'METAL', frame)
        else: f.box(a0 - .05, a1 + .05, y - .05, y, d, d + .08, 'METAL', frame)
    def cap(s, P, y, col=GREY): s.m.poly([(x, y, z) for x, z in P], 'ROOF', (1, 1, 1), 0, list(P))
    def body(s, P, y0, y1, skins, ph=.9, low=-2.5, rim=GREY, strips=None): # closed walls (None: drawn by the caller) with a flat roof behind a parapet ph high
        E = s.frames(P)
        for i, f in enumerate(E):
            if skins[i]: s.side(f, y0, y1, skins[i], **((strips or {}).get(i, {})), low=low)
        if s.lod == 2 or not ph: s.cap(P, y1); return E
        Q = inset(P, .22); s.cap(Q, y1 - ph)
        for i in range(len(P)):
            j = (i + 1) % len(P); a, b, c, d = P[i], P[j], Q[j], Q[i]; s.m.poly([(a[0], y1, a[1]), (b[0], y1, b[1]), (c[0], y1, c[1]), (d[0], y1, d[1])], 'METAL', rim); s.m.poly([(c[0], y1 - ph, c[1]), (d[0], y1 - ph, d[1]), (d[0], y1, d[1]), (c[0], y1, c[1])], 'CONCRETE', GREY)
        return E
    def grid(s, f, y0, fh, nf, nb, a0=0, a1=None, pier=.3, ledge=.3, d=.16, col=GREY, mat='CONCRETE', par=0, dl=None, lods=1): # piers and ledges in front of a windowed wall
        if s.lod > lods: return
        a1 = f.L if a1 is None else a1; w = (a1 - a0) / nb
        if pier:
            for i in range(nb + 1): c = min(max(a0 + i * w, a0 + pier / 2), a1 - pier / 2); f.box(c - pier / 2, c + pier / 2, y0, y0 + nf * fh, 0, d, mat, col, par, 'bd')
        if ledge:
            for i in range(nf + 1): f.box(a0, a1, y0 + i * fh - ledge / 2, y0 + i * fh + ledge / 2, 0, dl or d * .8, mat, col, par)
    # ---- the street level: a row of parts (kind, width, options)
    def ground(s, f, H, skin, segs, a0=0, a1=None):
        a1 = f.L if a1 is None else a1; k = (a1 - a0) / sum(q[1] for q in segs); a = a0
        if s.lod == 2: # far away: one wall with the lit fronts on it
            s.wall(f, -2.5, H, skin, a0, a1)
            for q in segs:
                w = q[1] * k; o = q[2] if len(q) > 2 else {}; n = max(1, round(w / 2.7)); m = max(1, round(w / 3)); h = o.get('h', 2.7)
                if q[0] == 'shop': f.quad(a, a + w, 0, H, .06, 'SHOP', o.get('col') or skin[2], o.get('seed', 1), [(0, 0), (n * 2.7, 0), (n * 2.7, 4.4), (0, 4.4)])
                elif q[0] == 'izakaya': f.quad(a + .2, a + w - .3, .5, 2.35, .06, 'SHOJI', (1, .86, .66), 24, [(0, 0), (w - .5, 0), (w - .5, 1.85), (0, 1.85)])
                elif q[0] == 'glass' or q[0] == 'ent' and w > 2.5: f.quad(a, a + w, 0, H if q[0] == 'glass' else h, .06, 'OFFICE', (.3, .3, .3), lobby(min(m, 6), o.get('warm', q[0] == 'ent'), o.get('k', 0)), [(0, 4.4), (3 * m, 4.4), (3 * m, 7.9), (0, 7.9)])
                elif q[0] == 'gar': f.quad(a, a + w, 0, h, .06, 'METAL', (.05, .05, .05))
                if o.get('sign') is not None and w > 3 and q[0] in ('shop', 'izakaya'): u = min(w - .3, 5); f.quad(a + w / 2 - u / 2, a + w / 2 + u / 2, 3.3, min(H, 3.3 + u / 4.6), .16, 'SIGN', (1, 1, 1), o.get('glow', 26), sign_uv(1, o['sign']))
                a += w
            return
        f.quad(a0, a1, -2.5, 0, 0, 'CONCRETE', (.42, .42, .41))
        for q in segs: w = q[1] * k; getattr(s, 'g_' + q[0])(f, a, a + w, H, skin, **(q[2] if len(q) > 2 else {})); a += w
    def g_wall(s, f, a0, a1, H, skin, poster=None, meters=0, vent=0):
        s.wall(f, 0, H, skin, a0, a1); c = (a0 + a1) / 2
        if s.lod: return
        if poster is not None: f.box(c - .5, c + .5, .95, 2.1, 0, .05, 'METAL', DARK); s.pic(f, c - .46, c + .46, 1.0, 2.05, .056, 2, poster, 4)
        for i in range(meters): a = a0 + .25 + i * .34; f.box(a, a + .24, 1.35, 1.72, 0, .16, 'METAL', (.70, .70, .66)); f.box(a + .06, a + .18, 1.52, 1.66, .16, .175, 'GLASS'); f.box(a + .1, a + .14, .1, 1.35, .04, .08, 'METAL', (.55, .55, .52), 0, 'bud')
        if vent: f.box(c - .35, c + .35, 2.5, 2.95, 0, .1, 'METAL', (.5, .5, .49)); [f.box(c - .3, c + .3, 2.55 + i * .09, 2.58 + i * .09, .1, .13, 'METAL', (.22, .22, .22)) for i in range(4)]
    def g_shop(s, f, a0, a1, H, skin, seed=1, sign=None, glow=26, awn=None, step=True, col=None, band=None, out=0): # shop windows with goods, sign board and blind
        nb = max(1, round((a1 - a0) / 2.7)); u = 2.7 * (seed % 5); k = 4.4 / H; f.quad(a0, a1, 0, H, 0, 'SHOP', col or skin[2], seed, [(u, 0), (u + nb * 2.7, 0), (u + nb * 2.7, 4.4), (u, 4.4)]); top = 3.26 / k
        if band and s.lod < 2: f.box(a0, a1, top + .04, H - .08, 0, .10, 'METAL', band)
        if sign is not None: w = min(a1 - a0 - .3, 6.4); h = min(w / 4, H - top - .25); w = min(w, h * 5.2); s.hsign(f, (a0 + a1) / 2 - w / 2, (a0 + a1) / 2 + w / 2, top + .10, top + .10 + h, .14, sign, glow)
        if awn: s.awning(f, a0 + .1, a1 - .1, top - .02, 1.15, awn)
        if s.lod: return
        w = (a1 - a0) / nb
        for i in range(nb + 1): c = min(max(a0 + i * w, a0 + .06), a1 - .06); f.box(c - .06, c + .06, 0, top, 0, .09, 'METAL', (.30, .30, .31), 0, 'bud')
        f.box(a0, a1, 0, .17, 0, .12, 'CONCRETE', (.34, .33, .32)); r = s.rnd(a0, 5); c = a0 + w * (r.randrange(nb) + .5); f.box(c - .72, c + .72, .172, .19, .0, .7, 'RUBBER'); f.box(c - .03, c - .005, .9, 1.35, .02, .06, 'GALV'); f.box(c + .05, c + .075, .9, 1.35, .02, .06, 'GALV')
        if step: f.box(c - .8, c + .8, 0, .16, .12, .72, 'CONCRETE', (.52, .52, .50))
    def jamb(s, f, a0, a1, H, skin, t=.16): s.wall(f, 0, H, skin, a0, a0 + t); s.wall(f, 0, H, skin, a1 - t, a1); return a0 + t, a1 - t # the sides of an opening are walls with a thickness, also where the house ends or the next opening begins
    def hole(s, f, a0, a1, h, H, skin, dep, inner, floor=.10, lod2=(.05, .05, .05)): # an opening a0..a1 of height h, dep deep; the caller fills its back
        s.wall(f, h, H, skin, a0, a1)
        if s.lod == 2: f.quad(a0, a1, 0, h, 0, 'METAL', lod2); return
        f.cheek(a0, 0, h, -dep, 0, *inner, right=True); f.cheek(a1, 0, h, -dep, 0, *inner, right=False); f.flat(a0, a1, -dep, 0, h, 'METAL', (.45, .45, .44), up=False); f.flat(a0, a1, -dep, 0, floor, 'SIDEWALK' if dep < 2.5 else 'CONCRETE', (.45, .44, .42)); f.quad(a0, a1, 0, floor, 0, 'CONCRETE', (.5, .5, .48))
    def g_ent(s, f, a0, a1, H, skin, h=2.7, dep=1.5, warm=True, sign=None, plate=True, k=0, inner=None, step=0, canopy=None, post=True): # lit entrance hall behind glass doors
        a0, a1 = s.jamb(f, a0, a1, H, skin); inner = inner or ('SIDING', (.52, .50, .46), 5); inner = (inner[0], inner[1], inner[2]); s.hole(f, a0, a1, h, H, skin, dep, inner, lod2=(.10, .09, .07)); n = max(1, round((a1 - a0) / 2.4)); w = a1 - a0; c = (a0 + a1) / 2; L = WARM if warm else COOL
        if s.lod < 2:
            sd = lobby(n, warm, k); f.quad(a0, a1, .1, h, -dep, 'OFFICE', skin[2], sd, [(0, 4.4), (3 * n, 4.4), (3 * n, 7.9), (0, 7.9)]); f.box(c - w * .3, c + w * .3, h - .05, h - .005, -dep * .62, -dep * .38, 'EMISSIVE', L, 34, 'u'); s.light(f, c, h - .3, .5, L, 7, 9)
            if canopy: s.canopy(f, a0 - .3, a1 + .3, h + .12, 1.3, .14, canopy)
        if s.lod: return
        f.box(c - .9, c + .9, .10, .13, -dep + .15, -dep + .75, 'RUBBER'); [f.box(c + q, c + q + .03, .85, 1.5, -dep, -dep + .06, 'GALV') for q in (-.09, .06)]
        if post and w > 1.5: # letter boxes and intercom on the left cheek
            for i in range(3):
                for j in range(4): f.box(a0, a0 + .10, .95 + j * .17, 1.10 + j * .17, -dep + .3 + i * .3, -dep + .57 + i * .3, 'METAL', (.62, .62, .60), 0, 'lbdu')
        if plate: f.box(a1 + .12, a1 + .52, 1.5, 1.72, 0, .03, 'METAL', (.62, .55, .38)) if a1 + .6 < f.L else f.box(a0 - .5, a0 - .12, 1.5, 1.72, 0, .03, 'METAL', (.62, .55, .38))
        if step: f.box(a0 - .1, a1 + .1, 0, .10, 0, .45, 'CONCRETE', (.50, .50, .48))
        if sign is not None: s.hsign(f, c - min(w, 3) / 2, c + min(w, 3) / 2, h + .3, h + .3 + min(w, 3) / 4.4, .1, sign, 24)
    def g_door(s, f, a0, a1, H, skin, col=(.34, .36, .36), h=2.25, lamp=True, ac=False): # steel service door
        w = min(a1 - a0 - .1, 1.0); c = (a0 + a1) / 2; s.wall(f, 0, H, skin, a0, a1)
        if s.lod == 2: return
        f.box(c - w / 2, c + w / 2, 0, h - .1, 0, .05, 'METAL', col, 0, 'bd')
        if s.lod: return
        for q in (-w / 2 - .07, w / 2): f.box(c + q, c + q + .07, 0, h, 0, .09, 'METAL', (.2, .2, .2), 0, 'bud')
        f.box(c - w / 2, c + w / 2, h - .1, h, 0, .09, 'METAL', (.2, .2, .2)); f.box(c + w / 2 - .14, c + w / 2 - .04, .95, 1.1, .05, .11, 'GALV'); f.box(c - w / 2 - .2, c + w / 2 + .2, 0, .1, 0, .5, 'CONCRETE', GREY)
        if lamp: f.box(c - .12, c + .12, h + .15, h + .27, 0, .12, 'EMISSIVE', WARM, 26)
        if ac: s.ac(f, c - .4, h + .6)
    def g_shut(s, f, a0, a1, H, skin, h=2.9, col=(.56, .57, .56), sign=None, open=0): # roller shutter, closed or partly open
        a0, a1 = a0 + .06, a1 - .06; s.wall(f, 0, H, skin, a0 - .06, a0); s.wall(f, 0, H, skin, a1, a1 + .06); s.wall(f, h, H, skin, a0, a1); y = h * open; f.quad(a0, a1, y, h, -.10 if s.lod < 2 else 0, 'SIDING', col, 4, [(y, a0), (y, a1), (h, a1), (h, a0)])
        if open and s.lod < 2: f.quad(a0, a1, 0, y, -.6, 'METAL', (.04, .04, .04))
        if s.lod == 2: return
        f.cheek(a0, 0, h, -.1, 0, 'METAL', (.3, .3, .3)); f.cheek(a1, 0, h, -.1, 0, 'METAL', (.3, .3, .3), right=False); f.box(a0 - .04, a1 + .04, h - .02, h + .34, 0, .22, 'METAL', (.50, .50, .49))
        if s.lod: return
        f.box(a0, a1, y, y + .09, -.1, -.05, 'METAL', (.35, .35, .35)); f.box((a0 + a1) / 2 - .12, (a0 + a1) / 2 + .12, y + .3, y + .36, -.1, -.06, 'GALV')
        if sign is not None: s.hsign(f, a0 + .3, a1 - .3, h + .4, min(H - .05, h + .4 + (a1 - a0 - .6) / 4.6), .1, sign, 14)
    def g_vend(s, f, a0, a1, H, skin, n=None, h=2.45): # niche with drink machines
        a0, a1 = s.jamb(f, a0, a1, H, skin); n = n or max(1, int((a1 - a0) / 1.1)); s.hole(f, a0, a1, h, H, skin, .85, ('CONCRETE', (.45, .45, .44), 0), .06, (.3, .33, .36)); w = 1.0; g = (a1 - a0 - n * w) / (n + 1)
        if s.lod == 2: return
        f.quad(a0, a1, 0, h, -.85, 'CONCRETE', (.4, .4, .4))
        for i in range(n):
            a = a0 + g + i * (w + g); f.box(a, a + w, .06, 1.9, -.8, -.1, 'METAL', [(.85, .86, .88), (.75, .05, .05), (.10, .25, .60)][i % 3], 0, 'bd'); s.pic(f, a + .04, a + w - .04, .14, 1.86, -.085, 4, i % 2, 32)
        s.light(f, (a0 + a1) / 2, 1.5, .7, (.8, .92, 1), 6, 8)
        if s.lod == 0: f.box(a1 - .3, a1 - .02, .06, .8, -.08, .16, 'METAL', (.25, .35, .55)); f.box(a0, a1, h - .1, h - .06, -.3, -.2, 'EMISSIVE', COOL, 40)
    def g_steps(s, f, a0, a1, H, skin, h=2.6, tone=WARM, sign=None): # narrow stair up to the bars above
        a0, a1 = s.jamb(f, a0, a1, H, skin); dep = 2.4; s.hole(f, a0, a1, h, H, skin, dep, ('SIDING', (.42, .38, .36), 5), .05, (.12, .09, .07))
        if s.lod == 2: return
        for i in range(8): y = .05 + i * .19; f.quad(a0, a1, y, y + .19, -.3 - i * .27, 'CONCRETE', (.42, .41, .40)); f.flat(a0, a1, -.3 - i * .27 - .27, -.3 - i * .27, y + .19, 'CONCRETE', (.55, .54, .52))
        f.quad(a0, a1, 1.5, h, -dep, 'METAL', (.10, .08, .08)); f.box((a0 + a1) / 2 - .3, (a0 + a1) / 2 + .3, h - .06, h - .01, -.9, -.75, 'EMISSIVE', tone, 60, 'u'); s.light(f, (a0 + a1) / 2, h - .3, .35, tone, 6, 8)
        if s.lod == 0:
            f.tube([(a1 - .07, 1.0, -.2), (a1 - .07, 2.35, -2.1)], .025, 5, 'GALV')
            if sign is not None: s.hsign(f, a0 + .02, a1 - .02, h + .08, h + .08 + (a1 - a0) / 3.2, .08, sign, 34)
    def g_izakaya(s, f, a0, a1, H, skin, cloth=(.10, .14, .34), sign=None, glow=30, red=True, n=3): # timber front with paper screens, cloth and lanterns
        W = (.24, .15, .09); f.quad(a0, a1, 0, H, 0, 'WOOD', W); c = a1 - .95; f.quad(a0 + .18, c - .75, .75, 2.35, .03, 'SHOJI', (1, .86, .66), 22, [(0, 0), (c - .93 - a0, 0), (c - .93 - a0, 1.6), (0, 1.6)]); s.lod < 2 and f.quad(c - .6, c + .6, .12, 2.1, .03, 'SHOJI', (1, .82, .60), 26, [(0, 0), (1.2, 0), (1.2, 1.98), (0, 1.98)])
        if sign is not None: w = min(a1 - a0 - .4, 4.2); s.hsign(f, (a0 + a1) / 2 - w / 2, (a0 + a1) / 2 + w / 2, 2.95, 2.95 + w / 4.6, .14, sign, glow)
        if s.lod == 2: return
        f.cross([(0, 2.62), (1.0, 2.45), (1.0, 2.52), (0, 2.80)], a0 + .05, a1 - .05, 'METAL', (.13, .12, .12)); f.quad(a0, a1, 0, .12, .05, 'CONCRETE', GREY)
        for i in range(n): a = a0 + .5 + i * (a1 - a0 - 2.4) / max(1, n - 1); s.lantern(f, a, 2.38, .75, (1, .16, .08) if red else (1, .9, .72))
        s.light(f, (a0 + a1) / 2, 2.2, .9, (1, .55, .25), 8, 9)
        if s.lod: return
        k = int((c - .75 - a0 - .18) / .16)
        for i in range(k + 1): a = a0 + .18 + (c - .93 - a0) * i / k; f.box(a - .015, a + .015, .7, 2.4, .03, .07, 'WOOD', W, 0, 'bud')
        for i in range(4): f.quad(c - .72 + i * .36, c - .72 + i * .36 + .34, 1.62, 2.28, .13 + .015 * (i % 2), 'SIDING', cloth, 6); f.quad(c - .72 + i * .36, c - .72 + i * .36 + .34, 1.62, 2.28, .128 + .015 * (i % 2), 'SIDING', cloth, 6, back=True)
        f.box(c - .78, c + .78, 2.28, 2.31, .1, .15, 'WOOD', (.45, .32, .2)); f.box(a0 + .1, c - .85, .0, .42, .06, .36, 'WOOD', (.33, .22, .14)); s.menu(f, a0 + .45, .95); r = s.rnd(a0)
        for i in range(2): a = c - 1.25 - i * .5; f.box(a - .19, a + .19, 0, .3, .42, .75, 'METAL', r.choice([(.70, .55, .08), (.55, .08, .06), (.1, .2, .45)]))
        s.fan(f, a0 + .5, 2.62 + .35)
    def g_gar(s, f, a0, a1, H, skin, h=2.5, dep=5.5, sign=True, col=(.42, .42, .41)): # way in for cars
        a0, a1 = s.jamb(f, a0, a1, H, skin); s.hole(f, a0, a1, h, H, skin, dep, ('CONCRETE', col, 0), .03, (.03, .03, .03))
        if s.lod == 2: return
        f.quad(a0, a1, 0, h, -dep, 'CONCRETE', (.3, .3, .3)); f.box(a0, a1, h - .22, h + .02, 0, .08, 'METAL', (.80, .62, .04)); [f.box((a0 + a1) / 2 - .6, (a0 + a1) / 2 + .6, h - .06, h - .02, -q - .1, -q, 'EMISSIVE', COOL, 40, 'u') for q in (1.2, 3.6)]; s.light(f, (a0 + a1) / 2, h - .4, -.6, COOL, 5, 9)
        if s.lod == 0:
            n = int((a1 - a0) / .5); [f.prof([(a0 + (i + .1) * .5, h - .2), (a0 + (i + .35) * .5, h - .2), (a0 + (i + .75) * .5, h), (a0 + (i + .5) * .5, h)], .07, .09, 'METAL', BLACK, 0, False) for i in range(n)]
            for a in (a0, a1): f.box(a - .06, a + .06, 0, 1.0, -.1, .1, 'METAL', (.80, .62, .04))
    def g_glass(s, f, a0, a1, H, skin, warm=False, k=0, col=None, d=0): # high lit lobby behind glass
        n = max(1, round((a1 - a0) / 3)); f.quad(a0, a1, 0, H, d, 'OFFICE', col or (.30, .30, .31), lobby(min(n, 6), warm, k), [(0, 4.4), (3 * n, 4.4), (3 * n, 7.9), (0, 7.9)])
        if s.lod: return
        w = (a1 - a0) / n; [f.box(a0 + i * w - .04, a0 + i * w + .04, 0, H, d, d + .12, 'METAL', (.2, .2, .21), 0, 'bud') for i in range(n + 1)]
    # ---- signs
    def pic(s, f, a0, a1, y0, y1, d, kind, i, glow=30, crop=0, mat='SIGN', back=False):
        q = sign_uv(kind, i)
        if crop: c = (q[0][1] + q[2][1]) / 2; e = (q[0][1] - q[2][1]) / 2 * crop; q = [(q[0][0], c + e), (q[1][0], c + e), (q[1][0], c - e), (q[0][0], c - e)]
        f.quad(a0, a1, y0, y1, d, mat, (1, 1, 1), glow, q)
    def hsign(s, f, a0, a1, y0, y1, d, i, glow=26, dark=(.06, .06, .07)):
        if s.lod < 2: f.box(a0 - .05, a1 + .05, y0 - .05, y1 + .05, 0, d - .015, 'METAL', dark)
        s.pic(f, a0, a1, y0, y1, d if s.lod < 2 else .05, 1, i, glow)
    def blade(s, f, a, y0, y1, d0, d1, i, glow=40, kind=0, t=.13, arms=True): # sign standing out from the wall, seen from both sides
        q = sign_uv(kind, i); e = t + .012
        if s.lod < 2:
            f.box(a - t, a + t, y0 - .05, y1 + .05, d0 - .04, d1 + .04, 'METAL', (.08, .08, .09), 0, '')
            if arms and s.lod == 0: [f.box(a - .03, a + .03, y - .03, y + .03, 0, d0, 'GALV') for y in (y0 + (y1 - y0) * .15, y1 - (y1 - y0) * .15)]
        P = [f.pt(a + e, y0, d1), f.pt(a + e, y0, d0), f.pt(a + e, y1, d0), f.pt(a + e, y1, d1)]; s.m.poly(P, 'SIGN', (1, 1, 1), glow, q); P = [f.pt(a - e, y0, d0), f.pt(a - e, y0, d1), f.pt(a - e, y1, d1), f.pt(a - e, y1, d0)]; s.m.poly(P, 'SIGN', (1, 1, 1), glow, q)
    def stack(s, f, a, y0, n, h, ids, d0=.25, w=1.1, glow=34, gap=.10): # one board per tenant above each other
        if s.lod < 2: f.box(a - .09, a + .09, y0 - .08, y0 + n * (h + gap), d0 - .06, d0 + w + .06, 'METAL', (.10, .10, .11), 0, '')
        if s.lod == 2: s.blade(f, a, y0, y0 + n * (h + gap), d0, d0 + w, ids[0], glow); return
        for i in range(n):
            y = y0 + i * (h + gap); q = sign_uv(1, ids[i % len(ids)]); y1 = y + h
            for g in (1, -1): P = [f.pt(a + g * .105, yy, d) for yy, d in ((y, d0 + w if g > 0 else d0), (y, d0 if g > 0 else d0 + w), (y1, d0 if g > 0 else d0 + w), (y1, d0 + w if g > 0 else d0))]; s.m.poly(P, 'SIGN', (1, 1, 1), glow, q)
        if s.lod == 0: [f.box(a - .03, a + .03, y0 + i * n * (h + gap) / 3, y0 + i * n * (h + gap) / 3 + .06, 0, d0, 'GALV') for i in range(4)]
    def neon(s, f, pts, col, glow=60, r=.03, d=.08): # glowing tube along the wall
        if s.lod == 2: r *= 2.5
        for (a, y), (b, z) in zip(pts, pts[1:]):
            if s.lod < 2 or abs(a - b) + abs(y - z) > 5: f.box(min(a, b) - r, max(a, b) + r, min(y, z) - r, max(y, z) + r, d - r, d + r, 'EMISSIVE', col, glow, 'bud' if a == b else 'blr') if s.lod < 2 else f.quad(min(a, b) - r, max(a, b) + r, min(y, z) - r, max(y, z) + r, d, 'EMISSIVE', col, glow)
    def bill(s, f, a0, a1, y, h, d, i, glow=26, legs=1.2, screen=False, back=2.2): # billboard on a steel frame on the roof (y = roof)
        y0 = y + legs; crop = min(1, h / (a1 - a0))
        if s.lod < 2: f.box(a0 - .12, a1 + .12, y0 - .12, y0 + h + .12, d - .25, d - .02, 'METAL', (.10, .10, .11), 0, '')
        else: f.quad(a0, a1, y0, y0 + h, d - .1, 'METAL', (.10, .10, .11), back=True)
        s.pic(f, a0, a1, y0, y0 + h, d, 2, i, glow, crop, 'SCREEN' if screen else 'SIGN')
        if s.lod == 2: return
        n = max(2, int((a1 - a0) / 2.5))
        for k in range(n + 1): a = a0 + .2 + (a1 - a0 - .4) * k / n; f.box(a - .06, a + .06, y, y0 + h * .9, d - .42, d - .27, 'GALV', (1, 1, 1), 0, 'du'); f.tube([(a, y, d - back), (a, y0 + h * .75, d - .35)], .05, 4, 'GALV')
        if s.lod == 0:
            f.box(a0, a1, y0 - .55, y0 - .5, d - .3, d + .35, 'GALV', (1, 1, 1), 0, '')
            for k in range(n): a = a0 + (a1 - a0) * (k + .5) / n; f.tube([(a, y0 - .5, d + .1), (a, y0 - .3, d + .75)], .025, 4, 'GALV'); f.box(a - .16, a + .16, y0 - .36, y0 - .24, d + .7, d + .85, 'METAL', DARK, 0, '')
    # ---- parts on the wall
    def ac(s, f, a, y, d=.02, feet=True, col=(.74, .74, .70)): # outdoor unit of an air conditioner, .8 m wide, a = left edge
        if s.lod == 2: return
        f.box(a, a + .8, y, y + .56, d + .06, d + .36, 'METAL', col, 0, 'budlr' if s.lod else 'b')
        if s.lod: return
        near = y < 14
        c = f.pt(a + .31, y + .28, d + .372); n = 10; s.m.poly([f.pt(a + .31 + .22 * cos(2 * pi * k / n), y + .28 + .22 * sin(2 * pi * k / n), d + .372) for k in range(n)], 'METAL', (.07, .07, .07))
        if near and feet: [f.box(a + q, a + q + .04, y - .05, y, 0, d + .4, 'GALV') for q in (.1, .66)]; [f.tube([(a + q, y - .35, .02), (a + q, y - .04, d + .36)], .015, 3, 'GALV') for q in (.12, .68)]
        if near: f.tube([(a + .82, y + .15, d + .2), (a + .92, y + .1, .06), (a + .92, y - .9, .05)], .028, 4, 'METAL', (.80, .78, .70))
    def pipe(s, f, a, y0, y1, r=.05, col=(.52, .50, .47), d=None): # down pipe
        d = r + .04 if d is None else d
        if s.lod == 1: f.box(a - r, a + r, y0, y1, d - r, d + r, 'METAL', col, 0, 'bud')
        if s.lod: return
        f.tube([(a, y0, d), (a, y1, d)], r, 6, 'METAL', col); y = y0 + 1.2
        while y < y1: f.box(a - r - .03, a + r + .03, y, y + .05, 0, d + r + .012, 'METAL', (.4, .4, .4), 0, 'bud'); y += 3.4
    def duct(s, f, pts, w=.45, col=(.58, .59, .59), mat='METAL', t=.4, seams=True): # square sheet metal duct; pts (a, y) with straight runs
        if s.lod == 2: return
        for (a, y), (b, z) in zip(pts, pts[1:]):
            f.box(min(a, b) - w / 2, max(a, b) + w / 2, min(y, z) - w / 2, max(y, z) + w / 2, .08, .08 + t, mat, col, 0, '')
            if s.lod == 0 and seams:
                n = int(max(abs(a - b), abs(y - z)) / 2.2)
                for i in range(1, n + 1): k = i / (n + 1); p, q = a + (b - a) * k, y + (z - y) * k; e = w / 2 + .025; f.box(p - (e if a == b else .03), p + (e if a == b else .03), q - (.03 if a == b else e), q + (.03 if a == b else e), .06, .105 + t, 'METAL', tuple(c * .8 for c in col))
    def fan(s, f, a, y, r=.22): # wall fan with hood
        if s.lod: return
        f.box(a - r, a + r, y - r, y + r, 0, .12, 'METAL', (.45, .45, .44)); f.cross([(.12, y + r + .04), (.12, y + r), (.42, y - r * .4), (.42, y - r * .4 + .04)], a - r - .02, a + r + .02, 'METAL', (.55, .55, .53))
    def cables(s, f, pts, n=3, r=.016, sag=.0, col=(.03, .03, .03)):
        if s.lod: return
        for i in range(n):
            q = []
            for (a, y, d), (b, z, e) in zip(pts, pts[1:]): q += [(a + (b - a) * t + i * .045 * (y != z), y + (z - y) * t - i * .05 * (a != b) - sag * (1 + .25 * i) * 4 * t * (1 - t), d + (e - d) * t) for t in ((0, .25, .5, .75) if sag else (0,))]
            a, y, d = pts[-1]; f.tube(q + [(a + i * .045, y - i * .05, d)], r, 3, 'RUBBER', col)
    def lantern(s, f, a, y, d, col=(1, .16, .08), r=.17):
        if s.lod == 2: return
        n = 8 if s.lod == 0 else 5; f.cyl((a, y - .48, d), (a, y, d), r, r, n, 'SHOJI', col, 34, False)
        if s.lod == 0: f.cyl((a, y, d), (a, y + .05, d), r * .7, r * .7, 8, 'WOOD', (.05, .04, .04)); f.cyl((a, y - .53, d), (a, y - .48, d), r * .7, r * .7, 8, 'WOOD', (.05, .04, .04)); f.tube([(a, y + .05, d), (a, y + .3, d)], .008, 3, 'RUBBER')
    def canopy(s, f, a0, a1, y, dep, t, col, lamps=0, d0=0): # flat roof over the pavement
        if s.lod == 2: f.quad(a0, a1, y, y + t, dep, 'METAL', col); f.flat(a0, a1, d0, dep, y + t, 'METAL', col); return
        f.box(a0, a1, y, y + t, d0, dep, 'METAL', col)
        if s.lod == 0: [f.box(a0 + (a1 - a0) * (i + .5) / lamps - .12, a0 + (a1 - a0) * (i + .5) / lamps + .12, y - .03, y - .001, dep * .5 - .12, dep * .5 + .12, 'EMISSIVE', WARM, 60, 'u') for i in range(lamps)]; f.box(a0 + .02, a1 - .02, y + t, y + t + .04, d0, dep - .03, 'METAL', tuple(c * .7 for c in col))
    def awning(s, f, a0, a1, y, dep, col, stripe=(.80, .78, .72)): # cloth blind; two colours in stripes when near
        if s.lod == 2: return
        n = max(2, int((a1 - a0) / .45)) if stripe and s.lod == 0 else 1; w = (a1 - a0) / n
        for i in range(n):
            c = stripe if stripe and i % 2 else col; p, q = a0 + i * w, a0 + i * w + w; A, C, D = (0, y + .55), (dep, y + .05), (dep, y - .16)
            for (d, z), (e, v) in ((A, C), (C, D)): P = [f.pt(p, v, e), f.pt(q, v, e), f.pt(q, z, d), f.pt(p, z, d)]; s.m.poly(P, 'SIDING', c, 6); s.m.poly([V(*u) - V(*f.pt(0, 0, .012)) + V(*f.pt(0, 0, 0)) for u in P][::-1], 'SIDING', tuple(k * .55 for k in c), 6)
        if s.lod == 0: [f.tube([(a, y - .35, .02), (a, y + .03, dep - .05)], .014, 4, 'GALV') for a in (a0 + .05, a1 - .05)]
    def stair(s, f, a0, a1, y0, fh, nf, d0=.1, w=1.0, col=(.40, .42, .43)): # steel fire stair in zigzag in front of a wall
        if s.lod == 2: return
        d1 = d0 + w
        for i in range(nf):
            y = y0 + i * fh; p, q = (a0 + .9, a1 - .9) if i % 2 == 0 else (a1 - .9, a0 + .9); n = 4; t = .16; f.prof([(p, y - t), (q, y + fh - t), (q, y + fh), (p, y)] if q > p else [(q, y + fh - t), (p, y - t), (p, y), (q, y + fh)], d0, d1, 'METAL', col, 0, s.lod == 0)
            e0, e1 = (a1 - .9, a1) if i % 2 == 0 else (a0, a0 + .9); f.box(e0, e1, y + fh - .1, y + fh, d0, d1, 'METAL', col, 0, 'budlr'[:5 * s.lod])
            if s.lod: continue
            f.tube([(p, y + 1.0, d1), (q, y + fh + 1.0, d1)], .022, 4, 'METAL', col); f.tube([(e0, y + fh + 1.0, d1), (e1, y + fh + 1.0, d1)], .022, 4, 'METAL', col); f.tube([(p, y + .5, d1), (q, y + fh + .5, d1)], .014, 3, 'METAL', col)
            for k in range(n): u = (k + .5) / n; f.box(p + (q - p) * u - .012, p + (q - p) * u + .012, y + fh * u, y + fh * u + 1.0, d1 - .012, d1 + .012, 'METAL', col, 0, 'bud')
        for a in (a0 + .05, a1 - .05): f.box(a - .05, a + .05, 0, y0 + nf * fh, d1 - .1, d1, 'METAL', col, 0, 'bu')
    def balc(s, f, y0, fh, nf, a0=0, a1=None, dep=1.1, kind='solid', col=WHITE, bays=1, slab=GREY, clutter=.5, skip=(), h=1.08, mat='CONCRETE', par=0, key=0, merge=False): # rows of balconies; y0 = floor of the first one. merge: far away the windowed wall itself steps forward, its spandrels stand for the parapets
        a1 = f.L if a1 is None else a1; w = (a1 - a0) / bays; mt = {'solid': (mat, col, par), 'glass': ('METAL', col, 0), 'bars': ('METAL', col, 0)}[kind]
        if merge and s.lod == 2:
            for q in f.facs:
                if q[0] > a0 - .4 and q[1] < a1 + .4: f.quad(*q[:4], dep, q[4], tuple((c + e) / 2 for c, e in zip(q[5], col)), q[6], q[7]); f.cheek(q[0], q[2], q[3], 0, dep, *mt, right=False); f.cheek(q[1], q[2], q[3], 0, dep, *mt)
            return
        for i in range(nf):
            if i in skip: continue
            y = y0 + i * fh
            if s.lod == 2: f.quad(a0, a1, y - .16, y + (h if kind != 'bars' else .1), dep, *mt); continue
            if s.lod and kind != 'bars': f.box(a0, a1, y - .16, y + h, 0, dep, *mt); continue
            f.box(a0, a1, y - .16, y, 0, dep, 'CONCRETE', slab)
            if kind == 'solid': f.box(a0, a1, y, y + h, dep - .1, dep, *mt, 'd'); [f.box(p, p + .1, y, y + h, 0, dep - .1, *mt, 'bdf') for p in (a0, a1 - .1)]
            elif kind == 'glass': f.box(a0, a1, y + .06, y + h - .06, dep - .05, dep - .02, *mt, ''); [f.box(p, p + .03, y + .06, y + h - .06, 0, dep - .05, *mt, 'bf') for p in (a0 + .02, a1 - .05)]
            if kind != 'solid': f.box(a0, a1, y + h - .05, y + h, dep - .07, dep, 'GALV', (1, 1, 1), 0, '')
            if kind == 'bars':
                for p in (a0 + .02, a1 - .02): f.box(p - .02, p + .02, y + h - .05, y + h, 0, dep, 'GALV', (1, 1, 1), 0, '')
                n = int((a1 - a0) / (.16 if s.lod == 0 else .9)); [f.box(a0 + (a1 - a0) * k / n - .011, a0 + (a1 - a0) * k / n + .011, y, y + h - .05, dep - .05, dep - .03, 'METAL', col, 0, 'bud' if s.lod == 0 else 'budlr') for k in range(n + 1)]
            if s.lod: continue
            for k in range(1, bays): f.box(a0 + k * w - .02, a0 + k * w + .02, y, y + min(1.9, fh - .5), 0, dep - .1, 'METAL', (.70, .70, .68), 0, 'bd')
            for k in range(bays):
                r = s.rnd(key, i, k, 3); a = a0 + k * w
                if r.random() < clutter: s.ac(f, a + r.uniform(.12, .3), y + .05, .1, feet=False)
                if r.random() < clutter * .75: s.wash(f, a + .9, a + w - .15, y + 1.75, dep * .62, r)
                if r.random() < clutter * .4: q = a + w - .5; f.box(q - .14, q + .14, y, y + .24, dep - .45, dep - .15, 'WOOD', (.5, .26, .17)); s.bush(f, q, y + .24, dep - .3, .28, r)
    def wash(s, f, a0, a1, y, d, r): # clothes on a pole
        if a1 - a0 < .5: return
        f.tube([(a0, y, d), (a1, y, d)], .014, 3, 'GALV'); a = a0 + .08
        while a < a1 - .3: w = min(r.uniform(.28, .6), a1 - a); h = r.uniform(.35, .85); c = r.choice([(.82, .82, .80), (.50, .60, .74), (.72, .42, .40), (.80, .75, .58), (.25, .28, .33), (.62, .74, .66)]); f.quad(a, a + w, y - h, y - .02, d + .008, 'SIDING', c, 6); f.quad(a, a + w, y - h, y - .02, d - .004, 'SIDING', c, 6, back=True); a += w + r.uniform(.05, .3)
    def bush(s, f, a, y, d, h, r):
        for k in range(9): t = r.uniform(0, 6.28); l = h * r.uniform(.6, 1.2); g = r.uniform(.7, 1.1); p, q = V(*f.pt(a, y, d)), V(*f.pt(a + cos(t) * l * .6, y + l, d + sin(t) * l * .6)); w = V(-sin(t), 0, cos(t)) * .07 * h / .28; s.m.poly([p, p.lerp(q, .5) + w, q, p.lerp(q, .5) - w], 'LEAF', (.40 * g, .58 * g, .26 * g)); s.m.poly([p, p.lerp(q, .5) - w, q, p.lerp(q, .5) + w], 'LEAF', (.36 * g, .52 * g, .24 * g))
    # ---- things on the pavement
    def menu(s, f, a, d, i=5): # folding board
        if s.lod: return
        for g in (1, -1): f.m.poly([f.pt(a - .28, 0, d + g * .22), f.pt(a + .28, 0, d + g * .22), f.pt(a + .22, .95, d + g * .02), f.pt(a - .22, .95, d + g * .02)][::g], 'WOOD', (.12, .10, .09))
        f.m.poly([f.pt(a - .22, .18, d + .195), f.pt(a + .22, .18, d + .195), f.pt(a + .19, .85, d + .055), f.pt(a - .19, .85, d + .055)], 'SIGN', (1, 1, 1), 5, sign_uv(0, i))
    def pot(s, f, a, d, k=1.0, col=(.5, .27, .18)):
        if s.lod: return
        f.cyl((a, 0, d), (a, .34 * k, d), .14 * k, .19 * k, 8, 'WOOD', col); s.bush(f, a, .3 * k, d, .55 * k, s.rnd(a, d))
    def bike(s, f, a, d, col=(.15, .22, .4)): # simple town bicycle standing square to the wall
        if s.lod: return
        for z in (-.5, .5): f.tube([(a, .33 + .32 * sin(k * pi / 5), d + z + .32 * cos(k * pi / 5)) for k in range(11)], .02, 3, 'RUBBER')
        f.tube([(a, .33, d - .5), (a, .30, d - .05), (a, .80, d + .36), (a, .33, d + .5)], .02, 3, 'METAL', col); f.tube([(a, .30, d - .05), (a, .85, d - .2), (a, .33, d - .5)], .018, 3, 'METAL', col); f.tube([(a - .26, 1.0, d + .2), (a, .98, d + .34), (a + .26, 1.0, d + .2)], .014, 3, 'GALV'); f.box(a - .08, a + .08, .84, .9, d - .33, d - .08, 'RUBBER', (1, 1, 1), 0, ''); f.box(a - .16, a + .16, .72, .95, d + .45, d + .72, 'METAL', (.25, .25, .25), 0, '')
    def bikes(s, f, a, n, d=.75):
        if s.lod: return
        f.tube([(a - .3, .45, d + .35), (a + n * .55 - .2, .45, d + .35)], .025, 5, 'GALV'); [f.tube([(q, 0, d + .35), (q, .45, d + .35)], .025, 4, 'GALV') for q in (a - .3, a + n * .55 - .2)]; r = s.rnd(a, 77)
        for i in range(n): s.bike(f, a + i * .55, d - r.uniform(0, .08), r.choice([(.45, .05, .05), (.10, .16, .35), (.62, .62, .60), (.1, .28, .2)]))
    def crates(s, f, a, d=.35, n=4):
        if s.lod: return
        r = s.rnd(a, 9)
        for i in range(n): x = a + (i % 2) * .5; y = (i // 2) * .31; f.box(x - .22, x + .22, y, y + .29, d - .17, d + .17, 'METAL', r.choice([(.72, .52, .06), (.55, .08, .06), (.08, .2, .45), (.6, .6, .58)]), 0, 'd')
    # ---- on the roof; x, z in the model's space, y = roof
    def rb(s, x, y, z, w, h, d, mat='METAL', col=STEEL, par=0, lods=2, skip='d'):
        if s.lod <= lods: s.m.box((x, y + h / 2, z), (w / 2, h / 2, d / 2), mat, col, par, 0, skip)
    def hut(s, x, y, z, w=3, h=2.7, d=3.2, skin=('CONCRETE', 0, GREY)): # head of the stairs
        s.m.box((x, y + h / 2, z), (w / 2, h / 2, d / 2), skin[0], skin[2], skin[1], 0, 'd' if s.lod < 2 else 'db')
        if s.lod == 0: s.rb(x, y + h, z, w + .3, .12, d + .3, 'CONCRETE', GREY, skip=''); s.m.box((x - w * .2, y + 1.05, z + d / 2 + .02), (.45, 1.05, .03), 'METAL', (.36, .38, .38), 0, 0, 'b'); s.m.box((x - w * .2, y + 2.3, z + d / 2 + .06), (.1, .06, .06), 'EMISSIVE', WARM, 40)
    def tank(s, x, y, z, r=1.0, h=2.0, col=(.62, .66, .66), square=False, legs=1.2): # water tank on legs
        if s.lod == 2 and r < 1.35: return
        if square: s.rb(x, y + legs, z, r * 2, h, r * 1.6, 'METAL', col, skip='')
        elif s.lod == 2: s.rb(x, y + legs, z, r * 1.7, h, r * 1.7, 'METAL', col, skip='')
        else: n = 12 if s.lod == 0 else 7; s.m.cyl((x, y + legs, z), (x, y + legs + h, z), r, r, n, 'METAL', col); s.m.cyl((x, y + legs + h, z), (x, y + legs + h + .3, z), r, r * .25, n, 'METAL', col)
        if s.lod == 2: return
        for i in range(4): s.rb(x + (r * .65 if i & 1 else -r * .65), y, z + (r * .6 if i & 2 else -r * .6), .1, legs, .1, 'GALV', (1, 1, 1), skip='du')
        if s.lod == 0:
            s.m.tube([V(x + r * .3, y, z), V(x + r * .3, y + legs, z)], .06, 5, 'METAL', (.5, .5, .48)); L = r + .12
            for q in (-.2, .2): s.m.tube([V(x + q, y, z + L), V(x + q, y + legs + h + .3, z + L)], .018, 3, 'GALV')
            for i in range(int((legs + h) / .4)): s.m.tube([V(x - .2, y + .3 + i * .4, z + L), V(x + .2, y + .3 + i * .4, z + L)], .014, 3, 'GALV')
            if square: [s.rb(x, y + legs + h * k / 3, z, r * 2 + .06, .05, r * 1.6 + .06, 'METAL', tuple(c * .8 for c in col), skip='') for k in (1, 2)]
    def vrf(s, x, y, z, n=3, col=(.70, .71, .69), gap=1.25): # row of big outdoor units
        if s.lod == 2: return
        if s.lod == 1: s.rb(x, y + .15, z, n * gap - .2, 1.6, .75, 'METAL', col); return
        for i in range(n):
            a = x + (i - (n - 1) / 2) * gap; s.rb(a, y + .15, z, 1.05, 1.6, .75, 'METAL', col); s.m.poly([(a + .34 * cos(-k * pi / 5), y + 1.77, z + .34 * sin(-k * pi / 5)) for k in range(10)], 'METAL', (.08, .08, .08)); s.m.box((a, y + .95, z + .385), (.42, .55, .01), 'METAL', (.25, .26, .26), 0, 0, 'b')
        s.rb(x, y, z, n * gap, .15, .9, 'CONCRETE', GREY); s.m.tube([V(x - n * gap / 2, y + .3, z - .5), V(x + n * gap / 2 + .6, y + .3, z - .5), V(x + n * gap / 2 + .6, y + .05, z - 1.4)], .07, 5, 'METAL', (.75, .74, .70))
    def cool(s, x, y, z, w=2.4, col=(.55, .58, .58)): # cooling tower
        s.rb(x, y + .5, z, w, 2.2, w, 'METAL', col, skip=('', 'd', 'db')[s.lod])
        if s.lod: return
        s.m.cyl((x, y + 2.7, z), (x, y + 3.2, z), w * .4, w * .44, 14, 'METAL', (.45, .47, .47), 0, False); s.m.poly([(x + w * .4 * cos(-k * pi / 6), y + 2.95, z + w * .4 * sin(-k * pi / 6)) for k in range(12)], 'METAL', (.06, .06, .06))
        for q in (-1, 1): s.m.box((x, y + 1.2, z + q * (w / 2 + .01)), (w * .42, .45, .02), 'METAL', (.12, .13, .13)); s.rb(x + q * w * .4, y, z, .15, .5, w, 'GALV')
    def mast(s, x, y, z, h=5, red=False): # aerials
        if s.lod == 2: return
        s.m.cyl((x, y, z), (x, y + h, z), .045, .025, 5, 'GALV')
        if s.lod == 0: [s.m.box((x, y + h * .82 + k * .22, z), (.5 - k * .07, .012, .012), 'GALV') for k in range(4)]; s.m.box((x, y + h * .9, z), (.012, .012, .6), 'GALV'); s.m.tube([V(x, y + h * .7, z), V(x + 1.6, y, z - .6)], .008, 3, 'GALV')
        if red: s.m.box((x, y + h + .08, z), (.09, .11, .09), 'EMISSIVE', (1, .05, .03), 70)
    def dish(s, x, y, z, r=.6):
        if s.lod: return
        n = 10; c = V(x, y + 1.1, z); rim = [c + V(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n) * .9, .28 + r * .3 * sin(2 * pi * k / n)) for k in range(n)]; s.m.mesh([c] + rim, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)], 'METAL', (.75, .75, .73)); s.m.cyl((x, y, z), (x, y + 1.1, z), .05, .05, 5, 'GALV')
    def rail(s, P, y, h=1.1, gap=1.6, col=(.6, .61, .6)): # railing along an outline
        if s.lod == 2: return
        for p, q in zip(P, P[1:]):
            L = hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int(L / gap)); g = F(s.m, p, q); [g.box(0, L, y + h * k, y + h * k + .04, -.02, .02, 'METAL', col, 0, 'lr') for k in ((1, .55) if s.lod == 0 else (1,))]
            if s.lod == 0: [g.box(L * i / n - .02, L * i / n + .02, y, y + h, -.02, .02, 'METAL', col, 0, 'ud') for i in range(n + 1)]
    def back(s, y0, top, nf, fh, skin, n=2, f=None, ac=.6, stair=None, duct=None, win=None): # the yard side: windows, air conditioners, pipes, door
        f = f or s.k; L = f.L; w = 2.4; pos = [L * (i + .5) / n for i in range(n)]; pos = pos[::2] if s.lod == 2 and n > 3 else pos
        s.side(f, y0, top, skin, [(p - w / 2, p + w / 2, 1) for p in pos] if L > 4 else [(L / 2 - 1, L / 2 + 1, 1)], y0, fh, nf, win=win)
        for i in range(nf):
            for k, p in enumerate(pos):
                if s.rnd(i, k, 41).random() < ac: s.ac(f, p - 2.2 if p > 2.4 else p + 1.25, y0 + i * fh + .5)
        s.pipe(f, .3, .1, top - .3, .06); s.pipe(f, L - .35, .1, top - .3, .05); s.pipe(f, L - .55, .1, y0 + fh, .035, (.7, .68, .62))
        if s.lod < 2: f.box(L * .72, L * .72 + .9, 0, 2.05, 0, .05, 'METAL', (.33, .36, .37), 0, 'bd'); f.box(L * .3 - .5, L * .3 + .5, .0, 1.3, .02, .5, 'METAL', (.5, .52, .5))
        if s.lod == 0: s.fan(f, L * .55, 2.6); f.box(L * .72 + .3, L * .72 + .55, 2.25, 2.4, 0, .12, 'EMISSIVE', WARM, 26); [f.box(.6 + i * .33, .84 + i * .33, 1.3, 1.7, 0, .16, 'METAL', (.7, .7, .66)) for i in range(4 if L > 6 else 2)]; s.cables(f, [(.75, 1.7, .05), (.75, top * .55, .05)], 2)
        if duct: s.duct(f, [(duct, 2.6), (duct, top + .8)])
        if stair: s.stair(f, stair[0], stair[1], y0, fh, nf)
    def party(s, f, y0, top, nf, fh, skin, strips=(), acs=(), pipes=(.4,), win=None): # wall towards the neighbour
        s.side(f, y0, top, skin, strips, y0, fh, nf, win=win); [s.pipe(f, p if p > 0 else f.L + p, .1, top - .2, .05) for p in pipes]
        for a, i in acs: s.ac(f, a, y0 + i * fh + .4)
        if s.lod == 0: s.fan(f, f.L * .8, 2.5); s.cables(f, [(f.L * .12, 1.2, .04), (f.L * .12, top - 1, .04)], 2)
    def openstair(s, f, a0, a1, y0, fh, nf, skin, dep=2.4, lamp=WARM, inner=(.46, .46, .45), top=0): # stairwell open to the street, one landing with a parapet per floor
        y1 = y0 + nf * fh
        if s.lod == 2 and nf > 8: s.fac(f, AP(12, skin[2]), y0, y1, nf, 2, a0, a1); return
        f.quad(a0, a1, y0, y1, -dep, 'CONCRETE', inner); f.cheek(a0 + .15, y0, y1, -dep, 0, 'CONCRETE', inner, right=True); f.cheek(a1 - .15, y0, y1, -dep, 0, 'CONCRETE', inner, right=False); s.wall(f, y0, y1, skin, a0, a0 + .15); s.wall(f, y0, y1, skin, a1 - .15, a1); a0 += .15; a1 -= .15
        for i in range(nf):
            y = y0 + i * fh
            if s.lod == 2: f.quad(a0, a1, y - .2, y + 1.05, 0, *(skin[0], skin[2], skin[1])) if skin[0] not in ('OFFICE', 'APARTMENT') else f.quad(a0, a1, y - .2, y + 1.05, 0, 'CONCRETE', skin[2]); continue
            m = ('CONCRETE', skin[2], 0) if skin[0] in ('OFFICE', 'APARTMENT') else (skin[0], skin[2], skin[1]); f.box(a0, a1, y - .2, y + 1.05, -.14, -.002, *m, '' if s.lod == 0 else 'blr'); f.box(a0, a1, y - .18, y, -1.15, -.14, 'CONCRETE', GREY, 0, 'lrf' if s.lod == 0 else 'lrfb'); f.cross([(-dep, y + fh * .5 - .15), (-1.15, y - .15), (-1.15, y), (-dep, y + fh * .5)], a0, (a0 + a1) / 2, 'CONCRETE', GREY, 0, s.lod == 0)
            f.box((a0 + a1) / 2 - .25, (a0 + a1) / 2 + .25, y + fh - .28, y + fh - .22, -.8, -.6, 'EMISSIVE', lamp, 45, '' if s.lod == 0 else 'blru')
            if s.lod == 0: f.box(a0, a1, y + 1.05, y + 1.10, -.12, -.02, 'GALV', (1, 1, 1), 0, '')
        f.flat(a0, a1, -dep, 0, y1, 'CONCRETE', inner, up=False)
def shell(b, skin, H, fh, nf, ph=.9, L=None, R=None, K=None, rim=GREY): # side walls, back and roof of a plain block; the front is up to the caller
    top = H + fh * nf; b.h = top + ph; b.body(b.pts, 0, top + ph, [None] * len(b.pts), ph, rim=rim)
    if L is not False: b.party(b.l, H, top + ph, nf, fh, skin, **(L or {}))
    if R is not False: b.party(b.r, H, top + ph, nf, fh, skin, **(R or {}))
    if K is not False: b.back(H, top + ph, nf, fh, skin, **(K or {}))
    b.wall(b.f, top, top + ph, skin); return top
def AP(seed, col): return ('APARTMENT', seed, col)
def OF(seed, col): return ('OFFICE', seed, col)
def RE(col): return ('SIDING', 3, col)      # render, tinted per copy
def TI(col): return ('SIDING', 5, col)      # brick tiles, tinted per copy
def ST(col): return ('SIDING', 6, col)      # stucco
def MS(col): return ('SIDING', 4, col)      # metal sheet
def CO(col): return ('CONCRETE', 0, col)
def CU(style, seed, tone, col=(1, 1, 1)): return ('CURTAIN', curtain(style, seed, tone), col)

# ------------------------------------------------------------ pencil buildings
def pen1(lod): # eight tenants above each other, open stair tower on the left, stack of signs on the right
    b = B(lod, 5.8, 11, 1); f = b.f; s = AP(12, (.56, .53, .48)); H, fh, n = 4.0, 3.3, 8; top = shell(b, s, H, fh, n, L=dict(strips=[(6, 8, 1)], acs=[(4.6, 1), (4.6, 4)]), R=dict(strips=[(3, 5, 1)], acs=[(6, 2), (6, 5), (6, 6)]), K=dict(n=1, stair=(3.2, 5.7)))
    b.ground(f, H, s, [('steps', 1.6, dict(sign=9)), ('izakaya', 4.2, dict(sign=9, n=2, cloth=(.45, .05, .05)))])
    b.openstair(f, 0, 1.6, H, fh, n, s); b.fac(f, OF(9, (.50, .47, .43)), H, top, n, 1, 1.6, 5.8)
    for i in range(n):
        if lod < 2: f.box(1.6, 5.8, H + i * fh - .22, H + i * fh + .22, 0, .16, 'CONCRETE', (.60, .57, .52))
        if i in (0, 2, 3, 5): b.hsign(f, 1.9, 4.6, H + i * fh + .30, H + i * fh + .92, .20, [13, 6, 4, 7][(i + 1) // 2], 34)
        if i in (1, 4, 6): b.ac(f, 2.0, H + i * fh + .28)
    b.stack(f, 5.45, H + .7, 8, .85, [9, 0, 7, 3, 10, 5, 13, 4], .3, 1.1, 38); b.blade(f, 5.45, H + 9.1, H + 14.6, .3, 1.35, 4, 44); b.light(f, 5.2, 8, 1.6, VC[8], 14, 14, .8); b.light(f, 4.6, 16, 1.8, VC[4], 14, 14, 1)
    b.cables(f, [(1.75, 3.6, .1), (1.75, 14, .1), (1.75, top, .1)], 3); b.pipe(f, 1.72, H, top); b.crates(f, 2.3); b.menu(f, 1.75, 1.0)
    b.hut(-1.6, top, -3, 2.4, 2.6, 3.4); b.tank(1.2, top, -7.5, .9, 1.6); b.vrf(1, top, -4, 2); b.mast(-2, top + 2.6, -3.4, 4); return b
def pen2(lod): # house of small bars: glowing board of names, a sign on every floor, glass lift shaft
    b = B(lod, 6.4, 12, 2); f = b.f; s = RE((.40, .38, .42)); H, fh, n = 3.6, 3.0, 8; top = shell(b, s, H, fh, n, 1.2, L=dict(acs=[(3, i) for i in range(1, 8, 2)], pipes=(.4, 2.6)), R=dict(acs=[(5, i) for i in range(0, 8, 2)]), K=dict(n=1, ac=1, duct=4.9, win=AP(3, (.40, .38, .42))))
    b.ground(f, H, s, [('ent', 2.3, dict(h=2.6, dep=2.0, k=1, plate=False, inner=('SIDING', (.20, .10, .14), 5))), ('wall', .5, {}), ('izakaya', 3.6, dict(sign=5, n=2, cloth=(.5, .1, .2)))])
    f.quad(0, 1.5, H, top, 0, 'GLASS'); b.wall(f, H, top, MS((.25, .24, .27)), 1.5, 6.4)
    if lod == 2: b.fac(f, AP(4, (.25, .24, .27)), H - .35, top - .35, n, 2, 1.7, 5.3, .05)
    b.neon(f, [(.12, H + .2), (.12, top - .2)], NEON[3]); b.neon(f, [(1.42, H + .2), (1.42, top - .2)], NEON[3])
    for i in range(n):
        y = H + i * fh; b.hsign(f, 1.75, 5.2, y + 1.75, y + 2.55, .2, [9, 4, 6, 7, 1, 10, 13, 8][i], 38)
        b.win(f, 2.6, y + .55, 1.4, .95, i * 3, lods=1); b.win(f, 4.4, y + .55, 1.4, .95, i * 3 + 1, lods=1)
        if lod < 2: f.box(0, 6.4, y - .10, y + .10, 0, .12, 'METAL', (.10, .10, .11)); f.box(.15, 1.4, y + 2.4, y + 2.5, -.02, .06, 'EMISSIVE', (.75, .4, 1), 40)
    for i in range(6): f.box(5.55, 6.35, H + .6 + i * .75, H + 1.2 + i * .75, .02, .10, 'EMISSIVE', [NEON[0], (1, .9, .7), NEON[1], (1, .9, .7), NEON[2], NEON[4]][i], 22) if lod < 2 else f.quad(5.55, 6.35, H + .6 + i * .75, H + 1.2 + i * .75, .05, 'EMISSIVE', [NEON[0], (1, .9, .7), NEON[1], (1, .9, .7), NEON[2], NEON[4]][i], 22)
    b.blade(f, 5.95, H + 6, H + 11.6, .25, 1.45, 1, 46); b.blade(f, 5.95, H + 13, H + 18.6, .25, 1.45, 4, 46); b.light(f, 5.6, 11, 1.8, VC[1], 18, 15, 1); b.light(f, 5.6, 19, 1.8, VC[4], 16, 15, 1); b.light(f, 1, 3, 1, NEON[3], 8, 9)
    b.bill(f, .5, 5.9, top + 1.2, 3.0, -.6, 3, 30, .5); b.hut(-1.4, top, -8, 3, 2.7, 3); b.vrf(1.4, top, -6, 2); return b
def pen3(lod): # slim glass office between two blades of concrete
    b = B(lod, 6.6, 13, 3); f = b.f; s = CO((.55, .55, .54)); H, fh, n = 4.0, 4.0, 8; top = shell(b, s, H, fh, n, 1.2, K=dict(n=1, ac=0, win=OF(2, (.45, .45, .45))))
    b.ground(f, H, s, [('glass', 4.6, dict(warm=False)), ('ent', 2.0, dict(h=3.0, warm=False, inner=('METAL', (.2, .2, .22), 0)))])
    f.quad(.3, 6.3, H, H + fh * n + 1.2, .35 if lod < 2 else .3, CU(0, 3, 1)[0], (.9, .95, 1), CU(0, 3, 1)[1], [(0, 4), (6, 4), (6, 4 + 4 * n + 1.2), (0, 4 + 4 * n + 1.2)])
    for a in (0, 6.3): f.box(a, a + .3, 0, top + 1.9, -.4, .75, 'CONCRETE', (.62, .62, .61), 0, '' if lod == 0 else 'd')
    if lod < 2:
        f.box(.3, 6.3, H - .25, H + .02, 0, .7, 'METAL', (.22, .23, .24)); f.flat(.3, 6.3, 0, .35, top + 1.2, 'METAL', (.3, .3, .3))
        for i in range(1, n, 2): f.box(.3, 6.3, H + i * fh - .05, H + i * fh + .05, .35, .62, 'METAL', (.30, .31, .33))
    if lod == 0: f.box(.5, 4.4, H - .30, H - .26, .25, .33, 'EMISSIVE', COOL, 40, 'u'); f.box(5.4, 6.1, 1.4, 2.4, 0, .04, 'METAL', (.75, .75, .74)); b.pot(f, .7, .5, 1.3, (.2, .2, .2)); b.pot(f, 4.3, .5, 1.3, (.2, .2, .2))
    b.light(f, 2.5, 3.4, 1, COOL, 8, 11); b.hut(0, top, -9, 3.4, 3, 4); b.vrf(0, top, -4, 3); b.mast(1.5, top + 3, -9, 3); return b
def pen4(lod): # dentist and doctors, white tiles, band windows, green cross
    b = B(lod, 6.2, 10, 4); f = b.f; s = TI((.92, .92, .90)); H, fh, n = 3.8, 3.3, 5; top = shell(b, s, H, fh, n, 1.0, K=dict(n=1, ac=1, win=AP(4, WHITE)), L=dict(acs=[(2, 1), (2, 3)]))
    b.ground(f, H, s, [('ent', 2.2, dict(warm=False, canopy=(.75, .77, .76), k=2)), ('shop', 4.0, dict(seed=13, sign=3, glow=20, step=False))]); b.wall(f, H, top, s)
    for i in range(n):
        y = H + i * fh; b.win(f, 3.55, y + .9, 4.4, 1.5, i * 5 + 2, (.75, .75, .74)); b.win(f, .7, y + .9, .7, 1.5, i * 5 + 3, (.75, .75, .74))
        if lod == 0: f.box(1.35, 5.75, y + .92, y + 1.5, .03, .045, 'METAL', (.75, .86, .84)); f.box(0, 6.2, y - .06, y + .06, 0, .05, 'METAL', (.55, .56, .56))
    b.blade(f, 5.8, H + .8, H + 5.2, .2, 1.3, 13, 26); y = H + 6.2
    if lod < 2: f.box(5.72, 5.88, y, y + 1.2, .3, 1.5, 'METAL', (.85, .87, .86), 0, ''); [f.box(5.70, 5.90, y + p, y + q, .3 + r, .3 + t, 'EMISSIVE', (.1, .9, .4), 24, 'bfud') for p, q, r, t in ((.2, 1.0, .45, .75), (.45, .75, .2, 1.0))]
    b.light(f, 1.2, 3.0, 1.2, COOL, 7, 10); b.bikes(f, 3.2, 3); b.hut(-1.5, top, -7, 2.4, 2.6, 3); b.tank(1.4, top, -7, .8, 1.5, square=True); b.vrf(.5, top, -3, 3); return b
def pen5(lod): # architect's concrete house with roof terraces stepping back
    b = B(lod, 5.6, 12, 5); f = b.f; s = CO((.60, .60, .58)); H, fh = 3.0, 3.0; P1 = rect(-2.8, 2.8, -12, 0); P2 = rect(-2.8, 2.8, -12, -2.6); P3 = rect(-2.8, 2.8, -12, -5.4); b.h = 16
    b.body(P1, 0, 10, [None, s, None, s], 1.0); e = b.body(P2, 9.0, 13, [None, s, None, s], 1.0, low=9); g = b.body(P3, 12, 16, [None, s, None, s], .4, low=12); b.back(H, 16, 4, fh, s, 1, win=AP(8, (.55, .55, .53)))
    b.ground(f, H, s, [('gar', 3.2, dict(h=2.3)), ('ent', 1.5, dict(h=2.3, dep=1.8, inner=('WOOD', (.45, .30, .18), 0), post=False)), ('wall', .9, dict(vent=1))]); b.wall(f, H, 10, s); b.wall(e[0], 9, 13, s); b.wall(g[0], 12, 16, s)
    if lod < 2: f.box(3.1, 5.6, H + .1, 9.4, 0, .75, 'CONCRETE', (.66, .66, .64)); f.box(.4, 2.6, H + .1, H + .2, 0, .9, 'CONCRETE', (.6, .6, .58))
    d = .75 if lod < 2 else .03
    b.win(f, 4.35, H + .4, 1.9, 2.2, 4, sill=False, d=d); b.win(f, 4.35, H + 3.5, 1.9, 2.2, 7, sill=False, d=d); b.win(f, 1.5, H + .25, 2.0, 2.1, 12, sill=False); b.win(f, 1.5, H + 3.6, 2.2, 1.0, 9); b.win(e[0], 2.8, 10.05 - 1, 4.4, 2.3, 17, sill=False); b.win(g[0], 2.8, 12.1, 4.4, 2.4, 23, sill=False)
    for x, w, k in ((b.l, 7, 3), (b.r, 4, 5)): b.win(x, w, H + 1, .6, 1.4, k); b.win(x, w, H + 4, .6, 1.4, k + 1)
    b.rail([(-2.7, -.1), (2.7, -.1)], 10, .3); b.rail([(-2.7, -2.7), (2.7, -2.7)], 13, .3)
    if lod == 0:
        r = b.rnd(3); [b.bush(f, .5 + i * .5, 9.3, -.5, .9, r) for i in range(10)]; [b.bush(f, .7 + i * .7, 12.3, -3.1, .8, r) for i in range(7)]; f.box(.3, 5.3, 9.0, 9.35, -.8, -.25, 'WOOD', (.35, .24, .16), 0, 'd')
        b.pot(f, 5.15, .35, 1.2, (.2, .2, .2)); [b.pipe(x, 1.5, 0, 9.5) for x in (b.l, b.r)]; f.box(3.45, 3.6, 2.45, 2.6, 0, .1, 'EMISSIVE', WARM, 40)
    b.light(f, 4, 2.2, .8, WARM, 7, 9); b.vrf(0, 15.6, -9.5, 2); return b
def pen6(lod): # small shop with a flat above and a steep metal front roof
    b = B(lod, 5.6, 9, 6); f = b.f; s = TI((.80, .62, .50)); H = 3.6; b.h = 10.4; P = rect(-2.8, 2.8, -9, 0); Q = rect(-2.8, 2.8, -9, -1.5)
    b.body(P, 0, 7.6, [None, None, None, None], 0); [b.side(x, 0, 7.6, s) for x in (b.l, b.r)]; b.back(H, 7.6, 1, 3.4, s, 1, win=AP(5, (.6, .5, .42)), ac=1); E = b.body(Q, 7.6, 10.0, [None, s, s, s], .3, low=7.6)
    m = ('METAL', (.17, .19, .20)); p = [f.pt(0, 7.6, .25), f.pt(5.6, 7.6, .25), f.pt(5.6, 10.1, -1.5), f.pt(0, 10.1, -1.5)]; b.m.poly(p, *m); b.m.poly([f.pt(5.6, 7.6, .25), f.pt(5.6, 7.6, -1.5), f.pt(5.6, 10.1, -1.5)], s[0], s[2], s[1]); b.m.poly([f.pt(0, 7.6, .25), f.pt(0, 10.1, -1.5), f.pt(0, 7.6, -1.5)], s[0], s[2], s[1]); f.flat(0, 5.6, 0, .25, 7.6, *m, up=False)
    b.ground(f, H, s, [('shop', 4.0, dict(seed=8, awn=(.10, .30, .22), band=(.12, .26, .20), sign=13, glow=8)), ('door', 1.5, dict(col=(.30, .17, .10)))]); b.wall(f, H, 7.6, s)
    b.win(f, 1.7, H + 1.0, 1.7, 1.5, 3, (.8, .8, .78)); b.win(f, 4.1, H + 1.0, 1.2, 1.5, 8, (.8, .8, .78))
    if lod < 2: f.cross([(-.75, 8.3), (.02, 8.3), (.02, 9.45), (-1.05, 9.5)], 2.0, 3.6, 'METAL', (.75, .75, .73))
    f.quad(2.12, 3.48, 8.42, 9.32, .03 if lod < 2 else -.2, 'HOUSEWIN', (1, 1, 1), housewin(1.36, .9, 21), [(0, 0), (1.36, 0), (1.36, .9), (0, .9)])
    if lod == 0:
        [f.box(a - .012, a + .012, 7.7, 7.75, .1, .2, 'METAL', DARK) for a in (1, 4.6)]; [f.tube([(a, 7.62, .26), (a, 10.08, -1.47)], .018, 3, 'METAL', (.12, .13, .14)) for a in (.7, 1.4, 4.2, 4.9)]
        for a, w in ((1.7, 1.7), (4.1, 1.2)): f.box(a - w / 2, a + w / 2, H + .62, H + .92, .13, .42, 'WOOD', (.32, .2, .12), 0, 'd'); r = b.rnd(a); [b.bush(f, a - w / 2 + .15 + i * .25, H + .85, .28, .28, r) for i in range(int(w / .25))]
        b.menu(f, 3.4, 1.2, 6); b.pot(f, .3, 1.1); b.pot(f, 5.35, .35, 1.2)
    b.pipe(f, 5.5, 0, 7.5, .04); b.light(f, 2, 2.8, 1.3, WARM, 6, 9); b.mast(1.5, 9.7, -6, 3); b.ac(b.l, 4, 4.3); return b
def pen7(lod): # karaoke house: folded dark front with light tubes and a sign over its whole height
    b = B(lod, 7.6, 13, 7); f = b.f; s = CO((.34, .33, .36)); H, fh, n = 4.4, 3.2, 9; top = shell(b, s, H, fh, n, 1.4, L=dict(acs=[(5, i) for i in range(0, 9, 2)]), K=dict(n=2, duct=3.8, win=AP(5, (.35, .34, .36))))
    b.ground(f, H, s, [('ent', 3.6, dict(h=3.2, dep=2.2, warm=False, k=3, inner=('METAL', (.45, .06, .22), 0), plate=False, post=False)), ('shop', 4.0, dict(seed=21, col=(.12, .1, .14), step=False))]); b.hsign(f, .5, 7.1, H - .95, H + .55, .5, 6, 44)
    b.wall(f, H, top, MS((.13, .12, .16)))
    for i in range(3):
        y = H + 1.2 + i * 9.4; C = NEON[(0, 1, 3)[i]]
        for k in range(3): z = y + k * 2.7; P = [(.4, z), (2.9, z + 1.6), (5.4, z)]; [f.tube([(p[0], p[1], .22), (q[0], q[1], .22)], .05, 4, 'EMISSIVE', C, 70) if lod < 2 else b.m.poly([f.pt(p[0], p[1] - .08, .22), f.pt(q[0], q[1] - .08, .22), f.pt(q[0], q[1] + .08, .22), f.pt(p[0], p[1] + .08, .22)], 'EMISSIVE', C, 70) for p, q in zip(P, P[1:])]
    if lod < 2:
        for i in range(n): f.prof([(.2, H + i * fh + .1), (5.6, H + i * fh + .1), (2.9, H + i * fh + 1.6)], 0, .12, 'METAL', (.10, .09, .12), 0, False)
    b.blade(f, 6.7, H + 2, H + 7.4, .2, 1.5, 1, 50); b.blade(f, 6.7, H + 8.4, H + 13.8, .2, 1.5, 7, 46); b.stack(f, 6.7, H + 15.2, 9, .75, [6, 9, 12, 4], .2, 1.2, 40)
    b.light(f, 6.4, 9.5, 2, VC[1], 22, 17, 1); b.light(f, 6.4, 17, 2, VC[7], 20, 17, 1); b.light(f, 2, 4, 1.8, NEON[0], 16, 13, .8)
    b.neon(f, [(.06, top + 1.4), (7.54, top + 1.4)], NEON[0], 70, .05, .02) if lod < 2 else None; b.hut(-1.8, top, -9, 3, 3, 3.6); b.vrf(1.6, top, -5, 3); b.tank(2.3, top, -10.5, 1, 1.8); return b
def pen8(lod): # mechanical parking tower, no windows
    b = B(lod, 7.2, 8.4, 8); f = b.f; s = MS((.80, .82, .84)); top = 33; b.h = 33.6; b.body(b.pts, 0, 33.6, [None, s, s, s], .6, rim=(.3, .35, .5)); H = 4.6
    b.ground(f, H, CO((.55, .55, .54)), [('wall', 1.2, dict(meters=0)), ('gar', 3.6, dict(h=2.6, dep=6.2)), ('door', 1.7, dict(col=(.25, .33, .5)))]); b.wall(f, H, 33.6, s)
    for x in (0, 7.2 - .35): f.box(x, x + .35, H, 33.6, 0, .18, 'METAL', (.20, .28, .48), 0, 'bd') if lod < 2 else f.quad(x, x + .35, H, 33.6, .1, 'METAL', (.20, .28, .48))
    b.blade(f, 6.3, 7, 12.6, .2, 1.45, 15, 24); 
    if lod < 2:
        f.box(2.0, 5.2, 25.4, 28.6, 0, .16, 'METAL', (.14, .22, .44)); f.box(2.95, 3.35, 25.9, 28.1, .16, .24, 'EMISSIVE', (.95, .97, 1), 14)  # a big P
        for q in ((3.35, 4.3, 27.75, 28.1), (3.35, 4.3, 26.75, 27.1), (4.0, 4.35, 27.1, 27.75)): f.box(*q, .16, .24, 'EMISSIVE', (.95, .97, 1), 14)
        for i in range(1, 7): f.box(.35, 6.85, H + i * 4.1, H + i * 4.1 + .12, 0, .05, 'METAL', (.62, .64, .66))
        b.canopy(f, .8, 5.4, 3.0, 1.2, .16, (.20, .28, .48), 3)
    else: f.quad(2.0, 5.2, 25.4, 28.6, .1, 'METAL', (.14, .22, .44)); f.quad(2.95, 3.35, 25.9, 28.1, .2, 'EMISSIVE', (.95, .97, 1), 14); f.quad(3.35, 4.35, 26.75, 28.1, .2, 'EMISSIVE', (.95, .97, 1), 9)
    if lod == 0:
        f.box(.15, .75, 1.0, 1.9, 0, .25, 'METAL', (.85, .85, .82)); f.box(.2, .7, 1.45, 1.8, .25, .26, 'EMISSIVE', (.4, .8, 1), 20); f.cyl((.4, 0, 1.1), (.4, 1.0, 1.1), .06, .06, 6, 'METAL', (.8, .6, .05)); f.cyl((.55, 2.6, .3), (.55, 2.75, .3), .1, .08, 8, 'EMISSIVE', (1, .5, .05), 60)
        for x in (b.l, b.r): b.pipe(x, .5, 0, 33); x.box(3, 3.9, .05, 2.1, 0, .05, 'METAL', (.3, .35, .5)); [x.box(0, x.L, 4 + i * 5.8, 4.15 + i * 5.8, 0, .05, 'METAL', (.62, .64, .66)) for i in range(5)]
        k = b.k; [k.tube([(a, .4, .28), (a, 33, .28)], .025, 4, 'GALV') for a in (2, 2.45)]; [k.tube([(2, .6 + i * .6, .28), (2.45, .6 + i * .6, .28)], .014, 3, 'GALV') for i in range(54)]; b.ac(k, 4, .4); b.fan(k, 5, 4)
    b.hut(0, 33, -4.5, 4.4, 2.6, 4.4, MS((.70, .72, .74))); b.mast(2.6, 33, -2, 3, True); b.light(f, 3, 2.8, 1.5, COOL, 9, 11); return b
def pen9(lod): # old narrow block taken over by pipes, cables and add-on cabins
    b = B(lod, 6.8, 11, 9); f = b.f; s = AP(12, (.36, .36, .36)); H, fh, n = 4.0, 3.0, 10; top = shell(b, s, H, fh, n, 1.0, L=dict(strips=[(4, 6, 1)], acs=[(2.6, i) for i in range(0, 10, 2)], pipes=(.4, .8, 7)), R=dict(strips=[(6, 8, 1)], acs=[(4, i) for i in range(1, 10, 2)], pipes=(.6, 9)), K=dict(n=1, ac=1, duct=5.4, stair=(.1, 2.6)))
    b.ground(f, H, CO((.30, .30, .31)), [('shut', 2.2, dict(sign=0, open=.0, col=(.36, .38, .38))), ('steps', 1.3, dict(tone=(.2, .9, 1))), ('izakaya', 3.3, dict(sign=5, n=2, cloth=(.05, .3, .32)))]); b.fac(f, s, H, top, n, 2, 0, 6.8, f0=3)
    for y0, k, a0, a1, c in ((H + 6.2, 2, .3, 3.4, (.42, .20, .12)), (H + 15.1, 2, 3.0, 6.5, (.20, .28, .30)), (H + 24.1, 1, .8, 4.6, (.46, .40, .16))): # cabins hung in front
        f.box(a0, a1, y0, y0 + 2.75 * k, 0, 1.25, 'RUST' if k == 1 else 'SIDING', c, 1 if k == 1 else 4, 'b' if lod < 2 else 'bu')
        for i in range(k): b.win(f, (a0 + a1) / 2, y0 + .9 + i * 2.75, 2.0, 1.1, 5 + int(y0) + i, d=1.25); (f.box(a0 - .03, a1 + .03, y0 + i * 2.75 - .12, y0 + i * 2.75 + .04, 0, 1.3, 'METAL', (.12, .12, .12), 0, '') if lod < 2 else 0)
        if lod == 0: [f.tube([(a, y0 - 1.4, .03), (a, y0 - .05, 1.15)], .045, 4, 'GALV') for a in (a0 + .2, a1 - .2)]; b.ac(f, a0 + .2, y0 + 2.75 * k + .1, .3)
    b.duct(f, [(4.2, 3.4), (4.2, H + 13.6), (.7, H + 13.6), (.7, top + .6)], .5, (.42, .43, .42)); b.duct(f, [(6.1, H + .2), (6.1, H + 14.4)], .3, (.50, .30, .20), 'RUST', .28)
    if lod < 2: [f.tube([(3.55 + i * .13, 3.2, .1), (3.55 + i * .13, top - 2 - i, .1)], .04, 5 if lod == 0 else 3, 'METAL', c) for i, c in enumerate(((.55, .53, .48), (.45, .16, .10), (.20, .34, .36)))]
    b.cables(f, [(.1, H + 5, .1), (3.4, H + 4.2, .5), (6.7, H + 5.4, .1)], 4, .018, .4); b.cables(f, [(.2, H + 21.6, .1), (6.6, H + 22.6, .3)], 3, .018, .5)
    for a, i in ((4.7, 0), (4.7, 1), (2.2, 4), (4.7, 7), (5.2, 8), (.9, 7), (4.7, 9)): b.ac(f, a, H + i * fh + .1)
    b.blade(f, 6.45, H + 1.2, H + 6.4, .15, 1.4, 3, 44); b.blade(f, .25, H + 13.6, H + 18.8, .15, 1.4, 4, 44); b.hsign(f, 3.2, 6.3, H + 14.0, H + 14.8, .32, 2, 36)
    b.neon(f, [(.3, H + 6.0), (3.4, H + 6.0)], NEON[1], 60, .035, 1.28); b.neon(f, [(3.0, H + 14.95), (6.5, H + 14.95)], NEON[0], 60, .035, 1.28)
    b.light(f, 6.2, 8, 2, VC[3], 18, 15, 1); b.light(f, .6, 20, 2, VC[4], 16, 15, 1); b.light(f, 1.8, 9.6, 1.9, NEON[1], 8, 10)
    b.tank(-1.6, top, -3, 1.1, 2.0, (.42, .30, .22)); b.tank(1.2, top, -4.2, .9, 1.6, (.40, .42, .40)); b.hut(1.6, top, -8, 2.8, 3.2, 3.2, MS((.4, .4, .4))); b.mast(-1, top, -7, 7, True); b.mast(2.4, top + 3.2, -7.5, 4); b.dish(-2.2, top, -8, .9); return b
def arch(b, f, a, y, w, h, seed, col, stone=(.62, .58, .50)): # tall window under a flat arch
    b.win(f, a, y, w, h, seed, (.70, .68, .62))
    if b.lod < 2: f.prof([(a - w / 2 - .2, y + h + .02), (a + w / 2 + .2, y + h + .02), (a + w / 2 + .1, y + h + .32), (a + w * .2, y + h + .46), (a - w * .2, y + h + .46), (a - w / 2 - .1, y + h + .32)], 0, .11, 'CONCRETE', stone, 0, False)
    if b.lod == 0: f.box(a - .12, a + .12, y + h, y + h + .54, 0, .17, 'CONCRETE', stone)
def pen10(lod): # brick house of the 1920s with a fire stair in front
    b = B(lod, 7.4, 12, 10); f = b.f; br = (.62, .30, .20); s = ('SIDING', 5, br); H, fh, n = 4.2, 3.6, 4; top = shell(b, s, H, fh, n, 1.0, L=dict(win=AP(6, (.42, .25, .19)), strips=[(5, 7, 1)]), K=dict(n=2, ac=.3, win=AP(6, (.42, .25, .19))), rim=(.55, .50, .42))
    b.ground(f, H, ('STONE', 1, (.60, .56, .48)), [('shop', 4.6, dict(seed=17, sign=7, glow=10, band=(.10, .16, .13), awn=(.38, .08, .07))), ('ent', 1.9, dict(h=2.7, dep=.9, inner=('WOOD', (.28, .17, .10), 0), post=False)), ('wall', .9, dict(poster=2))]); b.wall(f, H, top, s)
    for i in range(n): [arch(b, f, a, H + i * fh + .8, 1.15, 2.0, i * 7 + k, br) for k, a in enumerate((1.2, 3.7, 6.2))]
    if lod < 2:
        for y, t, d in ((H - .05, .3, .28), (top + .05, .35, .45), (top + .4, .2, .62), (H + fh * 3 - .1, .2, .16)): f.box(0, 7.4, y, y + t, 0, d, 'CONCRETE', (.62, .58, .50), 0, 'b')
        for a in (.0, 6.95): f.box(a, a + .45, H + .25, top, 0, .08, 'CONCRETE', (.62, .58, .50), 0, 'bud')
    else: f.quad(0, 7.4, H - .05, H + .25, .2, 'CONCRETE', (.62, .58, .50)); f.quad(0, 7.4, top + .05, top + .6, .5, 'CONCRETE', (.62, .58, .50)); f.flat(0, 7.4, 0, .5, top + .6, 'CONCRETE', (.62, .58, .50))
    if lod < 2: # iron balconies joined by ladders
        for i in range(1, n):
            y = H + i * fh + .1; f.box(2.6, 7.2, y - .08, y, 0, 1.0, 'METAL', (.09, .10, .10), 0, ''); f.box(2.6, 7.2, y + .95, y + 1.0, .95, 1.0, 'METAL', (.09, .10, .10), 0, '')
            if lod == 0: [f.box(2.6 + k * .23 - .01, 2.6 + k * .23 + .01, y, y + .95, .96, .98, 'METAL', (.09, .10, .10), 0, 'bud') for k in range(21)]; [f.box(a - .015, a + .015, y + .95, y + .98, 0, 1.0, 'METAL', (.09, .10, .10), 0, '') for a in (2.62, 7.18)]
            if i > 1: p, q = (3.0, 5.0) if i % 2 else (6.8, 4.8); [f.tube([(p, y - fh, .4 + d), (q, y, .4 + d)], .035, 4, 'METAL', (.09, .10, .10)) for d in (0, .45)]; ([f.tube([(p + (q - p) * k / 12, y - fh + fh * k / 12, .4), (p + (q - p) * k / 12, y - fh + fh * k / 12, .85)], .015, 3, 'METAL', (.09, .10, .10)) for k in range(1, 12)] if lod == 0 else 0)
    if lod == 0:
        for a in (4.75, 6.85): f.box(a - .07, a + .07, 2.6, 2.95, .1, .3, 'EMISSIVE', WARM, 40, '')
        b.pot(f, 4.8, .5, 1.3, (.2, .2, .2)); b.menu(f, .5, 1.2, 6)
    b.light(f, 5.6, 2.7, .9, WARM, 9, 10); b.pipe(f, .1, 0, top, .05, (.2, .2, .2)); b.hut(2, top, -8, 2.6, 2.6, 3, s); [b.rb(x, top, -4.5, .8, 2.6, .8, 'SIDING', br, 5) for x in (-2.8,)]; b.tank(-1, top, -8.5, 1.1, 1.8, (.35, .24, .16)); return b
def pen11(lod): # fashion house behind tall bronze louvres
    b = B(lod, 6.6, 10, 11); f = b.f; s = CO((.26, .25, .24)); H, fh, n = 4.4, 4.0, 4; top = shell(b, s, H, fh, n, 1.6, K=dict(n=1, ac=0, win=OF(5, (.3, .29, .28))))
    b.ground(f, H, s, [('glass', 4.7, dict(warm=True, k=3)), ('ent', 1.9, dict(h=3.2, dep=1.2, inner=('METAL', (.30, .20, .12), 0), post=False, plate=False))]); b.fac(f, CU(0, 11, 2, (.9, .8, .7)), H, top, n, 4, 0, 6.6)
    for i in range(23 if lod == 0 else 12 if lod == 1 else 0): a = .12 + i * (6.36 / (22 if lod == 0 else 11)); w = .035 if lod == 0 else .05; k = .30 + .22 * sin(i * (.42 if lod == 0 else .84)); f.box(a - w, a + w, H - .2, top + 1.6, .05, .1 + k, 'METAL', (.46, .30, .17), 0, 'bu')
    if lod < 2: [f.box(0, 6.6, y - .08, y + .08, 0, .1, 'METAL', (.2, .15, .1)) for y in (H + 4, H + 8, H + 12)]; b.canopy(f, 0, 6.6, H - .35, 1.1, .14, (.24, .16, .10), 5)
    else: [f.box(a - .2, a + .2, H, top + 1.6, 0, .4, 'METAL', (.42, .28, .16), 0, 'bud') for a in (.4, 3.3, 6.2)]
    if lod == 0: [b.pot(f, a, .55, 1.4, (.12, .11, .1)) for a in (.4, 4.5)]; f.box(5.0, 6.4, 3.45, 3.75, 0, .08, 'EMISSIVE', WARM, 16)
    b.light(f, 2.4, 3.4, 1.2, WARM, 11, 11); b.vrf(0, top, -4, 3); b.hut(1, top, -7.6, 3, 2.7, 3, s); return b
def pen12(lod): # capsule hotel: rooms like stacked crates with round windows
    b = B(lod, 8.0, 10, 12); f = b.f; s = CO((.44, .43, .42)); H, fh, n = 4.6, 2.75, 11; top = shell(b, s, H, fh, n, 1.2, K=dict(n=2, ac=.5, win=AP(4, (.44, .43, .42)))); b.wall(f, H, top, s)
    b.ground(f, H, s, [('ent', 3.0, dict(h=3.0, dep=1.8, warm=False, k=4, canopy=(.85, .45, .08), post=False)), ('shop', 2.8, dict(seed=6, step=False)), ('vend', 2.2)]); r = Random(12)
    for i in range(n):
        for k, a in enumerate((.12, 5.42)):
            d = r.choice((.5, .8, 1.15)); q = a + r.choice((0, .06, -.04)); y = H + i * fh + .1; w = 2.46; c = (.80, .79, .75) if r.random() > .15 else (.85, .45, .08)
            if lod < 2: f.box(q, q + w, y, y + 2.5, 0, d, 'METAL', c)
            elif c[0] > .82 or i == 0: f.quad(q, q + w, y, y + 2.5 if i else top, d if i else .5, 'METAL', c if i else (.72, .71, .68))
            if lod == 2: b.fac(f, AP(4, (.72, .71, .68)), H, top, n, 1, a + .2, a + 2.3, 1.2) if i == 0 else None; r.random(); r.randrange(60); r.choice((1, 2)); continue
            m = 14 if lod == 0 else 8; R0 = .62; j = r.randrange(60); P = [(cos(2 * pi * (t + .5) / m) * R0, sin(2 * pi * (t + .5) / m) * R0) for t in range(m)]; c0 = q + w / 2 + r.choice((-.35, .35)); b.m.poly([f.pt(c0 + x, y + 1.3 + z, d + .03) for x, z in P], 'HOUSEWIN', (1, 1, 1), housewin(1.24, 1.24, j), [(x + .62, z + .62) for x, z in P])
            if lod == 0: O = [(x * 1.13, z * 1.13) for x, z in P]; [b.m.poly([f.pt(c0 + P[t][0], y + 1.3 + P[t][1], d + .035), f.pt(c0 + O[t][0], y + 1.3 + O[t][1], d + .035), f.pt(c0 + O[(t + 1) % m][0], y + 1.3 + O[(t + 1) % m][1], d + .035), f.pt(c0 + P[(t + 1) % m][0], y + 1.3 + P[(t + 1) % m][1], d + .035)], 'METAL', (.35, .35, .35)) for t in range(m)]
        if lod < 2: f.box(2.75, 5.25, H + i * fh + 2.3, H + i * fh + 2.6, 0, .25, 'CONCRETE', (.40, .39, .38))
        b.win(f, 4.0, H + i * fh + .9, .9, 1.0, i * 4, lods=1) if i % 2 == 0 else None
    b.pipe(f, 2.95, H, top); b.pipe(f, 5.1, H, top, .07, (.6, .3, .1)); b.cables(f, [(3.2, 3.8, .06), (3.2, top, .06)], 4); b.blade(f, 4.6, H + 2, H + 7.6, .2, 1.45, 9, 22); b.light(f, 1.5, 3, 1.2, COOL, 9, 11)
    b.hut(0, top, -6, 4.4, 4.2, 4.6, s); b.tank(-2.2, top, -2.5, .9, 1.8); b.mast(0, top + 4.2, -6, 5, True); return b
def cage(b, f, a0, a1, y, dep, r, col=(.36, .38, .37)): # balcony closed with a lattice, full of things
    if b.lod == 2: f.quad(a0, a1, y - .1, y + 1.0, dep, 'METAL', col); return
    h = r.choice((2.3, 2.3, 1.05)); c = r.choice([(.46, .50, .46), (.55, .52, .44), (.36, .42, .46), (.50, .34, .28)])
    if b.lod:
        f.box(a0, a1, y - .12, y + .55, 0, dep, 'SIDING', c, 4); [f.quad(a - .03, a + .03, y + .55, y + h, dep, 'METAL', col) for a in (a0 + .03, a1 - .03)]; f.quad(a0, a1, y + h - .04, y + h + .08, dep, 'METAL', (.33, .36, .36)); return
    f.box(a0, a1, y - .12, y, 0, dep, 'CONCRETE', (.42, .42, .40)); f.box(a0, a1, y, y + .55, dep - .04, dep, 'SIDING', c, 4, ''); f.box(a0, a1, y + h, y + h + .06, 0 if h > 2 else dep - .06, dep + .1 if h > 2 else dep, 'METAL', (.33, .36, .36), 0, '')
    n = int((a1 - a0) / (.28 if y < 8 else .7)); [f.box(a0 + (a1 - a0) * k / n - .012, a0 + (a1 - a0) * k / n + .012, y + .5, y + h, dep - .04, dep - .015, 'METAL', col, 0, 'bud' if y < 8 else 'budlr') for k in range(n + 1)]
    if h > 2: f.box(a0, a1, y + 1.4, y + 1.43, dep - .05, dep - .01, 'METAL', col, 0, '')
    if r.random() < .4: b.wash(f, a0 + .1, a1 - .1, y + 2.0, dep * .6, r)
    if r.random() < .6: b.ac(f, a0 + r.uniform(0, a1 - a0 - .9), y - .75, .02)
def pen13(lod): # tenement in the Hong Kong manner: caged balconies, washing, signs over the street
    b = B(lod, 9.0, 12, 13); f = b.f; s = AP(12, (.52, .47, .40)); H, fh, n = 4.2, 3.0, 9; top = shell(b, s, H, fh, n, 1.0, L=dict(strips=[(2, 4, 1), (7, 9, 1)], acs=[(4.4, i) for i in range(9)], pipes=(.5, .9, 6)), R=dict(strips=[(3, 5, 1)], acs=[(5.4, i) for i in range(0, 9, 2)]), K=dict(n=2, ac=1, stair=(3.3, 5.8)))
    b.ground(f, H, s, [('shop', 3.4, dict(seed=5, sign=5, glow=36, awn=(.55, .10, .07))), ('steps', 1.2, dict(sign=4)), ('shut', 1.8, dict(col=(.30, .44, .40))), ('shop', 2.6, dict(seed=9, sign=10, glow=36))]); b.fac(f, s, H, top, n, 3, 0, 9.0, f0=1); r = Random(13)
    for i in range(n):
        if lod == 2: f.quad(.15 if i % 3 else 3.15, 8.85 if i % 4 else 5.85, H + i * fh - .1, H + i * fh + .6, 1.0, 'SIDING', [(.46, .50, .46), (.55, .52, .44), (.36, .42, .46), (.50, .34, .28)][i % 4], 4); continue
        for k in range(3):
            if r.random() < .72: cage(b, f, k * 3 + .15, k * 3 + 2.85, H + i * fh, r.choice((.9, 1.1)), r)
            else: b.ac(f, k * 3 + 1.0 + r.uniform(0, .6), H + i * fh - .3)
    b.pipe(f, .08, 3, top, .06); b.pipe(f, 3.0, 3, top, .05); b.pipe(f, 6.0, 3, top, .07, (.40, .30, .22)); b.cables(f, [(.1, H - .2, .2), (4.5, H - .4, 1.2), (8.9, H - .1, .2)], 4, .02, .2)
    b.blade(f, 8.7, H + .8, H + 6.0, .2, 1.5, 5, 48); b.blade(f, .4, H + 6.6, H + 11.4, .2, 1.4, 8, 48); b.blade(f, 8.7, H + 12.4, H + 17.2, .2, 1.4, 10, 44); b.stack(f, 4.5, H + .6, 3, .8, [9, 0, 5], .3, 1.2, 40)
    b.light(f, 8.2, 7.5, 1.9, VC[5], 20, 16, 1); b.light(f, 1, 12, 1.9, VC[8], 18, 16, 1); b.light(f, 8.2, 18, 1.9, VC[10], 14, 15, 1); b.crates(f, 6.4, .5, 5); b.crates(f, .5, .8, 2)
    b.tank(-2.6, top, -3, 1.1, 1.8, (.50, .54, .54)); b.tank(.2, top, -3.2, .9, 1.5, (.5, .42, .36)); b.hut(2.6, top, -7, 3, 2.8, 4, s); b.rb(-2.5, top, -8.5, 3.4, 2.3, 3.2, 'SIDING', (.42, .44, .40), 4, 1); b.mast(-1, top, -5, 5); b.mast(3, top + 2.8, -7, 4); b.dish(1, top, -9); return b

# ------------------------------------------------------------ medium buildings
def biz1(lod): # business hotel: calm grid of small rooms, canopy, restaurant beside the entrance
    b = B(lod, 18, 13, 21); f = b.f; s = RE((.74, .71, .66)); H, fh, n = 4.6, 3.0, 12; top = shell(b, s, H, fh, n, 1.2, L=dict(acs=[(3, 0)], strips=[(5.5, 7.5, 1)], win=AP(4, (.62, .60, .55))), R=dict(strips=[(5.5, 7.5, 1)], win=AP(4, (.62, .60, .55))), K=dict(n=5, ac=.3, stair=(.2, 3.0), win=AP(4, (.62, .60, .55))))
    b.ground(f, H, CO((.36, .35, .34)), [('shop', 5.4, dict(seed=17, sign=1, glow=14, band=(.12, .12, .12))), ('ent', 5.2, dict(h=3.4, dep=2.2, k=5)), ('glass', 6, dict(warm=True, k=2)), ('wall', 1.4, dict(vent=1))]); b.fac(f, CU(6, 21, 2, (.86, .82, .76)), H, top, n, 10, 1.5, 16.5); b.wall(f, H, top, s, 0, 1.5); b.wall(f, H, top, s, 16.5, 18)
    b.grid(f, H, fh, n, 5, 1.5, 16.5, .34, .24, .26, (.70, .67, .62)); 
    for a in (0, 16.5): f.box(a, a + 1.5, H, top + 1.2, 0, .5, 'SIDING', (.42, .33, .27), 5, 'bd') if lod < 2 else f.quad(a, a + 1.5, H, top + 1.2, .3, 'SIDING', (.42, .33, .27), 5)
    b.canopy(f, 5.0, 11.2, 3.7, 1.45, .28, (.18, .17, .17), 5); b.blade(f, 17.2, H + 3, H + 9, .6, 1.5 + .5, 9, 16); b.light(f, 8.1, 3.4, 1, WARM, 11, 12); b.light(f, 14, 3.4, 1.2, WARM, 8, 11)
    if lod == 0: [b.pot(f, a, .7, 1.6, (.15, .15, .15)) for a in (5.3, 10.9)]; f.box(8.9, 10.6, 4.05, 4.4, .1, .16, 'EMISSIVE', (1, .85, .6), 16); [f.box(1.5 + (i % 5) * 3 + .4, 1.5 + (i % 5) * 3 + 1.1, H + (i // 5) * fh + .2, H + (i // 5) * fh + .45, 0, .05, 'METAL', (.45, .44, .42)) for i in range(5 * n)]
    b.hut(-5, top, -6, 4.5, 3.4, 5, s); b.vrf(3, top, -4, 6); b.vrf(3, top, -7.5, 6); b.tank(6.5, top, -10.5, 1.4, 1.8, square=True); b.mast(-5, top + 3.4, -6, 4); return b
def biz2(lod): # older hotel with a big light sign on the roof
    b = B(lod, 15, 15, 22); f = b.f; s = AP(4, (.50, .40, .33)); H, fh, n = 4.2, 3.1, 9; top = shell(b, s, H, fh, n, 1.0, L=dict(strips=[(3, 7.6, 2)], acs=[(8, i) for i in range(1, 9, 2)]), R=dict(strips=[(8, 12.6, 2)], acs=[(6.6, i) for i in range(0, 9, 2)]), K=dict(n=4, stair=(6.2, 9)))
    b.ground(f, H, TI((.30, .22, .18)), [('gar', 3.4, dict(h=2.4)), ('ent', 4.4, dict(h=3, dep=2, k=6, canopy=(.62, .10, .08))), ('shop', 5.4, dict(seed=14, sign=7, glow=30)), ('vend', 1.5)]); b.wall(f, H, top, s, 0, .8); b.fac(f, s, H, top, n, 4, .8, 12.4, f0=1); b.wall(f, H, top, s, 12.4, 15)
    b.grid(f, H, fh, n, 4, .8, 12.4, .5, .9, .32, (.60, .52, .44), dl=.22)
    for i in range(n): [b.ac(f, .8 + k * 2.9 + 1.0, H + i * fh - .28, .2) for k in range(4) if b.rnd(i, k).random() < .4]
    f.box(12.6, 14.8, H, top + 2.6, 0, .7, 'SIDING', (.28, .20, .17), 5, 'bd') if lod < 2 else f.quad(12.6, 14.8, H, top + 2.6, .4, 'SIDING', (.28, .20, .17), 5); d = .72 if lod < 2 else .5
    b.pic(f, 12.8, 14.6, top - 6.6, top + .6, d + .03, 0, 9, 46); b.neon(f, [(12.65, H + .3), (12.65, top + 2.5), (14.75, top + 2.5), (14.75, H + .3)], (.75, .3, 1), 60, .04, d + .04)
    b.pic(f, 1.6, 11.6, top + 2.2, top + 4.7, -1.4, 1, 12, 48); f.box(1.4, 11.8, top + 2.0, top + 4.9, -1.75, -1.42, 'METAL', (.08, .08, .1), 0, '')
    if lod < 2: [f.tube([(a, top, -3.8), (a, top + 4, -1.8)], .06, 4, 'GALV') for a in (2, 5, 8, 11)]; [f.box(a - .07, a + .07, top, top + 2, -1.75, -1.6, 'GALV') for a in (2, 5, 8, 11)]
    b.light(f, 13.7, top - 4, 3, VC[9], 26, 22, 1.4); b.light(f, 6.6, top + 3, 1, (1, .1, .3), 30, 26, 2); b.light(f, 5.6, 3, 1.2, WARM, 9, 11); b.hut(-3.5, top, -10, 4, 3, 5, s); b.tank(3, top, -11, 1.3, 2.2); b.vrf(3.5, top, -6.5, 4); return b
def cone(b, x, y, z, r, h, col, n): [b.m.poly([(x + r * sin(k * pi / 2 + .785), y, z + r * cos(k * pi / 2 + .785)), (x + r * sin(k * pi / 2 + 2.356), y, z + r * cos(k * pi / 2 + 2.356)), (x, y + h, z)], 'KAWARA', col) for k in range(4)] if b.lod == 2 else b.m.cyl((x, y, z), (x, y + h, z), r, .03, n, 'KAWARA', col, 0, False)
def love(lod): # love hotel with two round turrets, blind arches and a curtained car entrance
    b = B(lod, 16, 14, 23); f = b.f; s = ST((.80, .56, .56)); H, fh, n = 3.8, 3.1, 5; top = shell(b, s, H, fh, n, 1.0, L=dict(win=AP(4, (.66, .46, .46)), strips=[(6, 8, 1)]), R=dict(win=AP(4, (.66, .46, .46)), strips=[(6, 8, 1)]), K=dict(n=4, ac=.8, win=AP(4, (.66, .46, .46)))); b.wall(f, H, top, s)
    b.ground(f, H, s, [('wall', 2.5), ('gar', 4.4, dict(h=2.5, dep=5)), ('wall', 1.0, dict(poster=0)), ('ent', 3.2, dict(h=2.8, dep=2, k=7, inner=('SIDING', (.55, .20, .30), 6), plate=False, post=False)), ('wall', 2.4, dict(poster=3)), ('wall', 2.5)])
    for a in (1.3, 14.7): # turrets
        m = 14 if lod == 0 else 9 if lod == 1 else 4; f.cyl((a, H - .4 if lod < 2 else H, -.1), (a, top + 2.2, -.1), 1.3, 1.3, m, 'SIDING', (.84, .74, .70), 6, False); p = f.pt(a, 0, -.1); cone(b, p[0], top + 2.2, p[2], 1.62, 3.4, (.16, .20, .42), m)
        if lod < 2: f.cyl((a, H - 1.2, -.1), (a, H - .4, -.1), .5, 1.3, m, 'SIDING', (.84, .74, .70), 6, False); [f.cyl((a, y, -.1), (a, y + .22, -.1), 1.42, 1.42, m, 'CONCRETE', (.80, .76, .70)) for y in (H + fh * 2, top + 2.0)]; [f.quad(a - .28, a + .28, y, y + 1.3, 1.235, 'EMISSIVE', (1, .55, .75), 14) for y in (H + 1, H + 7.6, H + 13)]
    for i in range(n):
        for k in range(4):
            a = 4.0 + k * 2.67; y = H + i * fh + .7
            if lod < 2: f.prof([(a - .55, y), (a + .55, y), (a + .55, y + 1.3), (a + .3, y + 1.75), (a - .3, y + 1.75), (a - .55, y + 1.3)], 0, .10, 'METAL', (.30, .10, .18) if (i + k) % 3 else (.75, .62, .40), 0, False)
            elif i == 0: f.quad(a - .4, a + .4, y, top - .6, .05, 'METAL', (.42, .22, .26))
            if lod == 0: f.box(a - .75, a + .75, y - .16, y, 0, .22, 'CONCRETE', (.84, .80, .74))
        if lod < 2 or i % 2 == 0: b.neon(f, [(2.7, H + i * fh + .12), (13.3, H + i * fh + .12)], NEON[(0, 3)[i % 2]], 50, .025)
    y = 3.0; P = [(5.6, 0), (5.6, 2.3), (6.6, 3.2), (8, 3.6), (9.4, 3.2), (10.4, 2.3), (10.4, 0)]; [f.tube([(p[0], top + 1 + p[1], .06), (q[0], top + 1 + q[1], .06)], .06, 4, 'EMISSIVE', NEON[0], 70) for p, q in zip(P, P[1:])] if lod < 2 else 0
    f.prof([(p[0], top + 1 + p[1]) for p in P][::-1], -.3, .0, 'SIDING', (.62, .30, .40), 6) if lod < 2 else b.m.poly([f.pt(p[0], top + 1 + p[1], 0) for p in P][::-1], 'SIDING', (.62, .30, .40), 6); b.pic(f, 6.3, 9.7, top + 1.5, top + 2.5, .05, 1, 12, 44); b.blade(f, 2.9, H + 2, H + 8.6, .3, 1.5, 9, 48)
    if lod == 0: [f.quad(2.6 + i * .36, 2.6 + i * .36 + .33, 1.05, 2.3, -.25, 'SIDING', (.70, .16, .30), 6) for i in range(12)]; [b.pot(f, a, .5, 1.3) for a in (7.6, 11.4)]; f.box(8.4, 10.8, 3.0, 3.6, 0, .12, 'EMISSIVE', (1, .5, .75), 18)
    b.light(f, 3.5, 7, 2.2, VC[9], 16, 15, 1); b.light(f, 4.6, 2.2, 1, (1, .35, .6), 9, 11); b.light(f, 9.6, 2.7, 1, (1, .5, .6), 10, 11); b.light(f, 8, top + 3, 2, NEON[0], 24, 22, 2); b.vrf(0, top, -7, 5); b.hut(4, top, -11, 3, 2.7, 3, s) if lod < 2 else None; return b
def flat1(lod): # flats reached by open galleries at the back, stair tower at the side
    b = B(lod, 21, 11, 24); f = b.f; s = TI((.86, .78, .66)); w = AP(12, (.62, .57, .49)); H, fh, n = 3.6, 2.95, 9; top = shell(b, s, H, fh, n, .9, L=dict(win=w, strips=[(5, 6.8, 1)]), K=False)
    b.ground(f, H, TI((.46, .38, .32)), [('ent', 3.4, dict(h=2.6, k=8, dep=2.2, canopy=(.35, .33, .30))), ('wall', .8, dict(meters=2)), ('shop', 5.4, dict(seed=3, sign=13, glow=8, awn=(.16, .28, .42))), ('shut', 3.2, {}), ('gar', 4.8, dict(h=2.4)), ('wall', 1.4, dict(vent=1))])
    b.wall(f, H, top, s, 0, 3.4); b.fac(f, w, H, top, n, 6, 3.4, 21); b.balc(f, H, fh, n, 3.4, 20.98, 1.3, 'solid', (.88, .84, .76), 6, mat='SIDING', par=3, clutter=.55, merge=True)
    f.box(0, 3.4, H - .3, top + 3.4, 0, .9, 'SIDING', (.55, .42, .34), 5, 'b') if lod < 2 else (f.quad(0, 3.4, H, top + 3.4, .6, 'SIDING', (.55, .42, .34), 5)); b.rb(-10.5 + 1.7, top, -2.2, 3.4, 3.4, 4.4 - .02, 'SIDING', (.55, .42, .34), 5)
    f.quad(1.2, 2.2, H + .4, top + 2.4, .93 if lod < 2 else .63, 'OFFICE', (.3, .3, .3), lobby(1, True, 2), [(.2, 4.4), (1.2, 4.4), (1.2, 4.4 + 3.5 * n), (.2, 4.4 + 3.5 * n)])
    k = b.k; b.wall(k, -2.5, top + .9, s); b.balc(k, H, fh, n, 0, 21, 1.4, 'solid', (.80, .76, .70), 1, mat='SIDING', par=3, clutter=0, key=1)
    if lod < 2: # front doors and kitchen windows on the galleries
        for i in range(n):
            for q in range(6): a = .6 + q * 3.4; y = H + i * fh; k.quad(a, a + .9, y, y + 2.05, .03, 'METAL', [(.20, .30, .34), (.36, .20, .14)][q % 2]); b.win(k, a + 2.0, y + 1.0, 1.1, .9, i * 6 + q, lods=1, bare=True); (k.box(a + .95, a + 1.15, y + 1.95, y + 2.08, 0, .1, 'EMISSIVE', (1, .85, .62), 40) if lod == 0 else 0)
    if lod == 0: k.box(16, 16.9, 0, 2.05, 0, .05, 'METAL', (.33, .36, .37)); b.bikes(f, 5.0, 2); b.bikes(k, 2, 7, .8); [b.pipe(f, a, 0, top, .05, (.72, .68, .60)) for a in (9.3, 15.2)]
    b.light(f, 1.7, 2.3, 1.1, WARM, 9, 10); b.tank(5, top, -5, 1.6, 2.0, square=True); b.mast(-3, top, -6, 4); b.dish(8, top, -8); return b
def flat2(lod): # tower of flats with glass corner balconies
    b = B(lod, 20, 19, 25); f = b.f; s = RE((.70, .69, .67)); w = AP(4, (.60, .59, .57)); H, fh, n = 4.4, 3.0, 18; t = H + fh * n; b.h = t + 1; b.body(b.pts, 0, t + 1, [None] * 4, 1); B1 = (.50, .60, .64)
    for g in b.E: # all four sides alike, the side walls a little plainer
        L = g.L; g is f or b.wall(g, -2.5, H, CO((.40, .40, .39))); b.fac(g, w, H, t, n, 2, 0, 5.8)
        if lod == 2 and g in (b.l, b.r): b.wall(g, H, t, s, 5.8, L - 5.8)
        else: b.wall(g, H, t, s, 5.8, L / 2 - 1.45); b.fac(g, w, H, t, n, 1, L / 2 - 1.45, L / 2 + 1.45, u0=5); b.wall(g, H, t, s, L / 2 + 1.45, L - 5.8)
        b.fac(g, w, H, t, n, 2, L - 5.8, L, u0=9); b.wall(g, t, t + 1, s)
        if g is b.l or g is b.r:
            if lod < 2: [b.pipe(g, a, 0, t, .06) for a in (6.2, L - 6.2)]
        else: [b.balc(g, H, fh, n, a, a + 5.9, 1.4, 'glass', B1, 1, clutter=.35 if g is f else .6, key=a, merge=True) for a in (-.0, L - 5.9)] if lod < 2 or g is f else 0
    if lod < 2: [f.box(a, a + .5, 0, t + 3, 0, .55, 'CONCRETE', (.52, .47, .42), 0, 'bd') for a in (6.2, 13.3)]
    else: [f.quad(a, a + .5, 0, t + 3, .4, 'CONCRETE', (.52, .47, .42)) for a in (6.2, 13.3)]
    b.ground(f, H, CO((.44, .40, .36)), [('shop', 5.6, dict(seed=2, sign=1 if lod < 2 else None, glow=12, band=(.2, .18, .16))), ('ent', 8.4, dict(h=3.4, dep=3, k=9, canopy=(.40, .36, .32), step=1)), ('glass', 5.6, dict(warm=True, k=5))])
    b.hut(0, t, -9.5, 9, 4, 8, CO((.52, .47, .42))); b.rail([(-9.7, -.3), (9.7, -.3), (9.7, -18.7), (-9.7, -18.7), (-9.7, -.3)], t + 1, .5, 2.4); b.mast(0, t + 4, -9, 6, True); [b.vrf(x, t, -8, 3) for x in (-7, 7) if lod < 2]; b.light(f, 10, 3.1, 1, WARM, 13, 13); b.light(f, 17, 3.2, 1.2, WARM, 8, 10)
    if lod == 0: [b.pot(f, a, .9, 1.7, (.3, .3, .29)) for a in (5.9, 14.1)]; b.bikes(f, 1.2, 3)
    return b
def flat3(lod): # big old tenement over shops, every balcony different
    b = B(lod, 17.4, 13, 26); f = b.f; s = AP(12, (.46, .42, .36)); H, fh, n = 4.4, 3.0, 11; top = shell(b, s, H, fh, n, 1.0, L=dict(strips=[(2, 4.4, 1), (7, 9.4, 1)], acs=[(5, i) for i in range(0, 11, 3)]), R=dict(strips=[(3, 5.4, 1)], acs=[(6, i) for i in range(0, 11, 3)] + [(1.6, i) for i in range(1, 11, 3) if lod == 0]), K=dict(n=5, ac=.15, stair=(7.2, 10.2), duct=1.0))
    b.ground(f, H, CO((.36, .34, .31)), [('shop', 5.2, dict(seed=5, sign=3, glow=36, awn=(.08, .28, .16))), ('steps', 1.4, {}), ('izakaya', 4.2, dict(sign=14, glow=34, cloth=(.5, .12, .08))), ('shut', 2.4, {}), ('shop', 4.2, dict(seed=11, sign=8, glow=32))]); b.fac(f, s, H, top, n, 6, 0, 17.4); r = Random(26)
    for i in range(n):
        if lod == 2: (i or [(b.fac(f, AP(12, (.50, .48, .43)), H, top, n, 2, a, a + 5.7, 1.0, 1, k), f.cheek(a, H, top, 0, 1.0, 'CONCRETE', (.42, .40, .36), right=False), f.cheek(a + 5.7, H, top, 0, 1.0, 'CONCRETE', (.42, .40, .36))) for a, k in ((0, 0), (11.7, 4))]); continue
        for k in range(6):
            q = r.random(); a = k * 2.9
            if k in (0, 1, 4, 5): cage(b, f, a + .1, a + 2.8, H + i * fh, 1.0, r) if q < .8 else b.ac(f, a + 1, H + i * fh - .3)
            else: (b.ac(f, a + r.uniform(.2, 1.8), H + i * fh - .32) if q < .8 else None); (f.box(a + .3, a + 2.6, H + i * fh + 2.35, H + i * fh + 2.42, 0, .5, 'METAL', (.34, .40, .36), 0, '') if lod == 0 and q > .3 else None)
    [b.pipe(f, a, 3.4, top, .07, c) for a, c in ((5.75, (.42, .38, .32)), (11.7, (.42, .38, .32)), (8.7, (.30, .24, .20)))]; b.cables(f, [(.2, H - .1, .3), (6, H - .5, 1.3), (12, H - .3, 1.2), (17.2, H, .3)], 3, .02, .25)
    if lod < 2: f.box(0, 17.4, H - .24, H - .02, 0, 1.2, 'CONCRETE', (.42, .40, .36))
    b.blade(f, 17.0, H + .6, H + 6.6, .3, 1.5, 0, 48); b.blade(f, 7.2, H + 1, H + 6, .2, 1.45, 10, 46); b.blade(f, .4, H + 5, H + 10.6, .2, 1.45, 4, 46); b.hsign(f, 6.1, 11.3, H + 9.1, H + 10.4, .5, 5, 40); b.hsign(f, 6.1, 11.3, H + 21.1, H + 22.4, .5, 14, 36)
    b.light(f, 16.4, 8, 2.1, VC[0], 22, 17, 1); b.light(f, 6.6, 7.5, 2, VC[10], 16, 15, 1); b.light(f, 1, 12, 2, VC[4], 18, 16, 1); b.light(f, 8.7, 14, 2, VC[1], 14, 15, 1)
    b.tank(-6, top, -4, 1.2, 2, (.5, .54, .54)); b.tank(-3.2, top, -4.4, 1.0, 1.7, (.46, .38, .30)); b.hut(2, top, -7, 4, 2.8, 5, s); b.rb(6.4, top, -8, 3.6, 2.4, 5, 'SIDING', (.36, .42, .40), 4, 1); b.bill(f, 10, 16.4, top + 1, 3.4, -1.0, 0, 26, .6); b.mast(-6, top, -9, 6); b.mast(5, top + 2.4, -7, 4); b.crates(f, 11.4, .5, 4); return b
def flat4(lod): # the upper floors step back because of the street line
    b = B(lod, 15.6, 14, 27); f = b.f; s = TI((.92, .90, .86)); w = AP(4, (.70, .68, .64)); H, fh, m = 3.6, 3.0, 5; y = H + fh * m; x = 7.8; b.h = y + 4 * fh + .6; b.body(b.pts, 0, y + .5, [None] * 4, .5); b.side(b.l, 0, y + .5, s); b.side(b.r, 0, y + .5, s); b.wall(f, y, y + .5, s)
    for i in range(4):
        z = -1.5 * (i + 1); yy = y + i * fh; e = b.body(rect(-x, x, -14, z), yy, yy + fh + .5, [None, s, None, s], .5, low=yy); g = e[0]; o = .5 if lod < 2 else 0; b.fac(g, w, yy, yy + fh, 1, 5, o, 15.6 - o, u0=i * 5); b.wall(g, yy, yy + fh, s, 0, o); b.wall(g, yy, yy + fh, s, 15.6 - o, 15.6); b.wall(g, yy + fh, yy + fh + .5, s); b.rail([(-x + .1, z + 1.42), (x - .1, z + 1.42)], yy + .5, .6)
        if lod == 0: r = b.rnd(i); [b.bush(f, a, yy, z + 1.15, .5, r) for a in (1, 3.6, 7.4, 11, 14.2)]
    b.back(H, b.h, 9, fh, s, 4, win=w, ac=.7, stair=(6.4, 9.2)); b.fac(f, w, H, y, m, 5, .5, 15.1); b.wall(f, H, y, s, 0, .5); b.wall(f, H, y, s, 15.1, 15.6); b.balc(f, H, fh, m, .5, 15.1, 1.2, 'bars', (.20, .20, .21), 5, clutter=.5)
    for g, a in ((b.l, 9), (b.r, 5)): [b.win(g, a, H + i * fh + 1, .8, 1.2, i * 3) for i in range(0, 9)] if lod < 2 else 0; b.pipe(g, a + 1.5, 0, y)
    b.ground(f, H, TI((.40, .40, .40)), [('gar', 4.6, dict(h=2.4)), ('wall', 1.2, dict(meters=3)), ('ent', 3.0, dict(h=2.6, k=10, dep=1.8, inner=('WOOD', (.40, .27, .16), 0))), ('wall', .9), ('shop', 5.2, dict(seed=7, sign=13, glow=8, awn=(.45, .36, .24)))])
    b.light(f, 7.4, 2.3, 1, WARM, 9, 10); b.light(f, 13, 2.8, 1.4, WARM, 6, 9); b.hut(3, b.h - .5, -11, 3, 2.4, 3, s) if lod < 2 else None; b.mast(-4, b.h - .5, -11, 4); b.bikes(f, 5.2, 2); return b
def off1(lod): # office house with long ribbon windows
    b = B(lod, 17, 14, 28); f = b.f; s = TI((.62, .64, .66)); H, fh, n = 4.4, 3.8, 7; top = shell(b, s, H, fh, n, 1.1, L=dict(win=OF(2, (.45, .46, .47)), strips=[(5, 8, 1)]), R=dict(win=OF(2, (.45, .46, .47)), strips=[(4, 7, 1)], acs=[(9, 0), (9, 1)]), K=dict(n=4, ac=.7, win=AP(4, (.45, .46, .47)), stair=(6.8, 9.8)))
    b.ground(f, H, CO((.32, .33, .34)), [('shop', 5.4, dict(seed=12, sign=9, glow=12, band=(.14, .14, .15))), ('shop', 5.4, dict(seed=19, sign=1, glow=14, awn=(.20, .16, .14))), ('ent', 3.4, dict(h=3.2, dep=2, warm=False, k=11)), ('vend', 2.3)]); b.wall(f, H, top, s, 13.4, 17); b.fac(f, CU(1, 28, 1, (.82, .85, .88)), H, top, n, 9, 0, 13.4)
    if lod < 2:
        for i in range(n + 1): f.box(0, 13.4, H + i * fh - .55, H + i * fh + .45, 0, .22, 'SIDING', (.70, .72, .74), 5)
        f.box(13.4, 13.9, H, top + 1.1, 0, .6, 'SIDING', (.50, .52, .55), 5, 'bd')
    [b.win(f, 15.5, H + i * fh + .9, 1.2, 1.9, i * 6 + 1, (.5, .5, .5)) for i in range(n)]; b.stack(f, 14.6, H + .5, 7, .72, [13, 1, 5, 9, 13, 5, 1], .62, .85, 16); b.light(f, 12.4, 3, 1, COOL, 9, 11); b.light(f, 3, 3.2, 1.4, WARM, 7, 10)
    b.hut(5.5, top, -5, 4.6, 3.6, 6, s); b.cool(-3, top, -5); b.cool(-3, top, -9); b.vrf(-6.5, top, -7, 2); b.mast(5.5, top + 3.6, -5, 5, True); b.bikes(f, 1, 4); return b
def off2(lod): # high office slab with fins, solid core on the left
    b = B(lod, 13.5, 16, 29); f = b.f; s = CO((.40, .41, .43)); H, fh, n = 5.0, 4.0, 12; top = shell(b, s, H, fh, n, 1.4, L=dict(win=OF(2, (.4, .41, .43)), strips=[(6, 9, 1)]), R=False, K=dict(n=3, ac=0, win=OF(2, (.4, .41, .43)))); c = (.80, .86, .92)
    b.fac(f, CU(2, 29, 0, c), H, top, n, 6, 4.5, 13.5); b.wall(f, H, top, s, 0, 4.5); b.side(b.r, 0, H, s); b.fac(b.r, CU(2, 30, 0, c), H, top, n, 6, 0, 9); b.wall(b.r, H, top, s, 9, 16); b.wall(b.r, top, top + 1.4, s)
    f.box(0, 4.5, 0, top + 5, -5, .8, 'CONCRETE', (.50, .50, .50), 0, 'd'); f.quad(1.6, 2.9, H, top + 1, .84, 'OFFICE', (.4, .4, .4), 4, [(0, 4.4), (1.5, 4.4), (1.5, 4.4 + 3.5 * n), (0, 4.4 + 3.5 * n)])
    if lod < 2: # real fins on the glass, front and side
        for g, a0, m in ((f, 4.5, 12), (b.r, 0, 12)): [g.box(a0 + i * .75 - .035, a0 + i * .75 + .035, H, top + .9, 0, .38 if lod == 0 else .3, 'METAL', (.62, .66, .70), 0, 'bud') for i in range(1 if a0 else 0, m + 1, 1 if lod == 0 else 2)]
        [f.box(4.5, 13.5, y - .12, y + .12, 0, .5, 'METAL', (.22, .23, .25)) for y in (H, top + 1)]
    b.ground(f, H, s, [('glass', 6, dict(warm=False, k=1)), ('ent', 3, dict(h=3.6, warm=False, k=12, inner=('METAL', (.3, .32, .35), 0), post=False))], 4.5, 13.5); f.quad(4.4, 13.5, H - .5, H - .12, .3, 'METAL', (.2, .21, .23))
    if lod == 0: f.box(.9, 3.6, 2.2, 2.9, .8, .84, 'METAL', (.78, .78, .76)); [b.pot(f, a, .8, 1.6, (.2, .2, .21)) for a in (5, 7.5, 10)]; f.box(.6, 3.9, .1, .3, .8, 1.3, 'STONE', (.6, .6, .58), 1); f.box(.6, 3.9, 3.3, 3.36, .8, .95, 'EMISSIVE', COOL, 30, 'u')
    b.light(f, 8, 4, 1.2, COOL, 13, 13); b.light(f, 2.2, 3, 1.6, COOL, 6, 9); b.cool(2.5, top, -5, 2.8); b.cool(2.5, top, -9.5, 2.8); b.vrf(-3, top, -9, 3); b.mast(-4.5, top + 5, -2, 5, True); return b
def off3(lod): # corner office of the 1970s: cut corner, deep frames, clock over the door. The second street is on the right
    P = [(-9, 0), (5, 0), (9, -4), (9, -18), (-9, -18)]; b = B(lod, 18, 18, 30, P); f, c, r = b.E[0], b.E[1], b.E[2]; s = OF(2, (.56, .54, .50)); H, fh, n = 4.6, 3.6, 8; top = H + fh * n; b.h = top + 1.2; b.body(P, 0, top + 1.2, [None] * 5, 1.2); b.party(b.l, H, top + 1.2, n, fh, s, [(6, 9, 1)], [(4, i) for i in range(0, 8, 2)]); b.back(H, top + 1.2, n, fh, s, 4, ac=.7, stair=(1.2, 4))
    for g, nb in ((f, 5), (c, 2), (r, 5)): b.fac(g, s, H, top, n, nb); b.grid(g, H, fh, n, nb, 0, g.L, .55, .5, .45, (.66, .63, .58), dl=.35); b.wall(g, top, top + 1.2, s)
    k = CO((.42, .40, .37)); b.ground(f, H, k, [('shop', 5.4, dict(seed=10, sign=13, glow=12, band=(.16, .2, .26))), ('shop', 5.4, dict(seed=15, sign=1, glow=12, awn=(.14, .22, .34))), ('vend', 2.4)]); b.ground(c, H, k, [('wall', .9), ('ent', 3.6, dict(h=3.4, dep=1.6, warm=False, k=13)), ('wall', .9)]); b.ground(r, H, k, [('shop', 5.4, dict(seed=4, sign=5, glow=12)), ('gar', 4.2, dict(h=2.5)), ('wall', 1.6, dict(vent=1)), ('door', 1.6)])
    if lod < 2: [g.box(0, g.L, H - .35, H - .02, 0, 1.0, 'CONCRETE', (.60, .57, .52), 0, '') for g in (f, c, r)]
    a = c.L / 2; m = 20 if lod == 0 else 10
    if lod < 2: # clock
        q = [(cos(2 * pi * i / m), sin(2 * pi * i / m)) for i in range(m)]; c.prof([(a + x * 1.15, top + .3 + y * 1.15) for x, y in q], .2, .75, 'METAL', (.12, .12, .13), 0, True); b.m.poly([c.pt(a + x, top + .3 + y, .77) for x, y in q], 'EMISSIVE', (1, .95, .82), 9); c.box(a - .035, a + .035, top + .25, top + 1.1, .78, .80, 'METAL', BLACK); c.box(a - .05, a + .6, top + .25, top + .35, .78, .80, 'METAL', BLACK)
    b.light(c, a, 3.2, 1, COOL, 11, 12); b.light(f, 4, 3.4, 1.3, WARM, 7, 10); b.light(r, 3, 3.4, 1.3, WARM, 7, 10); b.hut(-3, top, -10, 6, 3.6, 6, s); b.cool(4.5, top, -9); b.vrf(3, top, -14, 4); b.mast(-3, top + 3.6, -10, 6, True); return b
def arcade(lod): # game centre: lit colour panels, big sign, prize machines behind glass
    b = B(lod, 18, 16, 31); f = b.f; s = CO((.40, .40, .42)); H, fh, n = 5.0, 4.0, 5; top = shell(b, s, H, fh, n, 2.2, L=dict(win=OF(2, (.4, .4, .42)), strips=[(8, 11, 1)] if lod < 2 else []), R=dict(win=OF(2, (.4, .4, .42)), strips=[(8, 11, 1)] if lod < 2 else []), K=dict(n=4, ac=.8, duct=3.6, win=OF(2, (.4, .4, .42))))
    b.ground(f, H, MS((.75, .10, .14)), [('shop', 5.4, dict(seed=21, step=False)), ('ent', 5.2, dict(h=3.4, dep=3.2, warm=False, k=3, inner=('METAL', (.15, .16, .45), 0), plate=False, post=False)), ('shop', 5.4, dict(seed=33, step=False)), ('steps', 1.6, dict(tone=(.5, .7, 1)))]); b.wall(f, H, top, MS((.16, .16, .20)))
    C = [(1, .08, .22), (1, .55, .05), (.05, .6, 1), (.6, .15, 1), (.1, .9, .5), (1, .9, .25)]; R = Random(31)
    for i in range(5):
        for k in range(8): # pixel wall
            if (i * 3 + k * 5) % 7 in (0, 3, 5): continue
            a = 1.0 + k * 1.72; y = H + 1.9 + i * 3.2; q = C[(i * 2 + k) % 6]; dd = .12 + .16 * ((i + k) % 3); g = (10, 16, 5)[(i * k) % 3]
            f.box(a, a + 1.55, y, y + 2.95, 0, dd, 'METAL', q, g) if lod < 2 else f.quad(a, a + 1.55, y, y + 2.95, .15, 'METAL', q, g)
    b.hsign(f, 1.0, 14.4, H - .15, H + 1.55 + .15, 1.1, 6, 50); f.box(14.9, 17.8, H + .3, top + 3.6, 0, 1.0, 'METAL', (.10, .10, .14), 0, 'b') if lod < 2 else f.quad(14.9, 17.8, H + .3, top + 3.6, .8, 'METAL', (.10, .10, .14)); d = 1.03 if lod < 2 else .85
    b.pic(f, 15.2, 17.5, top - 6.4, top + 2.8, d, 0, 7, 46); b.pic(f, 15.2, 17.5, H + 1, H + 3.3, d, 2, 3, 34); b.pic(f, 15.2, 17.5, H + 3.9, H + 6.2, d, 2, 0, 34); None if lod == 2 else b.neon(f, [(15.0, H + .6), (15.0, top + 3.4), (17.7, top + 3.4), (17.7, H + .6)], NEON[1], 70, .04, d)
    b.neon(f, [(.2, top + 1.9), (14.7, top + 1.9)], NEON[0], 70, .06, .06); b.light(f, 7, H - .5, 2.2, VC[1], 26, 17, 2); b.light(f, 16.3, top - 3, 3, VC[7], 26, 22, 1.4); b.light(f, 7.8, 3, .8, (.7, .8, 1), 12, 11); b.light(f, 6, 14, 3, (1, .5, .5), 16, 20, 3)
    if lod == 0: [f.box(a, a + .8, .02, 1.9, .15, .85, 'METAL', c) for a, c in ((.5, (.9, .4, .6)), (4.4, (.3, .6, .85)))]; [f.box(a + .06, a + .74, .85, 1.75, .85, .86, 'EMISSIVE', (1, .9, .95), 14) for a in (.5, 4.4)]; b.bikes(f, 12.2, 4)
    b.vrf(0, top, -6, 7); b.vrf(0, top, -9, 7); b.hut(5, top, -12.5, 4, 3, 4, s) if lod < 2 else None; return b
def cinema(lod): # picture house: closed box, canopy with rows of bulbs, posters in lit frames
    b = B(lod, 23, 23, 32); f = b.f; s = TI((.62, .40, .34)); H = 5.2; top = 19; b.h = 20; b.body(b.pts, 0, 20, [None, None, None, None], 1); b.party(b.l, H, 20, 4, 3.4, s, pipes=(.5, 9)); b.party(b.r, H, 20, 4, 3.4, s, pipes=(.5, 14), acs=[(5, 0), (5, 1)]); b.back(H, 20, 4, 3.4, s, 4, ac=.4, win=AP(4, (.44, .30, .26)), stair=(1, 4), duct=12)
    b.ground(f, H, ('STONE', 1, (.42, .38, .35)), [('wall', 2.4, dict(poster=0)), ('shop', 2.7, dict(seed=17, step=False)), ('ent', 8.4, dict(h=3.5, dep=3, k=14, inner=('SIDING', (.45, .10, .10), 6), plate=False, post=False)), ('shop', 2.7, dict(seed=17, step=False)), ('wall', 2.2, dict(poster=1)), ('wall', 2.2, dict(poster=2)), ('wall', 2.2, dict(poster=3))]); b.wall(f, H, 20, s)
    if lod < 2: # curved screen front of upright ribs
        for i in range(16): a = 3.2 + i * .95; h = 9.4 + 3.6 * sin(pi * (i + .5) / 16); f.box(a, a + .72, H + 1.4, H + 1.4 + h, 0, .35 + .5 * sin(pi * (i + .5) / 16), 'CONCRETE', (.74, .68, .58))
        f.box(1.6, 20, H - .7, H + .75, 0, 1.48, 'METAL', (.55, .08, .08), 0, '')
        for i in range(24 if lod == 0 else 8): a = 1.8 + i * 18.0 / (23 if lod == 0 else 7); w = .05 if lod == 0 else .16; f.box(a - w, a + w, H - .62, H - .52, 1.48, 1.53, 'EMISSIVE', (1, .82, .5), 80); f.box(a - w, a + w, H + .57, H + .67, 1.48, 1.53, 'EMISSIVE', (1, .82, .5), 80)
        if lod == 0: [f.box(2.4 + i * 1.75 - .1, 2.4 + i * 1.75 + .1, H - .74, H - .701, d - .1, d + .1, 'EMISSIVE', (1, .82, .5), 80, 'u') for i in range(11) for d in (.4, .8, 1.2)]
        [f.box(a - .04, a + .04, H + .7, H + 3.4, .02, .1, 'GALV') for a in (2.2, 19.4)]
    else: f.quad(3.2, 18.4, H + 1.4, H + 11.9, .6, 'CONCRETE', (.60, .55, .47)); f.quad(1.6, 20, H - .7, H + .75, 1.48, 'METAL', (.55, .08, .08))
    b.pic(f, 3.4, 9.0, H - .42, H + .48, 1.50, 1, 12, 40); b.pic(f, 12.6, 18.2, H - .42, H + .48, 1.50, 1, 1, 22); f.quad(9.6, 12.0, H - .42, H + .48, 1.50, 'EMISSIVE', (1, .95, .82), 12)
    for i, a in enumerate((3.4, 8.3, 13.2)): b.pic(f, a, a + 4.6, H + 3.4, H + 8.0, .95 if lod < 2 else .75, 2, (3, 2, 0)[i], 22); (f.box(a - .12, a + 4.72, H + 3.28, H + 8.12, .3, .93, 'METAL', DARK) if lod < 2 else 0)
    if lod < 2: f.box(20.9, 22.5, H + .9, 22.4, 0, 1.2, 'METAL', (.55, .08, .08), 0, 'b')
    else: f.quad(20.9, 22.5, H + .9, 22.4, 1.2, 'METAL', (.55, .08, .08))
    b.pic(f, 21.05, 22.35, H + 7, 12.2 + 9.4, 1.23, 0, 6, 44); b.neon(f, [(20.95, H + 1), (20.95, 22.3), (22.45, 22.3), (22.45, H + 1)], (1, .75, .3), 70, .035, 1.24); b.pic(f, 21.05, 22.35, H + 1.4, H + 6.6, 1.23, 0, 3, 30)
    b.light(f, 6, H - 1.1, 1, WARM, 18, 15, 1); b.light(f, 14, H - 1.1, 1, WARM, 18, 15, 1); b.light(f, 21.7, 15, 3, VC[0], 26, 22, 1.4); b.light(f, 11, H + 6, 3.4, (1, .6, .5), 16, 20, 3); b.cool(-5, 19, -12, 3); b.cool(0, 19, -12, 3); b.rb(6, 19, -10, 5, 2.4, 6, 'METAL', (.5, .52, .52)); return b
def izak(lod): # four small eating houses side by side, each with its own height and roof
    b = B(lod, 21, 9, 33); b.h = 9.4; U = [(-10.5, -5.6, 7.6, TI((.78, .72, .62)), 0), (-5.6, -.9, 6.4, ('WOOD', 0, (.24, .16, .10)), 5), (-.9, 4.6, 9.0, RE((.86, .84, .78)), 3), (4.6, 10.5, 7.2, MS((.40, .30, .24)), 14)]
    for i, (x0, x1, h, s, sg) in enumerate(U):
        w = x1 - x0; H = 3.7; e = b.frames(rect(x0, x1, -9, 0)); f, r, k, l = e; m = s if s[0] != 'WOOD' else CO((.45, .42, .38))
        if i % 2: # low pitched roof with tiles, falling to the street
            for g in (r, l) if lod < 2 else (r,) if i == 3 else (): g.quad(0, 9, -2.5, h, 0, m[0], m[2], m[1])
            k.quad(0, w, -2.5, h, 0, m[0], m[2], m[1]); y1 = h + 1.6; c = (.17, .18, .20) if i == 1 else (.30, .15, .11)
            b.m.poly([f.pt(-.05, h - .15, .7), f.pt(w + .05, h - .15, .7), f.pt(w + .05, y1, -4.5), f.pt(-.05, y1, -4.5)], 'KAWARA', c, 1, [(0, 0), (w, 0), (w, 5.5), (0, 5.5)]); b.m.poly([k.pt(-.05, h - .15, .4), k.pt(w + .05, h - .15, .4), k.pt(w + .05, y1, -4.5), k.pt(-.05, y1, -4.5)], 'KAWARA', c, 1, [(0, 0), (w, 0), (w, 5.2), (0, 5.2)])
            if lod < 2: f.flat(-.05, w + .05, 0, .7, h - .16, 'WOOD', (.25, .17, .11), up=False); l.m.poly([l.pt(0, h, 0), l.pt(9, h, 0), l.pt(4.5, y1, 0)], m[0], m[2], m[1])
            if lod < 2 or i == 3: r.m.poly([r.pt(0, h, 0), r.pt(9, h, 0), r.pt(4.5, y1, 0)], m[0], m[2], m[1])
            if lod == 0: f.m.box(f.pt(w / 2, y1 + .05, -4.5), (w / 2 + .05, .12, .13), 'KAWARA', c, 0); f.box(0, w, h - .24, h - .14, .62, .74, 'METAL', (.3, .2, .14), 0, '')
        else: b.body(rect(x0, x1, -9, 0), 0, h, [None, m, m, m], .5); b.ac(l if i == 0 else r, 5, 4)
        b.g_izakaya(f, 0, w, H, s, [(.10, .14, .34), (.52, .08, .06), (.12, .26, .16), (.50, .30, .08)][i], sg, 34, i != 2, 3); f.quad(0, w, -2.5, 0, 0, 'CONCRETE', GREY) if lod < 2 or i % 2 else None; b.wall(f, H, h, s)
        if i == 0: b.win(f, 1.4, 4.7, 1.5, 1.3, 7, (.7, .7, .68)); b.win(f, 3.6, 4.7, 1.2, 1.3, 11, (.7, .7, .68), lods=1); b.ac(f, 2.0, 6.3) if lod == 0 else 0
        if i == 1: f.quad(.5, w - .5, 4.2, 5.5, .04, 'SHOJI', (1, .85, .62), 10, [(0, 0), (w - 1, 0), (w - 1, 1.3), (0, 1.3)]); [f.box(.5 + q * .37 - .02, .5 + q * .37 + .02, 4.1, 5.6, .05, .12, 'WOOD', (.18, .11, .07), 0, 'bud') for q in range(11)] if lod == 0 else 0
        if i == 2: [b.win(f, a, y, 1.6, 1.2, int(a * 7 + y), (.12, .1, .09), lods=1) for a in (1.5, 4.0) for y in (4.4, 7.0)]; lod == 2 and b.fac(f, AP(4, (.6, .59, .55)), 4.2, 8.6, 2, 2, .3, 5.1, .04); b.blade(f, 5.2, 4.0, 8.4, .15, 1.25, 8, 44); b.light(f, 4.8, 5.5, 1.6, VC[8], 13, 13, .8)
        if i == 3: b.hsign(f, .6, w - .6, 4.5, 5.7, .25, 10, 38); b.blade(f, .25, 4.0, 7.6, .15, 1.05, 5, 44) if lod < 2 else None; b.light(f, .8, 5, 1.6, VC[5], 12, 13, .8)
        b.win(k, 1.4, 1.2, 1.2, 1.0, i * 3, lods=1); b.win(k, w - 1.4, 4.4, 1.2, 1.0, i * 3 + 1, lods=1); b.ac(k, w - 2.6, .1, feet=False); b.fan(k, w / 2, 2.6); b.pipe(k, w - .3, 0, h); (k.box(w * .5, w * .5 + .85, 0, 2, 0, .05, 'METAL', (.36, .38, .38), 0, 'b') if lod < 2 else 0); b.duct(k, [(w - .8, 2.4), (w - .8, h + .9)], .4)
    f = b.f; b.cables(f, [(.1, 5.0, .15), (5, 6.2, .8), (10.4, 5.8, .6), (15, 6.6, .3), (20.9, 6.0, .2)], 4, .018, .35); b.bike(f, 9.6, 1.0, (.45, .05, .05)); b.crates(f, 15.4, .5, 4); b.vrf(1.8, 8.5, -5, 2); b.tank(-8, 7.1, -6, .7, 1.2, legs=.6); b.mast(3, 8.5, -7, 2.6); return b
def konb(lod): # convenience shop with two floors of flats above
    b = B(lod, 15, 11, 34); f = b.f; s = RE((.80, .78, .72)); w = AP(4, (.62, .60, .55)); H, fh, n = 4.3, 2.9, 3; top = shell(b, s, H, fh, n, .6, L=dict(win=w, strips=[(5, 7, 1)]), R=dict(win=w, strips=[(4, 6, 1)]), K=dict(n=4, ac=1, win=w, stair=(5.9, 9)))
    f.quad(0, 15, -2.5, 0, 0, 'CONCRETE', GREY); b.wall(f, 0, H, s, 0, .4); b.wall(f, 3.2, H, s, .4, 11.9); b.wall(f, 0, .22, s, .4, 11.9); f.quad(.4, 11.9, .22, 3.2, .02, 'HOUSEWIN', (1, 1, 1), 63 | 1 << 20, [(0, 0), (11.5, 0), (11.5, 2.98), (0, 2.98)]); b.g_ent(f, 11.9, 14.4, H, s, h=2.5, k=15, dep=1.5); b.wall(f, 0, H, s, 14.4, 15)
    for y0, y1, c, p in ((3.3, 3.5, (.95, .45, .05), 26), (3.5, 3.98, (.95, .97, 1), 24), (3.98, 4.14, (.10, .45, .85), 26)): f.box(.2, 11.8, y0, y1, 0, .62, 'EMISSIVE', c, p, 'b' if lod == 0 else 'bud') if lod < 2 else f.quad(.2, 11.8, y0, y1, .6, 'EMISSIVE', c, p)
    if lod < 2: f.box(.1, 11.9, 3.2, 3.3, 0, .66, 'METAL', (.8, .8, .8)); f.box(.1, 11.9, 4.14, 4.24, 0, .66, 'METAL', (.8, .8, .8), 0, 'b'); [f.box(.4 + k * 1.4375 - .035, .4 + k * 1.4375 + .035, .2, 3.2, 0, .1, 'METAL', (.70, .71, .72), 0, 'bud') for k in range(9)]; f.box(.4, 11.9, 2.42, 2.5, 0, .09, 'METAL', (.70, .71, .72))
    b.wall(f, H, top, s, 0, 1.0); b.fac(f, w, H, top, n, 4, 1.0, 13.0); b.wall(f, H, top, s, 13, 15); b.balc(f, H + .05, fh, n, 1, 13, 1.2, 'solid', (.60, .46, .36), 4, mat='SIDING', par=5, clutter=.6); [b.win(f, 14, H + i * fh + 1, .9, 1.2, i * 9 + 4) for i in range(n)]
    if lod == 0: [f.box(a, a + .5, 0, .95, .15, .6, 'METAL', c) for a, c in ((.6, (.15, .35, .62)), (1.15, (.62, .62, .6)), (1.7, (.15, .45, .25)))]; f.box(2.5, 3.1, 0, 1.4, .12, .6, 'METAL', (.75, .08, .06)); b.bikes(f, 4.2, 3, .8); [f.box(a, a + 1, 3.17, 3.199, .2, .45, 'EMISSIVE', COOL, 60, 'u') for a in (1.5, 5.5, 9.5)]
    b.light(f, 3, 3.0, 1.3, COOL, 13, 12); b.light(f, 9, 3.0, 1.3, COOL, 13, 12); b.light(f, 13.2, 2.2, .9, WARM, 6, 8); b.tank(4, top, -7, 1, 1.6, square=True); b.mast(-3, top, -6, 3.5); b.dish(-5, top, -8); return b
def fire(lod): # fire station: three red gates, hose tower
    b = B(lod, 21.5, 14, 35); f = b.f; s = TI((.82, .79, .74)); H, top = 4.9, 11.5; b.h = 12.3; b.boxes = [(0, -7, 10.75, 7, -2.5, 12.3), (8.6, -3, 2.1, 3, 12.3, 20.5)]; b.body(b.pts, 0, 12.3, [None] * 4, .8); b.party(b.l, H, 12.3, 2, 3.3, s, win=AP(4, WHITE), strips=[(5, 7, 1)]); b.party(b.r, H, 12.3, 2, 3.3, s); b.back(H, 12.3, 2, 3.3, s, 5, win=AP(4, (.62, .60, .56)), ac=.7)
    f.quad(0, 21.5, -2.5, 0, 0, 'CONCRETE', GREY); b.wall(f, 0, H, s, 0, .6); r = (.72, .07, .05)
    for i in range(3):
        a0 = .6 + i * 5.2; b.wall(f, 0, H, s, a0 + 4.6, a0 + 5.2); b.wall(f, 4.1, H, s, a0, a0 + 4.6); d = -.35 if lod < 2 else 0
        if i == 1 and lod < 2: # the open bay with an engine inside
            f.cheek(a0, 0, 4.1, -8, 0, 'CONCRETE', (.62, .62, .6)); f.cheek(a0 + 4.6, 0, 4.1, -8, 0, 'CONCRETE', (.62, .62, .6), right=False); f.quad(a0, a0 + 4.6, 0, 4.1, -8, 'CONCRETE', (.5, .5, .5)); f.flat(a0, a0 + 4.6, -8, 0, .04, 'CONCRETE', (.40, .40, .39)); f.flat(a0, a0 + 4.6, -8, 0, 4.1, 'CONCRETE', (.62, .62, .6), up=False); [f.box(a0 + .6, a0 + 4, 4.0, 4.06, -q, -q + .15, 'EMISSIVE', COOL, 60, 'u') for q in (2, 4.5)]
            c = a0 + 2.3; f.box(c - 1.2, c + 1.2, .55, 2.0, -7.2, -1.1, 'METAL', (.62, .03, .03), 0, 'b'); f.box(c - 1.16, c + 1.16, 2.0, 2.95, -7.2, -1.3, 'METAL', (.62, .03, .03), 0, 'bd'); f.quad(c - 1.05, c + 1.05, 1.72, 2.7, -1.085 - .2, 'GLASS'); f.box(c - 1.2, c + 1.2, .45, .75, -1.2, -.95, 'METAL', (.75, .75, .75)); f.box(c - .9, c + .9, 2.95, 3.15, -2.2, -1.7, 'EMISSIVE', (1, .05, .03), 20)
            if lod == 0: [f.box(c + q - .2, c + q + .2, .95, 1.2, -1.1, -1.07, 'EMISSIVE', (1, .95, .85), 8) for q in (-.85, .85)]; [f.cyl((c + q, .5, -1.9), (c + q * .8, .5, -1.9), .5, .5, 12, 'RUBBER') for q in (-1.22, 1.22)]; f.quad(c - .6, c + .6, 1.3, 1.5, -1.085, 'METAL', (.8, .8, .8)); [f.tube([(c - .7 + q, 3.1, -6.8), (c - .7 + q, 3.2, -2.4)], .04, 4, 'GALV') for q in (0, .5)]
        else:
            f.quad(a0, a0 + 4.6, 0, 4.1, d, 'METAL', r)
            if lod < 2: f.cheek(a0, 0, 4.1, d, 0, 'CONCRETE', (.5, .5, .5)); f.cheek(a0 + 4.6, 0, 4.1, d, 0, 'CONCRETE', (.5, .5, .5), right=False); f.flat(a0, a0 + 4.6, d, 0, 4.1, 'CONCRETE', (.5, .5, .5), up=False); f.box(a0 + .3, a0 + 4.3, 1.9, 2.6, d, d + .03, 'GLASS'); [f.box(a0, a0 + 4.6, q, q + .05, d, d + .04, 'METAL', (.5, .05, .04), 0, 'blr') for q in (.8, 1.6, 2.9, 3.5)]
    b.g_ent(f, 16.2, 19.2, H, s, h=2.6, dep=1.4, warm=False, k=16, canopy=(.62, .62, .60), post=False); b.wall(f, 0, H, s, 19.2, 21.5); b.wall(f, H, 12.3, s)
    if lod < 2: f.box(0, 16, 4.45, 4.75, 0, 1.2, 'CONCRETE', (.62, .60, .56), 0, ''); [f.box(a0 + 1.9, a0 + 2.7, 4.25, 4.44, .5, .7, 'EMISSIVE', WARM, 40, 'u') for a0 in (.6, 5.8, 11)]
    for i in range(2):
        y = 5.0 + .9 + i * 3.3
        for k in range(5): b.win(f, 1.9 + k * 3.1, y, 2.5, 1.6, i * 9 + k * 4, (.62, .62, .62), lods=1)
        if lod == 2: b.fac(f, AP(4, (.66, .63, .59)), y - .5, y + 2.2, 1, 5, .4, 15.9, .04, i, 3)
    f.box(0, 16, 8.0, 8.35, 0, .12, 'METAL', r) if lod < 2 else f.quad(0, 16, 8.0, 8.35, .1, 'METAL', r); x = 8.6; b.m.box((x, 14.4, -2.4), (1.9, 6.1, 2.6), 'SIDING', (.82, .79, .74), 5, 0, 'd'); t = b.frames(rect(x - 1.9, x + 1.9, -5, .2))
    t[0].quad(.7, 3.1, 14.6, 19.4, .03, 'METAL', (.20, .21, .22)); [t[0].box(.7, 3.1, 14.6 + i * .4, 14.68 + i * .4, .02, .14, 'METAL', (.62, .62, .6), 0, 'blr') for i in range(12)] if lod < 2 else 0; b.rb(x, 20.5, -2.4, 4.3, .3, 5.7, 'METAL', (.45, .10, .08), skip='')
    if lod == 0: f.cyl((20.4, 3.4, .1), (20.4, 3.4, .5), .16, .16, 10, 'EMISSIVE', (1, .04, .03), 60); f.quad(16.9, 19.2, 3.6, 4.1, .04, 'METAL', (.85, .85, .83)); b.rail([(-10.5, -.3), (6.4, -.3)], 12.3, .5); [b.pot(f, 20.0 + i * .5, .4) for i in range(2)]
    b.light(f, 8.1, 3.6, -1, COOL, 14, 14); b.light(f, 20.4, 3.4, 1.2, (1, .08, .05), 10, 10); b.light(f, 17.7, 2.3, 1.1, COOL, 7, 9); b.mast(x, 20.8, -3, 5, True); b.vrf(-3, 11.5, -8, 4); b.tank(-8, 11.5, -10, 1.1, 1.6, square=True); return b
def clinic(lod): # low clinic with planted forecourt wall, ramp and a floating upper floor
    b = B(lod, 18, 13, 36); f = b.f; s = ST((.86, .85, .81)); H = 3.6; b.h = 11.2; P = rect(-9, 9, -13, -1.6); Q = rect(-9, 9, -13, 0); b.boxes = [(0, -7.3, 9, 5.7, -2.5, 4), (0, -6.5, 9, 6.5, 3.4, 11.2)]
    e = b.body(P, 0, 3.7, [None, s, s, s], 0); g = b.body(Q, H, 11.2, [None, None, None, None], .7, low=H); w = AP(4, (.80, .79, .76)); f0 = e[0]
    for k, x in ((3, 7), (1, 5)): b.side(g[k], H, 11.2, s, [(x, x + 2, 1)], H, 3.4, 2, low=H, win=w)
    b.side(g[2], H, 11.2, s, [(2, 4.2, 1), (6, 8.2, 1), (12, 14.2, 1)], H, 3.4, 2, low=H, win=w); f.flat(0, 18, -1.6, 0, H, 'CONCRETE', (.75, .74, .70), up=False)
    b.ground(f0, H, s, [('glass', 5.6, dict(warm=True, k=7)), ('ent', 3.6, dict(h=2.7, dep=1.2, k=17, post=False, inner=('WOOD', (.52, .38, .24), 0))), ('wall', 3.0, dict(poster=2)), ('glass', 5.8, dict(warm=False, k=8))])
    b.wall(g[0], H, 11.2, s)
    for i in range(2):
        for k in range(5): a = 1.0 + k * 3.3; b.win(f, a + 1.2, H + i * 3.4 + .9, 2.4, 1.5, i * 11 + k * 3, (.78, .77, .74)); (f.box(a - .2, a - .05, H + i * 3.4 + .6, H + i * 3.4 + 2.7, 0, .45, 'WOOD', (.46, .32, .20), 0, 'b') if lod < 2 else 0)
    if lod < 2:
        f.box(0, 18, H - .3, H + .1, -1.6, .15, 'SIDING', (.86, .85, .81), 6, ''); [f.box(a - .14, a + .14, 0, H - .3, -.5, -.22, 'CONCRETE', (.70, .69, .66), 0, 'du') for a in (.6, 6.2, 11.6, 17.4)]
        f.box(15.4, 15.9, 8.4, 10.6, .02, .14, 'EMISSIVE', (.10, .75, .35), 18); f.box(14.55, 16.75, 9.25, 9.75, .02, .15, 'EMISSIVE', (.10, .75, .35), 18); f.box(.2, 5.6, 0, .55, .2, .9, 'STONE', (.62, .60, .56), 1); f.cross([(1.45, 0), (1.45, .02), (-.4, .12), (-.4, 0)], 6.4, 9.8, 'CONCRETE', (.52, .52, .50))
    else: f.quad(15.4, 15.9, 8.4, 10.6, .1, 'EMISSIVE', (.10, .75, .35), 18); f.quad(14.55, 16.75, 9.25, 9.75, .13, 'EMISSIVE', (.10, .75, .35), 18)
    if lod == 0: r = b.rnd(1); [b.bush(f, .5 + i * .55, .5, .55, .55, r) for i in range(10)]; [f.tube([(a, .9, 1.4), (a, 1.0, -.3)], .022, 4, 'GALV') for a in (6.45, 9.75)]; [f.tube([(a, 0, d), (a, .95, d)], .02, 4, 'GALV') for a in (6.45, 9.75) for d in (1.4, .5, -.3)]; [f.box(a - .1, a + .1, H - .33, H - .301, -.9, -.7, 'EMISSIVE', WARM, 60, 'u') for a in (2, 4, 7, 9, 12, 14, 16)]; [b.pipe(b.k, a, 0, 11, .05) for a in (1, 9.5, 17)]; [b.ac(b.k, a, .1, feet=False) for a in (4.6, 10, 15)]
    b.light(f, 8, 3, -.3, WARM, 9, 11); b.light(f, 15.6, 9.4, 1.5, (.15, 1, .45), 7, 10); b.vrf(2, 10.5, -8, 4); b.hut(-5, 10.5, -8, 3, 2.3, 3, s); return b
def bout(lod): # glass shop with a round corner. The second street is on the right
    n = 8 if lod == 0 else 6 if lod == 1 else 3; R = 4.5; P = [(-7, 0)] + [(7 - R + R * sin(pi / 2 * i / n), -R + R * cos(pi / 2 * i / n)) for i in range(n + 1)] + [(7, -12), (-7, -12)]; b = B(lod, 14, 12, 37, P); H = 4.4; top = 12.4; b.h = 13; b.body(P, 0, 13, [None] * len(P), .6, rim=(.7, .7, .7)); s = CO((.62, .61, .59)); b.party(b.l, H, 13, 2, 4, s); b.back(H, 13, 2, 4, s, 3, win=OF(2, (.55, .55, .53)), ac=.5)
    u = 0; G = b.E[:-2]; t = CU(0, 37, 2, (.92, .94, .96)); L = sum(g.L for g in G); k = 24 / L
    for g in G: # the ground floor shows the goods, above it glass without frames
        g.quad(0, g.L, -2.5, 0, 0, 'CONCRETE', (.42, .42, .41)); q = 27 / L; g.quad(0, g.L, 0, H, 0, 'SHOP', (.55, .55, .54), 24, [(u * q, 0), ((u + g.L) * q, 0), ((u + g.L) * q, 4.4), (u * q, 4.4)]); g.quad(0, g.L, H, top, 0, *t[::2], t[1], [(u * k, 4), ((u + g.L) * k, 4), ((u + g.L) * k, 12), (u * k, 12)]); b.wall(g, top, 13, CO((.72, .72, .70)))
        if lod < 2: g.box(-.02, g.L + .02, H - .5, H + .12, -.1, .5, 'METAL', (.80, .80, .79), 0, ''); g.box(-.02, g.L + .02, top - .1, 13.02, -.1, .35, 'METAL', (.80, .80, .79), 0, ''); g.box(-.02, g.L + .02, 8.2, 8.45, 0, .22, 'METAL', (.80, .80, .79), 0, ''); g.box(0, g.L, 0, .16, 0, .14, 'STONE', (.3, .3, .3), 1)
        else: g.quad(0, g.L, H - .5, H + .12, .3, 'METAL', (.80, .80, .79))
        if lod == 0: g.box(0, g.L, H - .53, H - .505, .2, .28, 'EMISSIVE', WARM, 34, 'u')
        u += g.L
    if lod < 2: n0 = 11 if lod == 0 else 6; [b.m.box(b.f.pt(i * 9.5 / (n0 - 1), 8.4, .30), (.03, 4.0, .16), 'METAL', (.86, .86, .85)) for i in range(n0)]
    f = b.f; b.hsign(f, 1, 5.6, H + 1.4, H + 2.4, .25, 9, 10); 
    if lod == 0: [b.pot(f, a, .7, 1.5, (.75, .74, .72)) for a in (.6, 5.6, 9)]; f.box(6.6, 8.4, 0, .02, .05, 1.2, 'RUBBER'); [f.box(7.5 + q, 7.53 + q, .8, 1.6, .02, .08, 'GALV') for q in (-.1, .07)]
    b.light(f, 4, 3.6, 1.2, WARM, 13, 12); b.light(G[len(G) // 2], .4, 3.6, 1.2, WARM, 13, 12); b.light(b.r, 3, 3.6, 1.2, WARM, 11, 12); b.vrf(-2, 12.4, -8, 4); b.rb(3, 12.4, -8, 3, 2.2, 3, 'METAL', (.7, .7, .69)); return b
def site(lod): # block under construction: bare frame, scaffold, nets, derrick on top
    b = B(lod, 18, 14, 38); f = b.f; fh, n = 3.8, 7; top = n * fh; b.h = top + 1; c = (.56, .55, .53); m = b.m; b.back(fh, top, n - 1, fh, CO(c), 0, ac=0); m.poly([(x, 0.02, z) for x, z in b.pts], 'CONCRETE', (.4, .38, .35))
    for i in range(1, n + 1): (m.box((0, i * fh - .14, -7), (9, .14, 7), 'CONCRETE', c, 0, 0, 'b' if lod < 2 else 'bdlr'))
    X = (-8.7, -2.9, 2.9, 8.7) if lod < 2 else (-8.6, 8.6); [m.box((x, top / 2 + .7, z), (.3, top / 2 + .7, .3), 'CONCRETE', c, 0, 0, 'd' if lod < 2 else 'db') for x in X for z in ((-.35, -6.5) if lod < 2 else (-.35,))]
    for i in range(3 if lod < 2 else 1): b.frames(rect(-9, 9, -14, -3))[0].quad(0 if i else 6, 18, i * fh, (i * fh if lod < 2 else fh * 2) + fh - .28, 0, 'CONCRETE', (.62, .62, .61)) # inner walls are up on the lower floors
    net = [(.22, .36, .42), (.52, .54, .52), (.24, .40, .30)]; e = 1.15
    for g, L in ((f, 18), (b.l, 14), (b.r, 14)): # nets hang on the scaffold; a few fields are open
        dd = e if g is f else .55
        if lod == 2: # the same fields drawn as long strips
            for a0, a1, i0, i1 in ((0, 6, 1, 7), (6, 12, 1, 6), (12, 18, 1, 2), (12, 18, 4, 7)) if g is f else ((0, L, 0, n),): g.quad(a0, a1, i0 * fh, i1 * fh, dd, 'SIDING', net[0], 6)
            continue
        for i in range(1 if g is f else 0, n):
            for k in range(6 if g is f else 1):
                w = L / (6 if g is f else 1); r = b.rnd(i, k, 5)
                if g is f and (i, k) in ((2, 4), (3, 4), (5, 1), (6, 2), (6, 3)): continue
                q = [g.pt(k * w, i * fh, dd), g.pt(k * w + w, i * fh, dd), g.pt(k * w + w, i * fh + fh, dd), g.pt(k * w, i * fh + fh, dd)]; C = tuple(v * r.uniform(.85, 1.1) for v in net[0 if (i * 6 + k) % 17 else 1]); m.poly(q, 'SIDING', C, 6)
                if g is f: m.poly([g.pt(a, y, d - .03) for a, y, d in ((k * w, i * fh, dd), (k * w + w, i * fh, dd), (k * w + w, i * fh + fh, dd), (k * w, i * fh + fh, dd))][::-1], 'SIDING', tuple(v * .7 for v in C), 6)
        P = int(L / 3) ; [g.box(a * L / P - .03, a * L / P + .03, 0, top + 1.2, d - .03, d + .03, 'GALV', (1, 1, 1), 0, 'ud' if lod else '') for a in range(P + 1) for d in ((.15, dd + .05) if g is f else (dd + .05,))]
        for i in range(1, n + 1):
            g.box(0, L, i * fh - .05, i * fh, .12 if g is f else dd - .1, dd - .06, 'GALV', (1, 1, 1), 0, ''); g.box(0, L, i * fh + .9, i * fh + .95, dd + .02, dd + .07, 'GALV', (1, 1, 1), 0, '')
            if lod == 0 and g is f: [g.tube([(a * 3 + .1, i * fh, dd + .06), (a * 3 + 2.9, i * fh - fh, dd + .06)], .022, 3, 'GALV') for a in range(6) if (a + i) % 2]; g.box(0, L, i * fh - fh / 2 - .04, i * fh - fh / 2, .3, dd - .06, 'WOOD', (.5, .42, .30), 0, '')
    if lod < 2: # hoarding with gate at the street
        for i in range(6): w = 3.0; C = (.84, .85, .84) if i != 4 else (.90, .62, .06); f.box(i * w + .02, i * w + w - .02, 0, 3.0 if i != 4 else 3.4, e + .04, e + .12, 'SIDING', C, 4, 'd') if i != 4 else f.box(i * w + .02, i * w + w - .02, 0, 3.4, e + .02, e + .16, 'METAL', C, 0, 'd')
        f.box(0, 18, 1.0, 1.25, e + .12, e + .135, 'METAL', (.12, .35, .60)); f.box(.5, 2.3, 1.45, 2.6, e + .12, e + .15, 'METAL', (.92, .92, .90)); f.box(3.5, 5.0, 1.45, 2.4, e + .12, e + .15, 'METAL', (.92, .85, .25))
        [f.box(a - .14, a + .14, 3.05, 3.22, e + .05, e + .25, 'EMISSIVE', (1, .12, .05), 40) for a in (.3, 3, 6, 9, 12, 15, 17.7)]
        if lod == 0: [f.box(.7, 2.1, 1.6 + q * .2, 1.66 + q * .2, e + .15, e + .155, 'METAL', (.2, .25, .3)) for q in range(4)]; [f.prof([(12.1 + q * .5, 1.5), (12.35 + q * .5, 1.5), (12.75 + q * .5, 2.3), (12.5 + q * .5, 2.3)], e + .16, e + .17, 'METAL', BLACK, 0, False) for q in range(5)]; [f.cyl((a, 0, 1.45), (a, .7, 1.45), .13, .03, 7, 'METAL', (1, .25, .03)) for a in (11.6, 15.4)]
    else: f.quad(0, 18, 0, 3.0, e + .1, 'METAL', (.80, .81, .80))
    if lod < 2: # reinforcement and derrick
        [m.box((x + q, top + 1.4 + .6, z + p), (.02, .6, .02), 'RUST', (.5, .3, .2), 0, 0, 'd') for x in X for z in (-.35, -6.5) for q, p in ((-.2, -.2), (.2, .2), (.2, -.2))] if lod == 0 else 0
        for q, p in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)): m.box((3 + q, top + 3, -8 + p), (.06, 3, .06), 'METAL', (.85, .55, .05), 0, 0, 'd')
        for i in range(6 if lod == 0 else 2): y = top + i; m.tube([V(2.5, y, -7.5), V(3.5, y + 1, -7.5), V(3.5, y + 1, -8.5), V(2.5, y + 1, -8.5)], .03, 3, 'METAL', (.85, .55, .05))
        m.box((3, top + 6.2, -8), (.9, .5, 1.2), 'METAL', (.85, .55, .05)); m.tube([V(3, top + 6.5, -7.4), V(-4.5, top + 13.5, -2)], .22, 4, 'METAL', (.85, .55, .05)); m.tube([V(3, top + 9, -9), V(-4.5, top + 13.5, -2)], .03, 3, 'GALV'); m.tube([V(3, top + 6.5, -8.6), V(3, top + 9, -9)], .08, 4, 'METAL', (.85, .55, .05)); m.tube([V(-4.5, top + 13.5, -2), V(-4.5, top + 3, -2)], .02, 3, 'RUBBER'); m.box((-4.5, top + 2.8, -2), (.15, .25, .15), 'METAL', (.8, .1, .05))
    else: m.box((3, top + 3.3, -8), (.5, 3.3, .5), 'METAL', (.85, .55, .05), 0, 0, 'db'); m.tube([V(3, top + 6.5, -7.4), V(-4.5, top + 13.5, -2)], .3, 3, 'METAL', (.85, .55, .05))
    for i in (1, 3, 5): f.box(8.8, 9.2, i * fh + fh - .5, i * fh + fh - .35, -2, -1.8, 'EMISSIVE', (1, .9, .7), 60, '') if lod < 2 else 0
    b.light(f, 9, 3.4, 2.0, (1, .85, .6), 9, 12); b.light(f, 9, fh * 3 - .8, .2, (1, .85, .6), 10, 14); b.light(f, 13.5, 3.1, 1.9, (1, .12, .05), 5, 8); return b
def retro(lod): # housing block grown over with machinery: ducts, coolers, bridges, cabins
    b = B(lod, 21, 14, 39); f = b.f; s = AP(12, (.32, .33, .34)); H, fh, n = 5.0, 3.0, 11; top = shell(b, s, H, fh, n, 1.0, L=dict(strips=[(3, 5, 1), (8, 10, 1)][:3 - max(lod, 1)], acs=[(6, i) for i in range(11)]), R=dict(strips=[(5, 7, 1)], acs=[(8, i) for i in range(0, 11, 2)]), K=dict(n=6 if lod < 2 else 4, ac=.9, duct=2.2, stair=(8.6, 11.8)))
    b.ground(f, H, CO((.26, .27, .28)), [('shop', 5.4, dict(seed=33, sign=0, glow=40)), ('shut', 2.6, dict(col=(.42, .24, .14))), ('ent', 3.0, dict(h=2.8, warm=False, k=18, inner=('METAL', (.10, .22, .26), 0), plate=False)), ('izakaya', 4.4, dict(sign=9, glow=40, cloth=(.10, .30, .34))), ('vend', 2.4), ('steps', 1.6, dict(tone=(1, .2, .5)))]); b.fac(f, s, H, top, n, 7, 0, 21)
    Y = lambda i: H + i * fh
    if lod < 2: # service bands: steel galleries on every third floor carry pipes and coolers
        for i in (2, 5, 8): f.box(0, 21, Y(i) - .3, Y(i), 0, 1.4, 'METAL', (.20, .21, .22), 0, ''); f.box(0, 21, Y(i) + 1.0, Y(i) + 1.06, 1.34, 1.4, 'METAL', (.75, .50, .06), 0, ''); [f.box(a - .04, a + .04, Y(i), Y(i) + 1.0, 1.34, 1.4, 'METAL', (.75, .50, .06), 0, 'ud') for a in ([.1 + q * 1.485 for q in range(15)] if lod == 0 else [.1, 7, 14, 20.9])]
        for i in (2, 5, 8): [f.tube([(0, Y(i) - .55 - q * .24, .3 + .2 * q), (21, Y(i) - .55 - q * .24, .3 + .2 * q)], .10, 6 if lod == 0 else 3, 'METAL', c) for q, c in enumerate(((.55, .20, .10), (.30, .42, .44)))]
    else: [f.quad(0, 21, Y(i) - .9, Y(i) + .1, 1.2, 'METAL', (.24, .22, .21)) for i in (2, 5, 8)]
    for a0, i, w, k, c in ((1.0, 0, 5, 2, (.40, .18, .10)), (12.4, 2, 6.4, 3, (.18, .26, .29)), (3.2, 5, 5.2, 3, (.42, .38, .20)), (14.2, 8, 5.6, 3, (.34, .15, .11))): # cabins
        d = 1.38; y = Y(i) + (.02 if i else .6); h = k * fh - (.4 if i else 1.0); f.box(a0, a0 + w, y, y + h, 0, d, 'RUST' if k == 2 else 'SIDING', c, 1 if k == 2 else 4, 'b' if lod < 2 else 'budf')
        for q in range(k): b.win(f, a0 + w * .30, y + .8 + q * 2.8, 1.8, 1.1, q * 7 + i, d=d, lods=1); b.win(f, a0 + w * .72, y + .8 + q * 2.8, 1.2, 1.1, q * 5 + i + 30, d=d, lods=1)
        if lod == 2: b.fac(f, AP(4, c), y, y + h, k, 2, a0, a0 + w, d, 1, i)
        lod < 2 and b.neon(f, [(a0 + .1, y + h - .05), (a0 + w - .1, y + h - .05)], NEON[(1, 0, 2, 1)[(i // 2) % 4]], 60, .035, d + .04)
    b.duct(f, [(10.6, 4.2), (10.6, top + 1.4)], .8, (.40, .41, .42), t=.7); b.duct(f, [(20.4, H + .4), (20.4, Y(8) - 1)], .5, (.36, .20, .13), 'RUST'); b.duct(f, [(11.0, Y(4) + 1), (12.3, Y(4) + 1)], .4)
    for a, i in ((7, 0), (8.6, 0), (7.2, 3), (8.4, 3), (1, 3), (1.4, 4), (9, 6), (11.6, 6), (15, 6), (18, 6), (1.6, 8), (4, 8), (6.5, 9), (8.7, 10), (12, 9), (1, 10)): b.ac(f, a, Y(i) + .1)
    for q in range(6): b.cables(f, [(q * 3.4 + .4, Y((q * 5) % 8 + 2), .15), (q * 3.4 + 2.6, Y((q * 5) % 8 + 1) + .6, 1.3), (q * 3.4 + 3.4, Y((q * 3) % 7 + 1), .2)], 3, .02, .5)
    b.blade(f, 19.4, H + .4, H + 6.0, .2, 1.45, 7, 48); b.hsign(f, 12.6, 18.4, Y(5) - .35, Y(5) + 1.0, 1.44, 12, 46); lod < 2 and b.blade(f, 9.4, Y(5), Y(5) + 6.4, .2, 1.45, 9, 46); None if lod == 2 else b.hsign(f, 1.4, 5.6, Y(2) - 1.0, Y(2) - .05, 1.46, 4, 40); lod < 2 and b.stack(f, 11.9, Y(8) + .4, 6, .9, [6, 0, 14, 10, 4, 9], .2, 1.25, 40)
    b.light(f, 18.8, 8.5, 2.2, VC[7], 20, 17, 1); b.light(f, 15.5, Y(5), 3, (1, .15, .3), 22, 20, 1.6); b.light(f, 9, Y(6), 2.2, VC[9], 20, 18, 1); b.light(f, 3.5, 6, 2.3, NEON[1], 14, 14, 1.4)
    b.cool(-7, top, -6, 3, (.40, .30, .24)) if lod < 2 else None; lod < 2 and b.cool(-3.4, top, -6, 3, (.42, .44, .44)); b.hut(3, top, -8, 6, 4.4, 5, MS((.30, .30, .31))); b.tank(8, top, -4, 1.3, 2.6, (.42, .28, .18)); b.tank(8, top, -9, 1.2, 2.2, (.36, .40, .40)); b.mast(1, top + 4.4, -7, 9, True); b.mast(5, top + 4.4, -9, 6); b.dish(3, top + 4.4, -6, 1.2); b.dish(-8.4, top, -10, 1.0); b.bill(f, 1, 8.6, top + 1, 4.2, -.8, 3, 30, .8); return b
def corner(lod): # entertainment corner: cut corner with a screen, signs on both streets (second street on the right)
    P = [(-8, 0), (4, 0), (8, -4), (8, -16), (-8, -16)]; b = B(lod, 16, 16, 40, P); f, c, r = b.E[:3]; s = OF(2, (.40, .40, .41)); H, fh, n = 4.6, 3.6, 7; top = H + fh * n; b.h = top + 1.4; b.body(P, 0, top + 1.4, [None] * 5, 1.4); b.party(b.l, H, top + 1.4, n, fh, s, [(6, 9, 1)] if lod < 2 else [], [(4, i) for i in range(7)]); b.back(H, top + 1.4, n, fh, s, 4, ac=.9, stair=(1, 4), duct=8)
    for g, nb in ((f, 4), (c, 2), (r, 4)):
        b.fac(g, s, H, top, n, nb); b.wall(g, top, top + 1.4, s)
        if lod < 2: [g.box(0, g.L, H + i * fh - .3, H + i * fh + .2, 0, .25, 'METAL', (.20, .20, .22), 0, '') for i in range(n + 1)]
    k = CO((.24, .24, .25)); b.ground(f, H, k, [('shop', 5.4, dict(seed=21, sign=2, glow=42)), ('steps', 1.4, dict(sign=9)), ('izakaya', 4.4, dict(sign=5, glow=40))]); b.ground(c, H, k, [('shop', 5.4, dict(seed=6, sign=3 if lod < 2 else None, glow=42, step=False))]); b.ground(r, H, k, [('shop', 5.4, dict(seed=11, sign=8 if lod < 2 else None, glow=40)), ('ent', 2.4, dict(k=19, warm=False)), ('shut', 3, {})])
    for i, (g, a, idx) in enumerate(((f, 1.0, 7), (f, 6.6, 0), (r, 1, 4), (r, 6.4, 14), (f, 3.4, 9), (r, 3.6, 6))[:6 if lod < 2 else 3]): q = (1, 1, 2, 3, 4, 5)[i]; b.hsign(g, a, a + 4.6, H + q * fh + .3, H + q * fh + 1.4, .35, idx, 38)
    y = H + fh * 3; a = c.L / 2; w = 2.75; d = .7; (c.box(a - w - .15, a + w + .15, y - .15, y + 9.0, 0, d - .02, 'METAL', (.07, .07, .08)) if lod < 2 else 0); b.pic(c, a - w, a + w, y, y + 5.5, d, 2, 1, 34, mat='SCREEN'); b.pic(c, a - w, a + w, y + 5.7, y + 7.1, d, 1, 12, 46); b.pic(c, a - w, a + w, y + 7.3, y + 8.7, d, 1, 0, 40)
    b.blade(f, 11.6, H + 1, H + 7.4, .3, 1.5, 0, 46); b.blade(f, .4, H + 3.9, H + 10.3, .3, 1.5, 1, 46); b.blade(r, .5, H + 1, H + 7.4, .3, 1.5, 3, 46); lod < 2 and b.blade(r, 11.4, H + 7, H + 13.4, .3, 1.5, 5, 46); b.stack(f, 11.6, H + 9, 8, .8, [6, 4, 9, 7, 0, 3, 13, 5], .3, 1.15, 38)
    b.bill(f, .6, 9.8, top + 1.4, 5.2, -.8, 0, 30, .9); b.bill(r, 2.4, 11.4, top + 1.4, 5.0, -.8, 2, 30, .9); b.light(c, a, y + 3, 4, (.25, .6, 1), 46, 28, 3); b.light(f, 10.8, 8.4, 2.2, VC[0], 18, 16, 1); b.light(f, 1.2, 12, 2.2, VC[1], 18, 16, 1); b.light(r, 1.2, 8.4, 2.2, VC[3], 18, 16, 1)
    lod < 2 and b.hut(-4, top, -10, 4, 3.4, 5, s); b.vrf(1.5, top, -11, 5); lod < 2 and b.vrf(1.5, top, -13.6, 5); b.crates(f, 7.4); return b
def brick(lod): # old bank on the corner: stone base, brick storeys, dome over the round corner (second street on the right)
    n = 6 if lod == 0 else 4 if lod == 1 else 2; R = 3.6; P = [(-8, 0)] + [(8 - R + R * sin(pi / 2 * i / n), -R + R * cos(pi / 2 * i / n)) for i in range(n + 1)] + [(8, -14), (-8, -14)]; b = B(lod, 16, 14, 41, P); br = (.60, .27, .18); so = (.66, .62, .54); s = ('SIDING', 5, br); H, fh, m = 4.8, 3.9, 2; top = H + fh * m; b.h = top + 1.2; b.body(P, 0, top + 1.2, [None] * len(P), 1.2, rim=so); b.party(b.l, H, top + 1.2, m, fh, s, [(5, 7, 1)] if lod < 2 else [], win=AP(6, (.42, .24, .18))); b.back(H, top + 1.2, m, fh, s, 4, win=AP(6, (.42, .24, .18)), ac=.5); f, r = b.f, b.r; G = b.E[:-2]
    for g in G:
        b.wall(g, H, top + 1.2, s); g.quad(0, g.L, -2.5, 0, 0, 'STONE', so, 1) if lod < 2 else None
        if lod < 2:
            for y, t, d in ((0, .7, .16), (H - .4, .45, .28), (H + fh - .12, .22, .14), (top, .35, .40), (top + .35, .22, .62), (top + 1.05, .16, .12)): g.box(-.06 if g not in (f, r) else 0, g.L + .06 if g not in (f, r) else g.L, y, y + t, 0, d, 'STONE' if y == 0 else 'CONCRETE', so, 1 if y == 0 else 0, '')
        else: g.quad(0, g.L, top + .1, top + .57, .5, 'CONCRETE', so)
    for g, A, sg in ((f, (1.6, 4.7, 7.8, 10.9), 1), (r, (1.4, 4.4, 7.4), 7)): # stone ground floor with tall windows
        b.wall(g, 0 if lod < 2 else -2.5, H, ('STONE', 1, so)); [arch(b, g, a, H + i * fh + .8, 1.3, 2.2, i * 9 + k * 4, br, so) for k, a in enumerate(A) for i in range(m)] if lod < 2 else b.fac(g, AP(6, br), H + .4, H + .4 + m * fh, m, len(A), A[0] - 1.55, A[-1] + 1.55, .04)
        if lod == 2: g.quad(A[0] - 1, A[-1] + 1, .7, 3.8, .04, 'OFFICE', so, lobby(4, True, 20), [(0, 4.4), (3 * len(A), 4.4), (3 * len(A), 7.9), (0, 7.9)])
        for k, a in enumerate(A if lod < 2 else ()): g.quad(a - .85, a + .85, .9, 3.6, .02, 'OFFICE', so, lobby(1, True, 20 + k), [(.05, 4.72), (2.95, 4.72), (2.95, 7.7), (.05, 7.7)]); ((g.prof([(a - 1.05, 3.6), (a + 1.05, 3.6), (a + .75, 4.2), (a - .75, 4.2)], 0, .14, 'CONCRETE', so, 0, False), g.box(a - .95, a + .95, .72, .9, 0, .2, 'CONCRETE', so)) if lod < 2 else 0); ([g.box(a + q - .02, a + q + .02, .9, 3.6, .03, .07, 'METAL', (.10, .13, .11), 0, 'bud') for q in (-.42, 0, .42)] if lod == 0 else 0)
    for i, g in enumerate(G[1:-1]): # round corner: door in the middle, columns between
        b.wall(g, 0 if lod < 2 else -2.5, H, ('STONE', 1, so)); mid = i == (n - 1) // 2 or i == n // 2; w = g.L * .5
        if mid: g.quad(g.L / 2 - w * .8, g.L / 2 + w * .8, .1, 3.4, .03, 'WOOD', (.20, .12, .07)); g.quad(g.L / 2 - w * .5, g.L / 2 + w * .5, 2.3, 3.2, .05, 'EMISSIVE', WARM, 10)
        [g.quad(g.L / 2 - w * .55, g.L / 2 + w * .55, H + q * fh + .8, H + q * fh + 3.0, .03, 'HOUSEWIN', (1, 1, 1), housewin(round(w * 1.1, 1), 2.2, 20), [(0, 0), (w * 1.1, 0), (w * 1.1, 2.2), (0, 2.2)]) for q in range(m)]
        if lod < 2: g.cyl((0, .1, .12), (0, H - .4, .12), .17, .15, 8 if lod == 0 else 5, 'CONCRETE', so, 0, False)
        if lod == 0 and mid: g.box(0, g.L, 0, .14, 0, .9, 'STONE', so, 1, ''); g.box(0, g.L, .14, .26, 0, .55, 'STONE', so, 1, '')
    c = (8 - R, -R); k = 16 if lod == 0 else 10 if lod == 1 else 4; q = [(R - .3, top + 1.2), (R - .3, top + 2.6), (R + .05, top + 2.7), (R * .86, top + 4.3), (R * .5, top + 5.5), (.5, top + 6.1)] if lod < 2 else [(R - .1, top + 1.2), (R - .1, top + 2.7), (R * .35, top + 5.7)]
    for i, ((r0, y0), (r1, y1)) in enumerate(zip(q, q[1:])): b.m.cyl((c[0], y0, c[1]), (c[0], y1, c[1]), r0, r1, k, 'CONCRETE' if y0 < top + 2.6 else 'METAL', so if y0 < top + 2.6 else (.22, .42, .36), 0, False)
    if lod < 2: b.m.cyl((c[0], top + 6.05, c[1]), (c[0], top + 8.2, c[1]), .3, .02, 6, 'METAL', (.22, .42, .36))
    j = G[1 + (n - 1) // 2]
    if lod == 0: [f.box(a - .09, a + .09, 2.7, 3.15, .16, .4, 'EMISSIVE', WARM, 40, '') for a in (3.15, 9.35)]; b.hsign(f, 4.9, 7.6, 4.28, 4.78, .32, 7, 5)
    b.light(j, .5, 3.4, 1.4, WARM, 13, 13); b.light(f, 3.2, 2.8, .9, WARM, 8, 10); b.light(f, 9.4, 2.8, .9, WARM, 8, 10); b.hut(-3, top, -8, 3, 3, 4, s) if lod < 2 else None; b.rb(-6.5, top, -5, .9, 3.4, 1.4, 'SIDING', br, 5, 1); b.vrf(-3, top, -11.5, 3); return b

# ------------------------------------------------------------ large buildings
def dept(lod): # department store: closed stone front, show windows, big screen over the entrance
    b = B(lod, 42, 26, 50); f = b.f; s = CO((.64, .61, .55)); H, fh, n = 5.6, 4.6, 7; top = H + fh * n; b.h = top + 1.6; b.body(b.pts, 0, b.h, [None] * 4, 1.6); w = OF(2, (.50, .48, .44))
    for g in (b.l, b.r): b.party(g, H, b.h, n, fh, s, [(5, 8, 1), (18, 21, 1)], [(10, 0), (11.2, 0)], (.4, 15), win=w)
    b.back(H, b.h, n, fh, s, 6, win=w, ac=.4, stair=(17.5, 21), duct=30); b.wall(f, H, b.h, s)
    k = ('STONE', 1, (.34, .32, .30)); b.ground(f, H, k, [('shop', 8.1, dict(seed=24, step=False)), ('ent', 3.4, dict(h=3.4, dep=2, k=30, warm=False, plate=False, post=False)), ('wall', 1.2), ('shop', 5.4, dict(seed=17, step=False)), ('ent', 8.6, dict(h=4.2, dep=3.5, k=31, plate=False, post=False)), ('shop', 5.4, dict(seed=24, step=False)), ('wall', 1.2), ('shop', 8.1, dict(seed=12, step=False))])
    b.canopy(f, 0, 42, H - .9, 1.45, .42, (.28, .24, .20), 14); f.quad(.05, 41.95, H - .8, H - .6, 1.47, 'EMISSIVE', (1, .86, .62), 14)
    for a0, a1 in ((1, 11), (31, 41)): # tall bays with glass between piers
        b.fac(f, CU(0, 50, 2, (.92, .9, .86)), H + 1, top - 1, n - 1, 6, a0, a1, d=.03)
        if lod < 2: [f.box(a0 + i * 2 - .25, a0 + i * 2 + .25, H, top + .4, .0, .7, 'CONCRETE', (.70, .67, .61), 0, 'bd') for i in range(6)]
    if lod < 2: f.box(12.2, 29.8, H + .6, top + 3.6, 0, .55, 'METAL', (.17, .17, .19), 0, 'b'); [f.box(x0, x1, top - .4, top + .3, 0, .85, 'CONCRETE', (.70, .67, .61), 0, '') for x0, x1 in ((-.05, 12.2), (29.8, 42.05))]
    else: f.quad(12.2, 29.8, H + .6, top + 3.6, .5, 'METAL', (.17, .17, .19)); f.quad(12.2, 29.8, top, top + 3.6, -.1, 'METAL', (.17, .17, .19), back=True)
    b.pic(f, 13, 29, H + 7.2, H + 18.0, .62, 2, 1, 40, .675, 'SCREEN'); b.pic(f, 13.4, 28.6, H + 2.2, H + 5.6, .62, 1, 12, 46); b.pic(f, 13, 20.6, H + 19.4, H + 27, .62, 2, 2, 24); b.pic(f, 21.4, 29, H + 19.4, H + 27, .62, 2, 0, 24); b.pic(f, 14, 28, top + .3, top + 3.2, .62, 1, 2, 44)
    b.neon(f, [(12.5, H + 6.4), (29.5, H + 6.4)], NEON[0], 60, .05, .66); b.neon(f, [(12.5, H + 18.7), (29.5, H + 18.7)], NEON[1], 60, .05, .66)
    if lod < 2: [f.box(a - .06, a + .06, H + 1.2, H + 9, .7, 1.4, 'SIDING', c, 6, '') for a, c in ((5, (.65, .08, .12)), (7, (.10, .20, .45)), (35, (.65, .08, .12)), (37, (.10, .20, .45)))]
    b.light(f, 21, H + 11, 6, (.35, .65, 1), 70, 40, 5); b.light(f, 21, 4.0, 1.2, WARM, 18, 16, 2); b.light(f, 6, 4.2, 1.2, WARM, 14, 14, 1); b.light(f, 36, 4.2, 1.2, WARM, 14, 14, 1)
    b.hut(-13, top, -12, 8, 5, 9, s); [b.cool(x, top, -10, 3.4) for x in (2, 7, 12) if lod < 2]; b.vrf(6, top, -17, 9); b.tank(17.5, top, -20, 1.3, 2.4, square=True); b.mast(-13, top + 5, -12, 8, True); return b
def danchi(lod): # public housing slab: stair heads every two flats, balconies along the whole length
    b = B(lod, 46, 11, 51); f = b.f; s = RE((.80, .78, .72)); w = AP(4, (.64, .62, .57)); fh, n, H = 2.8, 5, .8; top = H + fh * n; b.h = top + .7; b.body(b.pts, 0, b.h, [None] * 4, .6); b.side(b.l, 0, b.h, s); b.side(b.r, 0, b.h, s)
    b.wall(f, -2.5, H, CO((.5, .5, .49))); b.fac(f, w, H, top, n, 16); b.wall(f, top, b.h, s); b.balc(f, H, fh, n, .2, 45.8, 1.3, 'solid', (.86, .84, .79), 16, mat='SIDING', par=3, clutter=.36)
    k = b.k; b.wall(k, -2.5, H, CO((.5, .5, .49))); b.wall(k, top, b.h, s); u = 46 / 4
    for i in range(4):
        a = u * i + u / 2
        if lod == 2: b.fac(k, w, H, top, n, 24, u0=0) if i == 0 else None
        else: b.fac(k, w, H, top, n, 2, u * i, a - 1.4, u0=i * 5); b.fac(k, w, H, top, n, 2, a + 1.4, u * (i + 1), u0=i * 5 + 2); b.wall(k, H, top, s, a - 1.4, a + 1.4)
        if lod < 2:
            k.box(a - 1.4, a + 1.4, 0, top + .4, 0, 1.0, 'SIDING', (.70, .66, .58), 3, 'b'); [b.win(k, a, H + q * fh + 1.6, 1.3, .9, q + i * 5, d=1.0) for q in range(n - 1)]; k.box(a - 1.0, a + 1.0, 0, 2.1, 1.0, 1.02, 'METAL', (.10, .10, .10)); k.box(a - 1.5, a + 1.5, 2.2, 2.34, 1.0, 1.5, 'CONCRETE', GREY, 0, 'b'); [b.pipe(k, a + q, 0, top) for q in (-1.7, 1.7)]
        else: k.quad(a - 1.4, a + 1.4, 0, top + .4, 1.0, 'SIDING', (.70, .66, .58), 3)
        if lod == 0: k.box(a - .15, a + .15, 2.05, 2.19, 1.05, 1.2, 'EMISSIVE', COOL, 40, ''); k.box(a + 1.05, a + 1.35, 1.0, 1.9, 1.0, 1.12, 'METAL', (.6, .62, .6)); b.bikes(k, a + 2.6, 4, .7)
    for g in (b.l, b.r): # the number of the block, painted on the end wall
        c = (.12, .28, .42); [g.quad(a0, a1, y0, y1, .025, 'METAL', c) for a0, a1, y0, y1 in ((3.6, 5.8, 11.4, 11.9), (5.3, 5.8, 9.9, 11.4), (3.6, 5.8, 9.4, 9.9), (3.6, 4.1, 7.9, 9.4), (3.6, 5.8, 7.4, 7.9))] if lod < 2 or g is b.r else 0; b.pipe(g, .4, 0, top); b.pipe(g, 10.5, 0, top)
    if lod < 2: # stair down from the balconies, hedge and railings in front of the ground floor
        for i in range(8): f.box(1.2 + i * 5.75, 5.6 + i * 5.75, 0, .55, 1.36, 1.5, 'CONCRETE', (.5, .5, .49), 0, '')
        if lod == 0: r = b.rnd(3); [b.bush(f, 1.6 + i * .95, .05, 1.42, .7, r) for i in range(46) if i % 6 != 5]
    for i in range(4): x = -23 + u * i + u / 2; b.rb(x, top + .1, -9, 3, 2.3, 3, 'SIDING', (.72, .68, .60), 3, skip='d' if lod < 2 else 'db')
    b.tank(0, top, -5, 1.3, 2.4, square=True); [b.mast(x, top, -4, 3.6) for x in (-15, 9, 19)]; b.light(k, u / 2, 2.0, 1.6, COOL, 6, 9); b.light(k, u * 2.5, 2.0, 1.6, COOL, 6, 9); b.light(k, u * 1.5, 2, 1.6, COOL, 6, 9); b.light(k, u * 3.5, 2.0, 1.6, COOL, 6, 9); return b
def lux(lod): # grand hotel: stone podium with a drive-up canopy, slim tower set back with a lit crown
    b = B(lod, 36, 25, 52); f = b.f; st = ('STONE', 1, (.62, .56, .47)); H, P2 = 6.0, 13.0; b.boxes = [(0, -12.5, 18, 12.5, -2.5, 13.8), (0, -14, 13.5, 8, 13.8, 74)]; b.h = 74; b.body(b.pts, 0, P2 + .8, [None, None, None, None], .8, rim=(.55, .5, .42)); s = CO((.52, .47, .40)); b.party(b.l, H, P2 + .8, 2, 3.5, s, [(6, 9, 1)] if lod < 2 else [], win=OF(2, (.42, .38, .33))); b.party(b.r, H, P2 + .8, 2, 3.5, s, [(6, 9, 1)] if lod < 2 else [], win=OF(2, (.42, .38, .33))); b.back(H, P2 + .8, 2, 3.5, s, 6, win=OF(2, (.42, .38, .33)), ac=.3)
    b.ground(f, H, st, [('wall', 1.5), ('glass', 7.5, dict(warm=True, k=6, col=(.4, .33, .24))), ('wall', 1.5), ('ent', 15, dict(h=4.6, dep=3.5, k=32, inner=('STONE', (.55, .47, .36), 1), post=False, plate=False)), ('wall', 1.5), ('glass', 7.5, dict(warm=True, k=9, col=(.4, .33, .24))), ('wall', 1.5)]); b.wall(f, H, P2 + .8, st); [b.fac(f, OF(2, (.40, .34, .26)), H + 1.0, H + 5.6, 1, 2, a, a + 5.6, d=.03, u0=int(a)) for a in (2.4, 11, 19.6, 28)]
    if lod < 2:
        [f.box(a - .45, a + .45, 0, P2, 0, .5, 'STONE', (.68, .62, .53), 1, 'bd') for a in (.75, 9.75, 26.25, 35.25)]; f.box(0, 36, P2 - .1, P2 + .45, 0, .75, 'CONCRETE', (.66, .60, .52), 0, ''); f.box(9.6, 26.4, 5.0, 5.5, 0, 1.5, 'METAL', (.20, .16, .12), 0, 'b'); f.box(9.7, 26.3, 5.1, 5.3, 1.5, 1.52, 'EMISSIVE', WARM, 22); [f.cyl((a, 0, 1.2), (a, 5.0, 1.2), .2, .2, 12 if lod == 0 else 5, 'METAL', (.55, .42, .22), 0, False) for a in (10.4, 15.4, 20.6, 25.6)]
    else: f.quad(9.6, 26.4, 5.0, 5.5, 1.5, 'METAL', (.20, .16, .12)); f.quad(0, 36, P2 - .1, P2 + .45, .75, 'CONCRETE', (.66, .60, .52))
    if lod == 0: [f.box(9.9 + i * 1.35, 10.3 + i * 1.35, 4.96, 4.995, .55, .9, 'EMISSIVE', WARM, 80, 'u') for i in range(12)]; [b.pot(f, a, .9, 2.0, (.30, .26, .20)) for a in (11.2, 24.8, 9.1, 26.9)]; f.box(12, 24, .005, .02, 0, 1.45, 'SIDING', (.42, .06, .08), 6); [f.box(a - .1, a + .1, 2.6, 3.2, .5, .68, 'EMISSIVE', WARM, 36, '') for a in (.75, 9.75, 26.25, 35.25)]
    Q = [(-13.5, -8), (-11.5, -6), (11.5, -6), (13.5, -8), (13.5, -20), (11.5, -22), (-11.5, -22), (-13.5, -20)]; E = b.frames(Q); T = P2 + 56; n = 14; c = (.92, .86, .76)
    for i, g in enumerate(E): nb = max(2, round(g.L / 1.5 / 2) * 2); b.fac(g, CU(6, 52 + i, 2, c), P2, T, n, nb)
    if lod < 2: # stone piers and corner lights, sky lounge behind glass
        [E[1].box(a - .3, a + .3, P2, T + 2.5, 0, .55, 'CONCRETE', (.70, .64, .55), 0, 'bd') for a in (0.3, 4.48, 8.94, 14.06, 18.52, 22.7)]; [E[5].box(a - .3, a + .3, P2, T + 2.5, 0, .4, 'CONCRETE', (.70, .64, .55), 0, 'bd') for a in (0.3, 7.6, 15.3, 22.7)]
        for g in E: g.box(-.05, g.L + .05, T - .3, T + .3, 0, .6, 'CONCRETE', (.70, .64, .55), 0, '')
    lod < 2 and b.m.poly([(x, T, z) for x, z in Q], 'ROOF'); Q2 = inset(Q, 1.0) if lod < 2 else rect(-12.4, 12.4, -20.8, -7.2); Q3 = inset(Q, .4) if lod < 2 else rect(-12.6, 12.6, -21.2, -6.8)
    for g in b.frames(Q2): b.fac(g, CU(0, 60, 2, (.95, .9, .8)), T, T + 4, 1, max(1, round(g.L / 1.5)))
    b.m.poly([(x, T + 4, z) for x, z in Q3], 'ROOF'); [g.quad(0, g.L, T + 3.6, T + 5, 0, 'METAL', (.62, .50, .32), 5) for g in b.frames(Q3)]; b.rb(0, T + 4, -14, 12, 3.2, 8, 'METAL', (.36, .32, .27), skip='d' if lod < 2 else 'db'); b.pic(E[1], 8.5, 14.5, T + 3.75, T + 4.9, .03, 1, 7, 12); b.mast(4, T + 7.2, -14, 4, True); b.mast(-4, T + 7.2, -14, 4, True)
    if lod == 0: r = b.rnd(8); [b.bush(f, 1 + i * 1.15, P2 + .5, -.8, .9, r) for i in range(30)]
    b.cool(-15.4, P2, -12, 2.6) if lod < 2 else None; b.vrf(15.4, P2, -14, 2); b.light(f, 13.5, 4.6, 1.0, WARM, 18, 16, 1); b.light(f, 22.5, 4.6, 1.0, WARM, 18, 16, 1); b.light(f, 5, 4.4, 1.3, WARM, 10, 13); b.light(f, 31, 4.4, 1.3, WARM, 10, 13); return b
def carpark(lod): # open multi-storey car park: decks, parapets, cars behind them, ramp at the side
    b = B(lod, 33, 25, 53); f = b.f; fh, n = 3.1, 6; top = fh * n; b.h = top + 1.1; m = b.m; c = (.58, .58, .56); r0 = Random(53)
    for i in range(1, n + 1): m.box((0, i * fh - .15, -12.5), (16.5, .15, 12.5), 'CONCRETE', c, 0, 0, '' if lod == 0 else 'fblr' if lod == 1 or i == n else 'fblrud')
    m.poly([(x, .02, z) for x, z in b.pts], 'CONCRETE', (.36, .36, .35))
    for g in (f, b.l, b.r, b.k): # parapets with coloured edge
        for i in range(1, n + 1):
            y = i * fh
            if lod < 2: g.box(0 if g in (f, b.k) else .15, g.L if g in (f, b.k) else g.L - .15, y - .32, y + 1.05, -.16, .02, 'CONCRETE', (.66, .66, .64), 0, '' if lod == 0 else 'b'); (g.box(0, g.L, y + .55, y + .72, .02, .035, 'METAL', (.10, .42, .55)) if g is f else 0)
            elif g is not b.k or i == n: g.quad(0, g.L, y - .32, y + 1.05, .02, 'CONCRETE', (.66, .66, .64)); (g.quad(0, g.L, y + .5, y + .75, .05, 'METAL', (.10, .42, .55)) if g is f and i % 2 else 0)
        g.quad(0, g.L, -2.5, .03, 0, 'CONCRETE', GREY)
        if lod < 2: # columns
            q = max(3, round(g.L / 6.5)); [g.box(min(max(a * g.L / q, .35), g.L - .35) - .3, min(max(a * g.L / q, .35), g.L - .35) + .3, 0, top, -.8, -.2, 'CONCRETE', c, 0, 'ud') for a in range(q + 1)]
    f0 = b.frames(rect(-16.5, 16.5, -25, -9))[0]; f0.quad(0, 33, 0, top - .3, 0, 'CONCRETE', (.40, .40, .39)) # the middle wall closes the view
    if lod < 2:
        for i in range(n): # tubes and parked cars
            [f.box(a, a + 1.4, i * fh + 2.72, i * fh + 2.78, -3.2, -3.1, 'EMISSIVE', COOL, 60, 'u' if lod == 0 else 'udlrb') for a in (3, 10, 17, 24, 30)]
            for k in range(11):
                q = r0.random(); C = r0.choice([(.70, .70, .70), (.08, .08, .09), (.45, .46, .48), (.40, .06, .05), (.08, .14, .30), (.62, .60, .52)]); van = r0.random() < .3
                if i == 0 or q > .66: continue
                a = 1.0 + k * 2.86; y = i * fh; f.box(a, a + 1.75, y + .25, y + (.95 if not van else 1.2), -5.2, -.7, 'METAL', C, 0, 'bd'); f.cross([(-1.5, y + (.95 if not van else 1.2)), (-2.1, y + (1.45 if not van else 1.85)), (-4.4, y + (1.45 if not van else 1.85)), (-5.0, y + (.95 if not van else 1.2))][::-1], a + .12, a + 1.63, 'GLASS', (1, 1, 1), 0, lod == 0)
                if lod == 0: [f.box(a + p, a + p + .3, y + .62, y + .78, -.7, -.68, 'METAL', (.75, .75, .75)) for p in (.1, 1.35)]; f.box(a + .15, a + 1.6, y + (1.45 if not van else 1.85), y + (1.49 if not van else 1.89), -4.3, -2.2, 'METAL', C, 0, 'd')
    for a0, a1, t in ((0, 4.6, top + 4.2),): # stair tower with glass front
        f.box(a0, a1, 0, t, -5.5, .5, 'CONCRETE', (.50, .50, .49), 0, 'd' if lod < 2 else 'db'); f.quad(.8, 3.8, 3.2, t - 1, .53, 'OFFICE', (.3, .3, .3), lobby(1, False, 3), [(0, 4.4), (3, 4.4), (3, 4.4 + 3.5 * n), (0, 4.4 + 3.5 * n)]); f.quad(1.2, 3.4, .1, 2.6, .53, 'OFFICE', (.3, .3, .3), lobby(1, False, 3), [(0, 4.4), (3, 4.4), (3, 7.9), (0, 7.9)])
    b.pic(f, 5.4, 7.0, fh * 2 + 1.2, fh * 2 + 1.2 + 6.4, .06, 0, 15, 26); (f.box(5.3, 7.1, fh * 2 + 1.1, fh * 2 + 7.7, -.1, .045, 'METAL', (.1, .1, .12)) if lod < 2 else 0)
    if lod < 2: # entrance with bars, height limit and pay machine; hoarding for the rest of the ground floor
        f.box(16.4, 16.6, 0, 1.1, -2, .3, 'METAL', (.80, .62, .04)); [f.box(a0, a1, 2.25, 2.45, -.02, .14, 'METAL', (.80, .62, .04)) for a0, a1 in ((9.6, 16), (17, 23.4))]; [f.box(a, a + .5, 0, 1.25, -1.2, -.7, 'METAL', (.75, .20, .06)) for a in (16.9, 15.6)]; [f.tube([(a, 1.0, -.95), (a + q, 1.05, -.95)], .05, 4, 'METAL', (.85, .85, .85)) for a, q in ((15.6, -3.2), (17.4, 3.2))]; f.box(23.6, 33, 0, 1.2, -.16, .02, 'CONCRETE', (.6, .6, .58), 0, ''); f.box(10.4, 15.4, 2.55, 2.75, .02, .10, 'EMISSIVE', (.1, .9, .45), 30)
        f.box(4.7, 9.4, 0, 1.2, -.16, .02, 'CONCRETE', (.6, .6, .58), 0, '')
    if lod == 0: b.bikes(f, 25, 9, .6); [f.box(a - .06, a + .06, 0, .9, .3, .42, 'METAL', (.8, .6, .05), 0, '') for a in (9.6, 23.4)]
    b.pipe(b.k, 1, 0, top); b.pipe(b.k, 32, 0, top); [m.box((x, top + 2, -12), (.05, 2, .05), 'GALV') or m.box((x, top + 4, -11.6), (.2, .06, .5), 'EMISSIVE', COOL, 40) for x in (-8, 0, 8, 15)] if lod < 2 else 0
    b.boxes = [(0, -17, 16.5, 8, -2.5, b.h), (-14.2, -4.5, 2.3, 4.5, -2.5, b.h), (-9.4, -4.5, 2.5, 4.5, -2.5, b.h), (11.7, -4.5, 4.8, 4.5, -2.5, b.h), (0, -4.5, 7, 4.5, 2.7, b.h)]; b.light(f, 13, 2.7, -2, COOL, 11, 13); b.light(f, 20, 2.7, -2, COOL, 11, 13); b.light(f, 2.3, 2.7, 1.4, COOL, 8, 10); return b
def pachi(lod): # pinball hall: wide low front, all light and colour
    b = B(lod, 35, 25, 54); f = b.f; s = MS((.70, .70, .72)); H = 5.0; b.h = 11.6; b.body(b.pts, 0, 11.6, [None, s, None, s], .8); b.back(H, 11.6, 1, 3.6, CO((.5, .5, .5)), 6, ac=.8, duct=9, win=AP(4, (.5, .5, .5))); b.wall(f, H, 11.6, MS((.20, .06, .12)))
    b.ground(f, H, ('METAL', 0, (.70, .55, .20)), [('wall', 1), ('shop', 10.8, dict(seed=33, step=False)), ('ent', 9, dict(h=4.0, dep=3.5, warm=False, k=33, inner=('METAL', (.75, .55, .16), 0), plate=False, post=False)), ('shop', 10.8, dict(seed=33, step=False)), ('gar', 3.4, dict(h=2.6))])
    for i in range(17 if lod < 2 else 0): t = abs(i - 8) / 8; a = 1 + i * 1.95; h = 11.6 + 3.8 * (1 - t * t); f.box(a, a + 1.7, H + .6, h, 0, .4 + .7 * (1 - t), 'METAL', NEON[(i * 5 + 1) % 6] if i % 2 else (.80, .78, .74), 3 if i % 2 else 0, '')
    if lod == 2: [f.quad(a, a + 5.6, H + .6, h, .6, 'METAL', c, g) for a, h, c, g in ((1, 12.2, NEON[0], 2), (6.7, 14, (.5, .45, .5), 0), (12.4, 15.2, NEON[3], 2), (18.1, 15, (.5, .5, .46), 0), (23.8, 13.6, NEON[1], 2), (28.6, 12.2, (.5, .45, .5), 0))]
    b.hsign(f, 9.5, 25.5, H + 2.0, H + 5.8, 1.42, 6, 52); b.canopy(f, .4, 31.4, H - .5, 1.45, .5, (.62, .46, .16), 12)
    if lod < 2: # running lights along the canopy, star
        m = 40 if lod == 0 else 13; [f.box(.7 + i * 30.4 / m, .7 + i * 30.4 / m + (.16 if lod == 0 else .5), H - .33, H - .17, 1.45, 1.49, 'EMISSIVE', NEON[(i // (4 if lod == 0 else 1)) % 6], 60) for i in range(m)]
    P = [(17.5 + (2.4 if k % 2 == 0 else 1.0) * sin(k * pi / 5), H + 12.2 + (2.4 if k % 2 == 0 else 1.0) * cos(k * pi / 5)) for k in range(10)]; [b.m.poly([f.pt(17.5, H + 12.2, .45 + g), f.pt(*(p if g else q), .45 + g), f.pt(*(q if g else p), .45 + g)], 'EMISSIVE', (1, .75, .15), 14) if g else b.m.poly([f.pt(17.5, H + 12.2, .1), f.pt(*p, .1), f.pt(*q, .1)], 'METAL', (.3, .2, .05)) for p, q in zip(P, P[1:] + P[:1]) for g in ((0, .3) if lod < 2 else (.3,))]
    if lod < 2: f.box(17.2, 17.8, 11, H + 10.6, -.1, .2, 'METAL', (.2, .2, .2)); f.tube([(17.5, 10.8, -4), (17.5, H + 11.5, .1)], .08, 4, 'GALV')
    b.blade(f, 33.8, H + .8, H + 7.6, .2, 1.45, 4, 50); b.neon(f, [(.3, 11.75), (34.7, 11.75)], NEON[0], 70, .06, .02); b.light(f, 17.5, H + 3.5, 5, VC[1], 46, 26, 4); b.light(f, 7, 4.2, 1.4, (1, .7, .9), 16, 14, 1); b.light(f, 28, 4.2, 1.4, (.7, .8, 1), 16, 14, 1); b.light(f, 17.5, 4, 1.2, (1, .8, .5), 18, 15, 1)
    if lod == 0: b.bikes(f, 21.8, 10, .6); [f.cyl((a, 0, 1.0), (a, 2.6, 1.0), .03, .03, 4, 'METAL', (.8, .8, .8)) or f.quad(a + .03, a + .55, .7, 2.5, 1.0, 'SIDING', c, 6) or f.quad(a + .03, a + .55, .7, 2.5, .99, 'SIDING', c, 6, back=True) for a, c in ((1.6, (.8, .1, .1)), (3.2, (.9, .7, .1)), (4.8, (.8, .1, .1)), (6.4, (.9, .7, .1)))]
    [b.cool(x, 10.8, -14, 2.8) for x in (-9, -4) if lod < 2]; b.vrf(6, 10.8, -12, 8); b.vrf(6, 10.8, -16, 8); b.hut(13, 10.8, -20, 4, 2.8, 4, s) if lod < 2 else None; return b
def school(lod): # school: long rows of class room windows, clock over the raised middle, roof fence
    b = B(lod, 47, 13, 55); f = b.f; s = RE((.88, .86, .80)); w = OF(2, (.66, .64, .59)); fh, n, H = 3.6, 3, .6; top = H + fh * n; b.h = top + .9; b.body(b.pts, 0, b.h, [None] * 4, .9); b.side(b.l, 0, b.h, s); b.side(b.r, 0, b.h, s)
    b.wall(f, -2.5, H, CO(GREY)); b.fac(f, w, H, top, n, 6, 0, 18.5); b.fac(f, w, H, top, n, 6, 28.5, 47, u0=9); b.wall(f, H, top, s, 18.5, 28.5); b.wall(f, top, b.h, s)
    if lod < 2: # posts, sills and sun shades
        for a0, a1 in ((0, 18.5), (28.5, 47)): [f.box(a0 + i * (a1 - a0) / 6 - .22, a0 + i * (a1 - a0) / 6 + .22, 0, b.h, 0, .55, 'SIDING', (.88, .86, .80), 3, 'bd') for i in range(7)]; [f.box(a0, a1, H + i * fh - .3, H + i * fh + .75 - (.75 - .1) * (i == n), 0, .30, 'SIDING', (.84, .80, .72), 3) for i in range(n + 1)]
    T = b.h + 3.2; mid = ('SIDING', 5, (.72, .56, .46)); f.box(18.5, 28.5, 3.7, T, -6, 1.2, mid[0], mid[2], mid[1], '')
    if lod < 2: [f.box(a - .25, a + .25, 0, 3.7, .6, 1.1, 'CONCRETE', (.6, .6, .58), 0, 'ud') for a in (18.8, 28.2)]; f.box(18.5, 28.5, 3.55, 3.69, 0, 1.5, 'CONCRETE', (.62, .62, .6), 0, ''); f.box(18.2, 28.8, 0, .3, 0, 1.5, 'CONCRETE', (.55, .55, .53)); f.box(18.2, 28.8, .3, .6, 0, 1.1, 'CONCRETE', (.55, .55, .53))
    b.g_glass(f, 18.5, 28.5, 3.7, s, warm=False, k=14); [b.win(f, 20.8 + k * 2.7, 4.6 + i * 3.6, 1.6, 1.7, i * 7 + k, (.75, .75, .73), d=1.2) for i in range(2) for k in range(3)]
    m = 20 if lod == 0 else 8 if lod == 1 else 4; q = [(cos(2 * pi * (i + .5) / m), sin(2 * pi * (i + .5) / m)) for i in range(m)]; b.m.poly([f.pt(23.5 + x * 1.1, T - 1.7 + y * 1.1, 1.24) for x, y in q], 'METAL', (.16, .16, .17)); b.m.poly([f.pt(23.5 + x * .98, T - 1.7 + y * .98, 1.26) for x, y in q], 'EMISSIVE', (1, .97, .88), 5)
    if lod < 2: f.box(23.46, 23.54, T - 1.74, T - .95, 1.27, 1.29, 'METAL', BLACK); f.box(23.46, 24.05, T - 1.76, T - 1.68, 1.27, 1.29, 'METAL', BLACK)
    k = b.k; b.wall(k, -2.5, H, CO(GREY)); b.fac(k, w, H, top, n, 15, u0=20); b.wall(k, top, b.h, s); b.pipe(k, 6, 0, top); b.pipe(k, 24, 0, top); b.pipe(k, 40, 0, top); b.stair(b.r, 1.5, 5.5, H, fh, 3); (b.r.box(2, 3, H + 3.6, H + 5.6, 0, .05, 'METAL', (.3, .35, .4)) if lod < 2 else 0); [b.ac(k, 3 + i * 6, .1, feet=False) for i in range(7)]
    for sx in (-1, 1): # high fence round the roof
        x0, x1 = (sx * 5.4, sx * 23.2); x0, x1 = min(x0, x1), max(x0, x1); (b.rail([(x0, -.3), (x1, -.3)], b.h, 2.4, 2.0, (.30, .48, .42)), b.rail([(x1, -12.7), (x0, -12.7)], b.h, 2.4, 2.0, (.30, .48, .42)))
    b.tank(12, top, -7, 1.6, 1.8, square=True); b.hut(-14, top, -8, 3.4, 2.8, 4, s); [f.cyl((a, 0, 1.3), (a, 9.5, 1.3), .05, .03, 5, 'GALV') for a in (30.4, 31.6)] if lod < 2 else 0
    if lod == 0: r = b.rnd(1); [b.bush(f, .8 + i * .95, .0, .95, .75, r) for i in range(48) if not 17.5 < .8 + i * .95 < 32.5]; [f.box(19 + i * 4.4, 19.3 + i * 4.4, 3.5, 3.549, .9, 1.2, 'EMISSIVE', COOL, 50, 'u') for i in range(3)]
    b.light(f, 23.5, 3.3, 1.3, COOL, 10, 13); return b
def market(lod): # way into a covered market street: glass barrel roof between two rows of shops, open to walk or drive through
    W, D = 25, 26; b = B(lod, W, D, 56); f = b.f; H = 4.0; h = 9.2; b.h = 12.4; r = Random(56); x = 3.6; s1, s2 = TI((.80, .72, .60)), RE((.78, .80, .80)); L0 = W / 2 - x; b.boxes = [(-(x + W / 2) / 2, -D / 2, L0 / 2, D / 2, -2.5, h), ((x + W / 2) / 2, -D / 2, L0 / 2, D / 2, -2.5, h), (0, -D / 2, x, D / 2, 7.0, 7.4)]
    for i, (x0, x1, s, y) in enumerate(((-W / 2, -x, s1, h), (x, W / 2, s2, h - .9))):
        e = b.body(rect(x0, x1, -D, 0), 0, y, [None, s if i else None, None, None if i else s], .7); w = AP(4, (.60, .56, .50)); b.ground(e[0], H, s, [('shop', 5.4, dict(seed=5 + i * 6, sign=(13, 7)[i], glow=20, awn=((.10, .30, .22), (.50, .10, .08))[i])), ('wall', .6), ('shut', 2.8, {})] if i == 0 else [('izakaya', 4.6, dict(sign=10, glow=24)), ('shop', 4.3, dict(seed=8, sign=1, glow=18, awn=(.16, .22, .40)))])
        b.wall(e[0], H, y, s); [b.win(e[0], a, H + 1.6, 1.7, 1.5, i * 9 + k, (.7, .7, .68)) for k, a in enumerate((1.8, 4.4, 7.0))] if lod < 2 else b.fac(e[0], w, H + 1.2, H + 4.2, 1, 3, .5, 8.3, .04); [b.ac(e[0], a, H + .5) for a in (2.9, 5.6)]
        g = e[1] if i == 0 else e[3]; n = 5; g.quad(0, D, -2.5, 0, 0, 'CONCRETE', GREY) # shops along the inside
        for k in range(n):
            a0, a1 = k * D / n, (k + 1) * D / n; q = (k * 2 + i) % 5
            if lod == 2: k or g.quad(0, D, 0, H, 0, 'SHOP', s[2], 7 + i * 5, [(0, 0), (27, 0), (27, 4.4), (0, 4.4)])
            elif q == 3: b.g_shut(g, a0, a1, H, s)
            elif q == 1: b.g_izakaya(g, a0, a1, H, s, sign=(14, 5)[i], glow=24)
            else: b.g_shop(g, a0, a1, H, s, seed=7 + k + i * 5, sign=(k * 3 + i * 7) % 12, glow=22, awn=None, step=False)
        b.wall(g, H, y, s); [b.win(g, 2.5 + k * 5, H + 1.0, 1.6, 1.3, k * 5 + i, lods=1) for k in range(5)]; b.back(H, y, 1, 3.0, s, 2 if lod < 2 else 1, f=e[2], ac=1, win=w)
    m = 8 if lod == 0 else 6 if lod == 1 else 4; Y = lambda t: (-(x + .15) * cos(pi * t), 7.4 + 3.3 * sin(pi * t)); A = [Y(i / m) for i in range(m + 1)]
    for p, q in zip(A, A[1:]): # vault: milky glass above, seen from both sides
        P = [(p[0], p[1], .3), (q[0], q[1], .3), (q[0], q[1], -D), (p[0], p[1], -D)]; b.m.poly(P, 'METAL', (.62, .68, .70)); b.m.poly([(a, y - .03, z) for a, y, z in P][::-1], 'METAL', (.80, .84, .84), 3)
    for i in range(0, 9 if lod < 2 else 0): z = .3 - i * 3.25; [b.m.tube([V(p[0], p[1] - .06, z), V(q[0], q[1] - .06, z)], .08, 4 if lod == 0 else 3, 'METAL', (.20, .42, .38)) for p, q in zip(A, A[1:])]
    if lod < 2: [b.m.box((0, 7.3, -1.6 - i * 6.5), (x, .05, .05), 'METAL', (.20, .42, .38)) for i in range(4)]; [b.m.box((q * 1.6, 7.0, -3 - i * 6), (.9, .05, .1), 'EMISSIVE', (1, .9, .72), 60) for i in range(4) for q in (-1, 1)]
    if lod == 0: [b.m.box((q * 1.9, 6.4, -4.8 - i * 5.8), (.35, .55, .01), 'SIDING', c, 6) for i, c in enumerate(((.75, .12, .12), (.15, .35, .6), (.8, .6, .1), (.15, .45, .3))) for q in (-1, 1)]
    # the sign arch over the street end
    for q in (-1, 1) if lod < 2 else (): b.m.box((q * (x + .18), 4.4, .55), (.17, 4.4, .17), 'METAL', (.18, .40, .36), 0, 0, 'd')
    ff = F(b.m, (-x - .5, .75), (x + .5, .75)); a1 = ff.L; K = [(0, 5.6), (a1, 5.6), (a1, 7.4), (a1 * .75, 8.6), (a1 * .5, 9.0), (a1 * .25, 8.6), (0, 7.4)]; ff.prof(K, -.3, 0, 'METAL', (.70, .16, .10)) if lod < 2 else b.m.poly([ff.pt(*p, 0) for p in K], 'METAL', (.70, .16, .10)); b.pic(ff, 1.0, a1 - 1.0, 5.95, 7.5, .03, 1, 2, 30); [ff.box(p[0] - .06, p[0] + .06, p[1] - .06, p[1] + .06, -.02, .05, 'EMISSIVE', (1, .8, .45), 60) for t in range(17) for p in [((t / 16) * (a1 - .3) + .15, 5.72)]] if lod == 0 else 0
    b.m.cyl((0, 8.1, .76), (0, 8.1, .80), .42, .42, 14 if lod == 0 else 6, 'EMISSIVE', (1, .95, .85), 8) if lod < 2 else 0; b.m.poly([(-x, .015, .0), (x, .015, .0), (x, .015, -D), (-x, .015, -D)], 'STONE', (.52, .50, .47), 2)
    if lod == 0: b.bikes(f, 6.0, 2, .8); [b.crates(f, a, .5, 4) for a in (4.2, 20.6)]
    b.light(f, W / 2, 6.6, -3, WARM, 16, 15, 1); b.light(f, W / 2, 6.6, -13, WARM, 16, 15, 1); b.light(f, W / 2, 6.6, -22, WARM, 14, 14, 1); b.light(f, W / 2, 6, 2.6, (1, .8, .5), 12, 12); b.tank(-8, h - .7, -12, 1, 1.6, square=True); b.vrf(8, h - 1.6, -8, 4); b.hut(9, h - 1.6, -18, 3, 2.6, 3, s2) if lod < 2 else None; return b
def offl(lod): # large office block: deep concrete grid, open ground floor behind columns, crown with plant
    b = B(lod, 40, 23, 57); f = b.f; H, fh, n = 6.0, 4.0, 13; top = H + fh * n; b.h = top + 1.2; c = (.86, .86, .84); s = CO((.52, .52, .51)); b.body(b.pts, H, top + 1.2, [None] * 4, 1.2, low=H); f.flat(0, 40, -23, 0, H, 'CONCRETE', (.5, .5, .49), up=False)
    b.fac(f, CU(7, 57, 1, c), H, top, n, 26); [b.fac(g, CU(7, 58 + i, 1, c), H, top, n, 8, 0, 12) for i, g in enumerate((b.r,))]; b.wall(b.r, H, top, s, 12, 23); b.fac(b.l, CU(7, 59, 1, c), H, top, n, 8, 11, 23); b.wall(b.l, H, top, s, 0, 11); b.wall(b.k, H, top + 1.2, s, 0, 8); b.wall(b.k, top, top + 1.2, s, 8, 40); b.fac(b.k, CU(1, 60, 3, c), H, top, n, 21, 8, 40); [b.wall(g, top, top + 1.2, s) for g in (f, b.l, b.r)]
    if lod < 2: # relief of the grid
        N = 10; [f.box(i * 4 - .3 if i else 0, i * 4 + .3 if i < N else 40, H, top + 1.2, 0, .75, 'CONCRETE', (.66, .66, .64), 0, 'b') for i in range(N + 1)]; [f.box(0, 40, H + i * fh - .28, H + i * fh + .28, 0, .6, 'CONCRETE', (.66, .66, .64), 0, 'b') for i in range(n + 1)]
        [g.box(a - .3, a + .3, H, top + 1.2, 0, .5, 'CONCRETE', (.66, .66, .64), 0, 'b') for g, A in ((b.r, (.3, 4, 8, 12)), (b.l, (11, 15, 19, 22.7))) for a in A]
    e = b.frames(rect(-19, 19, -22.5, -4)); f0 = e[0]; b.ground(f0, H, ('STONE', 1, (.42, .42, .42)), [('glass', 12, dict(warm=False, k=16)), ('ent', 6, dict(h=3.8, dep=2.5, warm=False, k=34, inner=('STONE', (.5, .5, .49), 1), post=False)), ('glass', 12, dict(warm=False, k=18)), ('shop', 8, dict(seed=17, sign=1, glow=12, band=(.12, .12, .12)))]); [b.wall(g, -2.5, H, ('STONE', 1, (.36, .36, .36))) for g in e[1:]]; b.m.poly([(-20, .06, 0), (20, .06, 0), (20, .06, -23), (-20, .06, -23)], 'STONE', (.55, .55, .53), 2); [g.quad(0, g.L, -2.5, .06, 0, 'CONCRETE', GREY) for g in b.E]
    for i in range(6): a = .8 + i * 7.68; f.box(a - .45, a + .45, .05, H, -1.1, -.2, 'CONCRETE', (.62, .62, .60), 0, 'du') if lod < 2 else f.quad(a - .45, a + .45, .05, H, -.2, 'CONCRETE', (.62, .62, .60))
    if lod == 0: [f.box(a, a + 1.4, H - .05, H - .01, -2.4, -2.2, 'EMISSIVE', COOL, 60, 'u') for a in range(3, 38, 4)]; f.box(6, 9.5, .06, .6, .2, 1.2, 'STONE', (.5, .5, .48), 1, 'd'); f.box(18, 26, .06, .6, .2, 1.2, 'STONE', (.5, .5, .48), 1, 'd'); r = b.rnd(1); [b.bush(f, a / 2, .55, .7, .8, r) for a in list(range(13, 19)) + list(range(37, 52))]; f.box(1.8, 4.6, .06, 1.5, .3, .6, 'STONE', (.25, .25, .26), 1, 'd'); f.box(2.0, 4.4, .8, 1.2, .6, .62, 'EMISSIVE', (.9, .95, 1), 10); [b.pipe(b.k, a, 0, H, .06) for a in (1, 7)]; b.k.box(2, 5, 0, 3, 0, .06, 'METAL', (.4, .41, .42))
    b.rb(0, top, -12, 30, 4.4, 12, 'METAL', (.42, .43, .44), skip='d'); (([b.m.box((0, top + .5 + i * .55, -5.95), (14.8, .06, .06), 'METAL', (.6, .61, .62)) for i in range(7)]) if lod < 2 else 0); [b.cool(x, top, -12, 3) for x in (-17.2, 17.2) if lod < 2]; b.mast(8, top + 4.4, -12, 8, True); b.dish(-9, top + 4.4, -11, 1.4); b.light(f, 6, 5, -1.6, COOL, 14, 14, 1); b.light(f, 17, 5, -1.6, COOL, 16, 15, 1); b.light(f, 27, 5, -1.6, COOL, 14, 14, 1); b.light(f, 35, 4.6, -1.6, WARM, 12, 13, 1)
    b.boxes = [(0, -13.2, 19, 9.3, -2.5, H), (0, -11.5, 20, 11.5, H, top + 1.2)] + [(-19.2 + i * 7.68, -.65, .45, .45, -2.5, H) for i in range(4)]; return b
def ward(lod): # ward office: heavy concrete, upper floors reaching out over the lower ones, sun louvres, flags
    b = B(lod, 33, 21, 58); f = b.f; s = CO((.56, .55, .52)); H, fh = 5.2, 3.8; top = H + fh * 5; b.h = top + 1.4; w = OF(2, (.46, .45, .43)); P = rect(-16.5, 16.5, -21, -4); e = b.body(P, 0, H + fh, [None, s, None, s], 0); Q = rect(-16.5, 16.5, -21, 0); g = b.body(Q, H + fh, top + 1.4, [None, None, None, None], 1.4, low=H + fh); y = H + fh
    b.back(H, top + 1.4, 5, fh, s, 5, win=w, ac=.4, stair=(16.6, 19.8)); [b.side(q, y, top + 1.4, s, [(6, 9, 1), (13, 16, 1)], y, fh, 4, low=y, win=w) for q in (g[1], g[3])]; f.flat(0, 33, -4, 0, y, 'CONCRETE', (.5, .49, .47), up=False); b.fac(f, w, y, top, 4, 11); b.wall(f, top, top + 1.4, s)
    b.ground(e[0], H, s, [('glass', 9, dict(warm=False, k=20)), ('wall', 3, dict(poster=2)), ('ent', 8, dict(h=3.4, dep=1.6, warm=False, k=35, post=False)), ('wall', 3, dict(poster=1)), ('glass', 10, dict(warm=False, k=22))]); b.fac(e[0], w, H, y, 1, 11, u0=14)
    if lod < 2:
        [f.box(a - .5, a + .5, 0, y, -1.6, -.5, 'CONCRETE', (.60, .59, .56), 0, 'du') for a in (1.2, 8.9, 16.5, 24.1, 31.8)]; [f.box(0, 33, y + i * fh - .4, y + i * fh + .35, 0, .8, 'CONCRETE', (.62, .61, .58), 0, 'b') for i in range(5)]
        for i in range(34 if lod == 0 else 12): a = .25 + i * (32.5 / (33 if lod == 0 else 11)); f.box(a - .06, a + .06, y + .3, top, .1, .72, 'CONCRETE', (.66, .65, .62), 0, 'bud')
        for i in range(4): f.box(9.5 - i * .35, 23.5 + i * .35, 0, .6 - i * .15, -4, -1.7 + i * .35, 'STONE', (.55, .54, .52), 1, 'b')
        f.box(13.2, 19.8, H + .6, H + 1.6, -4, -3.85, 'METAL', (.12, .12, .12))
    else: [f.quad(0, 33, y + i * fh - .4, y + i * fh + .35, .7, 'CONCRETE', (.62, .61, .58)) for i in range(5)]; [f.quad(a - .5, a + .5, 0, y, -.6, 'CONCRETE', (.60, .59, .56)) for a in (1.2, 16.5, 31.8)]
    if lod == 0:
        for i, c in enumerate(((.85, .85, .83), (.10, .35, .60), (.15, .45, .30))): a = 25.6 + i * 1.3; f.cyl((a, 0, 1.0), (a, 9.0, 1.0), .06, .035, 6, 'GALV'); f.quad(a + .04, a + 1.1, 7.6, 8.7, 1.0, 'SIDING', c, 6); f.quad(a + .04, a + 1.1, 7.6, 8.7, .99, 'SIDING', c, 6, back=True)
        b.m.cyl(f.pt(26.15, 8.15, 1.004), f.pt(26.15, 8.15, 1.01), .26, .26, 14, 'METAL', (.65, .04, .05)); [f.box(a, a + 1.3, y - .05, y - .01, -2.4, -2.2, 'EMISSIVE', COOL, 60, 'u') for a in (3, 10, 15.8, 21, 28)]; b.bikes(f, 1.8, 7, .3)
    [b.pipe(q, 3, 0, top) for q in (b.l, b.r)]; b.hut(-5, top, -11, 11, 4.2, 8, s); b.cool(6, top, -10, 3); b.vrf(10.5, top, -14, 5); b.mast(-5, top + 4.2, -11, 9, True); b.mast(-8, top + 4.2, -13, 5); b.boxes = [(0, -12.5, 16.5, 8.5, -2.5, y), (0, -10.5, 16.5, 10.5, y, top + 1.4)] + [(x, -1.05, .5, .55, -2.5, y) for x in (-15.3, -7.6, 7.6, 15.3)]; b.light(f, 16.5, y - .7, -2.6, COOL, 17, 16, 1); b.light(f, 5, y - .7, -2.4, COOL, 11, 14, 1); b.light(f, 28, y - .7, -2.4, COOL, 11, 14, 1); return b
def flat5(lod): # two wings of flats with an open lift and stair hall between them
    b = B(lod, 37, 13, 59); f = b.f; H, fh = 3.8, 2.95; s = TI((.90, .84, .76)); s2 = TI((.62, .46, .38)); w = AP(12, (.64, .60, .54)); N = (12, 9); b.h = H + fh * 12 + .9; b.boxes = [(-10.6, -6.5, 7.9, 6.5, -2.5, H + fh * 12), (10.6, -8, 7.9, 5, -2.5, H + fh * 9), (0, -8, 2.7, 5, -2.5, H + fh * 12)]
    for i, (x0, x1, z, n) in enumerate(((-18.5, -2.7, 0, 12), (2.7, 18.5, -1.4, 9))):
        t = H + fh * n; e = b.body(rect(x0, x1, -13, z), 0, t + .9, [None] * 4, .9); q = s2 if i else s; L = 15.8
        b.fac(e[0], w, H, t, n, 4, .0, L - .001, u0=i * 6); b.wall(e[0], t, t + .9, q); b.balc(e[0], H, fh, n, .05, L - .05, 1.25, 'solid' if i == 0 else 'glass', (.90, .86, .79) if i == 0 else (.42, .50, .52), 4, mat='SIDING', par=3, clutter=.2, key=i, merge=True)
        for g in (e[1], e[3]): b.side(g, 0, t + .9, q); ([b.win(g, 6, H + j * fh + 1.0, .8, 1.2, j * 5 + i, bare=j > 1) for j in range(n)] if (g is e[3]) == (i == 0) and lod < 2 else 0); b.pipe(g, g.L - .5, 0, t)
        k = e[2]; b.wall(k, -2.5, t + .9, q); b.fac(k, AP(12, (.72, .67, .60)), H, t, n, 4, .05, L - .05, .1) if lod == 2 else b.balc(k, H, fh, n, 0.05, L - .05, 1.35, 'solid', (.80, .75, .68), 1, mat='SIDING', par=3, clutter=0, key=9 + i)
        if lod < 2: [k.quad(a, a + .9, H + j * fh, H + j * fh + 2.05, .03, 'METAL', (.20, .27, .30)) for j in range(n) for a in (1.4, 5.3, 9.2, 13.1)]; ([b.win(k, a + 1.9, H + j * fh + 1.1, 1.0, .8, j * 4 + int(a), lods=1, bare=True) for j in range(n) for a in (1.4, 5.3, 9.2, 13.1)] if lod == 0 else 0)
        b.ground(e[0], H, TI((.40, .37, .35)), [('shop', 5.4, dict(seed=2, sign=13, glow=10, awn=(.20, .32, .26))), ('shut', 3, {}), ('vend', 2.3), ('wall', 1.2, dict(meters=2)), ('gar', 3.9, dict(h=2.4))] if i == 0 else [('gar', 7, dict(h=2.4)), ('wall', 1.4, dict(vent=1)), ('shop', 5.4, dict(seed=13, sign=3, glow=12)), ('wall', 1.6, dict(poster=2))])
    x0, x1, t = -2.7, 2.7, H + fh * 12; c = F(b.m, (x0, -3), (x1, -3)); b.openstair(c, 0, 5.4, H, fh, 12, CO((.52, .50, .47)), 3.0, inner=(.50, .49, .47)); c.box(-.02, 5.42, t, t + 3.4, -6, .0, 'CONCRETE', (.52, .50, .47), 0, '' if lod < 2 else 'db'); b.ground(c, H, CO((.40, .38, .36)), [('ent', 5.4, dict(h=2.8, k=36, dep=2.4, inner=('WOOD', (.42, .29, .17), 0)))]); K = F(b.m, (x1, -13), (x0, -13)); K.quad(0, 5.4, -2.5, t, 0, 'CONCRETE', (.50, .49, .47)); b.m.poly([(x0, t, -3), (x1, t, -3), (x1, t, -13), (x0, t, -13)], 'ROOF')
    if lod == 0: b.bikes(f, 5.9, 4, .8); [b.pot(f, a, -2.2, 1.6, (.3, .28, .26)) for a in (16.3, 20.7)]
    b.light(c, 2.7, 2.5, 1.4, WARM, 11, 12); b.light(f, 2.8, 3.0, 1.4, WARM, 7, 10); b.light(f, 28, 3, 0, WARM, 7, 10); b.tank(-10, t, -8, 1.3, 2.0, square=True); b.mast(-15, t, -8, 4); b.mast(10, H + fh * 9, -8, 4); b.tank(12, H + fh * 9, -10, 1.1, 1.6); b.dish(-6, t, -10); return b
def mixed(lod): # shops in a round-cornered glass podium, tower of flats above (second street on the right)
    P = [(-14, 0), (10, 0), (14, -4), (14, -26), (-14, -26)]; b = B(lod, 28, 26, 60, P); f, c, r = b.E[:3]; H, y = 5.0, 13.4; s = CO((.50, .50, .50)); b.h = 84; b.boxes = [(0, -13, 14, 13, -2.5, y + 1), (0, -14, 10, 9, y, 84)]; b.body(P, 0, y + 1, [None] * 5, 1); b.party(b.l, H, y + 1, 2, 4.2, s, [(8, 11, 1)] if lod < 2 else [], [(4, 0)], win=OF(2, (.4, .4, .4))); b.back(H, y + 1, 2, 4.2, s, 5 if lod < 2 else 2, win=OF(2, (.4, .4, .4)), ac=.5, duct=6); u = 0
    k = ('STONE', 1, (.30, .30, .31)); b.ground(f, H, k, [('shop', 8.1, dict(seed=24, band=(.16, .15, .15), sign=7 if lod < 2 else None, glow=14)), ('ent', 5, dict(h=3.4, dep=2.2, k=37)), ('shop', 8.1, dict(seed=17, band=(.16, .15, .15), sign=1 if lod < 2 else None, glow=14)), ('wall', 1.6)]); b.ground(c, H, k, [('ent', 5.6, dict(h=3.8, dep=1.6, warm=False, k=38, plate=False, post=False))]); b.ground(r, H, k, [('shop', 8.1, dict(seed=12, band=(.16, .15, .15), sign=13 if lod < 2 else None, glow=14)), ('gar', 5.5, dict(h=2.7)), ('wall', 4, dict(vent=1)), ('door', 2)])
    for g in (f, c, r):
        nb = round(g.L / 1.5); b.fac(g, CU(0, 60, 1, (.92, .95, .97)), H, y, 2, nb, u0=u); u += nb; b.wall(g, y, y + 1, s)
        if lod < 2: g.box(-.1, g.L + .1, H - .3, H + .15, -.1, 1.1, 'METAL', (.72, .72, .70), 0, ''); g.box(-.1, g.L + .1, y - .15, y + 1.02, -.1, .4, 'METAL', (.72, .72, .70), 0, ''); [g.box(a * g.L / nb * 2 - .04, a * g.L / nb * 2 + .04, H, y, 0, .22, 'METAL', (.6, .62, .64), 0, 'bud') for a in range(nb // 2 + 1)]
    Q = rect(-10, 10, -23, -5); E = b.frames(Q); fh, n = 3.0, 22; T = y + 3.4 + n * fh; b.body(rect(-9, 9, -22, -6), y, y + 3.4, [CO((.34, .34, .35))] * 4, 0, low=y) if lod < 2 else [b.wall(g, y, y + 3.4, CO((.34, .34, .35))) for g in E[:2] + E[3:]]; w = AP(4, (.58, .59, .60)); m = b.m; m.poly([(x, y + 3.4, z) for x, z in Q][::-1], 'CONCRETE', (.55, .55, .54)); tt = RE((.78, .79, .80)); q0 = y + 3.4; T2 = T if lod < 2 else T + 1.2
    for i, g in enumerate(E):
        if lod == 2 and i: b.fac(g, w, q0, T2, n, round(g.L / 2.8), u0=i * 7); continue
        e = 0 if lod < 2 else 1.4; w0 = w if lod < 2 else AP(4, (.60, .64, .67)); b.fac(g, w0, q0, T2, n, 2, 0, 5.6, e, u0=i * 7); b.wall(g, q0, T2, tt, 5.6, g.L - 5.6); b.fac(g, w0, q0, T2, n, 2, g.L - 5.6, g.L, e, u0=i * 7 + 3); b.wall(g, T2, T + 1.2, tt)
        lod < 2 and g.quad(g.L / 2 - 1.3, g.L / 2 + 1.3, q0 + .4, T - .4, .03, 'APARTMENT', (.40, .41, .43), 12, [(3.915 * 9, 4.4), (3.915 * 10, 4.4), (3.915 * 10, 4.4 + 3.5 * n), (3.915 * 9, 4.4 + 3.5 * n)])
        for a in (0, g.L - 5.6): # curved in and out by floors: every fourth balcony row is deeper
            for j in range(n):
                yy = q0 + j * fh; d = 1.7 if (j // 4 + i + (a > 0)) % 2 else 1.2
                if lod < 2: g.box(a, a + 5.6, yy - .16, yy + (.02 if lod == 0 else 1.05), 0, d, 'CONCRETE' if lod == 0 else 'METAL', (.72, .73, .73) if lod == 0 else (.56, .63, .67), 0, 'b' if lod == 0 else 'budlr' if i == 2 else 'budr' if a == 0 else 'budl'); (g.box(a + .02, a + 5.58, yy + .06, yy + 1.05, d - .06, d - .02, 'METAL', (.50, .60, .65), 0, 'd') if lod == 0 else 0)
                elif i == 0 and j == 0: q = g.facs[a > 0]; g.cheek(q[0], q0, T, 0, 1.4, 'METAL', (.56, .63, .67), right=False); g.cheek(q[1], q0, T, 0, 1.4, 'METAL', (.56, .63, .67))
    m.poly([(x, T + 1.2 if lod == 2 else T, z) for x, z in Q], 'ROOF'); b.rb(0, T, -14, 12, 5, 9, 'CONCRETE', (.42, .42, .43), skip='d' if lod < 2 else 'db'); b.mast(3, T + 5, -14, 6, True); b.mast(-3, T + 5, -14, 6, True); lod < 2 and b.vrf(11.8, y, -14, 2)
    if lod == 0: rr = b.rnd(4); [b.bush(f, .8 + i * .9, y + .7, -.7, .9, rr) for i in range(26)]; [g.box(g.L * (i + .5) / 6 - .15, g.L * (i + .5) / 6 + .15, H - .33, H - .301, .4, .7, 'EMISSIVE', WARM, 60, 'u') for g in (f, r) for i in range(6)]
    b.light(f, 5, 4, 1.4, WARM, 12, 13, 1); b.light(f, 15, 4, 1.4, WARM, 13, 13, 1); b.light(c, 2.8, 4, 1.4, COOL, 13, 13, 1); b.light(r, 4, 4, 1.4, WARM, 12, 13, 1); return b

# ------------------------------------------------------------ the list
def add(name, fn, kind, tags):
    if ONLY and not any(name.startswith(o) for o in ONLY): return
    b = fn(0); b.lights = sorted(b.lights, key=lambda q: -sum(q[3:6]))[:4]; model(name, lambda lod: fn(lod).m, kind, hx=b.W / 2, hz=b.D / 2, h=b.h, far=(70, 380, 5000), boxes=b.boxes, lights=b.lights, tags=tags)
    n = [len(o[2]) // 3 for o in A.OUT[-3:]]; print('BUDGET' if n[0] > 9000 or n[1] > 1500 or n[2] > 80 else 'fits', name, '%.1f x %.1f x %.1f' % (b.W, b.D, b.h), n, tags)
for name, fn, kind, tags in (
    ('mdpenstack', pen1, 'mid', 'neon,shop'), ('mdpenbars', pen2, 'mid', 'neon,fun'), ('mdpenglass', pen3, 'mid', 'calm,office'), ('mdpendental', pen4, 'mid', 'calm,public'), ('mdpenhouse', pen5, 'mid', 'calm,flat'), ('mdpenshop', pen6, 'low', 'calm,flat'), ('mdpenkaraoke', pen7, 'mid', 'neon,fun'), ('mdpenparking', pen8, 'mid', 'calm,public'), ('mdpencyber', pen9, 'mid', 'neon,flat'), ('mdpenbrick', pen10, 'mid', 'calm,shop'), ('mdpenlouvre', pen11, 'mid', 'calm,shop'), ('mdpencapsule', pen12, 'mid', 'calm,hotel'), ('mdpentenement', pen13, 'mid', 'neon,flat'),
    ('mdhotelbiz', biz1, 'mid', 'calm,hotel'), ('mdhotelroof', biz2, 'mid', 'neon,hotel'), ('mdhotellove', love, 'mid', 'neon,hotel'), ('mdflatgallery', flat1, 'mid', 'calm,flat'), ('mdflattower', flat2, 'mid', 'calm,flat'), ('mdflatold', flat3, 'mid', 'neon,flat'), ('mdflatstep', flat4, 'mid', 'calm,flat'), ('mdofficeribbon', off1, 'mid', 'calm,office'), ('mdofficefins', off2, 'mid', 'calm,office,corner'), ('mdofficecorner', off3, 'mid', 'calm,office,corner'), ('mdarcade', arcade, 'mid', 'neon,fun'), ('mdcinema', cinema, 'mid', 'neon,fun'), ('mdizakaya', izak, 'low', 'neon,shop'), ('mdkonbini', konb, 'low', 'calm,flat'), ('mdfire', fire, 'low', 'calm,public'), ('mdclinic', clinic, 'low', 'calm,public'), ('mdboutique', bout, 'low', 'calm,shop,corner'), ('mdsite', site, 'mid', 'calm,office'), ('mdretro', retro, 'mid', 'neon,flat'), ('mdcornersigns', corner, 'mid', 'neon,shop,corner'), ('mdbank', brick, 'low', 'calm,office,corner'),
    ('mddepart', dept, 'mid', 'neon,shop'), ('mddanchi', danchi, 'mid', 'calm,flat'), ('mdhotelgrand', lux, 'mid', 'calm,hotel'), ('mdcarpark', carpark, 'mid', 'calm,public'), ('mdpachinko', pachi, 'low', 'neon,fun'), ('mdschool', school, 'low', 'calm,public'), ('mdmarket', market, 'low', 'calm,shop'), ('mdofficegrid', offl, 'mid', 'calm,office'), ('mdward', ward, 'mid', 'calm,public'), ('mdflatwings', flat5, 'mid', 'calm,flat'), ('mdmixed', mixed, 'mid', 'calm,flat,corner')): add(name, fn, kind, tags)
done()
