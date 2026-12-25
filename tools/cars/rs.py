# MIKAZUKI RS: wide, low, fast estate with flared arches, a big honeycomb grille and oval exhausts.
import types
from kit import *
from cabin import *
S = Sheet(.0039536, 609.25, 401, (.0038, 1506.5, 393), (.00377, 290.5, 849)); WB = 1.45, 1.45; R = .368; TRACK = .80, .812; colour = (.115, .125, .14)
def fr(*P): return outline(*[((q[0] - 1506.5) * .0038, (393 - q[1]) * .00405, *q[2:]) for q in P]) # the front view of the sheet is drawn 6 % too wide
def flank(s, y): # blisters round the wheels with a crisp upper edge, and the wedge along the foot of the doors
    f, r = np.hypot(s - WB[0], y - R), np.hypot(s + WB[1], y - R); low = ss(.10, .30, y); e = .33 + .045 * ss(.9, -.9, s); d = y - e
    return .050 * (1 - ss(.435, .580, f)) + .066 * (1 - ss(.435, .600, r)) + .020 * np.where(d > 0, np.exp(-(d / .085) ** 2), np.exp(-(d / .16) ** 2)) * ss(.98, .70, s) * ss(-.98, -.70, s) * low
def deck(x, s): a = .27 + .10 * ss(2.1, .9, s); b = .54 + .20 * ss(2.1, 1.0, s); return .009 * ss(a - .07, a + .07, x) * (1 - ss(b - .11, b + .02, x)) * ss(.85, 1.15, s) * ss(2.28, 2.0, s) # two folds over the bonnet
body = Body(wbF=WB[0], wbR=WB[1], R=R, arch=.396, yw=.55, up=.34, low=.20, crown=.03, lip=.008, flank=flank, deck=deck, kside=.075, kend=.05,
    bonnet=spl((-2.4, .955), (-2.2, 1.0), (-1.8, 1.0), (.7, .98), (.95, .985), (1.2, .982), (1.5, .952), (1.8, .898), (2.0, .842), (2.15, .785), (2.28, .725), (2.4, .66)),
    wing=spl((-2.4, .90), (-2.25, .955), (-2.0, 1.0), (-1.5, 1.018), (-.8, 1.012), (0, .998), (.7, .982), (1.05, .965), (1.35, .940), (1.6, .905), (1.8, .855), (2.0, .795), (2.15, .748), (2.3, .70)), x0=.42, x1=.74,
    wide=spl((-2.4, .85), (-2.1, .872), (-1.8, .888), (-1.4, .894), (-.8, .888), (.6, .888), (1.2, .890), (1.6, .888), (1.9, .880), (2.3, .86)),
    bottom=spl((-2.42, .215), (-2.2, .185), (-1.9, .150), (-1.5, .14), (1.4, .135), (2.0, .125), (2.35, .135)), nose=spl((.10, 2.27), (.19, 2.325), (.30, 2.305), (.5, 2.318), (.67, 2.322), (.76, 2.27), (.9, 2.10)),
    tail=spl((.2, -2.30), (.30, -2.372), (.42, -2.40), (.555, -2.402), (.64, -2.332), (.78, -2.318), (.90, -2.326), (.97, -2.305), (1.05, -2.235)),
    sweepF=spl((0, 0), (.2, .004), (.35, .016), (.50, .050), (.60, .095), (.68, .150), (.78, .245), (.85, .37), (.92, .56)), sweepR=spl((0, 0), (.2, .004), (.36, .018), (.52, .055), (.66, .115), (.76, .195), (.84, .32), (.92, .52)),
    roof=spl((-2.5, .80), (-2.35, .925), (-2.2, 1.055), (-2.05, 1.170), (-1.93, 1.262), (-1.84, 1.318), (-1.72, 1.346), (-1.5, 1.374), (-1.1, 1.410), (-.7, 1.424), (-.3, 1.424), (0, 1.408), (.2, 1.372), (.4, 1.305), (.6, 1.200), (.8, 1.085), (1.0, .965), (1.25, .81)),
    cab=spl((-2.4, .60), (-2.1, .665), (-1.7, .728), (-1.1, .762), (-.4, .770), (.4, .765), (.95, .735)), belt=1.0, lean=.42, lean2=.38, rcrown=.10, cabf=1.12, cabe=-2.5, cabr=spl((.5, -1.8), (.85, -2.10), (.97, -2.235), (1.07, -2.36), (1.2, -2.5), (1.5, -2.6)), kroof=.10, kcab=.05)
