# Skyscrapers of the neon city centre, 120 to 420 m. Pack `towers`, prefix tw. Every tower is built around its own middle and moved behind its front wall by out().
# Tags: neon (glowing lines, screens, about a third) or calm (blue and cool windows only); icon = the three highest, meant to be seen from the whole map.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
pi, tau, sin, cos, hyp = math.pi, 2 * math.pi, math.sin, math.cos, math.hypot
WHITE, SILVER, STEEL, CHAR, DARK, BRONZE, SAND_ = (.80, .82, .83), (.56, .59, .62), (.34, .37, .40), (.15, .16, .18), (.055, .06, .07), (.30, .21, .13), (.56, .50, .42)
COOL, ICE, WARM, RED, CYAN, PINK, VIOLET, AMBER, LIME = (.82, .93, 1), (.55, .80, 1), (1, .80, .56), (1, .05, .03), (.10, .85, 1), (1, .16, .62), (.55, .25, 1), (1, .55, .12), (.45, 1, .35)
DAYLIT = 256 # EMISSIVE that is not dimmed by day: aircraft lights

# ------------------------------------------------------------ plans: lists of (x, z), going round from the front left corner to the right
def rect(hx, hz, cx=0, cz=0): return [(cx - hx, cz + hz), (cx + hx, cz + hz), (cx + hx, cz - hz), (cx - hx, cz - hz)]
def oval(n, rx, rz=None, cx=0, cz=0, a0=0): rz = rz or rx; return [(cx + rx * sin(a0 + tau * k / n), cz + rz * cos(a0 + tau * k / n)) for k in range(n)]
def cham(hx, hz, c): return [(-hx + c, hz), (hx - c, hz), (hx, hz - c), (hx, -hz + c), (hx - c, -hz), (-hx + c, -hz), (-hx, -hz + c), (-hx, hz - c)]
def rounded(pts, r, k, lip=.12): # polygon with round corners of k faces; a narrow strip beside each corner keeps the long sides flat under smooth shading
    o = []; n = len(pts)
    for i in range(n):
        p, a, b = V(*pts[i], 0), V(*pts[i - 1], 0), V(*pts[(i + 1) % n], 0); u, w = (a - p).normalized(), (b - p).normalized(); h = math.acos(max(-1, min(1, u.dot(w)))) / 2; t = r / math.tan(h); c = p + (u + w).normalized() * (r / sin(h)); A0, B0 = p + u * t - c, p + w * t - c; ang = pi - 2 * h
        if lip and k > 1: q = c + A0 + u * lip; o.append((q.x, q.y))
        for j in range(k + 1): f = j / k; q = c + (A0 * sin((1 - f) * ang) + B0 * sin(f * ang)) / sin(ang); o.append((q.x, q.y))
        if lip and k > 1: q = c + B0 + w * lip; o.append((q.x, q.y))
    return o
def turn(pts, a, s=1): return [((x * cos(a) + z * sin(a)) * s, (-x * sin(a) + z * cos(a)) * s) for x, z in pts]
def move(pts, dx=0, dz=0): return [(x + dx, z + dz) for x, z in pts]
def inset(pts, d): # parallel polygon d metres inside (negative: outside)
    o = []; n = len(pts)
    for i in range(n):
        (ax, az), (px, pz), (bx, bz) = pts[i - 1], pts[i], pts[(i + 1) % n]; l1, l2 = hyp(px - ax, pz - az), hyp(bx - px, bz - pz); n1, n2 = (-(pz - az) / l1, (px - ax) / l1), (-(bz - pz) / l2, (bx - px) / l2); k = d / (1 + n1[0] * n2[0] + n1[1] * n2[1]); o.append((px - (n1[0] + n2[0]) * k, pz - (n1[1] + n2[1]) * k))
    return o
def at(pts, y): return [(x, y(x, z) if callable(y) else y, z) for x, z in pts]

# ------------------------------------------------------------ surfaces
def skin(m, rings, mat, col=(1, 1, 1), par=0, smooth=False, mode='w', mod=1.5, flip=False, only=None, over={}, u0=0):
    """Walls through rings of (x, y, z). uv: metres round the plan, height above the ground. mode w: the same number of bays at every height, closing without a seam; s: metres from the middle of each straight side (tapering flat walls). over: {side: (mat, col, par, smooth)}."""
    n = len(rings[0]); L = lambda r, i: hyp(r[(i + 1) % n][0] - r[i][0], r[(i + 1) % n][2] - r[i][2]); ref = max(rings, key=lambda r: sum(L(r, i) for i in range(n))); cum = [0]
    for i in range(n): cum.append(cum[-1] + L(ref, i))
    k = max(1, round(cum[-1] / mod)) * mod / cum[-1]
    for lo, hi in zip(rings, rings[1:]):
        for i in range(n):
            if only is not None and i not in only: continue
            j = (i + 1) % n; q = [lo[i], lo[j], hi[j], hi[i]]
            if mode == 'w': a, b = u0 + cum[i] * k, u0 + cum[i + 1] * k; us = [a, b, b, a]
            else: c = u0 + i * 60 * mod + L(ref, i) / 2; a, b = L(lo, i) / 2, L(hi, i) / 2; us = [c - a, c + a, c + b, c - b]
            uv = [(u, p[1]) for u, p in zip(us, q)]
            if math.dist(q[2], q[3]) < .01: q, uv = q[:3], uv[:3]
            elif math.dist(q[0], q[1]) < .01: q, uv = q[1:], uv[1:]
            if flip: q, uv = q[::-1], uv[::-1]
            mt, cl, pr, sm = over.get(i, (mat, col, par, smooth)); m.poly(q, mt, cl, pr, uv, sm)
def cap(m, pts, y, mat='ROOF', col=(1, 1, 1), par=0, down=False): q = at(pts, y); m.poly(q[::-1] if down else q, mat, col, par)
def rim(m, a, b, y, mat, col=(1, 1, 1), par=0, down=False): # flat ring between polygon a and the smaller b
    n = len(a); A_, B_ = at(a, y), at(b, y)
    for i in range(n): j = (i + 1) % n; q = [A_[i], A_[j], B_[j], B_[i]]; m.poly(q[::-1] if down else q, mat, col, par)
def band(m, pts, y0, y1, d, mat, col=(1, 1, 1), par=0, smooth=False, lids=True, back=0): # ring that stands d metres out of the wall
    o = inset(pts, -d); skin(m, [at(o, y0), at(o, y1)], mat, col, par, smooth)
    if lids: i = inset(pts, back) if back else pts; rim(m, o, i, y1, mat, col, par); rim(m, o, i, y0, mat, col, par, True)
def top(m, lod, pts, y, mat='METAL', col=CHAR, h=1.3, t=.45, smooth=False): # flat roof behind a parapet
    skin(m, [at(pts, y), at(pts, y + h)], mat, col, 0, smooth)
    if lod == 2: cap(m, pts, y + h); return
    i = inset(pts, t); rim(m, pts, i, y + h, mat, col); skin(m, [at(i, y), at(i, y + h)], mat, col, 0, smooth, flip=True); cap(m, i, y)
def quad(m, x0, x1, y0, y1, z, mat, col=(1, 1, 1), par=0, u0=0, v0=None, u1=None): v = y0 if v0 is None else v0; e = u0 + x1 - x0 if u1 is None else u1; m.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, col, par, [(u0, v), (e, v), (e, v + y1 - y0), (u0, v + y1 - y0)])
def sign(m, x, y, z, w, h, kind, i, glow, mat='SIGN', frame=DARK, d=.16): m.box((x, y, z + d / 2), (w / 2 + .12, h / 2 + .12, d / 2), 'METAL', frame, skip='b'); m.poly([(x - w / 2, y - h / 2, z + d + .02), (x + w / 2, y - h / 2, z + d + .02), (x + w / 2, y + h / 2, z + d + .02), (x - w / 2, y + h / 2, z + d + .02)], mat, (1, 1, 1), glow, sign_uv(kind, i))
def side(m, pts, i, o, d=0): # puts the part o, made with x along the wall and +z outwards, on side i of a plan
    (ax, az), (bx, bz) = pts[i], pts[(i + 1) % len(pts)]; a = math.atan2(-(bz - az), bx - ax); m.add(o, ((ax + bx) / 2 + sin(a) * d, 0, (az + bz) / 2 + cos(a) * d), a)
def width(pts, i): (ax, az), (bx, bz) = pts[i], pts[(i + 1) % len(pts)]; return hyp(bx - ax, bz - az)
def body(m, lod, pts, y0, y1, st, col, belts=(), smooth=False, belt=CHAR, mod=1.5, out=.25, mode='w', u0=0): # straight shaft with plant floors (belts) of dark louvres
    ys = [y0]
    for a in belts: skin(m, [at(pts, ys[-1]), at(pts, a)], 'CURTAIN', col, st, smooth, mode, mod, u0=u0); (skin(m, [at(pts, a), at(pts, a + 4)], 'METAL', belt, 0, smooth) if lod == 2 else band(m, pts, a, a + 4, out, 'METAL', belt, 0, smooth)); lod == 0 and [band(m, inset(pts, -out), a + .5 + k * .75, a + .72 + k * .75, .14, 'METAL', STEEL, 0, smooth) for k in range(5) if len(pts) < 20]; ys.append(a + 4)
    skin(m, [at(pts, ys[-1]), at(pts, y1)], 'CURTAIN', col, st, smooth, mode, mod, u0=u0)
def fins(m, pts, y0, y1, step, dep, wid, mat='METAL', col=SILVER, par=0, sides=None, ends=True): # upright fins on straight sides
    for i in sides if sides is not None else range(len(pts)):
        w = width(pts, i); n = max(1, round(w / step)); o = M()
        for k in range(0 if ends else 1, n + (1 if ends else 0)): o.box((-w / 2 + w * k / n, (y0 + y1) / 2, dep / 2 - .02), (wid / 2, (y1 - y0) / 2, dep / 2 + .02), mat, col, par, skip='bd')
        side(m, pts, i, o)
def ledges(m, pts, ys, d, th, mat='METAL', col=SILVER, par=0, smooth=False):
    for y in ys: band(m, pts, y - th / 2, y + th / 2, d, mat, col, par, smooth)

