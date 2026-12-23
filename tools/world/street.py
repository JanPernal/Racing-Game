# Pack `street`: road equipment, street clutter and everyday vehicles. All models centre=True (origin at ground level).
# Pieces that are laid in rows (median, noise wall, guard-rail, fence) run along x, their road side faces +z.
#
# TRAFFIC LIGHTS. The housings carry dark lenses; the engine puts stlred / stlamber / stlgreen in front of the one that is lit.
# Those lamp models are discs of 0.30 m, centred on their origin, facing +z. Offsets (x, y, z) in the space of the housing's model:
#   stsignal  green (3.98, 5.45, 0.20)   amber (4.40, 5.45, 0.20)   red (4.82, 5.45, 0.20)    scale 1
#   stpedsig  green (0.00, 2.58, 0.20)   red   (0.00, 2.92, 0.20)                              scale 0.8
# stsignal: the origin is the foot of the mast, the arm reaches 5 m along +x (over the road when the mast stands on the left and +z faces the driver).
# UTILITY POLE stpole, where wires meet the insulators (x, y, z):
#   high voltage (-0.80, 11.42, 0) (0.00, 11.42, 0) (0.80, 11.42, 0)   low voltage (-0.60, 9.92, 0) (0.00, 9.92, 0) (0.60, 9.92, 0)   telephone (0.24, 6.90, 0) (0.24, 6.55, 0)
#   The wires run along z.
# TOLL HALL sttoll: lane centres x = -13.5, -8.1, -2.7, 2.7, 8.1, 13.5 (each 3.6 m wide, traffic along z). Its own arms stand upright (open);
#   a closed arm is stetcarm, origin at the hinge post: put it at (lane centre - 2.05, 0.22, -3.2), it reaches 3.4 m along +x.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
pi, sin, cos = math.pi, math.sin, math.cos
W1 = (.82, .82, .80); BLK = (.02, .02, .022); GREY = (.42, .43, .44); DK = (.075, .08, .085); RED = (.62, .02, .02); BLUE = (.010, .085, .42); YEL = (.85, .52, .02); GRN = (.0, .19, .09)
SG = 5 # reflective sheeting: a faint glow at night
def rep(v, *a): return tuple(a[0] for _ in range(v))
def pl(P, x): # piecewise linear through [(x, y)...] in any order
    P = sorted(P)
    if x <= P[0][0]: return P[0][1]
    for (a, b), (c, d) in zip(P, P[1:]):
        if x <= c: return b + (d - b) * (x - a) / (c - a) if c > a else d
    return P[-1][1]
def nrm(a, b, c): return (b - a).cross(c - a)
# ------------------------------------------------------------ flat shapes, lettering
def flat(m, pts, z, mat='METAL', col=W1, par=SG, back=False): # polygon in the plane z, seen from +z (back: from -z)
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])); p = [(x, y, z) for x, y in pts]
    m.poly(p if (a > 0) != back else p[::-1], mat, col, par)
def band(m, out, inn, z, mat, col, par=SG): # frame between two outlines with the same number of points (counter-clockwise)
    n = len(out)
    for k in range(n): j = (k + 1) % n; m.poly([(*out[k], z), (*out[j], z), (*inn[j], z), (*inn[k], z)], mat, col, par)
def circle(cx, cy, r, n, a0=0): return [(cx + r * cos(a0 + 2 * pi * k / n), cy + r * sin(a0 + 2 * pi * k / n)) for k in range(n)]
def rrect(cx, cy, w, h, r, n=3): return [(cx + sx * (w - r) + r * cos(a), cy + sy * (h - r) + r * sin(a)) for sx, sy, a0 in ((1, -1, -pi / 2), (1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi)) for a in [a0 + pi / 2 * k / n for k in range(n + 1)]] if n else [(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx - w, cy + h)]
def sheet(m, pts, z, col, par=SG, t=.012, mat='METAL', back=True): # a sign plate: face, edge, grey back
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])); pts = pts if a > 0 else pts[::-1]; flat(m, pts, z, mat, col, par)
    if back:
        flat(m, pts, z - t, 'METAL', GREY, 0, True)
        for p, q in zip(pts, pts[1:] + pts[:1]): m.poly([(*p, z - t), (*q, z - t), (*q, z), (*p, z)], 'METAL', GREY)
FONT = {}
def text(m, s, cx, cy, z, w, h, col=W1, mat='METAL', par=SG, bold=None, back=False): # lettering as geometry, fitted into w x h
    if s not in FONT:
        d = os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles', 'fonts'); f = 'Inter.woff2' if s.isascii() else 'Noto Sans CJK Regular.woff2'
        if f not in FONT: FONT[f] = bpy.data.fonts.load(os.path.join(d, f))
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.font = FONT[f]; cu.resolution_u = 2 if s.isascii() and len(s) < 6 else 1; cu.offset = bold if bold is not None else .018 if s.isascii() else .007; o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
        vs = [(v.co.x, v.co.y) for v in me.vertices]; FONT[s] = (vs, [tuple(t.vertices) for t in me.loop_triangles]); bpy.data.objects.remove(o)
    vs, fs = FONT[s]; x0, x1, y0, y1 = min(v[0] for v in vs), max(v[0] for v in vs), min(v[1] for v in vs), max(v[1] for v in vs); k = min(w / (x1 - x0), h / (y1 - y0)); g = -1 if back else 1
    P = [V(cx + g * (x - (x0 + x1) / 2) * k, cy + (y - (y0 + y1) / 2) * k, z) for x, y in vs]; F = []
    for a, b, c in fs: n = nrm(P[a], P[b], P[c]).z * g; F.append((a, b, c) if n > 0 else (a, c, b))
    m.mesh(P, F, mat, col, par, False)
def words(m, lod, s, cx, cy, z, w, h, col=W1, par=SG): # lettering that becomes a pale bar in the far model
    if lod == 0: text(m, s, cx, cy, z, w, h, col, par=par)
    else: flat(m, rrect(cx, cy, w * .46, h * .30, 0, 0), z, col=tuple(c * .8 for c in col), par=par)
def stroke(pts, w, head=0): # outline of a thick line, with an arrow head at its end
    P = [Vector((x, y)) for x, y in pts]; L, R = [], []; e = (P[-1] - P[-2]).normalized()
    if head: P[-1] = P[-1] - e * head
    for k, p in enumerate(P): d = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized(); n = Vector((-d.y, d.x)); L.append(p + n * w); R.append(p - n * w)
    n = Vector((-e.y, e.x)); return [tuple(p) for p in R] + ([tuple(P[-1] - n * head * .85), tuple(P[-1] + e * head), tuple(P[-1] + n * head * .85)] if head else []) + [tuple(p) for p in L[::-1]]
def pic(m, kind, i, cx, cy, z, w, h, par=14, uv=None, back=False): # a picture of the sign atlas, half sizes w, h
    s = -1 if back else 1; m.poly([(cx - s * w, cy - h, z), (cx + s * w, cy - h, z), (cx + s * w, cy + h, z), (cx - s * w, cy + h, z)], 'SIGN', (1, 1, 1), par, uv or sign_uv(kind, i))
# ------------------------------------------------------------ solid shapes
def rev(m, prof, n, c=(0, 0, 0), mat='METAL', col=W1, par=0, smooth=True): # turned part around y: prof = [(r, y)...] from the bottom outside to the top; r = 0 closes it
    P = [V(c[0] + r * cos(2 * pi * k / n), c[1] + y, c[2] - r * sin(2 * pi * k / n)) for r, y in prof for k in range(n)]; F = []
    for i in range(len(prof) - 1):
        for k in range(n):
            j = (k + 1) % n; q = [i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k]
            if prof[i][0] < 1e-6: q = [i * n, (i + 1) * n + j, (i + 1) * n + k]
            elif prof[i + 1][0] < 1e-6: q = [i * n + k, i * n + j, (i + 1) * n]
            F.append(q)
    m.mesh(P, F, mat, col, par, smooth)
def blob(m, c, h, mat, col, par=0, n=10, k=5, e=1.0): # ellipsoid, e < 1 makes it boxier
    f = lambda v: math.copysign(abs(v) ** e, v); P = []; F = []
    for i in range(k + 1):
        t = -pi / 2 + pi * i / k
        for j in range(n): a = 2 * pi * j / n; P.append(V(c[0] + h[0] * f(cos(t)) * f(cos(a)), c[1] + h[1] * f(sin(t)), c[2] - h[2] * f(cos(t)) * f(sin(a))))
    for i in range(k):
        for j in range(n):
            q = [i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j]; F.append(q if 0 < i < k - 1 else [q[0], q[2], q[3]] if i == 0 else [q[0], q[1], q[2]])
    m.mesh(P, F, mat, col, par, True)
def ring(m, c, R, r, n, k, mat, col, par=0, axis='y', arc=(0, 1)): # torus or a part of it
    P = []; F = []; full = arc == (0, 1); N = n if full else n + 1
    for i in range(N):
        a = 2 * pi * (arc[0] + (arc[1] - arc[0]) * i / n)
        for j in range(k):
            b = 2 * pi * j / k; q = R + r * cos(b); h = r * sin(b); x, y, z = q * cos(a), h, -q * sin(a)
            P.append(V(c[0] + x, c[1] + y, c[2] + z) if axis == 'y' else V(c[0] + h, c[1] + x, c[2] - z) if axis == 'x' else V(c[0] + x, c[1] - z, c[2] + h))
    for i in range(n):
        for j in range(k): F.append([i * k + j, (i + 1) % N * k + j, (i + 1) % N * k + (j + 1) % k, i * k + (j + 1) % k])
    m.mesh(P, F, mat, col, par, True)
def sweep(m, sec, x0, x1, mat, col, par=0, smooth=False, caps=True): # section [(z, y)...] pulled along x; closed, counter-clockwise seen from +x (z to the left)
    n = len(sec); a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(sec, sec[1:] + sec[:1])); sec = sec if a < 0 else sec[::-1]
    m.mesh([(x, y, z) for x in (x0, x1) for z, y in sec], [(k, (k + 1) % n, n + (k + 1) % n, n + k)[::-1] for k in range(n)], mat, col, par, smooth)
    if caps: m.poly([(x1, y, z) for z, y in sec], mat, col, par); m.poly([(x0, y, z) for z, y in sec[::-1]], mat, col, par)
def tb(m, pts, r, n, mat='METAL', col=W1, par=0): m.tube([V(*p) for p in pts], r, n, mat, col, par)
def leaves(m, c, h, n, size, col, r, dome=False, core=True): # clipped shrub: a dark core with leaf cards on its skin
    if n < 10: blob(m, c, tuple(x * .98 for x in h), 'LEAF', tuple(x * .84 for x in col), 0, 5, 3); return
    if core: blob(m, c, tuple(x * .80 for x in h), 'LEAF', tuple(x * .55 for x in col), 0, 6, 3)
    for k in range(n):
        y = 1 - 2 * (k + .5) / n if not dome else 1 - 1.15 * (k + .5) / n; a = k * 2.39996 + r.uniform(-.2, .2); q = math.sqrt(max(0, 1 - y * y)); o = V(cos(a) * q, y, sin(a) * q); p = V(c[0] + o.x * h[0], c[1] + o.y * h[1], c[2] + o.z * h[2]) * 1
        u = o.cross(V(r.uniform(-1, 1), 1.2, r.uniform(-1, 1))).normalized(); w = o.cross(u).normalized(); t = r.uniform(-.55, .55); u = (u + o * t).normalized(); s = size * r.uniform(.75, 1.25); g = r.uniform(.72, 1.1) * (.72 + .28 * o.y); u0 = k * 3
        q = [p - u * s - w * s, p + u * s - w * s, p + u * s + w * s, p - u * s + w * s]; q = q if nrm(q[0], q[1], q[2]).dot(o) > 0 else q[::-1]; m.poly(q, 'LEAF', tuple(x * g for x in col), 3, [(u0, 0), (u0 + 3, 0), (u0 + 3, 3), (u0, 3)])
def flowers(m, c, h, n, col, r, s=.022):
    for k in range(n): a, t = r.uniform(0, 6.28), r.uniform(.15, 1.2); p = V(c[0] + h[0] * sin(t) * cos(a), c[1] + h[1] * cos(t), c[2] + h[2] * sin(t) * sin(a)); m.poly([p + V(-s, 0, s), p + V(s, .005, s), p + V(s, 0, -s), p + V(-s, .005, -s)], 'METAL', col)
PINE = (.27, .40, .20); BUSH = (.34, .48, .20)
# ============================================================ C) vehicles
# A body is a shell of rounded outlines (plan view) stacked from the sill to the shoulder; bonnet, boot and roof are pulled across it, and the cabin is a second shell on top.
# Points on a shell are named by a tag: ('f', u) front, ('c', a) front corner, ('s', z) side, ('k', a) rear corner, ('r', u) rear.
class Shell:
    def __init__(s, front, rear, side, cf, cr, bf=.05, br=.04, bow=0, wheels=(), flare=0, r=.3): s.front, s.rear, s.side, s.cf, s.cr, s.bf, s.br, s.bow, s.wheels, s.flare, s.r = front, rear, side, cf, cr, bf, br, bow, wheels, flare, r; s.y0 = min(p[0] for p in side); s.y1 = max(p[0] for p in side)
    def at(s, q, y, sd=1, inset=0, dy=None):
        k, a = q; w = pl(s.side, y) - inset; F = pl(s.front, y) - inset; R = pl(s.rear, y) + inset
        if k == 'f': x, z = (w - s.cf[0]) * a, F - s.bf * a * a
        elif k == 'c': t = a * pi / 2; x, z = w - s.cf[0] * (1 - sin(t)), F - s.bf - s.cf[1] * (1 - cos(t))
        elif k == 'r': x, z = (w - s.cr[0]) * a, R + s.br * a * a
        elif k == 'k': t = a * pi / 2; x, z = w - s.cr[0] * (1 - sin(t)), R + s.br + s.cr[1] * (1 - cos(t))
        else:
            z = a if not isinstance(a, tuple) else a[0] + (a[1] - a[0]) * (y - s.y0) / (s.y1 - s.y0); x = w; z = max(R + s.br + s.cr[1], min(F - s.bf - s.cf[1], z))
            for c in s.wheels: x += s.flare * max(0, 1 - ((z - c) / (s.r + .24)) ** 2) * max(0, min(1, (s.r * 2 + .30 - y) / .22))
        L = max(abs(F), abs(R)); x *= 1 - s.bow * abs(z / L) ** 3; return V(sd * x, y if dy is None else dy, z)
    def tag(s, p, y, rear=False): # p: 0..1 front, 1..2 round the corner, from 2 on metres along the side
        p = abs(p)
        if p <= 1: return ('r' if rear else 'f', p)
        if p <= 2: return ('k' if rear else 'c', p - 1)
        return ('s', pl(s.rear, y) + s.br + s.cr[1] + p - 2) if rear else ('s', pl(s.front, y) - s.bf - s.cf[1] - p + 2)
def grid(m, G, cell): # G[column][row] of points; cell(column, row) -> (mat, col, par) or None
    by = {}; idx = {}; P = []
    for i in range(len(G) - 1):
        for j in range(len(G[0]) - 1):
            c = cell(i, j)
            if c: by.setdefault(c, []).append((i, j))
    for c, L in by.items():
        P, F, ix = [], [], {}
        def vi(i, j):
            if (i, j) not in ix: ix[(i, j)] = len(P); P.append(G[i][j])
            return ix[(i, j)]
        for i, j in L:
            f = [vi(i, j), vi(i + 1, j), vi(i + 1, j + 1), vi(i, j + 1)]; g = []
            for a in f:
                if not any((P[a] - P[b]).length < 1e-5 for b in g): g.append(a)
            if len(g) > 2: F.append(g)
        m.mesh(P, F, *c, True)
