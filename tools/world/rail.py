# The railway: trains, track, rail bridges, level crossing, stations. Built by tools/world/build.sh rail
# One frame for everything that touches the line: y = 0 is the TOP OF RAIL, the line runs along z, double track has its centres at x = -2 and x = +2,
# single track at x = 0, the formation (top of a bridge deck, bottom of the ballast) is at y = -0.55, platforms are 0.95 above the rail with their edge 1.6 m from the track centre.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from math import sin, cos, pi, hypot, sqrt
WHITE, STEEL, DARK, BLACK, YEL = (.80, .81, .80), (.50, .52, .54), (.10, .105, .11), (.018, .018, .02), (.80, .50, .02)
RED, CREAM, GREEN, CONC, WARM = (.52, .018, .022), (.72, .62, .40), (.035, .20, .10), (.44, .44, .42), (1, .80, .54)
BED, GAUGE, TRACK, EDGE, PLAT = -.55, 1.067, 2.0, 3.6, .95
DAY = 256 # added to the brightness of EMISSIVE: shines by day too

# ------------------------------------------------------------ shapes
def sym(right): return list(right) + [(-x, y) for x, y in reversed(right) if abs(x) > 1e-6]  # right side from bottom to top -> closed profile, counter-clockwise from +z
def ext(m, prof, z0, z1, mat, col=(1, 1, 1), par=0, caps=True, smooth=False, skip=()): # closed profile (x, y) drawn along z
    for i, a in enumerate(prof):
        if i not in skip: b = prof[(i + 1) % len(prof)]; m.poly([(*a, z1), (*a, z0), (*b, z0), (*b, z1)], mat, col, par, None, smooth)
    if caps: m.poly([(x, y, z1) for x, y in prof], mat, col, par); m.poly([(x, y, z0) for x, y in reversed(prof)], mat, col, par)
def exx(m, prof, x0, x1, mat, col=(1, 1, 1), par=0, caps=True, smooth=False, skip=()): # closed profile (z, y), clockwise from +x, drawn along x
    for i, a in enumerate(prof):
        if i not in skip: b = prof[(i + 1) % len(prof)]; m.poly([(x0, a[1], a[0]), (x1, a[1], a[0]), (x1, b[1], b[0]), (x0, b[1], b[0])], mat, col, par, None, smooth)
    if caps: m.poly([(x1, y, z) for z, y in reversed(prof)], mat, col, par); m.poly([(x0, y, z) for z, y in prof], mat, col, par)
def beam(m, a, b, w, h, mat, col=(1, 1, 1), par=0, caps=True): # bar from a to b, w wide, h high
    a, b = V(*a), V(*b); d = (b - a).normalized(); u = (d.cross(V(0, 1, 0)) if abs(d.y) < .98 else V(1, 0, 0)).normalized(); n = u.cross(d); q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; A_, B_ = [[p + u * i * w / 2 + n * j * h / 2 for i, j in q] for p in (a, b)]
    for i in range(4): k = (i + 1) % 4; m.poly([B_[i], B_[k], A_[k], A_[i]], mat, col, par)
    if caps: m.poly(A_, mat, col, par); m.poly(B_[::-1], mat, col, par)
def ibeam(m, a, b, w, h, mat, col=(1, 1, 1), par=0, t=.03): # rolled or built-up section: two flanges and a web
    a, b = V(*a), V(*b); d = (b - a).normalized(); u = (d.cross(V(0, 1, 0)) if abs(d.y) < .98 else V(1, 0, 0)).normalized(); n = u.cross(d)
    for s in (-1, 1): o = n * s * (h / 2 - t / 2); beam(m, a + o, b + o, w, t, mat, col, par)
    beam(m, a, b, t * .7, h - 2 * t + .002, mat, col, par, False)
def quad(m, p, mat, col=(1, 1, 1), par=0, uv=None): m.poly(p, mat, col, par, uv)
def panel(m, x, y, z, w, h, mat, col=(1, 1, 1), par=0, side='f', uv=None): # upright rectangle centred on (x, y, z), facing side
    s, c = {'f': ((1, 0, 0), 1), 'b': ((-1, 0, 0), 1), 'r': ((0, 0, -1), 1), 'l': ((0, 0, 1), 1)}[side]; q = V(*s) * w / 2; o = V(x, y, z); e = V(0, h / 2, 0); m.poly([o - q - e, o + q - e, o + q + e, o - q + e], mat, col, par, uv or [(0, 0), (w, 0), (w, h), (0, h)])
def sign(m, x, y, z, w, h, kind, i, glow=0, side='f'): panel(m, x, y, z, w, h, 'SIGN', (1, 1, 1), glow, side, sign_uv(kind, i))
def pane(m, x, y, z, w, h, side='f', seed=0): panel(m, x, y, z, w, h, 'HOUSEWIN', (1, 1, 1), housewin(min(w, 6.2), min(h, 6.2), seed), side, [(0, 0), (min(w, 6.2), 0), (min(w, 6.2), min(h, 6.2)), (0, min(h, 6.2))])
GLYPHS = {}
def glyphs(s, res=2): # letters as flat triangles, 1 high, centred
    if (s, res) not in GLYPHS:
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = res; ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob); bpy.context.view_layer.update(); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); P = [v.co.copy() for v in me.vertices]; T = [tuple(t.vertices) for t in me.loop_triangles]
        T = [t if (P[t[1]] - P[t[0]]).cross(P[t[2]] - P[t[0]]).z > 0 else t[::-1] for t in T]; ys = [p.y for p in P] or [0]; xs = [p.x for p in P] or [0]; k = 1 / max(.001, max(ys) - min(ys)); cy, cx = (max(ys) + min(ys)) / 2, (max(xs) + min(xs)) / 2; GLYPHS[(s, res)] = ([((p.x - cx) * k, (p.y - cy) * k) for p in P], T); bpy.data.objects.remove(ob)
    return GLYPHS[(s, res)]
def text(m, s, x, y, z, h, mat='METAL', col=(.02, .02, .02), par=0, side='f', res=1, wide=None):
    P, T = glyphs(s, res); k = h
    if wide and P: k = min(h, wide / (max(p[0] for p in P) - min(p[0] for p in P)))
    f = {'f': lambda a, b: (x + a, y + b, z), 'b': lambda a, b: (x - a, y + b, z), 'r': lambda a, b: (x, y + b, z - a), 'l': lambda a, b: (x, y + b, z + a)}[side]; m.mesh([f(a * k, b * k) for a, b in P], T, mat, col, par, False)
def rail_(m, pts, r, mat, col, n=6): m.tube(pts, r, n, mat, col)
def fence_bars(m, a, b, y0, y1, step, mat, col, r=.012, post=2.0): # upright bars between two rails from a to b (x, z)
    a, b = V(a[0], 0, a[1]), V(b[0], 0, b[1]); L = (b - a).length; n = max(1, round(L / step)); k = max(1, round(L / post))
    for y in (y0 + .08, y1): beam(m, a + V(0, y, 0), b + V(0, y, 0), .05, .04, mat, col)
    for i in range(n + 1): p = a.lerp(b, i / n); beam(m, p + V(0, y0 + .08, 0), p + V(0, y1, 0), r * 2, r * 2, mat, col, 0, False)
    for i in range(k + 1): p = a.lerp(b, i / k); beam(m, p + V(0, y0 - .02, 0), p + V(0, y1 + .02, 0), .06, .06, mat, col)

# ------------------------------------------------------------ A) trains: y = 0 top of rail, +z the front, length over couplers = distance between two coupled cars
def xof(side, y):
    if y <= side[0][1]: return side[0][0]
    for (xa, ya), (xb, yb) in zip(side, side[1:]):
        if y <= yb + 1e-9: return xa + (xb - xa) * (y - ya) / max(yb - ya, 1e-9)
    return side[-1][0]
def skin(m, s, side, rows, z0, z1, holes, off=0): # one side wall in horizontal strips (y0, y1, mat, col, par) with openings (z0, z1, y0, y1)
    for y0, y1, mat, col, par in rows:
        ys = sorted({y0, y1} | {y for _, y in side if y0 < y < y1})
        for a, b in zip(ys, ys[1:]):
            hs = [h for h in holes if h[2] < b - 1e-6 and h[3] > a + 1e-6]; zs = sorted({z0, z1} | {min(max(z, z0), z1) for h in hs for z in h[:2]})
            for p, q in zip(zs, zs[1:]):
                if q - p < 1e-5: continue
                h = next((h for h in hs if h[0] < (p + q) / 2 < h[1]), None)
                for c, d in ((a, b),) if not h else ((a, h[2]), (h[3], b)):
                    if d - c > 1e-4:
                        A_, B_ = s * (xof(side, c) + off), s * (xof(side, d) + off); P = [(A_, c, q), (A_, c, p), (B_, d, p), (B_, d, q)]; m.poly(P if s > 0 else P[::-1], mat, col, par, [(-q, c), (-p, c), (-p, d), (-q, d)] if s > 0 else [(q, d), (p, d), (p, c), (q, c)])
def ring(m, s, side, h, d, mat, col, t=.03, inset=.012, par=0): # rubber or metal frame of an opening: reveal d deep and a rim t wide
    z0, z1, y0, y1 = h; X = lambda y, o: s * (xof(side, y) - o); o = [(z0, y0), (z1, y0), (z1, y1), (z0, y1)]; i = [(z0 + t, y0 + t), (z1 - t, y0 + t), (z1 - t, y1 - t), (z0 + t, y1 - t)]
    for k in range(4):
        a, b, c, e = o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]
        for q in ([(X(a[1], inset), a[1], a[0]), (X(b[1], inset), b[1], b[0]), (X(c[1], inset), c[1], c[0]), (X(e[1], inset), e[1], e[0])], [(X(e[1], inset), e[1], e[0]), (X(c[1], inset), c[1], c[0]), (X(c[1], d), c[1], c[0]), (X(e[1], d), e[1], e[0])]): m.poly(q[::-1] if s > 0 else q, mat, col, par)
def bogie(m, z, lod, wb=2.1, wr=.43, frame=(.13, .13, .135), powered=True):
    if lod == 2: m.box((0, .45, z), (1.0, .40, wb / 2 + .42), 'METAL', (.05, .05, .052), skip='udfb'); return
    n = [20, 10][lod]
    for dz in (-wb / 2, wb / 2):
        for s in (-1, 1):
            m.cyl((s * .535, wr, z + dz), (s * .665, wr, z + dz), wr, wr * .985, n, 'METAL', (.30, .29, .28), smooth=True)
            if lod == 0: m.cyl((s * .505, wr, z + dz), (s * .535, wr, z + dz), wr + .028, wr + .028, n, 'METAL', (.22, .20, .19)); m.cyl((s * .665, wr, z + dz), (s * .675, wr, z + dz), wr * .80, wr * .78, 14, 'METAL', (.07, .065, .06)); m.cyl((s * .675, wr, z + dz), (s * .72, wr, z + dz), .10, .09, 8, 'METAL', (.12, .11, .10))
        if lod == 0: m.cyl((-.5, wr, z + dz), (.5, wr, z + dz), .075, .075, 8, 'METAL', (.12, .11, .10), caps=False)
    for s in (-1, 1):
        x = s * .86
        if lod: m.box((x, .55, z), (.07, .13, wb / 2 + .30), 'METAL', frame); continue
        exx(m, [(z - wb / 2 - .42, .62), (z - wb / 2 - .42, .74), (z - wb / 2 + .34, .74), (z - .42, .60), (z + .42, .60), (z + wb / 2 - .34, .74), (z + wb / 2 + .42, .74), (z + wb / 2 + .42, .62), (z + wb / 2 - .28, .60), (z + .48, .40), (z - .48, .40), (z - wb / 2 + .28, .60)], x - .07, x + .07, 'METAL', frame)
        for dz in (-wb / 2, wb / 2):
            m.box((x + s * .02, wr, z + dz), (.11, .13, .15), 'METAL', frame); m.cyl((x + s * .13, wr, z + dz), (x + s * .17, wr, z + dz), .10, .085, 10, 'METAL', (.17, .165, .16))
            for q in (-.24, .24): m.cyl((x, .43, z + dz + q), (x, .62, z + dz + q), .065, .065, 8, 'METAL', (.20, .20, .19), caps=False); m.box((x, .41, z + dz + q), (.08, .02, .08), 'METAL', frame)
        m.cyl((x, .60, z), (x, .90, z), .23, .25, 12, 'RUBBER', par=1); m.box((x, .52, z), (.13, .06, .30), 'METAL', frame); m.cyl((x + s * .14, .62, z - .42), (x + s * .14, .70, z + .55), .035, .035, 6, 'GALV')
    m.box((0, .62, z), (.80, .12, .26), 'METAL', frame)
    if lod == 0 and powered: [m.box((0, .52, z + q * .48), (.40, .20, .24), 'METAL', (.09, .09, .09)) for q in (-1, 1)]
def coupler(m, z, s, lod): # automatic coupler, its face at z
    if lod == 0: m.box((0, .88, z - s * .16), (.11, .15, .16), 'METAL', (.09, .085, .08)); m.box((0, .88, z - s * .50), (.055, .055, .24), 'METAL', (.12, .11, .10)); m.cyl((.18, .74, z - s * .55), (.16, .62, z - s * .12), .022, .022, 5, 'RUBBER', par=1); m.cyl((-.18, .74, z - s * .55), (-.16, .62, z - s * .12), .022, .022, 5, 'RUBBER', par=1)
    else: m.box((0, .88, z - s * .3), (.09, .10, .30), 'METAL', (.09, .085, .08))
def gangway(m, z, s, lod, y0=1.05, y1=3.1, w=.62): # rubber bellows, half of the gap between two cars
    if lod == 2: return
    k = 4 if lod == 0 else 1; d = .25 / k
    for i in range(k): m.box((0, (y0 + y1) / 2, z + s * d * (i + .5)), (w - (.045 if i & 1 else 0), (y1 - y0) / 2 - (.045 if i & 1 else 0), d / 2 + .004), 'RUBBER', par=1)
def pantograph(m, z, y0, lod, s=1): # single arm, raised to the wire at 5.1
    g, st = (.42, .43, .44), 'METAL'; r = .025; n = 6 if lod == 0 else 3
    if lod == 2: beam(m, (0, y0, z - s * .7), (0, 4.4, z + s * .6), .10, .06, st, g, 0, False); beam(m, (0, 4.4, z + s * .6), (0, 5.05, z - s * .2), .08, .05, st, g, 0, False); return
    for x in (-.62, .62): m.box((x, y0 + .16, z), (.035, .03, .75), st, g); [m.cyl((x, y0 - .02, z + q), (x, y0 + .14, z + q), .07, .05, n, 'METAL', (.45, .20, .10)) for q in (-.6, .6)]
    for q in (-.7, 0, .7): m.box((0, y0 + .16, z + q), (.62, .025, .03), st, g)
    k = (0, y0 + .20 + (5.02 - y0) * .46, z + s * .75); top = (0, 5.02, z - s * .10); m.cyl((0, y0 + .2, z - s * .62), k, .05, .04, n, st, g); m.cyl((.16, y0 + .2, z - s * .30), (.03, k[1] - .08, k[2] - s * .06), .015, .015, 4, st, g); m.cyl(k, top, .035, .028, n, st, g)
    for q in (-.17, .17): m.box((0, 5.075, z - s * .10 + q), (.52, .025, .025), st, (.16, .15, .14)); [m.cyl((x * .52, 5.075, z - s * .10 + q), (x * .82, 4.90, z - s * .10 + q), .016, .012, 4, st, g) for x in (-1, 1)]
    for x in (-.35, .35): m.box((x, 5.04, z - s * .10), (.018, .018, .18), st, g)
def people(m, r, zs, x, y, n, glow): # seated and standing passengers, only silhouettes behind the glass
    for _ in range(n):
        s = r.choice((-1, 1)); z = r.uniform(*zs); c = r.choice([(.03, .03, .04), (.10, .10, .12), (.25, .22, .18), (.05, .08, .16), (.28, .05, .05)]); up = r.random() < .3; X = s * (x if not up else r.uniform(.2, .5)); h = y + (1.38 if up else .80)
        m.cyl((X, h - (1.3 if up else .42), z), (X, h, z), .17, .19, 6, 'METAL', c, glow, False); m.cyl((X, h, z), (X, h + .07, z), .19, .06, 6, 'METAL', c, glow, False); m.cyl((X, h + .05, z), (X, h + .17, z), .075, .105, 6, 'METAL', (.45, .30, .22), glow, False); m.cyl((X, h + .17, z), (X, h + .30, z), .11, .06, 6, 'METAL', (.03, .025, .02), glow)