box_ = (0, .06, -2.46), (1.05, 1.47, 2.42)
C = Cabin(.355, -.05, .40, -.18, 1.105, 1.02, .585, .915, .735, .985, -1.25, .465, .775, mirror=(0, .080, .43), shelf=(1.0, -2.12))
T = style(dials='big', vents='slats', seat='sport', gear='', rear=True, toggles=False, insert=LEATHER, insertcol=(.055, .055, .058), stitch=(.42, .07, .05), accent=(.40, .03, .02), screen=(.130, .066), screenpos='top', ambient=(.9, .10, .06))
def wave(c, o, n, k=1): # four linked V in chrome
    q = [((i - 4) * .0335 * k, (.021 if i % 2 == 0 else -.021) * k) for i in range(9)]; u = unit(np.cross(A(0, 1, 0), n)); v = np.cross(n, u); P = []
    for a, b in zip(q, q[1:]): P += [A(*a) * (1 - t) + A(*b) * t for t in (.08, .92)] # small flats at the turns
    c.tube([o + u * a + v * b + n * .008 for a, b in P], .0062 * k, CHROME, n=6, up=n, flat=.9)
CAP = [(oval((0, 0), .026, .026, n=20), ENAMEL, (.02, .02, .022)), (A((-.018, .007), (-.013, .007), (-.009, -.002), (-.004, .007), (.004, .007), (.009, -.002), (.013, .007), (.018, .007), (.011, -.008), (.007, -.008), (0, .003), (-.007, -.008), (-.011, -.008))[::-1], CHROME, (1, 1, 1))]
def tiles(c, C_, N, h, part): # small flat lights: middle points, normals, half sizes
    for o, n in zip(C_, N): u = unit(np.cross(A(0, 1, 0), n)); v = np.cross(n, u); c.add([o - u * h[0] - v * h[1], o + u * h[0] - v * h[1], o + u * h[0] + v * h[1], o - u * h[0] + v * h[1]], [n] * 4, [(0, 1, 2), (0, 2, 3)], part, (1, 1, 1), None, True)
def comb(c, K, P, off, w=.100, h=.052, r=.0032): # honeycomb of real bars, ridged towards the front, before the dark mesh
    e = []; V, N, T = [], [], []; hi = P.max(0); L = lambda p: sd(P, np.atleast_2d(p))[0] < -.006; x0 = P[:, 0].min(); cx = 0 if x0 < 0 else x0; n = int((hi[0] - cx) / w * 1.34) + 2
    for i in range(0, n):
        for j in range(-1, int((hi[1] - P[:, 1].min()) / h) + 2):
            a = A(cx + i * w * .75, P[:, 1].min() + (j + (i % 2) * .5) * h); q = [a + (w * .25, h / 2), a + (w * .5, 0), a + (w * .25, -h / 2), a + (-w * .25, -h / 2)]; e += [(q[k], q[k + 1]) for k in range(3)]
    for a, b in e:
        t = [t for t in np.linspace(0, 1, 9) if L((abs(a[0] * (1 - t) + b[0] * t), a[1] * (1 - t) + b[1] * t) if x0 < 0 else a * (1 - t) + b * t)]
        if len(t) > 1 and min(a[0], b[0]) > -.03: g, m = K.trace(FRONT, [a * (1 - t[0]) + b * t[0], a * (1 - t[-1]) + b * t[-1]], 0); g -= (0, 0, off); q = unit(np.cross(g[1] - g[0], (0, 0, 1))); q = q if q @ np.cross(g[1] - g[0], (0, 0, 1)) > 0 else -q; k = len(V); V += [g[0] + q * r, g[1] + q * r, g[1] + (0, 0, r), g[0] + (0, 0, r), g[0] - q * r, g[1] - q * r]; N += [unit(q + (0, 0, .6))] * 2 + [A(0, 0, 1)] * 2 + [unit(-q + (0, 0, .6))] * 2; T += [(k, k + 1, k + 2), (k, k + 2, k + 3), (k + 3, k + 2, k + 5), (k + 3, k + 5, k + 4)]
    P_, T = np.array(V), np.array(T); f = np.cross(P_[T[:, 1]] - P_[T[:, 0]], P_[T[:, 2]] - P_[T[:, 0]])[:, 2] < 0; T[f] = T[f][:, ::-1]; c.add(P_, N, T, BLACK, (1, 1, 1), None, True)