def patch(m, fn, q, mat, col=W1, par=0, off=.010, n=(4, 2), skirt=True, both=True, bulge=0):
    """A part lying on a body: fn(p, y, sd) gives points of the body, q = ((p, y) x 4) its corners counter-clockwise from the lower inner one."""
    for sd in ((1, -1) if both else (1,)):
        nu, nv = n; G = []
        for i in range(nu + 1):
            u = i / nu; col_ = []
            for j in range(nv + 1):
                v = j / nv; f = lambda k: (q[0][k] * (1 - u) + q[1][k] * u) * (1 - v) + (q[3][k] * (1 - u) + q[2][k] * u) * v; p, y = f(0), f(1); a = fn(p, y, sd); e = .012; du = fn(p + e, y, sd) - fn(p - e, y, sd); dv = fn(p, y + e, sd) - fn(p, y - e, sd); N = du.cross(dv)
                if N.length < 1e-9: N = V(sd, 0, 0)
                N.normalize(); o = V(a.x, 0, a.z * .5); N = N if N.dot(o) > 0 else -N; col_.append((a, N, off + bulge * 4 * min(u * (1 - u), .25) * 4 * v * (1 - v)))
            G.append(col_)
        T = [[a + N * o for a, N, o in c] for c in G]; ok = nrm(T[0][0], T[-1][0], T[-1][-1]).dot(G[nu // 2][nv // 2][1]) > 0; T = T if ok else T[::-1]; G = G if ok else G[::-1]
        grid(m, T, lambda i, j: (mat, col, par))
        if skirt:
            B = [[a - N * .012 for a, N, o in c] for c in G]; E = [(i, 0) for i in range(nu + 1)] + [(nu, j) for j in range(1, nv + 1)] + [(i, nv) for i in range(nu - 1, -1, -1)] + [(0, j) for j in range(nv - 1, -1, -1)]
            m.mesh([V(*T[i][j]) * 1 for i, j in E] + [B[i][j] for i, j in E], [(k, len(E) + k, len(E) + k + 1, k + 1) for k in range(len(E) - 1)], mat, col, par, False)
def wheel(m, x, z, r, w, lod, style=0): # x: outer side of the tyre (its sign tells the side of the car)
    s = 1 if x > 0 else -1; X = abs(x); n = [22, 9, 6][lod]
    def lathe(prof, mat, par, smooth=True):
        P = [V(s * a, r + b * cos(2 * pi * k / n), z + b * sin(2 * pi * k / n)) for a, b in prof for k in range(n)]; F = []
        for i in range(len(prof) - 1):
            for k in range(n): j = (k + 1) % n; f = [i * n + k, (i + 1) * n + k, (i + 1) * n + j, i * n + j]; f = [f[0], f[1], f[3]] if prof[i + 1][1] < 1e-6 else f; F.append(f[::-1] if s > 0 else f)
        m.mesh(P, F, mat, (1, 1, 1), par, smooth)
    if lod == 2: m.poly([(s * (X + .012), r + r * cos(2 * pi * k / 5 + .3), z + r * sin(2 * pi * k / 5 + .3)) for k in range(5)][:: -1 if s > 0 else 1], 'RUBBER', (1, 1, 1), 1); return
    if lod == 1: lathe([(X - w, r), (X - .01, r), (X, r * .68)], 'RUBBER', 1); m.poly([(s * X, r + r * .68 * cos(2 * pi * k / n), z + r * .68 * sin(2 * pi * k / n)) for k in range(n)][:: -1 if s > 0 else 1], 'RIM' , (1, 1, 1), 2 if style != 1 else 1); return
    lathe([(X - w, r * .90), (X - w + .015, r * .985), (X - .03, r), (X - .008, r * .955), (X, r * .84), (X - .010, r * .70)], 'RUBBER', 1); R = r * .705
    if style == 3: # steel wheel of a lorry or bus: deep dish and nuts
        lathe([(X - .012, R), (X - .03, R * .94), (X - .075, R * .80), (X - .08, R * .5), (X - .03, R * .42), (X - .02, 0)], 'RIM', 2)
        for k in range(8): a = 2 * pi * k / 8; p = V(s * (X - .080), r + R * .64 * cos(a), z + R * .64 * sin(a)); m.cyl(p, p + V(s * .012, 0, 0), R * .10, R * .10, 6, 'RUBBER', par=1)
        return
    if style == 2: # hub cap of a small car
        lathe([(X - .012, R), (X - .006, R * .93), (X + .002, R * .55), (X + .004, 0)], 'RIM', 2)
        for k in range(9): a = 2 * pi * k / 9; p = V(s * (X + .001), r + R * .74 * cos(a), z + R * .74 * sin(a)); m.cyl(p - V(s * .01, 0, 0), p + V(s * .003, 0, 0), R * .095, R * .095, 6, 'RUBBER', par=1)
        return
    lathe([(X - .012, R), (X - .012, R * .93), (X - .055, R * .88)], 'RIM', 2); lathe([(X - .055, R * .88), (X - .07, 0)], 'RUBBER', 1); N = 5 if style == 0 else 10
    for k in range(N):
        a = 2 * pi * k / N; e = lambda rr, t, xx: V(s * xx, r + rr * cos(a) - t * sin(a), z + rr * sin(a) + t * cos(a)); w0, w1 = (R * .15, R * .20) if N == 5 else (R * .07, R * .075); q = [e(R * .12, -w0, X - .02), e(R * .95, -w1, X - .014), e(R * .95, w1, X - .014), e(R * .12, w0, X - .02)]; b = [p - V(s * .035, 0, 0) for p in q]
        m.poly(q[::-1] if s > 0 else q, 'RIM', (1, 1, 1), 2)
        for i, j in ((0, 1), (2, 3)): f = [q[i], q[j], b[j], b[i]]; m.poly(f if s > 0 else f[::-1], 'RIM', (1, 1, 1), 1)
    m.cyl((s * (X - .05), r, z), (s * (X - .008), r, z), R * .24, R * .20, 10, 'RIM', par=2)
VP = ('VPAINT', (.96, .96, .96), 0); RB = ('RUBBER', (1, 1, 1), 1); GL = ('GLASS', (1, 1, 1), 0)
class Car:
    """nose, tail: [(y, z)] of the middle of the front and back; side: [(y, half width)]; top: [(z, y)] line of the shoulder, bonnet and boot; cab: the cabin (see saloon)."""
    def __init__(c, lod, nose, tail, side, top, sill, wheels, r, cab, cf=(.30, .34), cr=(.24, .26), bow=.05, flare=.02, crown=.035, edge=.055, paint=None, rim=0, tyre=.20, rows=(0, .10, .38, .70, .76, 1), crease=.012, arch=.055, more=(), bf=.07, br=.05, track=.02):
        c.lod, c.m, c.sill, c.r, c.wheels, c.top = lod, M(), sill, r, wheels, top; m = c.m; Ra = r + arch; ends = [sill, (sill + r + Ra) / 2, r + Ra]; cf = (cf[0], max(.03, min([cf[1]] + [pl(nose, y) - bf - .015 - wheels[0] - Ra for y in ends]))); cr = (cr[0], max(.03, min([cr[1]] + [wheels[-1] - Ra - .015 - pl(tail, y) - br for y in ends]))); c.hw = max(p[1] for p in side)
        c.S = S = Shell(nose, tail, side, cf, cr, bf, br, bow, wheels, flare, r); paint = paint or (lambda part: VP); c.Ra = Ra
        T = lambda z, u=1: pl(top, z) + crown * (1 - u * u); zf, zr = max(p[1] for p in nose), min(p[1] for p in tail); c.T = T; na = [9, 3, 0][lod]
        U = [[0, .36, .70, 1], [0, 1], [1]][lod]; C = [[.34, .67, 1], [1], [1]][lod]; g0, g1 = cab['front'][0][1] + cab.get('bf', .13), cab['rear'][0][1] - cab.get('br', .07); ym = (sill + pl(top, 0)) / 2; e0, e1 = pl(nose, ym) - S.bf - cf[1], pl(tail, ym) + S.br + cr[1]
        st = [('a', w + Ra * cos(pi * k / (na + 1)), w) for w in wheels for k in range(na + 2)] if lod < 2 else []; inner = [z for z in ([e0 * .5 + g0 * .5, g0, (g0 + g1) / 2, g1, *more] if lod == 0 else [g0, g1]) if e1 + .08 < z < e0 - .08 and all(abs(z - w) > Ra + .06 for w in wheels) or lod == 2 and e1 + .1 < z < e0 - .1]
        cols = [('f', u) for u in U] + [('c', a) for a in C] + sorted([('s', z[1], z[2]) for z in st if e1 + .01 < z[1] < e0 - .01] + [('s', z) for z in inner], key=lambda q: -q[1]) + [('k', a) for a in C[::-1]] + [('r', u) for u in U[::-1]]
        def low(q): # lower edge of the panel: the sill or the wheel arch
            if len(q) < 3: return sill
            d = min(1, abs(q[1] - q[2]) / Ra); return max(sill, r + Ra * math.sqrt(1 - d * d)) if d < .999 else sill
        full = [(q, -1) for q in reversed(cols)] + [(q, 1) for q in cols]; full = [p for k, p in enumerate(full) if not (k and full[k - 1][0] == p[0] and p[0] == ('f', 0))]
        if full[0][0][1] != 0: full.append(full[0])
        rows = [rows, (0, .36, 1), (0, .4)][lod]; ed = [(edge * 1.3, 0), (edge * .42, edge * .30), (0, edge)] if lod == 0 else [(edge * .8, 0), (0, edge * .8)]; G = []
        for q, sd in full:
            p = q[:2]; u = p[1] if p[0] in 'fr' else 1; zq = S.at(p, ym).z; yt = T(zq, u); lo = low(q); g = [S.at(p, lo + (yt - ed[0][0] - lo) * t, sd) for t in rows[:-1]] + [S.at(p, yt - a, sd, b) for a, b in ed]; G.append(g)
            if lod == 0 and p[0] == 's': g[3].x -= sd * crease # a line pressed into the doors
        nr = len(rows) - 1; grid(m, G, lambda i, j: paint('low') if j < nr else paint('edge')); c.low = low
        UU = [-u for u in U[::-1] if u] + U; line = []
        for q in cols: # bonnet and boot, pulled across
            if q[0] in 'fr' and q[1] != 1: continue
            p = q[:2]; b = S.at(p, pl(top, S.at(p, ym).z), 1, ed[-1][1]); zq = S.at(p, ym).z; line.append((zq, [S.at((p[0], abs(u)), T(S.at((p[0], abs(u)), ym).z, u), 1 if u >= 0 else -1, ed[-1][1]) if p[0] in 'fr' else V(b.x * u, T(zq, u), b.z) for u in UU]))
        for (za, a), (zb, b) in zip(line, line[1:]):
            if za <= g0 - .02 and zb >= g1 + .02: continue
            grid(m, [[b[k], a[k]] for k in range(len(UU))], lambda i, j: paint('top'))
        # wheels, the dark inside of the arches and the floor
        for w in wheels:
            for s in (-1, 1): wheel(m, s * (S.at(('s', w), r).x - track), w, r, tyre, lod, rim)
            if lod == 2: continue
            A = [(w + Ra * cos(pi * k / (na + 1)), max(sill, r + Ra * sin(pi * k / (na + 1))) if 0 < k <= na else sill) for k in range(na + 2)]
            for s in (-1, 1):
                X = [S.at(('s', z), y, s) for z, y in A]; xi = s * (c.hw - tyre - .09); I = [V(xi, p.y, p.z) for p in X]; F = [[X[k], X[k + 1], I[k + 1], I[k]] for k in range(len(A) - 1)]
                for f in F: f = f if nrm(*f[:3]).dot(V(0, r, w) + V(0, 0, 0) - sum(f, V(0, 0, 0)) / 4 + V(sum(p.x for p in f) / 4, 0, 0)) > 0 else f[::-1]; m.poly(f, *RB)
                f = [V(xi - s * .001, p.y, p.z) for p in I]; m.poly(f if (nrm(f[0], f[1], f[2]).x > 0) == (s > 0) else f[::-1], *RB)
        if lod < 2: m.box((0, sill + .06, (zf + zr) / 2), (c.hw - tyre - .10, .055, (zf - zr) / 2 - .45), *RB, skip='u'); [m.box((0, sill + .02, (a + b) / 2), (h, .015, (a - b) / 2), *RB, skip='u') for a, b, h in [(a, b, c.hw * (1 - bow) - .06) for a, b in zip([pl(nose, sill) - bf - cf[1]] + [w - Ra for w in wheels], [w + Ra for w in wheels] + [pl(tail, sill) + br + cr[1]])] + [(pl(nose, sill) - bf - .10, e0, c.hw - cf[0] - .16), (e1, pl(tail, sill) + br + .10, c.hw - cr[0] - .16)] if a > b + .01]
        # cabin
        k = cab; roof = k['roof']; yb = lambda z, u=1: T(z, u) - .03; y0 = min(p[0] for p in k['side']); c.K = K = Shell([(y, z + k.get('bf', .13)) for y, z in k['front']], [(y, z - k.get('br', .07)) for y, z in k['rear']], k['side'], k.get('cf', (.10, .10)), k.get('cr', (.12, .14)), k.get('bf', .13), k.get('br', .07)); RY = lambda z: pl(roof, z)
        cols = [(('f', u), GL) for u in U]; pil = paint('pillar'); cols[-1] = (cols[-1][0], pil); cols += [(('c', a), pil) for a in (C if lod == 0 else [1])] if lod < 2 else []; W = k['win']
        for j, (a, b) in enumerate(W): cols += [(('s', a), GL), (('s', b), RB if j + 1 < len(W) and a[0] and abs(b[0] - W[j + 1][0][0]) < .16 else pil)]
        if lod == 2: cols = [(('f', 1), pil), (('s', W[0][0]), GL), (('s', W[-1][1]), pil)]
        rw = GL if k.get('rearwin', True) else pil; cols += [(('k', a), pil) for a in (C[::-1] if lod == 0 else [1])] if lod < 2 else []; cols += [(('r', u), rw) for u in U[::-1]]
        full = [(i, -1) for i in range(len(cols) - 1, -1, -1)] + [(i, 1) for i in range(len(cols))]; full = [p for j, p in enumerate(full) if not (j and full[j - 1][0] == p[0] and U[0] == 0)]
        if U[0] != 0: full.append(full[0])
        G = []; hd = k.get('head', .085); hs = [(0, .06), (.06, None), (.5, None), (1, None)] if lod == 0 else [(0, 0), (.5, None), (1, None)] if lod == 1 else [(0, 0), (1, None)]; e = k.get('edge', .05)
        for i, sd in full:
            q = cols[i][0]; u = q[1] if q[0] in 'fr' else 1; zt = K.at(q, K.y1).z; zb = K.at(q, K.y0).z; ya, yt = yb(zb, u), RY(zt) + k.get('crown', .03) * (1 - u * u); g = [K.at(q, max(ya, K.y0) + (yt - (k.get('headf', hd) if q[0] == 'f' else hd) - max(ya, K.y0)) * h, sd) for h, _ in hs]; g[0].y = ya
            G.append(g + ([K.at(q, yt - e * .8, sd), K.at(q, yt - e * .25, sd, e * .35), K.at(q, yt, sd, e)] if lod == 0 else [K.at(q, yt, sd, e * .7)]))
        ng = len(hs) - 1
        def cell(i, j):
            a, b = full[i][0], full[i + 1][0]; t = cols[min(a, b)][1] if a != b else (GL if cols[a][0][0] == 'f' else rw)
            if j >= ng: return paint('roof')
            return RB if t == GL and j == 0 and lod == 0 else t
        grid(m, G, cell); line = []
        for q, _ in cols:
            if q[0] in 'fr' and q[1] != 1: continue
            g = lambda u, qq=q: K.at(((qq[0], abs(u)) if qq[0] in 'fr' else qq), RY(K.at(((qq[0], abs(u)) if qq[0] in 'fr' else qq), K.y1).z), 1 if u >= 0 else -1, e if lod == 0 else e * .7)
            E = g(1); row = []
            for u in UU: p = g(u) if q[0] in 'fr' else V(E.x * u, E.y, E.z); p.y = RY(K.at(((q[0], abs(u)) if q[0] in 'fr' else q), K.y1).z) + k.get('crown', .03) * (1 - u * u); row.append(p)
            line.append(row)
        for a, b in zip(line, line[1:]): grid(m, [[b[k2], a[k2]] for k2 in range(len(UU))], lambda i, j: paint('roof'))
        c.F = lambda p, y, sd: S.at(S.tag(p, y), y, sd if p >= 0 else -sd); c.R = lambda p, y, sd: S.at(S.tag(p, y, True), y, sd if p >= 0 else -sd); c.D = lambda z, y, sd: S.at(('s', z), y, sd)
        c.KF = lambda p, y, sd: K.at(K.tag(p, y), y, sd if p >= 0 else -sd); c.KR = lambda p, y, sd: K.at(K.tag(p, y, True), y, sd if p >= 0 else -sd); c.KD = lambda z, y, sd: K.at(('s', z), y, sd)
    def on(c, fn, p0, p1, y0, y1, mat, col=W1, par=0, off=.010, n=(4, 1), lods=1, both=True, y2=None, y3=None, skirt=True, bulge=0): # y2, y3: heights at p1
        if c.lod > lods: return
        if c.lod: n = (1, 1); skirt = False; off += .006
        else: n = (n[0], max(n[1], min(3, math.ceil((y1 - y0) / .095 - .2))))
        patch(c.m, fn, ((p0, y0), (p1, y0 if y2 is None else y2), (p1, y1 if y3 is None else y3), (p0, y1)), mat, col, par, off, n, skirt, both, bulge if c.lod == 0 else 0)
    def mid(c, fn, p, y0, y1, *a, **k): c.on(fn, -p, p, y0, y1, *a, both=False, **k) # a part across the middle
    def seam(c, zs, y1=None): # door gaps
        for z in zs:
            lo = c.sill + .05
            for w in c.wheels:
                if abs(z - w) < c.Ra: lo = c.r + math.sqrt(c.Ra ** 2 - (z - w) ** 2) + .01
            c.on(c.D, z - .005, z + .005, lo, (y1 or c.T(z)) - .06, *RB, off=.006, n=(1, 4), lods=0, skirt=False)
    def handle(c, zs, y): [c.on(c.D, z - .085, z + .085, y - .013, y + .013, *VP, off=.022, n=(1, 1), lods=0) for z in zs]
    def plate(c, yf, yr, kei=False):
        for fn, y, s in ((c.F, yf, 1), (c.R, yr, -1)):
            if c.lod > 1 or y is None: continue
            p = fn(0, y, 1); z = p.z + s * .022; q = [(-.165 * s, y - .083, z), (.165 * s, y - .083, z), (.165 * s, y + .083, z), (-.165 * s, y + .083, z)]; a, b, d, e = sign_uv(4, 6); h = (a[1] - e[1]) * .25
            if c.lod == 0: c.m.box((0, y, z - s * .018), (.17, .088, .014), *RB); c.m.poly(q, 'SIGN', (1, 1, 1), 2, [(a[0], a[1] - h), (b[0], b[1] - h), (d[0], d[1] + h), (e[0], e[1] + h)])
            else: c.m.poly(q, 'METAL', (.8, .82, .8))
    def mirrors(c, z, y, s=1, col=VP):
        if c.lod > 1: return
        for sd in (-1, 1):
            x = abs(c.K.at(('s', z), max(y, c.K.y0)).x); p = V(sd * (x + .13 * s), y + .02, z)
            if c.lod: c.m.box(p, (.09 * s, .06 * s, .04), *col); continue
            blob(c.m, p, (.105 * s, .070 * s, .058 * s), *col, 8, 4, .62); c.m.box(p + V(-sd * .10 * s, -.045 * s, .0), (.05, .014, .025), *RB); c.m.poly([p + V(a * .085 * s, b * .052 * s, -.060 * s) for a, b in ((1, -1), (-1, -1), (-1, 1), (1, 1))], 'GALV', (1, 1, 1), 1)
    def wipers(c, y=None):
        if c.lod: return
        K = c.K; y0 = K.y0 + .07; y1 = K.y0 + .10
        for a, b in ((-.72, -.02), (.02, .72)): p, q = [K.at(('f', abs(u)), y, 1 if u > 0 else -1) + V(0, .012, .022) for u, y in ((a, y0), (b, y1))]; c.m.cyl(p, q, .008, .006, 4, *RB)
def fin(c, z):
    if c.lod == 0: y = pl(c.K_roof, z) + .025; c.m.mesh([(-.025, y, z + .09), (.025, y, z + .09), (.02, y, z - .09), (-.02, y, z - .09), (0, y + .065, z - .07)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], *RB, False)
def finish(c, cab): c.K_roof = cab['roof']; return c
def lampset(c, p0, p1, y0, y1, y2, y3, inner=True): # modern head lamp: dark glass housing with a bright strip and a projector
    c.on(c.F, p0, p1, y0, y1, *GL, off=.010, n=(6, 1), y2=y2, y3=y3, lods=0); L = lambda a, b, t: a + (b - a) * t; q = [(.12, .52, .30, .80), (.58, .90, .30, .80)]
    if c.lod == 0:
        for a, b, v0, v1 in q: c.on(c.F, L(p0, p1, a), L(p0, p1, b), L(L(y0, y2, a), L(y1, y3, a), v0), L(L(y0, y2, a), L(y1, y3, a), v1), 'LAMP', (1, 1, 1), 0, off=.024, n=(3, 1), y2=L(L(y0, y2, b), L(y1, y3, b), v0), y3=L(L(y0, y2, b), L(y1, y3, b), v1))
    else: c.on(c.F, p0, p1, y0, y1, 'LAMP', (1, 1, 1), 0, y2=y2, y3=y3, lods=2)
def tails(c, p0, p1, y0, y1, y2, y3, fn=None, amber=True): # tail lamp with an indicator field
    fn = fn or c.R; L = lambda a, b, t: a + (b - a) * t; t = .72 if amber and c.lod == 0 else 1
    c.on(fn, p0, p1, L(y1, y0, t), y1, 'LAMP', (1, .04, .02), 1, off=.014, n=(5, 1), y2=L(y3, y2, t), y3=y3, lods=2, bulge=.006)
    if amber and c.lod == 0: c.on(fn, p0, p1, y0, L(y1, y0, .76), 'LAMP', (1, .45, .04), 2, off=.012, n=(5, 1), y2=y2, y3=L(y3, y2, .76))
def grille(c, p, y0, y1, bars, col=BLK, chrome=False):
    c.mid(c.F, p, y0, y1, *RB, off=.008, n=(6, 1), lods=1)
    for k in range(bars): y = y0 + (y1 - y0) * (k + .5) / bars; c.mid(c.F, p * .97, y - .007, y + .007, 'GALV' if chrome else 'METAL', (1, 1, 1) if chrome else DK, 0, off=.020, n=(6, 1), lods=0)

def saloon(lod, paint=None, extra=None):
    nose = [(.20, 2.18), (.34, 2.27), (.50, 2.30), (.62, 2.28), (.74, 2.20)]; tail = [(.24, -2.20), (.42, -2.31), (.62, -2.33), (.92, -2.29), (1.02, -2.22)]
    cab = dict(front=[(.94, 1.02), (1.20, .60), (1.42, .10)], rear=[(.98, -1.74), (1.22, -1.36), (1.42, -.86)], side=[(.93, .79), (1.10, .755), (1.42, .605)], roof=[(.15, 1.405), (-.25, 1.44), (-.60, 1.435), (-.95, 1.385)], win=[((.78, .02), (-.16, -.24)), ((-.22, -.30), (-1.02, -.80)), ((-1.06, -.84), (-1.30, -.92))], bf=.16, br=.10)
    c = finish(Car(lod, nose, tail, [(.20, .84), (.34, .885), (.60, .905), (.78, .895), (.93, .865), (1.02, .855)], [(2.28, .735), (1.90, .815), (1.05, .935), (.2, .955), (-1.2, .985), (-1.75, 1.03), (-2.33, 1.00)], .20, (1.40, -1.37), .33, cab, paint=paint, more=(.86, .33, -.2)), cab)
    lampset(c, .74, 2.10, .615, .70, .665, .775); grille(c, .62, .53, .69, 4, chrome=True); c.mid(c.F, .95, .27, .40, *RB, off=.008, n=(6, 1)); c.on(c.F, 1.05, 1.55, .28, .44, *RB, off=.008, n=(3, 1), lods=0)
    tails(c, .62, 2.20, .80, .93, .80, .95); c.mid(c.R, .60, .895, .925, 'GALV', off=.012, n=(4, 1), lods=0); c.mid(c.R, .95, .25, .36, *RB, off=.008, n=(6, 1)); c.on(c.R, 1.05, 1.5, .44, .47, 'LAMP', (1, .04, .02), 1, off=.012, n=(3, 1), lods=0)
    c.seam((.86, -.20, -1.02)); c.on(c.D, 1.02, -1.0, .26, .275, *RB, off=.006, n=(4, 1), lods=0); c.handle((-.02, -.86), .80); c.plate(.45, .68); c.mirrors(.70, 1.0); c.wipers(); fin(c, -.72)
    if extra: extra(c)
    return c.m
def hatch(lod):
    nose = [(.20, 1.86), (.36, 1.95), (.54, 1.97), (.72, 1.94), (.84, 1.85)]; tail = [(.24, -1.86), (.42, -1.95), (.64, -1.96), (.94, -1.90), (1.02, -1.86)]
    cab = dict(front=[(.98, 1.08), (1.25, .68), (1.49, .22)], rear=[(1.0, -1.80), (1.26, -1.66), (1.50, -1.36)], side=[(.97, .765), (1.15, .735), (1.49, .60)], roof=[(.25, 1.465), (-.15, 1.50), (-.7, 1.495), (-1.40, 1.44)], win=[((.84, .13), (-.12, -.18)), ((-.18, -.24), (-.96, -.92))], bf=.16, br=.08, cr=(.16, .20))
    c = finish(Car(lod, nose, tail, [(.20, .80), (.36, .845), (.62, .86), (.82, .85), (.98, .815), (1.05, .81)], [(1.95, .845), (1.65, .915), (1.08, .985), (.2, .995), (-1.0, 1.03), (-1.96, 1.05)], .20, (1.27, -1.25), .305, cab, cf=(.34, .36), cr=(.26, .28), rim=1, more=(.72, .3, -.15), tyre=.19), cab)
    lampset(c, .70, 2.16, .66, .775, .755, .885); grille(c, .60, .70, .76, 1); c.mid(c.F, .80, .28, .50, *RB, off=.008, n=(6, 1)); [c.mid(c.F, .77, y, y + .012, 'METAL', DK, 0, off=.02, n=(6, 1), lods=0) for y in (.33, .39, .45)]; c.on(c.F, 1.25, 1.62, .34, .44, 'LAMP', (1, 1, 1), 0, off=.014, n=(2, 1), lods=0)
    tails(c, 1.0, 2.14, .74, .98, .80, .985); c.mid(c.R, .95, .25, .40, *RB, off=.008, n=(6, 1)); c.seam((.90, -.15, -.98)); c.handle((.02, -.80), .87); c.plate(.60, .62); c.mirrors(.74, 1.05); c.wipers(); fin(c, -1.18)
    if lod == 0: c.m.box((0, 1.455, -1.40), (.47, .016, .09), *VP)
    return c.m
def keiwagon(lod):
    nose = [(.20, 1.665), (.36, 1.69), (.60, 1.695), (.80, 1.67), (.95, 1.60)]; tail = [(.22, -1.63), (.40, -1.69), (.70, -1.695), (1.05, -1.68)]
    cab = dict(front=[(1.06, 1.24), (1.42, .98), (1.76, .66)], rear=[(1.04, -1.66), (1.40, -1.63), (1.78, -1.54)], side=[(1.03, .70), (1.30, .685), (1.77, .61)], roof=[(.70, 1.735), (.30, 1.775), (-1.0, 1.785), (-1.55, 1.76)], win=[((1.02, .62), (.80, .49)), ((.77, .46), (.08, .04)), ((.02, -.02), (-.86, -.86)), ((-.92, -.92), (-1.44, -1.38))], bf=.10, br=.04, cf=(.09, .10), cr=(.08, .08), head=.11)
    c = finish(Car(lod, nose, tail, [(.20, .70), (.34, .73), (.64, .7375), (.92, .728), (1.06, .712)], [(1.70, .955), (1.45, 1.02), (1.2, 1.06), (.2, 1.06), (-1.70, 1.07)], .20, (1.18, -1.21), .28, cab, cf=(.20, .20), cr=(.12, .12), bow=.025, flare=.004, rim=2, more=(.7, .05, -.4), tyre=.155, edge=.045, bf=.05, br=.02), cab)
    c.on(c.F, .72, 1.92, .70, .90, *GL, off=.008, n=(5, 1), y3=.92, lods=0); c.on(c.F, .80, 1.55, .73, .875, 'LAMP', (1, 1, 1), 0, off=.022, n=(3, 1), lods=2); c.on(c.F, 1.62, 1.86, .74, .88, 'LAMP', (1, .45, .04), 2, off=.022, n=(2, 1), lods=0)
    grille(c, .64, .74, .86, 2, chrome=True); c.mid(c.F, .80, .27, .42, *RB, off=.008, n=(5, 1)); c.on(c.F, 1.15, 1.55, .32, .40, 'LAMP', (1, 1, 1), 0, off=.014, n=(2, 1), lods=0); tails(c, 1.25, 2.06, .66, 1.0, .66, 1.0); c.mid(c.R, .9, .24, .34, *RB, off=.008, n=(5, 1)); c.mid(c.R, .75, .955, .975, 'GALV', off=.012, n=(3, 1), lods=0)
    c.seam((.90, .05, -.90)); c.handle((.17, -.12), .93); c.on(c.D, -.92, -1.55, .955, .968, *RB, off=.004, n=(2, 1), lods=0, skirt=False); c.plate(.55, .75); c.mirrors(.92, 1.12); c.wipers(); return c.m
def minivan(lod):
    nose = [(.20, 2.24), (.36, 2.33), (.62, 2.35), (.84, 2.31), (.98, 2.20)]; tail = [(.24, -2.24), (.44, -2.33), (.75, -2.335), (1.10, -2.30)]
    cab = dict(front=[(1.10, 1.62), (1.45, 1.12), (1.80, .58)], rear=[(1.08, -2.27), (1.45, -2.21), (1.83, -2.06)], side=[(1.06, .815), (1.35, .795), (1.80, .69)], roof=[(.62, 1.775), (.1, 1.835), (-1.2, 1.85), (-2.1, 1.80)], win=[((1.32, .52), (1.02, .36)), ((.98, .33), (.10, .04)), ((.04, -.02), (-1.02, -1.00)), ((-1.08, -1.06), (-2.02, -1.88))], bf=.15, br=.06, cf=(.10, .12), cr=(.10, .12), head=.11)
    c = finish(Car(lod, nose, tail, [(.20, .80), (.36, .85), (.66, .865), (.95, .855), (1.10, .83)], [(2.32, .985), (2.0, 1.055), (1.55, 1.105), (.2, 1.09), (-2.33, 1.10)], .20, (1.45, -1.42), .325, cab, cf=(.28, .30), cr=(.16, .16), bow=.03, flare=.008, more=(1.0, .5, .07, -.4), rim=1, br=.03), cab)
    lampset(c, .70, 2.12, .80, .91, .86, .96); grille(c, .68, .60, .90, 5, chrome=True); c.mid(c.F, .85, .28, .42, *RB, off=.008, n=(6, 1)); c.on(c.F, 1.05, 1.5, .40, .56, *RB, off=.008, n=(3, 1), lods=0); c.on(c.F, 1.12, 1.42, .44, .52, 'LAMP', (1, 1, 1), 0, off=.02, n=(2, 1), lods=0)
    tails(c, 1.05, 2.10, .72, 1.03, .76, 1.04); c.mid(c.R, 1.0, .985, 1.015, 'GALV', off=.012, n=(4, 1), lods=0); c.mid(c.R, .95, .25, .38, *RB, off=.008, n=(5, 1)); c.seam((1.10, .07, -1.05)); c.handle((.22, -.12), .94); c.on(c.D, -1.05, -2.0, .955, .97, *RB, off=.004, n=(2, 1), lods=0, skirt=False); c.plate(.50, .82); c.mirrors(1.22, 1.16); c.wipers(); fin(c, -1.8); return c.m
def suv(lod):
    nose = [(.26, 2.10), (.44, 2.22), (.70, 2.25), (.88, 2.22), (1.00, 2.10)]; tail = [(.28, -2.10), (.50, -2.23), (.80, -2.22), (1.08, -2.12)]
    cab = dict(front=[(1.10, 1.10), (1.38, .72), (1.64, .26)], rear=[(1.10, -2.02), (1.40, -1.82), (1.64, -1.44)], side=[(1.09, .815), (1.28, .785), (1.64, .645)], roof=[(.30, 1.61), (-.15, 1.655), (-.8, 1.65), (-1.6, 1.59)], win=[((.86, .15), (-.14, -.20)), ((-.20, -.26), (-1.06, -1.0)), ((-1.10, -1.04), (-1.58, -1.32))], bf=.15, br=.08, cr=(.15, .18))
    c = finish(Car(lod, nose, tail, [(.26, .87), (.42, .905), (.72, .915), (.92, .905), (1.08, .87), (1.15, .86)], [(2.2, 1.0), (1.85, 1.075), (1.12, 1.125), (.1, 1.125), (-1.2, 1.155), (-2.2, 1.17)], .26, (1.35, -1.32), .365, cab, cf=(.32, .32), cr=(.24, .24), flare=.028, more=(.93, .4, -.17), tyre=.235, arch=.06), cab)
    for w in c.wheels: # black arch cladding and sills
        if lod == 0:
            for sd in (-1, 1):
                A = [pi * k / 12 for k in range(13)]; H = lambda R, o: [c.S.at(('s', w + R * cos(a)), max(.27, .365 + R * sin(a)), sd) + V(sd * o, 0, 0) for a in A]; a, b, d = H(c.Ra - .002, .014), H(c.Ra + .062, .014), H(c.Ra + .066, -.006); g = [[a[k], b[k], d[k]] for k in range(13)]; grid(c.m, g if sd < 0 else g[::-1], lambda i, j: RB)
    c.on(c.D, -.86, .88, .28, .43, *RB, off=.014, n=(3, 1)); lampset(c, .74, 2.02, .88, .955, .93, 1.005); grille(c, .66, .66, .93, 3); c.mid(c.F, 1.0, .28, .52, *RB, off=.010, n=(6, 1)); c.mid(c.F, .72, .30, .38, 'GALV', off=.024, n=(5, 1), lods=0); c.on(c.F, 1.1, 1.5, .60, .70, 'LAMP', (1, 1, 1), 0, off=.014, n=(2, 1), lods=0)
    tails(c, .80, 2.10, .94, 1.05, .94, 1.07, amber=False); c.on(c.R, 1.1, 1.6, .60, .65, 'LAMP', (1, .45, .04), 2, off=.014, n=(2, 1), lods=0); c.mid(c.R, 1.0, .29, .55, *RB, off=.010, n=(6, 1)); c.mid(c.R, .72, .31, .39, 'GALV', off=.024, n=(5, 1), lods=0); c.seam((.93, -.17, -1.10)); c.handle((.0, -.92), .98); c.plate(.575, .80); c.mirrors(.78, 1.17); c.wipers(); fin(c, -1.25)
    if lod == 0:
        for s in (-1, 1): tb(c.m, [(s * .60, 1.60, .10), (s * .605, 1.695, -.05), (s * .605, 1.70, -1.15), (s * .60, 1.62, -1.32)], .014, 6, 'GALV')
    return c.m
def coupe(lod):
    nose = [(.14, 2.02), (.30, 2.15), (.46, 2.18), (.58, 2.13), (.66, 2.02)]; tail = [(.20, -2.02), (.42, -2.13), (.66, -2.15), (.86, -2.11), (.95, -2.04)]
    cab = dict(front=[(.86, .92), (1.06, .50), (1.26, -.02)], rear=[(.92, -1.80), (1.12, -1.28), (1.27, -.62)], side=[(.86, .775), (1.0, .735), (1.27, .565)], roof=[(.05, 1.25), (-.30, 1.285), (-.65, 1.255)], win=[((.66, -.12), (-.42, -.44)), ((-.47, -.48), (-1.05, -.70))], bf=.17, br=.12, cr=(.16, .22), head=.06)
    c = finish(Car(lod, nose, tail, [(.14, .83), (.28, .885), (.55, .905), (.74, .895), (.88, .85), (.96, .84)], [(2.15, .645), (1.80, .735), (1.22, .835), (.85, .865), (.0, .885), (-1.25, .945), (-1.8, .950), (-2.05, .985), (-2.15, .990)], .14, (1.29, -1.26), .33, cab, cf=(.38, .46), cr=(.28, .30), flare=.045, more=(.78, .3, -.46), tyre=.235, crown=.045, arch=.045, rim=1, track=.012), cab)
    lampset(c, .86, 2.18, .545, .615, .63, .715); c.mid(c.F, .72, .20, .47, *RB, off=.008, n=(6, 1)); c.mid(c.F, .70, .325, .337, 'METAL', DK, 0, off=.02, n=(6, 1), lods=0); c.on(c.F, .95, 1.55, .20, .40, *RB, off=.008, n=(3, 1), y2=.24, y3=.44); c.mid(c.F, 1.6, .145, .165, *RB, off=.05, n=(8, 1), lods=0)
    c.on(c.R, .70, 2.05, .78, .85, *GL, off=.010, n=(5, 1), lods=0); [c.on(c.R, a, b, .79, .84, 'LAMP', (1, .04, .02), 1, off=.02, n=(3, 1), lods=2 if a < .8 else 0) for a, b in ((.74, 1.25), (1.35, 1.95))]; c.mid(c.R, .68, .795, .835, *GL, off=.010, n=(4, 1), lods=0); c.mid(c.R, 1.0, .21, .40, *RB, off=.010, n=(6, 1))
    c.seam((.78, -.46)); c.handle((-.32,), .76); c.on(c.D, .84, -.80, .15, .19, *RB, off=.024, n=(4, 1), lods=0); c.plate(.42, .56); c.mirrors(.56, .93); c.wipers()
    if lod == 0: [c.m.cyl((s * .52, .29, -2.0), (s * .52, .29, -2.17), .048, .052, 12, 'GALV') or c.m.cyl((s * .52, .29, -2.168), (s * .52, .29, -2.174), .040, .040, 12, *RB) for s in (-1, 1)]
    return c.m
def oldsaloon(lod):
    nose = [(.24, 2.10), (.34, 2.14), (.52, 2.15), (.53, 2.09), (.80, 2.12)]; tail = [(.26, -2.12), (.38, -2.18), (.52, -2.18), (.53, -2.12), (.94, -2.08)]
    cab = dict(front=[(.92, .84), (1.15, .56), (1.38, .24)], rear=[(.95, -1.36), (1.18, -1.16), (1.38, -.92)], side=[(.91, .755), (1.10, .725), (1.38, .635)], roof=[(.25, 1.37), (-.3, 1.395), (-.95, 1.365)], win=[((.68, .16), (-.12, -.14)), ((-.18, -.20), (-.88, -.78))], bf=.07, br=.05, cf=(.06, .06), cr=(.07, .08), edge=.035, crown=.02)
    c = finish(Car(lod, nose, tail, [(.24, .80), (.36, .825), (.60, .84), (.80, .83), (.93, .80), (1.0, .80)], [(2.13, .83), (1.6, .875), (.85, .915), (-1.35, .945), (-2.15, .925)], .24, (1.28, -1.27), .30, cab, cf=(.07, .08), cr=(.06, .07), bow=.02, flare=0, crease=.006, more=(.76, .3, -.15), tyre=.175, crown=.018, edge=.028, rim=2, bf=.03, br=.02), cab)
    c.mid(c.F, 1.0, .56, .79, *RB, off=.008, n=(6, 1)); [c.mid(c.F, .55, y, y + .010, 'GALV', off=.024, n=(4, 1), lods=0) for y in (.60, .635, .67, .705, .74)]; c.on(c.F, .60, .97, .585, .765, 'LAMP', (1, 1, 1), 0, off=.022, n=(2, 1), lods=2); c.on(c.F, 1.0, 2.10, .60, .75, 'LAMP', (1, .45, .04), 2, off=.014, n=(4, 1), lods=0)
    c.mid(c.F, 1.98, .40, .50, 'GALV', off=.045, n=(8, 1)); c.mid(c.F, 1.9, .435, .465, *RB, off=.058, n=(8, 1), lods=0); c.mid(c.R, 1.98, .40, .50, 'GALV', off=.045, n=(8, 1)); c.mid(c.R, 1.9, .435, .465, *RB, off=.058, n=(8, 1), lods=0); tails(c, .52, 1.02, .62, .82, .62, .82)
    c.on(c.D, 1.72, -1.72, .625, .645, 'GALV', off=.012, n=(6, 1), lods=0); c.seam((.76, -.15, -.92)); [c.on(c.D, z - .07, z + .07, .765, .787, 'GALV', off=.024, n=(1, 1), lods=0) for z in (-.02, -.76)]; c.plate(.33, .735); c.wipers()
    if lod < 2: [c.m.box((s * .70, 1.0, 1.42), (.05, .035, .035), *RB) for s in (-1, 1)]
    if lod == 0: [c.m.cyl((s * .70, .87, 1.40), (s * .70, .98, 1.42), .008, .008, 5, 'GALV') for s in (-1, 1)]; c.m.cyl((.70, .90, -1.75), (.72, 1.45, -1.95), .004, .003, 4, 'GALV')
    return c.m
WHITE = ('METAL', (.80, .81, .81), 0); BLACK = ('METAL', (.012, .013, .016), 0)
def police(lod):
    def ex(c):
        m = c.m; y = 1.44
        if lod < 2:
            m.box((0, y + .06, -.30), (.10, .045, .11), *WHITE); m.box((0, y + .035, -.30), (.52, .012, .05), *RB)
            for s in (-1, 1): m.box((s * .345, y + .075, -.30), (.245, .055, .115), 'EMISSIVE', (1, .03, .03), 34)
        else: m.box((0, y + .06, -.30), (.58, .06, .11), 'EMISSIVE', (1, .03, .03), 34, skip='dlru')
        if lod == 0:
            for sd, f in ((1, 1), (-1, -1)): # lettering on the doors
                q = M(); text(q, '首都警察', 0, .685, 0, .74, .15, W1, par=3); g = M(); g.add(q, (0, 0, 0), sd * pi / 2)
                for v in g.v: v.x = c.S.at(('s', v.z - .38), v.y, sd).x + sd * .008; v.z -= .38
                m.add(g)
            c.mid(c.F, .10, .60, .65, 'GALV', off=.034, n=(1, 1)); m.cyl((.45, 1.0, -1.95), (.47, 1.6, -2.1), .004, .003, 4, *RB)
    return saloon(lod, lambda p: BLACK if p == 'low' else WHITE, ex)
def cargo_wheels(m, x, z, r, lod, tw=.24):
    for s in (-1, 1): wheel(m, s * x, z, r, tw if lod else tw * .5, lod, 3)
    if lod == 0: [wheel(m, s * (x - tw * .62), z, r, tw * .5, 1, 1) for s in (-1, 1)]
def cabover(lod, z0, hw, h, paint=None): # tilt cab of a light lorry, front at z0
    nose = [(.38, z0 - .06), (.52, z0), (.95, z0), (1.25, z0 - .03)]; b = z0 - 1.62; tail = [(.38, b), (1.25, b)]
    cab = dict(front=[(1.24, z0 - .05), (1.70, z0 - .20), (h - .02, z0 - .42)], rear=[(1.24, b + .01), (h - .02, b + .05)], side=[(1.22, hw - .005), (1.60, hw - .02), (h - .02, hw - .11)], roof=[(z0 - .42, h - .05), (z0 - .75, h), (b, h - .01)], win=[((z0 - .34, z0 - .56), (z0 - 1.26, z0 - 1.24))], bf=.07, br=.0, cf=(.13, .15), cr=(.05, .05), rearwin=False, head=.16, edge=.06)
    return finish(Car(lod, nose, tail, [(.38, hw - .03), (.55, hw), (1.0, hw), (1.26, hw)], [(z0, 1.26), (b, 1.26)], .38, (z0 - .80,), .345, cab, cf=(.13, .15), cr=(.04, .04), bow=0, flare=0, crease=0, more=(), tyre=.19, rim=3, edge=.03, bf=.05, br=0, paint=paint, track=.03), cab)
def truckface(c, z0, h, hw, name='SHIOKAZE'):
    c.on(c.F, .62, 1.85, .72, .90, *GL, off=.008, n=(5, 1), lods=0); c.on(c.F, .68, 1.10, .745, .88, 'LAMP', (1, 1, 1), 0, off=.022, n=(2, 1), lods=2); c.on(c.F, 1.2, 1.8, .745, .88, 'LAMP', (1, .45, .04), 2, off=.020, n=(3, 1), lods=0)
    c.mid(c.F, .56, .74, .90, *RB, off=.008, n=(4, 1)); c.mid(c.F, .85, .42, .54, *RB, off=.010, n=(5, 1)); c.mid(c.F, .96, 1.03, 1.14, *RB, off=.006, n=(5, 1), lods=0); c.plate(.62, None); c.wipers()
    c.seam((z0 - .36, z0 - 1.32), 1.27); c.handle((z0 - 1.18,), 1.12)
    if c.lod == 0: text(c.m, name, 0, 1.085, c.F(0, 1.085, 1).z + .022, .62, .06, W1, par=0)
    if c.lod < 2:
        for s in (-1, 1): x = s * (hw + .17); c.m.box((x, 1.72, z0 - .12), (.085, .17, .035), *RB); c.m.tube([(s * (hw - .03), 1.98, z0 - .34), (x, 1.95, z0 - .13), (x, 1.5, z0 - .13), (s * hw, 1.38, z0 - .26)] if c.lod == 0 else [(s * (hw - .03), 1.9, z0 - .34), (x, 1.85, z0 - .13)], .012, 5 if c.lod == 0 else 3, *RB)
        if c.lod == 0: [c.m.poly([(s * (hw + .17) + a * .07, 1.72 + b * .15, z0 - .157) for a, b in ((1, -1), (-1, -1), (-1, 1), (1, 1))], 'GALV', (1, 1, 1), 1) for s in (-1, 1)]
def chassis(m, z0, z1, lod, guard=(0, 0), hw=.95):
    m.box((0, .56, (z0 + z1) / 2), (.36, .10, (z0 - z1) / 2), *RB)
    if lod == 0:
        for s in (-1, 1): [m.box((s * (hw - .03), y, (guard[0] + guard[1]) / 2), (.012, .035, (guard[0] - guard[1]) / 2), 'GALV') for y in (.46, .62)]; [m.box((s * (hw - .07), .62, z), (.03, .16, .02), *RB) for z in (guard[0] - .1, guard[1] + .1)]
        m.box((.62, .55, guard[0] - .30), (.16, .13, .22), 'METAL', GREY); m.box((-.60, .52, guard[0] - .35), (.17, .15, .28), *RB)
def reartail(m, z, x, y, lod, plate=True):
    for s in (-1, 1):
        if lod == 0: [m.box((s * x + s * d, y, z), (w, .055, .02), 'LAMP', c, p) for d, w, c, p in ((-.10, .075, (1, .04, .02), 1), (.02, .04, (1, .45, .04), 2), (.09, .025, (1, 1, 1), 0))]
        else: m.box((s * x, y, z), (.15, .055, .02), 'LAMP', (1, .04, .02), 1, skip='udlrf')
    if plate and lod == 0: m.box((0, y, z + .01), (.165, .083, .012), 'METAL', (.8, .82, .8))
def truck(lod):
    z0 = 3.05; hw = .94; c = cabover(lod, z0, hw, 2.12); m = c.m; truckface(c, z0, 2.12, hw); B = ('SIDING', (.93, .94, .94), 4); zc, hz, bw, y0, y1 = -.87, 2.16, 1.02, .88, 2.98
    m.box((0, (y0 + y1) / 2, zc), (bw, (y1 - y0) / 2, hz), *(('METAL', (.86, .87, .86), 0))); chassis(m, 1.4, -2.95, lod, (.75, -1.10), hw) if lod < 2 else None; cargo_wheels(m, .95, -1.85, .345, lod)
    if lod == 0: # corner posts, rails, doors with rods, company stripe
        for s in (-1, 1):
            for z in (zc + hz, zc - hz): m.box((s * bw, (y0 + y1) / 2, z), (.028, (y1 - y0) / 2 + .015, .028), 'GALV')
            for y in (y0, y1): m.box((s * bw, y, zc), (.024, .035, hz), 'GALV')
            [m.box((s * (bw + .006), y0 + .10, zc + k * .85), (.012, .025, .045), 'LAMP', (1, .45, .04), 2) for k in (-2, -1, 0, 1, 2)]; m.poly([(s * (bw + .012), a, b) for a, b in ((1.55, -2.9), (1.55, 1.15), (1.72, 1.15), (1.72, -2.9))][:: 1 if s < 0 else -1], 'METAL', (.03, .14, .42)); q = M(); text(q, 'かもめ運輸', 0, 2.22, 0, 2.0, .42, (.03, .14, .42), par=0); m.add(q, (s * (bw + .012), 0, zc), s * pi / 2)
            for x in (.12, .74): m.cyl((s * x, y0 + .03, zc - hz - .04), (s * x, y1 - .03, zc - hz - .04), .014, .014, 6, 'GALV'); m.box((s * x, 1.45, zc - hz - .045), (.05, .02, .02), 'GALV')
        m.box((0, (y0 + y1) / 2, zc - hz - .004), (.010, (y1 - y0) / 2, .012), *RB); [m.box((0, y, zc + s2 * hz), (bw, .035, .024), 'GALV') for y in (y0, y1) for s2 in (-1, 1)]; m.box((0, .47, -3.0), (.86, .05, .03), 'GALV')
    elif lod == 1:
        for s in (-1, 1): m.poly([(s * (bw + .018), a, b) for a, b in ((1.55, -2.9), (1.55, 1.15), (1.72, 1.15), (1.72, -2.9))][:: 1 if s < 0 else -1], 'METAL', (.03, .14, .42)); m.poly([(s * (bw + .018), a, b) for a, b in ((2.06, -1.8), (2.06, .06), (2.36, .06), (2.36, -1.8))][:: 1 if s < 0 else -1], 'METAL', (.42, .47, .62))
    if lod < 2: reartail(m, -3.02, .72, .70, lod)
    return m
def garbage(lod):
    z0 = 2.85; hw = .93; c = cabover(lod, z0, hw, 2.10); m = c.m; truckface(c, z0, 2.10, hw, 'MIDORI'); G = ('VPAINT', (.96, .96, .96), 0); n = [6, 2, 1][lod]
    sec = lambda zz: [(-.94, .78), (.94, .78)] + [(.94 - .16 * (1 - cos(a)), 2.10 + .22 * sin(a)) for a in [pi / 2 * k / n for k in range(n + 1)]] + [(-.94 + .16 * (1 - cos(a)), 2.10 + .22 * sin(a)) for a in [pi / 2 * k / n for k in range(n, -1, -1)]]
    s0 = sec(0); N = len(s0); a, b = 1.12, -1.75; m.mesh([(x, y, z) for z in (a, b) for x, y in s0], [(k, (k + 1) % N, N + (k + 1) % N, N + k)[::-1] for k in range(N)], *G, False); m.poly([(x, y, a) for x, y in s0], *G); m.poly([(x, y, b) for x, y in s0[::-1]], *G) if lod < 2 else None
    P = [(-1.76, .74), (-1.76, 2.34), (-2.25, 2.30), (-2.72, 1.62), (-2.78, 1.30), (-2.62, .62), (-2.0, .56)]; P = P if lod < 2 else [P[0], P[1], P[3], P[5]]; sweep(m, P, -.95, .95, *G); m.poly([(x, y, z - .014) for x, y, z in ((.72, .98, -2.722), (-.72, .98, -2.722), (-.72, 1.52, -2.758), (.72, 1.52, -2.758))], *RB)
    chassis(m, 1.2, -1.9, lod, (.62, -.85), hw) if lod < 2 else None; cargo_wheels(m, .93, -1.42, .345, lod)
    if lod == 0:
        for s in (-1, 1):
            for z in (.62, .02, -.58, -1.18): m.box((s * .945, 1.45, z), (.02, .62, .025), *G)
            sweep(m, [(-2.72, 1.05), (-2.72, 1.18), (-2.0, 2.02), (-1.9, 1.95)], s * .955 - .025, s * .955 + .025, 'METAL', GREY); m.box((s * .955, .90, -2.30), (.012, .07, .36), 'METAL', YEL, 2); m.box((s * .82, 2.38, -1.95), (.06, .04, .05), 'EMISSIVE', (1, .42, .03), 40); m.box((s * .80, .42, -2.70), (.16, .02, .12), 'GALV'); m.box((s * .72, .50, -2.62), (.02, .10, .02), *RB)
            q = M(); text(q, '清掃', 0, 1.62, 0, .50, .30, (.02, .25, .12), par=0); m.add(q, (s * .957, 0, -.28), s * pi / 2)
        for k in range(9): m.box((-.85 + k * .2125, .72, -2.70), (.05, .035, .012), 'METAL', YEL if k & 1 else BLK, 2)
        m.box((0, 2.42, .95), (.60, .05, .10), 'METAL', GREY)
    elif lod == 1: [m.box((s * .82, 2.38, -1.95), (.06, .04, .05), 'EMISSIVE', (1, .42, .03), 40, skip='d') for s in (-1, 1)]
    if lod < 2: reartail(m, -2.70, .72, .60, lod, False)
    return m
def ambulance(lod):
    nose = [(.24, 2.70), (.42, 2.80), (.75, 2.81), (.98, 2.76), (1.08, 2.66)]; tail = [(.28, -2.74), (.45, -2.80), (1.15, -2.79)]
    P = lambda p: WHITE
    cab = dict(front=[(1.20, 2.24), (1.60, 1.84), (2.04, 1.36)], rear=[(1.14, -2.76), (1.8, -2.73), (2.50, -2.62)], side=[(1.13, .915), (1.55, .90), (2.0, .85), (2.50, .77)], roof=[(1.40, 2.06), (1.05, 2.36), (.70, 2.47), (-2.6, 2.47)], win=[((1.92, 1.40), (1.62, 1.06)), ((1.58, 1.03), (.86, .84)), ((.72, .72), (-.36, -.36))], bf=.14, br=.02, cf=(.12, .14), cr=(.10, .10), head=.62, headf=.16)
    c = finish(Car(lod, nose, tail, [(.24, .90), (.42, .935), (.80, .945), (1.05, .935), (1.16, .92)], [(2.78, 1.09), (2.5, 1.16), (2.2, 1.205), (1.2, 1.17), (-2.8, 1.16)], .24, (1.88, -1.42), .345, cab, cf=(.26, .28), cr=(.08, .08), bow=.015, flare=.004, crease=.008, more=(1.2, .3, -.45), rim=3, paint=P, br=.01), cab)
    m = c.m; lampset(c, .70, 2.05, .86, .98, .90, 1.02); grille(c, .62, .72, .94, 3, chrome=True); c.mid(c.F, .9, .30, .48, *RB, off=.008, n=(6, 1)); tails(c, 1.15, 2.02, .70, 1.08, .70, 1.08); c.mid(c.R, 1.0, .29, .42, *RB, off=.010, n=(5, 1)); c.seam((1.70, .80, -.45)); c.handle((.98, -.30), 1.02); c.plate(.56, .62); c.mirrors(1.80, 1.30, 1.25, WHITE); c.wipers()
    c.on(c.D, 2.10, -2.60, .87, .99, 'METAL', RED, SG, off=.010, n=(5, 1), skirt=False); c.mid(c.R, 2.0, .875, .985, 'METAL', RED, SG, off=.006, n=(6, 1), lods=1)
    R1 = ('EMISSIVE', (1, .03, .03), 34)
    if lod == 0:
        for s in (-1, 1): c.m.poly([V(c.KD(z, y, s).x + s * .012, y, z) for z, y in ((-.70, 1.40), (-2.40, 1.40), (-2.40, 1.80), (-.70, 1.80))][:: 1 if s > 0 else -1], *GL); q = M(); text(q, '救急', 0, 2.05, 0, .8, .26, RED); g = M(); g.add(q, (0, 0, 0), s * pi / 2); [setattr(v, 'x', c.KD(v.z, v.y, s).x + s * .015) for v in g.v]; m.add(g, (0, 0, 0))
        m.poly([(x, y, c.KR(0, y, 1).z - .02) for x, y in ((.62, 1.36), (-.62, 1.36), (-.62, 1.92), (.62, 1.92))], *GL); m.box((0, 1.65, c.KR(0, 1.65, 1).z - .02), (.012, .75, .014), *RB)
        text(m, '救急', 0, 1.045, c.F(0, 1.03, 1).z + .045, .5, .09, RED); m.box((0, 1.20, 2.30), (.0, .0, .0), *RB) if 0 else None
    if lod < 2:
        m.box((0, 2.40, 1.02), (.66, .075, .16), *R1); m.box((0, 2.335, 1.02), (.70, .02, .18), *RB) if lod == 0 else None; [m.box((s * .60, 2.50, -2.40), (.13, .05, .09), *R1) for s in (-1, 1)]; [m.box((s * .80, 2.36, z), (.02, .045, .16), *R1) for s in (-1, 1) for z in (.1, -1.6)] if lod == 0 else None; m.box((0, 2.52, -.4), (.42, .06, .55), *WHITE)
    else: m.box((0, 2.42, 1.0), (.66, .08, .14), *R1, skip='db')
    return m
def coach(lod):
    h = 3.42; nose = [(.34, 5.86), (.55, 5.95), (1.0, 5.95), (1.32, 5.92)]; tail = [(.38, -5.88), (.60, -5.95), (1.32, -5.93)]
    W = [((5.35, 5.18), (4.42, 4.42))] + [((4.34 - k * 1.60, 4.34 - k * 1.60), (2.80 - k * 1.60, 2.80 - k * 1.60)) for k in range(6)]
    cab = dict(front=[(1.30, 5.92), (2.2, 5.84), (h - .05, 5.50)], rear=[(1.30, -5.93), (2.3, -5.90), (h - .05, -5.72)], side=[(1.28, 1.245), (2.2, 1.235), (2.9, 1.20), (h - .05, 1.12)], roof=[(5.5, h - .04), (4.8, h), (-5.6, h - .02)], win=W, bf=.16, br=.05, cf=(.22, .26), cr=(.14, .16), head=.70, edge=.12, crown=.05)
    c = finish(Car(lod, nose, tail, [(.34, 1.21), (.55, 1.245), (1.0, 1.25), (1.36, 1.245)], [(5.95, 1.34), (-5.95, 1.34)], .34, (3.35, -2.75), .49, cab, cf=(.24, .28), cr=(.16, .18), bow=0, flare=0, crease=0, more=(4.6, 2.0, .6, -.8, -4.2), rim=3, tyre=.28, edge=.03, bf=.14, br=.04, arch=.07), cab); m = c.m
    c.on(c.F, .62, 1.75, .70, .88, *GL, off=.008, n=(5, 1), lods=0); c.on(c.F, .68, 1.0, .73, .85, 'LAMP', (1, 1, 1), 0, off=.022, n=(2, 1), lods=2); c.on(c.F, 1.05, 1.45, .73, .85, 'LAMP', (1, 1, 1), 0, off=.022, n=(2, 1), lods=0); c.on(c.F, 1.5, 1.75, .73, .85, 'LAMP', (1, .45, .04), 2, off=.022, n=(2, 1), lods=0)
    c.mid(c.F, .8, .42, .54, *RB, off=.010, n=(5, 1)); c.mid(c.F, .5, 1.02, 1.10, 'GALV', off=.014, n=(4, 1), lods=0); tails(c, .86, 1.10, .80, 1.24, .80, 1.24); c.mid(c.R, .75, .52, .70, *RB, off=.010, n=(4, 1)); c.plate(.62, .86); c.wipers()
    c.on(c.D, 5.2, -5.4, .98, 1.06, 'METAL', (.03, .14, .42), 0, off=.010, n=(1, 1), skirt=False); c.on(c.D, 5.2, -5.4, .88, .93, 'METAL', (.62, .42, .10), 0, off=.010, n=(1, 1), lods=0, skirt=False)
    for k in range(4): c.seam((2.3 - k * 1.2,), 1.30)
    c.seam((4.25, 5.12), 1.34); [c.on(c.D, z + .02, z - .02, .56, .84, *RB, off=.004, n=(1, 1), lods=0, skirt=False) for z in ()]
    if lod < 2:
        m.box((0, h + .09, -.6), (.85, .10, 1.5), *VP); m.box((0, 2.90, c.KF(0, 2.86, 1).z + .012), (.62, .13, .02), 'EMISSIVE', (1, .52, .10), 60)
        for s in (-1, 1): x = s * 1.36; m.box((x, 2.22, 5.98), (.10, .22, .05), *RB); m.tube([(s * 1.10, 3.05, 5.62), (s * 1.32, 2.95, 5.98), (x, 2.40, 5.98)], .02, 5 if lod == 0 else 3, *RB)
    if lod == 0:
        for s in (-1, 1): q = M(); text(q, 'KAMOME LINER', 0, 1.18, 0, 2.6, .16, (.03, .14, .42), par=0); m.add(q, (s * 1.268, 0, -1.0 + 1.8 * 0), s * pi / 2)
        for k in range(7): m.box((0, .92 + 0 * k, 0), (0, 0, 0), *RB) if 0 else None
    return m
CARS = [('stkeiwagon', keiwagon, .74, 1.70, 1.79, 'car,kei,small', 1.6), ('sthatch', hatch, .86, 1.97, 1.51, 'car,small', 1.4), ('stsaloon', saloon, .91, 2.33, 1.46, 'car', 1.3), ('stminivan', minivan, .87, 2.35, 1.87, 'car,family', 1.3), ('stsuv', suv, .94, 2.25, 1.68, 'car,suv', 1.1), ('stcoupe', coupe, .94, 2.18, 1.30, 'car,sport', .4), ('stoldsaloon', oldsaloon, .84, 2.18, 1.41, 'car,old', .4),
    ('stpolice', police, .91, 2.33, 1.58, 'police,emergency', .1), ('stambulance', ambulance, .95, 2.81, 2.55, 'ambulance,emergency', .1), ('sttruck', truck, 1.03, 3.05, 3.0, 'truck,delivery', .7), ('stgarbage', garbage, .96, 2.85, 2.45, 'truck,garbage', .15), ('stcoach', coach, 1.25, 5.95, 3.6, 'bus,coach', .25)]
for n, f, hx, hz, h, tags, w in CARS: model(n, f, 'vehicle', hx=hx, hz=hz, h=h, centre=True, tags=tags, weight=w, boxes=[(0, 0, hx, hz, .15, h * .62), (0, -.12 * hz, hx * .8, hz * .62, h * .62, h)] if n not in ('sttruck', 'stgarbage', 'stcoach', 'stambulance') else [(0, 0, hx, hz, .3, h)])
# ============================================================ A) road equipment
def prop(n, f, hx, hz, h, tags, breaks=0, boxes=None, lights=(), bevel=0, w=1.0, kind='prop', lods=2, far=None): model(n, f, kind, hx=hx, hz=hz, h=h, lods=lods, centre=True, tags=tags, breaks=breaks, boxes=[(0, 0, hx, hz, 0, h)] if boxes is None else boxes, lights=lights, bevel=bevel, weight=w, far=far)
def post(m, H, r=.030, lod=0, x=0, z=0, col=None, cap=True): m.cyl((x, -.35, z), (x, H, z), r, r, [12, 6][lod], *(('GALV', (1, 1, 1), 0) if col is None else ('METAL', col, 0)), caps=False); m.poly([(x + r * cos(a), H, z - r * sin(a)) for a in [2 * pi * k / [12, 6][lod] for k in range([12, 6][lod])]], *(('GALV', (1, 1, 1), 0) if col is None else ('METAL', col, 0)))
def clamps(m, lod, ys, z=.030, x=0, w=.07): # brackets between post and plate
    if lod == 0: [(m.box((x, y, z + .002), (w, .018, .012), 'GALV'), m.box((x, y, z - .058), (.042, .018, .006), 'GALV')) for y in ys]
SZ = .062 # plane of a sign's face in front of a post of radius .03
LX = (3.98, 4.40, 4.82); LY = 5.45; PY = (2.58, 2.92)
def lens(m, x, y, z, r, col, lod): # unlit lens with reflector ring and visor
    n = [16, 8][lod]; m.poly([(px, py, z) for px, py in circle(x, y, r, n)], 'METAL', tuple(.06 + c * .10 for c in col), 0)
    if lod: return
    A = [pi * (-.12 + 1.24 * k / 10) for k in range(11)]; R = r + .012; P = [V(x + R * cos(a), y + R * sin(a), z - .01) for a in A]; Q = [V(x + R * cos(a), y + R * sin(a), z + .05 + .17 * max(0, sin(a)) ** .7) for a in A]
    for s in (1, -1): m.mesh([p + V(0, 0, 0) - (p - V(x, y, p.z)).normalized() * (.006 if s < 0 else 0) for p in P + Q], [(k, k + 1, 12 + k, 11 + k)[::s] for k in range(10)], 'METAL', BLK, 0, True)
def stsignal(lod):
    m = M(); n = [14, 7][lod]; g = (.50, .51, .50); m.cyl((0, -.4, 0), (0, 6.6, 0), .115, .085, n, 'METAL', g); m.tube([(0, 5.75, 0), (2.4, 5.98, 0), (5.0, 6.02, 0)], .048, [8, 4][lod], 'METAL', g); y = LY; m.box((4.40, y, .06), (.66, .225, .085), 'METAL', (.60, .61, .60)); m.box((4.40, y, .152), (.63, .20, .008), 'METAL', BLK)
    for x, c in zip(LX, ((0, 1, .7), (1, .6, 0), (1, 0, 0))): lens(m, x, y, .166, .15, c, lod)
    for x in (3.98, 4.82): m.box((x, 5.82, .02), (.03, .20, .025), 'METAL', g)
    m.box((0, 1.5, .15), (.13, .24, .07), 'METAL', (.62, .63, .60)); m.box((0, .06, 0), (.22, .08, .22), 'CONCRETE', (.5, .5, .5))
    if lod == 0:
        m.box((0, 3.1, .13), (.16, .22, .05), 'METAL', (.62, .63, .60)); m.tube([(0, 3.3, .13), (.02, 5.6, .10)], .012, 5, 'METAL', BLK); [ring(m, (0, yy, 0), .112, .014, 12, 4, 'GALV', (1, 1, 1)) for yy in (1.3, 1.7, 5.75)]; m.poly([(-.10, 1.30, .222), (.10, 1.30, .222), (.10, 1.44, .222), (-.10, 1.44, .222)], 'METAL', YEL)
        m.box((2.2, 5.50, .055), (.62, .17, .010), 'METAL', BLUE, SG); flat(m, rrect(2.2, 5.50, .60, .15, 0, 0), .069, col=BLUE); text(m, '港町三丁目', 2.2, 5.545, .080, 1.0, .15); text(m, 'Minatomachi 3', 2.2, 5.40, .080, .85, .07); [m.box((x, 5.82, .025), (.018, .17, .02), 'GALV') for x in (1.8, 2.6)]
    else: m.box((2.2, 5.50, .055), (.62, .17, .010), 'METAL', BLUE, SG)
    return m
prop('stsignal', stsignal, .2, .2, 6.6, 'signal,road', 0, [(0, 0, .12, .12, 0, 6.6)])
def stpedsig(lod):
    m = M(); n = [12, 6][lod]; g = (.50, .51, .50); m.cyl((0, -.4, 0), (0, 3.25, 0), .057, .057, n, 'METAL', g); m.box((0, 2.75, .10), (.19, .37, .065), 'METAL', (.60, .61, .60)); m.box((0, 2.75, .160), (.17, .35, .008), 'METAL', BLK)
    for y, c in zip(PY, ((0, 1, .7), (1, 0, 0))):
        flat(m, rrect(0, y, .125, .125, .02, 1), .174, col=tuple(.05 + v * .09 for v in c), par=0)
        if lod == 0:
            m.box((0, y + .145, .235), (.145, .005, .070), 'METAL', BLK); [m.box((s * .145, y + .05, .220), (.005, .095, .055), 'METAL', BLK) for s in (-1, 1)]
            k = (.30, .30, .28); flat(m, circle(0, y + .075, .022, 8), .180, col=k, par=0); flat(m, [(-.035, y + .045), (-.03, y - .02), (-.022, y - .10), (.022, y - .10), (.03, y - .02), (.035, y + .045)], .180, col=k, par=0)
    m.box((0, 1.05, .075), (.07, .13, .045), 'METAL', YEL, 1)
    if lod == 0: m.cyl((0, 1.02, .12), (0, 1.02, .134), .026, .024, 12, 'METAL', RED); flat(m, rrect(0, 1.12, .05, .03, 0, 0), .127); m.box((0, 3.27, 0), (.06, .02, .06), 'METAL', g); [m.box((0, y, .045), (.04, .02, .03), 'GALV') for y in (2.5, 3.0)]
    return m
prop('stpedsig', stpedsig, .2, .15, 3.3, 'signal,pedestrian', 7, [(0, 0, .07, .07, 0, 3.2)])
def disc(col):
    def f(lod): m = M(); n = [20, 10][lod]; m.poly([(x, y, 0) for x, y in circle(0, 0, .15, n)], 'EMISSIVE', col, 110 | 256); return m
    return f
for n, c in (('stlred', (1, .045, .03)), ('stlamber', (1, .50, .03)), ('stlgreen', (.03, 1, .62))): prop(n, disc(c), .15, .01, .15, 'lamp,signal', 0, [], far=(120, 900, 900))
def blinker(lod): # flashing arrow board for curves and road works
    m = M(); post(m, 2.05, .038, lod); m.box((0, 1.55, .075), (.60, .32, .035), 'METAL', BLK)
    for k in range(3):
        x = -.36 + k * .33; c = [(x - .10, 1.33), (x + .02, 1.33), (x + .16, 1.55), (x + .02, 1.77), (x - .10, 1.77), (x + .04, 1.55)]
        if lod: flat(m, c, .125, 'EMISSIVE', (1, .55, .04), 40)
        else:
            for a, b in (((x, 1.34), (x + .13, 1.55)), ((x + .13, 1.55), (x, 1.76))):
                for i in range(4): t = (i + (.5 if a[1] < b[1] and a[1] < 1.5 else .5)) / 4; p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); flat(m, circle(p[0], p[1], .026, 8), .116, 'EMISSIVE', (1, .55, .04), 90)
    if lod == 0: m.box((0, 2.10, 0), (.22, .012, .16), 'GLASS'); m.box((0, 2.08, 0), (.23, .010, .17), 'GALV'); clamps(m, lod, (1.35, 1.75), .036); m.box((0, 1.0, .06), (.09, .14, .05), 'METAL', GREY)
    return m
prop('stblinker', blinker, .6, .1, 2.1, 'sign,arrow,works', 5, [(0, 0, .06, .06, 0, 2.1)], [(0, 1.55, .5, 5, 2.4, .3, 6, .3)])
def tri(cx, cy, r, down=True, k=.10): # triangle with blunt corners
    P = [Vector((cx + r * cos(a), cy + r * sin(a))) for a in [(-pi / 2 if down else pi / 2) + 2 * pi * i / 3 for i in range(3)]]; o = []
    for i in range(3): p, a, b = P[i], P[i - 1], P[(i + 1) % 3]; o += [tuple(p.lerp(a, k)), tuple(p.lerp(b, k))]
    return o
def ststop(lod):
    m = M(); post(m, 2.55, .030, lod); c = (0, 2.12); a, b, d = tri(*c, .50), tri(*c, .465), tri(*c, .425); band(m, a, b, SZ, 'METAL', RED); band(m, b, d, SZ, 'METAL', W1); flat(m, d, SZ, col=RED); sheet(m, a, SZ - .005, RED); clamps(m, lod, (2.0, 2.28))
    text(m, '止まれ', 0, 2.225, SZ + .010, .50, .17)
    if lod == 0: text(m, 'STOP', 0, 2.075, SZ + .010, .20, .065)
    return m
def limit(v):
    def f(lod):
        m = M(); post(m, 2.65, .030, lod); n = [28, 12][lod]; o, i = circle(0, 2.3, .30, n), circle(0, 2.3, .235, n); band(m, o, i, SZ, 'METAL', RED); flat(m, i, SZ); sheet(m, o, SZ - .005, RED); clamps(m, lod, (2.15, 2.45)); text(m, str(v), 0, 2.3, SZ + .010, .34 if v < 100 else .39, .23, BLUE); return m
    return f
prop('ststop', ststop, .45, .08, 2.6, 'sign,stop', 5, [(0, 0, .05, .05, 0, 2.5)])
for v in (30, 40, 50, 60, 80, 100): prop(f'stlimit{v}', limit(v), .3, .08, 2.65, f'sign,limit,limit{v}', 5, [(0, 0, .05, .05, 0, 2.6)])
def arrow(kind): # round blue signs: straight on, turn, keep left; and the one-way board
    def f(lod):
        m = M(); post(m, 2.65, .030, lod); clamps(m, lod, (2.2, 2.42)); n = [28, 12][lod]
        if kind == 'way': o = rrect(0, 2.3, .40, .15, .03, 1); i = rrect(0, 2.3, .385, .135, .03, 1); flat(m, [(-.30, 2.265), (.10, 2.265), (.10, 2.21), (.30, 2.3), (.10, 2.39), (.10, 2.335), (-.30, 2.335)], SZ + .010)
        else: o, i = circle(0, 2.3, .30, n), circle(0, 2.3, .283, n)
        P = {'up': [(0, 2.10), (0, 2.42)], 'left': [(.09, 2.12), (.09, 2.24), (.05, 2.31), (-.14, 2.32)], 'right': [(-.09, 2.12), (-.09, 2.24), (-.05, 2.31), (.14, 2.32)], 'keep': [(.14, 2.44), (-.10, 2.20)]}.get(kind)
        if P: flat(m, stroke(P, .034, .095), SZ + .010)
        band(m, o, i, SZ, 'METAL', W1); flat(m, i, SZ, col=BLUE); sheet(m, o, SZ - .005, W1); return m
    return f
for n, k in (('stdirup', 'up'), ('stdirleft', 'left'), ('stdirright', 'right'), ('stkeepleft', 'keep'), ('stoneway', 'way')): prop(n, arrow(k), .4 if k == 'way' else .3, .08, 2.65, f'sign,arrow,{k}', 5, [(0, 0, .05, .05, 0, 2.6)])
DEER = [(-.17, -.20), (-.14, -.20), (-.11, -.07), (-.06, -.03), (.04, -.04), (.08, -.10), (.13, -.19), (.16, -.18), (.12, -.07), (.13, .02), (.17, .09), (.225, .10), (.235, .125), (.18, .165), (.19, .23), (.165, .18), (.13, .235), (.14, .165), (.105, .12), (.05, .055), (-.10, .055), (-.16, .035), (-.19, -.01), (-.15, -.04), (-.16, -.10)]
def warn(kind):
    def f(lod):
        m = M(); post(m, 2.75, .030, lod); clamps(m, lod, (2.05, 2.5)); y = 2.28; sq = lambda r: [p for a in (-90, 0, 90, 180) for p in [(r * cos(math.radians(a - 5)) , y + r * sin(math.radians(a - 5))), (r * cos(math.radians(a + 5)), y + r * sin(math.radians(a + 5)))]]; o, a, i = sq(.46), sq(.44), sq(.415); band(m, o, a, SZ, 'METAL', YEL); band(m, a, i, SZ, 'METAL', BLK, 0); flat(m, i, SZ, col=YEL); sheet(m, o, SZ - .005, YEL); z = SZ + .010; K = dict(col=BLK, par=0); T = lambda P: [(a, b + y) for a, b in P]
        if kind in ('curvel', 'curver'): s = 1 if kind == 'curver' else -1; flat(m, stroke(T([(-.08 * s, -.24), (-.08 * s, -.02), (-.04 * s, .07), (.05 * s, .14)]), .032, .10), z, **K)
        elif kind == 'deer': flat(m, T(DEER), z, **K); lod == 0 and [flat(m, stroke(T(p), .009), z, **K) for p in ([(.15, .21), (.13, .29), (.17, .33)], [(.135, .27), (.09, .30)], [(.17, .20), (.21, .28), (.25, .30)])]
        elif kind == 'rock': flat(m, T([(-.26, -.17), (.05, -.17), (-.03, -.03), (-.09, .04), (-.12, .19), (-.20, .22), (-.24, .02)]), z, **K); [flat(m, T(circle(a, b, r, [7, 5][lod], a * 9)), z, **K) for a, b, r in ((.05, .10, .045), (.12, .0, .035), (.17, -.12, .055), (.0, .20, .03))]
        else:
            flat(m, T([(-.13, .02), (-.12, .10), (-.075, .115), (-.05, .19), (.05, .19), (.075, .115), (.12, .10), (.13, .02), (.09, .02), (.085, -.015), (.045, -.015), (.04, .02), (-.04, .02), (-.045, -.015), (-.085, -.015), (-.09, .02)]), z, **K)
            for s in (-.075, .075): flat(m, stroke(T([(s, -.03), (s + .03, -.07), (s - .03, -.13), (s + .03, -.19), (s, -.23)]), .013), z, **K)
        return m
    return f
for n, k in (('stwcurvel', 'curvel'), ('stwcurver', 'curver'), ('stwdeer', 'deer'), ('stwrock', 'rock'), ('stwslip', 'slip')): prop(n, warn(k), .46, .08, 2.75, f'sign,warning,{k}', 5, [(0, 0, .05, .05, 0, 2.7)])
def guide(lod):
    m = M(); n = [14, 7][lod]; g = (.55, .56, .55); m.cyl((0, -.4, 0), (0, 6.4, 0), .10, .08, n, 'METAL', g); [m.cyl((0, y, 0), (3.5, y, 0), .042, .038, [8, 4][lod], 'METAL', g) for y in (5.35, 6.15)]; o = rrect(2.2, 5.75, 1.4, .80, .08, [3, 1][lod]); i = rrect(2.2, 5.75, 1.36, .76, .07, [3, 1][lod]); z = .075
    band(m, o, i, z, 'METAL', W1); flat(m, i, z, col=BLUE); sheet(m, o, z - .005, BLUE, t=.03); q = z + .015
    flat(m, stroke([(2.2, 5.10), (2.2, 6.05)], .05, .16), q); flat(m, stroke([(2.15, 5.50), (1.62, 5.50)], .042, .13), q); flat(m, stroke([(2.25, 5.50), (2.78, 5.50)], .042, .13), q); [words(m, lod, *a, q, *b) for a, b in ((('銀波', 1.30, 5.80), (.62, .27)), (('港町', 3.12, 5.80), (.62, .27)), (('首都中央', 1.45, 6.27), (.95, .22)))]
    if lod == 0: [text(m, *a, q, *b) for a, b in ((('Ginpa', 1.30, 5.60), (.5, .10)), (('Minato', 3.12, 5.60), (.5, .10)), (('Shuto Central', 1.45, 6.10), (.75, .09)))]; flat(m, rrect(3.10, 6.25, .24, .16, .03, 1), q); flat(m, rrect(3.10, 6.25, .215, .135, .02, 1), q + .008, col=BLUE); text(m, '86', 3.10, 6.25, q + .018, .3, .17); [m.box((x, 5.75, .035), (.03, .72, .015), 'GALV') for x in (1.3, 3.1)]
    m.box((0, .05, 0), (.24, .08, .24), 'CONCRETE', (.5, .5, .5)); return m
prop('stguide', guide, .2, .2, 6.6, 'sign,guide', 0, [(0, 0, .11, .11, 0, 6.5)])
def mpanel(m, cx, cy, w, h, z, lines, lod, col=GRN, arrow=None, exitno=None): # green motorway board with lettering; lines: (text, dx, dy, width, height)
    o = rrect(cx, cy, w, h, .14, [3, 1][lod]); i = rrect(cx, cy, w - .05, h - .05, .11, [3, 1][lod]); band(m, o, i, z, 'METAL', W1, 7); flat(m, i, z, col=col, par=7); sheet(m, o, z - .005, col, t=.05)
    for t, dx, dy, tw, th in lines if lod == 0 else lines[:1] if len(lines) < 3 else lines[:2]: words(m, lod, t, cx + dx, cy + dy, z + .016, tw, th, par=9)
    if arrow: flat(m, stroke([(cx + a, cy + b) for a, b in arrow], .075, .22), z + .016, par=9)
    if exitno: o = rrect(cx - w + .65, cy + h + .28, .65, .26, .05, 1); flat(m, o, z, col=col, par=7); sheet(m, o, z - .005, col, t=.05); words(m, lod, exitno, cx - w + .65, cy + h + .28, z + .016, 1.0, .28, par=9)
    if lod == 0: [m.box((cx + s * w * .62, cy, z - .09), (.04, h - .08, .04), 'GALV') for s in (-1, 1)]
def mway(lod):
    m = M()
    for x in (-1.7, 1.7): m.box((x, 2.0, 0), (.09, 2.4, .11), 'GALV'); m.box((x, .02, 0), (.28, .12, .28), 'CONCRETE', (.5, .5, .5))
    mpanel(m, 0, 3.6, 2.5, 1.35, .26, [('港町', -.45, .60, 1.7, .62), ('出口 2km', -.45, -.62, 1.9, .42), ('Minatomachi', -.45, .12, 1.7, .22), ('EXIT', -.45, -1.05, .6, .16)], lod, arrow=[(1.35, -.75), (1.35, -.1), (1.85, .55)], exitno='出口 12'); return m
prop('stmway', mway, 2.5, .3, 5.4, 'sign,motorway', 0, [(-1.7, 0, .12, .14, 0, 4.4), (1.7, 0, .12, .14, 0, 4.4)])
def gantry(span): # truss over the carriageway; clear height 5.6 m
    def f(lod):
        m = M(); s = span / 2; g = ('METAL', (.52, .54, .54), 0); y0, y1 = 6.35, 7.65; c = [8, 4][lod]
        for x in (-s, s):
            for z in (-.55, .55): m.cyl((x, -.4, z), (x, y1, z), .15, .13, [10, 5][lod], *g)
            m.box((x, .10, 0), (.55, .16, 1.0), 'CONCRETE', (.55, .55, .54))
            for k in range([4, 1][lod]): a, b = 1.0 + k * 1.35, 2.35 + k * 1.35; m.cyl((x, a, -.55), (x, b if lod == 0 else 5.5, .55), .045, .045, c, *g, caps=False)
        for y in (y0, y1):
            for z in (-.55, .55): m.cyl((-s, y, z), (s, y, z), .075, .075, [8, 4][lod], *g, caps=False)
        n = round(span / ([2, 3][lod]))
        for k in range(n):
            a, b = -s + span * k / n, -s + span * (k + 1) / n; u = k & 1
            for z in (.55, -.55) if lod == 0 else (.55,): m.cyl((a, y1 if u else y0, z), (b, y0 if u else y1, z), .038, .038, [5, 3][lod], *g, caps=False)
            if lod == 0: m.cyl((a, y1, -.55), (a, y1, .55), .03, .03, 4, *g, caps=False); k & 1 and m.cyl((a, y0, -.55), (a, y0, .55), .03, .03, 4, *g, caps=False)
        if lod == 0: m.box((0, y0 + .02, -.05), (s - .3, .02, .32), 'GALV')
        W = [(-span * .235, 0), (span * .20, 3)] if span < 30 else [(-span * .32, 0), (0, 1), (span * .30, 3)]
        for x, l in W: m.box((x, 7.0, .79), (2.6, 1.30, .03), 'METAL', GREY, skip='f'); pic(m, 3, l, x, 7.0, .825, 2.6, 1.30, 16); lod == 0 and [m.box((x + s2 * 1.6, 7.0, .70), (.04, 1.2, .05), 'GALV') for s2 in (-1, 1)]
        if lod == 0:
            for x, *_ in W: [m.box((x + q, 5.55, 1.30), (.22, .05, .07), 'METAL', GREY) or m.cyl((x + q, 5.62, 1.25), (x + q, 6.30, .60), .022, .022, 4, 'GALV', caps=False) or flat(m, [(x + q - .18, 5.52), (x + q + .18, 5.52), (x + q + .18, 5.58), (x + q - .18, 5.58)], 1.228, 'EMISSIVE', (.9, .95, 1), 60, True) for q in (-1.1, 1.1)]
        return m
    return f
for sp in (24, 34): prop(f'stgantry{sp}', gantry(sp), sp / 2 + .2, .9, 8.3, f'gantry,motorway,span{sp}', 0, [(s * sp / 2, 0, .35, .8, 0, 7.7) for s in (-1, 1)] + [(0, 0, sp / 2, .6, 6.2, 7.8)], [(x * sp, 5.3, 2.0, 22, 24, 26, 9, .3) for x in ((-.235, .20) if sp < 30 else (-.32, 0, .30))])
def kmpost(lod):
    m = M(); post(m, 1.55, .026, lod); o = rrect(0, 1.28, .16, .24, .02, 1); i = rrect(0, 1.28, .15, .23, .02, 1); band(m, o, i, .055, 'METAL', W1); flat(m, i, .055, col=GRN); sheet(m, o, .050, GRN); text(m, '86', 0, 1.32, .065, .22, .17); lod == 0 and text(m, '.4', 0, 1.13, .065, .10, .08); return m
prop('stkmpost', kmpost, .16, .07, 1.55, 'sign,motorway,km', 4, [(0, 0, .05, .05, 0, 1.5)])
TX = [-13.5 + 5.4 * k for k in range(6)]; TI = [-16.2 + 5.4 * k for k in range(7)]
def toll(lod):
    m = M(); st = ('METAL', (.62, .64, .65), 0); h = 5.55
    for i, x in enumerate(TI): # islands with bumper noses, booths, columns
        w = .9; ends = 7.6
        if lod == 2: m.box((x, .5, 0), (w, .5, 5), 'CONCRETE', (.6, .6, .58), skip='db'); m.box((x, 3, 0), (.3, 2.6, .5), *st, skip='dub'); continue
        P = [(x - w, -ends + .9), (x - w * .5, -ends), (x + w * .5, -ends), (x + w, -ends + .9), (x + w, ends - .9), (x + w * .5, ends), (x - w * .5, ends), (x - w, ends - .9)]
        m.poly([(a, .22, b) for a, b in P[::-1]], 'CONCRETE', (.62, .62, .60)); [m.poly([(a[0], -.3, a[1]), (a[0], .22, a[1]), (b[0], .22, b[1]), (b[0], -.3, b[1])], 'CONCRETE', (.70, .70, .66)) for a, b in zip(P, P[1:] + P[:1])]
        for z in (-3.9, 3.9): m.box((x, 2.85, z), (.19, 2.72, .19), *st)
        for s in (-1, 1): # nose of the island: crash blocks with stripes
            m.box((x, .68, s * 6.3), (.55, .46, .75), 'METAL', YEL, 2)
            for k in range([4, 0][lod]): m.poly([(x + a, b, s * (7.05 + .016)) for a, b in ((-.55 + k * .28, .24), (-.41 + k * .28, .24), (-.27 + k * .28 - .05, 1.12), (-.41 + k * .28 - .05, 1.12))][::s], 'METAL', BLK)
            m.cyl((x, 1.14, s * 6.3), (x, 1.36, s * 6.3), .11, .10, [10, 5][lod], 'EMISSIVE', (1, .5, .04), 70)
        if 0 < i: # the booth serves the lane on its left
            m.box((x, .75, .3), (.62, .55, 1.25), 'METAL', (.80, .81, .80)); m.box((x, 1.80, .3), (.60, .52, 1.23), 'GLASS'); m.box((x, 2.42, .3), (.72, .11, 1.36), 'METAL', (.12, .30, .22))
            if lod == 0: [m.box((x + a * .61, 1.80, .3 + b), (.025, .52, .03), 'METAL', (.80, .81, .80)) for a in (-1, 1) for b in (-1.22, -.35, .5, 1.22)]; m.box((x, 2.27, .3), (.30, .02, .8), 'EMISSIVE', (.9, .95, 1), 60); m.box((x - .66, 1.32, .1), (.06, .03, .35), 'GALV')
        if i < 6: # machine, open barrier arm and lane signal on the right hand side of the lane's left island
            hx = x + .65; m.box((hx, .75, -3.2), (.16, .53, .20), 'METAL', (.75, .55, .05), 1); m.box((hx, 2.98, -3.2), (.022, 1.70, .05), 'METAL', W1, 3); m.box((x + .45, .85, -1.7), (.25, .62, .32), 'METAL', (.75, .76, .76))
            if lod == 0: [m.box((hx, 1.7 + k * .62, -3.2), (.024, .16, .052), 'METAL', RED, 3) for k in range(5)]; m.box((x + .62, 1.75, 2.6), (.07, .30, .22), 'METAL', BLK); m.cyl((x + .62, .22, 2.6), (x + .62, 1.5, 2.6), .04, .04, 8, 'GALV'); flat(m, rrect(x + .62, 1.75, .05, .24, 0, 0), 2.836, 'EMISSIVE', (.1, 1, .5), 50)
    W = 18.4 # roof with a curved front edge
    sec = [(-5.6, h + .10), (5.2, h + .10), (6.1, h + .45), (6.1, h + .75), (5.4, h + 1.15), (-5.0, h + 1.35), (-5.6, h + .9)] if lod < 2 else [(-5.6, h + .1), (5.8, h + .1), (6.1, h + .8), (-5.2, h + 1.3)]
    sweep(m, sec, -W, W, 'METAL', (.74, .76, .77)); lod < 2 and m.box((0, h + .60, 6.115), (W, .06, .02), 'EMISSIVE', (.10, .75, .45), 40)
    if lod == 0:
        for k in range(24): m.box((-W + .8 + k * 1.6, h + .115, 0), (.03, .03, 5.3), 'METAL', (.5, .52, .53), skip='u')
        for x in TI: m.box((x, h + 1.45, -1), (.5, .22, .7), 'METAL', (.6, .62, .62))
    for k, x in enumerate(TX): # lane boards and lights under the roof
        etc = k not in (2, 5); col = (.20, .03, .34) if etc else GRN; m.box((x, h + .62, 6.30), (1.45, .50, .06), 'METAL', col, 8)
        if lod < 2:
            m.box((x, h + .085, .5), (.12, .03, 3.2), 'EMISSIVE', (.92, .96, 1), 80, skip='u'); text(m, 'ETC' if etc else '一般', x - .30 if lod == 0 else x, h + .72 if lod == 0 else h + .62, 6.38, 1.5, .48 if lod == 0 else .6, W1, par=14)
            if lod == 0: text(m, '専用' if etc else 'ALL VEHICLES', x - .30, h + .27, 6.38, 1.2, .20, W1, par=14); text(m, str(k + 1), x + 1.0, h + .62, 6.38, .5, .5, (.95, .75, .10), par=14); m.box((x, h - .05, 2.5), (.45, .12, .10), 'METAL', GREY)
    if lod < 2: text(m, '港町料金所  MINATO TOLL GATE', 0, h + 1.75, 5.2, 14, .72, W1, 'EMISSIVE', 40); m.box((0, h + 1.36, 5.13), (7.2, .05, .06), 'METAL', GREY); [m.box((-6.6 + k * 2.2, h + 1.5, 4.95), (.03, .35, .03), 'METAL', GREY) for k in range(7 if lod == 0 else 0)]
    return m
prop('sttoll', toll, 18.4, 7.7, 7.4, 'toll', 0, [(x, 0, .9, 7.6, 0, 2.5) for x in TI] + [(0, 0, 18.4, 6, 5.6, 7)], [(x, 5.4, .5, 60, 64, 68, 18, .6) for x in (-13.5, -4.5, 4.5, 13.5)], kind='landmark', lods=3)
def etcarm(lod):
    m = M(); m.box((1.72, .78, 0), (1.68, .05, .022), 'METAL', W1, 3)
    for k in range(5): m.box((.35 + k * .66, .78, 0), (.16, .053, .025), 'METAL', RED, 3)
    if lod == 0: text(m, 'STOP', 1.72, .93, .02, .5, .13, RED); m.box((1.72, .93, 0), (.32, .10, .012), 'METAL', W1, 3); m.cyl((0, .78, -.06), (0, .78, .06), .09, .09, 12, 'METAL', BLK)
    return m
prop('stetcarm', etcarm, 1.7, .05, 1.0, 'toll,barrier', 3, [(1.72, 0, 1.7, .05, .7, .9)])
def cushion(lod): # stands at the nose of a fork, the traffic comes from +z
    m = M(); n = [9, 4][lod]
    for k in range(3):
        z = .9 - k * .95; w = .50 + k * .10; P = [(w * cos(a), z + (.45 if k == 0 else .06) * sin(a)) for a in [pi * i / n for i in range(n + 1)]] + [(-w, z - .86), (w, z - .86)]; m.mesh([(a, y, b) for y in (.06, 1.05) for a, b in P], [((i + 1) % len(P), i, len(P) + i, len(P) + (i + 1) % len(P)) for i in range(len(P))][:: 1], 'METAL', YEL, 2, False); m.poly([(a, 1.05, b) for a, b in P[::-1]], 'METAL', YEL, 2)
        if lod == 0: ring(m, (0, .06, z - .4), .3, .05, 10, 4, *RB)
    for k in range([5, 3][lod]): # chevrons bent round the nose
        N = [8, 4][lod]; t = 1.0 / [5, 3][lod]; y = .10 + k * .19 if lod == 0 else .10 + k * .32; A = [pi * i / N for i in range(N + 1)]; F = lambda a, dy: V(.512 * cos(a), min(1.04, max(.07, y + .30 * (1 - abs(cos(a))) - .08 + dy)), .9 + .465 * sin(a))
        for i in range(N): m.poly([F(A[i + 1], 0), F(A[i], 0), F(A[i], [.09, .16][lod]), F(A[i + 1], [.09, .16][lod])], 'METAL', BLK)
    m.box((0, 1.22, .55), (.05, .18, .05), 'METAL', GREY); m.cyl((0, 1.36, .50), (0, 1.36, .62), .13, .13, [14, 6][lod], 'EMISSIVE', (1, .5, .03), 60)
    if lod == 0: ring(m, (0, 1.36, .62), .14, .018, 14, 4, 'METAL', BLK, axis='z'); m.box((0, .03, -.1), (.68, .03, 1.5), 'GALV')
    return m
prop('stcushion', cushion, .72, 1.55, 1.5, 'cushion,motorway,fork', 9, [(0, -.1, .7, 1.45, 0, 1.05)], [(0, 1.36, 1.0, 7, 3.4, .3, 7, .15)])
def delin(lod):
    m = M(); n = [12, 6][lod]; m.cyl((0, -.3, 0), (0, .95, 0), .042, .038, n, 'METAL', W1); m.cyl((0, .80, 0), (0, .90, 0), .044, .044, n, 'METAL', BLK, caps=False)
    for s in (1, -1): flat(m, circle(0, .72, .055, [12, 6][lod]), s * .062, 'EMISSIVE', (1, .55, .06), 14, s < 0); m.cyl((0, .72, s * .02), (0, .72, s * .056), .062, .062, n, 'METAL', GREY)
    return m
prop('stdelin', delin, .06, .06, .95, 'delineator', 3)
def chev(s):
    def f(lod):
        m = M(); [post(m, 1.62, .026, lod, x) for x in (-.55, .55)]; o = rrect(0, 1.2, .80, .30, .03, 1); z = .055; flat(m, o, z, col=(.72, .03, .02), par=7); sheet(m, o, z - .005, RED); [clamps(m, lod, (1.05, 1.35), .026, x) for x in (-.55, .55)]
        for k in range(3): x = -.52 * s + k * .47 * s; flat(m, [(x - .10 * s, .95), (x + .10 * s, .95), (x + .28 * s, 1.2), (x + .10 * s, 1.45), (x - .10 * s, 1.45), (x + .08 * s, 1.2)], z + .012, par=9)
        return m
    return f
prop('stchevr', chev(1), .8, .07, 1.6, 'sign,chevron,right', 5, [(0, 0, .6, .05, 0, 1.5)]); prop('stchevl', chev(-1), .8, .07, 1.6, 'sign,chevron,left', 5, [(0, 0, .6, .05, 0, 1.5)])
def median(lod):
    m = M(); P = [(.30, 0), (.30, .08), (.17, .30), (.10, .86), (.085, .90), (-.085, .90), (-.10, .86), (-.17, .30), (-.30, .08), (-.30, 0)]; P = P if lod == 0 else [P[k] for k in (0, 1, 2, 3, 6, 7, 8, 9)]; sweep(m, P, -1.99, 1.99, 'CONCRETE', (.62, .62, .60))
    if lod == 0:
        for x in (-1.2, 1.2): [m.box((x, .035, s * .27), (.16, .038, .045), *RB, skip='u') for s in (-1, 1)]
        for s in (-1, 1): [m.box((x, .62, s * .135), (.05, .035, .012), 'EMISSIVE', (1, .55, .06), 10) for x in (-1, 1)]
    return m
prop('stmedian', median, 2, .3, .9, 'barrier,median,row4', 0, [(0, 0, 2, .2, 0, .9)])
def noise(lod):
    m = M(); g = ('METAL', (.50, .53, .54), 0); [m.box((x, 2.0, 0), (.055, 2.05, .09), *g) for x in ((-1.94, 1.94) if lod else (-1.94, 1.94))]; m.box((0, .10, 0), (1.99, .32, .11), 'CONCRETE', (.62, .62, .60)); m.box((0, 1.35, -.01), (1.88, .92, .05), 'METAL', (.60, .64, .60))
    for y in (2.30, 3.15, 3.97): m.box((0, y, 0), (1.88, .035, .045), *g)
    for a, b in ((2.335, 3.115), (3.185, 3.935)):
        for s in (1, -1): flat(m, rrect(0, (a + b) / 2, 1.88, (b - a) / 2, 0, 0), s * .008, 'GLASS', (1, 1, 1), 0, s < 0)
    for k in range([10, 0][lod]): y = .52 + k * .19; m.box((0, y, .047), (1.86, .016, .012), 'METAL', (.42, .46, .43)); m.box((0, y, -.068), (1.86, .016, .010), 'METAL', (.42, .46, .43))
    if lod == 0: [m.box((x, 3.55, 0), (.018, .39, .02), *g) for x in (-.63, .63)]; [m.box((x, 2.72, 0), (.018, .39, .02), *g) for x in (-.63, .63)]
    return m
prop('stnoise', noise, 2, .12, 4.0, 'barrier,noise,row4', 0)
def rail3(lod):
    m = M(); g = ('GALV', (1, 1, 1), 0); N = [18, 7][lod]; y0, y1 = .34, .86; pr = [(.085 + .040 * cos(2 * pi * 3 * k / N), y0 + (y1 - y0) * k / N) for k in range(N + 1)] if lod == 0 else [(.125 if k & 1 == 0 else .05, y0 + (y1 - y0) * k / 6) for k in range(7)]
    for s in (1, -1): m.mesh([(x, y, z + (0 if s > 0 else -.005)) for z, y in pr for x in (-2, 2)], [((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) if s > 0 else (2 * k + 1, 2 * k, 2 * k + 2, 2 * k + 3)) for k in range(len(pr) - 1)], *g, lod == 0)
    for x in (-1, 1):
        m.cyl((x, -.5, -.06), (x, .90, -.06), .057, .057, [12, 5][lod], *g); lod == 0 and (m.box((x, .60, .015), (.05, .17, .03), *g), [m.cyl((x, y, .12), (x, y, .137), .016, .016, 6, *g) for y in (.515, .685)], m.box((x, .60, .134), (.045, .022, .006), 'EMISSIVE', (1, .6, .1), 8))
    return m
prop('strail3', rail3, 2, .13, .9, 'rail,guardrail,row4', 0, [(0, 0, 2, .12, .3, .88)])
def fence(lod):
    m = M(); w, g = ('METAL', (.80, .81, .78), 0), ('METAL', (.02, .23, .12), 0); n = [10, 4][lod]
    for x in (-.96, .96): m.cyl((x, -.3, 0), (x, .92, 0), .038, .038, n, *g); m.cyl((x, .92, 0), (x, .95, 0), .042, .02, n, *w)
    for y in (.80, .50, .22): m.cyl((-1, y, 0), (1, y, 0), .024, .024, [8, 4][lod], *w, caps=False)
    if lod == 0: [m.cyl((-.72 + k * .24, .23, 0), (-.72 + k * .24, .79, 0), .010, .010, 6, *w, caps=False) for k in range(7)]
    return m
prop('stfence', fence, 1, .05, .95, 'fence,pedestrian,row2', 5)
def bollard(lod): m = M(); rev(m, [(.15, -.3), (.15, .60), (.143, .625), (.12, .64), (.12, .665), (.143, .68), (.15, .70), (.14, .78), (.09, .835), (0, .85)] if lod == 0 else [(.15, -.3), (.15, .72), (.09, .83), (0, .85)], [18, 8][lod], mat='STONE', col=(.55, .54, .53), par=1); return m
prop('stbollard', bollard, .15, .15, .85, 'bollard', 6)
def kerbring(m, R, lod, col=(.58, .57, .55), h=.24, w=.35, mat='STONE', par=1): n = [32, 12][lod]; rev(m, [(R, -.3), (R, h - .04), (R - .04, h), (R - w, h), (R - w, h - .12)] if lod == 0 else [(R, 0), (R, h), (R - w, h)], n, mat=mat, col=col, par=par, smooth=False)
def pine(m, x, z, y, H, rad, lod, r, pads=5): # cloud-pruned pine
    P = [V(x, y - .2, z)]; a = r.uniform(0, 6.28)
    for k in range(4): P.append(P[-1] + V(cos(a + k * 2.2) * H * .10, H / 4, sin(a + k * 2.2) * H * .10))
    for k in range(4 if lod == 0 else 1): (m.cyl(P[k], P[k + 1], .10 * H / 3 * (1 - k * .2), .10 * H / 3 * (.8 - k * .2), 7, 'BARK', (.45, .28, .19), caps=False) if lod == 0 else m.cyl(P[0], P[3], .09 * H / 3, .04, 3, 'BARK', (.45, .28, .19), caps=False))
    for k in range(pads):
        t = .42 + .62 * k / (pads - 1); p = P[min(3, int(t * 4))].lerp(P[min(4, int(t * 4) + 1)], (t * 4) % 1) if t < 1 else P[4]; b = a + k * 2.4; q = rad * (1.05 - .75 * max(0, t - .3)) * (0 if k == pads - 1 else 1); c = p + V(cos(b) * q * .8, 0, sin(b) * q * .8); s = rad * (.95 - .35 * t); lod == 0 and q and m.cyl(p - V(0, .15, 0), c, .035, .02, 4, 'BARK', (.45, .28, .19), caps=False)
        leaves(m, c, (s, s * .42, s), [29, 5][lod], [.23, .52][lod] * rad / .8, PINE, r, True)
GRASS = ('LEAF', (.33, .44, .20), 0)
def mound(m, R, H, lod, k=.24, r=None): n = [36, 12][lod]; rr = [1, .8, .55, .28, 0] if lod == 0 else [1, .5, 0]; rev(m, [(R * q, k - .06 + H * (1 - q * q) ** 1.3 if q < 1 else k - .08) for q in rr], n, mat=GRASS[0], col=GRASS[1], par=0)
def round1(lod):
    m = M(); r = random.Random(41); kerbring(m, 9, lod); lod == 0 and kerbring(m, 8.05, lod, (.50, .49, .47), .36, .30, 'STONE', 3); mound(m, 7.8, 1.15, lod, .36); Y = lambda x, z: .30 + 1.15 * max(0, 1 - (x * x + z * z) / 60.8) ** 1.3
    pine(m, .3, .2, Y(.3, .2), 3.4, 1.15, lod, r, [5, 4][lod]); pine(m, -3.0, 2.2, Y(-3, 2.2), 2.1, .8, lod, r, [4, 2][lod])
    B = [(2.6, 2.9, .85), (3.9, -1.2, .7), (-.6, -3.9, .9), (-4.6, -1.7, .75), (1.6, -2.4, .6), (-.8, 5.3, .7), (5.4, 2.2, .55)]
    for x, z, s in B[:[7, 3][lod]]: leaves(m, (x, Y(x, z) + s * .25, z), (s, s * .72, s), [19, 4][lod], [.30, .60][lod], BUSH if r.random() < .6 else PINE, r, True)
    for x, z, s in ((-1.6, 3.6, .55), (4.4, 4.0, .4), (-3.2, -3.2, .5), (1.9, .9, .45))[:[4, 1][lod]]: blob(m, (x, Y(x, z) + s * .15, z), (s * 1.2, s * .8, s), 'ROCK', (.6, .6, .58), 0, [9, 5][lod], [5, 3][lod], .8)
    return m
def round2(lod):
    m = M(); kerbring(m, 9, lod, (.62, .62, .61), .24, .5, 'CONCRETE', 0); n = [36, 11][lod]; rev(m, [(8.5, .20), (4.4, .26)], n, mat='LEAF', col=(.33, .44, .20)); rev(m, [(4.4, .10), (4.4, .52), (4.3, .56), (0, .56)] if lod == 0 else [(4.4, .1), (4.4, .56), (0, .56)], n, mat='STONE', col=(.36, .36, .38), par=2, smooth=False)
    ring(m, (0, .50, 0), 4.46, .045, n, [4, 3][lod], 'EMISSIVE', (.45, .80, 1), 90); S = ('GALV', (1, 1, 1), 0)
    for k in range(3): # three polished blades that turn round each other
        a0 = 2 * pi * k / 3; N = [14, 5][lod]; L, Rr = [], []
        for i in range(N + 1): t = i / N; a = a0 + t * 2.4; rad = 2.0 * (1 - t) ** .8 + .25 + .9 * sin(pi * t); w = .62 * (1 - t) ** .7 + .06; y = .5 + 7.6 * t; c = V(cos(a) * rad, y, sin(a) * rad); d = V(-sin(a), 0, cos(a)); L.append(c - d * w); Rr.append(c + d * w)
        for s in (0, 1): o = [V(cos(a0 + 2.4 * i / N), 0, sin(a0 + 2.4 * i / N)) * (.05 * s) for i in range(N + 1)]; m.mesh([p + o[i // 2] for i, p in enumerate([q for z in zip(L, Rr) for q in z])], [((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if s == 0 else (2 * i + 1, 2 * i, 2 * i + 2, 2 * i + 3)) for i in range(N)], *S)
        if lod == 0: o = lambda i: V(cos(a0 + 2.4 * i / N), 0, sin(a0 + 2.4 * i / N)) * .05; [m.poly([E[i + 1], E[i], E[i] + o(i), E[i + 1] + o(i + 1)][::d], *S) for E, d in ((L, 1), (Rr, -1)) for i in range(N)]
    lod == 0 and ring(m, (0, 5.0, 0), 1.75, .10, 30, 6, *S); ring(m, (0, 4.895, 0), 1.75, [.05, .09][lod], [30, 10][lod], [5, 3][lod], 'EMISSIVE', (.45, .80, 1), 110)
    if lod == 0: [m.cyl((3.6 * cos(a), .56, 3.6 * sin(a)), (3.6 * cos(a), .66, 3.6 * sin(a)), .10, .09, 8, 'METAL', BLK) or m.poly([(3.6 * cos(a) + .07 * cos(b), .675, 3.6 * sin(a) - .07 * sin(b)) for b in [2 * pi * j / 8 for j in range(8)]], 'EMISSIVE', (.8, .92, 1), 90) for a in [pi / 3 * k + .5 for k in range(6)]]
    return m
def lantern(m, x, y, z, s, lod): # stone lantern, about 2.6 s high
    P = lambda *a: [(r * s, h * s) for r, h in a]; St = dict(mat='STONE', col=(.52, .52, .49), par=1, smooth=False); n = 6 if lod == 0 else 4; c = (x, y, z)
    if lod: rev(m, P((.55, 0), (.2, .32), (.2, 1.34), (.5, 1.56)), n, c, **St); rev(m, P((.27, 1.56), (.27, 1.94)), n, c, 'SHOJI', (1, .82, .55), 40, False); rev(m, P((.8, 2.0), (.14, 2.36), (0, 2.7)), n, c, **St); return
    rev(m, P((.62, -.3), (.62, .16), (.50, .24), (.36, .30)) if lod == 0 else P((.6, -.2), (.4, .3)), n, c, **St); rev(m, P((.36, .30), (.21, .36), (.18, .75), (.22, .80), (.22, .86), (.18, .91), (.20, 1.28), (.28, 1.34)) if lod == 0 else P((.2, .3), (.2, 1.34)), 10 if s > 1 else 6, c, **St)
    rev(m, P((.28, 1.34), (.52, 1.46), (.52, 1.56), (.30, 1.56)) if lod == 0 else P((.28, 1.3), (.5, 1.56), (.3, 1.56)), n, c, **St); rev(m, P((.255, 1.56), (.255, 1.94)), n, c, 'SHOJI', (1, .82, .55), 40, False)
    if s > 1: [m.box((x + .27 * s * cos(a), y + 1.75 * s, z - .27 * s * sin(a)), (.045 * s, .19 * s, .045 * s), 'STONE', (.52, .52, .49), 1, a) for a in [2 * pi * k / 6 for k in range(6)]]
    rev(m, P((.30, 1.94), (.78, 1.98), (.80, 2.07), (.42, 2.24), (.16, 2.36), (.10, 2.38), (.17, 2.48), (.14, 2.58), (0, 2.70)) if lod == 0 else P((.3, 1.94), (.8, 2.03), (.14, 2.36), (0, 2.7)), n, c, **St)
def round3(lod):
    m = M(); r = random.Random(77); kerbring(m, 9, lod, (.5, .5, .48), .26, .4, 'STONE', 3); n = [36, 10][lod]; rev(m, [(8.6, .17), (0, .22)], n, mat='SAND', col=(.80, .78, .72)); Q = [(0, 0, 3.2), (5.0, 2.6, 1.7), (-4.7, 3.4, 1.8), (.9, -5.4, 1.7)]
    for x, z, R in Q: rev(m, [(R, .1), (R * .93, .30), (R * .55, .44), (0, .50)] if lod == 0 else [(R, .1), (0, .5)], [14, 6][lod], (x, 0, z), *GRASS)
    lantern(m, 0, .45, 0, 1.55, lod); lantern(m, 5.0, .42, 2.6, .72, lod); lantern(m, -4.7, .42, 3.4, .72, lod); pine(m, -1.7, -.9, .4, 2.5, .85, lod, r, [4, 2][lod])
    for x, z, s in ((1.7, 1.0, .55), (-1.2, 1.9, .5), (1.1, -5.2, .75), (5.4, 3.4, .45), (-5.4, 2.7, .5))[:[5, 1][lod]]: leaves(m, (x, .45 + s * .2, z), (s, s * .7, s), [17, 4][lod], [.20, .5][lod], BUSH, r, True)
    for x, z, s in ((3.9, -2.2, .7), (4.7, -2.9, .4), (-3.6, -4.2, .75), (-5.9, -1.3, .5), (2.2, 5.6, .55))[:[5, 1][lod]]: blob(m, (x, .22 + s * .25, z), (s, s * .85, s * .8), 'ROCK', (.6, .6, .58), 0, [7, 5][lod], [4, 3][lod], .8)
    if lod == 0: [ring(m, (x, .205, z), R + .28 + k * .3, .035, 18, 3, 'SAND', (.70, .68, .62)) for x, z, R in Q[:1] for k in range(1)]
    return m
for n, f, h, L, t in (('stround1', round1, 5.2, (), 'garden'), ('stround2', round2, 8.1, [(0, 4.6, 0, 40, 60, 75, 16, .6), (0, 1.2, 5.2, 12, 18, 22, 10, .5), (0, 1.2, -5.2, 12, 18, 22, 10, .5)], 'modern'), ('stround3', round3, 4.7, [(0, 3.1, 1.3, 26, 15, 6.5, 13, .3), (0, 3.1, -1.3, 26, 15, 6.5, 13, .3), (5.0, 1.7, 3.3, 8, 4.6, 2, 7, .2), (-4.7, 1.7, 4.1, 8, 4.6, 2, 7, .2)], 'trad')): prop(n, f, 9, 9, h, 'roundabout,' + t, 0, [(0, 0, 7.4, 7.4, 0, 1.3), (0, 0, 9, 3.7, 0, .4), (0, 0, 3.7, 9, 0, .4)], L)
# ============================================================ B) street clutter
def bike(m, lod, col, r, fine=True): # city bicycle along z, leaning a little on its stand
    R = .325; k = ('METAL', (.05, .05, .055), 0); c = ('METAL', col, 0); wh = (.55, -.55)
    if lod: # wheels as flat bands
        for z in wh:
            n = 7 if fine else 5
            for s in (1, -1): a, b = [[V(s * .012, .335 + q * cos(2 * pi * i / n), z + q * sin(2 * pi * i / n)) for i in range(n)] for q in (R, R * .84)]; m.mesh(a + b, [(i, (i + 1) % n, n + (i + 1) % n, n + i)[:: -s] for i in range(n)], *RB, False)
        for a, b, w in (((0, .335, -.55), (0, .55, .42), .022), ((0, .30, -.05), (0, .86, -.20), .018)) + ((((0, .335, .55), (0, .98, .38), .018), ((0, .98, .38), (0, 1.0, .22), .02)) if fine else ()): m.cyl(a, b, w, w, 3, *c, caps=False)
        m.box((0, .90, -.22), (.07, .03, .11), *k, skip='d') if fine else None; m.box((0, .84, .60), (.16, .11, .12), 'METAL', GREY, skip='dlr' if not fine else 'd'); return
    N, t = (18, 4) if fine else (12, 3)
    for z in wh:
        ring(m, (0, .335, z), R - .016, .018, N, t, *RB, axis='x'); fine and ring(m, (0, .335, z), R - .042, .010, N, 3, 'GALV', (1, 1, 1), axis='x')
        for i in range(8 if fine else 5): a = pi * i / (8 if fine else 5); d = V(0, cos(a), sin(a)) * (R - .04); m.cyl(V(0, .335, z) - d, V(0, .335, z) + d, .0025, .0025, 3, 'GALV', caps=False)
        m.cyl((-.05, .335, z), (.05, .335, z), .022, .022, 6, 'GALV'); fine and ring(m, (0, .335, z), R + .022, .022, 9, 3, 'GALV', (1, 1, 1), axis='x', arc=(-.10, .30) if z < 0 else (-.08, .22))
    n = 6 if fine else 4; T = lambda P, w=.014, q=c: m.tube([V(*p) for p in P], w, n, *q)
    T([(0, .62, .40), (0, .40, .16), (0, .30, -.05)], .017); T([(0, .30, -.05), (0, .88, -.22)], .015); T([(0, .80, .37), (0, .52, .10), (0, .48, -.10)], .013) if fine else None; T([(0, .84, .37), (0, .56, .43), (.05, .335, .55)], .015); T([(0, .56, .43), (-.05, .335, .55)], .013)
    for s in (-1, 1): T([(0, .30, -.05), (s * .05, .335, -.55)], .010); fine and T([(0, .72, -.17), (s * .05, .335, -.55)], .009)
    T([(0, .80, .37), (0, 1.0, .33)], .013, ('GALV', (1, 1, 1), 0)); T([(-.26, 1.02, .10), (-.25, 1.03, .24), (-.06, 1.0, .33), (.06, 1.0, .33), (.25, 1.03, .24), (.26, 1.02, .10)] if fine else [(-.26, 1.02, .12), (0, 1.0, .33), (.26, 1.02, .12)], .011, ('GALV', (1, 1, 1), 0)); [m.cyl((s * .26, 1.02, .04), (s * .255, 1.022, .14), .017, .017, 5, *k) for s in (-1, 1)]
    blob(m, (0, .92, -.24), (.085, .035, .13), *k, 8 if fine else 6, 4 if fine else 3); m.box((0, .86, -.24), (.02, .03, .04), *k); W = ('METAL', (.40, .41, .42), 0) # basket
    B0, B1 = [(s * .13, .72, z) for s, z in ((-1, .46), (1, .46), (1, .68), (-1, .68))], [(s * .18, .95, z) for s, z in ((-1, .43), (1, .43), (1, .76), (-1, .76))]
    if fine:
        L = lambda p, q, t: V(*p).lerp(V(*q), t)
        for i in range(4):
            j = (i + 1) % 4; [m.cyl(L(B0[i], B1[i], t), L(B0[j], B1[j], t), .005, .005, 3, *W, caps=False) for t in (0, .33, .66, 1)]; [m.cyl(L(B0[i], B0[j], t), L(B1[i], B1[j], t), .003, .003, 3, *W, caps=False) for t in (0, .2, .4, .6, .8)]
        m.poly([V(*p) for p in B0], *W); m.poly([V(*p) for p in B0[::-1]], *W); m.box((.03, .44, -.30), (.012, .045, .25), 'METAL', GREY); m.cyl((.05, .30, -.05), (.055, .30, -.05), .09, .09, 12, *k); T([(.05, .30, -.05), (.10, .20, .06)], .010, k); T([(-.05, .30, -.05), (-.10, .40, -.16)], .010, k); [m.box((s * .14, .20 if s > 0 else .40, .06 if s > 0 else -.16), (.045, .012, .03), *k) for s in (-1, 1)]
        m.box((0, .715, -.55), (.07, .010, .19), 'GALV'); [T([(s * .06, .71, -.68), (s * .05, .34, -.56)], .006, ('GALV', (1, 1, 1), 0)) for s in (-1, 1)]; m.box((0, .66, -.86), (.03, .025, .012), 'LAMP', (1, .04, .02), 1); m.cyl((0, .70, .52), (0, .70, .58), .03, .036, 8, 'GALV')
    else: [m.poly(q[::s], *W) for i in range(4) for q in [[B0[i], B0[(i + 1) % 4], B1[(i + 1) % 4], B1[i]]] for s in (1, -1)]
    T([(-.04, .30, -.52), (-.13, .01, -.62)], .008, ('GALV', (1, 1, 1), 0))
def lean(q, a): # tilt around the z axis at ground level
    for v in q.v: v.x, v.y = v.x * cos(a) - v.y * sin(a), max(v.x * sin(a) + v.y * cos(a), .002)
def onebike(lod): m = M(); q = M(); bike(q, lod, (.05, .20, .16), None); lean(q, .06); m.add(q); return m
def bikes(lod):
    m = M(); r = random.Random(5)
    for k, c in enumerate(((.55, .56, .55), (.45, .03, .03), (.04, .12, .30), (.70, .66, .50), (.03, .03, .035))): q = M(); bike(q, lod, c, r, False); lean(q, r.uniform(.03, .10)); m.add(q, (-1.24 + k * .62, 0, r.uniform(-.10, .10)), r.uniform(-.09, .09))
    return m
prop('stbike', onebike, .30, .9, 1.05, 'bicycle,clutter', 3, [(0, 0, .15, .85, 0, .9)]); prop('stbikes', bikes, 1.6, 1.0, 1.05, 'bicycle,clutter,group', 4, [(0, 0, 1.5, .85, 0, .9)])
def scooter(lod):
    m = M(); P = ('VPAINT', (.96, .96, .96), 0); K = [(12, 6), (6, 3)][lod]; T = lambda pts, w, q=RB: m.tube([V(*p) for p in pts], w, [7, 3][lod], *q)
    for z in (.62, -.60):
        if lod == 0: ring(m, (0, .235, z), .185, .05, 16, 6, *RB, axis='x'); m.cyl((-.035, .235, z), (.035, .235, z), .135, .135, 14, 'RIM', par=2); m.cyl((-.05, .235, z), (.05, .235, z), .05, .05, 8, 'GALV')
        else: m.cyl((-.045, .235, z), (.045, .235, z), .235, .235, 9, *RB)
    blob(m, (0, .56, -.52), (.17, .20, .42), *P, *K, .75); blob(m, (0, .40, -.30), (.15, .20, .20), 'METAL', DK, 0, *K, .7); m.box((0, .27, .08), (.15, .035, .26), 'METAL', DK); m.box((0, .235, .08), (.13, .02, .28), *P)
    blob(m, (0, .60, .42), (.21, .35, .075), *P, *K, .7); blob(m, (0, .44, .62), (.075, .09, .24), *P, *K, .8); T([(0, .30, .60), (0, .95, .36)], .028); blob(m, (0, .97, .37), (.14, .085, .11), *P, *K, .8)
    blob(m, (0, .755, -.42), (.135, .055, .34), *RB, *K, .7); m.box((0, .97, .478), (.075, .045, .012), 'LAMP', (1, 1, 1), 0); m.box((0, .60, -.935), (.08, .035, .012), 'LAMP', (1, .04, .02), 1); T([(-.32, 1.01, .24), (-.12, 1.02, .34), (.12, 1.02, .34), (.32, 1.01, .24)], .014)
    if lod == 0:
        for s in (-1, 1): T([(s * .22, 1.02, .30), (s * .27, 1.20, .27)], .006); m.box((s * .28, 1.22, .265), (.06, .038, .010), *RB); m.box((s * .28, 1.22, .253), (.052, .031, .004), 'GALV', par=1); m.box((s * .16, .80, .478), (.025, .03, .012), 'LAMP', (1, .45, .04), 2); m.box((s * .13, .60, -.93), (.025, .025, .012), 'LAMP', (1, .45, .04), 2); T([(s * .34, 1.0, .20), (s * .24, 1.02, .28)], .019)
        m.cyl((.15, .30, -.35), (.17, .34, -.85), .045, .055, 9, 'GALV'); m.box((0, .78, -.86), (.14, .012, .12), 'GALV'); m.box((0, .42, -.92), (.09, .06, .006), 'METAL', (.82, .84, .80)); T([(-.08, .22, -.20), (-.16, .02, -.26)], .012); m.box((0, 1.06, -.86), (.17, .15, .16), 'METAL', (.05, .05, .055)); m.box((0, .85, -.86), (.05, .07, .05), *RB)
    else: m.box((0, .98, -.86), (.17, .19, .16), 'METAL', (.05, .05, .055))
    return m
prop('stscooter', scooter, .35, .95, 1.25, 'scooter,clutter', 3, [(0, 0, .2, .85, 0, 1)])
def aframe(lod):
    m = M(); wd = ('WOOD', (.36, .22, .12), 0)
    for s in (1, -1):
        q = M(); [q.box((x, .47, 0), (.022, .50, .014), *wd) for x in (-.27, .27)]; q.box((0, .93, 0), (.25, .03, .012), *wd); q.box((0, .17, 0), (.25, .02, .012), *wd); flat(q, rrect(0, .55, .25, .36, 0, 0), .006, col=(.025, .055, .045), par=0); flat(q, rrect(0, .55, .25, .36, 0, 0), -.008, col=(.05, .05, .05), par=0, back=True)
        if lod == 0: text(q, '本日の珈琲', 0, .80, .017, .42, .09, (.85, .82, .70), par=0); text(q, '¥420', 0, .64, .017, .24, .08, (.90, .62, .15), par=0); [text(q, t, 0, y, .017, .36, .055, (.80, .80, .78), par=0) for t, y in (('チーズケーキ', .51), ('営業中', .41))]; flat(q, stroke([(-.18, .33), (.18, .33)], .004), .017, col=(.8, .5, .5), par=0); flat(q, [(-.05, .22), (.05, .22), (.065, .29), (-.065, .29)], .017, col=(.8, .8, .75), par=0)
        else: flat(q, rrect(0, .80, .18, .035, 0, 0), .022, col=(.55, .53, .46), par=0); flat(q, rrect(0, .5, .15, .05, 0, 0), .022, col=(.42, .42, .40), par=0)
        for v in q.v: v.y, v.z = v.y * .975 , v.z + (.98 - v.y) * .24
        m.add(q, (0, 0, 0), 0 if s > 0 else pi)
    m.box((0, .945, 0), (.25, .012, .03), 'GALV') if lod == 0 else None; return m
prop('staframe', aframe, .3, .25, .97, 'sign,shop,clutter', 2)
def pots(lod):
    m = M(); r = random.Random(9); x = -1.05
    for k in range(6):
        s = r.uniform(.12, .19); h = s * r.uniform(1.4, 1.9); z = r.uniform(-.06, .06); x += s; c = [(.45, .17, .08), (.50, .48, .44), (.10, .16, .28), (.42, .15, .07), (.15, .15, .15), (.55, .52, .45)][k]; n = [14, 6][lod]; rev(m, [(s * .72, 0), (s, h * .86), (s * 1.08, h * .87), (s * 1.08, h), (s * .92, h), (s * .90, h - .04), (0, h - .04)] if lod == 0 else [(s * .72, 0), (s, h), (0, h)], n, (x, 0, z), 'METAL', c)
        H = r.uniform(.14, .32); leaves(m, (x, h + H * .7, z), (s * 1.25, H, s * 1.2), [34, 8][lod], [.065, .15][lod], (.30 * r.uniform(.8, 1.2), .46, .17), r); lod == 0 and k in (0, 2, 3, 5) and flowers(m, (x, h + H * .7, z), (s * 1.36, H * 1.1, s * 1.32), 12, [(.75, .10, .16), 0, (.80, .72, .20), (.70, .30, .60), 0, (.85, .80, .80)][k], r); x += s + .05
    return m
prop('stpots', pots, 1.1, .22, .75, 'plants,clutter', 2)
def trash(lod):
    m = M(); r = random.Random(12); C = [(.62, .63, .62), (.66, .66, .60), (.05, .05, .055), (.60, .62, .64), (.35, .45, .55), (.62, .63, .62), (.05, .05, .055)]
    for k, (x, y, z, s) in enumerate(((-.62, .20, .05, .27), (-.12, .22, -.10, .30), (.42, .20, .02, .27), (.85, .17, .06, .22), (-.35, .52, -.05, .24), (.18, .54, -.04, .25), (-.95, .15, .0, .19))):
        q = M(); blob(q, (0, 0, 0), (s, s * .85, s * .9), 'METAL', C[k], 0, [10, 5][lod], [6, 3][lod], .85)
        for v in q.v: d = 1 + (r.uniform(-.10, .10) if lod == 0 and abs(v.y) < s * .8 else 0); v.x *= d; v.z *= d
        if lod == 0: q.cyl((0, s * .78, 0), (.01, s * 1.0, 0), .035, .015, 6, 'METAL', C[k]); q.cyl((.01, s * .98, 0), (-.03, s * 1.18, .02), .012, .05, 6, 'METAL', C[k])
        m.add(q, (x, max(y, s * .85), z), r.uniform(0, 6))
    N = [(12, 6), (5, 2)][lod]; H = lambda x, z: .84 * max(0, 1 - (abs(x) / 1.32) ** 2.4) * max(0, 1 - (abs(z) / .62) ** 2.6) + .03 + .02 * sin(x * 9 + z * 5); G = ('METAL', (.02, .17, .33), 0)
    if lod == 0: # a blue net thrown over the heap
        X = [-1.25 + 2.5 * i / 14 for i in range(15)]; Z = [-.58 + 1.16 * i / 8 for i in range(9)]
        for x in X: m.tube([V(x, H(x, z), z) for z in Z], .006, 3, *G)
        for z in Z: m.tube([V(x, H(x, z), z) for x in X[::1]], .006, 3, *G)
    else: m.tube([V(x, H(x, .1), .1) for x in (-1.2, -.6, 0, .6, 1.2)], .02, 3, *G); m.tube([V(x, .05, .56) for x in (-1.2, 0, 1.2)], .02, 3, *G)
    return m
prop('sttrash', trash, 1.25, .6, .9, 'rubbish,clutter', 3, [(0, 0, 1.1, .4, 0, .7)])
def crates(lod):
    m = M(); r = random.Random(3); C = [(.60, .42, .02), (.55, .05, .04), (.03, .16, .42), (.60, .42, .02), (.04, .30, .12)]
    for i, (x, z, n) in enumerate(((-.30, 0, 4), (.24, .02, 3), (.05, -.38, 2))):
        for k in range(n):
            q = M(); c = C[(i * 2 + k) % 5]; a, b, h = .235, .165, .13; q.box((0, .012, 0), (a - .012, .012, b - .012), 'METAL', c)
            if lod: q.box((0, h, 0), (a, h - .006, b), 'METAL', c, skip='u'); q.box((0, h * .9, 0), (a - .01, .01, b - .01), 'METAL', tuple(v * .4 for v in c), skip='lrfbd')
            else:
                for s in (-1, 1): [q.box((0, y, s * b), (a, w, .008), 'METAL', c) for y, w in ((.03, .03), (.135, .018), (.235, .024))]; [q.box((s * a, y, 0), (.008, w, b), 'METAL', c) for y, w in ((.03, .03), (.135, .018), (.235, .024))]; [q.box((s * a, .13, t * b), (.014, .128, .014), 'METAL', c) for t in (-1, 1)]
                if k == n - 1: [q.cyl((px, .025, pz), (px, .20, pz), .036, .036, 5, 'GLASS') or q.cyl((px, .20, pz), (px, .27, pz), .030, .013, 5, 'GLASS') for px in (-.15, -.0, .15) for pz in (-.07, .06)]
            m.add(q, (x + r.uniform(-.015, .015), k * .262, z), r.uniform(-.06, .06))
    return m
prop('stcrates', crates, .55, .55, 1.05, 'crates,clutter', 3, [(-.03, -.1, .5, .4, 0, .8)])
def postbox(lod):
    m = M(); R = ('METAL', (.60, .025, .02), 0); n = [22, 9][lod]; rev(m, [(.24, 0), (.24, .10), (.20, .13), (.195, 1.06), (.225, 1.08), (.225, 1.12), (.20, 1.14), (.20, 1.24), (.235, 1.26), (.235, 1.29), (.17, 1.36), (.08, 1.40), (0, 1.41)] if lod == 0 else [(.24, 0), (.2, .12), (.2, 1.24), (.235, 1.27), (0, 1.41)], n, mat=R[0], col=R[1]); m.box((0, 1.165, .195), (.10, .035, .025), *R); flat(m, rrect(0, 1.165, .08, .014, 0, 0), .2215, col=BLK, par=0)
    if lod == 0:
        m.box((0, .62, .185), (.10, .16, .018), *R); flat(m, rrect(0, .66, .07, .09, 0, 0), .2045, par=0); [flat(m, rrect(0, .71 - k * .028, .055, .004, 0, 0), .2085, col=(.2, .2, .2), par=0) for k in range(4)]; text(m, 'POST', 0, .99, .205, .17, .055, W1, par=0); flat(m, [(-.06, .905), (.06, .905), (.06, .92), (-.06, .92)], .204, par=0); flat(m, [(-.06, .872), (.06, .872), (.06, .887), (-.06, .887)], .204, par=0); flat(m, [(-.008, .82), (.008, .82), (.008, .872), (-.008, .872)], .204, par=0); m.cyl((.06, .50, .20), (.06, .50, .212), .012, .012, 8, 'GALV')
    else: flat(m, rrect(0, .90, .05, .05, 0, 0), .212, par=0)
    return m
prop('stpostbox', postbox, .24, .24, 1.41, 'postbox,old', 7)
def postnew(lod):
    m = M(); R = ('METAL', (.60, .025, .02), 0); m.box((0, .80, 0), (.25, .50, .24), *R); m.box((0, .15, 0), (.07, .16, .10), 'METAL', GREY); m.box((0, .012, 0), (.20, .014, .18), 'METAL', GREY); z = .255
    for x in (-.115, .115): m.box((x, 1.13, .245), (.095, .055, .018), 'GALV'); flat(m, rrect(x, 1.13, .08, .014, 0, 0), .270, col=BLK, par=0)
    flat(m, rrect(0, .92, .20, .10, .01, 1), z, par=0)
    if lod == 0: m.box((0, 1.31, 0), (.262, .014, .255), *R); text(m, '郵便 POST', 0, .985, z + .008, .32, .05, (.60, .025, .02), par=0); [flat(m, rrect(0, .935 - k * .03, .17, .004, 0, 0), z + .008, col=(.3, .3, .3), par=0) for k in range(4)]; m.box((0, .57, .244), (.21, .20, .008), *R); m.cyl((.17, .60, .25), (.17, .60, .265), .014, .014, 8, 'GALV'); flat(m, stroke([(-.03, .50), (.03, .50)], .006), z + .008, par=0); flat(m, stroke([(-.03, .47), (.03, .47)], .006), z + .008, par=0); flat(m, stroke([(0, .42), (0, .47)], .006), z + .008, par=0)
    return m
prop('stpostnew', postnew, .26, .26, 1.33, 'postbox', 7, bevel=.008)
def phone(lod):
    m = M(); f = ('METAL', (.50, .52, .52), 0); w = .45; m.box((0, .04, 0), (.47, .05, .47), 'CONCRETE', (.5, .5, .5)); [m.box((x, 1.12, z), (.025, 1.06, .025), *f) for x in (-w, w) for z in (-w, w)]; m.box((0, 2.22, 0), (.50, .07, .50), 'METAL', (.03, .22, .13)); m.box((0, 2.14, 0), (.40, .012, .40), 'EMISSIVE', (.9, .97, 1), 70)
    for y in (.16, 1.05, 2.08) if lod == 0 else (.16, 2.08): [m.box((0, y, z), (.43, .022, .012), *f) for z in (-w, w)]; [m.box((x, y, 0), (.012, .022, .43), *f) for x in (-w, w)]
    if lod == 0:
        m.box((0, .92, -.28), (.30, .02, .14), *f); m.box((0, 1.22, -.30), (.14, .24, .09), 'METAL', (.03, .30, .16)); m.box((-.07, 1.27, -.195), (.03, .12, .022), 'METAL', BLK); [m.box((.04 + i * .035, 1.20 + j * .032, -.205), (.012, .010, .006), 'METAL', (.6, .6, .6)) for i in range(3) for j in range(4)]; m.box((.07, 1.38, -.206), (.05, .022, .006), 'EMISSIVE', (.3, .9, .5), 20)
        m.tube([V(-.07, 1.17, -.20), V(-.10, 1.02, -.16), V(-.02, .98, -.16), V(.05, 1.08, -.20)], .006, 4, 'METAL', BLK); m.box((.28, 1.1, .452), (.012, .14, .02), 'GALV'); text(m, '公衆電話', -.10, 2.22, .512, .50, .09, par=20); text(m, 'TELEPHONE', .26, 2.22, .512, .28, .05, par=20)
        for x in (-w, w): m.box((x, 1.13, .0), (.008, .9, .012), *f)
    else: m.box((0, 1.15, -.28), (.16, .30, .10), 'METAL', (.03, .30, .16)); flat(m, rrect(0, 2.22, .28, .03, 0, 0), .52, par=20)
    return m
prop('stphone', phone, .5, .5, 2.29, 'phone', 7, [(0, 0, .47, .47, 0, 2.2)], [(0, 1.95, 0, 5, 5.6, 6, 5, .3)])
def bench(lod):
    m = M(); wd = ('WOOD', (.40, .25, .14), 0); n = 4 if lod == 0 else 1
    for k in range(n): m.box((0, .44, -.12 + k * .115 if n > 1 else .05), (.88, .018, .048 if n > 1 else .22), *wd)
    for k in range([3, 1][lod]): m.box((0, .60 + k * .11 if lod == 0 else .71, -.245 - k * .03 if lod == 0 else -.27), (.88, .042 if lod == 0 else .15, .016), *wd)
    for x in (-.68, 0, .68) if lod == 0 else (-.68, .68):
        k = ('METAL', BLK, 0); T = lambda P: m.tube([V(x, *p) for p in P], .020, [6, 3][lod], *k); T([(0, .24), (.41, .23), (.41, -.20), (0, -.24)]); T([(.41, -.20), (.86, -.33)]); lod == 0 and x and T([(.41, .23), (.62, .22), (.64, .0), (.60, -.25)]); lod == 0 and [m.box((x, .008, z), (.04, .010, .04), *k) for z in (.24, -.24)]
    return m
prop('stbench', bench, .9, .33, .88, 'bench', 5, [(0, 0, .88, .28, 0, .7)])
def shelter(lod):
    m = M(); f = ('METAL', (.13, .15, .17), 0); W = 2.1; m.box((0, 2.52, -.05), (W + .15, .05, .85), *f); [m.cyl((x, -.2, -.72), (x, 2.48, -.72), .045, .045, [10, 5][lod], *f) for x in (-W, -.05, W)]
    for a, b in ((-W + .06, -.11), (.01, W - .06)): [m.box(((a + b) / 2, y, -.72), ((b - a) / 2, .022, .018), *f) for y in (.35, 2.1)]; [flat(m, rrect((a + b) / 2, 1.225, (b - a) / 2, .855, 0, 0), -.72 + s * .008, 'GLASS', (1, 1, 1), 0, s < 0) for s in (-1, 1)]
    m.box((W, 1.30, -.05), (.07, .92, .52), *f) # lit poster case at one end
    for s in (1, -1): d = s * .074; q = [(W + d, .46, -.05 + s * .44), (W + d, .46, -.05 - s * .44), (W + d, 2.14, -.05 - s * .44), (W + d, 2.14, -.05 + s * .44)]; u = sign_uv(2, 2 if s > 0 else 0); dx = (u[1][0] - u[0][0]) * .24; m.poly(q, 'SIGN', (1, 1, 1), 26, [(u[0][0] + dx, u[0][1]), (u[1][0] - dx, u[1][1]), (u[2][0] - dx, u[2][1]), (u[3][0] + dx, u[3][1])])
    m.box((0, 2.455, .0), (1.7, .014, .05), 'EMISSIVE', (.92, .96, 1), 90); wd = ('WOOD', (.42, .28, .17), 0)
    if lod == 0:
        [m.box((-.5, .45, -.52 + k * .11), (1.15, .018, .045), *wd) for k in range(3)]; [m.box((x, .22, -.41), (.02, .22, .12), *f) for x in (-1.4, .4)]; flat(m, rrect(-.0, 2.52, .9, .04, 0, 0), .812, col=(.03, .14, .42), par=20); text(m, '港町三丁目 BUS STOP', 0, 2.52, .822, 1.6, .055, par=20)
        post(m, 2.6, .025, 0, -W - .45, .55); flat(m, circle(-W - .45, 2.35, .22, 20), .592, col=(.03, .14, .42), par=8); sheet(m, circle(-W - .45, 2.35, .22, 20), .591, BLUE); text(m, 'バス', -W - .45, 2.35, .602, .28, .14); m.box((-W - .45, 1.45, .60), (.18, .32, .012), 'METAL', W1, 4); [flat(m, rrect(-W - .45, 1.68 - k * .06, .14, .008, 0, 0), .618, col=(.15, .15, .2), par=0) for k in range(9)]; m.box((-W - .45, .05, .55), (.18, .06, .18), 'CONCRETE', (.5, .5, .5))
        m.box((1.0, 1.55, -.700), (.32, .42, .010), 'METAL', W1, 5); [flat(m, rrect(1.0, 1.85 - k * .075, .26, .012, 0, 0), -.684, col=(.2, .25, .4), par=0) for k in range(8)]
    else: m.box((-.5, .45, -.41), (1.15, .02, .16), *wd); post(m, 2.6, .025, 1, -W - .45, .55); sheet(m, circle(-W - .45, 2.35, .22, 8), .59, (.03, .14, .42), 8)
    return m
prop('stshelter', shelter, 2.6, .9, 2.6, 'busstop,shelter', 0, [(0, -.72, 2.15, .06, 0, 2.1), (2.1, -.05, .1, .55, 0, 2.3)], [(-.8, 2.35, 0, 12, 12.6, 13, 7, .8), (.9, 2.35, 0, 12, 12.6, 13, 7, .8)])
def bins(lod):
    m = M()
    for k, (t, c) in enumerate((('もえるごみ', (.45, .05, .04)), ('びん・カン', (.03, .16, .42)), ('ペットボトル', (.02, .30, .14)))):
        x = -.56 + k * .56; m.box((x, .50, 0), (.25, .44, .24), 'METAL', (.62, .64, .64)); m.box((x, .03, 0), (.23, .04, .22), 'METAL', BLK); m.box((x, .98, 0), (.262, .045, .255), 'METAL', c); flat(m, rrect(x, .60, .20, .085, .01, 1), .255, col=c, par=0)
        if lod == 0: text(m, t, x, .60, .264, .34, .075, par=0); (flat(m, circle(x, .80, .075, 16), .254, col=BLK, par=0), ring(m, (x, .80, .25), .080, .010, 16, 4, 'METAL', c, axis='z')) if k else flat(m, rrect(x, .80, .17, .05, .02, 2), .254, col=BLK, par=0); flat(m, rrect(x, .28, .19, .16, .01, 1), .252, col=(.52, .54, .54), par=0); m.box((x + .15, .33, .256), (.012, .03, .010), 'GALV')
        else: flat(m, rrect(x, .80, .09, .06, 0, 0), .26, col=BLK, par=0)
    return m
prop('stbins', bins, .84, .26, 1.03, 'bins', 4, bevel=.006)
def cafe(lod):
    m = M(); g = ('METAL', (.06, .07, .07), 0); wd = ('WOOD', (.45, .30, .17), 0); n = [20, 8][lod]; rev(m, [(.38, .71), (.38, .735), (0, .735)], n, mat='WOOD', col=wd[1], smooth=False); m.poly([(.38 * cos(a), .708, .38 * sin(a)) for a in [2 * pi * k / n for k in range(n)]], *wd); m.cyl((0, .03, 0), (0, 2.45, 0), .022, .020, [8, 4][lod], 'WOOD', (.50, .36, .22)); rev(m, [(.27, 0), (.27, .035), (.05, .07), (.035, .14)], n, mat='METAL', col=g[1]); K = 8; R = 1.25
    for k in range(K): # parasol with alternating panels, a small valance and a lined underside
        a, b = 2 * pi * k / K, 2 * pi * (k + 1) / K; c = (.62, .06, .05) if k & 1 else (.80, .77, .68); P = lambda q, r, y: V(cos(q) * r, y, sin(q) * r); S = lambda *p: (m.poly(p, 'METAL', c), m.poly(tuple(v - V(0, .006, 0) for v in p[::-1]), 'METAL', tuple(x * .7 for x in c)))
        if lod == 0: S(P(b, .10, 2.44), P(a, .10, 2.44), P(a, .7, 2.26), P(b, .7, 2.26)) if 0 else S(P(a, .7, 2.24), P(b, .7, 2.24), V(0, 2.42, 0)) if 0 else S(P(b, .7, 2.24), P(a, .7, 2.24), V(0, 2.42, 0)); S(P(b, R, 1.98), P(a, R, 1.98), P(a, .7, 2.24), P(b, .7, 2.24)); S(P(b, R, 1.86), P(a, R, 1.86), P(a, R, 1.98), P(b, R, 1.98)); m.cyl((0, 2.36, 0), P(a, R - .03, 1.965), .007, .007, 3, *wd, caps=False)
        else: m.poly([P(b, R, 1.9), P(a, R, 1.9), V(0, 2.42, 0)], 'METAL', c); m.poly([V(0, 2.40, 0), P(a, R, 1.88), P(b, R, 1.88)], 'METAL', tuple(x * .7 for x in c))
    for a in (.4, 2.5, 4.6): # three bistro chairs
        q = M(); q.box((0, .455, 0), (.19, .012, .18), *wd); T = lambda P: q.tube([V(*p) for p in P], .011, [5, 3][lod], *g)
        if lod == 0: [T([(s * .18, 0, .18), (s * .17, .45, .15)]) or T([(s * .18, 0, -.22), (s * .17, .45, -.16), (s * .16, .85, -.23)]) for s in (-1, 1)]; T([(-.16, .85, -.23), (.16, .85, -.23)]); [q.box((0, y, -.205 - (y - .6) * .08), (.16, .032, .008), *wd) for y in (.62, .76)]
        else: q.box((0, .68, -.20), (.17, .16, .01), *wd); q.box((0, .22, -.0), (.16, .22, .008), *g, skip='ud')
        m.add(q, (cos(a) * .82, 0, sin(a) * .82), -a - pi / 2)
    if lod == 0: [rev(m, [(.022, .735), (.036, .80), (.030, .80), (0, .745)], 10, (x, 0, z), 'METAL', W1) for x, z in ((.17, .10), (-.16, -.12))]; m.cyl((0, 2.42, 0), (0, 2.52, 0), .03, .01, 8, *wd)
    return m
prop('stcafe', cafe, 1.25, 1.25, 2.5, 'cafe,clutter', 3, [(0, 0, .9, .9, 0, .85)])
def cbarrier(lod):
    m = M(); o = ('METAL', (.75, .20, .01), 0)
    for x in (-.60, .60): m.tube([V(x, 0, .30), V(x, .98, .02), V(x, .98, -.02), V(x, 0, -.30)], .019, [6, 3][lod], *o); lod == 0 and m.tube([V(x, .30, .22), V(x, .30, -.22)], .012, 5, *o)
    for y, h in ((.80, .10), (.48, .07)):
        z = .055 + (.98 - y) * .29; m.box((0, y, z), (.75, h, .012), 'METAL', W1, SG); n = [7, 4][lod]
        for k in range(n): x = -.75 + 1.5 * k / n; d = .75 / n; flat(m, [(x, y - h), (x + d, y - h), (x + d * 1.45, y + h), (x + d * .45, y + h)], z + .026, col=(.70, .06, .02))
    for x in (-.60, .60):
        m.box((x, 1.02, .02), (.045, .05, .04), 'METAL', BLK); m.cyl((x, 1.145, -.02), (x, 1.145, .06), .075, .075, [14, 6][lod], 'EMISSIVE', (1, .42, .03), 100); lod == 0 and ring(m, (x, 1.145, .02), .078, .012, 14, 4, 'METAL', BLK, axis='z')
        if lod == 0: blob(m, (x, .05, .0), (.13, .055, .20), 'METAL', (.45, .42, .30), 0, 8, 4, .8); m.tube([V(x, .05, .30), V(x, .05, -.30)], .012, 5, *o)
    if lod == 0: text(m, '工事中', 0, .80, .055 + .18 * .29 + .036, .001, .001) if 0 else None; m.box((0, .235, .285), (.30, .10, .010), 'METAL', YEL, SG); text(m, '工事中', 0, .235, .302, .48, .14, BLK, par=0); [m.box((x, .235, .275), (.012, .10, .012), *o) for x in (-.25, .25)]; m.tube([V(-.6, .235, .235), V(.6, .235, .235)], .012, 5, *o)
    return m
prop('stbarrier', cbarrier, .76, .32, 1.22, 'works,barrier', 3, [(0, 0, .75, .25, 0, 1)], [(0, 1.15, .4, 6, 2.6, .2, 6, .3)])
def scaffold(lod):
    m = M(); g = ('GALV', (1, 1, 1), 0); n = [6, 3][lod]; W, D, H = 1.25, .60, 1.8; T = lambda a, b, r=.024: m.cyl(a, b, r, r, n, *g, caps=False)
    for x in (-W, W):
        for z in (-D, D): T((x, .02, z), (x, 3 * H + 1.0, z)); m.box((x, .015, z), (.075, .015, .075), *g) if lod == 0 else None
    for k in range(4):
        y = k * H + .25 if k == 0 else k * H
        for z in (-D, D): T((-W, y, z), (W, y, z), .02) if lod == 0 or k & 1 or z > 0 else None
        if lod == 0 or k: [T((x, y, -D), (x, y, D), .02) for x in (-W, W)]
        if k: m.box((0, y + .03, 0), (W - .02, .02, D - .03), 'GALV') if lod == 0 else m.box((0, y + .03, 0), (W, .02, D), *g); [T((-W, y + h, z), (W, y + h, z), .018) for h in ((.5, 1.0) if lod == 0 else (1.0,)) for z in (-D, D)]; lod == 0 and (m.box((0, y + .13, D + .01), (W, .08, .010), 'WOOD', (.55, .42, .25)), m.box((0, y + .13, -D - .01), (W, .08, .010), 'WOOD', (.55, .42, .25)))
        if k < 3: s = 1 if k & 1 else -1; T((-W * s, k * H + .25, -D - .03), (W * s, (k + 1) * H, -D - .03), .015); lod == 0 and T((W * s, k * H + .25, -D - .055), (-W * s, (k + 1) * H, -D - .055), .015)
    if lod == 0: # ladder and a sheet of blue tarpaulin
        for k in range(3): s = 1 if k & 1 else -1; a, b = V(-.75 * s, k * H + .06, .28), V(.35 * s, (k + 1) * H + .05, .28); [m.cyl(a + V(0, 0, z), b + V(0, 0, z), .016, .016, 5, *g, caps=False) for z in (-.18, .18)]; [m.cyl(a.lerp(b, t / 7) + V(0, 0, -.18), a.lerp(b, t / 7) + V(0, 0, .18), .012, .012, 4, *g, caps=False) for t in range(1, 7)]
    X = 9 if lod == 0 else 2
    for s in (1, -1): m.mesh([(W + .04 + .03 * sin(i * 2.1) * (lod == 0) + s * .003, y, -D + 2 * D * i / (X - 1)) for i in range(X) for y in (1.9, 3 * H + .9)], [((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[:: s]) for i in range(X - 1)], 'METAL', (.03, .20, .45), 0, True)
    return m
prop('stscaffold', scaffold, 1.3, .65, 6.4, 'works,scaffold', 0, [(0, 0, 1.3, .65, 0, 6.4)])
def adpillar(lod):
    m = M(); k = ('METAL', (.05, .055, .06), 0); m.box((0, .06, 0), (.62, .07, .24), *k); m.box((0, 1.45, 0), (.60, 1.33, .13), *k); [pic(m, 2, i, 0, 1.62, s * .148, .53, .95, 34, [(u[0] + (.047 if j in (0, 3) else -.047), u[1]) for j, u in enumerate(sign_uv(2, i))], s < 0) for i, s in ((3, 1), (1, -1))]
    [m.box((s * .612, 1.45, 0), (.010, 1.30, .02), 'EMISSIVE', (.15, .80, 1), 70) for s in (-1, 1)]; m.box((0, .40, .137), (.30, .06, .006), 'METAL', GREY)
    if lod == 0: [m.box((0, .24 + q * .035, s * .134), (.40, .006, .006), 'METAL', GREY) for q in range(3) for s in (-1, 1)]; m.box((0, 2.80, 0), (.61, .015, .14), 'GALV'); m.cyl((0, 2.70, .125), (0, 2.70, .142), .018, .016, 10, 'GLASS')
    return m
prop('stadpillar', adpillar, .62, .24, 2.82, 'advert,screen', 9, [(0, 0, .6, .15, 0, 2.8)], [(0, 1.6, .9, 9, 7, 14, 8, .8), (0, 1.6, -.9, 5, 9, 15, 8, .8)])
LED = (.93, .97, 1)
def lampled(lod): # the head reaches over the road, towards +z
    m = M(); k = ('METAL', (.22, .235, .25), 0); n = [12, 5][lod]; m.cyl((0, -.4, 0), (0, 8.6, 0), .095, .055, n, *k); m.box((0, .02, 0), (.20, .025, .20), *k); m.tube([V(0, 8.55, 0), V(0, 8.88, .22), V(0, 9.0, .75)], .040, [8, 4][lod], *k); sec = [(-.30, .0), (-.29, .045), (.0, .075), (.29, .03), (.32, .0)]
    m.mesh([(sx * w, 8.97 + y + .02, z) for w, sx in ((.15, -1), (.15, 1)) for y, z in ((0, .60), (.055, .66), (.075, 1.0), (.045, 1.42), (0, 1.46))], [(k2 + 5, k2, k2 + 1, k2 + 6)[::-1] for k2 in range(4)][:: 1], *k, False); [m.poly([(s * .15, 8.99 + y, z) for y, z in ((0, .60), (.055, .66), (.075, 1.0), (.045, 1.42), (0, 1.46))][:: s], *k) for s in (-1, 1)]; m.poly([(-.15, 8.99, .60), (.15, 8.99, .60), (.15, 8.99, 1.46), (-.15, 8.99, 1.46)], *k)
    m.poly([(-.115, 8.974, .85), (.115, 8.974, .85), (.115, 8.974, 1.42), (-.115, 8.974, 1.42)], 'EMISSIVE', LED, 120)
    if lod == 0: m.cyl((0, 1.0, .06), (0, 1.0, .098), .0, .0, 4, *k) if 0 else None; m.box((0, .95, .088), (.055, .19, .012), 'METAL', (.30, .315, .33)); ring(m, (0, 3.2, 0), .082, .012, 12, 4, 'GALV', (1, 1, 1)); m.box((0, 4.3, .30), (.012, .55, .20), 'METAL', (.03, .14, .42), 3); [m.box((0, y, .19), (.010, .010, .24), 'GALV') for y in (3.74, 4.86)]; [m.cyl((a, .04, b), (a, .075, b), .016, .016, 6, 'GALV') for a in (-.14, .14) for b in (-.14, .14)]
    return m
prop('stlampled', lampled, .2, .2, 9.1, 'lamp,city,modern', 0, [(0, 0, .1, .1, 0, 8.8)], [(0, 8.85, 1.13, 190, 200, 210, 24, .3, .25, 0, -1, .12)])
def lampcyber(lod):
    m = M(); k = ('METAL', (.045, .05, .06), 0); n = [6, 4][lod]; m.cyl((0, -.4, 0), (0, 7.6, 0), .13, .07, n, *k, smooth=False); rev(m, [(.26, 0), (.26, .30), (.16, .42)], 6, mat=k[0], col=k[1], smooth=False)
    ring(m, (0, 7.15, 0), .92, .055, [36, 12][lod], [8, 4][lod], *k); ring(m, (0, 7.095, 0), .92, .036, [36, 12][lod], [6, 3][lod], 'EMISSIVE', (.35, .85, 1), 120); [m.cyl((0, 7.32, 0), (.90 * cos(a), 7.16, .90 * sin(a)), .022, .018, [5, 3][lod], *k, caps=False) for a in (pi / 6, 5 * pi / 6, 3 * pi / 2)]
    for a in (0, 2 * pi / 3, 4 * pi / 3): c, s = cos(a), sin(a); m.cyl((.122 * c, .55, .122 * s), (.10 * c, 4.4, .10 * s), .012, .012, [4, 3][lod], 'EMISSIVE', (1, .16, .75), 80, caps=False)
    if lod == 0: ring(m, (0, 4.5, 0), .118, .022, 18, 5, 'EMISSIVE', (.35, .85, 1), 90); ring(m, (0, .47, 0), .165, .012, 18, 4, 'EMISSIVE', (1, .16, .75), 60); m.cyl((0, 7.6, 0), (0, 7.95, 0), .02, .008, 6, *k); m.box((0, 5.6, .20), (.10, .14, .09), *k); m.cyl((0, 5.6, .29), (0, 5.6, .32), .05, .05, 10, 'GLASS')
    return m
prop('stlampcyber', lampcyber, .26, .26, 7.95, 'lamp,city,cyber', 0, [(0, 0, .16, .16, 0, 7.5)], [(0, 6.85, 0, 70, 125, 150, 20, .9), (0, 2.6, .5, 7, 1.5, 5.5, 6, .5)])
def lamppark(lod):
    m = M(); k = ('METAL', (.035, .06, .05), 0); n = [12, 6][lod]; rev(m, [(.16, -.2), (.16, .10), (.12, .16), (.085, .55), (.10, .60), (.055, .66), (.042, 2.9), (.07, 2.95), (.05, 3.02), (.10, 3.12)] if lod == 0 else [(.16, -.2), (.09, .6), (.045, .7), (.045, 3.0), (.1, 3.12)], n, mat=k[0], col=k[1]); rev(m, [(.10, 3.12), (.155, 3.52)], 6, mat='EMISSIVE', col=(1, .72, .40), par=55, smooth=False); rev(m, [(.19, 3.52), (.20, 3.55), (.10, 3.68), (.035, 3.74), (.03, 3.80), (0, 3.86)] if lod == 0 else [(.2, 3.52), (0, 3.84)], 6, mat=k[0], col=k[1], smooth=False)
    if lod == 0: [m.cyl((.104 * cos(a), 3.11, .104 * sin(a)), (.160 * cos(a), 3.53, .160 * sin(a)), .010, .010, 4, *k, caps=False) for a in [pi / 3 * i for i in range(6)]]; m.cyl((-.28, 2.78, 0), (.28, 2.78, 0), .013, .013, 6, *k); [blob(m, (s * .28, 2.78, 0), (.025, .025, .025), *k, 6, 4) for s in (-1, 1)]
    return m
prop('stlamppark', lamppark, .16, .16, 3.86, 'lamp,park,classic', 8, [(0, 0, .12, .12, 0, 3.6)], [(0, 3.32, 0, 34, 21, 10, 13, .3)])
def planter(lod):
    m = M(); r = random.Random(15); c = ('CONCRETE', (.60, .59, .56), 0); W, D, h = 1.0, .28, .46
    if lod == 0: [m.box((0, h / 2 + .02, s * (D - .035)), (W, h / 2, .035), *c) for s in (-1, 1)]; [m.box((s * (W - .035), h / 2 + .02, 0), (.035, h / 2, D - .07), *c) for s in (-1, 1)]; m.box((0, h - .05, 0), (W - .07, .02, D - .07), 'LEAF', (.20, .15, .11)); [m.box((x, .01, 0), (.06, .02, D - .03), 'METAL', BLK) for x in (-.8, .8)]
    else: m.box((0, h / 2 + .02, 0), (W, h / 2, D), *c, skip='d')
    q = M(); q.box((0, h + .25, 0), (W - .13, .24, D - .10), 'LEAF', (.13, .19, .08)); m.add(q)
    for k in range([230, 34][lod]):
        s = [.055, .16][lod] * r.uniform(.8, 1.25); f = r.random(); x, y, z = r.uniform(-W + .1, W - .1), h + r.uniform(.02, .50), r.uniform(-D + .07, D - .07); o = V(0, 1, 0) if f < .36 else V(0, 0, 1) if f < .64 else V(0, 0, -1) if f < .92 else V(1 if r.random() < .5 else -1, 0, 0); p = V(o.x * (W - .09) if o.x else x, h + .51 if o.y else y, o.z * (D - .06) if o.z else z); u = (o.cross(V(.3, .7, .5)) + V(r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(-.5, .5))).normalized(); w = o.cross(u).normalized(); g = r.uniform(.70, 1.1); P = [p - u * s - w * s, p + u * s - w * s, p + u * s + w * s, p - u * s + w * s]; P = P if nrm(P[0], P[1], P[2]).dot(o) > 0 else P[::-1]; m.poly(P, 'LEAF', tuple(v * g for v in BUSH), 3, [(3 * k, 0), (3 * k + 3, 0), (3 * k + 3, 3), (3 * k, 3)])
    return m
prop('stplanter', planter, 1.0, .28, 1.0, 'planter,plants', 9)
def taxisign(lod):
    m = M(); post(m, 2.75, .040, lod); m.box((0, 2.42, .0), (.30, .30, .07), 'METAL', (.06, .06, .065))
    for s in (1, -1):
        flat(m, rrect(0, 2.42, .28, .28, .03, 1), s * .075, 'EMISSIVE', (.95, .62, .08), 14, s < 0); text(m, 'タクシー', 0, 2.52, s * .086, .46, .13, BLK, par=0, back=s < 0); text(m, 'TAXI', 0, 2.29, s * .086, .40, .13, BLK, par=0, back=s < 0) if lod == 0 else None
    if lod == 0: m.box((0, 1.35, .052), (.17, .24, .010), 'METAL', W1, 4); text(m, 'のりば', 0, 1.50, .070, .26, .08, (.6, .3, .02)); [flat(m, rrect(0, 1.36 - k * .045, .13, .007, 0, 0), .068, col=(.3, .3, .3), par=0) for k in range(5)]; m.box((0, .04, 0), (.18, .05, .18), 'CONCRETE', (.5, .5, .5))
    return m
prop('sttaxisign', taxisign, .3, .1, 2.75, 'taxi,sign', 5, [(0, 0, .06, .06, 0, 2.7)], [(0, 2.4, .5, 5, 3.4, .8, 5, .3)])
def meter(lod):
    m = M(); n = [12, 6][lod]; m.cyl((0, -.3, 0), (0, 1.02, 0), .038, .038, n, 'METAL', GREY); m.box((0, 1.20, 0), (.095, .20, .075), 'METAL', (.30, .33, .36)); flat(m, rrect(0, 1.31, .065, .04, 0, 0), .083, 'EMISSIVE', (.35, .85, .55), 14); m.box((0, 1.17, .078), (.06, .045, .008), 'METAL', BLUE, 3)
    if lod == 0: m.cyl((0, 1.40, 0), (0, 1.43, 0), .05, .03, 10, 'EMISSIVE', (1, .1, .05), 30); text(m, 'P', 0, 1.17, .090, .06, .07); m.box((.05, 1.06, .078), (.02, .006, .005), 'METAL', BLK); m.cyl((-.045, 1.06, .075), (-.045, 1.06, .085), .014, .014, 8, 'GALV'); m.box((0, 1.0, 0), (.055, .02, .055), 'METAL', GREY)
    return m
prop('stmeter', meter, .1, .08, 1.43, 'parking,meter', 4, bevel=.008)
def charger(lod):
    m = M(); w = ('METAL', (.78, .80, .80), 0); m.box((0, .06, 0), (.42, .06, .32), 'CONCRETE', (.55, .55, .54)); m.box((0, 1.0, 0), (.32, .88, .22), *w); m.box((0, 1.0, .222), (.26, .80, .012), 'METAL', (.05, .06, .07)); flat(m, rrect(0, 1.50, .19, .13, .01, 1), .246, 'EMISSIVE', (.20, .70, 1), 30); m.box((0, 1.90, 0), (.33, .025, .23), 'EMISSIVE', (.15, 1, .55), 60)
    flat(m, [(.03, 1.30), (-.06, 1.08), (-.005, 1.08), (-.035, .90), (.065, 1.15), (.01, 1.15), (.045, 1.30)], .246, 'EMISSIVE', (.15, 1, .55), 40)
    if lod == 0:
        text(m, 'EV QUICK', 0, .76, .246, .40, .07); text(m, '急速充電', 0, .66, .246, .34, .07); text(m, '80%', 0, 1.50, .256, .20, .09, par=20)
        for s in (-1, 1): m.box((s * .345, 1.12, .06), (.03, .10, .05), 'METAL', BLK); m.cyl((s * .36, 1.20, .08), (s * .36, 1.05, .16), .035, .03, 8, 'METAL', DK); m.tube([V(s * .37, 1.05, .16), V(s * .43, .60, .22), V(s * .44, .28, .20), V(s * .40, .20, .12), V(s * .37, .40, .05), V(s * .33, .55, 0)], .018, 6, *RB)
    else: [m.tube([V(s * .36, 1.15, .1), V(s * .43, .3, .2), V(s * .33, .5, 0)], .02, 3, *RB) for s in (-1, 1)]
    return m
prop('stcharger', charger, .45, .32, 1.93, 'charger,parking', 8, [(0, 0, .42, .3, 0, 1.9)], [(0, 1.5, .7, 1.5, 5, 6, 5, .3)], bevel=.008)
def coinpark(lod): # pay machine under a small roof, next to it the tall sign
    m = M(); y = ('METAL', (.85, .60, .02), 0); x = -.45; m.box((x, .05, 0), (.42, .06, .34), 'CONCRETE', (.55, .55, .54)); m.box((x, .92, 0), (.29, .82, .22), *y); m.box((x, 1.12, .225), (.23, .52, .012), 'METAL', (.70, .71, .72)); flat(m, rrect(x - .05, 1.42, .13, .09, 0, 0), .245, 'EMISSIVE', (.35, .8, 1), 24); m.box((x, 2.02, .05), (.42, .03, .40), 'METAL', GREY); [m.box((x + s * .33, 1.05, -.20), (.025, .97, .025), 'METAL', GREY) for s in (-1, 1)]
    X = .45; m.box((X, 1.9, 0), (.06, 2.1, .06), 'METAL', GREY); m.box((X, 3.15, 0), (.42, .95, .10), *y)
    for s in (1, -1):
        z = s * .108; b = s < 0; flat(m, circle(X, 3.70, .28, [20, 8][lod]), z, col=BLUE, par=24, back=b); text(m, 'P', X, 3.70, z + s * .010, .26, .34, par=24, back=b); flat(m, rrect(X, 2.75, .37, .46, 0, 0), z, col=W1, par=24, back=b)
        if lod == 0: [text(m, t, X, yy, z + s * .010, w, h, c, par=6, back=b) for t, yy, w, h, c in (('コインパーキング', 3.10, .62, .09, BLUE), ('30分 200円', 2.93, .60, .12, RED), ('最大 1200円', 2.74, .60, .11, RED), ('24時間', 2.57, .40, .09, BLUE))]; flat(m, rrect(X, 2.40, .26, .07, 0, 0), z + s * .010, col=BLK, par=0, back=b); text(m, '空', X, 2.40, z + s * .020, .15, .11, (.1, 1, .3), 'EMISSIVE', 60, back=b)
        else: flat(m, rrect(X, 2.86, .30, .10, 0, 0), z + s * .015, col=RED, par=6, back=b)
    if lod == 0: [m.box((x - .10 + i * .045, 1.24 - j * .045, .242), (.016, .016, .006), 'METAL', DK) for i in range(3) for j in range(4)]; m.box((x + .13, 1.30, .242), (.045, .010, .006), 'METAL', BLK); m.box((x + .13, 1.15, .242), (.05, .035, .008), 'GALV'); m.box((x, .82, .242), (.12, .05, .008), 'METAL', BLK); text(m, '精算機', x, 1.60, .247, .30, .07, BLK, par=0); m.box((x, 1.965, .1), (.25, .015, .05), 'EMISSIVE', LED, 60); m.box((X, .02, 0), (.18, .03, .18), 'CONCRETE', (.5, .5, .5))
    return m
prop('stcoinpark', coinpark, .9, .4, 4.1, 'parking,machine,sign', 7, [(-.45, 0, .42, .3, 0, 2), (.45, 0, .1, .1, 0, 4)], [(-.45, 1.85, .5, 8, 8.4, 8.8, 6, .3), (.45, 3.2, .9, 8, 8, 9, 7, .8)])
def stall(lod):
    m = M(); r = random.Random(23); wd = ('WOOD', (.38, .24, .14), 0); W, D = 1.25, .75; [m.box((x, 1.15, z), (.035, 1.15, .035), *wd) for x in (-W, W) for z in (-D, D)]; m.box((0, .45, .05), (W - .04, .42, D - .10), *wd); m.box((0, .90, .10), (W + .08, .025, D + .02), 'WOOD', (.50, .34, .20)); m.box((0, 2.28, 0), (W + .04, .03, D + .04), *wd); n = [10, 6][lod]
    for k in range(n): # striped awning
        a, b = -W - .15 + (2 * W + .3) * k / n, -W - .15 + (2 * W + .3) * (k + 1) / n; c = (.60, .05, .04) if k & 1 else (.80, .77, .70); d = tuple(v * .7 for v in c); T, F, B = (2.72, .0), (2.18, 1.30), (2.40, -.95)
        for (y0, z0), (y1, z1) in ((F, T), (T, B)): m.poly([(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], 'METAL', c); m.poly([(a, y1 - .008, z1), (b, y1 - .008, z1), (b, y0 - .008, z0), (a, y0 - .008, z0)], 'METAL', d) if lod == 0 else None
        v = [(a, 2.18), (a, 2.02), ((a + b) / 2, 1.97), (b, 2.02), (b, 2.18)] if lod == 0 else [(a, 2.18), (a, 2.0), (b, 2.0), (b, 2.18)]; flat(m, v, 1.30, col=c, par=0); lod == 0 and flat(m, v, 1.292, col=d, par=0, back=True)
    for x in (-W, W): m.poly([(x, 2.30, -.75), (x, 2.30, .75), (x, 2.70, 0)][:: 1 if x < 0 else -1], *wd); m.poly([(x, 2.30, -.75), (x, 2.30, .75), (x, 2.70, 0)][:: -1 if x < 0 else 1], *wd); lod == 0 and m.cyl((x, 1.75, .78), (x, 2.17, 1.28), .012, .012, 5, 'GALV')
    for x in (-.85, 0, .85): rev(m, [(.05, -.18), (.13, -.13), (.15, 0), (.13, .13), (.05, .18)] if lod == 0 else [(.05, -.18), (.15, 0), (.05, .18)], [12, 5][lod], (x, 1.76, 1.10), 'SHOJI', (1, .30, .16), 34); lod == 0 and (m.cyl((x, 1.93, 1.10), (x, 1.97, 1.10), .055, .055, 10, 'METAL', BLK), m.cyl((x, 1.55, 1.10), (x, 1.59, 1.10), .055, .055, 10, 'METAL', BLK), m.cyl((x, 1.96, 1.10), (x, 2.24, 1.10), .006, .006, 3, 'METAL', BLK, caps=False))
    for k in range([4, 2][lod]): # boxes with fruit
        w = [.27, .55][lod]; x = -.88 + k * .585 if lod == 0 else -.55 + k * 1.1; c = [(.72, .24, .02), (.55, .03, .03), (.30, .45, .06), (.70, .55, .05)][k]; m.box((x, .97, .45), (w, .06, .22), 'WOOD', (.58, .42, .25), skip='u')
        if lod == 0: [blob(m, (x - .18 + i * .12, 1.03 + r.uniform(0, .02), .32 + j * .125), (.06, .055, .06), 'METAL', tuple(v * r.uniform(.8, 1.1) for v in c), 0, 5, 3) for i in range(4) for j in range(3)]
        else: m.box((x, 1.02, .45), (w - .03, .03, .19), 'METAL', c, skip='d')
    if lod == 0: q = M(); q.box((0, 1.98, -.70), (1.0, .16, .012), 'METAL', (.03, .07, .20)); m.add(q); text(m, 'たこ焼き', 0, .52, .717, 1.3, .34, W1, par=0); m.box((-.5, 1.02, -.15), (.4, .10, .25), 'METAL', DK); m.box((.55, 1.10, -.25), (.10, .18, .10), 'GALV')
    return m
prop('ststall', stall, 1.4, 1.0, 2.75, 'stall,market,clutter', 5, [(0, 0, 1.3, .8, 0, 1)], [(0, 1.9, .8, 22, 13, 6, 8, .6)])
def capsule(lod):
    m = M(); r = random.Random(8); C = [(.60, .04, .05), (.75, .50, .02), (.03, .20, .50), (.62, .10, .35)]
    for k in range(4):
        x = -.84 + k * .56
        for j in (0, 1):
            y = .12 + j * .66; c = C[(k + j * 2) % 4]; m.box((x, y + .32, -.02), (.262, .318, .22), 'METAL', (.72, .73, .73)); flat(m, rrect(x, y + .44, .215, .165, .01, 1), .212, 'SIGN' if 0 else 'METAL', tuple(.35 + v * .5 for v in c), 12); m.box((x, y + .13, .205), (.215, .10, .012), 'METAL', c)
            if lod == 0: # card with toy pictures, handle and chute
                flat(m, rrect(x, y + .56, .20, .032, 0, 0), .222, col=c, par=12); text(m, ('ミニカー', '寿司ネコ', 'ロボット', '怪獣くん')[(k + j) % 4], x, y + .56, .232, .30, .045, par=14); [flat(m, circle(x - .12 + i * .12, y + .40, .045, 9), .222, col=tuple(r.uniform(.1, .9) for _ in range(3)), par=12) for i in range(3)]
                m.cyl((x + .08, y + .14, .215), (x + .08, y + .14, .235), .045, .045, 10, 'GALV'); m.box((x + .08, y + .14, .245), (.038, .010, .012), 'GALV'); flat(m, rrect(x - .09, y + .12, .06, .055, .01, 1), .222, col=BLK, par=0)
    m.box((0, .05, -.02), (1.12, .065, .20), 'METAL', BLK); m.box((0, 1.50, -.02), (1.13, .045, .23), 'METAL', (.62, .04, .05)); text(m, 'ガチャガチャ', 0, 1.62, .15, 1.2, .16, (.80, .55, .03), par=20) if lod == 0 else None; m.box((0, 1.62, .11), (.72, .10, .015), 'METAL', W1, 12)
    if lod == 0: # newspaper box beside it
        m.box((1.42, .55, 0), (.24, .48, .20), 'METAL', (.04, .18, .42)); m.box((1.42, .05, 0), (.20, .05, .16), 'METAL', BLK); flat(m, rrect(1.42, .72, .18, .17, 0, 0), .212, 'GLASS'); flat(m, rrect(1.42, .70, .14, .12, 0, 0), .222, col=(.6, .6, .56), par=2); text(m, '新聞', 1.42, .40, .212, .24, .11)
    else: m.box((1.42, .52, 0), (.24, .52, .20), 'METAL', (.04, .18, .42))
    return m
prop('stcapsule', capsule, 1.68, .25, 1.72, 'vending,toys,clutter', 5, [(.25, 0, 1.4, .22, 0, 1.5)])
def acunit(m, y, lod, x=0):
    c = ('METAL', (.68, .68, .64), 0); m.box((x, y + .30, 0), (.42, .30, .16), *c); n = [18, 8][lod]; flat(m, circle(x - .10, y + .30, .235, n), .172, col=(.035, .035, .04), par=0)
    if lod: return
    [ring(m, (x - .10, y + .30, .178), R, .006, 18, 3, 'METAL', (.55, .55, .52), axis='z') for R in (.09, .165, .24)]; [m.cyl((x - .10 + .02 * cos(a), y + .30 + .02 * sin(a), .182), (x - .10 + .24 * cos(a), y + .30 + .24 * sin(a), .182), .005, .005, 3, 'METAL', (.55, .55, .52), caps=False) for a in [pi / 4 * k for k in range(8)]]; [m.box((x + .28, y + .12 + k * .07, .163), (.10, .008, .006), 'METAL', (.40, .40, .38)) for k in range(6)]; m.box((x + .43, y + .22, .02), (.03, .10, .08), *c)
def acstack(lod):
    m = M(); g = ('GALV', (1, 1, 1), 0)
    for k in range(3): acunit(m, .16 + k * .74, lod)
    for x in (-.47, .47):
        for z in (-.19, .19): m.box((x, 1.14, z), (.018, 1.14, .018), *g) if lod == 0 or z > 0 else None
        for k in range(3): lod == 0 and m.box((x, .14 + k * .74, 0), (.018, .018, .19), *g)
    for k in range(3): m.box((0, .14 + k * .74, .17), (.47, .018, .016), *g) if lod == 0 else None; lod == 0 and m.box((0, .14 + k * .74, -.17), (.47, .018, .016), *g)
    m.tube([V(.55, .02, -.05), V(.55, 2.3, -.05)], .032, [8, 4][lod], 'METAL', (.72, .70, .64)); lod == 0 and [m.tube([V(.46, .36 + k * .74, .02), V(.55, .32 + k * .74, -.03)], .018, 6, 'METAL', (.72, .70, .64)) for k in range(3)]; return m
prop('stacstack', acstack, .58, .2, 2.32, 'aircon,clutter', 7, [(0, 0, .5, .2, 0, 2.3)])
def grille_(lod): # pavement grating, 3 cm above the ground; the engine may let steam rise from it
    m = M(); g = ('METAL', (.16, .165, .17), 0); m.poly([(-.58, .006, .38), (.58, .006, .38), (.58, .006, -.38), (-.58, .006, -.38)], 'METAL', (.008, .008, .01)); [m.box((0, .012, s * .40), (.62, .018, .022), 'GALV') for s in (-1, 1)]; [m.box((s * .60, .012, 0), (.022, .018, .40), 'GALV') for s in (-1, 1)]
    for k in range([21, 9][lod]): m.box((-.55 + 1.10 * k / [20, 8][lod], .016, 0), ([.010, .025][lod], .010, .38), *g, skip='d')
    if lod == 0: [m.box((0, .013, z), (.58, .009, .008), *g, skip='d') for z in (-.24, -.12, 0, .12, .24)]
    return m
prop('stgrille', grille_, .62, .42, .03, 'grille,steam', 0, [])
def upole(lod):
    m = M(); c = ('CONCRETE', (.46, .45, .43), 0); g = ('GALV', (1, 1, 1), 0); n = [14, 6][lod]; m.cyl((0, -.5, 0), (0, 11.9, 0), .175, .105, n, *c)
    ins = lambda x, y: (rev(m, [(.022, .05), (.052, .08), (.030, .11), (.052, .14), (.030, .17), (.050, .20), (.028, .24), (0, .25)], 7, (x, y - .22, 0), 'METAL', (.72, .73, .72)) if lod == 0 else m.cyl((x, y - .17, 0), (x, y + .03, 0), .045, .03, 4, 'METAL', (.72, .73, .72)))
    for y, X in ((11.42, (-.80, 0, .80)), (9.92, (-.60, 0, .60))):
        z = .15; w = max(X) + .12; m.box((0, y - .22, 0 if lod else .0), (w, .038, .038), *g) if 0 else m.box((0, y - .21, z), (w, .038, .038), *g); lod == 0 and [m.cyl((s * .55, y - .21, z), (0, y - .62, .13), .014, .014, 5, *g, caps=False) for s in (-1, 1)]
        for x in X: m.box((x, y - .19, .075), (.03, .022, .10), *g) if x or lod == 0 else None; ins(x if x else 0, y)
    # transformer on a bracket, cut-outs, guy band, telephone boxes, step bolts
    m.cyl((0, 8.02, .46), (0, 8.95, .46), .27, .27, [18, 8][lod], 'METAL', (.50, .52, .52)); m.box((0, 7.96, .28), (.30, .04, .42), *g); m.box((0, 8.45, .16), (.10, .30, .05), *g)
    if lod == 0:
        rev(m, [(.275, 8.95), (.285, 8.99), (.10, 9.06), (0, 9.07)], 18, (0, 0, .46), 'METAL', (.50, .52, .52)); [ring(m, (0, y, .46), .272, .010, 18, 4, 'METAL', (.42, .44, .44)) for y in (8.2, 8.75)]; [m.cyl((x, 9.02, .46), (x, 9.22, .46), .035, .022, 7, 'METAL', (.45, .20, .10)) for x in (-.12, .12)]; [m.tube([V(x, 9.22, .46), V(x * 2.2, 9.7, .30), V(x * 5, 9.88, .10)], .010, 4, 'METAL', BLK) for x in (-.12, .12)]; m.tube([V(.12, 9.22, .46), V(.30, 10.2, .28), V(.55, 11.15, .16)], .010, 4, 'METAL', BLK)
        for x in (-.34, .34): m.cyl((x, 10.35, .17), (x, 10.68, .20), .038, .038, 7, 'METAL', (.72, .73, .72)); m.box((0, 10.40, .16), (.42, .025, .03), *g) if x > 0 else None
        for k in range(12): s = 1 if k & 1 else -1; y = 2.4 + k * .45; m.cyl((0, y, 0), (s * .33, y, 0), .011, .011, 4, *g)
        [ring(m, (0, y, 0), r0, .014, 12, 3, *g) for y, r0 in ((7.9, .130), (6.9, .136), (6.55, .138), (5.5, .143))]; m.tube([V(.155, 1.0, .05), V(.13, 6.4, .05), V(.12, 7.8, .05)], .022, 6, 'METAL', (.30, .30, .30)); [m.cyl((.14, y, 0), (.24, y, 0), .03, .022, 7, 'METAL', BLK) for y in (6.9, 6.55)]
        m.box((0, 1.75, .168), (.11, .26, .008), 'METAL', W1, 3); text(m, '港町三', 0, 1.85, .184, .18, .07, (.03, .10, .30), par=0); text(m, '3-14-86', 0, 1.72, .184, .18, .045, (.03, .10, .30), par=0); rev(m, [(.176, .55), (.174, 1.45)], 14, mat='METAL', col=YEL, par=2); [rev(m, [(.1785, .62 + k * .28), (.1775, .74 + k * .28)], 14, mat='METAL', col=BLK) for k in range(3)]
    else: m.box((0, 10.40, .16), (.42, .025, .03), *g)
    m.box((-.26, 5.5, .0), (.11, .24, .15), 'METAL', (.60, .60, .58)); m.box((.25, 6.72, 0), (.012, .30, .02), *g) if 0 else None; return m
prop('stpole', upole, .2, .2, 12, 'pole,utility,city', 0, [(0, 0, .17, .17, 0, 11.9)])
done()
