# Houses of four districts, each with one architecture and one palette, and what stands on their plots. Names: ho + jp old Japan, br brick quarter, vi coast villas, fa farms. Rules: docs/assets.md
# Every base house is a function of its options; the letters a-f are the same house with other options: mirrored, other roof, annex, windows, plinth, shade. Place them with a near-white colour: SIDING 5 (brick, slate, shingles) takes the wall tint.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
_o, kit.ONLY, kit.done = kit.ONLY, ['-'], lambda: None # timber, roofs and walls are the parts of trad.py and suburb.py; their own models are not built here
import trad as T, suburb as S
kit.ONLY = _o
from trad import fr, bx, qd, sweep, lathe, lin, board, body, boards, post, beam, timber, slats, lattice, paper, bays, cage, skirt, railing, deck, firewood, lantern, stonelamp, ridge, DK, BR, OLD, LT, T1, T2, SOOT, STRAW
from suburb import H, F, fit
from types import SimpleNamespace
from math import sin, cos, pi, hypot
WHITE, IRON, STONEC, LEAD = (1, 1, 1), (.022, .022, .024), (.66, .60, .50), (.20, .21, .225)
GOLD, P1 = (1, .80, .50), (10, 5.7, 2.5) # paper lantern and its light

# ------------------------------------------------------------ frame: polygon soup, mirroring, variants
class G(H):
    boxes = None
    def poly(s, pts, mat, col=WHITE, par=0, *a, **k): # the paper behind bars is amber here, not white: the golden accent also has to show by day
        if mat == 'SHOJI' and col == (.90, .82, .66): col, par = (.82, .66, .42), min(255, round(par * 2.4))
        super().poly(pts, mat, col, par, *a, **k)
    def add(s, o, off=(0, 0, 0), rot=0, sc=1):
        if not hasattr(o, 'tag'): o.tag = [(i, 1.0) for i in range(len(o.f))]; o.n = len(o.f)
        super().add(o, off, rot, sc)
def flip(m): # left and right change places; a window keeps its uv running from its own lower left corner, or the room behind it would turn inside out
    for v in m.v: v.x = -v.x
    def g(f):
        uv = f[3] and list(f[3])
        if uv and f[1] & 255 == MAT['HOUSEWIN']: t = max(u[0] for u in uv) + min(u[0] for u in uv); uv = [(t - u[0], u[1]) for u in uv]
        return (f[0][::-1], f[1], f[2], uv and uv[::-1], f[4])
    m.f = [g(f) for f in m.f]; m.lights = [(-l[0],) + tuple(l[1:9]) + ((-l[9],) + tuple(l[10:]) if len(l) > 9 else ()) for l in m.lights]; m.boxes = m.boxes and [(-b[0],) + tuple(b[1:]) for b in m.boxes]; return m
