# Pack `landmarks`: the places worth driving to. Prefix lm, all models centre=True: origin in the middle at ground level, +z the front.
# Moving parts are models of their own, turning about their z axis through the origin:
#   lmrotor      belongs at (0, 82.0, 5.6) of lmturbine
#   lmferriswheel belongs at (0, 39.5, 0) of lmferris (its cabins are drums around their own z axis, so they look upright at every angle)
# Hanging parts have their origin at the cable: lmgondcabin, lmliftchair. Floors inside drivable halls lie 3 cm above ground level.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
T = math.tau; FAR = (200, 1200, 8000); MIDFAR = (140, 800, 5000); SMALL = (70, 350, 1800)
WHITE = (.84, .85, .85); GREY = (.46, .47, .48); DARK = (.10, .105, .11); STEEL = (.55, .57, .59); CONC = (.80, .79, .76); RED = (.72, .07, .04); YEL = (.85, .55, .05); OCH = (.62, .40, .25); WARM = (1, .74, .42); COOL = (.86, .94, 1); BLUE = (.05, .16, .42)

# ------------------------------------------------------------ parts
def bx(m, x0, x1, y0, y1, z0, z1, mat='CONCRETE', col=CONC, par=0, skip=''): m.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), mat, col, par, 0, skip)
def bar(m, a, b, r, lod=0, mat='METAL', col=STEEL, par=0): m.cyl(a, b, r, r, (4, 3, 3)[lod], mat, col, par, False, False) # thin member
def beam(m, a, b, w, h, mat='METAL', col=STEEL, par=0, up=(0, 1, 0), caps=True): # square beam, w across, h along `up`
    a, b = V(*a), V(*b); d = (b - a).normalized(); s = d.cross(V(*up)).normalized() * w / 2; u = s.cross(d).normalized() * h / 2; q = [p + e for p in (a, b) for e in (-s - u, s - u, s + u, -s + u)]
    m.mesh(q, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)] + ([(3, 2, 1, 0), (4, 5, 6, 7)] if caps else []), mat, col, par, False)
def P3(side, pos, a, y, d): s = 1 if side in 'fr' else -1; return (a, y, pos + s * d) if side in 'fb' else (pos + s * d, y, a)
def quad(m, side, pos, a0, a1, y0, y1, mat, col=(1, 1, 1), par=0, d=0, back=False, local=False, uv=None): # upright rectangle that faces outwards on side f b l r; a runs along x or z; back: seen from inside; local: uv from its lower left corner
    rev = (side in 'br') != back; q = [(a1, y0), (a0, y0), (a0, y1), (a1, y1)] if rev else [(a0, y0), (a1, y0), (a1, y1), (a0, y1)]
    U = (lambda a: (a1 - a if rev else a - a0) if local else -a if rev else a); m.poly([P3(side, pos, a, y, d) for a, y in q], mat, col, par, uv or [(U(a), y - (y0 if local else 0)) for a, y in q])
def pane(m, side, pos, a0, a1, y0, y1, seed=0, d=.03, frame=None, lod=0): # window with a room behind it
    if frame and lod < 2:
        t = .07
        for A, B, C, D in ((a0 - t, a1 + t, y1, y1 + t), (a0 - t, a1 + t, y0 - t, y0), (a0 - t, a0, y0, y1), (a1, a1 + t, y0, y1)):
            if lod == 0: p, q = P3(side, pos, A, C, 0), P3(side, pos, B, D, d + .05); bx(m, *(v for k in range(3) for v in sorted((p[k], q[k]))), 'METAL', frame)
            else: quad(m, side, pos, A, B, C, D, 'METAL', frame, 0, d)
    quad(m, side, pos, a0, a1, y0, y1, 'HOUSEWIN', (1, 1, 1), housewin(min(a1 - a0, 6.2), min(y1 - y0, 6.2), int(seed)), d, local=True)
def holes(m, side, pos, a0, a1, y0, y1, H, t=.3, mat='CONCRETE', col=CONC, par=0, inn=None, lod=0): # wall with real openings H = (a0, a1, y0, y1); two faces and the reveals
    ys = sorted({y0, y1, *(max(y0, min(y1, v)) for h in H for v in h[2:])}); i = inn or (mat, col, par)
    for b, c in zip(ys, ys[1:]):
        x = a0
        for h in sorted(h for h in H if h[2] < c - 1e-4 and h[3] > b + 1e-4) + [(a1, a1, 0, 0)]:
            if h[0] > x + 1e-4: quad(m, side, pos, x, h[0], b, c, mat, col, par); quad(m, side, pos, x, h[0], b, c, *i, d=-t, back=True)
            x = max(x, h[1])
    if lod < 2:
        for h in H:
            f = lambda a, y, d: P3(side, pos, a, y, d); R = [((h[0], h[2]), (h[0], h[3])), ((h[1], h[3]), (h[1], h[2])), ((h[0], h[3]), (h[1], h[3]))] + ([((h[1], h[2]), (h[0], h[2]))] if h[2] > y0 + .01 else [])
            for p, q in R: s = [f(*p, 0), f(*q, 0), f(*q, -t), f(*p, -t)]; m.poly(s if side in 'br' else s[::-1], mat, col, par)