def lamp(K, V, *P): # outline of a lamp that goes round a corner: each point is given in the view that shows it best
    return outline(*[(*V.flat(K.ray(v, a, b)[0]), r) for v, a, b, r in P])
def floor(c, K, x=.80, inner=.50): # a few large faces take the place of the fine mesh below the car, a little higher so that the seam does not show
    m = K.mids(); w = (K.part == UNDER) & (K.norms()[:, 1] < -.93) & (np.abs(m[:, 0]) < x - .02) & (m[:, 1] < K.f.bottom(m[:, 2]) + .02) & (m[:, 2] < 2.1) & (m[:, 2] > -2.2); K.drop(w); a = K.f.arch; e = [2.14, WB[0] + a, WB[0] - a, a - WB[1], -a - WB[1], -2.24]
    u = np.linspace(.3, x, 40); wide = lambda s: u[K.f(np.stack([u, 0 * u + K.f.bottom(s) + .03, 0 * u + s], 1)) < 0].max() - .015 # round at both ends, like the car
    for i in range(5): s_ = np.linspace(e[i], e[i + 1], 6 if i in (0, 4) else 2); c.loft([[(k * h, K.f.bottom(s) + .004, s) for k in (-1, 0, 1)] for s in s_ for h in [wide(s) if i % 2 == 0 else inner]], UNDER, closed=False)
def tuck(c, f, k0): # moves what the cabin pushes through the skin back inside, and takes needless points out of its large meshes
    b = sum(len(p) for p in c.P[:k0])
    for k in range(k0, len(c.P)):
        s = types.SimpleNamespace(P=c.P[k], N=c.N[k], T=c.T[k] - b, part=c.M[k], col=c.C[k], dip=np.zeros(len(c.P[k])))
        if len(s.T) > 500: [Skin.thin(s, .0006, .25, .20) for _ in range(3)]; c.T[k], c.M[k], c.C[k] = s.T + b, s.part, s.col
        b += len(s.P)
        for _ in range(3): d = np.maximum(f(c.P[k]) + .012, 0); c.P[k] = c.P[k] - unit(grad(f, c.P[k])) * d[:, None]
def lining(car, K, y0, col=(.1, .1, .11)): # as shell() in kit.py, with far fewer triangles
    d = .028; k = Skin(K.f, (-1.05, y0 - .1, K.lo[2]), K.hi, (.05, .08)[car.lod], HEAD, -d, (.04, .08)[car.lod])
    for view, P, where in K.holes: k.area(view, P, 99, on=(HEAD,), where=where, face=.1)
    f = lambda p: y0 - p[..., 1]; k.cut(f, np.ones(len(k.T), bool)); k.drop(~(k.inside(f) & (k.part == HEAD)))
    for _ in range(3): k.thin(.0015, .3, .14)
    car.inside = True; car.add(k.P, -k.N, k.T[:, ::-1], HEAD, col); car.inside = False