def inside(m, side, z0, z1, holes, seat=(.10, .22, .16), wall_=(.62, .60, .55), y0=1.17, y1=3.12, long=True, doors=(), seed=1, glow=44, crowd=9): # the lit room behind the windows
    r = random.Random(seed); y1 = min(y1, side[-1][1] - .09); X = min(xof(side, 2.3), xof(side, y1)) - .07; IN = 'METAL'
    for s in (-1, 1): skin(m, -s, [(-X, y0), (-X, y1)], [(y0, y1, IN, wall_, glow)], z0, z1, holes)
    m.poly([(-X, y0, z1), (X, y0, z1), (X, y0, z0), (-X, y0, z0)], IN, (.20, .19, .18), glow // 2); m.poly([(-X, y1, z0), (X, y1, z0), (X, y1, z1), (-X, y1, z1)], IN, (.70, .69, .66), glow)
    for z, s in ((z0, 1), (z1, -1)): m.poly([(-X * s, y0, z), (X * s, y0, z), (X * s, y1, z), (-X * s, y1, z)], IN, wall_, glow); m.box((0, 2.05, z + s * .03), (.42, .92, .02), IN, (.36, .36, .36), glow)
    for x in (-.55, .55): m.box((x, y1 - .035, (z0 + z1) / 2), (.07, .02, (z1 - z0) / 2 - .3), 'EMISSIVE', (1, .93, .80), 34 | DAY)
    cuts = [z0] + [z for d, w in sorted(doors) for z in (d - w / 2 - .12, d + w / 2 + .12)] + [z1]
    for a, b in zip(cuts[::2], cuts[1::2]):
        if b - a < .9: continue
        if long:
            for s in (-1, 1): m.box((s * (X - .25), y0 + .33, (a + b) / 2), (.25, .10, (b - a) / 2 - .05), IN, seat, glow // 2); m.box((s * (X - .05), y0 + .62, (a + b) / 2), (.05, .22, (b - a) / 2 - .05), IN, seat, glow // 2); [m.cyl((s * (X - .50), y0, z), (s * (X - .50), y1, z), .017, .017, 5, 'GALV', caps=False) for z in (a + .04, b - .04)]; m.cyl((s * (X - .42), 2.72, a), (s * (X - .42), 2.72, b), .014, .014, 4, 'GALV', caps=False)
        else:
            n = int((b - a) / .98)
            for i in range(n): z = a + (b - a) * (i + .5) / n; [m.box((s * (X - .50), y0 + .36, z), (.48, .10, .22), IN, seat, glow // 2) or m.box((s * (X - .50), y0 + .80, z - .20), (.48, .38, .055), IN, seat, glow // 2) for s in (-1, 1)]
    for d, w in doors: k = r.randrange(4); m.box((0, 2.92, d), (.62, .16, .008), IN, (.8, .8, .8), glow); [sign(m, 0, 2.92, d + s * .025, .30, .30, 2, k, glow, 'f' if s > 0 else 'b') for s in (-1, 1)]
    people(m, r, (z0 + .8, z1 - .8), X - .30, y0, crowd, glow)
def hull(m, side, roof_, z0, z1, rows, holes, roofcol, lod): # walls, roof and floor of a car body between two flat ends
    for s in (-1, 1): skin(m, s, side, rows, z0, z1, holes)
    P = [side[-1]] + list(roof_); P = P if lod < 2 else [P[0], P[len(P) // 2], P[-1]]
    for s in (-1, 1):
        for a, b in zip(P, P[1:]): q = [(s * a[0], a[1], z1), (s * a[0], a[1], z0), (s * b[0], b[1], z0), (s * b[0], b[1], z1)]; m.poly(q if s > 0 else q[::-1], 'METAL', roofcol, 0, None, True)
    x = side[0][0]; y = side[0][1]; m.poly([(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)], 'METAL', (.05, .05, .05))
FAR = [False] # set while the farthest level of a car is made
def endcap(m, side, roof_, z, s, mat, col): P = sym([side[0], side[-1], roof_[-1]] if FAR[0] else list(side) + list(roof_)); P = [(x, y, z) for x, y in P]; m.poly(P if s > 0 else P[::-1], mat, col)
def nose(m, s, side, roof_, zs, zf, p, us, ys, pick, lod=0): # rounded end: at height y it bulges from zs to zf(y); pick(u, y) gives the material of a cell. s = -1 for the rear end
    if len(us) < 4: us, roof_ = [u for u in us if u], [roof_[len(roof_) // 2 - 1], roof_[-1]] if len(roof_) > 2 else [roof_[-1]] # far level
    lv = [(xof(side, y), y) for y in ys] + list(roof_); F = lambda u, y: s * (zs + (zf(y) - zs) * sqrt(max(0, 1 - abs(u) ** p))); us = sorted(set(us) | {-u for u in us})
    for (xa, ya), (xb, yb) in zip(lv, lv[1:]):
        for u, w in zip(us, us[1:]):
            q = [(u * xa * s, ya, F(u, ya)), (w * xa * s, ya, F(w, ya)), (w * xb * s, yb, F(w, yb)), (u * xb * s, yb, F(u, yb))]
            if xb < 1e-6: q = q[:3]
            mat, col, par = pick((u + w) / 2, (ya + yb) / 2); m.poly(q, mat, col, par, None, True)
    x, y = lv[0]; m.poly([(u * x * s, y, F(u, y)) for u in us][::-1], 'METAL', (.05, .05, .05)); return F
def under(m, r, z0, z1, lod, y0=.42, y1=.98, col=(.115, .118, .12)): # equipment boxes under the floor
    if lod == 2: m.box((0, (y0 + y1) / 2 + .08, (z0 + z1) / 2), (1.15, (y1 - y0) / 2 - .06, (z1 - z0) / 2 - .4), 'METAL', (.05, .05, .052), skip='ud'); return
    for s in (-1, 1):
        z = z0
        while z < z1 - .5:
            w = min(r.uniform(.6, 1.9), z1 - z); h = r.uniform(.30, .56); d = r.uniform(.22, .34); g = r.uniform(.8, 1.25); c = tuple(q * g for q in col)
            if lod == 0 and r.random() < .22: m.cyl((s * .98, y1 - .26, z), (s * .98, y1 - .26, z + w), .20, .20, 10, 'METAL', c)
            else:
                m.box((s * (1.32 - d), y1 - h / 2, z + w / 2), (d, h / 2, w / 2), 'METAL', c)
                if lod == 0 and w > .9: m.box((s * 1.33, y1 - h / 2, z + w / 2), (.012, h / 2 - .06, w / 2 - .10), 'METAL', tuple(q * .72 for q in c)); m.box((s * 1.345, y1 - h / 2, z + w / 2), (.012, .03, .05), 'GALV')
            z += w + r.uniform(.08, .35)
    if lod == 0: m.box((0, .80, (z0 + z1) / 2), (.45, .10, (z1 - z0) / 2), 'METAL', (.06, .06, .06)); [m.cyl((x, .93, z0 - 1), (x, .93, z1 + 1), .025, .025, 5, 'METAL', (.2, .2, .2)) for x in (-.7, .72)]
def aircon_roof(m, z, y, lod, w=.78, l=1.7, h=.30, col=(.52, .53, .53)):
    if lod == 2: m.box((0, y + h / 2, z), (w, h / 2, l), 'METAL', col, skip='d'); return
    ext(m, sym([(w, y - .06), (w, y + h * .6), (w - .16, y + h)]), z - l, z + l, 'METAL', col)
    if lod == 0:
        for q in (-.55, .55): m.cyl((0, y + h, z + q * l), (0, y + h + .025, z + q * l), .36, .36, 16, 'METAL', (.06, .06, .06)); m.cyl((0, y + h + .026, z + q * l), (0, y + h + .04, z + q * l), .10, .10, 8, 'METAL', col)
        for s in (-1, 1): [m.box((s * (w + .005), y + .10, z + q), (.012, .055, .30), 'METAL', (.10, .10, .10)) for q in (-1.1, -.35, .35, 1.1) if abs(q) + .3 < l]
def leaf(m, s, side, d, w, y0, y1, mat, col, glass, lod, mid=None): # sliding door set back in its opening, two leaves with windows; the holes are returned for the inside wall
    X = [(x - .045, y) for x, y in side]; hs = [] if glass is None else [(d + q * w / 4 - glass[0] / 2, d + q * w / 4 + glass[0] / 2, glass[1], glass[2]) for q in (-1, 1)]
    if lod == 0:
        skin(m, s, X, [(y0, y1, mat, col, 0)], d - w / 2, d + w / 2, hs); ring(m, s, side, (d - w / 2, d + w / 2, y0, y1), .05, 'RUBBER', (1, 1, 1), .012, 0, 1); [ring(m, s, X, h, .06, 'RUBBER', (1, 1, 1), .022, .008, 1) for h in hs]
        x = xof(side, 1.9) - .041; m.box((s * x, (y0 + y1) / 2, d), (.008, (y1 - y0) / 2 - .02, .011), 'RUBBER', par=1); m.box((s * (xof(side, y0) + .02), y0 - .03, d), (.045, .02, w / 2), 'GALV')
    return hs
LIT = ((.21, .19, .155), 120) # a window from far away: dark by day, bright by night
def coach(lod, L, side, roof_, rows, wins, doors, z0, z1, livery, seat, *, roofcol=(.30, .31, .32), doorcol=None, doorwin=(.42, 1.95, 2.85), dy=(1.17, 3.02), split=True, seed=1, long=True, frame=('RUBBER', (1, 1, 1), 1), far=None, glow=44, crowd=9, bar=0):
    """The middle part of a passenger car: walls with real openings and the lit room behind them; far away the openings are closed with panes."""
    m = M(); FAR[0] = lod == 2; dmat = doorcol or livery; dh = [(d - w / 2, d + w / 2, *dy) for d, w in doors]; seen = [(z - w / 2, z + w / 2, a, b) for z, w, a, b in wins]
    if lod == 0:
        hull(m, side, roof_, z0, z1, rows, seen + dh, roofcol, 0); more = []
        for s in (-1, 1):
            for h in seen:
                ring(m, s, side, h, .075, frame[0], frame[1], .035, .010, frame[2])
                if split and h[1] - h[0] > 1.5: x = xof(side, 2.4) - .03; m.box((s * x, (h[2] + h[3]) / 2, (h[0] + h[1]) / 2), (.022, (h[3] - h[2]) / 2, .035), frame[0], frame[1], frame[2])
                if bar: y = h[2] + (h[3] - h[2]) * bar; m.box((s * (xof(side, y) - .03), y, (h[0] + h[1]) / 2), (.018, .022, (h[1] - h[0]) / 2), frame[0], frame[1], frame[2])
            for d, w in doors: more = more + (leaf(m, s, side, d, w, *dy, *dmat, doorwin, 0) if s > 0 else (leaf(m, s, side, d, w, *dy, *dmat, doorwin, 0) and []))
        inside(m, side, z0 + .05, z1 - .05, seen + more, seat, doors=doors, seed=seed, long=long, glow=glow, crowd=crowd)
    else:
        dw = [(d + q * w / 4 - doorwin[0] / 2, d + q * w / 4 + doorwin[0] / 2, doorwin[1], doorwin[2]) for d, w in doors for q in (-1, 1)]
        if lod == 1:
            hull(m, side, roof_, z0, z1, rows, seen + dh, roofcol, 1)
            for s in (-1, 1):
                X = [(x - .02, y) for x, y in side]; D = [(x - .04, y) for x, y in side]
                for h in seen: skin(m, s, X, [(h[2], h[3], 'METAL', *LIT)], h[0], h[1], [])
                for d, w in doors: skin(m, s, D, [(*dy, *dmat, 0)], d - w / 2, d + w / 2, [h for h in dw if abs((h[0] + h[1]) / 2 - d) < w / 2])
                for h in dw: skin(m, s, D, [(h[2], h[3], 'METAL', *LIT)], h[0], h[1], [])
        else:
            xm = max(x for x, _ in side) - .02; S = [(xm, side[0][1]), (xm, side[-1][1])]; hull(m, S, roof_, z0, z1, far or rows, [], roofcol, 2); seen.sort(); pairs = []
            while seen: a = seen.pop(0); pairs.append((a[0], a[1] + seen[0][1] - seen.pop(0)[0], *a[2:]) if seen and seen[0][0] - a[1] < .5 else a) # narrow windows go together in pairs
            seen = pairs
            for s in (-1, 1):
                for h in seen + [(d - w * .38, d + w * .38, doorwin[1], doorwin[2]) for d, w in doors]: y = (h[2] + h[3]) / 2; skin(m, s, [(max(xof(S, h[2]), xof(S, h[3])) + .03, h[2]), (max(xof(S, h[2]), xof(S, h[3])) + .03, h[3])], [(h[2], h[3], 'METAL', *LIT)], h[0], h[1], [])
    return m
def lamp(m, x, y, z, s, r, tail=False, lod=0, col=None, bright=None): # round lamp on an end, seen from s * z; white in front, red behind
    c = col or ((1, .03, .02) if tail else (1, .96, .86)); b = (bright or (50 if tail else 110)) | DAY
    if lod == 0: m.cyl((x, y, z - s * .10), (x, y, z + s * .02), r * 1.25, r * 1.2, 12, 'METAL', (.10, .10, .10)); m.cyl((x, y, z + s * .02), (x, y, z + s * .035), r, r * .8, 12, 'EMISSIVE', c, b)
    else: panel(m, x, y, z + s * .035, r * 2, r * 2, 'EMISSIVE', c, b, 'f' if s > 0 else 'b')

STAIN = ('METAL', (.56, .575, .59))
def commuter(kind): # kind 'e' front car, 't' the same car as last car with red lamps, 'm' middle car
    def make(lod):
        r = random.Random(4); side = [(1.36, .98), (1.45, 1.17), (1.45, 2.98), (1.40, 3.16)]; rf = [(1.27, 3.34), (1.02, 3.49), (.60, 3.59), (0, 3.63)]; st = lambda c, y0, y1: (y0, y1, 'METAL', c, 0); g = STAIN[1]
        rows = [st((.20, .20, .21), .98, 1.17), st(g, 1.17, 1.62), st(RED, 1.62, 1.80), st(g, 1.80, 1.93), st(g, 1.93, 2.96), st((.62, .63, .64), 2.96, 3.03), st(RED, 3.03, 3.16)]; ds = [(z, 1.3) for z in (-7.25, -2.42, 2.42, 7.25)]; end = kind != 'm'
        wins = [(z, 2.5, 1.98, 2.86) for z in (-4.835, 0, 4.835)] + [(-8.80, .95, 1.98, 2.86)] + ([] if end else [(8.80, .95, 1.98, 2.86)]); z1 = 9.32 if end else 9.75
        if end: wins.append((8.72, .55, 2.0, 2.86))
        m = coach(lod, 20, side, rf, rows, wins, ds, -9.75, z1, STAIN, (.09, .20, .15), seed=11 if end else 12, far=[st((.20, .20, .21), .98, 1.17), st(g, 1.17, 1.62), st(RED, 1.62, 1.80), st(g, 1.80, 3.03), st(RED, 3.03, 3.16)], crowd=12)
        endcap(m, side, rf, -9.75, -1, 'METAL', (.42, .43, .44)); gangway(m, -9.75, -1, lod); coupler(m, -10, -1, lod) if lod < 2 else 0
        if end:
            zf = lambda y: 9.80 - max(0, y - 1.95) * .17 - max(0, y - 3.1) * .75
            def pick(u, y):
                u = abs(u)
                if 2.06 < y < 2.92 and u < .86: return 'GLASS', (1, 1, 1), 0
                if 1.60 < y < 3.20 and u < .93: return 'METAL', (.016, .017, .02), 0
                if y < 1.17: return 'METAL', (.20, .20, .21), 0
                return ('METAL', RED, 0) if 1.40 < y < 1.60 or y > 3.03 and y < 3.2 and u > .93 else ('METAL', (.70, .71, .72), 0) if y < 3.3 else ('METAL', (.30, .31, .32), 0)
            us = [[0, .30, .60, .86, .93, .975, 1], [0, .86, .93, 1], [0, .9, 1]][lod]; ys = [[.98, 1.17, 1.40, 1.60, 1.80, 2.06, 2.45, 2.92, 3.03, 3.16], [.98, 1.17, 1.40, 1.60, 2.06, 2.92, 3.16], [.98, 1.40, 1.60, 2.92, 3.16]][lod]; F = nose(m, 1, side, rf if lod == 0 else rf[1::2], 9.32, zf, 5, us, ys, pick)
            for x in (-1, 1): lamp(m, x * .98, 1.72, F(.70, 1.72) - .01, 1, .085, kind == 't', lod); lod or lamp(m, x * .74, 1.72, F(.5, 1.72) - .01, 1, .06, kind == 't', lod, None if kind == 't' else (1, .96, .86), None if kind == 't' else 60)
            if lod < 2: m.box((0, 3.02, F(0, 3.02) - .02), (.52, .075, .035), 'EMISSIVE', (1, .45, .06), 40 | DAY); m.box((0, .62, 9.55), (1.15, .16, .03), 'METAL', (.12, .12, .125)); coupler(m, 10, 1, lod)
            if lod == 0:
                for x in (-.45, .45): m.cyl((x, 2.05, F(.3, 2.05) + .02), (x + .25, 2.62, F(.4, 2.62) + .03), .010, .008, 4, 'RUBBER', par=1); m.box((x + .22, 2.52, F(.4, 2.5) + .03), (.010, .26, .008), 'RUBBER', par=1)
                m.tube([(-.35, 1.30, F(.25, 1.3) + .05), (.35, 1.30, F(.25, 1.3) + .05)], .014, 5, 'GALV')
        else: endcap(m, side, rf, 9.75, 1, 'METAL', (.42, .43, .44)); gangway(m, 9.75, 1, lod); coupler(m, 10, 1, lod) if lod < 2 else 0
        for z in (-6.9, 6.9): bogie(m, z, lod)
        under(m, r, -5.2, 5.2, lod)
        for z in (-4.6, 4.6) if end else (-3.0, 3.0): aircon_roof(m, z, 3.58, lod)
        if not end: pantograph(m, -6.9, 3.62, lod); pantograph(m, 6.9, 3.62, lod, -1)
        if lod == 0: [m.box((x, 3.56, z), (.10, .05, .22), 'METAL', (.36, .37, .38)) for z in (-1.4, 0, 1.4) for x in (-.6, .6)]
        return m
    return make
def tram(lod): # little coastal tram: green below, cream above, a cab at both ends
    r = random.Random(5); side = [(1.34, .82), (1.45, 1.02), (1.45, 2.90), (1.38, 3.10)]; rf = [(1.20, 3.27), (.85, 3.43), (.42, 3.52), (0, 3.55)]; st = lambda c, y0, y1: (y0, y1, 'METAL', c, 0); dk = tuple(q * .55 for q in GREEN)
    rows = [st(dk, .82, 1.02), st(GREEN, 1.02, 1.74), st((.72, .55, .12), 1.74, 1.79), st(CREAM, 1.79, 2.78), st(GREEN, 2.78, 3.10)]; zb = 6.20; ds = [(-4.55, 1.15), (4.55, 1.15)]
    wins = [(z, 1.02, 1.90, 2.70) for z in (-3.30, -2.20, -1.10, 0, 1.10, 2.20, 3.30)] + [(z, .62, 1.90, 2.70) for z in (-5.72, 5.72)]
    m = coach(lod, 14, side, rf, rows, wins, ds, -zb, zb, ('METAL', GREEN), (.30, .05, .05), roofcol=(.27, .28, .27), doorwin=(.36, 1.55, 2.66), dy=(1.05, 2.84), seed=13, frame=('METAL', (.60, .52, .34), 0), bar=.52, crowd=7, far=[st(GREEN, .82, 1.76), st(CREAM, 1.76, 2.78), st(GREEN, 2.78, 3.10)])
    zf = lambda y: 6.66 - max(0, y - 2.7) * .35
    def pick(u, y):
        u = abs(u)
        if 1.96 < y < 2.66 and (u < .27 or .33 < u < .86): return 'GLASS', (1, 1, 1), 0
        return ('METAL', dk if y < 1.02 else GREEN if y < 1.74 or 2.78 < y < 3.2 else (.72, .55, .12) if y < 1.79 else CREAM if y < 2.78 else (.27, .28, .27), 0)
    us = [[0, .27, .33, .60, .86, .92, .97, 1], [0, .27, .33, .86, 1], [0, .86, 1]][lod]; ys = [[.82, 1.02, 1.4, 1.74, 1.79, 1.96, 2.3, 2.66, 2.78, 2.95, 3.10], [.82, 1.02, 1.74, 1.79, 1.96, 2.66, 2.78, 3.10], [.82, 1.76, 2.70, 3.10]][lod]
    for s in (-1, 1):
        F = nose(m, s, side, rf if lod == 0 else rf[1::2], zb, zf, 4, us, ys, pick); z = lambda u, y: F(u, y); lamp(m, 0, 3.28, s * 6.52, s, .13, s < 0, lod) if s > 0 else 0; [lamp(m, x * .95, 1.52, F(.65, 1.52), s, .075, s < 0, lod, (1, .03, .02) if s < 0 else (1, .9, .7), 40) for x in (-1, 1)]
        if lod < 2: m.box((0, .55, s * 6.45), (1.10, .13, .04), 'METAL', (.14, .14, .14)); coupler(m, s * 7, s, lod); m.box((0, 2.86, F(0, 2.86)), (.42, .10, .03), 'METAL', (.03, .03, .03)); m.box((0, 2.86, F(0, 2.86) + s * .035), (.38, .075, .008), 'EMISSIVE', (1, .92, .75), 28 | DAY)
        if lod == 0: [m.box((0, .92 - k * .16, s * 6.60), (.55 - k * .06, .015, .05), 'METAL', (.5, .5, .5)) for k in (0,)]; [m.cyl((x, 1.96, F(.6, 1.96) + s * .02), (x - .1, 2.5, F(.6, 2.5) + s * .02), .010, .008, 4, 'RUBBER', par=1) for x in (-.7, .7)]; m.tube([(-1.18, 1.0, s * 6.62), (-1.18, 1.75, s * 6.60)], .014, 5, 'METAL', (.6, .52, .34)); m.tube([(1.18, 1.0, s * 6.62), (1.18, 1.75, s * 6.60)], .014, 5, 'METAL', (.6, .52, .34))
    for z in (-4.0, 4.0): bogie(m, z, lod, 1.65)
    lod < 2 and under(m, r, -2.6, 2.6, lod, .40, .84); aircon_roof(m, 2.6, 3.50, lod, .72, 1.1, .26, (.40, .41, .40)); pantograph(m, -2.2, 3.56, lod)
    if lod == 0: [m.box((x, 3.42, z), (.12, .05, .16), 'METAL', (.24, .25, .24)) for z in (-5, .2, 4.8) for x in (-.65, .65)]
    return m
def metro(kind): # city line of the future: dark hull, one band of glass, light lines
    def make(lod):
        r = random.Random(6); side = [(1.24, .52), (1.45, 1.05), (1.45, 1.95), (1.36, 2.95), (1.22, 3.20)]; rf = [(1.00, 3.38), (.68, 3.49), (.34, 3.54), (0, 3.55)]; H, D = (.085, .092, .105), (.022, .024, .03); C_, P_ = (.05, .75, 1), (1, .10, .55); st = lambda c, y0, y1: (y0, y1, 'METAL', c, 0); em = lambda c, y0, y1, b: (y0, y1, 'EMISSIVE', c, b | DAY)
        rows = [st(D, .52, .98), em(C_, .98, 1.03, 46), st(H, 1.03, 1.80), st(D, 1.80, 2.95), em(P_, 2.95, 2.995, 46), st(H, 2.995, 3.20)]; end = kind != 'm'; zb = 6.10 if end else 8.80; ds = [(z, 1.4) for z in ((-6.3, -2.1, 2.1) if end else (-6.3, -2.1, 2.1, 6.3))]
        wins = [(z, 2.55, 1.90, 2.86) for z in ((-4.2, 0, 4.2) if end else (-4.2, 0, 4.2))] + [(-7.95, 1.35, 1.90, 2.86)] + ([] if end else [(7.95, 1.35, 1.90, 2.86)])
        m = coach(lod, 18, side, rf, rows, wins, ds, -8.80, zb, ('METAL', D), (.05, .10, .22), roofcol=(.07, .075, .085), doorwin=(.52, 1.45, 2.86), dy=(1.12, 2.92), split=False, seed=14 if end else 15, crowd=9, far=[st(D, .52, .97), em(C_, .97, 1.04, 46), st(H, 1.04, 1.80), st(D, 1.80, 2.94), em(P_, 2.94, 3.0, 46), st(H, 3.0, 3.20)])
        endcap(m, side, rf, -8.80, -1, 'METAL', (.05, .05, .055)); gangway(m, -8.80, -1, lod, 1.05, 3.05, .75) if lod < 2 else 0
        if end:
            zf = lambda y: 8.70 + .22 * min(1, max(0, y - .52) / .5) - max(0, y - 1.25) * .62 - max(0, y - 2.5) * 1.1
            def pick(u, y):
                a = abs(u)
                if 1.66 < y < 3.25 and a < .80: return 'GLASS', (1, 1, 1), 0
                if .98 < y < 1.03: return 'EMISSIVE', C_, 60 | DAY
                if 1.58 < y < 1.66 and a < .93: return 'EMISSIVE', (1, .04, .03) if kind == 't' else (.85, .95, 1), 100 | DAY
                return 'METAL', D if y < .98 or a < .86 and y > 1.6 else H, 0
            us = [[0, .25, .5, .70, .80, .86, .93, .975, 1], [0, .5, .80, .93, 1], [0, .8, 1]][lod]; ys = [[.52, .75, .98, 1.03, 1.30, 1.58, 1.66, 1.95, 2.3, 2.65, 2.95, 3.20], [.52, .98, 1.03, 1.58, 1.66, 2.3, 2.95, 3.20], [.52, 1.58, 1.66, 2.5, 3.20]][lod]; nose(m, 1, side, rf if lod == 0 else rf[1::2], zb, zf, 2.6, us, ys, pick)
        else: endcap(m, side, rf, 8.80, 1, 'METAL', (.05, .05, .055)); gangway(m, 8.80, 1, lod, 1.05, 3.05, .75) if lod < 2 else 0
        for z in (-6.0, 6.0): bogie(m, z, lod)
        under(m, r, -4.2, 4.2, lod, .40, .90, (.05, .052, .056))
        for x in (-.62, .62): m.box((x, 3.50, (zb - 8.8) / 2), (.05, .05, (zb + 8.8) / 2 - .5), 'METAL', (.05, .055, .06), skip='d') if lod < 2 else 0
        aircon_roof(m, -4.4, 3.50, lod, .55, 1.5, .22, (.06, .065, .072)); aircon_roof(m, 2.4, 3.50, lod, .55, 1.5, .22, (.06, .065, .072))
        if not end: pantograph(m, -1.0, 3.60, lod)
        return m
    return make
def express(kind): # white express with a long nose
    def make(lod):
        r = random.Random(7); W_, B_, G_ = (.84, .85, .86), (.012, .05, .24), (.55, .36, .10); side = [(1.18, .36), (1.40, .80), (1.45, 1.50), (1.43, 1.96), (1.36, 2.66), (1.27, 3.02)]; rf = [(1.08, 3.26), (.78, 3.43), (.40, 3.52), (0, 3.55)]; st = lambda c, y0, y1: (y0, y1, 'METAL', c, 0); end = kind != 'm'
        rows = [st((.36, .37, .39), .36, .80), st(W_, .80, 1.50), st(B_, 1.50, 1.72), st(G_, 1.72, 1.755), st(W_, 1.755, 1.96), st(W_, 1.96, 2.66), st(W_, 2.66, 3.02)]; zb = 3.55 if end else 9.75; ds = [(-8.75, .95)] + ([] if end else [(8.75, .95)]); zs = [-7.55 + 1.02 * k for k in range(11 if end else 15)]
        wins = [(z + .20, .66, 2.02, 2.60) for z in zs if z + .6 < zb - (.1 if end else 1.6)]
        m = coach(lod, 20, side, rf, rows, wins, ds, -9.75, zb, ('METAL', W_), (.06, .09, .22), roofcol=(.70, .71, .72), doorwin=(.20, 2.0, 2.62), dy=(1.10, 2.92), split=False, seed=16 if end else 17, long=False, crowd=8, far=[st((.36, .37, .39), .36, .80), st(W_, .80, 1.50), st(B_, 1.50, 1.74), st(W_, 1.74, 3.02)])
        endcap(m, side, rf, -9.75, -1, 'METAL', (.62, .63, .64)); gangway(m, -9.75, -1, lod, 1.05, 3.05, .75) if lod < 2 else 0
        if end:
            def zf(y): # the outline seen from the side: chin, tip, bonnet, cockpit, roof
                T = [(.36, 9.35), (.62, 9.82), (.95, 9.98), (1.25, 9.93), (1.55, 9.55), (1.85, 8.75), (2.15, 7.75), (2.42, 7.05), (2.75, 6.50), (3.02, 5.95), (3.26, 5.25), (3.43, 4.55), (3.52, 4.0), (3.55, 3.55)]
                for (a, p), (b, q) in zip(T, T[1:]):
                    if y <= b: return p + (q - p) * max(0, y - a) / (b - a)
                return 3.55
            def pick(u, y):
                a = abs(u)
                if 2.42 < y < 3.02 and a < .66: return 'GLASS', (1, 1, 1), 0
                if 2.36 < y < 3.1 and a < .74: return 'METAL', BLACK, 0
                return 'METAL', (.36, .37, .39) if y < .80 else B_ if 1.50 < y < 1.72 and a > .62 else G_ if 1.72 < y < 1.755 and a > .62 else (.70, .71, .72) if y > 3.3 else W_, 0
            us = [[0, .22, .44, .62, .74, .84, .91, .96, .985, 1], [0, .44, .62, .74, .91, 1], [0, .66, 1]][lod]; ys = [[.36, .62, .80, .95, 1.10, 1.25, 1.50, 1.72, 1.755, 1.96, 2.15, 2.42, 2.66, 2.84, 3.02], [.36, .80, 1.25, 1.50, 1.72, 2.15, 2.42, 3.02], [.36, .95, 1.50, 2.42, 3.02]][lod]; us = [.66 if u == .62 and lod == 0 else u for u in us]
            F = nose(m, 1, side, rf if lod < 1 else rf[1::2], zb, zf, 2.3, us, ys, pick)
            for x in (-1, 1): # slim lamps in the flanks of the nose
                c, b = ((1, .03, .02), 60) if kind == 't' else ((1, .97, .90), 110); q = [(x * .60 * xof(side, 1.30), 1.26, F(.60, 1.26)), (x * .80 * xof(side, 1.34), 1.30, F(.80, 1.30)), (x * .80 * xof(side, 1.44), 1.44, F(.80, 1.44)), (x * .60 * xof(side, 1.40), 1.36, F(.60, 1.36))]; q = [(px * 1.012, py, pz + .03) for px, py, pz in q]; m.poly(q if x > 0 else q[::-1], 'EMISSIVE', c, b | DAY)
        else: endcap(m, side, rf, 9.75, 1, 'METAL', (.62, .63, .64)); gangway(m, 9.75, 1, lod, 1.05, 3.05, .75) if lod < 2 else 0
        for z in (-6.9, 6.2 if end else 6.9): bogie(m, z, lod, 2.3)
        under(m, r, -5.0, 4.4, lod, .30, .60)
        if lod < 2: m.box((0, 3.52, -2.2), (.62, .07, 4.6), 'METAL', (.58, .59, .60), skip='d')
        if not end: pantograph(m, 6.6, 3.60, lod, -1); lod == 0 and [m.box((x, 3.72, 6.6), (.03, .26, 1.3), 'METAL', W_) for x in (-1.0, 1.0)]
        return m
    return make
def diesel(lod): # old country railcar, one car with a cab at both ends
    r = random.Random(8); side = [(1.37, .98), (1.45, 1.10), (1.45, 2.92), (1.38, 3.12)]; rf = [(1.22, 3.30), (.90, 3.47), (.46, 3.58), (0, 3.62)]; O = (.46, .060, .022); C_ = (.66, .55, .36); st = lambda c, y0, y1: (y0, y1, 'METAL', c, 0); zb = 8.42
    rows = [st((.10, .09, .085), .98, 1.10), st(O, 1.10, 1.86), st(C_, 1.86, 2.76), st(O, 2.76, 3.12)]; ds = [(-6.75, .92), (6.75, .92)]; wins = [(-5.35 + 1.19 * k, .92, 1.96, 2.68) for k in range(10)] + [(z, .55, 1.98, 2.68) for z in (-7.85, 7.85)]
    m = coach(lod, 18, side, rf, rows, wins, ds, -zb, zb, ('METAL', O), (.04, .09, .22), roofcol=(.20, .20, .195), doorwin=(.30, 1.95, 2.66), dy=(1.12, 2.84), seed=18, long=False, frame=('METAL', (.50, .50, .48), 0), bar=.5, crowd=5, split=False, glow=36)
    zf = lambda y: 8.72 - max(0, y - 2.9) * .4
    def pick(u, y):
        a = abs(u)
        if 1.98 < y < 2.68 and (a < .16 or .36 < a < .86): return 'GLASS', (1, 1, 1), 0
        return 'METAL', (.10, .09, .085) if y < 1.10 else C_ if 1.86 < y < 2.76 else (.20, .20, .195) if y > 3.2 else O, 0
    us = [[0, .16, .24, .36, .60, .86, .93, .975, 1], [0, .16, .36, .86, 1], [0, .86, 1]][lod]; ys = [[.98, 1.10, 1.5, 1.86, 1.98, 2.3, 2.68, 2.76, 2.95, 3.12], [.98, 1.10, 1.86, 1.98, 2.68, 2.76, 3.12], [.98, 1.90, 2.72, 3.12]][lod]
    for s in (-1, 1):
        F = nose(m, s, side, rf if lod == 0 else rf[1::2], zb, zf, 6, us, ys, pick); [lamp(m, x * .42, 3.22, s * 8.60, s, .10, False, lod) for x in ((-1, 1) if s > 0 else ())]; [lamp(m, x * 1.05, 1.62, F(.72, 1.6), s, .07, True, lod, None, 60 if s < 0 else 4) for x in (-1, 1)]
        if lod < 2: m.box((0, .62, s * 8.55), (1.15, .17, .035), 'METAL', (.13, .125, .12)); coupler(m, s * 9, s, lod); m.box((0, 2.92, F(0, 2.92)), (.32, .10, .03), 'METAL', (.62, .62, .58))
        if lod == 0:
            for x in (-.40, .40): m.box((x, 2.02, F(.27, 2.0) + s * .004), (.018, .92, .018), 'METAL', (.30, .04, .02)); m.cyl((x * 2.95, 1.25, s * 8.70), (x * 2.95, 1.85, s * 8.70), .013, .013, 5, 'GALV')
            [m.cyl((x, 1.98, F(.5, 1.98) + s * .02), (x + .2, 2.5, F(.5, 2.5) + s * .02), .010, .008, 4, 'RUBBER', par=1) for x in (-.85, .65)]
    for z in (-6.1, 6.1): bogie(m, z, lod, 2.0, powered=False)
    under(m, r, -4.4, 4.4, lod, .38, .98, (.10, .092, .085))
    if lod < 2: # exhaust stacks, tank and roof ventilators
        [m.cyl((x, 3.40, .9), (x, 3.86, .9), .075, .075, 8, 'METAL', (.05, .045, .04)) for x in (-.9,)]; [m.box((x, 3.55, z), (.17, .08, .22), 'METAL', (.23, .23, .22)) for z in (-6, -3.6, -1.2, 3.6, 6) for x in ((-.5, .5) if lod == 0 else (0,))]
    return m
def loco(lod): # electric freight locomotive
    r = random.Random(9); m = M(); B_, C_, K = (.018, .07, .24), (.68, .60, .42), (.09, .092, .10); side = [(1.36, .95), (1.45, 1.10), (1.45, 2.95), (1.36, 3.18)]; rf = [(1.12, 3.36), (.70, 3.46), (0, 3.50)]; zb = 7.0; st = lambda c, y0, y1: (y0, y1, 'METAL', c, 0)
    rows = [st(K, .95, 1.10), st(B_, 1.10, 1.52), st(C_, 1.52, 1.64), st(B_, 1.64, 3.18)]; hs = [(z, .50, 2.05, 2.72) for z in (-6.45, 6.45)]; gr = [(z, 1.25, 2.12, 2.78) for z in (-4.2, -2.52, -.84, .84, 2.52, 4.2)]; al = [(z - w / 2, z + w / 2, a, b) for z, w, a, b in hs + gr]; FAR[0] = lod == 2; al = al if lod < 2 else [al[0], (-4.7, 4.7, 2.2, 2.7), al[1]]; hull(m, side if lod < 2 else [(1.43, .95), (1.43, 3.18)], rf, -zb, zb, rows, al if lod < 2 else [], (.20, .21, .22), lod)
    for s in (-1, 1):
        for k, h in enumerate(al):
            g = k > 1 or lod == 2 and k == 1; X = [(1.45 - (.05 if lod < 2 else -.03), 0), (1.45 - (.05 if lod < 2 else -.03), 4)]; skin(m, s, X, [(h[2], h[3], *(('METAL', (.05, .055, .065), 0) if g else ('GLASS', (1, 1, 1), 0)))], h[0], h[1], [])
            if lod == 0:
                ring(m, s, side, h, .06, 'METAL', (.35, .36, .37), .03, -.008)
                if g: [m.box((s * 1.42, h[2] + .07 + j * .085, (h[0] + h[1]) / 2), (.022, .012, (h[1] - h[0]) / 2 - .02), 'METAL', (.16, .18, .22)) for j in range(7)]
        if lod == 0: m.box((s * 1.455, 1.95, s * 5.55), (.012, .90, .33), 'METAL', tuple(q * .8 for q in B_)); m.box((s * 1.475, 1.85, s * 5.30), (.02, .05, .03), 'GALV'); [m.cyl((s * 1.50, 1.2, s * 5.55 + q), (s * 1.50, 2.2, s * 5.55 + q), .014, .014, 5, 'GALV') for q in (-.40, .40)]
    zf = lambda y: 7.62 - max(0, y - 1.9) * .22
    def pick(u, y):
        a = abs(u)
        if 2.08 < y < 2.78 and .05 < a < .86: return 'GLASS', (1, 1, 1), 0
        return 'METAL', K if y < 1.10 else C_ if 1.52 < y < 2.0 else B_ if y < 3.2 else (.20, .21, .22), 0
    us = [[0, .05, .45, .86, .93, .975, 1], [0, .05, .86, 1], [0, .86, 1]][lod]; ys = [[.95, 1.10, 1.52, 1.75, 2.0, 2.08, 2.45, 2.78, 3.0, 3.18], [.95, 1.10, 1.52, 2.0, 2.08, 2.78, 3.18], [.95, 1.52, 2.0, 2.78, 3.18]][lod]
    for s in (-1, 1):
        F = nose(m, s, side, rf if lod == 0 else rf[1:], zb, zf, 6, us, ys, pick); [lamp(m, x * .95, 1.76, F(.65, 1.76), s, .10, s < 0, lod) for x in (-1, 1)]
        if lod < 2: m.box((0, .55, s * 7.55), (1.25, .24, .05), 'METAL', (.12, .12, .12)); coupler(m, s * 8, s, lod); m.box((0, 1.38, F(0, 1.38)), (.34, .075, .02), 'METAL', (.75, .75, .73))
        if lod == 0:
            m.box((0, 1.00, s * 7.72), (1.30, .02, .16), 'METAL', (.20, .20, .20)); [m.tube([(x * 1.28, .75, s * 7.80), (x * 1.28, 1.58, s * 7.80), (x * .95, 1.58, s * 7.80)], .016, 5, 'METAL', (.75, .75, .72)) for x in (-1, 1)]
            for y in (.40, .62): m.box((0, y, s * 7.61), (1.22, .05, .012), 'METAL', YEL)
    for z in (-5.0, 0, 5.0) if lod < 2 else (-5.0, 5.0): bogie(m, z, lod, 2.2)
    lod < 2 and (under(m, r, -3.2, -1.8, lod), under(m, r, 1.8, 3.2, lod))
    for z, s in ((-5.2, 1), (5.2, -1)): pantograph(m, z, 3.52, lod, s)
    m.box((0, 3.58, 0), (.70, .12, 2.6), 'METAL', (.24, .25, .26), skip='d') if lod < 2 else None
    if lod == 0: [m.cyl((x, 3.5, z), (x, 3.78, z), .06, .04, 8, 'METAL', (.45, .20, .10)) for z in (-3.6, -3.0, 3.0, 3.6) for x in (-.35,)]; m.tube([(-.35, 3.80, -5.0), (-.35, 3.80, 5.0)], .015, 5, 'METAL', (.45, .24, .12))
    return m
def wagon_box(lod): # container flat wagon, 20 m over couplers, five 12-foot containers
    r = random.Random(10); m = M(); K = (.07, .10, .16); m.box((0, .92, 0), (.28, .13, 9.6), 'METAL', K); [m.box((s * 1.22, .94, 0), (.06, .11, 9.6), 'METAL', K) for s in (-1, 1)]; m.box((0, 1.01, 0), (1.28, .025, 9.65), 'METAL', (.10, .12, .16)) if lod == 2 else [m.box((0, .97, z), (1.28, .06, .10), 'METAL', K) for z in [-9.5 + 19 * k / (12 if lod == 0 else 5) for k in range(13 if lod == 0 else 6)]]
    cols = [(.25, .035, .06), (.25, .035, .06), (.05, .16, .28), (.30, .31, .30), (.25, .035, .06)]
    for k, c in enumerate(cols):
        z = (k - 2) * 3.86; c = tuple(q * r.uniform(.85, 1.1) for q in c); y0, y1 = 1.06, 3.56; m.box((0, (y0 + y1) / 2, z), (1.20, (y1 - y0) / 2, 1.81), 'METAL', c)
        if lod < 2:
            for s in (-1, 1):
                for y in (y0 + .06, y1 - .06): m.box((s * 1.20, y, z), (.025, .06, 1.82), 'METAL', c)
                for q in (-1.77, 1.77): m.box((s * 1.20, (y0 + y1) / 2, z + q), (.03, 1.25, .055), 'METAL', c)
        if lod == 0:
            for s in (-1, 1):
                for j in range(-7, 8):
                    if j: m.box((s * 1.205, 2.31, z + j * .222), (.018, 1.12, .045), 'METAL', c, skip='ud' + ('l' if s > 0 else 'r'))
                panel(m, s * 1.232, 2.75, z - s * .9, 1.0, .42, 'METAL', (.72, .72, .70), 0, 'r' if s > 0 else 'l'); text(m, ['COAST 31', 'COAST 31', 'HAYATE', 'KITA 07', 'COAST 31'][k], s * 1.25, 2.75, z - s * .9, .15, 'METAL', (.05, .05, .06), 0, 'r' if s > 0 else 'l', wide=.85); [m.cyl((s * 1.245, y0 + .1, z + s * .9 + q), (s * 1.245, y1 - .1, z + s * .9 + q), .017, .017, 5, 'GALV') for q in (-.25, .25)]
    for z in (-7.0, 7.0): bogie(m, z, lod, 1.9, powered=False)
    for s in (-1, 1):
        if lod < 2: coupler(m, s * 10, s, lod)
        if lod == 0: m.tube([(-1.2, 1.0, s * 9.7), (-1.2, 1.75, s * 9.7), (-.7, 1.75, s * 9.7), (-.7, 1.0, s * 9.7)], .018, 5, 'METAL', (.72, .72, .70)); m.cyl((.8, 1.35, s * 9.72), (.8, 1.35, s * 9.76), .20, .20, 14, 'METAL', (.5, .5, .48))
    if lod == 0: m.cyl((.55, .72, -1.4), (.55, .72, .4), .18, .18, 10, 'METAL', K); m.box((-.7, .70, .4), (.3, .16, .6), 'METAL', K)
    if lod == 2: [lamp(m, x, 1.0, -9.68, -1, .06, True, 2) for x in (-1, 1)]
    else: [lamp(m, x, 1.0, -9.68, -1, .06, True, lod) for x in (-1, 1)]
    return m
def wagon_tank(lod): # tank wagon, 14 m over couplers
    m = M(); G_ = (.035, .13, .075); n = [28, 14, 7][lod]; y, R = 2.36, 1.24; m.cyl((0, y, -5.6), (0, y, 5.6), R, R, n, 'METAL', G_, caps=False)
    for s in (-1, 1): m.cyl((0, y, s * 5.6), (0, y, s * 5.95), R, R * .80, n, 'METAL', G_, caps=False); m.cyl((0, y, s * 5.95), (0, y, s * 6.10), R * .80, R * .35, n, 'METAL', G_)
    m.box((0, .93, 0), (.30, .14, 6.7), 'METAL', (.06, .06, .06))
    for z in (-4.4, 4.4): m.box((0, 1.20, z), (1.05, .20, .55), 'METAL', (.07, .07, .07)); bogie(m, z, lod, 1.85, powered=False)
    if lod < 2:
        for z in (-3.0, 0, 3.0): m.cyl((0, y, z - .05), (0, y, z + .05), R + .018, R + .018, n, 'METAL', tuple(q * .8 for q in G_), caps=False)
        m.cyl((0, 3.45, 0), (0, 3.86, 0), .36, .36, 16 if lod == 0 else 8, 'METAL', G_); m.cyl((0, 3.86, 0), (0, 3.91, 0), .40, .30, 16 if lod == 0 else 8, 'METAL', (.10, .15, .12)); [coupler(m, s * 7, s, lod) for s in (-1, 1)]
    if lod == 0:
        for s in (-1, 1):
            m.box((s * .62, 3.62, 0), (.24, .02, 2.2), 'GALV'); m.tube([(s * .90, 3.60, -2.2), (s * .90, 4.10, -2.2), (s * .90, 4.10, 2.2), (s * .90, 3.60, 2.2)], .018, 5, 'METAL', YEL); [m.cyl((s * .90, 3.40, z), (s * .90, 4.10, z), .015, .015, 5, 'METAL', YEL) for z in (-1.1, 0, 1.1)]
            for x in (.18, -.18): m.cyl((s * 1.32, 1.0, x), (s * .92, 3.62, x), .018, .018, 5, 'METAL', (.6, .6, .58))
            for j in range(8): t = (j + .5) / 8; m.cyl((s * (1.32 - .4 * t), 1.0 + 2.62 * t, -.18), (s * (1.32 - .4 * t), 1.0 + 2.62 * t, .18), .012, .012, 4, 'METAL', (.6, .6, .58))
            panel(m, s * 1.262, 2.42, s * 3.9, .95, .40, 'METAL', (.75, .75, .73), 0, 'r' if s > 0 else 'l'); text(m, 'TAKA 243', s * 1.282, 2.42, s * 3.9, .15, 'METAL', (.05, .05, .05), 0, 'r' if s > 0 else 'l', wide=.8); panel(m, s * 1.262, 2.42, s * -3.9, .50, .50, 'METAL', (.03, .03, .03), 0, 'r' if s > 0 else 'l'); text(m, '危', s * 1.282, 2.42, s * -3.9, .36, 'METAL', (.85, .72, .05), 0, 'r' if s > 0 else 'l')
            m.tube([(-1.1, .95, s * 6.75), (-1.1, 1.75, s * 6.75), (-.5, 1.75, s * 6.75), (-.5, .95, s * 6.75)], .018, 5, 'METAL', (.72, .72, .70)); m.box((0, .95, s * 6.45), (1.15, .03, .28), 'GALV')
        m.cyl((.0, 1.12, -.2), (0, .62, -.2), .12, .10, 8, 'METAL', (.10, .10, .10))
    lod < 2 and [lamp(m, x, 1.05, -6.78, -1, .06, True, lod) for x in (-1, 1)]
    return m
def train(name, f, L, h, tags, w=1.45): model(name, f, 'vehicle', w, L / 2, h, centre=True, tags=tags, boxes=[(0, 0, w, L / 2, .3, h)], far=[70, 380, 2600])
train('rlcommend', commuter('e'), 20, 3.95, 'train,commuter,front'); train('rlcommtail', commuter('t'), 20, 3.95, 'train,commuter,tail'); train('rlcommmid', commuter('m'), 20, 5.1, 'train,commuter,middle')
train('rltram', tram, 14, 5.1, 'train,tram,single'); train('rlmetroend', metro('e'), 18, 3.8, 'train,metro,front'); train('rlmetrotail', metro('t'), 18, 3.8, 'train,metro,tail'); train('rlmetromid', metro('m'), 18, 5.1, 'train,metro,middle')
train('rlexpend', express('e'), 20, 3.7, 'train,express,front'); train('rlexptail', express('t'), 20, 3.7, 'train,express,tail'); train('rlexpmid', express('m'), 20, 5.1, 'train,express,middle')
train('rldiesel', diesel, 18, 3.9, 'train,diesel,single'); train('rlloco', loco, 16, 5.1, 'train,freight,front'); train('rlwagbox', wagon_box, 20, 3.6, 'train,freight,wagon'); train('rlwagtank', wagon_tank, 14, 4.1, 'train,freight,wagon')

# ------------------------------------------------------------ B) track: pieces along z, their ends are plain cross-sections that meet the next piece
RUSTY, RUSTC, RX = (.20, .115, .070), (.17, .16, .15), GAUGE / 2 + .0325
RAIL = [(.0725, -.174), (.0725, -.163), (.012, -.148), (.012, -.046), (.0325, -.037), (.0325, -.007), (.027, 0)] # 60 kg/m rail, right half
def rails(m, x, z0, z1, lod, rust=RUSTC):
    for s in (-1, 1):
        c = x + s * RX
        if lod == 2: m.poly([(c - .05, 0, z1), (c + .05, 0, z1), (c + .05, 0, z0), (c - .05, 0, z0)], 'METAL', (.34, .32, .30)); continue
        P = [(c + a, b) for a, b in (sym(RAIL) if lod == 0 else sym([(.0725, -.174), (.0325, -.12), (.030, 0)]))]; k = len(P) // 2 - 1; ext(m, P, z0, z1, 'METAL', rust, 0, False, skip=(k, len(P) - 1)); m.poly([(c - .027, 0, z1), (c + .027, 0, z1), (c + .027, 0, z0), (c - .027, 0, z0)], 'GALV' if rust == RUSTC else 'METAL', (.34, .26, .21))
def sleepers(m, x, lod, wood=False, n=8, r=None, y=-.176):
    if lod == 2: return
    for k in range(n):
        z = -2.5 + 5 * (k + .5) / n; g = r.uniform(.75, 1.2) if r else 1; col = (.105 * g, .080 * g, .060 * g) if wood else (.47 * g, .46 * g, .43 * g); mat = 'WOOD' if wood else 'CONCRETE'; dz, dx, w = (r.uniform(-.02, .02), r.uniform(-.04, .04), r.uniform(.105, .125)) if wood else (0, 0, .12)
        if lod == 0:
            if wood: m.box((x + dx, y - .075, z + dz), (1.05, .075, w), mat, col, 0, r.uniform(-.012, .012), 'd')
            else: exx(m, [(z - .14, y - .17), (z + .14, y - .17), (z + .10, y), (z - .10, y)], x - 1.0, x + 1.0, mat, col)
            for s in (-1, 1): [m.box((x + s * RX + q * .105, y + .022, z), (.035, .022, .05), 'METAL', RUSTY if wood else (.10, .10, .10), skip='d') for q in (-1, 1)]
        else: m.box((x, y - .08, z), (1.0, .08, .12), mat, col, skip='dlr')
def ballast(m, w, lod, col=(1, 1, 1), y=-.225): # bed from shoulder to shoulder; below the formation it runs on into the ground
    s = 1.5; b = w + s * (y + .85); P = [(b, -.85), (w, y), (0, y - (.04 if w > 2 else 0)), (-w, y), (-b, -.85)]
    for a, c in zip(P, P[1:]): m.poly([(*a, 2.5), (*a, -2.5), (*c, -2.5), (*c, 2.5)], 'BALLAST', col, 0, None, True)
def track(xs, wood=False, seed=3):
    def make(lod):
        r = random.Random(seed); m = M(); ballast(m, max(xs) + 1.42, lod, (.80, .74, .66) if wood else (1, 1, 1))
        for x in xs: rails(m, x, -2.5, 2.5, lod, RUSTY if wood else RUSTC); sleepers(m, x, lod, wood, 8, r)
        if lod == 0 and not wood: # signal cables in a trough beside the bed
            m.box((max(xs) + 1.78, -.40, 0), (.16, .09, 2.5), 'CONCRETE', (.40, .40, .38), skip='fbd')
        if wood and lod < 2: # weeds between the sleepers
            for k in range(16 if lod == 0 else 0): g = A.grass(seed * 50 + k, 9, r.uniform(.12, .34)); m.add(g, (r.choice((-1, 1)) * r.choice((r.uniform(.8, 1.6), r.uniform(0, .45), r.uniform(1.1, 1.9))), -.24 - .06 * r.random(), r.uniform(-2.0, 2.0)), r.uniform(0, 6), r.uniform(.4, .8))
        return m
    return make
def slab_track(xs):
    def make(lod):
        m = M()
        for x in xs:
            rails(m, x, -2.5, 2.5, lod)
            ext(m, [(x + 1.45, -.60), (x + 1.45, -.40), (x - 1.45, -.40), (x - 1.45, -.60)], -2.5, 2.5, 'CONCRETE', (.38, .38, .37), 0, False, skip=(3,))
            if lod == 2: m.poly([(x - 1.1, -.21, 2.5), (x + 1.1, -.21, 2.5), (x + 1.1, -.21, -2.5), (x - 1.1, -.21, -2.5)], 'CONCRETE', (.50, .50, .48)); continue
            m.box((x, -.31, 0), (1.10, .10, 2.47), 'CONCRETE', (.50, .50, .48), skip='d')
            if lod == 0:
                for k in range(8):
                    z = -2.5 + 5 * (k + .5) / 8
                    for s in (-1, 1): m.box((x + s * RX, -.195, z), (.17, .018, .09), 'METAL', (.12, .12, .12), skip='d'); [m.box((x + s * RX + q * .105, -.155, z), (.03, .025, .05), 'METAL', (.09, .09, .09), skip='d') for q in (-1, 1)]
        return m
    return make
def piece(name, f, L, w, h, tags, boxes=None, far=None, **k): model(name, f, 'rail', w, L / 2, h, centre=True, tags=tags, boxes=boxes or [], far=far, **k)
FT = [55, 230, 2600]
piece('rltrack2', track((-2, 2)), 5, 4.36, .1, 'track,double,ballast', far=FT); piece('rltrack1', track((0,)), 5, 2.36, .1, 'track,single,ballast', far=FT); piece('rltrack1w', track((0,), True, 5), 5, 2.36, .3, 'track,single,ballast,old', far=FT)
piece('rlslab2', slab_track((-2, 2)), 5, 3.45, .1, 'track,double,slab', far=FT); piece('rlslab1', slab_track((0,)), 5, 1.45, .1, 'track,single,slab', far=FT)

WIRE, CARRY, MAST = 5.10, 6.05, 4.55 # contact wire, catenary wire, x of the masts
def insul(m, a, b, lod): # ribbed insulator between two points
    a, b = V(*a), V(*b); m.cyl(a, b, .022, .022, 5, 'METAL', (.42, .20, .11), caps=False)
    if lod == 0: [m.cyl(a.lerp(b, t - .05), a.lerp(b, t + .05), .058, .035, 8, 'METAL', (.42, .20, .11)) for t in (.2, .4, .6, .8)]
def arm(m, xm, x, lod): # hinged bracket from the mast at xm to the wires over the track at x
    s = 1 if xm > x else -1; n = 6 if lod == 0 else 3; g = ('GALV', (1, 1, 1)); f = xm - s * .16
    insul(m, (f, CARRY - .75, 0), (f - s * .42, CARRY - .62, 0), lod); insul(m, (f, CARRY + .30, 0), (f - s * .42, CARRY + .22, 0), lod); m.cyl((f - s * .42, CARRY - .62, 0), (x, CARRY + .02, 0), .026, .026, n, *g); m.cyl((f - s * .42, CARRY + .22, 0), (x + s * .35, CARRY - .02, 0), .020, .020, n, *g)
    if lod == 0: m.cyl((f - s * .75, CARRY - .50, 0), (x - s * .30, CARRY - .50, 0), .018, .018, 5, *g); m.tube([(x - s * .30, CARRY - .50, 0), (x - s * .22, WIRE + .16, 0), (x, WIRE + .02, 0)], .010, 4, *g); m.box((x, CARRY, 0), (.03, .04, .05), *g)
    if lod == 0: m.box((f + s * .02, CARRY - .75, 0), (.05, .07, .09), *g); m.box((f + s * .02, CARRY + .30, 0), (.05, .07, .09), *g)
def pole_concrete(m, x, h, lod, y0=-1.6): m.cyl((x, y0, 0), (x, h, 0), .19, .13, [14, 7, 4][lod], 'CONCRETE', (.50, .50, .48)); lod < 2 and m.cyl((x, h, 0), (x, h + .03, 0), .14, .05, [14, 7, 4][lod], 'CONCRETE', (.4, .4, .39))
def mast_single(lod):
    m = M(); pole_concrete(m, MAST, 8.0, lod); arm(m, MAST, 2, lod) if lod < 2 else beam(m, (MAST, CARRY - .6, 0), (2, CARRY, 0), .07, .07, 'GALV')
    if lod < 2:
        m.box((MAST + .02, 7.55, 0), (.55, .035, .035), 'GALV'); [insul(m, (MAST + q, 7.58, 0), (MAST + q, 7.80, 0), lod) for q in (-.45, .5)]; m.box((MAST, -.42, 0), (.34, .16, .34), 'CONCRETE', (.42, .42, .40))
    if lod == 0: [m.cyl((MAST, y, -.015), (MAST, y + .05, -.015), .20, .20, 14, 'GALV', caps=False) for y in (CARRY - .77, CARRY + .27, 7.50)]; m.box((MAST - .19, 1.6, 0), (.008, .16, .10), 'METAL', (.75, .75, .72)); text(m, '24', MAST - .205, 1.6, 0, .11, 'METAL', (.02, .02, .02), 0, 'l'); [m.box((MAST, .30 + k * .12, 0), (.186, .06, .001), 'METAL', YEL) for k in ()]
    return m
def lattice(m, a, b, w, h, n, mat, col, lod, t=.05): # square lattice girder from a to b
    a, b = V(*a), V(*b); d = (b - a).normalized(); u = (d.cross(V(0, 1, 0)) if abs(d.y) < .9 else V(0, 0, 1)).normalized(); v = u.cross(d); C = lambda t_, i, j: a.lerp(b, t_) + u * i * w / 2 + v * j * h / 2
    for i in (-1, 1): [beam(m, C(0, i, j), C(1, i, j), t, t, mat, col, 0, False) for j in (-1, 1)]
    for k in range(n):
        s = 1 if k & 1 else -1
        for i in ((-1, 1) if lod == 0 else (1,)): beam(m, C(k / n, i, -s), C((k + 1) / n, i, s), t * .5, t * .5, mat, col, 0, False); lod or beam(m, C(k / n, -i * s, i), C((k + 1) / n, i * s, i), t * .5, t * .5, mat, col, 0, False)
def mast_portal(lod):
    m = M(); g = ('METAL', (.44, .46, .47)); H = 7.35
    if lod == 2:
        for s in (-1, 1): m.box((s * MAST, H / 2 - .5, 0), (.12, H / 2 + .5, .12), *g, skip='ud'); beam(m, (s * MAST, CARRY + .3, 0), (s * 2, CARRY, 0), .06, .06, *g)
        m.box((0, H - .15, 0), (MAST, .18, .12), *g); return m
    for s in (-1, 1):
        lattice(m, (s * MAST, -.5, 0), (s * MAST, H, 0), .34, .34, 11 if lod == 0 else 3, *g, lod, .06); m.box((s * MAST, -.75, 0), (.36, .38, .36), 'CONCRETE', (.42, .42, .40)); beam(m, (s * (MAST - .1), H - 1.0, 0), (s * (MAST - 1.0), H - .32, 0), .05, .05, *g)
        m.box((s * 1.10, H - .75, 0), (.045, .95, .045), *g); arm(m, s * .98, s * 2, lod); lod == 0 and (m.box((s * MAST, H + .06, 0), (.10, .06, .5), *g), [insul(m, (s * MAST, H + .1, q), (s * MAST, H + .36, q), lod) for q in (-.4, .4)])
    lattice(m, (-MAST, H - .16, 0), (MAST, H - .16, 0), .30, .34, 14 if lod == 0 else 4, *g, lod, .055); return m
def wires(xs):
    def make(lod):
        m = M()
        for x in xs:
            for y, q in ((WIRE, .008), (CARRY, .009)): m.cyl((x, y, -2.5), (x, y, 2.5), q, q, 4 if lod == 0 else 3, 'METAL', (.10, .075, .055), caps=False)
            if lod == 0: m.cyl((x, WIRE, 0), (x, CARRY, 0), .005, .005, 3, 'METAL', (.10, .08, .06), caps=False)
        return m
    return make
MB = lambda x: (x, 0, .22, .22, -1, 7.5)
piece('rlmastportal', mast_portal, .8, 4.9, 7.7, 'mast,double,portal', [MB(MAST), MB(-MAST)], [90, 350, 1500]); piece('rlmastsingle', mast_single, .8, 5.2, 8.03, 'mast,cantilever', [MB(MAST)], [90, 350, 1500])
piece('rlwire2', wires((-2, 2)), 5, 2.1, 6.1, 'wire,double', lods=2, far=[60, 300, 300]); piece('rlwire1', wires((0,)), 5, .1, 6.1, 'wire,single', lods=2, far=[60, 300, 300])

def signal(lod): # three-aspect colour light signal, shows green towards +z
    m = M(); n = 12 if lod == 0 else 6; m.cyl((0, -1.1, 0), (0, 4.75, 0), .07, .06, n, 'GALV'); m.box((0, -.52, 0), (.24, .16, .24), 'CONCRETE', (.42, .42, .40)); ext(m, [(.27, 3.25), (.27, 4.75), (.16, 4.95), (-.16, 4.95), (-.27, 4.75), (-.27, 3.25), (-.16, 3.05), (.16, 3.05)], .07, .11, 'METAL', BLACK); m.box((0, 4.0, .0), (.14, .68, .08), 'METAL', (.06, .06, .06))
    for y, c, b in ((4.52, (1, .04, .02), 0), (4.0, (1, .55, .03), 0), (3.48, (.05, 1, .45), 70 | DAY)):
        m.cyl((0, y, .11), (0, y, .13), .10, .10, n, 'EMISSIVE' if b else 'METAL', c if b else tuple(q * .12 for q in c), b)
        if lod == 0:
            for k in range(8): a, d = pi * k / 8, pi * (k + 1) / 8; m.poly([(.125 * cos(a), y + .125 * sin(a), .11), (.125 * cos(d), y + .125 * sin(d), .11), (.125 * cos(d), y + .125 * sin(d), .36), (.125 * cos(a), y + .125 * sin(a), .36)], 'METAL', BLACK)
    if lod == 0:
        for x in (-.17, .17): m.cyl((x, -.4, -.32), (x, 4.3, -.12), .016, .016, 5, 'GALV')
        for k in range(15): t = (k + .5) / 15; m.cyl((-.17, -.4 + 4.7 * t, -.32 + .2 * t), (.17, -.4 + 4.7 * t, -.32 + .2 * t), .011, .011, 4, 'GALV')
        m.box((0, 1.5, .08), (.13, .20, .008), 'METAL', (.78, .78, .75)); text(m, '3', 0, 1.5, .092, .24); m.box((0, .5, -.16), (.18, .28, .11), 'METAL', (.40, .42, .42))
    return m
def buffer(lod): # sliding buffer stop at the end of a track, the train comes from +z; single track at x = 0
    m = M(); y_ = ('METAL', YEL)
    for s in (-1, 1): x = s * RX; ibeam(m, (x, .06, .7), (x, .06, -2.2), .16, .12, 'METAL', (.12, .11, .10)); beam(m, (x, .1, -.0), (x, 1.12, -.0), .16, .16, *y_); beam(m, (x, .12, -1.9), (x, 1.0, -.08), .12, .14, *y_)
    m.box((0, .92, .04), (1.15, .19, .11), 'METAL', (.42, .03, .02))
    if lod == 0:
        for k in range(6): x = -1.05 + .42 * k; m.poly([(x, .75, .165), (x + .17, .75, .165), (x + .30, 1.09, .165), (x + .13, 1.09, .165)], 'METAL', (.80, .80, .78))
        for s in (-1, 1): m.box((s * .60, .90, .22), (.17, .17, .05), 'RUBBER', par=1)
    m.box((0, 1.38, 0), (.30, .22, .03), 'METAL', (.03, .03, .03)); [m.cyl((x, 1.38, .03), (x, 1.38, .06), .085, .085, 10 if lod == 0 else 5, 'EMISSIVE', (1, .04, .02), 50 | DAY) for x in (-.15, .15)]; m.box((0, 1.12, 0), (.04, .07, .02), *y_); return m
def fence(lod): # green mesh fence; y = 0 is the ground, runs along z from -1.25 to 1.25, one post at -1.25 (the next piece brings the other)
    m = M(); c = ('METAL', (.035, .16, .085)); m.box((0, .70, -1.25), (.03, 1.12, .03), *c)
    if lod == 1: [m.box((0, y, 0), (.012, .012, 1.25), *c, skip='fb') for y in (.08, .62, 1.2, 1.78)]; [m.box((0, .93, -1.25 + 2.5 * k / 10), (.007, .85, .007), *c, skip='ud') for k in range(1, 10)]; return m
    for y in (.08, .62, 1.2, 1.78): # panel folds
        m.box((0, y, 0), (.006, .006, 1.25), *c, skip='fb'); m.box((.028, y + .05, 0), (.005, .005, 1.25), *c, skip='fb')
    for k in range(1, 9): m.box((0, .08 + .20 * k, 0), (.004, .004, 1.25), *c, skip='fb')
    for k in range(1, 40): m.box((0, .94, -1.25 + 2.5 * k / 40), (.0035, .87, .0035), *c, skip='ud')
    m.box((0, 1.83, -1.25), (.036, .015, .036), *c); m.box((0, -.05, -1.25), (.12, .10, .12), 'CONCRETE', (.45, .45, .43)); return m
def uwall(lod): # open concrete trough for the line below ground: inner width 9.4 m, walls up to 3 m above the rail
    m = M(); c = ('CONCRETE', (.46, .46, .44)); P = [(5.05, -1.05), (5.05, 3.0), (4.70, 3.0), (4.70, -.55), (-4.70, -.55), (-4.70, 3.0), (-5.05, 3.0), (-5.05, -1.05)]; ext(m, P, -2.5, 2.5, *c, 0, False)
    if lod < 2:
        for s in (-1, 1):
            m.box((s * 4.875, 3.05, 0), (.235, .05, 2.5), 'CONCRETE', (.52, .52, .50), skip='fb')
            if lod == 0: m.box((s * 4.69, 1.22, 2.44), (.012, 1.77, .02), 'CONCRETE', (.16, .16, .155), skip='ud'); [m.box((s * 4.62, y, 0), (.05, .012, 2.5), 'GALV', skip='fb') for y in (.75, 1.05)]; [m.cyl((s * 4.60, y + .06, -2.5), (s * 4.60, y + .06, 2.5), .035, .035, 6, 'RUBBER', par=1, caps=False) for y in (.75, 1.05)]; [m.cyl((s * 4.71, 1.9, z), (s * 4.66, 1.9, z), .035, .035, 8, 'METAL', (.05, .05, .05)) for z in (-1.4, 1.1)]
            m.box((s * 4.40, -.42, 0), (.28, .13, 2.5), 'CONCRETE', (.40, .40, .38), skip='fbd')
    return m
def relay(lod): # grey equipment cabinet; y = 0 is the ground, doors to +z
    m = M(); g = ('METAL', (.46, .48, .47)); m.box((0, .06, 0), (.62, .20, .34), 'CONCRETE', (.45, .45, .43)); m.box((0, .97, 0), (.55, .72, .27), *g); ext(m, sym([(.60, 1.69), (.60, 1.73), (0, 1.80)]), -.33, .33, 'METAL', (.40, .42, .41))
    if lod == 0:
        m.box((0, .97, .275), (.008, .66, .006), 'METAL', BLACK); [m.box((s * .27, .97, .28), (.25, .64, .010), *g) for s in (-1, 1)]; [m.box((s * .06, 1.0, .30), (.012, .09, .015), 'GALV') for s in (-1, 1)]; [m.box((s * .27, .45 + .035 * k, .295), (.16, .008, .006), 'METAL', (.10, .10, .10)) for s in (-1, 1) for k in range(5)]; panel(m, .27, 1.35, .295, .20, .20, 'METAL', YEL); text(m, '!', .27, 1.35, .312, .14)
        [m.cyl((x, .2, -.31), (x, -.3, -.31), .035, .035, 7, 'METAL', (.12, .12, .12)) for x in (-.3, -.1, .1)]; m.box((.30, .30, -.32), (.02, .02, .02), 'GALV')
    return m
piece('rlsignal', signal, .7, .3, 4.95, 'signal', [(0, 0, .12, .12, -1, 4.9)], [70, 400, 900], breaks=0); piece('rlbuffer', buffer, 3, 1.2, 1.6, 'buffer,single', [(0, -.7, 1.1, 1.4, -.2, 1.2)], [70, 300, 300], lods=2)
model('rlfence', fence, 'rail', .05, 1.25, 1.85, lods=2, centre=True, tags='fence', boxes=[(0, 0, .05, 1.25, -.2, 1.8)], far=[35, 260, 260], breaks=11); piece('rluwall', uwall, 5, 5.05, 3.1, 'trough,double', [(4.88, 0, .2, 2.5, -1, 3.1), (-4.88, 0, .2, 2.5, -1, 3.1)]); model('rlrelay', relay, 'prop', .62, .34, 1.8, lods=2, centre=True, tags='rail,cabinet', bevel=.006, boxes=[(0, 0, .6, .33, -.2, 1.8)], breaks=16)

# ------------------------------------------------------------ C) bridges: formation at -0.55 (put rlslab2 or rltrack2 on top), every span rests on a pier cap whose top is at y = -2.35
SEAT = -2.35
def prism(m, prof, y0, y1, mat, col=(1, 1, 1), par=0, caps=True, top=None, smooth=False): # upright prism over the profile (x, z); top: another profile for tapered shapes
    ar = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(prof, prof[1:] + prof[:1])); t = top or prof
    if ar < 0: prof, t = prof[::-1], t[::-1]
    n = len(prof)
    for i in range(n): a, b, c, d = prof[i], prof[(i + 1) % n], t[(i + 1) % n], t[i]; m.poly([(a[0], y0, a[1]), (d[0], y1, d[1]), (c[0], y1, c[1]), (b[0], y0, b[1])], mat, col, par, None, smooth)
    if caps: m.poly([(x, y0, z) for x, z in prof], mat, col, par); m.poly([(x, y1, z) for x, z in reversed(t)], mat, col, par)
def cham(w, d, c): return [(w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c), (-w + c, -d), (w - c, -d)] # rectangle with cut corners
def oval(w, d, n): return [(w * cos(2 * pi * k / n), d * sin(2 * pi * k / n)) for k in range(n)]
def railing(m, x, z0, z1, y0, y1, lod, mat='METAL', col=(.30, .32, .33), step=2.0, mids=2):
    if lod == 2: m.box((x, y1, (z0 + z1) / 2), (.03, .04, (z1 - z0) / 2), mat, col, skip='fb'); return
    n = max(1, round((z1 - z0) / step)); [m.box((x, (y0 + y1) / 2, z0 + (z1 - z0) * (k + .5) / n), (.025, (y1 - y0) / 2, .025), mat, col, skip='d') for k in range(n)]
    for j in range(mids + 1): y = y1 - (y1 - y0) * j / (mids + 1); m.box((x, y, (z0 + z1) / 2), (.022, .022, (z1 - z0) / 2), mat, col, skip='fb')
def viaduct(lod):
    m = M(); c, d = (.50, .50, .475), (.43, .43, .41); H = 10
    ext(m, [(5.25, -.95), (5.25, .45), (5.02, .45), (5.02, -.55), (-5.02, -.55), (-5.02, .45), (-5.25, .45), (-5.25, -.95), (-4.4, -1.08), (4.4, -1.08)], -H, H, 'CONCRETE', c, 0, lod < 2)
    if lod == 2: ext(m, [(3.9, SEAT), (4.2, -1.08), (-4.2, -1.08), (-3.9, SEAT)], -H + .3, H - .3, 'CONCRETE', d, 0, False); return m
    for x in (-2.35, 2.35): ext(m, [(x + 1.10, SEAT), (x + 1.55, -1.06), (x - 1.55, -1.06), (x - 1.10, SEAT)], -H + .04, H - .04, 'CONCRETE', d)
    for z in (-9.55, -3.3, 3.3, 9.55): m.box((0, -1.62, z), (1.25, .52, .18), 'CONCRETE', d)
    for s in (-1, 1):
        m.box((s * 5.135, .48, 0), (.17, .04, H), 'CONCRETE', (.56, .56, .54), skip='fb')
        if lod == 0:
            for k in range(8): m.box((s * 5.27, -.18, -8.75 + 2.5 * k), (.022, .52, 1.17), 'CONCRETE', tuple(q * 1.04 for q in c)) # precast panels of the parapet
            for z in (-9.2, 0, 9.2): m.cyl((s * 5.36, -1.0, z), (s * 5.36, -.55, z), .055, .055, 8, 'METAL', (.35, .36, .36)); m.tube([(s * 5.36, -1.0, z), (s * 3.95, -1.35, z), (s * 3.95, -2.2, z)], .05, 7, 'METAL', (.35, .36, .36))
            railing(m, s * 5.135, -H, H, .50, 1.05, 0, 'GALV', (1, 1, 1), 2.0, 1)
        else: railing(m, s * 5.135, -H, H, .50, 1.05, 1, 'GALV', (1, 1, 1), 4.0, 1)
    if lod == 0: m.cyl((4.86, -.10, -H), (4.86, -.10, H), .05, .05, 6, 'RUBBER', par=1, caps=False); m.cyl((4.86, .06, -H), (4.86, .06, H), .035, .035, 6, 'RUBBER', par=1, caps=False)
    return m
def pier_cap(lod): # hammerhead, its column (rlpiercol) starts at y = -4.05
    m = M(); c = (.46, .46, .44); b = [(1.35, -4.05), (4.3, -3.05), (4.3, SEAT - .12)]; ext(m, sym(b), -1.05, 1.05, 'CONCRETE', c)
    if lod < 2: [m.box((x, SEAT - .06, z), (.42, .06, .32), 'METAL', (.10, .10, .10), skip='d') for x in (-2.35, 2.35) for z in (-.55, .55)]; [m.box((s * 3.75, SEAT - .02, 0), (.18, .10, .85), 'CONCRETE', c) for s in (-1, 1)]
    return m
def pier_col(lod): prof = cham(1.35, 1.05, .22 if lod < 2 else .3); m = M(); prism(m, prof, -1, 0, 'CONCRETE', (.46, .46, .44), 0, False); return m # 1 m, from y = 0 down to -1: scale y to the height needed
def rivets(m, pts, n, mat, col, r=.024): # flat pyramids along n
    n = V(*n); u = (V(0, 1, 0) if abs(n.y) < .5 else V(1, 0, 0)); w = n.cross(u)
    for p in pts: p = V(*p); q = [p + u * r + w * r, p - u * r + w * r, p - u * r - w * r, p + u * r - w * r]; t = p + n * r * .7; [m.poly([q[k], q[(k + 1) % 4], t], mat, col) for k in range(4)]
def girder(lod): # riveted plate girders, dark, with footways: the bridge over the street
    m = M(); c, e, H = (.060, .072, .076), (.075, .088, .092), 12; mt = 'METAL'
    for s in (-1, 1):
        x = s * 4.35
        if lod == 2: m.box((x, -1.35, 0), (.09, .92, H), mt, c, skip='fb'); railing(m, s * 5.35, -H, H, -.48, .62, 2, mt, c); m.box((s * 4.95, -.55, 0), (.45, .05, H), mt, c, skip='fb'); continue
        m.box((x, -1.37, 0), (.012, .90, H - .03), mt, c); [m.box((x, y, 0), (.21, .022, H - .03), mt, e) for y in (-.45, -2.27)]; m.box((x, -2.31, 0), (.21, .018, 7.5), mt, e); m.box((x, -2.345, 0), (.21, .014, 4.6), mt, e)
        [m.box((x + q * .055, y, 0), (.045, .055, H - .05), mt, c) for q in (-1, 1) for y in (-.53, -2.19)] if lod == 0 else 0
        k = 16 if lod == 0 else 8
        for i in range(k + 1):
            z = -11.85 + 23.7 * i / k; [m.box((x + q * .075, -1.37, z), (.063, .80, .012), mt, c, skip='ud') for q in (-1, 1)]
            if lod == 0: m.box((x + s * .03, -1.37, z), (.022, .80, .06), mt, c, skip='ud'); rivets(m, [(x + s * .054, -.72 - .26 * j, z + .04) for j in range(6)], (s, 0, 0), mt, e)
        if lod == 0:
            for y in (-.53, -2.19): rivets(m, [(x + s * .102, y, -11.7 + .26 * j) for j in range(91)], (s, 0, 0), mt, e)
            for i in range(9): z = -11.85 + 23.7 * i / 8; beam(m, (x + s * .1, -1.1, z), (s * 5.35, -.56, z), .05, .06, mt, c)
        m.box((s * 4.95, -.53, 0), (.47, .03, H), 'GALV' if lod == 0 else mt, c); m.box((s * 5.40, -.52, 0), (.03, .10, H), mt, c, skip='fb'); railing(m, s * 5.38, -H, H, -.48, .62, lod, mt, (.15, .17, .175), 1.5 if lod == 0 else 3, 3 if lod == 0 else 1)
    m.box((0, -.60, 0), (4.33, .05, H), mt, c); k = [12, 6, 0][lod]
    for i in range(k + 1 if k else 0):
        z = -11.4 + 22.8 * i / k; ibeam(m, (-4.3, -1.02, z), (4.3, -1.02, z), .20, .70, mt, c, 0, .035) if lod == 0 else m.box((0, -1.0, z), (4.3, .33, .05), mt, c, skip='lru')
        if lod == 0 and i < k: a = 1 if i & 1 else -1; beam(m, (-4.2 * a, -2.05, z), (4.2 * a, -2.05, z + 1.9), .09, .05, mt, c)
    if lod < 2:
        [ibeam(m, (x, -.80, -11.9), (x, -.80, 11.9), .16, .34, mt, c, 0, .03) for x in (-2.57, -1.43, 1.43, 2.57)] if lod == 0 else 0
        [m.box((s * 4.35, -2.30 - .02, z), (.26, .03, .28), 'METAL', (.10, .06, .045)) for s in (-1, 1) for z in (-11.6, 11.6)]
        for s in (-1, 1): # yellow and black guard on the lower edge
            [m.box((s * 4.58, -2.20, -6 + 12 * j / 16 + .375), (.016, .10, .374), mt, YEL if j & 1 else BLACK) for j in range(16)] if lod == 0 else m.box((s * 4.58, -2.20, 0), (.016, .10, 6), mt, (.40, .26, .02))
    return m
def truss(lod): # through truss over a river, 8 panels of 6 m; clear width 9.7 m, clear height 6.5 m
    m = M(); c, mt = (.26, .045, .030), 'METAL'; X, B, T, H = 5.20, -1.25, 7.05, 24; N = 8; z = lambda i: -H + 6 * i
    def bar(a, b, w, h): beam(m, a, b, w, h, mt, c, 0, lod < 2) if lod else ibeam(m, a, b, w, h, mt, c, 0, .035)
    for s in (-1, 1):
        x = s * X; beam(m, (x, B, -H + .02), (x, B, H - .02), .42, .52, mt, c); beam(m, (x, T, z(1) - .2), (x, T, z(N - 1) + .2), .42, .46, mt, c)
        for i, j in ((0, 1), (N, N - 1)): beam(m, (x, B, z(i) + (.25 if i == 0 else -.25)), (x, T, z(j)), .42, .44, mt, c)
        for i in range(1, N): bar((x, B, z(i)), (x, T, z(i)), .26, .24)
        for i in range(1, N - 1): a, b = ((i, i + 1) if i >= N // 2 else (i + 1, i)); bar((x, B, z(a)), (x, T, z(b)), .26, .28)
        if lod == 0:
            for i in range(N + 1):
                for y, on in ((B, 1), (T, 0 < i < N)):
                    if on: g = .72 if 0 < i < N else .5; zc = z(i) if 0 < i < N else z(i) + (.5 if i == 0 else -.5); q = 1 if y == B else -1; [exx(m, [(zc - g, y - .22 * q), (zc + g, y - .22 * q), (zc + g * .55, y + .75 * q), (zc - g * .55, y + .75 * q)], x + k * .215 - .012, x + k * .215 + .012, mt, c) for k in (-1, 1)]; rivets(m, [(x + s * .23, y + (.02 + .2 * a) * q, zc - .5 + .2 * b) for a in range(3) for b in range(6)], (s, 0, 0), mt, (.30, .055, .037), .022)
        railing(m, s * 4.80, -H, H, -.55, .55, lod, mt, (.30, .06, .04), 3 if lod == 0 else 6, 2 if lod == 0 else 1)
    for i in range(N + 1):
        if lod < 2 or i in (0, N): m.box((0, -1.12, z(i) + (.2 if i == 0 else -.2 if i == N else 0)), (X - .1, .42, .13), mt, c)
        if 0 < i < N and lod < 2: beam(m, (-X, T, z(i)), (X, T, z(i)), .24, .30, mt, c); lod == 0 and [beam(m, (s * X, T - 1.05, z(i)), (s * (X - 1.3), T - .1, z(i)), .12, .12, mt, c) for s in (-1, 1)]
        if 0 < i < N - 1 and lod < 2: beam(m, (-X, T, z(i)), (X, T, z(i + 1)), .13, .13, mt, c); beam(m, (X, T, z(i)), (-X, T, z(i + 1)), .13, .13, mt, c)
    for i in (1, N - 1): # portal frames
        m.box((0, T - .1, z(i)), (X, .28, .10), mt, c)
        if lod == 0: [beam(m, (-X + 2 * X * k / 8, T - .9 if (k & 1) else T, z(i)), (-X + 2 * X * (k + 1) / 8, T if (k & 1) else T - .9, z(i)), .10, .10, mt, c) for k in range(8)]; beam(m, (-X, T - .95, z(i)), (X, T - .95, z(i)), .14, .14, mt, c)
    m.box((0, -.60, 0), (X - .22, .05, H), mt, (.12, .055, .045)); [m.box((x, -.85, 0), (.09, .22, H - .1), mt, c, skip='ufb') for x in (-2.57, -1.43, 1.43, 2.57)] if lod < 2 else 0
    [m.box((s * X, (SEAT + B - .24) / 2, q * (H - .5)), (.32, (B - .24 - SEAT) / 2, .36), mt, (.10, .06, .045)) for s in (-1, 1) for q in (-1, 1)]
    if lod < 2: m.box((X - .30, 2.2, -H + .95), (.02, .28, .45), mt, (.72, .71, .66)) if 0 else None
    return m
def arch(lod): # concrete deck arch over a gorge: springs at (x +-3.1, y -25, z +-38.5), stands on its own footings
    m = M(); c = (.52, .515, .49); H = 40; S, K, YS, YC = 38.5, [24, 12, 6][lod], -25.0, -3.1; Y = lambda z: YC - (YC - YS) * (z / S) ** 2 * (.86 + .14 * (z / S) ** 2); D = lambda z: 1.0 + .9 * (abs(z) / S)
    zs = [-S + 2 * S * k / K for k in range(K + 1)]
    for x in (-3.1, 3.1):
        for a, b in zip(zs, zs[1:]):
            P = [(a, Y(a) - D(a)), (b, Y(b) - D(b)), (b, Y(b)), (a, Y(a))]; exx(m, P, x - .85, x + .85, 'CONCRETE', c, 0, False, True, skip=(1, 3)); [m.poly([(q, y, z) for z, y in (P if q < x else P[::-1])], 'CONCRETE', c) for q in (x - .85, x + .85)]
    n = 10
    for k in range(n + 1): # columns between arch and deck, 8 m apart
        z = -H + 8 * k; z = max(-H + .6, min(H - .6, z)); inside_ = abs(z) < S - 1; y0 = Y(z) - .3 if inside_ else YS - 3
        if y0 > SEAT - .4: continue
        for x in (-3.1, 3.1): m.box((x, (y0 + SEAT) / 2, z), (.55, (SEAT - y0) / 2, .42), 'CONCRETE', c, skip='ud')
        if lod < 2: m.box((0, SEAT - .35, z), (4.2, .35, .55), 'CONCRETE', c); inside_ and SEAT - y0 > 9 and m.box((0, (y0 + SEAT) / 2, z), (3.1, .35, .30), 'CONCRETE', c)
    if lod < 2: [m.box((0, Y(z) - D(z) / 2, z), (2.3, .38, .40), 'CONCRETE', c) for z in (-30, -20, -10, 0, 10, 20, 30)]
    for s in (-1, 1): m.box((0, YS - 1.6, s * (S + .3)), (4.7, 3.2, 2.6), 'CONCRETE', (.44, .44, .42))
    ext(m, [(5.25, -.95), (5.25, .35), (5.02, .35), (5.02, -.55), (-5.02, -.55), (-5.02, .35), (-5.25, .35), (-5.25, -.95), (-4.3, -1.08), (4.3, -1.08)], -H, H, 'CONCRETE', c, 0, lod < 2)
    [ext(m, [(x + .8, SEAT), (x + 1.0, -1.06), (x - 1.0, -1.06), (x - .8, SEAT)], -H + .05, H - .05, 'CONCRETE', c, 0, lod == 0) for x in ((-3.1, 3.1) if lod < 2 else (0,))]
    for s in (-1, 1): railing(m, s * 5.135, -H, H, .35, 1.05, lod, 'GALV', (1, 1, 1), 2.5 if lod == 0 else 8, 1); lod == 0 and [m.box((s * 5.27, -.25, -38 + 4 * k), (.022, .48, 1.9), 'CONCRETE', (.55, .545, .52)) for k in range(20)]
    return m
NEON = (.10, .72, 1)
def city(lod): # smooth shell with light lines and a clear noise barrier
    m = M(); W_, D_ = (.60, .62, .65), (.055, .06, .07); H = 10; n = [9, 5, 2][lod]; C_ = [(5.45 - 4.15 * (1 - cos(pi / 2 * k / n)), -.80 - 1.55 * sin(pi / 2 * k / n)) for k in range(n + 1)]
    P = C_[::-1] + [(5.60, -.42), (5.42, .10), (5.10, .10), (5.02, -.55), (-5.02, -.55), (-5.10, .10), (-5.42, .10), (-5.60, -.42)] + [(-x, y) for x, y in C_]; k = len(P) - 1; ext(m, P[:n + 1] and P, -H, H, 'METAL', W_, 0, False, skip=(n, len(P) - n - 2, k)); q = P[0][0]; m.poly([(-q, SEAT, H), (-q, SEAT, -H), (q, SEAT, -H), (q, SEAT, H)], 'METAL', D_)
    lod < 2 and [m.poly([(x, y, s * H) for x, y in (P if s > 0 else P[::-1])], 'CONCRETE', (.35, .35, .35)) for s in (-1, 1)]
    for s in (-1, 1):
        a, b = P[n], P[n + 1]; m.poly([(s * a[0], a[1], s * H), (s * a[0], a[1], -s * H), (s * b[0], b[1], -s * H), (s * b[0], b[1], s * H)], 'METAL', D_)
        ya, yb = -.70, -.60; f = lambda y: a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + .02; m.poly([(s * f(ya), ya, s * H), (s * f(ya), ya, -s * H), (s * f(yb), yb, -s * H), (s * f(yb), yb, s * H)], 'EMISSIVE', NEON, 56)
        if lod < 2: m.box((s * .92, SEAT - .008, 0), (.035, .012, H), 'EMISSIVE', (.85, .93, 1), 34, skip='fbu')
        # barrier: steel posts, smoked glass leaning in, light rail on top
        g = [(5.26, .10), (5.30, 1.25), (5.12, 1.72)]
        for (xa, y0), (xb, y1) in zip(g, g[1:]):
            for o in ((0, .03) if lod < 2 else (0,)): r = [(s * (xa - o), y0, H), (s * (xa - o), y0, -H), (s * (xb - o), y1, -H), (s * (xb - o), y1, H)]; m.poly(r if (s > 0) == (o == 0) else r[::-1], 'GLASS')
        m.box((s * 5.105, 1.74, 0), (.045, .035, H), 'METAL', W_, skip='fb')
        if lod < 2:
            for j in range(9 if lod == 0 else 5): z = -H + .06 + (2 * H - .12) * j / (8 if lod == 0 else 4); beam(m, (s * 5.33, .05, z), (s * 5.37, 1.25, z), .06, .10, 'METAL', D_); beam(m, (s * 5.37, 1.25, z), (s * 5.17, 1.76, z), .06, .10, 'METAL', D_)
        if lod == 0: [m.box((s * 5.52, -.17, -H + 2.5 * j), (.10, .24, .012), 'METAL', D_) for j in range(1, 8)]
    return m
def city_cap(lod): # flared head; its column (rlcitycol) starts at y = -5.35
    m = M(); k = [7, 4, 2][lod]; n = [20, 10, 6][lod]; lv = [(.95 + 2.35 * (t / k) ** 2.2, .85 + .15 * t / k, -5.35 + (SEAT - .10 + 5.35) * t / k) for t in range(k + 1)]
    for a, b in zip(lv, lv[1:]): prism(m, oval(a[0], a[1], n), a[2], b[2], 'METAL', (.56, .58, .61), 0, b is lv[-1], oval(b[0], b[1], n), True)
    if lod < 2: [m.box((x, SEAT - .05, 0), (.5, .05, .4), 'METAL', (.08, .08, .08)) for x in (-1.0, 1.0)]; m.cyl((0, -5.34, 0), (0, -5.28, 0), .985, .985, n, 'EMISSIVE', NEON, 40, caps=False)
    return m
def city_col(lod): m = M(); n = [20, 10, 6][lod]; prism(m, oval(.95, .85, n), -1, 0, 'METAL', (.56, .58, .61), 0, False, None, True); return m
BRICK, SAND_ = (.40, .135, .085), (.50, .46, .39)
def brick(shop): # red-brick arches: ground at y = -7.0, opening 8.4 m wide and 5.5 m high, 4.6 m clear over the middle 5 m
    def make(lod):
        m = M(); r = random.Random(21); H, X, R_, YS, YB = 6.0, 4.95, 4.2, -5.7, -9.5; n = [18, 10, 6][lod]; A_ = [(R_ * cos(pi * k / n), YS + R_ * sin(pi * k / n)) for k in range(n + 1)]; bk = ('SIDING', BRICK, 5); TOP = -.75
        for s in (-1, 1):
            f = lambda z, y: (s * X, y, z); F = lambda q: m.poly([f(*p) for p in (q[::-1] if s > 0 else q)], *bk, [(p[0] * -s, p[1]) for p in (q[::-1] if s > 0 else q)])
            F([(-H, YB), (-R_, YB), (-R_, YS), (-H, YS)]); F([(R_, YB), (H, YB), (H, YS), (R_, YS)]); F([(R_, YS), (H, YS), (H, TOP), (R_, TOP)]); F([(-H, YS), (-R_, YS), (-R_, TOP), (-H, TOP)])
            for a, b in zip(A_, A_[1:]): F([(b[0], b[1]), (a[0], a[1]), (a[0], TOP), (b[0], TOP)])
            # rings of the arch, imposts, cornice, parapet
            if lod < 2:
                for ro, d, c in ((.55, .05, (.31, .095, .062)), (.18, .09, (.36, .115, .075))):
                    for k in range(n):
                        a, b = pi * k / n, pi * (k + 1) / n; g = r.uniform(.88, 1.1); c1 = tuple(q * g for q in c); x0, x1 = s * (X - .05), s * (X + d); P = [((R_ - .02) * cos(a), (R_ - .02) * sin(a)), ((R_ + ro) * cos(a), (R_ + ro) * sin(a)), ((R_ + ro) * cos(b), (R_ + ro) * sin(b)), ((R_ - .02) * cos(b), (R_ - .02) * sin(b))]
                        q = [(x1, YS + y, z) for z, y in P]; m.poly(q[::-1] if s > 0 else q, 'SIDING', c1, 5, [(0, 0), (ro, 0), (ro, .6), (0, .6)]); q = [(x0, YS + P[2][1], P[2][0]), (x0, YS + P[1][1], P[1][0]), (x1, YS + P[1][1], P[1][0]), (x1, YS + P[2][1], P[2][0])]; m.poly(q if s > 0 else q[::-1], 'SIDING', c1, 5)
                m.box((s * (X + .05), YS + R_ + .32, 0), (.12, .40, .22), 'CONCRETE', SAND_)
            for q in (-1, 1): m.box((s * (X + .06), (YB + TOP) / 2, q * (H - .45)), (.10, (TOP - YB) / 2, .45), 'SIDING', tuple(v * .92 for v in BRICK), 5, skip='udb' if q > 0 and lod else 'ud'); lod < 2 and m.box((s * (X + .06), YS - .02, q * (H - .9)), (.16, .14, .92), 'CONCRETE', SAND_)
            m.box((s * (X + .05), TOP + .12, 0), (.24, .12, H), 'CONCRETE', SAND_, skip='fb'); m.box((s * (X + .02), .02, 0), (.17, .78, H), 'SIDING', BRICK, 5, skip='fbd'); m.box((s * (X + .02), .84, 0), (.23, .06, H), 'CONCRETE', SAND_, skip='fb')
            if lod == 0: [m.box((s * (X + .16), TOP - .09, -H + .15 + .30 * j), (.08, .10, .075), 'SIDING', BRICK, 5) for j in range(40)] # dentils
        # vault, inner walls, deck
        for a, b in zip(A_, A_[1:]): q = [(-X, a[1], a[0]), (X, a[1], a[0]), (X, b[1], b[0]), (-X, b[1], b[0])]; m.poly(q[::-1], 'SIDING', tuple(v * .8 for v in BRICK), 5, [(-X, 0), (X, 0), (X, .7), (-X, .7)][::-1], True)
        for s in (-1, 1): wall(m, -X, X, YB, YS, s * R_, 'SIDING', tuple(v * .85 for v in BRICK), 5, 'b' if s > 0 else 'f')
        m.poly([(-X, -.55, H), (X, -.55, H), (X, -.55, -H), (-X, -.55, -H)], 'CONCRETE', (.36, .36, .35))
        if lod == 0 and not shop:
            for x in (-3.2, 3.2): m.tube([(x, YS + .3, -R_ + .02), (x, YS + .45, -R_ + .30)], .02, 5, 'METAL', BLACK); m.cyl((x, YS + .20, -R_ + .30), (x, YS + .44, -R_ + .30), .13, .05, 10, 'METAL', (.05, .07, .06)); m.cyl((x, YS + .10, -R_ + .30), (x, YS + .20, -R_ + .30), .075, .10, 10, 'EMISSIVE', WARM, 90)
            m.cyl((4.4, YS - .4, -R_ + .06), (4.4, YB, -R_ + .06), .05, .05, 7, 'METAL', (.12, .13, .12))
        if shop: # the arch is a small bar: timber front, lanterns, sign
            for s in (-1, 1):
                x = s * (X - .75); side = 'r' if s > 0 else 'l'; P = [(R_ - .02, -7.3)] + [(a[0] * .995, a[1]) for a in A_] + [(-R_ + .02, -7.3)]; q = [(x, y, z) for z, y in P]; m.poly(q[::-1] if s > 0 else q, 'WOOD', (.085, .055, .038)); X1 = x + s * .04
                if lod < 2: wall(m, -2.9, 2.9, -3.55, -2.75, X1, 'SHOJI', (1, .92, .78), 26, side); wall(m, -3.9, -.95, -6.2, -4.55, X1, 'SHOJI', (1, .93, .80), 34, side); wall(m, .95, 3.9, -6.2, -4.55, X1, 'SHOJI', (1, .93, .80), 34, side)
                else: wall(m, -3.4, 3.4, -5.6, -2.9, X1, 'SHOJI', (1, .93, .80), 20, side)
                sign(m, x + s * .16, -4.05, 0, 3.6, .80, 1, 5 if s > 0 else 14, 34, side); m.box((x + s * .08, -4.05, 0), (.07, .44, 1.86), 'WOOD', (.10, .06, .04))
                if lod == 0:
                    for z in (-3.95, -2.42, -.90, .90, 2.42, 3.95): m.box((x + s * .05, -5.5, z), (.05, 1.5, .05), 'WOOD', (.07, .045, .03))
                    for y in (-6.25, -4.5): m.box((x + s * .05, y, 0), (.05, .05, 4.0), 'WOOD', (.07, .045, .03))
                    m.box((x + s * .03, -5.75, 0), (.03, 1.25, .86), 'WOOD', (.16, .10, .06)); wall(m, -.75, .75, -6.6, -4.75, x + s * .075, 'SHOJI', (1, .9, .72), 30, side)
                    for z in (-2.4, 2.4): y = -4.35; [m.cyl((x + s * .45, y + a, z), (x + s * .45, y + b, z), ra, rb, 10, 'EMISSIVE', (1, .20, .06), 26, caps=False) for a, b, ra, rb in ((-.30, -.18, .10, .17), (-.18, .10, .17, .17), (.10, .22, .17, .10))]; m.cyl((x + s * .45, y - .33, z), (x + s * .45, y - .29, z), .10, .10, 10, 'METAL', BLACK); m.cyl((x + s * .45, y + .21, z), (x + s * .45, y + .26, z), .10, .10, 10, 'METAL', BLACK); m.box((x + s * .25, y + .30, z), (.24, .015, .015), 'METAL', BLACK)
                    for k in range(5): m.box((x + s * .13, -4.95, -.62 + .31 * k), (.012, .32, .145), 'METAL', (.06, .09, .22)) # curtain over the door
                    m.box((x + s * .55, -6.72, 3.2), (.22, .28, .30), 'PLASTIC' if 0 else 'METAL', (.45, .30, .05)); m.box((x + s * .55, -6.72, -3.3), (.20, .28, .22), 'WOOD', (.2, .13, .08))
        return m
    return make
def portal(lod): # stone tunnel mouth for double track: the face at z = 0 looks to +z, the lining runs back to z = -12
    m = M(); W_, YS, R_ = 9.0, 2.1, 4.75; n = [20, 12, 6][lod]; A_ = [(R_ * cos(pi * k / n), YS + R_ * sin(pi * k / n)) for k in range(n + 1)]; T = 9.3; st = ('STONE', (0.93, 0.90, 0.83), 1); uv = lambda P: [(p[0], p[1]) for p in P]; F = lambda P: m.poly([(x, y, 0) for x, y in P], *st, uv(P))
    F([(R_, -3), (W_, -3), (W_, T), (R_, T)]); F([(-W_, -3), (-R_, -3), (-R_, T), (-W_, T)]); [F([(b[0], b[1]), (a[0], a[1]), (a[0], T), (b[0], T)]) for a, b in zip(A_, A_[1:])]
    for s in (-1, 1): wall(m, 0, 1.6, -3, T, s * W_, *st, 'r' if s > 0 else 'l', -1.6 if s < 0 else 0)
    Q = [(R_, -.9)] + A_ + [(-R_, -.9)]
    for a, b in zip(Q, Q[1:]): m.poly([(a[0], a[1], -12), (a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], -12)], 'CONCRETE', (.24, .23, .22), 0, None, True)
    m.poly([(-R_, -.55, 0), (R_, -.55, 0), (R_, -.55, -12), (-R_, -.55, -12)], 'BALLAST', (1, 1, 1)); m.poly([(x, y, -12) for x, y in A_] + [(-R_, -.55, -12), (R_, -.55, -12)], 'METAL', (.004, .004, .005))
    m.box((0, T + .22, -.75), (W_ + .25, .24, 1.05), 'STONE', (0.99, 0.96, 0.89), 1); m.box((0, T - .75, .10), (W_ + .02, .16, .14), 'STONE', (0.99, 0.96, 0.89), 1)
    for s in (-1, 1):
        m.box((s * 7.6, 3.0, .22), (.95, 6.1, .30), 'STONE', (0.87, 0.84, 0.77), 1, skip='db'); m.box((s * 7.6, 9.2, .22), (1.10, .16, .44), 'STONE', (0.99, 0.96, 0.89), 1)
        if lod < 2: x = s * W_; P = [(0, -3), (0, T - .6), (-0 + 5.5, 1.2), (5.5, -3)]; exx(m, P, min(x, x + s * .55), max(x, x + s * .55), 'STONE', (0.83, 0.80, 0.72), 1); beam(m, (x + s * .275, T - .5, 0), (x + s * .275, 1.32, 5.6), .75, .22, 'STONE', (0.96, 0.93, 0.85), 1)
    if lod < 2:
        g = 11 if lod == 1 else 23
        for k in range(g): # voussoirs
            a, b = pi * (k + .04) / g, pi * (k + .96) / g; key = k == g // 2; ro = R_ + (1.15 if key else .82 if k & 1 else .70); d = .24 if key else .14; v = random.Random(k).uniform(.52, .66); P = [(R_ - .04, a), (ro, a), (ro, b), (R_ - .04, b)]; ext(m, [(q * cos(t), YS + q * sin(t)) for q, t in P], -.35, d, 'STONE', (min(1, v * 1.5), min(1, v * 1.45), min(1, v * 1.33)), 1)
        for s in (-1, 1): [m.box((s * (R_ + .36), -.2 + .48 * k + .2, .02), (.40 if k & 1 else .32, .225, .12), 'STONE', (0.90, 0.87, 0.78), 1) for k in range(5)]
        m.box((0, 8.0, .08), (1.9, .38, .10), 'STONE', (1.00, 1.00, 0.95), 1); lod == 0 and text(m, '潮見隧道', 0, 8.0, .196, .46, 'METAL', (.05, .045, .04)); [m.box((s * 4.45, 3.2, -4 - 4 * k), (.05, .06, .5), 'EMISSIVE', WARM, 40) for s in (-1, 1) for k in range(2)]
    return m
def retaining(lod): # leaning wall that carries the edge of the line: top at the formation, 6 m high, its face looks to +x
    m = M(); c = (.45, .45, .43); ext(m, [(6.55, -7.0), (4.95, -.55), (4.95, -.15), (4.55, -.15), (4.55, -.85), (3.9, -.85), (3.9, -7.0)], -5, 5, 'CONCRETE', c, 0, lod < 2, skip=(0,)); m.poly([(6.55, -7, 5), (6.55, -7, -5), (4.95, -.55, -5), (4.95, -.55, 5)], 'STONE', (0.78, 0.77, 0.72), 3, [(-5, -7), (5, -7), (5, -.4), (-5, -.4)])
    if lod < 2:
        m.box((4.80, -.08, 0), (.32, .10, 5), 'CONCRETE', (.52, .52, .50), skip='fb')
        if lod == 0:
            for j in range(3):
                for k in range(4): y = -1.9 - 1.6 * j; x = 4.95 + (-.55 - y) * 1.6 / 6.45; m.cyl((x - .1, y, -3.75 + 2.5 * k + (.6 if j & 1 else 0)), (x + .07, y - .03, -3.75 + 2.5 * k + (.6 if j & 1 else 0)), .045, .045, 8, 'METAL', (.16, .16, .16))
        railing(m, 4.80, -5, 5, .02, 1.12, lod, 'GALV', (1, 1, 1), 2 if lod == 0 else 5, 2 if lod == 0 else 1)
    return m
FB = [160, 700, 6000]
piece('rlviaduct', viaduct, 20, 5.4, 1.1, 'bridge,concrete,double', [(0, 0, 5.3, 10, SEAT, .45)], FB); piece('rlpiercap', pier_cap, 2.1, 4.3, 0, 'pier,cap,concrete', [(0, 0, 4.3, 1.05, -4.05, SEAT)], FB); piece('rlpiercol', pier_col, 2.1, 1.35, 0, 'pier,column,concrete', [(0, 0, 1.35, 1.05, -1, 0)], FB)
piece('rlgirder', girder, 24, 5.45, .65, 'bridge,steel,double', [(0, 0, 5.4, 12, SEAT, .6)], FB); piece('rltruss', truss, 48, 5.45, 7.3, 'bridge,truss,steel,double', [(0, 0, 5.4, 24, -1.6, -.5), (5.2, 0, .25, 24, -.5, 7.2), (-5.2, 0, .25, 24, -.5, 7.2)], [260, 1100, 8000])
piece('rlarch', arch, 80, 5.3, 1.1, 'bridge,arch,concrete,double', [(0, 0, 5.3, 40, SEAT, .4), (0, 38.8, 4.7, 2.6, -29.8, -23.4), (0, -38.8, 4.7, 2.6, -29.8, -23.4)], [300, 1300, 9000])
piece('rlcity', city, 20, 5.65, 1.8, 'bridge,city,double,neon', [(0, 0, 5.6, 10, SEAT, 1.7)], FB); piece('rlcitycap', city_cap, 2, 3.3, 0, 'pier,cap,city', [(0, 0, 2.2, 1, -5.35, SEAT)], FB); piece('rlcitycol', city_col, 1.9, .95, 0, 'pier,column,city', [(0, 0, .95, .9, -1, 0)], FB)
AB_ = [(0, 0, 5.1, 6, -1.7, .9), (0, 5.1, 5.1, .9, -9.5, -1.7), (0, -5.1, 5.1, .9, -9.5, -1.7)]
piece('rlbrickarch', brick(False), 12, 5.25, .9, 'bridge,brick,arch,double', AB_, FB, lights=[(0, -5.5, -3.8, 14, 8.5, 4, 10, .2)]); piece('rlbrickshop', brick(True), 12, 5.25, .9, 'bridge,brick,shop,double', [(0, 0, 5.1, 6, -9.5, .9)], FB, lights=[(5.9, -4.2, 0, 15, 8, 3.2, 10, .3), (-5.9, -4.2, 0, 15, 8, 3.2, 10, .3)])
model('rlportal', portal, 'rail', 9.6, 12, 9.75, centre=True, tags='tunnel,portal,stone,double', boxes=[(7.2, -6, 2.4, 6.3, -3, 9.7), (-7.2, -6, 2.4, 6.3, -3, 9.7), (0, -6, 4.8, 6.3, 6.8, 9.7), (9.3, 2.75, .3, 2.75, -3, 4), (-9.3, 2.75, .3, 2.75, -3, 4)], far=FB)
piece('rlretwall', retaining, 10, 6.55, 1.15, 'wall,retaining', [(5.2, 0, 1.0, 5, -7, 0)], FB)

# ------------------------------------------------------------ D) level crossing; y = 0 is the road surface = top of rail, signs look to +z
def stripes(m, x, y0, y1, r, k, n): [m.cyl((x, y0 + (y1 - y0) * i / k, 0), (x, y0 + (y1 - y0) * (i + 1) / k, 0), r, r, n, 'METAL', BLACK if i & 1 else YEL, caps=False) for i in range(k)]
def cross(m, x, y, z, L, w, lod, faces=(1,)): # crossed boards, yellow with black bars
    for s in (-1, 1):
        a = s * .62; d, e = V(cos(a), sin(a), 0), V(-sin(a), cos(a), 0); o = V(x, y, z + s * .012); beam(m, o - d * L, o + d * L, .02, w * 2, 'METAL', YEL)
        for f in faces:
            for k in range(-3, 4):
                if k % 2: c = o + d * (k * L / 3.6) + V(0, 0, f * .026 * 1.0); h = L * .13; q = [c - d * h - e * (w - .012), c + d * h - e * (w - .012), c + d * h + e * (w - .012), c - d * h + e * (w - .012)]; m.poly(q if f > 0 else q[::-1], 'METAL', BLACK)
XL = [(-.33, 2.22), (.33, 2.22)] # the two red lamps of the mast; the lens is at z = +0.175 and, for the back, z = -0.175
def xmast(lod):
    m = M(); n = 12 if lod == 0 else 4; stripes(m, 0, -.3, 3.55, .055, 10 if lod == 0 else 6, n); lod == 0 and m.cyl((0, 3.55, 0), (0, 3.60, 0), .055, .02, n, 'METAL', BLACK); m.box((0, -.1, 0), (.20, .16, .20), 'CONCRETE', (.45, .45, .43), skip='d'); cross(m, 0, 3.02, .085, .62, .085, lod); cross(m, 0, 3.02, -.085, .62, .085, lod, (-1,)) if lod == 0 else 0
    m.box((0, 2.22, 0), (.36, .03, .03), 'METAL', BLACK)
    for x, y in XL:
        for s in (-1, 1):
            lod == 0 and m.cyl((x, y, 0), (x, y, s * .13), .10, .115, n, 'METAL', BLACK); m.cyl((x, y, s * (.13 if lod == 0 else 0)), (x, y, s * .15), .185, .185, n + 4, 'METAL', BLACK, caps=lod == 0); lod and m.cyl((x, y, s * .14), (x, y, s * .15), .185, .11, n + 4, 'METAL', BLACK, caps=False); m.cyl((x, y, s * .15), (x, y, s * .165), .11, .10, n, 'METAL', (.16, .006, .006), caps=True)
            if lod == 0:
                for k in range(8): a, b = pi * k / 8, pi * (k + 1) / 8; q = [(x + .125 * cos(t), y + .125 * sin(t), s * z) for t, z in ((a, .15), (b, .15), (b, .34), (a, .34))]; m.poly(q, 'METAL', BLACK)
    m.box((0, 1.72, .08), (.30, .13, .05), 'METAL', BLACK, skip='b')
    if lod == 0:
        for s in (-1, 1): q = [(s * .24, 1.72), (s * .10, 1.81), (s * .10, 1.63)]; m.poly([(x, y, .142) for x, y in (q[::-1] if s < 0 else q)][::-1], 'METAL', (.30, .05, .02))
        m.cyl((0, 3.40, .05), (0, 3.34, .24), .04, .14, 12, 'METAL', (.42, .43, .42)); m.box((0, 1.15, -.10), (.16, .24, .08), 'METAL', (.42, .44, .43)); m.tube([(.05, 1.0, -.08), (.05, 0, -.08)], .015, 5, 'METAL', BLACK); m.box((0, 1.18, .066), (.12, .18, .006), 'METAL', (.78, .78, .75)); text(m, '踏切', 0, 1.23, .082, .10); text(m, '東浜 2', 0, 1.09, .082, .065)
    return m
def xlamp(lod): m = M(); n = 14 if lod == 0 else 7; m.cyl((0, 0, -.01), (0, 0, .012), .115, .105, n, 'EMISSIVE', (1, .035, .02), 120 | DAY); return m # lit red lens: origin in its middle, shines to +z
PIV = (0, .98, .27) # pivot of the barrier arm on the machine
def xgate(lod):
    m = M(); n = 12 if lod == 0 else 6; m.box((0, 0, 0), (.26, .12, .22), 'CONCRETE', (.45, .45, .43)); m.box((0, .62, 0), (.19, .52, .16), 'METAL', YEL); m.box((0, 1.17, 0), (.21, .03, .18), 'METAL', BLACK); m.cyl((0, PIV[1], .16), (0, PIV[1], PIV[2] - .035), .10, .09, n, 'METAL', (.14, .14, .14))
    if lod == 0:
        for k in range(4): y = .22 + .22 * k; m.poly([(-.19, y, .172), (.19, y + .16, .172), (.19, y + .27, .172), (-.19, y + .11, .172)], 'METAL', BLACK) if y < .7 else None
        for s in (-1, 1): m.poly([(s * .202, y, z) for y, z in (((.2, .15), (.2, -.15), (.42, -.15), (.42, .15)) if s > 0 else ((.2, -.15), (.2, .15), (.42, .15), (.42, -.15)))], 'METAL', BLACK)
        m.box((0, .65, -.168), (.14, .36, .012), 'METAL', tuple(q * .85 for q in YEL)); m.box((.10, .65, -.185), (.012, .05, .012), 'GALV'); m.tube([(-.1, .16, -.18), (-.1, -.05, -.2)], .02, 6, 'METAL', BLACK)
    else: m.box((0, .45, 0), (.195, .12, .165), 'METAL', BLACK, skip='ud')
    return m
def xarm(lod): # pivot at the origin, closed along +x; turn about z by +85 degrees to open
    m = M(); n = 8 if lod == 0 else 4; k = 12
    for i in range(k): a, b = .12 + 5.88 * i / k, .12 + 5.88 * (i + 1) / k; R0 = lambda x: .040 - .020 * x / 6; m.cyl((a, 0, 0), (b, 0, 0), R0(a), R0(b), n, 'METAL', BLACK if i & 1 else YEL, caps=i in (0, k - 1))
    m.box((.05, 0, 0), (.20, .06, .035), 'METAL', (.12, .12, .12)); m.box((-.42, 0, 0), (.30, .030, .012), 'METAL', (.12, .12, .12)); m.box((-.70, 0, 0), (.10, .11, .05), 'METAL', (.20, .20, .20))
    for x in (2.2, 4.0, 5.8): m.box((x, -.075, 0), (.035, .045, .035), 'METAL', (.05, .05, .05)); m.box((x, -.075, 0), (.028, .034, .042), 'EMISSIVE', (1, .04, .02), 34 | DAY)
    if lod == 0:
        for x in (1.4, 3.1, 4.9): m.box((x, -.20, 0), (.004, .17, .004), 'METAL', BLACK)
        m.box((3.1, -.42, 0), (.55, .09, .006), 'METAL', (.80, .80, .78)); text(m, 'とまれ', 3.1, -.42, .012, .12, 'METAL', (.55, .02, .02)); [m.box((x, -.27, 0), (.004, .24, .004), 'METAL', BLACK) for x in (2.6, 3.6)]
    return m
def xpanel(xs): # fills the road between and beside the rails, 8 m along z; its sides ramp down to the ballast
    def make(lod):
        m = M(); T = -.004; X = max(xs) + 2.0; H = 4.0; k = [8, 4, 1][lod]; fl = .075; ins = [(x - RX + .0325 + fl, x + RX - .0325 - fl) for x in xs]; e = sorted([-X] + [q for x in xs for q in (x - RX - .04, x + RX + .04)] + [X]); out = list(zip(e[::2], e[1::2]))
        for a, b in ins:
            for i in range(k): z0, z1 = -H + 2 * H * i / k, -H + 2 * H * (i + 1) / k; m.box(((a + b) / 2, T - .08, (z0 + z1) / 2), ((b - a) / 2, .08, (z1 - z0) / 2 - (.006 if lod < 2 else 0)), 'RUBBER', (1, 1, 1), 1, skip='d')
            if lod == 0:
                for i in range(26): z = -H + 2 * H * (i + .5) / 26; m.box(((a + b) / 2, T + .001, z), ((b - a) / 2 - .06, .004, .03), 'RUBBER', (1, 1, 1), 1, skip='d')
        for a, b in out:
            for i in range(k // 2 or 1): j = k // 2 or 1; z0, z1 = -H + 2 * H * i / j, -H + 2 * H * (i + 1) / j; m.box(((a + b) / 2, T - .12, (z0 + z1) / 2), ((b - a) / 2, .12, (z1 - z0) / 2 - (.008 if lod < 2 else 0)), 'CONCRETE', (.36, .36, .35), skip='d')
        if lod < 2:
            for s in (-1, 1): # edge of the road: steel angle and a white line
                for a, b in out + ins: lod == 0 and m.box(((a + b) / 2, T - .05, s * (H + .03)), ((b - a) / 2, .055, .03), 'METAL', (.30, .29, .27)); m.box(((a + b) / 2, T + .004, s * (H - .35)), ((b - a) / 2, .012, .075), 'METAL', (.72, .72, .69), skip='d') if b - a > .5 else None
        return m
    return make
def xbutton(lod):
    m = M(); n = 10 if lod == 0 else 5; m.cyl((0, -.2, 0), (0, 1.55, 0), .032, .032, n, 'METAL', YEL); m.box((0, 1.12, .06), (.10, .14, .055), 'METAL', YEL); m.cyl((0, 1.09, .115), (0, 1.09, .135), .050, .050, n, 'METAL', (.60, .02, .02)); m.box((0, 1.68, .02), (.20, .24, .010), 'METAL', (.55, .02, .02)); m.box((0, 1.22, .118), (.07, .025, .006), 'EMISSIVE', (1, .1, .05), 24 | DAY)
    if lod == 0: text(m, '非常', 0, 1.79, .045, .11, 'METAL', (.85, .85, .82)); text(m, 'ボタン', 0, 1.65, .045, .085, 'METAL', (.85, .85, .82)); m.poly([(-.05, 1.57, .045), (0, 1.49, .045), (.05, 1.57, .045)], 'METAL', (.85, .85, .82)); m.box((0, -.05, 0), (.12, .10, .12), 'CONCRETE', (.45, .45, .43))
    return m
GL = [(-1.55, 5.62), (1.55, 5.62)]
def xgantry(lod): # frame over a road 8 m wide: posts at x = +-4.7, clear height 5.0 m; the two lamps take rlxlamp scaled by 1.5
    m = M(); n = 12 if lod == 0 else 4
    for s in (-1, 1): stripes(m, s * 4.7, -.3, 5.2, .11, 10 if lod == 0 else 6, n); m.box((s * 4.7, -.05, 0), (.28, .20, .28), 'CONCRETE', (.45, .45, .43)); lod or beam(m, (s * 4.7, 4.4, 0), (s * 3.9, 5.2, 0), .08, .08, 'METAL', BLACK)
    j = 12 if lod == 0 else 8
    for i in range(j): m.box((-4.7 + 9.4 * (i + .5) / j, 5.25, 0), (4.7 / j, .10, .08), 'METAL', BLACK if i & 1 else YEL, skip='lr')
    m.box((0, 5.62, .06), (1.05, .24, .06), 'METAL', BLACK); m.box((0, 5.62, .125), (1.0, .20, .008), 'METAL', (.20, .008, .008)); m.box((0, 5.36, 0), (.6, .04, .04), 'METAL', BLACK)
    if lod == 0: text(m, 'ふみきり注意', 0, 5.62, .150, .26, 'EMISSIVE', (1, .78, .45), 60 | DAY, wide=1.85)
    cross(m, 0, 6.45, .05, .85, .11, lod); m.box((0, 6.0, 0), (.05, .75, .04), 'METAL', BLACK)
    for x, y in GL:
        if lod: m.box((x, y, .1), (.24, .24, .09), 'METAL', BLACK); continue
        m.box((x, 5.42, 0), (.04, .10, .04), 'METAL', BLACK); m.cyl((x, y, 0), (x, y, .17), .16, .175, n, 'METAL', BLACK); m.cyl((x, y, .17), (x, y, .19), .27, .27, 16, 'METAL', BLACK); m.cyl((x, y, .19), (x, y, .205), .165, .155, n, 'METAL', (.16, .006, .006))
        for k in range(8): m.poly([(x + .19 * cos(t), y + .19 * sin(t), z) for t, z in ((pi * k / 8, .19), (pi * (k + 1) / 8, .19), (pi * (k + 1) / 8, .44), (pi * k / 8, .44))], 'METAL', BLACK)
    return m
def prop(name, f, hx, hz, h, tags, boxes, **k): model(name, f, 'prop', hx, hz, h, lods=2, centre=True, tags=tags, boxes=boxes, **k)
prop('rlxmast', xmast, .6, .35, 3.6, 'crossing,mast', [(0, 0, .15, .15, -.2, 3.5)]); prop('rlxlamp', xlamp, .12, .02, .12, 'crossing,lamp', [], far=[60, 900, 900]); prop('rlxgate', xgate, .26, .22, 1.2, 'crossing,machine', [(0, 0, .26, .22, -.2, 1.2)]); prop('rlxarm', xarm, 6, .06, .12, 'crossing,arm', [], far=[80, 500, 500])
piece('rlxpanel2', xpanel((-2, 2)), 8.1, 4.0, .02, 'crossing,panel,double', far=[60, 300, 2000]); piece('rlxpanel1', xpanel((0,)), 8.1, 2.0, .02, 'crossing,panel,single', far=[60, 300, 2000]); prop('rlxbutton', xbutton, .2, .15, 1.95, 'crossing,button', [(0, 0, .1, .1, -.2, 1.9)], breaks=9); prop('rlxgantry', xgantry, 5.0, .4, 7, 'crossing,gantry', [(4.7, 0, .2, .2, -.2, 5.3), (-4.7, 0, .2, .2, -.2, 5.3)], far=[90, 600, 600])

# ------------------------------------------------------------ E) stations: origin on the middle line of a double track, y = 0 top of rail; ground at y = -0.55 unless noted
GROUND, INK, NAVY = -.55, (.025, .025, .03), (.02, .06, .20)
def lathe(m, x, z, pts, n, mat, col, par=0, smooth=True): # surface of revolution, pts (radius, y) from bottom to top
    for (ra, ya), (rb, yb) in zip(pts, pts[1:]):
        for k in range(n):
            a, b = 2 * pi * k / n, 2 * pi * (k + 1) / n; q = [(x + ra * sin(a), ya, z + ra * cos(a)), (x + ra * sin(b), ya, z + ra * cos(b)), (x + rb * sin(b), yb, z + rb * cos(b)), (x + rb * sin(a), yb, z + rb * cos(a))]; m.poly(q[:3] if rb < 1e-4 else q[1:] if ra < 1e-4 else q, mat, col, par, None, smooth)
def platform(m, s, z0, z1, x1, lod, old=False, ends=True): # s: side of the line; top at 0.95, edge 1.6 m from the track centre, tactile strip in yellow
    zc, h = (z0 + z1) / 2, (z1 - z0) / 2; top, c = (.42, .42, .40), (.38, .38, .36); P = [(3.90, -2.5), (x1, -2.5), (x1, PLAT), (EDGE, PLAT), (EDGE, .74), (3.90, .70)]; P = P if s > 0 else [(-x, y) for x, y in reversed(P)]
    ext(m, P, z0, z1, 'CONCRETE', c, 0, ends)
    if lod == 2: m.box((s * 4.60, PLAT + .02, zc), (.17, .02, h), 'METAL', YEL, skip='fbd'); return
    m.box((s * (EDGE + .22), PLAT + .008, zc), (.20, .012, h - .01), 'CONCRETE', (.56, .56, .53), skip='d'); m.box((s * 4.60, PLAT + .008, zc), (.15, .012, h - .01), 'METAL', YEL, skip='d'); m.box((s * 4.30, PLAT + .006, zc), (.03, .011, h - .01), 'METAL', (.72, .72, .70), skip='d')
    if lod == 0:
        for q in (-.10, -.05, 0, .05, .10): m.box((s * 4.60 + q, PLAT + .023, zc), (.010, .005, h - .02), 'METAL', tuple(v * 1.12 for v in YEL), skip='dfb')
        n = max(1, round(2 * h / 2.5)); [m.box((s * (EDGE + .22), PLAT + .0215, z0 + 2 * h * k / n), (.20, .003, .008), 'METAL', (.10, .10, .10), skip='d') for k in range(1, n)]; [m.box((s * 3.885, .05, z0 + 2 * h * (k + .5) / n), (.02, .60, .02), 'CONCRETE', (.22, .22, .21)) for k in range(n)]
def canopy(m, s, z0, z1, lod, pitch=5, x0=3.95, xc=6.5, x1=9.0, col=(.50, .52, .53)): # butterfly roof on a row of steel columns, tubes of light below
    zc, h = (z0 + z1) / 2, (z1 - z0) / 2; n = max(1, round(2 * h / pitch)); ye, ym, t = PLAT + 3.25, PLAT + 2.95, .09
    P = [(x0, ye), (xc, ym), (x1, ye), (x1, ye + t), (xc, ym + t), (x0, ye + t)]; P = P if s > 0 else [(-x, y) for x, y in reversed(P)]; ext(m, P, z0, z1, 'METAL', (.62, .63, .62), 0)
    if lod == 2: m.box((s * (xc - 1), ym + .04, zc), (.06, .03, h - .3), 'EMISSIVE', (1, .94, .82), 40, skip='u'); return
    [m.box((s * x, ye + .03, zc), (.03, .13, h + .02), 'METAL', col) for x in (x0, x1)]
    for k in range(n):
        z = z0 + 2 * h * (k + .5) / n; m.box((s * xc, PLAT + 1.44, z), (.09, 1.46, .09), 'METAL', col, skip='ud')
        if lod == 0: [beam(m, (s * xc, ym - .25, z), (s * x, ye - .07, z), .08, .12, 'METAL', col) for x in (x0 + .1, x1 - .1)]; m.box((s * xc, PLAT + .10, z), (.16, .10, .16), 'METAL', YEL); m.box((s * xc, PLAT + .5, z), (.095, .06, .095), 'METAL', YEL)
        [m.box((s * x, ym - .02, z), (.05, .028, 1.15 if lod == 0 else 1.2), 'EMISSIVE', (1, .95, .84), 44, skip='u' if lod else '') for x in (xc - 1.05, xc + 1.05)]
def stairs(m, x, y0, z0, y1, z1, w, lod, col=(.40, .40, .39)): # solid flight along z between two levels
    n = max(2, round(abs(y1 - y0) / .17)); s = 1 if z1 > z0 else -1; L = abs(z1 - z0)
    if lod: beam(m, (x, y0 - .16, z0), (x, y1 - .16, z1), w, .30, 'CONCRETE', col); return
    for k in range(n): m.box((x, y0 + (y1 - y0) * (k + .5) / n - .06, z0 + s * L * (k + .5) / n), (w / 2, abs(y1 - y0) / n / 2 + .06, L / n / 2 + .012), 'CONCRETE', col, skip='lr'); m.box((x, y0 + (y1 - y0) * (k + 1) / n + .004, z0 + s * (L * (k + (.1 if y1 > y0 else .9)) / n)), (w / 2 - .05, .006, .025), 'METAL', YEL, skip='d')
    for q in (-1, 1): beam(m, (x + q * w / 2, y0 - .05, z0), (x + q * w / 2, y1 - .05, z1), .06, .42, 'METAL', (.42, .44, .45))
def nameboard(m, x, y, z, side, name, kana, lod, w=2.3, h=.80, glow=0): # station sign: white board, coloured line, name in two scripts
    o = {'f': (0, 1), 'b': (0, -1), 'r': (1, 0), 'l': (-1, 0)}[side]; P = lambda d: (x + o[0] * d, z + o[1] * d); hx, hz = (w / 2, .035) if o[0] == 0 else (.035, w / 2); m.box((x, y, z), (hx, h / 2, hz), 'METAL', (.80, .81, .79), glow); a, b = P(.050); panel(m, a, y - h * .22, b, w * .985, h * .13, 'METAL', (.01, .20, .42), glow, side)
    if lod == 0: a, b = P(.052); text(m, name, a, y + h * .17, b, h * .34, 'METAL', INK, 0, side, 1, w * .8); text(m, kana, a, y - h * .38, b, h * .13, 'METAL', INK, 0, side, 1, w * .7)
def vend(m, x, y, z, rot, k): v = A.vending(*(((.80, .81, .82), 0) if k == 0 else ((.62, .04, .04), 1))); m.add(v, (x, y, z), rot)
def bench(m, x, y, z, rot, lod, col=(.05, .16, .34), wood=False):
    q = M(); mt, c = ('WOOD', (.24, .16, .10)) if wood else ('METAL', col)
    if wood: [q.box((0, .43, dz), (.90, .02, .055), mt, c) for dz in (-.13, 0, .13)]; [q.box((0, yy, -.20 - .03 * i), (.90, .05, .018), mt, c) for i, yy in enumerate((.60, .76))]; [q.box((dx, .22, 0), (.035, .21, .18), mt, tuple(v * .7 for v in c)) for dx in (-.75, .75)]; [q.box((dx, .62, -.20), (.03, .22, .03), mt, tuple(v * .7 for v in c)) for dx in (-.75, .75)]
    else:
        for i in range(4 if lod == 0 else 1): dx, w = (-.78 + .52 * i, .225) if lod == 0 else (0, 1.0); exx(q, [(-.20, .42), (.20, .44), (.20, .47), (-.17, .46), (-.27, .82), (-.30, .82)], dx - w, dx + w, mt, c)
        q.box((0, .38, -.02), (1.02, .025, .04), 'GALV'); [q.box((dx, .19, 0), (.03, .19, .16), 'GALV') for dx in (-.8, .8)]
    m.add(q, (x, y, z), rot)
def postbox(m, x, y, z, lod): n = 16 if lod == 0 else 8; c = (.56, .025, .02); lathe(m, x, z, [(.24, y), (.24, y + .12), (.20, y + .14), (.20, y + 1.05), (.235, y + 1.08), (.235, y + 1.14), (.18, y + 1.24), (.07, y + 1.29), (0, y + 1.30)], n, 'METAL', c); m.box((x, y + .92, z + .20), (.10, .02, .02), 'METAL', BLACK); lod == 0 and (panel(m, x, y + .66, z + .206, .16, .24, 'METAL', (.8, .8, .78)), text(m, '〒', x, y + .66, z + .222, .16, 'METAL', c))
def weeds(m, r, n, area, y, lod, k=(.3, .7)): # tufts of grass in an area (x0, x1, z0, z1)
    for _ in range(n if lod == 0 else 0): g = A.grass(r.randrange(9999), 8, r.uniform(*k)); m.add(g, (r.uniform(*area[:2]), y, r.uniform(*area[2:])), r.uniform(0, 6), r.uniform(.6, 1.1))
def wallgrass(m, r, n, z0, z1, h): # blades at the foot of the platform wall; they never lean towards the track
    for _ in range(n):
        z, x, k = r.uniform(z0, z1), r.uniform(3.72, 3.84), r.uniform(.5, 1)
        for _ in range(5): dz, y, g = r.uniform(-.14, .14), h * k * r.uniform(.6, 1), r.uniform(.7, 1.1); a = z + dz * .5; m.poly([(x, -.5, a - .012), (x, -.5, a + .012), (x - .03, -.5 + y * .6, a + dz * .5 + .01), (x - .05, -.5 + y, a + dz * 1.4)], 'LEAF', (.42 * g, .52 * g, .24 * g))
def tiled(b, lod, *a): A.DETAIL = lod == 0; q = A.roof(b, *a, lod=lod if lod < 2 else 1); A.DETAIL = False; return q
def window(b, x, y, z, w, h, lod, frame=(.75, .75, .72), seed=0, ax='z', s=1):
    if lod < 2: A.window(b, x, y, z, w, h, ax, s, frame, seed)
    else: A.window_flat(b, x, y, z, w, h, ax, s, seed)
def seastation(lod): # white halt by the sea: blue tiles, red post box, one platform on the +x side
    m = M(); r = random.Random(31); b = M(); w_, blue = (.80, .80, .77), (.20, .36, .50); platform(m, 1, -14, 14, 12.4, lod)
    A.walls(b, -3.3, 3.3, -3.4, 0, 0, 2.75, 6, w_); A.gable(b, -3.3, 3.3, -3.4, 0, 2.75, 1.0, 6, w_); tiled(b, lod, -3.3, 3.3, -3.4, 0, 2.75, 1.0, .48, 'tile', blue, False)
    window(b, -1.85, 1.55, 0, 1.25, 1.10, lod, (.10, .33, .38), 5); window(b, 1.85, 1.62, 0, 1.85, 1.15, lod, (.10, .33, .38), 5); window(b, 0, 1.6, -3.4, 2.4, 1.0, lod, (.70, .70, .67), 5, 'z', -1)
    if lod < 2:
        b.box((-.42, 1.02, .02), (.50, 1.05, .05), 'WOOD', (.30, .20, .13)); b.box((-.42, 1.0, .075), (.42, .97, .012), 'WOOD', (.22, .13, .08)); pane(b, -.42, 1.45, .092, .56, .62, 'f', 5); b.box((0, .10, 0), (3.34, .12, .02), 'CONCRETE', (.33, .33, .31)); b.box((-.42, .02, .35), (.7, .035, .30), 'CONCRETE', (.45, .45, .43))
        b.box((-.42, 2.44, .05), (1.05, .20, .03), 'METAL', (.80, .80, .76)); text(b, '潮見浜駅', -.42, 2.44, .096, .27, 'METAL', INK, res=1) if lod == 0 else 0; postbox(b, 2.75, 0, .55, lod); bench(b, 1.35, 0, .50, 0, lod, wood=True); vend(b, -2.35, 0, .62, 0, 1)
        b.box((-1.42, .45, .32), (.24, .45, .22), 'METAL', (.68, .70, .69)); b.box((-1.42, .92, .32), (.26, .02, .24), 'METAL', (.30, .32, .33))
    if lod == 0:
        for x, y, w, h, c in ((.45, 1.75, .26, .36, (.75, .62, .08)), (.45, 1.28, .26, .36, (.72, .73, .70)), (.80, 1.95, .20, .28, (.15, .35, .55)), (-1.06, 1.9, .20, .30, (.70, .35, .10)), (2.98, 1.3, .22, .34, (.15, .42, .30))): panel(b, x, y, .018, w, h, 'METAL', c); [panel(b, x, y + h * (.25 - .2 * k), .034, w * .7, .015, 'METAL', INK) for k in range(3)]
        A.bicycle(b, -3.75, .55, .15, (.05, .06, .07)); b.cyl((3.05, 0, .06), (3.05, 2.65, .06), .04, .04, 8, 'METAL', (.72, .72, .70)); b.box((3.36, 1.6, -.5), (.06, .22, .16), 'METAL', (.45, .47, .47)); b.box((3.40, 2.35, -1.2), (.14, .10, .22), 'METAL', (.75, .75, .72)); b.tube([(3.36, 1.8, -.5), (3.36, 2.6, -.5), (3.36, 2.7, -1.2)], .012, 4, 'METAL', INK)
        b.cyl((-.42, 2.78, .20), (-.42, 2.70, .20), .10, .07, 10, 'EMISSIVE', WARM, 70); b.box((-.42, 2.84, .13), (.03, .05, .12), 'METAL', INK); b.cyl((1.0, 3.1, -1.0), (1.0, 4.15, -1.0), .05, .05, 8, 'METAL', (.5, .5, .48)); b.cyl((1.0, 4.15, -1.0), (1.0, 4.22, -1.0), .09, .09, 8, 'METAL', (.4, .4, .38))
    m.add(b, (8.4, PLAT, 0), -pi / 2)
    if lod < 2:
        nameboard(m, 6.6, PLAT + 1.35, 9.2, 'l', '潮見浜', 'SHIOMIHAMA', lod); [m.cyl((6.6, PLAT, 9.2 + q), (6.6, PLAT + 1.75, 9.2 + q), .035, .035, 6, 'METAL', (.7, .7, .68)) for q in (-1.17, 1.17)]
        for a, c in (((12.2, -13.8), (12.2, 13.8)), ((5.2, -13.8), (12.2, -13.8))): fence_bars(m, a, c, PLAT, PLAT + 1.05, .16 if lod == 0 else 1.2, 'METAL', (.76, .77, .75), .012)
        for k in range(8): m.box((5.4 + .8, PLAT - .17 * k - .09, 14.0 + .30 * k + .15), (.75, .085 + .001, .15), 'CONCRETE', (.42, .42, .40))
        for z in (-9.5, 11.6): m.cyl((9.8, PLAT, z), (9.8, PLAT + 3.6, z), .045, .04, 7, 'METAL', (.70, .70, .68)); m.box((9.45, PLAT + 3.6, z), (.38, .035, .06), 'METAL', (.70, .70, .68)); m.box((9.25, PLAT + 3.555, z), (.16, .02, .05), 'EMISSIVE', (1, .9, .7), 70)
        bench(m, 9.6, PLAT, -7.0, -pi / 2, lod, wood=True)
    if lod == 0: # power pole, stone blocks of the platform wall, weeds
        m.cyl((11.6, PLAT, -5.0), (11.6, 7.4, -5.0), .13, .09, 9, 'CONCRETE', (.5, .5, .48)); m.box((11.6, 6.9, -5.0), (.04, .05, .7), 'METAL', (.4, .4, .4)); m.tube([(11.6, 6.6, -5.0), (11.3, 5.2, -3.6), (10.6, 4.15, -2.9)], .012, 4, 'METAL', INK)
        for i in range(34):
            for j in range(3): g = r.uniform(.20, .36); m.box((3.895, -.36 + .37 * j, -13.6 + .81 * i + (.4 if j & 1 else 0)), (.03, .175, .395), 'CONCRETE', (g, g, g * .94))
        wallgrass(m, r, 60, -13.5, 13.5, .7); weeds(m, r, 12, (11.6, 12.1, -13, 13), PLAT, 0, (.2, .5))
    return m
def woodstation(lod): # abandoned wooden country station, overgrown platform on the +x side
    m = M(); r = random.Random(32); b = M(); dk, md = (.115, .078, .052), (.18, .125, .085); roof_ = (.17, .125, .10); P = [(3.90, -2.5), (13.2, -2.5), (13.2, PLAT - .04), (EDGE + .02, PLAT - .04), (EDGE + .02, .70), (3.90, .64)]; ext(m, P, -16, 16, 'STONE', (0.94, 0.92, 0.80), 3)
    if lod < 2: # worn slabs with gaps
        for i in range(18):
            for j, (a, w) in enumerate(((4.25, .60), (5.65, .72))):
                if r.random() < .10: continue
                g = r.uniform(.28, .42); m.box((a + r.uniform(-.05, .05) if j else a, PLAT - .02 + r.uniform(-.012, .02), -15.1 + 1.78 * i), (w, .05, .80 * r.uniform(.88, 1)), 'CONCRETE', (g, g * .98, g * .90), 0, r.uniform(-.02, .02), 'd')
    A.walls(b, -4.2, 4.2, -4.6, 0, 0, 2.9, 2, dk); A.gable(b, -4.2, 4.2, -4.6, 0, 2.9, 1.75, 2, dk); top = tiled(b, lod, -4.2, 4.2, -4.6, 0, 2.9, 1.75, .95, 'tile', roof_, False)
    for x, w in ((-2.95, 1.5), (2.75, 1.9)): pane(b, x, 1.62, .018, w, 1.05, 'f', 9); lod < 2 and ([b.box((x + w * (k / 4 - .5), 1.62, .035), (.022, .55, .025), 'WOOD', md) for k in range(5)], [b.box((x, 1.62 + .525 * q, .035), (w / 2 + .03, .028, .03), 'WOOD', md) for q in (-1, 0, 1)])
    pane(b, -.10, 1.18, .018, 1.7, 2.1, 'f', 9)
    if lod < 2:
        [b.box((-.10 + .85 * (k / 2 - 1) * 1.0, 1.10, .04), (.035, 1.12, .03), 'WOOD', md) for k in range(5)]; [b.box((-.10, y, .04), (.87, .03, .03), 'WOOD', md) for y in (.12, .75, 1.5, 2.22)]; b.box((0, .12, .02), (4.24, .22, .05), 'STONE', (0.85, 0.82, 0.73), 3)
        for x in (-4.05, -1.35, 1.35, 4.05): # veranda posts and brackets towards the platform
            b.box((x, 1.42, 1.55), (.075, 1.45, .075), 'WOOD', md); b.box((x, .06, 1.55), (.15, .08, .15), 'STONE', (0.99, 0.96, 0.87)); beam(b, (x, 2.0, 1.55), (x, 2.72, .85), .07, .09, 'WOOD', md); beam(b, (x, 2.95, 0), (x, 2.60, 2.1), .08, .11, 'WOOD', md); x < 4 and beam(b, (x, 2.1, 1.55), (x + .65, 2.72, 1.55), .06, .08, 'WOOD', md); x > -4 and beam(b, (x, 2.1, 1.55), (x - .65, 2.72, 1.55), .06, .08, 'WOOD', md)
        b.box((0, 2.78, 1.55), (4.4, .07, .06), 'WOOD', md)
    q = [(-4.75, 2.70, 2.3), (4.75, 2.70, 2.3), (4.75, 3.12, 0), (-4.75, 3.12, 0)]; b.poly(q, 'KAWARA', roof_, 1, [(-4.75, 0), (4.75, 0), (4.75, 2.34), (-4.75, 2.34)]); b.poly([(x, y - .07, z) for x, y, z in q[::-1]], 'WOOD', dk); b.box((0, 2.66, 2.3), (4.75, .06, .03), 'WOOD', md); [b.box((s * 4.75, 2.87, 1.15), (.03, .03, 1.1), 'WOOD', md) for s in (-1, 1)] if 0 else 0
    if lod < 2:
        b.box((-2.2, 2.46, 1.64), (1.05, .20, .025), 'WOOD', (.46, .43, .36)); b.box((2.5, 2.40, 1.66), (.75, .17, .025), 'METAL', (.52, .52, .47)); bench(b, 2.7, 0, .42, 0, lod, wood=True)
        for s in (-1, 1): window(b, s * 4.2, 1.7, -2.4, 1.3, 1.0, lod, md, 9, 'x', s)
    if lod == 0:
        text(b, '杉ノ沢駅', -2.2, 2.46, 1.682, .25, 'METAL', (.05, .045, .04)); text(b, 'SUGINOSAWA', 2.5, 2.40, 1.702, .13, 'METAL', (.05, .07, .10)); b.cyl((0, 2.52, 1.2), (0, 2.40, 1.2), .05, .17, 10, 'METAL', (.10, .16, .13)); b.cyl((0, 2.40, 1.2), (0, 2.34, 1.2), .06, .045, 8, 'EMISSIVE', WARM, 60)
        for y, z in ((top + .02, -2.3),): [b.box((-4.9 + 9.8 * (k + r.random() * .6) / 12, y + .15, z + r.uniform(-.05, .05)), (.16, .03, .16), 'KAWARA', roof_, 0, r.uniform(-.3, .3)) for k in range(5)]
        for k in range(5): b.box((-3.6 + .32 * k, .55, .09), (.14, .55, .012), 'WOOD', (.15 + .02 * k, .11, .075), 0, 0); b.box((3.75, .3, .45), (.25, .3, .2), 'WOOD', (.22, .15, .10), 0, .3)
        [b.box((x, 1.3, -4.63), (.35, .7, .03), 'WOOD', (.20, .15, .11), 0, 0) for x in (-2.4, 1.9)]
    m.add(b, (8.0, PLAT, -2.5), -pi / 2)
    if lod < 2: nameboard(m, 6.9, PLAT + 1.2, 7.4, 'l', '杉ノ沢', 'すぎのさわ', lod, 1.9, .72); [m.box((6.9, PLAT + .8, 7.4 + q), (.045, .85, .045), 'WOOD', md) for q in (-.98, .98)]; [m.box((6.1, PLAT - .18 * k - .10, 16.0 + .32 * k + .16), (.80, .095, .16), 'STONE', (0.99, 0.96, 0.87), 1) for k in range(8)]; m.cyl((11.2, PLAT, 10.5), (11.2, 7.8, 10.5), .12, .085, 7, 'WOOD', (.17, .13, .10)); m.box((11.2, 7.3, 10.5), (.05, .06, .75), 'WOOD', (.15, .11, .09))
    if lod == 0:
        weeds(m, r, 60, (4.5, 6.8, -15.3, 15.3), PLAT - .10, 0, (.22, .55)); wallgrass(m, r, 90, -15.5, 15.5, 1.0); weeds(m, r, 46, (6.8, 12.8, 3.6, 15.5), PLAT - .06, 0, (.4, .95)); weeds(m, r, 26, (6.8, 12.8, -15.5, -8.4), PLAT - .06, 0, (.4, .95))
    if lod < 2:
        for k, (x, z, h) in enumerate(((12.3, 3.4, 1.5), (11.9, -9.0, 1.7), (12.2, 13.2, 1.3), (10.3, 5.0, .9), (12.4, -13.4, 1.6))): m.add(A.bush(lod, 40 + k), (x, PLAT - .1, z), k * 1.3, h)
    return m
def footbridge(m, z, lod, x=6.4, d=1, end=PLAT): # covered bridge over both tracks with a flight down to each platform; 6.4 m clear above the rail; stairs run to z + d * 12.6
    F, c, g = 6.75, (.62, .64, .63), (.30, .40, .42); W_, X = 1.35, x + 1.15; m.box((0, F - .14, z), (X, .16, W_), 'METAL', (.42, .44, .45)); m.box((0, F + 2.62, z), (X + .15, .06, W_ + .2), 'METAL', g)
    for s in (-1, 1): wall(m, -X, X, F, F + .95, z + s * W_, 'METAL', c, 0, 'f' if s > 0 else 'b'); wall(m, -X, X, F + 2.15, F + 2.58, z + s * W_, 'METAL', c, 0, 'f' if s > 0 else 'b'); n = [8, 4, 1][lod]; [panel(m, -X + 2 * X * (k + .5) / n, F + 1.55, z + s * W_, 2 * X / n, 1.20, 'METAL' if lod == 2 else 'HOUSEWIN', LIT[0] if lod == 2 else (1, 1, 1), LIT[1] if lod == 2 else housewin(min(6, 2 * X / n), 1.2, 5), 'f' if s > 0 else 'b') for k in range(n)]; lod == 0 and [m.box((-X + 2 * X * k / n, F + 1.3, z + s * (W_ + .02)), (.05, 1.3, .03), 'METAL', g) for k in range(n + 1)]
    for s in (-1, 1):
        wall(m, z - W_ if s < 0 else -z - W_, z + W_ if s < 0 else -z + W_, F, F + 2.58, s * X, 'METAL', c, 0, 'r' if s > 0 else 'l'); xs = s * x; a, b_ = z + d * W_, z + d * (W_ + 5.0); e = b_ + d * 1.3; f = e + d * 5.0; mid = (F + end) / 2
        stairs(m, xs, mid, b_, F, a, 2.0, lod) if d < 0 or 1 else 0; m.box((xs, mid - .15, (b_ + e) / 2), (1.0, .15, .66), 'CONCRETE', (.40, .40, .39)); stairs(m, xs, end, f, mid, e, 2.0, lod)
        for q in (-1, 1): # side panels and roof follow the flights
            for (z0, y0), (z1, y1) in (((a, F), (b_, mid)), ((b_, mid), (e, mid)), ((e, mid), (f, end))): X_ = xs + q * 1.06; P = [(X_, y0 + .02, z0), (X_, y1 + .02, z1), (X_, y1 + 1.15, z1), (X_, y0 + 1.15, z0)]; m.poly(P, 'METAL', c); lod < 2 and beam(m, (X_, y0 + 1.17, z0), (X_, y1 + 1.17, z1), .07, .07, 'METAL', g)
        for (z0, y0), (z1, y1) in (((a, F), (b_, mid)), ((b_, mid), (e, mid)), ((e, mid), (f, end))): beam(m, (xs, y0 + 2.62, z0), (xs, y1 + 2.62, z1), 2.5, .10, 'METAL', g)
        if lod < 2:
            for zz, yy in ((b_, mid), (e, mid), (f - d * .1, end)): [m.box((xs + q * 1.08, yy + 1.3, zz), (.05, 1.32, .05), 'METAL', g, skip='ud') for q in (-1, 1)]
            [m.box((xs + q * 1.0, (mid - .3 + end) / 2, (b_ + e) / 2), (.09, (mid - .3 - end) / 2, .09), 'METAL', g, skip='ud') for q in (-1, 1)]; [m.box((xs + 1.0 * q, (F - .3 + end) / 2, z - d * .9), (.12, (F - .3 - end) / 2, .12), 'METAL', g, skip='ud') for q in (-1, 1)]
            m.box((xs, F + 2.50, z), (.05, .03, .9), 'EMISSIVE', (1, .95, .85), 40); m.box((xs, mid + 2.52, (b_ + e) / 2), (.05, .02, .5), 'EMISSIVE', (1, .95, .85), 40)
def suburb(lod): # commuter station: two platforms of 64 m, footbridge, ticket hall with its front to the street on the +x side
    m = M(); r = random.Random(33); w_, tile = (.70, .69, .65), (.46, .37, .29)
    for s in (-1, 1):
        platform(m, s, -32, 32, 9.0, lod); canopy(m, s, -28, 12, lod); lod < 2 and [nameboard(m, s * 6.5, PLAT + 2.15, z, 'l' if s > 0 else 'r', '柏ヶ丘', 'KASHIWAGAOKA', lod, 2.0, .60, 30) for z in (-18, 2)]
        if lod < 2:
            for a, b_ in (((-32, 32),) if s < 0 else ((-32, -9.4), (7.2, 32))): fence_bars(m, (s * 8.9, a), (s * 8.9, b_), PLAT, PLAT + 1.25, .35 if lod == 0 else 3, 'METAL', (.45, .47, .47), .012, 2.5 if lod == 0 else 6)
        for z in ((-23, -13, 7) if lod == 0 else ()): bench(m, s * 7.35, PLAT, z, -s * pi / 2, lod)
        if lod < 2: vend(m, s * 7.6, PLAT, -8, -s * pi / 2, 0); vend(m, s * 7.6, PLAT, -6.9, -s * pi / 2, 1)
        if lod == 0: [(m.cyl((s * 8.4, PLAT, z), (s * 8.4, PLAT + 3.9, z), .05, .04, 7, 'GALV'), m.box((s * 7.9, PLAT + 3.9, z), (.5, .035, .07), 'GALV'), m.box((s * 7.6, PLAT + 3.86, z), (.18, .02, .06), 'EMISSIVE', (1, .95, .85), 80)) for z in (-30.5, 30.5)]
    footbridge(m, 14.6, lod, 6.7); b = M(); W_, D_ = 8.0, 8.2; y1 = 4.9; G_ = 0
    for q in ((-W_, -3.0), (3.0, W_)): wall(b, *q, -2, y1, 0, 'SIDING', tile, 5)
    wall(b, -3, 3, 3.0, y1, 0, 'SIDING', tile, 5); [wall(b, 0, D_, -2, y1, s * W_, 'SIDING', tile, 5, 'r' if s > 0 else 'l', 0 if s > 0 else -D_) for s in (1,)]; b.poly([(-W_, -2, -D_), (-W_, -2, 0), (-W_, y1, 0), (-W_, y1, -D_)], 'SIDING', tile, 5, [(-D_, -2), (0, -2), (0, y1), (-D_, y1)]); wall(b, -W_, W_, -2, y1, -D_, 'SIDING', tile, 5, 'b')
    b.box((0, y1 + .10, -D_ / 2), (W_ + .15, .16, D_ / 2 + .15), 'METAL', (.40, .42, .43)); b.box((0, y1 + .28, -D_ / 2), (W_ - .3, .06, D_ / 2 - .3), 'ROOF'); b.box((0, 3.25, 1.35), (5.4, .16, 1.55), 'METAL', (.68, .69, .69)); b.box((0, 3.08, 1.35), (5.2, .02, 1.4), 'EMISSIVE', (1, .95, .86), 9)
    I_ = ('METAL', (.62, .60, .54), 44); b.poly([(-3, 0, 0), (3, 0, 0), (3, 0, -4.6), (-3, 0, -4.6)], 'METAL', (.36, .34, .31), 14); b.poly([(-3, 3, 0), (-3, 3, -4.6), (3, 3, -4.6), (3, 3, 0)], *I_); wall(b, -3, 3, 0, 3, -4.6, *I_); wall(b, 0, 4.6, 0, 3, -3, *I_, 'r'); wall(b, -4.6, 0, 0, 3, 3, *I_, 'l')
    for x in (-5.5, 5.5): window(b, x, 1.75, 0, 3.2, 1.7, lod, (.20, .21, .22), 5); lod < 2 and b.box((x, 4.2, .05), (1.6, .03, .05), 'METAL', (.30, .31, .32))
    nameboard(b, 0, 4.15, .10, 'f', '柏ヶ丘駅', 'KASHIWAGAOKA STATION', lod, 5.2, 1.05, 60)
    if lod < 2:
        for x in (-4.9, 4.9): b.cyl((x, 0, 2.6), (x, 3.1, 2.6), .09, .09, 10 if lod == 0 else 5, 'METAL', (.45, .46, .47))
        for k in range(4): b.box((-2.2 + 1.45 * k, .50, -2.9), (.13, .50, .75), 'METAL', (.52, .54, .55)); b.box((-2.2 + 1.45 * k, 1.02, -2.9), (.14, .02, .76), 'METAL', (.05, .30, .48)); b.box((-2.2 + 1.45 * k, 1.05, -2.3), (.07, .01, .10), 'EMISSIVE', (.1, .55, 1), 40)
        for k in range(3): b.box((2.82, 1.1, -.8 - .55 * k), (.16, 1.0, .25), 'METAL', (.50, .52, .53)); panel(b, 2.645, 1.5, -.8 - .55 * k, .36, .28, 'EMISSIVE', (.35, .75, 1), 16, 'l')
        panel(b, 0, 2.2, -4.57, 3.6, 1.0, 'METAL', (.75, .76, .74), 60); lod == 0 and text(b, '路線図', 0, 2.55, -4.54, .20, 'METAL', INK); [b.box((-1.6 + .4 * k, 2.1 + .12 * sin(k), -4.545), (.17, .018, .006), 'METAL', c) for k, c in enumerate([(.6, .03, .03), (.03, .3, .6), (.05, .4, .1)] * 3)] if lod == 0 else 0
        vend(b, -7.2, 0, .62, 0, 0); vend(b, -6.1, 0, .62, 0, 1); b.box((-2.92, 1.6, -2.4), (.02, .7, 1.1), 'METAL', (.75, .74, .70), 40); [sign(b, -2.885, 1.6, -1.85 - 1.05 * k, .85, .85, 2, k, 30, 'r') for k in (0, 1)]
        b.cyl((0, 3.98 + 1.55, -.4), (0, 3.98 + 1.55, -.28), .62, .62, 24 if lod == 0 else 10, 'METAL', (.75, .75, .73), 70); lod == 0 and (beam(b, (0, 5.53, -.262), (0, 5.93, -.262), .04, .015, 'METAL', INK), beam(b, (0, 5.53, -.262), (.27, 5.40, -.262), .05, .015, 'METAL', INK), b.cyl((0, 5.53, -.33), (0, 5.53, -.275), .66, .66, 24, 'METAL', (.25, .26, .27), caps=False)); b.box((0, 5.15, -.34), (.10, .30, .06), 'METAL', (.25, .26, .27))
    if lod == 0: [b.box((x, y1 + .70, z), (.55, .42, .40), 'METAL', (.60, .60, .58)) for x, z in ((-5.5, -5), (-4.0, -5), (5.0, -3.5))]; b.cyl((6.9, y1, -.2), (6.9, 0, .10), .05, .05, 7, 'METAL', (.5, .5, .5)); A.bicycle(b, 6.2, 1.0, 1.4, (.10, .20, .30)); A.bicycle(b, 7.0, 1.0, 1.5, (.35, .05, .05))
    m.add(b, (17.4, GROUND, -1), pi / 2); return m
def elevated(lod): # elevated city station 120 m long: rail 9 m above the street (y = -9), glass vault open over the tracks, four covered stairs to the street
    m = M(); r = random.Random(34); H, ST = 60, -9.0; W_, D_ = (.56, .58, .61), (.06, .065, .075); XE = 10.2; ext(m, [(XE, -1.45), (XE, -.55), (-XE, -.55), (-XE, -1.45)], -H, H, 'CONCRETE', (.46, .46, .45)); [ext(m, [(x + .5, SEAT), (x + .5, -1.44), (x - .5, -1.44), (x - .5, SEAT)], -H + .1, H - .1, 'CONCRETE', (.40, .40, .39), 0, lod < 2) for x in (-7.4, -2.2, 2.2, 7.4)] if lod < 2 else m.box((0, -1.9, 0), (7.9, .45, H - .1), 'CONCRETE', (.40, .40, .39), skip='u')
    for k in range(7):
        z = -57 + 19 * k; m.box((0, SEAT - .55, z), (8.7, .56, .95), 'CONCRETE', (.45, .45, .44))
        for s in (-1, 1): prism(m, cham(.85, .85, .22), ST - 2.5, SEAT - 1.1, 'CONCRETE', (.45, .45, .44), 0, False) if 0 else [m.poly([(p[0] + s * 7.4, y, p[1] + z) for p, y in q], 'CONCRETE', (.45, .45, .44)) for q in [((a, ST - 2.5), (a, SEAT - 1.1), (b, SEAT - 1.1), (b, ST - 2.5)) for a, b in zip(cham(.85, .85, .22), cham(.85, .85, .22)[1:] + cham(.85, .85, .22)[:1])]] if lod < 2 else [m.box((s * 7.4, (ST - 2.5 + SEAT - 1.1) / 2, z), (.85, (SEAT - 1.1 - ST + 2.5) / 2, .85), 'CONCRETE', (.45, .45, .44), skip='ud')]
    if lod < 2: [m.box((x, SEAT - .03, z + (0 if lod == 0 else 0)), (.07, .04, 1.4), 'EMISSIVE', (.85, .93, 1), 60) for z in [-47.5 + 19 * k for k in range(6)] for x in (-4.6, 4.6)]
    for s in (-1, 1): # platforms, side walls with light line, vault
        P = [(3.90, -.60), (XE - .1, -.60), (XE - .1, PLAT), (EDGE, PLAT), (EDGE, .74), (3.9, .70)]; ext(m, P if s > 0 else [(-x, y) for x, y in reversed(P)], -H, H, 'CONCRETE', (.44, .44, .43)); m.box((s * 4.60, PLAT + .012, 0), (.15, .016, H - .02), 'METAL', YEL, skip='dfb'); lod < 2 and m.box((s * 3.82, PLAT + .01, 0), (.20, .014, H - .02), 'CONCRETE', (.60, .60, .58), skip='dfb')
        xw = s * XE; m.box((xw, .75, 0), (.10, 1.75, H), 'METAL', W_, skip='d'); m.box((xw + s * .115, -.55, 0), (.015, .05, H - .1), 'EMISSIVE', NEON, 56, skip='fb'); m.box((xw + s * .115, 2.25, 0), (.015, .035, H - .1), 'EMISSIVE', (1, .12, .5), 50, skip='fb')
        n = [9, 5, 3][lod]; V_ = [(XE - (XE - 2.9) * (1 - cos(pi / 2 * k / n)) * 1.0, 3.6 + 5.2 * sin(pi / 2 * k / n)) for k in range(n + 1)]; ribs = [25, 13, 0][lod]
        for k, (a, b_) in enumerate(zip(V_, V_[1:])):
            for off, mat in ((0, 'GLASS'), (-.08, 'METAL')) if lod < 2 else ((0, 'GLASS'),): q = [(s * (a[0] + off), a[1] + off, H), (s * (a[0] + off), a[1] + off, -H), (s * (b_[0] + off), b_[1] + off, -H), (s * (b_[0] + off), b_[1] + off, H)]; m.poly(q if (s > 0) == (off == 0) else q[::-1], mat, (1, 1, 1) if off == 0 else (.34, .37, .40), 0 if off == 0 else 26, None, True)
            if lod < 2: m.box((s * a[0], a[1], 0), (.05, .05, H), 'METAL', W_, skip='fb')
        m.box((s * V_[-1][0], V_[-1][1], 0), (.12, .16, H), 'METAL', W_)
        for j in range(ribs):
            z = -H + .1 + (2 * H - .2) * j / (ribs - 1); m.box((xw, 3.05, z), (.09, .60, .09), 'METAL', W_, skip='ud'); R2 = [(XE - (XE - 2.9) * (1 - cos(pi / 2 * k / 5)), 3.6 + 5.2 * sin(pi / 2 * k / 5)) for k in range(6)] if lod else V_
            for a, b_ in zip(R2, R2[1:]): beam(m, (s * a[0], a[1], z), (s * b_[0], b_[1], z), .10, .20, 'METAL', W_, 0, False)
        if lod < 2:
            for x, y in ((8.6, 6.85), (5.6, 8.05)): m.box((s * x, y, 0), (.06, .05, H - .5), 'EMISSIVE', (.92, .96, 1), 50, skip='fbu')
        for z in ((-40, -15, 15, 40) if lod < 2 else ()): m.box((s * 6.6, PLAT + 2.95, z), (.02, .25, .02), 'METAL', D_); nameboard(m, s * 6.6, PLAT + 2.55, z, 'l' if s > 0 else 'r', '新都心南', 'SHINTOSHIN-MINAMI', lod, 2.6, .62, 60); [m.box((s * 6.6, PLAT + 4.6, z + q), (.012, 1.75, .012), 'METAL', W_) for q in (-1.2, 1.2)]
        for z in ((-50, -30, -8, 8, 30, 50) if lod == 0 else ()): bench(m, s * 9.3, PLAT, z, -s * pi / 2, lod, (.10, .13, .16)); z in (-8, 50) and (vend(m, s * 9.4, PLAT, z + 2.2, -s * pi / 2, 0), vend(m, s * 9.4, PLAT, z + 3.3, -s * pi / 2, 1))
        for e in (-1, 1): # stairs outside the wall down to the street
            x = s * (XE + 1.45); zt, zb = e * 24.0, e * 43.0; zm = (zt + zb) / 2; ym = (PLAT + ST) / 2; lod < 2 and (stairs(m, x, ym, zm - e * .8, PLAT, zt, 2.3, lod), stairs(m, x, ST, zb, ym, zm + e * .8, 2.3, lod), m.box((x, ym - .16, zm), (1.15, .16, .82), 'CONCRETE', (.4, .4, .39)), m.box((x, PLAT - .15, zt - e * 1.2), (1.3, .15, 1.2), 'CONCRETE', (.4, .4, .39)))
            path = [(zt - e * 2.4, PLAT), (zt, PLAT), (zm - e * .8, ym), (zm + e * .8, ym), (zb, ST)]
            for (z0, y0), (z1, y1) in zip(path, path[1:]) if lod < 2 else (((zt, PLAT), (zb, ST)),):
                X2 = x + s * 1.2; m.poly([(X2, y0 - .3, z0), (X2, y1 - .3, z1), (X2, y1 + .95, z1), (X2, y0 + .95, z0)], 'METAL', W_); m.poly([(X2 + s * .0, y0 + .95, z0), (X2, y1 + .95, z1), (X2, y1 + 2.75, z1), (X2, y0 + 2.75, z0)], 'GLASS'); beam(m, (x, y0 + 2.8, z0), (x, y1 + 2.8, z1), 2.7, .12, 'METAL', W_)
                if lod < 2: m.poly([(X2 - s * .03, y0 + .95, z0), (X2 - s * .03, y1 + .95, z1), (X2 - s * .03, y1 + 2.7, z1), (X2 - s * .03, y0 + 2.7, z0)], 'METAL', (.30, .33, .36), 30); beam(m, (x, y0 + 2.70, z0), (x, y1 + 2.70, z1), .12, .04, 'EMISSIVE', (.95, .97, 1), 46); beam(m, (X2 + s * .03, y0 + .92, z0), (X2 + s * .03, y1 + .92, z1), .02, .05, 'EMISSIVE', NEON, 46); beam(m, (x - s * 1.17, y0 + .95, z0), (x - s * 1.17, y1 + .95, z1), .05, .05, 'GALV')
            if lod == 2: continue
            [m.box((x + s * 1.2, (ym + ST - 2.5) / 2 - .2, zm + e * q), (.14, (ym - ST + 2.5) / 2, .14), 'METAL', W_, skip='ud') for q in (-.7, .7)]; m.box((x, ST + 3.05, zb + e * .5), (1.6, .28, .75), 'METAL', D_); m.box((x, ST - 1.2, zb + e * 1.1), (1.5, 1.21, 1.15), 'CONCRETE', (.42, .42, .41)); [m.box((x + q * 1.45, ST + 1.4, zb + e * 1.1), (.07, 1.4, .07), 'METAL', W_) for q in (-1, 1)]
            if lod < 2: f = 'f' if e > 0 else 'b'; panel(m, x, ST + 3.05, zb + e * 1.27, 2.9, .46, 'EMISSIVE', (.02, .20, .55), 60, f); lod == 0 and text(m, '新都心南駅', x, ST + 3.05, zb + e * 1.29, .30, 'EMISSIVE', (.95, .97, 1), 70, f)
        # lift tower
        x, z = s * (XE + 1.3), s * 6.0; m.box((x, (5.6 + ST - 2.5) / 2, z), (1.15, (5.6 - ST + 2.5) / 2, 1.25), 'GLASS'); [m.box((x + a * 1.16, (5.6 + ST - 2.5) / 2, z + c * 1.26), (.07, (5.6 - ST + 2.5) / 2, .07), 'METAL', W_, skip='d') for a in (-1, 1) for c in (-1, 1)] if lod < 2 else 0; m.box((x, 5.7, z), (1.3, .12, 1.4), 'METAL', W_)
        if lod < 2: [m.box((x, y, z), (1.19, .05, 1.29), 'EMISSIVE' if j % 2 == 0 else 'METAL', NEON if j % 2 == 0 else W_, 40 if j % 2 == 0 else 0) for j, y in enumerate((-6.4, -4.2, -2.0, .2, 2.4, 4.6))]; m.box((x + s * 1.19, ST + 1.15, z), (.03, 1.1, .55), 'METAL', (.45, .47, .48), 40)
    for e in (-1, 1): # big name on both ends of the vault
        beam(m, (-2.9, 8.8, e * (H - .3)), (2.9, 8.8, e * (H - .3)), .14, .22, 'METAL', W_)
        if lod < 2: m.box((0, 7.75, e * (H - .3)), (3.6, .55, .10), 'METAL', D_); [m.box((q * 2.6, 8.4, e * (H - .3)), (.05, .3, .05), 'METAL', W_) for q in (-1, 1)]; text(m, '新都心南', 0, 7.75, e * (H - .17), .62, 'EMISSIVE', (.6, .92, 1), 80, 'f' if e > 0 else 'b') if lod == 0 else panel(m, 0, 7.75, e * (H - .17), 3.6, .5, 'EMISSIVE', (.35, .52, .56), 30, 'f' if e > 0 else 'b')
    if lod < 2: [m.box((0, 8.8, z), (2.9, .09, .06), 'METAL', W_) for z in range(-50, 51, 10)]
    return m
def archwin(b, x, y, z, w, h, lod, seed=3, surround=(.62, .58, .50)): # tall window with a round stone head
    pane(b, x, y + h / 2, z + .02, w, h, 'f', seed); n = 6 if lod == 0 else 3; A_ = [(x + w / 2 * cos(pi * k / n), y + h + w / 2 * sin(pi * k / n)) for k in range(n + 1)]; b.poly([(p, q, z + .02) for p, q in A_], 'GLASS')
    if lod == 0:
        t = .14; [b.box((x + s * (w / 2 + t / 2), y + h / 2, z + .05), (t / 2, h / 2, .06), 'CONCRETE', surround, skip='bud') for s in (-1, 1)]; b.box((x, y - .10, z + .09), (w / 2 + .25, .09, .11), 'CONCRETE', surround, skip='b')
        for k in range(n): a, c = pi * k / n, pi * (k + 1) / n; o = w / 2 + t; P = [(x + w / 2 * cos(a), y + h + w / 2 * sin(a)), (x + o * cos(a), y + h + o * sin(a)), (x + o * cos(c), y + h + o * sin(c)), (x + w / 2 * cos(c), y + h + w / 2 * sin(c))]; b.poly([(p, q, z + .11) for p, q in P], 'CONCRETE', surround); b.poly([(P[1][0], P[1][1], z), (P[2][0], P[2][1], z), (P[2][0], P[2][1], z + .11), (P[1][0], P[1][1], z + .11)], 'CONCRETE', surround)
        b.box((x, y + h, z + .04), (w / 2, .035, .035), 'METAL', (.12, .13, .12), skip='b')
def clock(b, x, y, z, R_, lod, side=1): # lit dial, quarter past ten
    n = 32 if lod == 0 else 12; b.cyl((x, y, z), (x, y, z + side * .14), R_ * 1.14, R_ * 1.10, n, 'METAL', (.30, .22, .08)); b.cyl((x, y, z + side * .14), (x, y, z + side * .17), R_, R_, n, 'EMISSIVE', (1, .93, .76), 20 | DAY)
    if lod < 2:
        f = z + side * .20; P = lambda a, q: (x + side * R_ * q * sin(a), y + R_ * q * cos(a), f); [beam(b, P(pi * k / 6, .80), P(pi * k / 6, .93), R_ * (.07 if k % 3 == 0 else .035), .02, 'METAL', INK) for k in range(12)] if lod == 0 else 0; beam(b, (x, y, f), P(pi / 2, .78), R_ * .06, .02, 'METAL', INK); beam(b, (x, y, f + side * .02), P(-pi * 2 * 1.75 / 12, .52), R_ * .09, .02, 'METAL', INK)
def grand(lod): # central station: brick front building 92 m wide towards the street on the +x side, arched hall over the platforms behind it
    m = M(); b = M(); bk, stn, cu = (.36, .115, .072), (.60, .56, .48), (.13, .27, .22); L0 = lod == 0; B_ = lambda x0, x1, z, side='f', y0=-2.5, y1=13: wall(b, x0, x1, y0, y1, z, 'SIDING', bk, 5, side)
    def block(x0, x1, z0, z1, y1): # brick body with stone base, bands and cornice
        w, d, xc, zc = (x1 - x0) / 2, (z1 - z0) / 2, (x0 + x1) / 2, (z0 + z1) / 2; B_(x0, x1, z1, 'f', -2.5, y1); B_(-x1, -x0, z0, 'b', -2.5, y1); B_(-z1, -z0, x1, 'r', -2.5, y1); B_(z0, z1, x0, 'l', -2.5, y1)
        for y, h, o in ((.45, .55, .12), (4.55, .20, .10), (8.85, .16, .08), (y1 - .35, .38, .30)) if lod < 2 else ((y1 - .35, .38, .30),): b.box((xc, y, zc), (w + o, h, d + o), 'CONCRETE', stn, skip='d')
        if L0: b.box((xc, y1 - .85, zc), (w + .14, .10, d + .14), 'CONCRETE', stn); k = int(w * 2 / .8); [b.box((x0 + 2 * w * (i + .5) / k, y1 - .62, z1 + .16), (.13, .12, .13), 'CONCRETE', stn, skip='bu') for i in range(k)]
    def mansard(x0, x1, z0, z1, y, h, i): # steep copper roof with a flat top
        P, Q = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)], [(x0 + i, z1 - i), (x1 - i, z1 - i), (x1 - i, z0 + i), (x0 + i, z0 + i)]
        for k in range(4): a, c, d, e = P[k], P[(k + 1) % 4], Q[(k + 1) % 4], Q[k]; b.poly([(a[0], y, a[1]), (c[0], y, c[1]), (d[0], y + h, d[1]), (e[0], y + h, e[1])], 'METAL', cu)
        b.poly([(p, y + h, q) for p, q in Q], 'ROOF'); lod < 2 and b.box(((x0 + x1) / 2, y + h, (z0 + z1) / 2), ((x1 - x0) / 2 - i + .12, .14, (z1 - z0) / 2 - i + .12), 'METAL', tuple(v * .8 for v in cu), skip='ud')
    D_ = -16; block(-13, 13, D_ - .5, 1.2, 16.2); [block(*q, D_, 0, 13) for q in ((-38, -13), (13, 38))]; [block(*q, D_ - .5, 1.0, 14.2) for q in ((-46, -38), (38, 46))]; mansard(-13, 13, D_ - .5, 1.2, 16.2, 3.0, 1.8); [mansard(*q, D_, 0, 13, 3.2, 1.9) for q in ((-38, -13), (13, 38))]; [mansard(*q, D_ - .5, 1.0, 14.2, 5.0, 2.6) for q in ((-46, -38), (38, 46))]
    for s in (-1, 1): # wings: bays of 3.1 m between pilasters
        for k in range(8):
            x = s * (14.65 + 3.1 * k)
            if lod < 2: archwin(b, x, 1.4, 0, 1.55, 1.75, lod, 11 + k % 4); archwin(b, x, 5.3, 0, 1.45, 1.75, lod, 21 + k % 5) if L0 else pane(b, x, 6.4, .02, 1.45, 2.3, 'f', 21 + k % 5); pane(b, x, 10.4, .02, 1.35, 1.9, 'f', 31 + k % 5)
            if L0: b.box((x, 11.42, .07), (.85, .10, .08), 'CONCRETE', stn, skip='b'); b.box((x, 9.36, .07), (.85, .07, .08), 'CONCRETE', stn, skip='b'); [b.box((x + q * .74, 10.4, .05), (.06, .95, .05), 'CONCRETE', stn, skip='bud') for q in (-1, 1)]
            if lod < 2 and k < 7: b.box((x + s * 1.55, 6.9, .08), (.26, 5.95, .10), 'SIDING', tuple(v * .9 for v in bk), 5, skip='bud')
            if lod < 2 and k % 2: b.box((x, 14.35, -.75), (.75, .95, .55), 'METAL', cu); pane(b, x, 14.35, -.18, 1.0, 1.25, 'f', 41 + k); L0 and b.box((x, 15.4, -.65), (.95, .10, .75), 'METAL', tuple(v * .8 for v in cu))
        if lod == 2: [wall(b, *((13.6, 37.4) if s > 0 else (-37.4, -13.6)), a, c, .10, 'METAL', (.10, .055, .042), 60) for a, c in ((1.6, 3.8), (5.5, 7.7), (9.6, 11.2))]
        xc = s * 42
        for x in ((xc - 1.9, xc + 1.9) if lod < 2 else ()): archwin(b, x, 1.4, 1.0, 1.7, 1.75, lod, 13); archwin(b, x, 5.3, 1.0, 1.6, 1.75, lod, 14) if L0 else pane(b, x, 6.4, 1.02, 1.6, 2.3, 'f', 14); pane(b, x, 10.6, 1.02, 1.5, 2.0, 'f', 15)
        lathe(b, xc, -7.7, [(2.6, 19.2), (2.6, 20.4), (2.85, 20.5), (2.6, 21.4), (1.9, 22.7), (.7, 23.5), (.28, 23.8), (.22, 25.2), (0, 26.4)] if lod < 2 else [(2.6, 19.2), (2.7, 20.5), (1.7, 22.9), (0, 26.0)], [14, 8, 6][lod], 'METAL', cu, 0, lod < 2)
        if lod < 2: # side walls
            for k in range(4): [pane(b, 0, 0, 0, .01, .01, 'f', 1)] if 0 else [panel(b, s * 46.02, y, -2.6 - 3.7 * k, 1.5, 2.2, 'HOUSEWIN', (1, 1, 1), housewin(1.5, 2.2, 17 + k), 'r' if s > 0 else 'l') for y in (2.6, 6.6, 10.7)]
    # middle: great arched window, entrance, clock gable, dome
    R_, YS = 5.6, 7.6; n = [16, 8, 6][lod]; AR = [(R_ * cos(pi * k / n), YS + R_ * sin(pi * k / n)) for k in range(n + 1)]; b.poly([(x, y, 1.24) for x, y in [(-R_, 4.9), (R_, 4.9)] + AR], 'METAL', (.24, .20, .13), 130)
    if lod < 2:
        for k in range(n): a, c = pi * k / n, pi * (k + 1) / n; o = R_ + .75; ext(b, [(R_ * cos(a), YS + R_ * sin(a)), (o * cos(a), YS + o * sin(a)), (o * cos(c), YS + o * sin(c)), (R_ * cos(c), YS + R_ * sin(c))], 1.15, 1.62, 'CONCRETE', stn)
        [b.box((s * (R_ + .375), 6.25, 1.4), (.375, 1.36, .22), 'CONCRETE', stn) for s in (-1, 1)]
        for x in (-4.2, -2.8, -1.4, 0, 1.4, 2.8, 4.2): t = YS + sqrt(R_ ** 2 - x * x); b.box((x, (4.9 + t) / 2, 1.30), (.06, (t - 4.9) / 2, .06), 'METAL', (.07, .09, .08))
        for y in (6.3, 7.6, 9.2, 10.8): w = R_ if y <= YS else sqrt(R_ ** 2 - (y - YS) ** 2); b.box((0, y, 1.30), (w, .05, .05), 'METAL', (.07, .09, .08))
        for s in (-1, 1):
            for x in (8.0, 11.0): archwin(b, s * x, 1.4, 1.2, 1.6, 1.75, lod, 16); archwin(b, s * x, 5.6, 1.2, 1.5, 1.9, lod, 18); pane(b, s * x, 11.2, 1.22, 1.4, 2.2, 'f', 19)
            for x in (6.75, 12.55): b.box((s * x, 8.3, 1.32), (.42, 7.4, .20), 'CONCRETE', stn, skip='bud')
        # canopy and doors
        b.box((0, 4.35, 3.1), (7.2, .22, 2.1), 'METAL', (.10, .14, .13)); b.box((0, 4.11, 3.1), (6.9, .02, 1.9), 'EMISSIVE', (1, .86, .62), 14); [b.cyl((x, -.3, 4.8), (x, 4.15, 4.8), .14, .11, 12 if L0 else 6, 'METAL', (.10, .14, .13)) for x in (-6.8, -2.4, 2.4, 6.8)]
        for x in (-4.5, -1.5, 1.5, 4.5): panel(b, x, 1.75, 1.36, 2.5, 3.5, 'METAL', (.24, .20, .13), 120); [b.box((x + q, 1.75, 1.41), (.05, 1.75, .05), 'METAL', (.10, .08, .05)) for q in (-1.25, 0, 1.25)]; b.box((x, 2.75, 1.41), (1.25, .05, .05), 'METAL', (.10, .08, .05))
        b.box((0, 4.35, 5.24), (3.2, .34, .05), 'METAL', (.05, .07, .065)); L0 and text(b, '中央駅', 0, 4.35, 5.31, .46, 'EMISSIVE', (1, .82, .5), 70)
        [b.box((0, -.08 * (k + 1) - .02, 4.4 + .4 * k), (8.0, .08, 1.2), 'CONCRETE', (.50, .49, .46), skip='b') for k in range(3)]
    b.poly([(-7.2, 16.2, 1.5), (7.2, 16.2, 1.5), (7.2, 18.6, 1.5), (4.2, 20.6, 1.5), (0, 21.6, 1.5), (-4.2, 20.6, 1.5), (-7.2, 18.6, 1.5)], 'SIDING', bk, 5); ext(b, [(7.2, 16.2), (7.2, 18.6), (4.2, 20.6), (0, 21.6), (-4.2, 20.6), (-7.2, 18.6), (-7.2, 16.2)], -2.4, 1.48, 'CONCRETE', stn, 0, lod < 2); clock(b, 0, 18.45, 1.5, 1.75, lod)
    if lod < 2: T = [(7.45, 18.5), (4.3, 20.65), (0, 21.7), (-4.3, 20.65), (-7.45, 18.5)]; [beam(b, (*p, 1.55), (*q, 1.55), .5, .30, 'CONCRETE', stn) for p, q in zip(T, T[1:])]
    n = [28, 14, 8][lod]; lathe(b, 0, -8.5, [(6.4, 19.1), (6.4, 21.6)], n, 'SIDING', bk, 5, True); lathe(b, 0, -8.5, [(6.9, 21.6), (6.9, 22.2)] , n, 'CONCRETE', stn); dome = [(6.5 * cos(pi / 2 * k / 7), 22.2 + 7.2 * sin(pi / 2 * k / 7)) for k in range(7)]; lathe(b, 0, -8.5, dome if lod == 0 else dome[::2] + [dome[-1]] if lod == 1 else [dome[0], dome[3], dome[-1]], n, 'METAL', cu); lathe(b, 0, -8.5, [(6.4, 22.2), (6.9, 22.2)], n, 'CONCRETE', stn)
    lathe(b, 0, -8.5, [(1.46, 29.2), (1.35, 31.2), (1.7, 31.3), (1.2, 32.2), (.30, 33.0), (.18, 35.2), (0, 36.6)] if lod < 2 else [(1.5, 29.2), (1.5, 31.4), (0, 36.0)], [12, 8, 5][lod], 'METAL', cu, 0, lod == 0)
    if lod < 2:
        k = 14 if L0 else 7
        for i in range(k): a = 2 * pi * i / k; b.box((6.43 * sin(a), 20.35, -8.5 + 6.43 * cos(a)), (.45, .80, .05), 'METAL', (.30, .24, .14), 120, a)
        if L0: [beam(b, (p[0] * 1.012 * sin(a), p[1], -8.5 + p[0] * 1.012 * cos(a)), (q[0] * 1.012 * sin(a), q[1], -8.5 + q[0] * 1.012 * cos(a)), .16, .12, 'METAL', tuple(v * .8 for v in cu), 0, False) for a in [2 * pi * (i + .5) / 14 for i in range(14)] for p, q in zip(dome, dome[1:])]; [b.box((1.42 * sin(a), 30.2, -8.5 + 1.42 * cos(a)), (.20, .6, .04), 'EMISSIVE', WARM, 40, a) for a in [2 * pi * i / 8 for i in range(8)]]
    m.add(b, (31, GROUND, 0), pi / 2)
    # platform hall: x from -13.6 to 14.4, vault 14 m high
    HZ, XC, HW = 45, .4, 14.0; g = (.17, .25, .23); n = [14, 8, 6][lod]; V_ = [(XC + HW * cos(pi * k / n), 5.2 + 8.8 * sin(pi * k / n)) for k in range(n + 1)]
    for s in (-1, 1): platform(m, s, -HZ, HZ, 12.6, lod)
    for x, s in ((-13.6, -1), (14.4, 1)): m.box((x, 1.35, 0), (.25, 3.85, HZ), 'SIDING', bk, 5); m.box((x, 5.25, 0), (.34, .18, HZ + .1), 'CONCRETE', stn)
    for k, (a, c) in enumerate(zip(V_, V_[1:])):
        if n / 2 - 1.01 < k < n / 2 + .01 and lod < 2: continue # open louvre along the crown
        for o, mat, col, par in ((0, 'GLASS', (1, 1, 1), 0), (-.10, 'METAL', (.36, .36, .33), 24)) if lod < 2 else ((0, 'GLASS', (1, 1, 1), 0),): f = lambda p: (XC + (p[0] - XC) * (1 + o / 14), p[1] + o); p, q = f(a), f(c); w = [(*p, HZ), (*p, -HZ), (*q, -HZ), (*q, HZ)]; m.poly(w if o == 0 else w[::-1], mat, col, par, None, True)
    k = [13, 7, 2][lod]
    for j in range(k):
        z = -HZ + .15 + (2 * HZ - .3) * j / (k - 1)
        for a, c in zip(V_, V_[1:]) if lod < 2 else (): beam(m, (*a, z), (*c, z), .22, .42, 'METAL', g, 0, False)
        if L0: IN = [(XC + (p[0] - XC) * .88, 5.2 + (p[1] - 5.2) * .84) for p in V_]; [beam(m, (*a, z), (*c, z), .12, .14, 'METAL', g, 0, False) for a, c in zip(IN, IN[1:])]; [beam(m, (*(IN[i] if i & 1 else V_[i]), z), (*(V_[i + 1] if i & 1 else IN[i + 1]), z), .07, .07, 'METAL', g, 0, False) for i in range(n)]
    lod < 2 and [m.box((p[0], p[1], 0), (.07, .09, HZ), 'METAL', g, skip='fb') for p in V_]
    for e in (-1, 1): # glazed ends above the trains
        z = e * (HZ - .05); Y0 = 6.9; W2 = HW * sqrt(1 - ((Y0 - 5.2) / 8.8) ** 2); P = [(XC - W2, Y0), (XC + W2, Y0)] + [(XC + W2 * cos(pi * k / 10), Y0 + 7.0 * sin(pi * k / 10)) for k in range(1, 10)]; m.poly([(x, y, z) for x, y in (P if e > 0 else P[::-1])], 'METAL', (.12, .12, .10), 60); m.box((XC, Y0, z), (W2, .22, .16), 'METAL', g)
        if lod < 2: [m.box((XC + x, (Y0 + 5.2 + 8.6 * sqrt(1 - (x / HW) ** 2)) / 2, z + e * .06), (.06, (5.2 + 8.6 * sqrt(1 - (x / HW) ** 2) - Y0) / 2, .06), 'METAL', g) for x in (-10, -7.5, -5, -2.5, 0, 2.5, 5, 7.5, 10)]; clock(m, XC, 10.2, z + e * .1, 1.2, lod, e)
    for s in (-1, 1):
        for z in ((-36, -24, -12, 0, 12, 24, 36) if lod < 2 else ()):
            m.cyl((s * 8.2, PLAT, z), (s * 8.2, PLAT + 3.6, z), .10, .08, 10 if L0 else 5, 'METAL', g); [(m.cyl((s * 8.2 + q * .8, PLAT + 3.42, z), (s * 8.2 + q * .8, PLAT + 3.78, z), .13, .17, 10 if L0 else 5, 'EMISSIVE', WARM, 60), m.box((s * 8.2 + q * .4, PLAT + 3.36, z), (.42, .035, .035), 'METAL', g)) for q in (-1, 1)]
        for z in ((-30, -18, -6, 6, 18, 30) if L0 else ()): bench(m, s * 9.4, PLAT, z, -s * pi / 2, lod, wood=True)
        for z in ((-18, 18) if lod < 2 else ()): nameboard(m, s * 8.2, PLAT + 2.3, z + 6, 'l' if s > 0 else 'r', '中央', 'CHUO CENTRAL', lod, 2.4, .7, 60); [m.box((s * 8.2, PLAT + 1.3, z + 6 + q), (.05, 1.3, .05), 'METAL', g) for q in (-1.24, 1.24)]
        lod == 0 and (vend(m, s * 11.9, PLAT, 1.5, -s * pi / 2, 0), vend(m, s * 11.9, PLAT, 2.6, -s * pi / 2, 1))
    lod < 2 and [m.box((x, 11.9, 0), (.10, .05, HZ - 1), 'EMISSIVE', (1, .90, .72), 46, skip='fb') for x in (-5.5, 6.3)]; return m
def platform_piece(lod): m = M(); platform(m, 1, -5, 5, 8.6, lod, ends=lod < 2); return m
def roof_piece(lod): m = M(); canopy(m, 1, -5, 5, lod); return m
def bridge_piece(lod): m = M(); footbridge(m, 0, lod); return m
def name_piece(lod): # free-standing station sign, both faces, y = 0 the platform
    m = M(); nameboard(m, 0, 1.45, .038, 'f', '東雲台', 'SHINONOMEDAI', lod, glow=50); nameboard(m, 0, 1.45, -.038, 'b', '東雲台', 'SHINONOMEDAI', lod, glow=50); [m.box((q * 1.20, .95, 0), (.045, .95, .06), 'METAL', (.38, .40, .41)) for q in (-1, 1)]; m.box((0, 1.90, 0), (1.25, .04, .10), 'METAL', (.38, .40, .41)); return m
def bench_piece(lod): m = M(); bench(m, -1.15, 0, 0, 0, lod); vend(m, .75, 0, .1, 0, 0); vend(m, 1.80, 0, .1, 0, 1); m.box((2.62, .42, .02), (.19, .42, .19), 'METAL', (.45, .47, .47)); lod == 0 and [m.cyl((2.62 + q, .845, .02), (2.62 + q, .855, .02), .055, .055, 10, 'METAL', BLACK) for q in (-.09, .09)]; return m
def station(name, f, hx, hz, h, tags, boxes, lights=(), far=(200, 800, 5000)): model(name, f, 'station', hx, hz, h, centre=True, tags=tags, boxes=boxes, lights=lights, far=list(far))
WL = (13, 9.5, 5.5)
station('rlseastation', seastation, 12.4, 14, 5.2, 'halt,sea,small,right', [(8.0, 0, 4.4, 14, -2.5, .95), (10.1, 0, 1.7, 3.3, .95, 4.6)], [(7.9, 3.5, .42, 14, 9, 4.5, 9, .15), (9.2, 4.4, -9.5, *WL, 10, .2), (9.2, 4.4, 11.6, *WL, 10, .2)])
station('rlwoodstation', woodstation, 13.2, 16, 5.8, 'halt,country,wood,small,right', [(8.4, 0, 4.8, 16, -2.5, .9), (10.3, -2.5, 2.3, 4.2, .9, 5.5)], [(6.8, 3.2, -2.5, 12, 6.8, 2.8, 9, .15)])
station('rlsuburb', suburb, 20.3, 32, 9.5, 'suburb,commuter,footbridge', [(6.3, 0, 2.7, 32, -2.5, .95), (-6.3, 0, 2.7, 32, -2.5, .95), (13.3, -1, 4.1, 8, -2.5, 4.7), (0, 14.6, 7.9, 1.4, 6.4, 9.4)], [(18.6, 2.3, -1, 15, 13, 10, 13, .8), (6.5, 3.6, -8, 13, 12, 10, 15, .8), (-6.5, 3.6, -8, 13, 12, 10, 15, .8), (6.7, 9, 14.6, 11, 10, 8, 9, .5)])
EP = [(s * 7.4, -57 + 19 * k, .85, .85, -11.5, -2.3) for k in range(7) for s in (-1, 1)]; ES = [(s * 11.65, e * 38.5, 1.3, 5.5, -11.5, -5) for s in (-1, 1) for e in (-1, 1)] + [(s * 11.5, s * 6, 1.2, 1.3, -11.5, 5.7) for s in (-1, 1)]
station('rlelevated', elevated, 13.0, 60, 9.0, 'city,elevated,neon', [(0, 0, 10.3, 60, SEAT, .95)] + EP + ES, [(6.5, 6.5, -30, 13, 14, 16, 22, 1.2), (-6.5, 6.5, 30, 13, 14, 16, 22, 1.2), (4.6, -2.8, 9.5, 12, 13, 15, 18, .6), (-4.6, -2.8, -9.5, 12, 13, 15, 18, .6)], (320, 1200, 7000))
station('rlgrand', grand, 36.3, 46.5, 36, 'city,central,brick,landmark', [(23, 0, 8.2, 46, -2.5, 16), (8.1, 0, 4.5, 45, -2.5, .95), (-8.1, 0, 4.5, 45, -2.5, .95), (-13.6, 0, .3, 45, -2.5, 5.3), (34.0, 0, 2.2, 7.2, 3.5, 4.1), (22.5, 0, 6.5, 6.5, 16, 32)], [(34.2, 3.2, 0, 22, 16, 9, 16, 1), (36, .4, 26, 20, 12, 6, 17, .5), (36, .4, -26, 20, 12, 6, 17, .5), (0, 10.5, 0, 24, 19, 13, 34, 2)], (420, 1500, 9000))
station('rlplatform', platform_piece, 8.6, 5, .97, 'piece,platform,right', [(6.1, 0, 2.5, 5, -2.5, .95)], (), (90, 400, 3000)); station('rlplatroof', roof_piece, 9.0, 5, 4.4, 'piece,roof,right', [(6.5, 2.5, .1, .1, .95, 4), (6.5, -2.5, .1, .1, .95, 4)], [(6.5, 3.6, 0, 11, 10, 8.5, 11, .8)], (90, 400, 3000)); station('rlfootbridge', bridge_piece, 7.75, 12.8, 9.5, 'piece,footbridge,double', [(0, 0, 7.7, 1.4, 6.4, 9.4), (6.4, 7, 1.1, 5.7, .95, 4), (-6.4, 7, 1.1, 5.7, .95, 4)], [(5, 8.9, 0, 10, 9, 7, 9, .5), (-5, 8.9, 0, 10, 9, 7, 9, .5)])
prop('rlstname', name_piece, 1.25, .1, 1.95, 'station,sign', [(0, 0, 1.25, .08, 0, 1.9)], breaks=9); prop('rlbench', bench_piece, 2.85, .5, 1.9, 'station,bench,vending', [(-1.15, 0, 1.05, .3, 0, .8), (1.4, .1, 1.1, .4, 0, 1.85)], lights=[(1.3, 1.2, .9, 6, 7, 8, 5, .4)])
done()