def put(name, make, kind, tags, o=None, lim=(5600, 1150, 60), lods=3, centre=False, breaks=0, far=(50, 240, 4000), weight=1.0, bevel=0):
    """make(m, o) fills m and sets m.hx, m.hz (and m.boxes); every level is cut to its limit by dropping the least visible parts."""
    if ONLY and not any(name.startswith(q) for q in ONLY): return
    o = o or SimpleNamespace(mir=0)
    def lev(l): m = G(l); make(m, o); return fit(flip(m) if o.mir else m, lim[l])
    near = lev(0); big = [near.v[i].y for f in near.f for i in f[0] if (near.v[f[0][1]] - near.v[f[0][0]]).cross(near.v[f[0][2]] - near.v[f[0][0]]).length > (.01 if centre else .09)]; h = max(big); hx, hz = near.hx, near.hz
    model(name, lambda l: near if l == 0 else lev(l), kind, hx, hz, h, lods, far, near.boxes, near.lights[:4], centre, bevel=bevel, tags=tags, weight=weight, breaks=breaks)
    v = near.v; back, front = (-hz, hz) if centre else (-2 * hz, 0); over = (-hx - min(p.x for p in v), max(p.x for p in v) - hx, max(p.z for p in v) - front, back - min(p.z for p in v)); t = [len(q[2]) // 3 for q in A.OUT[-lods:]]
    print(f"SIZE {name:12s} {2 * hx:5.1f} x {2 * hz:4.1f} x {h:4.1f}  tris {'/'.join(map(str, t)):14s} over l r f b {' '.join('%.2f' % q for q in over)}{'  <-- TOO FAR OUT' if max(over) > 1.5 else ''}")
def family(name, make, kind, tags, base, *var, lo=2600, hi=4600): # d-f are drawn with fewer triangles than a-c
    for k, v in enumerate(var): q = {**dict(mir=0, seed=k * 7 + 3, k=k), **base, **v}; put(name + 'abcdef'[k], make, kind, tags + q.pop('tag', ''), SimpleNamespace(**q), (hi if k < 3 else lo, 850, 60))
def dye(c, k): return tuple(q * k for q in c) # one shade lighter or darker, same hue
def centred(m, x0, x1, D): m.hx, m.hz = (x1 - x0) / 2, D / 2
def eave(y, half, over, pitch, thick=.15, c=.2): run = half + over; t = over / run; return y + thick - run * pitch * ((1 - c) * t + c * t * t) # height of the edge of a roof of trad.roof
def gutter(m, x0, x1, y, z, wall, foot, at, col=IRON): # half-round gutter along x and its rain pipe, which leaves at x = at, bends back to the wall and runs down to foot
    if m.lod == 2: return
    m.cyl((x0, y, z), (x1, y - .02, z), .06, .06, 6, 'METAL', col)
    if m.lod == 0: m.tube([(at, y - .03, z), (at, y - .14, z), (at, y - .14 - (z - wall) * .7, wall + .08), (at, foot, wall + .08)], .042, 6, 'METAL', col); [m.box((at, q, wall + .04), (.055, .02, .06), 'METAL', col) for q in lin(foot + .3, y - .6 - (z - wall) * .7, 2)]

# ============================================================ 1) old Japan: white plaster, dark timber, grey-black tiles, golden light
PLA, PLB, PLC, TK, TB = (.82, .80, .74), (.80, .765, .68), (.76, .755, .72), (.062, .043, .033), (.105, .066, .045) # plaster: white, warm, cool; timber: near black, dark brown
def jwalls(m, o, x0, x1, z0, z1, h, sides='rbl', mid=0, win=(), low=None, cut=''): # plaster between dark posts over a skirting of upright boards. win: (side, metres behind the front or from the middle of the back, sill, width, height, kind)
    lod = m.lod; low = o.low if low is None else low; body(m, lod, x0, x1, z0, z1, h, 'SIDING', o.pl, 6, o.base, 1, (.62, .60, .56), sides=''.join(s for s in 'frbl' if s not in cut)); E = {'r': (x1, -z1, -z0), 'b': (z0, -x1, -x0), 'l': (x0, z0, z1), 'f': (z1, x0, x1)}
    for s in sides:
        p, a0, a1 = E[s]; P = fr(s, p); boards(m, P, a0, a1, o.base, low, .02 if lod < 2 else .05, o.tb)
        if lod < 2: timber(m, lod, P, a0, a1, low, h, max(2, round((a1 - a0) / 2.1) + 1), (low, h - .08) + ((mid,) if mid else ()), o.tb, .12, .045)
    for s, t, y, w, hh, k in win:
        p, a0, a1 = E[s]; a = a0 + t if s == 'r' else a1 - t if s == 'l' else (a0 + a1) / 2 + t; jwin(m, fr(s, p), a - w / 2, a + w / 2, y, y + hh, k, o)
def jwin(m, P, a0, a1, y0, y1, k, o): # l close bars before paper, g bars before glass, c plastered slits
    lod = m.lod; m.w = 3
    if k == 'c': cage(m, lod, P, a0, a1, y0, y1, o.pl)
    else:
        lattice(m, lod, P, a0, a1, y0, y1, .125, 11, .055, o.tb, 3, 'SHOJI' if k == 'l' else o.seed + int(a0 * 7 + y0) & 63)
        if lod < 2: [bx(m, P, a0 - .09, a1 + .09, *q, 0, .15, 'WOOD', o.tb) for q in ((y0 - .09, y0), (y1, y1 + .09))]
        if lod == 0: [bx(m, P, *q, y0, y1, 0, .14, 'WOOD', o.tb, 0, 'bud') for q in ((a0 - .08, a0), (a1, a1 + .08))]
    m.w = 1
def oriel(m, P, a0, a1, y0, y1, o, dep=.26, glow=16, n=2): # broad barred window standing out from the wall under its own cornice
    lod = m.lod; m.w = 3; Q = lambda a, y, d: P(a, y, d + dep - .10)
    if lod == 2: qd(m, P, a0, a1, y0, y1, .06, 'SHOJI', (.62, .50, .31), round(glow * 2), 'c'); m.w = 1; return
    [bx(m, P, a0 - .12, a1 + .12, *q, 0, dep + .07, 'WOOD', o.tb) for q in ((y0 - .13, y0), (y1, y1 + .12))]; [bx(m, P, *q, y0, y1, 0, dep, 'WOOD', o.tb, 0, 'bud') for q in ((a0 - .10, a0), (a1, a1 + .10))]
    lattice(m, lod, Q, a0, a1, y0, y1, .105, glow, 0, o.tb, 5); [post(m, lod, Q, a, y0, y1, .09, .10, o.tb) for a in lin(a0, a1, n)[1:-1]]; lod == 0 and [bx(m, P, a - .05, a + .05, y0 - .32, y0 - .13, 0, dep - .02, 'WOOD', o.tb) for a in lin(a0 + .15, a1 - .15, 2)]; m.w = 1
def jfront(m, o, P, x0, L, y1, foot=True): # ground floor front: bays of trad.py, 'pw' is plaster over a skirting
    a = x0; lod = m.lod
    for w, k, *v in L: k == 'pw' and boards(m, P, a, a + w, o.base, o.low, .02 if lod < 2 else .05, o.tb); k == 'pw' and beam(m, lod, P, a, a + w, o.low, .1, .05, o.tb); k == 'door' and foot and doorstep(m, o, a + w / 2, w * .62, P); a += w
    m.w = 3; bays(m, lod, P, x0, o.base, y1, L, o.tb, .14, o.seed); m.w = 1 # the lattices outlive rafters and ridges when triangles run out
def doorstep(m, o, a, w, P): n = 2 if o.base > .4 else 1; [bx(m, P, a - w, a + w, -.5, o.base * (n - k) / (n + 1) + .03, 0, .42 + .30 * k, 'STONE', (.75, .73, .68), 1, 'bd') for k in range(n)] if m.lod < 2 else None
def lamps(m, *at, r=.21, h=.52):
    for x, y, z in at: m.w = 6; lantern(m, m.lod, x, y, z, r, h, GOLD, 34, .14) if m.lod < 2 else None; m.w = 1; m.lights.append((x, y - .75, z + .45, *P1, 10, .22))
def troof(m, o, x0, x1, z0, z1, y, over=.85, side=.5, ax='x', th=None, pitch=None, lo=False, **k): return T.roof(m, m.lod, x0, x1, z0, z1, y, pitch or o.pitch, over, side, o.th if th is None else th, o.tile, ax, up=.12 if (o.th if th is None else th) else 0, wood=o.tb, raft=.46, caps='f', wall=('SIDING', o.pl, 6), rh=.42, rw=.18, lo=lo, **k)
JP = dict(pl=PLA, tb=TK, tile=T1, base=.35, low=1.15, pitch=.48, th=0, ann=0, up=2.7, bal=0)

def jp1(m, o): # town house along the street: tiled lean-to over the shop lattice, broad barred window above; annex: low wing with a boarded gate
    lod = m.lod; W, D, a = o.W, o.D, o.ann; x0 = -(W + a) / 2; x1 = x0 + W; h1 = o.base + 2.55; h2 = h1 + o.up; P = fr('f', 0); u0, u1, un = o.ori
    jwalls(m, o, x0, x1, -D, 0, h2, mid=h1 + .1, win=[('r', 2.2, h1 + .95, 1.1, 1.0, 'l'), ('l', 5.2, h1 + .95, 1.1, 1.0, 'l'), ('l', 2.6, 1.5, 1.2, .9, 'l'), ('b', -2, 1.3, 1.6, 1.1, 'g'), ('b', 1.8, h1 + .9, 1.8, 1.1, 'g')] + ([] if a else [('r', 5.4, 1.5, 1.2, .9, 'l')]))
    jfront(m, o, P, x0, o.front, h1 - .1); beam(m, lod, P, x0, x1, h1, .2, .1, o.tb); lod < 2 and timber(m, lod, P, x0, x1, h1 + .5, h2, [x0 + .07, x0 + u0 - .2, x0 + u1 + .2, x1 - .07], (h2 - .1,), o.tb, .14, .05)
    oriel(m, P, x0 + u0, x0 + u1, h1 + .92, h2 - .42, o, n=un)
    for s0, w, k in o.sm: jwin(m, P, x0 + s0, x0 + s0 + w, h1 + 1.05, h2 - .55, k, o)
    skirt(m, lod, x0, x1, -D, 0, h1 + .56, 1.12, .47, 'f', o.tile, wood=o.tb, raft=.46); troof(m, o, x0, x1, -D, 0, h2); y = eave(h2, D / 2, .85, o.pitch); gutter(m, x0 - .4, x1 + .4, y - .06, .92, 0, h1 + .62, x1 - .1); gutter(m, x0, x1, h1 + .02, 1.18, 0, .1, x1 - .1)
    if o.bal: railing(m, lod, P, x0 + u0 - .2, x0 + u1 + .2, h1 + .62, .55, .62, o.tb, .16)
    if a: jwalls(m, o, x1, x1 + a, -D + 2, -1.0, 2.75, 'rb', win=[('r', 2.4, 1.4, 1.0, .8, 'l')], cut='l'); Q = fr('f', -1.0); bays(m, lod, Q, x1, .06, 2.45, [(a, 'amado', o.tb)], o.tb); beam(m, lod, Q, x1, x1 + a, 2.55, .2, .08, o.tb); troof(m, o, x1 + .02, x1 + a, -D + 2, -1.0, 2.75, .8, .4, th=0, pitch=.42, lo=True)
    d = x0; at = [(d := d + q[0]) - q[0] * .5 for q in o.front]; q = [k for k, b in enumerate(o.front) if b[1] == 'door'][0]; e = at[q] + o.front[q][0] / 2 * (1 if q < len(at) - 1 else -1); lamps(m, (e, h1 - .18, .72)); centred(m, x0, x1 + a, D)
    m.boxes = [((x0 + x1) / 2, -D / 2, W / 2, D / 2, -2.5, h2 + 1)] + ([(x1 + a / 2, -D / 2 - .5 + .0, a / 2, D / 2 - 1.5, -2.5, 3)] if a else [])
family('hojp1', jp1, 'trad', 'jp', dict(JP, W=8.2, D=8.4, front=[(3.7, 'koshi', 17), (2.0, 'door', 20), (2.5, 'pw')], ori=(.45, 4.6, 2), sm=[(5.6, 1.7, 'c')]),
    dict(), dict(mir=1, ann=2.7, tile=T2, tb=TB, pl=PLB, front=[(2.1, 'pw'), (2.0, 'door', 20), (4.1, 'koshi', 17)], ori=(3.6, 7.6, 2), sm=[(.7, 1.5, 'l')], base=.5, tag=',large'),
    dict(W=7.2, pitch=.56, front=[(1.9, 'door', 20), (5.3, 'koshi', 15)], ori=(1.0, 6.2, 3), sm=[], up=2.5, pl=PLC, tag=',small'), dict(mir=1, th=.42, D=9.0, tb=TB, front=[(2.2, 'pw'), (3.6, 'koshi', 17), (2.4, 'door', 20)], ori=(.6, 3.4, 2), sm=[(4.7, 2.6, 'l')], base=.45),
    dict(ann=3.0, up=2.2, pitch=.44, tile=T2, front=[(2.0, 'door', 20), (3.2, 'lat', 16), (3.0, 'pw')], ori=(4.6, 7.6, 2), sm=[(.8, 2.6, 'c')], pl=PLB, tag=',large'), dict(W=7.8, bal=1, up=2.9, front=[(4.0, 'lat', 16), (1.9, 'door', 20), (1.9, 'pw')], ori=(1.2, 6.6, 3), sm=[], tb=TB), lo=3400, hi=5000)

def jp2(m, o): # gable to the street: timber frame in the gable, barred window or gallery above a tiled lean-to; annex: lean-to along the side
    lod = m.lod; W, D, a = o.W, o.D, o.ann; x0 = -(W + a) / 2; x1 = x0 + W; c = (x0 + x1) / 2; h1 = o.base + 2.55; h2 = h1 + o.up; P = fr('f', 0); u = o.ow / 2
    jwalls(m, o, x0, x1, -D, 0, h2, mid=h1 + .1, win=[('r', 2.4, h1 + .8, 1.3, 1.0, 'l'), ('r', 6.4, h1 + .8, 1.3, 1.0, 'l'), ('l', 3.2, h1 + .8, 1.3, 1.0, 'l'), ('l', 3.0, 1.4, 1.3, .9, 'l'), ('l', 7.0, 1.4, 1.0, .9, 'g'), ('b', -1.4, 1.3, 1.5, 1.1, 'g'), ('b', 1.2, h1 + .9, 1.6, 1.1, 'g')] + ([] if a else [('r', 3.2, 1.4, 1.3, .9, 'l')]))
    jfront(m, o, P, x0, o.front, h1 - .1); beam(m, lod, P, x0, x1, h1, .2, .1, o.tb); lod < 2 and timber(m, lod, P, x0, x1, h1 + .5, h2, [x0 + .07, c - u - .22, c + u + .22, x1 - .07], (), o.tb, .14, .05); beam(m, lod, P, x0, x1, h2 - .06, .22, .09, o.tb)
    if o.bal: paper(m, lod, P, c - u, c + u, h1 + .72, h2 - .45, round(o.ow / .85), 34, .3, .02, o.tb, (.80, .64, .40)); railing(m, lod, P, c - u - .3, c + u + .3, h1 + .66, .72, .70, o.tb, .14)
    else: oriel(m, P, c - u, c + u, h1 + .92, h2 - .42, o, n=o.on)
    skirt(m, lod, x0, x1, -D, 0, h1 + .56, 1.12, .47, 'f', o.tile, wood=o.tb, raft=.46); top, gy, _ = troof(m, o, x0, x1, -D, 0, h2, .75, .8, 'z')
    if lod < 2 and not o.th: H_ = W / 2 * o.pitch; [post(m, lod, P, c + q * W / 4, h2, h2 + H_ * (1 - abs(q) / 2) - .12, .13, .05, o.tb) for q in (-1, 0, 1)]; beam(m, lod, P, c - W / 4 - .2, c + W / 4 + .2, h2 + H_ * .46, .12, .07, o.tb)
    gutter(m, x0, x1, h1 + .02, 1.18, 0, .1, x1 - .1)
    if a: jwalls(m, o, x1, x1 + a, -D + 1.2, -1.6, 2.5, 'rfb', win=[('f', 0, 1.35, a * .45, .8, 'l')] if a < 2.4 else [], cut='l'); a >= 2.4 and bays(m, lod, fr('f', -1.6), x1, .06, 2.3, [(a, 'amado', o.tb)], o.tb); Q = T.Slope(fr('r', x1 + a + .5), a + .5, 2.5, .95, lambda t: 1.3, lambda t: D - .9, 0); Q.sheet(m, [0, 1], [0, 1], 'KAWARA', o.tile, 1); lod < 2 and Q.eave(m, lod, [0, 1], 'KAWARA', o.tile, .14, o.tb, 1, .6, False, under=.5); [m.poly([(x1 + a, 2.45, z), (x1, 2.45, z), (x1, 3.38, z)][::k], 'SIDING', o.pl, 6) for z, k in ((-1.6, 1), (-D + 1.2, -1))]
    e = x0; q = [k for k, b in enumerate(o.front) if b[1] == 'door'][0]; e += sum(b[0] for b in o.front[:q + (q < len(o.front) - 1)]); lamps(m, (e, h1 - .18, .72)); centred(m, x0, x1 + a, D); m.boxes = [(c, -D / 2, W / 2, D / 2, -2.5, h2 + 1)] + ([(x1 + a / 2, -D / 2 - .2, a / 2, D / 2 - 1.4, -2.5, 2.9)] if a else [])
family('hojp2', jp2, 'trad', 'jp', dict(JP, W=6.6, D=9.6, front=[(3.0, 'koshi', 17), (1.9, 'door', 20), (1.7, 'pw')], ow=3.6, on=2, tile=T2, tag=',small'),
    dict(), dict(mir=1, bal=1, up=2.9, tb=TB, pl=PLB, pitch=.54, front=[(1.9, 'door', 20), (4.7, 'koshi', 15)]), dict(ann=2.0, th=.5, W=7.0, tile=T1, front=[(2.0, 'pw'), (1.9, 'door', 20), (3.1, 'koshi', 17)], ow=4.2, on=3, tag=''),
    dict(mir=1, ann=2.8, pl=PLC, base=.5, ow=2.8, tag='', D=9.0), dict(W=6.0, up=2.35, pitch=.60, pl=PLB, front=[(4.0, 'lat', 16), (2.0, 'door', 20)], ow=3.0), dict(mir=1, th=.42, bal=1, up=2.8, W=7.2, tb=TB, tile=T1, front=[(1.5, 'pw'), (2.0, 'door', 20), (3.7, 'koshi', 17)], ow=4.4, tag=''), lo=3400, hi=5000)

def jp3(m, o): # one storey under a wide hipped roof with gables, entrance hall with its own gable, veranda with paper screens
    lod = m.lod; W, D, a, e = o.W, o.D, o.ann, 1.5; x0 = -(W + a) / 2; x1 = x0 + W; h = o.base + 2.75; z = -e; P = fr('f', z); w = o.pw; p0 = x0 + o.px; p1 = p0 + w
    jwalls(m, o, x0, x1, z - D, z, h, mid=2.55, win=[('r', 2.0, 1.3, 1.5, 1.0, 'l'), ('r', 5.4, 1.3, 1.1, 1.0, 'l'), ('l', 2.0, 1.3, 1.5, 1.0, 'l'), ('l', 5.2, 1.3, 1.3, 1.0, 'g'), ('b', -2.6, 1.1, 1.9, 1.2, 'g'), ('b', 2.4, 1.1, 1.9, 1.2, 'g')][1 if a else 0:])
    for b0, L in ((x0, o.lf), (p1, o.rt)):
        if not L: continue
        b1 = b0 + sum(q[0] for q in L); bays(m, lod, P, b0, o.base + .05, h - .35, L, o.tb, .14, o.seed); beam(m, lod, P, b0, b1, h - .28, .18, .09, o.tb)
        if any(q[1] in ('shoji', 'glass') for q in L): deck(m, lod, P, b0 + .05, b1 - .05, o.base + .05, 1.05, (.17, .115, .08))
        for q in L: q[1] == 'pw' and (boards(m, P, b0, b0 + q[0], o.base, o.low, .02 if lod < 2 else .05, o.tb), beam(m, lod, P, b0, b0 + q[0], o.low, .1, .05, o.tb)); b0 += q[0]
    troof(m, o, x0, x1, z - D, z, h, 1.15, th=o.th, double=False)
    Q = fr('f', 0); hp = 2.6 + o.base - .1; jwalls(m, o, p0, p1, z - .2, 0, hp, 'rl', cut='b', low=o.base + .8); jfront(m, o, Q, p0, [(w * .2, 'pw'), (w * .6, 'door', 20), (w * .2, 'pw')] if w > 2.8 else [(w, 'door', 20)], hp - .12); beam(m, lod, Q, p0, p1, hp - .04, .2, .09, o.tb); troof(m, o, p0, p1, z - 2.6, 0, hp, .55, .75, 'z', 0, .56, lo=True); lod < 2 and post(m, lod, Q, (p0 + p1) / 2, hp, hp + w * .28 - .1, .14, .05, o.tb)
    lamps(m, (p0 + .35, hp - .25, .55), (p1 - .35, hp - .25, .55)); m.lights = m.lights[:1]
    if a: jwalls(m, o, x1, x1 + a, z - D + 1, z - .9, 2.5, 'rfb', win=[('f', 0, 1.2, a * .5, 1.0, 'l'), ('r', 2.5, 1.3, 1.2, .9, 'l')], cut='l'); troof(m, o, x1 + .02, x1 + a, z - D + 1, z - .9, 2.5, .7, .45, th=0, pitch=.42, lo=True)
    centred(m, x0, x1 + a, D + e); m.boxes = [((x0 + x1) / 2, z - D / 2, W / 2, D / 2, -2.5, h + 1), ((p0 + p1) / 2, z / 2, w / 2, e / 2, -2.5, 3)] + ([(x1 + a / 2, z - D / 2 - .05, a / 2, D / 2 - .95, -2.5, 3)] if a else [])
sh = lambda w: (w, 'shoji', 34)
family('hojp3', jp3, 'trad', 'jp', dict(JP, W=11, D=7.4, base=.5, low=1.25, pitch=.52, th=.5, pw=3.0, px=1.7, lf=[(1.7, 'pw')], rt=[sh(3.2), sh(3.1)]),
    dict(), dict(mir=1, W=9.6, th=0, pitch=.58, tile=T2, lf=[(1.4, 'pw')], px=1.4, rt=[sh(3.6), (1.6, 'pw')], tag=',small'), dict(ann=3.2, tb=TB, pl=PLB, px=6.4, lf=[(2.4, 'glass'), sh(4.0)], rt=[(1.6, 'pw')], tag=',large'),
    dict(mir=1, W=12, D=8, px=4.5, lf=[(4.5, 'lat', 16)], rt=[sh(4.5)], pitch=.48, pl=PLC, tag=',large'), dict(W=9.2, px=0, pw=2.2, lf=[], rt=[(3.4, 'glass'), (3.6, 'koshi', 15)], tile=T2, base=.35, tb=TB, tag=',small'), dict(mir=1, th=1, W=10.4, px=1.5, lf=[(1.5, 'pw')], rt=[(2.9, 'lat', 16), sh(3.0)], ann=2.4, tag=',large'), lo=3400, hi=5000)

def jp4(m, o): # corner roofs: main house with a tiled lean-to around two sides, beside it a white storehouse with plastered slits
    lod = m.lod; W, D, a, A_ = o.W, o.D, o.ann, o.ka; x0 = -(W + a) / 2; x1 = x0 + W; h1 = o.base + 2.6; h2 = h1 + o.up; P = fr('f', 0); u0, u1, un = o.ori; e = x1 + a; hk = o.hk; zk = -o.zk
    jwalls(m, o, x0, x1, -D, 0, h2, mid=h1 + .1, win=[('l', 2.2, h1 + .9, 1.5, 1.05, 'l'), ('l', 5.6, h1 + .9, 1.1, 1.05, 'l'), ('l', 2.4, 1.35, 1.8, 1.0, 'l'), ('l', 5.6, 1.35, 1.1, 1.0, 'l'), ('b', -1.5, 1.2, 1.7, 1.2, 'g'), ('b', 1.2, h1 + .9, 1.7, 1.1, 'g'), ('r', 2.4, h1 + .9, 1.2, 1.05, 'l')][:7 if hk < h1 + .5 else 6])
    jfront(m, o, P, x0, o.front, h1 - .1); beam(m, lod, P, x0, x1, h1, .2, .1, o.tb); lod < 2 and timber(m, lod, P, x0, x1, h1 + .5, h2, [x0 + .07, x0 + u0 - .22, x0 + u1 + .22, x1 - .07], (h2 - .1,), o.tb, .14, .05); oriel(m, P, x0 + u0, x0 + u1, h1 + .92, h2 - .42, o, n=un)
    skirt(m, lod, x0, x1, -D, 0, h1 + .56, 1.0, .44, 'lf', o.tile, wood=o.tb, raft=.5); troof(m, o, x0, x1, -D, 0, h2, .8, .5, o.ax)
    k = SimpleNamespace(**{**vars(o), 'low': o.kl}); jwalls(m, k, x1, e, -D + 1, zk, hk, 'fr' if o.ax != 'k' else 'r', cut='l', low=o.kl, win=[('r', 2.2, hk - 1.5, 1.2, .8, 'c'), ('r', 5, hk - 1.5, 1.2, .8, 'c')]) if A_ == 't' else body(m, lod, x1, e, -D + 1, zk, hk, 'SIDING', o.pl, 6, o.base, 1, (.62, .60, .56), 'frb'); K = fr('f', zk); c = (x1 + e) / 2
    if A_ != 't': [boards(m, fr(s, q), a0, a1, o.base, o.kl, .02 if lod < 2 else .05, o.tb) for s, q, a0, a1 in (('f', zk, x1, e), ('r', e, -zk, D - 1), ('b', -D + 1, -e, -x1))]; [jwin(m, fr('r', e), t - .6, t + .6, hk - 1.5, hk - .75, 'c', o) for t in (-zk + 2, -zk + 4.6)]
    jwin(m, K, c - a * .24, c + a * .24, hk - 1.5, hk - .7, 'c', o); lod < 2 and beam(m, lod, K, x1, e, hk - .3, .12, .06, o.tb if A_ == 't' else o.pl); troof(m, o, x1 + .02, e, -D + 1, zk, hk, .65, .55, o.kx, th=0, pitch=.50, lo=True)
    if o.kd: bays(m, lod, K, c - .95, o.base, 2.2, [(1.9, 'amado', o.tb)], o.tb)
    q = [i for i, b in enumerate(o.front) if b[1] == 'door'][0]; lamps(m, (x0 + sum(b[0] for b in o.front[:q + (q < len(o.front) - 1)]), h1 - .18, .68)); centred(m, x0, e, D); m.boxes = [((x0 + x1) / 2, -D / 2, W / 2, D / 2, -2.5, h2 + 1), (c, (zk - D + 1) / 2, a / 2, (D - 1 + zk) / 2, -2.5, hk + .6)]
family('hojp4', jp4, 'trad', 'jp', dict(JP, W=6.8, D=8.6, th=.45, ann=4.0, ka='k', hk=4.6, zk=.5, kl=1.3, kx='z', kd=0, ax='x', front=[(2.9, 'koshi', 17), (1.9, 'door', 20), (2.0, 'pw')], ori=(1.0, 4.8, 2), tag=',large'),
    dict(), dict(mir=1, kx='x', hk=3.9, zk=1.2, kd=1, tile=T2, th=0, pitch=.54, ori=(3.0, 6.2, 2)), dict(ax='z', ann=3.4, hk=5.2, pl=PLB, tb=TB, W=6.4, front=[(1.8, 'door', 20), (4.6, 'koshi', 15)], ori=(1.4, 5.0, 2)),
    dict(mir=1, ka='t', hk=3.1, ann=4.6, kx='x', zk=.9, tile=T2, front=[(2.1, 'pw'), (2.0, 'door', 20), (2.7, 'lat', 16)]), dict(ann=3.6, kd=1, hk=4.2, pl=PLC, base=.5, up=2.4, ori=(2.6, 6.0, 2)), dict(mir=1, th=1, ax='x', kx='z', hk=4.9, kl=2.0, tb=TB, D=8, ori=(.8, 5.6, 3)), lo=3400, hi=5000)

# ============================================================ walls with real openings for the two western styles, and shared roof parts
def pane(f, a0, a1, y0, y1, d, seed): w = max(.3, min(3.1, round(a1 - a0, 1))); h = round(y1 - y0, 1); f.quad(a0, a1, y0, y1, d, 'HOUSEWIN', WHITE, housewin(round(2 * w, 1), h, seed & 63), [(0, 0), (w, 0), (w, h), (0, h)]) # half of a double window: the shader's middle bar falls outside
class W(F): # styles: W white sash under a stone lintel, w the same without one, C dark metal glazing, K dark timber casement; digits: panes side by side (C); D front door, G garage door, N empty
    def win(s, a, y, w, h, sty='', fr=None, rec=.10, back=None):
        m = s.m; lod = m.lod; a0, a1, y1 = a - w / 2, a + w / 2, y + h; sd = int(abs(a * 13.7 + y * 7.3 + s.pos * 5.1 + ord(s.side))) + getattr(m, 'seed', 0) * 11; z = -rec if lod == 0 else .045; m.w = 3
        if sty == 'N': m.w = 1; return
        if sty[0] in 'DG': (frontdoor if sty[0] == 'D' else garage)(s, a0, a1, y, y1, z, sty); m.w = 1; return
        if lod == 2: s.quad(a0, a1, y, y1, .04, 'HOUSEWIN', WHITE, housewin(min(6.2, round(w, 1)), round(h, 1), sd & 63), 1); m.w = 1; return
        c = {'C': FRAME, 'K': BR}.get(sty[0], SASH); mat = 'METAL' if sty[0] == 'C' else 'WOOD'; n = int(sty[1:] or 1); t = .05 if sty[0] == 'C' else .06
        for k in range(n): pane(s, a0 + w * k / n, a0 + w * (k + 1) / n, y, y1, z, sd + (k if n < 3 else 0))
        if sty[0] == 'C' and n > 1 and h > 1: [s.quad(p, p + q, y + .02, y1 - .03, z + .008, 'SIDING', (.50, .45, .37), 6) for q in ((.42, .34, .26)[sd % 3],) for p in ((a0 + t, a1 - t - q) if sd % 5 else (a0 + t,))] # drawn curtains
        E = [(a0, a0 + t, y, y1), (a1 - t, a1, y, y1), (a0 + t, a1 - t, y1 - t, y1), (a0 + t, a1 - t, y, y + t)] + [(a0 + w * k / n - t / 2, a0 + w * k / n + t / 2, y + t, y1 - t) for k in range(1, n)]
        if sty[0] in 'Ww': ym = y + h * .5; E += [(a0 + t, a1 - t, ym - .025, ym + .025)]; g = max(1, round(w / .36)); E += [(q - .012, q + .012, p0, p1) for q in lin(a0 + t, a1 - t, g)[1:-1] for p0, p1 in ((y + t, ym - .025), (ym + .025, y1 - t))] if lod == 0 else []
        if sty[0] == 'K': g = max(2, round(w / .5)); E += [(q - .02, q + .02, y + t, y1 - t) for q in lin(a0, a1, g)[1:-1]] + [(a0 + t, a1 - t, y + h * .55, y + h * .55 + .03)]
        for p0, p1, q0, q1 in E:
            if lod: s.quad(p0, p1, q0, q1, z + .02, mat, c)
            else: s.box(p0, p1, q0, q1, z, z + (.05 if p1 - p0 > .03 or q1 - q0 > .06 else .025), mat, c, 0, 'b' if p1 - p0 > .03 else 'bud')
        if sty[0] == 'W':
            if lod: s.quad(a0 - .12, a1 + .12, y1, y1 + .22, .03, 'SIDING', STONEC, 6); s.quad(a0 - .08, a1 + .08, y - .1, y, .05, 'SIDING', STONEC, 6)
            else: s.m.mesh([s.P(*q) for q in ((a0 - .02, y1, .03), (a1 + .02, y1, .03), (a1 + .14, y1 + .23, .03), (a0 - .14, y1 + .23, .03), (a0 - .02, y1, 0), (a1 + .02, y1, 0), (a1 + .14, y1 + .23, 0), (a0 - .14, y1 + .23, 0))], [(0, 1, 2, 3), (4, 5, 1, 0), (3, 2, 6, 7), (4, 0, 3, 7), (1, 5, 6, 2)], 'SIDING', STONEC, 6, False); s.box(a - .09, a + .09, y1 - .02, y1 + .27, .03, .06, 'SIDING', STONEC, 6); s.box(a0 - .10, a1 + .10, y - .10, y, -.02, .09, 'SIDING', STONEC, 6)
        elif lod == 0: s.box(a0 - .03, a1 + .03, y - .05, y - .001, -.02, .06, mat if sty[0] != 'w' else 'SIDING', c, 6 if sty[0] == 'w' else 0)
        m.w = 1
class Pl(W): # the same wall standing on any line from p0 to p1 (x, z), seen with p0 on the left
    def __init__(s, m, p0, p1): s.m, s.side, s.pos, s.z1 = m, 'f', p0[0] + p0[1], 0; d = V(p1[0] - p0[0], 0, p1[1] - p0[1]); s.L = d.length; s.u = d.normalized(); s.n = V(-s.u.z, 0, s.u.x); s.o = V(p0[0], 0, p0[1])
    def P(s, a, y, d): return s.o + s.u * a + s.n * d + V(0, y, 0)
def walls(m, x0, x1, z0, z1, y0, y1, skin, sides='fblr', cls=W, rec=.10, **w): # f and b openings by x, l and r by the depth behind z1
    if m.lod == 2 and y0 < .8: y0 = -2.5
    for c, pos in (('f', z1), ('b', z0), ('l', x0), ('r', x1)):
        if c in sides: s = cls(m, c, pos, z1); a0, a1 = sorted((s.at((x0, 0, z0)), s.at((x1, 0, z1)))); s.wall(a0, a1, y0, y1, *(*skin, 0)[:3], [(s.t(q[0]),) + tuple(q[1:]) for q in w.get(c, ())], None, rec)
def frontdoor(s, a0, a1, y, y1, z, sty): # panelled door, fanlight above it
    m = s.m; c = m.door; yt = y + 2.05 if y1 - y > 2.25 else y1; s.quad(a0, a1, y, yt, z, *(('SIDING', c, 2) if c == CEDAR else ('METAL', c)))
    if yt < y1: pane(s, a0, a1, yt + .04, y1, z, 3)
    if m.lod: return
    [s.box(p, p + .05, y, y1, z, z + .06, 'WOOD', SASH if m.door != CEDAR else FRAME, 0, 'bud') for p in (a0, a1 - .05)]; s.box(a0, a1, yt, yt + .06, z, z + .06, 'WOOD', SASH if m.door != CEDAR else FRAME); w = a1 - a0
    if m.door == CEDAR: s.box(a1 - .20, a1 - .17, y + .5, y + 1.6, z + .02, z + .06, 'GALV'); return
    [s.box(a0 + .13 + (w - .2) / 2 * i, a0 + .13 + (w - .2) / 2 * i + (w - .32) / 2, y + q0, y + q1, z, z + .022, 'METAL', tuple(q * 1.25 for q in c)) for i in (0, 1) for q0, q1 in ((.18, .78), (.95, 1.92))]; s.box(a0 + w / 2 - .11, a0 + w / 2 + .11, y + .84, y + .89, z, z + .025, 'METAL', (.62, .46, .18)); s.box(a1 - .17, a1 - .12, y + 1.0, y + 1.05, z, z + .06, 'METAL', (.62, .46, .18))
def garage(s, a0, a1, y, y1, z, sty): # sectional door
    c = CEDAR if 'c' in sty else (.16, .165, .17); s.quad(a0, a1, y, y1, z, 'SIDING' if 'c' in sty else 'METAL', c, 2 if 'c' in sty else 0)
    if m0(s): [s.box(a0, a1, q, q + .02, z, z + .012, 'METAL', tuple(k * .4 for k in c)) for q in lin(y, y1, 4)[1:-1]]; [s.box(*q, z, z + .05, 'METAL', FRAME) for q in ((a0, a0 + .06, y, y1), (a1 - .06, a1, y, y1), (a0, a1, y1 - .06, y1))]
def m0(s): return s.m.lod == 0
def shingle(m, i, su=.7, sv=.27): # turns plain tiles drawn since face i into slates or wooden shingles: running bond stretched to .33 x .25 m; the offset keeps the wall shader's dirty foot away
    for k in range(i, len(m.f)):
        f = m.f[k]
        if f[1] == MAT['KAWARA'] and f[3]: m.f[k] = (f[0], MAT['SIDING'] | 5 << 8, f[2], [(u * su, v * sv + 5) for u, v in f[3]], f[4])
def sroof(m, *a, **k): i = len(m.f); S.roof(m, *a, kind='slate', **k); shingle(m, i)
def rake(m, x0, x1, pts, lo, hi, mat, col, par=0): # beam x0..x1 wide following points (z, y) from front to back: fire walls, copings, barge boards
    q = [(z, y + hi) for z, y in pts] + [(z, y + lo) for z, y in pts[::-1]]; n = len(pts)
    for k in range(n - 1):
        for s, x in ((1, x1), (-1, x0)): m.poly([V(x, *(q[i][1], q[i][0])) for i in ((2 * n - 1 - k, 2 * n - 2 - k, k + 1, k) if s > 0 else (2 * n - 2 - k, 2 * n - 1 - k, k, k + 1))], mat, col, par)
        m.lod < 2 and m.poly([(x0, q[k][1], q[k][0]), (x1, q[k][1], q[k][0]), (x1, q[k + 1][1], q[k + 1][0]), (x0, q[k + 1][1], q[k + 1][0])], mat, col, par)
    if m.lod < 2: e = 2 * n - 1; m.poly([(x0, q[e][1], q[e][0]), (x1, q[e][1], q[e][0]), (x1, q[0][1], q[0][0]), (x0, q[0][1], q[0][0])], mat, col, par); m.poly([(x1, q[n][1], q[n][0]), (x0, q[n][1], q[n][0]), (x0, q[n - 1][1], q[n - 1][0]), (x1, q[n - 1][1], q[n - 1][0])], mat, col, par)

# ============================================================ 2) brick quarter: brown brick, white sashes, stone lintels, slate, black gutters, dark green or black doors
SASH, FRAME, CEDAR = (.78, .77, .73), (.030, .031, .034), (.33, .165, .080)
BK, BK2, BK3, GREEN, BLACK, SLATE, SLATE2, POT = (.255, .158, .115), (.225, .136, .102), (.285, .182, .132), (.016, .042, .029), (.018, .019, .021), (.120, .128, .145), (.098, .103, .116), (.46, .20, .11)
def chimney(m, x, z, y0, y1, o, w=.95, d=.50, pots=2):
    B = ('SIDING', o.bk, 5); m.w = 2; m.bx(x - w / 2, x + w / 2, y0, y1, z - d / 2, z + d / 2, *B, 'd')
    if m.lod < 2:
        [m.bx(x - w / 2 - e, x + w / 2 + e, q0, q1, z - d / 2 - e, z + d / 2 + e, 'SIDING', c, k) for e, q0, q1, c, k in ((.04, y1 - .38, y1 - .30, o.bk, 5), (.07, y1 - .16, y1, STONEC, 6))]
        for k in range(pots): q = x + (k + .5 - pots / 2) * w / pots; m.cyl((q, y1, z), (q, y1 + .42, z), .12, .10, 8 if m.lod == 0 else 5, 'SIDING', POT, 6); m.lod == 0 and m.cyl((q, y1 + .36, z), (q, y1 + .45, z), .125, .125, 8, 'SIDING', POT, 6)
        m.lod == 0 and m.bx(x - w / 2 - .03, x + w / 2 + .03, y0 - .1, y0 + .55, z - d / 2 - .03, z + d / 2 + .03, 'METAL', LEAD, 0, 'du') if o.lead else None
    m.w = 1
def bay(m, x, w, d, y0, y1, o, z=0, roof=True, floors=((.95, 1.55),)): # canted bay window: white panels, sashes, slate hood or a leaded top
    p = [(x - w / 2, z), (x - w / 2 + d * .85, z + d), (x + w / 2 - d * .85, z + d), (x + w / 2, z)]; col = SASH
    for i in range(3):
        f = Pl(m, p[i], p[i + 1]); n = 2 if i == 1 and f.L > 1.3 else 1; q = f.L / n; f.wall(0, f.L, (-2.5 if m.lod == 2 else -.5) if y0 < 1 else y0, y1, 'SIDING', col, 6, [((k + .5) * q, y0 + s, q - .16, h, 'w') for s, h in floors for k in range(n)], None, .06)
        if m.lod == 0:
            for g0, g1 in zip([.16] + [s + h + .20 for s, h in floors], [s - .14 for s, h in floors]): [f.box(k * q + .14, (k + 1) * q - .14, y0 + g0, y0 + g1, 0, .025, 'SIDING', tuple(c * .90 for c in col), 6) for k in range(n)]
            f.box(-.03, f.L + .03, y0 - .02, y0 + .08, 0, .05, 'SIDING', STONEC, 6)
    if m.lod < 2: # cornice, black gutter line, hood
        def ring(e, y): return [(x - w / 2 - e, y, z), (x - w / 2 + d * .85 - e * .5, y, z + d + e), (x + w / 2 - d * .85 + e * .5, y, z + d + e), (x + w / 2 + e, y, z)]
        A0, B0, C0 = ring(.02, y1 - .16), ring(.14, y1), ring(.14, y1 + .08)
        for i in range(3): m.poly([A0[i], A0[i + 1], B0[i + 1], B0[i]], 'SIDING', col, 6); m.poly([B0[i], B0[i + 1], C0[i + 1], C0[i]], 'METAL', BLACK)
    if roof:
        i = len(m.f); r = .62; e = .14; b = [(x - w / 2 - e, y1 + .08, z), (x - w / 2 + d * .85 - .07, y1 + .08, z + d + e), (x + w / 2 - d * .85 + .07, y1 + .08, z + d + e), (x + w / 2 + e, y1 + .08, z)]; t = [(x - w / 2 + d * .9, y1 + r, z), (x + w / 2 - d * .9, y1 + r, z)]; g = hypot(r, d + e); m.w = 3
        m.poly([b[1], b[2], t[1], t[0]], 'KAWARA', o.sl, 0, [(b[1][0], 0), (b[2][0], 0), (t[1][0], g), (t[0][0], g)]); m.poly([b[0], b[1], t[0]], 'KAWARA', o.sl, 0, [(0, 0), (1, 0), (.8, g)]); m.poly([b[2], b[3], t[1]], 'KAWARA', o.sl, 0, [(0, 0), (1, 0), (.2, g)]); shingle(m, i); m.w = 1
        if m.lod == 0: [m.cyl(p, q, .035, .035, 5, 'METAL', LEAD) for p, q in ((b[1], t[0]), (b[2], t[1]), (t[0], t[1]))]
    else: m.poly([(p[k][0], y1 + .08, p[k][1]) for k in range(4)], 'METAL', LEAD)
def porch(m, a, y, h, o, z=0): # around the front door at x = a: pil white pilasters with an entablature, gab gabled hood on brackets, box open porch on posts, arch stone surround
    f = W(m, 'f', z); w = .56; k = o.porch; c = SASH
    if m.lod < 2:
        n = max(1, round(y / .17)); D = .34; [m.bx(a - .75, a + .75, -.6 if i == 0 else y * i / n - .02, y * (i + 1) / n, z, z + D * (n - i) + .12, 'STONE', (.95, .90, .82), 1, 'db') for i in range(n)]
        if k == 'pil': [f.box(a + s * (w + .16) - .13, a + s * (w + .16) + .13, y, y + h + .04, 0, .12, 'SIDING', c, 6, 'bd') for s in (-1, 1)]; f.box(a - w - .36, a + w + .36, y + h + .04, y + h + .30, 0, .16, 'SIDING', c, 6); f.box(a - w - .45, a + w + .45, y + h + .30, y + h + .38, 0, .30, 'SIDING', c, 6)
        if k == 'arch': [f.box(a + s * (w + .11) - .11, a + s * (w + .11) + .11, y, y + h, 0, .06, 'SIDING', STONEC, 6, 'bd') for s in (-1, 1)]; f.box(a - w - .22, a + w + .22, y + h, y + h + .26, 0, .07, 'SIDING', STONEC, 6); f.box(a - .12, a + .12, y + h - .03, y + h + .33, .07, .11, 'SIDING', STONEC, 6)
        if k == 'box': [(m.bx(a + s * .72 - .06, a + s * .72 + .06, y, y + h + .06, z + .78, z + .90, 'WOOD', c, 0, 'd'), f.box(a + s * .72 - .06, a + s * .72 + .06, y, y + h + .06, 0, .06, 'WOOD', c, 0, 'bd')) for s in (-1, 1)]
    if k in ('gab', 'box'):
        d = .75 if k == 'gab' else 1.0; y2 = y + h + .06; sroof(m, a - .74, a + .74, z - .05, z + d, y2 + .14, .52, .14, col=o.sl, axis='z', infill=('SIDING', c, 6), og=.10, wood=c, soffit=c, gutter=False)
        if m.lod < 2: [m.bx(a + s * .68 - .06, a + s * .68 + .06, y2 - .02, y2 + .14, z, z + d, 'WOOD', c, 0, 'b') for s in (-1, 1)]; m.bx(a - .74, a + .74, y2 - .02, y2 + .14, z + d - .10, z + d, 'WOOD', c); k == 'gab' and [m.tube([(a + s * .68, y2 - .75, z + .02), (a + s * .68, y2 - .40, z + .18), (a + s * .68, y2 - .04, z + d - .12)], .045, 5, 'WOOD', c) for s in (-1, 1)]
    ly = y + h - .30; s = 1 if a < 0 else -1; lx = a + s * .98
    if m.lod < 2 and k != 'pil' or m.lod == 0: m.bx(lx - .09, lx + .09, ly - .16, ly + .16, z + .06, z + .24, 'EMISSIVE', (1, .72, .42), 12); m.bx(lx - .11, lx + .11, ly + .16, ly + .21, z, z + .26, 'METAL', BLACK)
    m.lights.append((lx, ly, z + .42, 9, 5.6, 2.8, 8, .12))
def dormer(m, x, z, y, w, o, D=2.2): # white dormer window with its own small slate roof; (x, z) middle of its front, y sill height
    walls(m, x - w / 2, x + w / 2, z - D, z, y - .6, y + 1.25, ('SIDING', SASH, 6), 'flr', f=[(x, y + .05, w - .30, 1.05, 'w')], rec=.05); sroof(m, x - w / 2, x + w / 2, z - D, z, y + 1.25, .55, .14, col=o.sl, axis='z', infill=('SIDING', SASH, 6), og=.12, wood=SASH, soffit=SASH, gutter=False)
def dentil(m, x0, x1, y, z, o): # brick teeth under the eaves
    if m.lod < 2: f = W(m, 'f', z); f.box(x0, x1, y - .10, y, 0, .07, 'SIDING', STONEC, 6); m.lod == 0 and [f.box(q - .055, q + .055, y - .21, y - .10, 0, .06, 'SIDING', STONEC, 6) for q in lin(x0 + .12, x1 - .12, round((x1 - x0) / .30))]
def ivy(m, x0, x1, y1, seed, z=0): # climber on the wall around a corner of the facade
    if m.lod == 2: return
    r = random.Random(seed); n = 150 if m.lod == 0 else 34; g = 1 if m.lod == 0 else 1.9
    for k in range(n): t = r.random(); y = y1 * t ** .8 + .1; w = (1 - t * .62) * (x1 - x0); x = x0 + r.random() * w if x0 < 0 else x1 - r.random() * w; s = r.uniform(.12, .20) * g; a = r.uniform(-.8, .8); c = r.uniform(.7, 1.15); u, v = V(cos(a), sin(a), r.uniform(.1, .4)) * s, V(-sin(a), cos(a), r.uniform(-.3, .2)) * s; q = V(x, y, z + r.uniform(.05, .14)); m.poly([q - u - v * .5, q + u * .8 - v * .7, q + u * .6 + v, q - u * .7 + v * .8], 'LEAF', (.20 * c, .27 * c, .13 * c))
BRK = dict(bk=BK, sl=SLATE, door=GREEN, base=.51, up=2.85, pitch=.72, porch='pil', lead=1, bay=1, dorm=0, ivy=0)
def terr(m, o, end): # house in a row: party walls flush at +-hx, each carries half of the raised fire wall, so neighbours of any height join; end: the right side is free
    L = m.lod; X, D = o.W / 2, o.D; B = ('SIDING', o.bk, 5); m.door = o.door; m.seed = o.seed; y1 = o.base + 2.95; y2 = y1 + o.up; s = o.ds; dx = s * (X - 1.05); bx_ = -s * (X - 1.72); wu = 1.05
    up = [(bx_, y1 + .75, 1.5 if o.bay < 2 else .1, 1.65, 'W2' if o.bay < 2 else 'N'), (dx, y1 + .75, wu, 1.65, 'W')]
    walls(m, -X, X, -D, 0, 0 if L else -2.5, y2, B, 'fblr', f=[(dx, o.base, 1.06, 2.55, 'D')] + ([] if o.bay else [(bx_, o.base + .75, 1.6, 1.75, 'W2')]) + [q for q in up if q[4] != 'N'], b=[(-s * 1.3, .5 + .75, 1.5, 1.5, 'W2'), (s * 1.5, .3, .95, 2.1, 'D'), (-1.3, y1 + .75, 1.1, 1.5, 'W'), (1.4, y1 + .75, 1.1, 1.5, 'W')], r=[(2.0, y1 + .75, .95, 1.6, 'W'), (D - 2.2, y1 + .75, .95, 1.6, 'W'), (D - 2.4, o.base + .8, 1.05, 1.6, 'W')] if end else [])
    if L < 2: m.bx(-X, X, -2.5, .02, -D, 0, 'CONCRETE', (.40, .39, .37), 0, 'ud'); f = W(m, 'f', 0); f.box(-X, X, -.4, .34, 0, .05, 'SIDING', STONEC, 6, 'bdlr'); f.box(-X, X, y1 + .30, y1 + .44, 0, .05, 'SIDING', STONEC, 6, 'blr')
    R = D / 2 * o.pitch; ov = .24; i = len(m.f); S.roof(m, -X, X, -D, 0, y2, R, ov, kind='slate', col=o.sl, infill=('SIDING', o.bk, 5), og=0, wood=SASH, soffit=SASH, gutter=False); shingle(m, i); dentil(m, -X, X, y2 - .12, 0, o)
    P_ = [(ov - .06, y2 - (ov - .06) * o.pitch), (-D / 2, y2 + R), (-D - ov + .06, y2 - (ov - .06) * o.pitch)]
    for x0, x1 in ((-X, -X + .17), (X - .17, X)): rake(m, x0, x1, P_, -.30, .30, *B); L < 2 and rake(m, x0, x1, P_, .30, .38, 'SIDING', STONEC, 6)
    if o.bay: bay(m, bx_, 2.5, .72, o.base, y1 - .02 if o.bay < 2 else y2 - .35, o, floors=((.78, 1.70),) if o.bay < 2 else ((.78, 1.65), (3.62, 1.65)), roof=o.bay < 2 or o.pitch < .7)
    porch(m, dx, o.base, 2.6, o); cx = X - .60; [chimney(m, q, -D / 2 - .1, y2 + R - .5, y2 + R + 1.15, o, .94, .56, 3) for q in ([cx, -cx] if o.k == 2 else [cx])]
    if o.dorm: dormer(m, bx_ if o.dorm == 1 else 0, -1.25, y2 + 1.05, 1.35 if o.dorm == 1 else 2.0, o)
    gutter(m, -X + .18, X - .18, y2 - ov * o.pitch - .02, ov + .05, 0, .2, s * (X - .30)); o.ivy and ivy(m, *((-X + .22, -X + 1.2) if s > 0 else (X - 1.2, X - .22)), 4.8, o.seed); centred(m, -X, X, D); m.boxes = [(0, -D / 2, X, D / 2, -2.5, y2 + 1.2)]
def var_t(W0): return (dict(), dict(ds=-1, bay=2, bk=BK2, door=BLACK, porch='arch', up=2.95), dict(porch='gab', dorm=1, bay=0, bk=BK3, ivy=1, sl=SLATE2), dict(ds=-1, porch='box', bay=1, base=.68, door=BLACK), dict(bay=0, porch='pil', dorm=2, pitch=.80, bk=BK2, door=BLACK), dict(bay=2, porch='gab', ds=-1, up=2.7, pitch=.64, bk=BK3, sl=SLATE2))
T0 = dict(BRK, W=5.8, D=9.0, ds=1)
for q, (nm, mir) in enumerate((('hobr1', 0),)): # letters a c e: free side on the right, b d f mirrored, so on the left
    for k, v in enumerate(var_t(0)): u = {**dict(seed=k * 5 + 2, k=k), **T0, **v, 'mir': k & 1}; u['ds'] *= -1 if k & 1 else 1; put(nm + 'abcdef'[k], lambda m, o: terr(m, o, 1), 'low', 'br,terrace,end,' + ('left' if k & 1 else 'right'), SimpleNamespace(**u), (4600 if k < 3 else 2600, 850, 60))
family('hobr2', lambda m, o: terr(m, o, 0), 'low', 'br,terrace,mid,small', T0, *[{**v, 'seed': 40 + 7 * k, 'k': k + 2} for k, v in enumerate(var_t(0))])
def pair(m, o): # semi-detached: two mirrored halves under one hipped roof, a wing with a white barge board on each half
    X, D = o.W / 2, o.D; B = ('SIDING', o.bk, 5); y1 = o.base + 2.9; y2 = y1 + o.up; ww, wd = o.wing, .9; z = -wd
    def half(m, seed): # x from 0 to X
        L = m.lod; m.door = o.door; m.seed = seed; m.lights = []; w0, w1 = (X - ww, X) if o.out else (0, ww); a = (w0 + w1) / 2; dx = 1.0 if o.out else X - 1.05; ux = (X - ww) / 2 if o.out else (ww + X) / 2; y0 = 0 if L else -2.5
        walls(m, 0, X, -D, z, y0, y2, B, 'fbr', f=[(dx, o.base, 1.06, 2.5, 'D'), (ux, y1 + .75, 1.1, 1.55, 'W')], b=[(1.5, 1.2, 1.4, 1.5, 'W2'), (4.2, .3, .95, 2.1, 'D'), (1.6, y1 + .75, 1.1, 1.5, 'W'), (4.3, y1 + .75, 1.1, 1.5, 'W')], r=[(2.6, y1 + .75, .95, 1.55, 'W'), (D - wd - 2.2, y1 + .75, .95, 1.55, 'W'), (D - wd - 2.6, o.base + .8, 1.05, 1.6, 'W')])
        walls(m, w0, w1, z, 0, y0, y2, B, 'flr', f=[(a, y1 + .75, 1.7, 1.6, 'W2')] + ([] if o.bay else [(a, o.base + .75, 1.7, 1.7, 'W2')])); g = ww / 2 * .95
        S.roof(m, w0, w1, -D / 2, 0, y2, g, .32, kind='slate', col=o.sl, axis='z', infill=('SIDING', SASH, 6) if o.tim else B, og=.30, wood=SASH, soffit=SASH, gutter=False)
        if L < 2:
            f = W(m, 'f', 0); m.bx(0, X + .04, -2.5, .34, -D, z + .04, 'SIDING', STONEC, 6, 'dl'); m.bx(w0 - .04, w1 + .04, -2.5, .34, z, .04, 'SIDING', STONEC, 6, 'db'); f.box(w0, w1, y1 + .30, y1 + .44, 0, .05, 'SIDING', STONEC, 6)
            if o.tim: f.box(w0, w1, y2 - .08, y2 + .10, 0, .08, 'WOOD', BLACK); [f.box(a + q - .06, a + q + .06, y2 + .10, y2 + g * (1 - abs(q) / (ww / 2)) - .16, 0, .05, 'WOOD', BLACK, 0, 'bd') for q in (-1.05, -.52, 0, .52, 1.05)]
            else: f.box(a - .28, a + .28, y2 + .45, y2 + 1.0, 0, .04, 'SIDING', STONEC, 6)
            m.cyl((a, y2 + g - .1, .26), (a, y2 + g + .55, .26), .05, .025, 6, 'WOOD', SASH); dentil(m, *((0, X - ww) if o.out else (ww, X)), y2 - .05, z, o)
        if o.bay: bay(m, a, 2.5, .72, o.base, y1 - .02, o)
        porch(m, dx, o.base, 2.55, o, z); gutter(m, *((0, X - ww - .32) if o.out else (ww + .32, X + .3)), y2 - .32 * o.pitch, z + .37, z, .2, .22 if o.out else X - .16); chimney(m, X - 1.9, -D * .62, y2 + 1.2, y2 + D / 2 * o.pitch + .9, o, .9, .5, 2)
    q = [G(m.lod), G(m.lod)]; half(q[0], o.seed); half(q[1], o.seed + 3); flip(q[1]); i = len(m.f); [m.add(k) for k in q]; m.lights = q[0].lights + q[1].lights
    S.roof(m, -X, X, -D, z, y2, (D - wd) / 2 * o.pitch, .32, kind='slate', col=o.sl, form=o.form, infill=B, og=.12, wood=SASH, soffit=SASH, gutter=False); shingle(m, i); chimney(m, 0, -D / 2 - .4, y2 + (D - wd) / 2 * o.pitch - .6, y2 + (D - wd) / 2 * o.pitch + 1.1, o, 1.5, .6, 4)
    centred(m, -X, X, D); m.boxes = [(0, (z - D) / 2, X, (D - wd) / 2, -2.5, y2 + 1), *[(s * ((X - ww / 2) if o.out else ww / 2), z / 2, ww / 2, wd / 2, -2.5, y2 + 1) for s in (-1, 1)]]
family('hobr3', pair, 'low', 'br,semi,large', dict(BRK, W=12.4, D=9.4, wing=3.3, out=1, form='hip', tim=0, pitch=.70, up=2.75, porch='gab'),
    dict(), dict(out=0, bk=BK2, door=BLACK, porch='box', tim=1, wing=3.1), dict(form='gable', bay=0, bk=BK3, sl=SLATE2, porch='arch'), dict(tim=1, bk=BK3, door=BLACK, porch='pil', pitch=.62, W=11.8), dict(out=0, bay=0, form='gable', porch='gab', base=.68, sl=SLATE2, bk=BK2), lo=3500)

def cottage(m, o): # small detached house: gabled wing with a bay window, porch in the corner, hipped or gabled main roof; annex: garage or garden room
    a_ = o.ann; X0, W_, D = -(o.W + a_) / 2, o.W, o.D; X1 = X0 + W_; B = ('SIDING', o.bk, 5); m.door = o.door; m.seed = o.seed; L = m.lod; y0 = 0 if L else -2.5; y1 = o.base + 2.85; y2 = y1 + o.up; ww, wd = o.wing, o.wd; z = -wd; c = X0 + ww / 2; dx = X0 + ww + (.95 if o.porch != 'pil' else (W_ - ww) / 2); one = o.up < 2
    ux = X0 + (ww + W_) / 2 + .2
    walls(m, X0, X1, -D, z, y0, y2, B, 'fblr', f=[(dx, o.base, 1.06, 2.45, 'D')] + ([] if one else [(ux, y1 + .7, 1.5, 1.5, 'W2')]) + ([(X1 - .85, o.base + .85, .9, 1.55, 'W')] if W_ - ww > 3.6 else []), b=[(X0 + 1.7, 1.2, 1.5, 1.5, 'W2'), (X1 - 1.7, .3, .95, 2.1, 'D')] + ([] if one else [(X0 + 1.7, y1 + .7, 1.1, 1.45, 'W'), (X1 - 1.7, y1 + .7, 1.1, 1.45, 'W')]), r=([] if a_ else [(2.2, o.base + .8, 1.05, 1.6, 'W')]) + ([] if one else [(2.0, y1 + .7, 1.0, 1.45, 'W'), (D - wd - 2, y1 + .7, 1.0, 1.45, 'W')]), l=[(D - wd - 2.0, o.base + .8, 1.05, 1.6, 'W')] + ([] if one else [(2.4, y1 + .7, 1.0, 1.45, 'W')]))
    g = ww / 2 * .98; walls(m, X0, X0 + ww, z, 0, y0, y2, B, 'flr', f=([] if one else [(c, y1 + .7, 1.7, 1.5, 'W2')]) + ([] if o.bay else [(c, o.base + .75, 1.7, 1.7, 'W2')])); i = len(m.f)
    S.roof(m, X0, X0 + ww, -D / 2, 0, y2, g, .32, kind='slate', col=o.sl, axis='z', infill=('SIDING', SASH, 6) if o.tim else B, og=.30, wood=SASH, soffit=SASH, gutter=False); R = (D - wd) / 2 * o.pitch; S.roof(m, X0, X1, -D, z, y2, R, .32, kind='slate', col=o.sl, form=o.form, infill=B, og=.22, wood=SASH, soffit=SASH, gutter=False); shingle(m, i); f = W(m, 'f', 0)
    if L < 2:
        m.bx(X0 - .04, X1 + .04, -2.5, .34, -D - .04, z + .04, 'SIDING', STONEC, 6, 'd'); m.bx(X0 - .04, X0 + ww + .04, -2.5, .34, z, .04, 'SIDING', STONEC, 6, 'db'); one or f.box(X0, X0 + ww, y1 + .28, y1 + .42, 0, .05, 'SIDING', STONEC, 6); m.cyl((c, y2 + g - .1, .26), (c, y2 + g + .55, .26), .05, .025, 6, 'WOOD', SASH); dentil(m, X0 + ww, X1, y2 - .05, z, o)
        if o.tim: f.box(X0, X0 + ww, y2 - .08, y2 + .10, 0, .08, 'WOOD', BLACK); [f.box(c + q - .06, c + q + .06, y2 + .10, y2 + g * (1 - abs(q) / (ww / 2)) - .16, 0, .05, 'WOOD', BLACK, 0, 'bd') for q in (-1.05, -.52, 0, .52, 1.05)]
        else: walls(m, c - .3, c + .3, -.3, .02, y2 + .5, y2 + 1.15, ('SIDING', STONEC, 6), 'f')
    if o.bay: bay(m, c, 2.5, .72, o.base, y1 - .02 if not one else y2 - .12, o)
    porch(m, dx, o.base, 2.5, o, z); gutter(m, X0 + ww + .32, X1 + .2, y2 - .32 * o.pitch, z + .37, z, .2, X1 - .16); chimney(m, X1 - .9 if o.form == 'gable' else X1 - 2.6, -D / 2 - 1.2, y2 + .8, y2 + R + 1.0, o, .95, .55, 2)
    if o.dorm: dormer(m, X1 - 1.9, z - .75, y2 + .75, 1.35, o)
    if a_: h = 2.75; walls(m, X1, X1 + a_, -D + 1.5, z - .9, y0, h, B, 'fbr', f=[(X1 + a_ / 2, .06, a_ - .7, 2.15, 'G')] if o.gar else [(X1 + a_ / 2, o.base + .6, a_ - 1.1, 1.6, 'W2')], r=[(2.0, 1.2, 1.1, 1.3, 'W')]); i = len(m.f); S.roof(m, X1 + .02, X1 + a_, -D + 1.5, z - .9, h, a_ / 2 * .8, .25, kind='slate', col=o.sl, axis='z', infill=B, og=.15, wood=SASH, soffit=SASH, gutter=False); shingle(m, i); L < 2 and m.bx(X1, X1 + a_ + .04, -2.5, .05, -D + 1.46, z - .86, 'CONCRETE', (.4, .39, .37), 0, 'dl')
    o.ivy and ivy(m, X1 - 3.4, X1 - 2.2, y2 - .6, o.seed, z); centred(m, X0, X1 + a_, D); m.boxes = [((X0 + X1) / 2, (z - D) / 2, W_ / 2, (D - wd) / 2, -2.5, y2 + 1), (c, z / 2, ww / 2, wd / 2, -2.5, y2 + 1)] + ([(X1 + a_ / 2, (z - .9 - D + 1.5) / 2, a_ / 2, (D - wd - 2.4) / 2, -2.5, 3.4)] if a_ else [])
family('hobr4', cottage, 'low', 'br,detached', dict(BRK, W=7.8, D=8.6, wing=3.4, wd=1.0, form='gable', tim=0, up=2.7, porch='gab', ann=0, gar=0, base=.34, tag=',small'),
    dict(), dict(mir=1, ann=3.2, gar=1, bk=BK2, door=BLACK, porch='arch', form='hip', tag=''), dict(up=.55, W=9.0, dorm=1, bk=BK3, porch='box', pitch=.85, ivy=1), dict(mir=1, tim=1, bay=0, sl=SLATE2, bk=BK3, door=BLACK, porch='gab', form='hip', wing=3.2), dict(up=.6, W=8.6, dorm=1, pitch=.92, ann=2.9, gar=0, bk=BK2, porch='gab', tim=1, tag=''))

# ============================================================ 3) coast villas: off-white render, warm cedar, charcoal frames, sandstone, low shingle or mono-pitch roofs
REN, REN2, REN3, SHG, SHG2, SSTONE, PAVE = (.76, .72, .63), (.72, .67, .57), (.78, .75, .68), (.30, .235, .185), (.255, .215, .18), (1, .86, .62), (1, .92, .78)
SK = dict(r=lambda o: ('SIDING', o.re, 6), c=lambda o: ('SIDING', o.ce, 2), s=lambda o: ('STONE', SSTONE, 3))
def croof(m, x0, x1, z0, z1, y, prof, skin, o, axis='x', ov=.6, og=.5, th=.20, top=None, edge=None): # og: overhang at the left and right (back and front) end; roof drawn out along an axis over a profile [(0 front or right .. 1 back or left, height)], with the wall between its underside and y
    T_ = (lambda s, t, h: V(s, h, t)) if axis == 'x' else (lambda s, t, h: V(t, h, -s)); s0, s1, t1, t0 = (x0, x1, z1, z0) if axis == 'x' else (-z1, -z0, x1, x0); top = top or ('shingle', o.sh); edge = edge or o.ed; ga, gb = og if isinstance(og, tuple) else (og, og)
    p = [(t1 + (t0 - t1) * f, y + h) for f, h in prof]; q = [*p]; k0 = (p[1][1] - p[0][1]) / (p[1][0] - p[0][0]); k1 = (p[-1][1] - p[-2][1]) / (p[-1][0] - p[-2][0]); q[0] = (t1 + ov, p[0][1] + ov * k0); q[-1] = (t0 - ov, p[-1][1] - ov * k1); v = 0
    for i, ((ta, ya), (tb, yb)) in enumerate(zip(q, q[1:])):
        c = [T_(s0 - ga, ta, ya + th), T_(s1 + gb, ta, ya + th), T_(s1 + gb, tb, yb + th), T_(s0 - ga, tb, yb + th)]; g = hypot(ta - tb, yb - ya); w = s1 - s0 + ga + gb; d = V(0, -th, 0); m.w = 4; up = yb >= ya
        if top[0] == 'shingle': m.poly(c, 'SIDING', top[1], 5, [(u * .8, r * .30 + 5) for u, r in ((0, 0 if up else g), (w, 0 if up else g), (w, g if up else 0), (0, g if up else 0))])
        else: m.poly(c, *top)
        m.w = 1.5; m.lod < 2 and m.poly([e + d for e in c[::-1]], 'SIDING', CEDAR, 2)
        for a, b in ((1, 2), (3, 0)) + (((0, 1),) if i == 0 else ()) + (((2, 3),) if i == len(q) - 2 else ()): m.poly([c[a] + d, c[b] + d, c[b], c[a]], *edge)
        m.w = 1
    if skin:
        e = [T_(s1, t1, y), T_(s1, t0, y)] + [T_(s1, t, h) for t, h in p[::-1]]; f = [T_(s0, t1, y), T_(s0, t0, y)] + [T_(s0, t, h) for t, h in p[::-1]]; m.w = 2; m.poly(e, *skin); m.poly(f[::-1], *skin); m.w = 1
        if p[0][1] > y + .02: m.poly([T_(s0, t1, y), T_(s1, t1, y), T_(s1, t1, p[0][1]), T_(s0, t1, p[0][1])], *skin)
        if p[-1][1] > y + .02: m.poly([T_(s1, t0, y), T_(s0, t0, y), T_(s0, t0, p[-1][1]), T_(s1, t0, p[-1][1])], *skin)
def flatroof(m, x0, x1, z0, z1, y, o, ov=.45, th=.24, og=None): croof(m, x0, x1, z0, z1, y, [(0, 0), (1, 0)], None, o, 'x', ov, ov if og is None else og, th, ('CONCRETE', (.36, .34, .30)), ('METAL', FRAME))
def terrace(m, x0, x1, z0, z1, y, side='s'): # paved platform with rubble or board sides
    if side == 'd': m.bx(x0, x1, y - .16, y, z0, z1, 'WOOD', (.34, .22, .14)); m.lod == 0 and [m.bx(q - .006, q + .006, y, y + .002, z0, z1, 'WOOD', (.06, .04, .03), 0, 'dlrfb') for q in ()]; m.lod < 2 and m.bx(x0 + .08, x1 - .08, -2.5, y - .16, z0, z1 - .10, 'WOOD', (.05, .04, .035), 0, 'ud'); return
    m.bx(x0, x1, -2.5, y - .07, z0, z1, 'STONE', SSTONE, 3, 'ud'); m.bx(x0 - .03, x1 + .03, y - .07, y, z0, z1 + .03, 'STONE', PAVE, 2, 'd')
def balus(f, a0, a1, y, d=0, h=1.0, side=''): # thin dark balustrade with cables; side: l r returns of that wall
    m = f.m
    if m.lod == 2: return
    n = max(1, round((a1 - a0) / 1.5)); f.box(a0, a1, y + h - .04, y + h, d - .05, d, 'METAL', FRAME, 0, '')
    for q in lin(a0 + .02, a1 - .02, n): f.box(q - .02, q + .02, y, y + h - .04, d - .045, d - .005, 'METAL', FRAME, 0, 'ud')
    if m.lod == 0: [f.box(a0, a1, y + q, y + q + .012, d - .031, d - .019, 'METAL', (.30, .30, .30), 0, 'lr') for q in (.16, .30, .44, .58, .72, .85)]
def pergola(m, x0, x1, z0, z1, y, vine, seed, y0=0): # charcoal frame with cedar slats, vine over it
    if m.lod < 2: [m.bx(x - .06, x + .06, y0 - .5, y, z1 - .14, z1 - .02, 'METAL', FRAME, 0, 'ud') for x in lin(x0 + .08, x1 - .08, max(1, round((x1 - x0) / 3.2)))]
    m.bx(x0, x1, y, y + .18, z1 - .14, z1 - .02, 'METAL', FRAME); m.lod < 2 and [m.bx(x - .05, x + .05, y, y + .18, z0, z1 - .14, 'METAL', FRAME, 0, 'fb') for x in (x0 + .05, x1 - .05)]
    if m.lod == 0: [m.bx(x - .03, x + .03, y + .18, y + .28, z0, z1 + .25, 'WOOD', CEDAR, 0, 'b') for x in lin(x0 + .1, x1 - .1, round((x1 - x0) / .42))]
    elif m.lod == 1: m.bx(x0, x1, y + .19, y + .27, z0, z1 + .2, 'WOOD', tuple(c * .6 for c in CEDAR))
    if vine and m.lod < 2:
        r = random.Random(seed); g = 1 if m.lod == 0 else 2
        for k in range(150 if m.lod == 0 else 34): x, z = r.uniform(x0, x1), z1 + .12 - (z1 - z0) * r.random() ** 2; h = y + .30 - (.55 * r.random() ** 2 if z > z1 - .1 else -.06 * r.random()); s = r.uniform(.14, .24) * g; a = r.uniform(0, 6.28); u, v = V(cos(a), r.uniform(-.5, .3), sin(a)) * s, V(-sin(a), r.uniform(.1, .6), cos(a)) * s; c = r.uniform(.7, 1.15); q = V(x, h, z); m.poly([q - u - v * .5, q + u * .8 - v * .7, q + u * .6 + v, q - u * .7 + v * .8], 'LEAF', (.23 * c, .30 * c, .13 * c))
def stack(m, x, z, y0, y1, o, w=.75, d=.65): # white slab chimney
    m.w = 2; m.bx(x - w / 2, x + w / 2, y0, y1, z - d / 2, z + d / 2, 'SIDING', o.re, 6, 'd'); m.w = 1
    if m.lod < 2: m.bx(x - w / 2 + .06, x + w / 2 - .06, y1, y1 + .16, z - d / 2 + .06, z + d / 2 - .06, 'METAL', (.02, .02, .02), 0, 'd'); m.bx(x - w / 2 - .03, x + w / 2 + .03, y1 + .16, y1 + .24, z - d / 2 - .03, z + d / 2 + .03, 'SIDING', o.re, 6)
def spot(m, x, y, z): # wall lamp beside a door
    if m.lod < 2: m.bx(x - .05, x + .05, y - .15, y + .15, z, z + .10, 'METAL', FRAME); m.bx(x - .035, x + .035, y - .17, y - .15, z + .015, z + .085, 'EMISSIVE', (1, .72, .42), 30)
    m.lights.append((x, y - .25, z + .35, 9, 5.8, 3.0, 8, .15))
def olive(m, x, y, z, s=1.0, seed=1): # clay pot with a small olive tree or a round shrub
    if m.lod == 2: return
    n = 9 if m.lod == 0 else 6; [m.cyl((x, y + a * s, z), (x, y + b * s, z), p * s, q * s, n, 'SIDING', (.42, .34, .25), 6, False) for a, b, p, q in ((0, .30, .17, .27), (.30, .52, .27, .20))]; m.cyl((x, y + .44 * s, z), (x, y + .46 * s, z), .21 * s, .21 * s, n, 'WOOD', (.05, .04, .03))
    if seed & 1: m.cyl((x, y + .4 * s, z), (x + .05, y + 1.05 * s, z), .03, .02, 5, 'WOOD', (.25, .21, .17), 0, False); S.leaves(m, (x + .05, y + 1.35 * s, z), (.42 * s, .38 * s, .40 * s), 40, .15, (.27, .31, .20), seed)
    else: S.leaves(m, (x, y + .70 * s, z), (.36 * s, .30 * s, .36 * s), 34, .13, (.30, .32, .22), seed)
def vstep(m, x0, x1, y, z, run=.34): n = max(1, round(y / .17)); [m.bx(x0, x1, -.6 if k == 0 else y * k / n - .02, y * (k + 1) / n, z, z + run * (n - k), 'STONE', PAVE, 2, 'db') for k in range(n)] if m.lod < 2 else None
def carport(m, x0, x1, z0, z1, h, back=True, sides='l'): # timber roof on dark posts, boarded back
    m.w = 3; m.bx(x0, x1, h, h + .10, z0, z1, 'SIDING', CEDAR, 2, 'u'); m.poly([(x0, h + .22, z1), (x1, h + .22, z1), (x1, h + .22, z0), (x0, h + .22, z0)], 'ROOF'); m.w = 1; m.bx(x0 - .02, x1 + .02, h + .06, h + .24, z0 - .02, z1 + .02, 'METAL', FRAME, 0, 'ud')
    if m.lod < 2: [m.bx(x - .06, x + .06, -.6, h, z - .06, z + .06, 'METAL', FRAME, 0, 'ud') for x in (x0 + .12, x1 - .12) for z in (z1 - .12, z0 + .12)]
    if back: m.bx(x0 + .10, x1 - .10, .05, h, z0 + .08, z0 + .14, 'SIDING', CEDAR, 2)
    for s in sides: x = x0 + .10 if s == 'l' else x1 - .16; m.bx(x, x + .06, .05, h, z0 + .14, z0 + (z1 - z0) * .62, 'SIDING', CEDAR, 2)
PRO = dict(gable=lambda h: [(0, 0), (.5, h), (1, 0)], back=lambda h: [(0, h), (1, 0)], front=lambda h: [(0, 0), (1, h)], skew=lambda h: [(0, h * .35), (.36, h), (1, 0)])
def foot(m, x0, x1, z0, z1, y): m.lod < 2 and m.bx(x0 - .02, x1 + .02, -2.5, y, z0 - .02, z1 + .02, 'CONCRETE', (.40, .385, .36), 0, 'd')
VI = dict(re=REN, ce=(.40, .255, .150), sh=SHG, ed=('SIDING', (.36, .25, .165), 2), vine=1, gar=0)

def vi1(m, o): # single storey: broad gable or mono-pitch living room with a glass front, low wing behind a pergola
    m.door = CEDAR; m.seed = o.seed; L = m.lod; x0 = -o.W / 2; x1 = -x0; a = x0 + o.a; D = o.D; b = o.base; h = b + 2.75; zA, zB = -1.2, -3.2; A_, B_ = SK[o.sa](o), SK[o.sb](o); y0 = b if L < 2 else -2.5; c = (x0 + a) / 2; gw = o.a - 1.7
    walls(m, x0, a, -D, zA, y0, h, A_, 'fblr', f=[(c, b + .04, gw, 2.35, 'C4')], b=[(c - 1.6, b + .9, 1.6, 1.3, 'C2'), (c + 1.8, b + .9, 1.0, 1.3, 'C')], l=[(2.4, b + .04, 1.8, 2.3, 'C2'), (5.8, b + 1.0, 1.4, 1.1, 'C2')])
    croof(m, x0, a, -D, zA, h, PRO[o.ro](o.rise), A_, o, 'z', .55, 1.0 if o.ro != 'gable' else .7)
    if o.ro == 'gable': walls(m, c - 1.1, c + 1.1, zA - .3, zA + .06, h + .18, h + .98, ('METAL', FRAME), 'f', rec=.02, f=[(c, h + .24, 2.06, .68, 'C3')])
    walls(m, a, x1, -D + 1, zB, y0, h - .1, B_, 'fbr', f=[(a + 1.0, b + .02, 1.05, 2.2, 'D')] + ([(x1 - 1.75, .1, 2.8, 2.25, 'Gc'), (a + 3.0, b + .5, 1.6, 1.7, 'C2')] if o.gar else [((a + 2.1 + x1) / 2, b + .04, x1 - a - 3.0, 2.2, 'C3')]), b=[(a + 2, b + 1, 1.6, 1.2, 'C2'), (x1 - 2, b + 1, 1.6, 1.2, 'C2')], r=[(1.8, b + .9, 1.4, 1.3, 'C2')]); flatroof(m, a + .02, x1, -D + 1, zB, h - .1, o, .55, og=(0, .5))
    foot(m, x0, a, -D, zA, b); foot(m, a, x1, -D + 1, zB, b); terrace(m, x0 - .2, a, zA, .9, b - .02, o.te); terrace(m, a, x1 if not o.gar else x1 - 3.5, zB, -.3, b - .02, o.te); L < 2 and vstep(m, a + .3, a + 1.9, b - .02, -.3) or None; L < 2 and vstep(m, c - 1.2, c + 1.2, b - .02, .9, .20)
    if o.pe: pergola(m, a + .05, x1 if not o.gar else x1 - 3.5, zB, -.45, b + 2.3, o.vine, o.seed, b)
    olive(m, x0 + .5, b, .3, 1.15, o.seed); olive(m, a - .5, b, .35, .9, o.seed + 1); stack(m, a - .6 if o.ro != 'skew' else x0 + .9, -D * .55, h, h + max(1.3, o.rise + .55), o); spot(m, a + 1.8, b + 2.0, zB); m.lights.append((c, b + 2.2, zA + .6, 7, 4.6, 2.6, 9, .3)); centred(m, x0, x1, D); m.boxes = [(c, (zA - D) / 2, o.a / 2, (D + zA) / 2, -2.5, h + 1), ((a + x1) / 2, (zB - D + 1) / 2, (x1 - a) / 2, (D - 1 + zB) / 2, -2.5, h), (c, zA / 2 + .4, o.a / 2, .95, -2.5, b)]
family('hovi1', vi1, 'coast', 'vi,large,single', dict(VI, W=16, D=9.6, a=7.8, base=.36, sa='r', sb='c', ro='gable', rise=1.75, te='s', pe=1),
    dict(), dict(mir=1, ro='back', rise=1.5, sa='c', sb='r', re=REN3, vine=0), dict(a=7.2, gar=1, sb='s', re=REN2, sh=SHG2, rise=1.5), dict(mir=1, ro='skew', rise=1.4, sa='r', sb='s', te='d', base=.50), dict(ro='gable', a=8.4, W=15.4, sa='s', sb='r', gar=1, pe=0, rise=1.9, sh=SHG2, re=REN3))

def vi2(m, o): # two storeys: rendered ground floor, sandstone room pushed forward that carries the terrace, cedar upper storey
    m.door = CEDAR; m.seed = o.seed; L = m.lod; x0 = -o.W / 2; x1 = -x0; D = o.D; b = o.base; zM = -o.zm; h1 = b + 2.8; hu = h1 + .28 + 2.55; s0, s1 = x1 - o.sw, x1; u0, u1 = o.u0 + x0, o.u1 + x0; M_, S_, U_ = SK[o.sm](o), SK[o.ss](o), SK[o.su](o); y0 = b if L < 2 else -2.5; c = (s0 + s1) / 2; f1 = h1 + .28
    walls(m, x0, x1, -D, zM, y0, h1, M_, 'fblr', f=[((x0 + s0) / 2 + .5, b + .04, s0 - x0 - 2.7, 2.35, 'C3'), (x0 + .95, b + .02, 1.05, 2.2, 'D')], b=[(x0 + 2, b + .9, 1.6, 1.3, 'C2'), (x1 - 2.4, b + .04, 2.4, 2.2, 'C2')], l=[(2, b + .9, 1.4, 1.3, 'C2')], r=[(D - o.zm - 2, b + .9, 1.4, 1.3, 'C2')])
    walls(m, s0, s1, zM, 0, y0, h1, S_, 'flr', f=[(c, b + .4, o.sw - 1.9, 1.95, 'C3')], l=[(1.7, b + .04, 1.6, 2.2, 'C2')]); flatroof(m, x0, x1, -D, zM, h1, o, .12, .28); m.bx(s0 - .08, s1 + .08, h1, f1 + .02, zM, .10, 'STONE' if o.ss == 's' else 'SIDING', PAVE if o.ss == 's' else o.re, 2 if o.ss == 's' else 6)
    uw = u1 - u0; e0, e1 = max(u0, s0), min(u1, s1); zb = -D + .6; walls(m, u0, u1, zb, zM - .25, f1, hu, U_, 'fblr', f=[((u0 + u1) / 2, f1 + .04, uw - 1.3, 2.3, 'C4')], b=[(u0 + 1.6, f1 + .9, 1.4, 1.2, 'C2'), (u1 - 1.6, f1 + .9, 1.4, 1.2, 'C2')], l=[(1.8, f1 + .3, 1.3, 1.9, 'C2')], r=[(1.8, f1 + .3, 1.3, 1.9, 'C2')])
    if o.ro == 'flat': flatroof(m, u0, u1, zb, zM - .25, hu, o, .8)
    else: croof(m, u0, u1, zb, zM - .25, hu, PRO[o.ro](o.rise), U_, o, 'z', .55, 1.0); walls(m, u0 + 1.0, u1 - 1.0, zM - .5, zM - .19, hu - .05, hu + .40, ('METAL', FRAME), 'f', rec=.02, f=[((u0 + u1) / 2, hu, uw - 2.1, .36, 'C4')]) if o.ro in ('skew', 'gable') and o.rise > 1.2 else None
    f = W(m, 'f', .06); balus(f, s0, s1, f1 + .02); balus(W(m, 'r', s1 + .04), 0, -zM - .3, f1 + .02); balus(W(m, 'l', s0 - .04), zM, -.0, f1 + .02); u0 < s0 - .3 and balus(W(m, 'f', zM + .08), x0 + .05, s0 - .05, f1)
    foot(m, x0, x1, -D, zM, b); foot(m, s0, s1, zM, 0, b); terrace(m, x0, s0, zM, zM + 3.0, b - .02, 's'); vstep(m, x0 + .3, x0 + 2.0, b - .02, zM + 3.0); o.pe and pergola(m, x0 + 1.9, s0 - .05, zM, zM + 2.9, b + 2.35, o.vine, o.seed, b)
    olive(m, s0 + .7, f1 + .02, -.7, 1.0, o.seed); olive(m, s0 - .5, b, zM + 2.5, 1.1, o.seed + 1); stack(m, (u0 - .45 if u0 - x0 > 1.2 else u1 + .45), -D * .62, h1, hu + max(.7, o.rise + .5 if o.ro != 'flat' else .9), o, .8, .9); spot(m, x0 + 1.72, b + 2.0, zM); m.lights.append(((u0 + u1) / 2, f1 + 2.1, zM + .5, 7, 4.6, 2.6, 9, .3)); centred(m, x0, x1, D)
    m.boxes = [(0, (zM - D) / 2, o.W / 2, (D + zM) / 2, -2.5, h1), (c, zM / 2, o.sw / 2, -zM / 2, -2.5, h1 + .3), ((u0 + u1) / 2, (zM - D) / 2, uw / 2, (D + zM) / 2 - .4, h1, hu + 1)]
family('hovi2', vi2, 'coast', 'vi,large,twostorey', dict(VI, W=14, D=11, zm=4.2, base=.32, sw=6.4, u0=5.2, u1=13.4, sm='r', ss='s', su='c', ro='skew', rise=1.7, pe=1),
    dict(), dict(mir=1, ro='flat', u0=1.0, u1=9.6, su='r', sm='c', re=REN3, vine=0), dict(ro='gable', rise=1.35, su='r', sm='s', ss='r', re=REN2, u0=6.0, u1=14, sh=SHG2), dict(mir=1, ro='back', rise=1.2, u0=4.2, u1=12.2, pe=0, sw=7.0), dict(ro='gable', rise=1.5, su='c', u0=7.0, u1=13.6, W=14.6, sw=7.2, sh=SHG2, re=REN3, base=.5))

def vi3(m, o): # L-plan around a courtyard terrace: gabled wing towards the street, long low wing behind
    m.door = CEDAR; m.seed = o.seed; L = m.lod; x0 = -o.W / 2; x1 = -x0; D = o.D; b = o.base; a = x0 + o.a; zB = -o.zb; hA = b + (2.75 if not o.two else 5.45); hB = b + 2.7; A_, B_, S_ = SK[o.sa](o), SK[o.sb](o), SK['s'](o); y0 = b if L < 2 else -2.5; c = (x0 + a) / 2; yf = b + 2.75
    lw = [(c, b + (.04 if not o.gar else 0), o.a - 1.8, 2.35, 'Gc' if o.gar else 'C3')]; walls(m, x0, a, -D, 0, y0, hA if not o.two else yf, S_ if o.two and o.st else A_, 'fblr', f=lw, b=[(c, b + .9, 1.8, 1.3, 'C2')], l=[(2.5, b + .9, 1.6, 1.3, 'C2'), (7, b + .9, 1.6, 1.3, 'C2')], r=[(o.zb / 2, b + .04, o.zb - 2.6, 2.3, 'C3')])
    if o.two: walls(m, x0, a, -D, 0, yf, hA, A_, 'fblr', f=[(c, yf + .25, o.a - 2.2, 2.1, 'C3')], b=[(c, yf + .9, 1.8, 1.3, 'C2')], l=[(3, yf + .9, 1.4, 1.3, 'C2'), (8, yf + .9, 1.4, 1.3, 'C2')], r=[(2.2, yf + .9, 1.4, 1.3, 'C2')]); W(m, 'f', 0).box(x0 - .02, a + .02, yf - .1, yf + .1, 0, 1.0, 'SIDING', o.re, 6, 'b'); balus(W(m, 'f', 1.0), x0, a, yf + .1); [balus(W(m, s_, p_), *q_, yf + .1) for s_, p_, q_ in (('l', x0, (.02, .95)), ('r', a, (-.95, -.02)))]
    croof(m, x0, a, -D, 0, hA, PRO['gable'](o.rise), A_, o, 'z', .5, .55); walls(m, a, x1, -D, zB, y0, hB, B_, 'fbr', f=[(a + 1.0, b + .02, 1.05, 2.2, 'D'), ((a + 1.9 + x1) / 2, b + .04, x1 - a - 2.9, 2.3, 'C4')], b=[(a + 2, b + .9, 1.6, 1.3, 'C2'), (x1 - 2, b + .9, 1.6, 1.3, 'C2')], r=[(2.4, b + .9, 1.6, 1.3, 'C2')])
    if o.rb == 'flat': flatroof(m, a + .02, x1, -D, zB, hB, o, .5, og=(0, .45))
    else: croof(m, a + .02, x1, -D, zB, hB, PRO[o.rb](o.rise * .85), B_, o, 'x', .55, (0, .4))
    foot(m, x0, a, -D, 0, b); foot(m, a, x1, -D, zB, b); terrace(m, a, x1, zB, -1.4, b - .02, o.te); vstep(m, a + .4, a + 2.4, b - .02, -1.4)
    if o.wa and L < 2: m.bx(a + 3.0, x1, b, b + .55, -1.75, -1.42, 'STONE', SSTONE, 3, 'du'); m.bx(a + 2.97, x1 + .03, b + .55, b + .62, -1.78, -1.39, 'STONE', PAVE, 2)
    if o.pe: pergola(m, a + .05, x1, zB, zB + 2.8, b + 2.32, o.vine, o.seed, b)
    olive(m, x1 - .7, b, -2.2, 1.2, o.seed); olive(m, a + .7, b, zB + 1.6, .9, o.seed + 1); stack(m, a - .1, -D + 2.0, hB - .3, hA + o.rise + .5, o, .8, 1.0); spot(m, a + 1.8, b + 2.0, zB); m.lights.append((c, b + 2.2, .5, 7, 4.6, 2.6, 9, .3)); centred(m, x0, x1, D); m.boxes = [(c, -D / 2, o.a / 2, D / 2, -2.5, hA + 1), ((a + x1) / 2, (zB - D) / 2, (x1 - a) / 2, (D + zB) / 2, -2.5, hB + .6)]
family('hovi3', vi3, 'coast', 'vi,large,lplan', dict(VI, W=15, D=12.6, a=6.0, zb=6.4, base=.32, two=0, st=0, sa='r', sb='c', rb='flat', rise=1.6, te='s', wa=1, pe=1),
    dict(), dict(mir=1, two=1, st=1, rise=1.4, sb='r', re=REN3, a=6.4), dict(sa='c', sb='r', gar=1, rb='gable', sh=SHG2, vine=0, wa=0, rise=1.5), dict(mir=1, two=1, st=0, sa='r', sb='s', gar=1, re=REN2, rise=1.5, pe=0), dict(rb='gable', sa='s', sb='c', te='d', wa=0, W=14.2, rise=1.7, base=.5, sh=SHG2))

def vi4(m, o): # beach cabin of cedar boards with a sun deck under the roof
    m.door = CEDAR; m.seed = o.seed; L = m.lod; an = o.ann; x0 = -(o.W + an) / 2; x1 = x0 + o.W; D = o.D; b = o.base; z = -o.dk; h = b + 2.45; A_ = SK[o.sa](o); y0 = b if L < 2 else -2.5; c = (x0 + x1) / 2
    walls(m, x0, x1, -D, z, y0, h, A_, 'fblr', f=[(c + .35, b + .04, o.W - 2.6, 2.2, 'C3'), (x0 + .85, b + .02, .95, 2.15, 'D')], b=[(c, b + 1.0, 1.4, 1.1, 'C2')], l=[(1.6, b + .9, 1.2, 1.2, 'C2')], r=[] if an else [(1.6, b + .9, 1.2, 1.2, 'C2')]); ax = 'z' if o.gf else 'x'
    croof(m, x0, x1, -D, z, h, PRO[o.ro](o.rise), A_, o, ax, .45, .45) if ax == 'x' else croof(m, x0, x1, -D, z, h, PRO[o.ro](o.rise), A_, o, 'z', .45, 1.1)
    if o.gf and o.rise > 1.2: walls(m, c - .9, c + .9, z - .3, z + .06, h + .16, h + .80, ('METAL', FRAME), 'f', rec=.02, f=[(c, h + .20, 1.72, .56, 'C2')])
    foot(m, x0, x1, -D, z, b); terrace(m, x0 - .1, x1 + (an if an else .1), z, 0, b - .02, 'd'); vstep(m, x0 + .4, x0 + 1.9, b - .02, 0, .30)
    if L < 2 and o.pt: [m.bx(q - .05, q + .05, b, h + (.0 if o.gf else -.1), -.95, -.85, 'METAL', FRAME, 0, 'ud') for q in ((x0 + .05, x1 - .05) if o.gf else ())]
    if b > .4: balus(W(m, 'f', -.04), x0 + 2.1, x1 + an, b - .02, 0, .95)
    if an: walls(m, x1, x1 + an, -D + 1.4, z - .8, y0, h - .3, SK[o.sn](o), 'fbr', f=[(x1 + an / 2, b + .02, .9, 2.0, 'D')], r=[(1.4, b + 1.1, 1.0, .8, 'C')]); croof(m, x1 + .02, x1 + an, -D + 1.4, z - .8, h - .3, PRO['back' if o.gf else 'front'](.3), SK[o.sn](o), o, 'x', .3, .0, .16); foot(m, x1, x1 + an, -D + 1.4, z - .8, b)
    if o.ch: stack(m, x1 - .75, -D + 1.2, h, h + o.rise + .75, o, .6, .6)
    else: m.cyl((x1 - 1.2, h, -D + 1.6), (x1 - 1.2, h + o.rise + .8, -D + 1.6), .09, .09, 8 if L == 0 else 5, 'METAL', FRAME); L == 0 and m.cyl((x1 - 1.2, h + o.rise + .85, -D + 1.6), (x1 - 1.2, h + o.rise + .97, -D + 1.6), .16, .03, 8, 'METAL', FRAME)
    olive(m, x1 - .35, b, -.55, .9, o.seed); spot(m, x0 + 1.55, b + 2.0, z); centred(m, x0, x1 + an, D); m.boxes = [((x0 + x1 + an) / 2, (z - D) / 2, (o.W + an) / 2, (D + z) / 2, -2.5, h + .8), ((x0 + x1 + an) / 2, z / 2, (o.W + an) / 2, -z / 2, -2.5, b)]
family('hovi4', vi4, 'coast', 'vi,small,cabin', dict(VI, W=6.6, D=7.4, dk=2.1, base=.36, sa='c', sn='r', ro='gable', gf=1, rise=1.5, ann=0, ch=0, pt=1),
    dict(), dict(mir=1, gf=0, ro='back', rise=1.0, ch=1, W=7.0, sh=SHG2), dict(ann=2.4, sa='r', sn='c', rise=1.7, ch=1), dict(mir=1, base=.72, W=6.2, rise=1.35, ce=(.34, .225, .14)), dict(gf=0, ro='gable', rise=1.3, ann=2.2, W=6.4, sn='c', sa='r', re=REN3, sh=SHG2))

# ============================================================ 4) farms: weathered timber and cream plaster, big tiled or thatched roofs, verandas, log piles
FPL, FPL2, FPL3, FT, FT2, FT3, THA, THA2 = (.62, .535, .40), (.66, .59, .47), (.56, .475, .345), (.150, .104, .072), (.185, .145, .110), (.205, .175, .145), (.60, .54, .44), (.50, .47, .40)
FA = dict(pl=FPL, tb=FT, tile=T1, base=.45, low=1.35, pitch=.50, th=.5, ann=0, up=2.35, th_=THA)
def fbays(m, o, P, x0, L, y1, dk=1): # front: bays between posts, a veranda along every run of sliding doors
    lod = m.lod; a = x0; run = None; m.w = 3; bays(m, lod, P, x0, o.base + .03, y1, L, o.tb, .15, o.seed); m.w = 1; beam(m, lod, P, x0, x0 + sum(q[0] for q in L), y1 + .06, .2, .1, o.tb)
    for w, k, *v in L + [(0, '')]:
        if k == 'pw': boards(m, P, a, a + w, o.base, o.low, .02 if lod < 2 else .05, o.tb); beam(m, lod, P, a, a + w, o.low, .1, .05, o.tb)
        if k == 'door': doorstep(m, o, a + w / 2, w * .55, P)
        slide = k in ('shoji', 'glass', 'amado', 'lat')
        if slide and run is None: run = a
        if not slide and run is not None: dk and deck(m, lod, P, run + .05, a - .05, o.base + .03, 1.05, (.21, .16, .12)); run = None
        a += w
def fa1(m, o): # two storeys under tiles: lower roof around the house on posts, rows of sliding windows above
    lod = m.lod; W, D, a = o.W, o.D, o.ann; x0 = -(W + a) / 2; x1 = x0 + W; h1 = o.base + 2.5; h2 = h1 + o.up; P = fr('f', 0); i0, i1 = x0 + o.inl, x1 - o.inr
    jwalls(m, o, x0, x1, -D, 0, h1 + .1, win=[('r', 2.4, 1.45, 1.6, .95, 'g'), ('l', 2.4, 1.45, 1.6, .95, 'g'), ('l', 5.8, 1.45, 1.2, .95, 'l'), ('b', -3, 1.3, 2.0, 1.1, 'g'), ('b', 2.6, 1.3, 1.8, 1.1, 'g')][1 if a else 0:]); fbays(m, o, P, x0, o.front, h1 - .2)
    jwalls(m, SimpleNamespace(**{**vars(o), 'base': h1, 'low': h1 + .95}), i0, i1, -D + .3, -.3, h2, win=[('r', 2.2, h1 + 1.0, 1.3, .95, 'g'), ('l', 2.2, h1 + 1.0, 1.3, .95, 'g'), ('b', -1.8, h1 + 1.0, 1.7, .95, 'g'), ('b', 1.8, h1 + 1.0, 1.7, .95, 'g')])
    U = fr('f', -.3); bays(m, lod, U, i0, h1 + .95, h2 - .12, [(o.e, 'wall'), *[((i1 - i0 - 2 * o.e) / o.n, *o.uw)] * o.n, (o.e, 'wall')], o.tb, .13, o.seed + 9); boards(m, U, i0, i1, h1 + .3, h1 + .95, .02 if lod < 2 else .05, o.tb); beam(m, lod, U, i0, i1, h1 + .95, .12, .07, o.tb)
    s_ = 'lfr' if not a else 'lf'; skirt(m, lod, x0 + .001, x1 - .001, -D, 0, h1 + .62, 1.05, .46, s_, o.tile, wood=o.tb, raft=.55); lod < 2 and [m.poly([(x0, h1 + .1, 0), (x1, h1 + .1, 0), (x1, h1 + .62, 0), (x0, h1 + .62, 0)], 'WOOD', o.tb)]
    lod < 2 and m.poly([(x0, h1 + .61, 0), (x1, h1 + .61, 0), (x1, h1 + .66, -.31), (x0, h1 + .66, -.31)], 'KAWARA', o.tile); lod < 2 and [m.poly([(q0, h1 + .61, 0), (q1, h1 + .61, 0), (q1, h1 + .61, -D), (q0, h1 + .61, -D)], 'KAWARA', o.tile) for q0, q1 in ((x0, i0), (i1, x1)) if q1 - q0 > .05]
    T.roof(m, lod, i0, i1, -D + .3, -.3, h2, o.pitch, 1.05, .75, o.th, o.tile, o.ax, up=.14 if o.th else .05, wood=o.tb, raft=.55, caps='f', wall=('SIDING', o.pl, 6), rh=.42, rw=.18, lo=True)
    lod < 2 and [post(m, lod, fr('f', .84), q, .0, h1 + .0, .13, .10, o.tb) for q in (x0 - .1, x0 + W * .36, x1 - .25)]
    if a: jwalls(m, o, x1, x1 + a, -D + 1, -1.3, 2.6, 'rfb', win=[('r', 3, 1.45, 1.4, .8, 'g')], cut='l'); Q = fr('f', -1.3); firewood(m, lod, Q, x1 + .25, x1 + a - .25, .02, 1.45, .06, .42, o.seed, .15); troof(m, o, x1 + .02, x1 + a, -D + 1, -1.3, 2.6, .9, .5, th=0, pitch=.42, lo=True)
    else: firewood(m, lod, fr('r', x1), 3.6, 6.6, .02, 1.2, .08, .42, o.seed, .15)
    d = x0; e = 0
    for w, k, *v in o.front: e = d if k == 'door' else e; d += w
    lamps(m, (e + .05, h1 - .30, .6), r=.17, h=.44); centred(m, x0, x1 + a, D); m.boxes = [((x0 + x1) / 2, -D / 2, W / 2, D / 2, -2.5, h2 + 1.2)] + ([(x1 + a / 2, -D / 2 + .15, a / 2, D / 2 - 1.15, -2.5, 3)] if a else [])
gl = lambda w, s=1: (w, 'glass', s)
family('hofa1', fa1, 'trad', 'fa,large,house', dict(FA, W=12.4, D=8.8, inl=.0, inr=.0, e=1.2, n=4, uw=('shoji', 20), ax='x', front=[(2.4, 'pw'), sh(2.6), sh(2.6), (2.2, 'door', 18), (2.6, 'lat', 14)]),
    dict(), dict(mir=1, ann=3.6, th=0, pitch=.56, tb=FT2, pl=FPL2, uw=('lat', 15), n=3, front=[gl(3.0, 5), gl(3.0, 8), (2.3, 'door', 18), (4.1, 'pw')]), dict(inl=2.2, inr=.0, W=13, n=3, tile=(.185, .190, .200), tb=FT3, front=[(2.8, 'amado', FT), sh(3.0), sh(3.0), (2.2, 'door', 18), (2.0, 'pw')]),
    dict(mir=1, W=11.6, up=2.1, pl=FPL3, uw=('glass', 7), n=4, front=[(2.2, 'door', 18), sh(3.2), sh(3.2), (3.0, 'pw')]), dict(ann=3.2, inl=1.6, inr=1.6, W=12.8, th=.6, pitch=.54, tb=FT2, n=3, front=[(3.2, 'lat', 14), (2.4, 'door', 18), gl(3.6, 3), sh(3.6)]), lo=3800, hi=5400)

def fa2(m, o): # low house under thick thatch; annex: tiled kitchen wing
    lod = m.lod; W, D, a = o.W, o.D, o.ann; x0 = -(W + a) / 2; x1 = x0 + W; h = o.base + 2.7; P = fr('f', 0)
    jwalls(m, o, x0, x1, -D, 0, h, win=[('r', 2.2, 1.4, 1.6, 1.0, 'g'), ('r', 5.4, 1.4, 1.2, 1.0, 'l'), ('l', 2.2, 1.4, 1.6, 1.0, 'g'), ('l', 5.4, 1.4, 1.2, 1.0, 'l'), ('b', -3, 1.3, 2.2, 1.1, 'g'), ('b', 2.6, 1.3, 1.8, 1.1, 'g')][2 if a else 0:]); fbays(m, o, P, x0, o.front, h - .55)
    T.roof(m, lod, x0, x1, -D, 0, h, o.pitch, 1.1, .9 if not o.th else None, o.th, o.th_, 'x', c=-.10, up=0, mat='THATCH', par=0, thick=.50, wood=o.tb, raft=.55, wall=('SIDING', o.pl, 6) if not o.th else ('WOOD', SOOT, 0), go=.35)
    if o.pen: skirt(m, lod, x0 + o.pen, x1, -D, 0, h - .35, 1.25, .35, 'f', o.tile, wood=o.tb, raft=.55); lod < 2 and [post(m, lod, fr('f', 1.02), q, 0, h - .72, .12, .10, o.tb) for q in lin(x0 + o.pen + .1, x1 - .1, 3)]
    if a: jwalls(m, o, x1, x1 + a, -D + .8, -1.5, 2.7, 'rfb', win=[('f', 0, 1.4, a * .5, .9, 'g'), ('r', 2.6, 1.4, 1.4, .9, 'g')], cut='l'); troof(m, o, x1 + .02, x1 + a, -D + .8, -1.5, 2.7, .8, .6, 'x', th=0, pitch=.46, lo=True); lod < 2 and m.cyl((x1 + a - .8, 3, -D * .6), (x1 + a - .8, 5.2, -D * .6), .13, .13, 8 if lod == 0 else 5, 'METAL', IRON)
    else: firewood(m, lod, fr('l', x0), -6.4, -3.6, .02, 1.3, .06, .42, o.seed, .15)
    d = x0; e = 0
    for w, k, *v in o.front: e = d if k == 'door' else e; d += w
    lamps(m, (e + .05, h - .75, .45), r=.17, h=.44); centred(m, x0, x1 + a, D); m.boxes = [((x0 + x1) / 2, -D / 2, W / 2, D / 2, -2.5, h + 2)] + ([(x1 + a / 2, -D / 2 + .35, a / 2, D / 2 - 1.15, -2.5, 3)] if a else [])
family('hofa2', fa2, 'trad', 'fa,house', dict(FA, W=12.6, D=8.0, pitch=.98, th=.72, pen=0, front=[(2.4, 'pw'), (2.2, 'door', 20), sh(2.8), sh(2.8), (2.4, 'amado', FT)], tag=',large'),
    dict(), dict(mir=1, th=0, pitch=1.10, tb=FT2, pl=FPL2, W=11.6, front=[(2.0, 'amado', FT2), sh(2.8), sh(2.8), (2.2, 'door', 20), (1.8, 'pw')]), dict(ann=4.0, W=11.0, pl=FPL3, th_=THA2, front=[(3.0, 'lat', 15), (2.2, 'door', 20), gl(2.9, 4), sh(2.9)]),
    dict(mir=1, th=1, pitch=.90, W=10.0, tb=FT3, front=[(2.2, 'pw'), (2.0, 'door', 20), sh(2.9), sh(2.9)], tag=',small'), dict(ann=3.4, W=10.4, th=.6, pitch=1.04, th_=THA2, tb=FT2, front=[sh(2.7), sh(2.7), (2.2, 'door', 20), (2.8, 'pw')]), lo=3600)

def fa3(m, o): # one storey, L-shaped: boarded main house and a gabled wing standing forward, veranda in the corner
    lod = m.lod; W, D, w, e = o.W, o.D, o.wing, o.wd; x0 = -W / 2; x1 = -x0; z = -e; h = o.base + 2.6; P, Q = fr('f', z), fr('f', 0); a = x0 + w; c = x0 + w / 2
    jwalls(m, o, x0, x1, -D, z, h, win=[('r', 2.0, 1.55, 1.5, .9, 'g'), ('r', 4.4, 1.55, 1.1, .9, 'l'), ('l', 3.4, 1.55, 1.5, .9, 'g'), ('b', -2.2, 1.45, 1.8, 1.0, 'g'), ('b', 2.2, 1.45, 1.5, 1.0, 'g')]); fbays(m, o, P, a, o.front, h - .35)
    jwalls(m, o, x0, a, z - .3, 0, h, 'rfl', mid=2.55, cut='b', win=[('f', 0, 1.45, w * .52, 1.05, o.ww), ('l', 1.6, 1.55, 1.0, .9, 'l')]); T.roof(m, lod, x0, x1, -D, z, h, o.pitch, 1.0, .7, o.th, o.tile, 'x', up=.12 if o.th else 0, wood=o.tb, raft=.55, wall=('SIDING', o.pl, 6), rh=.40, rw=.17, lo=True)
    top, _, _ = T.roof(m, lod, x0, a, z - 3.2, 0, h, o.pitch * 1.02, .75, .8, 0, o.tile, 'z', up=0, wood=o.tb, raft=.55, wall=('SIDING', o.pl, 6), rh=.38, rw=.16, lo=True); beam(m, lod, Q, x0, a, h - .05, .2, .09, o.tb); g = w / 2 * o.pitch; lod < 2 and [post(m, lod, Q, c + k * w / 4, h, h + g * (1 - abs(k) / 2) - .1, .13, .05, o.tb) for k in (-1, 0, 1)]; beam(m, lod, Q, c - w / 4 - .1, c + w / 4 + .1, h + g * .45, .11, .07, o.tb)
    if o.log: firewood(m, lod, Q, x0 + .2, a - .2, .02, 1.05, .06, .40, o.seed, .15)
    d = a; k0 = 0
    for b in o.front: k0 = d if b[1] == 'door' else k0; d += b[0]
    lamps(m, (k0 + .05, h - .45, z + .45), r=.17, h=.44); centred(m, x0, x1, D); m.boxes = [(0, (z - D) / 2, W / 2, (D + z) / 2, -2.5, h + 1), (c, z / 2, w / 2, e / 2, -2.5, h + 1)]
family('hofa3', fa3, 'trad', 'fa,small,house', dict(FA, W=10.6, D=8.8, wing=4.2, wd=2.2, th=0, pitch=.50, low=1.45, ww='g', log=0, front=[(2.0, 'door', 18), sh(2.2), sh(2.2)]),
    dict(), dict(mir=1, th=.5, W=11.4, tb=FT2, pl=FPL2, log=1, wing=4.6, front=[gl(2.4, 6), gl(2.4, 3), (2.0, 'door', 18)]), dict(wd=2.8, W=9.8, pitch=.58, tb=FT3, pl=FPL3, tile=(.185, .190, .200), ww='l', front=[(2.0, 'door', 18), (3.6, 'lat', 14)]), dict(mir=1, wing=3.8, th=.45, base=.6, front=[(2.2, 'pw'), (2.0, 'door', 18), sh(2.6)]), dict(W=11.0, wing=4.4, log=1, pl=FPL2, tb=FT2, pitch=.46, front=[(2.0, 'door', 18), gl(4.6, 9)]), lo=3800, hi=5400)

def barn(m, o): # boarded barn, gable with the big doors to the yard; side: open lean-to with hay and logs
    lod = m.lod; W, D, a = o.W, o.D, o.ann; x0 = -(W + a) / 2; x1 = x0 + W; h = o.h; P = fr('f', 0); c = (x0 + x1) / 2; col = o.tb; th = o.mat == 'THATCH'; body(m, lod, x0, x1, -D, 0, h, 'SIDING', col, 2, .5, 3, (.62, .60, .56))
    for s, p, a0, a1 in (('f', 0, x0, x1), ('b', -D, -x1, -x0), ('l', x0, -D, 0), ('r', x1, 0, D)): lod < 2 and timber(m, lod, fr(s, p), a0, a1, .5, h, max(2, round((a1 - a0) / 3.0) + 1), (h - .08, 2.75 if h > 3 else 1.6), DK, .15, .06)
    ry, *_ = T.roof(m, lod, x0, x1, -D, 0, h, o.pitch, .85, .8, 0, o.th_ if th else o.tile, 'z', up=0, mat=o.mat, par=0 if th else 1, thick=.42 if th else .15, wood=DK, raft=.6, wall=('SIDING', col, 2), rh=.38, rw=.17, **({} if not th else dict(c=-.06, go=.3)), lo=True)
    dw = o.dw; qd(m, P, c - dw, c + dw, .06, 2.6, .05, 'SIDING', tuple(k * .72 for k in col), 2)
    if lod < 2: bx(m, P, c - dw - .3, c + dw + .3, 2.62, 2.80, 0, .16, 'WOOD', DK); [bx(m, P, q - .06, q + .06, .06, 2.6, .05, .10, 'WOOD', DK) for q in (c - dw + .06, c - .07, c + .07, c + dw - .06)]; [bx(m, P, c + s * dw / 2 - dw / 2 + .1, c + s * dw / 2 + dw / 2 - .1, y - .06, y + .06, .05, .09, 'WOOD', DK) for s in (-1, 1) for y in (.35, 1.35, 2.35)]; bx(m, P, c - 1.2, c + 1.2, -.5, .07, 0, .7, 'STONE', (.75, .73, .68), 2, 'bd')
    y = h + (.45 if h < 3.6 else .2); qd(m, P, c - .75, c + .75, y, y + 1.15, .03, 'WOOD', (.035, .026, .02)); lod < 2 and [bx(m, P, *q, 0, .09, 'WOOD', DK) for q in ((c - .85, c + .85, y - .12, y), (c - .85, c + .85, y + 1.15, y + 1.25), (c - .85, c - .75, y, y + 1.15), (c + .75, c + .85, y, y + 1.15))]; lod == 0 and [m.box((c - .45 + k * .45, y + .18, -.05), (.21, .17, .10), 'THATCH', (.95, .80, .52)) for k in range(3)]
    m.lights = [(c, 3.05, .55, 8, 5.2, 2.4, 9, .15)]; lod < 2 and (m.cyl((c, 3.05, .1), (c, 3.18, .5), .02, .02, 5, 'METAL', IRON), m.cyl((c, 3.02, .5), (c, 3.18, .5), .17, .04, 8, 'METAL', IRON), m.box((c, 3.0, .5), (.05, .04, .05), 'EMISSIVE', (1, .72, .42), 30))
    if a:
        yh = 2.55; Q = T.Slope(fr('r', x1 + a + .4), a + .4, yh - .15, .75, lambda t: .6, lambda t: D - .6, 0); Q.sheet(m, [0, 1], [0, 1], 'KAWARA', o.tile, 1); lod < 2 and Q.eave(m, lod, [0, 1], 'KAWARA', o.tile, .14, DK, 1, .7, False, under=.5)
        lod < 2 and [m.bx(x1 + a - .16, x1 + a, -.5, yh, q - .08, q + .08, 'WOOD', DK, 0, 'ud') for q in lin(-D + .9, -.9, 3)]; firewood(m, lod, fr('r', x1), 1.2, D * .55, .02, 1.6, .06, .5, o.seed, .16); r = random.Random(o.seed); [m.box((x1 + a * .55, .24 + (k // 3) * .44, -D * .62 - (k % 3) * 1.0 + r.uniform(-.05, .05)), (.36, .21, .46), 'THATCH', (.95, .80, .52), 0, r.uniform(-.08, .08)) for k in range(5 if lod == 0 else 0)]
    centred(m, x0, x1 + a, D); m.boxes = [(c, -D / 2, W / 2, D / 2, -2.5, h + 1.5)] + ([(x1 + .35, -D / 2, .35, D / 2 - 1, -.5, 1.8), (x1 + a - .08, -D / 2, .1, D / 2 - .8, -.5, 2.5)] if a else [])
BA = dict(FA, W=7.4, D=9.6, h=3.9, pitch=.62, mat='KAWARA', dw=1.5, tb=FT2)
for k, v in enumerate((dict(), dict(mir=1, ann=2.8, h=3.5, tb=FT3, W=6.8), dict(mat='THATCH', pitch=1.05, h=3.1, tb=FT, th_=THA2, W=7.8, D=8.8))): put('hofabarn' + 'abc'[k], barn, 'trad', 'fa,barn,large', SimpleNamespace(**{**dict(mir=0, seed=k * 9 + 5), **BA, **v}), (4600, 850, 60))
def shed(m, o): # tool shed: boards, sliding door, tiled single or double slope
    lod = m.lod; W, D, h = o.W, o.D, 2.25; P = fr('f', 0); x = W / 2; body(m, lod, -x, x, -D, 0, h, 'SIDING', o.tb, 2, .22, 3, (.62, .60, .56))
    lod < 2 and [timber(m, lod, fr(s, p), a0, a1, .22, h, 2, (h - .07,), DK, .11, .045) for s, p, a0, a1 in (('f', 0, -x, x), ('b', -D, -x, x), ('l', -x, -D, 0), ('r', x, 0, D))]
    if o.gab: T.roof(m, lod, -x, x, -D, 0, h, .52, .5, .4, 0, o.tile, 'x', up=0, wood=DK, raft=.5, wall=('SIDING', o.tb, 2), rh=.26, rw=.13, lo=True)
    else:
        Q = T.Slope(fr('f', .5), D + .9, h + .05, .95, lambda t: -x - .3, lambda t: x + .3, 0); Q.sheet(m, [0, 1], [0, 1], 'KAWARA', o.tile, 1); f = lambda z: h + .05 + (.5 - z) / (D + .9) * .95 - .12; lod < 2 and Q.eave(m, lod, [0, 1], 'KAWARA', o.tile, .12, DK, 1, .5, False, under=.5)
        for s in (-1, 1): m.poly([(s * x, h - .01, 0), (s * x, h - .01, -D), (s * x, f(-D), -D), (s * x, f(0), 0)][::s], 'SIDING', o.tb, 2)
        m.poly([(x, h - .01, -D), (-x, h - .01, -D), (-x, f(-D), -D), (x, f(-D), -D)], 'SIDING', o.tb, 2); m.poly([(-x, h - .01, 0), (x, h - .01, 0), (x, f(0), 0), (-x, f(0), 0)], 'SIDING', o.tb, 2)
    a = -x + .25 + .75; qd(m, P, a - .75, a + .75, .1, 1.98, .05, 'SIDING', tuple(k * .72 for k in o.tb), 2)
    if lod < 2: bx(m, P, a - .85, x - .2, 1.98, 2.10, 0, .12, 'WOOD', DK); [bx(m, P, a - .75, a + .75, y - .05, y + .05, .05, .085, 'WOOD', DK) for y in (.3, 1.75)]
    firewood(m, lod, P, a + .95, x - .1, .02, 1.15, .06, .36, o.seed, .15) if o.log else jwin(m, P, x - 1.0, x - .3, 1.05, 1.65, 'g', o); m.hx, m.hz = x, D / 2; m.boxes = None
for k, v in enumerate((dict(), dict(mir=1, gab=0, W=3.4, D=2.4, tb=FT3, log=0))): put('hofashed' + 'ab'[k], shed, 'trad', 'fa,shed,small', SimpleNamespace(**{**dict(mir=0, seed=k * 9 + 5, gab=1, log=1), **FA, **dict(W=4.0, D=2.8, tb=FT2), **v}), (2200, 500, 60))

# ============================================================ 5) plots. Pieces of a run lie along x from -1 to 1 (2 m) or -2 to 2 (4 m) and join end to end; gates are pieces of the same run, pillars stand on its joints
def part(name, make, tags, hx, hz, boxes=None, breaks=0, lim=(2400, 290), **k):
    def f(m, o): make(m, m.lod); m.hx, m.hz = hx, hz; m.boxes = boxes
    put('ho' + name, f, 'prop', tags, None, lim, 2, True, breaks, (45, 170, 600), **k)
IRONG, RB, CDR, GREY = (.030, .034, .032), (.40, .33, .22), (.36, .215, .115), (.52, .52, .49)
def pillar(m, x, z, w, h, mat, col, par, cap, over=.05, peak=.10): # with a cap that runs up to a point
    m.bx(x - w, x + w, -.6, h, z - w, z + w, mat, col, par, 'ud'); c = w + over; m.bx(x - c, x + c, h, h + .08, z - c, z + c, *cap); T = (x, h + .08 + peak, z); q = [(x - c, h + .08, z + c), (x + c, h + .08, z + c), (x + c, h + .08, z - c), (x - c, h + .08, z - c)]; [m.poly([q[k], q[(k + 1) % 4], T], *cap) for k in range(4)]
LIME = ('SIDING', STONEC, 6)
def brun(m, a0, a1): m.bx(a0, a1, -.6, .16, -.15, .15, 'SIDING', tuple(c * .86 for c in BK), 5, 'd'); m.bx(a0, a1, .16, .92, -.11, .11, 'SIDING', BK, 5, 'ud'); m.bx(a0, a1, .92, .99, -.16, .16, *LIME)
def brwall(m, l): brun(m, -1, 1)
def brpillar(m, l): pillar(m, 0, 0, .20, 1.22, 'SIDING', BK2, 5, LIME)
def brgate(m, l): # iron garden gate between two pillars
    [pillar(m, s * .80, 0, .20, 1.22, 'SIDING', BK2, 5, LIME) for s in (-1, 1)]; [m.bx(-.57, .57, y, y + .035, -.018, .018, 'METAL', IRONG) for y in (.14, .84)]; n = 9 if l == 0 else 5
    for k in range(n): x = -.555 + 1.11 * k / (n - 1); t = 1.0 + .12 * sin(pi * k / (n - 1)); m.cyl((x, .08, 0), (x, t, 0), .011, .011, 5 if l == 0 else 3, 'METAL', IRONG); l == 0 and m.cyl((x, t, 0), (x, t + .07, 0), .020, .002, 5, 'METAL', IRONG)
    l == 0 and (m.box((.50, .72, .03), (.05, .07, .02), 'METAL', IRONG), [m.box((-.585, y, 0), (.03, .02, .02), 'METAL', IRONG) for y in (.25, .80)])
def letter(m, l, col, H, wood=None, roof=None): # letter box on a post
    w = wood or ('METAL', IRONG); m.bx(-.035, .035, -.4, H, -.035, .035, *w, 0, 'ud'); m.bx(-.14, .14, H, H + .30, -.19, .19, *(wood or ('METAL', col))); f = F(m, 'f', .19); f.box(-.10, .10, H + .20, H + .23, 0, .012, 'METAL', (.012, .012, .013)); l == 0 and f.box(-.07, .07, H + .06, H + .12, 0, .010, 'METAL', (.62, .48, .22))
    for k in (1, -1): m.poly([(k * .19, H + .285, .24), (k * .19, H + .285, -.24), (0, H + .40, -.24), (0, H + .40, .24)][::k], *(roof or ('METAL', col))); m.poly([(k * .19, H + .27, .24), (k * .19, H + .27, -.24), (0, H + .385, -.24), (0, H + .385, .24)][::-k], *(roof or ('METAL', col)))
    [m.poly([(-.14 * k, H + .299, z), (.14 * k, H + .299, z), (0, H + .37, z)], *(wood or ('METAL', col))) for z, k in ((.188, 1), (-.188, -1))]
part('brwall', brwall, 'br,wall,run2', 1, .16); part('brpillar', brpillar, 'br,pillar', .25, .25); part('brgate', brgate, 'br,gate,run2', 1.05, .25, [(-.8, 0, .2, .2, -.5, 1.3), (.8, 0, .2, .2, -.5, 1.3), (0, 0, .6, .05, 0, 1.1)])
part('brletter', lambda m, l: letter(m, l, (.020, .045, .032), .86), 'br,letter', .2, .25, breaks=5)

def jpwall(m, l): T.tilewall(m, l, fr('f', 0), -1, 1, 1.55, PLA)
def jpgate(m, l): # roofed gate with two barred leaves in a piece of the plaster wall
    [T.tilewall(m, l, fr('f', 0), *q, 1.55, PLA) for q in ((-2, -1.36), (1.36, 2))]; m.w = 3; T.gateroof(m, l, 0, 0, 1.25, 2.45, 1.05, T1, TK); m.w = 1
    for s in (-1, 1): a0, a1 = sorted((s * .01, s * 1.17)); m.bx(a0, a1, .08, .95, -.03, .03, 'SIDING', TB, 2); [m.bx(a0, a1, y, y + .09, -.04, .04, 'WOOD', TK) for y in (.95, 1.78)]; [m.bx(q - .02, q + .02, 1.04, 1.78, -.02, .02, 'WOOD', TK, 0, 'ud') for q in lin(a0 + .03, a1 - .03, 9 if l == 0 else 5)]
    lantern(m, l, .0, 2.12, .42, .16, .40, GOLD, 46); m.lights = [(0, 1.8, .75, *P1, 10, .18)]
def jpbamboo(m, l): m.add(T.pbamboo(l))
def jpsteps(m, l): # stepping stones, 4 m along z
    r = random.Random(71)
    for k in range(6): x, z, a = r.uniform(-.13, .13) + (.16 if k & 1 else -.16), -1.67 + k * .667, r.uniform(.25, .31); n = 9 if l == 0 else 6; e = r.uniform(.8, 1.0); q = [(x + cos(2 * pi * i / n) * a * r.uniform(.92, 1.06), z - sin(2 * pi * i / n) * a * e) for i in range(n)]; m.mesh([(u, -.12, v) for u, v in q] + [(u, .045, v) for u, v in q] + [(x + (u - x) * .88, .062, z + (v - z) * .88) for u, v in q], [(i + j * n, (i + 1) % n + j * n, (i + 1) % n + (j + 1) * n, i + (j + 1) * n) for j in (0, 1) for i in range(n)] + [tuple(range(2 * n, 3 * n))], 'ROCK', dye(GREY, r.uniform(.9, 1.1)), 0, False)
def boulder(m, x, z, a, h, r, l): # flat-topped stone
    n = 8 if l == 0 else 5; o = r.uniform(0, 1); g = dye(GREY, r.uniform(.8, 1.08)); R = [[(x + cos(o + 2 * pi * i / n) * a * k * r.uniform(.88, 1.1), y * h, z - sin(o + 2 * pi * i / n) * a * k * r.uniform(.8, 1.0)) for i in range(n)] for y, k in ((-.6, .95), (.45, 1.02), (.85, .8), (1, .45))]
    m.mesh(sum(R, []), [(i + j * n, (i + 1) % n + j * n, (i + 1) % n + (j + 1) * n, i + (j + 1) * n) for j in range(3) for i in range(n)] + [tuple(range(3 * n, 4 * n))], 'ROCK', g, 0, False)
def jppond(m, l): # small pond edged with boulders; the water stands just above the lawn, since the ground cannot be cut
    r = random.Random(72); n = 20 if l == 0 else 11; E = [(cos(t) * (1.55 + .22 * sin(2 * t + .6)), -sin(t) * (1.02 + .16 * cos(3 * t))) for t in (2 * pi * k / n for k in range(n))]; m.w = 9; m.poly([(x, .055, z) for x, z in E], 'WATER'); m.w = 1; [boulder(m, x * 1.06, z * 1.06, r.uniform(.24, .36), r.uniform(.15, .34), r, l) for x, z in E]
    if l == 0:
        for k in range(5): x, z, a = r.uniform(-.9, .9), r.uniform(-.5, .5), r.uniform(0, 6.28); d = V(cos(a), 0, sin(a)); w = V(-d.z, 0, d.x); c = V(x, .058, z); m.poly([c + d * .17, c - w * .045 + d * .04, c - d * .13, c + w * .045 + d * .04][::1 if (d.cross(w)).y < 0 else -1], 'SIDING', ((.85, .30, .06), (.80, .76, .68))[k & 1], 6)
        S.leaves(m, (-1.75, .42, -.75), (.42, .40, .36), 60, .24, (.24, .33, .17), 5); S.leaves(m, (1.70, .30, .62), (.32, .28, .30), 40, .20, (.27, .36, .19), 6)
def jpgravel(m, l): # raked gravel 4 x 3 m in a timber edge with three stones and moss
    m.poly([(-1.95, .035, 1.45), (1.95, .035, 1.45), (1.95, .035, -1.45), (-1.95, .035, -1.45)], 'SAND', (.66, .65, .61)); [m.bx(*q, 'WOOD', TK, 0, 'd') for q in ((-2, 2, -.2, .075, 1.43, 1.5), (-2, 2, -.2, .075, -1.5, -1.43), (-2, -1.93, -.2, .075, -1.43, 1.43), (1.93, 2, -.2, .075, -1.43, 1.43))]; r = random.Random(73); [boulder(m, *q, r, l) for q in ((-.85, -.45, .46, .62), (-.25, -.72, .30, .34), (1.05, .45, .36, .28))]
    l == 0 and [m.bx(-1.92, 1.92, .035, .044, z - .02, z + .02, 'SAND', (.58, .57, .53), 0, 'dlr') for z in lin(-1.3, 1.3, 13) if not -1.1 < z < .0 and not .1 < z < .85]
    S.leaves(m, (-1.0, .16, .05), (.42, .12, .24), 46 if l == 0 else 8, .14 if l == 0 else .3, (.26, .34, .14), 9)
part('jpwall', jpwall, 'jp,wall,run2', 1, .49, [(0, 0, 1, .22, -.5, 1.8)]); part('jpgate', jpgate, 'jp,gate,run4', 2, .9, [(-1.65, 0, .35, .22, -.5, 1.8), (1.65, 0, .35, .22, -.5, 1.8), (0, 0, 1.25, .08, 0, 2)]); part('jpbamboo', jpbamboo, 'jp,fence,run2', 1, .08, breaks=5)
part('jplantern', lambda m, l: (stonelamp(m, l, 0, 0, 1.0), setattr(m, 'lights', [(0, 1.05, .35, 9, 5, 2, 7, .15)])), 'jp,garden,lantern', .42, .42, [(0, 0, .28, .28, -.2, 1.6)], 8); part('jpsteps', jpsteps, 'jp,garden,path', .5, 2, []); part('jppond', jppond, 'jp,garden,pond', 2.05, 1.5, [(0, 0, 1.7, 1.1, -.2, .25)]); part('jpgravel', jpgravel, 'jp,garden,gravel', 2, 1.5, [(-.75, -.5, .55, .4, 0, .5)])
part('jpletter', lambda m, l: letter(m, l, TB, .92, ('WOOD', TB), ('KAWARA', T1)), 'jp,letter', .2, .25, breaks=5)

REND, CAPC = ('SIDING', REN, 6), ('CONCRETE', (.60, .57, .51))
def viwall(m, l): m.bx(-1, 1, -.6, .84, -.11, .11, *REND, 'ud'); m.bx(-1, 1, .84, .90, -.15, .15, *CAPC)
def vipillar(m, l): m.bx(-.21, .21, -.6, 1.22, -.21, .21, *REND, 'ud'); m.bx(-.25, .25, 1.22, 1.29, -.25, .25, *CAPC); f = F(m, 'f', .21); f.box(-.05, .05, .82, 1.04, 0, .07, 'METAL', FRAME); f.box(-.035, .035, .80, .82, .01, .06, 'EMISSIVE', GOLD, 40, 't'); m.lights = [(0, .72, .32, 8, 5, 2.4, 6, .08)]
def viscreen(m, l): # cedar slats on charcoal posts, seen from both sides
    [m.bx(x - .035, x + .035, -.5, 1.74, -.035, .035, 'METAL', FRAME, 0, 'd') for x in ((-.96, .0) if l == 0 else (-.96,))]; n, r = (14 if l == 0 else 8), random.Random(74); g = 1.62 / n
    for k in range(n): c = dye(CDR, r.uniform(.86, 1.12)); m.bx(-1, 1, .08 + k * g, .08 + k * g + g * .82, .036, .060, 'WOOD', c)
def lounger(m, x, z, l): # head towards -z
    [m.bx(x + s * .30 - .03, x + s * .30 + .03, .52, .60, z - .30, z + .95, 'WOOD', CDR) for s in (-1, 1)]; m.bx(x - .27, x + .27, .60, .70, z - .28, z + .95, *REND); a, b = V(x, .60, z - .28), V(x, 1.08, z - .86); n = V(0, .77, .64) * .10; q = lambda s, p: tuple(p + V(s * .27, 0, 0)); A0, B0, A1, B1 = a, b, a + n, b + n
    for F_ in ([(-1, A1), (1, A1), (1, B1), (-1, B1)], [(-1, B0), (1, B0), (1, A0), (-1, A0)], [(-1, B1), (1, B1), (1, B0), (-1, B0)], [(1, A1), (1, A0), (1, B0), (1, B1)], [(-1, A0), (-1, A1), (-1, B1), (-1, B0)]): m.poly([q(*e) for e in F_], *REND)
    [m.bx(x + s * .30 - .03, x + s * .30 + .03, .30, .52, z + w - .03, z + w + .03, 'WOOD', CDR, 0, 'ud') for s in (-1, 1) for w in ((-.24, .88) if l == 0 else ())]
def videck(m, l): # 5 x 3.4 m of cedar with two loungers, a side table and a plant
    r = random.Random(75); n = 24 if l == 0 else 1; w = 5 / n; [m.bx(-2.5 + k * w, -2.5 + (k + 1) * w - (.012 if l == 0 else 0), .18, .30, -1.7, 1.7, 'WOOD', dye(CDR, r.uniform(.88, 1.1)), 0, 'd') for k in range(n)]; m.bx(-2.42, 2.42, -.4, .18, -1.62, 1.62, 'WOOD', (.05, .04, .035), 0, 'ud'); m.bx(-.7, .7, -.4, .15, 1.7, 2.05, 'WOOD', CDR, 0, 'db')
    lounger(m, -1.0, -.05, l); lounger(m, .55, -.05, l); m.cyl((-.22, .30, -.1), (-.22, .62, -.1), .05, .05, 6, 'METAL', FRAME); m.cyl((-.22, .62, -.1), (-.22, .65, -.1), .24, .24, 14 if l == 0 else 7, 'WOOD', CDR); olive(m, 1.95, .30, -1.15, 1.1, 1)
def vipool(m, l): # 7 x 3.6 m, raised by a step: the water stands above the lawn, since the ground cannot be cut
    pa = ('STONE', PAVE, 2); X, Z, x, z = 3.5, 1.8, 3.1, 1.4; [m.bx(*q, *pa, 'd') for q in ((-X, X, -.4, .24, z, Z), (-X, X, -.4, .24, -Z, -z), (-X, -x, -.4, .24, -z, z), (x, X, -.4, .24, -z, z))]; m.w = 9; m.poly([(-x, .16, z), (x, .16, z), (x, .16, -z), (-x, .16, -z)], 'WATER', (.55, .95, 1)); m.w = 1
    for s in (-1, 1): m.tube([(2.86, .12, s * .24), (2.9, .72, s * .24), (3.08, .86, s * .24), (3.3, .74, s * .24), (3.34, .24, s * .24)], .020, 6 if l == 0 else 4, 'METAL', (.75, .75, .74))
    l == 0 and [m.box((q, .12, -1.394), (.10, .03, .008), 'EMISSIVE', (.45, .85, 1), 40) for q in (-1.8, 0, 1.8)]; m.lights = [(0, .55, -.6, 1.6, 4.2, 5.2, 7, .3)]
def vicarport(m, l): carport(m, -1.7, 1.7, -2.7, 2.7, 2.35, True, 'l'); l == 0 and [m.bx(x - .05, x + .05, 2.18, 2.35, -2.6, 2.6, 'WOOD', CDR, 0, 'u') for x in (-.6, .6)]; m.bx(-1.62, 1.62, -.4, .035, -2.6, 2.7, 'STONE', PAVE, 2, 'd'); m.bx(-.5, .5, 2.325, 2.345, -.04, .04, 'EMISSIVE', GOLD, 40, 'u'); m.lights = [(0, 2.2, 0, 11, 7, 3.6, 9, .2)]
def viletter(m, l): m.bx(-.16, .16, -.4, 1.10, -.09, .09, *REND, 'd'); m.bx(-.19, .19, 1.10, 1.15, -.12, .12, *CAPC); f = F(m, 'f', .09); f.box(-.12, .12, .72, 1.0, 0, .025, 'METAL', FRAME); l == 0 and (f.box(-.09, .09, .92, .945, .025, .034, 'METAL', (.45, .45, .44)), f.box(-.09, .09, .50, .62, 0, .015, 'WOOD', CDR))
part('viwall', viwall, 'vi,wall,run2', 1, .15); part('vipillar', vipillar, 'vi,pillar', .25, .25); part('viscreen', viscreen, 'vi,fence,run2', 1, .07, breaks=6); part('videck', videck, 'vi,garden,deck', 2.5, 1.7, [(0, 0, 2.5, 1.7, -.4, .3)]); part('vipool', vipool, 'vi,garden,pool', 3.5, 1.8, [(0, 0, 3.5, 1.8, -.4, .24)])
part('vicarport', vicarport, 'vi,carport', 1.72, 2.72, [(0, -2.6, 1.6, .06, 0, 2.4), (-1.6, -.9, .06, 1.7, 0, 2.4), (1.58, 2.58, .07, .07, 0, 2.4), (-1.58, 2.58, .07, .07, 0, 2.4), (1.58, -2.58, .07, .07, 0, 2.4)]); part('viletter', viletter, 'vi,letter', .19, .12, breaks=7)

RAIL = (.27, .225, .18)
def fafence(m, l): # posts at the left end and in the middle, so that pieces join up
    r = random.Random(76)
    for x in (-.95, .05): m.bx(x - .055, x + .055, -.6, 1.16, -.055, .055, 'WOOD', dye(RAIL, r.uniform(.85, 1.1)), 0, 'd')
    for y in (.34, .68, 1.0): m.bx(-1, 1, y - .055, y + .055, .056, .092, 'WOOD', dye(RAIL, r.uniform(.9, 1.15)), 0)
def fagate(m, l): # field gate of 3.4 m in the same fence, one leaf with a brace
    [m.bx(x - .09, x + .09, -.7, 1.42, -.09, .09, 'WOOD', RAIL, 0, 'd') for x in (-1.85, 1.85)]; [m.bx(-1.72, 1.72, y - .045, y + .045, -.02, .02, 'WOOD', RAIL) for y in (.22, .46, .70, .94, 1.20)]; [m.bx(x - .05, x + .05, .14, 1.28, .021, .055, 'WOOD', RAIL) for x in (-1.66, 0, 1.66)]; [m.bx(a, b, y - .055, y + .055, .056, .092, 'WOOD', RAIL) for a, b in ((-2, -1.941), (1.941, 2)) for y in (.34, .68, 1.0)]
    for s in (-1, 1): a, b = V(s * 1.6, .20, -.04), V(s * .06, 1.20, -.04); d = (b - a).normalized(); w = V(-d.y, d.x, 0) * .045; q = [a - w, b - w, b + w, a + w]; m.poly([tuple(p) for p in (q[::-1] if s < 0 else q)], 'WOOD', RAIL); m.poly([tuple(p + V(0, 0, .018)) for p in (q if s < 0 else q[::-1])], 'WOOD', RAIL)
    l == 0 and [m.box((-1.74, y, 0), (.05, .025, .03), 'METAL', IRON) for y in (.30, 1.12)]
def falogs(m, l): # log pile under its own small roof
    [m.bx(x - .05, x + .05, -.4, 1.62 if z < 0 else 1.78, z - .05, z + .05, 'WOOD', RAIL, 0, 'ud') for x in (-1.15, 1.15) for z in (-.36, .36)]; firewood(m, l, fr('f', -.31), -1.08, 1.08, .06, 1.30, 0, .60, 77, .15); m.bx(-1.08, 1.08, .06, 1.33, -.33, -.31, 'WOOD', (.10, .072, .05), 0, 'd') if l else [m.poly([(x + cos(a + 2 * pi * q / 5) * -k, y + sin(a + 2 * pi * q / 5) * k, -.34) for q in range(5)], 'WOOD', (.44 * g, .31 * g, .19 * g)) for r in (random.Random(78),) for j in range(8) for i in range(13) for x, y, k, a, g in ((-.98 + i * .16 + (j & 1) * .07, .15 + j * .155, r.uniform(.058, .076), r.uniform(0, 2), r.uniform(.7, 1.15)),)]
    f = lambda z, d: 1.70 + z * .22 + d; z0, z1 = -.62, .66; m.poly([(-1.35, f(z1, .07), z1), (1.35, f(z1, .07), z1), (1.35, f(z0, .07), z0), (-1.35, f(z0, .07), z0)], 'KAWARA', T1, 1, [(0, 0), (2.7, 0), (2.7, 1.3), (0, 1.3)]); m.poly([(-1.35, f(z0, 0), z0), (1.35, f(z0, 0), z0), (1.35, f(z1, 0), z1), (-1.35, f(z1, 0), z1)], 'WOOD', DK)
    [m.poly([(-1.35 * k, f(z, 0), z), (1.35 * k, f(z, 0), z), (1.35 * k, f(z, .07), z), (-1.35 * k, f(z, .07), z)], 'WOOD', DK) for z, k in ((z1, 1), (z0, -1))]; [m.poly([(x, f(z1, 0), z1), (x, f(z0, 0), z0), (x, f(z0, .07), z0), (x, f(z1, .07), z1)][::k], 'WOOD', DK) for x, k in ((1.35, 1), (-1.35, -1))]
def fabarrow(m, l): # wooden wheelbarrow, handles towards +z
    n = 14 if l == 0 else 8; m.cyl((-.035, .22, -.62), (.035, .22, -.62), .22, .22, n, 'RUBBER', WHITE, 1); m.cyl((-.045, .22, -.62), (.045, .22, -.62), .14, .14, n, 'METAL', (.30, .29, .27)); W_ = (.30, .22, .15)
    for s in (-1, 1): m.tube([(s * .10, .22, -.70), (s * .24, .40, .15), (s * .30, .58, .85)], .024, 6 if l == 0 else 4, 'WOOD', W_); m.bx(s * .27 - .02, s * .27 + .02, 0, .46, .26, .30, 'WOOD', W_)
    lo, hi = [(-.20, .40, .28), (.20, .40, .28), (.17, .34, -.34), (-.17, .34, -.34)], [(-.34, .68, .42), (.34, .68, .42), (.29, .70, -.52), (-.29, .70, -.52)]; m.poly(lo, 'WOOD', W_); m.poly([(x, y - .02, z) for x, y, z in lo][::-1], 'WOOD', W_)
    for k in range(4): j = (k + 1) % 4; m.poly([lo[k], lo[j], hi[j], hi[k]], 'WOOD', W_); m.poly([(hi[k][0] * .95, hi[k][1], hi[k][2] * .95), (hi[j][0] * .95, hi[j][1], hi[j][2] * .95), (lo[j][0] * .95, lo[j][1] + .01, lo[j][2] * .95), (lo[k][0] * .95, lo[k][1] + .01, lo[k][2] * .95)], 'WOOD', (.22, .16, .11))
def fabench(m, l): # garden bench of oak
    c = (.33, .245, .165); [m.bx(-.75, .75, .43, .47, z - .055, z + .055, 'WOOD', c) for z in (-.14, -.01, .12)]; [m.bx(-.75, .75, y, y + .10, -.27, -.235, 'WOOD', c) for y in (.60, .76)]
    for x in (-.62, .62): m.bx(x - .035, x + .035, -.1, .43, .08, .15, 'WOOD', c, 0, 'd'); m.bx(x - .035, x + .035, -.1, .88, -.315, -.27, 'WOOD', c, 0, 'd'); m.bx(x - .035, x + .035, .36, .43, -.27, .08, 'WOOD', c, 0, 'fb'); l == 0 and (m.bx(x - .035, x + .035, .62, .66, -.27, .17, 'WOOD', c), m.bx(x - .03, x + .03, .47, .62, .09, .14, 'WOOD', c, 0, 'ud'))
part('fafence', fafence, 'fa,fence,run2', 1, .09, breaks=9); part('fagate', fagate, 'fa,gate,run4', 2, .09, [(-1.85, 0, .1, .1, -.5, 1.4), (1.85, 0, .1, .1, -.5, 1.4), (0, 0, 1.75, .05, .1, 1.3)], breaks=10); part('falogs', falogs, 'fa,garden,logs', 1.35, .66, [(0, 0, 1.2, .4, -.2, 1.7)]); part('fabarrow', fabarrow, 'fa,garden,barrow', .35, .9, breaks=4)
part('fabench', fabench, 'fa,br,garden,bench', .75, .32, [(0, -.05, .75, .25, 0, .8)], 6); part('faletter', lambda m, l: letter(m, l, FT2, .90, ('WOOD', FT2), ('KAWARA', T1)), 'fa,letter', .2, .25, breaks=5)

def hedge(m, l): # clipped, 1.25 m high; the leaves of one piece reach into the next
    c = (.25, .34, .18); S.hedge(m, -1, 1, -.32, .32, -.3, 1.25, c, 720, .20, 9); m.f = [f if k > 4 else (f[0], f[1], tuple(q * .84 for q in c)) + tuple(f[3:]) for k, f in enumerate(m.f)]
def table(m, l): # round garden table with four chairs
    n = 18 if l == 0 else 8; c = (.35, .26, .175); m.cyl((0, .70, 0), (0, .735, 0), .55, .55, n, 'WOOD', c); m.cyl((0, .03, 0), (0, .70, 0), .035, .035, 6, 'METAL', IRON); m.cyl((0, -.05, 0), (0, .03, 0), .26, .22, n, 'METAL', IRON)
    for k in range(4):
        q = G(l); q.bx(-.21, .21, .43, .46, -.20, .20, 'WOOD', c); q.bx(-.21, .21, .66, .86, -.225, -.20, 'WOOD', c); [q.bx(x - .013, x + .013, -.05, .86 if z < 0 else .43, z - .013, z + .013, 'METAL', IRON, 0, 'd') for x in (-.19, .19) for z in (-.185, .185)]; a = k * pi / 2 + .35 + (.12 if k == 2 else 0); d = .80 if k != 1 else .95; m.add(q, (-sin(a) * d, 0, -cos(a) * d), a)
def pole(m, l): # tarred wooden pole. Cables along z hang at the points of sbpole: power x -.9, 0, .9 at y 10.07 and 9.27, z .145 (upper middle z 0); telephone (0, 7.10, .16), (0, 6.70, .16)
    n = 12 if l == 0 else 7; c, a = (.20, .15, .11), (.27, .21, .16); m.w = 4; m.cyl((0, -.7, 0), (0, 9.88, 0), .165, .105, n, 'WOOD', c); m.w = 1; m.cyl((0, 9.88, 0), (0, 9.93, 0), .13, .04, n, 'GALV')
    for y in (9.82, 9.02): m.bx(-1.05, 1.05, y - .055, y + .055, .10, .19, 'WOOD', a); [S.insulator(m, x, y + .055, .185) for x in ((-.9, .9) if y > 9.5 else (-.9, 0, .9))]; l == 0 and [m.tube([(s * .62, y - .04, .145), (s * .06, y - .55, .13)], .017, 4, 'GALV') for s in (-1, 1)]
    S.insulator(m, 0, 9.90, .17, 0); [m.bx(-.13, .13, y - .04, y + .04, .09, .165, 'WOOD', a) for y in (7.1, 6.7)]
    m.tube([(0, 4.85, .13), (0, 5.15, .42), (0, 5.12, .80)], .02, 6 if l == 0 else 4, 'GALV'); m.cyl((0, 5.14, .80), (0, 4.98, .80), .05, .21, 12 if l == 0 else 6, 'METAL', (.10, .15, .13)); m.cyl((0, 5.01, .80), (0, 4.90, .80), .055, .035, 8 if l == 0 else 5, 'EMISSIVE', GOLD, 80); m.lights = [(0, 4.82, .80, 17, 10.5, 4.6, 13, .2)]
    if l == 0: [m.cyl((0, 2.6 + k * .45, 0), ((.28 if k & 1 else -.28), 2.6 + k * .45, 0), .012, .012, 5, 'GALV') for k in range(9)]; [m.cyl((0, y, 0), (0, y + .05, 0), .169 - y * .0057, .169 - y * .0057, 12, 'GALV') for y in (3.6, 6.3)]
part('hedge', hedge, 'br,vi,fa,jp,hedge,run2', 1, .34); part('table', table, 'br,vi,garden,table', 1.15, 1.15, breaks=5); part('pole', pole, 'jp,fa,pole', 1.05, 1.0, [(0, 0, .17, .17, -.6, 9.8)])


done()