def mirror(c, m, h, foot, eye, part, low=BLACK): # like door_mirror(), with a flat top, a tip that rises and a repeater along the edge
    m, h, foot = A(*m), A(*h), A(*foot); w = unit(unit(eye - m) + unit(A(.10, -.05, -1))) # the housing opens the way the driver's glass looks, or its edge would cover the glass
    def f(p): x = (p - m) / h; t = np.clip(x[..., 0] * .5 + .5, 0, 1); y = x[..., 1] / (1 - .42 * t * t) - .22 * t * t; k = (np.abs(x[..., 0]) ** 3 + np.abs(y) ** 2.7 + np.abs(x[..., 2]) ** 2.4) ** (1 / 2.7); return smax((k - 1) * h.min(), (p - m) @ w - h[2] * .36, .016)
    if c.lod == 2: c.box(m, h * .8, part, mirror=True); return
    K = Skin(f, m - h * 1.25, m + h * 1.25, (.013, .034)[c.lod], part); cut = lambda p: p[..., 1] - m[1] + h[1] * .30 - .10 * (p[..., 0] - m[0]); K.cut(cut, np.ones(len(K.T), bool)); K.part[K.inside(cut)] = low; K.thin(.0008, .06, .28); K.thin(.0008, .06, .28); c.add(K.P, K.N, K.T, K.part, mirror=True)
    q, n = K.trace(FRONT, [(m[0] + h[0] * u, m[1] - h[1] * (.24 - .10 * u)) for u in (-.1, .3, .6, .82)], .001); c.tube(q, .0032, BLINK, n=5, mirror=True, up=n, flat=.6)
    c.tube([foot, foot * .45 + (m - (0, h[1] * .8, 0)) * .55, m - (0, h[1] * .55, 0)], [.026, .017, .022], PLASTIC, flat=1.8, mirror=True, up=(0, 0, 1))
    for sg in (1, -1): glass_mirror(c, (m + w * (h[2] * .36 + .004)) * (sg, 1, 1), eye, A(sg * .10, -.05, -1), h[:2] * (.84, .74), 1.4, .74, 0)