def grid(m, f, nu, nv, mat, col=(1, 1, 1), par=0, smooth=True, flip=False, uv=None, skip=None): # surface f(u, v), u and v 0..1, faces du x dv
    P = [[V(*f(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            if skip and skip(i, j): continue
            k = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; k = k[::-1] if flip else k; c = col((i + .5) / nu, (j + .5) / nv) if callable(col) else col; m.poly([P[a][b] for a, b in k], mat, c, par, [uv(a / nu, b / nv) for a, b in k] if uv else None, smooth)
def shell(m, f, nu, nv, th, mat, col=(1, 1, 1), par=0, under=None, uv=None, smooth=True, edge=None, skip=None): # roof sheet of thickness th; f faces up when du x dv does
    g = lambda u, v: V(*f(u, v)) - V(0, th, 0); b = under or (mat, col, par); e = edge or b; grid(m, f, nu, nv, mat, col, par, smooth, False, uv, skip); grid(m, g, nu, nv, *b, smooth, True, uv, skip)
    for n, a in ((nu, lambda t: (t, 0)), (nv, lambda t: (1, t)), (nu, lambda t: (1 - t, 1)), (nv, lambda t: (0, 1 - t))):
        for k in range(n): p, q = a(k / n), a((k + 1) / n); m.poly([g(*p), g(*q), f(*q), f(*p)], *e)
AX = {'y': lambda x, y, z: (x, y, z), 'z': lambda x, y, z: (x, -z, y), 'x': lambda x, y, z: (y, -x, z)}
def rev(m, prof, n, c=(0, 0, 0), axis='y', mat='METAL', col=WHITE, par=0, smooth=True, a0=0, a1=T, sx=1, phase=0): # turned body; prof = (radius, position along the axis) running up outside, down inside. col may be a function of (segment, ring)
    L = [0]; closed = abs(a1 - a0 - T) < 1e-6; g = AX[axis]
    for p, q in zip(prof, prof[1:]): L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    rm = max(p[0] for p in prof); pt = lambda i, k: V(*g(prof[k][0] * math.cos(phase + a0 + (a1 - a0) * i / n) * sx, prof[k][1], -prof[k][0] * math.sin(phase + a0 + (a1 - a0) * i / n))) + V(*c)
    for k in range(len(prof) - 1):
        for i in range(n):
            j = (i + 1) % n if closed else i + 1; q = [(i, k), (j, k), (j, k + 1), (i, k + 1)]; u = [(i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)]; s = [z for z in range(4) if not (prof[q[z][1]][0] < 1e-5 and z in (1, 2) and z != (1 if k == q[z][1] and prof[k][0] < 1e-5 else 2) * 1)] if 0 else [0, 1, 2, 3]
            if prof[k][0] < 1e-5: s = [0, 2, 3]
            elif prof[k + 1][0] < 1e-5: s = [0, 1, 2]
            M_, C_, R_ = col(i, k) if callable(col) else (mat, col, par); m.poly([pt(*q[z]) for z in s], M_, C_, R_, [((a1 - a0) * u[z][0] / n * rm, L[u[z][1]]) for z in s], smooth)
def loft(m, rings, mat, col=(1, 1, 1), par=0, smooth=True, ends=(True, True)): # closed rings, counter-clockwise about the direction in which they follow each other
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n): j = (i + 1) % n; M_, C_, R_ = col(i) if callable(col) else (mat, col, par); m.poly([a[i], a[j], b[j], b[i]], M_, C_, R_, None, smooth)
    M_, C_, R_ = col(0) if callable(col) else (mat, col, par)
    if ends[0]: m.poly(rings[0][::-1], M_, C_, R_)
    if ends[1]: m.poly(rings[-1], M_, C_, R_)
def extr(m, prof, a0, a1, mat, col=(1, 1, 1), par=0, axis='x', smooth=False, caps=True): # outline swept along an axis: (z, y) points along x, (x, y) points along z; either direction of the outline is fine
    ar = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(prof, prof[1:] + prof[:1])); prof = prof if (ar > 0) == (axis == 'z') else prof[::-1]; f = (lambda p, a: V(a, p[1], p[0])) if axis == 'x' else (lambda p, a: V(p[0], p[1], a)); loft(m, [[f(p, a0) for p in prof], [f(p, a1) for p in prof]], mat, col, par, smooth, (caps, caps))
def foil(m, secs, d, lod, mat='METAL', col=WHITE, par=0): # wing or fin; secs = (x, y, z of the leading edge, chord, thickness) one after the other along d
    d = V(*d); n = V(0, 0, 1).cross(d).normalized(); K = [(.3, 1), (.06, .55), (0, 0), (.06, -.55), (.3, -1), (.7, -.6), (1, 0), (.7, .6)] if lod < 2 else [(.3, 1), (0, 0), (.3, -1), (1, 0)]
    loft(m, [[V(x, y, z - c * t) + n * (h / 2 * k) for t, k in K] for x, y, z, c, h in secs], mat, col, par)
def lattice(m, hw, ys, r, rd, lod, mat='METAL', col=STEEL, par=0, c=(0, 0), n=4, ph=math.pi / 4, x=True, hor=True, twist=None): # tower of n legs; hw(y) = distance of a leg from the axis
    Q = lambda y: [V(c[0] + hw(y) * math.cos(ph + T * i / n + (twist(y) if twist else 0)), y, c[1] + hw(y) * math.sin(ph + T * i / n + (twist(y) if twist else 0))) for i in range(n)]
    for k in range(len(ys) - 1):
        a, b = Q(ys[k]), Q(ys[k + 1]); cl = col((ys[k] + ys[k + 1]) / 2) if callable(col) else col
        for i in range(n):
            j = (i + 1) % n; bar(m, a[i], b[i], r, lod, mat, cl, par); bar(m, a[i], b[j], rd, lod, mat, cl, par)
            if hor: bar(m, b[i], b[j], rd, lod, mat, cl, par)
            if x: bar(m, a[j], b[i], rd, lod, mat, cl, par)
def rail(m, pts, h, lod, step=2.0, mat='METAL', col=STEEL, par=0, r=.03, n=3): # railing along a polyline of points
    if lod == 2: return
    for a, b in zip(pts, pts[1:]):
        a, b = V(*a), V(*b); L = (b - a).length; k = max(1, round(L / (step if lod == 0 else step * 3)))
        for y in ([h * (i + 1) / n for i in range(n)] if lod == 0 else [h]): bar(m, a + V(0, y, 0), b + V(0, y, 0), r, lod, mat, col, par)
        for i in range(k + 1): p = a.lerp(b, i / k); bar(m, p, p + V(0, h, 0), r, lod, mat, col, par)
def ladder(m, a, b, out, lod, col=STEEL, mat='METAL', cage=True): # upright ladder from a to b, out = direction away from the wall
    if lod: return
    a, b, o = V(*a), V(*b), V(*out).normalized(); s = o.cross(V(0, 1, 0)) * .24; L = (b - a).length
    for q in (-s, s): bar(m, a + q, b + q, .025, 0, mat, col)
    for k in range(1, int(L / .6)): p = a.lerp(b, k * .6 / L); m.cyl(p - s, p + s, .014, .014, 3, mat, col, 0, False, False)
    if cage:
        for k in range(2, int(L / 1.8)): p = a.lerp(b, k * 1.8 / L); m.tube([p - s * 1.2, p - s * 1.5 + o * .5, p + o * .75, p + s * 1.5 + o * .5, p + s * 1.2], .015, 3, mat, col)
        for q in (-s * 1.5 + o * .5, o * .75, s * 1.5 + o * .5): bar(m, a + q + V(0, 3.6, 0), b + q, .015, 0, mat, col)
def stairs(m, a, b, w, lod, mat='CONCRETE', col=CONC, rails=True, solid=False): # flight from a (foot) to b (top), w wide
    a, b = V(*a), V(*b); h = b - a; f = V(h.x, 0, h.z); s = V(-h.z, 0, h.x).normalized() * w / 2; n = max(1, round(h.y / .18)) if lod == 0 else 1
    if lod == 0:
        for k in range(n): p = a + f * (k / n) + V(0, h.y * (k + 1) / n, 0); q = p + f * (1 / n); m.poly([p + s, p - s, q - s, q + s][::1 if f.cross(s).y < 0 else -1], mat, col); lo = p - V(0, h.y / n, 0); m.poly([lo + s, lo - s, p - s, p + s][::-1], mat, col)
    else: m.poly([a - s, b - s, b + s, a + s], mat, col); m.poly([a - s, b - s, b + s, a + s][::-1], mat, col) if 0 else None
    g = V(0, -.35, 0); m.poly([a - s + g, a + s + g, b + s + g, b - s + g][::-1] if 0 else [a + s + g, b + s + g, b - s + g, a - s + g], mat, col)
    for q in (-1, 1): e = [a + s * q + g, b + s * q + g, b + s * q, a + s * q]; m.poly(e[::-q], mat, col)
    if rails and lod < 2: [rail(m, [a + s * q * .96, b + s * q * .96], 1.0, lod, 1.5) for q in (-1, 1)]
LET = {'A': [[(0, 0), (0, 4.4), (1.3, 6), (2.7, 6), (4, 4.4), (4, 0)], [(0, 2.5), (4, 2.5)]], 'B': [[(0, 0), (0, 6), (3.2, 6), (4, 5), (3.2, 3.2), (4, 1.6), (3.2, 0), (0, 0)], [(0, 3.2), (3.2, 3.2)]], 'C': [[(4, 6), (0, 6), (0, 0), (4, 0)]], 'D': [[(0, 0), (0, 6), (2.7, 6), (4, 4.6), (4, 1.4), (2.7, 0), (0, 0)]], 'E': [[(4, 6), (0, 6), (0, 0), (4, 0)], [(0, 3), (3.2, 3)]], 'F': [[(4, 6), (0, 6), (0, 0)], [(0, 3), (3.2, 3)]],
    'G': [[(4, 6), (0, 6), (0, 0), (4, 0), (4, 2.8), (2.2, 2.8)]], 'H': [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]], 'I': [[(2, 0), (2, 6)]], 'J': [[(4, 6), (4, 0), (0, 0), (0, 1.8)]], 'K': [[(0, 0), (0, 6)], [(4, 6), (.3, 3), (4, 0)]], 'L': [[(0, 6), (0, 0), (4, 0)]], 'M': [[(0, 0), (0, 6), (2, 3), (4, 6), (4, 0)]], 'N': [[(0, 0), (0, 6), (4, 0), (4, 6)]], 'O': [[(0, 0), (0, 6), (4, 6), (4, 0), (0, 0)]], 'P': [[(0, 0), (0, 6), (4, 6), (4, 2.7), (0, 2.7)]], 'R': [[(0, 0), (0, 6), (4, 6), (4, 2.9), (0, 2.9)], [(1.8, 2.9), (4, 0)]],
    'S': [[(4, 6), (0, 6), (0, 3), (4, 3), (4, 0), (0, 0)]], 'T': [[(2, 0), (2, 6)], [(0, 6), (4, 6)]], 'U': [[(0, 6), (0, 0), (4, 0), (4, 6)]], 'V': [[(0, 6), (2, 0), (4, 6)]], 'W': [[(0, 6), (.8, 0), (2, 3.6), (3.2, 0), (4, 6)]], 'X': [[(0, 0), (4, 6)], [(0, 6), (4, 0)]], 'Y': [[(0, 6), (2, 3), (4, 6)], [(2, 3), (2, 0)]], 'Z': [[(0, 6), (4, 6), (0, 0), (4, 0)]], '1': [[(1, 5), (2, 6), (2, 0)]], '2': [[(0, 6), (4, 6), (4, 3), (0, 3), (0, 0), (4, 0)]], '3': [[(0, 6), (4, 6), (4, 0), (0, 0)], [(.6, 3), (4, 3)]], '4': [[(0, 6), (0, 2.6), (4, 2.6)], [(3, 6), (3, 0)]], '7': [[(0, 6), (4, 6), (1.6, 0)]], '0': [[(0, 0), (0, 6), (4, 6), (4, 0), (0, 0)]]}
def text(m, s, side, pos, a, y, h, lod, mat='EMISSIVE', col=(1, 1, 1), par=30, d=.05, th=.25, back=False): # channel letters centred on a, lower edge y, height h
    k = h / 6; w = .42 * k; adv = 5.7 * k; far = lod == 2; sg = -1 if side in 'br' else 1; x0 = a - sg * (len(s) * adv - 1.7 * k) / 2; e = 0
    for ch in s:
        if far and ch != ' ': q = sorted((x0 + sg * k * .3, x0 + sg * k * 3.7)); quad(m, side, pos, *q, y + h * .12, y + h * .88, mat, tuple(v * .85 for v in col), par * 6 // 10, d + th) # far away a letter is one dim patch
        for line in LET.get(ch, []) if not far else ():
            for p, q in zip(line, line[1:]):
                p, q = V(p[0] * k, p[1] * k, 0), V(q[0] * k, q[1] * k, 0); u = (q - p).normalized() * w; n = V(-u.y, u.x, 0); e += 1; c = [p - u - n, q + u - n, q + u + n, p - u + n]; F = lambda v, z: P3(side, pos, x0 + sg * v.x, y + w + v.y * (h - 2 * w) / h, z); o = d + th + (e % 3) * .006
                m.poly([F(v, o) for v in c], mat, col, par)
                if lod == 0: [m.poly([F(c[i], d), F(c[(i + 1) % 4], d), F(c[(i + 1) % 4], o), F(c[i], o)], 'METAL', DARK) for i in range(4)]
        x0 += sg * adv
def sign(m, side, pos, a0, a1, y0, y1, kind, i, par=30, d=.05, crop=None): # picture of the sign atlas; crop = part of it (u0, u1, v0, v1), v upwards
    q = sign_uv(kind, i); (u0, vb), (u1, vt) = q[0], q[2]
    if crop: u0, u1, vb, vt = u0 + (u1 - u0) * crop[0], u0 + (u1 - u0) * crop[1], vb + (vt - vb) * crop[2], vb + (vt - vb) * crop[3]
    quad(m, side, pos, a0, a1, y0, y1, 'SIGN', (1, 1, 1), par, d, uv=[(u0, vb), (u1, vb), (u1, vt), (u0, vt)])
KAZE = (.03, .97, .815, .955) # the words KAZE AIR on billboard 2
def wheel(m, x, y, z, r, w, lod, rim=(.5, .5, .5)): # wheel with its axis along x
    m.cyl((x - w / 2, y, z), (x + w / 2, y, z), r, r, (18, 10, 5)[lod], 'RUBBER', par=1)
    if lod == 0: [m.cyl((x + s * w / 2, y, z), (x + s * (w / 2 + .02), y, z), r * .58, r * .5, 12, 'METAL', rim) for s in (-1, 1)]
def lampost(m, x, z, h, lod, a=0, col=WARM, r=.09): # returns nothing; the lamp hangs 1.6 m out in direction a
    dx, dz = math.cos(a) * 1.6, math.sin(a) * 1.6; bar(m, (x, -.5, z), (x, h, z), r, lod, 'GALV', STEEL); bar(m, (x, h - .05, z), (x + dx, h + .15, z + dz), r * .7, lod, 'GALV', STEEL)
    m.box((x + dx, h + .1, z + dz), (.32, .06, .14), 'METAL', DARK, 0, -a); m.box((x + dx, h + .02, z + dz), (.27, .025, .11), 'EMISSIVE', col, 90, -a)
def floodhead(m, c, w, h, tilt, nx, ny, lod, col=COOL, yaw=0, par=100): # bank of flood lights facing +z (turned by yaw), looking down by tilt
    o = M(); ct, st = math.cos(tilt), math.sin(tilt); L = lambda a, b, d: V(a, b * ct + d * -st, d * ct + b * st)
    B = [L(a, b, d) for a in (-w / 2, w / 2) for b in (-h / 2, h / 2) for d in (-.2, 0)]; o.mesh(B, [(0, 1, 3, 2), (5, 4, 6, 7), (0, 4, 5, 1), (3, 7, 6, 2), (4, 0, 2, 6), (1, 5, 7, 3)], 'METAL', DARK, 0, False)
    if lod == 2: o.poly([L(a, b, .05) for a, b in ((-w * .47, -h * .45), (w * .47, -h * .45), (w * .47, h * .45), (-w * .47, h * .45))], 'EMISSIVE', tuple(q * .8 for q in col), par * 6 // 10)
    else:
        for i in range(nx):
            for j in range(ny): a, b, r = (i + .5) / nx * w - w / 2, (j + .5) / ny * h - h / 2, min(w / nx, h / ny) * .42; k = 8 if lod == 0 else 4; o.poly([L(a + r * math.cos(T * (t + .5) / k), b + r * math.sin(T * (t + .5) / k), .06) for t in range(k)], 'EMISSIVE', col, par); lod == 0 and o.cyl(L(a, b, 0), L(a, b, .05), r * 1.1, r * 1.1, 8, 'METAL', GREY, 0, False)
    m.add(o, c, yaw)

# ------------------------------------------------------------ airport
def terminal(lod):
    m = M(); z0 = 8.; zb = -20.; th = .7
    def ry(x, z): t = max(0, min(1, (z + 22.5) / 45)); return 11 + 9.5 * (t * t * (3 - 2 * t)) ** .8 - 1.6 * max(0, t - .72) ** 1.3 * 6 + 1.5 * (.5 - .5 * math.cos(T * x / 36))
    nu, nv = [(80, 14), (40, 7), (18, 3)][lod]; f = lambda u, v: (-90 + 180 * u, ry(-90 + 180 * u, 22.5 - 45 * v), 22.5 - 45 * v)
    shell(m, f, nu, nv, th, 'METAL', (.80, .82, .84), 0, ('METAL', (.70, .66, .58), 0), edge=('METAL', (.88, .89, .9), 0))
    def glass(side, pos, a0, a1, n, par, y0=0, d=0, z=None): # glass whose head follows the roof
        for k in range(n):
            a, b = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n; h = [(ry(q, pos) if side in 'fb' else ry(pos, q)) - th * .6 for q in (a, b)]; q = [(a, y0, 0), (b, y0, 0), (b, h[1], 0), (a, h[0], 0)]; q = q[::-1] if side in 'br' else q; m.poly([P3(side, pos, p[0], p[1], d) for p in q], 'CURTAIN', (.92, .97, 1), par, [((-p[0] if side in 'br' else p[0]) + 90, p[1]) for p in q])
    glass('f', z0, -84, 84, (40, 20, 10)[lod] * 1, curtain(2, 5, 1)); glass('b', zb, -84, 84, (40, 20, 10)[lod], curtain(1, 9, 1))
    for s, q in ((-1, 'l'), (1, 'r')): glass(q, s * 84, zb, z0, (8, 5, 3)[lod], curtain(0, 3, 1))
    bx(m, -84.6, 84.6, -2.5, .16, zb - .4, 12.2, 'CONCRETE', (.72, .71, .69)) # floor and pavement at the kerb
    bx(m, -84.3, 84.3, .16, .9, z0 - .2, z0 + .12, 'METAL', DARK, skip='db'); bx(m, -90, 90, -2.5, .035, 12.2, 22.5, 'ROAD' if 0 else 'CONCRETE', (.33, .33, .34), skip='d') # base and the lane
    # canopy above the kerb, hung from the big columns
    g = lambda u, v: (-88 + 176 * u, 5.55 + .55 * v * v + .1, 21.5 - 13.3 * v); shell(m, lambda u, v: (-88 + 176 * u, 6.1 - .45 * v, 21.8 - 13.6 * v), (22, 1, 1)[lod], 1, .3, 'METAL', (.88, .89, .9), 0, ('METAL', (.80, .80, .78), 0))
    for z in ((10.2, 13.4, 16.6, 19.8) if lod < 2 else (15,)): yy = 6.1 - .45 * (21.8 - z) / 13.6 - .3 - .02; m.poly([(-86, yy, z + .14), (-86, yy, z - .14), (86, yy, z - .14), (86, yy, z + .14)], 'EMISSIVE', (1, .93, .8), 34)
    for k in range(11):
        x = -80 + 16 * k; top = ry(x, 13) - th
        m.cyl((x, -.5, 11.3), (x, 10.6, 11.3), .46, .38, (14, 7, 3)[lod], 'CONCRETE', (.95, .94, .92), caps=False)
        for dx, z in ((-5.5, 16.8), (5.5, 16.8), (-5, 6.8), (5, 6.8)) if lod < 2 else (((-5.5, 16.8) if k % 2 else (5.5, 16.8)),): m.cyl((x, 10.5, 11.3), (x + dx, ry(x + dx, z) - th - .02, z), .24, .15, (8, 5, 3)[lod], 'METAL', WHITE, 0, False)
        if lod < 2:
            for dx in (-6, 6): bar(m, (x, 10.2, 11.3), (x + dx, 6.05, 20.6), .045, lod, 'METAL', WHITE)
    if lod < 2: # slots of skylights and plant on the roof, doors, boards
        for k in range(5):
            x = -72 + 36 * k
            for i in range((6, 2)[lod]):
                n = (6, 2)[lod]; a, b = [15 - 30 * t / n for t in (i, i + 1)]; m.poly([(x - 1, ry(x, a) + .22, a), (x + 1, ry(x, a) + .22, a), (x + 1, ry(x, b) + .22, b), (x - 1, ry(x, b) + .22, b)], 'GLASS')
                for s in (-1, 1): q = [(x + s, ry(x, a) - .1, a), (x + s, ry(x, b) - .1, b), (x + s, ry(x, b) + .22, b), (x + s, ry(x, a) + .22, a)]; m.poly(q if s > 0 else q[::-1], 'METAL', GREY)
            m.poly([(x - 1, ry(x, 15) - .1, 15), (x + 1, ry(x, 15) - .1, 15), (x + 1, ry(x, 15) + .22, 15), (x - 1, ry(x, 15) + .22, 15)], 'METAL', GREY)
        for x in (-54, -18, 18, 54): bx(m, x - 5, x + 5, 10, 14.4, -19, -13, 'METAL', (.62, .64, .66)); lod == 0 and [bx(m, x - 4 + k * 2.8, x - 2.4 + k * 2.8, 14.4, 14.9, -17.5, -14.5, 'METAL', DARK) for k in range(3)]
        for x in (-60, -20, 20, 60): # entrances: porch boxes of glass with sliding doors
            bx(m, x - 4, x + 4, .16, 3.5, z0, z0 + 1.7, 'METAL', WHITE, skip='fbd'); quad(m, 'f', z0 + 1.55, x - 3.9, x + 3.9, .2, 3.4, 'SHOP', (1, 1, 1), 7); bx(m, x - 4.2, x + 4.2, 3.5, 3.75, z0, z0 + 2, 'METAL', (.9, .45, .08))
            if lod == 0: text(m, {-60: '1', -20: '2', 20: '3', 60: '4'}[x], 'f', z0 + 2, x, 3.95, 1.1, 0, par=26, th=.1)
        for x in (-40, 0, 40): bx(m, x - 5, x + 5, 4.2, 5.2, 16.1, 16.3, 'METAL', (.03, .16, .36)); [text(m, s, 'f', 16.3, x + o, 4.42, .55, 1, par=22, d=.01, th=.02) for s, o in (('GATE', -2.4), ({-40: '14', 0: '27', 40: '30'}[x], 2.6))]; [bar(m, (x + s, 5.2, 16.2), (x + s, 5.7, 16.2), .04, lod, 'METAL', DARK) for s in (-4, 4)]
    if lod == 0:
        R = random.Random(3)
        for x in range(-78, 79, 4): m.cyl((x, .16, 12.0), (x, 1.0, 12.0), .075, .075, 8, 'METAL', (.75, .76, .78))
        for x in (-72, -48, -32, -8, 8, 32, 48, 72): bx(m, x - 1.4, x + 1.4, .55, .63, 9.4, 9.9, 'WOOD', (.42, .28, .17)); [bx(m, x + s - .05, x + s + .05, .16, .55, 9.45, 9.85, 'METAL', DARK) for s in (-1.1, 1.1)]
        for x in (-68, -52, -28, -12, 12, 28, 52, 68): # luggage trolleys pushed together
            for k in range(5): z, q = 9.5, x + k * .32; m.tube([(q, .3, z - .28), (q - .35, 1.0, z - .28), (q - .35, 1.0, z + .28), (q, .3, z + .28)], .022, 4, 'GALV'); bx(m, q - .25, q + .55, .26, .31, z - .27, z + .27, 'METAL', STEEL)
        for z in (15.6, 19.0): [bx(m, x, x + 5, .035, .055, z - .07, z + .07, 'METAL', (.85, .85, .82), skip='d') for x in range(-86, 86, 10)]
    for k, x in enumerate((-58, 0, 58)): # fixed gate fingers on the apron side
        bx(m, x - 2.2, x + 2.2, 4, 7.4, -22.5, zb, 'METAL', (.74, .76, .78)); lod < 2 and [bx(m, x + s - .3, x + s + .3, -2.5, 4, -22.2, -21.6, 'CONCRETE') for s in (-1.6, 1.6)]
    text(m, 'MINATO AIRPORT', 'f', 21.8, 0, 6.25, 2.3, lod, par=34, d=-.6)
    return m
model('lmterminal', terminal, 'landmark', 90, 22.5, 21, far=FAR, centre=True, boxes=[(0, -6, 84.6, 14.4, -2.5, 20)] + [(-80 + 16 * k, 11.3, .5, .5, 0, 20) for k in range(11)], lights=[(x, 5.2, 16.5, 26, 23, 18, 34, 2.0) for x in (-66, -22, 22, 66)], tags='airport,terminal,drive,lit')
def ctower(lod):
    m = M(); n = (32, 14, 8)[lod]
    bx(m, -9, 9, -2.5, 7.4, -7, 7, 'CONCRETE', (.86, .85, .82)); bx(m, -9.3, 9.3, 7.4, 7.9, -7.3, 7.3, 'METAL', (.42, .44, .46)) # base building
    for s, a, L in (('f', 7, 9), ('b', -7, 9), ('l', -9, 7), ('r', 9, 7)): quad(m, s, a, -L + .8, L - .8, 1.0, 2.9, 'CURTAIN', (1, 1, 1), curtain(1, 4, 1), .03); quad(m, s, a, -L + .8, L - .8, 4.5, 6.4, 'CURTAIN', (1, 1, 1), curtain(1, 5, 1), .03)
    prof = [(3.7, -2.5), (3.5, 8), (2.9, 20), (2.7, 28), (2.9, 31.5), (4.2, 34.2), (5.6, 35.2), (5.6, 35.9), (4.5, 35.9)]
    rev(m, prof if lod < 2 else [prof[k] for k in (0, 1, 3, 4, 6, 7, 8)], n, mat='CONCRETE', col=(.93, .92, .90), smooth=lod < 2)
    for k in range(4 if lod < 2 else 0): # slit windows up the stairs
        a = k * T / 4 + .5; c, s = math.cos(a), math.sin(a); [beam(m, (c * (r0 - .02), y, s * (r0 - .02)), (c * (r1 - .02), y + 3, s * (r1 - .02)), .5, .12, 'GLASS', up=(c, 0, s)) for y, r0, r1 in ((11, 3.36, 3.2), (17, 3.08, 2.93), (23, 2.83, 2.79))]
    rev(m, [(4.4, 35.9), (5.55, 39.6)], 12 if lod else 24, col=lambda i, k: ('GLASS', (1, 1, 1), 0), smooth=False) # leaning glass of the cab
    rev(m, [(0, 39.45), (5.5, 39.45)][::-1], 12, col=(.9, .85, .7), mat='EMISSIVE', par=8) if lod < 2 else None
    for k in range(12): a = T * k / 12; bar(m, (4.42 * math.cos(a), 35.9, -4.42 * math.sin(a)), (5.6 * math.cos(a), 39.6, -5.6 * math.sin(a)), .07, lod, 'METAL', WHITE)
    rev(m, [(5.2, 39.6), (6.3, 39.8), (6.4, 40.3), (5.6, 40.7), (0, 41.1)], n, mat='METAL', col=(.82, .83, .84)); rev(m, [(5.56, 38.9), (6.3, 39.8)], n, mat='METAL', col=GREY) if 0 else None
    rail(m, [(5.45 * math.cos(T * k / 16), 35.9, 5.45 * math.sin(T * k / 16)) for k in range(17)], 1.1, lod, 2.2)
    m.cyl((0, 41, 0), (0, 42.4, 0), .5, .35, (10, 6, 4)[lod], 'METAL', WHITE); m.box((0, 42.6, 0), (2.3, .28, .22), 'METAL', (.86, .4, .08), 0, .5); bar(m, (1.8, 40.8, 1.6), (1.8, 45, 1.6), .06, lod, 'METAL', RED); bar(m, (-1.6, 40.8, -1.9), (-1.6, 44, -1.9), .05, lod); m.box((1.8, 45.05, 1.6), (.13, .13, .13), 'EMISSIVE', (1, .08, .04), 110)
    if lod == 0:
        rev(m, [(.9, 41), (1.2, 41.5), (.9, 42.3), (0, 42.6)], 12, (-2.6, 0, 2.2), col=WHITE); [bar(m, (3.4 * math.cos(a), 40.7, 3.4 * math.sin(a)), (3.4 * math.cos(a), 42.6, 3.4 * math.sin(a)), .025, 0) for a in (2.6, 3.6, 4.7)]
        for k in range(3): bx(m, -7 + k * 2.4, -5.4 + k * 2.4, 7.9, 9, -5.6, -4.2, 'METAL', (.7, .71, .7)); m.cyl((-6.2 + k * 2.4, 9, -4.9), (-6.2 + k * 2.4, 9.06, -4.9), .5, .5, 12, 'METAL', DARK)
        bx(m, 5.4, 7.6, 0, 2.5, 7, 7.25, 'METAL', DARK); quad(m, 'f', 7.25, 5.6, 7.4, .1, 2.4, 'HOUSEWIN', par=housewin(1.8, 2.3, 3), d=.03, local=True); bx(m, 4.8, 8.2, 2.8, 2.95, 7, 8.6, 'METAL', GREY)
    return m
model('lmctower', ctower, 'landmark', 9.3, 7.3, 45, far=FAR, centre=True, boxes=[(0, 0, 9, 7, -2.5, 7.9), (0, 0, 4, 4, 7, 41)], lights=[(6.5, 2.6, 8, 14, 11, 7, 12, .3)], tags='airport,tower,lit')
def hangar(lod):
    m = M(); H = 13.5; ry = lambda x: H + 6.0 * (1 - (x / 30) ** 2) ** .75; n = (28, 14, 8)[lod]; wc = (.60, .66, .70); inner = ('SIDING', (.52, .54, .54), 4)
    f = lambda u, v: (-30.2 + 60.4 * u, ry(max(-30, min(30, -30.2 + 60.4 * u))), 25.4 - 50.8 * v); L = lambda u: 60 * u; shell(m, f, n, 1, .35, 'SIDING', (.62, .65, .66), 4, inner, uv=lambda u, v: (v * 50, u * 66), edge=('METAL', (.3, .34, .38), 0))
    for s, sd in ((-1, 'l'), (1, 'r')): holes(m, sd, s * 29.8, -25, 25, 0, H + .02, [(-17, -14.6, 0, 2.6)] if s < 0 else [(6, 10, 0, 4)], .35, 'SIDING', wc, 4, inner, lod); [quad(m, sd, s * 29.8, -23.5 + k * 8, -17.5 + k * 8, 8.6, 11, 'CURTAIN', (.8, .9, .9), curtain(1, 7, 2), .04) for k in range(6)]
    # back wall and the gable above the doors, cut along the arch
    for side, z, y0 in (('b', -25, 0), ('f', 25, 12.6)):
        for back in (False, True):
            for k in range(n): a, b = -29.8 + 59.6 * k / n, -29.8 + 59.6 * (k + 1) / n; q = [(a, y0), (b, y0), (b, ry(b) - .3), (a, ry(a) - .3)]; rv = (side == 'b') != back; q = q[::-1] if rv else q; mt = inner if back else ('SIDING', wc, 4); m.poly([P3(side, z, *p, -.35 if back else 0) for p in q], *mt, [(-p[0] if rv else p[0], p[1]) for p in q])
    m.poly([(-29.8, 12.6, 24.65), (29.8, 12.6, 24.65), (29.8, 12.6, 25), (-29.8, 12.6, 25)], 'METAL', DARK)
    for s in (-1, 1): # door leaves pushed aside, three on each side, on their tracks
        for k in range(3): z = 25.35 + k * .34; x0, x1 = sorted((s * 26.2, s * 31.4 - s * k * .5)); bx(m, x0, x1, .05, 12.9, z - .12, z + .12, 'SIDING', (.72, .74, .74), 4); lod == 0 and quad(m, 'f', z + .12, x0 + .8, x1 - .8, 7.5, 9.6, 'GLASS', d=.02)
        bx(m, *sorted((s * 26.6, s * 29.8)), 0, 12.65, 24.6, 25.0, 'SIDING', wc, 4)
    bx(m, -31.5, 31.5, 12.9, 13.35, 25, 26.3, 'METAL', (.28, .33, .38)); bx(m, -30.2, 30.2, -2.5, .03, -25.2, 27, 'CONCRETE', (.62, .62, .60), skip='d')
    text(m, 'HANGAR 3', 'f', 25, 0, 14.2, 2.4, lod, 'METAL', (.92, .93, .92), 0, .02, .08)
    for k in range((7, 7, 0)[lod]): # trusses
        z = -21 + k * 7; N = (12, 6)[lod]; P = [(x, ry(x) - .5) for x in [-29.4 + 58.8 * i / N for i in range(N + 1)]]; B = lambda x: H - .6 + 3.6 * (1 - (x / 30) ** 2) ** .75
        for i in range(N):
            (x, y), (x1, y1) = P[i], P[i + 1]; bar(m, (x, y, z), (x1, y1, z), .13, lod, 'METAL', (.62, .16, .08)); bar(m, (x, B(x), z), (x1, B(x1), z), .11, lod, 'METAL', (.62, .16, .08))
            if lod == 0: bar(m, (x, y, z), (x1, B(x1), z), .06, 0, 'METAL', (.62, .16, .08)); bar(m, (x1, y1, z), (x1, B(x1), z), .06, 0, 'METAL', (.62, .16, .08))
        for s in (-1, 1): bx(m, *sorted((s * 29.1, s * 29.44)), 0, H - .3, z - .17, z + .17, 'METAL', (.62, .16, .08), skip='du')
        if k % 2 == 0: [(bar(m, (x, B(x), z), (x, B(x) - 1.2, z), .02, lod, 'METAL', DARK), m.cyl((x, B(x) - 1.6, z), (x, B(x) - 1.2, z), .5, .16, (10, 6)[lod], 'METAL', DARK, caps=False), m.cyl((x, B(x) - 1.62, z), (x, B(x) - 1.55, z), .42, .42, (10, 6)[lod], 'EMISSIVE', (1, .92, .78), 90)) for x in (-18, -6, 6, 18)]
    if lod < 2: # benches, stairs and barrels along the walls; the middle stays free
        for z in (-16, -8, 0): bx(m, -29, -27.6, .03, .95, z - 2, z + 2, 'METAL', (.12, .24, .40)); bx(m, -29.2, -28.9, .95, 2.4, z - 2, z + 2, 'METAL', (.45, .47, .48))
        for z in (-21.5, -19, -16.5): bx(m, 26.6, 29, .03, 2.0, z - 1, z + 1, 'METAL', RED)
        bx(m, -8, -2, .03, 3.2, -24.6, -21.5, 'SIDING', (.75, .74, .70), 4); quad(m, 'f', -21.5, -7.4, -4.4, 1, 2.4, 'HOUSEWIN', par=housewin(3, 1.4, 2), d=.03, local=True); m.poly([(-20, .045, -14), (-20, .045, 22), (-19.85, .045, 22), (-19.85, .045, -14)], 'METAL', YEL); m.poly([(19.85, .045, -14), (19.85, .045, 22), (20, .045, 22), (20, .045, -14)], 'METAL', YEL)
    if lod == 0:
        R = random.Random(4); [m.cyl((x, .03, z), (x, .92, z), .29, .29, 12, 'METAL', R.choice((BLUE, RED, (.1, .3, .16), GREY))) for x, z in ((27.5, -12), (28.2, -12.1), (27.8, -11.4), (28.4, -10.8), (27.3, -10.9), (-28.3, 5), (-27.7, 5.3))]
        stairs(m, (24, .03, -20), (24, 4.2, -23.6), 1.2, 0, 'METAL', YEL); bx(m, 23.3, 24.7, 4.0, 4.2, -24.6, -23.6, 'METAL', YEL)
    return m
model('lmhangar', hangar, 'landmark', 31.5, 26.4, 19.8, far=FAR, centre=True, boxes=[(-29.2, 0, .8, 25.2, -2.5, 13), (29.4, -10, .6, 15.5, -2.5, 13), (29.4, 17.7, .6, 7.5, -2.5, 13), (0, -24.8, 30, .5, -2.5, 13), (-28.9, 25.5, 2.6, .9, 0, 13), (28.9, 25.5, 2.6, .9, 0, 13), (-5, -23, 3, 1.6, 0, 3.2), (-28.3, -8, .8, 10, 0, 2.4), (27.8, -19, 1.3, 3.6, 0, 2)], lights=[(0, 13, 14, 60, 54, 44, 42, 1.5), (0, 13, -10, 60, 54, 44, 42, 1.5)], tags='airport,hangar,drive,lit')
def jetbridge(lod):
    m = M(); c1 = (.74, .76, .78)
    rev(m, [(1.0, -2.5), (.9, 3.6), (2.6, 4.0), (2.6, 7.0), (2.2, 7.4), (0, 7.5)], (20, 10, 6)[lod], (0, 0, -10.5), col=c1)
    def tun(z0, y0, z1, y1, w, h, col):
        for s in (-1, 1): p = [V(s * w, y0, z0), V(s * w, y1, z1), V(s * w, y1 + h, z1), V(s * w, y0 + h, z0)]; m.poly(p[::-1] if s > 0 else p, 'SIDING', col, 4, [(z0, 0), (z1, 0), (z1, h), (z0, h)][::-1 if s > 0 else 1])
        m.poly([(-w, y0 + h, z0), (-w, y1 + h, z1), (w, y1 + h, z1), (w, y0 + h, z0)], 'METAL', col); m.poly([(w, y0, z0), (w, y1, z1), (-w, y1, z1), (-w, y0, z0)], 'METAL', GREY); m.poly([(-w, y1, z1), (w, y1, z1), (w, y1 + h, z1), (-w, y1 + h, z1)], 'METAL', col); m.poly([(w, y0, z0), (-w, y0, z0), (-w, y0 + h, z0), (w, y0 + h, z0)], 'METAL', col)
        for s in (-1, 1):
            k = int((z1 - z0) / 2.6)
            for i in range(k if lod < 2 else 0): a, b = z0 + .9 + i * 2.6, z0 + 2.3 + i * 2.6; Y = lambda z: y0 + (y1 - y0) * (z - z0) / (z1 - z0); q = [(s * (w + .02), Y(a) + 1.1, a), (s * (w + .02), Y(b) + 1.1, b), (s * (w + .02), Y(b) + 2.0, b), (s * (w + .02), Y(a) + 2.0, a)]; m.poly(q[::-1] if s > 0 else q, 'EMISSIVE' if (i + (s > 0)) % 3 else 'GLASS', (.8, .72, .55), 9)
    tun(-9, 4.0, 2.5, 3.6, 1.45, 2.75, c1); tun(-4, 3.72, 8.6, 3.3, 1.65, 3.05, (.82, .83, .84))
    bx(m, -1.9, 2.3, 3.0, 6.5, 8.4, 11.4, 'METAL', (.82, .83, .84)); quad(m, 'l', -1.9, 8.8, 11, 4.3, 5.9, 'GLASS', d=.02); quad(m, 'f', 11.4, -1.6, -.2, 4.2, 5.8, 'GLASS', d=.02)
    if lod < 2:
        for k in range((6, 2)[lod]): r = 1.55 + (k % 2) * .1; w = .7 / (6, 2)[lod]; bx(m, 2.3 + k * w, 2.3 + (k + 1) * w, 3.1 - (k % 2) * .06, 6.2 + (k % 2) * .08, 8.7 - (k % 2) * .06, 11.1 + (k % 2) * .06, 'RUBBER', (1, 1, 1), 1)
        text(m, '14', 'f', 11.4, 1.1, 4.5, 1.1, lod, 'METAL', (.9, .45, .08), 0, .01, .03)
    for s in (-1, 1): bx(m, s * 1.95 - .16, s * 1.95 + .16, .9, 3.6, 4.6, 5.0, 'METAL', YEL); wheel(m, s * .95, .55, 4.8, .55, .4, lod)
    bx(m, -1.9, 1.9, .7, 1.0, 4.5, 5.1, 'METAL', YEL)
    if lod < 2: stairs(m, (-2.4, 0, 3.4), (-2.4, 3.5, 8.6), .9, lod, 'METAL', STEEL); bx(m, -2.9, -1.65, 3.3, 3.45, 8.6, 9.6, 'METAL', STEEL)
    m.box((0, 7.7, -10.5), (.12, .2, .12), 'EMISSIVE', (1, .5, .05), 90)
    return m
model('lmjetbridge', jetbridge, 'landmark', 3.0, 13.1, 7.9, far=MIDFAR, centre=True, boxes=[(0, -10.5, 1, 1, -2.5, 7.4), (0, 4.8, 2.1, .7, 0, 4)], lights=[(0, 6.8, 11.8, 12, 11, 9, 12, .4)], tags='airport,gate')
def gear(m, x, y, z, r, lod, pair=.35, two=0): # undercarriage leg with wheels
    m.cyl((x, r, z), (x, y, z), .11, .15, (8, 5, 3)[lod], 'METAL', STEEL, 0, False)
    for dz in ((-two, two) if two else (0,)): [wheel(m, x + s * pair, r, z + dz, r, r * .62, lod) for s in (-1, 1)]
    if two: bar(m, (x, r, z - two), (x, r, z + two), .1, lod)
def body(m, st, n, col): loft(m, [[V(rx * math.cos(T * i / n), yc + ry * math.sin(T * i / n), z) for i in range(n)] for z, rx, ry, yc in st], 'METAL', col, 0, True)
def nacelle(m, x, y, z, r, L, lod, col, fan=True): # jet engine, intake at z
    n = (24, 12, 6)[lod]; rev(m, [(r * .55, -L), (r * .8, -L * .72), (r * 1.0, -L * .4), (r * 1.02, -.25), (r * .95, 0), (r * .84, -.12), (r * .8, -.55)][:: 1] if lod < 2 else [(r * .6, -L), (r, -L * .5), (r * .95, 0)], n, (x, y, z), 'z', col=col)
    m.cyl((x, y, z - .6), (x, y, z - .5), r * .82, r * .82, n, 'METAL', (.05, .05, .055)); m.cyl((x, y, z - L + .05), (x, y, z - L - (.7 if lod < 2 else 0)), r * .5, r * .12, max(6, n // 2), 'METAL', (.22, .2, .19)); m.poly([(x + r * .55 * math.cos(T * k / n), y + r * .55 * math.sin(T * k / n), z - L) for k in range(n)][::-1], 'METAL', DARK)
    if lod == 0: m.cyl((x, y, z - .5), (x, y, z - .1), r * .24, .02, 10, 'METAL', GREY); [beam(m, (x + math.cos(a) * r * .2, y + math.sin(a) * r * .2, z - .44), (x + math.cos(a) * r * .8, y + math.sin(a) * r * .8, z - .44), .16, .03, 'METAL', (.35, .36, .38), up=(math.sin(a) * .5, -math.cos(a) * .5, .8), caps=False) for a in [T * k / 18 for k in range(18)]]
OR = (.90, .30, .06)
def jet(lod):
    m = M(); n = (28, 14, 8)[lod]; yc = 3.7; st = [(-19.8, .16, .2, 5.0), (-18.6, .5, .62, 4.85), (-15.5, 1.1, 1.3, 4.4), (-11.5, 1.72, 1.8, 3.98), (-7.5, 1.98, 2.02, 3.72), (0, 1.98, 2.02, 3.7), (13.6, 1.98, 2.02, 3.7), (16, 1.82, 1.86, 3.6), (17.8, 1.4, 1.42, 3.45), (19.0, .85, .86, 3.3), (19.6, .4, .4, 3.22), (19.8, .06, .06, 3.2)]
    st = st if lod < 2 else [st[k] for k in (0, 2, 4, 6, 8, 11)]; body(m, st, n, WHITE)
    for s in (-1, 1):
        d = (s, 0, 0); foil(m, [(s * 1.2, 2.55, 6.2, 8.2, .95), (s * 6.4, 2.95, 2.0, 4.6, .55), (s * 16.6, 3.75, -4.4, 1.7, .22), (s * 17.3, 4.0, -4.95, 1.45, .16), (s * 17.8, 5.6, -6.3, .7, .08)] if lod < 2 else [(s * 1.2, 2.55, 6.2, 8.2, .95), (s * 6.4, 2.95, 2.0, 4.6, .55), (s * 17.2, 3.9, -4.7, 1.6, .2), (s * 17.8, 5.6, -6.3, .7, .08)], d, lod, col=(.74, .76, .78))
        foil(m, [(s * .5, 4.9, -14.9, 3.4, .35), (s * 6.4, 5.5, -18.1, 1.4, .14)], d, lod, col=(.74, .76, .78)); nacelle(m, s * 5.7, 1.75, 5.9, 1.05, 4.2, lod, WHITE); beam(m, (s * 5.7, 2.75, 5.0), (s * 5.7, 2.75, 1.0), .28, .7, 'METAL', (.74, .76, .78))
        gear(m, s * 3.3, 2.6, -1.2, .55, lod, .42); m.box((s * 17.62, 4.4, -4.9), (.08, .08, .16), 'EMISSIVE', (1, .05, .03) if s > 0 else (.05, 1, .2), 60)
        # windows with a few blinds down, doors and cheat line
        if lod < 2:
            hull = lambda z, a, o=.012: (s * (1.98 + o) * math.cos(a), yc + (2.02 + o) * math.sin(a), z)
            def patch(z0, z1, a0, a1, mat, col=(1, 1, 1), par=0, o=.015): q = [hull(z0, a0, o), hull(z1, a0, o), hull(z1, a1, o), hull(z0, a1, o)]; m.poly(q[::-1] if s > 0 else q, mat, col, par)
            if lod == 0:
                R = random.Random(5 + s)
                for k in range(44):
                    z = 12.4 - k * .53; lit = R.random(); abs(z - 1.4) > .5 and patch(z, z + .26, .30, .47, 'EMISSIVE' if lit < .6 else 'METAL' if lit > .85 else 'GLASS', (.95, .85, .62) if lit < .6 else (.7, .71, .72), 8 if lit < .6 else 0)
                for z in (13.0, 1.2, -11.0): r = .92 if z < -10 else 1; [bar(m, V(*hull(a, b, .0)) * 1, V(*hull(c, e, .0)) * 1, .02, 0, 'METAL', GREY) for a, b, c, e in ((z, -.25, z, .62), (z + .9, -.25, z + .9, .62), (z, .62, z + .9, .62))] if z > -10 else None
            else: patch(-10.6, 12.6, .34, .44, 'GLASS')
            patch(-7.5, 13.6, -.26, -.17, 'METAL', OR); at = 11.9 if s > 0 else 5.6
            for ch in 'KAZE': # airline name above the windows, written along the curved hull
                for line in LET[ch]:
                    for p, q in zip(line, line[1:]):
                        p, q = V(p[0], p[1], 0) * .165, V(q[0], q[1], 0) * .165; u = (q - p).normalized() * .085; w = V(-u.y, u.x, 0); c = [hull(at - s * e.x * 1.5, .55 + e.y / 2.05, .02) for e in (p - u - w, q + u - w, q + u + w, p - u + w)]; m.poly(c, 'METAL', BLUE)
                at -= s * 1.6
    foil(m, [(0, 5.2, -11.5, 6.8, .42), (0, 7.0, -13.6, 4.9, .36), (0, 11.9, -17.2, 2.3, .2)], (0, 1, 0), lod, col=OR); foil(m, [(0, 7.9, -14.25, 1.4, .37), (0, 9.4, -15.4, 1.2, .33)], (0, 1, 0), lod, col=(.98, .9, .75)) if lod < 2 else None
    for s in (-1, 1): # flight deck glass
        q = [(s * .06, 4.55, 18.25), (s * .82, 4.42, 17.95), (s * .74, 4.95, 17.2), (s * .06, 5.12, 17.35)]; q2 = [(s * .92, 4.38, 17.85), (s * 1.42, 4.28, 16.85), (s * 1.2, 4.86, 16.55), (s * .82, 4.93, 17.1)]
        for p in (q, q2) if lod < 2 else (q,): m.poly(p if s > 0 else p[::-1], 'GLASS')
    gear(m, 0, 2.2, 14.3, .4, lod, .24); m.box((0, 5.78, 1), (.1, .08, .14), 'EMISSIVE', (1, .06, .03), 80)
    return m
model('lmjet', jet, 'landmark', 18, 20, 12, far=FAR, centre=True, boxes=[(0, 14.3, .6, .6, 0, 5), (0, -1.2, 3.9, .8, 0, 5), (5.7, 3.9, 1.1, 2.4, .6, 4), (-5.7, 3.9, 1.1, 2.4, .6, 4), (0, -15, 1, 4, 3, 12)], tags='airport,plane')
def prop_(m, x, y, z, r, k, lod, col=DARK, spin=.3): # propeller standing still
    m.cyl((x, y, z - .1), (x, y, z + r * .28), r * .15, .02, (12, 8, 4)[lod], 'METAL', (.75, .76, .78))
    for i in range(k): a = spin + T * i / k; c, s = math.cos(a), math.sin(a); beam(m, (x + c * r * .1, y + s * r * .1, z + .05), (x + c * r, y + s * r, z + .05), r * .10, .03, 'METAL', col, up=(s * .5, -c * .5, .8)); lod == 0 and beam(m, (x + c * r * .93, y + s * r * .93, z + .05), (x + c * r * 1.003, y + s * r * 1.003, z + .05), r * .104, .036, 'METAL', YEL, up=(s * .5, -c * .5, .8))
def smallplane(lod):
    m = M(); n = (18, 10, 6)[lod]; st = [(-4.0, .06, .12, 1.62), (-2.4, .22, .30, 1.52), (-.6, .52, .60, 1.42), (.3, .58, .72, 1.40), (1.5, .56, .62, 1.30), (2.5, .46, .46, 1.22), (3.0, .3, .3, 1.2)]; body(m, st if lod < 2 else [st[k] for k in (0, 2, 4, 6)], n, WHITE)
    for s in (-1, 1):
        foil(m, [(s * .02, 2.18, 1.35, 1.65, .2), (s * 3, 2.24, 1.35, 1.6, .19), (s * 5.5, 2.34, 1.1, 1.1, .12)], (s, 0, 0), lod, col=WHITE); foil(m, [(s * .05, 1.68, -3.0, .95, .08), (s * 1.7, 1.68, -3.3, .6, .05)], (s, 0, 0), lod, col=WHITE); bar(m, (s * .5, 1.0, .75), (s * 2.9, 2.15, .75), .035, lod, 'METAL', WHITE)
        bar(m, (s * .4, .9, .1), (s * 1.12, .24, .0), .04, lod, 'METAL', WHITE); wheel(m, s * 1.16, .24, 0, .24, .16, lod)
        if lod < 2: q = [(s * .565, 1.52, 1.25), (s * .585, 1.52, -.35), (s * .47, 2.02, -.3), (s * .49, 2.08, .75)]; m.poly(q if s > 0 else q[::-1], 'GLASS'); q = [(s * .56, 1.22, 2.0), (s * .575, 1.22, -.6), (s * .578, 1.36, -.6), (s * .575, 1.36, 1.6)]; m.poly(q if s > 0 else q[::-1], 'METAL', (.04, .32, .42))
        m.box((s * 5.52, 2.34, .7), (.04, .04, .08), 'EMISSIVE', (1, .05, .03) if s > 0 else (.05, 1, .2), 40)
    m.poly([(-.5, 1.7, 1.52), (.5, 1.7, 1.52), (.42, 2.13, .95), (-.42, 2.13, .95)], 'GLASS'); bx(m, -.42, .42, 1.95, 2.12, -.5, .95, 'METAL', WHITE); m.poly([(.40, 1.98, -.50), (-.40, 1.98, -.50), (-.2, 1.72, -1.5), (.2, 1.72, -1.5)][::-1], 'GLASS') if lod < 2 else None
    foil(m, [(0, 1.7, -2.3, 1.6, .09), (0, 2.1, -3.0, 1.05, .08), (0, 2.95, -3.5, .7, .05)], (0, 1, 0), lod, col=(.04, .32, .42)); bar(m, (0, .9, 2.2), (0, .22, 2.4), .035, lod); wheel(m, 0, .2, 2.4, .2, .12, lod); prop_(m, 0, 1.2, 3.02, .95, 2, lod, spin=.6)
    return m
model('lmpropplane', smallplane, 'landmark', 5.6, 4.1, 3, far=SMALL, centre=True, boxes=[(0, -.4, .7, 3.6, 0, 2.3), (0, .5, 5.5, .8, 1.9, 2.4)], tags='airport,plane,small')
def cargo(lod):
    m = M(); n = (26, 12, 7)[lod]; C1 = (.40, .43, .44); st = [(-16.5, .5, .4, 6.0), (-13, 1.3, 1.1, 5.35), (-9, 2.0, 1.85, 4.35), (-5.5, 2.25, 2.3, 3.7), (7.5, 2.25, 2.3, 3.6), (10.5, 2.1, 2.1, 3.5), (13, 1.6, 1.6, 3.2), (14.6, .95, .95, 2.95), (15.4, .35, .35, 2.8), (15.5, .05, .05, 2.8)]; body(m, st if lod < 2 else [st[k] for k in (0, 2, 3, 4, 6, 9)], n, C1)
    for s in (-1, 1):
        foil(m, [(s * .3, 5.95, 3.4, 4.4, .72), (s * 9, 5.85, 3.0, 3.6, .55), (s * 19, 5.6, 1.6, 1.9, .22)], (s, 0, 0), lod, col=C1); foil(m, [(s * .1, 12.0, -14.5, 3.2, .3), (s * 6.6, 12.1, -15.6, 1.6, .16)], (s, 0, 0), lod, col=C1)
        for x in (5.2, 10.4): rev(m, [(.35, -3.4), (.62, -2.2), (.72, 0), (.66, 1.8), (.42, 2.3), (0, 2.35)] if lod < 2 else [(.35, -3.4), (.7, 0), (.42, 2.3), (0, 2.35)], (14, 8, 6)[lod], (s * x, 5.4, 3.2), 'z', col=C1); prop_(m, s * x, 5.4, 5.6, 2.0, 6 if lod < 2 else 2, lod, spin=x * .3)
        foil(m, [(s * 2.0, 2.0, 1.8, 7.0, 1.3), (s * 2.9, 1.9, 1.2, 5.6, .9)], (s, 0, 0), lod, col=C1); [wheel(m, s * 2.35, .62, z, .62, .5, lod) for z in (-.2, -1.8)]; bar(m, (s * 2.35, .6, -.2), (s * 2.35, 1.7, -.2), .12, lod); bar(m, (s * 2.35, .6, -1.8), (s * 2.35, 1.7, -1.8), .12, lod)
        for q in ([(s * .05, 4.35, 13.75), (s * .8, 4.22, 13.5), (s * .74, 4.95, 12.6), (s * .05, 5.12, 12.75)], [(s * .92, 4.18, 13.35), (s * 1.5, 4.05, 12.3), (s * 1.24, 4.82, 11.95), (s * .86, 4.92, 12.45)]): lod < 2 and m.poly(q if s > 0 else q[::-1], 'GLASS')
        if lod == 0: [m.poly([(s * 2.262, 3.95 + .16 * math.sin(T * k / 8), z + .16 * math.cos(T * k / 8)) for k in range(8)][::-1 if s > 0 else 1], 'GLASS') for z in (6, 3.4, .8, -1.8, -4.4)]
        m.box((s * 19.02, 5.6, .8), (.06, .06, .14), 'EMISSIVE', (1, .05, .03) if s > 0 else (.05, 1, .2), 60)
    foil(m, [(0, 5.6, -9.0, 6.8, .5), (0, 12.05, -13.8, 3.6, .34)], (0, 1, 0), lod, col=C1); foil(m, [(0, 9.3, -11.72, 4.7, .45), (0, 10.4, -12.55, 4.1, .43)], (0, 1, 0), lod, col=(.75, .52, .1)) if lod < 2 else None
    if lod < 2: m.poly([(-1.35, .12, -13.4), (1.35, .12, -13.4), (1.35, 1.75, -8.4), (-1.35, 1.75, -8.4)][::1], 'METAL', (.25, .26, .27)); bx(m, -1.4, 1.4, 1.62, 1.8, -8.6, -8.2, 'METAL', C1); m.poly([(-1.35, 0.0, -13.4), (-1.35, 1.6, -8.4), (1.35, 1.6, -8.4), (1.35, 0.0, -13.4)], 'METAL', C1); [bx(m, s - .9, s + .9, 0, 1.5, -16.9, -15.2, 'SIDING', (.52, .38, .22), 2) for s in (-1.1, 1.1)]
    gear(m, 0, 1.6, 11, .5, lod, .28)
    return m
model('lmcargoplane', cargo, 'landmark', 19.1, 17, 12.3, far=FAR, centre=True, boxes=[(0, 11, .6, .6, 0, 3), (0, -1, 3, 2.6, 0, 4), (0, -11, 1.4, 2.6, 0, 1.6), (0, -16, 2, .9, 0, 1.5), (0, 2, 2.3, 12, 1.4, 6)], tags='airport,plane')
def fueltanks(lod):
    m = M(); n = (32, 16, 8)[lod]
    for x0, x1, z0, z1 in ((-27, 27, 11.6, 12), (-27, 27, -12, -11.6), (-27, -26.6, -11.6, 11.6), (26.6, 27, -11.6, 11.6)): bx(m, x0, x1, -2.5, 1.3, z0, z1)
    bx(m, -26.6, 26.6, -.5, .06, -11.6, 11.6, 'CONCRETE', (.55, .54, .52), skip='dlrfb')
    for x, h in ((-17.5, 11), (0, 11), (17.5, 9)):
        r = 7.3; rev(m, [(r, 0), (r, h), (r + .12, h), (r + .12, h + .25), (r - .2, h + .25), (0, h + 1.3)] if lod < 2 else [(r, 0), (r, h + .2), (0, h + 1.3)], n, (x, 0, -1), col=(.86, .87, .86))
        if lod < 2: [rev(m, [(r, y - .09), (r + .1, y - .09), (r + .1, y + .09), (r, y + .09)], n, (x, 0, -1), col=(.8, .81, .8), smooth=False) for y in (h * .35, h * .7)]
        if lod == 0: # winding stair and rail round the roof
            k = 40; Q = [(x + (r + .5) * math.cos(.4 + 2.2 * i / k), .3 + (h - .1) * i / k, -1 + (r + .5) * math.sin(.4 + 2.2 * i / k)) for i in range(k + 1)]; [m.box((p[0], p[1], p[2]), (.42, .025, .16), 'METAL', YEL, 0, -(.4 + 2.2 * i / k)) for i, p in enumerate(Q)]; out = [(x + (p[0] - x) * 1.055, p[1], -1 + (p[2] + 1) * 1.055) for p in Q]; rail(m, out[::4], 1.0, 0, 3, col=YEL, n=2); rail(m, [(x + (r - .1) * math.cos(T * i / 24), h + .25, -1 + (r - .1) * math.sin(T * i / 24)) for i in range(25)], 1.0, 0, 4, n=2, col=YEL)
        m.cyl((x, .7, 6), (x, .7, 9.4), .22, .22, (10, 6, 3)[lod], 'METAL', (.72, .73, .7), caps=False)
        if lod < 2: m.cyl((x, .7, 7.6), (x, 1.5, 7.6), .05, .05, 5, 'METAL', RED); lod == 0 and m.cyl((x, 1.5, 7.6), (x, 1.56, 7.6), .35, .35, 12, 'METAL', RED)
    m.cyl((-26, .7, 9.4), (26, .7, 9.4), .26, .26, (10, 6, 4)[lod], 'METAL', (.72, .73, .7)); m.cyl((-26, .7, 10.2), (26, .7, 10.2), .16, .16, (8, 5, 3)[lod], 'METAL', (.75, .55, .1)); [bx(m, x - .1, x + .1, 0, .5, 9.1, 10.4, 'CONCRETE') for x in range(-24, 25, 6) if lod == 0]
    for x in (-25.8, 25.8): lampost(m, x, 10.8, 8, lod, -1.57)
    if lod < 2: text(m, 'JET FUEL', 'f', 12, 0, .25, .8, lod, 'METAL', RED, 0, .005, .02)
    return m
model('lmfueltanks', fueltanks, 'landmark', 27, 12, 12.4, far=MIDFAR, centre=True, boxes=[(0, 0, 27, 12, -2.5, 1.3), (-17.5, -1, 7, 7, 0, 11), (0, -1, 7, 7, 0, 11), (17.5, -1, 7, 7, 0, 9)], lights=[(-25.8, 7.8, 9, 18, 13, 7, 18, .4), (25.8, 7.8, 9, 18, 13, 7, 18, .4)], tags='airport,industry,tank')
def approach(lod): # one mast of the approach line: stands in a row in front of a runway, lamps look towards +z
    m = M(); lattice(m, lambda y: .42 - .012 * y, [7 * k / (7, 4, 2)[lod] for k in range((7, 4, 2)[lod] + 1)], .035, .02, lod, col=(.9, .32, .04)); bx(m, -.5, .5, -1, .15, -.5, .5); beam(m, (-3, 7.05, 0), (3, 7.05, 0), .12, .12, 'METAL', (.9, .32, .04))
    for x in (-2.8, -1.4, 0, 1.4, 2.8): m.cyl((x, 7.3, -.12), (x, 7.3, .1), .1, .17, (10, 6, 4)[lod], 'METAL', DARK, caps=lod < 2); m.cyl((x, 7.3, .08), (x, 7.3, .12), .15, .15, (10, 6, 4)[lod], 'EMISSIVE', (1, .95, .85), 120); bar(m, (x, 7.1, 0), (x, 7.25, 0), .02, lod)
    return m
model('lmapproach', approach, 'landmark', 3, .5, 7.5, far=(60, 400, 6000), centre=True, boxes=[(0, 0, .45, .45, 0, 7)], lights=[(0, 7.3, .5, 30, 28, 24, 28, .5, .3, 0, -.35, .94)], tags='airport,runway,lit', breaks=14)
def windsock(lod):
    m = M(); m.cyl((0, -.6, 0), (0, 6.2, 0), .08, .05, (8, 5, 3)[lod], 'METAL', WHITE); n = (14, 8, 5)[lod]; c = lambda t: V(.1 + 3.3 * t, 6.1 - .9 * t * t, .25 * math.sin(t * 5) * t); rr = lambda t: .42 - .24 * t; N = 5; rd = 2 if lod == 0 else 1
    ring = lambda t, k: [c(t) + V(0, math.cos(T * i / n), math.sin(T * i / n)) * (rr(t) - k) for i in range(n)]
    for k in range(N):
        cl = (.92, .20, .03) if k % 2 == 0 else (.9, .9, .88); ts = [(k + j / rd) / N for j in range(rd + 1)]; loft(m, [ring(t, 0) for t in ts], 'METAL', cl, ends=(False, False)); loft(m, [ring(t, .02) for t in ts][::-1] if 0 else [ring(t, .02)[::-1] for t in ts], 'METAL', tuple(q * .7 for q in cl), ends=(False, False))
    lod < 2 and m.tube([V(.1, 6.1 + .43 * math.cos(T * i / 12), .43 * math.sin(T * i / 12)) for i in range(13)], .02, 4, 'METAL', DARK); m.box((0, 6.35, 0), (.09, .09, .09), 'EMISSIVE', (1, .08, .04), 80); bx(m, -.35, .35, -.6, .1, -.35, .35)
    return m
model('lmwindsock', windsock, 'landmark', 3.4, .5, 6.5, far=SMALL, centre=True, boxes=[(0, 0, .15, .15, 0, 6)], tags='airport,small', breaks=8)
def carbody(m, w, prof, col, lod, wheels=(), wr=.4, mat='METAL', glass=(), z0=0): # simple lorry or tug: side outline (z, y) swept across
    extr(m, prof, -w, w, mat, col)
    for g in glass: [m.poly([(s * (w + .015), y, z) for z, y in g][:: s if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(g, g[1:] + g[:1])) < 0 else -s], 'GLASS') for s in (-1, 1)]
    for z in wheels: [wheel(m, s * (w - .1), wr, z, wr, .28, lod) for s in (-1, 1)]
def lamps(m, w, y, zf, zr): [(m.box((s * w, y, zf), (.13, .08, .03), 'LAMP'), m.box((s * w, y, zr), (.1, .07, .03), 'LAMP', (1, .04, .02), 1)) for s in (-1, 1)]
def tug(lod): # luggage tractor with three dollies
    m = M(); R = random.Random(2); carbody(m, .75, [(5.9, .35), (5.9, .95), (5.0, 1.02), (4.7, .95), (3.7, .95), (3.7, .35)], (.86, .87, .88), lod, (5.4, 4.1), .33); lamps(m, .5, .75, 5.92, 3.68); bx(m, -.6, .6, 1.0, 1.35, 3.75, 4.1, 'METAL', DARK); [bar(m, (s * .66, .95, z), (s * .66, 1.95, z), .03, lod, 'METAL', DARK) for s in (-1, 1) for z in (3.8, 5.0)]; bx(m, -.75, .75, 1.93, 2.0, 3.6, 5.15, 'METAL', WHITE); m.box((0, 2.08, 4.4), (.07, .08, .07), 'EMISSIVE', (1, .5, .05), 80)
    for k in range(3):
        z = 1.7 - k * 3.1; bar(m, (0, .45, z + 1.25), (0, .45, z + 1.95), .04, lod, 'METAL', DARK); bx(m, -.75, .75, .42, .52, z - 1.2, z + 1.2, 'METAL', (.30, .32, .34)); [wheel(m, s * .6, .21, z + d, .21, .14, lod) for s in (-1, 1) for d in (-.8, .8)]; bx(m, -.75, .75, .52, 1.5, z - 1.22, z - 1.16, 'METAL', (.30, .32, .34)); bx(m, -.75, .75, .52, 1.5, z + 1.16, z + 1.22, 'METAL', (.30, .32, .34))
        if lod == 2: bx(m, -.65, .65, .52, 1.2, z - 1.1, z + 1.1, 'METAL', (.16, .17, .2)); continue
        for a in range(4):
            for b in range(2):
                for c in range(2): (k < 2 or R.random() < .5) and R.random() < .9 and m.box((-.37 + b * .74 + R.uniform(-.03, .03), .70 + c * .36, z - .84 + a * .56), (.30, .17, .22), 'METAL', R.choice(((.05, .06, .08), (.35, .05, .06), (.08, .14, .30), (.42, .40, .36), (.10, .22, .18), (.55, .35, .12))), 0, R.uniform(-.1, .1))
    return m
model('lmtug', tug, 'landmark', .9, 6, 2.2, far=SMALL, centre=True, bevel=.02, boxes=[(0, 0, .8, 5.9, 0, 1.6)], tags='airport,service,small')
def stairtruck(lod):
    m = M(); carbody(m, 1.0, [(3.6, .45), (3.6, 1.2), (3.3, 2.15), (2.1, 2.2), (2.1, .95), (-3.2, .95), (-3.2, .45)], WHITE, lod, (2.7, -2.1), .42, glass=[[(3.35, 1.3), (3.12, 2.0), (2.3, 2.0), (2.3, 1.3)]]); m.poly([(-.9, 1.28, 3.60), (.9, 1.28, 3.60), (.85, 2.02, 3.36), (-.85, 2.02, 3.36)], 'GLASS'); lamps(m, .75, .85, 3.62, -3.22)
    stairs(m, (0, .55, -3.6), (0, 3.6, 2.3), 1.5, lod, 'METAL', (.75, .76, .78)); bx(m, -.9, .9, 3.45, 3.6, 2.3, 4.2, 'METAL', (.75, .76, .78)); rail(m, [(-.86, 3.6, 2.4), (-.86, 3.6, 4.15)], 1.1, lod, 1); rail(m, [(.86, 3.6, 2.4), (.86, 3.6, 4.15)], 1.1, lod, 1); [bar(m, (s * .7, .95, .6), (s * .7, 2.6, .8), .07, lod, 'METAL', OR) for s in (-1, 1)]; [bar(m, (s * .7, 2.2, 2.2), (s * .7, 3.5, 3.6), .07, lod, 'METAL', OR) for s in (-1, 1)]; bx(m, -1.02, 1.02, .95, 1.1, -3.2, 2.1, 'METAL', OR, skip='d')
    return m
model('lmstairtruck', stairtruck, 'landmark', 1.1, 4.2, 4.7, far=SMALL, centre=True, boxes=[(0, .2, 1.05, 3.6, 0, 3)], tags='airport,service,small')
def fueltruck(lod):
    m = M(); carbody(m, 1.15, [(5.2, .5), (5.25, 1.3), (5.0, 2.4), (4.75, 2.55), (3.2, 2.55), (3.2, 1.1), (3.2, .5)], WHITE, lod, (), .5, glass=[[(4.98, 1.5), (4.82, 2.3), (3.6, 2.3), (3.6, 1.5)]]); m.poly([(-1.0, 1.42, 5.24), (1.0, 1.42, 5.24), (.95, 2.33, 5.04), (-.95, 2.33, 5.04)], 'GLASS'); bx(m, -.45, .45, .7, 1.05, -5, 3.2, 'METAL', DARK); [wheel(m, s * .98, .5, z, .5, .32, lod) for s in (-1, 1) for z in (4.2, -2.6, -3.8)]; lamps(m, .85, .85, 5.24, -5.02)
    n = (20, 12, 8)[lod]; E = lambda z, k: [V(1.2 * k * math.cos(T * i / n), 2.05 + .95 * k * math.sin(T * i / n), z) for i in range(n)]; loft(m, [E(-5.0, .8), E(-4.85, 1), E(2.85, 1), E(3.0, .8)] if lod < 2 else [E(-5, .95), E(3, .95)], 'METAL', (.80, .82, .84)); bx(m, -1.215, 1.215, 1.95, 2.15, -4.6, 2.6, 'METAL', OR, skip='ud') if lod < 2 else None; bx(m, -.4, .4, 2.97, 3.1, -4.2, 2.2, 'METAL', GREY); m.box((0, 2.65, 4.0), (.25, .08, .1), 'EMISSIVE', (1, .5, .05), 70); bx(m, -1.18, 1.18, .6, 1.2, -.6, 1.6, 'METAL', (.6, .62, .64))
    return m
model('lmfueltruck', fueltruck, 'landmark', 1.3, 5.3, 3.1, far=SMALL, centre=True, bevel=.03, boxes=[(0, 0, 1.2, 5.2, 0, 3)], tags='airport,service,small')
# ------------------------------------------------------------ abandoned factory
RU = (.80, .74, .70); BRK = (.62, .36, .27); GRIME = (.62, .60, .56)
def factory(lod):
    m = M(); R = random.Random(21); X, Z, H = 35, 17.5, 8.6; tooth = 10; top = 12.6; q = lod; brick = ('SIDING', BRK, 5); plas = ('CONCRETE', (.60, .60, .57), 0)
    # long walls: brick to the sills, big steel windows with missing panes, a broken hole; the front one has a side gate
    for side, z in (('f', Z), ('b', -Z)):
        H_ = []
        for k in range(7):
            a = -30 + k * 10
            if side == 'f' and k == 4: H_.append((a - 3.2, a + 3.2, 0, 5.2)); continue
            H_.append((a - 3.9, a + 3.9, 2.2, 7.4))
        if side == 'b': H_.append((-26.0, -22.6, 0, 2.2))
        holes(m, side, z, -X, X, 0, H, H_, .45, *brick, plas, lod)
        for k in range(8): bx(m, -35.2 + k * 10 + .0 - (.35 if k else -.25), -35.2 + k * 10 + (.85 if k < 7 else .15), -2.5, H + .25, *sorted((z - (.0 if side == 'f' else .28), z + (.28 if side == 'f' else .0))), 'CONCRETE', GRIME, skip='db' if lod == 2 and side == 'f' else 'df' if lod == 2 else '')
        for k in range(7):
            a = -30 + k * 10
            if side == 'f' and k == 4: continue
            nx, ny = (10, 7) if lod == 0 else (5, 3); w, h = 7.8 / nx, 5.2 / ny; zz = P3(side, z, 0, 0, -.2)[2]
            if lod < 2:
                for i in range(nx + 1): x = a - 3.9 + i * w; bar(m, (x, 2.2, zz), (x, 7.4, zz), .028 if i % 2 else .05, lod, 'RUST', RU)
                for j in range(ny + 1): y = 2.2 + j * h; bar(m, (a - 3.9, y, zz), (a + 3.9, y, zz), .028, lod, 'RUST', RU)
            for i in range(nx if lod < 2 else 1):
                for j in range(ny if lod < 2 else 1):
                    if lod == 2: quad(m, side, z, a - 3.9, a + 3.9, 2.2, 7.4, 'GLASS', d=-.2); continue
                    if R.random() < .40: continue
                    x, y = a - 3.9 + i * w, 2.2 + j * h
                    if lod == 0 and R.random() < .22: c = R.randrange(4); p = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]; p = [e for t, e in enumerate(p) if t != c]; s = [(e[0], e[1], zz + .012) for e in p]; b = [(e[0], e[1], zz - .012) for e in p][::-1]; m.poly(s, 'GLASS'); m.poly(b, 'GLASS'); continue
                    mt = ('GLASS', (1, 1, 1)) if R.random() < .85 else ('SIDING', (.5, .42, .32)); quad(m, 'f', zz + .012, x, x + w, y, y + h, *mt); quad(m, 'b', zz - .012, x, x + w, y, y + h, *mt)
    for s, side in ((-1, 'l'), (1, 'r')): # end walls with the drive-through gates, saw-tooth ends above
        holes(m, side, s * X, -Z, Z, 0, H, [(-4, 4, 0, 5.8), (-13.5, -8, 2.4, 6.8), (8, 13.5, 2.4, 6.8)], .45, *brick, plas, lod)
        for a in (-13.5, 8):
            for i in range(8 if lod == 0 else 4): x = P3(side, s * X, 0, 0, -.2)[0]; w = 5.5 / (7 if lod == 0 else 3); lod < 2 and bar(m, (x, 2.4, a + i * w), (x, 6.8, a + i * w), .035, lod, 'RUST', RU)
            for j in range(5 if lod == 0 else 3): lod < 2 and bar(m, (x, 2.4 + j * 1.1, a), (x, 2.4 + j * 1.1, a + 5.5), .03, lod, 'RUST', RU)
        beam(m, (s * (X + .22), 6.0, -5.4), (s * (X + .22), 6.0, 9.6), .4, .42, 'RUST', RU); g = s * (X + .36) # lintel and the sliding gate rusted open
        bx(m, *sorted((g - .06, g + .06)), .06, 5.85, 4.4, 9.2, 'RUST', RU, 1); lod < 2 and [bx(m, *sorted((g + s * .06, g + s * .13)), .3, 5.6, a - .08, a + .08, 'RUST', RU) for a in (4.7, 6.8, 8.9)]
    bx(m, -X, X, -2.5, .03, -Z, Z, 'CONCRETE', (.46, .45, .42)); [bx(m, *e, 'CONCRETE', (.40, .39, .37), skip='d') for e in ((X, X + 5, -.4, .035, -5, 5), (-X - 5, -X, -.4, .035, -5, 5), (6.4, 13.6, -.4, .035, Z, Z + 4))] if 0 else None
    # saw-tooth roof: each tooth rises towards +x and ends in an upright glazed face; some sheets are gone
    n = (10, 5, 1)[lod]
    for k in range(7):
        x0, x1 = -X + k * tooth, -X + (k + 1) * tooth; Lr = math.hypot(tooth, top - H)
        for i in range(n):
            z0, z1 = -Z - .3 + (2 * Z + .6) * i / n, -Z - .3 + (2 * Z + .6) * (i + 1) / n; gone = lod < 2 and (k, i * 10 // n) in ((1, 4), (1, 6), (3, 2), (4, 8), (5, 4), (5, 0)); a = .55 if gone and lod == 0 else 0
            if gone and lod == 1: a = .5
            p, r = (x0, H), (x1, top); mid = (x0 + (x1 - x0) * (1 - a), H + (top - H) * (1 - a)); u = Lr * (1 - a)
            for t in (0, 1): m.poly([(p[0], p[1] - .12 * t, z1), (mid[0], mid[1] - .12 * t, z1), (mid[0], mid[1] - .12 * t, z0), (p[0], p[1] - .12 * t, z0)][:: 1 if t == 0 else -1], 'RUST', RU if t == 0 else (.6, .55, .52), 1, [(-z1, 0), (-z1, u), (-z0, u), (-z0, 0)][:: 1 if t == 0 else -1])
            if a: m.poly([(mid[0], mid[1] - .12, z1), (mid[0], mid[1] - .12, z0), (mid[0], mid[1], z0), (mid[0], mid[1], z1)], 'RUST', RU)
        for i in range((20, 8, 0)[lod]): # upright glazing with holes
            w = 2 * Z / (20, 8, 1)[lod]; z = -Z + i * w; [R.random() < .62 and [quad(m, sd, x1 - .1 + d, z + .03, z + w - .03, y0, y1, 'GLASS') for sd, d in (('r', .012), ('l', -.012))] for y0, y1 in ((H + .7, H + 2.2), (H + 2.25, top - .25))]; bar(m, (x1 - .1, H + .5, z), (x1 - .1, top - .1, z), .04, lod, 'RUST', RU)
        if lod == 2: quad(m, 'r', x1 - .1, -Z, Z, H + .5, top - .1, 'GLASS'); quad(m, 'l', x1 - .12, -Z, Z, H + .5, top - .1, 'GLASS')
        beam(m, (x1 - .1, top - .1, -Z - .3), (x1 - .1, top - .1, Z + .3), .25, .25, 'RUST', RU, caps=lod < 2); lod < 2 and beam(m, (x1 - .15, H + .15, -Z), (x1 - .15, H + .15, Z), .35, .7, 'RUST', RU, caps=False)
        for s in (-1, 1): # ends of the teeth
            for t in (0, .3): p = [(x0, H, s * (Z - t)), (x1, H, s * (Z - t)), (x1, top - .06, s * (Z - t))]; m.poly(p if (s > 0) == (t == 0) else p[::-1], *(brick if t == 0 else plas), [(e[0], e[1]) for e in p][:: 1 if (s > 0) == (t == 0) else -1])
        if lod < 2 and k: # truss under each valley
            N = (10, 5)[lod]; [(bar(m, (x0, H + .5, -Z + i * 35 / N), (x0, H - 1.0, -Z + (i + .5) * 35 / N), .055, lod, 'RUST', RU), bar(m, (x0, H - 1.0, -Z + (i + .5) * 35 / N), (x0, H + .5, -Z + (i + 1) * 35 / N), .055, lod, 'RUST', RU)) for i in range(N)]; beam(m, (x0, H - 1.0, -Z + .4), (x0, H - 1.0, Z - .4), .22, .16, 'RUST', RU, caps=False)
            for s in (-1, 1): bx(m, x0 - .2, x0 + .2, .03, H, *sorted((s * (Z - .45), s * (Z - .95))), 'RUST', RU, skip='d')
    if lod < 2: # travelling crane on its rails, machines on both sides of a 9 m lane
        for s in (-1, 1): beam(m, (-X + .5, 6.9, s * (Z - 1.2)), (X - .5, 6.9, s * (Z - 1.2)), .35, .5, 'RUST', RU)
        for x in (-13.2, -11.6): beam(m, (x, 7.35, -Z + .9), (x, 7.35, Z - .9), .3, .7, 'METAL', (.55, .38, .08))
        bx(m, -13.5, -11.3, 7.75, 8.3, 3, 5, 'RUST', RU); bar(m, (-12.4, 4.6, 4), (-12.4, 7.8, 4), .02, lod, 'METAL', DARK); m.box((-12.4, 4.4, 4), (.18, .3, .12), 'METAL', YEL)
        for x, z, a, b, h in ((-22, -11, 4.6, 2.2, 3.4), (-8, -11.5, 3.4, 2.0, 2.6), (20, -11, 5, 2.4, 3.0), (-22, 11.5, 5, 2, 2.4), (-5, 11.5, 3.4, 2.2, 3.0), (24, 11.5, 3.6, 2.0, 2.2)):
            bx(m, x - a, x + a, .03, .5, z - b, z + b, 'CONCRETE', GRIME); bx(m, x - a * .8, x - a * .1, .5, h, z - b * .7, z + b * .7, 'RUST', RU); bx(m, x + a * .1, x + a * .55, .5, h * .62, z - b * .6, z + b * .6, 'METAL', (.20, .30, .27)); m.cyl((x - a * .1, h * .55, z), (x + a * .1, h * .55, z), .35, .35, (12, 6)[lod], 'RUST', RU); m.cyl((x + a * .75, .5, z), (x + a * .75, h * .9, z), b * .38, b * .38, (16, 8)[lod], 'RUST', RU)
            lod == 0 and [m.tube([(x + a * .75, h * .9, z), (x + a * .75, h * 1.25, z), (x - a * .4, h * 1.25, z), (x - a * .4, h, z)], .1, 8, 'RUST', RU), rail(m, [(x - a, .5, z + b), (x + a, .5, z + b)], 1, 0, 2, 'RUST', RU, n=2)]
        for s, y, r in ((-1, 5.4, .22), (-1, 4.8, .14), (1, 5.6, .18)): m.cyl((-X + .6, y, s * (Z - 1.35)), (X - .6, y, s * (Z - 1.35)), r, r, (8, 5)[lod], 'RUST', RU, caps=False)
    if lod == 0: # fallen roof sheets, bricks, a burning barrel, weeds in the cracks
        for x, z, a in ((-22, 5.6, .4), (-1, -6.2, 1.1), (17, 6.0, .2), (-19.5, -6.5, 2.0)): m.box((x, .10, z), (1.3, .02, .55), 'RUST', RU, 1, a)
        for k in range(90): c = R.choice(((-25, 6.4), (28, -7), (2, 7.5), (-24.5, -16))); s = R.uniform(.05, .16); m.box((c[0] + R.gauss(0, 1.3), .03 + s * .6, c[1] + R.gauss(0, .7)), (s * 1.6, s * .7, s), R.choice(('SIDING', 'CONCRETE')), R.choice((BRK, GRIME)), 6, R.uniform(0, 3))
        m.cyl((13.5, .03, -7), (13.5, .92, -7), .3, .3, 14, 'RUST', RU, caps=False); m.cyl((13.5, .80, -7), (13.5, .84, -7), .28, .28, 12, 'EMISSIVE', (1, .38, .06), 60)
    return m
model('lmfactory', factory, 'landmark', 35.6, 17.9, 12.7, far=FAR, centre=True, boxes=[(-13.5, 17.3, 21.7, .5, -2.5, 8.5), (24.2, 17.3, 11, .5, -2.5, 8.5), (0, -17.3, 35, .5, -2.5, 8.5), (-35, -10.7, .6, 6.7, -2.5, 8.5), (-35, 10.7, .6, 6.7, -2.5, 8.5), (35, -10.7, .6, 6.7, -2.5, 8.5), (35, 10.7, .6, 6.7, -2.5, 8.5), (-15.1, -11.2, 11.5, 2.3, 0, 3), (20, -11, 5, 2.4, 0, 3), (-14.2, 11.5, 12.8, 2.2, 0, 2.6), (24, 11.5, 3.6, 2, 0, 2.2)], lights=[(13.5, 1.5, -7, 16, 6, 1.4, 14, .3)], tags='factory,abandoned,drive')
def chimney(lod):
    m = M(); n = (32, 14, 8)[lod]; r = lambda y: 3.3 - 1.55 * y / 60; bx(m, -4.4, 4.4, -2.5, 1.2, -4.4, 4.4, 'CONCRETE', GRIME); ys = [1.2, 8, 24, 40, 52, 58.4] if lod < 2 else [1.2, 30, 58.4]
    rev(m, [(r(y), y) for y in ys], n, mat='SIDING', col=BRK, par=5); rev(m, [(r(58.4), 58.4), (r(58.4) + .3, 58.9), (r(58.4) + .3, 60), (1.35, 60), (1.3, 55)], n, mat='SIDING', col=(.42, .26, .2), par=5, smooth=False)
    for y in (14, 24, 34, 44, 51, 55) if lod < 2 else (24, 44): rev(m, [(r(y) + .01, y - .1), (r(y) + .05, y - .1), (r(y) + .05, y + .1), (r(y) + .01, y + .1)] if lod < 2 else [(r(y) + .05, y - .1), (r(y) + .05, y + .1)], n, mat='RUST', col=RU, smooth=False)
    if lod < 2: rev(m, [(r(47) + .02, 46), (r(49) + .03, 49.6)], n, mat='CONCRETE', col=(.8, .79, .74)); bar(m, (1.9, 58, 0), (1.9, 62.4, 0), .04, lod, 'RUST', RU)
    if lod == 0:
        for a, b in ((2, 20), (20, 40), (40, 59.5)): ladder(m, (r(a) + .2, a, 0), (r(b) + .2, b, 0), (1, 0, 0), 0, RU, 'RUST')
        rev(m, [(r(57) + .02, 56.9), (r(57) + 1, 56.9), (r(57) + 1, 57), (r(57) + .02, 57)], 24, mat='RUST', col=RU, smooth=False); rail(m, [((r(57) + .95) * math.cos(T * k / 16), 57, (r(57) + .95) * math.sin(T * k / 16)) for k in range(17)], 1.1, 0, 2, 'RUST', RU)
        extr(m, [(-1.1, 1.2), (1.1, 1.2), (1.1, 2.8), (.6, 3.5), (0, 3.8), (-.6, 3.5), (-1.1, 2.8)], 3.0, 3.45, 'METAL', (.03, .03, .03)) if 1 else None
    return m
model('lmchimney', chimney, 'landmark', 4.4, 4.4, 62.4, far=FAR, centre=True, boxes=[(0, 0, 4.4, 4.4, -2.5, 1.2), (0, 0, 2.7, 2.7, 1, 60)], tags='factory,abandoned,tall')
def silos(lod):
    m = M(); n = (26, 12, 8)[lod]; Y = 17; bx(m, -9, 9, -2.5, .25, -9, 9, 'CONCRETE', GRIME)
    for i, (x, z, h) in enumerate(((-4.2, -4.2, Y), (4.2, -4.2, Y), (-4.2, 4.2, Y), (4.2, 4.2, Y - 2.4))):
        rev(m, [(.5, 1.7), (3.8, 4.8), (3.8, h), (4.0, h), (4.0, h + .15), (.7, h + 1.9), (.7, h + 2.3), (0, h + 2.3)] if lod < 2 else [(.5, 1.7), (3.8, 4.8), (3.8, h), (.7, h + 1.9), (0, h + 2.1)], n, (x, 0, z), mat='RUST', col=((.86, .8, .76), (.74, .7, .68), (.95, .9, .85), (.8, .7, .62))[i], par=1, smooth=True)
        m.cyl((x, .8, z), (x, 1.75, z), .5, .5, n // 2, 'RUST', RU); [bx(m, x + 3.0 * math.cos(a) - .16, x + 3.0 * math.cos(a) + .16, .25, 5.0, z + 3.0 * math.sin(a) - .16, z + 3.0 * math.sin(a) + .16, 'RUST', RU, skip='ud') for a in [T * (k + .5) / 6 for k in range(6)] if lod < 2 or math.cos(a) * x > 0]
        if lod < 2: [rev(m, [(3.8, y - .08), (3.92, y - .08), (3.92, y + .08), (3.8, y + .08)], n, (x, 0, z), mat='RUST', col=(.6, .5, .45), smooth=False) for y in (8, 11.5, 14)]
    bx(m, -7.5, 7.5, Y + 2.5, Y + 2.65, -5.1, -3.3, 'RUST', RU); rail(m, [(-7.4, Y + 2.65, -5), (7.4, Y + 2.65, -5)], 1.1, lod, 2, 'RUST', RU); rail(m, [(-7.4, Y + 2.65, -3.4), (7.4, Y + 2.65, -3.4)], 1.1, lod, 2, 'RUST', RU); bx(m, -2, 2, Y + 2.65, Y + 5.2, -5, -3.4, 'RUST', RU, 1); m.cyl((0, Y + 4, -3.4), (-3.6, Y + 1.0, 3.4), .3, .3, (8, 5, 3)[lod], 'RUST', RU, caps=False)
    lattice(m, lambda y: 1.0, [.25 + 4.85 * k for k in range(5)] if lod < 2 else [.25, 9.9, 19.6], .07, .045, lod, 'RUST', RU, c=(0, 0), hor=lod < 2); ladder(m, (0, .25, 1.1), (0, Y + 2.6, 1.1), (0, 0, 1), lod, RU, 'RUST')
    return m
model('lmsilos', silos, 'landmark', 9, 9, 22.2, far=MIDFAR, centre=True, boxes=[(-4.2, -4.2, 3.6, 3.6, -2.5, 19), (4.2, -4.2, 3.6, 3.6, -2.5, 19), (-4.2, 4.2, 3.6, 3.6, -2.5, 19), (4.2, 4.2, 3.6, 3.6, -2.5, 17)], tags='factory,abandoned')
def conveyor(lod):
    m = M(); a, b = V(-20, 3.4, 0), V(20, 17.4, 0); d = b - a; Y = lambda x: a.y + d.y * (x + 20) / 40; w, h = 1.5, 2.7
    for s in (-1, 1): # corrugated sides with a band of windows, some sheets missing
        for k in range(10 if lod < 2 else 1):
            x0, x1 = (-20 + k * 4, -16 + k * 4) if lod < 2 else (-20, 20); gone = (s, k) in ((1, 3), (1, 7), (-1, 5)); 
            for y0, y1, mt in (((0, 1.0, 0), (1.0, 1.9, 1), (1.9, h, 0)) if lod < 2 else ((0, 1.0, 0), (1, 1.9, 1), (1.9, h, 0))):
                if gone and lod < 2 and y0 < 1.9: continue
                for t in ((0, 1) if lod < 2 else (0,)): z = s * (w - .06 * t); p = [(x0, Y(x0) + y0, z), (x1, Y(x1) + y0, z), (x1, Y(x1) + y1, z), (x0, Y(x0) + y1, z)]; uv = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; r = (s > 0) == (t == 0); m.poly(p if r else p[::-1], 'GLASS' if mt else 'RUST', (1, 1, 1) if mt else RU, 0 if mt else 1, uv if r else uv[::-1])
        for y in (-.9, 0): beam(m, (-20, Y(-20) + y - .1, s * w), (20, Y(20) + y - .1, s * w), .18, .2, 'RUST', RU)
        for k in range((20, 10, 6)[lod]): n = (20, 10, 6)[lod]; x0, x1 = -20 + 40 * k / n, -20 + 40 * (k + .5) / n; x2 = -20 + 40 * (k + 1) / n; bar(m, (x0, Y(x0) - .1, s * w), (x1, Y(x1) - 1.0, s * w), .05, lod, 'RUST', RU); bar(m, (x1, Y(x1) - 1.0, s * w), (x2, Y(x2) - .1, s * w), .05, lod, 'RUST', RU)
    for y, mt, t in ((h, RU, 1), (h - .08, (.6, .55, .5), 0), (0, RU, 1), (-.08, (.5, .45, .42), 0)): p = [(-20, Y(-20) + y, w + .1 * (y > 1)), (20, Y(20) + y, w + .1 * (y > 1)), (20, Y(20) + y, -w - .1 * (y > 1)), (-20, Y(-20) + y, -w - .1 * (y > 1))]; m.poly(p if t else p[::-1], 'RUST', mt, 1, [(w, 0), (w, 42.4), (-w, 42.4), (-w, 0)][:: 1 if t else -1])
    if lod < 2: # the belt with its rollers and what is left of the load
        m.poly([(-20, Y(-20) + .75, .55), (20, Y(20) + .75, .55), (20, Y(20) + .75, -.55), (-20, Y(-20) + .75, -.55)], 'RUBBER', par=1); m.poly([(-20, Y(-20) + .70, -.55), (20, Y(20) + .70, -.55), (20, Y(20) + .70, .55), (-20, Y(-20) + .70, .55)], 'RUBBER', par=1); [m.cyl((x, Y(x) + .62, -.6), (x, Y(x) + .62, .6), .07, .07, (6, 4)[lod], 'RUST', RU) for x in range(-19, 20, (2, 5)[lod])]
    for x, sp in ((-14, 1.6), (0, 2.6), (14, 3.4)): # trestles, open to drive through between them
        for s in (-1, 1): beam(m, (x - .8, -.6, s * sp), (x - .1, Y(x) - 1.0, s * w), .28, .28, 'RUST', RU, up=(0, 0, 1)); beam(m, (x + .8, -.6, s * sp), (x + .1, Y(x) - 1.0, s * w), .28, .28, 'RUST', RU, up=(0, 0, 1)); bx(m, x - 1.2, x + 1.2, -2.5, .35, s * sp - .5, s * sp + .5, 'CONCRETE', GRIME)
        n = max(1, int(Y(x) / 3)) if lod < 2 else 1; [(bar(m, (x, Y(x) * k / n + .4, -sp + (sp - w) * k / n), (x, Y(x) * (k + 1) / n - 1, sp - (sp - w) * (k + 1) / n), .05, lod, 'RUST', RU), bar(m, (x, Y(x) * k / n + .4, sp - (sp - w) * k / n), (x, Y(x) * (k + 1) / n - 1, -sp + (sp - w) * (k + 1) / n), .05, lod, 'RUST', RU)) for k in range(n)]
    bx(m, -23.5, -20, -2.5, 7.0, -2.4, 2.4, 'SIDING', BRK, 5); bx(m, -23.8, -19.7, 7.0, 7.25, -2.7, 2.7, 'CONCRETE', GRIME); quad(m, 'f', 2.4, -22.6, -20.8, 3.6, 5.2, 'GLASS', d=.02); quad(m, 'f', 2.4, -22.7, -21.4, 0, 2.1, 'RUST', RU, d=.03); bx(m, 20, 23.4, 14.5, 21.6, -2.2, 2.2, 'RUST', RU, 1); extr(m, [(20.4, 14.5), (23, 14.5), (22.1, 11.6), (21.3, 11.6)], -1.2, 1.2, 'RUST', RU, 0, 'z')
    for x in (20.4, 23): [bar(m, (x, -.5, s * 2), (x, 14.5, s * 2), .16, lod, 'RUST', RU) for s in (-1, 1)]; bar(m, (x, .3, -2), (x, 14, 2), .06, lod, 'RUST', RU); bar(m, (x, .3, 2), (x, 14, -2), .06, lod, 'RUST', RU)
    return m
model('lmconveyor', conveyor, 'landmark', 23.8, 3.9, 21.6, far=MIDFAR, centre=True, boxes=[(-21.7, 0, 1.8, 2.4, -2.5, 7.2)] + [(x, s * z, 1.2, .5, -2.5, 3) for x, z in ((-14, 1.6), (0, 2.6), (14, 3.4)) for s in (-1, 1)] + [(21.7, s * 2, 1.6, .3, -1, 14) for s in (-1, 1)], tags='factory,abandoned')
def piperack(lod):
    m = M(); P = [(-3.0, 6.0, .45, 'METAL', (.62, .62, .58)), (-1.7, 5.85, .3, 'RUST', RU), (-.7, 5.78, .22, 'METAL', (.18, .34, .22)), (.4, 6.0, .45, 'RUST', RU), (1.6, 5.8, .25, 'METAL', (.7, .5, .1)), (2.9, 5.95, .4, 'METAL', (.58, .6, .6)), (-2.6, 7.75, .35, 'RUST', (.9, .8, .7)), (-1.2, 7.6, .2, 'METAL', (.6, .62, .62)), (.2, 7.6, .2, 'RUST', RU), (1.9, 7.85, .45, 'METAL', (.6, .6, .55))]
    for x, y, r, mt, c in P: m.cyl((x, y, -6), (x, y, 6), r, r, (14, 7, 4)[lod], mt, c, 0, False); lod == 0 and [m.cyl((x, y, z - .05), (x, y, z + .05), r * 1.28, r * 1.28, 14, mt, c) for z in (-4.6, 1.5)]
    for z in (-3, 3):
        for s in (-1, 1): bx(m, s * 3.8 - .17, s * 3.8 + .17, 0, 8.6, z - .17, z + .17, 'RUST', RU, skip='d'); bx(m, s * 3.8 - .5, s * 3.8 + .5, -2, .3, z - .5, z + .5, 'CONCRETE', GRIME); lod < 2 and bar(m, (s * 3.8, 4.2, z), (s * 2.6, 5.35, z), .07, lod, 'RUST', RU)
        for y in (5.4, 7.25): beam(m, (-3.8, y, z), (3.8, y, z), .25, .3, 'RUST', RU)
    for s in (-1, 1): [beam(m, (s * 3.8, y, -6), (s * 3.8, y, 6), .15, .2, 'RUST', RU, caps=False) for y in (5.4, 8.5)]
    if lod < 2: bx(m, 3.95, 4.75, 5.5, 5.56, -6, 6, 'RUST', RU, skip='fb'); rail(m, [(4.72, 5.56, -5.99), (4.72, 5.56, 5.99)], 1.05, lod, 2, 'RUST', RU); bx(m, -4.1, -3.9, 6.5, 6.6, -6, 6, 'GALV', skip='fb')
    if lod == 0: m.cyl((-1.7, 5.85, 1.6), (-1.7, 5.05, 1.6), .1, .1, 8, 'RUST', RU); m.cyl((-1.7, 6.1, -1.2), (-1.7, 6.75, -1.2), .05, .05, 6, 'RUST', RU); m.cyl((-1.7, 6.75, -1.2), (-1.7, 6.8, -1.2), .28, .28, 14, 'METAL', RED); ladder(m, (3.8, .3, 3.35), (3.8, 5.5, 3.35), (0, 0, 1), 0, RU, 'RUST', False)
    return m
model('lmpiperack', piperack, 'landmark', 4.8, 6, 8.7, far=(80, 400, 2500), centre=True, boxes=[(s * 3.8, z, .5, .5, -2, 8.6) for s in (-1, 1) for z in (-3, 3)], tags='factory,industry,tile')
def fallenshed(lod):
    m = M(); R = random.Random(8); bx(m, -8, 8, -2.5, .12, -5, 5, 'CONCRETE', GRIME); tim = (.36, .31, .26)
    holes(m, 'b', -5, -8, 8, .12, 3.4, [(-5.5, -3.7, 1.1, 2.4), (1, 2.8, 1.1, 2.4)], .16, 'SIDING', (.50, .44, .37), 2, ('SIDING', (.42, .37, .32), 2), lod); holes(m, 'l', -8, -5, 5, .12, 3.4, [(-1.6, 1.2, .12, 2.5)], .16, 'SIDING', (.46, .41, .35), 2, ('SIDING', (.42, .37, .32), 2), lod)
    for x0, x1, h in ((2, 4.5, 1.5), (4.5, 6.4, .7)): bx(m, x0, x1, .12, h, 4.84, 5, 'SIDING', (.50, .44, .37), 2)
    for x, y in ((-7.8, 3.5), (-2.6, 3.4), (2.6, 2.6), (7.8, 1.5)): bx(m, x - .1, x + .1, .12, y, -4.86, -4.66, 'WOOD', tim)
    for (a, b, c, d), t in ((((-8.6, 5.3, 0), (2.2, 4.9, -.4), (2.8, 3.2, -5.9), (-8.6, 3.35, -5.7)), 0), (((-8.6, 3.2, 5.4), (-1.0, 2.6, 5.5), (0.4, 4.85, .1), (-8.6, 5.3, 0)), 0), (((1.4, .25, 5.9), (8.9, .2, 5.2), (8.2, 2.1, .2), (2.0, 4.5, -.3)), 0), (((2.6, 4.3, -.6), (8.6, 1.9, -.4), (9.0, .5, -5.6), (3.2, 2.9, -5.9)), 0)):
        a, b, c, d = V(*a), V(*b), V(*c), V(*d); n = (b - a).cross(d - a).normalized(); n = n if n.y > 0 else -n; Lx, Ly = (b - a).length, (d - a).length; K = (3, 2, 1)[lod]; F = lambda u, v, o: a.lerp(b, u).lerp(d.lerp(c, u), v) + n * o + V(0, -.35 * math.sin(math.pi * u) * math.sin(math.pi * v), 0); fl = (b - a).cross(d - a).y < 0
        for i in range(K):
            for j in range(K):
                if lod < 2 and R.random() < .12: continue
                for o in (0, -.05): p = [F(i / K, j / K, o), F((i + 1) / K, j / K, o), F((i + 1) / K, (j + 1) / K, o), F(i / K, (j + 1) / K, o)]; uv = [(e[0] * Lx / K, e[1] * Ly / K) for e in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; r = fl != (o < 0); m.poly(p[::-1] if r else p, 'RUST', RU, 1, uv[::-1] if r else uv)
        if lod < 2: [beam(m, F(.02, v, -.12), F(.98, v, -.12), .09, .14, 'WOOD', tim) for v in (.1, .5, .9)]
    if lod < 2: [beam(m, p, q, .16, .2, 'WOOD', tim) for p, q in (((.8, .2, 3.8), (3.0, 4.2, -.6)), ((-2.6, .15, 2.4), (.6, 4.6, 0)), ((5, .2, 6.5), (6.4, 1.6, 1.8)), ((-6.5, .22, 6.3), (-2.2, .3, 7.0)))]
    if lod == 0:
        for k in range(26): a = R.uniform(0, 3); x, z = R.uniform(0, 8), R.uniform(4.6, 7); m.box((x, .06 + R.random() * .08, z), (R.uniform(.5, 1.3), .02, .08), 'WOOD', [tuple(c * g for c in tim) for g in (.8, 1, 1.25)][k % 3], 0, a)
    return m
model('lmcollapsed', fallenshed, 'landmark', 9, 6, 5.4, far=SMALL, centre=True, boxes=[(-3.2, -1, 4.8, 4.6, -2.5, 3.4), (5.2, -.5, 3.6, 5.5, -2.5, 1.5)], tags='factory,abandoned,small')
def cooling(lod):
    m = M(); n = (48, 24, 14)[lod]; r = lambda y: 13.2 * math.sqrt(1 + ((y - 41) / 30.5) ** 2); ys = [5.6 + 49.4 * k / (12, 7, 4)[lod] for k in range((12, 7, 4)[lod] + 1)]; c = lambda i, k: ('CONCRETE', (.80, .79, .76) if k % 2 or lod else (.76, .75, .72), 0)
    rev(m, [(r(y), y) for y in ys], n, mat='CONCRETE', col=(.80, .79, .76)); rev(m, [(r(55), 55), (r(55) + .35, 55), (r(55) + .35, 55.5), (r(55) - .4, 55.5)], n, mat='CONCRETE', col=(.7, .69, .66), smooth=False); rev(m, [(r(y) - .4, y) for y in [55.5] + ys[::-1][1:]], n, mat='CONCRETE', col=(.5, .49, .46)); rev(m, [(r(5.6) - .5, 5.55), (r(5.6) + .25, 5.3), (r(5.6) + .25, 6.2), (r(6.2), 6.3)], n, mat='CONCRETE', col=(.68, .67, .64), smooth=False) if lod < 2 else None
    k = (24, 24, 10)[lod]; rb, rt = 21.6, r(5.6)
    for i in range(k): a, b, e = [T * (i + t) / k for t in (0, .5, 1)]; bt = V(rb * math.cos(b), .4, rb * math.sin(b)); [beam(m, bt, (rt * math.cos(q), 5.7, rt * math.sin(q)), .5, .5, 'CONCRETE', (.74, .73, .70), caps=False) for q in (a, e)]
    rev(m, [(22.6, -2.5), (22.6, 1.0), (21.0, 1.0), (21.0, -.2)], n, mat='CONCRETE', col=(.6, .59, .56), smooth=False); m.poly([(21 * math.cos(T * i / n), .35, -21 * math.sin(T * i / n)) for i in range(n)], 'WATER')
    if lod < 2: # filling: dark curtain inside the leg ring
        rev(m, [(17.5, .3), (17.5, 5.9)], n, mat='WOOD', col=(.13, .12, .11)); m.cyl((26, .9, 0), (18, .9, 0), .9, .9, (14, 8)[lod], 'RUST', RU)
        [rev(m, [(r(y) + .02, y - .06), (r(y) + .1, y - .06), (r(y) + .1, y + .06), (r(y) + .02, y + .06)], n, mat='CONCRETE', col=(.66, .65, .62), smooth=False) for y in (17, 29) if lod == 0]
    if lod == 0:
        for a, b in ((6.2, 20), (20, 36), (36, 55)): ladder(m, (r(a) * .7071 + .2, a, r(a) * .7071 + .2), (r(b) * .7071 + .2, b, r(b) * .7071 + .2), (1, 0, 1), 0, RU, 'RUST')
    for a in (0, T / 3, 2 * T / 3): m.box(((r(55) - .1) * math.cos(a), 55.75, (r(55) - .1) * math.sin(a)), (.2, .25, .2), 'EMISSIVE', (1, .05, .03), 40)
    return m
model('lmcooling', cooling, 'landmark', 22.6, 22.6, 56, far=FAR, centre=True, boxes=[(0, 0, 22.4, 8.6, -2.5, 30), (0, 0, 8.6, 22.4, -2.5, 30), (0, 0, 16, 16, -2.5, 50)], tags='factory,abandoned,tall')
# ------------------------------------------------------------ wind farm
def turbine(lod): # hub at (0, 82, 5.6), where lmrotor goes
    m = M(); n = (30, 14, 7)[lod]; W = (.88, .89, .89); rev(m, [(3.6, -2.5), (3.6, .1), (2.3, .3)] if lod < 2 else [(3.6, -2.5), (3.6, .1), (0, .3)], n, mat='CONCRETE'); rev(m, [(2.1, .2), (1.85, 27), (1.6, 54), (1.3, 80.2)] if lod < 2 else [(2.1, .1), (1.3, 80.2)], n, col=W)
    if lod < 2: [rev(m, [(r, y - .06), (r + .05, y - .06), (r + .05, y + .06), (r, y + .06)], n, col=(.8, .81, .81), smooth=False) for r, y in ((1.85, 27), (1.6, 54))]
    k = (6, 4, 1)[lod]; ring = lambda z, w, h, y: [V(w * (abs(math.cos(a)) ** .55) * (1 if math.cos(a) > 0 else -1), y + h * (abs(math.sin(a)) ** .55) * (1 if math.sin(a) > 0 else -1), z) for a in [T * i / (4 * k if k > 1 else 6) for i in range(4 * k if k > 1 else 6)]]
    loft(m, [ring(-7.4, 1.1, 1.1, 82.1), ring(-6.9, 1.6, 1.65, 82.05), ring(2.6, 1.85, 1.9, 82.0), ring(4.0, 1.5, 1.5, 82.0), ring(4.3, 1.2, 1.2, 82.0)] if lod < 2 else [ring(-7.4, 1.3, 1.3, 82.1), ring(4.2, 1.7, 1.75, 82)], 'METAL', W)
    m.box((0, 84.15, -5.6), (.18, .28, .18), 'EMISSIVE', (1, .06, .03), 110); m.cyl((0, 82, 4.2), (0, 82, 5.0), .9, .9, (14, 8, 4)[lod], 'METAL', GREY)
    if lod < 2: bar(m, (.8, 83.8, -6.4), (.8, 85.6, -6.4), .04, lod); bar(m, (-.8, 83.8, -6.4), (-.8, 85.2, -6.4), .04, lod); bx(m, -.55, .55, 1.3, 3.5, 1.95, 2.16, 'METAL', (.45, .48, .5)); stairs(m, (0, .1, 4.8), (0, 1.25, 3.2), 1.1, lod, 'METAL', STEEL); bx(m, -.7, .7, 1.12, 1.26, 2.0, 3.2, 'METAL', STEEL); bx(m, 3.8, 6.4, -.6, 2.0, -1.1, 1.1, 'METAL', (.30, .40, .33))
    return m
model('lmturbine', turbine, 'landmark', 3.7, 7.4, 85.6, far=FAR, centre=True, boxes=[(0, 0, 2.2, 2.2, -2.5, 80), (5.1, 0, 1.3, 1.1, 0, 2)], tags='wind,tall')
def rotor(lod): # turns about its z axis; blades 42 m, seen from the front (+z) it runs clockwise
    m = M(); W = (.88, .89, .89); rev(m, [(1.35, -.75), (1.5, .2), (1.35, 1.2), (.8, 2.0), (0, 2.3)] if lod < 2 else [(1.4, -.7), (1.3, 1.2), (0, 2.3)], (20, 10, 6)[lod], axis='z', col=W)
    S = [(1.0, 1.9, 1.7, 1.2), (3.0, 1.9, 1.5, 1.1), (8.5, 3.4, .85, .42), (16, 2.7, .5, .26), (26, 1.9, .3, .14), (36, 1.15, .16, .05), (41, .6, .08, 0), (42, .12, .04, 0)]; S = S if lod < 2 else [S[k] for k in (0, 2, 4, 7)]; K = [(.32, .5), (.08, .32), (0, 0), (.08, -.3), (.32, -.45), (.7, -.2), (1, 0), (.7, .24)] if lod < 2 else [(.3, .5), (0, 0), (.3, -.45), (1, 0)]
    for b in range(3):
        a = T * b / 3; ca, sa = math.cos(a), math.sin(a); sec = []
        for r, c, t, tw in S: # chord lies in the plane of rotation, turned by the twist towards the wind
            ring = []
            for u, h in K: x, z = (u - .3) * c, h * t; X, Z = x * math.cos(tw) + z * math.sin(tw), -x * math.sin(tw) + z * math.cos(tw); ring.append(V(X * ca + r * -sa if 0 else X * ca + r * sa, -X * sa + r * ca, Z + .2))
            sec.append(ring)
        loft(m, sec, 'METAL', lambda i: ('METAL', W, 0)); lod < 2 and loft(m, [[p + (p - sum(s, V(0, 0, 0)) / len(s)) * .02 for p in s] for s in [[x.lerp(y, t) for x, y in zip(sec[4], sec[5])] for t in (.45, .75)]], 'METAL', RED, ends=(False, False))
    return m
model('lmrotor', rotor, 'landmark', 42, 2, 42, far=FAR, centre=True, boxes=[], tags='wind,rotor')
def fence(m, x0, x1, z0, z1, h, lod, gate=None, col=(.5, .52, .53)): # wire fence with posts; gate = (x0, x1) stays open on the front side
    for (a, b), (c, d) in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x0, z1), (x0, z0))) + ((((x0, z1), (gate[0], z1)), ((gate[1], z1), (x1, z1))) if gate else (((x0, z1), (x1, z1)),)):
        L = math.hypot(c - a, d - b); k = max(1, round(L / (2.5, 5, 12)[lod])); Q = lambda t, y: V(a + (c - a) * t, y, b + (d - b) * t)
        for i in range(k + 1): bar(m, Q(i / k, -.4), Q(i / k, h), .035, lod, 'GALV')
        for y in (h, h * .5, .1) if lod < 2 else (h,): bar(m, Q(0, y), Q(1, y), .02, lod, 'GALV')
        if lod == 0:
            for i in range(k):
                p, q = Q(i / k, 0), Q((i + 1) / k, 0)
                for j in range(5): t0, t1 = j / 5, (j + 1) / 5; m.cyl(p.lerp(q, t0) + V(0, .1, 0), p.lerp(q, t1) + V(0, h, 0), .006, .006, 3, 'GALV', caps=False); m.cyl(p.lerp(q, t1) + V(0, .1, 0), p.lerp(q, t0) + V(0, h, 0), .006, .006, 3, 'GALV', caps=False)
def insul(m, a, b, r, lod, n=6, col=(.42, .22, .15)): # ribbed porcelain insulator
    a, b = V(*a), V(*b); m.cyl(a, b, r * .5, r * .5, (8, 5, 3)[lod], 'METAL', col, 0, False)
    for k in range(n if lod == 0 else 0): p = a.lerp(b, (k + .5) / n); q = a.lerp(b, (k + .85) / n); m.cyl(p, q, r, r * .55, 9, 'METAL', col)
def trafo(m, x, z, lod, s=1.0): # power transformer with radiators, bushings and conservator
    bx(m, x - 2.6 * s, x + 2.6 * s, -1, .25, z - 1.9 * s, z + 1.9 * s); bx(m, x - 1.6 * s, x + 1.6 * s, .25, 2.9 * s, z - .95 * s, z + .95 * s, 'METAL', (.44, .49, .48)); m.cyl((x - 1.3 * s, 3.8 * s, z - .8 * s), (x + .9 * s, 3.8 * s, z - .8 * s), .34 * s, .34 * s, (14, 7, 4)[lod], 'METAL', (.44, .49, .48)); [bar(m, (x + e * s, 2.8 * s, z - .8 * s), (x + e * s, 3.6 * s, z - .8 * s), .06, lod) for e in (-1, .6)]
    if lod == 2: [bx(m, x - 1.4 * s, x + 1.4 * s, .7, 2.6 * s, z + d * s - .35, z + d * s + .35, 'METAL', (.4, .45, .44)) for d in (-1.3, 1.3)]
    else: [bx(m, x + (-1.35 + .3 * k * (1, 2)[lod]) * s, x + (-1.27 + .3 * k * (1, 2)[lod]) * s, .7 * s, 2.6 * s, *sorted((z + d * .95 * s, z + d * 1.6 * s)), 'METAL', (.4, .45, .44)) for k in range((10, 5)[lod]) for d in (-1, 1)]
    for k in (-1, 0, 1): insul(m, (x + k * .9 * s, 2.9 * s, z + .2 * s), (x + k * 1.05 * s, 4.7 * s, z + .5 * s), .17 * s, lod, 8)
def windsub(lod):
    m = M(); bx(m, -11, 11, -2.5, .08, -8, 8, 'CONCRETE', (.52, .51, .48), skip='d'); fence(m, -11, 11, -8, 8, 2.2, lod, (-2.5, 2.5))
    bx(m, -9.6, -2.6, .08, 3.3, -6.6, -2.6, 'CONCRETE', (.80, .80, .77)); bx(m, -9.9, -2.3, 3.3, 3.55, -6.9, -2.3, 'METAL', (.24, .36, .30)); quad(m, 'f', -2.6, -8.8, -7.6, .1, 2.3, 'METAL', (.25, .36, .32), d=.03); quad(m, 'f', -2.6, -5.8, -3.6, .1, 2.5, 'METAL', (.35, .45, .4), d=.03); pane(m, 'f', -2.6, -7.2, -6.2, 1.2, 2.2, 5, .03, DARK, lod); trafo(m, 3.0, -4, lod)
    for x in (0, 6): bar(m, (x, 0, 2.5), (x, 6.6, 2.5), .14, lod, 'GALV'); 
    beam(m, (-.6, 6.6, 2.5), (6.6, 6.6, 2.5), .2, .25, 'GALV'); [(insul(m, (x, 6.4, 2.5), (x, 5.4, 2.5), .12, lod, 5), bar(m, (x, 5.4, 2.5), (x, 4.6, -3.5), .015, lod, 'METAL', DARK)) for x in (1.9, 3.0, 4.1)]
    for x in (7.6, 9.4): bx(m, x - .7, x + .7, .08, 2.1, -6, -4.2, 'METAL', (.68, .70, .66)); lod == 0 and quad(m, 'f', -4.2, x - .55, x + .55, .3, 1.9, 'METAL', (.6, .62, .58), d=.02)
    lampost(m, -9.8, 6.8, 5, lod, -.8); lod < 2 and [bx(m, x - .02, x + .3, 1.2, 1.5, 8.02, 8.05, 'METAL', YEL) for x in (-6, 6)]
    return m
model('lmwindsub', windsub, 'landmark', 11, 8, 6.8, far=SMALL, centre=True, boxes=[(-6.1, -4.6, 3.5, 2, -2.5, 3.5), (3, -4, 2.6, 1.9, 0, 4), (8.5, -5.1, 1.7, 1, 0, 2.1), (0, -8, 11, .1, 0, 2.2), (-11, 0, .1, 8, 0, 2.2), (11, 0, .1, 8, 0, 2.2), (-6.8, 8, 4.2, .1, 0, 2.2), (6.8, 8, 4.2, .1, 0, 2.2)], lights=[(-8.7, 4.8, 5.7, 14, 10, 6, 13, .3)], tags='wind,power')
# ------------------------------------------------------------ hills
def obsdeck(lod): # stands at a cliff edge: the ground ends near z = 0, the platform reaches out towards +z above the drop
    m = M(); n = (28, 14, 8)[lod]; tim = (.46, .33, .22)
    bx(m, -9, 9, -6, .15, -10, 1, 'STONE', (.78, .76, .72), 1); bx(m, -9.02, 9.02, .15, .2, -10.02, 1.02, 'STONE', (.86, .84, .80), 2, skip='d') # paved terrace with its retaining wall
    out = [(-2.6, 1), (-2.9, 6), (-4.6, 9.5), (-4.9, 12.4), (-3.4, 15), (0, 16), (3.4, 15), (4.9, 12.4), (4.6, 9.5), (2.9, 6), (2.6, 1)]
    P = [V(x, .2, z) for x, z in out]; m.poly(P[::1], 'WOOD', tim); m.poly([p - V(0, .3, 0) for p in P][::-1], 'METAL', (.3, .31, .32)); [m.poly([a - V(0, .3, 0), b - V(0, .3, 0), b, a], 'METAL', (.72, .74, .75)) for a, b in zip(P, P[1:])]
    if lod == 0: [bx(m, -w, w, .2, .215, z - .012, z + .012, 'METAL', (.12, .09, .07), skip='dlr') for z, w in ((1.5 + .5 * k, 2.6 if k < 12 else 3.0 if k < 16 else 4.3 if k < 26 else 1.5) for k in range(28))]
    for p, q in zip(P, P[1:]): # glass parapet with a steel handrail
        L = (q - p).length; k = max(1, round(L / 1.6)) if lod == 0 else 1
        for i in range(k):
            a, b = p.lerp(q, (i + .03) / k), p.lerp(q, (i + .97) / k); e = (b - a).normalized().cross(V(0, 1, 0)) * .012
            if lod < 2: bar(m, p.lerp(q, i / k), p.lerp(q, i / k) + V(0, 1.12, 0), .03, lod, 'GALV'); bar(m, a + V(0, .12, 0), b + V(0, .12, 0), .015, lod, 'GALV')
        bar(m, p + V(0, 1.15, 0), q + V(0, 1.15, 0), .04, lod, 'GALV'); lod < 2 and [bar(m, p + V(0, y, 0), q + V(0, y, 0), .012, lod, 'GALV') for y in ((.35, .55, .75, .95) if lod == 0 else (.6,))]
    for s in (-1, 1): beam(m, (s * 2.3, -.35, 0), (s * 2.3, -.35, 13.5), .35, .5, 'METAL', (.42, .16, .10)); beam(m, (s * 2.3, -.6, 11), (s * 2.0, -10.5, .4), .4, .4, 'METAL', (.42, .16, .10)); beam(m, (s * 2.3, -.6, 6), (s * 2.0, -10.0, .4), .3, .3, 'METAL', (.42, .16, .10))
    for z in (3, 6, 9, 11): lod < 2 and beam(m, (-2.3, -.35, z), (2.3, -.35, z), .2, .3, 'METAL', (.42, .16, .10))
    bx(m, -2.8, 2.8, -13, -9.6, -1.5, 1.6, 'CONCRETE', GRIME)
    # shelter: curved timber roof on slanted posts, bench, telescopes, board
    f = lambda u, v: (-6 + 12 * u, 3.5 + 1.1 * math.sin(math.pi * (.15 + .7 * v)) + .5 * u, -2.6 - 5.6 * v); shell(m, f, (6, 3, 1)[lod], (6, 4, 2)[lod], .16, 'METAL', (.20, .28, .27), 0, ('WOOD', tim, 0))
    for x in (-5, -1.7, 1.7, 5):
        for z in (-3.3, -7.4): beam(m, (x, .2, z + (.4 if z < -5 else -.4)), (x, 4.15 + .5 * (x + 6) / 12, z), .18, .18, 'WOOD', tim, up=(0, 0, 1))
    bx(m, -4.5, 4.5, .6, .7, -7.0, -6.4, 'WOOD', tim); [bx(m, x - .1, x + .1, .2, .6, -6.9, -6.5, 'CONCRETE') for x in (-4, 0, 4)]; bx(m, -5.4, 5.4, .9, 2.7, -7.62, -7.5, 'WOOD', (.40, .29, .20))
    if lod < 2:
        for x, z in ((-3.4, 12.6), (3.4, 12.6), (0, 14.9)): m.cyl((x, .2, z), (x, 1.25, z), .09, .06, 8, 'METAL', BLUE); m.cyl((x, 1.38, z - .28), (x, 1.46, z + .30), .09, .13, 10, 'METAL', (.75, .76, .78)); m.box((x, 1.3, z), (.1, .1, .12), 'METAL', BLUE)
        [(bx(m, x - .06, x + .06, .2, .95, .3, .42, 'METAL', DARK), bx(m, x - .05, x + .05, .8, .86, .42, .44, 'EMISSIVE', WARM, 60)) for x in (-8, -5.5, -3, 3, 5.5, 8)]
    rail(m, [(-2.75, .2, .9), (-8.9, .2, .9), (-8.9, .2, -4)], 1.1, lod, 1.6, 'WOOD', tim, r=.05); rail(m, [(2.75, .2, .9), (8.9, .2, .9), (8.9, .2, -4)], 1.1, lod, 1.6, 'WOOD', tim, r=.05)
    return m
model('lmobsdeck', obsdeck, 'landmark', 9.1, 16, 5.3, far=MIDFAR, centre=True, boxes=[(0, -7.3, 5.6, .5, 0, 3), (-5.8, .9, 3.2, .1, 0, 1.3), (5.8, .9, 3.2, .1, 0, 1.3)], lights=[(-3, 3.4, -4.5, 13, 9, 5, 12, .4), (3, 3.6, -4.5, 13, 9, 5, 12, .4)], tags='hill,view,lit')
def redwhite(y, h, k=7): return RED if int(y / h * k) % 2 == 0 else (.88, .88, .86)
def mast(lod):
    m = M(); H = 78; n = (18, 10, 5)[lod]; ys = [H * (1 - (1 - k / n) ** 1.25) for k in range(n + 1)]; hw = lambda y: 5.6 * (1 - y / H) ** 1.35 + .75; col = lambda y: redwhite(y, 90); lattice(m, hw, ys, (.16, .15, .15)[lod], (.075, .08, .09)[lod], lod, col=col, hor=lod < 2)
    for a in range(4): c, s = math.cos(T * (a + .5) / 4) * hw(0), math.sin(T * (a + .5) / 4) * hw(0); bx(m, c - .8, c + .8, -2.5, .5, s - .8, s + .8)
    bar(m, (0, H - 6, 0), (0, 90, 0), .22, lod, col=RED); [m.box((0, H + 1.5 + 2 * k, 0), (.7, .5, .7), 'METAL', WHITE) for k in range(4) if lod < 2]; m.box((0, 90.2, 0), (.22, .25, .22), 'EMISSIVE', (1, .05, .03), 120)
    for y in (45, 60) if lod < 2 else (60,):
        q = hw(y) + .9; bx(m, -q, q, y, y + .12, -q, q, 'GALV'); rail(m, [(-q, y + .12, -q), (q, y + .12, -q), (q, y + .12, q), (-q, y + .12, q), (-q, y + .12, -q)], 1.1, lod, 2, 'GALV')
        for a, r in ((.5, 1.4), (2.2, 1.1), (3.9, 1.5), (5.4, .9)): c, s = math.cos(a), math.sin(a); o = V(c * (q + .1), y + 2.2, s * (q + .1)); e = V(c, 0, s); m.cyl(o, o + e * .8, r * .35, r, (16, 8, 5)[lod], 'METAL', WHITE); lod == 0 and bar(m, (o.x, y, o.z), (o.x, y + 3.8, o.z), .06, 0)
        q -= .9; [m.box((sx * q, y + 1.6, sz * q), (.18, .22, .18), 'EMISSIVE', (1, .05, .03), 90) for sx in (-1, 1) for sz in (-1, 1)]
    for s in (-1, 1): [bx(m, -.25, .25, 66 + 2.4 * k, 68 + 2.4 * k, *sorted((s * (hw(67) + .3), s * (hw(67) + .7))), 'METAL', WHITE) for k in range((3, 3, 0)[lod])]
    bx(m, 8, 14.5, -2.5, 3.2, -3, 3, 'CONCRETE', (.80, .79, .75)); bx(m, 7.7, 14.8, 3.2, 3.45, -3.3, 3.3, 'METAL', GREY); quad(m, 'f', 3, 9, 10.1, 0, 2.2, 'METAL', (.2, .3, .38), d=.03); lod < 2 and [bx(m, 12.2, 13.6, .8, 2.2, 3, 3.35, 'METAL', (.6, .62, .62)), bx(m, 1, 8, 2.6, 2.7, -.3, .3, 'GALV'), m.box((9.55, 2.6, 3.12), (.2, .08, .1), 'EMISSIVE', WARM, 60)]; ladder(m, (0, .3, 0), (0, H - 6, 0), (0, 0, 1), lod) 
    return m
model('lmmast', mast, 'landmark', 14.8, 8, 90.4, far=(200, 1200, 9000), centre=True, boxes=[(sx * 4.5, sz * 4.5, .9, .9, -2.5, 6) for sx in (-1, 1) for sz in (-1, 1)] + [(11.2, 0, 3.4, 3.2, -2.5, 3.4)], lights=[(9.55, 2.5, 3.8, 12, 9, 5, 10, .3)], tags='hill,tall,radio')
def observatory(lod):
    m = M(); n = (48, 24, 12)[lod]; rev(m, [(7.2, -2.5), (7.2, 6.4), (7.6, 6.6), (7.6, 7.2), (6.9, 7.2)] if lod < 2 else [(7.2, -2.5), (7.2, 7.2), (6.8, 7.2)], n, mat='SIDING', col=(.86, .85, .81), par=6, smooth=lod < 2)
    R = 6.8; op = (.5 * math.pi - .20, .5 * math.pi + .20) # dome with an open shutter towards -z turned up: slit and telescope
    a0, a1 = 1.5 * math.pi + .22, 1.5 * math.pi - .22 + T; dm = [(R * math.cos(t), 7.4 + R * .98 * math.sin(t)) for t in [math.pi / 2 * k / (10, 6, 3)[lod] for k in range((10, 6, 3)[lod] + 1)]]
    rev(m, [(R + .15, 7.15), (R + .15, 7.6)], n, col=(.55, .57, .58)); rev(m, dm[:-1] + [(.4, dm[-1][1] - .02)], n, col=(.84, .86, .87), a0=a0, a1=a1); rev(m, [(r - .12 if r > .5 else r, y - .12) for r, y in ([(.4, dm[-1][1] - .02)] + dm[:-1][::-1])], n, col=(.12, .12, .13), a0=a0, a1=a1) if lod < 2 else None
    if lod == 2: rev(m, dm, 2, col=DARK, a0=1.5 * math.pi - .22, a1=1.5 * math.pi + .22, sx=1)
    else:
        for s in (-1, 1): # shutter rails and the two leaves pushed aside
            Q = [V(s * 1.62, y, math.sqrt(max(0, (R + .1) ** 2 - ((y - 7.4) / .98) ** 2 - 1.62 ** 2))) for r, y in dm[:-1] if (R + .1) ** 2 - ((y - 7.4) / .98) ** 2 > 1.62 ** 2]; [beam(m, a, b, .22, .3, 'METAL', (.6, .62, .63), up=(0, a.y - 7.3, a.z)) for a, b in zip(Q, Q[1:])]
            for k in range(len(Q) - 1): a, b = Q[k], Q[k + 1]; e = V(s * 1.5, -.22, 0); u = V(0, .1, .1); p = [a + u, a + u + e, b + u + e, b + u]; m.poly(p if s > 0 else p[::-1], 'METAL', (.78, .8, .82), smooth=True)
        m.cyl((0, 7.6, 0), (0, 9.4, -.2), 1.1, .7, 14, 'METAL', (.3, .34, .4)); m.cyl((0, 8.6, -1.6), (0, 12.2, 3.4), .85, .85, (18, 10)[lod], 'METAL', (.82, .83, .84)); m.cyl((0, 12.21, 3.41), (0, 12.25, 3.46), .78, .78, (18, 10)[lod], 'GLASS'); m.cyl((.9, 7.4, 2), (.9, 7.45, 2), .4, .4, 8, 'EMISSIVE', (1, .12, .05), 30)
        [rev(m, [(R + .02, 7.55 + .0), (R + .06, 7.6)], n, col=GREY) for _ in ()]; lod == 0 and [m.tube([(math.cos(a) * r * 1.004, y + .01, math.sin(a) * r * 1.004) for r, y in dm], .03, 3, 'METAL', (.7, .72, .73)) for a in [T * k / 16 + .1 for k in range(16)] if abs(math.sin(a) - 1) > .1]
    for k in range(9 if lod < 2 else 0): a = T * k / 9 + .8; c, s = math.cos(a), math.sin(a); abs(s - 1) > .3 and beam(m, (c * 7.18, 3.6, s * 7.18), (c * 7.18, 5.2, s * 7.18), 1.1, .12, 'GLASS', up=(c, 0, s))
    bx(m, -4.2, 4.2, -2.5, 4.0, 5.4, 13, 'CONCRETE', (.88, .87, .84)); bx(m, -4.6, 4.6, 4.0, 4.3, 5.4, 13.5, 'METAL', (.45, .47, .48)); quad(m, 'f', 13, -3, 3, .1, 3.4, 'SHOP', (1, 1, 1), 3, .03); bx(m, -3.4, 3.4, 3.4, 3.6, 13, 14.6, 'METAL', (.45, .47, .48)) # entrance wing
    pane(m, 'r', 4.2, 7.2, 11.8, 1.0, 2.7, 4, .03, DARK, lod); pane(m, 'l', -4.2, 7.2, 11.8, 1.0, 2.7, 9, .03, DARK, lod); rail(m, [(7.45 * math.cos(T * k / 24), 7.2, 7.45 * math.sin(T * k / 24)) for k in range(25)], 1.0, lod, 2, n=2)
    for dx, dz, r in ((13, -3, 2.2),): rev(m, [(r, -2.5), (r, 2.4), (r + .1, 2.45)] + [(r * math.cos(t), 2.5 + r * math.sin(t)) for t in (0, .5, 1.0, 1.4)] + [(0, 2.5 + r)], n // 2, (dx, 0, dz), col=(.86, .87, .88), mat='METAL')
    return m
model('lmobservatory', observatory, 'landmark', 15.2, 14.6, 14.2, far=FAR, centre=True, boxes=[(0, 0, 7.1, 3, -2.5, 14), (0, 0, 3, 7.1, -2.5, 14), (0, 0, 5.2, 5.2, -2.5, 14), (0, 9.2, 4.2, 3.9, -2.5, 4.2), (13, -3, 2, 2, -2.5, 4.6)], lights=[(0, 3.2, 14.2, 14, 10, 6, 14, .4), (0, 9, 0, 6, .8, .3, 12, .5)], tags='hill,view,lit')
GX = 3.2 # half distance of the two ropes of the cable car, rope height above the ground at the station: 7.2 m
def gondola(lod): # station; the ropes leave through the mouth on the front side at (+-3.2, 7.2, 9)
    m = M(); wall = (.86, .85, .82); tim = (.50, .34, .21)
    bx(m, -8, 8, -2.5, 1.6, -11, 6, 'STONE', (.8, .78, .74), 1); holes(m, 'l', -8, -11, 6, 1.6, 8.6, [(-9, -3, 2.6, 5.4)], .3, 'SIDING', wall, 6, lod=lod); holes(m, 'r', 8, -11, 6, 1.6, 8.6, [(-9, -3, 2.6, 5.4), (0, 2, 1.6, 4)], .3, 'SIDING', wall, 6, lod=lod); holes(m, 'b', -11, -8, 8, 1.6, 8.6, [], .3, 'SIDING', wall, 6, lod=lod)
    for sd, x in (('l', -8), ('r', 8)): quad(m, sd, x, -9, -3, 2.6, 5.4, 'CURTAIN', (1, .96, .9), curtain(0, 3, 2), -.12)
    f = lambda u, v: (-9.2 + 18.4 * u, 8.5 + 3.6 * (1 - abs(2 * u - 1)) ** .8 + 1.2 * (1 - v) ** 2, 8.6 - 20.6 * v); shell(m, f, (12, 6, 4)[lod], (8, 4, 2)[lod], .3, 'METAL', (.44, .13, .09), 0, ('WOOD', tim, 0))
    k = 12
    for i in range(k): a, b = -8 + 16 * i / k, -8 + 16 * (i + 1) / k; Y = lambda x, v=.95: f((x + 9.2) / 18.4, v)[1] - .28; m.poly([(b, 8.6, -11), (a, 8.6, -11), (a, Y(a), -11), (b, Y(b), -11)], 'SIDING', wall, 6, [(-b, 8.6), (-a, 8.6), (-a, Y(a)), (-b, Y(b))])
    for s in (-1, 1): # deck, bull wheels, rope guides and pylons at the mouth
        beam(m, (s * 7.4, 1.6, 7.6), (s * 7.4, 9.4, 7.6), .4, .4, 'WOOD', tim, up=(0, 0, 1)); bx(m, *sorted((s * 1.5, s * .9)), 1.6, 7.9, 4.6, 5.2, 'METAL', (.3, .34, .36)); bx(m, s * GX - .5, s * GX + .5, 7.5, 7.9, -7, 7.6, 'METAL', (.3, .34, .36))
        for z in range(-6, 8, 2): lod < 2 and m.cyl((s * GX - .12, 7.32, z), (s * GX + .12, 7.32, z), .2, .2, (10, 6)[lod], 'RUBBER', par=1)
        bar(m, (s * GX, 7.1, -7), (s * GX, 7.2, 9), .035, lod, 'METAL', DARK); bx(m, *sorted((s * 1.4, s * 5.4)), 1.6, 1.75, -9, 6, 'METAL', (.55, .57, .58), skip='d') if 0 else None
    m.cyl((0, 7.0, -7.4), (0, 7.35, -7.4), GX, GX, (32, 16, 8)[lod], 'METAL', YEL); m.cyl((0, 1.6, -7.4), (0, 7.9, -7.4), .4, .4, (12, 8, 4)[lod], 'METAL', GREY)
    bx(m, -6.9, 6.9, 7.9, 8.2, 7.4, 7.8, 'WOOD', tim); stairs(m, (10.6, 0, 2.6), (8, 1.6, 2.6), 2.2, lod); stairs(m, (0, 0, 9.2), (0, 1.6, 6), 3, lod) if 0 else None; rail(m, [(-8, 1.6, 6), (8, 1.6, 6)], 1.1, lod, 2)
    text(m, 'ROPEWAY', 'f', 7.8, 0, 8.55, 1.5, lod, par=30); [m.box((x, 7.7, z), (.5, .05, .1), 'EMISSIVE', WARM, 60) for x in (-6, 0, 6) for z in (-5, 2)] if lod < 2 else None
    sign(m, 'r', 8, 3, 5.4, 4.2, 4.8, 1, 9, 20, .06) if lod < 2 else None
    return m
model('lmgondstation', gondola, 'landmark', 9.4, 12, 13.6, far=MIDFAR, centre=True, boxes=[(0, -2.5, 8, 8.5, -2.5, 1.6), (0, -11, 8, .3, 0, 9), (-8, -2.5, .3, 8.5, 0, 9), (8, -2.5, .3, 8.5, 0, 9)], lights=[(-4, 7.2, 3, 16, 11, 6, 16, .5), (4, 7.2, -3, 16, 11, 6, 16, .5)], tags='hill,mountain,ropeway,lit')
def gondcabin(lod): # hangs from the rope: origin at the grip, cabin floor 5.1 m below
    m = M(); C = (.78, .10, .06); y0, y1 = -5.1, -2.55; W = [(1.0, .0), (1.12, .5), (1.12, 1.35), (.92, 2.25), (.6, 2.5)]; D = [(1.35, 0), (1.5, .5), (1.5, 1.35), (1.25, 2.25), (.9, 2.5)]
    oct_ = lambda w, d, y: [V(x, y, z) for x, z in ((w, -d + .4), (w - .35, -d), (-w + .35, -d), (-w, -d + .4), (-w, d - .4), (-w + .35, d), (w - .35, d), (w, d - .4))]; Rg = [oct_(w, d, y0 + h) for (w, h), (d, _) in zip(W, D)]
    loft(m, Rg[:2], 'METAL', C, smooth=False); loft(m, Rg[1:4], 'GLASS', smooth=False, ends=(False, False)); loft(m, Rg[3:], 'METAL', C, smooth=False)
    for i in range(8): [bar(m, a[i], b[i], .035, lod, 'METAL', WHITE) for a, b in zip(Rg[1:], Rg[2:4])]
    if lod < 2: p = oct_(1.13, 1.51, y0 + .3); q = oct_(1.14, 1.52, y0 + .44); loft(m, [p, q], 'METAL', WHITE, smooth=False, ends=(False, False)); m.poly([v + V(0, -.02, 0) for v in Rg[3]][::-1] if 0 else [V(x, y0 + 2.2, z) for x, z in ((-.5, .9), (.5, .9), (.5, -.9), (-.5, -.9))], 'EMISSIVE', WARM, 14); m.box((0, y0 + 2.6, 0), (.5, .08, .7), 'METAL', GREY)
    m.tube([(0, y1 + .05, 0), (.0, -1.9, 0), (.38, -1.3, 0), (.38, -.35, 0), (0, -.05, 0)], .07, (8, 5, 3)[lod], 'METAL', STEEL); m.box((0, 0, 0), (.1, .1, .35), 'METAL', DARK); [m.box((s * .9, y0 + 2.28, 0), (.03, .03, .8), 'EMISSIVE', WARM, 40) for s in (-1, 1)]
    return m
model('lmgondcabin', gondcabin, 'landmark', 1.2, 1.55, .2, far=(80, 400, 3000), centre=True, boxes=[], tags='hill,mountain,ropeway,hanging')
def excavator(lod): # big face shovel left behind in the quarry
    m = M(); Y = (.80, .50, .10); n = (12, 7, 5)[lod]
    for s in (-1, 1): # tracks
        pr = [(-3.4, .5), (-2.9, .1), (2.9, .1), (3.4, .5), (3.4, 1.0), (2.9, 1.45), (-2.9, 1.45), (-3.4, 1.0)]; extr(m, pr, s * 2.2 - .5, s * 2.2 + .5, 'RUST', (.55, .5, .48)); lod == 0 and [m.cyl((s * 2.2 - .54, .55, z), (s * 2.2 + .54, .55, z), .36, .36, 12, 'RUST', RU) for z in (-2.7, -1.6, -.5, .6, 1.7, 2.8)]
        if lod == 0: [m.box((s * 2.2, y, -2.8 + .35 * k), (.56, .04, .05), 'RUST', (.5, .45, .42)) for k in range(17) for y in (1.47,)]
    bx(m, -1.8, 1.8, .7, 1.4, -1.6, 1.6, 'RUST', RU); m.cyl((0, 1.4, 0), (0, 1.8, 0), 1.5, 1.5, (20, 10, 6)[lod], 'METAL', DARK)
    extr(m, [(-4.2, 1.8), (2.6, 1.8), (2.6, 2.5), (1.0, 2.9), (1.0, 4.2), (-3.9, 4.4), (-4.4, 3.8)], -2.1, 2.1, 'METAL', Y); extr(m, [(-4.3, 1.75), (-3.0, 1.75), (-3.0, 3.6), (-4.7, 3.5)], -2.2, 2.2, 'RUST', RU)
    bx(m, -2.1, -.6, 2.5, 5.0, .4, 2.5, 'METAL', Y); quad(m, 'f', 2.5, -1.95, -.75, 3.3, 4.8, 'GLASS', d=.02); quad(m, 'l', -2.1, .6, 2.3, 3.3, 4.8, 'GLASS', d=.02); quad(m, 'r', -.6, .6, 2.3, 3.6, 4.8, 'GLASS', d=.02)
    if lod < 2: [bx(m, 2.1, 2.14, 2.5 + .3 * k, 2.62 + .3 * k, -3.2, -.6, 'METAL', DARK) for k in range(5)]; m.cyl((1.2, 4.2, -2.4), (1.2, 5.2, -2.4), .13, .13, 8, 'RUST', RU); rail(m, [(-2.0, 4.35, -3.6), (2.0, 4.35, -3.6)], .9, lod, 1.4, 'METAL', DARK, n=2)
    for p, q, w, h in (((.5, 3.0, 1.6), (.5, 7.2, 5.4), .8, 1.0), ((.5, 7.2, 5.4), (.5, 6.2, 8.4), .8, .95), ((.5, 6.6, 7.9), (.5, 1.9, 9.6), .6, .8)): beam(m, p, q, w, h, 'METAL', Y, up=(0, .4, 1))
    for s in (-.55, 1.55): m.cyl((s, 2.6, 2.4), (s, 4.9, 4.5), .17, .17, n, 'METAL', DARK); m.cyl((s, 4.9, 4.5), (s, 6.3, 5.6), .09, .09, n, 'GALV')
    m.cyl((.5, 7.75, 5.3), (.5, 6.9, 7.6), .15, .15, n, 'METAL', DARK); m.cyl((.5, 6.3, 8.35), (.5, 2.1, 10.0), .13, .13, n, 'METAL', DARK)
    extr(m, [(9.0, 2.2), (10.6, 2.1), (11.2, .9), (10.6, .1), (9.4, .05), (9.5, .25), (10.4, .35), (10.8, .95), (10.3, 1.8), (9.1, 1.9)], -.9, 1.9, 'RUST', RU); [bx(m, *sorted((x, x + .1)), .1, 2.1, 9.3, 10.9, 'RUST', RU) for x in (-.95, 1.85) if lod < 2]; [m.box((-.7 + .46 * k, .12, 9.2), (.09, .06, .32), 'RUST', (.6, .55, .5)) for k in range(6) if lod < 2]
    return m
model('lmexcavator', excavator, 'landmark', 2.8, 11.2, 8, far=(100, 500, 3000), centre=True, bevel=.03, boxes=[(0, 0, 2.7, 3.5, 0, 5), (.5, 9.8, 1.5, 1.4, 0, 3)], tags='hill,quarry,vehicle')
def gliderhangar(lod):
    m = M(); X, Z = 12, 8; f = lambda u, v: (-X - .3 + (2 * X + .6) * u, .1 + 6.4 * math.sin(math.pi * (.0 + 1.0 * v)) ** .8, Z * math.cos(math.pi * v)) # round shed lying along x
    n = (18, 10, 6)[lod]; arch = [(-X - .2 + 0, 0)]; rf = lambda x: 6.6 * max(0, 1 - (abs(x) / 12.2) ** 2.4) ** .55
    g = lambda u, v: (12.2 * math.sin((u - .5) * math.pi), max(-.3, rf(12.2 * math.sin((u - .5) * math.pi))), Z - 2 * Z * v); shell(m, g, n, 1, .14, 'SIDING', (.52, .60, .56), 4, ('SIDING', (.60, .62, .60), 4), uv=lambda u, v: (v * 16, u * 30), edge=('METAL', DARK, 0))
    for i in range(n): # back wall
        a, b = [12.2 * math.sin((k / n - .5) * math.pi) for k in (i, i + 1)]
        for t in (0, .1): p = [(b, -.3, -Z + .3 + t), (a, -.3, -Z + .3 + t), (a, max(-.25, rf(a) - .1), -Z + .3 + t), (b, max(-.25, rf(b) - .1), -Z + .3 + t)]; p = p[::-1] if t else p; m.poly(p, 'SIDING', (.70, .70, .66), 4, [(q[0], q[1]) for q in p])
    bx(m, -12.4, 12.4, -2.5, .03, -Z - .2, Z + .8, 'CONCRETE', (.6, .59, .56), skip='d'); [bx(m, *sorted((s * 12.0, s * 9.2)), .05, 3.6, Z + .05, Z + .15, 'SIDING', (.72, .70, .62), 4) for s in (-1, 1)]
    W = WHITE # a glider parked inside, nose to the door
    st = [(-5.6, .04, .1, 1.5), (-3.8, .1, .14, 1.25), (-.8, .16, .2, 1.05), (.6, .32, .42, .98), (2.2, .34, .44, .92), (3.2, .2, .26, .8), (3.5, .03, .03, .74)]; body(m, st if lod < 2 else [st[k] for k in (0, 2, 4, 6)], (16, 8, 5)[lod], W)
    for s in (-1, 1): foil(m, [(s * .1, 1.32, .9, .95, .14), (s * 5.5, 1.5, .8, .7, .1), (s * 8.4, 1.75, .5, .35, .05)], (s, 0, 0), lod, col=W); foil(m, [(s * .02, 2.45, -5.0, .55, .06), (s * 1.3, 2.45, -5.15, .35, .04)], (s, 0, 0), lod, col=W)
    foil(m, [(0, 1.4, -4.5, 1.1, .1), (0, 2.5, -5.0, .75, .08)], (0, 1, 0), lod, col=RED); m.cyl((0, .22, .8), (0, .22, .8) if 0 else (.001, .22, .8), .2, .2, 6, 'RUBBER', par=1) if 0 else wheel(m, 0, .25, 1.0, .25, .12, lod); lod < 2 and loft(m, [[V(rx * math.cos(math.pi * i / 6), y + ry * math.sin(math.pi * i / 6), z) for i in range(7)] for z, rx, ry, y in ((.7, .2, .25, 1.2), (1.4, .28, .36, 1.18), (2.3, .25, .28, 1.12), (2.9, .1, .1, 1.05))], 'GLASS')
    if lod < 2:
        [m.tube([(12.05 * math.sin((k / 12 - .5) * math.pi), max(.03, rf(12.05 * math.sin((k / 12 - .5) * math.pi)) - .3), z) for k in range(13)], .06, 4, 'METAL', GREY) for z in (-5, -1.5, 2, 5.5)]; bx(m, 7.6, 9.8, .03, .9, -7.4, -6.6, 'WOOD', (.45, .33, .22)); [m.cyl((x, .03, -6.9), (x, .9, -6.9), .29, .29, 10, 'METAL', BLUE) for x in (-8.4, -7.7)]; text(m, 'SKY CLUB', 'f', Z, 0, 5.2, .75, lod, 'METAL', (.92, .92, .9), 0, .02, .04) if 0 else None; bx(m, -3.4, 3.4, 5.1, 6.3, Z + .02, Z + .1, 'METAL', (.9, .9, .87)); text(m, 'SORA CLUB', 'f', Z + .1, 0, 5.35, .7, lod, 'METAL', (.05, .25, .45), 0, .0, .02); m.box((0, 5.0, Z + .4), (.8, .05, .1), 'EMISSIVE', WARM, 60)
    return m
model('lmgliderhangar', gliderhangar, 'landmark', 12.5, 8.8, 6.7, far=MIDFAR, centre=True, boxes=[(-11.6, 0, .6, 8, -2.5, 4), (11.6, 0, .6, 8, -2.5, 4), (0, -7.6, 12, .4, -2.5, 6), (-10.6, 8.1, 1.4, .15, 0, 3.6), (10.6, 8.1, 1.4, .15, 0, 3.6), (0, 0, 8.4, 1, 0, 1.8), (0, -2.5, .4, 3.2, 0, 2.4)], lights=[(0, 4.8, 8.8, 14, 10, 6, 13, .4)], tags='hill,airfield,hangar,lit')
# ------------------------------------------------------------ mountains
def groof(m, hx, z0, z1, ye, yr, th, lod, mat, col, par=0, under=None, dx=0, snow=0): # gable roof with its ridge along z; hx, z0, z1 include the overhang
    for s in (-1, 1):
        f = (lambda u, v: (dx + hx - hx * v, ye + (yr - ye) * v, z1 + (z0 - z1) * u)) if s > 0 else (lambda u, v: (dx - hx + hx * v, ye + (yr - ye) * v, z0 + (z1 - z0) * u))
        L = math.hypot(hx, yr - ye); shell(m, f, 1, 1, th, mat, col, par, under, uv=lambda u, v: ((z1 - z0) * u, L * v), smooth=False)
        if snow: g = lambda u, v: V(*f(.012 + .976 * u, .03 + .97 * v)) + V(0, snow + th * 0, 0); shell(m, g, (10, 4, 1)[lod], (4, 2, 1)[lod], snow - .03, 'SNOW', smooth=True)
def gwall(m, side, z, hx, y0, ye, yr, mat, col, par=0, dx=0): p = [(dx - hx, y0), (dx + hx, y0), (dx + hx, ye), (dx, yr), (dx - hx, ye)]; p = p[::-1] if side == 'b' else p; m.poly([(a, y, z) for a, y in p], mat, col, par, [(-a if side == 'b' else a, y) for a, y in p])
TIM = (.42, .29, .19)
def lodge(lod):
    m = M(); bx(m, -13, 13, -2.5, 3.0, -7, 7, 'STONE', (.82, .80, .76), 1); wd = ('SIDING', (.46, .30, .19), 0)
    for s, sd in ((-1, 'l'), (1, 'r')): quad(m, sd, s * 13, -7, 7, 3, 5.0, *wd); [pane(m, sd, s * 13, z - .8, z + .8, 3.5, 4.8, int(z + 9), .04, (.8, .76, .68), lod) for z in (-4.5, 0, 4.5)]; [pane(m, sd, s * 13, z - .6, z + .6, 1.0, 2.2, int(z + 19), .04, (.8, .76, .68), lod) for z in (-3, 3)]
    for sd, z in (('f', 7), ('b', -7)): gwall(m, sd, z, 13, 3, 5.0, 13.0, *wd)
    groof(m, 14.6, -8.6, 9.2, 4.05, 13.35, .3, lod, 'METAL', (.24, .15, .12), 0, ('WOOD', TIM, 0), snow=.38)
    p = [(-5, 3.35), (5, 3.35), (5, 7.6), (0, 10.6), (-5, 7.6)]; m.poly([(x, y, 7.05) for x, y in p], 'CURTAIN', (1, .95, .88), curtain(0, 3, 2), p) # the great window
    for x in (-5, -2.5, 0, 2.5, 5) if lod < 2 else (-5, 5): bx(m, x - .11, x + .11, 3.3, 10.6 - abs(x) * .6, 7.0, 7.22, 'WOOD', TIM)
    if lod < 2: beam(m, (-5, 6.0, 7.14), (5, 6.0, 7.14), .2, .18, 'WOOD', TIM); beam(m, (-5.1, 7.62, 7.14), (0, 10.7, 7.14), .2, .25, 'WOOD', TIM); beam(m, (0, 10.7, 7.14), (5.1, 7.62, 7.14), .2, .25, 'WOOD', TIM)
    for x in (-9, 9): pane(m, 'f', 7, x - 1.3, x + 1.3, 3.5, 5.2, 7 + x, .04, (.8, .76, .68), lod)
    bx(m, -12.8, 12.8, 2.85, 3.05, 7, 9.6, 'WOOD', TIM); rail(m, [(-12.7, 3.05, 7.2), (-12.7, 3.05, 9.5), (12.7, 3.05, 9.5), (12.7, 3.05, 7.2)], 1.05, lod, .9, 'WOOD', TIM, r=.05, n=2); [bx(m, x - .15, x + .15, -1, 2.85, 9.2, 9.5, 'WOOD', TIM) for x in (-12.5, -6, 6, 12.5)] # balcony
    quad(m, 'f', 7, -3, 3, .1, 2.7, 'SHOP', (1, 1, 1), 5, .04); stairs(m, (0, -.2, 10.6), (0, .1, 9.8), 5, lod, rails=False) if 0 else None; [pane(m, 'f', 7, x - 1, x + 1, .9, 2.3, 30 + x, .04, (.8, .76, .68), lod) for x in (-9.5, -5.6, 5.6, 9.5)]
    bx(m, 6.2, 7.8, 6, 15.2, -3, -1.6, 'STONE', (.8, .78, .74), 1); bx(m, 6.0, 8.0, 15.2, 15.45, -3.2, -1.4, 'CONCRETE', GRIME); bx(m, 6.1, 7.9, 15.45, 15.6, -3.1, -1.5, 'SNOW')
    if lod < 2: [bx(m, x - .9, x + .9, .0, .5, 10.1, 10.5, 'WOOD', TIM) for x in (-8, 8)]; [bar(m, (x, 0, 9.75), (x + .25, 1.7, 9.6), .035, lod, 'METAL', c) for x, c in ((4, RED), (4.2, RED), (4.6, BLUE), (4.8, BLUE), (5.2, YEL), (5.4, YEL))]; [m.box((x, 2.5, 7.3), (.09, .16, .09), 'EMISSIVE', WARM, 60) for x in (-3.6, 3.6)]
    text(m, 'YUKI LODGE', 'f', 9.55, 0, 3.25, .62, lod, 'METAL', (.93, .9, .82), 0, .06, .05)
    return m
model('lmskilodge', lodge, 'landmark', 14.6, 10.6, 15.6, far=MIDFAR, centre=True, boxes=[(0, 0, 13, 7, -2.5, 12)], lights=[(-3.6, 2.4, 8.2, 14, 9, 4.5, 13, .3), (3.6, 2.4, 8.2, 14, 9, 4.5, 13, .3), (0, 6, 9.5, 14, 10, 5.5, 14, 1)], tags='mountain,snow,ski,lit')
def lifttower(lod): # ropes run along z at (+-2.6, 10.95)
    m = M(); n = (16, 8, 5)[lod]; bx(m, -1.1, 1.1, -2.5, .3, -1.1, 1.1); m.cyl((0, .2, 0), (0, 11.4, 0), .42, .27, n, 'GALV'); beam(m, (-3.1, 11.45, 0), (3.1, 11.45, 0), .3, .36, 'METAL', (.12, .30, .48))
    for s in (-1, 1): beam(m, (s * 2.6, 11.1, -1.4), (s * 2.6, 11.1, 1.4), .12, .16, 'METAL', (.12, .30, .48)); [m.cyl((s * 2.6 - .05, 11.12, z), (s * 2.6 + .05, 11.12, z), .19, .19, (12, 6, 4)[lod], 'RUBBER', par=1) for z in ((-1.2, -.7, -.2, .3, .8, 1.3) if lod < 2 else (-1, 1))]; lod < 2 and [beam(m, (s * 3.1, 11.65, -.9), (s * 3.1, 11.65, .9), .5, .04, 'GALV'), rail(m, [(s * 3.35, 11.65, -.9), (s * 3.35, 11.65, .9)], .9, lod, 1, 'GALV', n=2)]
    ladder(m, (0, .3, .4), (0, 11.4, .32), (0, 0, 1), lod, cage=False); lod < 2 and quad(m, 'f', .42, -.3, .3, 2.6, 3.4, 'METAL', YEL)
    return m
model('lmlifttower', lifttower, 'landmark', 3.4, 1.5, 12.6, far=(80, 400, 3500), centre=True, boxes=[(0, 0, .5, .5, -2.5, 11.5), (0, 0, 1.1, 1.1, -2.5, .3)], tags='mountain,snow,ski')
def liftchair(lod): # four-seat chair; origin at the rope, seat 3.3 m below, skiers face +z
    m = M(); r = .035; n = (6, 4, 3)[lod]; m.box((0, 0, 0), (.07, .1, .2), 'METAL', DARK); m.tube([(0, 0, 0), (0, -.5, -.35), (0, -2.0, -.42), (0, -2.15, -.35)], .04, n, 'GALV'); m.tube([(-1.05, -3.2, .25), (-1.05, -3.3, -.2), (-1.05, -2.15, -.35), (1.05, -2.15, -.35), (1.05, -3.3, -.2), (1.05, -3.2, .25)], r, n, 'GALV')
    bx(m, -1.0, 1.0, -3.36, -3.26, -.22, .28, 'METAL', (.07, .20, .34)); bx(m, -1.0, 1.0, -3.2, -2.68, -.36, -.28, 'METAL', (.07, .20, .34)); lod < 2 and m.tube([(-1.05, -2.6, -.28), (-.95, -2.75, .38), (.95, -2.75, .38), (1.05, -2.6, -.28)], .025, n, 'METAL', YEL); lod < 2 and [m.tube([(x, -2.75, .38), (x, -3.65, .45), (x + .35, -3.65, .45)], .018, n, 'GALV') for x in (-.6, .25)]
    return m
model('lmliftchair', liftchair, 'landmark', 1.1, .5, .1, far=(50, 250, 1500), centre=True, boxes=[], tags='mountain,snow,ski,hanging')
def gallery(lod): # road along z; open side +x; pieces of 12 m join at z = +-6
    m = M(); c = (.74, .73, .70); xa, xb = -5.5, 5.5; e = (True, True)
    extr(m, [(xa - .8, -2.5), (xa, -2.5), (xa, 5.0), (xa + .5, 5.55), (xb - .3, 5.55), (xb - .3, 5.2), (xb + .9, 5.2), (xb + .9, 6.05), (xa - .8, 7.3)], -6, 6, 'CONCRETE', c, axis='z'); f = lambda u, v: (6.75 - 13.4 * u, 6.1 + 1.27 * u + (.55 if .05 < u < .95 else .03) * (1 if lod < 2 else .8), 6 - 12 * v); grid(m, f, (10, 6, 3)[lod], 1, 'SNOW', smooth=False)
    for z in (-6, 6): N = (10, 6, 3)[lod]; p = [(6.75 - 13.4 * k / N, 6.1 + 1.27 * k / N + (.55 if 0 < k < N else .03) * (1 if lod < 2 else .8)) for k in range(N + 1)]; p = p + [(-6.3, 7.32), (6.4, 6.07)]; ar = [(x, y, z) for x, y in p]; m.poly(ar if z > 0 else ar[::-1], 'SNOW')
    bx(m, xb + .15, xb + .75, -2.5, .85, -6, 6, 'CONCRETE', c, skip='fb')
    for z in (-4, 0, 4): bx(m, xb + .1, xb + .8, .85, 5.25, z - .38, z + .38, 'CONCRETE', c, skip='ud'); lod < 2 and extr(m, [(xb + .1, 5.21), (xb + .1, 4.5), (xb - .7, 5.57)], z - .3, z + .3, 'CONCRETE', c, axis='z')
    if lod < 2:
        bx(m, xb - .2, xb - .14, .45, .75, -6, 6, 'GALV', skip='fb'); [bx(m, xb - .14, xb + .15, .5, .7, z - .06, z + .06, 'GALV') for z in (-5, -3, -1, 1, 3, 5)]; [m.box((-2, 5.47, z), (.12, .06, .75), 'EMISSIVE', (1, .62, .25), 70) for z in (-3, 3)]
        [bx(m, xa, xa + .02, .0, 5.0, z - .02, z + .02, 'METAL', (.22, .21, .2), skip='l') for z in (-2, 2)]; [m.box((xa + .06, 1.0, z), (.04, .1, .06), 'LAMP', (1, .45, .04), 2) for z in (-4, 0, 4)]; m.cyl((xa + .12, 4.6, -6), (xa + .12, 4.6, 6), .06, .06, 6, 'GALV', caps=False)
    else: m.poly([(-2.15, 5.5, -4), (-1.85, 5.5, -4), (-1.85, 5.5, 4), (-2.15, 5.5, 4)], 'EMISSIVE', (1, .62, .25), 24)
    return m
model('lmgallery', gallery, 'landmark', 6.75, 6, 8, far=(100, 500, 3000), centre=True, boxes=[(-5.9, 0, .4, 6, -2.5, 7.3), (5.8, 0, .45, 6, -2.5, .85), (0, 0, 6.3, 6, 5.55, 7.6)] + [(5.95, z, .35, .38, .8, 5.3) for z in (-4, 0, 4)], lights=[(-2, 5.2, 0, 15, 8.5, 3.2, 13, .6)], tags='mountain,road,tile,drive,lit')
def hut(lod):
    m = M(); C = (.60, .09, .06); bx(m, -4.2, 4.2, -2.5, .9, -3.2, 3.2, 'STONE', (.8, .78, .74), 3); bd = ('SIDING', C, 2)
    for s, sd in ((-1, 'l'), (1, 'r')): quad(m, sd, s * 4, -3, 3, .9, 3.2, *bd); pane(m, sd, s * 4, -.7, .7, 1.7, 2.8, 5 + s, .04, WHITE, lod)
    for sd, z in (('f', 3), ('b', -3)): gwall(m, sd, z, 4, .9, 3.2, 6.6, *bd)
    groof(m, 4.9, -3.9, 4.3, 2.5, 6.75, .2, lod, 'METAL', (.2, .22, .24), snow=.42); bx(m, -.55, .55, .9, 2.95, 3.0, 3.06, 'WOOD', (.75, .6, .4)); pane(m, 'f', 3, 1.5, 2.9, 1.7, 2.7, 12, .04, WHITE, lod); pane(m, 'f', 3, -2.9, -1.5, 1.7, 2.7, 22, .04, WHITE, lod); bx(m, -1.6, 1.6, .55, .9, 3.2, 4.9, 'WOOD', TIM); stairs(m, (0, 0, 5.8), (0, .9, 4.9), 1.6, lod, 'WOOD', TIM, False)
    bx(m, -.95, .95, 3.6, 5.5, 3.02, 3.08, 'METAL', (.05, .36, .18)); bx(m, -.2, .2, 3.85, 5.25, 3.08, 3.11, 'METAL', WHITE); bx(m, -.7, .7, 4.35, 4.75, 3.08, 3.112, 'METAL', WHITE)
    m.cyl((2.2, 4.2, -1.5), (2.2, 7.3, -1.5), .16, .16, (10, 6, 4)[lod], 'GALV'); bar(m, (-4.6, -.5, -3.4), (-4.6, 8.5, -3.4), .05, lod); lod < 2 and [bar(m, (-4.6, 8.3 - .4 * k, -4.0), (-4.6, 8.3 - .4 * k, -2.8), .015, lod) for k in range(4)]; m.box((1.0, 3.15, 3.2), (.1, .1, .1), 'EMISSIVE', WARM, 80)
    if lod < 2: # rescue sledge, firewood, ladder on the wall
        [bar(m, (x, .08, 4.2), (x, .08, 6.3), .03, lod, 'METAL', RED) for x in (3.0, 3.7)]; bx(m, 2.95, 3.75, .25, .33, 4.3, 6.0, 'WOOD', (.7, .5, .3)); R = random.Random(6); [m.cyl((-4.05, 1.05 + .22 * j, z), (-4.6, 1.05 + .22 * j, z), .11, .11, 6, 'WOOD', tuple(c * R.uniform(.8, 1.2) for c in (.55, .4, .26)) if 0 else (.5, .37, .25)) for j in range(4) for z in [-2.6 + .23 * k for k in range(7 if lod == 0 else 0)]]
    return m
model('lmrescuehut', hut, 'landmark', 4.9, 5, 8.5, far=SMALL, centre=True, boxes=[(0, 0, 4.2, 3.2, -2.5, 5), (0, 4, 1.6, .9, -1, .9)], lights=[(1.0, 3.0, 3.8, 14, 9, 4, 12, .3)], tags='mountain,snow,small,lit')
def summit(lod): # frame of two leaning steel blades with a double sweep above them; open in the middle, 7.6 m clear
    m = M(); K = (.055, .055, .06); n = (32, 16, 8)[lod]
    rev(m, [(9.5, -2.5), (9.5, .15), (8.2, .15), (8.2, .32), (6.9, .32), (6.9, .49), (0, .49)] if lod < 2 else [(9.5, -2.5), (9.5, .15), (6.9, .49), (0, .49)], n, mat='STONE', col=(.84, .82, .78), par=2, smooth=False)
    for s in (-1, 1): # tapering blades
        R_ = [[(s * 4.75, .4, .55, .75), (s * 4.45, 3.4, .42, .62), (s * 4.3, 6.9, .30, .48)][k] for k in (0, 1, 2)]; loft(m, [[V(x + a, y, z) for a, z in ((-w, d), (w, d * .6), (w, -d * .6), (-w, -d))][::1] for x, y, w, d in R_], 'METAL', K, smooth=False); bx(m, s * 4.75 - .9, s * 4.75 + .9, .3, .75, -1.05, 1.05, 'STONE', (.7, .68, .64), 1)
    for y0, up, L, h, d in ((6.7, .95, 7.2, .55, .62), (5.35, .35, 5.3, .32, .36)): # sweeps rising to their ends
        N = (14, 8, 4)[lod]; Q = [(-L + 2 * L * k / N) for k in range(N + 1)]; Y = lambda x: y0 + up * abs(x / L) ** 2.4; loft(m, [[V(x, Y(x) + a, b) for a, b in ((0, d), (0, -d), (h * (1 + .4 * abs(x / L)), -d * 1.25), (h * (1 + .4 * abs(x / L)), d * 1.25))][::-1] for x in Q], 'METAL', (.62, .09, .045) if L > 6 else K, smooth=True)
    m.tube([(1.15 * math.sin(T * k / (24, 12, 8)[lod]), 4.0 + 1.15 * math.cos(T * k / (24, 12, 8)[lod]), 0) for k in range((24, 12, 8)[lod] + 1)], .09, (8, 5, 3)[lod], 'METAL', (.62, .44, .16)); bar(m, (0, 5.1, 0), (0, 5.4, 0), .03, lod, 'METAL', K) # bronze ring that frames the view
    for x in (-6.6, 6.6): m.box((x, .72, -3.4), (.9, .07, .25), 'WOOD', TIM, 0, .45 * (1 if x > 0 else -1)); m.box((x, .55, -3.4), (.6, .14, .2), 'STONE', (.7, .68, .64), 1, .45 * (1 if x > 0 else -1))
    m.cyl((0, .45, 5.6), (0, 1.35, 5.6), .35, .3, (12, 6, 4)[lod], 'STONE', (.7, .68, .64), 1); m.cyl((0, 1.35, 5.6), (0, 1.43, 5.6), .75, .75, (18, 8, 6)[lod], 'METAL', (.5, .38, .2)); [m.box((s * 5.9, .62, 1.6), (.12, .13, .12), 'EMISSIVE', WARM, 50) for s in (-1, 1)]
    if lod < 2: R = random.Random(9); [m.cyl((7.4 + r_ * 0, .3 + y, -.6), (7.4, .3 + y + h, -.6), w, w * .85, 7, 'ROCK', smooth=False) for y, h, w, r_ in ((0, .25, .55, 0), (.25, .2, .42, 0), (.45, .17, .3, 0), (.62, .13, .2, 0))]
    return m
model('lmsummit', summit, 'landmark', 9.5, 9.5, 8.5, far=MIDFAR, centre=True, boxes=[(-4.75, 0, .9, 1.05, -2.5, 7), (4.75, 0, .9, 1.05, -2.5, 7), (0, 5.6, .7, .7, 0, 1.4)], lights=[(-5.6, 1.1, 1.8, 12, 7, 3, 11, .3), (5.6, 1.1, 1.8, 12, 7, 3, 11, .3)], tags='mountain,view,lit')
DR = 150.; DF = math.asin(60 / DR) # the crest is an arc of radius 150 m about (0, 150), bulging towards -z, the reservoir side
def dam(lod):
    m = M(); D = lambda x, d: V((DR - d) * math.sin(x), 0, DR - (DR - d) * math.cos(x)); n = (48, 24, 8)[lod]; cc = (.76, .75, .71); PT = lambda f, d, y: D(f, d) + V(0, y, 0); F = lambda k, n: -DF + 2 * DF * k / n
    def strip(prof, mat, col, par=0, k0=0, k1=None, smooth=False, n=n, ends=False, uvs=None): # profile (d downstream, y) swept along the arc; runs up the downstream side
        for k in range(k0, n if k1 is None else k1):
            a, b = F(k, n), F(k + 1, n); L = 0
            for p, q in zip(prof, prof[1:]): l = math.hypot(q[0] - p[0], q[1] - p[1]); U = [(a * DR, L), (b * DR, L), (b * DR, L + l), (a * DR, L + l)]; L += l; m.poly([PT(a, *p), PT(b, *p), PT(b, *q), PT(a, *q)], mat, col, par, U, smooth)
        if ends: [m.poly((q := [PT(f, *p) for p in prof])[::s], mat, col, par) for f, s in ((-DF, 1), (DF, -1))]
    face = [(29.5, -6), (28, 0), (16.5, 21), (8.4, 36), (4.7, 40.5), (4.7, 43.6)]; strip(face, 'CONCRETE', cc, smooth=False); strip([(-4.7, 43.6), (-4.7, -6)], 'CONCRETE', cc)
    crest = [(4.7, 43.6), (5.4, 44.0), (5.4, 45.95), (4.6, 45.95), (4.6, 45.18), (4.05, 45.18), (4.05, 45), (-4.05, 45), (-4.05, 45.18), (-4.6, 45.18), (-4.6, 45.95), (-5.4, 45.95), (-5.4, 44.0), (-4.7, 43.6)] if lod < 2 else [(4.7, 43.6), (5.4, 44), (5.4, 45.95), (4.6, 45.95), (4.6, 45), (-4.6, 45), (-4.6, 45.95), (-5.4, 45.95), (-4.7, 43.6)]
    i = 6 if lod < 2 else 4; strip(crest[:i + 1], 'CONCRETE', (.84, .83, .79)); strip(crest[i:i + 2], 'CONCRETE', (.24, .24, .245)); strip(crest[i + 1:], 'CONCRETE', (.84, .83, .79)); full = face + crest[1:] + [(-4.7, -6)]
    for f, s in ((-DF, 1), (DF, -1)): m.poly([PT(f, *p) for p in full][::s], 'CONCRETE', cc)
    if lod < 2: # joints between the blocks, centre line, drains
        for k in range(1, 12): f = F(k, 12); w = .07 / DR; [m.poly([PT(f - w, p[0] + .03, p[1] + .02), PT(f + w, p[0] + .03, p[1] + .02), PT(f + w, q[0] + .03, q[1] + .02), PT(f - w, q[0] + .03, q[1] + .02)], 'METAL', (.24, .23, .21)) for p, q in zip(face[1:], face[2:])]
        for k in range(0, 30): a, b = F(k + .2, 30), F(k + .75, 30); m.poly([PT(a, .07, 45.02), PT(b, .07, 45.02), PT(b, -.07, 45.02), PT(a, -.07, 45.02)], 'METAL', (.85, .85, .82))
        strip([(21.8, 11.45), (23.3, 11.45), (23.3, 11.7), (21.5, 11.7)], 'CONCRETE', cc); strip([(13.6, 26.3), (15, 26.3), (15, 26.55), (13.4, 26.55)], 'CONCRETE', cc); [rail(m, [PT(F(k, 12), d, y) for k in range(13)], 1.0, lod, 3.3, n=2) for d, y in ((23.2, 11.7), (14.9, 26.55))] # inspection walks
    # three spillway gates in the middle with water running down
    for k in (-1, 0, 1):
        f = k * 9.5 / DR; w = 3.6 / DR; fa = [(8.6, 35.8), (4.9, 40.3), (4.9, 42.9)]
        for q in (-1, 1): g = f + q * (w + .45 / DR); a, b = g - .45 / DR, g + .45 / DR; p = [(17.2, 20.5), (17.2, 22.6), (10.8, 37), (7.8, 42.6), (4.6, 43.4), (4.6, 38)]; A, B = [[PT(e, *c) for c in p] for e in (a, b)]; m.poly(A[:: 1], 'CONCRETE', (.8, .79, .75)); m.poly(B[::-1], 'CONCRETE', (.8, .79, .75)); [m.poly([A[i], B[i], B[i + 1], A[i + 1]], 'CONCRETE', (.8, .79, .75)) for i in range(5)]
        m.poly([PT(f - w, 5.0, 40.4), PT(f + w, 5.0, 40.4), PT(f + w, 4.9, 43.2), PT(f - w, 4.9, 43.2)], 'METAL', (.55, .07, .04)); lod < 2 and [beam(m, PT(f - w, 5.15, y), PT(f + w, 5.15, y), .2, .22, 'METAL', (.45, .06, .04)) for y in (41, 41.9, 42.8)]
        fl = [(29.9, -5.6), (28.35, .2), (16.85, 21.2), (8.75, 36.2), (5.1, 40.35)]; N = (4, 2, 1)[lod]; L = 0
        for p, q in list(zip(fl, fl[1:]))[::-1]: l = math.hypot(q[0] - p[0], q[1] - p[1]); [m.poly([PT(f - w + 2 * w * e / N, *p), PT(f - w + 2 * w * (e + 1) / N, *p), PT(f - w + 2 * w * (e + 1) / N, *q), PT(f - w + 2 * w * e / N, *q)], 'FALLS', (1, 1, 1), 0, [(e * 7.2 / N, L + l), ((e + 1) * 7.2 / N, L + l), ((e + 1) * 7.2 / N, L), (e * 7.2 / N, L)]) for e in range(N)]; L += l
    # gate houses on the downstream side of the crest, power house at the foot
    for s in (-1, 1): # gate towers
        c = D(s * 17.5 / DR, 7.4); o = M(); bx(o, -2.3, 2.3, 41, 50.6, -2, 2, 'CONCRETE', (.86, .85, .8)); bx(o, -2.8, 2.8, 50.6, 51, -2.5, 2.5, 'METAL', (.24, .36, .34)); extr(o, [(-2, 41), (2, 41), (-2, 34.5)], -2.3, 2.3, 'CONCRETE', cc); quad(o, 'f', 2, -1.6, 1.6, 47.4, 49.6, 'HOUSEWIN', par=housewin(3.2, 2.2, 5 + s), d=.03, local=True); quad(o, 'b', -2, -1.6, 1.6, 47.4, 49.6, 'HOUSEWIN', par=housewin(3.2, 2.2, 8 + s), d=.03, local=True); quad(o, 'b', -2, -.6, .6, 45.2, 47.2, 'METAL', DARK, d=.03); m.add(o, tuple(c), -s * 17.5 / DR)
    bx(m, -14, 14, -4, 9, 33, 45, 'CONCRETE', (.82, .81, .77)); bx(m, -14.5, 14.5, 9, 9.5, 32.5, 45.5, 'METAL', (.24, .36, .34)); [quad(m, 'f', 45, -11.4 + k * 4.6, -8.2 + k * 4.6, 3, 7.4, 'CURTAIN', (1, 1, 1), curtain(7, 3, 2), .04) for k in range(5)]; quad(m, 'r', 14, 36, 41, 0, 5, 'METAL', (.3, .42, .4), d=.04); lod < 2 and [trafo(m, 18.5, 39, lod, 1)]
    if lod < 2:
        for k in range(8): f = F(k + .5, 8); p = PT(f, 4.9, 45.9); q = PT(f, 2.9, 50); m.cyl(p, p + V(0, 4.0, 0), .09, .06, (8, 5)[lod], 'GALV'); bar(m, p + V(0, 4, 0), q + V(0, .1, 0), .05, lod, 'GALV'); m.box(tuple(q), (.3, .06, .16), 'METAL', DARK, 0, -f); m.box(tuple(q - V(0, .08, 0)), (.24, .025, .12), 'EMISSIVE', (1, .7, .36), 100, -f)
    return m
def dambox(a, b, d, y0, y1): P = [((DR - e) * math.sin(f), DR - (DR - e) * math.cos(f)) for f in (a * DF, b * DF) for e in (-4.7, d)]; xs, zs = [p[0] for p in P], [p[1] for p in P]; return ((min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2, (max(xs) - min(xs)) / 2, (max(zs) - min(zs)) / 2, y0, y1)
model('lmdam', dam, 'landmark', 62, 45.5, 51, far=FAR, centre=True, boxes=[dambox(-1 + .4 * k, -.6 + .4 * k, *q) for k in range(5) for q in ((27, -6, 20), (13, 20, 43.6))] + [(0, 39, 14, 6, -4, 9.5)], lights=[(p[0], 49.6, p[2], 26, 17, 8, 24, .4) for p in [((DR - 2.9) * math.sin(f), 0, DR - (DR - 2.9) * math.cos(f)) for f in [DF * k for k in (-.625, -.125, .375, .875)]]], tags='mountain,dam,drive,water,lit')
# ------------------------------------------------------------ lake and rivers
def boathouse(lod): # stands in the shallows, the lake lies towards +z, water about 0.6 m below ground level
    m = M(); wd = ('SIDING', (.42, .33, .25), 0); inn = ('SIDING', (.48, .38, .28), 2)
    for x in (-6, -2, 2, 6): [bx(m, x - .16, x + .16, -4, .3, z - .16, z + .16, 'WOOD', (.22, .18, .15)) for z in (-4, 0, 4, 10.6)]
    bx(m, -6.4, -3.2, .3, .5, -5, 11, 'WOOD', TIM); bx(m, 3.2, 6.4, .3, .5, -5, 11, 'WOOD', TIM); bx(m, -3.2, 3.2, .3, .5, -5, -3, 'WOOD', TIM)
    for s, sd in ((-1, 'l'), (1, 'r')): holes(m, sd, s * 6, -5, 5, .5, 3.5, [(-3, -1.4, 1.5, 2.7), (1.4, 3, 1.5, 2.7)], .15, *wd, inn, lod); lod < 2 and [quad(m, sd, s * 6, a, a + 1.6, 1.5, 2.7, 'HOUSEWIN', par=housewin(1.6, 1.2, 4 + s), d=-.08, local=True) for a in (-3, 1.4)]
    holes(m, 'b', -5, -6, 6, .5, 3.5, [(-1, 1, .5, 2.7)], .15, *wd, inn, lod); holes(m, 'f', 5, -6, 6, .5, 3.5, [(-3.4, 3.4, .5, 3.0)], .15, *wd, inn, lod)
    for sd, z in (('f', 5), ('b', -5)): gwall(m, sd, z, 6, 3.5, 3.5, 6.6, *wd); gwall(m, 'b' if sd == 'f' else 'f', z - (.15 if sd == 'f' else -.15), 6, 3.5, 3.5, 6.6, *inn)
    groof(m, 6.9, -5.8, 6.2, 3.0, 6.75, .16, lod, 'KAWARA', (.25, .30, .33), 1, ('WOOD', TIM, 0)); m.cyl((0, 6.78, -5.8), (0, 6.78, 6.2), .13, .13, (8, 5, 3)[lod], 'KAWARA', (.2, .24, .27)); m.box((0, 3.6, 5.5), (.1, .15, .1), 'EMISSIVE', WARM, 70)
    for x, z, c in ((0, 1.5, RED), (4.8, 8.5, (.9, .88, .8))): # rowing boats
        S = [(-2.0, .45, .0), (-1.2, .62, 0), (.4, .66, 0), (1.6, .4, .06), (2.2, .04, .2)]; y = -.55 if x == 0 else .52
        P = [[V(x - w, y + .62 + l, z + d), V(x - w * .7, y + .08 + l, z + d), V(x + w * .7, y + .08 + l, z + d), V(x + w, y + .62 + l, z + d)] for d, w, l in S]; Q = [[p + V((x - p.x) * .1, .05 if i in (1, 2) else 0, 0) for i, p in enumerate(r)] for r in P]
        for a, b, e, g in zip(P, P[1:], Q, Q[1:]): [m.poly([a[i], b[i], b[i + 1], a[i + 1]][::-1], 'METAL', c) for i in range(3)]; [m.poly([e[i], g[i], g[i + 1], e[i + 1]], 'WOOD', (.55, .42, .28)) for i in range(3)]; [m.poly([a[i], b[i], g[i], e[i]][:: 1 if i == 0 else -1], 'WOOD', TIM) for i in (0, 3)]
        m.poly(P[0], 'METAL', c); m.poly(Q[0][::-1], 'WOOD', TIM); lod < 2 and [bx(m, x - .55, x + .55, y + .42, y + .47, z + d - .13, z + d + .13, 'WOOD', TIM) for d in (-1.1, .3)]
    rail(m, [(-6.3, .5, 5.1), (-6.3, .5, 10.9), (-3.3, .5, 10.9)], .95, lod, 1.5, 'WOOD', TIM, r=.045, n=2); lod < 2 and [m.cyl((x, .5, 10.7), (x, .85, 10.7), .1, .12, 8, 'WOOD', TIM) for x in (3.5, 6.1)]; lod == 0 and [m.cyl((6.12, 1.9, z), (6.2, 1.9, z), .33, .33, 14, 'METAL', (.9, .35, .1)) for z in (0,)]; bx(m, -6, 6, -2.5, .28, -5.6, -4.6, 'STONE', (.8, .78, .74), 3)
    return m
model('lmboathouse', boathouse, 'landmark', 6.9, 11, 6.9, far=(100, 500, 3000), centre=True, boxes=[(-6, 0, .3, 5, -2.5, 4), (6, 0, .3, 5, -2.5, 4), (0, -5, 6, .4, -2.5, 4), (-4.8, 3, 1.6, 8, -2.5, .5), (4.8, 3, 1.6, 8, -2.5, .5)], lights=[(0, 3.3, 5.9, 13, 8, 4, 12, .3)], tags='lake,water,wood,lit')
def swan(lod): # floats: y = 0 is the water line; bow +z
    m = M(); n = (16, 9, 6)[lod]; W = (.92, .92, .90); R_ = lambda z, w, h, y: [V(w * math.cos(T * i / n), y + h * math.sin(T * i / n), z) for i in range(n)]
    loft(m, [R_(-1.55, .12, .12, .95), R_(-1.25, .5, .32, .62), R_(-.6, .78, .5, .30), R_(.4, .8, .5, .25), R_(1.05, .55, .42, .3), R_(1.35, .15, .15, .4)], 'METAL', W)
    nk = [((0, .45, 1.05), .24), ((0, 1.0, 1.42), .19), ((0, 1.55, 1.38), .15), ((0, 2.0, 1.12), .13), ((0, 2.32, 1.2), .15), ((0, 2.36, 1.42), .15), ((0, 2.28, 1.6), .08)]; m2 = (10, 6, 4)[lod]
    ds = [(V(*nk[min(k + 1, 6)][0]) - V(*nk[max(k - 1, 0)][0])).normalized() for k in range(7)]; loft(m, [[V(*c) + V(1, 0, 0) * r * math.cos(T * i / m2) + d.cross(V(1, 0, 0)) * r * math.sin(T * i / m2) for i in range(m2)] for (c, r), d in zip(nk, ds)], 'METAL', W)
    m.cyl((0, 2.28, 1.58), (0, 2.18, 1.84), .08, .02, m2, 'METAL', OR); [m.box((s * .125, 2.42, 1.44), (.02, .035, .035), 'METAL', (.03, .03, .03)) for s in (-1, 1)]
    for s in (-1, 1): # folded wings are the sides of the cabin
        p = [(-1.75, 1.15), (-.9, .55), (.5, .5), (.85, .8), (.3, 1.15), (-.7, 1.3)]; q = [(s * (.86 if y < 1 else .8), y, z) for z, y in p]; i = [(x - s * .07, y, z) for x, y, z in q]; r = -1 if s > 0 else 1; m.poly(q[::r], 'METAL', W); m.poly(i[::-r], 'METAL', W); [m.poly([q[k], q[(k + 1) % 6], i[(k + 1) % 6], i[k]][::r] if 0 else [i[k], i[(k + 1) % 6], q[(k + 1) % 6], q[k]][::r], 'METAL', W) for k in range(6)]; [bar(m, (s * .68, .7, z), (s * .68, 1.9, z), .025, lod, 'METAL', WHITE) for z in (-.8, .6)]
    f = lambda u, v: (-.85 + 1.7 * u, 1.9 + .2 * math.sin(math.pi * u), .85 - 1.9 * v); shell(m, f, (6, 3, 2)[lod], 1, .05, 'METAL', (.86, .34, .42)); bx(m, -.6, .6, .72, .84, -.75, -.3, 'METAL', (.2, .4, .6)); bx(m, -.6, .6, .84, 1.3, -.85, -.76, 'METAL', (.2, .4, .6))
    return m
model('lmswan', swan, 'landmark', .9, 1.9, 2.5, far=(40, 220, 1200), centre=True, boxes=[(0, 0, .85, 1.5, -.3, 2)], tags='lake,water,boat,small')
def footbridge(lod): # crosses along x, 48 m between the towers, deck 1.8 m wide with its top at ground level at the ends
    m = M(); L = 24; Y = lambda x: .05 - 0 * x + -.9 * (1 - (x / L) ** 2) * 1.0 + 1.5 * (1 - (x / L) ** 2) * .0; cab = lambda x: 1.35 + 7.0 * (x / L) ** 2; tim = (.40, .30, .22); n = (32, 12, 4)[lod]
    for s in (-1, 1):
        x = s * L; bx(m, *sorted((x - s * .8, x + s * 5)), -5, .04, -1.9, 1.9, 'STONE', (.8, .78, .74), 1); bx(m, *sorted((x + s * 8.4, x + s * 11)), -2.5, .9, -1.9, 1.9, 'CONCRETE', GRIME)
        for z in (-1.35, 1.35): beam(m, (x, 0, z * 1.25), (x, 8.9, z), .42, .42, 'WOOD', (.33, .10, .06), up=(1, 0, 0)); bar(m, (x, 8.4, z), (x + s * 9.5, .8, z), .05, lod, 'GALV'); bx(m, x - .3, x + .3, 8.9, 9.05, z - .3, z + .3, 'METAL', (.3, .36, .34))
        for y in (3.6, 8.3): beam(m, (x, y, -1.5), (x, y, 1.5), .3, .34, 'WOOD', (.33, .10, .06))
    for z in (-1.35, 1.35): m.tube([(-L + 2 * L * k / n, cab(-L + 2 * L * k / n), z) for k in range(n + 1)], .05, (6, 4, 3)[lod], 'GALV')
    for k in range(n):
        a, b = -L + 2 * L * k / n, -L + 2 * L * (k + 1) / n; [m.poly(p, 'WOOD', tim) for p in ([(a, Y(a), .9), (b, Y(b), .9), (b, Y(b), -.9), (a, Y(a), -.9)], [(a, Y(a) - .12, -.9), (b, Y(b) - .12, -.9), (b, Y(b) - .12, .9), (a, Y(a) - .12, .9)])]
        for z in (-.95, .95): beam(m, (a, Y(a) - .1, z), (b, Y(b) - .1, z), .1, .24, 'WOOD', tim, caps=False); bar(m, (a, Y(a) + 1.05, z), (b, Y(b) + 1.05, z), .022, lod, 'GALV'); lod < 2 and [bar(m, (a, Y(a) + h, z), (b, Y(b) + h, z), .012, lod, 'GALV') for h in ((.3, .55, .8) if lod == 0 else (.5,))]; 0 < k and lod < 2 and bar(m, (a, Y(a) - .1, z), (a, cab(a), z * 1.42), .016, lod, 'GALV')
        lod == 0 and [bx(m, a + (b - a) * j / 5 - .012, a + (b - a) * j / 5 + .012, Y(a + (b - a) * j / 5) - .01, Y(a + (b - a) * j / 5) + .012, -.88, .88, 'METAL', (.09, .07, .06), skip='dfb') for j in range(5)]
    [m.box((s * (L - .3), 3.2, 0), (.12, .16, .12), 'EMISSIVE', WARM, 60) for s in (-1, 1)]
    return m
model('lmfootbridge', footbridge, 'landmark', 35, 2, 9.1, far=(120, 600, 3500), centre=True, boxes=[(s * 24, z, .4, .4, -5, 9) for s in (-1, 1) for z in (-1.6, 1.6)] + [(0, 0, 24, .95, -1.1, -.4), (-33.7, 0, 1.3, 1.9, -2.5, .9), (33.7, 0, 1.3, 1.9, -2.5, .9)], lights=[(-23.4, 3.0, 0, 11, 7, 3.4, 10, .3), (23.4, 3.0, 0, 11, 7, 3.4, 10, .3)], tags='river,lake,bridge,lit')
def pavilion(lod): # six-sided pavilion on posts in the lake; the footway comes from the shore at -z
    m = M(); r = 4.2; H = [T * (k + .5) / 6 for k in range(6)]; C = lambda q, y, k: V(q * math.cos(H[k % 6]), y, q * math.sin(H[k % 6])); red = ('WOOD', (1, 1, 1), 1)
    m.poly([C(r + .7, .5, k) for k in range(6)][::-1], 'WOOD', TIM); m.poly([C(r + .7, .28, k) for k in range(6)], 'WOOD', TIM); [m.poly([C(r + .7, .28, k + 1), C(r + .7, .28, k), C(r + .7, .5, k), C(r + .7, .5, k + 1)], 'WOOD', TIM) for k in range(6)]
    for k in range(6):
        c, p = C(r, 0, k), C(r - .4, 0, k); m.cyl((c.x, .5, c.z), (c.x, 3.5, c.z), .13, .12, (10, 6, 4)[lod], *red); m.cyl((p.x, -4, p.z), (p.x, .3, p.z), .16, .16, (8, 5, 3)[lod], 'CONCRETE', GRIME); a, b = C(r, 3.3, k), C(r, 3.3, k + 1); beam(m, a, b, .16, .24, *red); lod < 2 and beam(m, C(r, 2.95, k), C(r, 2.95, k + 1), .08, .1, *red)
        if k != 4: rail(m, [C(r + .45, .5, k), C(r + .45, .5, k + 1)], .85, lod, 1.1, *red, r=.045, n=2)
        for t0, t1 in ((0, .5), (.5, 1)) if lod < 2 else ((0, 1),): # roof with a sweep: three rings, corners turned up
            E = lambda q, t: C(q, 0, k).lerp(C(q, 0, k + 1), t); up = lambda q, t: .42 * abs(2 * t - 1) ** 2 * (q / 5.6) ** 2; Y = {5.7: 3.15, 3.6: 4.15, 1.4: 5.35, .25: 6.5}; qs = [5.7, 3.6, 1.4, .25] if lod < 2 else [5.7, 2.4, .25]; Y[2.4] = 4.75
            for q0, q1 in zip(qs, qs[1:]): P = [E(q0, t1) + V(0, Y[q0] + up(q0, t1), 0), E(q0, t0) + V(0, Y[q0] + up(q0, t0), 0), E(q1, t0) + V(0, Y[q1] + up(q1, t0), 0), E(q1, t1) + V(0, Y[q1] + up(q1, t1), 0)]; m.poly(P, 'KAWARA', (.20, .33, .30), 1, [(t1 * q0, -q0), (t0 * q0, -q0), (t0 * q1, -q1), (t1 * q1, -q1)][::1])
            a, b = [E(5.7, t) + V(0, Y[5.7] + up(5.7, t), 0) for t in (t0, t1)]; d = V(0, .16, 0); m.poly([b - d, a - d, a, b], 'WOOD', TIM); m.poly([a - d, b - d, V(0, 4.6, 0)], 'WOOD', (.50, .36, .24))
        if lod < 2: q = [C(5.7, 3.62, k), C(3.6, 4.32, k), C(1.4, 5.40, k), C(.25, 6.5, k)]; m.tube(q, .09, (7, 4)[lod], 'KAWARA', (.16, .27, .25)); m.box(tuple(C(r + .75, 2.95, k)), (.09, .13, .09), 'SHOJI', (1, .8, .55), 40)
    m.cyl((0, 6.4, 0), (0, 7.2, 0), .28, .05, (10, 6, 4)[lod], 'METAL', (.62, .45, .16)); bx(m, -.9, .9, .3, .48, -16, -3.9, 'WOOD', TIM); [bx(m, s * .75 - .1, s * .75 + .1, -4, .3, z - .1, z + .1, 'WOOD', (.25, .2, .17)) for z in (-15, -11.5, -8) for s in (-1, 1)]; [rail(m, [(s * .85, .48, -16), (s * .85, .48, -4.4)], .8, lod, 1.8, *red, r=.045, n=2) for s in (-1, 1)]; bx(m, -.8, .8, .75, .82, .3, 1.1, 'WOOD', TIM); bx(m, -.6, .6, .5, .75, .5, .9, 'WOOD', TIM); m.box((0, 4.0, 0), (.22, .3, .22), 'SHOJI', (1, .8, .55), 50)
    return m
model('lmpavilion', pavilion, 'landmark', 5.7, 16, 7.2, far=(100, 500, 3000), centre=True, boxes=[(0, 0, 4.2, 4.2, -4, .5), (0, -10, .9, 6, -4, .5)], lights=[(0, 3.6, 0, 16, 9.5, 4.5, 14, .5)], tags='lake,water,trad,view,lit')
# ------------------------------------------------------------ city and suburb
def ovl(a, b, t, e=2.6): c, s = math.cos(t), math.sin(t); return (a * math.copysign(abs(c) ** (2 / e), c), -b * math.copysign(abs(s) ** (2 / e), s))
def stadium(lod): # tunnels 12 m wide and 5.6 m high lead through the stands at the front and the back
    m = M(); n = (96, 48, 16)[lod]; AN = lambda i: T / 4 * round(4 * i / n) + math.copysign(T / 96, i - n / 4 * round(4 * i / n)) if abs(i - n / 4 * round(4 * i / n)) == 1 and lod == 1 else T * i / n; A = lambda s: (60 + s, 42 + s * 1.12); OPEN = {n // 4 - 1, n // 4, 3 * n // 4 - 1, 3 * n // 4} if lod < 2 else set()
    def ring(prof, mat, col, par=0, skip=(), smooth=False, flip=False): # profile (s outwards, y), faces look to the left of the profile seen from the pitch
        for (s0, y0), (s1, y1) in zip(prof, prof[1:]):
            for i in range(n):
                if i in skip: continue
                a, b = AN(i), AN(i + 1); p = [ovl(*A(s0), a), ovl(*A(s0), b), ovl(*A(s1), b), ovl(*A(s1), a)]; q = [(p[0][0], y0, p[0][1]), (p[1][0], y0, p[1][1]), (p[2][0], y1, p[2][1]), (p[3][0], y1, p[3][1])]; mt = mat(i, s0) if callable(mat) else (mat, col, par); l = 78 * T * i / n, 78 * T * (i + 1) / n; uv = [(l[0], y0), (l[1], y0), (l[1], y1), (l[0], y1)]; m.poly(q if flip else q[::-1], *mt, uv if flip else uv[::-1], smooth)
    SEAT = lambda i, s: ('METAL', (.05, .20, .50) if (i // (4, 2, 1)[lod] + int(s / 5)) % 5 else (.82, .84, .86), 0)
    low, up = [], []; k0, k1 = (12, 3, 1)[lod], (13, 3, 1)[lod]
    for k in range(k0): low += [(11 * k / k0, 1.3 + 5 * k / k0), (11 * k / k0, 1.3 + 5 * (k + 1) / k0)] if lod == 0 else [(11 * k / k0, 1.3 + 5 * k / k0)]
    for k in range(k1): up += [(11.5 + 11 * k / k1, 8.8 + 8 * k / k1), (11.5 + 11 * k / k1, 8.8 + 8 * (k + 1) / k1)] if lod == 0 else [(11.5 + 11 * k / k1, 8.8 + 8 * k / k1)]
    low.append((11, 6.3)); up.append((22.5, 16.8)); ring(low[::1], SEAT, None, skip=OPEN); ring(up, SEAT, None); lod < 2 and ring([(0, 0), (0, 1.3)], 'CONCRETE', (.9, .9, .88), skip=OPEN, flip=False)
    if lod < 2: ring([(11.5, 7.2), (11.5, 8.8)], 'METAL', (.85, .86, .88)); lod < 2 and ring([(11, 6.3), (14, 6.32)], 'CONCRETE', GRIME, skip=OPEN); lod < 2 and ring([(14, 6.3), (14, 7.25)], 'CONCRETE', (.3, .3, .3), skip=OPEN); lod < 2 and ring([(14, 7.2), (11.5, 7.2)], 'CONCRETE', GRIME)
    ring([(22.5, 16.8), (25, 16.85)], 'CONCRETE', GRIME) if lod < 2 else None
    # outside: glazed concourse below, a skin of upright fins above
    ring([(25, 0), (25, 5.7)], 'CURTAIN', (1, 1, 1), curtain(7, 11, 2), skip=OPEN, flip=True); lod < 2 and ring([(25, 5.7), (25.4, 6.4)], 'METAL', (.8, .82, .84), flip=True); ring([(25.4, 6.4 if lod < 2 else 5.7), (25.4, 19.6 if lod < 2 else 22)], 'CURTAIN', (.85, .92, 1), curtain(2, 12, 0), flip=True); lod < 2 and ring([(25.4, 19.6), (25, 22)], 'METAL', (.85, .87, .89), flip=True)
    if lod == 0:
        for i in range(0, n): x, z = ovl(*A(25.1), T * i / n); x1, z1 = ovl(*A(26.6), T * i / n); x2, z2 = ovl(*A(28), T * i / n); beam(m, (x1, 6.5, z1), (x2 * .985, 21.6, z2 * .985), .28, .7, 'METAL', (.86, .88, .9), up=(x1 - x, 0, z1 - z), caps=False)
    if lod < 2: # tunnel walls, ceiling, side walls of the lower stand
        for sg in (1, -1):
            for i in (n // 4 - 1, n // 4 + 1):
                i_ = i if sg > 0 else i + n // 2; P = [ovl(*A(s), AN(i_)) for s in (0, 11, 25)]; right = P[0][0] > 0
                for (a, h0), (b, h1) in zip(zip(P, (1.3, 6.3, 7.2)), list(zip(P, (1.3, 6.3, 7.2)))[1:]): q = [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], h1, b[1]), (a[0], h0, a[1])]; m.poly(q if right == (sg > 0) else q[::-1], 'CONCRETE', (.8, .79, .76))
            c = [ovl(*A(s), AN(n // 4 + d + (0 if sg > 0 else n // 2))) for s, d in ((14, -1), (14, 1), (25, 1), (25, -1))]; m.poly([(x, 5.72, z) for x, z in c][::-1 if 0 else 1], 'CONCRETE', (.6, .6, .58)); m.poly([(x, 7.2, z) for x, z in c][::-1], 'CONCRETE', (.6, .6, .58)) if 0 else None
            bx(m, -9, 9, 5.72, 7.2, *sorted((sg * 57.9, sg * 58.2)), 'METAL', (.05, .20, .50)); text(m, 'NEON ARENA', 'f' if sg > 0 else 'b', sg * 72.6, 0, 7.8, 3.2, lod, par=40, d=.4, th=.3)
    else: text(m, 'NEON ARENA', 'f', 72.6, 0, 7.8, 3.2, lod, par=40, d=.4)
    # roof ring: white membrane, lit from below at its inner edge
    rs = [(27, 22), (20, 25.2), (12, 26.4), (4.5, 25.8)] if lod < 2 else [(27, 22), (14, 26.2), (4.5, 25.8)]; ring(rs, 'METAL', (.88, .89, .9), smooth=True, flip=True); ring([(4.5, 25.2), (14, 25.0), (25, 21.4)] if lod < 2 else [(4.5, 25.2), (25, 21.4)], 'METAL', (.62, .64, .66), smooth=True, flip=True) ; ring([(4.5, 25.2), (4.5, 25.8)], 'METAL', (.9, .9, .92)); ring([(5.0, 25.13), (5.9, 25.11)], 'EMISSIVE', COOL, 40, flip=True)
    if lod < 2: [beam(m, (*(lambda p: (p[0], 16.8, p[1]))(ovl(*A(23.8), T * i / n)),), (*(lambda p: (p[0], 25, p[1]))(ovl(*A(13), T * i / n)),), .35, .5, 'METAL', (.8, .82, .84), caps=False) for i in range(2, n, (6, 3)[lod])]
    # pitch
    m.poly([(x, .04, z) for x, z in [ovl(60, 42, T * i / n) for i in range(n)]], 'CONCRETE', (.50, .17, .11)); K = 12
    for k in range(K if lod < 2 else 1): a, b = -50 + 100 * k / K, -50 + 100 * (k + 1) / K; a, b = (a, b) if lod < 2 else (-50, 50); m.poly([(a, .07, 32), (b, .07, 32), (b, .07, -32), (a, .07, -32)], 'CONCRETE', (.12, .26, .06) if k % 2 else (.16, .32, .08))
    if lod < 2:
        ln = lambda x0, x1, z0, z1: m.poly([(x0, .10, z1), (x1, .10, z1), (x1, .10, z0), (x0, .10, z0)], 'METAL', WHITE); [ln(x - .08, x + .08, -30, 30) for x in (-47, 0, 47)]; [ln(-47, 47, z - .08, z + .08) for z in (-30, 30)]
        for s in (-1, 1): ln(*sorted((s * 31, s * 31.15)), -18, 18); [ln(*sorted((s * 31, s * 47)), z - .08, z + .08) for z in (-18, 18)]; m.tube([(s * 47, 0, -3.66), (s * 47, 2.44, -3.66), (s * 47, 2.44, 3.66), (s * 47, 0, 3.66)], .06, 6, 'METAL', WHITE)
        N = (32, 16)[lod]; [m.poly([(r * math.cos(T * i / N), .10, r * math.sin(T * i / N)) for r, i in ((9.0, k), (9.0, k + 1), (9.2, k + 1), (9.2, k))][::1], 'METAL', WHITE) for k in range(N)]
        for s in (-1, 1): bx(m, *sorted((s * 57.5, s * 58.3)), 14.5, 23.5, -8, 8, 'METAL', DARK); sign(m, 'l' if s > 0 else 'r', s * 57.5, -4.4, 4.4, 14.8, 23.2, 2, 1 if s > 0 else 3, 26, .03); bar(m, (s * 58, 23.4, -6), (s * 60, 25.4, -6), .1, lod); bar(m, (s * 58, 23.4, 6), (s * 60, 25.4, 6), .1, lod)
    for sx in (-1, 1): # flood light masts rise from the corners of the stands
        for sz in (-1, 1):
            c = (sx * 66.5, sz * 54.5); H = 50; lattice(m, lambda y: 1.9 - 1.1 * y / H, [H * k / (12, 6, 1)[lod] for k in range((12, 6, 1)[lod] + 1)], (.16, .16, .22)[lod], (.07, .08, .1)[lod], lod, col=(.8, .82, .84), c=c, x=lod == 0, hor=lod < 2); lod < 2 and bx(m, c[0] - 2.2, c[0] + 2.2, -2.5, 1, c[1] - 2.2, c[1] + 2.2)
            floodhead(m, (c[0], H + 3.6, c[1]), 9.6, 6.6, .55, 8, 5, lod, yaw=math.atan2(-sx * 66, -sz * 50), par=127)
    return m
def _sb(): return [(s * 34, t * 57, 26, 13.5, -2.5, 20) for s in (-1, 1) for t in (-1, 1)] + [(s * 73, 0, 12, 43, -2.5, 20) for s in (-1, 1)] + [(s * 66.5, t * 54.5, 2.2, 2.2, -2.5, 50) for s in (-1, 1) for t in (-1, 1)]
model('lmstadium', stadium, 'landmark', 87, 73, 57, far=FAR, centre=True, boxes=_sb(), lights=[(sx * 65, 52, sz * 53, 900, 950, 1050, 125, 3, .55, *V(-sx * 60, -50, -sz * 46).normalized()) for sx in (-1, 1) for sz in (-1, 1)], tags='city,suburb,stadium,drive,lit')
FA, FR = 39.5, 33.0 # Ferris wheel: height of the axle, radius of the rims
def ferris(lod):
    m = M(); C = (.84, .86, .88); n = (12, 8, 5)[lod]
    for s in (-1, 1): # two A-shaped legs per side with ties
        top = V(0, FA, s * 4.9)
        for x in (-1, 1): foot = V(x * 17.5, .2, s * 10); m.cyl(foot, top + V(x * .5, -.4, 0), .85, .5, n, 'METAL', C, caps=False); bx(m, x * 17.5 - 2.2, x * 17.5 + 2.2, -2.5, .9, s * 10 - 1.8, s * 10 + 1.8)
        for t in (.36, .66) if lod < 2 else (.5,): a, b = [V(x * 17.5, .2, s * 10).lerp(top, t) for x in (-1, 1)]; m.cyl(a, b, .3, .3, max(4, n // 2), 'METAL', C, caps=False)
        lod < 2 and [m.cyl(V(x * 17.5, .2, s * 10).lerp(top, .36), V(-x * 17.5, .2, s * 10).lerp(top, .66), .14, .14, (6, 4)[lod], 'METAL', C, caps=False) for x in (-1, 1)]
        m.cyl((0, FA, s * 3.2), (0, FA, s * 6.2), 1.5, 1.3, (20, 10, 6)[lod], 'METAL', (.75, .77, .8)); m.cyl((0, FA, s * 6.2), (0, FA, s * 6.26), 1.0, 1.0, (16, 8, 5)[lod], 'EMISSIVE', (1, .25, .55), 50)
        for x in (-1, 1): # line of light up the legs
            a, b = V(x * 17.5, .2, s * 10), top + V(x * .5, -.4, 0); o = V(0, .25, s * .97).normalized(); beam(m, a.lerp(b, .06) + o * .84, a.lerp(b, .96) + o * .56, .16, .08, 'EMISSIVE', (.35, .75, 1), 34, up=tuple(o), caps=False)
    bx(m, -14, 14, -2.5, 1.6, -5.2, 5.2, 'CONCRETE', (.7, .69, .67)); bx(m, -13, 13, 1.6, 1.72, -4.8, 4.8, 'SIDEWALK'); rail(m, [(-13.9, 1.6, 5.1), (13.9, 1.6, 5.1)], 1.1, lod, 1.4); rail(m, [(-13.9, 1.6, -5.1), (13.9, 1.6, -5.1)], 1.1, lod, 1.4)
    # ticket hall in front, open stairs to the platform
    bx(m, 8, 19, -2.5, 4.4, 13, 19, 'METAL', (.86, .87, .88)); quad(m, 'f', 19, 8.4, 18.6, 0, 3.6, 'SHOP', (1, 1, 1), 21, .04); f = lambda u, v: (6.8 + 13.4 * u, 4.5 + .7 * math.sin(u * math.pi * 2), 20.6 - 8.8 * v); shell(m, f, (14, 7, 4)[lod], 1, .25, 'METAL', (.85, .22, .42)); text(m, 'SKY WHEEL', 'f', 20.6, 13.5, 5.3, 1.5, lod, col=(1, .55, .8), par=45, d=-.4)
    stairs(m, (-6, 0, 8.2), (-6, 1.6, 5.2), 6, lod); [lampost(m, x, 17, 5, lod, 1.57, COOL) for x in (-16, -4)]
    return m
model('lmferris', ferris, 'landmark', 20.2, 21, 75, far=FAR, centre=True, boxes=[(s * 17.5, t * 10, 2.2, 1.8, -2.5, 3) for s in (-1, 1) for t in (-1, 1)] + [(0, 0, 14, 5.2, -2.5, 1.7), (13.5, 16, 5.5, 3, -2.5, 4.6)], lights=[(-16, 4.9, 18.6, 15, 17, 20, 13, .3), (13.5, 3.8, 20.5, 18, 15, 11, 13, .8), (0, FA, 9, 60, 18, 45, 45, 4)], tags='city,fun,lit')
def ferriswheel(lod): # turns about z; every cabin is a drum round its own z axis
    m = M(); n = (48, 24, 16)[lod]; C = (.86, .87, .89); hue = lambda a: tuple(.45 + .55 * math.cos(a + d) if .45 + .55 * math.cos(a + d) > .06 else .06 for d in (0, -T / 3, T / 3)); P = lambda r, a, z: V(r * math.cos(a), r * math.sin(a), z)
    for z in (-2.0, 2.0):
        for k in range(n):
            a, b = T * k / n, T * (k + 1) / n; bar(m, P(FR, a, z), P(FR, b, z), .2, lod, col=C); lod < 2 and bar(m, P(27.5, a, z), P(27.5, b, z), .13, lod, col=C)
            if lod < 2: bar(m, P(FR, a, z), P(27.5, b, z), .07, lod, col=C); lod == 0 and bar(m, P(27.5, a, z), P(FR, b, z), .07, lod, col=C)
            if lod < 2 or z > 0: o = math.copysign(.24, z); q = [P(FR - .22, a, z + o), P(FR + .22, a, z + o), P(FR + .22, b, z + o), P(FR - .22, b, z + o)]; m.poly(q if z > 0 else q[::-1], 'EMISSIVE', hue(a * 2), 60)
        for k in range(24 if lod < 2 else 12): # cable spokes, every second one a line of light
            kk = k if lod < 2 else k * 2; a = T * kk / 24; bar(m, P(1.6, a, z * 1.6), P(FR, a, z), .05 if kk % 2 else .07, lod, col=C) if lod < 2 else None
            if kk % 2 == 0: o = math.copysign(.1, z); d = P(.13, a + math.pi / 2, 0); [m.poly((q := [P(r0, a, z * 1.3 + o) - d, P(r1, a, z * 1.15 + o) - d, P(r1, a, z * 1.15 + o) + d, P(r0, a, z * 1.3 + o) + d]) if z > 0 else [P(r0, a, z * 1.3 + o) + d, P(r1, a, z * 1.15 + o) + d, P(r1, a, z * 1.15 + o) - d, P(r0, a, z * 1.3 + o) - d], 'EMISSIVE', hue(a + r0 * .12), 44) for r0, r1 in ((4, 9.5), (10, 15.5), (16, 21.5), (22, 27))[:: 1 if lod < 2 else 2]] if lod < 2 or z > 0 else None
    m.cyl((0, 0, -3.2), (0, 0, 3.2), 1.6, 1.6, (20, 10, 6)[lod], 'METAL', (.75, .77, .8)); lod < 2 and [bar(m, P(FR, T * k / 24, -2), P(FR, T * k / 24, 2), .12, lod, col=C) for k in range(24)]
    for k in range(24):
        a = T * (k + .5) / 24; c = P(FR + 1.0, a, 0); q = (14, 8, 4)[lod]; col = ((.80, .12, .10), (.90, .88, .84), (.10, .30, .62), (.92, .62, .12))[k % 4]
        if lod == 2: m.cyl(c - V(0, 0, 1.2), c + V(0, 0, 1.2), 1.4, 1.4, 4, 'METAL', col); continue
        rev(m, [(1.25, -1.35), (1.5, -1.1), (1.5, -.85)], q, c, 'z', col=col); rev(m, [(1.5, .85), (1.5, 1.1), (1.25, 1.35)], q, c, 'z', col=col); rev(m, [(1.46, -.85), (1.46, .85)], q, c, 'z', mat='GLASS')
        for z, s in ((1.35, 1), (-1.35, -1)): # round windows, lit from inside
            ds = lambda r, dz: [c + V(r * math.cos(T * i / q), r * math.sin(T * i / q), z + s * dz) for i in range(q)][:: s]; m.poly(ds(1.25, 0), 'METAL', col); m.poly(ds(.98, .025), 'EMISSIVE', (1, .82, .55), 11)
        bar(m, P(FR, a, -1.7), P(FR, a, 1.7), .09, lod, col=C); [bar(m, P(FR, a - T / 48, z), P(FR, a, z * .82), .06, lod, col=C) for z in (-2, 2) if lod == 0]
    return m
model('lmferriswheel', ferriswheel, 'landmark', 35.5, 3.3, 35.5, far=FAR, centre=True, boxes=[], tags='city,fun,rotor,lit')
def expo(lod): # folded roof over a hall of 100 x 56 m
    m = M(); X, Z = 50, 28; K = 10; w = 2 * X / K; hy = lambda x: 13.5 + 2.6 * abs(((x + X) / w) % 2 - 1)
    for k in range(K): # folds rise and fall along x and tilt towards the front
        a, b = -X + k * w, -X + (k + 1) * w; ya, yb = [13.5 + (3.4 if (k + e) % 2 else 0) for e in (0, 1)]; F = lambda x, y, z: V(x, y + 3.0 * (z + Z) / (2 * Z), z); th = V(0, .5, 0); q = [F(a, ya, Z + 6), F(b, yb, Z + 6), F(b, yb, -Z - 1.5), F(a, ya, -Z - 1.5)]; m.poly(q, 'METAL', (.80, .82, .84) if k % 2 else (.70, .72, .75)); m.poly([p - th for p in q][::-1], 'METAL', (.75, .74, .7)); m.poly([q[0] - th, q[1] - th, q[1], q[0]], 'METAL', WHITE); m.poly([q[2] - th, q[3] - th, q[3], q[2]], 'METAL', WHITE)
        for z, r in ((Z, False), (-Z, True)): ta, tb = F(a, ya, z).y - .3, F(b, yb, z).y - .3; p = [(a, 0, z), (b, 0, z), (b, tb, z), (a, ta, z)]; m.poly(p[::-1] if r else p, 'CURTAIN' if not r else 'SIDING', (1, 1, 1) if not r else (.62, .65, .68), curtain(0, 17, 1) if not r else 4, [((-e[0] if r else e[0]) + X, e[1]) for e in (p[::-1] if r else p)])
        if k % 2 or k == 0: pass
    for s, sd in ((-1, 'l'), (1, 'r')):
        p = [(s * X, 0, -Z), (s * X, 0, Z), (s * X, 16.2, Z), (s * X, 13.2, -Z)]; m.poly(p if s < 0 else p[::-1], 'SIDING', (.62, .65, .68), 4, [(e[2] * (1 if s < 0 else -1), e[1]) for e in (p if s < 0 else p[::-1])]); [quad(m, sd, s * X, z - 2.6, z + 2.6, 0, 5.2, 'METAL', (.35, .42, .50), d=.04) for z in (-19, -7, 5, 17)]; lod < 2 and [bx(m, *sorted((s * X, s * (X + 1.6))), 5.4, 5.6, z - 3, z + 3, 'METAL', GREY) for z in (-19, -7, 5, 17)]
        lod < 2 and [quad(m, sd, s * (X + .04), z - 2.5, z + 2.5, y, y + .05, 'METAL', DARK, d=.012) for z in (-19, -7, 5, 17) for y in (1.3, 2.6, 3.9)]
    for k in range(1, K, 2): x = -X + k * w; [m.cyl((x, -.5, Z + 4.6), (x + dx, 13.6 + 3.1, Z + 4.6), .3, .2, (12, 7, 3)[lod], 'METAL', WHITE, caps=False) for dx in ((-3.2, 3.2) if lod < 2 else (0,))]
    bx(m, -X - .1, X + .1, -2.5, .12, -Z - .1, Z + 7, 'SIDEWALK' if 0 else 'CONCRETE', (.68, .67, .65), skip='d')
    for x in (-30, 0, 30): bx(m, x - 5, x + 5, .12, 4.0, Z, Z + 3, 'METAL', WHITE, skip='df'); quad(m, 'f', Z + 2.6, x - 4.8, x + 4.8, .12, 3.8, 'SHOP', (1, 1, 1), 31 + x // 30); bx(m, x - 5.5, x + 5.5, 4, 4.35, Z - .1, Z + 3.8, 'METAL', (.10, .42, .62))
    if lod < 2: [sign(m, 'f', Z, x - 3.6, x + 3.6, 5.6, 12.8, 2, i, 16, .12) for x, i in ((-15, 3), (15, 1))]; [bx(m, x - 3.5, x + 3.5, 16, 17.6, z - 2, z + 2, 'METAL', (.62, .64, .66)) for x in (-32, -12, 8, 28) for z in (-20,)]
    [m.box((x, .6, Z + 6.2), (.9, .48, .45), 'CONCRETE', GRIME) for x in range(-44, 45, 11) if lod < 2 and abs(x) % 30 > 5]
    text(m, 'TOKYO BAY EXPO', 'f', Z + 6, 0, 20.6, 3.0, lod, par=34, d=-1.2, th=.4); beam(m, (-29, 20.5, Z + 4.7), (29, 20.5, Z + 4.7), .3, .3, 'METAL', GREY); lod < 2 and [bar(m, (x, 16.2, Z + 4.6), (x, 20.5, Z + 4.6), .1, lod) for x in range(-25, 26, 10)]
    return m
model('lmexpo', expo, 'landmark', 50, 34, 23.7, far=FAR, centre=True, boxes=[(0, 0, 50.1, 28.1, -2.5, 16)] + [(x, 29.6, 5, 1.7, 0, 4.3) for x in (-30, 0, 30)] + [(-50 + k * 10, 32.6, .4, .4, 0, 14) for k in range(1, 10, 2)], lights=[(x, 5.5, 33, 26, 24, 20, 26, 1.5) for x in (-30, 0, 30)], tags='city,hall,lit')
def servicearea(lod): # motorway service area: shops under a waving canopy, tall sign; parking lies in front (+z)
    m = M(); bx(m, -30, 30, -2.5, .16, -10, 13, 'CONCRETE', (.68, .67, .65), skip='d'); bx(m, -26, 26, .16, 6.2, -9, 5, 'SIDING', (.80, .77, .70), 6, 'd')
    for k in range(4): quad(m, 'f', 5, -25 + k * 9.4, -16.4 + k * 9.4, .16, 4.4, 'SHOP', (1, 1, 1), 40 + k, .04, uv=[(0, 0), (8.6, 0), (8.6, 4.24), (0, 4.24)])
    holes_ = (14.6, 19.5); quad(m, 'f', 5, 13.6, 19, .3, 3.2, 'METAL', (.10, .30, .62), d=.05); quad(m, 'f', 5, 20, 25.4, .3, 3.2, 'METAL', (.72, .16, .22), d=.05); lod < 2 and [quad(m, 'f', 5, x - 1, x + 1, .2, 2.6, 'EMISSIVE', (1, .92, .8), 9, .08) for x in (16.3, 22.7)] # washrooms
    f = lambda u, v: (-29 + 58 * u, 6.4 + 1.0 * math.sin(u * T * 2) + 1.7 * v * (1 - v) * 2 + .9 * (1 - v), 12.4 - 22.6 * v); shell(m, f, (40, 20, 8)[lod], (6, 3, 2)[lod], .35, 'METAL', (.30, .38, .36), 0, ('WOOD', (.52, .37, .24), 0), edge=('METAL', (.8, .8, .78), 0))
    for k in range(8): x = -26.6 + k * 7.6; y = f((x + 29) / 58, .12)[1] - .35; m.cyl((x, .16, 9.7), (x, y, 9.7), .2, .2, (12, 7, 4)[lod], 'WOOD', TIM, caps=False); lod < 2 and [beam(m, (x, y - 1.6, 9.7), (x + d, f((x + d + 29) / 58, .12)[1] - .36, 9.7), .14, .14, 'WOOD', TIM) for d in (-1.4, 1.4)]
    if lod < 2:
        R = random.Random(5); [sign(m, 'f', 5, x - 2, x + 2, 4.6, 5.6, 1, i, 26, .1) for x, i in ((-20.6, 13), (-11.2, 10), (-1.8, 1), (7.6, 2))]
        for k in range(6): x = -8.5 + k * 1.25; c = ((.85, .86, .88), (.7, .06, .06), (.08, .2, .5))[k % 3]; bx(m, x - .55, x + .55, .16, 2.05, 5.06, 5.85, 'METAL', c); quad(m, 'f', 5.85, x - .45, x + .45, .9, 1.9, 'EMISSIVE', (.8, .92, 1), 9, .02); quad(m, 'f', 5.85, x - .45, x + .45, .4, .7, 'METAL', DARK, d=.02) if 0 else None
        for x in (-22, -14, 3, 12): bx(m, x - .9, x + .9, .82, .9, 8.0, 8.8, 'WOOD', TIM); bx(m, x - .1, x + .1, .16, .82, 8.3, 8.5, 'METAL', DARK); [bx(m, x - .8, x + .8, .52, .58, z - .16, z + .16, 'WOOD', TIM) for z in (7.6, 9.2)]
        [m.cyl((x, .16, 12.6), (x, .95, 12.6), .07, .07, 6, 'METAL', YEL) for x in range(-28, 29, 2) if lod == 0]
    bx(m, 22, 25, -2.5, 13.4, -18.5, -17.3, 'METAL', DARK) if 0 else None; [bx(m, 33 + d, 33.7 + d, -2.5, 20, 6, 6.7, 'METAL', (.72, .74, .76)) for d in (0, 4.3)] # tall sign beside the entrance
    for y0, y1, c in ((14.6, 20.6, (.02, .28, .14)), (9.6, 14.2, (.88, .88, .85))): bx(m, 31.6, 39.4, y0, y1, 5.9, 6.8, 'METAL', c)
    [(text(m, 'SA', sd, z, 35.5, 15.3, 4.4, lod, par=36, th=.12), sign(m, sd, z, 31.9, 39.1, 12.1, 13.9, 1, 13, 26, .03), sign(m, sd, z, 31.9, 39.1, 10.0, 11.8, 1, 2, 26, .03)) for sd, z in (('f', 6.8), ('b', 5.9))]
    lod < 2 and [m.box((x, f((x + 29) / 58, .2)[1] - .4, 7.8), (.7, .04, .12), 'EMISSIVE', WARM, 60) for x in range(-24, 25, 8)]
    return m
model('lmservicearea', servicearea, 'landmark', 39.4, 13, 20.6, far=MIDFAR, centre=True, boxes=[(0, -2, 26, 7, -2.5, 7), (35.5, 6.35, 2.6, .5, -2.5, 20)] + [(-26.6 + k * 7.6, 9.7, .25, .25, 0, 6) for k in range(8)], lights=[(x, 5.4, 8, 18, 13, 7.5, 17, .8) for x in (-20, -4, 10, 23)], tags='motorway,shop,lit')
def mall(lod):
    m = M(); W = (.86, .85, .82); th = 17.5
    bx(m, -45, 45, -2.5, .14, -30, 30, 'CONCRETE', (.62, .61, .59), skip='d')
    for x0, x1, z0, z1, h, mt in ((-44, 14, -28, 22, 14, ('SIDING', W, 1)), (14, 44, -28, 14, 18, ('SIDING', (.50, .30, .22), 5)), (-44, -26, 22, 26, 10, ('SIDING', (.34, .36, .38), 4))):
        for sd, p, a0, a1 in (('f', z1, x0, x1), ('b', z0, x0, x1), ('l', x0, z0, z1), ('r', x1, z0, z1)): quad(m, sd, p, a0, a1, .1, h, *mt)
        m.poly([(x0, h - .9, z1), (x1, h - .9, z1), (x1, h - .9, z0), (x0, h - .9, z0)], 'ROOF'); [bx(m, *e, h - .9 if lod < 2 else h - .1, h + .25, *g, 'METAL', (.72, .73, .74), skip='d') for e, g in (((x0 - .15, x1 + .15), (z1 - .3, z1 + .15)), ((x0 - .15, x1 + .15), (z0 - .15, z0 + .3)), ((x0 - .15, x0 + .3), (z0 + .3, z1 - .3)), ((x1 - .3, x1 + .15), (z0 + .3, z1 - .3)))]
    n = (32, 16, 8)[lod]; rev(m, [(11, .1), (11, 20)], n, (14, 0, 17), mat='CURTAIN', par=curtain(4, 21, 1), smooth=lod < 2); rev(m, [(11.4, 19.6), (11.9, 20), (11.9, 21), (11.2, 21.4), (0, 22.4)], n, (14, 0, 17), col=WHITE, smooth=False); rev(m, [(11.45, 5.0), (13.6, 5.1), (13.6, 5.5), (11.02, 5.6)], n, (14, 0, 17), col=(.9, .34, .12), smooth=False); quad(m, 'f', 28.0, 10, 18, .2, 4.4, 'SHOP', (1, 1, 1), 51, .15) # glass drum over the entrance
    for k in range(4): quad(m, 'f', 22, -25 + k * 7.1, -18.6 + k * 7.1, .14, 4.5, 'SHOP', (1, 1, 1), 60 + k, .05)
    shell(m, lambda u, v: (-26 + 29.5 * u, 5.3 + .3 * v, 25 - 3 * v), 1, 1, .22, 'METAL', (.9, .34, .12)); lod < 2 and [bar(m, (-24 + 5.2 * k, 5.4, 24.6), (-24 + 5.2 * k, 7.4, 22), .04, lod, col=WHITE) for k in range(6)]
    [sign(m, 'f', 22, x - 2.8, x + 2.8, 7.3, 12.9, 2, i, 18, .1) for x, i in ((-21, 0), (-13.5, 2), (-6, 1), (1.4, 3))]; quad(m, 'f', 14, 26.5, 43, .14, 12.0, 'CURTAIN', (1, 1, 1), curtain(1, 23, 2), .06); quad(m, 'r', 44, -26, 12, 5, 13, 'CURTAIN', (1, 1, 1), curtain(1, 24, 2), .06)
    text(m, 'HARBOR MALL', 'f', 22, -14, 14.7, 3.0, lod, col=(1, .62, .30), par=45, d=.1, th=.35); text(m, 'MALL', 'r', 44, -7, 14, 3, lod, par=40); [sign(m, 'l', -44, z - 5, z + 5, 7, 9.5, 1, i, 24, .08) for z, i in ((-14, 3), (4, 0))]
    bx(m, 34, 41, 17, 28, -14, -7, 'METAL', (.12, .13, .15)); [sign(m, sd, p, a, b, 21, 27.6, 2, 2, 24, .05) for sd, p, a, b in (('f', -7, 34.2, 40.8), ('b', -14, 34.2, 40.8), ('r', 41, -13.8, -7.2), ('l', 34, -13.8, -7.2))] # turning sign on the roof
    # loading yard behind, parking deck with lamps and cars' ramp housing on the roof
    [quad(m, 'b', -28, x - 2.2, x + 2.2, .9, 4.8, 'METAL', (.45, .48, .52), d=.05) for x in (-34, -26, -18, -10)]; bx(m, -37.5, -6.5, 5, 5.25, -30.0, -28, 'METAL', GREY); bx(m, -42, -30, 13.1, 16.6, -26, -16, 'SIDING', W, 1); quad(m, 'f', -16, -40.5, -33, 13.2, 15.8, 'METAL', (.06, .06, .065), d=.03)
    if lod < 2:
        for x in range(-24, 12, 9): bx(m, x - 2.4, x + 2.4, 13.1, 15.2, -24, -19, 'METAL', (.62, .64, .66)); lod == 0 and [m.cyl((x + d, 15.2, -21.5), (x + d, 15.35, -21.5), 1.0, 1.0, 14, 'METAL', DARK) for d in (-1.2, 1.2)]
        for x in range(-38, 12, 3): [m.poly([(x - .06, 13.13, z + 2.4), (x + .06, 13.13, z + 2.4), (x + .06, 13.13, z - 2.4), (x - .06, 13.13, z - 2.4)], 'METAL', WHITE) for z in (4, 17)]
        [bar(m, (x, 13, 10.5), (x, 19, 10.5), .08, lod, 'GALV') for x in (-34, -16, 2)]; [m.box((x, 19, 10.5), (1.2, .08, .16), 'EMISSIVE', COOL, 80) for x in (-34, -16, 2)]
    return m
model('lmmall', mall, 'landmark', 45, 30, 28, far=FAR, centre=True, boxes=[(-15, -3, 29, 25, -2.5, 14), (29, -7, 15, 21, -2.5, 18), (14, 17, 8, 11, -2.5, 22), (14, 17, 11, 7, -2.5, 22), (-35, 24, 9, 2, -2.5, 10)], lights=[(-18, 5, 26.5, 20, 17, 12, 18, 1), (-4, 5, 26.5, 20, 17, 12, 18, 1), (14, 4.8, 30.5, 26, 22, 15, 20, 1), (34, 4.6, 16.5, 18, 16, 12, 18, 1)], tags='city,suburb,shop,lit')
def gas(lod): # lanes run along z on both sides of four pump islands
    m = M(); c1 = (.86, .87, .88); c2 = (.04, .44, .40); bx(m, -17, 17, -2, .03, -13, 11, 'CONCRETE', (.50, .50, .49), skip='d')
    bx(m, -16, 16, 5.3, 6.5, -5.5, 9.5, 'METAL', c1, skip='du'); m.poly([(-16, 5.3, 9.5), (-16, 5.3, -5.5), (16, 5.3, -5.5), (16, 5.3, 9.5)], 'METAL', (.8, .8, .78)); m.poly([(-16, 6.2, 9.5), (16, 6.2, 9.5), (16, 6.2, -5.5), (-16, 6.2, -5.5)], 'ROOF')
    for sd, p, a, b in (('f', 9.5, -16, 16), ('b', -5.5, -16, 16), ('l', -16, -5.5, 9.5), ('r', 16, -5.5, 9.5)): quad(m, sd, p, a, b, 5.55, 5.95, 'EMISSIVE', (.15, 1, .85), 30, .03); quad(m, sd, p, a, b, 6.05, 6.3, 'METAL', c2, d=.03)
    text(m, 'SHIO OIL', 'f', 9.5, 0, 6.6, 1.5, lod, col=(.5, 1, .9), par=45, d=-.3)
    for x in (-12, -4, 4, 12):
        bx(m, x - .65, x + .65, -.1, .2, -3.4, 7.4, 'CONCRETE', (.8, .8, .77)); [bx(m, x - .22, x + .22, .2, 5.3, z - .22, z + .22, 'METAL', c1, skip='ud') for z in (-2.4, 6.4)]
        for z in (0, 4): # pumps with displays and hoses
            bx(m, x - .42, x + .42, .2, 1.95, z - .75, z + .75, 'METAL', c1); bx(m, x - .46, x + .46, 1.95, 2.25, z - .8, z + .8, 'METAL', c2)
            if lod < 2: [(quad(m, sd, x + s * .42, z - .45, z + .45, 1.35, 1.75, 'EMISSIVE', (.75, .9, 1), 10, .015), quad(m, sd, x + s * .42, z - .6, z + .6, .35, .95, 'METAL', (.25, .27, .3), d=.015)) for s, sd in ((-1, 'l'), (1, 'r'))]
            if lod == 0: [(m.tube([(x + s * .46, 1.8, z + d), (x + s * .7, 1.2, z + d), (x + s * .62, .55, z + d + .05), (x + s * .47, 1.1, z + d + .12)], .022, 5, 'RUBBER', par=1), m.box((x + s * .48, 1.15, z + d + .12), (.05, .12, .04), 'METAL', c)) for s in (-1, 1) for d, c in ((-.55, RED), (-.2, YEL), (.4, (.05, .4, .15)))]
        lod < 2 and [m.cyl((x, .2, z), (x, 1.05, z), .09, .09, 8, 'METAL', YEL) for z in (-3.2, 7.2)]
        for z in (-1, 5) if lod < 2 else (2,): [m.box((x + d, 5.27, z), (.55, .035, .55) if lod < 2 else (.45, .035, 1.8), 'EMISSIVE', COOL, 70) for d in (-3, 3) if abs(x + d) < 15.5 and (d > 0 or x == -12)]
    bx(m, -11, 9, -2, 4.4, -13, -7.2, 'METAL', c1); bx(m, -11.4, 9.4, 4.4, 4.9, -13.3, -6.2, 'METAL', c2); quad(m, 'f', -7.2, -10.4, 0, .1, 4.0, 'SHOP', (1, 1, 1), 71, .04); [quad(m, 'f', -7.2, a, a + 3.9, .06, 3.6, 'METAL', (.52, .55, .58), d=.04) for a in (.7, 4.9)]; lod < 2 and [quad(m, 'f', -7.2, a, a + 3.9, y, y + .06, 'METAL', DARK, d=.055) for a in (.7, 4.9) for y in (.9, 1.8, 2.7)]
    [bx(m, 14.4 + d, 14.65 + d, -1.5, 9, 9.9, 10.15, 'METAL', STEEL) for d in (0, 1.9)]; bx(m, 13.9, 17.0, 4.0, 9.6, 9.75, 10.3, 'METAL', (.05, .06, .07)); [(sign(m, sd, z, 14.1, 16.8, 8.7, 9.35, 1, 2, 28, .03), [lod < 2 and (quad(m, sd, z, 14.2, 15.0, y, y + .75, 'EMISSIVE', c, 12, .03), text(m, s, sd, z, 16.0, y + .06, .62, max(1, lod), col=(1, .35, .12), par=50, d=.02, th=.02)) for y, s, c in ((7.6, '172', (.9, .1, .1)), (6.5, '143', (1, .8, .1)), (5.4, '121', (.1, .8, .3)))]) for sd, z in (('f', 10.3), ('b', 9.75))]
    return m
model('lmgasstation', gas, 'landmark', 17, 13, 9.6, far=MIDFAR, centre=True, boxes=[(x, 2, .65, 5.4, -1, 5.3) for x in (-12, -4, 4, 12)] + [(-1, -10.1, 10, 2.9, -2, 4.9), (15.5, 10, 1.3, .3, -1, 9.6)], lights=[(x, 4.9, 2, 28, 31, 34, 17, 1.2) for x in (-12, -4, 4, 12)], tags='suburb,road,shop,drive,lit')
CONT = ((.50, .10, .06), (.06, .20, .40), (.10, .32, .24), (.72, .36, .08), (.55, .56, .55), (.40, .28, .20), (.76, .74, .68), (.30, .06, .10))
def container(m, x, y, z, L, c, lod, rust=False): # corrugated box along x
    h, w = 2.59, 1.22; [quad(m, sd, z + s * w, x - L / 2, x + L / 2, y + .02, y + h, 'SIDING', c, 4) for sd, s in (('f', 1), ('b', -1))]; [quad(m, sd, x + s * L / 2, z - w, z + w, y + .02, y + h, 'SIDING' if s < 0 else 'METAL', c, 4 if s < 0 else 0) for sd, s in (('l', -1), ('r', 1))]; m.poly([(x - L / 2, y + h, z + w), (x + L / 2, y + h, z + w), (x + L / 2, y + h, z - w), (x - L / 2, y + h, z - w)], 'METAL', c); d = tuple(q * .8 for q in c)
    if lod == 0:
        for sz in (-1, 1): [bx(m, x - L / 2, x + L / 2, a, b, *sorted((z + sz * w, z + sz * (w + .03))), 'METAL', d, skip='lr') for a, b in ((y + .02, y + .17), (y + h - .12, y + h))]
        for sx in (-1, 1): [bx(m, *sorted((x + sx * L / 2, x + sx * (L / 2 + .03))), y + .02, y + h, *sorted((z + sz * (w + .03), z + sz * (w - .12))), 'METAL', d, skip='ud') for sz in (-1, 1)]
        [bar(m, (x + L / 2 + .04, y + .15, z + a), (x + L / 2 + .04, y + h - .1, z + a), .02, 0, 'GALV') for a in (-.75, -.3, .3, .75)]; quad(m, 'r', x + L / 2, z - .012, z + .012, y + .1, y + h - .05, 'METAL', DARK, d=.008)
def stacks(seed, rows, bays, top):
    def f(lod):
        m = M(); R = random.Random(seed); n = 0
        for r in range(rows):
            for b in range(bays):
                k = R.choice(top)
                for t in range(k):
                    x, z, y = (b - (bays - 1) / 2) * 12.7, (r - (rows - 1) / 2) * 2.62, t * 2.6; o = R.uniform(-.06, .06)
                    if R.random() < .3: [container(m, x + s * 3.08 + o, y, z, 6.06, R.choice(CONT), lod) for s in (-1, 1)]
                    else: container(m, x + o, y, z, 12.19, R.choice(CONT), lod)
        return m
    return f
for i_, (rw, by, tp, sd) in enumerate(((4, 2, (2, 3, 3, 4), 3), (3, 1, (1, 2, 3), 11), (5, 2, (3, 4, 4, 5), 23), (2, 3, (1, 1, 2), 31))):
    model('lmcontainers' + 'abcd'[i_], stacks(sd, rw, by, tp), 'landmark', 6.35 * by, 1.31 * rw, 2.6 * max(tp), far=MIDFAR, centre=True, boxes=[(0, 0, 6.3 * by, 1.3 * rw, -.5, 2.6 * max(tp))], tags='harbour,industry,yard')
def gasholder(lod): # two spheres on legs with a stair between them, and the guide frame of a telescopic holder
    m = M(); n = (32, 16, 8)[lod]; r = 8; C = ((.80, .84, .80), (.84, .82, .74)); bx(m, -30, 30, -2.5, .1, -12, 12, 'CONCRETE', (.55, .54, .51), skip='d')
    for q, x in enumerate((-20.5, -1.5)):
        K = (14, 8, 5)[lod]; rev(m, [(max(0, r * math.sin(math.pi * k / K)) if 0 < k < K else 0, 10.5 - r * math.cos(math.pi * k / K)) for k in range(K + 1)], n, (x, 0, 0), col=C[q]); k = (12, 12, 6)[lod]
        for i in range(k):
            a, b = T * i / k, T * (i + 1) / k; p = lambda t, y, rr=r + .1: V(x + rr * math.cos(t), y, rr * math.sin(t)); m.cyl(p(a, 0), p(a, 10.7), .26, .26, (10, 6, 3)[lod], 'METAL', C[q], caps=False); lod < 2 and [bar(m, p(a, 1), p(b, 9), .05, lod), bar(m, p(b, 1), p(a, 9), .05, lod)]; bx(m, p(a, 0).x - .5, p(a, 0).x + .5, 0, .4, p(a, 0).z - .5, p(a, 0).z + .5) if lod < 2 else None
        rev(m, [(r + .02, 10.4), (r + .3, 10.4), (r + .3, 10.5), (r + .02, 10.5)], n, (x, 0, 0), col=STEEL, smooth=False) if lod < 2 else None; m.cyl((x, 18.4, 0), (x, 19.3, 0), .5, .5, (12, 6, 4)[lod], 'METAL', STEEL); lod < 2 and rail(m, [(x + 1.6 * math.cos(T * j / 10), 18.45, 1.6 * math.sin(T * j / 10)) for j in range(11)], 1.0, lod, 1.2, n=2); m.cyl((x, .1, 0), (x, 2.6, 0), .35, .35, (10, 6, 4)[lod], 'METAL', YEL)
        if lod == 0: Q = [V(x + (r + .55) * math.cos(1.2 + 2.4 * j / 44) * math.sin(math.pi / 2 - .1 - 1.2 * (j / 44) ** 1.4 * (j > 0)), 10.5 + (r + .1) * math.cos(math.pi / 2 - .1 - 1.2 * (j / 44) ** 1.4), (r + .55) * math.sin(1.2 + 2.4 * j / 44) * math.sin(math.pi / 2 - .1 - 1.2 * (j / 44) ** 1.4)) for j in range(45)]; [m.box(tuple(p), (.36, .025, .2), 'METAL', YEL, 0, -(1.2 + 2.4 * j / 44)) for j, p in enumerate(Q)]; rail(m, [tuple(p) for p in Q[::4]], 1.0, 0, 3, col=YEL, n=2)
    beam(m, (8.4, 0, -9.6), (8.4, 11.0, -1), .9, .15, 'METAL', YEL, up=(0, 1, 0)) if 0 else None
    x = 19; R_ = 9.6; k = (12, 12, 8)[lod]; rev(m, [(9, 0), (9, 7), (8.8, 7.2), (8.6, 7.2), (8.6, 12.4), (0, 14.0)] if lod < 2 else [(9, 0), (9, 7.2), (8.6, 7.2), (8.6, 12.4), (0, 14)], n, (x, 0, 0), mat='RUST', col=(.62, .72, .66), smooth=False)
    for i in range(k):
        a, b = T * i / k, T * (i + 1) / k; p = lambda t, y: V(x + R_ * math.cos(t), y, R_ * math.sin(t)); m.cyl(p(a, 0), p(a, 20), .22, .16, (8, 5, 3)[lod], 'METAL', (.24, .36, .34), caps=False); [beam(m, p(a, y), p(b, y), .15, .35, 'METAL', (.24, .36, .34), caps=False) for y in ((6.8, 13.4, 19.8) if lod < 2 else (19.8,))]; lod == 0 and [(bar(m, p(a, y), p(b, y + 6.4), .035, 0, col=(.24, .36, .34)), bar(m, p(b, y), p(a, y + 6.4), .035, 0, col=(.24, .36, .34))) for y in (.4, 7, 13.4)]
    fence(m, -30, 30, -12, 12, 2.2, max(1, lod), (4, 10)); lampost(m, 9, 11, 7, lod, -1.57)
    return m
model('lmgasholders', gasholder, 'landmark', 30, 12, 20, far=MIDFAR, centre=True, boxes=[(-20.5, 0, 7.6, 7.6, -2.5, 18), (-1.5, 0, 7.6, 7.6, -2.5, 18), (19, 0, 8.6, 8.6, -2.5, 20), (0, -12, 30, .1, 0, 2.2), (-30, 0, .1, 12, 0, 2.2), (30, 0, .1, 12, 0, 2.2), (-13, 12, 17, .1, 0, 2.2), (20, 12, 10, .1, 0, 2.2)], lights=[(9, 6.9, 9.4, 18, 12, 6, 16, .4)], tags='industry,suburb,tank,lit')
PYL = ((7.2, 26.2), (8.6, 31.4), (6.4, 36.6)) # cable points of the pylon: x = +-7.2, 8.6, 6.4 at the lower ends of the insulators; earth wire at (0, 42, 0). The line runs along z
def pylon(lod):
    m = M(); hw = lambda y: (4.4 - 3.1 * min(y, 24) / 24 if y < 24 else 1.3 - .75 * (y - 24) / 15.5) * 1.414; ys = [0, 5, 9.6, 13.8, 17.6, 21, 24, 26, 28.2, 30.6, 33.4, 35.8, 39.5] if lod == 0 else [0, 7, 13.5, 19, 24, 28.2, 33.4, 39.5] if lod == 1 else [0, 13.5, 24, 33.4, 39.5]
    lattice(m, hw, ys, (.12, .13, .15)[lod], (.055, .06, .09)[lod], lod, 'GALV', hor=lod < 2); [bar(m, (sx * hw(39.5) * .707, 39.5, sz * hw(39.5) * .707), (0, 42, 0), .08, lod, 'GALV') for sx in (-1, 1) for sz in (-1, 1)]
    for (x, y) in PYL:
        Y = y + 2.0; h = hw(Y) * .707
        for s in (-1, 1):
            tip = V(s * x, Y, 0)
            for z in (-1, 1): bar(m, (s * h, Y, z * h), tip, .07, lod, 'GALV'); lod < 2 and bar(m, (s * h, Y + 1.7, z * h), tip, .055, lod, 'GALV')
            lod == 2 and bar(m, (s * h, Y + 1.7, 0), tip, .08, lod, 'GALV'); insul(m, tip, tip - V(0, 2.0, 0), .15, lod, 9, (.25, .35, .36))
            if lod == 0: [(bar(m, V(s * h, Y, -h).lerp(tip, t), V(s * h, Y, h).lerp(tip, t + .2), .035, 0, 'GALV'), [bar(m, V(s * h, Y, z * h).lerp(tip, t), V(s * h, Y + 1.7, z * h).lerp(tip, t + .2), .035, 0, 'GALV') for z in (-1, 1)]) for t in (0, .25, .5)]
    [bx(m, sx * 4.4 - .6, sx * 4.4 + .6, -2.5, .35, sz * 4.4 - .6, sz * 4.4 + .6) for sx in (-1, 1) for sz in (-1, 1)]; lod < 2 and quad(m, 'f', 4.1, -.4, .4, 2.6, 3.2, 'METAL', YEL) if 0 else None
    return m
model('lmpylon', pylon, 'landmark', 8.7, 5, 42, far=(150, 900, 6000), centre=True, boxes=[(sx * 4.2, sz * 4.2, .6, .6, -2.5, 5) for sx in (-1, 1) for sz in (-1, 1)], tags='power,tall')
def substation(lod):
    m = M(); bx(m, -22, 22, -2.5, .06, -16, 16, 'CONCRETE', (.50, .49, .46), skip='d'); fence(m, -22, 22, -16, 16, 2.4, max(1, lod) if 1 else lod, (-19, -13))
    for x, z in ((-11, -8), (3, -8)): trafo(m, x, z, lod, 1.35); bx(m, x + 5.2, x + 5.6, .06, 6.2, z - 4, z + 4, 'CONCRETE', (.75, .74, .71))
    for z in (0, 10): # busbar portals
        for x in (-18, -6, 6, 18): lattice(m, lambda y: .5, [0, 2.4, 4.8, 7.2, 9.6] if lod == 0 else [0, 4.8, 9.6] if lod == 1 else [0, 9.6], .05 if lod < 2 else .09, .03, lod, 'GALV', c=(x, z), x=False, hor=False) if lod < 2 else bx(m, x - .25, x + .25, 0, 9.6, z - .25, z + .25, 'GALV', skip='ud')
        for d in (-.35, .35) if lod < 2 else (0,): bar(m, (-18, 9.6, z + d), (18, 9.6, z + d), .06 if lod < 2 else .2, lod, 'GALV'); lod < 2 and bar(m, (-18, 9.0, z + d), (18, 9.0, z + d), .05, lod, 'GALV')
        lod < 2 and [bar(m, (-18 + i * (1.2, 3)[lod], 9.0, z - .35), (-18 + (i + .5) * (1.2, 3)[lod], 9.6, z + .35), .025, lod, 'GALV') for i in range((30, 12)[lod])]
        for x in (-14.4, -12, -9.6, 9.6, 12, 14.4, -2.4, 0, 2.4) if lod < 2 else (): insul(m, (x, 9.0, z), (x, 7.5, z), .14, lod, 7); z == 0 and [bar(m, (x, 7.5, 0), (x, 7.2, 5), .02, lod, 'METAL', DARK), bar(m, (x, 7.2, 5), (x, 7.5, 10), .02, lod, 'METAL', DARK)]
    for x in (-14.4, -12, -9.6, -2.4, 0, 2.4, 9.6, 12, 14.4): # breakers
        bx(m, x - .3, x + .3, .06, 1.7, 4.7, 5.3, 'GALV', skip='d'); insul(m, (x, 1.7, 5), (x, 3.9, 5), .2, lod, 9) if lod < 2 else None; lod < 2 and (m.cyl((x, 4.0, 4.2), (x, 4.0, 5.8), .16, .16, (8, 5)[lod], 'METAL', STEEL), bar(m, (x, 4.1, 5), (x, 7.2, 5), .02, lod, 'METAL', DARK))
    bx(m, 12.5, 20.5, -1, 4.2, -14.5, -5, 'CONCRETE', (.80, .79, .75)); bx(m, 12.1, 20.9, 4.2, 4.5, -14.9, -4.6, 'METAL', (.24, .36, .34)); pane(m, 'f', -5, 14, 16, 1.4, 2.8, 14, .03, DARK, lod); quad(m, 'f', -5, 17.6, 19, .06, 2.4, 'METAL', (.25, .36, .32), d=.03); [lampost(m, x, 14.6, 8, lod, -1.57) for x in (-20.5, 20.5)]
    return m
model('lmsubstation', substation, 'landmark', 22, 16, 9.7, far=MIDFAR, centre=True, boxes=[(-11, -8, 3.6, 2.6, 0, 6), (3, -8, 3.6, 2.6, 0, 6), (16.5, -9.7, 4, 4.8, -1, 4.5), (-12, 5, 3, .5, 0, 4), (0, 5, 3, .5, 0, 4), (12, 5, 3, .5, 0, 4), (0, -16, 22, .1, 0, 2.4), (-22, 0, .1, 16, 0, 2.4), (22, 0, .1, 16, 0, 2.4), (-20.5, 16, 1.5, .1, 0, 2.4), (4.5, 16, 17.5, .1, 0, 2.4)], lights=[(-20.5, 7.8, 13, 18, 12, 6, 17, .4), (20.5, 7.8, 13, 18, 12, 6, 17, .4)], tags='power,industry,lit')
def obstower(lod): # six legs on a hexagon that winds a sixth of a turn on its way up; two round decks, a halo below the mast
    m = M(); H = 164; hw = lambda y: 3.0 + 29 * max(0, 1 - y / 168) ** 3.0; tw = lambda y: 1.05 * (y / H) ** .8; K = (24, 12, 3)[lod]; ys = [0, 15] + [15 + (H - 15) * (1 - (1 - k / K) ** 1.35) for k in range(1, K + 1)]; G = 9
    col = lambda y: (.80, .115, .045) if int((y + 6) / 21) % 2 == 0 else (.88, .84, .78)
    Q = lambda y, i: V(hw(y) * math.cos(T * i / 6 + tw(y)), y, hw(y) * math.sin(T * i / 6 + tw(y)))
    for a, b in zip(ys, ys[1:]): # legs are double at the foot
        c = col((a + b) / 2); rl = (.55 if a < 40 else .38 if a < 95 else .24) * (1.2 if lod == 2 else 1); rd = (.24 if a < 40 else .17 if a < 95 else .11) * (1.6 if lod == 2 else 1)
        for i in range(6):
            p, q, r, s = Q(a, i), Q(b, i), Q(a, i + 1), Q(b, i + 1); m.cyl(p, q, rl, rl, (7, 4, 3)[lod], 'METAL', c, G, False, lod == 0)
            if a > 1: bar(m, p, s, rd, lod, 'METAL', c, G); lod < 2 and bar(m, r, q, rd, lod, 'METAL', c, G)
            if lod < 2: bar(m, q, s, rd, lod, 'METAL', c, G)
            if a < 1 and lod < 2: # arches between the feet
                N = (8, 5)[lod]; arch = [p.lerp(r, .5 - .5 * math.cos(math.pi * k / N)) + V(0, 2 + 11.6 * math.sin(math.pi * k / N), 0) for k in range(N + 1)]; [m.cyl(u, v, .3, .3, (6, 4)[lod], 'METAL', c, G, False) for u, v in zip(arch, arch[1:])]; [bar(m, arch[k], q.lerp(s, .5 - .5 * math.cos(math.pi * k / N)), .12, lod, 'METAL', c, G) for k in range(1, N)]
    for i in range(6): f = Q(0, i); bx(m, f.x - 2.2, f.x + 2.2, -2.5, 1.3, f.z - 2.2, f.z + 2.2, skip='' if lod < 2 else 'd')
    m.cyl((0, 0, 0), (0, 150, 0), 2.1, 1.5, (12, 6, 4)[lod], 'METAL', (.58, .60, .62), 0, False); n = (40, 20, 8)[lod]
    lod < 2 and rev(m, [(12, -2.5), (12, .3), (11.4, .3)], n, mat='CONCRETE', smooth=False); rev(m, [(11.4, .3), (11.4, 8)], n, mat='CURTAIN', par=curtain(0, 31, 2)); rev(m, [(11.4, 8), (13, 8.2), (13, 8.8), (0, 9.8)] if lod < 2 else [(11.4, 8), (13, 8.4), (0, 9.8)], n, col=WHITE, smooth=False)
    def deck(y, r, fl, seed): # saucer with ribbon windows, open walk on top, line of light below
        p = [(2.0, y - r * .30), (r * .72, y - 1.6), (r, y)] if lod < 2 else [(2.0, y - r * .30), (r, y)]; rev(m, p, n, col=(.80, .81, .82)); rev(m, [(r, y), (r + .35, y + 4 * fl)], n, mat='CURTAIN', col=(1, .98, .94), par=curtain(1, seed, 2)); rev(m, [(r + .35, y + 4 * fl), (r + .9, y + 4 * fl + .1), (r + .9, y + 4 * fl + .7), (r * .8, y + 4 * fl + .9), (2.0, y + 4 * fl + 1.6)] if lod < 2 else [(r + .35, y + 4 * fl), (r + .9, y + 4 * fl + .7), (2.0, y + 4 * fl + 1.6)], n, col=(.84, .85, .86), smooth=False); rev(m, [(r + .02, y - .15), (r + .3, y - .1), (r + .3, y + .15), (r + .02, y + .2)] if lod < 2 else [(r + .3, y - .25), (r + .3, y + .25)], n, mat='EMISSIVE', col=(1, .62, .30), par=60, smooth=False); lod < 2 and rail(m, [((r + .7) * math.cos(T * k / 24), y + 4 * fl + .7, (r + .7) * math.sin(T * k / 24)) for k in range(25)], 1.4, lod, 1.6)
    deck(84, 13.5, 2, 33); deck(143, 8.0, 1, 35)
    for y, r in ((168, 5.6), (174, 4.0)): # halo
        rev(m, [(r, y - .3), (r + .5, y - .3), (r + .5, y + .3), (r, y + .3), (r, y - .3)] if lod < 2 else [(r + .5, y - .3), (r + .5, y + .3)], n, mat='EMISSIVE', col=(1, .45, .14), par=70, smooth=False); lod < 2 and [bar(m, (1.0 * math.cos(T * k / 6), y - 3, 1.0 * math.sin(T * k / 6)), (r * math.cos(T * k / 6), y, r * math.sin(T * k / 6)), .09, lod, 'METAL', WHITE) for k in range(6)]
    for a, b, r0, r1, c in ((162, 172, 2.6, 1.3, WHITE), (172, 184, 1.1, .8, RED), (184, 193, .7, .5, WHITE), (193, 201, .35, .12, RED)): m.cyl((0, a, 0), (0, b, 0), r0, r1, (12, 7, 3)[lod], 'METAL', c, 3, lod < 2)
    [m.box((x, y, z), (.35, .4, .35), 'EMISSIVE', (1, .05, .03), 120) for x, y, z in ((0, 201.3, 0), (0, 184.3, .8), (0, 184.3, -.8))[:3 if lod < 2 else 1]]
    return m
model('lmobstower', obstower, 'landmark', 34, 34, 201.7, far=(300, 1500, 9000), centre=True, boxes=[(0, 0, 11, 6, -2.5, 9.5), (0, 0, 6, 11, -2.5, 9.5)] + [(32 * math.cos(T * k / 6), 32 * math.sin(T * k / 6), 2.2, 2.2, -2.5, 12) for k in range(6)], lights=[(x, 3, z, 170, 78, 24, 75, 3, -.2, -x / 30, 1.2, -z / 30) for x, z in ((21, 12), (-21, 12), (0, -24))] + [(0, 7.6, 13.6, 24, 17, 9, 24, 1)], tags='city,icon,tall,view,drive,lit')
def billboard(lod):
    m = M(); n = (14, 8, 5)[lod]
    for x in (-2.6, 2.6): m.cyl((x, -2, -.6), (x, 11.4, -.6), .26, .22, n, 'GALV'); bx(m, x - .7, x + .7, -1.5, .3, -1.3, .1)
    bx(m, -4.1, 4.1, 4.6, 12.4, -.25, .05, 'METAL', DARK); sign(m, 'f', .05, -3.8, 3.8, 4.8, 12.2, 2, 0, 30, .03); [beam(m, (x, 4.7, -.4), (x, 12.2, -.4), .12, .3, 'GALV') for x in (-3.4, -1.1, 1.1, 3.4)]; [beam(m, (-4, y, -.45), (4, y, -.45), .1, .14, 'GALV') for y in (5.6, 8.4, 11.2) if lod < 2]
    if lod < 2: bx(m, -4.1, 4.1, 4.2, 4.25, .1, .95, 'GALV'); rail(m, [(-4.1, 4.25, .93), (4.1, 4.25, .93)], 1, lod, 1.4, n=2); [(bar(m, (x, 4.3, .9), (x, 4.5, 1.8), .03, lod), m.box((x, 4.55, 1.85), (.35, .08, .12), 'EMISSIVE', COOL, 70)) for x in (-2.7, 0, 2.7)]; ladder(m, (-2.6, .3, -.95), (-2.6, 11, -.95), (0, 0, -1), lod, cage=False)
    return m
model('lmbillboard', billboard, 'landmark', 4.2, 2, 12.4, far=(90, 500, 3500), centre=True, boxes=[(-2.6, -.6, .5, .5, -2, 11), (2.6, -.6, .5, .5, -2, 11)], lights=[(0, 5.5, 2.4, 14, 12, 14, 14, 1.5)], tags='road,city,sign,lit')
def drivein(lod): # screen at the back facing +z, rows of parking with speaker posts, projection hut in front
    m = M(); W = 15; bx(m, -20, 20, -2, .03, -22, 24, 'CONCRETE', (.36, .35, .33), skip='d'); f = lambda u, v: (-W + 2 * W * u, 4 + 15 * v, -19 - 1.2 * math.sin(math.pi * u)); N = (12, 6, 3)[lod]
    u = sign_uv(2, 2); fx = lambda a: u[0][0] + (u[1][0] - u[0][0]) * a; fy = lambda b: u[0][1] + (u[2][1] - u[0][1]) * (.12 + .5 * b); P = lambda a, b, d: V(*f(a, b)) + V(0, 0, d)
    for i in range(N): a, b = i / N, (i + 1) / N; m.poly([P(a, 0, 0), P(b, 0, 0), P(b, 1, 0), P(a, 1, 0)], 'METAL', DARK); m.poly([P(b, 0, -.3), P(a, 0, -.3), P(a, 1, -.3), P(b, 1, -.3)], 'SIDING', (.6, .6, .57), 4, [(-30 * b, 4), (-30 * a, 4), (-30 * a, 19), (-30 * b, 19)]); c = [P(.02 + .96 * a, .03, .04), P(.02 + .96 * b, .03, .04), P(.02 + .96 * b, .97, .04), P(.02 + .96 * a, .97, .04)]; m.poly(c, 'SIGN', (1, 1, 1), 24, [(fx(a), fy(0)), (fx(b), fy(0)), (fx(b), fy(1)), (fx(a), fy(1))]); m.poly([P(a, 1, -.3), P(a, 1, 0), P(b, 1, 0), P(b, 1, -.3)], 'METAL', DARK); m.poly([P(a, 0, 0), P(a, 0, -.3), P(b, 0, -.3), P(b, 0, 0)], 'METAL', DARK)
    for s in (0, 1): e = [P(s, 0, 0), P(s, 0, -.3), P(s, 1, -.3), P(s, 1, 0)]; m.poly(e if s else e[::-1], 'METAL', DARK)
    for x in (-13, -6.5, 0, 6.5, 13): z = -19 - 1.2 * math.cos(math.pi * x / 30) - .55; beam(m, (x, -1, z), (x, 18.6, z), .35, .4, 'GALV', up=(0, 0, 1)); beam(m, (x, -.5, z - 2.0 if abs(z) < 19 else z - .9), (x, 12, z), .2, .2, 'GALV', up=(0, 0, 1)); lod < 2 and [bar(m, (x, y, z), (x, y - 3, z - 1.6), .05, lod, 'GALV') for y in ()]
    bx(m, -4, 4, -1, 3.4, 17, 22, 'SIDING', (.72, .20, .16), 0); bx(m, -4.6, 4.6, 3.4, 3.65, 16.2, 22.6, 'METAL', WHITE); quad(m, 'b', 17, -.9, .9, 2.0, 2.8, 'EMISSIVE', (.75, .88, 1), 30, .03); pane(m, 'f', 22, -3.4, 1.2, 1.2, 2.6, 6, .03, WHITE, lod); quad(m, 'f', 22, 1.9, 3, .05, 2.2, 'WOOD', TIM, d=.03); text(m, 'STAR DRIVE IN', 'f', 22.6, 0, 3.75, 1.1, lod, col=(1, .30, .45), par=50, d=-.2)
    if lod < 2:
        for r, z in enumerate((-8, 0, 8)):
            for x in range(-16, 17, 4): m.cyl((x, 0, z), (x, 1.15, z), .05, .05, (6, 4)[lod], 'METAL', WHITE); lod == 0 and [m.box((x + s * .14, 1.2, z), (.09, .13, .07), 'METAL', (.5, .52, .54)) for s in (-1, 1)]; m.poly([(x + 1.95, .05, z + 2.6), (x + 2.05, .05, z + 2.6), (x + 2.05, .05, z - 2.2), (x + 1.95, .05, z - 2.2)], 'METAL', WHITE)
        for x in (-19, 19): m.cyl((x, 0, 23), (x, 2.4, 23), .08, .08, 6, 'METAL', RED); m.box((x, 2.5, 23), (.14, .14, .14), 'EMISSIVE', (1, .3, .45), 60)
    return m
model('lmdrivein', drivein, 'landmark', 20, 24, 19, far=MIDFAR, centre=True, boxes=[(x, -20.6, .5, 1.0, -1, 19) for x in (-13, -6.5, 0, 6.5, 13)] + [(0, 19.5, 4, 2.5, -1, 3.6)], lights=[(-7, 10, -15, 34, 18, 9, 34, 5), (7, 10, -15, 34, 18, 9, 34, 5), (0, 3.0, 23.6, 14, 6, 8, 10, .5)], tags='suburb,fun,drive,lit')
def pits(lod): # paddock building: eight garages open towards the pit lane (+z), 6.2 m wide and 4 m high; race control at the left end
    m = M(); C = (.84, .85, .86); X0, X1 = -36, 28; w = 8
    bx(m, -45, 30, -2.5, .03, -8, 11, 'CONCRETE', (.48, .48, .47), skip='d'); holes(m, 'f', 6, X0, X1, 0, 5, [(X0 + .9 + k * w, X0 + 7.1 + k * w, 0, 4) for k in range(8)], .3, 'CONCRETE', C, 0, ('CONCRETE', (.7, .7, .68), 0), lod); holes(m, 'b', -8, X0, X1, 0, 5, [(X0 + 3 + k * w, X0 + 4.2 + k * w, 0, 2.2) for k in range(8)] if lod < 2 else [], .3, 'CONCRETE', C, 0, ('CONCRETE', (.7, .7, .68), 0), lod); quad(m, 'r', X1, -8, 6, 0, 5, 'CONCRETE', C)
    lod < 2 and [quad(m, 'b', -8, X0 + 3 + k * w, X0 + 4.2 + k * w, .03, 2.2, 'METAL', (.25, .3, .36), d=-.1) for k in range(8)]
    for k in range(9 if lod < 2 else 0): x = X0 + k * w; bx(m, x + (0 if k == 0 else -.15), x + (0 if k == 8 else .15) + (.15 if k == 0 else 0), .03, 4.6, -7.7, 5.7, 'CONCRETE', (.80, .80, .79), skip='d')
    m.poly([(X0, 4.6, -8), (X1, 4.6, -8), (X1, 4.6, 5.8), (X0, 4.6, 5.8)], 'CONCRETE', (.7, .7, .68)); lod == 2 and m.poly([(X0, .5, 3), (X1, .5, 3), (X1, 4.6, 3), (X0, 4.6, 3)], 'METAL', (.12, .12, .13))
    for k in range(8):
        x = X0 + 4 + k * w; c = ((.70, .08, .05), (.05, .2, .5), (.85, .55, .06), (.08, .34, .2))[k % 4]; quad(m, 'f', 6, x - 3.1, x + 3.1, 4.15, 4.85, 'METAL', c, d=.04)
        if lod < 2: text(m, '12340714'[k], 'f', 6, x, 4.22, .56, 1, 'METAL', WHITE, 0, .045, .02); m.box((x, 4.52, 1), (1.4, .05, .12), 'EMISSIVE', COOL, 60); m.box((x, 4.52, -4), (1.4, .05, .12), 'EMISSIVE', COOL, 60); bx(m, x - 3.5, x - 2.6, .03, 1.1, -7.5, -5.5, 'METAL', c); bx(m, x - 1.5, x + 3.3, .03, .95, -7.6, -6.9, 'METAL', (.3, .32, .34)); [m.cyl((x + 3.1, .03 + .26 * j, -4.6), (x + 3.1, .28 + .26 * j, -4.6), .32, .32, (14, 7)[lod], 'RUBBER', par=1) for j in range(4)]; m.box((x, 4.05, 5.6), (3.05, .25, .2), 'METAL', (.6, .62, .64))
    bx(m, X0, X1, 5, 5.4, -9, 10, 'METAL', C); bx(m, X0 + 2, X1 - 1, 5.4, 9.4, -7, 5, 'CONCRETE', C, skip='df'); quad(m, 'f', 5, X0 + 2, X1 - 1, 5.4, 9.4, 'CURTAIN', (1, 1, 1), curtain(0, 41, 1)); f = lambda u, v: (X0 - .5 + (X1 - X0 + 1) * u, 9.6 + 2.0 * (1 - v) ** 1.5, 10.6 - 18.6 * v); shell(m, f, (8, 4, 1)[lod], (6, 3, 2)[lod], .3, 'METAL', (.88, .89, .9), 0, ('METAL', (.70, .71, .72), 0)); rail(m, [(X0, 5.4, 9.9), (X1, 5.4, 9.9)], 1.05, lod, 2)
    [m.cyl((x, 5.4, 8.8), (x, f(.5, .1)[1] - .35, 8.8), .14, .14, (8, 5, 3)[lod], 'METAL', STEEL, caps=False) for x in range(X0 + 4, X1, 12)]
    bx(m, -45, X0, -2.5, 12.0, -8, 6, 'CONCRETE', (.24, .26, .29)); bx(m, -45.6, X0 + .8, 12, 12.4, -8.6, 7.4, 'METAL', C); [quad(m, sd, p, a, b, 8.4, 11.6, 'CURTAIN', (1, 1, 1), curtain(0, 43, 1), .05) for sd, p, a, b in (('f', 6, -44.5, X0 - .5), ('l', -45, -7, 5.5))]; sign(m, 'f', 6, -44.4, -36.6, 5.9, 7.85, 1, 12, 34, .06); quad(m, 'f', 6, -42.5, -38.5, .05, 3.4, 'SHOP', (1, 1, 1), 81, .05); bar(m, (-43, 12.4, -5), (-43, 17, -5), .06, lod); text(m, 'PADDOCK', 'f', 10.6, -4, 11.95, 1.9, lod, par=36, d=-.6)
    return m
model('lmpits', pits, 'landmark', 45.6, 11, 17, far=FAR, centre=True, boxes=[(-40.5, -1, 4.5, 7, -2.5, 12), (-4, -7.4, 32, .7, -2.5, 5)] + [(-36 + k * 8, -.8, .5 if 0 < k < 8 else .3, 6.8, 0, 5) for k in range(1, 9)], lights=[(x, 4.0, 7.5, 26, 28, 30, 19, 1.5) for x in (-28, -12, 4, 20)], tags='race,drive,lit')
def gantry(lod): # start gantry across a road along z: 17 m clear between the towers, 6.2 m clear height
    m = M(); C = (.10, .11, .125)
    for s in (-1, 1): lattice(m, lambda y: .92, [0, 2, 4, 6, 8] if lod == 0 else [0, 4, 8] if lod == 1 else [0, 8], .09, .045, lod, col=C, c=(s * 9.4, 0), x=lod == 0); bx(m, s * 9.4 - .9, s * 9.4 + .9, -2, .25, -.9, .9)
    N = (18, 8, 3)[lod]
    for y in (6.4, 8.2): [bar(m, (-10, y, z), (10, y, z), .08, lod, col=C) for z in (-.6, .6)]
    for k in range(N): a, b = -10 + 20 * k / N, -10 + 20 * (k + 1) / N; [bar(m, (a, 6.4 if k % 2 else 8.2, z), (b, 8.2 if k % 2 else 6.4, z), .045, lod, col=C) for z in (-.6, .6)]; lod < 2 and bar(m, (a, 6.4, -.6), (b, 6.4, .6), .04, lod, col=C)
    for sd, z in (('f', .7), ('b', -.7)): bx(m, -8.4, 8.4, 6.7, 8.9, *sorted((z, z * 1.2)), 'METAL', (.03, .03, .035)); sign(m, sd, z * 1.2, -4.2, 4.2, 6.75, 8.85, 1, 12, 34, .03); [quad(m, sd, z * 1.2, x + dx, x + dx + .5, 6.8 + y, 7.3 + y, 'METAL', WHITE if (i + j) % 2 else (.02, .02, .02), d=.03) for x in (-8.2, 5.2) for i, dx in enumerate((0, .5, 1, 1.5, 2, 2.5)) for j, y in enumerate((0, .5, 1, 1.5)) if lod < 2]; lod == 2 and [quad(m, sd, z * 1.2, *e, 6.8, 8.8, 'METAL', (.45, .45, .45), d=.03) for e in ((-8.2, -5.2), (5.2, 8.2))]
    for k in range(5): # five pairs of start lights
        x = -2.4 + 1.2 * k; bx(m, x - .28, x + .28, 5.75 + .5, 6.72, -1.05, -.78, 'METAL', (.03, .03, .035)); [m.cyl((x, 6.49, -1.05), (x, 6.49, -1.09), .17, .17, (12, 7, 5)[lod], 'EMISSIVE', (1, .04, .02), 100)]
    [m.box((x, 6.32, .3), (.4, .05, .15), 'EMISSIVE', COOL, 80) for x in (-6, 0, 6)]
    return m
model('lmgantry', gantry, 'landmark', 10.4, 1.2, 9, far=(90, 450, 3000), centre=True, boxes=[(-9.4, 0, .9, .9, -2, 8), (9.4, 0, .9, .9, -2, 8), (0, 0, 10, .9, 6.2, 9)], lights=[(-5, 6.2, .5, 24, 25, 27, 16, .8), (5, 6.2, .5, 24, 25, 27, 16, .8)], tags='race,road,drive,lit')
def garage(lod): # tuning shop with two open bays, 4.6 m wide and 3.8 m high
    m = M(); C = (.13, .14, .155); inn = ('CONCRETE', (.80, .79, .76), 0); X, Z = 11, 7
    bx(m, -X, X, -2.5, .03, -Z, Z + 3, 'CONCRETE', (.46, .46, .45), skip='d'); holes(m, 'f', Z, -X, X, 0, 5.4, [(-10, -5.4, 0, 3.8), (-4.4, .2, 0, 3.8)], .25, 'SIDING', C, 4, inn, lod); holes(m, 'b', -Z, -X, X, 0, 5.4, [], .25, 'SIDING', (.3, .31, .32), 4, inn, lod); [holes(m, sd, s * X, -Z, Z, 0, 5.4, [(-4, 1, 3.2, 4.4)], .25, 'SIDING', (.3, .31, .32), 4, inn, lod) for s, sd in ((-1, 'l'), (1, 'r'))]; [quad(m, sd, s * X, -4, 1, 3.2, 4.4, 'GLASS', d=-.12) for s, sd in ((-1, 'l'), (1, 'r'))]
    m.poly([(-X, 4.9, -Z), (X, 4.9, -Z), (X, 4.9, Z - .25), (-X, 4.9, Z - .25)], 'CONCRETE', (.62, .62, .6)); m.poly([(-X, 5.2, Z), (X, 5.2, Z), (X, 5.2, -Z), (-X, 5.2, -Z)], 'ROOF'); [bx(m, *e, 5.3, 5.65, *g, 'METAL', (.5, .06, .05), skip='') for e, g in (((-X - .12, X + .12), (Z - .2, Z + .12)), ((-X - .12, X + .12), (-Z - .12, -Z + .2)), ((-X - .12, -X + .2), (-Z + .2, Z - .2)), ((X - .2, X + .12), (-Z + .2, Z - .2)))]
    bx(m, .75, 1.0, .03, 4.9, -Z + .25, Z - .25, *inn, skip='du'); quad(m, 'f', Z, 1.4, 10.4, .1, 3.8, 'SHOP', (1, 1, 1), 91, .04); sign(m, 'f', Z, -10, -3.6, 4.0, 5.3, 1, 11, 44, .12) if 0 else None
    bx(m, -7.9, -.3, 5.65, 7.65, Z - .5, Z - .2, 'METAL', DARK); sign(m, 'f', Z - .2, -7.8, -.4, 5.75, 7.55, 1, 11, 44, .03); lod < 2 and [bar(m, (x, 5.2, Z - 1.6), (x, 7.4, Z - .5), .05, lod) for x in (-7, -1.2)]; text(m, 'TUNE', 'f', Z, 5.9, 4.1, 1.1, lod, col=(.25, .85, 1), par=60, d=.08, th=.08)
    for x in (-7.7, -2.1): # lamps, two-post lift, rolled up door
        m.box((x, 4.8, 3), (1.5, .05, .1), 'EMISSIVE', COOL, 80); m.box((x, 4.8, -2), (1.5, .05, .1), 'EMISSIVE', COOL, 80); lod < 2 and m.cyl((x - 2.3, 4.1, Z - .6), (x + 2.3, 4.1, Z - .6), .28, .28, (12, 6)[lod], 'METAL', (.6, .62, .64))
    if lod < 2:
        for s in (-1, 1): bx(m, -2.1 + s * 1.65 - .16, -2.1 + s * 1.65 + .16, .03, 3.6, -3.2, -2.8, 'METAL', (.10, .28, .55)); [beam(m, (-2.1 + s * 1.6, 1.75, -3), (-2.1 + s * .7, 1.75, -3 + d), .1, .1, 'METAL', YEL) for d in (-1.1, 1.1)]
        car = M(); extr(car, [(2.1, .35), (2.15, .62), (1.2, .85), (.5, 1.24), (-.7, 1.26), (-1.6, .95), (-2.1, .92), (-2.15, .4)], -.84, .84, 'VPAINT'); extr(car, [(1.08, .87), (.46, 1.18), (-.68, 1.2), (-1.4, .95)], -.855, .855, 'GLASS'); [wheel(car, s * .74, .32, z, .32, .22, lod) for s in (-1, 1) for z in (1.3, -1.3)]; m.add(car, (-2.1, 1.5, -3.0)) # a car up on the lift
        bx(m, -10.6, -9.7, .03, .95, -6, 2, 'METAL', (.6, .08, .05)); bx(m, -10.74, -10.68, 1.3, 2.9, -5.5, 1.5, 'METAL', (.75, .76, .78)); R = random.Random(12); lod == 0 and [m.box((-10.62, 1.5 + .28 * (k % 5), -5.2 + .33 * (k // 5) * 1.0), (.03, .09, .03), 'METAL', R.choice((DARK, RED, STEEL, YEL))) for k in range(0, 100)]
        for x, z, n in ((-.1, -6.0, 5), (-.1, -5.2, 4), (10.2, 8.2, 4), (9.4, 8.4, 3), (-10.5, 8, 2)): [m.cyl((x, .03 + .24 * j, z), (x, .25 + .24 * j, z), .33, .33, (16, 8)[lod], 'RUBBER', par=1) for j in range(n)]
        [bx(m, x - .5, x + .5, .03, 1.5, -6.6, -6.1, 'METAL', c) for x, c in ((-8.4, RED), (-7.2, RED), (-5.6, DARK))]; m.cyl((-4.6, .5, -6.2), (-4.6, 1.9, -6.2), .3, .3, (12, 6)[lod], 'METAL', BLUE); [bx(m, x - 1.1, x + 1.1, 5.2, 6.3, -4.5, -3, 'METAL', (.68, .7, .7)) for x in (4, 7)]
        for x in (-10, -5.4, -4.4, .2): m.cyl((x, 0, Z + .5), (x, .95, Z + .5), .07, .07, 8, 'METAL', YEL)
    return m
model('lmtuninggarage', garage, 'landmark', 11.2, 10, 7.7, far=(100, 500, 3000), centre=True, boxes=[(-11, 0, .3, 7, -2.5, 5.6), (0, -6.9, 11, .3, -2.5, 5.6), (6, 0, 5.2, 7, -2.5, 5.6), (-4.9, 6.9, .5, .25, 0, 5.6), (-10.5, 6.9, .5, .25, 0, 5.6), (-10.1, -2, .7, 4, 0, 1), (-2.1, -3, 1.9, 2.2, 0, 3.4), (-6.8, -6.3, 2.2, .5, 0, 1.6), (0, 6.9, 11, .3, 3.8, 7.6)], lights=[(-7.7, 4.3, 3, 26, 28, 31, 14, 1), (-2.1, 4.3, 3, 26, 28, 31, 14, 1), (5.9, 3.6, 8.6, 14, 14, 13, 11, .8)], tags='city,suburb,shop,garage,race,drive,lit')
done()