# ------------------------------------------------------------ steelwork and roof plant
def tube(m, a, b, r, n, mat='METAL', col=SILVER, par=0, rb=None): m.cyl(a, b, r, r if rb is None else rb, n, mat, col, par, False, n > 4)
def truss(m, lod, a, b, wa, wb, n, r, col, mat='METAL', par=0, up=(0, 1, 0)): # square lattice girder
    a, b = V(*a), V(*b); d = (b - a).normalized(); u = d.cross(V(*up) if abs(d.dot(V(*up))) < .9 else V(1, 0, 0)).normalized(); w = u.cross(d)
    if lod == 2: m.cyl(a, b, wa * .42, wb * .42, 4, mat, col, par, False, False); return
    P = lambda f, k: a + (b - a) * f + (u * (1, 1, -1, -1)[k % 4] + w * (1, -1, -1, 1)[k % 4]) * (wa + (wb - wa) * f) / 2
    for k in range(4): tube(m, P(0, k), P(1, k), r, 4 - lod, mat, col, par)
    if lod: n = max(2, n // 3)
    for j in range(n):
        for k in range(0, 4, 1 + lod):
            tube(m, P(j / n, k + j % 2), P((j + 1) / n, k + 1 - j % 2), r * .55, 3, mat, col, par)
            if lod == 0: tube(m, P(j / n, k), P(j / n, k + 1), r * .5, 3, mat, col, par)
def redlamp(m, lod, x, y, z): # red light for aircraft
    if lod == 0: m.cyl((x, y - .25, z), (x, y, z), .16, .16, 6, 'METAL', DARK); m.cyl((x, y, z), (x, y + .5, z), .26, .20, 8, 'EMISSIVE', RED, 200 | DAYLIT)
    else: s = (.30, .55)[lod - 1]; m.box((x, y + s, z), (s, s, s), 'EMISSIVE', RED, (200, 160)[lod - 1] | DAYLIT, skip='d')
def mast(m, lod, x, z, y0, h, r, col=SILVER, par=0, stages=3): # tapering spire with collars and red lights
    n = (10, 6, 4)[lod]; f = lambda t: r * (1 - t) ** .8 + .14
    if lod == 2: m.cyl((x, y0, z), (x, y0 + h, z), r, .3, 4, 'METAL', col, par, False, False); redlamp(m, 2, x, y0 + h - .6, z); return
    for k in range(stages):
        a, b = k / stages, (k + 1) / stages; ra = f(a) * (1 if k == 0 else .84); m.cyl((x, y0 + h * a, z), (x, y0 + h * b, z), ra, f(b), n, 'METAL', col, par, False)
        if k: m.cyl((x, y0 + h * a - .25, z), (x, y0 + h * a + .25, z), f(a) + .5, f(a) + .5, n, 'METAL', col, 0, True, False)
        if k and lod == 0:
            for s in (-1, 1): redlamp(m, lod, x + s * (f(a) + .3), y0 + h * a + .5, z)
    redlamp(m, lod, x, y0 + h - .1, z)
def plant(m, lod, x, z, y, nx, nz, r, s=3.4): # rows of cooling towers
    if lod == 2: m.box((x, y + 1.5, z), (nx * s / 2, 1.5, nz * s / 2), 'METAL', STEEL, skip='d'); return
    for i in range(nx):
        for j in range(nz):
            cx, cz, h = x + (i - (nx - 1) / 2) * s, z + (j - (nz - 1) / 2) * s, 1.35 + r.uniform(-.1, .25); g = r.uniform(.42, .58); m.box((cx, y + h + .25, cz), (s * .44, h, s * .44), 'METAL', (g, g, g * .98), skip='d')
            if lod: continue
            m.box((cx, y + .12, cz), (s * .40, .13, s * .40), 'METAL', DARK, skip='du'); m.cyl((cx, y + 2 * h + .25, cz), (cx, y + 2 * h + .75, cz), s * .34, s * .37, 12, 'METAL', (g * .8,) * 3, caps=False); m.cyl((cx, y + 2 * h + .4, cz), (cx, y + 2 * h + .42, cz), s * .34, s * .34, 12, 'METAL', DARK)
            for k in range(4): m.box((cx, y + .75 + k * .45, cz), (s * .455, .05, s * .455), 'METAL', CHAR)
def crane(m, lod, x, z, y, rot, reach=9): # rail mounted window cleaning crane
    if lod == 2: return
    o = M(); o.box((0, .6, 0), (1.5, .6, 1.1), 'METAL', (.62, .60, .55), skip='d'); o.box((0, 2.2, 0), (.45, 1.2, .45), 'METAL', SILVER, skip='du'); o.box((0, 3.6, reach / 2 - 2), (.30, .28, reach / 2), 'METAL', SILVER); o.box((0, 3.5, -2.6), (.8, .55, .7), 'METAL', CHAR)
    if lod == 0:
        o.box((0, 3.2, reach - 2), (1.3, .10, .16), 'METAL', SILVER)
        for s in (-1, 1): o.box((s * 1.2, 2.4, reach - 2), (.02, .8, .02), 'METAL', DARK); o.box((s * .9, .08, 0), (.08, .08, 4), 'METAL', DARK)
        o.box((0, 1.25, reach - 2), (1.5, .5, .4), 'METAL', (.70, .71, .70))
    m.add(o, (x, y, z), rot)
def helipad(m, lod, x, z, y, r, up=2.2):
    n = (28, 16, 8)[lod]; m.cyl((x, y + up, z), (x, y + up + .45, z), r, r, n, 'METAL', (.26, .28, .29), 0, True, False)
    if lod == 2: m.cyl((x, y, z), (x, y + up, z), r * .5, r * .5, 5, 'METAL', CHAR, 0, False, False); return
    t = y + up + .475; ring = lambda a, b, c: [m.poly([(x + q * sin(tau * (k + e) / n), t, z + q * cos(tau * (k + e) / n)) for q, e in ((b, 0), (b, 1), (a, 1), (a, 0))], 'METAL', c) for k in range(n)]
    ring(r * .86, r * .91, WHITE); ring(r * .52, r * .57, (.72, .55, .08))
    for a, b, c, d in ((-.26, -.17, -.30, .30), (.17, .26, -.30, .30), (-.17, .17, -.05, .05)): m.poly([(x + a * r, t, z + d * r), (x + b * r, t, z + d * r), (x + b * r, t, z + c * r), (x + a * r, t, z + c * r)], 'METAL', WHITE)
    for k in range(8 if lod else 16):
        a = tau * k / (8 if lod else 16); X, Z = sin(a), cos(a)
        if k % 2 == 0: tube(m, (x + X * r * .45, y, z + Z * r * .45), (x + X * r * .92, y + up, z + Z * r * .92), .16, 3 + (lod == 0) * 2, col=STEEL)
        if lod == 0: tube(m, (x + X * r, y + up + .2, z + Z * r), (x + X * (r + 1.3), y + up + .5, z + Z * (r + 1.3)), .04, 3, col=STEEL); m.box((x + X * (r - .3), t + .1, z + Z * (r - .3)), (.12, .1, .12), 'EMISSIVE', LIME if k % 4 else COOL, 90, skip='d')
    if lod == 0: m.cyl((x, y + up + .50, z), (x, y + up + .53, z), r + 1.3, r + 1.3, n, 'METAL', STEEL, caps=False)
    for s in (-1, 1): redlamp(m, lod, x + s * (r + .3), y + up + .35, z)
def clutter(m, lod, x0, x1, z0, z1, y, r, n): # stair head, ducts, tanks and boxes that every flat roof collects
    if lod == 2: return
    for k in range(n if lod == 0 else max(1, n // 3)):
        x, z, t = r.uniform(x0, x1), r.uniform(z0, z1), r.random(); g = r.uniform(.35, .6)
        if t < .4: h = r.uniform(.5, 1.3); m.box((x, y + h, z), (r.uniform(.6, 1.6), h, r.uniform(.5, 1.2)), 'METAL', (g, g, g), rot=r.choice((0, 0, pi / 2)), skip='d')
        elif t < .7: m.box((x, y + .55, z), (r.uniform(2, 4), .28, .35), 'GALV', rot=r.choice((0, pi / 2))); lod == 0 and [m.box((x, y + .13, z), (.3, .14, .3), 'CONCRETE', skip='d')]
        elif t < .85: m.cyl((x, y, z), (x, y + 1.9, z), .8, .8, 10 if lod == 0 else 6, 'GALV')
        else: m.box((x, y + 1.35, z), (1.3, 1.35, 1.7), 'CONCRETE', (.5, .5, .5), skip='d'); lod == 0 and quad(m, x - .5, x + .5, y, y + 2.05, z + 1.72, 'METAL', STEEL)
def tuft(m, x, y, z, w, h, d, n, r, g0=1): # leaves in a box: hedges and planter shrubs
    for k in range(n):
        o = V(r.uniform(-1, 1), r.random() ** .7, r.uniform(-1, 1)); p = V(x + o.x * w, y + o.y * h, z + o.z * d); a = V(r.uniform(-1, 1), r.uniform(-.4, .6), r.uniform(-1, 1)).normalized(); b = a.cross(V(r.uniform(-1, 1), 1, r.uniform(-1, 1))).normalized(); s = min(.55, .30 * (w * h * d * 60 / n) ** .28) * r.uniform(.8, 1.3); g = g0 * r.uniform(.6, 1.05) * (.62 + .38 * o.y); c = k * 3; m.poly([p - a * s - b * s, p + a * s - b * s, p + a * s + b * s, p - a * s + b * s], 'LEAF', (.40 * g, .53 * g, .23 * g), 3, [(c, 0), (c + 3, 0), (c + 3, 3), (c, 3)])
def planter(m, lod, x, y, z, w, d, r, h=.55, bush=.8, col=(.42, .42, .41)): # stone trough with a hedge; w, d half sizes
    m.box((x, y + h / 2, z), (w, h / 2, d), 'STONE', col, 1, skip='du' if lod == 0 else 'd')
    if lod == 0: i = .10; m.poly([(x - w, y + h, z + d), (x + w, y + h, z + d), (x + w - i, y + h, z + d - i), (x - w + i, y + h, z + d - i)], 'STONE', col, 1); m.poly([(x + w, y + h, z + d), (x + w, y + h, z - d), (x + w - i, y + h, z - d + i), (x + w - i, y + h, z + d - i)], 'STONE', col, 1); m.poly([(x + w, y + h, z - d), (x - w, y + h, z - d), (x - w + i, y + h, z - d + i), (x + w - i, y + h, z - d + i)], 'STONE', col, 1); m.poly([(x - w, y + h, z - d), (x - w, y + h, z + d), (x - w + i, y + h, z + d - i), (x - w + i, y + h, z - d + i)], 'STONE', col, 1); m.poly([(x - w + i, y + h - .06, z + d - i), (x + w - i, y + h - .06, z + d - i), (x + w - i, y + h - .06, z - d + i), (x - w + i, y + h - .06, z - d + i)], 'LEAF', (.10, .09, .05))
    tuft(m, x, y + h, z, w * .92, bush, d * .8, max(6, int((26 if lod == 0 else 5) * w)), r)
def tree(m, lod, x, y, z, h, r):
    if lod < 2: m.cyl((x, y, z), (x + r.uniform(-.2, .2), y + h * .55, z), .11, .07, 5 if lod == 0 else 3, 'BARK', (.36, .28, .22), 1, False)
    tuft(m, x, y + h * .42, z, h * .32, h * .58, h * .32, (44, 9, 3)[lod], r, 1.05)

# ------------------------------------------------------------ street level. Local space of one side: x along the wall, z = 0 the recessed ground floor front, rec the building line, b the floor, G the soffit
def lobby(m, lod, x0, x1, b, G, rec, r, wall, tone, canopy=True, line=None):
    lc = WARM if tone == 2 else COOL; w, xc, h = x1 - x0, (x0 + x1) / 2, G - b; D = min(6.5, w * .4 + 1.5)
    m.poly([(x0, b, 0), (x1, b, 0), (x1, b, -D), (x0, b, -D)], 'STONE', (.62, .60, .57), 2); m.poly([(x0, b, 0), (x0, b, -D), (x0, G, -D), (x0, G, 0)], *wall[:3], [(0, b), (D, b), (D, G), (0, G)]); m.poly([(x1, b, -D), (x1, b, 0), (x1, G, 0), (x1, G, -D)], *wall[:3], [(0, b), (D, b), (D, G), (0, G)])
    quad(m, x0, x1, b, G, -D, *wall[:3]); m.poly([(x0, G, -D), (x1, G, -D), (x1, G, 0), (x0, G, 0)], 'METAL', (.70, .70, .68))
    n = max(2, round(w / 2.6))
    for k in range(n): # light strips in the ceiling
        x = x0 + w * (k + .5) / n; m.poly([(x - .14, G - .03, -D + .5), (x + .14, G - .03, -D + .5), (x + .14, G - .03, -.6), (x - .14, G - .03, -.6)], 'EMISSIVE', lc, 34)
    quad(m, x0 + .4, x1 - .4, b + h * .62, b + h * .62 + .10, -D + .03, 'EMISSIVE', lc, 30)
    if lod == 0:
        m.box((xc + w * .22, b + .55, -D + 1.7), (min(2.4, w * .14), .55, .38), 'STONE', (.30, .29, .28), 1, skip='d'); m.box((xc + w * .22, b + 1.13, -D + 1.7), (min(2.5, w * .145), .03, .46), 'METAL', WHITE); m.box((xc + w * .22, b + .10, -D + 2.1), (min(2.3, w * .135), .03, .03), 'EMISSIVE', lc, 40)
        for k in range(4): m.box((xc - w * .30 + k * .9, b + .5, -D + 2.4), (.11, .5, .75), 'METAL', SILVER, skip='d') # gates to the lifts
        for k in range(3): x = xc - w * .30 + k * 1.75; quad(m, x - .6, x + .6, b, b + 2.4, -D + .035, 'METAL', (.48, .47, .45)); quad(m, x - .64, x + .64, b + 2.44, b + 2.5, -D + .035, 'EMISSIVE', lc, 26)
    m.box((xc, G - .28, -.06), (w / 2, .28, .13), 'METAL', CHAR, skip='lr')
    if lod == 0: # posts and rails of the tall glass, a revolving door between two swing doors
        k = max(3, round(w / 1.9)); k += 1 - k % 2; ps = [x0 + w * i / k for i in range(k + 1)]
        for x in ps: m.box((x, b + (h - .5) / 2, -.06), (.045, (h - .5) / 2, .11), 'METAL', CHAR, skip='du')
        for y in (b + 2.75, b + 2.75 + (h - 3.3) / 2): m.box((xc, y, -.06), (w / 2, .04, .07), 'METAL', CHAR, skip='lr')
        for s in (-1, 1): X = xc + s * w / k; [m.box((X + e * .06, b + 1.15, .08), (.02, .45, .025), 'METAL', WHITE) for e in (-1, 1)]; m.box((X, b + .12, -.02), (.9, .10, .04), 'METAL', STEEL, skip='d')
        m.cyl((xc, b + 2.45, .05), (xc, b + 2.78, .05), 1.28, 1.28, 18, 'METAL', CHAR); m.cyl((xc, b + 2.42, .05), (xc, b + 2.45, .05), 1.0, 1.0, 14, 'EMISSIVE', lc, 26)
        for j in range(8): a = tau * j / 8 + .35; m.box((xc + 1.2 * sin(a), b + 1.23, .05 + 1.2 * cos(a)), (.035, 1.22, .035), 'METAL', CHAR, skip='du')
        for j in range(2): a = .5 + j * pi / 2; [m.box((xc, y, .05), (1.14, e, .02), 'METAL', STEEL, rot=a) for y, e in ((b + .12, .11), (b + 1.05, .025), (b + 2.36, .05))]
        m.cyl((xc, b, .05), (xc, b + 2.45, .05), .04, .04, 6, 'METAL', STEEL, caps=False)
    if canopy:
        cw, y, z1 = min(w / 2, max(3.4, w * .33)), b + 3.7, rec + 1.35; m.box((xc, y + .14, z1 / 2), (cw, .14, z1 / 2), 'METAL', WHITE if tone != 2 else BRONZE, skip='b')
        e = line or lc; m.box((xc, y + .14, z1 + .015), (cw + .02, .05, .02), 'EMISSIVE', e, 70 if line else 32)
        for k in range(1 if lod else 5): X = xc + ((k + .5) / 5 * 2 - 1) * cw if lod == 0 else xc; hw = .35 if lod == 0 else cw * .4; m.poly([(X - hw, y - .02, .5), (X + hw, y - .02, .5), (X + hw, y - .02, z1 - .5), (X - hw, y - .02, z1 - .5)], 'EMISSIVE', lc, 26 if lod == 0 else 22)
        if lod == 0:
            for s in (-1, 1): tube(m, (xc + s * cw * .8, y + .28, z1 - .4), (xc + s * cw * .8, G - .1, max(.3, rec - .3)), .035, 5, col=STEEL)
def shops(m, lod, x0, x1, b, G, rec, r, neon, seed):
    w = x1 - x0; n = max(1, round(w / 2.7)); quad(m, x0, x1, b, b + 4.4, 0, 'SHOP', (.72, .72, .70), seed, r.randrange(6) * 8.1, 0)
    y = b + 4.4; m.box(((x0 + x1) / 2, (y + G) / 2, .06), (w / 2, (G - y) / 2, .10), 'METAL', CHAR if neon else STEEL, skip='lrb')
    units = max(1, round(w / 8.1)); u = w / units
    for k in range(units):
        X = x0 + u * (k + .5); sh = min(1.15, (G - y) * .8)
        if lod == 0: m.box((x0 + u * k + .12, b + 2.2, .08), (.12, 2.2, .14), 'METAL', CHAR, skip='du')
        if neon or r.random() < .5: sw = min(u * .8, sh * 4); sign(m, X, y + (G - y) / 2, .17, sw, sw / 4, 1, r.randrange(15), 46 if neon else 20)
        elif lod == 0: m.box((X, y + (G - y) / 2, .20), (u * .28, .16, .04), 'EMISSIVE', COOL, 26)
        if lod == 0 and r.random() < .55: c = r.choice(((.10, .22, .24), (.32, .08, .07), (.60, .57, .50), (.09, .10, .13))); m.poly([(X - u * .42, b + 2.95, 1.25), (X + u * .42, b + 2.95, 1.25), (X + u * .42, b + 3.5, .1), (X - u * .42, b + 3.5, .1)], 'METAL', c); m.poly([(X + u * .42, b + 2.93, 1.25), (X - u * .42, b + 2.93, 1.25), (X - u * .42, b + 3.48, .1), (X + u * .42, b + 3.48, .1)], 'METAL', c); quad(m, X - u * .42, X + u * .42, b + 2.68, b + 2.95, 1.252, 'METAL', c)
def glass(m, lod, x0, x1, b, G, rec, r, col, par, hedge):
    quad(m, x0, x1, b, G, 0, 'CURTAIN', col, par, 0, b)
    if lod == 0:
        n = max(1, round((x1 - x0) / 3)); [m.box((x0 + (x1 - x0) * k / n, (b + G) / 2, .10), (.05, (G - b) / 2, .14), 'METAL', CHAR, skip='bdu') for k in range(n + 1)]; m.box(((x0 + x1) / 2, b + .12, .06), ((x1 - x0) / 2, .12, .09), 'METAL', DARK, skip='bdlr')
    if hedge: n = max(1, int((x1 - x0) / 5)); [planter(m, lod, x0 + (x1 - x0) * (k + .5) / n, b, rec * .55, (x1 - x0) / n * .38, .42, r) for k in range(n)]
def service(m, lod, x0, x1, b, G, rec, r, kind, mat): # closed bay in the building line: grilles, shutters, plant doors
    z = rec - .18; w, xc = x1 - x0, (x0 + x1) / 2; quad(m, x0, x1, b, G, z, *mat); quad_ = lambda s, x: m.poly([(x, b, z), (x, b, 0), (x, G, 0), (x, G, z)][::s], *mat[:3], [(z, b), (0, b), (0, G), (z, G)][::s]); quad_(1, x1); quad_(-1, x0)
    if kind == 'vent':
        n = max(1, round(w / 3.2)); s = w / n
        for k in range(n):
            X = x0 + s * (k + .5); hw = s * .40; quad(m, X - hw, X + hw, b + .9, G - .9, z + .02, 'METAL', DARK)
            if lod == 0: [m.box((X, b + 1.0 + (G - b - 2) * (j + .5) / 14, z + .07), (hw, .05, .06), 'METAL', STEEL, skip='blr') for j in range(14)]; [m.box((X + e * hw, (b + G) / 2, z + .07), (.05, (G - b - 1.8) / 2, .08), 'METAL', CHAR, skip='b') for e in (-1, 1)]
    if kind == 'dock':
        hw = min(2.4, w * .30); X = x0 + w * .38; quad(m, X - hw, X + hw, b, b + 4.0, z + .02, 'SIDING', (.60, .61, .62), 4); m.box((X, b + 4.15, z + .12), (hw + .2, .18, .14), 'METAL', CHAR, skip='b'); quad(m, X + hw + .9, X + hw + 1.9, b, b + 2.1, z + .025, 'METAL', (.32, .36, .38))
        if lod == 0:
            for s in (-1, 1): m.box((X + s * (hw + .1), b + 2, z + .06), (.10, 2, .09), 'METAL', CHAR, skip='bd'); m.cyl((X + s * (hw + .35), b, z + .55), (X + s * (hw + .35), b + 1.0, z + .55), .11, .11, 8, 'METAL', (.75, .52, .05))
            m.box((X + hw + 1.75, b + 1.05, z + .06), (.02, .10, .03), 'METAL', SILVER); m.box((X + hw + 1.4, b + 2.45, z + .10), (.28, .06, .10), 'EMISSIVE', COOL, 40, skip='b'); m.box((X, b + 4.75, z + .10), (.5, .06, .10), 'EMISSIVE', COOL, 40, skip='b')
            for j in range(3): X2 = x1 - .5 - j * .28; m.cyl((X2, b, z + .14), (X2, G, z + .14), .07, .07, 6, 'GALV', caps=False)
    if kind == 'wall' and lod == 0:
        for k in range(max(1, int(w / 4))): X = x0 + w * (k + .5) / max(1, int(w / 4)); m.box((X, b + 3.2, z + .07), (.07, .55, .08), 'EMISSIVE', COOL, 26, skip='b')
def podium(m, lod, pts, H, spec, seed, G=8, rec=2.4, b=.3, face=('CURTAIN', (1, 1, 1), 0), base=('STONE', (.40, .40, .40), 1), wall=('STONE', (.58, .56, .53), 1), glassy=None, tone=1, neon=False, edge=None, pillar=(.42, 'CONCRETE', (.62, .62, .60)), smooth=False, roof=True, canopy=True, step=True, hedge=True, sills=True):
    """Street level on any convex plan. spec: per side a list of (kind, share); kinds lobby, shop, glass, vent, dock, wall. The ground floor stands back by rec behind columns; the floors above, G to H, wear `face`."""
    r = random.Random(seed); n = len(pts); inn = inset(pts, rec); glassy = glassy or (face[1], curtain(0, seed, tone))
    if lod == 2: skin(m, [at(pts, -2.5), at(pts, b)], *base, smooth); skin(m, [at(pts, b), at(pts, H)], *(face if face[0] == 'CURTAIN' else ('CURTAIN',) + tuple(glassy)), smooth); roof and cap(m, pts, H); return
    skin(m, [at(pts, -2.5), at(pts, b)], *base, smooth); rim(m, pts, inn, b, 'STONE', (.50, .50, .49), 2); skin(m, [at(pts, G), at(pts, H)], *face, smooth); rim(m, pts, inn, G, 'METAL', (.62, .63, .63), 0, True)
    if edge: band(m, pts, G + .06, G + .22, .05, 'EMISSIVE', edge, 90 if neon else 30, smooth)
    elif lod == 0: band(m, pts, G - .02, G + .35, .10, 'METAL', CHAR, 0, smooth, True)
    for i in range(n):
        W, Wo = width(inn, i), width(pts, i); o = M(); sp = spec[i % len(spec)]; tot = sum(s for _, s in sp); x = -W / 2; cx = []
        for kind, share in sp:
            x1 = x + W * share / tot
            if kind == 'lobby': lobby(o, lod, x, x1, b, G, rec, r, wall, tone, canopy, edge if neon else None); cx.append((x + x1) / 2)
            elif kind == 'shop': shops(o, lod, x, x1, b, G, rec, r, neon, r.randrange(60000))
            elif kind == 'glass': glass(o, lod, x, x1, b, G, rec, r, glassy[0], glassy[1], hedge and rec > 1.8)
            else: service(o, lod, x, x1, b, G, rec, r, kind, base[:1] + (tuple(min(1, c * 1.25) for c in base[1]),) + base[2:])
            if kind in ('lobby', 'shop') and step and lod == 0: k = round(b / .15) - 1; [o.box(((x + x1) / 2, (b - .15 * (j + 1)) / 2 - .5, rec + .19 * (j + 1)), ((x1 - x) / 2, (b - .15 * (j + 1)) / 2 + .5, .19 * (j + 1)), 'STONE', (.55, .55, .54), 2, skip='db') for j in range(k)]
            x = x1
        solid = []; x = -W / 2
        for kind, share in sp: x1 = x + W * share / tot; kind in ('vent', 'dock', 'wall') and solid.append((x - .6, x1 + .6)); x = x1
        if pillar: # columns under the front edge
            R_, pm, pc = pillar; k = max(1, round((Wo - 2 * R_) / 6.2))
            for j in range(0 if n < 9 else 1, k + 1 if n < 9 else k + 1):
                X = -Wo / 2 + R_ + .35 + (Wo - 2 * R_ - .7) * j / k if n < 9 else 0
                if n >= 9 and j > 1: break
                if j == 0 and n < 9: continue # the neighbour side sets the corner column
                if any(a < X < e for a, e in solid) or any(abs(X - c) < 2.4 for c in cx): continue
                o.cyl((X, b, rec - R_ - .35), (X, G, rec - R_ - .35), R_, R_, 14 if lod == 0 else 6, pm, pc, caps=False); lod == 0 and o.cyl((X, b, rec - R_ - .35), (X, b + .12, rec - R_ - .35), R_ + .06, R_ + .06, 14, 'METAL', CHAR)
        if lod == 0: # downlights in the soffit
            k = max(1, round(W / 4)); [o.poly([(X - .16, G - .02, rec / 2 - .16), (X + .16, G - .02, rec / 2 - .16), (X + .16, G - .02, rec / 2 + .16), (X - .16, G - .02, rec / 2 + .16)], 'EMISSIVE', WARM if tone == 2 else COOL, 60) for X in (-W / 2 + W * (j + .5) / k for j in range(k)) if not any(a + .6 < X < e - .6 for a, e in solid)]
        side(m, inn, i, o)
    if roof: top(m, lod, pts, H, 'METAL', CHAR, 1.1, .4, smooth)
def out(m, hz): o = M(); o.add(m, (0, 0, -hz)); return o
def lights(hz, tone, xs=(0,), z=1.2, y=5, k=1, extra=()): c = (26, 19, 11) if tone == 2 else (17, 21, 27); return [(x, y, z - 2.4, *(v * k for v in c), 20, .5) for x in xs] + [(x, y_, z_ - hz, *q) for x, y_, z_, *q in extra]
L3 = lambda lod, *a: a[lod]
FAR = (160, 900, 9000)
def tower(name, make, hx, hz, h, tags, boxes=None, lights=(), weight=1.0): model(name, lambda l: out(make(l), hz), 'tower', hx, hz, h, far=FAR, boxes=[(0, -hz, hx - .5, hz - .5, -2.5, h)] if boxes is None else [(x, z - hz, *q) for x, z, *q in boxes], lights=lights, tags=tags, weight=weight)

# ------------------------------------------------------------ the three icons
def needle(lod): # observation tower: three curved lattice legs lean on a slim shaft and carry two decks
    m = M(); r = random.Random(3); P0 = oval(L3(lod, 48, 24, 10), 29.8); steel, flood = (.80, .83, .86), 40
    skin(m, [at(P0, -2.5), at(P0, .3)], 'STONE', (.42, .42, .42), 1, lod < 2); cap(m, P0, .3, 'STONE', (.52, .52, .51), 2)
    # hall between the legs
    hall = oval(L3(lod, 12, 12, 7), 16.5, a0=pi / 12 if lod < 2 else pi / 7)
    if lod == 2: skin(m, [at(hall, .3), at(hall, 12)], 'CURTAIN', (.86, .93, 1), curtain(0, 5, 1)); cap(m, hall, 12)
    else:
        podium(m, lod, hall, 12, [[('glass', 1)], [('shop', 1)], [('glass', 1)], [('vent', 1)], [('dock', 1)], [('glass', 1)], [('glass', 1)], [('wall', 1)], [('shop', 1)], [('glass', 1)], [('glass', 1)], [('lobby', 1)]], 31, G=8, rec=1.9, b=.45, face=('CURTAIN', (.86, .93, 1), curtain(0, 5, 1)), tone=1, edge=ICE, pillar=None, step=False, hedge=False)
        band(m, hall, 11.6, 12.0, 1.6, 'METAL', WHITE)
    core = [(0.4, 5.6), (120, 4.8), (250, 4.0), (338, 3.2)]; n = L3(lod, 20, 9, 5); skin(m, [at(oval(n, q), y) for y, q in core], 'METAL', (.50, .54, .60), 20, lod < 2)
    Y = 246; path = lambda t, s, a: (lambda y, R_, w: V(R_ * sin(a) + s * w * cos(a), y, R_ * cos(a) - s * w * sin(a)))(.3 + (Y - .3) * t, 4.6 + 22.0 * (1 - t) ** 1.75, 1.5 + 2.8 * (1 - t))
    segs = L3(lod, 22, 8, 3)
    for j in range(3):
        a = pi / 3 + j * tau / 3
        for s in (-1, 1):
            for k in range(segs): f, g = k / segs, (k + 1) / segs; tube(m, path(f, s, a), path(g, s, a), .1 + 1.1 - .45 * f, L3(lod, 8, 5, 3), 'METAL', steel, flood, .1 + 1.1 - .45 * g)
        if lod == 2: continue
        for k in range(segs):
            f, g = k / segs, (k + 1) / segs; tube(m, path(f, -1, a), path(g, 1, a), .38, 3 + 2 * (lod == 0), 'METAL', steel, flood); lod == 0 and tube(m, path(f, 1, a), path(g, -1, a), .38, 5, 'METAL', steel, flood); lod == 0 and k and tube(m, path(f, -1, a), path(f, 1, a), .38, 5, 'METAL', steel, flood)
            if k and k % L3(lod, 3, 3, 1) == 0: # struts to the shaft and ties between the legs
                p = (path(f, -1, a) + path(f, 1, a)) / 2; tube(m, p, (p.x * .22, p.y + 4, p.z * .22), .32, L3(lod, 6, 3, 3), 'METAL', steel, flood); q = path(f, -1, a + tau / 3); tube(m, path(f, 1, a), q, .30, L3(lod, 6, 3, 3), 'METAL', (.72, .16, .08), flood)
        lod == 0 and [m.box((*(path(0, s, a) * 1 + V(0, .5, 0)),), (1.3, .9, 1.3), 'CONCRETE', (.62, .62, .60), rot=a, skip='d') for s in (-1, 1)]
    def deck(y0, R_, h, seed): # a lens: soffit cone, two floors of glass, roof cone
        n = L3(lod, 40, 16, 8); q = lambda s, y: at(oval(n, s), y); sm = lod < 2
        skin(m, [q(4.0, y0 - R_ * .45), q(R_ - .8, y0)], 'METAL', WHITE, 10, sm); skin(m, [q(R_, y0 + .9), q(R_ + 1.0, y0 + h)], 'CURTAIN', (.80, .92, 1), curtain(0, seed, 1), sm); skin(m, [q(R_ + 1.0, y0 + h), q(R_ * .30, y0 + h + R_ * .30)], 'METAL', (.72, .74, .76), 0, sm)
        if lod < 2:
            band(m, oval(n, R_ - .2), y0, y0 + .9, .5, 'METAL', (.72, .16, .08), 14, True); band(m, oval(n, R_ + .8), y0 + h, y0 + h + .5, .7, 'METAL', WHITE, 10, True)
            if lod == 0: band(m, oval(n, R_ + .4), y0 + h / 2 - .15, y0 + h / 2 + .15, .45, 'METAL', WHITE, 0, True); band(m, oval(n, R_ - 1.4), y0 - .28, y0 - .12, .3, 'EMISSIVE', ICE, 50, True); [m.box((((R_ + .42) * sin(tau * k / 20)), y0 + h / 2, (R_ + .42) * cos(tau * k / 20)), (.07, h / 2, .55), 'METAL', WHITE, rot=tau * k / 20, skip='du') for k in range(20)]
    deck(238, 16, 8, 41); deck(318, 9.5, 8, 47)
    if lod < 2: band(m, oval(n, 3.6), 284, 285, 2.0, 'METAL', (.72, .16, .08), 14, True); [redlamp(m, lod, 5.3 * sin(a), 285.3, 5.3 * cos(a)) for a in (0, tau / 3, tau * 2 / 3)]
    # aerial
    if lod == 2: m.cyl((0, 329, 0), (0, 420, 0), 2.0, .4, 4, 'METAL', (.78, .30, .24), 8, False, False); redlamp(m, 2, 0, 418.9, 0)
    else:
        for k, (y0, y1, w0, w1) in enumerate(((328, 352, 3.6, 2.8), (352, 376, 2.5, 2.0), (376, 396, 1.7, 1.3))): c = (.72, .16, .08) if k % 2 == 0 else WHITE; truss(m, lod, (0, y0, 0), (0, y1, 0), w0, w1, 7, .20, c, par=12); m.cyl((0, y0, 0), (0, y1, 0), w0 * .22, w1 * .22, 6, 'METAL', c, 8, False); band(m, oval(8, w1 * .8), y1 - .3, y1, .7, 'METAL', WHITE); redlamp(m, lod, w1 * .8 + .4, y1 + .2, 0); redlamp(m, lod, -w1 * .8 - .4, y1 + .2, 0)
        m.cyl((0, 396, 0), (0, 419.5, 0), .75, .22, 8, 'METAL', (.72, .16, .08), 12, False)
        if lod == 0: [m.box((sin(a) * 1.7, y, cos(a) * 1.7), (.3, 2.2, .10), 'METAL', WHITE, rot=a) for y in (335, 341, 347) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)]
        redlamp(m, lod, 0, 419.5, 0)
    if lod < 2: [tree(m, lod, 24.5 * sin(a), .3, 24.5 * cos(a), 5.5, r) for a in (.55, -.55, pi - .5, pi + .5, 1.75, -1.75)]
    return m
def halo(lod): # slab whose head is an eye: a round opening rimmed with light
    m = M(); C, w, Ro, Ri = 350, 23, 23, 15; d = lambda y: 12 - 6.5 * (y - 12) / 361; st = curtain(2, 11, 0); gl = (.62, .74, .88); n = L3(lod, 48, 28, 16)
    podium(m, lod, cham(29, 19, 3), 12, [[('shop', 1), ('lobby', 1.4), ('shop', 1)], [('glass', 1)], [('glass', 1)], [('glass', 1)], [('vent', 1), ('dock', 1), ('glass', 1.5), ('wall', .6)], [('glass', 1)], [('shop', 1)], [('glass', 1)]], 12, face=('CURTAIN', gl, curtain(0, 12, 1)), tone=0, neon=True, edge=CYAN, base=('STONE', (.22, .23, .25), 1), wall=('STONE', (.30, .32, .36), 1))
    ys = [12, C - Ro]; f = lambda x, y, s: (s * x, y, s * d(y)) # s = -1 is the back
    for s in (1, -1):
        m.poly([f(-w, 12, s), f(w, 12, s), f(w, C - Ro, s), f(-w, C - Ro, s)], 'CURTAIN', gl, st, [(0, 12), (2 * w, 12), (2 * w, C - Ro), (0, C - Ro)])
        for k in range(n):
            q = []
            for e, a in ((0, k), (0, k + 1), (1, k + 1), (1, k)): t = tau * a / n - pi / 4; c, z = cos(t), sin(t); g = Ri if e else Ro / (1 if z >= 0 else max(abs(c), abs(z))); q.append((g * c, C + g * z))
            m.poly([f(x, y, s) for x, y in q], 'CURTAIN', gl, st, [(x + w, y) for x, y in q])
    for s in (1, -1): m.poly([(s * w, 12, s * d(12)), (s * w, 12, -s * d(12)), (s * w, C, -s * d(C)), (s * w, C, s * d(C))], 'CURTAIN', gl, st, [(60, 12), (60 + 2 * d(12), 12), (60 + d(12) + d(C), C), (60 + d(12) - d(C), C)])
    arc = lambda R_, y0=0: [(R_ * cos(pi * k / (n // 2)), C + R_ * sin(pi * k / (n // 2))) for k in range(n // 2 + 1)]
    A_ = arc(Ro)
    for (x0, y0), (x1, y1) in zip(A_, A_[1:]): m.poly([(x0, y0, d(y0)), (x0, y0, -d(y0)), (x1, y1, -d(y1)), (x1, y1, d(y1))], 'METAL', STEEL, 0, None, lod < 2)
    H_ = [(Ri * cos(tau * k / n), C + Ri * sin(tau * k / n)) for k in range(n + 1)]
    for (x0, y0), (x1, y1) in zip(H_, H_[1:]): m.poly([(x0, y0, -d(y0)), (x0, y0, d(y0)), (x1, y1, d(y1)), (x1, y1, -d(y1))], 'METAL', WHITE, 24, None, lod < 2)
    for s in (1, -1): # the glowing rim, a raised hoop on both faces
        for k in range(n):
            a, b = tau * k / n, tau * (k + 1) / n; G_ = lambda R_, t, o: (s * R_ * cos(t), C + R_ * sin(t), s * (d(C + R_ * sin(t)) + o)); m.poly([G_(Ri - .02, a, .5), G_(Ri + 1.3, a, .5), G_(Ri + 1.3, b, .5), G_(Ri - .02, b, .5)], 'EMISSIVE', CYAN, 110)
            if lod < 2: m.poly([G_(Ri + 1.3, a, .5), G_(Ri + 1.3, a, 0), G_(Ri + 1.3, b, 0), G_(Ri + 1.3, b, .5)], 'METAL', DARK); m.poly([G_(Ri, a, 0), G_(Ri, a, .5), G_(Ri, b, .5), G_(Ri, b, 0)], 'EMISSIVE', CYAN, 80)
        for e in (1, -1): # lines of light up the edges
            q = [(e * (w - .55), 12), (e * (w - .05), 12), (e * (w - .05), C - 2), (e * (w - .55), C - 2)][::e]; m.poly([(s * x, y, s * (d(y) + (.25 if lod < 2 else .3))) for x, y in q], 'EMISSIVE', CYAN, 80)
            if lod < 2: x = e * (w - .60); m.poly([(s * x, y, s * (d(y) + o)) for y, o in ((12, .25), (12, 0), (C - 2, 0), (C - 2, .25))][:: -e], 'METAL', DARK); x = e * (w - .04); m.poly([(s * x, y, s * (d(y) + o)) for y, o in ((12, .25), (12, 0), (C - 2, 0), (C - 2, .25))][::e], 'METAL', DARK)
        if lod < 2: # deep mullions that catch the light
            for x in [-w + 1.5 + 4.0 * k for k in range(12)][1:-1]: y = C - (Ro if abs(x) > Ro * .98 else math.sqrt(max(0, (Ri + 1.4) ** 2 - x * x)) if abs(x) < Ri + 1.3 else 0); m.poly([(s * (x - .12), 12, s * (d(12) + .45)), (s * (x + .12), 12, s * (d(12) + .45)), (s * (x + .12), y, s * (d(y) + .45)), (s * (x - .12), y, s * (d(y) + .45))], 'METAL', STEEL); [m.poly([(s * (x + e * .12), yy, s * (d(yy) + o)) for yy, o in ((12, .45), (12, 0), (y, 0), (y, .45))][::e], 'METAL', STEEL) for e in (1, -1)]
    if lod < 2: # plant floors and a lounge at the bottom of the eye
        for y in (108, 212): [m.box((0, y + 2, s * (d(y + 2) + .1)), (w + .1, 2, .62), 'METAL', DARK, skip='') for s in (1, -1)]; [m.box((s * (w + .1), y + 2, 0), (.3, 2, d(y + 2) + .7), 'METAL', DARK) for s in (1, -1)]
        m.box((0, C - Ri + 1.1, 0), (6, 1.3, d(C - Ri) - .8), 'CURTAIN', (.8, .9, 1), curtain(0, 3, 1)); m.box((0, C - Ri + 2.5, 0), (6.6, .14, d(C - Ri) - .4), 'METAL', WHITE)
    else:
        for y in (108, 212): [m.poly([(s * -w, y, s * (d(y) + .12)), (s * w, y, s * (d(y) + .12)), (s * w, y + 4, s * (d(y + 4) + .12)), (s * -w, y + 4, s * (d(y + 4) + .12))], 'METAL', DARK) for s in (1, -1)]
    mast(m, lod, 0, 0, C + Ro - .5, 23.5, 1.5, WHITE, 10); return m
def helix(lod): # rounded square that turns by a third of a circle on its way up
    m = M(); col = (.80, .90, 1); st = curtain(1, 21, 0); y0, y1 = 16, 340; n = L3(lod, 54, 22, 12); N = L3(lod, 3, 2, 1); base = []
    for a in range(4): # each side N faces, then the white corner rib
        for k in range(N + 1): u = -18.6 + 37.2 * k / N; base += turn([(u, 21)], a * pi / 2)
    R_ = lambda t: at(turn(base, 1.95 * t ** 1.12, 1 - .40 * t ** 1.25), y0 + (y1 - y0) * t); rings = [R_(k / n) for k in range(n + 1)]; rib = {a * (N + 1) + N: ('METAL', WHITE, 8, False) for a in range(4)}
    podium(m, lod, cham(27, 27, 5), 16, [[('glass', 1), ('lobby', 1.3), ('glass', 1)], [('glass', 1)], [('shop', 1), ('glass', 1)], [('glass', 1)], [('vent', 1), ('glass', 1), ('dock', 1)], [('glass', 1)], [('glass', 1), ('shop', 1)], [('glass', 1)]], 22, G=8, rec=3, b=.45, face=('CURTAIN', col, curtain(1, 23, 0)), tone=0, edge=ICE, base=('STONE', (.62, .62, .60), 1), pillar=(.5, 'CONCRETE', (.75, .75, .73)))
    skin(m, rings, 'CURTAIN', col, st, True, over=rib)
    if lod < 2: # the ribs stand proud
        for a in range(4):
            i = a * (N + 1) + N; j = (i + 1) % len(base)
            for lo, hi in zip(rings, rings[1:]):
                g = lambda q, e: V(*q[i if e < 0 else j]) + (V(q[i][0] + q[j][0], 0, q[i][2] + q[j][2]).normalized() * .9); A0, B0, A1, B1 = g(lo, -1), g(lo, 1), g(hi, -1), g(hi, 1); m.poly([A0, B0, B1, A1], 'METAL', WHITE, 10); m.poly([lo[i], A0, A1, hi[i]], 'METAL', WHITE, 6); m.poly([B0, lo[j], hi[j], B1], 'METAL', WHITE, 6)
        if lod == 0:
            for k in range(3, n, 6): q = [(p[0], p[2]) for p in rings[k]]; band(m, q, rings[k][0][1] - .2, rings[k][0][1] + .2, .45, 'METAL', WHITE)
    # crown: glass screen round an open roof, then the spire
    T = [(p[0], p[2]) for p in rings[-1]]; I_ = inset(T, .5); sl = lambda x, z: y1 + 7 + x * .32
    skin(m, [at(T, y1), at(T, sl)], 'CURTAIN', col, st, True, over=rib); skin(m, [at(I_, y1), at(I_, sl)], 'METAL', STEEL, 0, True, flip=True)
    if lod < 2: rim(m, T, I_, lambda x, z: sl(x, z), 'METAL', WHITE, 8); plant(m, lod, 0, -5, y1, 3, 1, random.Random(5)); crane(m, lod, -5, 3, y1, 1.2)
    cap(m, I_, y1); mast(m, lod, 0, 0, y1, 28, 1.9, WHITE, 12); return m

# ------------------------------------------------------------ 270 to 340 m
def sail(lod): # a curved sail of glass hung on a mast
    m = M(); col = (.70, .86, 1); st = curtain(0, 31, 0); n = L3(lod, 14, 8, 4); ky = L3(lod, 30, 14, 9); xr = lambda t: -19 + 40.5 * (1 - t ** 1.9) + 1.6; dp = lambda t: 14.5 * (1 - .72 * t ** 1.4)
    def R_(t):
        a, d, y = xr(t), dp(t), 12 + 304 * t; f = [k / n for k in range(n + 1)]; s = lambda u: 1.1 * (1 - u) + .5 * u + d * (1 - u) ** .62 * u ** .42 * 1.45 / 1.0; return at([(-19 + (a + 19) * u, s(u)) for u in f] + [(-19 + (a + 19) * u, -s(u)) for u in f[::-1]], y)
    podium(m, lod, rect(26, 18), 12, [[('glass', 1.2), ('lobby', 1.6), ('shop', 1.4)], [('shop', 1)], [('vent', 1), ('glass', 1.4), ('dock', 1), ('wall', .5)], [('glass', 1)]], 32, face=('CURTAIN', col, curtain(0, 34, 1)), tone=1, base=('STONE', (.55, .56, .58), 1), edge=COOL)
    rings = [R_(k / ky) for k in range(ky + 1)]; N = 2 * n + 2; skin(m, rings, 'CURTAIN', col, st, True, over={n: ('METAL', WHITE, 6, False), N - 1: ('METAL', WHITE, 0, False)}); cap(m, [(p[0], p[2]) for p in rings[-1]], 316)
    if lod < 2: # trailing edge fin and the booms between sail and mast
        for lo, hi in zip(rings, rings[1:]):
            q = [V(lo[n][0] + .9, lo[n][1], 0), V(hi[n][0] + .9, hi[n][1], 0)]; m.poly([lo[n], q[0], q[1], hi[n]], 'METAL', WHITE, 6); m.poly([q[0], lo[n + 1], hi[n + 1], q[1]], 'METAL', WHITE, 6)
        for k in range(3, ky, L3(lod, 3, 5, 9)): p = [(x, z) for x, _, z in rings[k]]; lod == 0 and band(m, p, rings[k][0][1] - .15, rings[k][0][1] + .15, .5, 'METAL', WHITE, 0, False)
    q = L3(lod, 14, 8, 4); m.cyl((-21.2, 12, 0), (-21.2, 316, 0), 1.7, 1.2, q, 'METAL', WHITE, 8, False, lod < 2); mast(m, lod, -21.2, 0, 316, 20, 1.2, WHITE, 10, 2)
    if lod < 2: [m.box((-19.9, y, 0), (.9, .35, .5), 'METAL', WHITE) for y in range(24, 316, L3(lod, 12, 36, 99))]; m.cyl((-21.2, 12, 0), (-21.2, 14.5, 0), 2.4, 2.0, q, 'METAL', CHAR)
    if lod == 0: r = random.Random(4); clutter(m, lod, 10, 22, -14, 12, 12, r, 4); [tree(m, lod, x, 12, 14, 4, r) for x in (-12, -5, 19, 23)]
    return m
def trine(lod): # three-sided tower, one corner after the other left standing
    m = M(); col = (.78, .80, .84); st = curtain(2, 41, 1); k = L3(lod, 7, 4, 2); tri = lambda R_: move([(R_ * sin(a), R_ * cos(a)) for a in (-pi / 3, pi / 3, pi)], 0, 7.6); P_ = lambda R_: rounded(tri(R_), R_ * .20, k, .12 if lod < 2 else 0)
    podium(m, lod, cham3(tri(34), 3.2), 12, [[('shop', 1), ('lobby', 1.5), ('glass', 1)], [('glass', 1)], [('shop', 1), ('glass', 1), ('vent', .8)], [('glass', 1)], [('dock', 1), ('glass', 1.6), ('shop', 1)], [('glass', 1)]], 42, face=('CURTAIN', col, curtain(2, 43, 1)), tone=1, edge=COOL, base=('STONE', (.30, .31, .33), 1))
    s = lambda y: 27.5 - 6.5 * (y / 280); ys = [12, 92, 96, 184, 188, 268]
    for a, b in zip(ys, ys[1:]):
        if b - a == 4: skin(m, [at(P_(s(a) + (.35 if lod < 2 else 0)), a), at(P_(s(b) + (.35 if lod < 2 else 0)), b)], 'METAL', CHAR, 0, lod < 2); lod < 2 and [rim(m, P_(s(y) + .35), P_(s(y) - .3), y, 'METAL', CHAR, 0, y == a) for y in (a, b)]
        else: skin(m, [at(P_(s(a)), a), at(P_(s(b)), b)], 'CURTAIN', col, st, lod < 2)
    top(m, lod, P_(s(268)), 268, col=CHAR, smooth=lod < 2)
    i = tri(s(268) - 1.2); c = move([(0, 0)], 0, 7.6)[0] # three blades over the corners
    for j, h in enumerate((318, 302, 286)):
        p = V(i[j][0], i[j][1], 0); L_ = lambda q, f: (p.x + (q[0] - p.x) * f, p.y + (q[1] - p.y) * f); A_, B_ = L_(i[j - 1], .46), L_(i[(j + 1) % 3], .46); mid = L_(c, .62); tip = L_(c, .12); bl = [A_, tip, B_, mid]; hh = lambda x, z, h=h: h - 1.25 * hyp(x - tip[0], z - tip[1]); skin(m, [at(bl, 268), at(bl, hh)], 'CURTAIN', col, st, False, 's'); cap(m, bl, hh, 'METAL', WHITE)
        if lod < 2: band(m, bl, lambda x, z, f=hh: f(x, z) - .5, hh, .25, 'METAL', WHITE, 8)
        redlamp(m, lod, *(tip[0] * .96, h - .4, 7.6 + (tip[1] - 7.6) * .96))
    if lod < 2: plant(m, lod, 0, 7.6, 268, 2, 2, random.Random(4)); ledges(m, P_(s(140)), [140], .5, .4, smooth=True)
    if lod == 0: [ledges(m, P_(s(y)), [y], .35, .25, 'METAL', WHITE, 0, True) for y in range(24, 260, 16) if y not in (88, 184, 136)]
    return m
def cham3(pts, c): # cuts every corner of a polygon
    o = []; n = len(pts)
    for i in range(n): p, a, b = pts[i], pts[i - 1], pts[(i + 1) % n]; la, lb = hyp(a[0] - p[0], a[1] - p[1]), hyp(b[0] - p[0], b[1] - p[1]); o += [(p[0] + (a[0] - p[0]) * c / la, p[1] + (a[1] - p[1]) * c / la), (p[0] + (b[0] - p[0]) * c / lb, p[1] + (b[1] - p[1]) * c / lb)]
    return o[1:] + o[:1]
def link(lod): # unequal twins, tied together by two bridges
    m = M(); r = random.Random(51); col = (.82, .92, 1); st = curtain(6, 51, 1), curtain(6, 57, 0)
    for s, H, sd in ((-1, 292, 52), (1, 260, 53)):
        P0 = rect(11.5, 17.5, s * 20); q = cham(10.5, 15, 3); B_ = move(q, s * 20)
        podium(m, lod, P0, 12, [[('lobby', 1)] if s < 0 else [('shop', 1)], [('shop', 1)] if s < 0 else [('glass', 1), ('dock', .8), ('vent', .8)], [('glass', 1), ('dock', 1)] if s < 0 else [('glass', 1)], [('glass', 1), ('vent', 1), ('shop', 1)] if s < 0 else [('lobby', 1), ('shop', 1)]], sd, rec=1.9, face=('CURTAIN', col, curtain(6, sd, 1)), tone=1, edge=ICE, base=('STONE', (.48, .50, .53), 1))
        sl = lambda x, z, H=H, s=s: H - 16 + (x - s * 20) * s * .9 + 9.5; body(m, lod, B_, 12, H - 20, st[s > 0], col, (88, 168) if s < 0 else (76, 156), belt=STEEL)
        skin(m, [at(B_, H - 20), at(B_, sl)], 'CURTAIN', col, st[s > 0]); cap(m, B_, sl, 'METAL', STEEL)
        if lod < 2: band(m, B_, lambda x, z: sl(x, z) - .6, sl, .3, 'METAL', WHITE, 8); fins(m, B_, 12, H - 20, 9.0, .5, .35, col=WHITE, sides=(0, 2, 4, 6) if lod == 0 else (0, 4)); lod == 0 and band(m, B_, H - 24, H - 20, .3, 'METAL', STEEL)
        mast(m, lod, s * 28.5, 0, H - .5 - 3, 11.5 if s < 0 else 9, .55, WHITE, 6, 2)
    for y, h, z, d in ((116, 12, 0, 6.5), (196, 8, -2, 5)): # bridges
        x = 9.6; m.box((0, y + h / 2, z), (x, h / 2, d), 'METAL', STEEL, skip='lrfb')
        for e in (1, -1): o = M(); quad(o, -x, x, y, y + h, d, 'CURTAIN', col, curtain(0, 7, 1), 0, y); m.add(o, (0, 0, z), 0 if e > 0 else pi)
        if lod < 2:
            for e in (1, -1):
                for Y in (y - .2, y + h + .2): m.box((0, Y, z + e * d), (x, .35, .4), 'METAL', WHITE, skip='lr')
                k = 4 if h > 8 else 5
                for j in range(k): a, b = -x + 2 * x * j / k, -x + 2 * x * (j + 1) / k; tube(m, (a, y if j % 2 else y + h, z + e * (d + .25)), (b, y + h if j % 2 else y, z + e * (d + .25)), .28, 5 if lod == 0 else 3, col=WHITE)
            m.box((0, y - .60, z), (x, .06, .5), 'EMISSIVE', COOL, 26, skip='lr'); tube(m, (-10, y - 11, z), (-1, y - .4, z), .45, 6, col=WHITE); tube(m, (10, y - 11, z), (1, y - .4, z), .45, 6, col=WHITE)
    # glazed roof over the passage between the towers
    for k in range(L3(lod, 7, 4, 1)): n = L3(lod, 7, 4, 1); z = -15 + 30 * (k + .5) / n; m.box((0, 10.4, z), (8.55, .30, .16 if lod < 2 else 15), 'METAL', WHITE, 0, skip='lr')
    if lod < 2: m.box((0, 10.75, 0), (8.6, .05, 15.2), 'GLASS')
    if lod == 0: [m.box((0, 10.06, -15 + 30 * (k + .5) / 7), (7.5, .03, .10), 'EMISSIVE', COOL, 40) for k in range(7)]; [planter(m, 0, e * 6.6, 0, z, .8, 2.2, r, .5, .9) for e in (1, -1) for z in (-8, 0, 8)]; m.poly([(-8.6, .03, 17.5), (8.6, .03, 17.5), (8.6, .03, -17.5), (-8.6, .03, -17.5)], 'STONE', (.5, .5, .49), 2)
    return m
def stack(lod): # six boxes, each pushed off the one below; light in the joints
    m = M(); r = random.Random(61); dk = (.50, .58, .70); B_ = [(20, 17, 0, 0, 44, 4, 0, dk), (17, 18, 5.5, -1, 44, 1, 3, (.55, .62, .74)), (19, 14, -4, 3, 48, 4, 0, dk), (15, 16, 3, -2, 44, 0, 3, (.42, .52, .66)), (16, 12.5, -3.5, 1.5, 40, 4, 0, dk), (12, 12, 1.5, 0, 28, 1, 0, (.55, .62, .74))]; y = 12
    podium(m, lod, rect(26, 21), 12, [[('shop', 1.4), ('lobby', 1.2), ('shop', 1.4)], [('shop', 1), ('glass', 1)], [('dock', 1), ('vent', 1), ('glass', 1.2)], [('glass', 1), ('shop', 1)]], 62, face=('CURTAIN', dk, curtain(4, 63, 0)), tone=0, neon=True, edge=PINK, base=('STONE', (.16, .16, .18), 1), wall=('STONE', (.26, .24, .30), 1), pillar=(.4, 'METAL', CHAR))
    for i, (hx, hz, cx, cz, h, s, t, c) in enumerate(B_):
        g = 2 if i else 0; p = rect(hx, hz, cx, cz); e = (PINK, CYAN)[i % 2]
        if i: # set-back joint
            q = B_[i - 1]; x0, x1, z0, z1 = max(cx - hx, q[2] - q[0]) + 1.4, min(cx + hx, q[2] + q[0]) - 1.4, max(cz - hz, q[3] - q[1]) + 1.4, min(cz + hz, q[3] + q[1]) - 1.4; j = rect((x1 - x0) / 2, (z1 - z0) / 2, (x0 + x1) / 2, (z0 + z1) / 2); skin(m, [at(j, y), at(j, y + g)], 'EMISSIVE', e, 46); cap(m, p, y + g, 'METAL', DARK, 0, True)
        skin(m, [at(p, y + g), at(p, y + h)], 'CURTAIN', c, curtain(s, 64 + i, t)); y += h
        if lod == 2: cap(m, p, y); continue
        top(m, lod, p, y, col=DARK, h=1.0) if i in (5,) else (cap(m, p, y), band(m, p, y - .5, y, .22, 'METAL', DARK)); band(m, p, y - h + g, y - h + g + .5, .22, 'METAL', DARK); fins(m, p, y - h + g + .5, y - .5, 2 * hx if i % 2 else 6, .4, .3, col=DARK, sides=(0, 1, 2, 3) if lod == 0 else (0, 2))
        if i < 5 and lod == 0: nx = B_[i + 1]; s = -1 if nx[2] > cx else 1; x = cx + s * (hx - 1.6); m.box((x + s * 1.2, y + 1.0, cz), (.05, .55, hz - .6), 'GLASS'); [planter(m, 0, x - s * .6, y, cz + z, .7, 2, r, .5, 1.0) for z in (-hz * .5, hz * .5)]
    # crown: open frame with a ring of light round the plant
    f = rect(12, 12, 1.5, 0); plant(m, lod, 1.5, 0, y, 4, 2, r)
    for e in range(4): m.box((1.5 + (11.6, 11.6, -11.6, -11.6)[e], y + 6, (11.6, -11.6, 11.6, -11.6)[e]), (.4, 6, .4), 'METAL', DARK, skip='d')
    for k in range(3 if lod < 2 else 1): i = inset(f, .8); Y = y + 11.4 - k * 3.6; band(m, i, Y, Y + (.8 if lod < 2 else 1.0), .8, 'EMISSIVE' if k == 0 else 'METAL', CYAN if k == 0 else DARK, 100 if k == 0 else 0, back=.02); skin(m, [at(i, Y), at(i, Y + .8)], 'METAL', DARK, flip=True)
    mast(m, lod, 7, -6, y, 24, .8, STEEL); return m
def giga(lod): # megastructure: four concrete pylons carry separate blocks, with open storeys between them
    m = M(); r = random.Random(71); con = (.40, .39, .37); gl = (.66, .70, .74); HX, HZ = 28, 25; ty = [(-1, 1, 262), (1, 1, 246), (1, -1, 272), (-1, -1, 236)]
    podium(m, lod, rect(31, 29), 16, [[('shop', 1), ('wall', .4), ('lobby', 1.4), ('wall', .4), ('shop', 1)], [('shop', 1), ('vent', 1), ('shop', 1)], [('dock', 1), ('vent', 1.2), ('dock', 1), ('wall', .5)], [('glass', 1), ('wall', .5), ('shop', 1)]], 72, G=8, rec=3, b=.45, face=('CURTAIN', (.60, .58, .54), curtain(7, 73, 2)), tone=2, base=('CONCRETE', (.42, .41, .39), 0), wall=('CONCRETE', (.50, .46, .40), 0), pillar=(.75, 'CONCRETE', con))
    if lod < 2: band(m, rect(31, 29), 15.2, 17.2, .5, 'CONCRETE', con)
    for x, z, h in ty: # pylon with a vertical slot
        X, Z = x * (HX - 4.5), z * (HZ - 4.5); m.box((X, (16 + h) / 2, Z), (4.5, (h - 16) / 2, 4.5), 'CONCRETE', con, skip='d')
        if lod < 2: [m.box((X + x * 4.5 * e, (20 + h - 6) / 2, Z + z * 4.5 * (1 - e)), (.12 if e else 1.1, (h - 26) / 2, 1.1 if e else .12), 'METAL', DARK, skip='') for e in (0, 1)]
        if lod == 0: [m.box((X, y, Z), (4.62, .16, 4.62), 'CONCRETE', (.30, .29, .28), skip='') for y in range(28, int(h) - 8, 24)]; [m.box((X + x * 4.65, y, Z), (.06, .25, .8), 'EMISSIVE', WARM, 24) for y in range(40, int(h) - 8, 24)]
        (lod < 2 or h == 272) and redlamp(m, lod, X, h + .1, Z)
    blocks = [(24, 76, 2), (88, 140, 0), (152, 200, 3)]; # glass blocks between, hung from trusses
    for i, (a, b, t) in enumerate(blocks):
        for j, p in enumerate((rect(HX - 9, HZ - 3 + (j0 := (i % 2) * 1.5), 0, 0), rect(HX - 2.5, HZ - 9, 0, 0))): u = (rect(HX - 9, HZ - 3 + j0), rect(HX - 2.5, HZ - 9))[j]; skin(m, [at(u, a), at(u, b)], 'CURTAIN', gl, curtain(7 if (i + j) % 2 else 1, 74 + i * 2 + j, t)); cap(m, u, b - (0 if j else .05)); cap(m, u, a + (.0 if j else .05), 'CONCRETE', con, 0, True)
        for y in (a - 1.2, b + .1):
            if lod == 2 and y > a: continue
            for e in (1, -1): m.box((0, y + .6, e * (HZ - 2.2)), (HX - 9, 1.2, 1.5), 'CONCRETE', con, skip='lr' + ('u' + 'fb'[e > 0] if lod == 2 else '')); lod < 2 and m.box((e * (HX - 2.2), y + .6, 0), (1.5, 1.2, HZ - 9), 'CONCRETE', con, skip='fb')
    m.box((0, 113, 0), (8, 97, 8), 'CONCRETE', (.33, .32, .31), skip='d') # lift core seen in the gaps
    for (y0, y1) in ((76, 88), (140, 152), (200, 212)): # crossed steel in the open storeys
        for e in (1, -1):
            for s in (1, -1):
                k = 3 if lod == 2 else 4 + 2 * (lod == 0); tube(m, (s * -(HX - 9), y0 + 1, e * (HZ - 2.2)), (s * (HX - 9), y1 - 1, e * (HZ - 2.2)), .75, k, 'METAL', (.42, .15, .09)) if lod < 2 or s > 0 else None
                if lod < 2: tube(m, (e * (HX - 2.2), y0 + 1, s * -(HZ - 9)), (e * (HX - 2.2), y1 - 1, s * (HZ - 9)), .75, k, 'METAL', (.42, .15, .09))
    m.box((0, 212.6, 0), (HX - 9, .6, HZ - 3), 'CONCRETE', con, skip='d' if lod == 2 else ''); plant(m, lod, 0, 9, 213.2, 7, 2, r, 4); lod < 2 and plant(m, lod, 0, -10, 213.2, 6, 2, r, 4)
    for x in (-9, 0, 9): # cooling stacks
        n = L3(lod, 18, 10, 4); m.cyl((x, 213, 0), (x, 229 + x * .4, 0), 3.4, 2.6, n, 'CONCRETE', con, 0, False, lod < 2); cap(m, oval(n, 2.6, None, x, 0), 229 + x * .4, 'METAL', DARK)
    if lod == 0: # balconies, ducts and stair flights on the outside of the blocks
        for k in range(44): i = r.randrange(3); a, b, _ = blocks[i]; y = a + 4 * r.randrange(1, (b - a) // 4); x = r.uniform(-15, 15); e = r.choice((1, -1)); z = e * (HZ - 3 + (i % 2) * 1.5); m.box((x, y, z + e * .75), (r.uniform(1.4, 2.8), .12, .75), 'CONCRETE', con); m.box((x, y + .65, z + e * 1.45), (1.4, .5, .04), 'METAL', STEEL)
        for e in (1, -1): [m.box((e * (HX - 2.2), y, z), (.5, 24, .5), 'GALV', skip='du') for y, z in ((50, 6), (50, 8), (114, -5), (176, 3))]
    return m

# ------------------------------------------------------------ 200 to 260 m
def bundle(lod): # cylinders of different height grown together
    m = M(); r = random.Random(81); dk = (.46, .56, .70); C_ = [(0, 0, 12, 248, 4, CYAN), (13.5, 5, 9, 220, 5, None), (-12.5, 7, 9.5, 188, 4, None), (-9.5, -10.5, 9, 156, 5, None), (9.5, -11.5, 9.5, 128, 4, VIOLET)]
    podium(m, lod, oval(L3(lod, 14, 14, 8), 25.5, 23.5, a0=pi / 14 if lod < 2 else pi / 8), 12, [[('shop', 1)], [('glass', 1)], [('shop', 1)], [('glass', 1)], [('vent', 1)], [('dock', 1)], [('wall', 1)], [('vent', 1)], [('glass', 1)], [('shop', 1)], [('glass', 1)], [('shop', 1)], [('shop', 1)], [('lobby', 1)]], 82, face=('CURTAIN', dk, curtain(4, 83, 0)), tone=0, neon=True, edge=VIOLET, base=('STONE', (.17, .17, .19), 1), wall=('STONE', (.28, .26, .34), 1), pillar=(.38, 'METAL', CHAR), canopy=True)
    for i, (x, z, q, h, s, e) in enumerate(C_):
        n = L3(lod, 32, 18, 9); p = oval(n, q, None, x, z); sm = lod < 2; skin(m, [at(p, 12), at(p, h + (3.4 if lod == 2 else 0))], 'CURTAIN', dk if s == 4 else (.60, .68, .80), curtain(s, 84 + i, 0 if s == 4 else 3), sm)
        if lod == 2: # crown as one lit ring
            skin(m, [at(p, h + 3.4), at(p, h + 5)], 'EMISSIVE', e or ICE, 80 if e else 26); cap(m, p, h + 5); continue
        lod == 0 and band(m, p, h - .4, h + .4, .5, 'METAL', CHAR, 0, True); I_ = inset(p, .6); skin(m, [at(p, h), at(p, h + 5)], 'METAL', DARK, 0, True); skin(m, [at(I_, h), at(I_, h + 5)], 'METAL', STEEL, 0, True, flip=True); rim(m, p, I_, h + 5, 'METAL', CHAR); cap(m, I_, h); band(m, p, h + 3.4, h + 4.8, .35, 'EMISSIVE', e or ICE, 100 if e else 30, True)
        if lod == 0: [band(m, p, y - .2, y + .2, .35, 'METAL', CHAR, 0, True) for y in range(44, h - 8, 32)]
        plant(m, lod, x, z, h, 1 + (i < 2), 1 + (i < 2), r); redlamp(m, lod, x + q - .3, h + 5.1, z)
    x, z, q, h = C_[0][:4]; mast(m, lod, 0, 0, h, 12 if lod else 12, .9, STEEL, 0, 2)
    return m
def diag(lod): # barrel of glass inside a white diagonal net, closed by a dome
    m = M(); n = L3(lod, 36, 18, 12); ky = L3(lod, 26, 13, 7); col = (.74, .88, 1); Y0, Y1 = 8, 250
    def rad(t): return (1 + .16 * sin(pi * min(1, t * 1.25)) - .08 * t) * (1 if t < .78 else max(0, 1 - ((t - .78) / .22) ** 2.6) ** .5)
    ts = [k / ky for k in range(ky)] + [.985] if lod < 2 else [0, .2, .42, .64, .80, .90, .965]
    R_ = lambda t, o=0, N=n: at(oval(N, 19.5 * rad(t) + o, 17 * rad(t) + o), Y0 + (Y1 - 6 - Y0) * t)
    podium(m, lod, oval(16 if lod < 2 else 12, 25, 22, a0=pi / 16 if lod < 2 else 0), 8, [[('glass', 1)], [('shop', 1)], [('shop', 1)], [('glass', 1)], [('glass', 1)], [('vent', 1)], [('dock', 1)], [('glass', 1)], [('wall', 1)], [('vent', 1)], [('glass', 1)], [('shop', 1)], [('shop', 1)], [('glass', 1)], [('glass', 1)], [('lobby', 1)]], 92, G=6.4, rec=2.2, face=('METAL', WHITE, 0, False)[:3], glassy=(col, curtain(0, 93, 1)), tone=1, edge=COOL, base=('STONE', (.60, .60, .59), 1), pillar=(.36, 'METAL', WHITE), roof=True)
    rings = [R_(t) for t in ts]; skin(m, rings, 'CURTAIN', col, curtain(3, 94, 0), True, mod=6); q = [(p[0], p[2]) for p in rings[-1]]; cap(m, q, rings[-1][0][1], 'METAL', WHITE)
    if lod < 2: # the net follows the barrel
        N, kk = 12, L3(lod, 18, 9, 0); P = lambda a, t: (lambda f: V((19.5 * f + .35) * sin(a), Y0 + (Y1 - 6 - Y0) * t, (17 * f + .35) * cos(a)))(rad(t)); T = .955
        for j in range(N):
            for s in (1, -1):
                for k in range(kk):
                    t0, t1 = T * k / kk, T * (k + 1) / kk; a = lambda t: tau * j / N + s * tau / N * 4.5 * t; p, q = P(a(t0), t0), P(a(t1), t1)
                    if lod == 0: tube(m, p, q, .42, 5, col=WHITE, par=5)
                    else: w = V(cos(a(t0)), 0, -sin(a(t0))) * .42; m.poly([p - w, p + w, q + w, q - w], 'METAL', WHITE, 5)
        for t in (.0, .35, .70) if lod == 0 else (.35, .70): p = [(x, z) for x, _, z in R_(t)]; band(m, p, Y0 + (Y1 - 6 - Y0) * t, Y0 + (Y1 - 6 - Y0) * t + .8, .6, 'METAL', WHITE, 5, True)
    m.cyl((0, 240, 0), (0, 246, 0), 2.2, 1.6, L3(lod, 12, 8, 4), 'METAL', WHITE, 0, True, lod < 2); m.cyl((0, 245, 0), (0, 249.4, 0), .35, .2, L3(lod, 6, 4, 3), 'METAL', WHITE, caps=False); redlamp(m, lod, 0, 249.3, 0); return m
def crown(lod): # grand hotel: bowed front, a tiara of lit fins on the roof
    m = M(); r = random.Random(101); col = (.92, .84, .72); st = curtain(6, 101, 2); k = L3(lod, 10, 6, 3)
    arc = lambda e, bow: [(-20 + 40 * i / k, 11 + bow * (1 - (2 * i / k - 1) ** 2)) for i in range(k + 1)]; P_ = arc(1, 4.5) + [(-x, -z) for x, z in arc(1, 4.5)]
    podium(m, lod, rect(27, 20), 12, [[('shop', 1), ('lobby', 2), ('shop', 1)], [('shop', 1), ('glass', 1)], [('dock', 1), ('vent', 1), ('glass', 1.4)], [('glass', 1), ('shop', 1)]], 102, rec=3, b=.45, face=('CURTAIN', (.90, .82, .70), curtain(2, 103, 2)), tone=2, base=('STONE', (.62, .55, .46), 1), wall=('WOOD', (.46, .30, .18), 0), pillar=(.5, 'STONE', (.70, .63, .54)))
    body(m, lod, P_, 12, 212, st, col, (108,), lod < 2, belt=BRONZE, mod=3)
    if lod < 2: fins(m, P_, 12, 212, 60, .7, .9, 'STONE', (.72, .64, .54), 1, sides=(k, 2 * k + 1)); ledges(m, P_, range(28, 208, 16) if lod == 0 else (60, 160), .4, .35, 'STONE', (.72, .64, .54), 1, False)
    top(m, lod, P_, 212, 'STONE', (.70, .62, .52), 1.4); a = inset(P_, 2.5); skin(m, [at(a, 212), at(a, 224)], 'CURTAIN', col, curtain(2, 104, 2), lod < 2); cap(m, a, 224)
    # tiara: fins leaning out, highest in the middle of the front
    nf = L3(lod, 40, 24, 10); hh = lambda x, z: 226 + 13 * (1 - min(1, (abs(x) / 21) ** 1.5))
    E = []; per = P_ + P_[:1]; cum = [0]
    for p, q in zip(per, per[1:]): cum.append(cum[-1] + hyp(q[0] - p[0], q[1] - p[1]))
    for j in range(nf):
        s = cum[-1] * (j + .5) / nf; i = max(q for q in range(len(cum) - 1) if cum[q] <= s); f = (s - cum[i]) / (cum[i + 1] - cum[i]); p, q = per[i], per[i + 1]; x, z = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f; l = cum[i + 1] - cum[i]; nx, nz = -(q[1] - p[1]) / l, (q[0] - p[0]) / l; tx, tz = (q[0] - p[0]) / l, (q[1] - p[1]) / l; Y = hh(x, z); w = L3(lod, .30, .45, .8); b = lambda y, dd, o: (x - nx * (.8 - dd) + tx * o, y, z - nz * (.8 - dd) + tz * o); lo, hi = [(213, .75, -w), (213, .75, w), (213, -1, w), (213, -1, -w)], [(Y, 2.2, -w), (Y, 2.2, w), (Y - 1.5, 1.2, w), (Y - 1.5, 1.2, -w)]; L_, H_ = [b(*c) for c in lo], [b(*c) for c in hi]
        for c in range(4 if lod < 2 else 3): d = (c + 1) % 4; m.poly([L_[c], L_[d], H_[d], H_[c]], 'METAL', (.95, .82, .60), 60)
        lod < 2 and m.poly(H_, 'METAL', (.95, .82, .60), 30)
    if lod < 2: band(m, inset(P_, .4), 219, 219.5, .9, 'METAL', BRONZE, 0); crane(m, lod, 8, 0, 224, 0); clutter(m, lod, -14, 14, -7, 7, 224, r, 7)
    for s in (-1, 1): redlamp(m, lod, s * 18, 224.2, 0)
    m.cyl((0, 224, 0), (0, 239.3, 0), .5, .2, L3(lod, 8, 5, 3), 'METAL', BRONZE, caps=False); redlamp(m, lod, 0, 239.2, 0); return m
def step(lod): # setbacks in the old manner, piers of pale stone, a stepped spire
    m = M(); r = random.Random(111); stn = (.58, .55, .50); col = (.74, .73, .70); T = [(21, 17, 12, 68), (17.5, 14.5, 68, 116), (14, 12, 116, 156), (10.5, 9, 156, 180), (7, 6, 180, 192)]
    podium(m, lod, rect(24, 20), 12, [[('shop', 1), ('lobby', 1.2), ('shop', 1)], [('glass', 1), ('shop', 1)], [('vent', 1), ('dock', 1), ('glass', 1)], [('shop', 1), ('glass', 1)]], 112, rec=2, b=.45, face=('CURTAIN', col, curtain(2, 113, 1)), tone=2, base=('STONE', stn, 1), wall=('STONE', (.44, .33, .24), 1), pillar=(.55, 'STONE', stn))
    if lod < 2: band(m, rect(24, 20), 11, 13.6, .35, 'STONE', stn, 1)
    for i, (hx, hz, a, b) in enumerate(T):
        c = 3 if i < 3 else 1.5; p = cham(hx, hz, c) if lod < 2 or i < 3 else rect(hx, hz); skin(m, [at(p, a), at(p, b)], 'CURTAIN', col, curtain(2, 114 + i, 1)); q = range(0, 8, 2)
        if lod == 2: cap(m, p, b); continue
        fins(m, p, a, b + 1.6, L3(lod, 4.5, 9, 9), .55, .8, 'STONE', stn, 1, sides=q); band(m, p, b - .8, b + 1.0, .35, 'STONE', stn, 1); cap(m, p, b)
        if i < 4 and lod == 0: n = T[i + 1]; [planter(m, 0, x, b, s * (n[1] + (hz - n[1]) / 2), 1.6, .5, r, .5, .8, stn) for s in (1, -1) for x in (-hx * .45, hx * .45)]
    for k, (q, a, b) in enumerate(((4.4, 192, 199), (3.0, 199, 205))): p = oval(8, q, a0=pi / 8); skin(m, [at(p, a), at(p, b)], 'CURTAIN', col, curtain(2, 119, 1)); cap(m, p, b, 'METAL', SILVER); lod < 2 and band(m, p, b - .5, b + .3, .4, 'METAL', SILVER)
    if lod == 0: [m.box((q * sin(a), y, q * cos(a)), (.10, h, .10), 'EMISSIVE', COOL, 26, rot=a) for q, y, h in ((4.45, 195.5, 3),) for a in [tau * k / 8 for k in range(8)]]
    mast(m, lod, 0, 0, 205, 23, 1.5, SILVER, 6); return m
def towercrane(m, lod, x, z, y0, y1, jib, back, rot, col): # hammerhead crane on its mast
    truss(m, lod, (x, y0, z), (x, y1, z), 2.2, 2.2, max(4, int((y1 - y0) / 3)), .15, col); o = M(); truss(o, lod, (0, 0, 1), (0, 0, jib), 1.7, 1.1, int(jib / 2.6), .11, col); truss(o, lod, (0, 0, -1), (0, 0, -back), 1.7, 1.6, 4, .11, col); o.box((0, -.6, -back + 1.5), (1.1, 1.6, 1.6), 'CONCRETE', (.45, .45, .44), skip='' if lod < 2 else 'uf'); o.cyl((0, 0, 0), (0, 7, 0), .9, .25, 4, 'METAL', col, caps=False, smooth=False)
    if lod < 2: tube(o, (0, 6.8, 0), (0, .8, jib * .68), .07, 3, col=DARK); tube(o, (0, 6.8, 0), (0, .8, -back + 1), .07, 3, col=DARK); o.box((1.5, -1.0, 1.2), (.7, 1.0, .9), 'METAL', WHITE); quad(o, .9, 2.1, -1.3, -.2, 2.12, 'GLASS')
    if lod == 0: tube(o, (0, -.8, jib * .55), (0, -16, jib * .55), .04, 3, col=DARK); o.box((0, -.9, jib * .55), (.7, .2, .8), 'METAL', STEEL); o.box((0, -16.5, jib * .55), (.25, .5, .25), 'METAL', (.75, .52, .05)); o.box((0, .4, jib - .5), (.12, .12, .12), 'EMISSIVE', RED, 200 | DAYLIT)
    (lod < 2 or jib > 30) and redlamp(o, lod, 0, 7, 0); m.add(o, (x, y1 + .6, z), rot)
def site(lod): # still growing: glass below, bare floors above, two cranes and a hoist
    m = M(); r = random.Random(121); col = (.76, .88, .98); con = (.46, .46, .44); hx, hz = 19.5, 15; p = cham(hx, hz, 4); T = 128
    podium(m, lod, rect(24, 19), 12, [[('glass', 1), ('lobby', 1.2), ('shop', 1)], [('shop', 1), ('vent', 1)], [('dock', 1), ('dock', 1), ('vent', 1)], [('glass', 1), ('wall', .6)]], 122, face=('CURTAIN', col, curtain(0, 122, 1)), tone=1, base=('STONE', (.50, .51, .52), 1), edge=COOL)
    body(m, lod, p, 12, T - (8 if lod < 2 else 0), curtain(0, 124, 0), col, (72,)); lod < 2 and skin(m, [at(p, T - 8), at(p, T)], 'CURTAIN', col, curtain(0, 125, 3)); lod == 0 and fins(m, p, 12, T - 8, 6, .35, .16, col=WHITE)
    n = 14
    for k in range(n): # slabs
        y = T + 4 * k; q = p if lod < 2 else rect(hx - .6, hz - .6)
        if lod == 2 and k == 0: continue
        skin(m, [at(q, y), at(q, y + (.35 if lod < 2 else .55))], 'CONCRETE', con); cap(m, q, y + (.35 if lod < 2 else .55), 'CONCRETE', con) if lod < 2 or k == n - 1 else None; cap(m, q, y, 'CONCRETE', con, 0, True) if lod < 2 or k % 4 == 1 else None
        if k == n - 1: continue
        for x, z in [(x, z) for x in (-15, -5, 5, 15) for z in (-14, 14)] + [(s * 18.4, z) for s in (1, -1) for z in (-6, 6)]: lod < 2 and (lod == 0 or z in (-14, 14)) and m.box((x, y + 2.15, z), (.42, 1.85, .42), 'CONCRETE', con, skip='du' if lod == 0 else 'dulr' if abs(x) < 16 else 'dufb')
        if lod == 0 and k > n - 7: # edge guard, props, lamps
            skin(m, [at(inset(p, .15), y + .9), at(inset(p, .15), y + 1.0)], 'METAL', (.75, .52, .05)); k % 2 and m.box((r.uniform(-10, 10), y + 3.75, r.choice((-1, 1)) * 12), (.8, .06, .12), 'EMISSIVE', COOL, 90)
    if lod == 2: m.box((0, T + 26, 0), (13.5, 26, 9.5), 'CONCRETE', (.16, .16, .16), skip='du')
    m.box((0, T + 33, 0), (9, 33, 6), 'CONCRETE', (.40, .40, .39), skip='d'); Yt = T + 66
    if lod < 2: # climbing formwork on the core, blue nets over the newest floors
        for e in (1, -1): m.box((0, Yt - 2.4, e * 6.7), (9.6, 2.6, .16), 'METAL', (.62, .40, .07)); m.box((e * 9.7, Yt - 2.4, 0), (.16, 2.6, 6.6), 'METAL', (.62, .40, .07)); m.box((0, Yt - 4.6, e * 7.3), (10, .08, .8), 'WOOD', (.5, .4, .28))
        for i, a, b in ((0, 8, 12.4), (2, 7.2, 12.2), (1, 9, 13), (5, 3, 6), (4, 8, 12)): w = width(p, i); o = M(); [(quad(o, s, s + w / 5 - .15, T + 4 * a, T + 4 * b, .35, 'METAL', (.10, .24, .38)), o.poly([(s + w / 5 - .15, T + 4 * a, .33), (s, T + 4 * a, .33), (s, T + 4 * b, .33), (s + w / 5 - .15, T + 4 * b, .33)], 'METAL', (.10, .24, .38))) for s in (-w / 2 + w * q / 5 for q in range(5))]; side(m, p, i, o)
        truss(m, lod, (-8, 12, hz + 1.3), (-8, T + 50, hz + 1.3), 1.0, 1.0, L3(lod, 44, 12, 2), .08, (.62, .40, .07)); [m.box((-8 + s * 1.5, y, hz + 1.5), (.85, 1.4, .8), 'METAL', (.70, .70, .66)) for s, y in ((1, 100), (-1, 158))]
    else: m.box((-8, 95, hz + 1.2), (.35, 83, .35), 'METAL', (.62, .40, .07), skip='du')
    towercrane(m, lod, 5.5, 0, Yt - 1, 207.6, 33, 11, 2.2, (.78, .50, .06)); towercrane(m, lod, -hx - 2, -3, 12, 188, 27, 10, -.5, (.70, .12, .08))
    if lod < 2: [m.box((-hx - .6, y, -3), (1.0, .2, .8), 'METAL', STEEL) for y in range(40, 180, 28)]
    if lod == 0: [m.box((x, 12.9, z), (1.6, .8, .9), 'METAL', c, skip='d') for x, z, c in ((-21, 14, (.5, .5, .48)), (21.5, -12, (.12, .25, .4)), (21.5, 6, (.6, .58, .5)))]
    return m
def ellipse(lod): # quiet ellipse with deep sun shelves and a slanted open crown
    m = M(); n = L3(lod, 48, 28, 18); col = (.84, .90, .94); p = oval(n, 23, 14.5); st = curtain(1, 131, 1); sm = lod < 2; sl = lambda x, z: 196 + x * .40
    podium(m, lod, oval(16 if lod < 2 else 12, 27.5, 19, a0=pi / 16 if lod < 2 else 0), 8, [[('glass', 1)], [('glass', 1)], [('shop', 1)], [('shop', 1)], [('glass', 1)], [('vent', 1)], [('glass', 1)], [('dock', 1)], [('wall', 1)], [('vent', 1)], [('glass', 1)], [('glass', 1)], [('shop', 1)], [('glass', 1)], [('glass', 1)], [('lobby', 1)]], 132, G=6, rec=2.4, face=('STONE', (.70, .69, .66), 1), glassy=(col, curtain(0, 133, 1)), tone=1, base=('STONE', (.66, .65, .62), 1), edge=COOL, pillar=(.40, 'CONCRETE', (.75, .75, .73)))
    skin(m, [at(p, 8), at(p, 184)], 'CURTAIN', col, st, sm); skin(m, [at(p, 184), at(p, sl)], 'CURTAIN', col, st, sm); i = inset(p, .5); skin(m, [at(i, 184), at(i, sl)], 'METAL', SILVER, 0, sm, flip=True); cap(m, i, 184)
    if lod < 2:
        rim(m, p, i, sl, 'METAL', WHITE, 8); ledges(m, p, range(16, 184, 8) if lod == 0 else (48, 88, 128, 168), .95 if lod == 0 else .7, .28, 'METAL', WHITE, 0, True); r = random.Random(13); plant(m, lod, 8, 0, 184, 3, 2, r); crane(m, lod, -8, 2, 184, 2.8, 8)
        lod == 0 and [tree(m, 0, 25 * sin(a), 8, 16.6 * cos(a), 3.4, r) for a in (.5, -.5, .95, -.95, 2.4, -2.4)]
    redlamp(m, lod, 22.7, sl(22.7, 0) + .15, 0); redlamp(m, lod, -22.7, sl(-22.7, 0) + .15, 0); return m

# ------------------------------------------------------------ 120 to 195 m
def terrace(lod): # garden tower: every third floor or so steps back and is planted
    m = M(); r = random.Random(141); col = (.80, .88, .86); con = (.66, .65, .61); pod = rect(27, 22)
    podium(m, lod, pod, 12, [[('shop', 1), ('lobby', 1.2), ('glass', 1.2)], [('glass', 1), ('shop', 1)], [('vent', .8), ('dock', 1), ('glass', 1.2)], [('shop', 1), ('glass', 1)]], 142, rec=2.4, face=('CURTAIN', col, curtain(1, 143, 1)), tone=2, base=('STONE', (.60, .58, .53), 1), wall=('WOOD', (.44, .30, .18), 0), pillar=(.42, 'CONCRETE', con))
    b = [-23, 23, -18, 18]; y = 12; k = 0; hs = [24, 24, 20, 24, 20, 20, 16, 16, 12]; cut = [1, 3, 0, 2, 1, 3, 0, 2, 1] # which side steps back: 0 left 1 right 2 back 3 front
    for i, h in enumerate(hs):
        x0, x1, z0, z1 = b; p = rect((x1 - x0) / 2, (z1 - z0) / 2, (x0 + x1) / 2, (z0 + z1) / 2); skin(m, [at(p, y), at(p, y + h)], 'CURTAIN', col, curtain(1, 144 + i % 3, (1, 0, 2)[i % 3])); y += h; cap(m, p, y, 'STONE' if lod < 2 else 'ROOF', (.52, .50, .46) if lod < 2 else (1, 1, 1), 2 if lod < 2 else 0)
        if lod < 2: band(m, p, y - .9, y + .25, 1.0, 'CONCRETE', con, 0, False, True, .4); lod == 0 and ledges(m, p, range(int(y - h) + 8, int(y) - 2, 8), .8, .35, 'CONCRETE', con)
        c = cut[i]; d = 7 if c < 2 else 6; nb = list(b); nb[c] += d if c in (0, 2) else -d; e = b[c]; s = 1 if c in (1, 3) else -1
        if i == len(hs) - 1: break
        al = (z0, z1) if c < 2 else (x0, x1); L_ = al[1] - al[0]; cnt = L3(lod, 5, 3, 1)
        for j in range(cnt): # hedge along the edge, trees behind
            t = al[0] + L_ * (j + .5) / cnt; X, Z = (e - s * 1.0, t) if c < 2 else (t, e - s * 1.0); w, dd = (.7, L_ / cnt * .46) if c < 2 else (L_ / cnt * .46, .7)
            if lod < 2: m.box((X, y + .45, Z), (w, .45, dd), 'CONCRETE', con, skip='d'); tuft(m, X, y + .9, Z, w * 1.15, 1.1, dd, L3(lod, 22, 5, 0), r); tree(m, lod, X - s * 2.6 * (c < 2) + r.uniform(-.5, .5), y, Z - s * 2.6 * (c > 1) + r.uniform(-.5, .5), r.uniform(4.2, 6.2), r)
            else: tuft(m, X - s * 1.2 * (c < 2), y, Z - s * 1.2 * (c > 1), w if c < 2 else L_ * .4, 3.4, dd if c > 1 else L_ * .4, 4, r)
        if lod == 0: # hanging green
            for j in range(7): t = al[0] + L_ * r.random(); X, Z = (e + s * 1.05, t) if c < 2 else (t, e + s * 1.05); tuft(m, X, y - 1.8, Z, .12 if c < 2 else .8, 2.0, .8 if c < 2 else .12, 7, r, .9)
        b = nb
    x0, x1, z0, z1 = b; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    if lod < 2: plant(m, lod, cx, cz, y, 2, 1, r); [m.box((cx + s * (x1 - x0) * .42, y + 2.2, cz + t * (z1 - z0) * .40), (.18, 2.2, .18), 'METAL', WHITE) for s in (1, -1) for t in (1, -1)]; [m.box((cx, y + 4.4, cz + (z1 - z0) * .42 * (q / 4 - 1)), ((x1 - x0) * .46, .12, .09), 'WOOD', (.5, .36, .22)) for q in range(9)]
    else: m.box((cx, y + 4.4, cz), ((x1 - x0) * .46, .15, (z1 - z0) * .42), 'WOOD', (.5, .36, .22))
    redlamp(m, lod, cx, y + 4.8, cz); return m
def prism(lod): # square at the foot, square turned by 45 degrees at the top: eight tall triangles
    m = M(); a, y0, y1 = 20, 20, 168; col = (.74, .87, 1); st = curtain(0, 151, 0); B_ = rect(a, a); T_ = [(0, a), (a, 0), (0, -a), (-a, 0)]
    podium(m, lod, rect(a + .001, a + .001), 20, [[('glass', 1), ('lobby', 1.2), ('glass', 1)], [('shop', 1), ('glass', 1)], [('dock', 1), ('glass', 1), ('vent', 1)], [('glass', 1), ('shop', 1)]], 152, G=8, rec=2.6, b=.45, face=('CURTAIN', col, curtain(2, 153, 1)), tone=1, base=('STONE', (.44, .46, .49), 1), edge=COOL, roof=False, pillar=(.5, 'METAL', SILVER))
    for i in range(4):
        p, q, t, u = B_[i], B_[(i + 1) % 4], T_[i], T_[(i + 1) % 4]; m.poly([(p[0], y0, p[1]), (q[0], y0, q[1]), (t[0], y1, t[1])], 'CURTAIN', col, st, [(0, y0), (2 * a, y0), (a, y1)]); l = math.sqrt(2) * a; m.poly([(q[0], y0, q[1]), (u[0], y1, u[1]), (t[0], y1, t[1])], 'CURTAIN', col, st, [(200, y0), (200 + l / 2, y1), (200 - l / 2, y1)])
        if lod < 2: # bright edges
            for s, e in ((p, t), (q, t)): d = V(s[0] + e[0], 0, s[1] + e[1]).normalized() * .05; tube(m, V(s[0], y0, s[1]) + d, V(e[0], y1, e[1]) + d, .28, 6 if lod == 0 else 3, col=WHITE, par=8)
    skin(m, [at(T_, y1), at(T_, y1 + 6)], 'CURTAIN', col, st, mode='s'); I_ = inset(T_, .5); skin(m, [at(I_, y1 + 1), at(I_, y1 + 6)], 'METAL', STEEL, flip=True); cap(m, I_, y1 + 1)
    if lod < 2: rim(m, T_, I_, y1 + 6, 'METAL', WHITE, 8); band(m, B_, 19.4, 20.4, .3, 'METAL', WHITE); plant(m, lod, 0, 0, y1 + 1, 3, 3, random.Random(15)); crane(m, lod, -7, 5, y1 + 1, .8); lod == 0 and band(m, B_, 8.1, 8.5, .45, 'METAL', WHITE)
    mast(m, lod, 0, 0, y1 + 1, 17, .9, WHITE, 8, 2); return m
def neonh(lod): # H plan: two bars and a glowing lift slot between them
    m = M(); r = random.Random(161); dk = (.44, .54, .68); H = 164; P_ = [(-22, 16), (-7, 16), (-7, 8), (7, 8), (7, 16), (22, 16), (22, -16), (7, -16), (7, -8), (-7, -8), (-7, -16), (-22, -16)]
    podium(m, lod, rect(25, 19), 12, [[('shop', 1), ('lobby', 1.1), ('shop', 1)], [('shop', 1)], [('vent', 1), ('glass', 1), ('dock', 1)], [('shop', 1), ('glass', .8)]], 162, face=('CURTAIN', dk, curtain(5, 163, 0)), tone=0, neon=True, edge=VIOLET, base=('STONE', (.15, .15, .17), 1), wall=('STONE', (.25, .24, .32), 1), pillar=(.4, 'METAL', CHAR))
    side_ = {2: ('CURTAIN', (.6, .7, .85), curtain(0, 165, 1), False), 8: ('CURTAIN', (.6, .7, .85), curtain(0, 165, 1), False)}; skin(m, [at(P_, 12), at(P_, H)], 'CURTAIN', dk, curtain(4, 164, 0), over=side_)
    if lod == 2: cap(m, P_, H)
    else: top(m, lod, P_, H, col=DARK); fins(m, P_, 12, H, 15, .5, .4, col=DARK, sides=(0, 4, 5, 6, 10, 11)); band(m, P_, 84, 88, .3, 'METAL', DARK)
    for s in (1, -1): # lift rails of light in the slot
        for x in (-4.6, 4.6): m.box((x, (12 + H) / 2, s * 8.35), (.16 if lod < 2 else .3, (H - 12) / 2, .3), 'EMISSIVE', VIOLET if x < 0 else CYAN, 90, skip='d' + 'fb'[s > 0])
        if lod < 2: [m.box((x, y, s * 9.4), (1.6, 1.9, 1.2), 'CURTAIN', (.8, .9, 1), curtain(0, 1, 1), skip='') for x, y in ((-2.2, 46 + 20 * s), (2.2, 122 - 14 * s))]
    for x in (-14.5, 14.5): m.box((x, H + 4, 0), (3.2, 4, 12), 'METAL', CHAR, skip='d'); lod < 2 and plant(m, lod, x, 0, H + 8, 1, 5, r)
    # portal joining both bars above the roof
    for s in (-1, 1): m.box((s * 21, H + 6.5, 0), (.7, 6.5, 2.2), 'METAL', DARK, skip='d')
    m.box((0, H + 13, 0), (21.7, .8, 2.2), 'METAL', DARK); [m.box((0, H + 13, s * 2.24), (21.2, .35, .05), 'EMISSIVE', CYAN, 110) for s in (1, -1)]; [redlamp(m, lod, s * 21, H + 13.8, 0) for s in (1, -1)]
    if lod < 2: sg = lambda x, y, z, i, rot: (lambda o: (sign(o, 0, y, 0, 3.4, 13.6, 0, i, 50), m.add(o, (x, 0, z), rot)))(M()); sg(-19.2, 30, 16.6, 1, 0); sg(19.2, 34, 16.6, 4, 0); sg(22.6, 30, 11, 7, pi / 2)
    return m
def screen(lod): # media tower: four huge screens for a crown
    m = M(); r = random.Random(171); dk = (.46, .50, .58); p = cham(17, 17, 2.4); H = 132
    podium(m, lod, rect(22, 22), 16, [[('shop', 1), ('lobby', 1), ('shop', 1)], [('shop', 1)], [('dock', 1), ('vent', 1), ('shop', 1)], [('shop', 1), ('glass', .6)]], 172, G=6.4, rec=2, face=('CURTAIN', dk, curtain(5, 173, 0)), tone=1, neon=True, edge=PINK, base=('STONE', (.16, .16, .17), 1), wall=('STONE', (.30, .30, .32), 1), pillar=(.4, 'METAL', CHAR))
    body(m, lod, p, 16, H, curtain(1, 174, 3), dk, (72,), belt=DARK); lod < 2 and fins(m, p, 16, H, 7.6, .7, .5, col=CHAR, sides=(0, 2, 4, 6)); q = rect(18.4, 18.4); skin(m, [at(q, H), at(q, H + 32)], 'METAL', DARK); cap(m, q, H, 'METAL', DARK, 0, True); top(m, lod, q, H + 32, col=DARK, h=1.0)
    for i in range(4): # screens; the picture is square, so is the frame
        o = M(); w = 14.6; uv = sign_uv(2, i); y = H + 16; o.poly([(-w, y - w, .35), (w, y - w, .35), (w, y + w, .35), (-w, y + w, .35)], 'SCREEN', (1, 1, 1), 30, uv)
        if lod < 2: [o.box((0, y + s * (w + .3), .2), (w + .6, .3, .35), 'METAL', CHAR, skip='b') for s in (1, -1)]; [o.box((s * (w + .3), y, .2), (.3, w, .35), 'METAL', CHAR, skip='b') for s in (1, -1)]
        side(m, q, i, o)
    band(m, q, H - .1, H + .5, .5, 'EMISSIVE', PINK, 80, back=.3) if lod < 2 else None
    for i, (y, a) in enumerate(((40, 5), (40, 8), (30, 11))): # neon signs up the shaft
        o = M(); w, h = 4.2, 16.8; o.box((0, y, .55), (w / 2 + .2, h / 2 + .2, .22), 'METAL', DARK, skip='b' if lod < 2 else 'blrud'); o.poly([(-w / 2, y - h / 2, .80), (w / 2, y - h / 2, .80), (w / 2, y + h / 2, .80), (-w / 2, y + h / 2, .80)], 'SIGN', (1, 1, 1), 50, sign_uv(0, a)); side(m, p, (0, 0, 2)[i], o) if i != 1 else m.add(o, (10.5, 0, 17.0))
    o = M(); sign(o, -8, 12, 0, 6.8, 6.8, 2, 3, 40, 'SCREEN') if lod < 2 else None; sign(o, 9, 12.4, 0, 12, 3, 1, 12, 46) if lod < 2 else None; side(m, rect(22, 22), 0, o)
    if lod == 0: [m.box((s * 18.9, H + 16, t * 18.9), (.35, 15, .35), 'METAL', CHAR) for s in (1, -1) for t in (1, -1)]
    plant(m, lod, 0, -6, H + 32, 5, 2, r); mast(m, lod, 8, 8, H + 32, 6, .4, STEEL, 0, 1); [redlamp(m, lod, s * 17.8, H + 33.1, 17.8) for s in (1, -1)]; return m
def wedge(lod): # knife: the roof falls in one long slope, its edges drawn in light
    m = M(); dk = (.42, .52, .66); hx, hz = 19.5, 12.5; B_ = rect(hx, hz); sl = lambda x, z: 139 + x * 23 / hx
    podium(m, lod, rect(24, 17), 12, [[('glass', 1), ('lobby', 1.3), ('shop', 1.4)], [('shop', 1)], [('glass', 1), ('vent', 1), ('dock', 1)], [('glass', 1)]], 182, face=('CURTAIN', dk, curtain(0, 185, 0)), tone=0, neon=True, edge=AMBER, base=('STONE', (.20, .20, .21), 1), wall=('STONE', (.34, .30, .26), 1), pillar=(.4, 'METAL', CHAR))
    skin(m, [at(B_, 12), at(B_, 112)], 'CURTAIN', dk, curtain(0, 184, 3), mode='s'); skin(m, [at(B_, 112), at(B_, sl)], 'CURTAIN', dk, curtain(0, 184, 3), mode='s'); k = L3(lod, 1, 1, 1)
    l = hyp(2 * hx, 46); m.poly(at(B_, sl), 'CURTAIN', dk, curtain(1, 185, 0), [(0, 0), (0, l), (2 * hz, l), (2 * hz, 0)][:4])
    w = .32 if lod < 2 else .5 # lines along the edges
    E = [((x, 12.5, z), (x, sl(x, z), z)) for x, z in ((-hx, hz), (hx, hz), (hx, -hz), (-hx, -hz))] + [((-hx, sl(-hx, 0), z), (hx, sl(hx, 0), z)) for z in (hz, -hz)] + [((x, sl(x, 0), -hz), (x, sl(x, 0), hz)) for x in (hx, -hx)]
    for a, b in E: tube(m, a, b, w, L3(lod, 6, 4, 3), 'EMISSIVE', AMBER, par=95)
    if lod < 2:
        for y in (48, 84): band(m, B_, y, y + 4, .25, 'METAL', DARK); lod == 0 and band(m, B_, y + 1.8, y + 2.0, .30, 'EMISSIVE', AMBER, 60)
        for j in range(1, 9): x = -hx + 2 * hx * j / 9; m.box((x, sl(x, 0) + .2, 0), (.16, .35, hz - .4), 'METAL', CHAR)
        fins(m, B_, 12, 112, 6.5, .35, .25, col=CHAR, sides=(0, 2), ends=False)
    redlamp(m, lod, hx, 161.4, hz - 1); redlamp(m, lod, hx, 161.4, -hz + 1); return m
def capsule(lod): # plug-in tower: two service shafts with room capsules hung round them
    m = M(); r = random.Random(191); con = (.52, .51, .48); w = (.60, .60, .57); H = 144
    podium(m, lod, rect(16, 19), 8, [[('lobby', 1), ('shop', 1)], [('shop', 1), ('glass', 1), ('vent', .8)], [('dock', 1), ('wall', .6)], [('glass', 1), ('shop', 1)]], 192, G=6, rec=1.8, face=('CONCRETE', con, 0), glassy=(w, curtain(6, 193, 1)), tone=1, base=('CONCRETE', (.44, .43, .41), 0), wall=('CONCRETE', (.56, .54, .50), 0), pillar=(.45, 'CONCRETE', con))
    for z, h in ((8, 152 - 4), (-8, 140)): m.box((0, (8 + h) / 2, z), (4.2, (h - 8) / 2, 4.2), 'CONCRETE', con, skip='d'); lod < 2 and [m.box((e * 4.25, (8 + h) / 2, z), (.08, (h - 14) / 2, .5), 'METAL', DARK) for e in (1, -1)]
    core = rect(9.6, 14.2); skin(m, [at(core, 8), at(core, 136)], 'CURTAIN', (.58, .60, .62), curtain(6, 194, 3), mod=3); cap(m, core, 136); pods = []
    for s in range(4):
        W_ = width(core, s); cols = 3 if s % 2 == 0 else 4; cw = (W_ - .6) / cols
        for c in range(cols):
            y = 12 + (c + s) % 2 * 4
            while y < 128: pods.append((s, -W_ / 2 + .3 + cw * (c + .5), y, cw, r.random())); y += 8
    if lod == 2: # columns of capsules as one box each
        for s in range(4):
            W_ = width(core, s); cols = 3 if s % 2 == 0 else 4; cw = (W_ - .6) / cols; o = M()
            for c in range(cols): y0, y1 = 12 + (c + s) % 2 * 4, 132 + (c + s) % 2 * 3; X = -W_ / 2 + .3 + cw * (c + .5); q = .5; quad(o, X - cw * .44, X + cw * .44, y0, y1, 3.0, 'CURTAIN', w, curtain(6, 195, 1), 0, y0, 3.0); o.box((X, (y0 + y1) / 2, 1.5), (cw * .44, (y1 - y0) / 2, 1.49), 'METAL', w, skip='bf')
            side(m, core, s, o)
    else:
        for s, X, y, cw, q in pods:
            o = M(); g = .78 + .34 * q; c = (w[0] * g, w[1] * g * (.97 + .03 * q), w[2] * g * (.90 + .12 * q)); d = 2.7 + .5 * (q > .5); hw = cw * .455; h = 6.9; m0 = 'METAL'; o.box((X, y + h / 2 + .5, d / 2), (hw, h / 2, d / 2), m0, c, skip='b' if lod == 0 else 'bu' if y > 40 else 'bd')
            if lod == 0 or q < .5:
                lit = r.random() < .55; e = (WARM, COOL, COOL)[r.randrange(3)]
                for yy in ((y + 2.3, y + 5.5) if lod == 0 else ()):
                    n = 10; R1 = min(1.05, hw * .55); ring = [(X + R1 * cos(tau * k / n), yy + R1 * sin(tau * k / n)) for k in range(n)]; ro = [(X + (R1 + .16) * cos(tau * k / n), yy + (R1 + .16) * sin(tau * k / n)) for k in range(n)]; o.poly([(a, b, d + .02) for a, b in ro], 'METAL', STEEL); on = lit and r.random() < .7; o.poly([(a, b, d + .04) for a, b in ring], 'EMISSIVE' if on else 'CURTAIN', e if on else (.8, .9, 1), 12 if on else curtain(0, 1, 3), None if on else [(a - X + 2.2, b - yy + 2.6) for a, b in ring])
                if lod == 1: on = lit; [quad(o, X - .8, X + .8, yy - .8, yy + .8, d + .05, 'EMISSIVE' if on else 'GLASS', e, 12 if on else 0) for yy in (y + 4,)]
            side(m, core, s, o)
    if lod < 2: plant(m, lod, 0, 0, 136, 2, 1, r); [m.cyl((e * 2.2, 139.9, -8), (e * 2.2, 143, -8), 1.4, 1.4, L3(lod, 12, 6, 4), 'GALV') for e in (1, -1)]; clutter(m, lod, -7, 7, -3, 3, 136, r, 5)
    m.box((0, 148.5, 8), (3.2, .5, 3.2), 'CONCRETE', con); redlamp(m, lod, 0, 151.4, 8); m.cyl((0, 149, 8), (0, 151.3, 8), .15, .1, L3(lod, 6, 4, 3), 'METAL', STEEL, caps=False); return m
def plus(lod): # cross plan, sober grid, plant and helipad on the roof
    m = M(); r = random.Random(201); col = (.70, .76, .82); a, w, H = 21, 10.5, 132; P_ = [(-w, a), (w, a), (w, w), (a, w), (a, -w), (w, -w), (w, -a), (-w, -a), (-w, -w), (-a, -w), (-a, w), (-w, w)]
    podium(m, lod, rect(24, 24), 12, [[('shop', 1), ('lobby', 1), ('glass', 1)], [('glass', 1), ('shop', 1)], [('vent', 1), ('dock', 1), ('vent', 1)], [('shop', 1), ('glass', 1)]], 202, face=('CURTAIN', col, curtain(7, 203, 1)), tone=1, base=('STONE', (.36, .38, .41), 1), pillar=(.45, 'CONCRETE', (.6, .6, .6)))
    body(m, lod, P_, 12, H, curtain(7, 204, 0), col, (76,), belt=STEEL)
    if lod == 2: cap(m, P_, H)
    else: top(m, lod, P_, H, col=STEEL); fins(m, P_, 12, H, 30, .55, .9, col=SILVER, sides=(0, 3, 6, 9)); lod == 0 and ledges(m, P_, (44, 108), .5, .5, col=SILVER)
    m.box((0, H + 3, 0), (9, 3, 9), 'METAL', CHAR, skip='d'); helipad(m, lod, 0, 0, H + 6, 10.5, 2.5); [plant(m, lod, *q, H, 2, 2, r) for q in ((0, 15.5), (0, -15.5), (15.5, 0), (-15.5, 0))]
    if lod < 2: truss(m, lod, (17, H, 7), (17, 143, 7), .9, .5, 6, .06, STEEL); redlamp(m, lod, 17, 143, 7)
    else: m.cyl((17, H, 7), (17, 143, 7), .3, .2, 3, 'METAL', STEEL, caps=False)
    return m
def blade(lod): # two thin slabs slid past each other with a seam of light
    m = M(); r = random.Random(211); dk = (.40, .50, .62); A_, B_ = cham(10, 7, .8), cham(10, 7, .8); A_, B_ = move(A_, -3, 8), move(B_, 3, -8)
    podium(m, lod, rect(15.5, 18.5), 8, [[('lobby', 1), ('shop', 1)], [('shop', 1), ('glass', 1), ('shop', 1)], [('dock', 1), ('vent', .8)], [('shop', 1), ('vent', .7), ('shop', 1)]], 212, G=6, rec=1.8, face=('METAL', DARK, 0), glassy=(dk, curtain(0, 213, 0)), tone=0, neon=True, edge=LIME, base=('STONE', (.15, .16, .16), 1), wall=('STONE', (.24, .28, .28), 1), pillar=(.35, 'METAL', CHAR))
    for p, h, s in ((A_, 120, 214), (B_, 132, 217)): skin(m, [at(p, 8), at(p, h)], 'CURTAIN', dk, curtain(2 if s == 214 else 4, s, 3 if s == 214 else 0)); top(m, lod, p, h, col=DARK, h=1.6); lod < 2 and [band(m, p, y, y + .5, .3, 'METAL', DARK) for y in (40, 72, 104)]
    m.box((0, 66, 0), (6.4, 58, 1.1), 'EMISSIVE', LIME, 40, skip='dfb'); m.box((0, 125, 0), (6.5, 1, 1.12), 'METAL', DARK, skip='d')
    for x, z, h, s in ((-13, 15, 120, 1), (13, -15, 132, -1)): m.box((x - s * -.1 - s * .25, (8 + h) / 2, z - s * .7), (.18 if lod < 2 else .3, (h - 8) / 2, .18 if lod < 2 else .3), 'EMISSIVE', LIME, 85)
    if lod < 2: o = M(); sign(o, 0, 26, 0, 3.6, 14.4, 0, 9, 50); m.add(o, (7.0, 0, 11), pi / 2); o = M(); sign(o, 0, 26, 0, 3.6, 14.4, 0, 13, 50); m.add(o, (-7, 0, -9), -pi / 2); plant(m, lod, -3, 8, 120, 4, 2, r); plant(m, lod, 4, -8, 132, 4, 2, r); clutter(m, lod, -11, 5, 2, 13, 120, r, 3)
    mast(m, lod, -4.5, -8, 132, 6, .4, STEEL, 0, 1); return m
def drum(lod): # round tower behind a screen of dots, a ribbon of light climbing round it
    m = M(); n = L3(lod, 48, 28, 16); col = (.60, .66, .78); q = 18.5; p = oval(n, q); sm = lod < 2; H = 120
    podium(m, lod, oval(16 if lod < 2 else 12, 22, a0=pi / 16 if lod < 2 else 0), 8, [[('shop', 1)], [('shop', 1)], [('glass', 1)], [('shop', 1)], [('shop', 1)], [('vent', 1)], [('dock', 1)], [('glass', 1)], [('vent', 1)], [('wall', 1)], [('shop', 1)], [('glass', 1)], [('shop', 1)], [('shop', 1)], [('shop', 1)], [('lobby', 1)]], 222, G=6.4, rec=2, face=('METAL', CHAR, 0), glassy=(col, curtain(5, 223, 0)), tone=1, neon=True, edge=CYAN, base=('STONE', (.18, .18, .20), 1), wall=('STONE', (.28, .30, .36), 1), pillar=(.36, 'METAL', CHAR))
    skin(m, [at(p, 8), at(p, H)], 'CURTAIN', col, curtain(5, 224, 0), sm); top(m, lod, p, H, col=DARK, smooth=sm); k = L3(lod, 90, 44, 18); o = .7 if lod < 2 else .9 # ribbon
    P = lambda t, e, y: (lambda a: ((q + e) * sin(a), 14 + 100 * t + y, (q + e) * cos(a)))(tau * 2.5 * t)
    for j in range(k):
        a, b = j / k, (j + 1) / k; m.poly([P(a, o, 0), P(b, o, 0), P(b, o, 1.4), P(a, o, 1.4)], 'EMISSIVE', CYAN, 80, None, sm)
        if lod < 2: m.poly([P(a, o, 1.4), P(b, o, 1.4), P(b, -.1, 1.4), P(a, -.1, 1.4)], 'METAL', DARK); m.poly([P(a, -.1, 0), P(b, -.1, 0), P(b, o, 0), P(a, o, 0)], 'METAL', DARK)
    if lod < 2: r = random.Random(22); [band(m, p, y, y + .4, .4, 'METAL', CHAR, 0, True) for y in (H - 6, H - 1)]; [plant(m, lod, 13.4 * sin(a), 13.4 * cos(a), H, 1, 1, r) for a in (.6, 2.2, 3.6, 5.2)]; clutter(m, lod, -8, 8, 9, 14, H, r, 3)
    m.cyl((0, H, 0), (0, H + 5, 0), 8, 8, L3(lod, 24, 12, 6), 'METAL', CHAR, 0, False, sm); helipad(m, lod, 0, 0, H + 4.5, 12, 2.2); return m
def gate(lod): # a cube with a hole: two legs, a bridge of nine floors, a street running through
    m = M(); r = random.Random(231); col = (.84, .84, .80); con = (.62, .61, .58); HX, HZ = 30, 18; st = curtain(7, 231, 1)
    for s in (-1, 1): podium(m, lod, rect(9, HZ, s * 21), 8, [[('lobby', 1)] if s < 0 else [('shop', 1)], [('glass', 1), ('shop', 1)] if s < 0 else [('vent', 1), ('glass', 1), ('dock', 1)], [('dock', 1)] if s < 0 else [('glass', 1)], [('vent', 1), ('glass', 1), ('wall', .7)] if s < 0 else [('shop', 1), ('lobby', 1), ('glass', 1)]], 232 + s, G=8 - 1.6, rec=1.8, face=('STONE', con, 1), glassy=(col, curtain(0, 234, 1)), tone=1, base=('STONE', con, 1), wall=('STONE', (.66, .62, .55), 1), pillar=(.42, 'CONCRETE', con), roof=False); p = rect(9, HZ, s * 21); skin(m, [at(p, 8), at(p, 76)], 'CURTAIN', col, st)
    t = rect(HX, HZ); skin(m, [at(t, 76), at(t, 112)], 'CURTAIN', col, st); h = rect(12, HZ); cap(m, h, 76, 'METAL', (.62, .62, .60), 0, True); top(m, lod, t, 112, 'STONE', con, 1.6, .7)
    m.box((0, 116, -2), (17, 4, 9), 'METAL', STEEL, skip='d')
    if lod < 2:
        for p, a in ((t, 75.4), (t, 111.2)): band(m, p, a, a + 1.2, .35, 'STONE', con, 1, back=.0)
        for s in (-1, 1): fins(m, rect(9, HZ, s * 21), 8, 75.4, 40, .5, 1.2, 'STONE', con, 1); lod == 0 and ledges(m, rect(9, HZ, s * 21), (32, 56), .35, .5, 'STONE', con, 1)
        for x in (-8, 0, 8): m.box((x, 75.95, 0), (.5, .10, HZ - 1.5), 'EMISSIVE', COOL, 30)
        fins(m, t, 76.6, 111.2, 12, .5, 1.0, 'STONE', con, 1, sides=(0, 2), ends=False); plant(m, lod, 0, 12, 112, 6, 1, r); crane(m, lod, -24, 6, 112, 0); clutter(m, lod, -28, -19, -14, 0, 112, r, 5); clutter(m, lod, 19, 28, -14, 10, 112, r, 6)
    if lod == 0: m.poly([(-12, .03, HZ), (12, .03, HZ), (12, .03, -HZ), (-12, .03, -HZ)], 'STONE', (.5, .5, .49), 2)
    [redlamp(m, lod, x, 113.7 + .2, z) for x in (-29.4, 29.4) for z in ((17.4, -17.4) if lod < 2 else (17.4,))]; return m

tower('twneedle', needle, 30, 30, 420, 'calm,icon,observation,white', [(0, 0, 14.5, 14.5, -2.5, 12), (0, 0, 5.5, 5.5, 12, 340)] + [(26.8 * sin(a), 26.8 * cos(a), 3.4, 3.4, -2.5, 20) for a in (pi / 3, pi, 5 * pi / 3)], [(0, 6, -12, 17, 21, 27, 24, .5), (-20, 5, -30, 12, 15, 20, 20, .5), (20, 5, -30, 12, 15, 20, 20, .5)], .3)
tower('twhalo', halo, 29, 19, 396, 'neon,icon,screenless,blue', lights=lights(19, 0, (-9, 9), extra=[(0, 5, -20, 6, 22, 28, 22, .5)]), weight=.3)
tower('twhelix', helix, 27, 27, 368, 'calm,icon,twisted,white', lights=lights(27, 0, (-8, 8)), weight=.3)
tower('twsail', sail, 26, 18, 336, 'calm,curved,blue', lights=lights(18, 1, (-4, 14)))
tower('twtrine', trine, 29.4, 25.5, 318, 'calm,triangular,silver', [(0, 4, 24, 16, -2.5, 280), (0, -14, 9, 10, -2.5, 280)], lights(25.5, 1, (-3, 10)))
tower('twlink', link, 31.5, 17.5, 300, 'calm,twin,bridge', [(-20, 0, 11, 17, -2.5, 292), (20, 0, 11, 17, -2.5, 260), (0, 0, 9, 6, 116, 128)], [(-20, 5, -.8, 17, 21, 27, 20, .5), (20, 5, -.8, 17, 21, 27, 20, .5), (0, 8.5, -17.5, 14, 17, 22, 24, .6)])
tower('twstack', stack, 26, 21, 284, 'neon,stacked,dark', lights=lights(21, 0, (-14, 0, 14), extra=[(0, 6, 22, 24, 5, 16, 20, .5)]))
tower('twgiga', giga, 31, 29, 272, 'calm,megastructure,concrete', lights=lights(29, 2, (-9, 9)))
tower('twbundle', bundle, 25.5, 23.5, 260, 'neon,round,dark', [(0, 0, 18, 21, -2.5, 128), (0, 0, 24, 12, -2.5, 128)], lights(23.5, 0, (0,), extra=[(13, 5, 20, 12, 7, 26, 20, .5), (-13, 5, 20, 12, 7, 26, 20, .5)]))
tower('twdiag', diag, 25, 22, 250, 'calm,round,diagrid,white', [(0, 0, 17.5, 20, -2.5, 240), (0, 0, 23.5, 12, -2.5, 12)], lights(22, 1, (0,), extra=[(14, 5, 17, 14, 17, 22, 18, .5), (-14, 5, 17, 14, 17, 22, 18, .5)]))
tower('twcrown', crown, 27, 20, 240, 'calm,hotel,warm', lights=lights(20, 2, (-6, 6), k=1.2))
tower('twstep', step, 24, 20, 228, 'calm,setback,stone', lights=lights(20, 2, (-6, 6)))
tower('twsite', site, 24, 19, 216, 'calm,unfinished,cranes', lights=lights(19, 1, (-6, 8)), weight=.4)
tower('twellipse', ellipse, 27.5, 19, 206, 'calm,round,white', [(0, 0, 19.5, 17.5, -2.5, 190), (0, 0, 26, 11, -2.5, 190)], lights(19, 1, (0,), extra=[(14, 5, 15, 14, 17, 22, 18, .5)]))
tower('twterrace', terrace, 27, 22, 194, 'calm,garden,green', lights=lights(22, 2, (-6, 8)))
tower('twprism', prism, 20, 20, 186, 'calm,faceted,glass', lights=lights(20, 1, (-5, 5)))
tower('twneonh', neonh, 25, 19, 178, 'neon,hplan,dark', lights=lights(19, 0, (-15, 0, 15), extra=[(0, 7, 20.5, 14, 7, 28, 22, .5)]))
tower('twscreen', screen, 22, 22, 170, 'neon,screens', lights=lights(22, 1, (-12, 0, 12), extra=[(0, 12, 26, 26, 10, 22, 34, 2)]))
tower('twwedge', wedge, 24, 17, 162, 'neon,wedge,amber', lights=lights(17, 0, (-3, 12), extra=[(0, 6.5, 18.5, 24, 13, 4, 20, .5)]))
tower('twcapsule', capsule, 16, 19, 152, 'calm,capsules,concrete', lights=lights(19, 1, (-7, 7), y=4.5))
tower('twplus', plus, 24, 24, 144, 'calm,cross,helipad', lights=lights(24, 1, (-10, 4)))
tower('twblade', blade, 15.5, 18.5, 138, 'neon,slabs,green', lights=lights(18.5, 0, (-7, 7), y=4.5, extra=[(0, 5, 20, 10, 24, 8, 18, .5)]))
tower('twdrum', drum, 22, 22, 130, 'neon,round,helipad', [(0, 0, 15, 20, -2.5, 126), (0, 0, 20.5, 11, -2.5, 126)], lights(22, 1, (0,), extra=[(12, 5, 18, 6, 22, 28, 18, .5), (-12, 5, 18, 6, 22, 28, 18, .5)]))
tower('twgate', gate, 30, 18, 120, 'calm,arch,stone', [(-21, 0, 8.5, 17.5, -2.5, 120), (21, 0, 8.5, 17.5, -2.5, 120), (0, 0, 12, 18, 76, 120)], [(-21, 5, -1, 17, 21, 27, 20, .5), (21, 5, -1, 17, 21, 27, 20, .5), (0, 30, -18, 40, 48, 60, 50, 2)])
done()