def make(lod):
    c = Car(lod); K = Skin(body, (-1.05, *box_[0][1:]), box_[1], (.050, .070, .095)[lod], fine=(.028, .06, .08)[lod]); hi = lod == 0; K.adapt((.0007, .003, .006)[lod], (.017, .04, .065)[lod], (.15, .30, .45)[lod], lambda p: (p[:, 1] > .2) & (np.minimum(np.hypot(p[:, 2] - WB[0], p[:, 1] - R), np.hypot(p[:, 2] + WB[1], p[:, 1] - R)) > .37))
    sx = lambda px: (609.25 - px) * .0039536; sy = lambda py: (401 - py) * .0039536; rx = lambda px: (px - 290.5) * .00377; ry = lambda py: (849 - py) * .00377; fx = lambda px: (px - 1506.5) * .0038; fy = lambda py: (393 - py) * .00405
    if hi: [K.near(lambda p, s=s: np.hypot(p[..., 2] - s, p[..., 1] - R) - .505, .026, .03) for s in (WB[0], -WB[1])] # the edge of the blisters
    # windows
    dlo = S.side((412, 155, .01), (445, 128, .1), (482, 101, .2), (525, 79, .2), (575, 64, .2), (690, 55, .5), (850, 57, .5), (955, 69, .2), (1000, 86, .15), (1082, 138, .02), (1070, 141, .05), (700, 146, .5))
    glass = pane(c, K, SIDE, dlo, rim=.010, frame=.012); K.area(SIDE, S.side((685, 40, 0), (711, 40, 0), (700, 160, 0), (657, 160, 0)), BLACK, on=(glass,)); K.area(SIDE, S.side((845, 40, 0), (858, 40, 0), (932, 155, 0), (906, 155, 0)), BLACK, on=(glass,))
    pane(c, K, FRONT, outline((-.715, 1.005, .04), (-.545, 1.335, .07), (0, 1.362, .5), (.545, 1.335, .07), (.715, 1.005, .04), (0, .985, .6)), rim=.030, where=lambda q: (q[:, 2] > .05) & (q[:, 2] < 1.1))
    pane(c, K, BACK, outline((-.635, 1.045, .05), (-.520, 1.285, .08), (0, 1.300, .5), (.520, 1.285, .08), (.635, 1.045, .05), (0, 1.030, .6)), TINT, rim=.030, where=lambda q: (q[:, 2] < -1.7) & (q[:, 1] > .98), face=.05)
    # front lamps: a dark housing, a row of projectors, a bright line with a tick at its outer end
    hd = View(.42, .10, .9); hl = lamp(K, hd, (FRONT, fx(1640), fy(211), .012), (FRONT, fx(1700), fy(196), .1), (SIDE, sx(150), sy(204), .010), (SIDE, sx(144), sy(212), .02), (SIDE, sx(118), sy(231), .02), (FRONT, fx(1690), fy(232), .03), (FRONT, fx(1666), fy(226), .02))
    hollow(c, K, hd, hl, -hd.d * .055, BLACK, BLACK, LENS if hi else LENS, rim=.006, rimpart=BLACK, face=.05)
    if lod < 2:
        q, n = K.trace(FRONT, [(fx(x), fy(y)) for x, y in ((1647, 213), (1660, 219.5), (1678, 219), (1700, 216.5), (1722, 213.5))], -.016); c.tube(q, .0055, DRL, n=6, mirror=True, up=n, flat=.6)
        for a, b in (((1722, 213.5), (1728, 200)), ((1723, 214), (1731, 221))): q, n = K.trace(FRONT, [(fx(a[0]), fy(a[1])), (fx(b[0]), fy(b[1]))], -.016); c.tube(q, .0055, DRL, n=6, mirror=True, up=n, flat=.6)
        for i in range(5):
            x = 1669 + i * 11.5; o, n = K.ray(FRONT, fx(x), fy(210.5 - i * 1.6)); d = unit(n * .4 + (0, 0, 1)); tiles(c, [o - n * .022], [d], (.0145, .0125), BOWL); c.disc(o - n * .0195, d, .0100, BULB, seg=12, dome=.005, mirror=True)
        if hi:
            for i in range(6): q, n = K.trace(FRONT, [(fx(1668 + i * 8), fy(224)), (fx(1671 + i * 8), fy(229))], -.018); c.tube(q, .0028, DRL if i < 3 else BLINK, n=5, mirror=True)
    else: q, n = K.trace(FRONT, [(fx(x), fy(y)) for x, y in ((1647, 213), (1678, 219), (1722, 213.5))], .003); c.tube(q, .008, DRL, n=4, mirror=True, up=n, flat=.6) # the lamps still shine from afar
    # grille, side intakes, lower slot
    gr = fr((1393, 216, .02), (1620, 216, .02), (1663, 245, .015), (1641, 330, .045), (1630, 341, .03), (1383, 341, .03), (1372, 330, .045), (1350, 245, .015)); gr = outline(*[(q[0], q[1], 0) for q in gr]); hollow(c, K, FRONT, gr, (0, 0, -.055), PLASTIC, HONEY, face=.1, rim=.018, rimpart=BLACK)
    si = fr((1684, 263, .02), (1722, 257, .02), (1731, 268, .03), (1734, 305, .04), (1726, 347, .015), (1662, 332, .015)); hollow(c, K, FRONT, si, (-.055, 0, -.075), PLASTIC, HONEY, face=.03, rim=.006, rimpart=BLACK)
    hollow(c, K, FRONT, fr((1373, 347, .01), (1640, 347, .01), (1664, 356, .01), (1349, 356, .01)), (0, 0, -.06), PLASTIC, UNDER, face=.1)
    if hi:
        comb(c, K, gr, .018); comb(c, K, si, .016, .060, .040, .0026)
        for i in range(2): q, n = K.trace(FRONT, [(fx(1716 + i * 7), fy(y)) for y in (264, 285, 305, 325, 342)], -.004); c.tube(q, .006, BLACK, n=6, mirror=True, up=n, flat=2.2)
    # rear lamps, joined by a row of small lights
    tv = View(.6, 0, -.8); tl = lamp(K, tv, (BACK, rx(387), ry(629), .006), (BACK, rx(398), ry(616), .02), (BACK, rx(470), ry(610), .06), (SIDE, sx(1121), sy(164), .006), (SIDE, sx(1156), sy(204), .012), (BACK, rx(490), ry(648), .02), (BACK, rx(418), ry(648), .03))
    back = lambda q: q[:, 2] < -1.75
    if lod < 2: hollow(c, K, tv, tl, -tv.d * .045, BLACK, BLACK, LENS, rim=.005, rimpart=BLACK, face=.02, where=back)
    else: K.area(tv, tl, BLACK, face=.02, where=back)
    band = S.rear((190, 623.5, 0), (391, 623.5, 0), (391, 634.5, 0), (190, 634.5, 0)); K.area(BACK, band, BLACK, sink=.004, where=back, face=.05)
    if lod == 2: K.area(BACK, S.rear((190, 626, 0), (505, 626, 0), (505, 632, 0), (190, 632, 0)), TAIL, on=(BLACK,), where=back, face=.02)
    else:
        lay = lambda view, pts, r, part, off=-.013, n=6: (lambda q, m: c.tube(q, r, part, n=n, mirror=True, up=m, flat=.6))(*K.trace(view, pts, off))
        lay(BACK, [(rx(x), ry(y)) for x, y in ((392, 629), (430, 628.5), (470, 628.5), (500, 628.5))], .0085, TAIL); a = (sx(1170), sy(184)); lay(SIDE, [(sx(1196), sy(183)), a, (sx(1158), sy(166)), (sx(1130), sy(166))], .0075, TAIL); lay(SIDE, [a, (sx(1162), sy(199))], .0085, TAIL)
        if hi:
            for i in range(10):
                x = 397 + i * 10.4; [tiles(c, *K.trace(BACK, [(rx(x), ry(y))], -.013), (.0065, .0085), k) for y, k in ((621, BRAKE), (637, BLINK if i > 5 else REVERSE if i < 2 else BRAKE))]
            q, n = K.trace(BACK, [(.018 + i * .0385, ry(629)) for i in range(9)], .001); tiles(c, q, n, (.012, .009), TAIL)
        else: K.area(BACK, S.rear((190, 626, 0), (391, 626, 0), (391, 632, 0), (190, 632, 0)), TAIL, on=(BLACK,), where=back, face=.05)
    # rear bumper: dark lower part, a band of honeycomb, oval exhausts
    low = lambda q: (q[:, 2] < -1.95) & (q[:, 1] < .6); top = spl((0, .397), (.50, .397), (.60, .420), (.70, .426), (.84, .423), (.95, .36)); edge = spl((.1, -1.98), (.225, -2.0), (.36, -2.06), (.46, -2.20)); K.area(BACK, lambda p: np.maximum(p[..., 1] - top(np.abs(p[..., 0])), (p[..., 2] - edge(p[..., 1])) * .8), PLASTIC, where=low, face=-.6)
    hollow(c, K, BACK, S.rear((181, 747, .004), (426, 747, .01), (398, 766, .01), (183, 766, .01), (155, 747, .01)), (0, 0, .035), PLASTIC, HONEY, on=(PLASTIC,), where=low, face=.05)
    ex = A(rx(462), .283); hollow(c, K, BACK, oval(ex, .150, .078, p=2.4), (0, 0, .07), PLASTIC, UNDER, on=(PLASTIC,), where=low, face=-.1)
    a = np.linspace(0, 2 * math.pi, (36, 20, 12)[lod] + 1)[:-1]; ring = lambda s, k: np.stack([ex[0] + np.cos(a) * (.128 - k), ex[1] + np.sin(a) * (.062 - k), 0 * a + s], 1)
    c.loft([ring(-2.10, 0), ring(-2.312, 0), ring(-2.320, .003), ring(-2.317, .009), ring(-2.10, .011)], CHROME, caps=False, mirror=True); c.loft([ring(-2.272, .008), ring(-2.271, .009)], UNDER, mirror=True)
    if lod < 2:
        for x in (-52, 52, 107): q = abs(rx(290.5 + x)); c.box((q, .205, -2.275), (.0045, .050, .07), PLASTIC, mirror=x > 0) if x > 0 else None
        for P in (((452, 743), (502, 743)), ((509, 752), (514, 792))): bar(c, K, BACK, *[(rx(x), ry(y)) for x, y in P], .0055, REDLENS, 6, .001, flat=.5)
        hollow(c, K, BACK, outline((-.192, .606, .012), (.192, .606, .012), (.192, .802, .012), (-.192, .802, .012)), (0, 0, .012), PAINT, SEAL, where=back, face=.02, wallcol=(1, 1, 1)); plate(c, .7045, -2.342) # stands free in a pocket
        b, n = K.ray(BACK, 0, .915); wave(c, b, n, .92); b, n = K.ray(FRONT, 0, .632); wave(c, b, A(0, 0, 1), 1.12)
    # gaps, handles, sills
    if lod < 2:
        g = (.0045, .008)[lod]; K.groove(SIDE, S.side((407, 148, .01), (392, 166, .06), (383, 200, .10), (385, 338, .01), (815, 331, .08), (838, 312, .06), (880, 246, .2), (924, 165, .05), (905, 128, .01), (680, 130, 0)), g)
        jB = lambda p: p[..., 2] - sx(661) - .070 * ss(.78, 1.02, p[..., 1]); K.groove(SIDE, lambda p: -jB(p), g, where=lambda q: (q[:, 1] > sy(334)) & (q[:, 1] < 1.03) & (np.abs(q[:, 2] - sx(661)) < .15))
        K.groove(TOP, outline((-.70, .98, .05), (-.735, 1.35, .3), (-.665, 1.85, .3), (-.50, 2.235, .05), (0, 2.30, 1), (.50, 2.235, .05), (.665, 1.85, .3), (.735, 1.35, .3), (.70, .98, .05)), g, where=lambda q: (q[:, 1] > .6) & (q[:, 2] > .4), face=.1)
        K.groove(BACK, outline((-.655, 1.2, 0), (.655, 1.2, 0), (.655, .80, .1), (.625, .59, .08), (.52, .545, .08), (-.52, .545, .08), (-.625, .59, .08), (-.655, .80, .1)), g, where=lambda q: (q[:, 2] < -2.0) & (q[:, 1] < 1.01))
        for x0, y0 in ((597, 181), (840, 175)): # handles with a hand-hold behind them
            m = A(sx(x0 + 30), sy(y0 + 5)); hollow(c, K, SIDE, oval(m, .100, .021, a=.02, p=2.6), (-.018, 0, 0), PAINT, PAINT, rim=0, wallcol=(1, 1, 1)); bar(c, K, SIDE, m - (.106, -.002), m + (.106, .002), .0125, PAINT, 9, .012, flat=.7, seg=10)
        if hi: K.groove(SIDE, oval((-1.86, .80), .062, .062, p=4), .004, .005, where=lambda q: q[:, 0] > 0)
    K.area(SIDE, S.side((402, 367, .005), (446, 351, .03), (770, 346, .03), (822, 361, .005), (822, 372, 0), (402, 372, 0)), PLASTIC, sink=.012, face=-.2)
    edge = lambda p: p[..., 1] - .158 - .06 * np.maximum(-p[..., 2] - 1.75, 0); K.cut(edge, K.mids()[:, 1] < .4); K.part[K.inside(edge) & (K.part == PAINT)] = PLASTIC; K.part[(K.norms()[:, 1] < -.6) & (K.mids()[:, 1] < .30) & np.isin(K.part, (PAINT, PLASTIC))] = UNDER
    wells(c, K, body); floor(c, K)
    if lod < 2: lining(c, K, .985)
    k0 = len(c.P); cabin(c, C, T, K); tuck(c, body, k0)
    # splitter and blades along the sills
    xs = np.linspace(-.90, .90, (25, 13, 7)[lod]); f = 2.365 - body.sweepF(np.abs(xs)) * .92; c.loft([[(x, .118, s - .16), (x, .118, s), (x, .124 + .012 * ss(.6, .9, abs(x)), s + .010), (x, .132 + .012 * ss(.6, .9, abs(x)), s), (x, .132, s - .16)] for x, s in zip(xs, f)], BLACK)
    ss_ = np.linspace(-.99, .99, (13, 7, 3)[lod]); c.loft([[(.80, .112, s), (.905 - .02 * abs(s) ** 3, .112, s), (.915 - .02 * abs(s) ** 3, .120, s), (.905 - .02 * abs(s) ** 3, .128, s), (.80, .135, s)] for s in ss_], BLACK, mirror=True)
    # roof: rails, spoiler with the third brake light, aerial
    s_ = np.linspace(.10, -1.56, (15, 9, 4)[lod]); t = np.linspace(0, 1, len(s_)); q, n = K.trace(TOP, np.stack([.545 - .02 * np.abs(t - .45), s_], 1)); up = .034 * np.minimum(1, np.minimum(t, 1 - t) * 7); c.tube(q + np.stack([0 * up, up - .006, 0 * up], 1), .0125, BLACK, n=8, mirror=True, up=(0, 1, 0), flat=1.1)
    xs = np.linspace(-.60, .60, (21, 11, 5)[lod]); R_ = []
    for x in xs: e = ss(.44, .60, abs(x)); y0 = K.ray(TOP, abs(x), -1.68)[0][1]; y1 = 1.352 - .10 * x * x - .055 * e; tip = -1.985 + .025 * (x / .6) ** 2 + .07 * e; R_.append([(x, y0 - .02, -1.66), (x, y0 + .001, -1.68), (x, y0 * .45 + y1 * .55 + .004, -1.82), (x, y1 + .002, tip + .02), (x, y1 - .006, tip), (x, y1 - .024, tip + .012), (x, y1 - .055, -1.87), (x, y1 - .075, -1.78)])
    c.loft(R_, PAINT); c.box((0, 1.323, -1.966), (.19, .006, .004), BRAKE)
    if lod < 2: c.loft([[(w, y - .012, s0), (w * .2, y + h, s1), (-w * .2, y + h, s1), (-w, y - .012, s0)] for w, y, h, s0, s1 in ((.004, 1.392, 0, -1.36, -1.36), (.030, 1.386, .022, -1.42, -1.44), (.034, 1.382, .062, -1.48, -1.495), (.012, 1.380, .060, -1.50, -1.505))], BLACK)
    mirror(c, (.930, 1.080, .555), (.118, .066, .098), (.785, .990, .575), C.eye, BLACK)
    if lod < 2:
        for w in (1, -1): q, n = K.trace(FRONT, [(w * .02 if w > 0 else -.62, 1.010), (w * .32 if w > 0 else -.32, 1.012), (w * .60 if w > 0 else -.04, 1.038)], .014); c.tube(q, .007, WIPER, n=5)
        q, n = K.trace(BACK, [(-.01, 1.075), (.13, 1.083), (.27, 1.085)], .014); c.tube(q, [.012, .009, .006], WIPER, n=5); c.disc(q[0] + n[0] * .006, n[0], .016, PLASTIC, dome=.008)
    lim = (.0004, .0014, .005)[lod], (.16, .35, .55)[lod], (.055, .20, .30)[lod]; [K.thin(*lim) for _ in range(3)]; K.finish(c, *lim); return c # one pass of thin() stops long before it is done
NAME = 'mikazuki'
def rim(lod, rear=False): return wheel(lod, R, .306, .285 if not rear else .292, 5, True, cap=CAP, split=.125, width=(.030, .026), disc=.200, dark=.75, col=(.50, .50, .52))
def brake(rear=False): return caliper(0, .200)
